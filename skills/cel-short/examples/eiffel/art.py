"""The drawings for the Eiffel Tower short: palette, sets, cast and props. build.py holds the shots."""
import glob
import json
import math
import os
import sys

import numpy as np


def _find_scripts():
    here = os.path.dirname(os.path.abspath(__file__))
    home = os.path.expanduser("~/.claude/plugins")
    for c in [os.environ.get("CEL_SCRIPTS"), os.path.join(here, "..", "..", "scripts"),
              os.path.join(here, "..", "..", "kylo-cel-shorts", "skills", "cel-short", "scripts"),
              os.path.join(home, "marketplaces", "kylo-cel-shorts", "skills", "cel-short", "scripts"),
              *sorted(glob.glob(os.path.join(home, "cache", "kylo-cel-shorts", "*", "*", "skills", "cel-short", "scripts")))[::-1]]:
        if c and os.path.isdir(os.path.join(c, "cel")):
            return c
    raise SystemExit("cel engine not found: set CEL_SCRIPTS=<plugin>/skills/cel-short/scripts")


sys.path.insert(0, _find_scripts())
from cel import *  # noqa: E402
from cel.pen import to_path  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ locked palette (measured off the reference frames)
COBALT, NAVY = "#39558f", "#1f3560"         # the shadow side of everything
BLUE, PERI = "#546792", "#7b97c8"           # walls in shade; shirts, zinc, everything pale blue
SKIN, SKIN_SH = "#ec8591", "#dc6f84"        # one flat pink for the whole cast; the far hand a shade deeper
BLUSH = "#e2604c"                            # cheeks and noses: orange-red, speckled
PEACH = "#f6c58f"                            # where the sun lands
CREAM = "#f4dec4"                            # paper
BRICK = "#ca5f42"                            # accent 1: curtains, ties, a waistcoat
OCHRE = "#e5a93a"                            # accent 2: francs and brass
SKY_TOP, SKY_LOW = "#7ea6d4", "#fbd7d9"      # the only gradient in the film

BOX = (-300, -300, 1380, 2220)


# ------------------------------------------------------------------ the tower
def tw(u):
    """Half-width of the tower at height u (0 = ground, 1 = tip), as a fraction of its height."""
    return 0.205 * math.exp(-3.25 * u)


U1, U2, U3, UM = 0.185, 0.37, 0.875, 0.56     # the three platforms, and where the four legs become one


def tower_art(pen, P, cx, base, h, cell=36.0, lw=2.2):
    """The Eiffel Tower, front view: splayed legs, the arch, three platforms, a lattice of crossed struts."""
    def X(u, k):
        return cx + k * tw(u) * h

    def Y(u):
        return base - u * h

    def edge(k, u0, u1, n=12):
        return [(X(u, k(u) if callable(k) else k), Y(u)) for u in np.linspace(u0, u1, n)]

    def lattice(kl, kr, u0, u1):
        u = u0
        while u < u1 - 1e-4:
            wd = (kr(u) - kl(u)) * tw(u) * h
            v = min(u1, u + clamp(wd * 0.85, cell * 0.45, cell * 1.5) / h)
            a, b = (X(u, kl(u)), Y(u)), (X(u, kr(u)), Y(u))
            c, d = (X(v, kl(v)), Y(v)), (X(v, kr(v)), Y(v))
            for p, q in ((a, d), (b, c), (c, d)):
                pen.ink([p, q], lw, P["strut"], taper=(0, 0), wobble=0.25, swell=0.1)
            u = v

    ki = lambda u: lerp(0.56, 0.48, u / U1)                    # inner edge of a leg under the first platform
    kg = lambda u: lerp(0.42, 0.26, (u - U1) / (U2 - U1))      # the gap between the legs above it
    kh = lambda u: lerp(0.26, 0.0, clamp((u - U2) / (UM - U2)) ** 0.8)
    us, ut = 0.07, 0.155                                       # the arch springs here, tops out here
    a = ki(us) * tw(us) * h
    arch = [(cx + a * math.cos(th), Y(us) - (Y(us) - Y(ut)) * math.sin(th)) for th in np.linspace(0, math.pi, 22)]
    one = lambda u: 1.0
    neg = lambda u: -1.0
    iron = lambda pts: pen.fill(pts, P["iron"], smooth=False, jitter=0.5)

    iron(edge(-1, 0, U1) + edge(1, U1, 0) + edge(ki, 0, us, 5) + arch + edge(lambda u: -ki(u), us, 0, 5))
    for s in (-1, 1):
        iron(edge(s, U1, U2) + edge(lambda u: s * kg(u), U2, U1))
        iron(edge(s, U2, UM) + edge(lambda u: s * kh(u), UM, U2))
    iron(edge(-1, UM, U3) + edge(1, U3, UM))
    iron([(X(U3, -1.5), Y(U3)), (X(U3, 1.5), Y(U3)), (X(0.92, 1.3), Y(0.92)), (X(0.955, 0.7), Y(0.955)), (X(0.955, -0.7), Y(0.955)),
          (X(0.92, -1.3), Y(0.92))])
    # struts
    for s in (-1, 1):
        lo, hi = (neg, lambda u: -ki(u)) if s < 0 else (ki, one)
        lattice(lo, hi, 0.0, us)
        lattice(*((neg, lambda u: -kg(u)) if s < 0 else (kg, one)), U1 + 0.012, U2 - 0.004)
        lattice(*((neg, lambda u: -kh(u)) if s < 0 else (kh, one)), U2 + 0.012, UM)
    lattice(neg, one, us, U1 - 0.004) if False else None
    for s in (-1, 1):                                          # the legs between the arch spring and the first platform
        lattice(*((neg, lambda u: -min(ki(u), 0.99)) if s < 0 else (ki, one)), us, ut)
    lattice(neg, one, ut, U1 - 0.004)                          # the band above the arch
    lattice(neg, one, UM, U3 - 0.004)
    pen.ink(arch, max(lw * 2.4, 0.011 * h), P["strut"], taper=(0, 0), wobble=0.2, swell=0.05)
    pen.ink(arch, lw * 1.2, taper=(0, 0), wobble=0.3)
    # platforms
    for u, k, th in ((U1, 1.1, 0.016), (U2, 1.14, 0.013), (U3, 1.6, 0.008)):
        band = [(X(u, -k) - 5, Y(u)), (X(u, k) + 5, Y(u)), (X(u + th, k) + 5, Y(u + th)), (X(u + th, -k) - 5, Y(u + th))]
        pen.fill(band, P["deck"], smooth=False, jitter=0.4)
        pen.ink(band, lw * 1.3, closed=True, smooth=False, breaks=1)
        n = max(3, int((band[1][0] - band[0][0]) / 14))
        for i in range(1, n):
            x = lerp(band[0][0], band[1][0], i / n)
            pen.ink([(x, Y(u) - 1), (x, Y(u + th) + 1)], lw * 0.7, taper=(0, 0))
    # outline
    pen.ink(edge(-1, 0, U3, 40), lw * 1.6, taper=(0, 0.4), wobble=0.3)
    pen.ink(edge(1, 0, U3, 40), lw * 1.6, taper=(0, 0.4), wobble=0.3)
    for s in (-1, 1):
        pen.ink(edge(lambda u: s * ki(u), 0, us, 6), lw * 1.3, taper=(0, 0))
        pen.ink(edge(lambda u: s * kg(u), U1 + 0.016, U2, 10), lw * 1.2, taper=(0, 0.5))
        pen.ink(edge(lambda u: s * kh(u), U2 + 0.013, UM, 10), lw * 1.2, taper=(0, 1))
    pen.ink([(cx, Y(0.955)), (cx, Y(1.0))], lw * 1.6, taper=(0, 1))
    pen.ink([(X(0.0, -1) - 0.02 * h, Y(0) + 1), (X(0.0, -ki(0)) + 0.01 * h, Y(0) + 1)], lw * 2.2, taper=(0, 0))
    pen.ink([(X(0.0, ki(0)) - 0.01 * h, Y(0) + 1), (X(0.0, 1) + 0.02 * h, Y(0) + 1)], lw * 2.2, taper=(0, 0))


IRON_SH = dict(iron="#47639e", strut="#223d70", deck="#2d4a82")
IRON_LIT = dict(iron="#f0a36a", strut="#a8552f", deck="#d9834a")


def tower(pen, cx, base, h, cell=36.0, lw=2.2, name="tower"):
    """Two flat tones with a hard edge: the sun is on the left."""
    light = [(cx - h, base - h * 1.1), (cx + 0.012 * h, base - h * 1.1), (cx - 0.03 * h, base + 40), (cx - h, base + 40)]
    pen.two_tone(lambda p, P: tower_art(p, P, cx, base, h, cell, lw), IRON_SH, IRON_LIT, light, name)


# ------------------------------------------------------------------ set 1: Paris, a terrace in front of the tower
PARIS = Set("paris", bg=SKY_LOW)


def cloud(pen, x, y, w, col="#fdeadb"):
    h = w * 0.3
    pts = [(x - w * 0.5, y), (x - w * 0.42, y - h * 0.5), (x - w * 0.22, y - h * 0.62), (x - w * 0.1, y - h), (x + w * 0.12, y - h * 0.92),
           (x + w * 0.24, y - h * 0.55), (x + w * 0.42, y - h * 0.48), (x + w * 0.5, y), (x + w * 0.2, y + 3, 1), (x - w * 0.2, y + 3, 1)]
    pen.fill(pts, col, jitter=1.2)
    pen.ink(pts[:8], 2.6, "#a6aac9", 0.8, taper=(1, 1))


def sky_ribbon(pen, x, y, width, height):
    """Thin bands of paint over the sky, with the shaded edge broken by dry brush."""
    top = [(x, y), (x + .16 * width, y - .21 * height),
           (x + .35 * width, y - .78 * height), (x + .57 * width, y - height),
           (x + .74 * width, y - .47 * height), (x + width, y - .34 * height)]
    bottom = [(x + .79 * width, y + .17 * height), (x + .44 * width, y + .42 * height),
              (x + .25 * width, y + .26 * height)]
    paint = top + bottom
    pen.fill(paint, "#a9b5cf", alpha=.50, jitter=.9)
    pen.fill(top + [(x + .71 * width, y + .03 * height),
                    (x + .39 * width, y + .11 * height)],
             "#fff0da", alpha=.62, jitter=1.1)
    pen.ticks(pen.fill(paint, "#b8bed2", alpha=.09), n=34, length=(8, 29),
              w=1.4, angle=-7, spread=10, color="#eae2df", alpha=.56)


@PARIS.layer("sky", box=BOX, depth=14.0)
def paris_sky(pen):
    pen.gradient(-300, -300, 1680, 2520, "#8ca7c4", "#ecd5cc")
    pen.glow(200, 555, 325, "#ffe8c8", 0.30)
    pen.fill(ellipse(200, 555, 64), "#f8e6ce", jitter=0.8)
    for x, y, w, h in ((-345, 263, 850, 102), (652, 386, 773, 85),
                       (-275, 840, 738, 75), (626, 899, 787, 88), (-305, 1040, 930, 42)):
        sky_ribbon(pen, x, y, w, h)


