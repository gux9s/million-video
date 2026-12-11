# The look

Decoded from reference frames at full size and zoomed in. Check your own stills against this list, at 100 %.

## Ink
- **Clean, even, near-black.** About 3.5 px at 1080 wide for contours, 2 px for what is inside them (creases, folds, bags under eyes). Measured on the references; `Puppet(line=4)` and `pen.ink` give it by default. The rig and `pen.at(s=…)` keep the pen width at every scale: a close-up is not drawn with a marker.
- **Closed, confident outlines** with short tapered ends. A little pressure, almost no wobble, no gaps: the hand-made feeling comes from the drawing (uneven shapes, ticks, folds), not from a shaky line.
- **Selective interior lines.** Stubble as short dark-red ticks, pairs of lines on every knuckle, two or three fold lines wherever cloth pulls (armpit, elbow, button), a line across the brow.
- Colours: `#140c10` (`INK`) for the line, dark red `#4d140a` (`FINE`) or `#6a1f33` for stubble and the finest marks.

## Colour
Use the original `examples/eiffel` as the baseline for brightness, tonal separation and film texture. The light stays warm, the shadows cool and the ink readable on a small screen. Pick skin, hair and clothing colours per character and period within that lighting system. These are sample swatches from the original:

| | hex | where |
|---|---|---|
| skin | `#ec8591` | a sample warm skin midtone; choose the appropriate flat midtone for each person |
| blush | `#e2604c` | cheeks and noses, as a blotch with a speckled edge and pale flecks (`blush()`); the nose itself is a flat orange shape |
| cobalt | `#30467a` – `#39558f` | walls, floors and ceilings out of the sun |
| periwinkle | `#7b97c8` | shirts, zinc, pale blue things |
| peach | `#f6c58f` | wherever sunlight lands, as hard-edged bars and patches |
| hair | `#27408f` | a cool black hair swatch; use the actual hair colour as the starting point |
| accent | one or two | a brick red, a mustard, a plaid |

### Brighter palette for historical TikToks

Use the colour separation in the [ticket reference study](ticket-study.md). Its desk shots use amber and red in the light against deep blue shadows; the factory switches to brighter cyan and yellow where the machinery carries the action. Take the lighting logic into a period-appropriate palette.

