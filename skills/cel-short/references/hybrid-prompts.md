# Prompts for the hybrid route (generated stills + image-to-video)

Method and caveats: `hybrid.md`. These were written from a frame-by-frame study of the look; they were not run through any particular model from this plugin, so expect to adjust the wording for the model you use.

Use your **own** cast sheet (`build.py cast`) and stills as the reference images. Do not feed another channel's frames in as references.

## 1. Style block (paste at the end of every image prompt, unchanged)

```text
Hand-inked cel animation frame, old adult cartoon reel. Thin uneven dip-pen outlines in warm sepia-black that swell
and taper, with small breaks; no thick uniform outline. Completely flat colour fills, no gradients on characters,
no 3D shading, no airbrush. Skin is flat hot salmon-pink with one darker orange-red shade for hard-edged cast
shadows. Eye whites are pale lilac with a heavy upper lash line and hooded lids. Oversized uneven head, small
features crowded toward the middle of the face, stacked bags under the eyes, folds from nose to jowl. Stubble and
pores as tiny ink ticks, hair as a solid dark shape with barbed edges and rows of short blue dashes. Clothing with
real small texture: plaid, knit rows, seams. Light and shadow as two flat tones split by a hard diagonal edge:
warm salmon light against cobalt-blue shadow. Background with small hand-drawn texture: plank seams, masonry
courses, chips and cracks in plaster. Fine film grain, slightly soft, vertical 9:16.
```

## 2. Character sheet (once per lead)

```text
Model sheet of one original cartoon character on a plain cream background: [one-line silhouette, e.g. "a foreman
who is all jaw and black beard, flat green cap, one gold tooth"]. Five head drawings in a row, same character,
same angle, same clothes: neutral, eyes closed, angry (inner brows down, clenched teeth), smug (half-closed lids,
closed-mouth smirk), shocked (eyes as big lilac discs with pinprick pupils, jaw dropped, beard dropped with it).
Below: the full figure standing, front view, and both hands open (padded joints, short nails that stop at the
fingertips). No text, no labels.
[STYLE BLOCK]
```

## 3. Keyframe for a shot

```text
[FRAMING: close-up / medium two-shot / wide establishing / prop insert / over-the-shoulder] of [CHARACTER, by the
same one-line description every time] [EXPRESSION] [BODY ACTION, including what the hands do].
[SECOND CHARACTER and their reaction, if any.]
Location: [SET, 2-3 concrete props]. Light: [night: salmon lamp light on cobalt shadow, pale moon with a soft halo /
day: pale blue sky, warm lit surfaces, blue-violet shadows / interior: one warm patch from a window across a cool
room]. [For a close-up: background softened.]
Leave the lower fifth of the frame free of faces and hands (captions go there). No text in the picture.
[STYLE BLOCK]
```
Attach the character sheet(s) as references on every call.

## 4. Motion prompt (image-to-video, first frame = the keyframe)

```text
2D hand-drawn cel animation, on twos, keep the exact drawing style, line and flat colours of the first frame.
[ONE action, with its timing: "he reads, eyes scanning left to right twice, then his jaw drops in one snap, the
beard drops with it, his cap jumps"]. [ONE camera move: slow push-in / quick punch-in on the reveal / pan left /
travel forward through the doorway]. [Background life: lamp flickers, pendulum swings, one person in the crowd
shifts.] No morphing, no new characters, no text, no change of costume, hands keep five fingers.
```
3–5 seconds per take. One action and one camera move per take; split anything longer into two shots. For a move that must end on a specific composition, give the next shot's keyframe as the last frame.

## 5. Checklist for every take
- same beard, teeth, hat, costume as the sheet
- line still thin and uneven; fills still flat
- hands: five fingers, nails inside the fingertips
- nothing readable that is misspelled
- the action lands where the voice needs it (trim to the timeline)
