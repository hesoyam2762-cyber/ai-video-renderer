# Cloud video-production pipeline

The active production repository is `hesoyam2762-cyber/ai-video-renderer`. All new films use this repository; `arm8083-max/ai-video-renderer` is legacy read-only history.

## End-to-end path

1. Codex Cloud opens this repository and reads `AGENTS.md` plus Director Protocol v3.
2. It creates a unique `films/<film-id>` project, locks the supplied script, researches claims, and builds source/risk and directing plans.
3. It uses exact real media, screenshots, screen recordings, and bespoke Remotion graphics. Image generation is disabled and no image-generation API is called.
4. Codex commits `films/<film-id>/narration/sections.json`, then runs `python scripts/update_production_request.py --film <film-id> --stage narration`. Pushing the request file automatically starts `.github/workflows/production-router.yml`; no workflow API key or manual dispatch is needed. The router calls `generate-narration.yml`. Gemini `gemini-3.8-flash-tts`, voice `Algenib`, uses the `GEMINI_API_KEY` repository secret. Logical requests stay at or below 1000 words and are joined as one continuous track. The router run and its narration artifact are the audio source of truth.
5. Codex Cloud finds the router run for the pushed commit, downloads that exact artifact for word timing and scene direction, completes and validates the film project, then runs `python scripts/update_production_request.py --film <film-id> --stage delivery --narration-run-id <router-run-id>`. Pushing that state automatically routes the validated package to `cloud-delivery.yml` with 20 shards.
6. GitHub Actions renders 20 parallel CPU shards, retrieves the same narration artifact, joins the video without re-encoding, adds the continuous audio track once, runs master QA, and publishes through the YouTube API.
7. GitHub retains temporary render artifacts for one day and delivery reports for seven days. The user's computer may remain off.

## Semantic entrypoint

The route above is mandatory whenever the requested outcome is a video deliverable or a change to one. Trigger it by intent, not by an exact phrase. Requests to create, produce, edit, revoice, render, package, upload, publish, continue, retry, or finish a video all enter the same film-specific state machine. Discussion, review, estimation, and diagnosis remain read-only unless the user also asks for a deliverable or a retry.

Never render a throwaway MP4 in the Codex Cloud workspace as a substitute. Never ask the user to expose GitHub Secrets or provide the repository link. If the automatic push-triggered router cannot run, report the exact repository, push, Actions, or validation failure and stop.

## Production request contract

`films/<film-id>/production-request.json` is the only cloud-to-GitHub handoff. Create or update it with `scripts/update_production_request.py`; do not hand-edit workflow inputs.

- `stage: narration` requires `narration/sections.json` and produces the exact Algenib narration artifact.
- `stage: delivery` requires a successful narration run ID plus the validated render and packaging files, and produces the final render, QA, and verified unlisted YouTube delivery.
- Each update increments `request_revision`, so a new push is explicit and auditable.
- The request never contains credentials, tokens, cookies, or secret values.

## Connected services

| Service | Cloud credential | Purpose |
|---|---|---|
| GitHub | GitHub App / automatic workflow token | repository, 20-shard render, artifacts |
| Gemini TTS | `GEMINI_API_KEY` | Algenib narration |
| YouTube | `YOUTUBE_TOKEN_JSON` | upload, metadata, captions, thumbnail, verification |
| Colab | optional account session | GPU-only tasks; not used for standard Remotion rendering |
| Image generation | disabled | no key and no pipeline stage |

## Free-use boundary

The pipeline uses public-repository GitHub-hosted runners and the provider free tiers already attached to the project. This avoids a dedicated server bill, but it does not promise unlimited capacity: GitHub, Gemini, YouTube, and Codex each retain their own quotas, abuse limits, and plan allowances. A quota failure must stop with a clear report; it must not silently switch to a paid service.
