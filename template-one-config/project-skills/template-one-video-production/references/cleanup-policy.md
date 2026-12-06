# Template One cleanup policy

Cleanup runs immediately before a new Template One film, after the new project ID is known and before research or asset generation begins.

## Delete

Delete previous film-specific material under the workspace `projects` directory and its matching film source under `github-renderer/films`, including:

- final and proxy video files;
- shard downloads and assembled artifacts;
- generated and sourced image copies;
- TTS parts, narration masters, music copies, SFX renders, and mixed audio;
- styleframes, animatics, screenshots, contact sheets, QA frames, and temporary conversions;
- project-local dependencies, caches, browser downloads, and abandoned render outputs;
- prior Remotion film source that is not shared infrastructure.

If a project recorded exact ImageGen origin files in `generated-asset-origins.json`, delete only those exact files after confirming every resolved path remains below the Codex generated-images directory. Never sweep that global directory.

## Preserve

Preserve:

- `AGENTS.md`, all pipeline standards, the creative registry, cleanup manifests, and compact project history;
- `github-renderer` workflows and shared render infrastructure;
- Colab tooling and reusable low-level helpers;
- Gemini TTS key storage, YouTube OAuth files, API configuration, and other credentials;
- reusable fonts, package caches, shared icons, and generic licensed libraries;
- compact copies of `creative-plan.json`, `youtube-upload.json`, `final-review.md`, `rights-ledger.csv`, and `performance-review.md` when present.

Preserved project records go to `pipeline/project-history/<project-id>/`. They exist only to prevent creative repetition, retain source/risk evidence, verify publication, and learn from performance.

## Safety invariants

- Preview the cleanup manifest before execution.
- Resolve every deletion target to an absolute path.
- Delete only exact child directories of `<workspace>\projects`, exact matching child directories of `<workspace>\github-renderer\films`, and exact recorded ImageGen origin files.
- Never target the workspace root, user profile, project collection root, renderer root, drive root, secrets, OAuth files, or shared pipeline directories.
- Never use unresolved globs or user-home aliases for deletion.
- Never clean the new project ID or a project currently rendering/uploading.
- Record the exact deleted and preserved paths in `pipeline/cleanup-manifests`.

The user has authorized this cleanup as part of every future Template One request. Do not ask an additional optional confirmation after the exact targets pass validation. Normal platform or policy confirmations still apply when required by the active environment.
