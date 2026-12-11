---
name: cel-short
description: Turn a story into a vertical animated Short that looks hand-drawn, inked on cels and pulled off an old cartoon reel — drawn entirely in code (Python + Skia), no image or video generators. Thin dip-pen ink, flat colour, warm light and cobalt shadow, recognizable historical caricatures, jaws that drop with their beards, snappy cut-out acting, whip transitions, yellow word captions, voice, sound effects and music. Use when the user asks for an old-school / retro / hand-drawn / cel / inked cartoon short, an animated true story, legend or "what if" for TikTok Creator Rewards, a code-drawn cartoon, or a 10-second test scene in this style.
---

# TikTok stories in hand-inked cel animation

You produce a finished 1080×1920 Short in the old-cartoon look: characters and sets are **drawn by your code** with the `cel` engine in this skill (Skia), posed as jointed cut-outs, shot with a multiplane camera, finished like film and captioned. ElevenLabs (optional) makes the voice, the sounds and the music.

All paths below are relative to this skill folder: `${CLAUDE_SKILL_DIR}` (in a plugin also `${CLAUDE_PLUGIN_ROOT}/skills/cel-short`).

**Be honest about what this is.** The viral references in this style are almost certainly AI stills animated by an image-to-video model: they have 3D camera moves and full animation that code cannot match. This skill makes the *cut-out* version of the look: strong stills, limited animation, fast cutting. It is free, repeatable, editable line by line and needs no GPU. If the user wants the reference fidelity, read `references/hybrid.md` and say what it costs.

## Required reference and motion test

Open [Reference cut and character acting](references/reference-cut.md) before choosing an angle or drawing. Use the user's motion reference, or the bundled Eiffel opening for the original Kylo treatment. Render and review a ten-second test before full production. Cut on new action or information. Put readable eye, brow and jaw changes on the speech beats. Check the acting with sound off and inspect the frame strip. Use the [ticket reference study](references/ticket-study.md) for staging several distinct actions inside one composition. Default to an unusual documented historical fact and build the shot sequence around a person whose decision changes the outcome.

## TikTok production profile

For every publishable TikTok, also read `../million-story/TIKTOK.md` and `../million-story/HYBRID.md`. If the user requests image-to-video and approves a budget, use the five-shot motion-only profile; all plates and fallbacks are code-drawn. Use APIMart Wan 2.6 Flash 1080p silent 2s by default; no paid calls without approval. Research available sounds for the target region and story; run the documented sound selector on verified candidates, use licensed music or native in-app attachment instructions, and run final `check_tiktok.py --strict --audio-qc`. Preserve the original cel look and never claim guaranteed reach.

## Before you start (once per machine)

1. `ffmpeg` and `uv` on PATH. If one is missing, offer to install it and do it on a yes (macOS: `brew install ffmpeg uv`; Windows: `winget install ffmpeg` and `winget install astral-sh.uv`; Linux: the package manager).
2. The engine runs through uv, nothing to install by hand: `build.py` starts with a `# /// script` block naming its packages (skia-python, numpy), so `uv run build.py <command>` fetches them on first use. Keep that block when you copy the example. If a later `uv run` sits silent for minutes it is waiting on the package index: `uv run --offline build.py <command>` uses the copies it already has.
3. ElevenLabs key (optional): the plugin asks for it at install (`/plugin configure kylo-cel-shorts@kylo-cel-shorts`; copied to `~/.config/kylo-cel-shorts/elevenlabs.key`). A key already saved by Kylo 3D Shorts is found too. `python3 ${CLAUDE_SKILL_DIR}/scripts/eleven.py check` says whether a key is there. Never ask the user to paste a key into chat. No key: the user records the voice, or the film goes captions-only with simple synthesized sounds.

## The pipeline

Work in a project folder the user can see, e.g. `./shorts/<slug>/`. Stop at every ✋ and wait for a yes.

