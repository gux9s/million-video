"""Frame-accurate edit preview with a handful of held poses per shot."""
import math
import os
import subprocess
import tempfile
from pathlib import Path

import skia

from .film import raw_pixel_format
from .finish import Caption


def render_animatic(film, first=None, voice=None):
    """Review the cuts and caption timing at phone size before investing in a full render."""
    if not film.shots:
        raise ValueError("Add at least one shot before rendering the animatic")
    if first is not None and (not math.isfinite(first) or first <= 0):
        raise ValueError("--first needs a positive duration in seconds")
    if voice and not Path(voice).is_file():
        raise FileNotFoundError(voice)

    total_frames = film.start(len(film.shots))
    if first is not None:
        total_frames = min(total_frames, max(1, round(first * film.fps)))
    w, h = film.size
    scale = min(1.0, 360 / w, 640 / h)
    w, h = (max(2, round(side * scale / 2) * 2) for side in (w, h))
    surface = skia.Surface(w, h)
    canvas = surface.getCanvas()
    caption = film.caption or Caption()
    output = Path(film.out) / ("animatic.mp4" if first is None else "animatic-opening.mp4")
    output.parent.mkdir(parents=True, exist_ok=True)

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", raw_pixel_format(),
           "-s", f"{w}x{h}", "-framerate", str(film.fps), "-i", "-"]
    if voice:
        cmd.extend(["-i", str(voice), "-map", "0:v:0", "-map", "1:a:0", "-af", "apad", "-c:a", "aac",
                    "-t", f"{total_frames / film.fps:.9f}"])
    cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
    # Publish only a fully encoded preview. Keep any earlier successful version on disk.
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        draft = Path(temp) / "preview.mp4"
        with subprocess.Popen([*cmd, str(draft)], stdin=subprocess.PIPE) as encoder:
            try:
                global_frame = 0
                for index, shot in enumerate(film.shots):
                    if global_frame >= total_frames:
                        break
                    count = film.nframes(index)
                    # Keep holds free of smeared transition frames. Sample the opening,
                    # middle and late action on the same frame clock used in a final render.
                    poses = {0, count // 3, 2 * count // 3}
                    for local_frame in range(min(count, total_frames - global_frame)):
                        if local_frame in poses:
                            image = film.frame(index, local_frame, scale=scale, finish=False, captions=False)[2]
                        canvas.drawImageRect(image, skia.Rect.MakeWH(w, h))
                        t = global_frame / film.fps
                        for start, end, text in film.caps:
                            if start <= t < end:
                                caption.draw(canvas, text, t - start, w, h, shot.cap_y)
                                break
                        encoder.stdin.write(surface.makeImageSnapshot().tobytes())
                        global_frame += 1
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError("ffmpeg failed while encoding the animatic")
            except BaseException:
                encoder.kill()
                raise
        os.replace(draft, output)
    print(f"{output}  ({global_frame / film.fps:.2f} s, {w}×{h})")
    return output