def skyline(pen, base, spread, color, roof, features):
    x = -300
    while x < 1380:
        width = pen.rng.u(43, 107)
        y = base - pen.rng.u(*spread)
        pen.fill(rect(x, y, width + 1, base - y), color, smooth=False, jitter=.3)
        pen.fill([(x, y), (x + width*.19, y - 21),
                  (x + width*.76, y - 24), (x + width, y)], roof, smooth=False, jitter=.5)
        for k in range(1, int(width // 17)):
            pen.fill(rect(x + 13*k, y + 15, 4, 9), features, smooth=False, jitter=.3)
        if pen.rng.chance(.36):
            pen.fill(rect(x + width*.63, y - 35, 7, 18), roof, smooth=False, jitter=.3)
        x += width


@PARIS.layer("horizon", box=(-300, 930, 1380, 1760), depth=9.0, cover=False)
def paris_horizon(pen):
    skyline(pen, 1390, (200, 335), "#c3b9c3", "#a9abc2", "#acabc1")
    dome = [(246, 1196), (252, 1079), (287, 1078), (295, 1019), (337, 979),
            (375, 1019), (386, 1077), (418, 1077), (424, 1196)]
    pen.fill(dome, "#a7adc7", jitter=.5)
    pen.ink([(337, 980), (337, 953)], 3, "#a7adc7", taper=(0, 1))


@PARIS.layer("far", box=(-300, 1000, 1380, 1760), depth=7.0, cover=False)
def paris_far(pen):
    skyline(pen, 1545, (245, 400), "#a5adc4", "#8d9ab9", "#8c9bbb")
    for x, y, rx, ry in ((-190, 1320, 117, 67), (18, 1380, 127, 86), (405, 1410, 97, 88),
                         (732, 1363, 106, 71), (1120, 1330, 172, 117), (1301, 1355, 147, 86)):
        for dx, dy, size in ((-34, 12, .83), (0, -23, 1), (44, 13, .78)):
            pen.fill(ellipse(x + dx, y + dy, rx * size, ry * size),
                     "#929faf", jitter=4.2)


TOWER_X, TOWER_BASE, TOWER_H = 600, 1420, 1220


@PARIS.layer("tower", box=(240, 150, 960, 1480), depth=4.5, cover=False)
def paris_tower(pen):
    tower(pen, TOWER_X, TOWER_BASE, TOWER_H)
    pen.shape([(600, 206), (600, 180), (648, 186), (640, 200), (650, 214)], BRICK, 2.4, breaks=0)     # a flag at the tip


ROOF_SH = dict(stone="#7889a1", zinc="#576b90", win="#4b5c7d", shut="#62758e", pot="#596581", trim="#62748e")
ROOF_LIT = dict(stone="#e8ceb3", zinc="#8f9eb7", win="#586984", shut="#a47166", pot="#ae7967", trim="#ceb194")


def roofs_art(pen, P):
    x = -300
    while x < 1380:
        w = pen.rng.u(250, 380)
        top = pen.rng.u(1350, 1420)                                 # the eaves
        rh = pen.rng.u(90, 130)                                     # the mansard above them
        pen.fill([(x, top, 1), (x + 22, top - rh, 1), (x + w - 22, top - rh, 1), (x + w, top, 1)], P["zinc"], smooth=False, jitter=0.8)
        for k in range(1, int(w / 26)):
            pen.ink([(x + 22 + k * 26 * (w - 44) / w, top - rh + 3), (x + k * 26, top - 3)], 2, taper=(0, 0), alpha=0.55)
        pen.ink([(x + 22, top - rh), (x + w - 22, top - rh)], 3.4, taper=(0, 0))
        n = int(w / 110)
        for k in range(n):                                          # dormers
            dx = x + (k + 0.5) * w / n
            pen.shape([(dx - 24, top - 8, 1), (dx - 24, top - 62), (dx, top - 78), (dx + 24, top - 62), (dx + 24, top - 8, 1)], P["stone"], 2.8)
            pen.fill(rect(dx - 13, top - 54, 26, 40), P["win"], smooth=False, jitter=0.4)
        for _ in range(pen.rng.i(1, 3)):                            # chimney stacks with pots
            cxx = x + pen.rng.u(40, w - 80)
            pen.shape(rect(cxx, top - rh - 54, 54, 66), P["stone"], 2.8, smooth=False)
            for j in range(3):
                pen.shape(rect(cxx + 5 + j * 16, top - rh - 82, 11, 30), P["pot"], 2.2, smooth=False, breaks=0)
        pen.fill(rect(x, top, w, 2220 - top), P["stone"], smooth=False, jitter=0)
        pen.fill(rect(x - 4, top - 4, w + 8, 16), P["trim"], smooth=False, jitter=0.5)
        pen.ink([(x - 4, top - 4), (x + w + 4, top - 4)], 3, taper=(0, 0))
        pen.ink([(x - 4, top + 12), (x + w + 4, top + 12)], 2.6, taper=(0, 0))
        pen.ink([(x, top + 12), (x, 2220)], 3, taper=(0, 0))
        cols = int(w / 74)
        for r in range(4):
            wy = top + 48 + r * 132
            for c in range(cols):
                wx = x + (c + 0.5) * w / cols
                pen.fill(rect(wx - 17, wy, 34, 84), P["win"], smooth=False, jitter=0.5)
                pen.ink(rect(wx - 17, wy, 34, 84), 2.4, closed=True, smooth=False, breaks=1)
                if pen.rng.chance(0.55):
                    for s in (-1, 1):
                        pen.fill(rect(wx + s * 17 - (13 if s < 0 else 0), wy, 13, 84), P["shut"], smooth=False, jitter=0.5)
            pen.ink([(x + 8, wy + 92), (x + w - 8, wy + 92)], 2.2, taper=(0.3, 0.3), alpha=0.8)
        x += w


@PARIS.layer("roofs", box=(-300, 1130, 1380, 2220), depth=2.4, cover=False)
def paris_roofs(pen):
    pen.two_tone(roofs_art, ROOF_SH, ROOF_LIT, [(-300, 1100), (1380, 1100), (1380, 1400), (-300, 1820)], "roofs")


TERR_SH = dict(stone="#4e699f", floor="#3c5890", line="#1f3560")
TERR_LIT = dict(stone="#f9dcc0", floor=PEACH, line="#140c10")


def terrace_art(pen, P, floor=True):
    if floor:
        pen.fill(rect(-300, 1640, 1680, 600), P["floor"], smooth=False, jitter=0)
        for x in range(-1500, 2600, 210):                            # paving running towards the tower
            pen.ink([(lerp(540, x, 0.42), 1640), (x, 2220)], 2.8, P["line"], 0.75, taper=(0.4, 0))
        for y in (1700, 1790, 1930, 2110):
            pen.ink([(-300, y), (1380, y)], 2.6, P["line"], 0.6, taper=(0, 0))
    pen.fill(rect(-300, 1418, 1680, 46), P["stone"], smooth=False, jitter=0.6)            # the rail
    pen.fill(rect(-300, 1596, 1680, 48), P["stone"], smooth=False, jitter=0.6)            # the plinth
    for x in range(-270, 1380, 92):                                  # balusters
        b = [(x - 14, 1596), (x - 12, 1574), (x - 24, 1544), (x - 22, 1512), (x - 10, 1488), (x - 12, 1464), (x + 12, 1464), (x + 10, 1488),
             (x + 22, 1512), (x + 24, 1544), (x + 12, 1574), (x + 14, 1596)]
        pen.fill(b, P["stone"], jitter=0.5)
        pen.ink(b[:6], 2.8, P["line"], taper=(0.3, 0.3))
        pen.ink(b[6:], 2.8, P["line"], taper=(0.3, 0.3))
    for y in (1418, 1464, 1596, 1644):
        pen.ink([(-300, y), (1380, y)], 3.4, P["line"], taper=(0, 0))
    for x in (-140, 540, 1220):                                      # piers
        pen.shape(rect(x - 44, 1396, 88, 250), P["stone"], 3.4, smooth=False)
        pen.shape(rect(x - 54, 1380, 108, 24), P["stone"], 3.2, smooth=False)


@PARIS.layer("terrace", box=(-300, 1370, 1380, 2220), depth=1.2, cover=False)
def paris_terrace(pen):
    pen.two_tone(terrace_art, TERR_SH, TERR_LIT, [(-300, 1300), (1380, 1300), (1380, 1560), (760, 2220), (-300, 2220)], "terrace")
    pen.dots(rect(-300, 1650, 1680, 560), density=0.5, color=FINE, alpha=0.45)


# The same terrace for the 3D camera: the balustrade stands 300 px behind the actors, the paving is a floor.
D3 = 1500.0                                   # Frame.D: the resting camera's distance from the actors
PAVE_Y = 960 + (1644 - 960) * 1.2            # 1781: the foot of the balustrade, in the world
PAVING = ((540 - 3200, PAVE_Y, D3 * 0.2), (2, 0, 0), (0, 0, -2))       # (O, U, V) for fr.plane(): 2 world px per layer px


@PARIS.layer("rail", box=(-900, 1370, 1980, 1660), depth=1.2, cover=False)
def paris_rail(pen):
    def art(pen, P):
        for dx in (-680, 0, 680):                                    # three lengths of the same balustrade
            with pen.at(dx, 0):
                terrace_art(pen, P, floor=False)
    pen.two_tone(art, TERR_SH, TERR_LIT, [(-900, 1300), (1980, 1300), (1980, 1470), (-900, 1700)], "rail")


@PARIS.layer("paving", box=(0, 0, 3200, 1500), depth=1.0, cover=False)
def paris_paving(pen):
    def art(pen, P):
        pen.fill(rect(0, 0, 3200, 1500), P["floor"], smooth=False, jitter=0)
        for k in range(0, 3200, 110):                                # slabs: joints running away from us, and across
            pen.ink([(k + pen.rng.n(2), 0), (k + pen.rng.n(2), 1500)], 3.4, P["line"], 0.7, taper=(0, 0), wobble=0.6)
        for r, v in enumerate(range(0, 1500, 110)):
            pen.ink([(0, v), (3200, v)], 3.4, P["line"], 0.7, taper=(0, 0), wobble=0.6)
        pen.dots(rect(0, 0, 3200, 1500), density=0.5, r=(1.5, 3.5), color=P["line"], alpha=0.35)
    # the shadow of the rail and of something tall falls across the slabs
    pen.two_tone(art, TERR_SH, TERR_LIT, [(0, 60), (3200, 60), (3200, 1500), (1900, 1500), (1500, 700), (0, 520)], "paving")


@PARIS.layer("lamp", box=(670, -300, 1350, 2300), depth=0.62, cover=False)
def paris_lamp(pen):
    col = "#132240"
    pen.ink([(1000, 2300), (996, 900), (1000, 420)], 26, col, taper=(0, 0.1), wobble=0.2)
    pen.fill([(950, 2300), (968, 2040), (1032, 2040), (1050, 2300)], col, jitter=0.6)
    for y in (2040, 1500, 930):
        pen.fill(ellipse(998, y, 34, 13), col, jitter=0.4)
    pen.ink([(1000, 470), (890, 430), (830, 350)], 12, col, taper=(0, 0.4))
    pen.ink([(1000, 470), (1110, 430), (1170, 350)], 12, col, taper=(0, 0.4))
    for x in (830, 1000, 1170):
        y = 300 if x != 1000 else 250
        pen.shape([(x - 34, y + 60), (x - 44, y - 20), (x - 22, y - 70), (x + 22, y - 70), (x + 44, y - 20), (x + 34, y + 60)], "#f9e3c4", 3.2)
        pen.fill([(x - 30, y - 70), (x, y - 108), (x + 30, y - 70)], col, jitter=0.5)
        pen.fill(rect(x - 30, y + 58, 60, 12), col, smooth=False, jitter=0.4)


# ------------------------------------------------------------------ set 2: the salon of an expensive hotel
SALON = Set("salon", bg="#283163")
WINDOW = [(640, 1120, 1), (640, 470), (700, 330), (800, 280), (900, 330), (960, 470), (960, 1120, 1)]
SAL_SH = dict(paper="#30467a", stripe="#3a5290", dot="#546792", panel="#3d5596", rail="#243a70", gold="#7b97c8", curtain="#6a3550",
              fold="#4a2440", frame="#546792", canvas="#2a3d70")
SAL_LIT = dict(paper=PEACH, stripe="#f0b077", dot="#e89a5c", panel="#fbe3cc", rail="#e0a070", gold=OCHRE, curtain=BRICK,
               fold="#8f3a2c", frame=OCHRE, canvas="#7b97c8")


def salon_art(pen, P):
    x0, y0, x1, y1 = BOX
    with pen.cutout(WINDOW):
        paper = pen.fill(rect(x0, y0, x1 - x0, 1260 - y0), P["paper"], smooth=False, jitter=0)
        pen.stripes(paper, gap=92, w=20, angle=90, color=P["stripe"], alpha=0.9)
        for gx in range(x0 + 46, x1, 92):                             # a small motif between the stripes
            for gy in range(y0 + 40, 1240, 120):
                pen.fill([(gx, gy - 13), (gx + 9, gy), (gx, gy + 13), (gx - 9, gy)], P["dot"], jitter=0.6, alpha=0.9)
        pen.fill(rect(x0, 1260, x1 - x0, y1 - 1260), P["panel"], smooth=False, jitter=0)
        for px in range(x0 + 30, x1, 300):                            # wainscot panels
            pen.ink(rect(px, 1320, 250, 330), 3, closed=True, smooth=False, breaks=2)
            pen.ink(rect(px + 22, 1342, 206, 286), 2.2, FINE, 0.7, closed=True, smooth=False, breaks=2)
        for y, h in ((1236, 40), (1690, 50)):
            pen.fill(rect(x0, y, x1 - x0, h), P["rail"], smooth=False, jitter=0.5)
            pen.ink([(x0, y), (x1, y)], 3, taper=(0, 0))
            pen.ink([(x0, y + h), (x1, y + h)], 3, taper=(0, 0))
    # an oval portrait, a wall light
    pen.shape(ellipse(300, 640, 150, 196), P["frame"], 3.4)
    pen.shape(ellipse(300, 640, 118, 164), P["canvas"], 3)
    pen.fill([(226, 800), (238, 700), (270, 660), (262, 600), (300, 556), (338, 600), (330, 660), (362, 700), (374, 800)], P["fold"], jitter=0.8)
    pen.ink([(60, 420), (60, 520), (20, 560)], 8, P["gold"], taper=(0, 0.3))
    pen.shape([(34, 420), (40, 360), (80, 360), (86, 420)], "#f9e3c4", 3)
    # curtains
    for s in (-1, 1):
        cx = 800 + s * 200
        cur = [(cx - s * 30, 250), (cx + s * 90, 250), (cx + s * 110, 700), (cx + s * 60, 900), (cx + s * 120, 1200), (cx - s * 6, 1200),
               (cx - s * 44, 900), (cx - s * 10, 700)]
        cp = pen.fill(cur, P["curtain"])
        with pen.clip(cp):
            for k in range(4):
                fx = cx - s * 20 + s * k * 34
                pen.ink([(fx, 250), (fx + s * 18, 700), (fx - s * 10, 900), (fx + s * 26, 1200)], 3, P["fold"], taper=(0, 0.6))
        pen.ink(cur, 3.4, closed=True, breaks=2)
        pen.ink([(cx - s * 44, 900), (cx + s * 62, 890)], 9, P["gold"], taper=(0.2, 0.2))
    pen.fill(rect(560, 226, 480, 40), P["gold"], smooth=False, jitter=0.6)
    pen.ink(rect(560, 226, 480, 40), 3, closed=True, smooth=False, breaks=1)


@SALON.layer("wall", box=BOX, depth=2.3)
def salon_wall(pen):
    with pen.clip(WINDOW):                                            # the view: he sells it with the thing in the window
        pen.gradient(600, 240, 400, 900, SKY_TOP, SKY_LOW)
        cloud(pen, 720, 480, 160)
        pen.fill(rect(600, 1010, 400, 130), "#aab7d8", smooth=False, jitter=0)
        pen.ticks(rect(600, 1020, 400, 100), density=1.2, length=(6, 12), w=2, angle=90, spread=3, color="#8c9ec8")
        tower(pen, 826, 1060, 560, cell=22, lw=1.7, name="tower_view")
    light = to_path([np.array(q, float) for q in ([(60, -300), (360, -300), (40, 2220), (-260, 2220)],
                                                  [(450, -300), (600, -300), (280, 2220), (130, 2220)])])
    pen.two_tone(salon_art, SAL_SH, SAL_LIT, light, "salon")
    for r in (rect(792, 290, 16, 830), rect(640, 640, 320, 14), rect(640, 880, 320, 14)):          # muntins
        pen.fill(r, "#f4dec4", smooth=False, jitter=0.4)
        pen.ink(r, 2.2, closed=True, smooth=False, breaks=1)
    pen.ink(WINDOW, 4, closed=True, breaks=2)
    pen.fill(rect(612, 1118, 376, 30), "#f4dec4", smooth=False, jitter=0.5)
    pen.ink(rect(612, 1118, 376, 30), 3, closed=True, smooth=False, breaks=1)


@SALON.layer("floor", box=(-300, 1730, 1380, 2220), depth=1.6, cover=False)
def salon_floor(pen):
    pen.fill(rect(-300, 1730, 1680, 500), "#182552", smooth=False, jitter=0)
    pen.fill([(-300, 1790), (1380, 1790), (1380, 2220), (-300, 2220)], "#a14931", smooth=False, jitter=0)
    for y in (1806, 1830):
        pen.ink([(-300, y), (1380, y)], 5, OCHRE, 0.8, taper=(0, 0))
    pen.ink([(-300, 1732), (1380, 1732)], 3.4, taper=(0, 0))


# The salon for the 3D camera. The back wall is the "wall" layer at depth 2.3; these are the planes that meet it.
ROOM_L, ROOM_R = 540 + (-300 - 540) * 2.3, 540 + (1380 - 540) * 2.3        # x of the side walls: where the wall layer ends
ROOM_FLOOR = 960 + (1740 - 960) * 2.3                                       # y of the floor: the foot of the wainscot
ROOM_CEIL = 960 + (-300 - 960) * 2.3                                        # y of the ceiling: the top of the wall layer
ROOM_Z = 1500.0 * 1.3                                                       # z of the back wall
ROOM_W, ROOM_D, ROOM_H = int((ROOM_R - ROOM_L) / 2), 2300, int((ROOM_FLOOR - ROOM_CEIL) / 2)    # in layer px (2 world px each)
FLOOR_SH = dict(wood="#2b437c", seam="#1f3560", carpet="#5a3050", edge="#7b97c8")
FLOOR_LIT = dict(wood="#f0b077", seam="#a8552f", carpet=BRICK, edge=OCHRE)


@SALON.layer("ground", box=(0, 0, ROOM_W, ROOM_D), depth=1.0, cover=False)
def salon_ground(pen):
    def art(pen, P):
        pen.planks(0, 0, ROOM_W, ROOM_D, n=16, vertical=True, base=P["wood"], seam=P["seam"], line=4)
        pen.fill(rect(330, 150, ROOM_W - 660, ROOM_D), P["carpet"], smooth=False, jitter=1.0)
        for k in (0, 26):
            pen.ink(rect(330 + 40 + k, 150 + 40 + k, ROOM_W - 740 - 2 * k, ROOM_D), 6, P["edge"], closed=True, smooth=False, breaks=3)
        for gx in range(520, ROOM_W - 500, 190):
            for gy in range(340, ROOM_D, 190):
                pen.fill([(gx, gy - 22), (gx + 16, gy), (gx, gy + 22), (gx - 16, gy)], P["edge"], alpha=0.8, jitter=0.6)
    light = to_path([np.array(q, float) for q in ([(116, 0), (461, 0), (1010, ROOM_D), (665, ROOM_D)], [(565, 0), (737, 0), (1286, ROOM_D), (1114, ROOM_D)])])
    pen.two_tone(art, FLOOR_SH, FLOOR_LIT, light, "ground")


def side_wall_art(pen, P, windows=()):
    dado = (960 + (1236 - 960) * 2.3 - ROOM_CEIL) / 2                 # where the wainscot starts, in this layer
    paper = pen.fill(rect(0, 0, ROOM_D, dado), P["paper"], smooth=False, jitter=0)
    pen.stripes(paper, gap=106, w=23, angle=90, color=P["stripe"], alpha=0.9)
    for gx in range(53, ROOM_D, 106):
        for gy in range(40, int(dado), 138):
            pen.fill([(gx, gy - 15), (gx + 10, gy), (gx, gy + 15), (gx - 10, gy)], P["dot"], jitter=0.6, alpha=0.9)
    pen.fill(rect(0, dado, ROOM_D, ROOM_H - dado), P["panel"], smooth=False, jitter=0)
    for px in range(34, ROOM_D, 345):
        pen.ink(rect(px, dado + 96, 288, 380), 3.4, closed=True, smooth=False, breaks=2)
    for y, h in ((dado - 28, 46), (ROOM_H - 58, 58)):
        pen.fill(rect(0, y, ROOM_D, h), P["rail"], smooth=False, jitter=0.5)
        pen.ink([(0, y), (ROOM_D, y)], 3.4, taper=(0, 0))
        pen.ink([(0, y + h), (ROOM_D, y + h)], 3.4, taper=(0, 0))
    for wx in windows:                                               # tall windows: the light comes from here
        win = [(wx, dado - 60, 1), (wx, 620), (wx + 70, 470), (wx + 190, 420), (wx + 310, 470), (wx + 380, 620), (wx + 380, dado - 60, 1)]
        pen.fill(win, "#fbd7d9", jitter=0.5)
        pen.fill(rect(wx + 182, 430, 16, dado - 490), CREAM, smooth=False, jitter=0.4)
        for yy in (760, 1100):
            pen.fill(rect(wx, yy, 380, 14), CREAM, smooth=False, jitter=0.4)
        pen.ink(win, 4, closed=True)
        for sx in (-1, 1):
            cx = wx + 190 + sx * 240
            cur = [(cx - sx * 40, 380), (cx + sx * 100, 380), (cx + sx * 124, 900), (cx + sx * 70, 1150), (cx + sx * 130, dado - 30),
                   (cx - sx * 10, dado - 30), (cx - sx * 50, 1150), (cx - sx * 14, 900)]
            with pen.clip(pen.fill(cur, P["curtain"])):
                for k in range(4):
                    fx = cx - sx * 24 + sx * k * 38
                    pen.ink([(fx, 380), (fx + sx * 20, 900), (fx - sx * 12, 1150), (fx + sx * 28, dado - 30)], 3.4, P["fold"], taper=(0, 0.6))
            pen.ink(cur, 3.6, closed=True)
        pen.fill(rect(wx - 100, 352, 580, 44), P["gold"], smooth=False, jitter=0.6)
        pen.ink(rect(wx - 100, 352, 580, 44), 3.4, closed=True, smooth=False)
    if not windows:                                                  # the other wall: a door and a picture
        door = rect(900, dado - 760, 420, ROOM_H - dado + 760 - 58)
        pen.shape(rect(868, dado - 794, 484, ROOM_H - dado + 794 - 58), P["rail"], 3.6, smooth=False)
        pen.shape(door, P["curtain"], 3.6, smooth=False)
        for k in range(2):
            pen.ink(rect(940, dado - 700 + k * 620, 340, 520), 3, closed=True, smooth=False, breaks=2)
        pen.shape(ellipse(1250, dado - 60, 18, 18), P["gold"], 3)
        pen.shape(rect(1560, 700, 420, 520), P["frame"], 3.6, smooth=False)
        pen.shape(rect(1596, 736, 348, 448), P["canvas"], 3, smooth=False)


@SALON.layer("left", box=(0, 0, ROOM_D, ROOM_H), depth=1.0, cover=False)
def salon_left(pen):
    light = to_path([np.array(q, float) for q in ([(300, 0), (760, 0), (1160, ROOM_H), (700, ROOM_H)], [(1100, 0), (1380, 0), (1780, ROOM_H), (1500, ROOM_H)])])
    pen.two_tone(lambda p, P: side_wall_art(p, P), SAL_SH, SAL_LIT, light, "left")


@SALON.layer("right", box=(0, 0, ROOM_D, ROOM_H), depth=1.0, cover=False)
def salon_right(pen):
    side_wall_art(pen, SAL_SH, windows=(420, 1300))


@SALON.layer("ceiling", box=(0, 0, ROOM_W, ROOM_D), depth=1.0, cover=False)
def salon_ceiling(pen):
    pen.fill(rect(0, 0, ROOM_W, ROOM_D), "#243a70", smooth=False, jitter=0)
    for gx in range(0, ROOM_W + 1, 322):                             # coffers
        pen.ink([(gx, 0), (gx, ROOM_D)], 16, "#1b2c58", taper=(0, 0))
        pen.ink([(gx + 12, 0), (gx + 12, ROOM_D)], 3, taper=(0, 0))
    for gy in range(0, ROOM_D + 1, 322):
        pen.ink([(0, gy), (ROOM_W, gy)], 16, "#1b2c58", taper=(0, 0))
        pen.ink([(0, gy + 12), (ROOM_W, gy + 12)], 3, taper=(0, 0))
    pen.fill(rect(0, 0, ROOM_W, 60), "#3a5290", smooth=False, jitter=0.5)                  # the cornice along the back wall
    pen.ink([(0, 60), (ROOM_W, 60)], 3.4, taper=(0, 0))


def salon_planes(depth=2.3, dx=0.0, dy=0.0):
    """The room's planes for a back wall standing at `depth` (the nearer the wall, the smaller the room around the
    actors): {name: (O, U, V)} in world px, ready for fr.plane()."""
    k = 2.0 * depth / 2.3                                             # world px per layer px on the side planes
    L, R = 540 + (-300 + dx - 540) * depth, 540 + (1380 + dx - 540) * depth
    floor, ceil, z = 960 + (1740 + dy - 960) * depth, 960 + (-300 + dy - 960) * depth, 1500.0 * (depth - 1)
    return {"ceiling": ((L, ceil, z), (k, 0, 0), (0, 0, -k)), "ground": ((L, floor, z), (k, 0, 0), (0, 0, -k)),
            "left": ((L, ceil, z), (0, 0, -k), (0, k, 0)), "right": ((R, ceil, z), (0, 0, -k), (0, k, 0))}


def salon_room(fr, depth=2.3, dx=0.0, dy=0.0, blur=0.0, grade=None):
    """The whole salon through fr.camera3(): back wall, ceiling, floor, side walls. dx, dy slide the room behind the
    actors (in px of the back wall layer), the way the flat shots used to slide the wall. Returns the floor plane."""
    planes = salon_planes(depth, dx, dy)
    fr.layer(SALON.layers["wall"], blur=blur, dx=dx, dy=dy, grade=grade, depth=depth)
    for name in ("ceiling", "ground", "left", "right"):
        fr.plane(SALON.layers[name], *planes[name], blur=blur, grade=grade)
    return planes["ground"]


CLOTH, CLOTH_SH = "#f8e8d5", "#9baed6"


@SALON.layer("table", box=(-300, 1330, 1380, 2220), depth=1.0, cover=False)
def salon_table(pen):
    top = [(-240, 1420, 1), (1320, 1420, 1), (1380, 1500, 1), (-300, 1500, 1)]
    pen.fill(rect(-300, 1500, 1680, 720), CLOTH, smooth=False, jitter=0)
    pen.fill([(-300, 1500, 1), (300, 1500, 1), (120, 2220, 1), (-300, 2220, 1)], CLOTH_SH, smooth=False, jitter=0)      # the shadow end
    for x in range(-260, 1380, 150):                                  # folds in the cloth
        pen.ink([(x, 1506), (x + pen.rng.n(8), 1800), (x + pen.rng.n(14), 2200)], 2.6, FINE, 0.55, taper=(0.3, 1))
    pen.fill(top, "#fff7ee", smooth=False, jitter=0.5)
    pen.fill([(-240, 1420, 1), (250, 1420, 1), (300, 1500, 1), (-300, 1500, 1)], CLOTH_SH, smooth=False, jitter=0)
    pen.ink(top, 3.6, closed=True, smooth=False, breaks=2)
    for gx in (170, 395, 930):                                        # champagne flutes
        pen.ink([(gx, 1452), (gx, 1400)], 3, taper=(0, 0))
        pen.shape(ellipse(gx, 1454, 22, 6), "#e0e6f5", 2.4)
        pen.shape([(gx - 17, 1318), (gx + 17, 1318), (gx + 12, 1388), (gx, 1402), (gx - 12, 1388)], "#e0e6f5", 2.6, breaks=0)
        pen.fill([(gx - 15, 1344), (gx + 15, 1344), (gx + 11, 1386), (gx, 1398), (gx - 11, 1386)], OCHRE, alpha=0.85, jitter=0.4)
        pen.glint(gx - 7, 1334, 6)
    pen.shape([(700, 1470, 1), (708, 1380), (792, 1380), (800, 1470, 1)], "#bfcdea", 3.2)                               # ice bucket
    pen.shape([(732, 1380), (736, 1300), (744, 1270), (744, 1236), (760, 1236), (760, 1270), (768, 1300), (772, 1380)], "#2f5a3a", 3)
    pen.fill(rect(742, 1232, 20, 26), OCHRE, smooth=False, jitter=0.4)
    pen.glint(722, 1410, 8)


# ------------------------------------------------------------------ the cast
# Flat pink skin, speckled orange blush, a clean black line. Small heads on big bodies; hands as large as faces.
HAIR, HAIR_HI = "#27408f", "#5f86d8"         # ink-black hair reads as blue, the way the references draw it
SUIT, SUIT_SH, STRIPE = "#27336b", "#1b2450", "#7f93d6"
SHIRT, HATC = "#ece6f4", "#1a2248"


def shade(pen, pts, alpha=0.55, color="#9aa0e6"):
    """A patch of shadow painted where the form turns away or something hangs over it: under a chin, under a belly."""
    pen.fill(pts, color, alpha=alpha, jitter=1.0, blend="multiply")


def ex(base, **kw):
    d = dict(base)
    d.update(kw)
    return d


L0 = dict(jaw=0, part=0, smile=0.2, skew=0.35, pucker=0, wide=0, open=1, lid=0.46, pupil=8, gx=0, gy=0, bi=0, bo=0, cock=0, wink=0, turn=0)
LUSTIG_E = {   # the con man: a long chin, a needle moustache, eyes that never open all the way
    "neutral": L0,
    "blink":   ex(L0, open=0, bi=2),
    "smug":    ex(L0, smile=1.0, skew=0.7, lid=0.66, gx=0.55, bi=0, bo=-8, cock=26),
    "pitch":   ex(L0, jaw=30, part=8, smile=0.6, skew=0, lid=0.34, bi=-12, bo=-8),
    "sigh":    ex(L0, jaw=6, smile=-0.6, skew=0, pucker=0.12, lid=0.82, gy=0.7, bi=-20, bo=12),
    "hush":    ex(L0, part=8, smile=0, skew=0, pucker=0.78, lid=0.28, gx=-0.6, bi=8, bo=-6),
    "shock":   ex(L0, jaw=96, part=6, smile=-0.2, skew=0, pucker=0.2, wide=1, lid=0.4, bi=-22, bo=-18),
    "wink":    ex(L0, part=22, smile=0.95, skew=0.3, lid=0.4, bi=-6, bo=-10, cock=14, wink=1),
}
P0 = dict(jaw=0, part=0, smile=-0.45, pucker=0, wide=0, open=1, lid=0.1, pupil=7, gx=0, gy=0, div=0.22, bi=-10, bo=4, sweat=1, blush=0.3,
          gums=0, happy=0, turn=0)
POISSON_E = {  # the buyer: a wide soft face, eyes set far apart, a mouth that hangs open
    "neutral": P0,
    "blink":   ex(P0, open=0),
    "eager":   ex(P0, part=12, smile=0.1, pucker=0.55, wide=0.3, pupil=9, div=0, bi=-20, bo=-14, sweat=0),
    "sure":    ex(P0, part=40, smile=0.95, gums=0.5, lid=0.5, pupil=7, div=0, gx=0.4, bi=-6, bo=-16, sweat=0, blush=0.6),
    "shame":   ex(P0, smile=-0.85, lid=0.62, gy=0.8, div=0.1, bi=-22, bo=12, sweat=2, blush=1.0),
    "fish":    ex(P0, jaw=92, part=8, smile=-0.2, pucker=0.34, wide=1, div=0.3, bi=-20, bo=-16, sweat=2),
}


def lustig_head(pen, e):
    jw = jaw_warp(-330, -210, e["jaw"])
    tn = e["turn"]                                                  # -1..1: the face turned to screen left / right
    if tn < 0.45:
        ear(pen, -176 + 14 * tn, -404, 92 * (1 - 0.3 * max(0.0, tn)), -1, SKIN)
    if tn > -0.45:
        ear(pen, 176 + 14 * tn, -404, 92 * (1 - 0.3 * max(0.0, -tn)), 1, SKIN)
    skull = [(-118, -596), (0, -624), (118, -596), (170, -516), (184, -412), (172, -318), (146, -226), (108, -136), (62, -52), (24, -10),
             (0, -4), (-24, -10), (-62, -52), (-108, -136), (-146, -226), (-172, -318), (-184, -412), (-170, -516)]
    with pen.warped(jw):
        with pen.clip(pen.fill(skull, SKIN, jitter=0.5)):
            blush(pen, -116 + 40 * tn, -318, 32, 20, BLUSH, SKIN, 0.75)
            blush(pen, 116 + 40 * tn, -318, 32, 20, BLUSH, SKIN, 0.75)
            if abs(tn) > 0.15:                                      # the far cheek falls into shadow
                sd = 1 if tn < 0 else -1
                shade(pen, [(sd * 200, -620), (sd * (150 - 60 * abs(tn)), -520), (sd * (128 - 70 * abs(tn)), -330), (sd * (96 - 60 * abs(tn)), -170),
                            (sd * 40, -30), (sd * 200, -30)], 0.5)
        pen.ink(skull, closed=True)
        for sx in (-1, 1):
            pen.ink([(sx * 66 + 50 * tn, -246), (sx * 80 + 50 * tn, -216), (sx * 74 + 50 * tn, -186)], pen.line * 0.6)
            pen.ink([(sx * 152 + 18 * tn, -346), (sx * 132 + 18 * tn, -300), (sx * 126 + 18 * tn, -256)], pen.line * 0.55)   # cheekbones
        pen.ink([(-30 + 36 * tn, -80), (36 * tn, -68), (30 + 36 * tn, -80)], pen.line * 0.55)
        pen.ink([(30 * tn, -42), (1 + 30 * tn, -16)], pen.line * 0.6)
    for sx in (-1, 1):
        pen.ink([(sx * 96 + 44 * tn, -494), (sx * 34 + 44 * tn, -486)], pen.line * 0.5)                   # a line across the brow
    hair = [(-188, -420), (-198, -540), (-152, -642), (0, -680), (152, -642), (198, -540), (188, -420), (168, -486), (150, -540), (96, -574),
            (36, -566), (0, -524, 1), (-36, -566), (-96, -574), (-150, -540), (-168, -486)]
    hp = pen.fill(hair, HAIR, jitter=0.5)
    pen.dashes(hp, row=22, pitch=24, length=(10, 20), w=2.4, angle=lambda x, y: 90 + x * 0.2, color=INK, alpha=0.8)
    pen.ink(hair, closed=True)
    pen.ink([(52, -650), (120, -618), (160, -560)], 9, HAIR_HI, 0.95, taper=(1, 1))
    nx = 86 * tn                                                    # the nose leads the turn
    nose = [(nx * 0.55 - 8, -428, 1), (nx * 0.55 + 8, -428, 1), (nx + 22, -330), (nx + 38 + 14 * tn, -300), (nx + 26 + 10 * tn, -282), (nx, -278),
            (nx - 26 + 10 * tn, -282), (nx - 38 + 14 * tn, -300), (nx - 22, -330)]
    pen.shape(nose, BLUSH, pen.line * 0.8)
    for sx in (-1, 1):
        if sx * tn < 0.55:                                          # the far nostril goes round the corner
            pen.fill(ellipse(nx + sx * 14, -290, 6, 4, rot_deg=sx * 18, n=7), INK, jitter=0.2)
    for sx in (-1, 1):
        wink = e["wink"] > 0.5 and sx < 0
        far = 1 - 0.34 * max(0.0, sx * tn)                          # the eye on the far side is seen edge-on
        ex_ = sx * 64 * (1 - 0.18 * max(0.0, sx * tn)) + 54 * tn
        eye(pen, ex_, -404, 31 * far, 20, open=e["open"], lid=e["lid"], wide=e["wide"], pupil=e["pupil"] * (0.7 + 0.3 * far),
            gaze=(e["gx"] * sx, e["gy"]), skin=SKIN, bags=1, flip=sx < 0, happy=wink)
        lift = e["cock"] if sx > 0 else 0.0
        by = -452 - 12 * e["wide"]
        brow(pen, ex_ - sx * 36 * far, by + e["bi"] - lift * 0.4, ex_ + sx * 48 * far, by - 6 + e["bo"] - lift, thick=10, arch=13 + lift * 0.3,
             color=INK, barbs=False)
    mx = 62 * tn
    mouth(pen, mx, -210, 58 * (1 - 0.12 * abs(tn)), smile=e["smile"], part=e["part"], jaw=e["jaw"], pucker=e["pucker"], n=7, tooth_h=16,
          skew=e["skew"])
    for sx in (-1, 1):                                              # the needle moustache: waxed, tips turned up
        k = 1 - 0.3 * max(0.0, sx * tn)
        pen.fill([(mx + sx * 1, -276, 1), (mx + sx * 44 * k, -272), (mx + sx * 92 * k, -284), (mx + sx * 122 * k, -322, 1), (mx + sx * 96 * k, -270),
                  (mx + sx * 46 * k, -252), (mx + sx * 1, -256, 1)], INK, jitter=0.5)


def lustig_hat(pen, st):
    crown = [(-150, -8, 1), (-158, -150), (-168, -300, 1), (-80, -318), (80, -318), (168, -300, 1), (158, -150), (150, -8, 1)]
    with pen.clip(pen.fill(crown, HATC)):
        pen.fill(rect(-170, -74, 340, 66), BRICK, smooth=False, jitter=0.5)
        pen.fill([(88, -320, 1), (118, -320, 1), (112, -80, 1), (86, -80, 1)], HAIR_HI, smooth=False, jitter=0.8)
    pen.ink(crown, closed=True)
    pen.ink([(-152, -74), (0, -66), (152, -74)], 3, taper=(0, 0))
    brim = [(-252, 0), (-150, -22), (0, -30), (150, -22), (252, 0), (244, 26), (120, 8), (0, 2), (-120, 8), (-244, 26)]
    pen.shape(brim, HATC)


def pinstripe(pen, path):
    pen.stripes(path, gap=38, w=2.4, angle=90, color=STRIPE, alpha=0.55)


def lustig_body(pen, st):
    """Tall and narrow at the hip, wide at the shoulder. The origin is the old feet point: the legs (their own parts,
    so they can walk) hang below it."""
    pen.shape([(-74, -1150), (74, -1150), (88, -1030), (-88, -1030)], SKIN)
    shade(pen, [(-90, -1150), (90, -1150), (96, -1060), (0, -1034), (-96, -1060)])                                            # under the chin
    jacket = [(-452, -956), (-360, -1042), (-150, -1090), (0, -1098), (150, -1090), (360, -1042), (452, -956), (470, -700), (402, -420),
              (332, -250), (374, -60), (0, -30), (-374, -60), (-332, -250), (-402, -420), (-470, -700)]
    jp = pen.fill(jacket, SUIT, jitter=0.5)
    with pen.clip(jp):
        pinstripe(pen, jp)
        pen.fill([(-112, -1010), (112, -1010), (64, -560), (0, -496), (-64, -560)], BRICK, jitter=0.5)                        # waistcoat
        pen.ink([(-112, -1010), (-64, -560), (0, -496), (64, -560), (112, -1010)], pen.line * 0.8, taper=(0.2, 0.2))
        pen.fill([(-78, -1110, 1), (78, -1110, 1), (0, -790)], SHIRT, jitter=0.5)                                             # shirt
        tie = pen.fill([(-26, -1070), (26, -1070), (36, -850), (0, -796), (-36, -850)], INK, jitter=0.4)
        pen.stipple(0, -930, 40, 180, 60, r=(2.0, 5.0), color=BRICK, alpha=0.95, region=tie)                                  # a spotted tie
        for sx in (-1, 1):                                          # lapels
            lap = [(sx * 152, -1090), (sx * 76, -1102), (sx * 4, -520), (sx * 132, -760), (sx * 104, -846), (sx * 196, -936)]
            pen.shape(lap, SUIT_SH, pen.line * 0.9)
        for y in (-470, -390):
            pen.shape(ellipse(4, y, 12), OCHRE, pen.line * 0.6)
        pen.ink([(-70, -640), (-14, -606), (48, -628)], 3.4, OCHRE, taper=(0.3, 0.3))                                         # watch chain
        pen.shape([(206, -820), (250, -850), (286, -812), (250, -780)], SHIRT, pen.line * 0.7)                                # pocket square
        shade(pen, [(-130, -1100), (130, -1100), (150, -1010), (0, -960), (-150, -1010)], 0.45)                           # the head's shadow on the chest
        for sx in (-1, 1):
            shade(pen, [(sx * 470, -700), (sx * 402, -420), (sx * 332, -250), (sx * 374, -60), (sx * 290, -60), (sx * 262, -250),
                        (sx * 330, -430), (sx * 404, -700)], 0.4)                                                              # the side of the coat turning away
        for sx in (-1, 1):                                          # how the cloth pulls
            pen.ink([(sx * 444, -900), (sx * 392, -836), (sx * 372, -770)], pen.line * 0.5, taper=(0.3, 1.2))
            pen.ink([(sx * 420, -560), (sx * 372, -500)], pen.line * 0.5, taper=(0.3, 1.2))
            pen.ink([(sx * 334, -270), (sx * 280, -250), (sx * 240, -262)], pen.line * 0.5, taper=(0.3, 1.2))
            pen.ink([(sx * 340, -210), (sx * 290, -180)], pen.line * 0.5, taper=(0.3, 1.2))
    pen.ink(jacket, closed=True)
    pen.ink([(4, -520), (-10, -40)], pen.line * 0.8, taper=(0.3, 0.3))
    for sx in (-1, 1):
        pen.shape([(sx * 4, -1098, 1), (sx * 72, -1136), (sx * 80, -1064), (sx * 16, -1040)], SHIRT, pen.line * 0.8)          # collar


def lustig_thigh(pen, st):
    pinstripe(pen, limb(pen, 0, 0, 0, 590, 262, 206, SUIT))
    pen.ink([(6, 60), (8, 560)], pen.line * 0.55, taper=(0.4, 0.4))                                                           # the crease


def lustig_shin(pen, sx):
    pinstripe(pen, limb(pen, 0, 0, 0, 575, 206, 150, SUIT))
    pen.ink([(8, 20), (4, 520)], pen.line * 0.55, taper=(0.4, 0.4))
    pen.shape([(sx * -80, 569), (sx * 74, 569), (sx * 176, 629), (sx * 198, 665), (sx * 164, 679, 1), (sx * -84, 679, 1)], "#141a3a")
    pen.shape([(sx * -82, 515), (sx * 80, 515), (sx * 106, 605), (sx * 52, 627), (sx * -80, 617)], SHIRT, pen.line * 0.8)       # spats
    for k in range(3):
        pen.fill(ellipse(sx * 68, 537 + k * 26, 6), INK, jitter=0.3)


def lustig_upper(pen, st):
    pinstripe(pen, limb(pen, 0, 0, 0, 500, 214, 176, SUIT, round1=True, arc1=True))
    pen.ink([(-70, 40), (-30, 90)], pen.line * 0.5, taper=(0.3, 1.2))
    pen.ink([(60, 380), (20, 430), (-30, 440)], pen.line * 0.5, taper=(0.3, 1.2))


def lustig_fore(pen, st):
    pinstripe(pen, limb(pen, 0, 0, 0, 440, 176, 136, SUIT, folds=2, round0=True))
    pen.ink([(-70, 10), (-40, 44), (0, 52)], pen.line * 0.5, taper=(0.3, 1.2))                                                # the sleeve creases inside the elbow


def lustig_cuff(pen, st):
    """The shirt cuff: its own part above the hand, so the wrist always comes out of it."""
    pen.shape([(-78, -42, 1), (78, -42, 1), (74, 42, 1), (-74, 42, 1)], SHIRT, smooth=False)
    pen.shape(ellipse(44, 0, 10), OCHRE, pen.line * 0.5)


def make_lustig():
    p = Puppet("lustig")
    p.part("body", lustig_body, (-500, -1170, 500, 20), z=0)
    for side, sx in (("l", -1), ("r", 1)):
        p.part("thigh_" + side, lustig_thigh, (-150, -40, 150, 620), parent="body", at=(sx * 158, -150), z=-2)
        p.part("shin_" + side, lambda pen, st, sx=sx: lustig_shin(pen, sx), (-220, -30, 220, 700), parent="thigh_" + side, at=(sx * 10, 575),
               z=-1)
    for side, sx, skin in (("l", -1, SKIN_SH), ("r", 1, SKIN)):
        p.part("upper_" + side, lustig_upper, (-130, -30, 130, 610), parent="body", at=(sx * 410, -940), z=2)
        p.part("fore_" + side, lustig_fore, (-120, -110, 120, 500), parent="upper_" + side, at=(0, 500), z=3)
        p.part("hand_" + side, lambda pen, st, skin=skin, sx=sx: hand(pen, st.get("pose", "relaxed"), skin, 1.9, flip=(sx > 0) != bool(st.get("mirror"))),
               (-300, -440, 300, 90), parent="fore_" + side, at=(0, 468), z=4)
        p.part("cuff_" + side, lustig_cuff, (-90, -52, 90, 52), parent="fore_" + side, at=(0, 440), z=4.5)
    p.part("head", lustig_head, (-260, -700, 260, 130), parent="body", at=(0, -1092), z=6)
    p.part("hat", lustig_hat, (-270, -340, 270, 50), parent="head", at=(0, -572), z=7)
    return p


WHISK, LIP = "#8a5230", "#d9574f"
P_JACKET, P_TROUSER, P_VEST = "#b5553f", "#546792", "#e9b93e"


def poisson_head(pen, e):
    jw = jaw_warp(-250, -118, e["jaw"])
    tn = e["turn"]
    for sx in (-1, 1):
        ear(pen, sx * 272, -262, 86, sx, SKIN)
    with pen.warped(jw):                                            # the second chin
        pen.shape([(-216, -76), (-156, 8), (0, 46), (156, 8), (216, -76), (0, -40)], SKIN)
    skull = [(-140, -428), (0, -458), (140, -428), (226, -360), (272, -256), (286, -150), (256, -62), (170, -8), (0, 12), (-170, -8),
             (-256, -62), (-286, -150), (-272, -256), (-226, -360)]
    with pen.warped(jw):
        with pen.clip(pen.fill(skull, SKIN, jitter=0.5)):
            for sx in (-1, 1):
                blush(pen, sx * 176 * (1 - 0.2 * max(0.0, sx * tn)) + 46 * tn, -176, 56 * (1 - 0.3 * max(0.0, sx * tn)), 36, BLUSH, SKIN,
                      0.8 + 0.7 * e["blush"])
            if abs(tn) > 0.15:
                sd = 1 if tn < 0 else -1
                shade(pen, [(sd * 320, -470), (sd * (210 - 70 * abs(tn)), -400), (sd * (240 - 90 * abs(tn)), -200), (sd * (190 - 80 * abs(tn)), -40),
                            (sd * 120, 20), (sd * 320, 20)], 0.5)
            stubble(pen, [(-236, -120), (-150, -40), (0, -12), (150, -40), (236, -120), (150, -64), (0, -40), (-150, -64)], density=4.0)
        pen.ink(skull, closed=True)
        pen.ink([(-66 + 60 * tn, -198), (-116 + 60 * tn, -150), (-124 + 60 * tn, -92)], pen.line * 0.7)
        pen.ink([(66 + 60 * tn, -198), (116 + 60 * tn, -150), (124 + 60 * tn, -92)], pen.line * 0.7)
        pen.ink([(-124 + 44 * tn, -30), (44 * tn, -8), (124 + 44 * tn, -30)], pen.line * 0.55)
        for sx in (-1, 1):                                          # side whiskers, flaring like gills
            wk = pen.barbed([(sx * 230, -356), (sx * 292, -316), (sx * 338, -214), (sx * 332, -112), (sx * 284, -56), (sx * 236, -92),
                             (sx * 220, -186), (sx * 224, -276)], WHISK, depth=13, pitch=10)
            pen.dashes(wk, row=14, pitch=15, length=(8, 14), w=2.2, angle=lambda x, y, sx=sx: 90 - sx * 36, color=INK, alpha=0.85)
    pen.ink([(-96 + 50 * tn, -412), (50 * tn, -420), (96 + 50 * tn, -412)], pen.line * 0.5)                                    # a worried forehead
    pen.ink([(-60 + 50 * tn, -392), (50 * tn, -398), (60 + 50 * tn, -392)], pen.line * 0.5)
    for sx in (-1, 1):
        far = 1 - 0.32 * max(0.0, sx * tn)
        ex_ = sx * 120 * (1 - 0.2 * max(0.0, sx * tn)) + 70 * tn
        eye(pen, ex_, -292, 48 * far, 44, open=e["open"], lid=e["lid"], wide=e["wide"], pupil=e["pupil"] * (0.7 + 0.3 * far),
            gaze=(e["gx"] * sx + e["div"], e["gy"]), skin=SKIN, bags=2, flip=sx < 0, happy=e["happy"] > 0.5, crease=False)
        up = 14 * e["wide"]
        brow(pen, ex_ - sx * 50 * far, -372 + e["bi"] - up, ex_ + sx * 52 * far, -366 + e["bo"] - up, thick=15, arch=5, color=INK)
    blush(pen, 96 * tn, -212, 26, 18, BLUSH, SKIN, 1.0)
    nose_button(pen, 96 * tn, -206, 52)
    y, hw = -118, 98 * (1 - 0.1 * abs(tn))
    pen.c.save()
    pen.c.translate(72 * tn, 0)                                     # the mouth follows the nose
    if e["part"] + e["jaw"] < 3 and e["pucker"] < 0.05:             # closed: two thick lips
        s = np.linspace(-1, 1, 25)
        yl = y - e["smile"] * hw * 0.42 * s * s
        k = (1 - s * s) ** 0.6
        up_ = np.stack([s * hw, yl - 17 * k + 5 * np.exp(-(s / 0.16) ** 2)], 1)
        dn = np.stack([s * hw, yl + 27 * k], 1)
        mid = np.stack([s * hw, yl], 1)
        pen.fill(np.vstack([up_, mid[::-1]]), LIP, jitter=0)
        pen.fill(np.vstack([mid, dn[::-1]]), mix(LIP, "#ffd9c0", 0.25), jitter=0)
        pen.ink(up_, pen.line * 0.8)
        pen.ink(dn, pen.line * 0.8)
    mouth(pen, 0, y, hw, smile=e["smile"], part=e["part"], jaw=e["jaw"], pucker=e["pucker"], n=8, tooth_h=20, lip=LIP, gums=e["gums"])
    pen.c.restore()
    for k in range(int(e["sweat"])):
        dx, dy = (-232, -372) if k == 0 else (236, -350)
        pen.shape([(dx, dy - 20), (dx + 11, dy + 4), (dx, dy + 16), (dx - 11, dy + 4)], "#e6ecff", 2.6)


def poisson_hat(pen, st):
    dome = [(-152, 0, 1), (-158, -84), (-118, -170), (0, -202), (118, -170), (158, -84), (152, 0, 1)]
    with pen.clip(pen.fill(dome, HATC)):
        pen.fill(rect(-170, -46, 340, 46), BLUE, smooth=False, jitter=0.5)
        pen.fill([(70, -190), (112, -160), (134, -90), (110, -90), (92, -150), (60, -176)], HAIR_HI, jitter=0.6)
    pen.ink(dome, closed=True)
    brim = [(-228, -6), (-120, -28), (0, -34), (120, -28), (228, -6), (244, 22), (120, 6), (0, 0), (-120, 6), (-244, 22)]
    pen.shape(brim, HATC)


def poisson_body(pen, st):
    """A barrel in a waistcoat. The origin is the old feet point: the belly and the short legs hang below it."""
    for sx in (-1, 1):
        limb(pen, sx * 270, 360, sx * 290, 760, 350, 240, P_TROUSER)
        pen.shape([(sx * 150, 750), (sx * 420, 750), (sx * 500, 790), (sx * 512, 826), (sx * 480, 836, 1), (sx * 146, 836, 1)], "#141a3a")
    jacket = [(-640, -466), (-520, -600), (-220, -672), (0, -680), (220, -672), (520, -600), (640, -466), (724, -150), (704, 200), (566, 424),
              (0, 476), (-566, 424), (-704, 200), (-724, -150)]
    jp = pen.fill(jacket, P_JACKET, jitter=0.5)
    with pen.clip(jp):
        vest = pen.fill([(-330, -700, 1), (330, -700, 1), (424, -100), (330, 480, 1), (-330, 480, 1), (-424, -100)], P_VEST, jitter=0.6)
        pen.plaid(vest, band=84, colors=("#8a5230", "#8a5230"), w=2.8, angle=6, alpha=0.9, double=False)
        pen.ink([(-330, -690), (-424, -100), (-330, 470)], pen.line * 0.9, taper=(0.2, 0.2))
        pen.ink([(330, -690), (424, -100), (330, 470)], pen.line * 0.9, taper=(0.2, 0.2))
        for y in (-500, -340, -180, -20, 140, 300):                  # buttons under strain
            pen.shape(ellipse(0, y, 16), BRICK, pen.line * 0.6)
            for sx in (-1, 1):
                pen.ink([(sx * 22, y), (sx * 110, y - 16)], pen.line * 0.5, taper=(0.2, 1.3))
                pen.ink([(sx * 22, y + 6), (sx * 96, y + 24)], pen.line * 0.5, taper=(0.2, 1.3))
        pen.ink([(-250, -150), (-110, -90), (-20, -140)], 3.6, "#fff3d0", taper=(0.3, 0.3))                                   # watch chain
        shade(pen, [(-330, -700), (330, -700), (300, -560), (0, -500), (-300, -560)], 0.5)                                    # under the chins
        shade(pen, [(-704, 200), (-566, 424), (0, 476), (566, 424), (704, 200), (540, 330), (0, 380), (-540, 330)], 0.5)      # the belly turning under
        for sx in (-1, 1):                                          # the jacket strains too
            pen.ink([(sx * 620, -420), (sx * 540, -330), (sx * 500, -230)], pen.line * 0.5, taper=(0.3, 1.2))
            pen.ink([(sx * 700, -100), (sx * 600, -60)], pen.line * 0.5, taper=(0.3, 1.2))
            pen.ink([(sx * 690, 160), (sx * 590, 190), (sx * 520, 170)], pen.line * 0.5, taper=(0.3, 1.2))
    pen.ink(jacket, closed=True)
    for sx in (-1, 1):                                              # wing collar and a small bow tie
        pen.shape([(sx * 8, -664, 1), (sx * 110, -704), (sx * 100, -626), (sx * 16, -614)], SHIRT, pen.line * 0.8)
        pen.shape([(sx * 4, -620), (sx * 84, -652), (sx * 90, -578), (sx * 4, -600)], COBALT, pen.line * 0.8)
    pen.shape(ellipse(0, -610, 16, 19), NAVY, pen.line * 0.7)


def poisson_upper(pen, st):
    limb(pen, 0, 0, 0, 430, 290, 244, P_JACKET, round1=True, arc1=True)
    pen.ink([(-90, 50), (-40, 110)], pen.line * 0.5, taper=(0.3, 1.2))
    pen.ink([(90, 330), (30, 380), (-40, 386)], pen.line * 0.5, taper=(0.3, 1.2))


def poisson_fore(pen, st):
    limb(pen, 0, 0, 0, 370, 244, 180, P_JACKET, folds=2, round0=True)
    pen.ink([(-96, 14), (-56, 58), (0, 68)], pen.line * 0.5, taper=(0.3, 1.2))


def poisson_cuff(pen, st):
    pen.shape([(-100, -44, 1), (100, -44, 1), (94, 44, 1), (-94, 44, 1)], SHIRT, smooth=False)


def make_poisson():
    p = Puppet("poisson")
    p.part("body", poisson_body, (-760, -720, 760, 850), z=0)
    for side, sx, skin in (("l", -1, SKIN_SH), ("r", 1, SKIN)):
        p.part("upper_" + side, poisson_upper, (-170, -30, 170, 570), parent="body", at=(sx * 590, -470), z=2)
        p.part("fore_" + side, poisson_fore, (-150, -140, 150, 430), parent="upper_" + side, at=(0, 430), z=3)
        p.part("hand_" + side, lambda pen, st, skin=skin, sx=sx: hand(pen, st.get("pose", "relaxed"), skin, 2.0, flip=(sx > 0) != bool(st.get("mirror"))),
               (-310, -460, 310, 90), parent="fore_" + side, at=(0, 396), z=4)
        p.part("cuff_" + side, poisson_cuff, (-112, -54, 112, 54), parent="fore_" + side, at=(0, 368), z=4.5)
    p.part("head", poisson_head, (-370, -500, 370, 180), parent="body", at=(0, -640), z=6)
    p.part("hat", poisson_hat, (-260, -220, 260, 40), parent="head", at=(0, -440), z=7)
    return p


LUSTIG, POISSON = make_lustig(), make_poisson()


def walk(p, ph, amount=1.0, swing=21.0, bend=34.0):
    """Two legs scissoring under a body that faces us. ph in radians: one turn is two steps. Returns the bob (0..1)."""
    for side, off in (("l", 0.0), ("r", math.pi)):
        a = math.sin(ph + off)
        lift = max(0.0, math.cos(ph + off))                            # the knee bends as the leg comes through
        p.set("thigh_" + side, rot=amount * swing * a)
        p.set("shin_" + side, rot=amount * (bend * lift - swing * a * 0.4))
    return amount * abs(math.cos(ph))


SUN, WINDOW_LIGHT = (-0.75, -0.65), (0.8, -0.55)      # where the light comes from, outdoors and in the salon


def rest(p, t, seed=0.0, arm=5.0, light=SUN):
    """A calm character breathes and blinks; arms hang with the hands turned down. Sets the light it stands in."""
    b = breathe(t, 3.6, seed)
    p.reset()
    p.lit(*light)
    p.set("body", sy=1 + 0.006 * b)
    p.set("head", dy=-3 * b, rot=1.2 * breathe(t, 5.1, seed + 0.3))
    for side, sx in (("l", 1), ("r", -1)):
        p.set("upper_" + side, rot=sx * (arm + 1.2 * b))
        p.set("fore_" + side, rot=-sx * arm * 0.5)
        p.set("hand_" + side, rot=180)


def reach(p, side, tx, ty, fingers=None, pose=None, elbow=1, z=None, wrist=55.0, mirror=False):
    """Put the wrist of one arm at (tx, ty) in the puppet's own coordinates (origin at the feet, before scale).
    fingers = the direction the fingers point, degrees clockwise from straight down (None: they continue the forearm);
    the wrist gives at most `wrist` degrees either way, so a hand never sits at a broken angle on its arm.
    mirror=True turns the hand over (its thumb to the other side): a "hold" then wraps the other way.
    The elbow hangs below the line from shoulder to wrist; elbow=-1 lifts it above."""
    S = p.parts["upper_" + side].at
    L1, L2 = p.parts["fore_" + side].at[1], p.parts["hand_" + side].at[1]
    dx, dy = tx - S[0], ty - S[1]
    d = clamp(math.hypot(dx, dy), abs(L1 - L2) + 2, L1 + L2 - 2)
    th = math.degrees(math.atan2(-dx, dy))
    al = math.degrees(math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))
    sols = []
    for sg in (1, -1):                                               # two ways to bend an elbow
        a1 = th + sg * al
        sols.append((S[1] + L1 * math.cos(math.radians(a1)), S[0] - L1 * math.sin(math.radians(a1)), a1))
    sx = 1 if side == "r" else -1
    sols.sort(key=lambda q: q[0] + 1.5 * sx * q[1], reverse=True)    # the elbow goes down and away from the body
    ey, ex, t1 = sols[0 if elbow > 0 else 1]
    t2 = math.degrees(math.atan2(-(tx - ex), ty - ey))
    p.set("upper_" + side, rot=t1)
    p.set("fore_" + side, rot=t2 - t1)
    dev = 0.0 if fingers is None else max(-wrist, min(wrist, (fingers - t2 + 180.0) % 360.0 - 180.0))
    kw = {"rot": 180 + dev}
    if pose:
        kw["st"] = {"pose": pose, "mirror": 1} if mirror else {"pose": pose}
    if z is not None:
        kw["z"] = z
        p.set("fore_" + side, z=z - 1)
        p.set("upper_" + side, z=z - 2)
        if "cuff_" + side in p.parts:
            p.set("cuff_" + side, z=z + 0.5)
    p.set("hand_" + side, **kw)


def tip_hat(p, k, side="r", lift=60.0, tilt=17.0, head_rot=0.0, head_dy=0.0, pose="cup", grip=(26, 150)):
    """Lift the hat by its brim: moves the hat and brings the hand of that side to the brim (k = 0..1)."""
    sx = 1 if side == "r" else -1
    hat, head = p.parts["hat"], p.parts["head"]
    p.set("hat", dy=-lift * k, rot=sx * tilt * k)
    a, b = math.radians(sx * tilt * k), math.radians(head_rot)
    hx = hat.at[0] + 236 * sx * math.cos(a)
    hy = hat.at[1] - lift * k + 236 * sx * math.sin(a)
    X = head.at[0] + hx * math.cos(b) - hy * math.sin(b)
    Y = head.at[1] + head_dy + hx * math.sin(b) + hy * math.cos(b)
    reach(p, side, X + sx * grip[0], Y + grip[1], fingers=sx * 172, pose=pose, z=9)        # the palm sits on the end of the brim


# ------------------------------------------------------------------ set 3: the forger's den
DEN = Set("den", bg=NAVY)
DEN_SH = dict(wall="#274174", shelf="#192d55", paper="#7390c9", glass="#4e699f", label="#7390c9", wood="#233a68", line="#132240")
DEN_LIT = dict(wall="#e98058", shelf="#a0482e", paper=CREAM, glass=BRICK, label=CREAM, wood="#d9824c", line=INK)


def sheet(pen, x, y, r, P, w=150, h=200):
    with pen.at(x, y, rot=r):
        pen.shape(rect(-w / 2, 0, w, h), P["paper"], 2.8, smooth=False)
        pen.fill(rect(-w / 2 + 14, 16, w - 28, 22), P["shelf"], smooth=False, jitter=0.5, alpha=0.8)
        for k in range(5):
            pen.ink([(-w / 2 + 16, 62 + k * 24), (w / 2 - pen.rng.u(16, 50), 62 + k * 24)], 4, P["line"], 0.6, taper=(0, 0))
        pen.shape(rect(-8, -14, 16, 30), P["wood"], 2.2, smooth=False, breaks=0)


def den_art(pen, P):
    pen.masonry(-300, -300, 1680, 1760, course=74, block=(130, 210), base=P["wall"], cracks=3)
    pen.ink([(-300, 330), (540, 420), (1380, 320)], 3, P["line"], taper=(0, 0))
    for x, y, r in ((40, 352, -5), (280, 392, 3), (540, 420, -2), (800, 392, 4), (1040, 356, -4)):     # forgeries drying on a line
        sheet(pen, x, y, r, P)
    pen.shape(rect(100, 930, 880, 34), P["shelf"], 3.2, smooth=False)
    for k, x in enumerate(range(150, 940, 96)):                       # bottles of ink
        hg = (110, 150, 90, 130)[k % 4]
        pen.shape([(x - 26, 930, 1), (x - 26, 930 - hg * 0.7), (x - 10, 930 - hg * 0.84), (x - 10, 930 - hg), (x + 10, 930 - hg),
                   (x + 10, 930 - hg * 0.84), (x + 26, 930 - hg * 0.7), (x + 26, 930, 1)], P["glass"], 2.8)
        pen.fill(rect(x - 20, 930 - hg * 0.55, 40, hg * 0.3), P["label"], smooth=False, jitter=0.4)
    pen.planks(-300, 1460, 1680, 800, n=11, base=P["wood"])
    pen.fill(rect(-300, 1436, 1680, 32), P["shelf"], smooth=False, jitter=0.5)
    pen.ink([(-300, 1436), (1380, 1436)], 3, taper=(0, 0))
    pen.ink([(-300, 1468), (1380, 1468)], 3, taper=(0, 0))


@DEN.layer("wall", box=BOX, depth=2.2)
def den_wall(pen):
    pen.two_tone(den_art, DEN_SH, DEN_LIT, ellipse(700, 1200, 620, 700, n=36), "den")


@DEN.layer("desk", box=(-300, 1280, 1380, 2220), depth=1.0, cover=False)
def den_desk(pen):
    top = [(-200, 1560, 1), (1280, 1560, 1), (1380, 1690, 1), (-300, 1690, 1)]
    pen.planks(-300, 1690, 1680, 540, n=4, vertical=False, base="#2f4c84")
    with pen.clip(pen.fill(top, "#e3a268", smooth=False, jitter=0.6)):
        pen.fill([(-300, 1560, 1), (150, 1560, 1), (40, 1690, 1), (-300, 1690, 1)], "#39558f", smooth=False, jitter=0)
        for _ in range(10):
            x, y = pen.rng.u(200, 1300), pen.rng.u(1574, 1676)
            pen.ink([(x, y), (x + pen.rng.u(40, 110), y + pen.rng.n(2))], 2.2, FINE, 0.55)
    pen.ink(top, 4, closed=True, smooth=False, breaks=2)
    pen.ink([(-300, 1716), (1380, 1716)], 3, taper=(0.4, 0))
    # the lamp
    pen.shape(ellipse(960, 1598, 72, 19), OCHRE, 3.4)
    pen.ink([(960, 1594), (958, 1500), (962, 1420)], 10, OCHRE, taper=(0, 0))
    pen.ink([(953, 1594), (951, 1424)], 3)
    shade = [(846, 1428, 1), (884, 1326), (960, 1298), (1036, 1326), (1074, 1428, 1)]
    with pen.clip(pen.fill(shade, BRICK)):
        pen.fill([(846, 1428, 1), (884, 1326), (930, 1304), (908, 1428, 1)], darker(BRICK, 0.4), jitter=0.5)
    pen.ink(shade, 4, closed=True, breaks=1)
    pen.glint(1010, 1350, 13)
    for k in range(3):                                                # rubber stamps standing in a row
        x = 90 + k * 78
        pen.shape(rect(x - 26, 1596, 52, 30), "#1f3560", 2.8, smooth=False)
        pen.shape([(x - 12, 1596), (x - 14, 1560), (x - 22, 1536), (x, 1518), (x + 22, 1536), (x + 14, 1560), (x + 12, 1596)], "#b9703f", 2.8)
    pen.shape([(330, 1622), (330, 1576), (344, 1564), (344, 1548), (372, 1548), (372, 1564), (386, 1576), (386, 1622)], "#132240", 3.2)   # ink
    pen.glint(344, 1584, 7, "#aebbee")


# ------------------------------------------------------------------ inserts: a desk top, a table cloth, under the table
TOP = Set("top", bg="#e3a268")


@TOP.layer("wood", box=BOX, depth=1.6)
def top_wood(pen):
    def art(pen, base):
        pen.planks(-300, -300, 1680, 2520, n=5, vertical=False, base=base, grain=0.9, line=4)
    pen.two_tone(art, "#39558f", "#e3a268", [(-300, 520), (1380, 60), (1380, 2220), (-300, 2220)], "top")


@TOP.layer("cloth", box=BOX, depth=1.6)
def top_cloth(pen):
    pen.fill(rect(-300, -300, 1680, 2520), "#fbeddd", smooth=False, jitter=0)
    pen.fill([(-300, -300, 1), (1380, -300, 1), (1380, 40, 1), (-300, 620, 1)], CLOTH_SH, smooth=False, jitter=0)
    for k in range(7):
        y = -100 + k * 330
        pen.ink([(-300, y + pen.rng.n(20)), (500, y + 40 + pen.rng.n(20)), (1380, y + pen.rng.n(20))], 2.6, FINE, 0.4, taper=(0.5, 0.5))
    pen.ticks(rect(-300, -300, 1680, 2520), density=0.25, length=(5, 10), w=1.6, angle=0, spread=4, color=FINE, alpha=0.3)
    pen.shape(ellipse(950, 330, 120, 112), "#e0e6f5", 3.4)                                  # the foot of a glass
    pen.ink(ellipse(950, 330, 44, 40), 3, closed=True, breaks=1)
    pen.glint(900, 290, 14)


@TOP.layer("under", box=BOX, depth=1.6)
def top_under(pen):
    pen.fill(rect(-300, -300, 1680, 2520), NAVY, smooth=False, jitter=0)
    pen.fill(rect(-300, 1640, 1680, 600), "#182552", smooth=False, jitter=0)
    pen.ink([(-300, 1640), (1380, 1640)], 3.4, taper=(0, 0))
    for x in (60, 1010):                                              # table legs
        pen.shape([(x - 34, 300), (x + 34, 300), (x + 26, 900), (x + 40, 1100), (x + 22, 1640), (x - 22, 1640), (x - 40, 1100), (x - 26, 900)], "#132240", 3.2)
    drape = [(-300, -300, 1), (1380, -300, 1), (1380, 520, 1)]
    for x in range(1380, -301, -120):                                 # a scalloped hem
        drape += [(x - 60, 600), (x - 120, 520, 1)]
    with pen.clip(pen.fill(drape, CLOTH, jitter=0.6)):
        pen.fill([(-300, -300, 1), (420, -300, 1), (260, 640, 1), (-300, 640, 1)], CLOTH_SH, smooth=False, jitter=0)
        for x in range(-240, 1380, 120):
            pen.ink([(x, -300), (x + pen.rng.n(10), 200), (x, 540)], 2.6, FINE, 0.5, taper=(0.3, 1))
    pen.ink(drape[2:], 3.4, taper=(0, 0))
    for sx in (-1, 1):                                                # the buyer's knees and shoes
        limb(pen, 820 + sx * 110, 700, 830 + sx * 124, 1500, 240, 170, P_TROUSER)
        pen.shape([(760 + sx * 124, 1500), (900 + sx * 124, 1500), (950 + sx * 124, 1560), (956 + sx * 124, 1640, 1), (750 + sx * 124, 1640, 1)], "#131722")


# ------------------------------------------------------------------ the train to Austria
TRAIN = Set("train", bg=SKY_LOW)


@TRAIN.layer("alps", box=(-300, 150, 4200, 1300), depth=1.0, cover=False)
def train_alps(pen):
    pen.gradient(-300, 150, 4500, 1150, SKY_TOP, SKY_LOW)
    for x, y, w in ((300, 420, 320), (1400, 360, 380), (2500, 440, 300), (3500, 380, 360)):
        cloud(pen, x, y, w)
    for row, (col, lo, hi, snow) in enumerate((("#aab7d8", 520, 700, False), ("#5c77ad", 430, 760, True))):
        x = -300
        ridge = [(-300, 1300, 1), (-300, 900, 1)]
        caps = []
        while x < 4200:
            w, py = pen.rng.u(260, 460), pen.rng.u(lo, hi)
            ridge += [(x + w * 0.5, py, 1), (x + w, pen.rng.u(860, 940), 1)]
            if snow:
                k = 0.34
                caps.append([(x + w * 0.5, py, 1), (x + w * (0.5 + 0.5 * k), py + (900 - py) * k, 1), (x + w * 0.56, py + (900 - py) * k * 0.7, 1),
                             (x + w * 0.48, py + (900 - py) * k * 1.1, 1), (x + w * 0.42, py + (900 - py) * k * 0.72, 1),
                             (x + w * (0.5 - 0.5 * k), py + (900 - py) * k, 1)])
            x += w
        pen.fill(ridge + [(4200, 900, 1), (4200, 1300, 1)], col, smooth=False, jitter=1.0)
        for c in caps:
            pen.fill(c, "#fdeadb", smooth=False, jitter=0.8)
    pen.fill(rect(-300, 980, 4500, 320), "#39558f", smooth=False, jitter=0)
    pen.ticks(rect(-300, 950, 4500, 80), density=1.4, length=(26, 50), w=9, angle=-90, spread=4, color="#1f3560")       # pines


TRAIN_WIN = [(170, 420), (200, 380), (880, 380), (910, 420), (910, 1060), (880, 1100), (200, 1100), (170, 1060)]


@TRAIN.layer("cabin", box=BOX, depth=1.0)
def train_cabin(pen):
    with pen.cutout(TRAIN_WIN):
        pen.planks(-300, -300, 1680, 1560, n=9, base="#a85c3c")
        pen.fill([(-300, -300, 1), (300, -300, 1), (60, 1260, 1), (-300, 1260, 1)], "#2f4c84", alpha=0.55, smooth=False, jitter=0, blend="multiply")
    pen.ink(TRAIN_WIN, 14, OCHRE, closed=True, wobble=0.2, swell=0.05)
    pen.ink(TRAIN_WIN, 3.4, closed=True, breaks=2)
    cur = [(120, 330), (330, 330), (300, 700), (250, 860), (300, 1130), (130, 1130)]             # the curtain
    with pen.clip(pen.fill(cur, "#a14931")):
        for k in range(4):
            pen.ink([(160 + k * 44, 330), (150 + k * 40, 860), (170 + k * 36, 1130)], 3, "#6e311f", taper=(0, 0.5))
    pen.ink(cur, 3.4, closed=True, breaks=2)
    pen.ink([(120, 860), (290, 850)], 10, OCHRE, taper=(0.2, 0.2))
    pen.ink([(-300, 250), (1380, 250)], 12, OCHRE, taper=(0, 0))                                 # luggage rack
    pen.ink([(-300, 250), (1380, 250)], 3, taper=(0, 0))
    for x in range(-260, 1380, 220):
        pen.ink([(x, 250), (x + 20, 310), (x, 330)], 8, OCHRE, taper=(0, 0.4))
    seat = pen.fill(rect(-300, 1240, 1680, 1000), "#b35135", smooth=False, jitter=0)             # buttoned plush
    with pen.clip(seat):
        for k in range(-8, 16):
            pen.ink([(k * 170, 1240), (k * 170 + 600, 2240)], 2.6, "#6e311f", taper=(0, 0))
            pen.ink([(k * 170, 1240), (k * 170 - 600, 2240)], 2.6, "#6e311f", taper=(0, 0))
        for r in range(7):
            for k in range(-2, 12):
                bx, by = k * 170 + (85 if r % 2 else 0), 1240 + r * 142 + 71
                pen.fill(ellipse(bx, by, 9), OCHRE, jitter=0.3)
    pen.fill(rect(-300, 1210, 1680, 42), "#5a3a2a", smooth=False, jitter=0.5)
    pen.ink([(-300, 1210), (1380, 1210)], 3.4, taper=(0, 0))
    pen.ink([(-300, 1252), (1380, 1252)], 3, taper=(0, 0))


# ------------------------------------------------------------------ a scrap yard with the tower still standing behind it
YARD = Set("yard", bg=SKY_LOW)
YARD_SH = dict(wood="#2f4c84", ground="#3c5890", iron="#47639e", edge="#223d70", line="#132240")
YARD_LIT = dict(wood="#e9955a", ground=PEACH, iron="#f0a36a", edge="#a8552f", line=INK)


def ibeam(pen, x0, y0, x1, y1, w, P):
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    band = [(x0 + nx, y0 + ny, 1), (x1 + nx, y1 + ny, 1), (x1 - nx, y1 - ny, 1), (x0 - nx, y0 - ny, 1)]
    pen.fill(band, P["iron"], smooth=False, jitter=0.6)
    pen.fill([(x0 + nx, y0 + ny, 1), (x1 + nx, y1 + ny, 1), (x1 + nx * 0.5, y1 + ny * 0.5, 1), (x0 + nx * 0.5, y0 + ny * 0.5, 1)], P["edge"],
             smooth=False, jitter=0.4)
    pen.ink(band, 3.2, P["line"], closed=True, smooth=False, breaks=2)
    pen.ink([(x0 - nx * 0.5, y0 - ny * 0.5), (x1 - nx * 0.5, y1 - ny * 0.5)], 2.2, P["line"], 0.8, taper=(0, 0))
    for k in range(1, int(ln / 60)):
        t = k * 60 / ln
        pen.fill(ellipse(x0 + dx * t - nx * 0.72, y0 + dy * t - ny * 0.72, max(3.0, w * 0.045)), P["line"], jitter=0.3)


def gear(pen, x, y, r, P, teeth=10):
    pts = []
    for k in range(teeth * 4):
        a = math.tau * k / (teeth * 4)
        rr = r if k % 4 in (0, 1) else r * 0.78
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 1))
    pen.fill(pts, P["iron"], smooth=False, jitter=0.5)
    pen.ink(pts, 3, P["line"], closed=True, smooth=False, breaks=2)
    pen.fill(ellipse(x, y, r * 0.3), P["edge"], jitter=0.4)
    pen.ink(ellipse(x, y, r * 0.3), 2.6, P["line"], closed=True, breaks=1)


