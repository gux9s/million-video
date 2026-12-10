---
name: million-story
description: Create mass-audience illustrated historical stories, strange true stories, legends and what-ifs in original MILLION Storyworld style using 2D Skia cel animation and 2.5D multiplane parallax, verified story structure, word-timed narration and technical QA. No 3D models or Three.js.
---

# MILLION Storyworld — 2D / 2.5D

This is the default broad-audience story mode. Read STYLE.md and STORY.md first. Preserve existing cel-short subject matter, original MIT notices and existing legacy mode. Use only drawn Skia scenes; no image/video generators, meshes, GLB, Three.js or 3D template import. Existing 3D-camera APIs remain for legacy examples but are not part of this mode.

1. Select the strongest true story, labeled legend or hypothetical what-if using STORY.md. Research facts and write FACTS.md with claim IDs, sources and uncertainties. Write story.json with cause/consequence beats and an honest ending. Run python3 skills/million-story/story_check.py shorts/<slug>/story.json. Fix errors, assess warnings and perform the cold-viewer review before drawing.
2. Write script.txt (one clause per line, requested language; English default). Prepare narration using existing cel-short/scripts/voice.py or eleven.py; do not spend credits without approval. Use real word timing for final picture, target 65–78s (61–90s accepted).
3. From root run python3 skills/million-story/pipeline.py init shorts/<slug> before creating story files. Use the existing cel-short/examples/telegram build and art patterns. Set CEL_SCRIPTS to the absolute path of skills/cel-short/scripts when working outside examples. Import multiplane.py from this skill for shared 2.5D camera choreography and palettes. Draw new cast, props, sets and shadows for the actual episode. No reference-channel copies.
4. Compose 2D acting, detail and diagram shots using Frame.camera with dolly=0 or a static camera; 2.5D scenes use Set.layer, Frame.layer and multiplane.move with separate illustrated depth planes. No camera3/plane in this mode. Keep object position, screen direction, light and silhouette consistent. Render cast, stills, and a 10s animatic for any new look, inspect edges at motion extrema and readability at phone size.
5. Populate manifest.json with contiguous 30fps frames, beat, engine ("skia" or "multiplane"), file and continuity. Use Film.render_shot and inspect the resulting files; export picture without baked captions/audio if using shared assembly captions. Render meaningful new visual beats, not a fixed cut quota.
6. Run python3 skills/million-story/pipeline.py check shorts/<slug>/manifest.json --media. Fix errors and inspect all key shots. Run python3 skills/million-story/pipeline.py assemble shorts/<slug>/manifest.json --audio shorts/<slug>/mix.wav --out shorts/<slug>/final.mp4. It normalizes clips, adds shared captions and muxes the provided mix; it does not draw scenes or generate music. Use existing mix.py and check_tiktok.py for sound and delivery QA. If using the original cel film's final picture instead, do not double-caption.
7. Watch the final video; deliver MP4, three truthful titles, facts and limitations. Track results after publication. No auto-posting or guaranteed views.

Autopilot can make creative decisions without redundant approval gates; stop for missing essential inputs, paid calls or publication.
