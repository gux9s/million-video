# The cast: recognizable before anybody says a word

Draw the people who belong to each story. Use the same ink, texture and lighting language across episodes and design each face, build and outfit for its own subject.

## Historical likeness

Use period photographs, portraits, museum collections or other attributable likeness references when available. Check the person's identity and, where possible, the age and date in the image. Note the source, the visible traits you retain and the costume or anatomy details you reconstruct in `FACTS.md`. A studio portrait can establish a face without establishing what the person wore at the event.

Choose two or three visible anchors such as the hairline, length of the nose, jaw shape, build, facial hair or documented eyewear. Exaggerate those anchors within the style so the caricature still reads as that person. If likeness evidence is sparse, record the uncertainty and design a period-appropriate interpretation. For fictional characters, invent the anchors from the role and setting.

## Design, on paper first

| Choose for each lead | Check in the frame |
|---|---|
| Head and body silhouette | The head, shoulders and clothing outline are readable on a phone-sized wide shot. |
| Two or three likeness anchors | The close-up preserves the distinctive relationship between the nose, eyes, jaw and hairline. |
| One costume accent | A collar, scarf, hat shape or trim gives the eye a place to land and fits the period. |
| Age, posture and one acting habit | A chin lift, a sidelong look or a restrained hand gesture arises from that character and the scene. |

### Two visual studies

[Reporter and Violetta alongside the Eiffel example](../assets/cast-design-studies.jpg)

- **Reporter.** Clear eye shapes, clean divisions between hair, face and clothing, and a crisp gesture are useful starting points. Round glasses and a visor belong to this study; include eyewear in a historical lead only when it fits the likeness evidence or is documented as part of the production design.
- **Violetta.** A soft asymmetry, one contrasting accessory and a controlled expression add personality. Adapt the shape and accent to what the actual character wore and how they move in the scene.

The studies are fictional design experiments. The Eiffel example remains a caricature of Victor Lustig. A historical episode uses its own cast. Check faces and poses in the original Eiffel light before deciding the character needs a stronger colour or outline.

Leads are drawn in full detail. Extras use the same pen with fewer marks: a single drawing (`prop(...)`) with a breathing bob.

## A head is a function of an expression
```python
def amos_head(pen, e):                                   # e = one expression dict
    jw = jaw_warp(hinge_y=-390, mouth_y=-208, drop=e["jaw"])
    ear(pen, -214, -372, 104, -1, SKIN); ear(pen, 214, -372, 104, 1, SKIN)
    with pen.warped(jw):                                 # everything that moves with the jaw
        with pen.clip(pen.fill(skull, SKIN)):
            pen.fill(side_shadow, SKIN_SH)               # cast shadow: one darker shade, hard edge
            pen.stipple(-146, -318, 60, 40, 80)          # blush
        pen.ink(skull, closed=True, breaks=2)
        pen.ink(fold_left, ...); pen.ink(fold_right, ...)   # nose-to-jowl folds
    nose_wedge(pen, 0, -398, -284, 66)                   # nose: NOT warped
    for sx in (-1, 1):
        eye(pen, sx * 62, -392, 29, 19, open=e["open"], lid=e["lid"], wide=e["wide"], pupil=e["pupil"],
            gaze=(e["gx"] * sx, e["gy"]), skin=SKIN, flip=sx < 0)
        brow(pen, sx * 22, by + e["bi"], sx * 112, by - 4 + e["bo"], thick=21)
    with pen.warped(jw):
        b = pen.barbed(beard, BEARD, depth=14)           # the beard drops with the jaw
        pen.dashes(b, row=15, pitch=16, color="#5d63b4")
    mouth(pen, 0, -208, 64, smile=e["smile"], part=e["part"], jaw=e["jaw"], pucker=e["pucker"], gold=(2,))
    pen.barbed(moustache, BEARD, ...)                    # moustache: NOT warped, and it must clear the grin
```
Coordinates are local to the part: a head's origin is its neck pivot, up is −y. Design a lead's head about 500 px wide so close-ups hold.

**The jaw rule.** When someone opens their mouth, the jaw, chin, jowls and beard move together. Draw them inside `pen.warped(jaw_warp(...))` and pass the same `jaw` to `mouth()`. The nose, upper lip, upper teeth and moustache stay outside.

## Expressions: at least five head drawings per lead
neutral · blink · anger · smugness or joy · shock (+ grief or fear when the story calls for it). Each is a dict; the rig draws and caches one head per dict, and `mixd(a, b, k)` blends two for the in-between drawings.

| | brows (`bi` inner, `bo` outer; + is down) | eyes | mouth |
|---|---|---|---|
| neutral | 0, 0 | `lid=0.3–0.45` hooded, bags | `smile=-0.15` closed |
| blink | +2 | `open=0` | as neutral |
| anger | **inner down** `bi=+20`, `bo=-10` | `pupil` small, `lid=0.5` | `part=20`, `smile=-0.6`: clenched teeth; flare the nostrils |
| smug | `bi=-4`, `bo=-14` | `lid=0.62`, `gx=0.5` side glance | `smile=0.8` closed, corner creases |
| joy | up | `happy=True` (closed arcs) | `part=40`, `smile=0.9`, `gums=0.6`: both rows of teeth |
| shock | **up** `bi=-22`, `bo=-18` | `wide=1`: big lilac discs, pinprick pupils | `jaw=110–130`, `pucker=0.2`; a sweat drop |
| grief | **inner up** `bi=-18`, `bo=+8` | `lid=0.6`, `gy=0.6` | `smile=-0.7` |
| fear | inner up, outer down | `wide=0.6`, pupils small | `part=14`, `pucker=0.4`, lower teeth |

