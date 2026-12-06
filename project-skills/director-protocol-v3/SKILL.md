---
name: director-protocol-v3
description: Produce and publish bespoke 15–30 minute technology films from supplied scripts using the repository's current Director Protocol v3 package, including exact word synchronization, exact-subject sourcing, film-specific Remotion scenes and overlays, anti-template validation, full master QA, and private YouTube delivery. Use for every new video in the ИИ Видео project unless the user explicitly selects another saved workflow.
---

# Director Protocol v3

The canonical package is `director-protocol-v3/` at the repository root. Locate the repository before production; if the package is missing, stop before creative work and report that the protocol is not installed.

1. Read `director-protocol-v3/AGENTS.md` completely before planning.
2. Read each stage document completely at the moment `AGENTS.md` routes to it. Before designing or coding any scene or overlay, also read `docs/09_infographic_style.md` completely. Do not substitute memory, summaries, or previous-film code.
3. Treat the user's script as locked unless the user explicitly requests writing or editing it.
4. Build a new film-specific direction, source plan, scene design, Remotion source, motion grammar, and transition logic. Reuse infrastructure and low-level utilities only.
5. Maintain the film's required `progress.md`, then run `tools/check_assets.py` and `tools/validate.py` exactly as documented. The protocol tools and thresholds are immutable production gates: never lower, bypass, or edit them to make a film pass. A failed gate requires changing the production work.
6. Do not begin the final render until representative styleframes, the animatic review, and all required pre-render gates are approved. Launch the final render only through `python tools/gate.py render --id <project-id>`.
7. After rendering, complete the full-film audit and master QA in `docs/06_qa_publish.md`. Publication is allowed only after `python tools/gate.py require --id <project-id>` passes; then complete packaging, private YouTube upload, and post-upload verification exactly as documented.

The package takes precedence over older project video conventions when they conflict, while explicit instructions from the user for the current film still take precedence.

