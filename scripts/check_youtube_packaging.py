#!/usr/bin/env python3
"""Fail closed on YouTube packaging; this does not inspect or constrain the video."""
import argparse
import json
from pathlib import Path
import re

HASHTAG = re.compile(r"#[\w]+", re.UNICODE)
CHAPTER = re.compile(r"^(?:(\d{2,}):)?(\d{2}):([0-5]\d)\s+\S")

def clean_distinct(values):
    return len(set(v.casefold() for v in values)) == len(values)

def verify(package, duration=None):
    if not isinstance(package, dict):
        raise ValueError("metadata must be a JSON object")
    title = package.get("title")
    if not isinstance(title, str) or not (1 <= len(title) <= 70) or title != title.strip() or any(c in title for c in "\r\n<>"):
        raise ValueError("title must be one clean line of up to 70 characters")
    desc = package.get("description")
    if not isinstance(desc, str) or not 1 <= len(desc.encode("utf-8")) <= 5000 or any(c in desc for c in "<>"):
        raise ValueError("description must contain text and be at most 5,000 bytes")
    raw_lines = desc.strip().splitlines()
    if len(raw_lines) < 2 or not any(line.strip() for line in raw_lines[:-1]):
        raise ValueError("description must have a summary above the hashtags")
    tags_line = raw_lines[-1].split()
    if len(tags_line) != 6 or not all(HASHTAG.fullmatch(tag) for tag in tags_line) or not clean_distinct(tags_line) or len(re.findall(r"(?<![\w/])#[\w]+", desc)) != 6:
        raise ValueError("place exactly six distinct hashtags on the final line, and nowhere else")
    tags = package.get("tags")
    if not isinstance(tags, list) or len(tags) != 5 or any(
        not isinstance(v, str) or not v or v != v.strip() or any(c in v for c in "#,\r\n<>") for v in tags
    ) or not clean_distinct(tags) or sum(len(v) + (2 if " " in v else 0) for v in tags) + 4 > 500:
        raise ValueError("tags must contain five distinct search phrases, without hashtag marks or commas")
    if package.get("language") != "en" or package.get("privacy_status") != "unlisted":
        raise ValueError("expected English metadata and Unlisted visibility")
    if package.get("made_for_kids") is not False:
        raise ValueError("review the audience; this workflow only handles general-audience videos not made for kids")
    if package.get("category_id", "28") != "28":
        raise ValueError("expected Science & Technology category (28)")
    stamps = []
    for line in raw_lines:
        match = CHAPTER.match(line)
        if match:
            hh, mm, ss = match.groups()
            stamps.append(3600 * int(hh or 0) + 60 * int(mm) + int(ss))
    if stamps:
        if len(stamps) < 3 or stamps[0] != 0 or any(b - a < 10 for a, b in zip(stamps, stamps[1:])):
            raise ValueError("chapters must start at 00:00 and include at least three slots of 10 seconds")
        if duration is not None and duration - stamps[-1] < 9.99:
            raise ValueError("the final chapter must last at least ten seconds")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--duration", type=float)
    args = parser.parse_args()
    try:
        verify(json.loads(args.metadata.read_text(encoding="utf-8")), args.duration)
    except ValueError as exc:
        parser.error(str(exc))
    print("YouTube packaging: OK")

if __name__ == "__main__":
    main()
