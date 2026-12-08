#!/usr/bin/env python3
"""Allocate and reunite independent AVERO chapter edits without changing dialogue timing."""
import argparse
import hashlib
import json
import math
from pathlib import Path

FPS = 30

def need(test, message):
    if not test:
        raise ValueError(message)

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_inputs(words, beats):
    need(words.get("schema") == 1 and words.get("engine") == "faster-whisper/small.en",
         "use the official locked Faster-Whisper word artifact")
    items, duration = words["words"], words["duration_seconds"]
    need(type(duration) in (int, float) and math.isfinite(duration) and duration > 0,
         "invalid narration duration")
    frames = round(duration * FPS)
    need(isinstance(beats, list) and 1 <= len(beats) <= 500, "provide 1–500 natural break beats")
    previous, previous_index = -1, -1
    for b in beats:
        f, i, w = b["frame"], b["word_index"], b["work"]
        need(type(f) is int and previous < f < frames, "beat frames must increase within the cut")
        need(type(i) is int and previous_index < i < len(items), "beat word indices must increase")
        item = items[i]
        need(item["index"] == i and item["word"] == b["word"] and item["start"] is not None
             and (f == 0 or item["start"] - .30 <= f / FPS <= item["end"] + .15),
             "beat is not anchored to that measured word")
        need(type(w) in (int, float) and math.isfinite(w) and 0 < w <= 100,
             "work must be a positive complexity estimate at most 100")
        need(isinstance(b["topic"], str) and b["topic"].strip(), "name every natural beat")
        previous, previous_index = f, i
    need(beats[0]["frame"] == 0, "first beat must start at frame zero")
    return frames

def balanced(beats, frames, count):
    # Minimize the maximum chapter cost; break equal state scores deterministically.
    endpoints = [b["frame"] for b in beats] + [frames]
    cumulative = [0.0]
    for i, b in enumerate(beats):
        mins = (endpoints[i+1] - endpoints[i]) / FPS / 60
        cumulative.append(cumulative[-1] + mins + b["work"])
    states = {(0, 0): (0.0, 0.0, ())}
    for group in range(1, count + 1):
        for end in range(group, len(beats) + 1):
            best = None
            for start in range(group - 1, end):
                prior = states.get((group - 1, start))
                if prior is None:
                    continue
                cost = cumulative[end] - cumulative[start]
                score = (max(prior[0], cost), prior[1] + cost**2, prior[2] + (end,))
                if best is None or score < best:
                    best = score
            states[group, end] = best
    return states[count, len(beats)]

def allocate(words, beats, words_sha, beats_sha):
    frames = validate_inputs(words, beats)
    count = min(6, len(beats))
    best = balanced(beats, frames, count)
    if len(beats) >= 7:
        seven = balanced(beats, frames, 7)
        if frames >= 18 * 60 * FPS or seven[0] <= .82 * best[0]:
            count, best = 7, seven
    groups, start = [], 0
    for n, end in enumerate(best[2], 1):
        groups.append({
            "id": f"chapter-{n:02d}",
            "start_frame": beats[start]["frame"],
            "end_frame": beats[end]["frame"] if end < len(beats) else frames,
            "first_word_index": beats[start]["word_index"],
            "end_word_index": beats[end]["word_index"] if end < len(beats) else len(words["words"]),
            "topics": [b["topic"] for b in beats[start:end]]
        })
        start = end
    return {"schema": 1, "fps": FPS, "frame_count": frames, "words_sha256": words_sha,
            "beats_sha256": beats_sha, "groups": groups}

def verify_groups(dispatch, shots):
    need(isinstance(shots, list) and shots, "no chapter shots")
    at, ids = 0, set()
    for g in dispatch["groups"]:
        previous = g["start_frame"]
        while at < len(shots) and previous < g["end_frame"]:
            shot = shots[at]
            s, e = shot["start_frame"], shot["end_frame"]
            need(type(s) is int and type(e) is int and s == previous < e <= g["end_frame"],
                 f"overlap, gap or shot crossing ownership boundary in {g['id']}")
            need(shot["id"] not in ids, f"duplicate shot ID: {shot['id']}")
            ids.add(shot["id"])
            previous, at = e, at + 1
        need(previous == g["end_frame"], f"missing shots in {g['id']}")
    need(at == len(shots), "unassigned extra shots")

def merge(dispatch, manifest_paths, dispatch_sha):
    expected = [g["id"] for g in dispatch["groups"]]
    need(len(manifest_paths) == len(expected), "each chapter must supply exactly one manifest")
    by_id = {}
    for p in manifest_paths:
        doc = read(p)
        key = doc["group_id"]
        need(doc.get("schema") == 1 and key in expected and key not in by_id
             and doc["dispatch_sha256"] == dispatch_sha,
             "unexpected, duplicate or stale chapter manifest")
        by_id[key] = doc["shots"]
    shots = []
    for g in dispatch["groups"]:
        fragment = by_id[g["id"]]
        need(isinstance(fragment, list) and fragment
             and fragment[0]["start_frame"] == g["start_frame"]
             and fragment[-1]["end_frame"] == g["end_frame"],
             f"{g['id']} did not return its exact assigned interval")
        shots.extend(fragment)
    verify_groups(dispatch, shots)
    return {"schema": 1, "fps": FPS, "frame_count": dispatch["frame_count"],
            "chapter_dispatch_sha256": dispatch_sha, "shots": shots}

def verified_dispatch(words_path, beats_path, dispatch_path):
    result = allocate(read(words_path), read(beats_path), digest(words_path), digest(beats_path))
    need(read(dispatch_path) == result, "chapter dispatch does not match the current beats and exact narration")
    return result

def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest="mode", required=True)
    for name in ("plan", "merge", "verify"):
        sub = modes.add_parser(name)
        for key in ("words", "beats", "dispatch"):
            sub.add_argument(key, type=Path)
        if name != "plan":
            sub.add_argument("shot_plan", type=Path)
        if name != "plan":
            sub.add_argument("chapter_manifests", type=Path, nargs="+")
    p = cli.parse_args(argv)
    try:
        if p.mode == "plan":
            write(p.dispatch, allocate(read(p.words), read(p.beats), digest(p.words), digest(p.beats)))
            return
        dispatch = verified_dispatch(p.words, p.beats, p.dispatch)
        dispatch_sha = digest(p.dispatch)
        if p.mode == "merge":
            write(p.shot_plan, merge(dispatch, p.chapter_manifests, dispatch_sha))
            return
        plan = read(p.shot_plan)
        need(plan.get("chapter_dispatch_sha256") == dispatch_sha
             and plan.get("frame_count") == dispatch["frame_count"] and plan.get("fps") == FPS,
             "shot plan was not assembled from this chapter dispatch")
        verify_groups(dispatch, plan["shots"])
        need(plan == merge(dispatch, p.chapter_manifests, dispatch_sha),
             "shot plan does not match the submitted chapter manifests")
        print(f"Verified continuous chapter ownership across {len(dispatch['groups'])} independent groups")
    except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
        cli.exit(1, f"chapter gate: {exc}\n")

if __name__ == "__main__":
    main()
