"""Verify the project's TikTok profile; strict mode checks delivery and optional audio QC."""
import argparse
from fractions import Fraction
import json
import re
import subprocess
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video",type=Path)
    parser.add_argument("--strict",action="store_true")
    parser.add_argument("--audio-qc",action="store_true")
    args=parser.parse_args()
    path=args.video.resolve()
    try:
        data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(path)]))
    except (OSError,subprocess.CalledProcessError,ValueError) as e:
        raise SystemExit(f"Cannot probe export: {e}")
    streams=data["streams"]
    v=next((s for s in streams if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic")),{})
    a=next((s for s in streams if s["codec_type"]=="audio"),{})
    errors=[]
    for label,stream in [("Picture",v),("Container",data["format"])]:
        try:
            duration=float(stream["duration"])
            print(f"{label}: {duration:.3f}s")
            if not 61<=duration<=90: errors.append(f"{label} must run 61–90 seconds")
        except (ValueError,TypeError,KeyError): errors.append(f"{label} duration unavailable")
    if (v.get("width"),v.get("height"))!=(1080,1920): errors.append("Require native 1080x1920")
    if v.get("codec_name")!="h264" or "mp4" not in data["format"]["format_name"].split(","): errors.append("Require H.264 MP4")
    if a.get("codec_name")!="aac": errors.append("Require AAC final mix")
    if args.strict:
        try:
            if Fraction(v.get("avg_frame_rate","0"))!=30 or Fraction(v.get("r_frame_rate","0"))!=30: errors.append("Require 30fps delivery (verify frame timestamps for CFR)")
        except (ValueError,ZeroDivisionError): errors.append("Invalid frame rate")
        for field,expected in {"pix_fmt":"yuv420p","color_space":"bt709","color_primaries":"bt709","color_transfer":"bt709","color_range":"tv","profile":"High"}.items():
            if v.get(field)!=expected: errors.append(f"{field}: expected {expected}, found {v.get(field)}")
        if v.get("sample_aspect_ratio") not in ("1:1",None): errors.append("Require square pixels")
        if a.get("sample_rate")!="48000" or a.get("channels")!=2: errors.append("Require 48kHz stereo")
        try:
            if abs(float(v["duration"])-float(a["duration"]))>0.15: errors.append("Audio/video duration mismatch")
        except (KeyError,ValueError,TypeError): errors.append("Cannot verify audio/video duration")
    if args.audio_qc and a:
        p=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(path),"-map","0:a:0","-af","loudnorm=I=-14:TP=-1:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True)
        try:
            match=re.findall(r'\{\s*"input_i".*?\}',p.stderr,re.S)[-1]
            m=json.loads(match)
            loud,peak=float(m["input_i"]),float(m["input_tp"])
            print(f"Audio: {loud:.1f} LUFS, {peak:.1f} dBTP")
            if p.returncode or not -16<=loud<=-12: errors.append("Loudness outside project target -14 +/-2 LUFS")
            if peak> -1: errors.append("True peak exceeds -1 dBTP")
        except (IndexError,ValueError,KeyError): errors.append("Cannot measure final audio")
    if errors: raise SystemExit("\n".join(errors))
    print("TikTok project export profile OK (not a platform approval)")
if __name__=="__main__":main()
