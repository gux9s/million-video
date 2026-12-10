# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["skia-python", "numpy"]
# ///
"""The 10-second test: "The Telegram".

Four shots (wide, prop insert, close-up, reaction with a second character), whips between them, captions.
Copy this file into a project and rewrite it for your story: new cast, new set, new palette.

    uv run build.py cast        # out/cast.jpg: the head drawings and the palette
    uv run build.py stills      # one still per shot + out/sheet.jpg
    uv run build.py render      # out/video.mp4 (silent picture)

The block at the top of this file tells uv which packages to fetch (skia-python, numpy): keep it when you copy the file.
"""
import glob
import json
import math
import os
import sys


def _find_scripts():
    here = os.path.dirname(os.path.abspath(__file__))
    home = os.path.expanduser("~/.claude/plugins")
    for c in [os.environ.get("CEL_SCRIPTS"), os.path.join(here, "..", "..", "scripts"),
              os.path.join(home, "marketplaces", "kylo-cel-shorts", "skills", "cel-short", "scripts"),
              *sorted(glob.glob(os.path.join(home, "cache", "kylo-cel-shorts", "*", "*", "skills", "cel-short", "scripts")))[::-1]]:
        if c and os.path.isdir(os.path.join(c, "cel")):
            return c
    raise SystemExit("cel engine not found: set CEL_SCRIPTS=<plugin>/skills/cel-short/scripts")


sys.path.insert(0, _find_scripts())
from cel import *  # noqa: E402

# ------------------------------------------------------------------ locked palette (5 story colours + ink)
COBALT, DEEP = "#2c3b96", "#1a2466"       # night and shadow
SKIN, SKIN_SH = "#f08a7e", "#d6563f"      # one warm skin for the whole cast + its cast-shadow shade
CREAM = "#f3e4c2"                          # the pale: paper, collars, lamp light
AMBER = "#f0a43a"                          # accent 1: the lamp and everything brass
TEAL = "#3d6b5c"                           # accent 2: cap and eyeshade

NIGHT = dict(plaster="#3847a3", wood="#2b3990", trim="#1f2a70", frame="#182058", paper="#8d9be0", brass="#6a76c4",
             floor="#263382", hole="#141a4d", face="#aab4ea")
WARM = dict(plaster="#f2c39a", wood="#e07b56", trim="#b9523a", frame="#9c3f2c", paper=CREAM, brass=AMBER,
            floor="#d9714d", hole="#5a2018", face=CREAM)

# ------------------------------------------------------------------ the set: a telegraph office at midnight
OFFICE = Set("office", bg=COBALT)
BOX = (-260, -220, 1340, 2140)
WINDOW = rect(130, 260, 400, 580)
LIGHT = [(400, 2140), (640, 560), (1340, 330), (1340, 2140)]      # one warm patch from the desk lamp, hard edges


@OFFICE.layer("sky", box=(-200, -40, 900, 1200), depth=8.0, cover=False)
def sky(pen):
    pen.fill(rect(-200, -40, 1100, 1240), DEEP, smooth=False, jitter=0)
    pen.dots(rect(-200, -40, 1100, 800), density=0.5, r=(1.0, 2.4), color="#c9d0f5", alpha=0.9)
    pen.glow(350, 430, 250, "#f6edd0", 0.5)
    pen.fill(ellipse(350, 430, 62), "#f6edd0", jitter=0.8)
    pen.fill(ellipse(332, 418, 12, 9), "#e3d6b4", jitter=0.4)
    pen.fill(ellipse(372, 452, 8, 6), "#e3d6b4", jitter=0.4)
    pen.fill([(-200, 800), (40, 740), (260, 770), (480, 720), (900, 780), (900, 1200, 1), (-200, 1200, 1)], "#111847")
    for x in (210, 560):                                             # telegraph poles on the hill
        pen.ink([(x, 800), (x + 4, 560)], 7, "#0c1238", taper=(0, 0))
        pen.ink([(x - 34, 600), (x + 40, 592)], 6, "#0c1238", taper=(0, 0))
    pen.ink([(-200, 640), (214, 598), (564, 592), (900, 640)], 2.2, "#0c1238", taper=(0, 0))


def wall_art(pen, P):
    x0, y0, x1, y1 = BOX
    with pen.cutout(WINDOW, smooth=False):
        pen.fill(rect(x0, y0, x1 - x0, 1060 - y0), P["plaster"], smooth=False, jitter=0)
        pen.crack(600, 60, 100, 190)
        pen.crack(1050, 700, 250, 120)
        pen.crack(40, 930, 20, 90)
        plaster = rect(x0, y0, x1 - x0, 1040 - y0)
        pen.ticks(plaster, density=0.3, length=(4, 9), w=1.8, angle=0, spread=180, color=FINE, alpha=0.5)
        pen.dots(plaster, density=0.5, color=FINE, alpha=0.4)
        pen.planks(x0, 1060, x1 - x0, 1100, n=14, base=P["wood"])
        for y, h in ((1034, 36), (1486, 42)):                        # dado rail and baseboard
            pen.fill(rect(x0, y, x1 - x0, h), P["trim"], smooth=False, jitter=0.5)
            pen.ink([(x0, y), (x1, y)], 3, taper=(0, 0))
            pen.ink([(x0, y + h), (x1, y + h)], 3, taper=(0, 0))
        pen.shape(rect(96, 226, 468, 648), P["frame"], smooth=False, breaks=0)
        pen.shape(rect(70, 858, 520, 32), P["frame"], smooth=False, breaks=0)
    for r in (rect(322, 260, 16, 580), rect(130, 542, 400, 16)):    # muntins cross the glass
        pen.fill(r, P["frame"], smooth=False, jitter=0.5)
    pen.ink(WINDOW, 3, closed=True, smooth=False, breaks=3)
    # wall clock, stopped on midnight
    pen.shape(rect(786, 520, 88, 170), P["wood"], smooth=False)
    pen.fill(rect(802, 548, 56, 124), P["hole"], smooth=False, jitter=0.5)
    pen.shape(ellipse(830, 430, 104), P["trim"])
    pen.shape(ellipse(830, 430, 80), P["face"], w=3)
    for k in range(12):
        a = math.radians(30 * k)
        pen.ink([(830 + 62 * math.sin(a), 430 - 62 * math.cos(a)), (830 + 72 * math.sin(a), 430 - 72 * math.cos(a))], 3.2, taper=(0, 0))
    pen.ink([(830, 432), (829, 372)], 5, taper=(0, 1))
    pen.ink([(831, 432), (833, 386)], 6.5, taper=(0, 1))
    # pigeonholes with message slips
    pen.shape(rect(650, 630, 370, 350), P["wood"], smooth=False)
    for r in range(3):
        for c in range(4):
            hx, hy = 664 + c * 88, 644 + r * 110
            pen.fill(rect(hx, hy, 76, 98), P["hole"], smooth=False, jitter=0.6)
            if (r * 4 + c) % 3 != 1:
                k = pen.rng.u(-8, 8)
                pen.fill([(hx + 10, hy + 98, 1), (hx + 14 + k, hy + 40, 1), (hx + 58 + k, hy + 34, 1), (hx + 64, hy + 98, 1)], P["paper"],
                         smooth=False, jitter=0.4)
    pen.ink([(1340, 120), (1100, 180), (980, 420), (1010, 628)], 3)        # the wire comes in through the wall


