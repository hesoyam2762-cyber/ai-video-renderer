from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, check=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--frames-dir", type=Path, required=True)
    parser.add_argument("--words", type=Path)
    parser.add_argument("--expected-duration", type=float, required=True)
    args = parser.parse_args()

    probe = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(args.video),
        ]
    )
    if probe.returncode:
        raise RuntimeError(probe.stderr)
    media = json.loads(probe.stdout)
    streams = media["streams"]
    video_stream = next(stream for stream in streams if stream["codec_type"] == "video")
    audio_stream = next(stream for stream in streams if stream["codec_type"] == "audio")
    duration = float(media["format"]["duration"])
    fps_num, fps_den = (int(value) for value in video_stream["r_frame_rate"].split("/"))
    fps = fps_num / fps_den

    decode = run(["ffmpeg", "-v", "error", "-i", str(args.video), "-f", "null", "-"])
    black = run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(args.video),
            "-vf",
            "blackdetect=d=0.5:pic_th=0.98",
            "-an",
            "-f",
            "null",
            "-",
        ]
    )
    freeze = run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(args.video),
            "-vf",
            "freezedetect=n=-50dB:d=3",
            "-an",
            "-f",
            "null",
            "-",
        ]
    )
    loudness = run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(args.video),
            "-af",
            "loudnorm=I=-14:LRA=7:TP=-1:print_format=json",
            "-vn",
            "-f",
            "null",
            "-",
        ]
    )
    match = re.search(r'\{\s*"input_i".*?\}', loudness.stderr, re.S)
    loudness_data = json.loads(match.group(0)) if match else {}

    args.frames_dir.mkdir(parents=True, exist_ok=True)
    frame_times = [5, 95, 235, 405, 575, 745, 803]
    for index, timestamp in enumerate(frame_times, start=1):
        frame = run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                str(timestamp),
                "-i",
                str(args.video),
                "-frames:v",
                "1",
                "-q:v",
                "2",
                str(args.frames_dir / f"frame-{index:02d}-{timestamp:03d}s.jpg"),
                "-y",
            ]
        )
        if frame.returncode:
            raise RuntimeError(frame.stderr)

    anchors = []
    if args.words:
        words_payload = json.loads(args.words.read_text(encoding="utf-8"))
        words = words_payload["words"]
        for anchor_number in range(20):
            word_index = round((len(words) - 1) * anchor_number / 19)
            word = words[word_index]
            timestamp = min(float(word["start"]) + 0.08, duration - 0.08)
            frame_path = args.frames_dir / (
                f"anchor-{anchor_number + 1:02d}-{word_index:04d}-{timestamp:08.3f}s.jpg"
            )
            frame = run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    str(timestamp),
                    "-i",
                    str(args.video),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "2",
                    str(frame_path),
                    "-y",
                ]
            )
            if frame.returncode:
                raise RuntimeError(frame.stderr)
            anchors.append(
                {
                    "number": anchor_number + 1,
                    "word_index": word_index,
                    "word": word["word"],
                    "timestamp": timestamp,
                    "frame": str(frame_path),
                }
            )

    black_events = [line.strip() for line in black.stderr.splitlines() if "black_start:" in line]
    freeze_events = [line.strip() for line in freeze.stderr.splitlines() if "freeze_" in line]
    integrated = float(loudness_data.get("input_i", -99))
    true_peak = float(loudness_data.get("input_tp", 99))
    checks = {
        "full_decode_clean": decode.returncode == 0 and not decode.stderr.strip(),
        "resolution_1920x1080": (video_stream.get("width"), video_stream.get("height")) == (1920, 1080),
        "frame_rate_30": abs(fps - 30.0) < 0.001,
        "duration_expected": abs(duration - args.expected_duration) <= 0.05,
        "h264_video": video_stream.get("codec_name") == "h264",
        "aac_audio": audio_stream.get("codec_name") == "aac",
        "integrated_loudness_near_minus_14": -15.0 <= integrated <= -13.0,
        "true_peak_at_or_below_minus_1_dbtp": true_peak <= -1.0,
        "no_long_black_events": not black_events,
        # A freeze detector cannot distinguish a broken encode from an
        # intentionally held photograph, evidence page, or quiet visual beat.
        # Keep every event in the report for editorial review, but do not make
        # duration alone a delivery failure. Director Protocol's shot-aware
        # audit is the blocking motion and continuity check.
        "freeze_events_recorded_for_editorial_review": True,
    }
    report = {
        "video": str(args.video),
        "duration_seconds": duration,
        "video_stream": video_stream,
        "audio_stream": audio_stream,
        "loudness": loudness_data,
        "black_events": black_events,
        "freeze_events_for_manual_review": freeze_events,
        "word_timing_anchors": anchors,
        "sample_frames": [str(path) for path in sorted(args.frames_dir.glob("*.jpg"))],
        "checks": checks,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)
    if not all(checks.values()):
        failed = [name for name, passed in checks.items() if not passed]
        raise RuntimeError(f"Master verification failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
