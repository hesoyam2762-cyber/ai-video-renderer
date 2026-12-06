# Active image policy

Image generation is disabled until the user explicitly enables it again. Any later generated-image or one-request thumbnail instruction is inactive. Build the film and thumbnail from exact sourced visuals, screenshots, screen recordings, typography, and bespoke Remotion/code-built composition.

# Template One production standard

## What stays consistent

Template One preserves the production system, not the visible design of one film:

- research-backed editorial framing and an honest click promise;
- exact word-level synchronization between narration and visuals;
- authenticated visuals for named real subjects;
- photoreal generation only for abstractions, metaphors, reconstructions, and subjects without an exact real visual;
- a directed hybrid of real imagery, generated imagery, source evidence, and bespoke Remotion motion graphics;
- one dominant idea at a time, with meaningful attention progress instead of decorative movement;
- continuous film grammar across beginning, middle, and ending rather than a deck of unrelated scenes;
- one continuous narration mix, controlled music, and event-driven sound design;
- fast parallel rendering, full QA, packaging, and verified YouTube delivery.

Every film must invent a project-specific art direction, camera language, motion grammar, composition system, transition families, and pacing curve. Reuse infrastructure and low-level helpers only.

## End-to-end workflow

### 0. Access and machine preflight

Run `pipeline/Initialize-TemplateOneMachine.ps1 -InstallSkill` when the skill is missing, the project has moved, or the computer has changed. Confirm that the canonical project skill is installed, the Gemini TTS secret can be loaded from the machine secret store, the expected YouTube channel OAuth files exist, GitHub CLI authentication is valid, and optional Colab authentication is present only when the task genuinely needs Colab.

Never print or persist plaintext credentials in project files or logs. A new computer may require one interactive provider sign-in because Google and GitHub bind active sessions to a local secure store; continue automatically after that one-time provider authentication.

### 1. Clean start

Choose the new project ID first. Preview and execute the Template One cleanup. Preserve only shared infrastructure and compact historical evidence needed for anti-repetition, rights tracking, upload verification, and future learning.

### 2. Product and evidence design

Define the target viewer, need, promise, payoff, opening proof, emotional curve, retention risks, next-view path, and three materially different packaging hypotheses. Build claim, entity, evidence, attention, and source/risk maps before sourcing.

Fact-check every concrete claim against current primary sources where available. Named people, companies, products, places, interfaces, documents, cases, and events require exact authenticated visuals. Never substitute something merely similar.

### 3. Audio master

Keep a supplied script verbatim. Split narration into logically complete parts of at most 1000 words. Generate every part with `gemini-3.8-flash-tts`, voice `Algenib`, join once, and validate the seam as one continuous master. Record request count, part durations, final duration, model, voice, and checksums.

Transcribe or align the master into exact word timings. Visual events must begin on the spoken word or thought that gives them meaning.

### 4. Bespoke direction

Develop and compare at least three genuinely different directing routes for the current subject. Fingerprint the chosen route against `pipeline/creative-registry.json`. Reject structural clones and signature motifs used by previous films.

Create representative styleframes and approve them before full asset generation. The benchmark film `ai-shutdown-resistance-2026-11-29` establishes the expected completeness and polish, not an art template.

### 5. Storyboard and asset plan

Build a semantic storyboard from the narration. Shot duration, media balance, scene count, and edit rhythm are editorial decisions, never fixed intervals or percentages.

Prefer specific real images and brief specific real clips when the narration names something real. A third-party clip remains at or below five seconds, normally muted, and must be transformed by narration, reframing, comparison, or explanatory graphics. Documents appear only when they are essential evidence and only the relevant fragment is shown.

Generated images must be maximally realistic unless the chosen art direction requires another deliberate style. Integrate imagery through motivated camera, crop, masking, parallax, focus, annotation, state change, or interaction; do not present a bare slideshow.

### 6. Edit and motion passes

Work in separate passes:

1. radio edit;
2. evidence cut;
3. narrative rough cut;
4. attention and cognition;
5. motion and compositing;
6. sound editorial;
7. color and finishing;
8. whole-film review.

Create a new Remotion composition or project-level source for the film. All visual actions must explain, verify, intensify, reset, or emotionally frame the spoken idea. Avoid generic card decks, progress rails, repeated bar charts, persistent HUDs, bare lines and dots, standard AI neon, or motion that exists only to keep pixels moving.

Use 30 fps. Use smooth eased motion and overlap entrances and exits where appropriate. A held frame is acceptable while evidence, emotion, expectation, or understanding develops. An element entering and then sitting without further meaning is not acceptable.

### 7. Sound

Use one continuous narration track. Start music approximately five times quieter than narration, then automate ducking and emphasis around the actual dramatic structure. Add clearly audible sound effects for meaningful on-screen actions, not continuously. Normalize the final program for intelligible YouTube playback and verify true peak and integrated loudness.

### 8. Render

Use `github-renderer` and the GitHub Actions parallel-shard workflow by default. Render up to 20 shards, join video parts without re-encoding, and add the single continuous final audio track during assembly. Use Colab with an explicit T4 only for genuine GPU model inference or a genuinely GPU-dependent render task.

### 9. Final QA

Verify:

- packaging-to-intro continuity;
- exact audiovisual synchronization;
- evidence accuracy and caveats;
- authenticated named-subject visuals;
- source and editorial-risk records;
- third-party clip ceiling;
- readability and safe areas;
- meaningful attention progress through the full runtime;
- absence of accidental frozen intervals, black frames, silence, clipping, missing media, or shard seams;
- resolution, frame rate, codecs, duration, loudness, captions, and checksum.

If QA finds a qualitative defect, revise and rerender before delivery. Do not treat a technically valid MP4 as a finished film.

### 10. Packaging and publication

Choose a final English title of at most 100 characters. The complete click promise must fit within the first 60 characters; avoid beginning a second incomplete phrase before that boundary. Rename the local MP4 before upload.

Prepare an English description of at least 350 characters with the viewer promise, major searchable entities, honest caveats, and exactly six relevant hashtags. Add exactly five focused YouTube tags. Create five to eight English chapters from the factual narration timeline, beginning at `00:00` and separated by at least ten seconds.

Generate the finished 16:9 thumbnail in one image-generation request. Use a single clear conflict, one dominant focal point, strong mobile readability, and a short emotional phrase. It must honestly continue into the opening sequence.

Upload through the official YouTube Data API using the existing local OAuth tooling. Set:

- privacy: `unlisted`;
- audience: not made for kids;
- altered/synthetic disclosure: `containsSyntheticMedia=true`;
- category: Science & Technology;
- default language and audio language: English;
- playlist: none unless explicitly requested;
- custom thumbnail and timed English captions.

Poll processing to `succeeded`. Verify the exact current title, description, five tags, six hashtags, chapters, thumbnail availability, captions status, privacy, audience, HD status, and synthetic-media update response. Store the video ID, URL, processing result, and final settings in `youtube-upload.json`.

### 11. Durable memory

Register delivered and materially rejected creative directions in `pipeline/creative-registry.json`. Keep only compact metadata required for anti-repetition, evidence, source-risk, delivery verification, and later performance learning. After enough YouTube data exists, create a performance review without converting one result into a universal rule.

