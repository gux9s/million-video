# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["skia-python", "numpy"]
# ///
"""Ten-second illustrated study of Franklin's reported kite experiment."""
from pathlib import Path
import skia
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
from cel import Film, Finish, Puppet, Set, ellipse, rect, snap

sys.path.insert(0, str(HERE.parent / "eiffel"))
import art as kylo

film = Film(out=str(HERE / "out" / "amber-storm"), seed="philadelphia-1752", whoosh=False, finish=Finish.vivid(seed="philadelphia-1752"))
INK, BLUE, CLOUD, LILAC = "#211a31", "#223b80", "#4965a3", "#b0c1e0"
GOLD, CREAM, SKIN, SHADE = "#f6bb56", "#f9e3b9", "#e7a282", "#b9666c"
HAIR, COAT, RED = "#c5b9ab", "#444d77", "#d3573d"
storm = Set("storm", bg=BLUE)
HAND = kylo.prop("franklin-hand", kylo.big_hand("#efaa88", "#ebd9b8", "#3e55a0"),
                 (-320, -460, 320, 520))


def poly(p, pts, c):
    p.shape(pts, c, w=5.0, smooth=False)


def line(p, pts, w=4, c=INK):
    p.ink(pts, w, c)


@storm.layer("sky", box=(-360, -400, 1440, 2260), depth=2)
def sky(p):
    night = skia.GradientShader.MakeLinear(
        [(240, 90), (640, 1530)],
        [skia.ColorSetRGB(*rgb) for rgb in [(109, 110, 173), (147, 125, 151), (218, 139, 69)]],
        [0, .46, 1])
    p.c.drawRect(skia.Rect.MakeLTRB(-360, -400, 1440, 2260), skia.Paint(Shader=night))
    # One advancing cloud front with a low trailing edge leaves clear sky around the kite.
    cloud = skia.Path()
    cloud.moveTo(-360, -400)
    cloud.lineTo(1440, -400)
    cloud.lineTo(1440, 240)
    cloud.cubicTo(1250, 279, 1150, 160, 1010, 211)
    cloud.cubicTo(927, 256, 856, 239, 798, 214)
    cloud.cubicTo(662, 336, 569, 293, 507, 285)
    cloud.cubicTo(390, 285, 340, 434, 178, 412)
    cloud.cubicTo(48, 390, -63, 512, -360, 540)
    cloud.close()
    p.fill(cloud, "#5a5a9e")
    # Distant brick rooftops and chimneys give the horizon scale.
    p.fill([(-360, 1580), (90, 1460), (277, 1532), (575, 1442), (887, 1510),
            (1270, 1420), (1440, 1470), (1440, 2260), (-360, 2260)], "#94778a")
    for x, y, w in [(-260, 1630, 540), (228, 1720, 360), (650, 1685, 460), (1070, 1650, 350)]:
        pts = [(x, y), (x+w*.48, y-110), (x+w*.7, y-63), (x+w*.7, y-122),
               (x+w*.77, y-122), (x+w*.77, y-50), (x+w, y), (x+w, 2260), (x, 2260)]
        p.fill(pts, "#583e51", smooth=False, jitter=0)
        for dx in (.32, .62):
            p.fill(rect(x+w*dx, y+64, 13, 30), "#f2b67b", smooth=False, jitter=0)


def shelter(p):
    # A cropped masonry doorway at frame left, open toward the weather.
    p.fill([(-200, -200), (93, -200), (93, 2180), (-200, 2180)], "#733818", smooth=False)
    p.fill([(93, -200), (119, -200), (119, 2180), (93, 2180)], "#d49341", smooth=False)
    for y in range(60, 2010, 150):
        line(p, [(-52, y), (90, y+2)], 3, "#583e51")


def gust(p, t):
    for i in range(9):
        x = (97 * i - t * (140 + i % 4 * 17)) % 1280 - 92
        y = (247 * i + t * (410 + i % 5 * 30)) % 1420 + 330
        line(p, [(x, y), (x - 24, y + 67)], 2, "#bba2b0")


def kite(p, x, y, s, t):
    with p.at(x, y, s=s, rot=-17 + 10 * math.sin(t * 11)):
        poly(p, [(0, -235), (-194, -4), (0, 221), (202, -4)], GOLD)
        poly(p, [(0, -235), (0, 221), (202, -4)], RED)
        line(p, [(0, -218), (0, 214)], 5)
        line(p, [(-178, -4), (182, -4)], 5)
        line(p, [(0, 220), (22, 288), (-39, 370), (8, 449)], 5, CREAM)
        for i in range(3):
            y1 = 282 + i * 58
            x1 = 27 * math.sin(i * 1.8 + t * 9)
            poly(p, [(x1 - 33, y1 - 13), (x1 + 29, y1 + 15), (x1 + 32, y1 - 18)], RED)


