# Kylo Cel Shorts — hand-inked cartoon Shorts, drawn in code with Claude

A free Claude Code plugin that turns a story into a vertical animated Short in the old-cartoon look that is taking over Shorts: thin dip-pen ink, flat colour, pink skin against cobalt shadow, big heads with small features, a jaw that drops and takes the beard with it. **Every frame is drawn by code on your own computer** (Python + Skia). No image generator, no video generator, no subscription.

You give Claude a story. It writes the script, times the voice word by word, designs an original cast and sets, shows you a cast sheet and one still per shot, animates jointed cut-outs with a multiplane camera, renders, and adds captions, sound effects and music. Out comes an upload-ready 1080×1920 mp4.

```
/kylo-cel-shorts:cel-short The night a telegraph operator read the wrong telegram
```

![one still per shot](docs/sheet.jpg)

A full 60-second film lives in `skills/cel-short/examples/eiffel` (31 shots, 3D sets, a walk, heads that turn). The 10-second test in `skills/cel-short/examples/telegram` (rendered: `docs/telegram-test.mp4`) is one `build.py` of under 600 lines and renders in about half a minute on a 10-core laptop.

## Read this first: what it is and what it is not
The viral shorts in this style have 3D camera moves, full animation and richly painted backgrounds. Frame by frame, that is generated stills animated by an image-to-video model, whatever the caption says about "drawn in code".

This plugin makes the **cut-out** version of the look, honestly in code: strong stills, limited animation (poses that snap, overshoot and settle), 2.5D parallax, fast cutting. In exchange you get things a generator cannot give you: it is free, every render is identical, every line is editable, characters never drift between shots, and `build.py` is proof of authorship. If you want the reference fidelity, `skills/cel-short/references/hybrid.md` describes the hybrid route and what it costs.

## What's inside
- **`cel` engine** (`skills/cel-short/scripts/cel/`, about 2,000 lines): one ink function that turns points into a tapered, wobbling, variable-width pen line; hand-cut flat fills; the small textures the look is made of (ticks, dash rows, stipple, plaid, planks, masonry, cracks); two-tone hard-edged light.
- **Faces and hands**: hooded lilac eyes, barbed brows, mouths with a lip rim, tongue and two rows of separate teeth, a jaw-drop warp that moves chin, jowls and beard together; hands traced from a drawn sheet of eight poses (redraw the sheet, run one script, and every film gets the new hands).
- **Cut-out rig**: every part is drawn once per state into its own layer and then only moved, so nothing shimmers; drawings change on twos, the camera on ones; the pen width stays 3–5 px from wide shot to close-up.
- **Sets in layers** with a multiplane camera, or **real rooms** with a perspective camera that travels through them (floors, side walls, ceilings, shadows on the floor); two-tone shading that follows each body part; 6-frame whip and zoom transitions; a quiet film finish (grain, weave, halation, vignette).
- **Timing helpers**: `snap` (one-frame pose change with overshoot and settle), blinks, breathing, shakes.
- **Captions**: yellow 1–3-word chunks on the spoken words, Latin and Cyrillic.
- **Built-in QA**: average shot length, share of frames with movement, sounds per 10 s, set layers that do not cover the frame, captions sitting on faces or hands; contact sheets and frame-by-frame strips.
- **ElevenLabs** (optional): narration with exact word timings, one generated sound per event, music. Or your own recording, or a sound pack, or captions-only with synthesized stand-in sounds.
- **Skill + references**: script formula, the decoded style, cast, sets, acting and camera, the engine API, sound, publishing notes.
- **Prompts**: `prompts/cel-short-prompt.md` (a standalone one-message prompt for people without the plugin) and `skills/cel-short/references/hybrid-prompts.md` (style block, character sheet, keyframe and motion prompts for the hybrid route).

## Install (Claude Code)
From a local copy of this folder:
```
/plugin marketplace add /path/to/kylo-cel-shorts
/plugin install kylo-cel-shorts@kylo-cel-shorts
```
Once it is on GitHub the first line becomes `/plugin marketplace add <owner>/kylo-cel-shorts`.

Requirements: `ffmpeg` and [`uv`](https://docs.astral.sh/uv/). The engine's two Python packages (`skia-python`, `numpy`) are fetched by uv on first run; nothing else to install, no GPU needed. Optional: an [ElevenLabs](https://elevenlabs.io) API key (asked at install; a key already saved by Kylo 3D Shorts is picked up; paid plan for monetized videos).

## Try the test scene without the plugin
```
cd skills/cel-short/examples/telegram
uv run build.py cast      # out/cast.jpg
uv run build.py stills    # out/sheet.jpg
uv run build.py render    # out/video.mp4
uv run ../../scripts/mix.py --video out/video.mp4 --events out/events.json --out out/final.mp4
```

## Honest notes
- Drawing a good cast is the hard part. Run the 10-second test first, look at the cast sheet at full size, and expect to ask for a redraw or two.
- The synthesized stand-in sounds are for timing only. Use ElevenLabs or a sound pack for anything you publish.
- Views are not guaranteed, and YouTube demonetizes templated mass uploads: a new cast, new sets and a new palette for every story is a rule of the skill, not a suggestion.
- True stories: check the facts, keep living people off the screen.

## Licence
MIT. Montserrat font: SIL OFL 1.1. ElevenLabs output: per your ElevenLabs plan. Films you make are yours.

Made by [@kyloai](https://t.me/kyloai).