@OFFICE.layer("wall", box=BOX, depth=2.2)
def wall(pen):
    pen.two_tone(wall_art, NIGHT, WARM, LIGHT, "wall")


@OFFICE.layer("floor", box=(-260, 1500, 1340, 2140), depth=1.5, cover=False)
def floor(pen):
    def art(pen, P):
        pen.fill(rect(-260, 1500, 1600, 640), P["floor"], smooth=False, jitter=0)
        for x in range(-900, 2000, 170):                              # boards running towards a vanishing point
            pen.ink([(lerp(540, x, 0.38), 1500), (x, 2140)], 3, taper=(0.5, 0))
        for _ in range(16):
            x, y = pen.rng.u(-200, 1300), pen.rng.u(1540, 2100)
            pen.ink([(x, y), (x + pen.rng.u(30, 80), y + pen.rng.n(2))], 2.2, FINE, 0.6)
    pen.two_tone(art, NIGHT, WARM, [(400, 2140), (497, 1500), (1340, 1500), (1340, 2140)], "floor")
    pen.ink([(-260, 1502), (1340, 1502)], 3.5, taper=(0, 0))


@OFFICE.layer("desk", box=(400, 1090, 1340, 2140), depth=1.0, cover=False)
def desk(pen):
    pen.planks(440, 1424, 900, 716, n=5, vertical=False, base="#31409a")
    for dx in (0, 440):                                               # two drawers with brass pulls
        pen.ink(rect(490 + dx, 1500, 380, 190), 3, closed=True, smooth=False, breaks=2)
        pen.fill(ellipse(680 + dx, 1596, 17), AMBER, jitter=0.5)
        pen.ink(ellipse(680 + dx, 1596, 17), 3, closed=True, breaks=1)
        pen.glint(674 + dx, 1590, 7)
    top = [(524, 1296, 1), (1340, 1296, 1), (1340, 1424, 1), (440, 1424, 1)]
    with pen.clip(pen.fill(top, "#eda273", smooth=False, jitter=0.6)):
        pen.fill([(440, 1424, 1), (524, 1296, 1), (640, 1296, 1), (560, 1424, 1)], "#3a4aa8", smooth=False, jitter=0)   # shadow on the near corner
        for _ in range(9):
            x, y = pen.rng.u(600, 1300), pen.rng.u(1310, 1410)
            pen.ink([(x, y), (x + pen.rng.u(40, 110), y + pen.rng.n(2))], 2.2, FINE, 0.55)
    pen.ink(top, 4, closed=True, smooth=False, breaks=2)
    pen.fill(rect(440, 1424, 900, 26), "#232f85", smooth=False, jitter=0.5)
    pen.ink([(440, 1450), (1340, 1450)], 3, taper=(0.5, 0))
    # paper stack, ink bottle
    for k in range(4):
        pen.shape([(1010 + k * 5, 1378 - k * 7, 1), (1180 + k * 4, 1370 - k * 7, 1), (1196 + k * 3, 1404 - k * 7, 1), (1022 + k * 6, 1414 - k * 7, 1)],
                  CREAM, 3, smooth=False, breaks=1)
    with pen.at(-420, 10):
        pen.shape([(990, 1352), (990, 1310), (1004, 1298), (1004, 1282), (1030, 1282), (1030, 1298), (1044, 1310), (1044, 1352)], "#1c2466", 3.5)
        pen.glint(1002, 1318, 7, "#aab4ea")
    # telegraph key: wooden base, brass lever and knob
    with pen.at(20, 22):
        pen.shape([(566, 1368, 1), (760, 1362, 1), (772, 1392, 1), (556, 1398, 1)], "#b9523a", 3.5, smooth=False)
        pen.ink([(600, 1356), (690, 1332), (744, 1338)], 9, AMBER, taper=(0.2, 0.2))
        pen.ink([(600, 1356), (690, 1332), (744, 1338)], 3, taper=(0.4, 0.4), wobble=1.2)
        pen.shape(ellipse(748, 1326, 20, 12), "#1b1215", 3)
        pen.glint(668, 1334, 9)
    # the lamp
    pen.c.translate(70, 22)
    pen.shape(ellipse(906, 1322, 62, 18), AMBER, 3.5)
    pen.ink([(906, 1318), (904, 1262), (908, 1216)], 9, AMBER, taper=(0, 0))
    pen.ink([(900, 1318), (898, 1220)], 3)
    shade = [(806, 1222, 1), (838, 1132), (906, 1108), (974, 1132), (1006, 1222, 1)]
    with pen.clip(pen.fill(shade, AMBER)):
        pen.fill([(806, 1222, 1), (838, 1132), (880, 1112), (860, 1222, 1)], "#c9782a", jitter=0.5)
    pen.ink(shade, 4, closed=True, breaks=1)
    pen.glint(950, 1152, 13)


