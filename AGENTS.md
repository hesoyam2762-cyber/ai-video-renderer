# Canonical video-production protocol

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
- On a new machine, run `scripts/Initialize-DirectorProtocolV3.ps1` once to install the discoverable local skill copy.

