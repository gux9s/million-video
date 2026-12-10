"""Check the mastered file against this plugin's TikTok delivery profile."""
import argparse
import json
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    path = parser.parse_args().video.resolve()
    try:
        raw = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_format", "-show_streams",
            "-of", "json", str(path),
        ])
    except FileNotFoundError:
        raise SystemExit("Install ffmpeg with ffprobe to inspect the export.")
    except subprocess.CalledProcessError:
        raise SystemExit("Could not read the export.")
    data = json.loads(raw)
    streams = data["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), {})
    errors = []
    for label, stream in [("Picture", video), ("Container", data["format"])]:
        try:
            duration = float(stream["duration"])
        except (ValueError, KeyError):
            errors.append(f"{label} duration unavailable")
            continue
        print(f"{label}: {duration:.3f} s")
        if not 61 <= duration <= 90:
            errors.append(f"{label} must run 61–90 seconds")
    if (video.get("width"), video.get("height")) != (1080, 1920):
        errors.append("Export the full-resolution 1080×1920 picture")
    if video.get("codec_name") != "h264" or "mp4" not in data["format"]["format_name"].split(","):
        errors.append("Export H.264 in an MP4 container")
    if not any(s.get("codec_name") == "aac" and s["codec_type"] == "audio" for s in streams):
        errors.append("Include the final AAC mix")
    if errors:
        raise SystemExit("\n".join(errors))
    print("TikTok export profile OK")


if __name__ == "__main__":
    main()
