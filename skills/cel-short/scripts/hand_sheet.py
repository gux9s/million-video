# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["skia-python", "numpy"]
# ///
"""Render every hand pose on one sheet: the picture you look at, redraw and feed back to trace_hands.py.

    uv run hand_sheet.py hands.png

Redraw the sheet any way you like (by hand, in an editor, with an image model), keeping the layout: a blue panel,
one hand per cell, each on its pale cuff. Then `uv run trace_hands.py redrawn.png` turns it back into the engine's
vector hands (cel/hands_data.py), and every film drawn after that uses the new hands.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skia  # noqa: E402
from cel import Pen, caption_typeface, hand  # noqa: E402

POSES = ["open", "spread", "relaxed", "cup", "palm", "fist", "point", "hold"]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "hands.png"
    surf = skia.Surface(4 * 420, 2 * 560)
    c = surf.getCanvas()
    c.clear(skia.Color(84, 103, 146))
    font = skia.Font(caption_typeface(), 30)
    white = skia.Paint(AntiAlias=True, Color=skia.Color(240, 236, 228))
    for k, pose in enumerate(POSES):
        pen = Pen(c, seed="hands", line=4.0)
        pen.reseed(pose)
        with pen.at((k % 4) * 420 + 230, (k // 4) * 560 + 440):
            hand(pen, pose, "#ec8591", 1.7, ring=(pose == "open"), cuff="#ece6f4")
        c.drawString(pose, (k % 4) * 420 + 16, (k // 4) * 560 + 40, font, white)
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print("hand sheet ->", out)


if __name__ == "__main__":
    main()
