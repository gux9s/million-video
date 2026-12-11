# Voice, sounds, music

Sound is added last, to the finished picture, from the same timeline the picture was built on.

## Voice: the clock
Time the voice word by word **before** animating. Three ways to get `words.json` (`[{"w": word, "s": start, "e": end}, …]`):

| | Command | Notes |
|---|---|---|
| A. ElevenLabs | `python3 scripts/eleven.py voice script.txt .` | `voice.wav` + exact word timings in one call. `voices --search "dry storyteller"` lists voices. Cast the narrator for this story: dry and slightly amused suits the look. The raw take is slow (about 2.2 words/s, measured on a 188-word script even at `--speed 1.15`): run `python3 scripts/voice.py tighten . --target <seconds>` next. It closes the pauses, speeds the read up by at most 1.2× with the pitch kept, and rewrites `words.json` to match; `voice_raw.wav` keeps the original. |
| B. The user's recording | `uv run --with mlx-whisper python scripts/voice.py words voice.mp3 .` | Whisper word timestamps (`--with faster-whisper` off Apple Silicon). Also writes `script.txt` from the recording if there is none. |
| C. No voice / captions only | `python3 scripts/voice.py plan script.txt .` | Spreads the words by length at 3 words/s. For captions-only films this is final; otherwise rebuild after A or B. |

Then in `build.py`: `film.words(json.load(open("words.json")))` makes the caption chunks, and you cut shots and place snaps on word starts:
```python
W = json.load(open("words.json"))
def at(word, nth=0):                      # second the nth occurrence of a word starts
    return [w["s"] for w in W if w["w"].strip('.,!?"“”').lower() == word][nth]
```

## Events: one sound per thing that happens
Each shot lists its sounds as `(seconds into the shot, "what it sounds like")`:
```python
@film.shot("shock", 3.0, into="whip-r", sfx=[(0.45, "cartoon jaw drop boing with a timpani hit"),
                                              (1.25, "one careful footstep on creaky floorboards")])
```
- One effect per event, **on its impact frame** (the frame of the snap, not where the move starts).
- A whoosh on a whip (added automatically), a sting on a shock, a hit under an impact, a chime on a reveal, cloth and paper for hands, a bed for each location (`"night room tone, wind outside"` at 0.0: names with ambience / room tone / wind / rain / crowd become looping beds).
- About **8 sounds per 10 seconds**; `render` prints the count. Fewer feels empty, many more turns to mush under a voice.
- Leave at least one near-silence before the twist.

`render` (or `build.py meta`) writes `out/events.json` with every event in film time.

## Where the sounds come from
```bash
python3 scripts/eleven.py sfx out/events.json sfx/          # generates one sound per distinct name, cached in sfx/manifest.json
```
- **A pack the user uploaded**: put its files in `sfx/`. An event uses a file whose name shares a word with it (`whoosh_03.wav` for a whoosh, `paper_rustle.wav` for "paper slides across a desk"). Rename files or word the events to match.
- **No key, no pack**: `mix.py` synthesizes plain stand-ins (whoosh, hit, sting, chime, click, paper, step, room tone). Good for timing, not for publishing; it says so when it uses them.

## Music
```bash
python3 scripts/eleven.py music "wry old-time cartoon score: dusty upright piano, plucked bass, brushed snare, muted trumpet, 96 bpm, dry" music.mp3 --seconds <length + 4>
```
Describe mood, instruments and tempo for this story (banjo and washboard for a farm, harmonium and low strings for a courtroom); never name artists or songs. Not on the free plan. The user's own track works the same way. For a monetized TikTok, keep a record of the commercial rights to your music.

## The mix
```bash
uv run scripts/mix.py --video out/video.mp4 --events out/events.json \
    --voice voice.wav --sfx sfx/ --music music.mp3 --out final.mp4
```
Levels are measured, not guessed: the voice is compressed and on top; every effect peaks at −8 dB and a sustained one (a sting, a whoosh) is pulled down until its loudest moment sits 9 dB under the speech; beds sit 20 dB under it, music 18 dB under and ducked by the voice on top of that; loudness −14 LUFS with voice (−19 without). Flags: `--sfx-db`, `--under`, `--bed-under`, `--music-under`, `--lufs`. Listen once at full speed before handing over.

`eleven.py sfx` cuts the silence ElevenLabs leaves in front of a generated sound (up to a second), so a sound placed on a frame is heard on that frame. Trim the files of a sound pack the same way if they start late.

## Credits and spending
- Tell the user what you are about to generate (voice length, number of sounds, seconds of music) before the first ElevenLabs call in a project.
- ElevenLabs output on the free plan is non-commercial; a monetized channel needs a paid plan.

For TikTok delivery, follow [TIKTOK.md](../../million-story/TIKTOK.md): select music by mood, verified fresh regional evidence and usable rights. Local music is optional; in-app-only sounds stay out of the exported MP4. Check encoded true peak and integrated loudness before upload.
