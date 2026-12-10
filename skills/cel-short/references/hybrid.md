# The hybrid route: when the user wants the reference fidelity

For MILLION VIDEO use the new [five-shot APIMart profile](../../million-story/HYBRID.md) as the current default hybrid plan. The historical notes below describe the original three-shot experiment, not a limit for new episodes. Paid generation requires approval.

## What the references are
Frame by frame, the viral shorts show things a cut-out rig cannot do: the camera travels down a corridor and through a door in one move; a figure walks toward the lens out of a backlit doorway with rim light and its own cast shadow; faces turn in three-quarter view; paper stacks build in perspective. That is the signature of **generated stills animated by an image-to-video model**, not of code. Posts that say a prompt "draws the whole thing in code" describe the look accurately and the method inaccurately.

So there are two honest products:

| | Code-drawn (this skill) | Hybrid |
|---|---|---|
| Picture | flat cut-outs, limited animation, 2.5D camera | full animation, 3D camera, rich backgrounds |
| Cost | free | roughly $20–100 per finished minute in model fees, depending on model and retries (estimate from public per-second prices, Nov 2026 — check the live price sheets) |
| Control | every line is editable, renders are identical each time | a roll of the dice per shot; you keep the best take |
| Consistency | exact | has to be fought for (references, first/last frames) |
| Needs | Python, ffmpeg | an image model and an image-to-video model the user has access to |

This skill ships no generator and no API calls. What it does ship, and what was tested (with a stand-in clip): clean start frames out of any shot, and a shot that plays a video file when one is there and falls back to its drawing when it is not. The generating was tried once, by hand in a web app, for `examples/eiffel` (three shots, an image-to-video model given a plate as its start frame and the prompts in `hybrid/PROMPTS.md`): all three takes kept the flat inked look on the first try and added what the rig cannot do (a walk at the camera on real legs, a hat coming off, birds). One film is not a rule: look at every take frame by frame before it goes in.

**Mix the two.** A film does not have to be all one or the other. Keep the code-drawn film and generate only the shots code cannot do: a low or high angle on a whole body, a figure walking at the lens, a body turning round. For new MILLION episodes plan five eligible shots; the original Eiffel demonstration remains a three-shot historical example. See the current budget and 1080p API settings in HYBRID.md.

## The method
1. **Script, voice, shot list**: exactly as in this skill (steps 0–2 and the clause table in `acting.md`). The timeline, the captions and the sound stay in this pipeline.
2. **Lock the style with the code-drawn film.** Run `build.py cast`, and for each shot you want generated `uv run build.py plate <shot> --at <seconds>`: it writes `out/plates/<shot>.png`, that shot's frame without captions and without the film finish. The cast sheet and the plates are the user's own original style reference: characters, palette, line. Feed them to the model as start frames and as style and character references instead of somebody else's frames.
3. **Keyframes.** For each shot generate one still (and an end frame when the shot has a big move) with a prompt built from `hybrid-prompts.md`: the fixed style block + the shot's subject, expression, action, framing and light. Keep the same character reference images on every call.
4. **Motion.** Give each plate or keyframe to an image-to-video model as its first frame (and, where needed, a last frame) with a motion prompt: one action, one camera move, 2 s by default in MILLION (longer only for a necessary action and approved cost), sound off. End every prompt with the style block and the bans (no 3D render look, no photorealism, no new characters, no text, no cuts). Generate one take, look at it, regenerate only if the style drifted.
5. **Assemble.** Save each take next to `build.py` (e.g. `hybrid/<shot>.mp4`) and let the shot play it:
   ```python
   def sale(fr):
       if fr.clip(os.path.join(HERE, "hybrid", "sale.mp4"), start=0.3, speed=1.7):   # 4 s of take in a 2 s shot
           return
       ...the drawn version stays as the fallback...
   ```
   The cut, the whips, the film finish, the captions and the sound are the film's own, so a generated shot sits in it like any other. `uv run build.py render --only <shots>` re-renders just those. `examples/eiffel` has three shots wired this way and a `hybrid/PROMPTS.md` to copy.

**Where to generate.** Any image-to-video model that takes a start frame works. Check what the user already pays for before sending them to a new subscription: ElevenLabs paid plans include an Image & Video page in the app (several video models, the cost in credits is shown before each generation); its API needs a key with the Image & Video permission and, per its docs, a Pro plan.

## What goes wrong
- **Character drift**: the beard changes length, the tooth changes side. Use the same reference images every time; reject takes early.
- **The style softens** into generic "cartoon": restate the ink and colour block in every prompt; ban gradients and 3D shading.
- **Hands and text**: check every take frame by frame; keep readable text out of the picture and in the captions.
- **Real people**: the rule does not change. No living people; fictional stand-ins for recent events.
- **Platform labels**: stylized animation that nobody could mistake for reality does not need the "altered or synthetic" label, but re-check the platform's current rules (`publish.md`).
