"""Word timings for a short: the clock every shot, gesture and caption is tied to.

  python voice.py plan  script.txt out_dir [--wps 3.0] [--beat-pause 0.25]
        -> out_dir/words.json estimated from the text (no audio). Lets you build and preview the animation
           before the narration exists; rebuild after `eleven.py voice` to lock it to the real voice.
  python voice.py words voice.mp3 out_dir [--lang en]
        -> out_dir/words.json from your own recording (Whisper word timestamps) + voice.wav (copy for mix.py)
           + script.txt (one sentence per line) if the folder has none — so "drop a recording in the folder" works
           without writing anything.

  python voice.py tighten out_dir [--target 60] [--pause 0.18] [--max-tempo 1.2]
        -> closes the pauses in out_dir/voice.wav and, with --target, speeds it up (pitch kept) towards that many
           seconds; words.json follows. A generated narrator reads at 2.2-2.6 words a second with half-second
           pauses; the format wants about 3. The untouched takes stay next to it as voice_raw.wav / words_raw.json,
           and every run starts from them, so you can try other numbers for free.

ElevenLabs narration (recommended): `python eleven.py voice script.txt out_dir` writes voice.wav + words.json directly.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import wave
from array import array


def plan_words(lines, wps=3.0, beat_pause=0.25, lead_in=0.2):
    """Estimate word timings: about 3 words/s with very little dead air, longer words take longer, pauses at punctuation."""
    t, out = lead_in, []
    base = 1.0 / wps
    for line in lines:
        for w in line.split():
            core = re.sub(r"[^\w']", "", w)
            dur = base * (0.65 + 0.07 * min(len(core), 12))
            out.append({"w": w, "s": round(t, 3), "e": round(t + dur * 0.92, 3)})
            t += dur
            if re.search(r"[,;:—]$", w):
                t += 0.18
            elif re.search(r"[.!?]$", w):
                t += 0.32
        t += beat_pause
    return out


def whisper_words(audio, lang=None):
    """Word timestamps: mlx-whisper on Apple Silicon, faster-whisper elsewhere."""
    try:
        import mlx_whisper  # type: ignore
        r = mlx_whisper.transcribe(audio, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", word_timestamps=True, language=lang)
        return [{"w": w["word"].strip(), "s": round(w["start"], 3), "e": round(w["end"], 3)} for s in r["segments"] for w in s.get("words", [])]
    except ImportError:
        from faster_whisper import WhisperModel  # type: ignore
        m = WhisperModel("small", compute_type="int8")
        segs, _ = m.transcribe(audio, word_timestamps=True, language=lang)
        return [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]


def tighten(out_dir, target=None, pause=0.18, keep=0.12, max_tempo=1.2, noise_db=-38.0):
    """Cut the dead air out of a narration and optionally speed it up, keeping words.json in step.
    A pause of d seconds becomes pause + keep * (d - pause): long pauses stay longer than short ones, so the
    rhythm of the read survives. The cut is made in the middle of the silence, with 4 ms fades at the splice."""
    wav, raw = os.path.join(out_dir, "voice.wav"), os.path.join(out_dir, "voice_raw.wav")
    wj, rawj = os.path.join(out_dir, "words.json"), os.path.join(out_dir, "words_raw.json")
    if not os.path.exists(raw):
        shutil.copy(wav, raw)
        shutil.copy(wj, rawj)
    words = json.load(open(rawj))
    with wave.open(raw) as w:
        sr, n = w.getframerate(), w.getnframes()
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise SystemExit("tighten needs the mono 16-bit voice.wav that eleven.py voice / voice.py words write")
        data = array("h", w.readframes(n))
    total = n / sr
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", f"silencedetect=noise={noise_db}dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [max(0.0, float(x)) for x in re.findall(r"silence_start: ([-\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([-\d.]+)", err)]
    if len(ends) < len(starts):
        ends.append(total)
    cuts = []                                                        # spans of the raw take that are removed
    for s0, e0 in zip(starts, ends):
        d = e0 - s0
        if s0 <= 0.01:                                               # before the first word
            a, b = 0.0, e0 - 0.04
        elif e0 >= total - 0.01:                                     # after the last one
            a, b = s0 + 0.10, total
        else:
            want = min(d, pause + keep * max(0.0, d - pause))
            a, b = s0 + want / 2, e0 - want / 2
        if b - a > 0.02:
            cuts.append((a, b))
    out, pos, fade = array("h"), 0, int(sr * 0.004)
    for a, b in cuts + [(total, total)]:
        seg = data[pos:int(a * sr)]
        k = min(fade, len(seg) // 2)
        for i in range(k):                                           # fade in and out of every kept piece
            seg[i] = int(seg[i] * i / k)
            seg[-1 - i] = int(seg[-1 - i] * i / k)
        out.extend(seg)
        pos = int(b * sr)
    cut_len = len(out) / sr
    tempo = 1.0 if not target else max(1.0, min(max_tempo, cut_len / target))
    tmp = os.path.join(out_dir, "voice_cut.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(out.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={tempo:.4f}", "-ar", str(sr), "-ac", "1", wav], check=True)
    os.remove(tmp)

    def at(t):
        return (t - sum(min(max(t - a, 0.0), b - a) for a, b in cuts)) / tempo

    new = [{"w": x["w"], "s": round(at(x["s"]), 3), "e": round(max(at(x["e"]), at(x["s"]) + 0.03), 3)} for x in words]
    with open(wj, "w") as f:
        json.dump(new, f, indent=0, ensure_ascii=False)
    length = cut_len / tempo
    print(f"raw {total:.1f}s -> pauses closed {cut_len:.1f}s -> tempo x{tempo:.3f} -> {length:.1f}s   "
          f"({len(new) / length:.2f} words/s, was {len(new) / total:.2f})")
    if target and length > target + 1.0:
        print(f"still {length - target:.1f}s over the target at the fastest allowed tempo: cut lines from the script, "
              f"or allow more with --max-tempo (past 1.25 a narrator starts to sound rushed)")
    return new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "words", "tighten"])
    ap.add_argument("src")
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--target", type=float, default=None)
    ap.add_argument("--pause", type=float, default=0.18)
    ap.add_argument("--max-tempo", type=float, default=1.2)
    ap.add_argument("--wps", type=float, default=3.0)
    ap.add_argument("--beat-pause", type=float, default=0.25)
    ap.add_argument("--lang", default=None)
    a = ap.parse_args()
    if a.cmd == "tighten":
        tighten(a.src, a.target, a.pause, max_tempo=a.max_tempo)
        return
    if not a.out_dir:
        ap.error("out_dir is required")
    os.makedirs(a.out_dir, exist_ok=True)
    if a.cmd == "plan":
        lines = [l.strip() for l in open(a.src) if l.strip()]
        words = plan_words(lines, a.wps, a.beat_pause)
    else:
        words = whisper_words(a.src, a.lang)
        wav = os.path.join(a.out_dir, "voice.wav")
        if os.path.abspath(a.src) != os.path.abspath(wav):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-ar", "48000", "-ac", "1", wav], check=True)
        sp = os.path.join(a.out_dir, "script.txt")
        if not os.path.exists(sp):
            text = " ".join(w["w"] for w in words)
            lines = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
            open(sp, "w").write("\n".join(lines) + "\n")
            print(f"script.txt written from the recording ({len(lines)} beats) — check the line breaks = beats")
    with open(os.path.join(a.out_dir, "words.json"), "w") as f:
        json.dump(words, f, indent=0, ensure_ascii=False)
    print(f"words: {len(words)}  duration ~{words[-1]['e'] if words else 0:.1f}s")


if __name__ == "__main__":
    main()
