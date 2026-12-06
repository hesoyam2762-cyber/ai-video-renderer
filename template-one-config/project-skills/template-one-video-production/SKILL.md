---
name: template-one-video-production
description: Produce and publish an end-to-end YouTube technology film using the user's persistent “Шаблон 1” / “Template One” workflow, from cleanup of the previous film through bespoke production, sharded rendering, QA, packaging, and unlisted YouTube upload. Use only when the user invokes Template One or clearly asks to repeat this saved production approach.
---

# Template One video production

Treat Template One as a production protocol, not a reusable visual layout. Match the completeness, evidence discipline, sound treatment, render configuration, QA, packaging, and delivery demonstrated by `projects/ai-shutdown-resistance-2026-11-29`. Do not copy that film's scene layouts, art direction, palette, timing rhythm, or motion grammar.

## Required project context

Work inside `C:\Users\user\Documents\ChatGPT\ИИ Видео`.

Before acting:

1. Read the global `bespoke-video-production` skill in full.
2. Read the workspace `AGENTS.md` and every pipeline file it requires.
3. Read [references/template-one-standard.md](references/template-one-standard.md) in full.
4. Read [references/cleanup-policy.md](references/cleanup-policy.md) before deleting or preserving prior materials.
5. Read [references/credentials-and-portability.md](references/credentials-and-portability.md) before the first API call or when the machine, account session, or workspace location has changed.

The user's supplied script is locked unless the user explicitly asks for writing or rewriting. When the user asks to create the script too, research and fact-check it before locking it.

## Start condition

At the beginning of a new Template One film, create the new project ID and run the cleanup helper in preview mode, inspect its exact resolved targets, then run it with `-Execute`. Do not clean while another film is actively rendering, uploading, or awaiting a required user authentication step.

Use:

```powershell
& "$env:USERPROFILE\.codex\skills\template-one-video-production\scripts\Invoke-TemplateOneCleanup.ps1" `
  -WorkspaceRoot "C:\Users\user\Documents\ChatGPT\ИИ Видео" `
  -NextProjectId "<new-project-id>"

& "$env:USERPROFILE\.codex\skills\template-one-video-production\scripts\Invoke-TemplateOneCleanup.ps1" `
  -WorkspaceRoot "C:\Users\user\Documents\ChatGPT\ИИ Видео" `
  -NextProjectId "<new-project-id>" `
  -Execute
```

Do not ask the user optional production questions. Make professional decisions from the script, current research, project registry, and platform requirements. Pause only for a genuinely required account authentication, policy confirmation, missing locked input, or external service failure that cannot be recovered safely.

Before production, run `pipeline/Initialize-TemplateOneMachine.ps1` when working locally, or use the repository/cloud preflight when working in Codex Cloud. Install or refresh the canonical project skill copy when needed and verify that Gemini TTS, YouTube OAuth, GitHub rendering, and optional Colab access are available. Never place plaintext keys or reusable OAuth refresh tokens in the project, Git history, render logs, chat, or generated metadata.

Image generation is disabled until the user explicitly enables it again. Do not call an image-generation service for film frames or thumbnails. Source exact real visuals and construct abstractions, reconstructions, packaging, and explanatory imagery from those sources plus bespoke Remotion/code-built graphics.

## Delivery definition

Template One is complete only when:

- the final film has passed picture, timing, evidence, sound, rights/source, encoding, and whole-film QA;
- the MP4 filename matches the chosen final YouTube title as closely as Windows permits;
- the thumbnail is assembled once as a finished 16:9 asset from exact sourced visuals, typography, and code-built composition; no image-generation API is used;
- the English title, description, five focused tags, six hashtags, and five to eight factual chapters are prepared from the actual runtime;
- YouTube receives the video, custom thumbnail, captions, `Unlisted` privacy, `Not made for kids`, English language fields, and `containsSyntheticMedia=true`;
- YouTube processing succeeds and the settings are verified through the official API;
- `youtube-upload.json` and the creative registry contain the final outcome.

Do not declare completion after generating assets, starting a render, starting an upload, or receiving a video ID while processing is still incomplete.
