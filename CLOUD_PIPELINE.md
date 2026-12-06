# Cloud video-production pipeline

The active production repository is `hesoyam2762-cyber/ai-video-renderer`. All new films use this repository; `arm8083-max/ai-video-renderer` is legacy read-only history.

## End-to-end path

1. Codex Cloud opens this repository and reads `AGENTS.md` plus Director Protocol v3.
2. It creates a unique `films/<film-id>` project, locks the supplied script, researches claims, and builds source/risk and directing plans.
3. It uses exact real media, screenshots, screen recordings, and bespoke Remotion graphics. Image generation is disabled and no image-generation API is called.
4. Codex commits `films/<film-id>/narration/sections.json` and starts `generate-narration.yml`. Gemini `gemini-3.8-flash-tts`, voice `Algenib`, uses the `GEMINI_API_KEY` repository secret. Logical requests stay at or below 1000 words and are joined as one continuous track. The workflow artifact and its run ID are the audio source of truth.
5. Codex Cloud downloads that exact artifact for word timing and scene direction, commits the validated film project, and starts `cloud-delivery.yml` with the film ID and narration run ID.
6. GitHub Actions renders 20 parallel CPU shards, retrieves the same narration artifact, joins the video without re-encoding, adds the continuous audio track once, runs master QA, and publishes through the YouTube API.
7. GitHub retains temporary render artifacts for one day and delivery reports for seven days. The user's computer may remain off.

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