@OFFICE.layer("jamb", box=(-520, -320, 130, 2240), depth=0.55, cover=False)
def jamb(pen):
    pen.fill(rect(-520, -320, 600, 2560), "#0f153d", smooth=False, jitter=0)
    pen.fill([(80, -320, 1), (118, -320, 1), (104, 2240, 1), (80, 2240, 1)], "#0f153d", smooth=False, jitter=1.5)
    for y in (300, 1050, 1700):
        pen.ink([(-40, y), (40, y + 6)], 3, "#2c3b96", 0.6)


# the insert: desk top seen close
TABLE = Set("table", bg="#eda273")


@TABLE.layer("top", box=(-300, -300, 1380, 2220), depth=1.6)
def table_top(pen):
    def art(pen, P):
        pen.planks(-300, -300, 1680, 2520, n=5, vertical=False, base=P["wood"], grain=0.8, line=4)
    pen.two_tone(art, dict(wood="#31409a"), dict(wood="#eda273"), [(-300, 700), (1380, 180), (1380, 2220), (-300, 2220)], "table")


@TABLE.layer("key", box=(520, 120, 1380, 760), depth=1.3, cover=False)
def table_key(pen):
    pen.shape([(600, 520, 1), (1380, 470, 1), (1380, 640, 1), (570, 680, 1)], "#b9523a", 5, smooth=False)
    pen.ink([(700, 470), (980, 360), (1250, 372)], 30, AMBER, taper=(0.15, 0.15))
    pen.ink([(700, 470), (980, 360), (1250, 372)], 4.5, taper=(0.3, 0.3), wobble=2.5)
    pen.shape(ellipse(1262, 330, 74, 44), "#1b1215", 5)
    pen.shape(ellipse(712, 492, 30, 26), AMBER, 4)
    pen.glint(930, 372, 26)


# ------------------------------------------------------------------ cast
BEARD, COAT, TROUSER = "#1b1215", "#59456e", "#232b63"

AMOS_E = {   # big jaw, bigger beard, one gold tooth
    "neutral": dict(jaw=0, part=0, smile=-0.15, pucker=0, wide=0, open=1, lid=0.3, pupil=8, gx=0, gy=0, bi=0, bo=0, sweat=0),
    "read":    dict(jaw=0, part=0, smile=-0.3, pucker=0, wide=0, open=1, lid=0.5, pupil=8, gx=0, gy=0.75, bi=10, bo=-2, sweat=0),
    "shock":   dict(jaw=118, part=8, smile=-0.2, pucker=0.22, wide=1, open=1, lid=0.42, pupil=8, gx=0, gy=0, bi=-22, bo=-18, sweat=1),
    "blink":   dict(jaw=0, part=0, smile=-0.15, pucker=0, wide=0, open=0, lid=0.3, pupil=8, gx=0, gy=0, bi=2, bo=0, sweat=0),
    "anger":   dict(jaw=8, part=20, smile=-0.6, pucker=0, wide=0, open=1, lid=0.5, pupil=5.5, gx=0, gy=0, bi=22, bo=-10, sweat=0),
    "smug":    dict(jaw=0, part=0, smile=0.8, pucker=0, wide=0, open=1, lid=0.62, pupil=8, gx=0.5, gy=0, bi=-4, bo=-14, sweat=0),
}
PELL_E = {   # tall, narrow, a nose that enters the shot before he does
    "neutral": dict(jaw=0, part=0, smile=0.1, pucker=0, wide=0, open=1, lid=0.5, pupil=6, gx=0, gy=0.3, bi=0, bo=0),
    "uhoh":    dict(jaw=10, part=2, smile=-0.5, pucker=0.5, wide=0.55, open=1, lid=0.3, pupil=6, gx=-0.8, gy=0, bi=-14, bo=-8),
    "blink":   dict(jaw=0, part=0, smile=0.1, pucker=0, wide=0, open=0, lid=0.5, pupil=6, gx=0, gy=0.3, bi=0, bo=0),
    "anger":   dict(jaw=4, part=10, smile=-0.7, pucker=0, wide=0, open=1, lid=0.55, pupil=4.5, gx=0, gy=0, bi=14, bo=-8),
    "smug":    dict(jaw=0, part=0, smile=0.9, pucker=0, wide=0, open=1, lid=0.68, pupil=6, gx=0.6, gy=0.1, bi=-6, bo=-12),
}


def amos_head(pen, e):
    jw = jaw_warp(-390, -208, e["jaw"])
    ear(pen, -214, -372, 104, -1, SKIN)
    ear(pen, 214, -372, 104, 1, SKIN)
    skull = [(-150, -560), (0, -596), (150, -560), (205, -470), (226, -372), (262, -246), (240, -128), (150, -40), (0, -10), (-150, -40),
             (-240, -128), (-262, -246), (-226, -372), (-205, -470)]
    with pen.warped(jw):
        with pen.clip(pen.fill(skull, SKIN)):
            pen.fill([(-280, -600, 1), (-176, -600, 1), (-196, -430), (-172, -300), (-214, -180), (-300, -180, 1)], SKIN_SH, jitter=1.0)
            pen.stipple(-146, -318, 60, 40, 80, color="#e2502e", alpha=0.75)
            pen.stipple(150, -318, 60, 40, 80, color="#e2502e", alpha=0.75)
            pen.dots([(-200, -330), (200, -330), (220, -240), (-220, -240)], density=1.4, color=FINE, alpha=0.55)
        pen.ink(skull, closed=True, breaks=2)
        pen.ink([(-76, -292), (-112, -262), (-124, -224)], pen.line * 0.8, taper=(0.6, 1.4))     # folds from nose to jowl
        pen.ink([(76, -292), (112, -262), (124, -224)], pen.line * 0.8, taper=(0.6, 1.4))
    nose_wedge(pen, 0, -398, -284, 66, "#e2603c")
    for sx in (-1, 1):
        eye(pen, sx * 62, -392, 29, 19, open=e["open"], lid=e["lid"], wide=e["wide"], pupil=e["pupil"], gaze=(e["gx"] * sx, e["gy"]),
            skin=SKIN, bags=2, flip=sx < 0)
        by = -436 - 12 * e["wide"]
        brow(pen, sx * 22, by + e["bi"], sx * 112, by - 4 + e["bo"], thick=21, arch=7)
    beard = [(-230, -322), (-280, -200), (-254, -60), (-150, 62), (0, 114), (150, 62), (254, -60), (280, -200), (230, -322), (176, -296),
             (124, -266), (96, -208), (78, -164), (0, -150), (-78, -164), (-96, -208), (-124, -266), (-176, -296)]
    with pen.warped(jw):
        b = pen.barbed(beard, BEARD, depth=14, pitch=11)
        pen.dashes(b, row=15, pitch=16, length=(9, 17), w=1.9, angle=lambda x, y: 90 + x * 0.07, color="#5d63b4", alpha=0.9)
    mouth(pen, 0, -208, 64, smile=e["smile"], part=e["part"], jaw=e["jaw"], pucker=e["pucker"], gold=(2,), n=7)
    mo = pen.barbed([(-130, -258), (-62, -284), (0, -272), (62, -284), (130, -258), (142, -216), (72, -234), (0, -240), (-72, -234), (-142, -216)],
                    BEARD, depth=11, pitch=10, where=lambda x, y: 1.0 if y > -246 else 0.0)
    pen.dashes(mo, row=12, pitch=14, length=(8, 13), w=1.9, angle=lambda x, y: 90 + x * 0.4, color="#5d63b4", alpha=0.9)
    if e["sweat"] > 0.5:
        pen.shape([(-176, -470), (-166, -446), (-176, -432), (-186, -446)], "#dfe6ff", 2.6, breaks=0)


