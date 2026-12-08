# Parallel AVERO chapter production

One editor owns the full cut, locks the story and exact Google Algenib narration, and controls the
final review. Before the word timing is ready, run source research, license/credit verification,
distinct motion concepts, music clearance and (only if needed) packaging preparation in parallel.
Do not place any filmed action or labels against estimated word times. No extra API calls, credentials
or upload permissions are introduced here.

After the timed narration run, mark natural cut boundaries in `edit/chapter-beats.json`:
`[{"frame":0,"word_index":0,"word":"first","topic":"Specific claim or beat","work":2}, ...]`.
This is an ordered JSON array; give each natural story beat its own estimated effort (1 = basic
placement, 3 = multiple sources/medium animation, 6 = difficult or spatial explanation). Include
at least six natural beats for a normal long episode, more to give the allocator choices.
Use real word indices/timestamps; frame zero is the sole exception and refers to the first
relevant spoken word even if the opening has a brief lead-in. Make sure a chapter boundary
can be a real cut, not the middle of a continuous shot.

From the repo root, with the original downloaded `words.json`:

```sh
f=films/your-film-slug
python scripts/plan_avero_chapters.py plan words.json "$f/edit/chapter-beats.json" "$f/edit/chapter-dispatch.json"
sha256sum "$f/edit/chapter-dispatch.json"
```

This defaults to **six** chapter groups, using **seven** when runtime is 18 minutes or longer
or the extra worker cuts the most expensive group's weighted workload by at least 18%.
Genuinely short edits with fewer usable cut points can use fewer groups. If an assigned group
is the bottleneck, refine the beat estimates/boundaries before starting workers, not during the
edit. Each group owns contiguous, zero-based, end-exclusive frame and word ranges. The split
balances runtime plus editorial workload and does not change shot durations or the exact audio.

Start all available independent chapter producers together in the editing session, each with
only its frame interval for write ownership, a read-only copy of exact words/voice, topic,
production standard and adjacent context. Workers use unique output prefixes and separate
folders. Use an editor-managed shared source reservation ledger to claim canonical URL and
original-media hash before placement; keep separate motions rather than replaying shared assets.
Picture work, source research/clearance, motion plates, audio bed preparation and thumbnail
research can proceed concurrently if no upstream dependency is missing. Respect shared quotas
and host limits; if parallel agents are unavailable, process the same disjoint packets in the
tools you actually have and report actual concurrency. GitHub does not author creative scenes.

Each producer returns a silent native 1080p/30 segment, rights/provenance, shot descriptions,
source hashes and word anchors, and one `edit/chapters/<group-id>.json` with
`schema: 1`, `group_id`, `dispatch_sha256` (file hash above), and `shots` in the
existing editorial schema. The lead editor joins segments in chapter order with no dropped,
added, stretched, or duplicated frames, matches chapter seams and music, and reconciles global
footage ratio, reuse (including by appearance), source quality/rights and all semantic/word cues
against the locked voice. Changes belong in the respective chapter manifest. Do not waive a
gate to meet a deadline.

```sh
python scripts/plan_avero_chapters.py merge words.json "$f/edit/chapter-beats.json" "$f/edit/chapter-dispatch.json" "$f/edit/shot-plan.json" "$f"/edit/chapters/*.json
python scripts/plan_avero_chapters.py verify words.json "$f/edit/chapter-beats.json" "$f/edit/chapter-dispatch.json" "$f/edit/shot-plan.json" "$f"/edit/chapters/*.json
```

Record the existing hash-bound `edit/review.json` only after reviewing the final pre-encode
cut with narration. Commit editorial manifests, not large/source media or credentials. The
official skeleton validates the chapter merge, then runs the **existing global editorial,
word/audio sync, uniqueness, source quality, and delivery checks**. Final frame encoding is
a separate stage with **at most 20 standard GitHub runners**, not six or seven; publication
is unchanged, off by default, and requires the user's request.
