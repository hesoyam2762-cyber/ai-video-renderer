# Rendering rules

- For Remotion video rendering, use the GitHub Actions parallel shard workflow in `github-renderer` by default. Join video parts without re-encoding and add the final continuous audio track during assembly.
- Use `Invoke-ColabRender.ps1` and the official Google Colab CLI/API for model inference or a render task that genuinely requires GPU acceleration.
- Never run a GPU-required Colab job on CPU. Every such job must pass the built-in `nvidia-smi` and CUDA preflight; if the check fails, stop and report the unavailable GPU.
- Request an explicit accelerator (`T4` by default) for Colab GPU jobs. Never silently retry without `--gpu`.
- Render scripts must write their final file to `COLAB_OUTPUT_FILE` and read optional assets from `COLAB_INPUT_DIR`.
- Reuse the `video-render-t4` session to avoid cold-start delays. Stop it only when the user asks, when compute should be released, or when recovery requires replacement.
- Prefer GPU-enabled model inference and `h264_nvenc`/`hevc_nvenc` for final encoding when available. Do not substitute a CPU encoder silently.

# Bespoke video production rules

- For every video project, use the global `bespoke-video-production` skill and read `pipeline/STUDIO_VIDEO_PRODUCT_SYSTEM_2026.md`, `pipeline/MASTER_VIDEO_PRODUCTION_STANDARD.txt`, `pipeline/PIPELINE.md`, `pipeline/creative-registry.json`, and `pipeline/creative-plan.template.json` before proposing the visual direction. The 2026 product-system document takes precedence for audience value, retention, evidence, rights, editorial craft, packaging, and post-publication learning.
- Treat the user's supplied script as locked. Do not rewrite, shorten, translate, or add claims unless the user explicitly asks.
- Split narration into logically complete sections of no more than 1000 words. Generate each section with `gemini-3.8-flash-tts`, voice `Algenib`, then join and validate them as one seamless continuous track. Record the model, voice, request count, part durations, final duration, and audio checksums in project metadata.
- For a named real person, organization, logo, location, building, product, court case, document, service interface, event, country, city, or company, use an authenticated real visual of that exact subject. Image generation is disabled until the user explicitly enables it again. Use sourced real media, screenshots, screen recordings, typography, diagrams, interfaces, maps, and bespoke Remotion motion graphics for abstractions and reconstructions. Do not use generic stock footage by default.
- Before sourcing or production, create the project product brief plus claim, entity, evidence, attention, and source/risk maps. Public-web photographs, screenshots, and exact real media are allowed even when they are not sourced from a licensed library. Preserve the exact source and make an explicit editorial risk decision.
- Any single third-party video excerpt must be no longer than five seconds, normally use no original audio, and be transformed by narration, editing, reframing, comparison, or explanatory graphics. Do not evade this limit by chaining adjacent excerpts, looping, or repeating the same source. Treat five seconds as an editorial ceiling, not a legal guarantee.
- Minimize documents and document-like slides. Use a document only when it is itself essential evidence, show only the relevant fragment, and return quickly to people, actions, places, objects, real imagery, or explanatory motion graphics.
- Never impose fixed shot lengths, fixed image-change intervals, fixed alternation between imagery and graphics, a standard scene count, or a reusable transition package.
- Maintain meaningful attention progress throughout the full runtime. Do not impose a two-second motion test, a maximum still duration, or a media percentage. A held image is valid while evidence, emotion, expectation, or understanding develops; decorative movement does not count as progress.
- Keep music approximately five times quieter than narration as a starting point, automate ducking and emphasis around key moments, and use clearly audible event-driven sound effects for meaningful on-screen actions without filling every second.
- Before full asset sourcing or rendering, create a project-specific creative plan, compare it with the registry using `pipeline/creative_fingerprint.py`, approve representative styleframes, and test packaging-to-intro continuity, attention progress, evidence, cognition, source-risk handling, the five-second ceiling for third-party video, minimal document use, pacing, and the full film arc with an animatic.

# Cloud production

- Use `hesoyam2762-cyber/ai-video-renderer` for all new production. The old GitHub account is legacy history only.
- Use `GEMINI_API_KEY` and `YOUTUBE_TOKEN_JSON` repository secrets for cloud work. Local machine credentials are fallbacks, not requirements.
- Do not call image-generation APIs while image generation is disabled.
- Edit in distinct passes: radio edit, evidence cut, narrative rough cut, attention/cognition, motion/compositing, sound editorial, color/finishing, and whole-film review.
- Create a new Remotion composition or project-level source for each film. Reuse rendering infrastructure and low-level helpers, not scene layouts, timing plans, art direction, or motion grammar.
- Register delivered and meaningfully rejected directions in `pipeline/creative-registry.json` so future chats have durable anti-repetition memory.
- After publication and sufficient data, create `performance-review.md` from retention, traffic-source-aware CTR, satisfaction signals, audience segments, comments, end-screen behavior, and rights outcomes. Store evidence-based lessons without turning one result into a universal editing rule.

# Template One

- When the user says `Шаблон 1`, `шаблон один`, `Template One`, or asks to use the saved approach demonstrated by `ai-shutdown-resistance-2026-11-29`, use the canonical project skill at `project-skills/template-one-video-production/SKILL.md` in addition to `bespoke-video-production`. Install or refresh its discoverable user copy with `pipeline/Initialize-TemplateOneMachine.ps1 -InstallSkill` when needed.
- Template One is the complete production and publication protocol from cleanup through verified unlisted YouTube delivery. It is not permission to reuse a prior film's scene layouts, art direction, pacing pattern, transition package, or motion grammar.
- At the start of every new Template One film, choose the new project ID, preview the skill's cleanup helper, verify its resolved targets stay within the allowed project and film directories, and execute it before research or asset generation. Preserve only shared infrastructure, credentials, reusable low-level helpers, the creative registry, and compact historical records needed for anti-repetition, rights, upload verification, and performance learning.
- Treat a request to create a video with Template One as authorization to carry the scoped workflow through research, asset creation, narration, rendering, QA, packaging, and YouTube upload. Make reasonable professional decisions without optional clarification; still honor any confirmation or authentication step required by the active environment or external service.
- Before API work, run `pipeline/Initialize-TemplateOneMachine.ps1`. Reuse the service locations in `pipeline/credential-map.json`; never store plaintext keys, OAuth refresh tokens, browser cookies, passwords, or GitHub tokens in project files, Git history, chat, or render logs. On a new computer, install the canonical skill and complete the one-time secure provider authentication required by Google/GitHub before continuing automatically.