def amos_cap(pen, st):
    crown = pen.shape([(-224, 8), (-204, -100), (-92, -152), (60, -160), (190, -118), (228, 0), (120, -20), (0, -28), (-120, -20)], TEAL)
    pen.dashes(crown, row=19, pitch=24, length=(8, 14), w=2.3, angle=18, color="#22402f", alpha=0.85)
    pen.shape([(-238, 14), (-120, -20), (0, -28), (120, -20), (252, 22), (264, 50), (120, 26), (0, 16), (-120, 24), (-252, 48)], "#2c5042")
    pen.fill(ellipse(4, -150, 16, 9), "#2c5042", jitter=0.4)


def amos_body(pen, st):
    for sx in (-1, 1):                                               # legs and boots
        limb(pen, sx * 150, -350, sx * 156, -70, 200, 170, TROUSER)
        pen.shape([(sx * 76, -84), (sx * 240, -84), (sx * 274, -34), (sx * 268, 0, 1), (sx * 70, 0, 1)], "#1b1215")
    pen.shape([(-92, -1010), (92, -1010), (112, -930), (-112, -930)], SKIN_SH, breaks=0)
    coat = [(-300, -930), (-150, -986), (0, -996), (150, -986), (300, -930), (336, -760), (346, -560), (320, -326), (0, -306), (-320, -326),
            (-346, -560), (-336, -760)]
    cp = pen.fill(coat, COAT)
    with pen.clip(cp):
        pen.fill([(-400, -1000, 1), (-150, -1000, 1), (-196, -640), (-150, -300, 1), (-400, -300, 1)], darker(COAT, 0.32), jitter=1.2)
        pen.dashes(cp, row=26, pitch=30, length=(9, 16), w=2.4, angle=96, color=darker(COAT, 0.5), alpha=0.8)
        pen.fill([(-70, -1000, 1), (70, -1000, 1), (0, -850)], CREAM, jitter=0.6)                # shirt at the collar
    pen.ink(coat, closed=True, breaks=3)
    pen.ink([(-70, -990), (0, -850), (6, -320)], taper=(0.6, 0.3))
    pen.ink([(70, -990), (0, -850)], taper=(0.6, 0.3))
    for y in (-760, -620, -480):
        pen.fill(ellipse(34, y, 15), AMBER, jitter=0.5)
        pen.ink(ellipse(34, y, 15), 3, closed=True, breaks=1)
        pen.glint(29, y - 5, 6)


def amos_upper(pen, st):
    p = limb(pen, 0, 0, 0, 300, 168, 132, COAT)
    pen.dashes(p, row=26, pitch=30, length=(9, 16), w=2.4, angle=92, color=darker(COAT, 0.5), alpha=0.8)


def amos_fore(pen, st):
    p = limb(pen, 0, 0, 0, 262, 132, 104, COAT, folds=2)
    pen.dashes(p, row=26, pitch=30, length=(9, 16), w=2.4, angle=92, color=darker(COAT, 0.5), alpha=0.8)
    pen.shape([(-56, 244, 1), (56, 244, 1), (52, 286, 1), (-52, 286, 1)], CREAM, smooth=False, breaks=1)


def make_amos():
    p = Puppet("amos")
    p.part("body", amos_body, (-380, -1030, 380, 10), z=0)
    for side, sx, skin in (("l", -1, mix(SKIN, SKIN_SH, 0.55)), ("r", 1, SKIN)):
        p.part("upper_" + side, amos_upper, (-100, -20, 100, 330), parent="body", at=(sx * 262, -900), z=2)
        p.part("fore_" + side, amos_fore, (-90, -20, 90, 300), parent="upper_" + side, at=(0, 292), z=3)
        p.part("hand_" + side, lambda pen, st, skin=skin, sx=sx: hand(pen, st.get("pose", "relaxed"), skin, 1.25, flip=sx > 0),
               (-150, -260, 150, 40), parent="fore_" + side, at=(0, 276), z=4)
    p.part("head", amos_head, (-320, -640, 320, 300), parent="body", at=(0, -966), z=6)
    p.part("cap", amos_cap, (-280, -180, 280, 70), parent="head", at=(0, -496), z=7)
    return p


VEST, SHIRT = "#2a2140", "#e9e3f5"


