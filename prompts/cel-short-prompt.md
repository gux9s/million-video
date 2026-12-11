# The standalone prompt

For people who do not use the plugin: paste this into Claude Code (or any coding agent that can run Python and ffmpeg) in an empty folder. The plugin does the same job with a ready engine, so it is faster and more consistent; this prompt makes the agent build its own drawing kit first.

```text
Turn my story into a vertical animated short that looks drawn by hand, inked on cels and pulled off an old cartoon reel.
Draw everything in code. No image generators, no video generators, no stock art, no photos.

BE STRAIGHT WITH ME FIRST
This will be cut-out animation: flat drawings, jointed puppets, a 2.5D camera, fast cutting. It will not have the
full animation and 3D camera moves of the viral shorts in this style (those are generated stills animated by video
models). Say that once, then do the best cut-out version there is.

1. ASK ME FOUR THINGS, IN ONE MESSAGE
- The story: a true event, a legend, a "what if", or a topic. If I only give a topic, pitch five specific stories.
- The length: 75 seconds by default, with a 61–90 second final TikTok export. Offer a 10-second test scene first and recommend it.
- The voice: I upload a recording, you generate one with a TTS I have a key for, or captions only.
- Uploads: reference frames to study, a sound-effects pack, music.
You choose the era, cast, locations and palette. Study any reference at full size, then zoomed in: how strokes
taper, where shadows break, what happens at the edge of a colour. Learn the grammar; copy no character.

2. THE STORY
Open with one short present-tense line inside the worst or strangest moment. Then who this is, what they wanted,
where it went sideways, the twist, and one last line that lands. Sentences short enough to say in one breath,
about 3 words a second (180 words a minute), one clause per line. For a true story check every claim, list what
you could not confirm, and put no living person on screen. Give me three titles built on an action or an outcome.

3. THE CAST
Draw the people of each story in a consistent cel style. For historical leads, cite the most reliable likeness
references you can find. Record what you can see there and what you reconstruct, including period clothing.
Preserve two or three recognizable traits while drawing a caricature with readable eyes, a clear silhouette
and one restrained costume accent. Make gestures specific to the person and the scene. Show me a wide still
and a close-up under the original warm light and cool shadows before we lock the cast.
Eyes: hooded lids, lilac whites, heavy lash line. Facial hair: solid shapes with barbed edges.
At least five head drawings per lead: neutral, blink, anger, smug or joy, shock (grief or fear if the story needs
it). Shock = big lilac discs with pinprick pupils. Anger = inner brows down, pupils small.
When a mouth opens, the jaw, chin, jowls and beard move together; draw the lip rim, dark interior, tongue and both
rows of separate teeth; the moustache clears the grin.
Hands: one lit, one shaded; padded joints, knuckle bumps, crease marks, short nails that stop at the fingertip.

4. INK, COLOUR, SETS
- Ink 3-5 px at 1080 wide, at every scale. Every line swells, wobbles slightly and tapers to a point; outlines have
  small breaks. Main ink #170b08, finest marks in #4d140a slightly translucent.
- Lock a scene palette with cool shadows, warm light, and restrained costume accents. Choose separate skin and hair
  colours for each person. Use flat fills with cool shadow bands and preserve visible texture in both light and shade.
- Texture is small: pores and ticks on skin, rows of short dashes on hair and wool, real plaid, masonry in courses
  with branching cracks, plank seams with a few grain marks. No long hatching.
- Light and shadow are two flat tones with a hard diagonal edge. Night: salmon light on cobalt shadow, a pale moon
  with a soft halo. Day: pale sky, warm lit surfaces, blue-violet shadows. Indoors: one warm patch in a cool room.
- Every prop the script names is drawn in the same ink. One glint per lamp, coin or blade.

5. SHOTS
Step through the opening of my reference. Write the cut times, framing and exactly how the face or gesture
changes on each beat. Use the older Kylo Eiffel opening if working in the repo without a new clip.
First cut around 0.6–1.2 seconds. Put a character in action in frame one. Cut from an eyeline to an object
and back to a visible human reaction. Give that reaction independent eye, brow and jaw poses.
Render a ten-second motion test before the full episode. Compare with the reference muted, then with narration.
Check frame strips for a real pose change and redo an opening that feels like a moving slideshow.
For each clause: subject, expression, body action, camera move. If nobody could act the line out, rewrite it.
Cycle close-up, wide, prop insert, reaction; change framing every shot; a second character reacts in one shot of
four; go wide enough to see the hands when they act. Aim for 1–2 seconds per exposition shot, short inserts on revealing objects and 2–3 seconds for a payoff. Cut on the spoken cause or consequence. Introduce a new action about every
second and keep movement in 95% of frames. The camera always drifts, pushes, or punches in on a reveal. Locations are
joined by 6-frame whips. Captions stay off faces and hands.
A pose arrives in ONE frame, overshoots, settles. Calm breathes and blinks. Smug lifts the chin and chuckles.
Shock throws the head back and the hands off what they held. Anger drives the head forward, fist up. Grief is
slow: head first, then shoulders. Change the face every 0.3-0.8 s. Something always moves in the background.

6. BUILD IT SO THE DRAWINGS HOLD
- 1080x1920, 30 fps. Python with skia-python for drawing and compositing (start build.py with a PEP 723
  "# /// script" block listing skia-python and numpy, and run it with: uv run build.py), ffmpeg to encode.
- Time the voice word by word first (Whisper, or the TTS's own timestamps; captions-only: about 3 words/s). A generated
  narrator reads slower than that: cut the pauses and speed the take up by at most 1.2x, keeping the word times in step.
- One ink function: points -> Catmull-Rom spline -> filled variable-width polygon with tapered ends. Every line
  goes through it. Never a stroked path.
- Build the kit once: ink, hand-cut fills, ticks, dash rows, plaid, cracks, masonry, planks, fingers, teeth,
  lidded eyes, a jaw-drop warp. Build the story from the kit.
- Seed all randomness from the part's name, so each part redraws identically every frame.
- Rig each lead as a jointed cut-out. Every part is drawn once per state into its own transparent layer at the
  resolution the shot needs, then only moved. Drawings change on twos (12 a second); the camera moves every frame.
- Sets in layers with depths (sky, back, floor, actors, foreground) and a multiplane camera for real parallax.
- Per frame: pose, camera, draw layers back to front, film finish on the whole frame (fine grain, a pixel of
  weave, slight halation, light vignette), then captions on top.
- One mp4 per shot (libx264, CRF 17), whips inside the shot files, joined with the concat demuxer. Sound last:
  one effect per event on its impact frame, about 8 per 10 seconds, all under the voice, -14 LUFS.

CHECK YOUR OWN WORK
Measure the mixed MP4 with ffprobe: both picture and file must run 61–90 seconds, at 1080×1920 with audio. For the 10-second draft skip the duration check. Keep captions clear of the right action rail and bottom description.
Before showing me anything: render it and look. A cast sheet at full size, one still per shot, a contact sheet of
the whole film, and frame-by-frame strips of every snap and whip.
Known failures: thick even outlines look like stickers; normal face proportions look generic; two characters with
one silhouette get mixed up; a nail past the fingertip makes a claw; a drawing that shimmers has an unseeded
random in it; a cast or set reused from the last story makes a channel look mass produced.

HOW WE WORK
Ask the four questions. Then show me, one step at a time and waiting for my yes each time: the script with three
titles; the cast sheet, set stills and locked palette; the shot list with one still per shot. Then render, and
tell me honestly what came out weaker than planned.
```
