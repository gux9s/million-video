#!/usr/bin/env python3
"""MILLION shared shot plan, local 3D import, and deterministic FFmpeg assembly."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

FPS = 30
BEATS = {"hook", "setup", "escalation", "reveal", "payoff"}
ENGINES = {"skia", "three", "motion"}
ROOT = Path(__file__).resolve().parents[2]

def run(*args):
    subprocess.run([str(x) for x in args], check=True)

def probe(path):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))

def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def init(folder):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "shots").mkdir(exist_ok=True)
    p = folder / "manifest.json"
    if p.exists():
        raise ValueError(f"Will not overwrite {p}")
    write_json(p, {"title": "Replace with a specific story", "language": "en",
                   "fps": FPS, "captions": True, "words": "words.json",
                   "shots": [{"id": "hook", "start": 0, "end": 90, "engine": "skia",
                              "beat": "hook", "file": "shots/hook.mp4",
                              "continuity": "Describe subject, action and matching palette"}]})
    for name in ("script.txt", "FACTS.md"):
        (folder / name).touch(exist_ok=True)
    print(f"Created {p}; extend shots to 61–90s before checking.")

def local_path(folder, value):
    path = (folder / value).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise ValueError(f"Path outside project: {value}")
    return path

def validate(path, require_media=False):
    data = json.loads(path.read_text(encoding="utf-8"))
    folder = path.parent
    if data.get("fps") != FPS:
        raise ValueError("Manifest must use 30 fps")
    shots = data.get("shots", [])
    if not shots or shots[0].get("beat") != "hook" or shots[-1].get("beat") != "payoff":
        raise ValueError("Start with hook, end with payoff")
    end, ids, beats, warnings = 0, set(), set(), []
    for s in shots:
        a, b = s["start"], s["end"]
        if type(a) is not int or type(b) is not int or a != end or b <= a:
            raise ValueError(f"Shot {s.get('id')} has a gap, overlap or invalid frames")
        ident = s["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", ident) or ident in ids:
            raise ValueError(f"Invalid or duplicate shot id: {ident}")
        if s["engine"] not in ENGINES or s["beat"] not in BEATS or not s.get("continuity", "").strip():
            raise ValueError(f"Invalid engine, beat or continuity: {ident}")
        ids.add(ident); beats.add(s["beat"]); end = b
        if b-a > 150:
            warnings.append(f"{ident}: >5s; check for a new visual beat")
        clip = local_path(folder, s["file"])
        if require_media:
            meta = probe(clip)
            video = next((v for v in meta["streams"] if v["codec_type"] == "video"), None)
            if not video:
                raise ValueError(f"No video stream: {clip}")
            duration = float(video.get("duration") or meta["format"]["duration"])
            if duration + 0.04 < (b-a)/FPS:
                raise ValueError(f"Clip {ident} too short for shot")
    if not 61*FPS <= end <= 90*FPS:
        raise ValueError(f"Total {end/FPS:.2f}s outside 61–90s")
    if not BEATS.issubset(beats):
        raise ValueError("Missing story beat(s): " + ", ".join(sorted(BEATS - beats)))
    order = ["hook", "setup", "escalation", "reveal", "payoff"]
    if any(order.index(a["beat"]) > order.index(b["beat"]) for a,b in zip(shots, shots[1:])):
        warnings.append("Beat order is non-linear; check that it is intentional")
    if shots[0]["end"] > 90:
        warnings.append("Opening shot >3s; check the hook at phone size")
    if len({s["engine"] for s in shots}) == 1:
        warnings.append("Single renderer: valid fallback, not a hybrid picture")
    for w in warnings:
        print("WARN:", w)
    print(f"OK: {len(shots)} shots, {end/FPS:.2f}s")
    return data, end

def stamp(t):
    cs = max(0, round(t*100))
    return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"

def captions(words_path, out, duration):
    words = json.loads(words_path.read_text(encoding="utf-8"))
    groups, current = [], []
    previous_end = 0
    for word in words:
        a, b = float(word["s"]), float(word["e"])
        if not math.isfinite(a+b) or a < 0 or a < previous_end-0.03 or b <= a or b > duration+0.1:
            raise ValueError(f"Invalid word timing: {word}")
        previous_end = b
        w = str(word["w"]).strip()
        if not w:
            continue
        if current and (len(current) >= 5 or a-current[-1][2] > .25
                        or b-current[0][1] > 1.6
                        or sum(len(x[0])+1 for x in current)+len(w) > 32):
            groups.append(current); current = []
        current.append((w,a,b))
        if w.endswith((".", "!", "?")):
            groups.append(current); current = []
    if current: groups.append(current)
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,66,&H00FFFFFF,&H00FFFFFF,&H001A1321,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,110,180,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for g in groups:
        t = " ".join(x[0] for x in g).replace("\\", " ").replace("{","(").replace("}",")").replace("\n"," ")
        lines.append(f"Dialogue: 0,{stamp(g[0][1])},{stamp(min(duration,g[-1][2]))},Default,,0,0,0,,{t}")
    out.write_text(header+"\n".join(lines)+"\n", encoding="utf-8")

def assemble(path, audio, output):
    data, frames = validate(path, True)
    duration = frames/FPS
    audio, output = audio.resolve(), output.resolve()
    if output.exists():
        raise ValueError("Output exists; choose a new filename")
    meta = probe(audio)
    if not any(s["codec_type"] == "audio" for s in meta["streams"]):
        raise ValueError("Audio input has no audio stream")
    audio_duration = float(meta["format"]["duration"])
    if abs(audio_duration-duration) > 2:
        raise ValueError("Audio differs from picture by >2s; fix the timing/mix")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="million-") as tmp:
        tmp = Path(tmp)
        segments = []
        for i,s in enumerate(data["shots"]):
            target = tmp / f"{i:04d}.mp4"
            vf = "fps=30,scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
            run("ffmpeg","-v","error","-y","-i",local_path(path.parent,s["file"]),
                "-map","0:v:0","-an","-vf",vf,"-frames:v",s["end"]-s["start"],
                "-c:v","libx264","-preset","fast","-crf","17",target)
            segments.append(target.name)
        (tmp/"list.txt").write_text("".join(f"file '{x}'\n" for x in segments))
        picture = tmp/"picture.mp4"
        run("ffmpeg","-v","error","-y","-f","concat","-safe","1","-i",tmp/"list.txt","-c","copy",picture)
        cmd = ["ffmpeg","-v","error","-y","-i",str(picture),"-i",str(audio),"-map","0:v:0","-map","1:a:0"]
        if data.get("captions",True):
            captions(local_path(path.parent,data.get("words","words.json")),tmp/"captions.ass",duration)
            cmd += ["-vf","ass=captions.ass","-c:v","libx264","-preset","fast","-crf","17"]
        else:
            cmd += ["-c:v","copy"]
        staged = tmp/"final.mp4"
        cmd += ["-af","apad","-t",str(duration),"-c:a","aac","-b:a","192k","-movflags","+faststart",str(staged)]
        subprocess.run(cmd,cwd=tmp,check=True)
        run("python3",ROOT/"skills/cel-short/scripts/check_tiktok.py",staged)
        shutil.copyfile(staged, output)
    print(output)

def import3d(archive, dest):
    if dest.exists():
        raise ValueError("Destination exists; will not overwrite")
    if not dest.resolve().is_relative_to((ROOT/".million-local").resolve()):
        raise ValueError("Import under repository .million-local/ only")
    with zipfile.ZipFile(archive) as z:
        selected = []
        for item in z.infolist():
            parts = item.filename.replace("\\","/").split("/")
            if item.is_dir() or "templates" not in parts: continue
            idx = parts.index("templates")
            tail = parts[idx+1:]
            if not tail or tail[0] not in {"bridge","audio","scripts"}: continue
            if any(p in {"",".",".."} for p in tail) or item.file_size>5_000_000:
                raise ValueError("Unsafe template path/size")
            if tail[-1].endswith((".ts",".tsx",".py",".mjs",".md")):
                selected.append((item,tail))
        if not any(t==["bridge","Bridge.tsx"] for _,t in selected):
            raise ValueError("Missing bridge template")
        if sum(i.file_size for i,_ in selected)>20_000_000:
            raise ValueError("Template archive too large")
        dest.mkdir(parents=True)
        for item,tail in selected:
            out=dest.joinpath("src","videos",*tail) if tail[0]=="bridge" else dest.joinpath(*tail)
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(z.read(item))
    src=dest/"src"
    (src/"index.ts").write_text('import {registerRoot} from "remotion";\nimport {Root} from "./Root";\nregisterRoot(Root);\n')
    (src/"Root.tsx").write_text('import React from "react";\nimport {Composition} from "remotion";\nimport {BridgeShort, BRIDGE_FRAMES} from "./videos/bridge/Bridge";\nexport const Root=()=> <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920}/>;\n')
    (dest/"public").mkdir()
    write_json(dest/"package.json",{"name":"million-local-three","private":True,"scripts":{"studio":"remotion studio src/index.ts","render":"remotion render src/index.ts BridgeShort"}})
    (dest/"README.md").write_text("""# Local 3D template\nImported from your supplied Claude ZIP. The archive README identifies its code as MIT; preserve notices and verify original license before redistribution. This copy is local only.\n\nInstall compatible Node dependencies:\n\nnpm install react react-dom remotion @remotion/cli @remotion/three @react-three/fiber @react-three/postprocessing three postprocessing\n\nThe Remotion packages must share a version and React/Fiber must satisfy their peer dependencies. Download the CC0 Kenney model packs required by world.ts and put the listed GLB files in public/bridge/kenney/. They are absent from the source ZIP. Then npm run studio. For a new episode adapt the world, cast, artwork and story files. Render a shot with npx remotion render src/index.ts BridgeShort output.mp4 --frames=START-END (END inclusive). No automatic story conversion; test rendering locally.\n""")
    print(f"Imported {len(selected)} production files into {dest}; no reference reports copied.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("init"); p.add_argument("folder",type=Path)
    p=sub.add_parser("check"); p.add_argument("manifest",type=Path); p.add_argument("--media",action="store_true")
    p=sub.add_parser("assemble"); p.add_argument("manifest",type=Path); p.add_argument("--audio",type=Path,required=True); p.add_argument("--out",type=Path,required=True)
    p=sub.add_parser("import3d"); p.add_argument("archive",type=Path); p.add_argument("destination",type=Path)
    a=ap.parse_args()
    try:
        if a.cmd=="init": init(a.folder)
        elif a.cmd=="check": validate(a.manifest,a.media)
        elif a.cmd=="assemble": assemble(a.manifest,a.audio,a.out)
        else: import3d(a.archive,a.destination)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as e:
        ap.exit(1,f"ERROR: {e}\n")

if __name__=="__main__":
    main()