def pell_head(pen, e):
    jw = jaw_warp(-250, -122, e["jaw"])
    ear(pen, -146, -330, 116, -1, SKIN)
    ear(pen, 146, -330, 116, 1, SKIN)
    skull = [(-94, -566), (0, -604), (94, -566), (140, -452), (152, -330), (136, -200), (96, -84), (42, -22), (0, -10), (-42, -22), (-96, -84),
             (-136, -200), (-152, -330), (-140, -452)]
    with pen.warped(jw):
        with pen.clip(pen.fill(skull, SKIN)):
            pen.fill([(-200, -620, 1), (-112, -620, 1), (-124, -430), (-108, -260), (-84, -120), (-60, -40), (-70, 20, 1), (-200, 20, 1)], SKIN_SH, jitter=1.0)
            pen.stipple(36, -224, 30, 22, 46, color="#e2502e", alpha=0.7)
            pen.ticks([(-120, -150), (120, -150), (60, -20), (-60, -20)], density=7, length=(4, 8), w=1.7, angle=92, color=FINE, alpha=0.7)
        pen.ink(skull, closed=True, breaks=2)
        pen.ink([(-44, -172), (-74, -140), (-78, -100)], pen.line * 0.7, taper=(0.5, 1.4))
        pen.ink([(52, -172), (80, -140), (82, -100)], pen.line * 0.7, taper=(0.5, 1.4))
    for sx in (-1, 1):                                               # side tufts, bald on top
        tuft = pen.barbed([(sx * 132, -500), (sx * 176, -440), (sx * 184, -360), (sx * 150, -372), (sx * 142, -430)], "#2a1b22", depth=10, pitch=9)
        pen.dashes(tuft, row=13, pitch=14, length=(6, 10), w=2, angle=100, color="#6b5f9a", alpha=0.8)
    for sx in (-1, 1):
        eye(pen, sx * 54, -344, 23, 16, open=e["open"], lid=e["lid"], wide=e["wide"], pupil=e["pupil"], gaze=(e["gx"], e["gy"]), skin=SKIN,
            bags=1, flip=sx < 0, crease=False)
        brow(pen, sx * 22, -404 + e["bi"], sx * 92, -412 + e["bo"], thick=9, arch=9, barbs=False)
        pen.fill(ellipse(sx * 54, -344, 46), "#c9d0f5", alpha=0.22, jitter=0)                  # spectacle lenses
        pen.ink(ellipse(sx * 54, -344, 46), 4.5, closed=True, breaks=1, wobble=0.3)
        pen.ink([(sx * 100, -350), (sx * 146, -362)], 3.5)
    pen.ink([(-9, -352), (0, -360), (9, -352)], 4)
    pen.fill([(4, -330, 1), (40, -236), (74, -196), (20, -188)], "#e2603c", jitter=0.8)        # the nose, as a darker shape
    nose_hook(pen, 2, -352, -196, 74, side=1)
    mouth(pen, 4, -122, 36, smile=e["smile"], part=e["part"], jaw=e["jaw"], pucker=e["pucker"], n=5, tooth_h=14, teeth="up")
    pen.ink([(2, -160), (-36, -152), (-78, -170)], 6, "#2a1b22", taper=(0.2, 1.6))             # waxed moustache
    pen.ink([(6, -160), (44, -152), (86, -170)], 6, "#2a1b22", taper=(0.2, 1.6))
    visor = [(-168, -470), (-90, -500), (0, -510), (90, -500), (168, -470), (214, -398), (100, -428), (0, -438), (-100, -428), (-214, -398)]
    pen.fill(visor, TEAL, alpha=0.86)
    pen.ink(visor, closed=True, breaks=1)
    pen.ink([(-166, -476), (0, -516), (166, -476)], 9, "#1b1215", taper=(0.2, 0.2))
    pen.glint(-96, -452, 9, "#b9e3cf")


def pell_body(pen, st):
    for sx in (-1, 1):                                               # long thin legs (hidden when he sits at the desk)
        limb(pen, sx * 92, -10, sx * 100, 620, 150, 110, "#1c2466")
        pen.shape([(sx * 44, 610), (sx * 160, 610), (sx * 212, 664), (sx * 206, 690, 1), (sx * 40, 690, 1)], "#1b1215")
    pen.shape([(-40, -660), (40, -660), (48, -470), (-48, -470)], SKIN, breaks=0)             # long neck
    pen.fill([(-40, -660), (40, -660), (44, -590), (-44, -600)], SKIN_SH, jitter=0.6)
    pen.ink([(8, -560), (18, -545), (8, -530)], 2.6, FINE)
    vest = [(-186, -470), (-84, -522), (84, -522), (186, -470), (202, -250), (184, 20), (-184, 20), (-202, -250)]
    vp = pen.fill(vest, VEST)
    with pen.clip(vp):
        front = pen.fill([(-78, -530, 1), (78, -530, 1), (0, -180)], SHIRT, jitter=0.6)
        pen.stripes(front, gap=22, w=4, angle=90, color="#7f8fdc", alpha=0.9)
        pen.fill([(-260, -560, 1), (-96, -560, 1), (-130, 40, 1), (-260, 40, 1)], darker(VEST, 0.35), jitter=1.0)
    pen.ink(vest, closed=True, breaks=3)
    pen.ink([(-78, -520), (0, -180), (4, 20)], taper=(0.5, 0.3))
    pen.ink([(78, -520), (0, -180)], taper=(0.5, 0.3))
    for y in (-140, -60):
        pen.fill(ellipse(22, y, 9), AMBER, jitter=0.4)
    for sx in (-1, 1):                                               # collar wings and a bow tie
        pen.shape([(sx * 6, -486, 1), (sx * 66, -520), (sx * 58, -468), (sx * 10, -470)], SHIRT, 3.2, breaks=0)
        pen.shape([(sx * 4, -474), (sx * 62, -500), (sx * 66, -446), (sx * 4, -462)], "#d9482f", 3.2, breaks=0)
    pen.shape(ellipse(0, -468, 12, 14), "#b9361f", 3)


def pell_upper(pen, st):
    p = limb(pen, 0, 0, 0, 250, 96, 82, SHIRT)
    pen.stripes(p, gap=22, w=4, angle=90, color="#7f8fdc", alpha=0.9)
    pen.shape([(-52, 120, 1), (52, 114, 1), (52, 138, 1), (-52, 144, 1)], "#1b1215", 3, smooth=False, breaks=0)   # sleeve garter


def pell_fore(pen, st):
    p = limb(pen, 0, 0, 0, 226, 82, 64, SHIRT, folds=2)
    pen.stripes(p, gap=22, w=4, angle=90, color="#7f8fdc", alpha=0.9)
    pen.shape([(-36, 208, 1), (36, 208, 1), (34, 240, 1), (-34, 240, 1)], SHIRT, 3.2, smooth=False, breaks=0)