def franklin_head(p, state):
    recoil, gaze, smile, blink = (state[k] for k in ("recoil", "gaze", "smile", "blink"))
    jaw = kylo.jaw_warp(-232, -116, 95 * recoil)
    skin, chalk = "#f2a67f", "#e0d3bd"
    for side in (-1, 1):
        hair = [(side * 165, -376), (side * 266, -356), (side * 304, -242),
                (side * 300, -103), (side * 328, 15), (side * 285, 60),
                (side * 204, 39), (side * 188, -94)]
        p.shape(hair, "#c7b5a2", w=5, ink="#594855")
        for offset in (0, 28):
            line(p, [(side*(219+offset), -330), (side*(251+offset), -214),
                     (side*(242+offset), -92), (side*(265+offset), 7)], 3, "#927e7d")
        kylo.ear(p, side * 246, -228, 77, side, skin)
    skull = [(-142, -417), (-42, -459), (89, -451), (202, -395), (246, -307),
             (261, -167), (225, -69), (141, -7), (0, 20), (-136, -11), (-218, -77), (-255, -170), (-247, -310)]
    with p.warped(jaw):
        p.shape([(-161, -64), (-96, 37), (47, 68), (154, 26), (184, -63)], "#c47b79")
        with p.clip(p.fill(skull, skin)):
            p.fill([(49, -464), (179, -389), (192, -330), (184, -252), (226, -177),
                    (170, -78), (93, -23), (-40, 23), (318, 76), (330, -510)], "#b17f9e")
        p.ink(skull, closed=True, breaks=3)
        for side in (-1, 1):
            line(p, [(side * 77, -182), (side * 117, -147), (side * 125, -94)], 3, "#96545e")
        kylo.mouth(p, 5, -103, 87, smile=.33 + .56 * smile - .53 * recoil, part=19 * recoil,
                   jaw=88 * recoil, pucker=.16 * recoil, n=7, tooth_h=15, lip="#a95360")
    for side in (-1, 1):
        x = side * 96
        opening = max(.09, blink)
        ry = (29 + 10 * recoil) * opening
        p.shape(ellipse(x, -265, 36, ry), "#fff0ce", w=4, ink="#553d40")
        p.fill(ellipse(x + gaze*12, -265, 11, min(14, ry)), "#392d39", jitter=0)
        y = -330 - 30 * recoil + side * 11 * smile
        kylo.brow(p, x - 48, y + side * 6, x + 47, y - side * 6, thick=12, arch=8, color="#645461")
        p.ink(ellipse(x, -263, 65, 49), 4, "#634254", closed=True)
        p.ink(ellipse(x, -264, 60, 44, a0=201, a1=295), 2.5, GOLD)
    line(p, [(-34, -267), (0, -281), (34, -267)], 4, GOLD)
    kylo.nose_button(p, -3, -211, 49)
    for dy in (0, 17):
        line(p, [(-77, -391 + dy), (-16, -404 + dy), (55, -393 + dy)], 2.4, "#a86673")


def franklin_body(p, _):
    coat = [(-123, -128), (-438, -62), (-517, 81), (-560, 630), (-341, 822),
            (345, 822), (560, 626), (511, 85), (434, -62), (126, -128)]
    with p.clip(p.fill(coat, "#344ca0")):
        p.fill([(-550, 546), (-340, 661), (0, 640), (280, 488), (494, 41),
                (610, 58), (606, 891), (-559, 874)], "#21366e")
        p.ticks(rect(-548, 40, 1096, 750), n=18, w=2.1, angle=51, color="#747ba5", alpha=.74)
        p.shape([(-161, -98), (127, -96), (214, 583), (69, 813), (-236, 812)], "#b6793e")
        p.ticks(rect(-136, 158, 232, 586), n=8, w=2, angle=73, color="#763c48", alpha=.65)
        for y in range(120, 760, 117):
            p.shape(ellipse(41, y, 13, 12), GOLD, w=3)
            line(p, [(56, y + 3), (110, y - 10)], 3, "#733e50")
        for side in (-1, 1):
            p.shape([(side * 124, -119), (side * 246, -77), (side * 222, 209),
                     (side * 164, 330), (side * 100, 79)], "#526bc1", w=3)
            line(p, [(side * 350, 126), (side * 405, 238), (side * 429, 373)], 5, "#242139")
            line(p, [(side * 339, 472), (side * 440, 529)], 3, LILAC)
        p.shape([(-107, -121), (92, -125), (85, 1), (48, 71), (-17, 143),
                 (-63, 117), (-44, 44), (-96, 59)], CREAM, w=3)
        for i in range(5):
            line(p, [(-65 + i * 18, -37 + i * 11), (23, -10 + i * 14)], 2.2, "#ad8290")
    p.ink(coat, closed=True, breaks=4)


