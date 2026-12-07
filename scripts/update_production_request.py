#!/usr/bin/env python3
"""Create the auditable handoff from Codex Cloud to GitHub Actions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


FILM_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
ALLOWED_SHARDS = {4, 8, 12, 16, 20}


def required(path: Path, label: str) -> None:
    if not path.is_file():
        raise SystemExit(f"Required {label} is missing: {path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--film", required=True)
    parser.add_argument("--stage", required=True, choices=("narration", "delivery"))
    parser.add_argument("--narration-run-id", type=int)
    parser.add_argument("--shards", type=int, default=20, choices=sorted(ALLOWED_SHARDS))
    args = parser.parse_args()

    if not FILM_RE.fullmatch(args.film):
        raise SystemExit("Film ID must use lowercase letters, digits, and hyphens")
    root = args.repo_root.resolve()
    film_dir = root / "films" / args.film
    if not film_dir.is_dir():
        raise SystemExit(f"Film directory does not exist: {film_dir}")

    if args.stage == "narration":
        required(film_dir / "narration" / "sections.json", "narration sections")
        if args.narration_run_id is not None:
            raise SystemExit("Do not pass --narration-run-id for narration stage")
    else:
        if args.narration_run_id is None or args.narration_run_id < 1:
            raise SystemExit("Delivery stage requires a positive --narration-run-id")
        for relative in (
            "render-config.json",
            "package-lock.json",
            "packaging/youtube-metadata.json",
            "packaging/thumbnail-final.png",
            "packaging/captions.en.vtt",
        ):
            required(film_dir / relative, relative)

    path = film_dir / "production-request.json"
    revision = 1
    if path.is_file():
        previous = json.loads(path.read_text(encoding="utf-8"))
        revision = int(previous.get("request_revision", 0)) + 1
    request = {
        "schema_version": 1,
        "film": args.film,
        "stage": args.stage,
        "target": "youtube_unlisted",
        "shards": args.shards,
        "narration_run_id": args.narration_run_id,
        "request_revision": revision,
    }
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
    print(path.relative_to(root).as_posix())


if __name__ == "__main__":
    main()