def telegram(pen, st=None):
    """The prop: a telegram form, origin at its centre. Strips of pasted tape, a stamp, nothing readable."""
    form = [(-250, -320, 1), (252, -326, 1), (246, 322, 1), (-254, 316, 1)]
    with pen.clip(pen.fill(form, CREAM, smooth=False, jitter=1.2)):
        pen.fill([(-260, 150, 1), (260, 60, 1), (260, 340, 1), (-260, 340, 1)], "#e3cfa6", smooth=False, jitter=0)
        pen.fill(rect(-254, -326, 510, 86), "#d9482f", smooth=False, jitter=0.6)
        for k in range(9):
            pen.fill(rect(-206 + k * 46, -300, 30, 34), CREAM, smooth=False, jitter=0.8)
        for row, y in enumerate((-150, -62, 26, 114)):
            w = (330, 250, 300, 380)[row]
            pen.fill(rect(-196, y, w, 52), "#fbf3de", smooth=False, jitter=1.0)
            pen.ink(rect(-196, y, w, 52), 2.4, FINE, 0.7, closed=True, smooth=False, breaks=2)
            x = -176
            while x < -196 + w - 40:
                ln = pen.rng.u(20, 54)
                pen.ink([(x, y + 27), (x + ln, y + 27 + pen.rng.n(1))], 9, "#2a1b22", taper=(0, 0), wobble=0.8)
                x += ln + 16
        pen.ink(ellipse(150, 236, 56), 5, "#d9482f", 0.85, closed=True, breaks=2)
        pen.ink(ellipse(150, 236, 40), 3, "#d9482f", 0.85, closed=True, breaks=2)
    pen.ink(form, closed=True, smooth=False, breaks=3)


def make_pell():
    p = Puppet("pell")
    p.part("body", pell_body, (-260, -680, 260, 700), z=0)
    for side, sx, skin in (("l", -1, mix(SKIN, SKIN_SH, 0.55)), ("r", 1, SKIN)):
        p.part("upper_" + side, pell_upper, (-70, -20, 70, 280), parent="body", at=(sx * 172, -440), z=2)
        p.part("fore_" + side, pell_fore, (-60, -20, 60, 260), parent="upper_" + side, at=(0, 244), z=3)
        p.part("hand_" + side, lambda pen, st, skin=skin, sx=sx: hand(pen, st.get("pose", "relaxed"), skin, 1.0, flip=sx > 0),
               (-120, -210, 120, 40), parent="fore_" + side, at=(0, 232), z=4)
    p.part("slip", lambda pen, st: (pen.c.scale(0.3, 0.3), telegram(pen)), (-90, -110, 90, 110), parent="hand_l", at=(0, -96), z=3.5)
    p.part("head", pell_head, (-250, -640, 250, 60), parent="body", at=(0, -640), z=6)
    return p


AMOS, PELL = make_amos(), make_pell()
PAPER = prop("telegram", telegram, (-280, -350, 280, 350))
BIG_L = prop("amos_hand", lambda pen, st: hand(pen, st.get("pose", "open"), SKIN, 3.3, cuff=CREAM), (-340, -620, 280, 70))
BIG_R = prop("pell_hand", lambda pen, st: hand(pen, st.get("pose", "relaxed"), mix(SKIN, SKIN_SH, 0.5), 3.0, flip=True, cuff=SHIRT),
             (-280, -580, 330, 70))
FINGERS = prop("amos_grip", lambda pen, st: hand(pen, "fist", SKIN, 2.3), (-130, -220, 130, 20))
COOL = grade(mul=(0.80, 0.82, 1.0), add=(0.0, 0.01, 0.06))           # a character standing outside the lamp light


def rest(p, t, seed=0.0, arm=5.0):
    """A calm character breathes and blinks; arms hang with the hands turned down."""
    b = breathe(t, 3.6, seed)
    p.reset()
    p.set("body", sy=1 + 0.006 * b)
    p.set("head", dy=-3 * b, rot=1.2 * breathe(t, 5.1, seed + 0.3))
    for side, sx in (("l", 1), ("r", -1)):
        p.set("upper_" + side, rot=sx * (arm + 1.2 * b))
        p.set("fore_" + side, rot=-sx * arm * 0.5)
        p.set("hand_" + side, rot=180)
    if "slip" in p.parts:
        p.set("slip", hide=True)


def lamp_glow(fr, x=906, y=1180, depth=1.0, r=300):
    with fr.on(depth, "glow") as pen:
        pen.glow(x, y, r * (1 + 0.035 * wiggle(fr.t2, 0.7)), "#ffd9a0", 0.5, blend="screen")


# ------------------------------------------------------------------ the film
HERE = os.path.dirname(os.path.abspath(__file__))
film = Film(out=os.path.join(HERE, "out"), seed="telegram")
ARMS = ("fore_l", "hand_l", "fore_r", "hand_r", "slip")

# The clock. With a words.json next to this file (eleven.py voice / voice.py words / voice.py plan) the shots are cut on
# the words and the jaw drops on the punchline. Without one, the fixed timings below are used (captions only).
WORDS = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else None


def said(word, nth=0):
    """The second at which the nth occurrence of a word starts."""
    return [w["s"] for w in WORDS if w["w"].strip('.,!?;:"“”').lower() == word][nth]


if WORDS:
    cuts = [0.0, said("one") - 0.12, said("he") - 0.12, said("your") - 0.12, WORDS[-1]["e"] + 1.9]
    D = [round(b - a, 3) for a, b in zip(cuts[:-1], cuts[1:])]      # shot lengths: office, paper, read, shock
    SNAP = said("everything") - cuts[3]                              # the jaw drops on the last word
else:
    D, SNAP = [2.9, 2.3, 2.2, 3.0], 0.45
RAISE = D[0] - 0.95                # office: the slip comes up just before the cut
GRAB = min(1.15, D[1] * 0.5)       # paper: the other hand lands halfway through
DONE = D[2] - 0.55                 # read: the second pass of the eyes ends and the brows knit


