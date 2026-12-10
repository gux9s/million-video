# Shots, camera and acting: every line does something on screen

## From script to shot list
Break the script into clauses. For each one fill in a row; if you cannot, rewrite the line.

| Clause | Subject | Expression | Body action | Framing | Camera |
|---|---|---|---|---|---|
| "He reads it twice." | Amos | reading → brows knit | eyes scan left to right, twice; the paper trembles | close-up, hands in frame | slow push-in |
| "Your wife knows everything." | Amos + Pell | shock / uh-oh | jaw and beard drop, cap jumps, hands fly up; Pell steps back | two-shot | punch-in + shake |

Rules of thumb for the format:
- **Build a variable rhythm.** Aim for 1–2 seconds per shot through exposition. Use a short insert for a surprising object and a 2–3 second hold for a readable action or payoff. Run `uv run build.py pace` to find long holds and suggested caption beats for a cut.
- **Cycle the framings**: close-up → wide → prop insert → reaction. Never two shots in a row with the same framing.
- **A second character reacting** in at least one shot out of four. The detail people catch on the second watch lives there.
- **Pull wide enough to see the hands** when the hands are doing the acting.
- **A fresh action about every second**, and movement in 95 %+ of frames (`render` measures it).
- At key moments the subject fills at least a third of the frame height.

## Time
Every shot is a function of time: `def shot(fr)` reads `fr.t` (seconds into the shot) and draws that frame. No state is carried between frames.

- `fr.t` — every frame: use it for the **camera**, breathing, drifting things.
- `fr.t2` — the same time held on twos (12 drawings a second): use it for **drawings** (expressions, poses, props), the way cels were shot.
- Tie times to the voice: `words.json` gives the second each word starts; put the snap on the word.

## The camera never stops
```python
fr.camera(540 + ease(t, 0, fr.dur, -24, 26), 960, dolly=ease(t, 0, fr.dur, 0, 0.11, "out"))        # drift + push into the set
fr.camera(540, 960, zoom=1.0 + 0.06 * snap(t, 0.45, 0, 1, over=0.5, settle=0.2), shake=shake(t, 0.45, 15, 0.4))   # punch-in on a reveal
```
| Move | Use it for |
|---|---|
| slow drift (x or y, 20–50 px over the shot) | every shot that has no other move |
| push-in (`dolly` 0→0.15, or `zoom` 1→1.08) | attention gathering; someone reading, thinking |
| pull-back | reveal of scale, the whole room, the crowd |
| orbit feel (pan + opposite foreground slide) | an establishing wide |
| punch-in (`snap` on zoom, 5–9 %) + `shake` | a reveal, an impact, the twist |
| tilt or pan across a set | following a walk, a look, a thrown object |

Keep the camera inside the set: the render warns when a layer leaves a gap.

**Between locations: a 6-frame whip** (`into="whip"`, `"whip-r"`, `"whip-u"`, `"whip-d"` or `"zoom"`), three frames out of one shot and three into the next, with a whoosh logged automatically. `into="cut"` only inside one location or for the very first shot. Whips live inside the shot files.

## Acting: snap, overshoot, settle
A pose change arrives **in one frame**, overshoots a little, then settles. `snap(t, t0, a, b, over, settle, antic)` is that curve.

```python
k = snap(fr.t2, t0, 0, 1, over=0.2, settle=0.36)       # 0 before t0, jumps past 1, settles on 1
e = mixd(E["read"], E["shock"], k)                      # the head drawings in between come for free
AMOS.set("head", rot=-7 * k, dy=-34 * k, s=pop(fr.t, t0, 0.07), st=e)
```
Give each emotion its own timing:

| Emotion | Recipe |
|---|---|
| **calm** | `rest()`: breathe (body `sy` ±0.6 %, head `dy` ±3), blink every 2–4 s, weight shifts every few seconds |
| **smug** | chin lifts (head `rot` away, `dy` up), head tilts, lids lower, a silent chuckle: shoulders bob 3 times at 6 Hz |
| **shock** | one-frame snap: head thrown back (`rot=-7`, `dy=-34`), jaw and beard drop with overshoot, eyes to discs, hands off whatever they held (`spread`), hat jumps, prop falls; then a quiver |
| **anger** | anticipation back (`antic=0.15`), head drives forward, brows down, fist up (`fist` pose above the shoulder), chest heaves (`sy` ±1.5 % at 2 Hz) |
| **grief** | slow, no snap: the head lowers first (`ease` over 0.8 s), **then** the shoulders drop (`ease` starting 0.4 s later), lids close halfway |
| **fear** | small fast tremble on twos (±3 px), pupils shrink, a step back with `antic` |
| **thinking / reading** | eyes scan on twos, brows knit slowly, one blink at the end of the thought |

- **Change the face every 0.3–0.8 s** while a character is on screen: a blink, a glance (`gx`), a brow, a twitch of the mouth.
- **Anticipation → action → follow-through** on every big move: `antic=` in `snap`, then the hat, the paper, the beard arrive late (start them 2–4 frames after the body).
- **Held props** sit between the hands; a hand-over travels from one hand to the other; a falling paper flutters (x sways, rotation swings, on twos).
- **A step** is a `snap` in x with a small hop in y and a body tilt, not a slide.
- **Keep something moving behind the lead**: smoke, water, birds, a flag, a pendulum, one person in the crowd.

## Check it frame by frame
`build.py strip <shot> --from 0.3 --to 1.1` tiles every second frame. Look for: the snap really lands in one frame; arms do not sweep through the body between two good poses; the whip has no blank or half-drawn frame; a caption never sits on a face or a hand.
