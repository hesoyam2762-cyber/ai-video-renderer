# Bespoke video pipeline

This workspace produces a new piece of directing for every supplied script. The reusable asset is the decision process, not a visual template.

The canonical operating standards are `pipeline/MASTER_VIDEO_PRODUCTION_STANDARD.txt` and `pipeline/STUDIO_VIDEO_PRODUCT_SYSTEM_2026.md`. Read both completely before starting any video. The product-system document takes precedence for audience value, retention, evidence, rights, editorial craft, packaging, and post-publication learning; the master standard governs the remaining production and delivery details.

## Input contract

- The user supplies the final script. Preserve its wording unless editing is explicitly requested.
- Use authenticated real visuals for every named real subject. Image generation is disabled until the user explicitly enables it again. Use sourced real media and bespoke Remotion motion graphics for abstractions, metaphors, and reconstructions. Generic stock footage is not a default source.
- Split narration into logically complete sections of no more than 1000 words. Generate each section with `gemini-3.8-flash-tts`, voice `Algenib`, and join the validated sections into one seamless final track before timing the picture.

## Production sequence

1. Read this file, both canonical standards, `creative-registry.json`, and the creative-plan template.
2. Verify that the previous film was delivered, write a path-validated cleanup manifest, and remove old local videos, shards, test renders, unused assets, duplicates, caches, and temporary downloads that are not required by the next project. Preserve the standards, registry, reusable infrastructure, credentials, license/source records, delivery link, fingerprint, and explicitly reusable assets.
3. Write `product-brief.md` and working packaging hypotheses. Define the target viewer, honest promise, payoff, viewer question, emotional arc, retention risks, and next-view path before visual production.
4. Build claim, entity, evidence, attention, and source/risk maps. A named real subject must have an exact authenticated visual strategy. Public-web photos, screenshots, and exact real media may be used when they best illustrate the narration; record the source and editorial risk rather than requiring a licensed library.
5. Generate the narration in logically complete parts of no more than 1000 words, join and validate the seamless final track, and measure its actual duration. The assembled audio becomes the timing source of truth.
6. Map rhetorical and event beats: claim, evidence, contrast, process, consequence, promise, escalation, reversal, payoff, bridge, and pause. Do not divide the track into equal time blocks.
7. Develop three structurally different directing routes. Each route must define the audience effect, narrative topology, visual world, evidence strategy, image language, motion grammar, camera, typography, transitions, pacing curve, signature idea, and concrete anti-motifs.
8. Score the routes: semantic fit 35, clarity 25, emotional pull 20, originality 20. Production risk can veto an impractical route, but cannot justify a generic one.
9. Fill a copy of `creative-plan.template.json` for the selected route. Run `creative_fingerprint.py check`. A failed check blocks asset production until the direction changes or a script-driven reuse is explicitly recorded.
10. Create representative styleframes for the hook, evidence language, hybrid image/graphics language, densest explanatory moment, and payoff. Then create a low-cost animatic using the actual narration.
11. Review the animatic for packaging-to-intro continuity, attention progress, event boundaries, cognitive load, exact evidence, source risk, the five-second ceiling for each third-party video excerpt, minimal document use, rhythm, and a continuous beginning-middle-end directing arc. Only then generate final assets.
12. Edit in passes: radio edit, evidence cut, narrative rough cut, attention/cognition pass, motion/compositing, sound editorial, color/finishing, and whole-film review.
13. Build a project-specific Remotion composition. Graphics on images must track their perspective, depth, objects, or causal meaning; a generic overlay layer is not sufficient.
14. Render Remotion through the GitHub Actions parallel shard workflow by default. Use the workspace Colab runner only for workloads that genuinely require GPU acceleration, with the required GPU and NVIDIA encoder preflight.
15. Review the whole film at normal speed, the first 30 seconds separately, without sound, audio-only, on mobile, and at TV distance. Complete technical, fact, source, rights, disclosure, loudness, subtitle, and packaging QC. Register the fingerprint and lessons.
16. After publication and sufficient data, write `performance-review.md` from retention, traffic-source-aware CTR, watch time, satisfaction proxies, audience segments, comments, end-screen behavior, and rights outcomes. Do not convert one result into a universal editing rule.

## Per-film production record

Create `projects/<project-id>/` for every film and keep these artifacts:

- `script.txt` — the exact user-supplied text;
- `product-brief.md` and `packaging-hypotheses.md` — target viewer, honest promise, payoff, opening proof, retention risks, and materially different title/thumbnail directions;
- `claim-map.csv`, `entity-map.csv`, `evidence-map.csv`, and `attention-map.md` — factual, visual, and audience-attention architecture;
- `sources.md` and `rights-ledger.csv` — provenance, any known license/permission, public-web editorial-use status, third-party audio status, clip duration, and source/risk decision for every external asset;
- `audio-parts/`, `narration.*`, and `audio-metadata.json` — logical source parts up to 1000 words, the seamless assembled track, model, voice, request count, part durations, final duration, and checksums;
- `routes.md` — three divergent directing routes, scores, risk notes, and the selection reason;
- `creative-plan.json` — the completed selected-route plan;
- `originality-report.json` — the fingerprint check result;
- `styleframes/` — representative approved frames;
- `animatic/` — the timing and transition proof using the final narration;
- `assets/` — final generated and compositing assets;
- `src/` — the film-specific Remotion composition;
- `edit-manifest.json`, `sound-cue-map.csv`, and `loudness-report.json` — editorial decisions, event-driven sound, and measurable final mix checks;
- `review.md` — creative, evidence, rights, disclosure, accessibility, and technical QA findings;
- `output/` — final render and delivery metadata. Before YouTube upload, the final MP4 filename must match the selected YouTube title as closely as the filesystem allows; technical project IDs, shard names, and `final` placeholders are not accepted as the upload filename.
- `performance-review.md` — post-publication findings after sufficient data, including retention, contextual CTR, satisfaction signals, audience segments, comments, end-screen behavior, and rights outcomes.

This folder structure is reusable infrastructure. It does not prescribe scene count, timing, art direction, or visual rhythm.

## Medium decisions

- Do not generate imagery. Build worlds, atmosphere, metaphor, scale, and emotionally memorable tableaux from exact sourced visuals, screen recordings, editorial montage, and bespoke Remotion staging.
- Seek the strongest available real photograph, official image, document, screenshot, map, interface, or other exact visual for every semantic beat. If an appropriate real asset cannot be used, create a clearly framed code-built reconstruction or explanatory scene rather than a synthetic image.
- There is no fixed image percentage. Use as many meaningfully different images as the script supports; 30% is not an image target or cap.
- Use motion graphics for relationships, quantities, processes, geography, hierarchy, causality, time, comparison, and other ideas that become clearer when diagrammed.
- Use a hybrid shot when the image provides context and graphics identify, measure, connect, reveal, or transform something anchored in that image.
- Keep each third-party video excerpt at five seconds or less, normally mute its original audio, and integrate it into the original narration and edit. Do not chain neighboring excerpts from the same source to simulate a longer clip.
- Minimize documents. Show only the decisive fragment when a document is essential evidence; do not let pages, screenshots, or reports turn the film into a slideshow.
- Use kinetic type sparingly when the exact phrase is the visual event. It must not become subtitles that duplicate the narration.
- There is no target percentage, alternation rule, or standard duration for any medium.

## Quality rules

- Every shot has one dominant focal point and normally no more than three simultaneous informational elements.
- Every movement must reveal, connect, compare, transform, locate, measure, or focus. Remove motion that only creates activity.
- Do not use a universal two-second motion rule. A held frame is valid while evidence, emotion, expectation, or understanding is actively developing; decorative motion does not count as progress.
- The next film must improve the weaknesses revealed by evidence and review, not mechanically become faster or busier than the previous film.
- Images must interact with Remotion through motivated camera work, masks, focus, tracked annotations, evidence reveals, compositional transformation, or transitions. Do not show them as bare inserts, and do not animate every image with the same slow push-in.
- Transitions must grow from adjacent ideas, shapes, movement, light, scale, or color. Do not attach a transition pack after editing.
- Pacing follows meaning, event boundaries, syntax, pauses, expectation, and emotional release. Deliberate stillness is allowed when it creates attention, comprehension, or emotional weight.
- The film must read as one directed work with a logical beginning, development, and ending; scenes should hand off attention through object, gesture, motion, shape, sound, light, scale, or causality.
- Sourced visuals within one film share a treatment bible: crop, contrast, palette, texture, people treatment, negative space, annotation language, and prohibited clichés.
- A graphic overlay must reduce cognitive work. Generic HUDs, decorative particles, repeated neon outlines, and data rain are forbidden unless the subject specifically requires them.

## What may be reused

Reusable: Colab connection, GPU checks, TTS request code, audio validation, alignment utilities, font loading, easing helpers, codec setup, render orchestration, QA scripts, and low-level drawing primitives.

Not reusable without an explicit reason: scene layout, sequence architecture, timing grid, composition system, hero metaphor, image prompt formula, typography behavior, camera choreography, transition family, palette-motion combination, or a previous film's signature motif.

## Persistent originality

The registry is the memory shared by future chats. It records delivered and rejected directions. Before every project, derive concrete `anti_motifs` from recent entries. After the film, register objective notes about what worked, failed, or should not carry over.

The fingerprint checker is a guardrail, not a substitute for directing judgment. Passing it does not prove quality; failing it requires a deliberate revision or a documented reason for reuse.

Before production, run:

```powershell
python pipeline/creative_fingerprint.py check --plan projects/<project-id>/creative-plan.json --registry pipeline/creative-registry.json
```

After delivery, run:

```powershell
python pipeline/creative_fingerprint.py register --plan projects/<project-id>/creative-plan.json --registry pipeline/creative-registry.json --status delivered --notes "Objective review notes"
```

Use `--status rejected` for a materially developed direction the user rejected. This preserves negative memory without treating it as a deliverable.