@film.shot("office", D[0], into="cut", sfx=[(0.0, "night room tone, wind outside"), (0.35, "telegraph key clicks, three fast"),
                                            (min(1.35, RAISE - 0.5), "telegraph key click"), (RAISE, "paper torn off a pad")])
def office(fr):
    t = fr.t
    fr.camera(540 + ease(t, 0, fr.dur, -24, 26), 960 + ease(t, 0, fr.dur, 14, -12), dolly=ease(t, 0, fr.dur, 0.0, 0.11, "out"))
    fr.clear(DEEP)
    fr.layers(OFFICE, "sky", "wall", "floor")
    with fr.on(2.2, "pendulum") as pen:
        a = math.radians(11 * math.sin(fr.t2 * math.pi * 1.6))
        bx, by = 830 + 104 * math.sin(a), 556 + 104 * math.cos(a)
        pen.ink([(830, 556), (bx, by)], 3.5, "#6a76c4", taper=(0, 0))
        pen.fill(ellipse(bx, by, 15), "#6a76c4", jitter=0.4)
    # the operator works the key, then tears off the message and holds it out
    rest(PELL, t, 0.4)
    tap = max(0.0, *[1 - abs(fr.t2 - k) / 0.07 for k in (0.35, 0.6, 0.75, min(1.35, RAISE - 0.5))])
    up = snap(fr.t2, RAISE, 0, 1, over=0.16)
    PELL.set("upper_r", rot=-10)
    PELL.set("fore_r", rot=105 - 6 * tap, sy=0.62)
    PELL.set("hand_r", rot=180, st={"pose": "point"})
    PELL.set("upper_l", rot=lerp(10, 66, up))
    PELL.set("fore_l", rot=lerp(-108, 40, up), sy=lerp(0.62, 1.0, up))
    PELL.set("hand_l", rot=lerp(180, 205, up), st={"pose": "fist" if up > 0.5 else "relaxed"})
    PELL.set("slip", hide=up < 0.5)
    e = mixd(PELL_E["neutral"], dict(gy=-0.1, gx=-0.8, bi=-8, bo=-6), ease(fr.t2, RAISE, RAISE + 0.25))
    e["open"] = 1 - blink(t, 3)
    PELL.set("head", rot=lerp(6, -5, up) + 2 * tap, st=e)
    fr.puppet(PELL, 800, 1500, depth=1.08, scale=0.62, skip=ARMS)
    fr.layers(OFFICE, "desk")
    fr.puppet(PELL, 800, 1500, depth=1.08, scale=0.62, only=ARMS)
    lamp_glow(fr, 976, 1205)
    # the foreman waits, shifts his weight, looks over when the paper comes up
    rest(AMOS, t, 0.0)
    look = ease(fr.t2, RAISE + 0.05, RAISE + 0.25)
    e = mixd(AMOS_E["neutral"], dict(gx=0.8, bi=6), look)
    e["open"] = 1 - blink(t, 1)
    AMOS.set("head", rot=1.2 * breathe(t, 5.1, 0.3) + 5 * look, st=e)
    AMOS.set("body", rot=1.3 * math.sin(t * 1.1))
    fr.puppet(AMOS, 262, 1900, depth=0.92, scale=0.66)
    fr.layers(OFFICE, "jamb")


@film.shot("paper", D[1], into="whip", sfx=[(0.5, "paper slides across a wooden desk"), (GRAB, "hand grabs paper")])
def paper(fr):
    t = fr.t
    k = snap(fr.t2, GRAB, 0, 1, over=0.22, settle=0.25)
    fr.camera(540 + 12 * math.sin(t * 0.9), 960, zoom=ease(t, 0, fr.dur, 1.0, 1.07) + 0.04 * snap(t, GRAB, 0, 1, over=0.4, settle=0.2))
    fr.layers(TABLE, "top")
    fr.layer(TABLE.layers["key"], blur=3)
    slide = snap(fr.t2, 0.5, 0, 1, over=0.12, settle=0.3)
    px = lerp(1000, 580, slide) - 40 * ease(fr.t2, GRAB, GRAB + 0.15)
    py = 900 + 24 * k
    off = ease(fr.t2, GRAB + 0.35, GRAB + 0.75, 0, 1, "in")                          # the operator lets go
    fr.puppet(PAPER, px, py, rot=lerp(12, -4, slide) + 3 * k, scale=1.25)
    fr.puppet(BIG_R, px + 800 + 700 * off, py + 150 + 40 * off, rot=-82 + 8 * off, depth=0.95)
    BIG_L.set("main", st={"pose": "spread" if fr.t2 < GRAB else "relaxed"})
    fr.puppet(BIG_L, lerp(-900, -250, k), lerp(1290, 1180, k), rot=lerp(92, 78, k), depth=0.9)
    with fr.on(1.0, "shadow") as pen:                                 # hard diagonal shadow of the lamp shade
        pen.fill([(-200, -200, 1), (420, -200, 1), (-200, 520, 1)], COBALT, alpha=0.42, smooth=False, jitter=0, blend="multiply")


@film.shot("read", D[2], into="zoom", sfx=[(DONE + 0.1, "low string sting, short")])
def read(fr):
    t = fr.t
    fr.camera(540 + 10 * math.sin(t * 1.3), 960 - ease(t, 0, fr.dur, 0, 18), zoom=ease(t, 0, fr.dur, 1.0, 1.09))
    fr.clear(DEEP)
    fr.layer(OFFICE.layers["wall"], blur=7, dx=-240, dy=200)
    rest(AMOS, t)
    pass_ = max(0.4, DONE / 2)                                        # he reads it twice: two passes of the eyes
    scan = (fr.t2 % pass_) / pass_
    done = ease(fr.t2, DONE, DONE + 0.15)
    e = mixd(AMOS_E["read"], dict(gy=0.1, bi=18, lid=0.2, pupil=6.5), done)
    e["gx"] = lerp(lerp(-0.7, 0.7, scan), 0.0, done)
    e["open"] = 1 - blink(t, 9, every=(1.0, 1.2))
    AMOS.set("head", rot=lerp(-2.5, 2.5, scan) * (1 - done), dy=-6 * done, st=e)
    AMOS.set("cap", rot=-2)
    fr.puppet(AMOS, 540, 2619, scale=1.5, depth=0.95, skip=("fore_l", "hand_l", "fore_r", "hand_r"))
    shiver = 4 * math.sin(fr.t2 * 40) * done
    fr.puppet(PAPER, 540 + shiver, 2100, rot=-3, scale=1.4, depth=0.9)
    fr.puppet(FINGERS, 226 + shiver, 1862, rot=24, depth=0.9, grade=grade(mul=(0.92, 0.72, 0.78)))
    fr.puppet(FINGERS, 854 + shiver, 1852, rot=-22, flip=True, depth=0.9)


