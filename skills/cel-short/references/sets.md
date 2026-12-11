# Sets and props

Build the location the scene calls for — a courtroom, a ship, somebody's farm — new for every story.

## Layers and depth
World coordinates are the screen at rest: (0, 0) top-left, (1080, 1920) bottom-right. A set is a stack of layers, each **larger than the screen** (about 250 px of margin on every side, more for big moves) and each with a depth:

| Layer | Depth | Holds |
|---|---|---|
| sky | 6–10 | sky, moon and halo, far hills, clouds |
| back | 2–3 | the wall or the horizon line: windows, clocks, shelves, signs |
| floor / ground | 1.3–1.6 | planks running to a vanishing point, road, grass |
| (actors) | 0.9–1.1 | puppets are placed here with `fr.puppet(..., depth=…)` |
| mid | 1.0 | the desk, a fence, a counter: things actors stand behind |
| foreground | 0.5–0.7 | a door jamb, a lamp, a branch, a shoulder: dark, simple, near the edges |

```python
OFFICE = Set("office", bg=COBALT)

@OFFICE.layer("wall", box=(-260, -220, 1340, 2140), depth=2.2)
def wall(pen):
    pen.two_tone(wall_art, NIGHT, WARM, LIGHT, "wall")
```
A pan moves a layer by `pan / depth`; a dolly (`fr.camera(dolly=0.15)`) scales it by `depth / (depth − dolly)`, so near layers grow faster than far ones. That difference is the whole illusion: give every shot at least three depths.

Where two layers meet (wall and floor), let the farther one run on behind the nearer one, so the camera never opens a gap. The render prints a QA line when a covering layer stops short of the frame: clamp the camera or widen the layer.

A window is a hole: draw the wall inside `with pen.cutout(WINDOW):` and put the sky layer behind it.

## Put the location to work in the shot

[Paris background study](../assets/paris-set-study.jpg)

Start from an identifiable shape from the place and period. In the Eiffel example, the iron lattice and mansard roofline establish Paris. Use shaped clouds, a lighter distant skyline and a darker near row of roofs to separate the planes. Let the closest object frame the picture from an edge, away from the face and the object carrying the action.

Assign the strongest local colour to the part of the picture the viewer needs next. On the Paris terrace, zinc and stone sit in muted blue-grey and warm limestone while the rust-coloured tower, cream sale tag and blue suit keep their contrast. Tune the set swatches directly and compare them alongside faces and captions on the same frames. Check at phone size that the horizon still has depth and the foreground hasn't covered the story beat.

## Light and shadow as two palettes
Write the set's art once as `draw(pen, P)` taking a palette dict, then:
```python
NIGHT = dict(plaster="#3847a3", wood="#2b3990", trim="#1f2a70", ...)     # the same roles in shadow
WARM  = dict(plaster="#f2c39a", wood="#e07b56", trim="#b9523a", ...)     # ... and in the lamp light
LIGHT = [(400, 2140), (640, 560), (1340, 330), (1340, 2140)]             # hard-edged, diagonal

pen.two_tone(wall_art, NIGHT, WARM, LIGHT, "wall")
```
The art is drawn in the shadow palette everywhere and again in the lit palette inside the polygon, with the same seed, so every crack and seam lines up across the edge. Let the edge cut across things (a clock half in light, a face).

Recipes:
- **Night interior**: cobalt room, one warm patch from a lamp or a doorway, moon in the window.
- **Night exterior**: cobalt ground and sky, salmon light from windows or a fire, pale moon with a `pen.glow` halo.
- **Day exterior**: pale blue sky, warm lit walls, blue-violet cast shadows falling diagonally from roofs and posts.
- **Day interior**: cool room, a warm trapezoid on the floor and wall from one window.

Flickering or moving light (a lamp glow, firelight, lightning) is drawn per frame over the layers: `with fr.on(depth, "glow") as pen: pen.glow(x, y, r * (1 + 0.03 * wiggle(fr.t2, 0.7)), blend="screen")`.

## Surfaces
- `pen.planks(x, y, w, h, n, vertical, base)`: boards with seams, grain marks, knots. Floors: lines running to a vanishing point, as in the example's `floor`.
- `pen.masonry(x, y, w, h, course, block, base)`: stone or brick in courses with chips and branching cracks.
- Plaster: flat fill + sparse `pen.ticks` and `pen.dots` in `FINE` + two or three `pen.crack`.
- Fields, thatch, grass: `pen.dashes` with an angle function; hedges and treetops: `pen.barbed` shapes.
- Skies: `pen.gradient` is allowed for the sky only; stars are `pen.dots`.

## Props
If the script mentions a letter, a coin, a meal or an animal, **draw it**, in the same ink and flat colour, as its own `prop(name, draw, box)` so it can move. One glint per lamp, coin or blade. Lettering on props stays short (`pen.text`); a document that would spoil the twist is drawn as dashes.

Animals and vehicles are puppets too: body, head, legs or wheels as parts.

## Extras and crowds
One drawing each, same pen, fewer marks, a breathing bob and one of them doing something (`fr.puppet(extra, x, y + 3 * breathe(fr.t, 3.1, k), depth=1.6)`). Vary heads, hats and shoulders; three distinct extras repeated with flips and different colours read as a crowd.

## Checklist for every set
- [ ] at least three depths; the foreground is dark and simple
- [ ] two tones with a hard diagonal edge, one warm patch or one cast shadow
- [ ] small texture on every surface larger than a hand
- [ ] something that can move in the background (a pendulum, smoke, a flag, a curtain, a bird)
- [ ] the camera can push in 15 % and pan 100 px without a QA warning
