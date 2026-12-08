# Video skeleton

The shared pipeline owns only Google voiceover, GitHub rendering and optional YouTube delivery.
It does not source, generate, or prescribe any in-video visual content. No Remotion, scene or overlay rules, stock-footage quotas or visual asset checks apply to this route.

1. Save the script as `films/<film>/narration/sections.json` (nonempty array of strings).
   For a cut that must be timed to the voice, first run **Generate cloud narration**. It uses Google Gemini (Algenib) and returns the original WAV. Pass its run ID as `narration_run_id` later to avoid generating a different take.
2. Supply the edited picture as `films/<film>/input/visual.mp4`, or as `visual.mp4` at the root of a same-repository Actions artifact named `<film>-visual` and provide its `visual_run_id`.
   Use an already prepared visual cut at least as long as the voice. The renderer replaces any input audio with the Google narration and exports a 1080p/30 MP4. It does not invent missing picture.
3. For YouTube, generate the cover separately with the assistant image generator. Save only the cover as `packaging/thumbnail-final.png` (1280×720, at most 2 MiB). Write `packaging/youtube-metadata.json` with `title`, `description`, `tags` (empty array is fine), `language: "en"` and `privacy_status: "unlisted"`. Chapters and hashtags may go inside the description. `packaging/captions.en.vtt` is optional.
4. Run **Video skeleton - voice, render, deliver**. Set `publish` to true only when YouTube delivery is requested. Render-only (the default) returns the MP4 without contacting YouTube. When publication is requested, the workflow uses the existing YouTube credential and returns a report for the same upload. If the upload succeeds but packaging fails, check that report before retrying so as not to create a duplicate.

Keep the existing `GEMINI_API_KEY` and `YOUTUBE_TOKEN_JSON` in GitHub Actions secrets. Do not copy secret values into the repository. Never substitute another voice service on failure.

The previous Director Protocol and workflows are retained for existing productions only; they are not required for this route.
