# Building with `cel`

`scripts/cel/` is the engine: Python + Skia, nothing else. A film is one `build.py` that imports it.

```
project/
  script.txt  words.json  voice.wav          the story and its clock
  build.py                                   cast, sets, shots (copied from examples/telegram and rewritten)
  out/cast.jpg  out/sheet.jpg  out/stills/   review sheets
  out/shots/NN_name.mp4                      one file per shot (whips inside)
  out/video.mp4  out/events.json  out/captions.srt
  sfx/  music.mp3  final.mp4
```

```bash
uv run build.py cast | stills | contact [--every 0.5] | strip <shot> [--from s --to s --step s] | frame <seconds>
uv run build.py render [--half] [--only a,b] [--workers n] | qa | meta
```
The `# /// script` block at the top of `build.py` names its packages (skia-python, numpy); uv fetches them on first run. Without uv: any Python 3.10–3.13 with those two packages.
`build.py` finds the engine by itself (`_find_scripts`); set `CEL_SCRIPTS=${CLAUDE_SKILL_DIR}/scripts` if it cannot. Keep `if __name__ == "__main__": film.run()` at the bottom: `render` starts one process per shot.

## How a frame is made
1. `draw(fr)` for the shot poses the puppets and draws layers back to front through the camera.
2. Whip (if the frame is within 3 frames of a whipped cut).
3. `Finish` on the whole frame.
4. Captions on top.
Parts and set layers are drawn **once** per state into transparent layers (at the resolution the shot needs) and then only moved, so nothing shimmers. Random marks come from `pen.rng`, reseeded per part.

## pen — every mark (`cel/pen.py`)
Points are `(x, y)`; add a third truthy item for a sharp corner: `(x, y, 1)`. Lists of points are smoothed with a Catmull-Rom spline unless `smooth=False`.

| Call | What it draws |
|---|---|
| `pen.fill(pts, color, alpha, smooth, jitter, blend)` → path | flat hand-cut shape; the returned path is a region for textures or a clip |
| `pen.ink(pts, w, color, closed, taper, wobble, breaks)` | one pen line: variable width, tapered ends |
| `pen.shape(pts, color, w, breaks)` → path | fill + inked outline on the same edge |
| `pen.barbed(pts, color, depth, pitch, where)` → path | solid shape with a sawtooth edge (hair, beard, fur, grass) |
| `pen.ticks(region, n / density, length, w, angle, spread, color)` | short tapered strokes (stubble, pores, chips) |
| `pen.dots(region, density, r)` · `pen.stipple(cx, cy, rx, ry, n, color)` | pores, freckles · a cloud of specks (blush, rust) |
| `pen.dashes(region, row, pitch, length, w, angle, color)` | rows of short dashes (hair, wool, thatch); `angle` may be `fn(x, y)` |
| `pen.plaid(region, band, colors)` · `pen.stripes(region, gap, w, angle, color)` | cloth |
| `pen.planks(x, y, w, h, n, vertical, base)` · `pen.masonry(x, y, w, h, course, block, base)` · `pen.crack(x, y, angle, length)` | wood, stone, cracks |
| `pen.glow(x, y, r, color, alpha, blend)` · `pen.glint(x, y, r)` · `pen.gradient(x, y, w, h, top, bottom)` | halo · one glint · sky wash |
| `pen.text(s, x, y, size, color, rot)` | short lettering on props |
| `with pen.clip(region):` · `with pen.cutout(region):` | draw only inside · everywhere but inside |
| `with pen.at(x, y, rot, s, flip):` | move / turn / scale / mirror (keeps the pen width) |
| `with pen.warped(fn):` | bend everything drawn inside (`jaw_warp`) |
| `with pen.group(alpha, blend, blur):` | a translucent, blended or blurred group |
| `pen.two_tone(draw, dark, lit, light_polygon, name)` | the same art in two palettes with a hard edge |
| `pen.rng.u(a, b)`, `.n(sd)`, `.i(a, b)`, `.pick(seq)`, `.chance(p)` | the only randomness you may use |

Helpers: `rect(x, y, w, h)`, `ellipse(cx, cy, rx, ry, rot_deg, n, a0, a1)`, `mirror(pts)`, `lerp`, `clamp`, `mix(c1, c2, k)`, `darker(c, k)`, `lighter(c, k)`. Colours are `"#rrggbb"`. `INK`, `FINE`, `LILAC`, `GOLD`.

## features — faces and hands (`cel/features.py`)
`eye`, `brow`, `nose_wedge`, `nose_hook`, `nose_button`, `ear`, `mouth`, `jaw_warp`, `hand`, `limb`. See `cast.md`.