@film.shot("shock", D[3], into="whip-r", sfx=[(SNAP, "cartoon jaw drop boing with a timpani hit"),
                                               (SNAP + 0.8, "one careful footstep on creaky floorboards"),
                                               (SNAP + 1.25, "paper lands on the floor")])
def shock(fr):
    t, t0 = fr.t, SNAP
    k = snap(fr.t2, t0, 0, 1, over=0.2, settle=0.36, antic=0.06)
    ka = snap(fr.t2, t0, 0, 1, over=0.05, settle=0.3)
    hit = snap(t, t0, 0, 1, over=0.5, settle=0.2)
    creep = ease(t, 0, t0, 0, 1, "in")                               # a slow push-in while the words land, then the punch
    fr.camera(540 - 10 * hit + 6 * math.sin(t * 0.9), 960 - 20 * hit, zoom=1.0 + 0.035 * creep + 0.06 * hit + ease(t, t0, fr.dur, 0, 0.03),
              shake=shake(t, t0, 15, 0.4, 4))
    fr.clear(DEEP)
    fr.layer(OFFICE.layers["wall"], blur=3.5, dx=-60, dy=120)
    lamp_glow(fr, 1010, 1400, 2.2, 520)
    # the operator, behind: one quiet step back
    step = snap(fr.t2, t0 + 0.8, 0, 1, over=0.1, settle=0.4, antic=0.12, lead=0.16)
    rest(PELL, t, 0.4, arm=3)
    e = mixd(PELL_E["neutral"], PELL_E["uhoh"], snap(fr.t2, t0 + 0.3, 0, 1, over=0.15))
    e["open"] = 1 - blink(t, 5)
    PELL.set("head", rot=-3 + 5 * step, dy=10 * step, st=e)
    PELL.set("body", rot=2.5 * step)
    hop = math.sin(math.pi * clamp((fr.t2 - t0 - 0.8) / 0.2)) if fr.t2 > t0 + 0.8 else 0.0
    fr.puppet(PELL, 760 + 84 * step, 1620 - 16 * hop, depth=1.5, scale=0.76 - 0.03 * step, grade=COOL)
    # the foreman: jaw, beard, cap, hands
    rest(AMOS, t)
    dawning = mixd(AMOS_E["read"], dict(lid=0.14, bi=-6, bo=-6, gy=0.5, pupil=6.5), ease(fr.t2, 0, t0))   # it sinks in as the words land
    e = mixd(dawning, AMOS_E["shock"], k)
    quiver = math.sin(fr.t2 * 44) * 5 * ease(t, t0 + 1.05, t0 + 1.45) if t > t0 + 1.05 else 0.0
    e["jaw"] = max(0.0, e["jaw"] + quiver)
    e["open"] = 1.0
    AMOS.set("body", rot=-2.2 * k, sy=1 + 0.012 * k)
    AMOS.set("head", rot=-7 * k, dy=-34 * k, s=pop(t, t0, 0.07), st=e)
    air = clamp((t - t0) / 0.5)
    AMOS.set("cap", dy=-150 * math.sin(math.pi * air) if t > t0 else 0.0, rot=-2 + 16 * math.sin(math.pi * air) * (t > t0))
    for side, sx in (("l", 1), ("r", -1)):
        AMOS.set("upper_" + side, rot=sx * lerp(10, -8, ka))
        AMOS.set("fore_" + side, rot=sx * (-82 if ka < 0.5 else lerp(120, 166, ka)), z=8)    # held low, under the caption
        AMOS.set("hand_" + side, rot=180 + sx * 12 * ka, z=9, st={"pose": "spread" if ka > 0.5 else "fist"})
    arms = ("fore_l", "hand_l", "fore_r", "hand_r")
    fr.puppet(AMOS, 436, 2090, scale=0.84, depth=0.95, skip=arms)
    # the telegram: held, then it drops out of his hands and flutters to the floor
    fall = clamp((fr.t2 - t0) / 1.25)
    if fall < 1.0:
        px = 436 + 90 * math.sin(fall * 9.0) * fall
        py = lerp(1630, 2300, fall ** 1.6)
        fr.puppet(PAPER, px, py, rot=-4 + 46 * math.sin(fall * 8.0), scale=0.6 * (1 - 0.12 * math.sin(fall * 16)), depth=0.9)
    fr.puppet(AMOS, 436, 2090, scale=0.84, depth=0.95, only=arms)


def _head(p, E, name):
    return lambda: (rest(p, 0.0), p.set("head", st=E[name]))


film.cast([("AMOS, the foreman: all jaw and beard, one gold tooth", AMOS, 0.36, (0, -1240),
            [(n, _head(AMOS, AMOS_E, n)) for n in ("neutral", "blink", "anger", "smug", "shock")], ("head", "cap")),
           ("PELL, the operator: tall and narrow, the nose arrives first", PELL, 0.5, (0, -960),
            [(n, _head(PELL, PELL_E, n)) for n in ("neutral", "blink", "anger", "smug", "uhoh")], ("head",))],
          palette={"cobalt": COBALT, "skin": SKIN, "skin shade": SKIN_SH, "cream": CREAM, "amber": AMBER, "teal": TEAL, "ink": INK})

if WORDS:
    film.words(WORDS)
else:
    film.captions([(0.15, 1.0, "Midnight."), (1.05, 2.75, "The wire wakes up."), (3.05, 3.95, "One telegram."), (3.95, 5.05, "Four words."),
                   (5.35, 7.25, "He reads it twice."), (7.85, 8.6, "“Your wife"), (8.6, 10.2, "knows everything.”")])

if __name__ == "__main__":
    film.run()
