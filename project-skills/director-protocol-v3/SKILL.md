---
name: director-protocol-v3
description: Produce, revise, render, package, or publish bespoke technology videos of any duration using the repository's Director Protocol v3 and cloud production state machine. Use whenever the requested outcome is a video deliverable or YouTube release, even when the user does not say “create video”; exclude discussion-only review, estimation, brainstorming, and diagnosis without a requested deliverable or retry.
---

# Director Protocol v3

The canonical package is `director-protocol-v3/` at the repository root. Locate the repository before production; if the package is missing, stop before creative work and report that the protocol is not installed.

1. Read `director-protocol-v3/AGENTS.md` completely before planning.
2. Read each stage document completely at the moment `AGENTS.md` routes to it. Before designing or coding any scene or overlay, also read `docs/09_infographic_style.md` completely. Do not substitute memory, summaries, or previous-film code.
3. Treat the user's script as locked unless the user explicitly requests writing or editing it.
4. For Codex Cloud production, read `CLOUD_PIPELINE.md` and use `scripts/update_production_request.py` plus the push-triggered `production-router.yml`. Do not create an ad-hoc local deliverable, ask for repository links or secret values, or replace Gemini Algenib/Remotion/GitHub Actions with a simplified fallback.
5. Build a new film-specific direction, source plan, scene design, Remotion source, motion grammar, and transition logic. Reuse infrastructure and low-level utilities only.
6. Maintain the film's required `progress.md`, then run `tools/check_assets.py` and `tools/validate.py` exactly as documented. The protocol tools and thresholds are immutable production gates: never lower, bypass, or edit them to make a film pass. A failed gate requires changing the production work.
7. Do not begin the final render until representative styleframes, the animatic review, and all required pre-render gates are approved. Launch the final render only through the documented gate and cloud state transition.
8. After rendering, complete the full-film audit and master QA in `docs/06_qa_publish.md`. Publication is allowed only after the required gate passes; then complete packaging, unlisted YouTube upload when requested, and post-upload verification exactly as documented.

The package takes precedence over older project video conventions when they conflict, while explicit instructions from the user for the current film still take precedence.