def heap_art(pen, P):
    pen.fill([(380, 2220, 1), (460, 1840), (640, 1560), (860, 1420), (1100, 1380), (1380, 1500, 1), (1380, 2220, 1)], P["edge"], jitter=1.5)
    ibeam(pen, 520, 2000, 1280, 1540, 80, P)
    ibeam(pen, 700, 1500, 1360, 1900, 70, P)
    gear(pen, 980, 1470, 120, P, 11)
    ibeam(pen, 600, 1700, 1000, 2140, 90, P)
    gear(pen, 1220, 1720, 84, P, 9)
    ibeam(pen, 820, 1380, 900, 2000, 60, P)
    gear(pen, 640, 1960, 100, P, 10)
    pen.shape(ellipse(1100, 2020, 130, 130), P["iron"], 3.2)                                # a cartwheel
    pen.shape(ellipse(1100, 2020, 98, 98), P["edge"], 2.8)
    for k in range(8):
        a = math.tau * k / 8
        pen.ink([(1100, 2020), (1100 + 98 * math.cos(a), 2020 + 98 * math.sin(a))], 6, P["iron"], taper=(0, 0))
    ibeam(pen, 420, 2140, 1380, 2100, 70, P)


@YARD.layer("fence", box=(-300, 1180, 1380, 2220), depth=1.4, cover=False)
def yard_fence(pen):
    def art(pen, P):
        pen.planks(-300, 1300, 1680, 420, n=17, base=P["wood"])
        for x in range(-300, 1380, 99):                              # pointed tops
            pen.fill([(x, 1302, 1), (x + 49, 1240, 1), (x + 98, 1302, 1)], P["wood"], smooth=False, jitter=0.6)
            pen.ink([(x, 1302), (x + 49, 1240), (x + 98, 1302)], 3, P["line"], smooth=False, taper=(0, 0))
        pen.fill(rect(-300, 1420, 1680, 30), P["edge"], smooth=False, jitter=0.5)
        pen.fill(rect(-300, 1716, 1680, 520), P["ground"], smooth=False, jitter=0)
        pen.ink([(-300, 1718), (1380, 1718)], 3.4, P["line"], taper=(0, 0))
    pen.two_tone(art, YARD_SH, YARD_LIT, [(-300, 1100), (700, 1100), (360, 2220), (-300, 2220)], "fence")
    pen.ticks(rect(-300, 1730, 1680, 480), density=0.6, length=(5, 12), w=2, angle=0, spread=30, color=FINE, alpha=0.5)


