# AVERO video production

For every new AVERO film, read [CLOUD_PIPELINE.md](CLOUD_PIPELINE.md) and [AVERO_EDITORIAL_STANDARD.md](AVERO_EDITORIAL_STANDARD.md) before sourcing or authoring a single shot. These rules apply in every Codex, ChatGPT, and Dot session working from this repository; a vague new-video request is not an exception.

- Start with **AVERO timed Google narration** (Gemini, Algenib). Cut from the published Faster-Whisper word times of that exact take. Never stretch audio to fit picture or guess word times.
- Use [parallel chapter production](AVERO_PARALLEL_EDIT.md) on every new cut: plan six independent, nonoverlapping chapter groups by default (seventh when runtime/workload warrants), run unrelated work in parallel, and merge all chapters before mandatory global checks. Chapter groups do not change the separate 20-runner render cap.
- Construct authored 2.5D explanatory scenes from distinct lit depth layers; require a unique source and a perceptually distinct composition for each shot. Use heavier 3D only where it contributes actual information. Never recycle a clip by cropping, flipping or freezing it.
- Complete and verify `edit/shot-plan.json` and `edit/review.json` against the real cut, not a storyboard or file list. Do not waive sync, uniqueness or source-quality checks. Use **Video skeleton - voice, render, deliver** as the final gate and render entry point, with up to 20 standard GitHub runners.
- Deliver only after final picture and sound review. Only if the user requests publication, follow [YOUTUBE_PACKAGING.md](YOUTUBE_PACKAGING.md) and upload unlisted after checks pass. Never disclose or request plaintext credentials. Legacy workflows are not for new AVERO films.
