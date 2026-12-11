# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy"]
# ///
"""Sound comes last: put the voice, one sound per event and the music under the finished picture.

  uv run mix.py --video out/video.mp4 --events out/events.json --out final.mp4 \
        [--voice voice.wav] [--sfx sfx/] [--music music.mp3] [--sfx-db -8] [--music-under 18] [--lufs -14]

Where each event's sound comes from, in order:
  1. sfx/manifest.json written by `eleven.py sfx` (event name -> file);
  2. a file in the sfx folder whose name shares a word with the event ("whoosh_03.wav" for "whoosh"): this is how
     a sound pack the user uploaded is used;
  3. a simple synthesized stand-in (whoosh, hit, sting, chime, click, paper, step, room tone), so a film is never
     silent even without a key or a pack.
Every sound lands on its event's frame and stays under the voice: levels are set from measurements, not guesses.
A sound's peak goes to --sfx-db, and a sustained one (a sting, a whoosh) is pulled down further until its loudest
moment sits --under dB below the speech; beds sit --bed-under below it and music --music-under (and is ducked by
the voice on top of that). The mix is normalized to -14 LUFS.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
import wave

import numpy as np

SR = 48000
KINDS = [  # first match wins
    ("bed", ("ambience", "room tone", "wind", "rain", "crowd", "murmur", "crackl", "waves", "night")),
    ("whoosh", ("whoosh", "whip", "swish", "swoosh")),
    ("sting", ("sting", "stab", "gasp", "shock")),
    ("chime", ("chime", "ding", "bell", "reveal", "glint", "sparkle")),
    ("paper", ("paper", "rustle", "page", "letter", "torn", "tear")),
    ("step", ("step", "foot", "creak")),
    ("click", ("click", "tap", "tick", "key", "switch", "snap")),
    ("hit", ("hit", "thud", "slam", "impact", "boing", "drop", "land", "punch", "knock", "timpani", "bang", "stomp")),
]


def kind_of(name):
    low = name.lower()
    for kind, words in KINDS:
        if any(w in low for w in words):
            return kind
    return "hit"


def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(attack, 1e-4)) * np.exp(-t / decay)


def _lowpass(x, k):
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc)
        y[i] = acc
    return y


def synth(kind, seed=1):
    """Plain stand-in sounds. Good enough to judge timing; replace them with real ones for the final."""
    g = np.random.default_rng(seed)
    if kind == "whoosh":
        n = int(SR * 0.42)
        t = np.arange(n) / n
        x = _lowpass(g.normal(0, 1, n), 0.25) * np.sin(np.pi * t) ** 2 * (0.5 + 0.5 * np.sin(2 * np.pi * (2.0 * t)))
        return x * 0.9
    if kind == "sting":
        n = int(SR * 1.3)
        t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * t * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) for f in (98.0, 146.8, 155.6, 233.1))
        return x / 4 * _env(n, 0.012, 0.42)
    if kind == "chime":
        n = int(SR * 1.2)
        t = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318.5, 1.0), (1975.5, 0.5), (2637.0, 0.3), (3951.0, 0.12)))
        return x / 2 * _env(n, 0.002, 0.3)
    if kind == "click":
        n = int(SR * 0.07)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 2400 * t) * 0.6 + g.normal(0, 0.5, n)) * _env(n, 0.0005, 0.008)
    if kind == "paper":
        n = int(SR * 0.4)
        x = g.normal(0, 1, n) - _lowpass(g.normal(0, 1, n), 0.05)
        gate = (_lowpass(np.abs(g.normal(0, 1, n)), 0.004) > 0.78).astype(float)
        return x * _lowpass(gate, 0.02) * _env(n, 0.01, 0.16) * 1.6
    if kind == "step":
        n = int(SR * 0.22)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 82 * t) + _lowpass(g.normal(0, 1, n), 0.06) * 2) * _env(n, 0.003, 0.05)
    if kind == "bed":
        n = int(SR * 8.0)
        x = _lowpass(g.normal(0, 1, n), 0.012) * 6
        return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR)) * 0.35
    n = int(SR * 0.5)  # hit
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (58 + 70 * np.exp(-t / 0.03)) * t) + _lowpass(g.normal(0, 1, n), 0.2) * 0.8 * np.exp(-t / 0.02)) * _env(n, 0.001, 0.13)


def write_wav(path, x):
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.89, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return path


VOICE_FX = "acompressor=threshold=-18dB:ratio=3:attack=5:release=120"


def measure(path, af=None):
    """(peak dBFS, loudest 0.4 s RMS dB, overall RMS dB, speech-level RMS dB) of an audio file, after the filter `af`."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *(["-af", af] if af else []), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768.0
    if len(x) < 160:
        return -60.0, -60.0, -60.0, -60.0
    db = lambda v: 20 * np.log10(max(float(v), 1e-6))
    win = min(len(x), 6400)
    c = np.concatenate([[0.0], np.cumsum(x * x)])
    loud = np.sqrt(np.max(c[win:] - c[:-win]) / win) if len(x) > win else np.sqrt((x * x).mean())
    fr = x[:len(x) // 800 * 800].reshape(-1, 800)
    e = np.sqrt((fr * fr).mean(1))
    speech = np.sqrt((np.sort(e)[len(e) // 2:] ** 2).mean()) if len(e) > 4 else loud          # the louder half of 50 ms frames
    return db(np.abs(x).max()), db(loud), db(np.sqrt((x * x).mean())), db(speech)


def to_stereo(path):
    """Filter prefix that brings an input to 48 kHz stereo at an unchanged level. (ffmpeg's default mono-to-stereo
    upmix drops 3 dB, which would leave a mono voice 3 dB under stereo effects.)"""
    ch = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip()
    if ch == "1":
        return f"aresample={SR},pan=stereo|c0=c0|c1=c0"
    return f"aresample={SR},aformat=channel_layouts=stereo"


def find_sound(name, sfx_dir, manifest, tmp):
    if sfx_dir:
        if name in manifest and os.path.exists(os.path.join(sfx_dir, manifest[name])):
            return os.path.join(sfx_dir, manifest[name]), "generated"
        words = {w for w in re.findall(r"[a-z]{4,}", name.lower())} | {kind_of(name)}
        for fn in sorted(os.listdir(sfx_dir)):
            if fn.lower().endswith((".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aiff")) and words & set(re.findall(r"[a-z]{4,}", fn.lower())):
                return os.path.join(sfx_dir, fn), "pack"
    kind = kind_of(name)
    path = os.path.join(tmp, kind + ".wav")
    if not os.path.exists(path):
        write_wav(path, synth(kind, seed=len(kind)))
    return path, "synth"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", required=True)
    ap.add_argument("--events", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--sfx")
    ap.add_argument("--music")
    ap.add_argument("--sfx-db", type=float, default=-8.0, help="peak of every effect, dBFS before the final normalize")
    ap.add_argument("--under", type=float, default=9.0, help="an effect's loudest moment sits at least this far under the speech, dB")
    ap.add_argument("--bed-under", type=float, default=20.0, help="room tone and other beds: dB under the speech")
    ap.add_argument("--music-under", type=float, default=18.0, help="music: dB under the speech (the voice ducks it further)")
    ap.add_argument("--lufs", type=float, default=None)
    a = ap.parse_args()

    data = json.load(open(a.events))
    events, dur = data["events"], float(data["duration"])
    manifest = {}
    if a.sfx and os.path.exists(os.path.join(a.sfx, "manifest.json")):
        manifest = json.load(open(os.path.join(a.sfx, "manifest.json")))
    tmp = tempfile.mkdtemp(prefix="celmix_")
    inputs, fc, mix, used = ["-i", a.video], [], [], {"generated": 0, "pack": 0, "synth": 0}
    k = 1
    ref = measure(a.voice, VOICE_FX)[3] if a.voice else -23.0     # speech level AFTER its compressor: everything is set against it
    levels = {}
    if a.voice:
        inputs += ["-i", a.voice]
        fc.append(f"[{k}:a]{to_stereo(a.voice)},{VOICE_FX},asplit=2[vox][vsc]")
        mix.append("[vox]")
        k += 1
    # a bed (room tone, a street, the sea) belongs to its location: it plays until the next bed starts, or until an
    # event named "silence" (a cut to a place with no bed of its own), or to the end of the film
    stops = sorted(e["t"] for e in events if e["name"] == "silence" or kind_of(e["name"]) == "bed")
    events = [e for e in events if e["name"] != "silence"]
    for j, e in enumerate(events):
        path, src = find_sound(e["name"], a.sfx, manifest, tmp)
        used[src] += 1
        bed = kind_of(e["name"]) == "bed"
        stop = min([t for t in stops if t > e["t"] + 0.05] + [dur]) if bed else dur
        if path not in levels:
            levels[path] = measure(path)
        peak, loud, overall, _ = levels[path]
        gain = (ref - a.bed_under - overall) if bed else min(a.sfx_db - peak, ref - a.under - loud)
        ms = int(round(e["t"] * 1000))
        inputs += (["-stream_loop", "-1"] if bed else []) + ["-i", path]
        trim = f",atrim=duration={max(0.5, stop - e['t'] + 0.3):.3f},afade=t=in:d=0.3,afade=t=out:st={max(0.0, stop - e['t'] - 0.3):.3f}:d=0.6" if bed else ""
        fc.append(f"[{k}:a]{to_stereo(path)}{trim},volume={gain:.1f}dB,adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]")
        k += 1
    if a.music:
        inputs += ["-i", a.music]
        mgain = ref - a.music_under - measure(a.music)[2]
        fc.append(f"[{k}:a]{to_stereo(a.music)},volume={mgain:.1f}dB,atrim=duration={dur:.3f},"
                  f"afade=t=out:st={max(0.0, dur - 1.2):.3f}:d=1.2[mus]")
        if a.voice:
            fc.append("[mus][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck]")
            mix.append("[duck]")
        else:
            mix.append("[mus]")
        k += 1
    elif a.voice:
        fc.append("[vsc]anullsink")
    if not mix:
        raise SystemExit("nothing to mix: no events, voice or music")
    lufs = a.lufs if a.lufs is not None else (-14 if a.voice else -19)
    fc.append(f"anullsrc=r={SR}:cl=stereo,atrim=duration={dur:.3f}[sil]")
    fc.append(f"[sil]{''.join(mix)}amix=inputs={len(mix) + 1}:normalize=0:duration=first[pre]")
    # Pass 1: measure the mix. Pass 2: one constant gain to the target + a limiter. (Single-pass loudnorm rides the
    # level up in every pause, which would undo the balance set above.)
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *inputs, "-filter_complex", ";".join(fc) + ";[pre]ebur128[a]",
                            "-map", "[a]", "-t", f"{dur:.3f}", "-f", "null", "-"], capture_output=True, text=True).stderr
    got = re.findall(r"I:\s+(-?[\d.]+) LUFS", probe)
    if not got:
        raise SystemExit("could not measure the mix:\n" + probe[-800:])
    gain = lufs - float(got[-1])
    fc.append(f"[pre]volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.79:level=disabled,aresample=48000[a]")
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print(f"{a.out}: {len(events)} sounds ({used['generated']} generated, {used['pack']} from the pack, {used['synth']} synthesized stand-ins)"
          + (", voice" if a.voice else ", no voice") + (", music" if a.music else ", no music"))
    if used["synth"]:
        print("stand-in sounds are for timing only: run `eleven.py sfx` or drop a sound pack into the sfx folder for the final mix")
    det = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.out, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", det)
    print("loudness", m[-1] if m else "n/a", "LUFS")


if __name__ == "__main__":
    main()