@YARD.layer("heap", box=(340, 1300, 1380, 2220), depth=1.0, cover=False)
def yard_heap(pen):
    pen.two_tone(heap_art, YARD_SH, YARD_LIT, [(340, 1200), (1000, 1200), (700, 2220), (340, 2220)], "heap")


# ------------------------------------------------------------------ under water
WATER = Set("water", bg="#4e699f")


@WATER.layer("deep", box=BOX, depth=2.0)
def water_deep(pen):
    pen.gradient(-300, -300, 1680, 2520, "#89a9dc", "#1f3560")
    for x in (0, 420, 900):                                           # shafts of light
        pen.fill([(x, -300, 1), (x + 190, -300, 1), (x - 260, 2220, 1), (x - 560, 2220, 1)], "#c9d0f5", alpha=0.16, smooth=False, jitter=0)
    bed = [(-300, 2220, 1), (-300, 1820)]
    for x in range(-200, 1400, 200):
        bed.append((x, 1800 + pen.rng.n(26)))
    pen.fill(bed + [(1380, 1820), (1380, 2220, 1)], "#132240", jitter=1.0)
    for x in (-60, 120, 860, 1040, 1230):                             # weed
        pen.barbed([(x - 16, 1860), (x - 34, 1600), (x + 10, 1380), (x - 20, 1180), (x + 22, 1380), (x + 4, 1600), (x + 22, 1860)], "#192d55",
                   depth=16, pitch=22)
    pen.dots(rect(-300, 1830, 1680, 380), density=1.0, r=(3, 9), color="#2f4c84")


