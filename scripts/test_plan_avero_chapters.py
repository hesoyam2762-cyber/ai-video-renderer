#!/usr/bin/env python3
"""Exercise the actual AVERO chapter CLI without narration APIs or render credentials."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("plan_avero_chapters.py")

def save(p, data):
    p.write_text(json.dumps(data), encoding="utf-8")

class Chapters(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.words, self.beats, self.dispatch, self.shots = (
            self.root / k for k in ("words.json", "beats.json", "dispatch.json", "shot-plan.json"))

    def fixture(self, minutes, beats_count=12, delayed_open=False):
        span = minutes * 60 / beats_count
        data = [{"index": i, "word": f"word{i}", "start": i * span + (.6 if i == 0 and delayed_open else 0),
                 "end": i * span + .8} for i in range(beats_count)]
        save(self.words, {"schema": 1, "engine": "faster-whisper/small.en",
                          "duration_seconds": minutes * 60, "words": data})
        save(self.beats, [{"frame": round(x["index"] * span * 30), "word_index": x["index"],
                           "word": x["word"], "work": 1, "topic": x["word"]} for x in data])

    def invoke(self, mode, *args, error=None):
        p = subprocess.run([sys.executable, str(SCRIPT), mode, str(self.words), str(self.beats),
                            str(self.dispatch), *map(str, args)], capture_output=True, text=True)
        if error is None:
            self.assertEqual(p.returncode, 0, p.stderr)
        else:
            self.assertEqual(p.returncode, 1, p.stderr)
            self.assertIn(error, p.stderr)
        return p

    def manifests(self):
        docs = json.loads(self.dispatch.read_text())["groups"]
        sha = hashlib.sha256(self.dispatch.read_bytes()).hexdigest()
        result = []
        for g in docs:
            path = self.root / (g["id"] + ".json")
            save(path, {"schema": 1, "group_id": g["id"], "dispatch_sha256": sha,
                        "shots": [{"id": g["id"], "start_frame": g["start_frame"],
                                   "end_frame": g["end_frame"]}]})
            result.append(path)
        return result

    def test_six_reverse_merge_verify_and_stale_words(self):
        self.fixture(12, delayed_open=True)
        self.invoke("plan")
        files = self.manifests()
        self.assertEqual(len(files), 6)
        self.invoke("merge", self.shots, *reversed(files))
        self.invoke("verify", self.shots, *files)
        self.words.write_text(self.words.read_text() + "\n")
        self.invoke("verify", self.shots, *files, error="does not match the current beats")

    def test_long_rolls_to_seven_short_uses_natural_beats(self):
        self.fixture(18)
        self.invoke("plan")
        self.assertEqual(len(self.manifests()), 7)
        self.fixture(2, 4)
        self.invoke("plan")
        self.assertEqual(len(self.manifests()), 4)

    def test_seventh_can_remove_workload_bottleneck(self):
        self.fixture(7, 7)
        self.invoke("plan")
        self.assertEqual(len(self.manifests()), 7)

    def test_incomplete_duplicate_and_boundary_crossing_rejected(self):
        self.fixture(12)
        self.invoke("plan")
        files = self.manifests()
        self.invoke("merge", self.shots, *files[:-1], error="one manifest")
        self.invoke("merge", self.shots, *files[:-1], files[0], error="duplicate")
        self.invoke("merge", self.shots, *files)
        plan = json.loads(self.shots.read_text())
        plan["shots"][0]["end_frame"] += 1
        save(self.shots, plan)
        self.invoke("verify", self.shots, *files, error="crossing ownership boundary")

    def test_guessed_word_time_rejected(self):
        self.fixture(12)
        beats = json.loads(self.beats.read_text())
        beats[1]["frame"] += 50
        save(self.beats, beats)
        self.invoke("plan", error="not anchored")

if __name__ == "__main__":
    unittest.main()
