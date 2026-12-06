# Canonical video-production protocol

- For every new video produced from this repository, read `director-protocol-v3/AGENTS.md` before planning or sourcing.
- At each production stage, read the complete stage document named by `director-protocol-v3/AGENTS.md`; do not rely on memory or a previous chat.
- Run `director-protocol-v3/tools/check_assets.py` and `director-protocol-v3/tools/validate.py` with the commands defined in `director-protocol-v3/docs/04_build_render.md`. Do not render until both required gates return `OK`.
- The protocol is the canonical source for direction, asset quality, synchronization, scene construction, design, audio, QA, and private YouTube delivery. When it conflicts with older project video-production conventions, this protocol takes precedence unless the user explicitly overrides it for the current film.
- Reuse render infrastructure and low-level helpers only. Do not copy previous scene code, art direction, layouts, pacing, transitions, or motion grammar.
- Keep credentials and OAuth tokens out of the repository. Use the existing encrypted GitHub secrets and the secure local credential locations.
- On a new machine, run `scripts/Initialize-DirectorProtocolV3.ps1` once to install the discoverable local skill copy.