# ------------------------------------------------------------------ the Atlantic
SEA = Set("sea", bg=SKY_LOW)


def wave_band(pen, y, col, amp=20.0, pitch=150.0, x0=-700, x1=1800, bottom=2260):
    pts = [(x0, bottom, 1), (x0, y, 1)]
    x = x0
    while x < x1:
        pts += [(x + pitch * 0.5, y - amp * pen.rng.u(0.7, 1.2)), (x + pitch, y, 1)]
        x += pitch
    pen.fill(pts + [(x1, bottom, 1)], col, jitter=0.8)
    pen.ink(pts[1:], 3, taper=(0, 0))
    for _ in range(int((x1 - x0) / 90)):
        cx, cy = pen.rng.u(x0, x1), pen.rng.u(y + 30, y + 260)
        pen.ink([(cx - 26, cy + 5), (cx, cy - 6), (cx + 26, cy + 5)], 3, "#f4dec4", 0.8)


@SEA.layer("far", box=(-700, 1000, 1800, 2260), depth=1.0, cover=False)
def sea_far(pen):
    wave_band(pen, 1080, "#6e8bc4", 14, 130)


@SEA.layer("mid", box=(-700, 1100, 1800, 2260), depth=1.0, cover=False)
def sea_mid(pen):
    wave_band(pen, 1200, "#4e699f", 22, 170)