For a supplied colour reference, sample the actual background from a matching setting. In the ticket study, the storefront at 7.13–7.55 s moves from violet-blue glass (#6d6ead) through muted mauve (#937d97) to amber (#da8b45), with plum shadows (#583e51). The Franklin example uses those colours for sky, horizon and rooftops. Sample a different setting for a different scene.

1. Choose a cool base, a warm light colour and one saturated story accent. Reserve the strongest colour for the character's key gesture or the object that changes the story. Amber on brass, vermilion on dyed cloth and cobalt in cool shadows are useful starting points.
2. Brighten the scene in the paint first. Lift face midtones while keeping makeup, eye whites and facial shadows distinct. Give textured shadows a clear hue and leave headroom for white paper and a brief glint. Keep background planes one step quieter than the subject.
3. For this standard, use `Film(..., finish=Finish.vivid(seed=...))`. The preset applies a small midtone lift and roughly 8% more saturation in the picture before captions. Keep the scene-specific palette as the main control. Use `Finish.classic()` to compare against older renders.
4. Before the full render, compare a wide, a face close-up and an evidence insert with the reference at phone size. Lower the local strength if warm skin turns orange, cobalt loses folds, or gold highlights merge with the yellow caption. Check the sky during playback for crawling speckles. Keep cheeks, cloth panels and open sky quiet.

- **Lock the scene palette before drawing** and put representative colours in `film.cast(..., palette=…)`. Keep scene colours coherent and give each character one readable costume accent.
- **Flat fills and a cool shadow band.** Use `puppet.lit` for the edges that turn away from the light and `grade` when the entire figure moves into shade. Keep the far hand a step deeper in the same skin palette. Check that the face, hair and cloth still hold texture in both light and shadow.
- Tint eye whites with the local light. Size the dark pupil so a side glance reads on a phone.
- Hair, brows and moustaches are solid shapes with dark tick strokes inside (`pen.dashes(..., color=INK)`); whiskers and beards get a barbed edge.

## Texture: work small
| Surface | Marks | Tool |
|---|---|---|
| skin | pores, ticks, freckles | `pen.dots`, `pen.ticks(length=(4, 8))` |
| stubble, chest hair | short bristles following the face | `pen.ticks(angle=fn)` |
| hair, fur, wool, knits | rows of short dashes | `pen.dashes` |
| patterned cloth | real plaid, stripes | `pen.plaid`, `pen.stripes` |
| stone, brick | courses, staggered joints, chips, branching cracks | `pen.masonry`, `pen.crack` |
| wood | plank seams, a few short grain marks, the odd knot | `pen.planks` |
| plaster | sparse ticks and dots, one or two cracks | `pen.ticks`, `pen.dots`, `pen.crack` |

Use these marks only where they describe a material or a change of plane. Leave open sky, skin and broad fabric panels clean. For distant clouds, draw an irregular silhouette with connected lobes and a wind direction. Keep the space behind the story object open. Anchor the horizon with smaller, lower-contrast shapes. Check furniture or shelter silhouettes at thumbnail size: a doorway needs a visible jamb or wall return; a bed needs a mattress seated on its frame.

## Light: two flat tones, hard edges
- Shadow and light are **two palettes of the same drawing** split by a hard, usually diagonal edge: `pen.two_tone(draw, DARK, LIT, light_polygon)`.
- **Night**: salmon or pink light against cobalt shadow, a pale moon with a soft halo (`pen.glow` — the only soft thing in the picture).
- **Day**: pale blue sky, warm lit surfaces, blue-violet shadows.
- **Indoors**: a single window, doorway or lamp throws one warm patch across a cool room.
- A character outside the light gets a cool `grade(mul=(0.80, 0.82, 1.0))`; against a bright doorway, a near-silhouette `grade(flat="#1a2466", k=0.85)`.
- One glint (`pen.glint`) per lamp, coin, blade, button.
- Behind a close-up, soften the set: `fr.layer(…, blur=6)`.

## Volume: flat drawings that sit in space
The references are flat drawings that look solid. Four things do it, and the engine has a call for each:

| What you see in the references | Call |
|---|---|
| a hard band of cool shadow along the edges of a figure that face away from the light: jaw, far arm, underside of a hand | `puppet.lit(dx, dy)` once per shot (the direction on screen towards the light); `rest()` in the example does it for you |
| a long shadow on the floor from everything that stands on it | `fr.shadow(puppet, x, y, foot=…, scale=…)` before the puppet |
| a figure's shadow on the wall close behind it | `fr.cast(puppet, x, y, dx=…, dy=…, depth=1.5)` before the puppet |
| light you can see in the air of a room | `fr.shafts([quad, quad], alpha=0.2)` after the actors |

Add depth of field to that: `blur=2.5` on the far layer and `blur=4` on anything in the foreground of a wide shot, `blur=5–7` on the whole set behind a close-up. Keep one light direction per location and use it for the set's light patches, the puppets and the shadows alike.

Sets can be real rooms: `fr.camera3()` with floors, side walls and ceilings on `fr.plane()` gives true perspective and a camera that travels (`build.md`). Heads can turn to three-quarters and legs can walk (`examples/eiffel`).

What this still does not give: a low or high camera angle on a whole body, a figure walking towards the lens, a body turning round. Those need new drawings per angle, or the hybrid route (`hybrid.md`).

## Proportions
- **Small heads on big bodies.** A lead's head is a fifth to a quarter of the figure. Shoulders are two to three heads wide, an arm is as thick as a neck, a hand is as large as a face. Slim characters keep the wide shoulders and get long legs.
- In a close-up the body still fills the bottom half of the frame: a wall of shirt or waistcoat under a face.
- Choose the balance between compact features and a readable eye shape from the person’s likeness. Keep a clear forehead, cheek or jaw shape so the face reads from its large forms.
- **Hands are drawn, not implied**: fingers of different lengths, a pale outlined nail on each, crease lines on the knuckles, a palm that narrows to a wrist. They come from a traced sheet of drawings, so they look drawn (`cast.md`). A hand that holds something has its fingers on the thing.
- Every character has a silhouette you could pick out from across the room and one feature you remember (see `cast.md`).

## Finish
Historical TikToks use `Finish.vivid()` with stable exposure, a mild vignette and clean colour fields. Grain, dust and paper overlays are off. Keep the original `Finish.classic()` for archival comparisons. Burn captions after the grade. Review a sky, face and dark costume at phone size in motion and in a paused frame.

## Captions
Yellow (`#f2d81c`) chunks of 1–3 words in a geometric bold (Futura Bold when the system has it, otherwise the bundled Montserrat Black), about 64 px at 1080 wide, with a thin ink outline and a small drop shadow, at `y = 0.70`, with steady scale during each cue. Use an explicit line break for a short two-line opening; move one shot's captions with `cap_y=` only to keep them off a face or a hand.

## The failures you will see first
| What you see | Cause |
|---|---|
| characters look like stickers | lines too thick: check `line=` and scaled drawings; or nothing inside the outline: add creases, folds, ticks |
| generic figures | bobble-head proportions: shrink the head, widen the shoulders, enlarge the hands |
| a face that looks modelled | a darker skin shade down one side: keep skin flat, use `blush()` |
| two characters get mixed up | same silhouette: change the head shape, the hat, the shoulders |
| a hand looks like a mitten | fingers not outlined one by one, no knuckle lines, nails filled dark |
| the whole drawing shimmers | something random is not seeded (use `pen.rng`, never `random`) |
| flat, empty surfaces | no small texture: add marks from the table above |
| mud | more than five colours, or soft gradients on characters |