## rig — puppets (`cel/rig.py`)
```python
p = Puppet("name", line=4.0)
p.part(name, draw, box, parent=None, at=(0, 0), z=0)     # draw(pen, st) in local coords, (0, 0) = the pivot
p.set(name, rot=…, dx=…, dy=…, s=…, sx=…, sy=…, st={…}, hide=…, z=…)
p.reset()
prop(name, draw, box)                                     # a one-part puppet; its part is called "main"
grade(mul=(r, g, b), add=(r, g, b), flat="#hex", k=0..1)  # relight a finished drawing; k=1 is a silhouette
```
`st` is the drawing state passed to `draw` and the cache key: change it on twos (`fr.t2`), not every frame.

## stage — sets and camera (`cel/stage.py`)
```python
S = Set("name", bg="#hex")
@S.layer("wall", box=(x0, y0, x1, y1), depth=2.2)        # def wall(pen): ...
fr.camera(x, y, zoom=1, dolly=0, roll=0, shake=(dx, dy))
fr.clear(color) · fr.layers(S, "sky", "wall") · fr.layer(S.layers["wall"], blur=6, dx=…, dy=…, alpha=…, grade=…)
fr.puppet(p, x, y, depth=1, scale=1, flip=False, rot=0, grade=None, alpha=1, blur=0, only=None, skip=None)
with fr.on(depth, "name") as pen: …                      # per-frame vector drawing on a plane (smoke, glow, rain)
with fr.screen("name") as pen: …                         # in screen space, ignoring the camera
```
`fr.t`, `fr.t2`, `fr.u` (0..1), `fr.dur`, `fr.W`, `fr.H`.

## motion — time (`cel/motion.py`)
`ease(t, t0, t1, a, b, kind)` (`io`, `in`, `out`, `in3`, `out3`, `lin`) · `snap(t, t0, a, b, over, settle, antic, lead)` · `keys(t, [(t, v), …])` · `steps(t, [(t, name), …])` · `twos(t)` · `breathe(t, period, phase)` · `wiggle(t, period, seed)` · `blink(t, seed, every, dur)` · `shake(t, t0, amp, dur, seed)` · `pop(t, t0, amount, dur)` · `mixd(a, b, k)`.

## film — shots and outputs (`cel/film.py`)
```python
film = Film(out="out", size=(1080, 1920), fps=30, seed="title", finish=Finish(), caption=Caption(), whip=3)

@film.shot("name", seconds, into="whip", sfx=[(t, "what it sounds like"), …], cap_y=None, still=None)
def name(fr): ...

film.words(json.load(open("words.json")))        # captions from word timings (1–3 words, broken at punctuation)
film.captions([(t0, t1, "text"), …])             # or explicit chunks
film.cast(rows, palette={…})                     # the model sheet (see the example)
film.run()
```
Shot lengths come from the voice: cut on word starts from `words.json`. `sfx` names are prompts: they go to ElevenLabs as written, or pick a file from a pack by a shared word, or fall back to a synthesized stand-in (`sound.md`).

`Finish(grain=0.09, weave=0.7, flicker=0.012, bleed=0.10, paper=0.06, vignette=0.2, dust=0.12)`; `Caption(size=92, y=0.70, fill="#ffd21f", outline="#170b08", stroke=17, shadow=8)`. The caption font is Montserrat Black (Latin and Cyrillic); pass `font=` for another script.

## Speed
About 3 s of render per second of film at 1080×1920 on a 10-core Apple Silicon laptop (shots render in parallel); `--half` is about 3× faster. A shot is slow when a big drawing changes every frame: drive drawings from `fr.t2`, keep heavy texture inside cached parts and layers, not inside `fr.on`.

## When something looks wrong
| Symptom | Fix |
|---|---|
| a drawing shimmers between frames | a `random` or time-dependent value inside a part's `draw`; use `pen.rng` and pass state through `st` |
| a part is cut off | its `box` is too small for that state (dropped jaw, raised hat) |
| blurry close-up | the part was designed tiny: design leads at about 500 px head width |
| line too thick / too thin | `Puppet(line=…)`; scale drawings with `pen.at(s=…)`, not `pen.c.scale` |
| an arm in front of / behind the wrong thing | `p.set(part, z=…)`, or two passes with `only=` / `skip=` |
| a gap at the frame edge | QA prints the layer: widen its `box` or reduce the camera move |
| seams at shot joins | every shot must draw from frame 0 to its last frame; whips need 3 frames of real picture at both ends |

