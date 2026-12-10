#!/usr/bin/env python3
"""Generate and join a locked narration with Gemini TTS.

The input JSON is either an array of section strings or an object containing
`sections` and an optional `style`. Each section must be logically complete and
no longer than 1000 whitespace-delimited words.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request
import wave


DEFAULT_STYLE = (
    "Read as a polished American-English technology documentary narrator. "
    "Use natural phrasing, confident restraint, clear diction, and a dry studio sound. "
    "Do not add, remove, paraphrase, or translate any words."
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_sections(path: Path) -> tuple[list[str], str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        sections = payload
        style = DEFAULT_STYLE
    elif isinstance(payload, dict):
        sections = payload.get("sections")
        style = str(payload.get("style") or DEFAULT_STYLE)
    else:
        raise ValueError("Narration sections must be a JSON array or object")

    if not isinstance(sections, list) or not sections:
        raise ValueError("Narration sections are missing or empty")

    cleaned: list[str] = []
    for index, value in enumerate(sections, start=1):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Section {index} is empty or not text")
        section = value.strip()
        word_count = len(section.split())
        if word_count > 1000:
            raise ValueError(f"Section {index} has {word_count} words; maximum is 1000")
        cleaned.append(section)
    return cleaned, style


def request_audio(key: str, model: str, voice: str, style: str, text: str) -> bytes:
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {
        "contents": [{"role": "user", "parts": [{"text": f"{style}\n\n{text}"}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}
            },
        },
    }
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    last_error: Exception | None = None
    for attempt in range(1, 4):
        request = urllib.request.Request(
            endpoint,
            data=data,
            method="POST",
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "x-goog-api-key": key,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))
            parts = (
                result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [])
            )
            encoded = next(
                (
                    part.get("inlineData", {}).get("data")
                    for part in parts
                    if part.get("inlineData", {}).get("data")
                ),
                None,
            )
            if not encoded:
                finish = result.get("candidates", [{}])[0].get("finishReason", "UNKNOWN")
                raise RuntimeError(f"Gemini returned no audio (finishReason={finish})")
            audio = base64.b64decode(encoded)
            if not audio.startswith(b"RIFF"):
                raise RuntimeError("Gemini response is not a WAV file")
            return audio
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code == 429:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                hint = f"; retry after {retry_after}" if retry_after and retry_after.isdigit() else ""
                raise RuntimeError(f"Gemini TTS rate limit (HTTP 429){hint}; existing audio checkpoints retained") from exc
            last_error = exc
            if attempt < 3:
                time.sleep(2 ** (attempt - 1))
    raise RuntimeError(f"Gemini TTS failed after 3 attempts: {last_error}")


def wav_info(data: bytes) -> tuple[wave._wave_params, int, float]:
    with wave.open(io.BytesIO(data), "rb") as reader:
        params = reader.getparams()
        frames = reader.getnframes()
        duration = frames / reader.getframerate()
    return params, frames, duration


def join_wavs(parts: list[bytes], output: Path) -> float:
    first_params, _, _ = wav_info(parts[0])
    output.parent.mkdir(parents=True, exist_ok=True)
    total_frames = 0
    with wave.open(str(output), "wb") as writer:
        writer.setparams(first_params)
        for index, data in enumerate(parts, start=1):
            params, frames, _ = wav_info(data)
            comparable = (
                params.nchannels,
                params.sampwidth,
                params.framerate,
                params.comptype,
            )
            expected = (
                first_params.nchannels,
                first_params.sampwidth,
                first_params.framerate,
                first_params.comptype,
            )
            if comparable != expected:
                raise RuntimeError(f"WAV parameters differ in part {index}")
            with wave.open(io.BytesIO(data), "rb") as reader:
                writer.writeframes(reader.readframes(frames))
            total_frames += frames
    return total_frames / first_params.framerate


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sections", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--checkpoints", type=Path)
    parser.add_argument("--model", default="gemini-3.8-flash-tts")
    parser.add_argument("--voice", default="Algenib")
    args = parser.parse_args()

    key = os.environ.get("GEMINI_API_KEY", "").strip()

    sections, style = read_sections(args.sections)
    audio_parts: list[bytes] = []
    part_records: list[dict[str, object]] = []
    for index, section in enumerate(sections, start=1):
        identity = sha256(json.dumps([args.model, args.voice, style, section], ensure_ascii=False).encode("utf-8"))
        checkpoint = (args.checkpoints / f"{index:03d}-{identity}.wav") if args.checkpoints else None
        audio = None
        if checkpoint and checkpoint.is_file():
            try:
                cached = checkpoint.read_bytes()
                _, _, cached_duration = wav_info(cached)
                if cached_duration > 0:
                    audio = cached
                    print(f"Restored validated audio checkpoint for section {index}", flush=True)
            except (OSError, EOFError, wave.Error):
                pass
        if audio is None:
            if not key:
                raise SystemExit("GEMINI_API_KEY is not set")
            audio = request_audio(key, args.model, args.voice, style, section)
            _, _, duration = wav_info(audio)
            if not duration:
                raise RuntimeError(f"Empty audio in part {index}")
            if checkpoint:
                checkpoint.parent.mkdir(parents=True, exist_ok=True)
                temporary = checkpoint.with_suffix(".tmp")
                temporary.write_bytes(audio)
                temporary.replace(checkpoint)
            print(f"Generated and verified audio for section {index}", flush=True)
        _, _, duration = wav_info(audio)
        audio_parts.append(audio)
        part_records.append(
            {
                "part": index,
                "words": len(section.split()),
                "duration_seconds": round(duration, 3),
                "sha256": sha256(audio),
            }
        )

    final_duration = join_wavs(audio_parts, args.output)
    final_bytes = args.output.read_bytes()
    metadata = {
        "model": args.model,
        "voice": args.voice,
        "request_count": len(sections),
        "parts": part_records,
        "final_duration_seconds": round(final_duration, 3),
        "final_sha256": sha256(final_bytes),
        "sample_rate_hz": wav_info(final_bytes)[0].framerate,
    }
    args.metadata.parent.mkdir(parents=True, exist_ok=True)
    args.metadata.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
