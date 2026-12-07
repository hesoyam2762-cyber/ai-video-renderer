# Canonical video-production protocol

## Mandatory semantic routing

- Treat any request whose intended outcome is a new or changed video deliverable as a production request, regardless of wording, language, duration, or whether the user says “create video” explicitly. This includes requests to produce, assemble, edit, revise, extend, shorten, revoice, caption, render, package, deliver, upload, publish, continue, retry, or finish a video or YouTube release.
- Do not activate production for discussion-only requests such as explaining the pipeline, reviewing an existing result, estimating cost or time, brainstorming without asking for a deliverable, or diagnosing a failure without asking for a retry or fix.
- For every production request, work only inside a unique `films/<film-id>` package and use the repository cloud state machine described in `CLOUD_PIPELINE.md`. Never create an ad-hoc deliverable MP4, synthetic voice track, or YouTube upload outside that route.
- The user never needs to provide a repository link, Gemini key, YouTube token, or plaintext credential in chat. The active repository is `hesoyam2762-cyber/ai-video-renderer`; Gemini and YouTube credentials remain GitHub Actions secrets and are consumed only by workflows.
- A scoped request to publish, upload, deliver to the channel, or complete the saved end-to-end workflow authorizes the repository route through verified unlisted YouTube delivery. A request only to create or revise a video does not silently broaden to public publication; preserve the requested delivery scope.
- If the repository cannot be written, the production request cannot be committed, or the automatic workflow does not start, stop and report the exact failed capability. Never substitute a local simplified video, another TTS provider, a different voice, or a manual-upload request.
- A production request is not complete until the requested terminal state is verified: a final render artifact for render-only work, or a verified YouTube URL and delivery report for publication work.

- For every new video produced from this repository, read `director-protocol-v3/AGENTS.md` before planning or sourcing.
- At each production stage, read the complete stage document named by `director-protocol-v3/AGENTS.md`; do not rely on memory or a previous chat.
- Run `director-protocol-v3/tools/check_assets.py` and `director-protocol-v3/tools/validate.py` with the commands defined in `director-protocol-v3/docs/04_build_render.md`. Do not render until both required gates return `OK`.
- The protocol is the canonical source for direction, asset quality, synchronization, scene construction, design, audio, QA, and private YouTube delivery. When it conflicts with older project video-production conventions, this protocol takes precedence unless the user explicitly overrides it for the current film.
- Reuse render infrastructure and low-level helpers only. Do not copy previous scene code, art direction, layouts, pacing, transitions, or motion grammar.
- Keep credentials and OAuth tokens out of the repository. Use the existing encrypted GitHub secrets and the secure local credential locations.
- Image generation is disabled for the active pipeline until the user explicitly enables it again. Use exact sourced real media, screenshots, screen recordings, typography, diagrams, interfaces, maps, and bespoke Remotion motion graphics instead. Do not call image-generation APIs, request image-generation credentials, or make generated imagery a required gate.
- The active cloud target is `hesoyam2762-cyber/ai-video-renderer`. The legacy `arm8083-max/ai-video-renderer` remote is historical only and must not receive new production work.
- Cloud jobs use repository secrets `GEMINI_API_KEY` and `YOUTUBE_TOKEN_JSON`. The Windows DPAPI and desktop OAuth stores are local fallbacks only, not cloud dependencies.
- For a complete cloud delivery, use `.github/workflows/cloud-delivery.yml`; it invokes the 20-shard render and verified YouTube publication without requiring the user's computer to remain on.
- Codex Cloud must not dispatch the workflows by reconstructing API calls from memory. It writes `films/<film-id>/production-request.json` with `scripts/update_production_request.py` and pushes the change. `.github/workflows/production-router.yml` routes the committed stage automatically.
- On a new machine, run `scripts/Initialize-DirectorProtocolV3.ps1` once to install the discoverable local skill copy.