@SEA.layer("near", box=(-700, 1300, 1800, 2260), depth=1.0, cover=False)
def sea_near(pen):
    wave_band(pen, 1400, "#2f4c84", 30, 210)


@SEA.layer("rail", box=(-300, 1180, 1380, 2220), depth=1.0, cover=False)
def sea_rail(pen):
    pen.planks(-300, 1760, 1680, 480, n=6, vertical=False, base="#d9a56a")                   # the deck
    pen.ink([(-300, 1760), (1380, 1760)], 3.4, taper=(0, 0))
    for x in range(-240, 1380, 330):
        pen.shape(rect(x - 12, 1250, 24, 520), "#f8e8d5", 3, smooth=False)
    for y, w in ((1250, 26), (1420, 14), (1590, 14)):
        pen.fill(rect(-300, y, 1680, w), "#f8e8d5", smooth=False, jitter=0.5)
        pen.ink([(-300, y), (1380, y)], 3, taper=(0, 0))
        pen.ink([(-300, y + w), (1380, y + w)], 3, taper=(0, 0))
    pen.shape(ellipse(930, 1500, 124, 124), "#f8e8d5", 3.4)                                   # a life ring
    for a in (20, 110, 200, 290):
        pen.ink(ellipse(930, 1500, 96, 96, n=8, a0=a, a1=a + 40), 52, BRICK, taper=(0, 0), wobble=0.2, swell=0.05)
    pen.fill(ellipse(930, 1500, 66, 66), "#4e699f", jitter=0.5)
    pen.ink(ellipse(930, 1500, 66, 66), 3, closed=True, breaks=1)
    pen.ink(ellipse(930, 1500, 124, 124), 3.4, closed=True, breaks=2)


# ------------------------------------------------------------------ one rivet
GIRDER = Set("girder", bg=SKY_LOW)
RIVET = (560, 930)


@GIRDER.layer("iron", box=BOX, depth=1.0)
def girder_iron(pen):
    pen.gradient(-300, -300, 1680, 2520, SKY_TOP, SKY_LOW)
    cloud(pen, 240, 420, 380)
    cloud(pen, 900, 1500, 420)

    def beam(x0, y0, x1, y1, w, P):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        ux, uy, nx, ny = dx / ln, dy / ln, -dy / ln, dx / ln
        band = [(x0 + nx * w / 2, y0 + ny * w / 2, 1), (x1 + nx * w / 2, y1 + ny * w / 2, 1), (x1 - nx * w / 2, y1 - ny * w / 2, 1),
                (x0 - nx * w / 2, y0 - ny * w / 2, 1)]
        pen.fill(band, P["iron"], smooth=False, jitter=0.8)
        pen.fill([band[0], band[1], (x1 + nx * w * 0.3, y1 + ny * w * 0.3, 1), (x0 + nx * w * 0.3, y0 + ny * w * 0.3, 1)], P["strut"],
                 smooth=False, jitter=0.5)
        pen.ink(band, 4, closed=True, smooth=False, breaks=3)
        pen.ink([(x0 + nx * w * 0.3, y0 + ny * w * 0.3), (x1 + nx * w * 0.3, y1 + ny * w * 0.3)], 3, taper=(0, 0))
        pen.ticks(band, density=0.4, length=(5, 12), w=2, angle=0, spread=180, color=FINE, alpha=0.5)
        for side in (-0.36, 0.12):
            for k in range(1, int(ln / 150)):
                cx, cy = x0 + ux * k * 150 + nx * w * side, y0 + uy * k * 150 + ny * w * side
                pen.fill(ellipse(cx + 4, cy + 6, 26), P["strut"], jitter=0.4)
                pen.shape(ellipse(cx, cy, 24), P["deck"], 3)
                pen.ink(ellipse(cx, cy, 14, n=7, a0=200, a1=300), 3, "#ffe9cb", 0.8)

    beam(1380, -200, -300, 1500, 300, IRON_SH)
    beam(-300, -100, 1380, 2000, 380, IRON_LIT)
    pen.fill(ellipse(RIVET[0] + 6, RIVET[1] + 9, 46), IRON_LIT["strut"], jitter=0.4)          # the one the last line is about
    pen.shape(ellipse(RIVET[0], RIVET[1], 42), "#eeb46c", 3.6)
    pen.ink(ellipse(RIVET[0], RIVET[1], 26, n=7, a0=200, a1=300), 4, "#ffe9cb", 0.9)


# ------------------------------------------------------------------ the extras
def forger_head(pen, e):
    ear(pen, -138, -214, 70, -1, SKIN)
    ear(pen, 138, -214, 70, 1, SKIN)
    skull = [(-96, -380), (0, -404), (96, -380), (136, -300), (144, -200), (120, -100), (70, -30), (0, -8), (-70, -30), (-120, -100), (-144, -200),
             (-136, -300)]
    with pen.clip(pen.fill(skull, SKIN)):
        blush(pen, 84, -160, 26, 18, BLUSH, SKIN, 0.8)
        stubble(pen, [(-110, -110), (110, -110), (60, -10), (-60, -10)], density=5.0)
    pen.ink(skull, closed=True, breaks=2)
    pen.barbed([(-40, -58), (0, -70), (40, -58), (28, 14), (0, 60), (-28, 14)], "#2a1b22", depth=9, pitch=9)
    pen.fill([(4, -236, 1), (32, -150), (62, -124), (16, -116)], BLUSH, jitter=0.7)
    nose_hook(pen, 2, -250, -124, 60, side=1)
    grin = e.get("grin", 0.0)
    mouth(pen, 2, -72, 46, smile=lerp(-0.2, 0.9, grin), part=lerp(0, 26, grin), n=6, tooth_h=15, gold=(1, 4))
    for sx in (-1, 1):                                              # lenses that hide the eyes
        pen.fill(ellipse(sx * 62, -226, 56), "#e0e6f5", jitter=0.4)
        if e.get("up", 0) > 0.5:
            pen.fill(ellipse(sx * 62 + 10, -238, 8), INK, jitter=0.2)
        pen.ink(ellipse(sx * 62, -226, 56), 5.5, closed=True, breaks=1, wobble=0.3)
        pen.ink([(sx * 34, -262), (sx * 56, -274)], 5, "#fff6e6", taper=(1, 1))
        pen.ink([(sx * 116, -234), (sx * 142, -246)], 3.5)
        brow(pen, sx * 26, -296 - 10 * grin, sx * 112, -302 - 16 * grin, thick=12, arch=6)
    pen.ink([(-8, -230), (0, -238), (8, -230)], 4)
    pen.shape([(40, -78), (118, -52), (114, -40), (38, -64)], CREAM, 2.4, breaks=0)             # the cigarette
    pen.fill(ellipse(118, -46, 7), "#e2502e", jitter=0.3)
    beret = [(-158, -340), (-126, -418), (0, -456), (146, -432), (186, -366), (120, -348), (0, -360), (-100, -336)]
    pen.shape(beret, NAVY)
    pen.ink([(20, -452), (28, -480)], 5, NAVY, taper=(0, 0.6))
    pen.ink([(60, -430), (130, -410), (160, -376)], 5, "#4e699f", taper=(1, 1))