"Worried" and "angry" are one flip of the inner brow apart: check every expression at final size on the cast sheet.

## Mouths
`mouth()` draws the lip rim, the dark interior, the tongue and **both rows of separate teeth**. `gums=` shows gum above the top row on a big grin. `gold=(2,)`, `missing=(4,)` pick teeth. `lip="#d9534a"` paints lips. Keep the moustache clear of the open mouth.

## Hands
`hand(pen, pose, skin, s)` draws a hand from a **traced sheet**, not from rules: the eight poses in `assets/hands_sheet.jpg` were drawn as pictures and turned into outlines, nails and crease lines (`scripts/cel/hands_data.py`), which the pen inks at its own weight at every size. The wrist is at (0, 0), the thumb on the −x side (`flip=True` mirrors it).

Hands were the weakest thing rule-drawn code produced; a traced drawing is as good as the drawing. **To fix or restyle a hand, do not edit coordinates**: `uv run scripts/hand_sheet.py hands.png` renders the current sheet, redraw it (by hand, in an editor, with an image model; keep the layout and the pale cuffs), then `uv run scripts/trace_hands.py redrawn.png` writes the new `hands_data.py`.

| pose | view | use it for |
|---|---|---|
| `open`, `spread` | back of the hand, fingers out | gestures, a hand on the chest, a hand flat on a table, shock |
| `relaxed` | back, fingers a little curled | arms that hang |
| `cup` | back, fingers curled over | a hat brim, a handkerchief, a tie knot |
| `palm` | palm towards us | "stop", a shrug |
| `fist`, `point` | curled fingers from the front, thumb across | a raised fist, a finger to the lips |
| `hold` | fingers wrapped round an edge that runs along the arm | a newspaper, a wallet, a bundle of notes, a tool |

Make hands **big**: on a lead, `s` around 1.9, so a hand is as large as the face. The far hand takes a skin one step deeper. `ring=True` adds a ring. For an insert, make the hand its own prop at `s=3` (the pen width is kept). Never leave a fist where a hand holds something: pick `hold` or `cup` and put the fingers on the object.

**A bare forearm runs into the hand without a seam.** `hand()` has no wrist edge: below the traced outline the skin runs on under the arm and fades out (`wrist=44`), its side lines thin out, and the faded strip is marked with `pen.seam(...)` so the puppet's light draws no shadow band across it. For rolled sleeves, short sleeves and other bare arms, give the forearm the hand's skin and an end about as wide as the wrist (≈ 62 × the hand's `s`), rounded and not outlined: `limb(pen, 0, 0, 0, L, w0, 62 * s, SKIN, round0=True, round1=True)` (`shorts/host/host.py`, `newsboy_fore`). Before this, hand and arm read as two stuck-together objects.

**The cuff is its own part.** Give each forearm a `cuff_l` / `cuff_r` part with a `z` just above the hand: the wrist then always comes out of the cuff, whatever angle the hand is at (`examples/eiffel`).

A hand attached to a forearm that hangs down needs `rot=180` so the fingers continue the arm.

## The rig
```python
p = Puppet("amos")
p.part("body", amos_body, (-380, -1030, 380, 10), z=0)                         # root: pivot at the feet
p.part("upper_l", amos_upper, (-100, -20, 100, 330), parent="body", at=(-262, -900), z=2)
p.part("fore_l",  amos_fore,  (-90, -20, 90, 300),  parent="upper_l", at=(0, 292), z=3)
p.part("hand_l",  hand_fn,    (-150, -260, 150, 40), parent="fore_l", at=(0, 276), z=4)
p.part("head", amos_head, (-320, -640, 320, 300), parent="body", at=(0, -966), z=6)
p.part("cap",  amos_cap,  (-280, -180, 280, 70),  parent="head", at=(0, -496), z=7)    # separate, so it can jump
```
- `box` = the part's local extents with room for every state (a head box must fit the dropped jaw).
- `at` = the pivot's position in the parent. `z` orders the parts; override per pose with `p.set("fore_l", z=8)` to bring an arm in front of the head.
- Limbs (`limb()`) are outlined on their two sides only, so a joint does not show a seam.
- Rotation is clockwise-positive: the screen-left arm lifts outward with a **positive** `rot`, the screen-right arm with a negative one.
- A puppet has to pass behind a desk and put its hands on it? Draw it twice around the set layer: `fr.puppet(p, …, skip=ARMS)`, the desk, `fr.puppet(p, …, only=ARMS)`.

## Checklist for the cast sheet (`build.py cast`)
- [ ] every lead reads from its silhouette alone; no two share one
- [ ] documented likeness anchors survive the exaggeration in the close-up
- [ ] one memorable feature each
- [ ] five expressions that are visibly different at thumbnail size
- [ ] line 3–5 px, with breaks and tapers
- [ ] individual skin and costume colours share the same warm light and cool shadow
- [ ] nails stop at the fingertips; one hand lit, one shaded
- [ ] archival references and uncertain costume or likeness details are recorded