### 0. Ask four things (one message)
1. **The story**: a true event, a legend, a "what if", or just a topic. Only a topic → pitch five specific stories to choose from.
2. **Length**: default 75 s, final export 61–90 s, or the **10-second test** first (recommended for a new look or a new cast).
3. **Voice**: ElevenLabs narration (if a key is set), their own recording, or captions only.
4. **Uploads**: reference frames to study, a sound-effects pack, music.

Build the cast from the people and setting of this story. When the story is historical, check likeness references for each named lead independently of the event's sources. Study supplied references at full size for silhouette and again up close for line and texture.

### 1. Script and titles ✋
Read `references/script.md`. Write `script.txt`, **one clause per line**, about 3 words per second (≈180 words a minute), opening inside the worst or strangest moment in the present tense. True story: check every claim and list what you could not confirm. Give three titles built on an action or an outcome. Show it and wait.

### 2. Voice and timings
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/eleven.py voices --search "dry storyteller"            # pick a voice
python3 ${CLAUDE_SKILL_DIR}/scripts/eleven.py voice script.txt . [--voice ID]             # A: voice.wav + words.json
uv run --with mlx-whisper python ${CLAUDE_SKILL_DIR}/scripts/voice.py words voice.mp3 .   # B: their recording (faster-whisper off Apple Silicon)
python3 ${CLAUDE_SKILL_DIR}/scripts/voice.py plan script.txt .                            # C: no voice yet / captions only
python3 ${CLAUDE_SKILL_DIR}/scripts/voice.py tighten . --target 75                        # after A or B: close the pauses, land on the length
```
A generated narrator reads at about 2.2 words a second with half-second pauses, so a 180-word script comes back near 80 seconds. `tighten` cuts the dead air and speeds the read up by at most 1.2× (pitch kept), and moves `words.json` with it; the untouched take stays as `voice_raw.wav`. If it is still long at 1.2×, cut lines from the script.
`words.json` is the clock: shots, gestures and captions are tied to word times. Tell the user what you are about to spend before the first ElevenLabs call in a project.

### 3. Cast, sets and palette ✋
Read `references/style.md`, `references/cast.md`, `references/sets.md`. For each historical lead, record likeness sources, recognizable traits and any uncertain or reconstructed details in `FACTS.md`. Preserve the person's recognizable silhouette and face while simplifying them into a cel caricature.

Take the readable eyes and bold shape grouping from the Reporter study. Take one restrained accent from the Violetta study, such as a softly asymmetric shape or a small contrasting costume detail. Apply those principles to the individual rather than assigning the same glasses, beret, colours or gesture to every lead. Keep the original Eiffel contours. Draw sparse material marks and leave broad areas of paint clean. For new historical TikToks, give the paint brighter warm accents and richer cobalt shadows as specified under **Brighter palette for historical TikToks** in `references/style.md`. Start with `Finish.vivid()` and compare the close-up and prop insert on a phone-sized sheet. The studies are pictured in `assets/cast-design-studies.jpg`.

Give each location a recognizable silhouette or construction detail from its place and period. Build depth with distinct horizon, middle and foreground layers. Use muted set swatches behind the acting, preserving the original face colours and the strongest local contrast for the action or prop the audience needs to read. Compare the Eiffel set study in `assets/paris-set-study.jpg`.

Copy `examples/telegram/build.py` into the project as `build.py` and rewrite it for the cast, sets and local colours of this story. Then:
```bash
uv run build.py cast        # out/cast.jpg: each lead's five head drawings + the palette
```
Open `out/cast.jpg` and compare the drawn leads with the likeness notes. Check their faces in close-up, then compare their silhouettes and costume accents in a wide still at phone size. Show the cast sheet and wait.

### 4. Shot list with one still per shot ✋
Read `references/acting.md`. Break the script into clauses: subject, expression, body action, camera move. Write the shots in `build.py`, then:
```bash
uv run build.py stills      # out/stills/*.png + out/sheet.jpg, prints QA lines
```
Mark three images on the shot list: the anomaly that opens the story, the evidence that changes what a character decides, and the final visual answer. For the evidence, cut from the person’s eyeline to an insert and back to the consequence. In the Eiffel example, the sale tag starts the question and returns marked sold at the end. Use actual evidence when a claim rests on a document and identify any reconstruction in the production notes.

Look at every still. Show `out/sheet.jpg` with the shot list and the rendered motion test. Include proposed hybrid shots, costs and code fallbacks when using the optional hybrid workflow. Wait for approval before any paid API request.

### 5. Render and check (QA is mandatory)
```bash
uv run build.py pace                        # review long holds and possible cut points
uv run build.py contact --first 3 --phone   # opening storyboard with approximate phone UI guides
uv run build.py animatic --first 6          # watch the opening with sound off
uv run build.py animatic                    # timed low-resolution story preview
uv run build.py render --half               # fast draft: check motion first
uv run build.py contact --every 0.5         # a frame every half second across the film
uv run build.py strip <shot> --from 0.3 --to 1.1    # frame by frame through a snap, a hand-over, a whip
uv run build.py render                      # final picture: out/video.mp4 (about 3 s of render per second of film on Apple Silicon)
uv run build.py render --only shock,read    # after a fix: re-render just those shots
```
`render` prints the numbers the format lives on: mean and median shot length, opening hold, long plans with suggested cut times, movement (95 %+ of frames), sounds per 10 s (≈8), and warnings (a set layer that does not cover the frame, a caption sitting on a face or a hand, a shot that sits still). Fix everything it prints, then open the contact sheet and the strips of every key action. Run long renders in the background.

In the first frame, show a subject and an action the viewer can recognize. If the first caption cue shows only setup words, group the opening sentence into two short lines and hold that cue until the next spoken beat. Leave room between the text, the face and the object that carries the action. In the phone contact sheet, review the title area, right control rail and lower description area. Inspect any flagged overlap and verify the actual placement in TikTok's preview because its interface varies.

### 6. Sound, last ✋
Read `references/sound.md`.
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/eleven.py sfx out/events.json sfx/                       # one sound per event name (or use the user's pack: put its files in sfx/)
python3 ${CLAUDE_SKILL_DIR}/scripts/eleven.py music "<mood, instruments, tempo>" music.mp3 --seconds <film length + 4>
uv run ${CLAUDE_SKILL_DIR}/scripts/mix.py --video out/video.mp4 --events out/events.json \
    --voice voice.wav --sfx sfx/ --music music.mp3 --out final.mp4
```
Every sound lands on its impact frame and is levelled under the measured speech; the music is ducked; the mix is −14 LUFS.