## Light, shadow and depth
```python
LUSTIG.lit(-0.75, -0.65)                         # light from up-left: a cool shadow band on every part's far edges
LUSTIG.lit(0.8, -0.55, rim=0.4)                  # from the right, with a thin warm edge on the lit side
fr.puppet(p, x, y, scale=s, light=None)          # this one draw flat (a silhouette, a reflection)
fr.shadow(p, x, y, foot=1114, scale=s)           # its shadow on the floor; foot = feet below the root pivot
fr.cast(p, x, y, dx=-90, dy=24, depth=1.5, scale=s)   # its shadow on the wall behind
fr.shafts([[(760, -200), (960, -200), (330, 1700), (130, 1700)]], alpha=0.2)   # a bar of light in the air
fr.layer(SET.layers["far"], blur=2.5)            # depth of field
```
The shadow band is computed per part from its own outline and follows the part as it turns; each direction (in 15-degree steps) is drawn once and cached.

## A room in perspective
`fr.camera3()` replaces `fr.camera()` in a shot and puts a real camera in the set. The world is the screen at rest plus depth: x right, y down, z into the picture; the actors stand on z = 0 and the resting camera is 1500 px in front of them. With default arguments the picture is unchanged, so a flat shot converts by swapping the call.
```python
fr.camera3(x=540, y=960, z=0, pan=0, tilt=0, zoom=1.0)   # where the camera is, how far it has gone in, where it looks (degrees)
fr.layer(SET.layers["wall"], depth=1.5)                   # flat layers keep working: a layer at depth d stands 1500*(d-1) behind the actors
fr.plane(SET.layers["ground"], O, U, V)                   # a layer on any plane: O = world point of its (0, 0), U / V = world vector per layer px
fr.puppet(p, x, y, scale=s)                               # puppets become cards that face the camera
fr.floor_shadow(p, x, y, foot=1114, floor=(O, U, V), scale=s, sun=(0.9, -0.4))   # its shadow on that floor, in perspective
```
A floor that runs from the back wall towards the camera, 2 world px per layer px: `O=(x_left, y_floor, z_wall), U=(2, 0, 0), V=(0, 0, -2)`. A side wall: `U=(0, 0, -2), V=(0, 2, 0)`. Draw the back wall first, then ceiling, floor and side walls; whatever is behind the camera is clipped, so the camera can fly past the actors to a window.

Keep one size of world per shot: a room has to be the right size for the puppets in it, so in wide shots bring the back wall nearer (`depth=1.3–1.5`) and stand the figures with their feet on the floor's y. `examples/eiffel` builds a hotel salon and a terrace this way (`salon_room`, `PAVING` in `art.py`).

`Film(..., whoosh=False)` keeps whip transitions silent.

## Limbs that bend, hands that hold
- A joint without a cut: the upper segment ends in a circle (`limb(..., round1=True, arc1=True)`), the lower one starts in the same circle (`limb(..., round0=True)`) and pivots on its centre. The outside of the bend is then one clean curve at every angle.
- Hands are traced drawings (`cast.md`): `uv run scripts/hand_sheet.py` shows them, `uv run scripts/trace_hands.py <redrawn sheet>` replaces them.
- `hand(pose="hold")` wraps four fingers round an edge (a newspaper, a wallet, a bundle); `hand(pose="cup")` curls them over a hat brim or a handkerchief. Use them instead of a fist whenever the hand holds something (`cast.md` has the table of poses).
- Where one part runs on into the next (a wrist into a forearm), mark the overlap with `pen.seam(points)` inside the part's drawing: the puppet's light then draws no shadow band along that edge. `hand()` already does this for its wrist.
- Every hand has a wrist behind it. Put the shirt cuff in its own part above the hand, and limit the wrist (`reach()` in `examples/eiffel` allows 55° either way): a turned hand then still comes out of its sleeve.

## A video file as a shot
`fr.clip(path, start=0.0, speed=1.0)` plays a video file as the shot's picture and returns False when the file is missing (`hybrid.md`). `uv run build.py plate <shot> [--at s]` writes that shot's frame without captions or finish to `out/plates/`.

## More in `examples/eiffel`
A 62-second TikTok story (fast-cut edit, `art.py` for the drawings, `build.py` for the shots, cut on `words.json`). It carries helpers worth copying: `reach()` (put a wrist where you want it: two-bone IK), `tip_hat()`, `walk()` (legs as parts under a body that faces us), heads with a `turn` value (features slide across the skull for a three-quarter view) and `shade()` (shadow patches painted on the form).

