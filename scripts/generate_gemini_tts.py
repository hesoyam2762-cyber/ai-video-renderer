#!/usr/bin/env python3
"""Generate and join a locked narration with Gemini TTS.

The input JSON is either an array of section strings or an object containing
`sections` and an optional `style`. Each section must be logically complete and
no longer than 1000 whitespace-delimited words in legacy mode. The AVERO timed
workflow groups source sections automatically into complete spoken passages.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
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


def read_sections(path: Path, *, group_for_avero: bool = False) -> tuple[list[str], str]:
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
        if not group_for_avero and word_count > 1000:
            raise ValueError(f"Section {index} has {word_count} words; maximum is 1000")
        cleaned.append(section)
    return (group_narration_sections(cleaned) if group_for_avero else cleaned), style



MAX_SPOKEN_WORDS = 1000
TARGET_BLOCK_FLOOR = 700
PARAGRAPH_BREAK = re.compile(r"\r?\n[ \t]*\r?\n(?:[ \t]*\r?\n)*")
SENTENCE_BREAK = re.compile(r"""(?<=[.!?])\s+(?=["'“‘(\[]?[A-Z0-9])""")


def group_narration_sections(sections: list[str]) -> list[str]:
    """Pack complete ideas under the request cap without rewriting the script."""
    source = "\n\n".join(sections)
    sizes = [len(section.split()) for section in sections]
    total = sum(sizes)
    minimum = (total + MAX_SPOKEN_WORDS - 1) // MAX_SPOKEN_WORDS
    if len(sections) == minimum and all(
        TARGET_BLOCK_FLOOR <= size <= MAX_SPOKEN_WORDS for size in sizes
    ):
        return sections
    boundaries = {0: 0, len(source): 0}
    offset = 0
    for section in sections:
        end = offset + len(section)
        boundaries[end] = 0
        local = [0, *(m.end() for m in PARAGRAPH_BREAK.finditer(section)), len(section)]
        for a, b in zip(local, local[1:]):
            if a:
                boundaries.setdefault(offset + a, 3600)
            paragraph = section[a:b]
            if len(paragraph.split()) > MAX_SPOKEN_WORDS:
                for m in SENTENCE_BREAK.finditer(paragraph):
                    boundaries.setdefault(offset + a + m.end(), 10000)
        offset = end + 2
    points = sorted(boundaries)
    prefix = [0]
    for a, b in zip(points, points[1:]):
        prefix.append(prefix[-1] + len(source[a:b].split()))
    best = [None] * len(points)
    best[0] = (0, 0, None)
    for end in range(1, len(points)):
        for start in range(end - 1, -1, -1):
            count = prefix[end] - prefix[start]
            if count > MAX_SPOKEN_WORDS:
                break
            if count <= 0 or best[start] is None:
                continue
            blocks, cost, _ = best[start]
            score = (blocks + 1, cost + (MAX_SPOKEN_WORDS - count)**2
                     + boundaries[points[end]], start)
            if best[end] is None or score[:2] < best[end][:2]:
                best[end] = score
    if best[-1] is None:
        raise ValueError("No complete thought fits within 1000 spoken words; add a paragraph or sentence boundary.")
    grouped = []
    end = len(points) - 1
    while end:
        _, _, start = best[end]
        grouped.append(source[points[start]:points[end]].strip())
        end = start
    grouped.reverse()
    if " ".join(" ".join(grouped).split()) != " ".join(source.split()):
        raise RuntimeError("Narration grouping would change spoken text")
    return grouped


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
            last_error = exc
            if isinstance(exc, urllib.error.HTTPError) and exc.code == 429:
                raise RuntimeError("Gemini TTS rate limited (HTTP 429); already saved parts are retained") from exc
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
    parser.add_argument("--group-around-1000", action="store_true",
                        help="Pack complete editorial sections into large spoken passages")
    parser.add_argument("--model", default="gemini-3.8-flash-tts")
    parser.add_argument("--voice", default="Algenib")
    parser.add_argument("--parts-dir", type=Path)
    args = parser.parse_args()

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set")

    sections, style = read_sections(args.sections, group_for_avero=args.group_around_1000)
    audio_parts: list[bytes] = []
    part_records: list[dict[str, object]] = []
    for index, section in enumerate(sections, start=1):
        identity = sha256(json.dumps([args.model, args.voice, style, section], ensure_ascii=False).encode("utf-8"))
        path = args.parts_dir / f"part-{index:02d}-{identity}.wav" if args.parts_dir else None
        if path is not None and path.is_file():
            audio = path.read_bytes()
            _, frames, duration = wav_info(audio)
            if frames < 1:
                raise RuntimeError(f"Saved audio part {index} is empty")
            print(f"Reused saved audio part {index}", flush=True)
        else:
            audio = request_audio(key, args.model, args.voice, style, section)
            _, frames, duration = wav_info(audio)
            if frames < 1:
                raise RuntimeError(f"Generated audio part {index} is empty")
            if path is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                temporary = path.with_suffix(".tmp")
                temporary.write_bytes(audio)
                temporary.replace(path)
            print(f"Saved audio part {index}", flush=True)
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