FRANKLIN = Puppet("franklin")
FRANKLIN.part("body", franklin_body, (-600, -150, 600, 850))
FRANKLIN.part("head", franklin_head, (-370, -511, 370, 190), parent="body", at=(0, -136), z=3)


def key(p, x, y, s, t):
    with p.at(x, y, s=s, rot=-13 + 13 * math.sin(t * 12)):
        poly(p, [(-19, -31), (22, -31), (22, 147), (54, 147), (54, 172),
                 (22, 172), (22, 191), (-18, 191)], GOLD)
        ring = skia.Path()
        ring.setFillType(skia.PathFillType.kEvenOdd)
        ring.addOval(skia.Rect.MakeLTRB(-64, -119, 64, -11))
        ring.addOval(skia.Rect.MakeLTRB(-31, -90, 31, -40))
        p.fill(ring, GOLD)
        for rx, ry in ((64, 54), (31, 25)):
            p.ink(ellipse(0, -65, rx, ry), 4, closed=True)
        line(p, [(-8, -8), (-7, 161)], 4, CREAM)
        p.ticks(rect(-16, 15, 33, 134), n=4, color="#a16952", angle=79, w=1.3, length=(3, 8))


def spark(p, x, y, phase):
    for i in range(5):
        a = i * 1.256
        r = 70 + phase * 110
        line(p, [(x, y), (x + math.cos(a) * r * .32, y + math.sin(a) * r * .44),
                 (x + math.cos(a + .2) * r, y + math.sin(a + .2) * r)], 6, "#fff0bc")


def scene(fr, mode):
    t = fr.t2
    fr.camera(540 + (fr.u - .5) * 46, 960, zoom=1 + .045 * fr.u)
    fr.layer(storm.layers["sky"])
    with fr.on(1, "foreground") as p:
        gust(p, t)
        if mode in ("kite", "sky"):
            x = 485 + 86 * math.sin(t * 7 + .2)
            line(p, [(x, 875), (535, 1190), (782, 2000)], 4, CREAM)
            kite(p, x, 710, 1.22 if mode == "kite" else .85, t)
        elif mode in ("key", "spark"):
            x = 495 + 32 * math.sin(t * 12)
            line(p, [(560, 15), (x, 760)], 7, CREAM)
            key(p, x, 844, 1.77, t)
            if mode == "spark":
                approach = min(1.0, t / .29)
                release = snap(t, .37, 0, 1, over=.10, settle=.2)
                hand_x = 1120 - 430 * approach + 370 * release
                HAND.set("main", st={"pose": "point"})
                fr.puppet(HAND, hand_x + 140, 1015, rot=-73, scale=.52)
                if .29 <= t < .52:
                    spark(p, x + 85, 945, (t - .29) * 5)
        else:
            shelter(p)
            recoil = snap(t, .14, 0, 1, over=.10, settle=.18) if mode == "reaction" else 0
            knowing = snap(t, .34, 0, 1, over=.11, settle=.21) if mode == "payoff" else 0
            size = 1.28 if mode == "reaction" else .93
            blink = .08 if .06 < t % 1.6 < .13 else 1.0
            FRANKLIN.reset()
            FRANKLIN.set("body", rot=-3.6 * recoil, dy=-13 * recoil)
            FRANKLIN.set("head", rot=-7 * recoil + 4 * knowing, dy=-18 * recoil,
                         st={"recoil": recoil, "gaze": -.72 if mode == "reaction" else .61,
                             "smile": knowing, "blink": blink})
            fr.puppet(FRANKLIN, 509 - 30 * recoil, 1160, scale=size)
            if mode == "payoff":
                key(p, 804, 1040, .66, t)


plan = [
    ("kite", .9, "A kite in a storm.", "whoosh"),
    ("portrait", 1.3, "Benjamin Franklin", ""),
    ("key", 1.0, "One metal key.", "metal clink"),
    ("sky", .8, None, "low thunder"),
    ("spark", 1.13, "Then a spark.", "sharp electrical click"),
    ("reaction", 1.37, "He saw it.", ""),
    ("key", 1.1, "Electric charge.", ""),
    ("payoff", 2.4, "Philadelphia, 1752.", "paper rustle"),
]
start = 0.0
captions = []
for i, (mode, duration, caption, sound) in enumerate(plan):
    cue = .30 if mode == "spark" else .10
    @film.shot(f"{i + 1:02d}-{mode}", duration, into="cut", cap_y=.72,
               sfx=[(cue, sound)] if sound else [])
    def shot(fr, mode=mode):
        scene(fr, mode)
    if caption:
        captions.append((start, start + duration, caption))
    start += duration
film.captions(captions)

if __name__ == "__main__":
    film.run()