def forger_body(pen, st):
    pen.shape([(-40, -250), (40, -250), (46, -170), (-46, -170)], SKIN_SH, breaks=0)
    smock = [(-262, 20, 1), (-246, -150), (-140, -222), (0, -234), (140, -222), (246, -150), (262, 20, 1)]
    sp = pen.fill(smock, "#5c77ad")
    with pen.clip(sp):
        pen.fill([(-300, -260, 1), (-110, -260, 1), (-150, 30, 1), (-300, 30, 1)], "#39558f", jitter=1.0)
        pen.stipple(60, -90, 150, 120, 60, r=(2, 6), color="#132240", alpha=0.8)                # ink on the smock
        pen.stipple(-80, -60, 90, 80, 24, r=(2, 5), color=BRICK, alpha=0.8)
    pen.ink(smock, closed=True, breaks=3)
    pen.ink([(-60, -226), (0, -150), (60, -226)], 3, taper=(0.4, 0.4))


def make_forger():
    p = Puppet("forger")
    p.part("body", forger_body, (-280, -260, 280, 30), z=0)
    p.part("arm", lambda pen, st: limb(pen, 0, 0, 0, 230, 96, 80, "#5c77ad", folds=2), (-70, -20, 70, 260), parent="body", at=(214, -150), z=3)
    p.part("hand", lambda pen, st: hand(pen, "fist", SKIN, 1.1), (-70, -110, 70, 20), parent="arm", at=(0, 236), z=4)
    p.part("head", forger_head, (-220, -500, 220, 80), parent="body", at=(0, -212), z=6)
    return p


def cop_head(pen, e):
    k = e.get("shout", 0.0)
    jw = jaw_warp(-200, -84, 46 * k)
    ear(pen, -150, -200, 76, -1, SKIN)
    ear(pen, 150, -200, 76, 1, SKIN)
    skull = [(-110, -330), (0, -346), (110, -330), (150, -250), (156, -150), (132, -52), (62, -6), (0, 0), (-62, -6), (-132, -52), (-156, -150),
             (-150, -250)]
    with pen.warped(jw):
        with pen.clip(pen.fill(skull, SKIN)):
            blush(pen, -96, -150, 30, 20, BLUSH, SKIN, 0.8)
            blush(pen, 96, -150, 30, 20, BLUSH, SKIN, 0.8)
            stubble(pen, [(-130, -90), (130, -90), (60, -6), (-60, -6)], density=4.0)
        pen.ink(skull, closed=True, breaks=2)
    nose_wedge(pen, 0, -220, -138, 58, BLUSH)
    for sx in (-1, 1):
        eye(pen, sx * 58, -212, 26, 18, wide=0.5 * k, lid=0.3, pupil=6, gaze=(-0.5 * sx, 0), skin=SKIN, bags=1, flip=sx < 0)
        brow(pen, sx * 18, -252, sx * 106, -272, thick=19, arch=4)
    mouth(pen, 0, -84, 50, smile=-0.4, part=4, jaw=46 * k, n=6, tooth_h=16)
    mo = pen.barbed([(-160, -156), (-74, -134), (0, -122), (74, -134), (160, -156), (190, -108), (96, -92), (0, -100), (-96, -92), (-190, -108)],
                    "#2a1b22", depth=10, pitch=10, where=lambda x, y: 1.0 if y > -118 else 0.0)
    pen.dashes(mo, row=12, pitch=14, length=(8, 13), w=1.9, angle=lambda x, y: 90 + x * 0.3, color="#5c78ad", alpha=0.9)
    crown = [(-152, -300, 1), (-142, -436), (0, -452), (142, -436), (152, -300, 1)]
    with pen.clip(pen.fill(crown, NAVY)):
        pen.fill(rect(-170, -350, 340, 50), BRICK, smooth=False, jitter=0.5)
    pen.ink(crown, closed=True, breaks=1)
    pen.fill(ellipse(0, -392, 20), OCHRE, jitter=0.4)
    pen.glint(-6, -398, 8)
    pen.shape([(-154, -304), (154, -304), (206, -262), (0, -280), (-206, -262)], "#132240")


def cop_body(pen, st):
    for sx in (-1, 1):
        limb(pen, sx * 80, -260, sx * 96, -50, 130, 110, NAVY)
        pen.shape([(sx * 40, -70), (sx * 150, -70), (sx * 206, -34), (sx * 214, 0, 1), (sx * 36, 0, 1)], "#131722")
    cape = [(-92, -520), (92, -520), (236, -400), (310, -130), (150, -160), (0, -120), (-150, -160), (-310, -130), (-236, -400)]
    cp = pen.fill(cape, "#2f4c84")
    with pen.clip(cp):
        pen.fill([(-400, -540, 1), (-120, -540, 1), (-190, -100, 1), (-400, -100, 1)], NAVY, jitter=1.0)
        for y in (-440, -370, -300, -230):
            pen.fill(ellipse(0, y, 11), OCHRE, jitter=0.4)
    pen.ink(cape, closed=True, breaks=3)
    pen.ink([(0, -510), (4, -130)], 3, taper=(0.3, 0.3))
    pen.shape([(-96, -540, 1), (96, -540, 1), (84, -486), (-84, -486)], BRICK, 3, breaks=0)


def cop_arm(pen, st):
    pen.shape([(-12, 250), (12, 250), (16, 560), (-16, 560)], "#f8e8d5", 3, breaks=0)             # the white baton
    limb(pen, 0, 0, 0, 250, 110, 90, "#2f4c84", folds=2)
    with pen.at(0, 262, rot=180):
        hand(pen, "fist", SKIN, 1.1)


def make_cop():
    p = Puppet("cop")
    p.part("body", cop_body, (-330, -560, 330, 10), z=0)
    p.part("arm", cop_arm, (-90, -20, 90, 580), parent="body", at=(214, -440), z=3)
    p.part("head", cop_head, (-230, -480, 230, 80), parent="body", at=(0, -520), z=6)
    return p


FORGER, COP = make_forger(), make_cop()


def dealer(pen, kind):
    """A scrap dealer seen from behind: shoulders, a neck, a hat."""
    coat = ("#192d55", "#182552", "#132240", "#233a68", "#0f193a", "#192033")[kind % 6]
    back = [(-270, 10, 1), (-256, -150), (-150, -236), (-58, -256), (58, -256), (150, -236), (256, -150), (270, 10, 1)]
    with pen.clip(pen.fill(back, coat)):
        pen.fill([(150, -260, 1), (300, -260, 1), (300, 20, 1), (210, 20, 1)], lighter(coat, 0.16), jitter=1.0)
    pen.ink(back, closed=True, breaks=3)
    skin = mix(SKIN_SH, COBALT, 0.42)
    pen.shape([(-58, -250), (58, -250), (66, -330), (-66, -330)], skin, breaks=0)
    pen.fill(rect(-62, -268, 124, 22), "#c5d1ec", smooth=False, jitter=0.5)                       # a sliver of collar
    head = ellipse(0, -400, 112, 128, n=12)
    for sx in (-1, 1):
        ear(pen, sx * 108, -392, 60, sx, skin)
    pen.shape(head, skin)
    if kind % 3 == 0:        # bowler
        pen.shape([(-124, -440, 1), (-128, -520), (-90, -590), (0, -612), (90, -590), (128, -520), (124, -440, 1)], HATC)
        pen.shape([(-190, -446), (0, -470), (190, -446), (196, -420), (0, -438), (-196, -420)], HATC)
    elif kind % 3 == 1:      # top hat
        pen.shape([(-118, -450, 1), (-128, -700, 1), (128, -700, 1), (118, -450, 1)], HATC, smooth=False)
        pen.fill(rect(-120, -500, 240, 42), "#4e699f", smooth=False, jitter=0.5)
        pen.shape([(-200, -452), (0, -476), (200, -452), (204, -426), (0, -444), (-204, -426)], HATC)
    else:                    # bald, with a fringe
        fr_ = pen.barbed([(-116, -430), (-120, -360), (-70, -300), (0, -290), (70, -300), (120, -360), (116, -430), (60, -380), (0, -370),
                          (-60, -380)], "#2a1b22", depth=9, pitch=9)
        pen.dashes(fr_, row=12, pitch=13, length=(6, 10), w=2, angle=90, color="#5c78ad", alpha=0.7)
        pen.ink([(-30, -500), (0, -508), (30, -500)], 3, "#ffe9cb", 0.6)


DEALERS = [prop("dealer%d" % k, lambda pen, st, k=k: dealer(pen, k), (-300, -720, 300, 20)) for k in range(6)]


# ------------------------------------------------------------------ props
def chandelier(pen, st):
    pen.ink([(0, 0), (0, 150)], 6, OCHRE, taper=(0, 0))
    pen.ink([(-3, 0), (-3, 150)], 2.4)
    urn = [(-30, 150), (-56, 220), (-34, 300), (0, 330), (34, 300), (56, 220), (30, 150)]
    pen.shape(urn, OCHRE, 3.2)
    for sx in (-1, 1):
        for k, (rx, ry) in enumerate(((150, 250), (270, 230))):
            pen.ink([(sx * 20, 290), (sx * rx * 0.5, 350 - k * 10), (sx * rx, ry + 40), (sx * rx, ry)], 9, OCHRE, taper=(0, 0.2))
            pen.shape(ellipse(sx * rx, ry, 26, 9), OCHRE, 2.6)
            pen.shape(rect(sx * rx - 9, ry - 70, 18, 66), "#fbeddd", 2.4, smooth=False, breaks=0)
            pen.fill([(sx * rx - 9, ry - 72), (sx * rx, ry - 110), (sx * rx + 9, ry - 72)], "#ffd27a", jitter=0.5)
    for k in range(-4, 5):                                            # the crystals
        x, y = k * 62, 330 + 46 * (1 - (k / 4.5) ** 2) + 30
        pen.ink([(x, y - 44), (x, y - 16)], 2, taper=(0, 0))
        pen.shape([(x, y - 18), (x + 11, y), (x, y + 22), (x - 11, y)], "#d4def5", 2.2, breaks=0)
    pen.glint(-22, 210, 10)


def tag(pen, st):
    pen.ink([(0, 0), (8, 110), (0, 232)], 3.2)
    card = [(-170, 262, 1), (-70, 180, 1), (70, 180, 1), (170, 262, 1), (170, 560, 1), (-170, 560, 1)]
    with pen.clip(pen.fill(card, CREAM, smooth=False, jitter=1.0)):
        pen.fill([(-200, 470, 1), (200, 400, 1), (200, 600, 1), (-200, 600, 1)], "#e7c5a2", smooth=False, jitter=0)
    pen.ink(card, closed=True, smooth=False, breaks=2)
    pen.fill(ellipse(0, 232, 16), "#aebbee", jitter=0.3)
    pen.ink(ellipse(0, 232, 16), 3, closed=True, breaks=1)
    pen.text("VENDU" if st.get("sold") else "À VENDRE", 0, 356, 52, BRICK)
    pen.ink([(-128, 412), (0, 406), (128, 412)], 5, BRICK, taper=(0.4, 0.4))
    pen.text("SOLD" if st.get("sold") else "FOR SALE", 0, 480, 40, INK)


SEPIA = dict(iron="#dcb68d", strut="#5a3a2a", deck="#b99a6a")


def news(pen, st):
    page = [(-380, -492, 1), (382, -486, 1), (378, 490, 1), (-384, 494, 1)]
    with pen.clip(pen.fill(page, "#f1dec8", smooth=False, jitter=1.0)):
        pen.fill(rect(0, -500, 400, 1000), "#e6ccaf", smooth=False, jitter=0)
        x = -330
        while x < 320:                                                # a masthead nobody can read
            w = pen.rng.u(34, 70)
            pen.fill(rect(x, -450, w, 78), INK, smooth=False, jitter=1.4)
            x += w + 12
        pen.ink([(-340, -350), (340, -350)], 4, taper=(0, 0))
        pen.ink([(-340, -338), (340, -338)], 2, taper=(0, 0))
        for k, y in enumerate((-310, -268)):
            pen.fill(rect(-330, y, 660 - k * 180, 26), INK, smooth=False, jitter=1.0)
        pen.fill(rect(-330, -216, 330, 420), "#e3c8a8", smooth=False, jitter=0.6)
        tower_art(pen, SEPIA, -165, 190, 380, cell=20, lw=1.6)
        pen.crack(-130, -40, 70, 120, w=3)
        pen.ink(rect(-330, -216, 330, 420), 3, closed=True, smooth=False, breaks=2)
        for col in range(2):
            for r in range(17 if col else 9):
                cx = 30 + col * 0 if col else -330
                cy = (-206 if col else 232) + r * 26
                wd = 300 if col else 330
                pen.ink([(cx, cy), (cx + wd - pen.rng.u(0, 60), cy)], 6, INK, 0.75, taper=(0, 0), wobble=0.6)
        for r in range(9):
            pen.ink([(30, 232 + r * 26), (330 - pen.rng.u(0, 60), 232 + r * 26)], 6, INK, 0.75, taper=(0, 0), wobble=0.6)
        pen.ink([(0, -330), (0, 490)], 2.4, FINE, 0.5, taper=(0, 0))
    pen.ink(page, closed=True, smooth=False, breaks=3)


def engraving(pen, st):
    """The picture in the paper, close: the tower in sepia. Origin at the middle of its base."""
    tower_art(pen, SEPIA, 0, 0, 1500, cell=52, lw=3.2)


def stamp(pen, st):
    pen.shape(rect(-84, -70, 168, 70), "#1f3560", 3.4, smooth=False)
    pen.fill(rect(-84, -18, 168, 18), BRICK, smooth=False, jitter=0.4)
    knob = [(-34, -70), (-38, -150), (-62, -214), (-40, -290), (0, -312), (40, -290), (62, -214), (38, -150), (34, -70)]
    with pen.clip(pen.fill(knob, "#b9703f")):
        pen.fill([(-80, -320, 1), (-22, -320, 1), (-30, -60, 1), (-80, -60, 1)], "#8a4a32", jitter=0.8)
    pen.ink(knob, closed=True, breaks=1)
    pen.glint(22, -262, 12)


def seal(pen, x, y, r, col=BRICK):
    pen.ink(ellipse(x, y, r), 7, col, 0.9, closed=True, breaks=2)
    pen.ink(ellipse(x, y, r * 0.72), 3.5, col, 0.9, closed=True, breaks=2)
    star = []
    for k in range(10):
        a = math.tau * k / 10 - math.pi / 2
        rr = r * (0.5 if k % 2 == 0 else 0.22)
        star.append((x + rr * math.cos(a), y + rr * math.sin(a), 1))
    pen.fill(star, col, alpha=0.9, smooth=False, jitter=0.6)


def crest(pen, x, y, s=1.0):
    with pen.at(x, y, s=s):
        pen.shape([(-44, -50, 1), (44, -50, 1), (44, 6), (0, 54), (-44, 6)], BRICK, 3)
        pen.fill([(-44, -50, 1), (0, -50, 1), (0, 54), (-44, 6)], darker(BRICK, 0.3), jitter=0.4)
        pen.fill(rect(-10, -34, 20, 60), OCHRE, smooth=False, jitter=0.4)
        pen.fill(rect(-28, -16, 56, 18), OCHRE, smooth=False, jitter=0.4)
        for sx in (-1, 1):
            w = pen.barbed([(sx * 56, 40), (sx * 86, 0), (sx * 84, -50), (sx * 62, -84), (sx * 70, -40), (sx * 66, 0)], "#6a8a4a", depth=8, pitch=12)


def letter(pen, st):
    form = [(-262, -352, 1), (264, -358, 1), (258, 354, 1), (-266, 348, 1)]
    with pen.clip(pen.fill(form, CREAM, smooth=False, jitter=1.2)):
        pen.fill([(-280, 190, 1), (280, 90, 1), (280, 380, 1), (-280, 380, 1)], "#e7c5a2", smooth=False, jitter=0)
        crest(pen, 0, -262, 1.0)
        pen.fill(rect(-190, -180, 380, 22), INK, smooth=False, jitter=1.0)
        pen.fill(rect(-120, -146, 240, 12), INK, smooth=False, jitter=0.8)
        for r in range(7):
            pen.ink([(-206, -90 + r * 40), (206 - pen.rng.u(0, 90), -90 + r * 40)], 6, INK, 0.7, taper=(0, 0), wobble=0.6)
        pen.ink([(40, 250), (80, 214), (110, 262), (140, 220), (170, 258), (214, 236)], 4, taper=(0.4, 1.2))        # a signature
        if st.get("seal"):
            seal(pen, -140, 236, 72)
    pen.ink(form, closed=True, smooth=False, breaks=3)


def card(pen, st):
    form = [(-250, -150, 1), (252, -154, 1), (250, 152, 1), (-252, 150, 1)]
    with pen.clip(pen.fill(form, "#fbeddd", smooth=False, jitter=1.0)):
        pen.fill([(-260, 70, 1), (260, 10, 1), (260, 170, 1), (-260, 170, 1)], "#e7c5a2", smooth=False, jitter=0)
        crest(pen, -170, -60, 0.72)
        pen.fill(rect(-90, -104, 300, 26), INK, smooth=False, jitter=1.0)
        for r, w in enumerate((250, 200, 280)):
            pen.ink([(-90, -50 + r * 30), (-90 + w, -50 + r * 30)], 6, INK, 0.7, taper=(0, 0), wobble=0.6)
        sig = [(-70, 96), (-30, 60), (0, 108), (34, 64), (70, 104), (110, 70), (150, 100), (210, 84)]
        n = int(round(st.get("sign", 0.0) * (len(sig) - 1)))
        if n >= 1:
            pen.ink(sig[:n + 1], 5, taper=(0.4, 1.0))
    pen.ink(form, closed=True, smooth=False, breaks=3)
    pen.ink(rect(-232, -134, 464, 268), 2.2, FINE, 0.7, closed=True, smooth=False, breaks=2)