### 7. Hand over, honestly
Run `python3 "${CLAUDE_SKILL_DIR}/scripts/check_tiktok.py" final.mp4` on each full episode after mixing. Fix errors and recheck. The 10-second look test is a draft. Give the user `final.mp4`, the three titles, and a short list of **what came out weaker than planned** (a hand that reads stiff, a wide shot that is thin on detail, a face that is not yet distinct). Then the rules in `references/publish.md`.

## Optional: copy the numbers of a reference
`uv run ${CLAUDE_SKILL_DIR}/scripts/measure.py reference.mp4` prints cut rate, palette, brightness and loudness. Run it on your render too.

## Rules
- Draw everything in code through the pen: no image generators, stock art or photos in this pipeline (the hybrid route is a separate, explicit choice).
- Draw each story’s own cast and sets with the same visual language. Use archival references for likeness, and draw the production artwork in the cel engine.
- No real living people. Dead historical figures may appear as caricatures. True stories: check the facts, flag what you could not confirm.
- Every ink line goes through `pen.ink`; never thicker than about 5 px at 1080 wide. Thick uniform outlines look like stickers.
- Reseed at the start of every part (the rig does it for you): if a drawing shimmers, something is drawn with an unseeded random.
- Captions stay off faces and hands.
- Always look at the stills, the contact sheet and the strips before you say it is done.
