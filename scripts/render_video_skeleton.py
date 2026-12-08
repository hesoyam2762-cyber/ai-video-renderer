#!/usr/bin/env python3
"""Encode supplied picture with the Google narration; never create picture content."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import wave

def probe(path):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        text=True,
    ))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("visual", "narration", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with wave.open(str(args.narration), "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()
    if not math.isfinite(duration) or duration <= 0:
        parser.error("Google narration is empty")
    source = next((s for s in probe(args.visual)["streams"] if s["codec_type"] == "video"), None)
    if not source or not source.get("duration"):
        parser.error("Visual MP4 must contain a timed video track")
    if float(source["duration"]) + 1 / 30 < duration:
        parser.error(f"Visual cut is too short ({float(source['duration']):.2f}s) for Google's narration ({duration:.2f}s); supply a longer cut")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(args.visual), "-i", str(args.narration), "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p",
        "-af", "loudnorm=I=-14:LRA=7:TP=-1.5",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{duration:.6f}", "-movflags", "+faststart", str(args.output),
    ], check=True)
    result = probe(args.output)
    picture = next(s for s in result["streams"] if s["codec_type"] == "video")
    voice = next(s for s in result["streams"] if s["codec_type"] == "audio")
    if (picture["width"], picture["height"], picture["r_frame_rate"]) != (1920, 1080, "30/1"):
        raise ValueError("Unexpected video size or frame rate")
    if abs(float(voice["duration"]) - duration) > .10 or abs(float(picture["duration"]) - duration) > .10:
        raise ValueError("Rendered track duration does not match narration")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(args.output), "-f", "null", "-"], check=True)

if __name__ == "__main__":
    main()