def dip_pen(pen, st):
    """Origin at the nib's point; the holder runs up and to the right."""
    pen.shape([(0, 0), (14, -40), (30, -52), (44, -44), (34, -26)], "#bfcdea", 2.4, breaks=0)
    pen.ink([(4, -6), (26, -38)], 1.8)
    pen.shape([(30, -52), (44, -44), (250, -330), (232, -344)], BRICK, 2.8, breaks=0)
    pen.fill(ellipse(240, -338, 13), OCHRE, jitter=0.4)


def bucket(pen, st):
    """A paint bucket, origin at the middle of its bottom."""
    body = [(-120, 0, 1), (-150, -250, 1), (150, -250, 1), (120, 0, 1)]
    with pen.clip(pen.fill(body, "#bfcdea", smooth=False, jitter=0.8)):
        pen.fill([(-160, -260, 1), (-60, -260, 1), (-50, 10, 1), (-160, 10, 1)], "#7390c9", smooth=False, jitter=0.6)
        pen.fill([(150, -250), (96, -250), (104, -150), (118, -110), (128, -160)], OCHRE, jitter=0.8)                 # a run of paint
        for y in (-200, -60):
            pen.ink([(-160, y), (160, y)], 3, taper=(0, 0))
    pen.ink(body, closed=True, smooth=False, breaks=2)
    pen.shape(ellipse(0, -250, 150, 26), "#7390c9", 3.2)
    pen.fill(ellipse(0, -246, 128, 16), OCHRE, jitter=0.5)
    pen.ink([(-150, -240), (-170, -380), (0, -440), (170, -380), (150, -240)], 4, taper=(0, 0))


def cash(pen, st):
    """A banded bundle of banknotes, origin at its centre."""
    n = int(st.get("n", 6))
    for k in range(n, -1, -1):
        note = [(-170 + k * 3, -84 + k * 6, 1), (170 + k * 3, -90 + k * 6, 1), (174 + k * 3, 80 + k * 6, 1), (-166 + k * 3, 86 + k * 6, 1)]
        pen.fill(note, "#f1d1a7" if k else "#f6ddbb", smooth=False, jitter=0.8)
        pen.ink(note, 2.6, closed=True, smooth=False, breaks=1)
    pen.ink(rect(-150, -70, 300, 140), 2.2, BRICK, 0.8, closed=True, smooth=False, breaks=2)
    pen.shape(ellipse(-84, 0, 40, 50), "#e7c98a", 2.4)
    pen.fill([(-104, 30), (-98, -10), (-84, -30), (-70, -10), (-64, 30)], BRICK, alpha=0.8, jitter=0.5)
    pen.text("1000", 70, -20, 46, BRICK)
    pen.ink([(10, 34), (130, 30)], 5, BRICK, 0.8, taper=(0.3, 0.3))
    pen.fill(rect(-20, -96, 56, 190), BRICK, smooth=False, jitter=0.8)                             # the band
    pen.ink([(-20, -94), (-20, 92)], 2.6, taper=(0, 0))
    pen.ink([(36, -94), (36, 92)], 2.6, taper=(0, 0))


def note(pen, st):
    form = [(-150, -76, 1), (150, -80, 1), (152, 76, 1), (-148, 80, 1)]
    pen.fill(form, "#f6ddbb", smooth=False, jitter=0.8)
    pen.ink(form, 2.8, closed=True, smooth=False, breaks=1)
    pen.ink(rect(-132, -62, 264, 124), 2.2, BRICK, 0.8, closed=True, smooth=False, breaks=2)
    pen.shape(ellipse(-76, 0, 34, 42), "#e7c98a", 2.4)
    pen.text("1000", 56, -8, 42, BRICK)


def wallet(pen, st):
    """An empty wallet, held open: origin at the fold."""
    for sx in (-1, 1):
        half = [(0, -120, 1), (sx * 190, -134), (sx * 204, 110), (0, 124, 1)]
        pen.shape(half, "#6a3a2a", 3.2)
        pen.fill([(sx * 16, -96, 1), (sx * 170, -106), (sx * 180, 10), (sx * 16, 16, 1)], "#37211b", jitter=0.6)
        pen.ink([(sx * 16, 16), (sx * 180, 10)], 2.6, taper=(0, 0))
    pen.ink([(0, -122), (0, 124)], 3.4, taper=(0, 0))


def moth(pen, st):
    f = st.get("flap", 0)
    for sx in (-1, 1):
        w = 34 if f else 14
        pen.shape([(0, -6), (sx * w, -30), (sx * (w + 12), -6), (sx * w * 0.8, 16), (0, 8)], "#c5d1ec", 2, breaks=0)
    pen.fill(ellipse(0, 0, 6, 16), "#39558f", jitter=0.3)


def suitcase(pen, st):
    body = [(-260, -150), (260, -150), (270, 150), (-270, 150)]
    for k in range(5):                                                # francs squeezed out of the lid
        x = -180 + k * 84
        pen.shape([(x - 44, -146, 1), (x - 36 + pen.rng.n(8), -196, 1), (x + 40 + pen.rng.n(8), -204, 1), (x + 46, -146, 1)], "#f6ddbb", 2.4,
                  smooth=False, breaks=0)
    with pen.clip(pen.fill(body, "#9a5a3a")):
        pen.fill([(-280, -160, 1), (-150, -160, 1), (-170, 160, 1), (-280, 160, 1)], "#6a3a2a", jitter=0.8)
        for x in (-150, 150):
            pen.fill(rect(x - 20, -160, 40, 320), "#5a2a22", smooth=False, jitter=0.6)
    pen.ink(body, closed=True, breaks=2)
    pen.ink([(-262, -90), (262, -90)], 3, taper=(0, 0))
    for x in (-150, 150):
        pen.shape(rect(x - 16, -106, 32, 34), OCHRE, 2.4, smooth=False, breaks=0)
    pen.ink([(-50, -150), (-40, -196), (40, -196), (50, -150)], 9, "#5a2a22", taper=(0, 0))
    for sx in (-1, 1):
        pen.shape([(sx * 268, 150, 1), (sx * 268, 106), (sx * 226, 150, 1)], OCHRE, 2.4, breaks=0)


def fish(pen, st):
    """The buyer, as his name has it: his waistcoat, his whiskers, his hat. Faces left; origin at the middle."""
    gape = st.get("gape", 1.0)
    tail = [(196, -8), (300, -130), (330, 0), (300, 130), (196, 8)]
    pen.shape(tail, BRICK, 3.2)
    for k in (-1, 0, 1):
        pen.ink([(220, k * 8), (306, k * 74)], 2.2, taper=(0.3, 1))
    pen.shape([(-40, -140), (40, -214), (140, -196), (120, -110)], BRICK, 3.2)                     # dorsal fin
    body = [(-270, 10), (-236, -84), (-120, -146), (40, -150), (160, -92), (226, 0), (160, 96), (40, 150), (-120, 150), (-236, 96)]
    bp = pen.fill(body, OCHRE)
    with pen.clip(bp):
        pen.plaid(bp, band=54, colors=(BRICK, "#ffe9cb"), w=3.4, angle=8, alpha=0.8)
        pen.fill([(-300, -160, 1), (-70, -160, 1), (-30, 0), (-70, 160, 1), (-300, 160, 1)], SKIN, jitter=1.0)            # the face
        pen.fill([(-300, 40, 1), (-60, 60), (-70, 160, 1), (-300, 160, 1)], SKIN_SH, jitter=0.8)
        pen.stipple(-120, 30, 50, 34, 60, color="#e2502e", alpha=0.75)
    pen.ink(body, closed=True, breaks=2)
    wk = pen.barbed([(-50, -40), (10, -70), (70, -30), (80, 40), (30, 90), (-30, 60)], WHISK, depth=13, pitch=10)       # a whisker for a fin
    pen.dashes(wk, row=13, pitch=14, length=(7, 12), w=2, angle=60, color=INK, alpha=0.85)
    eye(pen, -150, -44, 46, 44, wide=0.35, lid=0.06, pupil=8, gaze=(-0.4, 0.1), skin=SKIN, bags=1, crease=False)
    brow(pen, -200, -110, -104, -116, thick=13, arch=5, color=WHISK)
    lips = [(-272, -30 - 26 * gape), (-300, -18 - 18 * gape), (-292, 0), (-300, 18 + 18 * gape), (-272, 30 + 26 * gape), (-246, 0)]
    pen.shape(lips, LIP, 3)
    if gape > 0.3:
        pen.fill(ellipse(-276, 0, 12, 22 * gape), "#371a12", jitter=0.4)
    with pen.at(-170, -146, rot=-14, s=0.62):                         # the bowler
        poisson_hat(pen, {})


def hook(pen, st):
    """A fishing line with a thousand francs on it: origin at the hook's eye."""
    pen.ink([(0, -1700), (0, 0)], 3, "#f4dec4", taper=(0, 0))
    pen.ink([(0, 0), (0, 80), (-34, 118), (-70, 90), (-64, 56)], 7, "#d4def5", taper=(0, 1.2))
    pen.ink([(0, 0), (0, 80), (-34, 118), (-70, 90), (-64, 56)], 2.2, taper=(0, 1.2))
    with pen.at(-30, 150, rot=-12, s=0.8):
        note(pen, {})


def phone(pen, st):
    """A candlestick telephone, origin at the middle of its base."""
    pen.shape(ellipse(0, -20, 150, 40), "#132240", 3.4)
    pen.shape([(-90, -30), (-60, -110), (60, -110), (90, -30)], "#192d55", 3.2)
    pen.shape([(-30, -110), (-24, -470), (24, -470), (30, -110)], "#132240", 3.2)
    pen.ink([(12, -130), (10, -450)], 4, "#5c78ad", taper=(0.6, 0.6))
    pen.shape([(-40, -470), (-34, -520), (34, -520), (40, -470)], OCHRE, 3)
    pen.shape([(-30, -520), (-110, -600), (-150, -560), (-70, -480)], "#132240", 3.2)             # the mouthpiece
    pen.shape(ellipse(-134, -584, 46, 30, rot_deg=45), "#192d55", 3)
    pen.ink([(24, -420), (120, -430), (140, -400)], 9, OCHRE, taper=(0, 0.3))                     # the hook for the receiver
    pen.fill(ellipse(0, -60, 44), "#f4dec4", jitter=0.4)
    pen.ink(ellipse(0, -60, 44), 2.6, closed=True, breaks=1)
    pen.fill(ellipse(0, -60, 8), "#132240", jitter=0.3)


def receiver(pen, st):
    """Origin at the ear end; it hangs down from there."""
    pen.shape([(-30, 0), (-48, 40), (-26, 70), (-22, 250), (-40, 300), (40, 300), (22, 250), (26, 70), (48, 40), (30, 0)], "#132240", 3.2)
    pen.ink([(10, 80), (8, 240)], 4, "#5c78ad", taper=(0.6, 0.6))
    pen.shape(ellipse(0, 4, 40, 14), OCHRE, 2.8)


def liner(pen, st):
    """An ocean liner, origin at the middle of its waterline."""
    hull = [(-470, 0, 1), (-520, -120, 1), (420, -120, 1), (520, -150, 1), (470, 0, 1)]
    with pen.clip(pen.fill(hull, "#132240", smooth=False, jitter=0.8)):
        pen.fill(rect(-540, -36, 1080, 40), BRICK, smooth=False, jitter=0.5)
    pen.ink(hull, closed=True, smooth=False, breaks=2)
    pen.shape(rect(-400, -190, 760, 72), "#f8e8d5", 3.2, smooth=False)
    pen.shape(rect(-320, -246, 560, 58), "#f8e8d5", 3.2, smooth=False)
    for x in range(-370, 350, 52):
        pen.fill(ellipse(x, -154, 10), "#2f4c84", jitter=0.3)
    for x in range(-290, 230, 60):
        pen.fill(rect(x, -230, 26, 26), "#2f4c84", smooth=False, jitter=0.4)
    for x in (-220, -40, 140):
        fn = [(x - 44, -246, 1), (x - 36, -420, 1), (x + 52, -420, 1), (x + 44, -246, 1)]
        with pen.clip(pen.fill(fn, OCHRE, smooth=False, jitter=0.6)):
            pen.fill(rect(x - 60, -430, 130, 54), "#132240", smooth=False, jitter=0.5)
        pen.ink(fn, closed=True, smooth=False, breaks=1)
    pen.ink([(-440, -120), (-430, -400)], 5, taper=(0, 0.6))
    pen.ink([(380, -130), (390, -380)], 5, taper=(0, 0.6))
    pen.ink([(-430, -400), (-220, -424), (140, -424), (390, -380)], 2, taper=(0, 0))


def medal(pen, st):
    for a in (-24, 24):
        with pen.at(0, 0, rot=a):
            pen.shape([(-16, 20, 1), (16, 20, 1), (20, 120), (0, 100), (-20, 120)], BRICK, 2.6, breaks=0)
    pts = []
    for k in range(24):
        a = math.tau * k / 24
        rr = 50 if k % 2 == 0 else 38
        pts.append((rr * math.cos(a), rr * math.sin(a), 1))
    pen.shape(pts, BRICK, 2.8, smooth=False)
    pen.shape(ellipse(0, 0, 26), OCHRE, 2.6)
    pen.glint(-8, -8, 9)


def hanky(pen, st):
    pen.shape([(-70, -30), (-30, -64), (30, -50), (76, -20), (60, 40), (10, 70), (-50, 50)], "#fbeddd", 3)
    pen.ink([(-30, -20), (0, 10), (-10, 44)], 2.2, FINE, 0.7)
    pen.ink([(30, -20), (20, 20)], 2.2, FINE, 0.7)


def big_hand(skin, cuff, sleeve, stripe=False, ring=False):
    def draw(pen, st):
        sl = [(-112, 40, 1), (112, 40, 1), (150, 470, 1), (-150, 470, 1)]
        sp = pen.fill(sl, sleeve, smooth=False, jitter=0.8)
        if stripe:
            pinstripe(pen, sp)
        pen.ink([sl[0][:2], sl[3][:2]], taper=(0, 0))
        pen.ink([sl[1][:2], sl[2][:2]], taper=(0, 0))
        hand(pen, st.get("pose", "open"), skin, 3.0, cuff=cuff, ring=ring)
    return draw


CHANDELIER = prop("chandelier", chandelier, (-330, -10, 330, 480))
TAG = prop("tag", tag, (-190, -10, 190, 580))
NEWS = prop("news", news, (-400, -510, 400, 510))
ENGRAVING = prop("engraving", engraving, (-340, -1520, 340, 20))
STAMP = prop("stamp", stamp, (-100, -330, 100, 10))
LETTER = prop("letter", letter, (-290, -380, 290, 380))
CARD = prop("card", card, (-270, -170, 270, 170))
DIP_PEN = prop("dip_pen", dip_pen, (-10, -360, 270, 10))
BUCKET = prop("bucket", bucket, (-190, -460, 190, 20))
CASH = prop("cash", cash, (-190, -120, 220, 140))
NOTE = prop("note", note, (-170, -100, 170, 100))
WALLET = prop("wallet", wallet, (-220, -150, 220, 140))
MOTH = prop("moth", moth, (-60, -40, 60, 30))
SUITCASE = prop("suitcase", suitcase, (-290, -220, 290, 170))
FISH = prop("fish", fish, (-320, -290, 350, 180))
HOOK = prop("hook", hook, (-170, -1720, 120, 260))
PHONE = prop("phone", phone, (-200, -640, 200, 40))
RECEIVER = prop("receiver", receiver, (-60, -20, 60, 320))
LINER = prop("liner", liner, (-540, -440, 540, 20))
MEDAL = prop("medal", medal, (-70, -70, 70, 140))
HANKY = prop("hanky", hanky, (-90, -80, 90, 90))
L_HAND = prop("lustig_hand", big_hand(SKIN, CREAM, SUIT, stripe=True, ring=True), (-340, -620, 320, 480))
P_HAND = prop("poisson_hand", big_hand(mix(SKIN, SKIN_SH, 0.3), CREAM, P_JACKET), (-340, -620, 320, 480))
F_HAND = prop("forger_hand", lambda pen, st: hand(pen, "hold", mix(SKIN, SKIN_SH, 0.25), 2.4, cuff="#5973a8"), (-260, -300, 130, 140))
GRIP = prop("grip", lambda pen, st: hand(pen, "hold", SKIN, 2.3, cuff=CREAM), (-250, -290, 130, 130))

for _p in (FORGER, COP, L_HAND, P_HAND, F_HAND, GRIP, FISH):
    _p.lit(*SUN)
