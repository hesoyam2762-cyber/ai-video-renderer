#!/usr/bin/env python3
"""Resolve changed film production requests for the GitHub Actions router."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


FILM_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
REQUEST_RE = re.compile(r"^films/([a-z0-9][a-z0-9-]{0,80})/production-request\.json$")
ALLOWED_STAGES = {"narration", "delivery"}
ALLOWED_TARGETS = {"youtube_unlisted"}
ALLOWED_SHARDS = {4, 8, 12, 16, 20}


def fail(message: str) -> None:
    raise SystemExit(message)


def load_request(root: Path, relative: str) -> dict[str, object]:
    match = REQUEST_RE.fullmatch(relative.replace("\\", "/"))
    if not match:
        fail(f"Invalid production request path: {relative}")
    film = match.group(1)
    path = root / relative
    if not path.is_file():
        fail(f"Production request does not exist: {relative}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        fail(f"{relative}: schema_version must be 1")
    if data.get("film") != film:
        fail(f"{relative}: film must match its directory name")
    stage = data.get("stage")
    if stage not in ALLOWED_STAGES:
        fail(f"{relative}: stage must be narration or delivery")
    if data.get("target") not in ALLOWED_TARGETS:
        fail(f"{relative}: target must be youtube_unlisted")
    shards = data.get("shards")
    if not isinstance(shards, int) or shards not in ALLOWED_SHARDS:
        fail(f"{relative}: shards must be one of {sorted(ALLOWED_SHARDS)}")
    revision = data.get("request_revision")
    if not isinstance(revision, int) or revision < 1:
        fail(f"{relative}: request_revision must be a positive integer")
    narration_run_id = data.get("narration_run_id")
    if stage == "narration":
        if narration_run_id is not None:
            fail(f"{relative}: narration stage must not include narration_run_id")
        if not (root / "films" / film / "narration" / "sections.json").is_file():
            fail(f"{relative}: narration/sections.json is required")
    else:
        if not isinstance(narration_run_id, int) or narration_run_id < 1:
            fail(f"{relative}: delivery stage requires a positive narration_run_id")
        required = (
            "render-config.json",
            "package-lock.json",
            "packaging/youtube-metadata.json",
            "packaging/thumbnail-final.png",
            "packaging/captions.en.vtt",
        )
        missing = [name for name in required if not (root / "films" / film / name).is_file()]
        if missing:
            fail(f"{relative}: delivery files missing: {', '.join(missing)}")
    return {
        "film": film,
        "stage": stage,
        "shards": shards,
        "narration_run_id": narration_run_id,
        "request_revision": revision,
    }


def changed_request_paths(root: Path, event_name: str, event_path: Path | None, manual_film: str) -> list[str]:
    if event_name == "workflow_dispatch":
        if not FILM_RE.fullmatch(manual_film):
            fail("workflow_dispatch requires a valid film input")
        return [f"films/{manual_film}/production-request.json"]
    if event_name != "push" or event_path is None:
        fail(f"Unsupported event: {event_name}")
    event = json.loads(event_path.read_text(encoding="utf-8"))
    before = str(event.get("before", ""))
    after = str(event.get("after", ""))
    if not after:
        fail("Push event is missing the after commit")
    if before and set(before) != {"0"}:
        command = ["git", "diff", "--name-only", before, after, "--", "films/*/production-request.json"]
    else:
        command = ["git", "show", "--pretty=format:", "--name-only", after, "--", "films/*/production-request.json"]
    result = subprocess.run(command, cwd=root, check=True, text=True, capture_output=True)
    return sorted({line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()})


def write_outputs(output_path: Path, narration: list[dict[str, object]], delivery: list[dict[str, object]]) -> None:
    with output_path.open("a", encoding="utf-8") as handle:
        handle.write("narration=" + json.dumps(narration, separators=(",", ":")) + "\n")
        handle.write("delivery=" + json.dumps(delivery, separators=(",", ":")) + "\n")
        handle.write(f"narration_count={len(narration)}\n")
        handle.write(f"delivery_count={len(delivery)}\n")


def self_test() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        film = "router-self-test"
        film_dir = root / "films" / film
        (film_dir / "narration").mkdir(parents=True)
        (film_dir / "narration" / "sections.json").write_text("[]\n", encoding="utf-8")
        request = {
            "schema_version": 1,
            "film": film,
            "stage": "narration",
            "target": "youtube_unlisted",
            "shards": 20,
            "narration_run_id": None,
            "request_revision": 1,
        }
        relative = f"films/{film}/production-request.json"
        (root / relative).write_text(json.dumps(request), encoding="utf-8")
        loaded = load_request(root, relative)
        assert loaded["film"] == film and loaded["stage"] == "narration"
    print("production router self-test: OK")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--event-name", default=os.environ.get("GITHUB_EVENT_NAME", ""))
    parser.add_argument("--event-path", type=Path, default=os.environ.get("GITHUB_EVENT_PATH"))
    parser.add_argument("--manual-film", default=os.environ.get("MANUAL_FILM", ""))
    parser.add_argument("--output", type=Path, default=os.environ.get("GITHUB_OUTPUT"))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    root = args.repo_root.resolve()
    paths = changed_request_paths(root, args.event_name, args.event_path, args.manual_film)
    paths = [path for path in paths if (root / path).is_file()]
    if not paths:
        if args.output is None:
            print(json.dumps({"narration": [], "delivery": []}, indent=2))
        else:
            write_outputs(args.output, [], [])
        return
    requests = [load_request(root, path) for path in paths]
    narration = [item for item in requests if item["stage"] == "narration"]
    delivery = [item for item in requests if item["stage"] == "delivery"]
    if args.output is None:
        print(json.dumps({"narration": narration, "delivery": delivery}, indent=2))
    else:
        write_outputs(args.output, narration, delivery)


if __name__ == "__main__":
    main()
