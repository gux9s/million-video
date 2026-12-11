# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["skia-python", "numpy"]
# ///
"""He Sold the Eiffel Tower for Scrap: Victor Lustig, Paris, 1925. A 62-second TikTok story.

    uv run build.py cast        # out/cast.jpg: the head drawings and the palette
    uv run build.py stills      # one still per shot + out/sheet.jpg
    uv run build.py render      # out/video.mp4 (silent picture)

The drawings (palette, sets, cast, props) live in art.py next to this file; this file is the shot list.
Every cut sits on one of the narrator's words (words.json: eleven.py voice, then voice.py tighten).
The block at the top tells uv which packages to fetch: keep it.
"""
import json
import math
import os

import art  # noqa: F401  (finds the cel engine and puts it on sys.path)
from cel import *  # noqa: E402,F403
from art import *  # noqa: E402,F403

# ------------------------------------------------------------------ the clock
WORDS = json.load(open(os.path.join(HERE, "words.json")))
LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")) if l.strip()]
_IDX, _k = [], 0
for _l in LINES:
    _IDX.append(_k)
    _k += len(_l)
FPS = 30


def said(line, n=0):
    """The second at which word n of script line `line` starts."""
    return WORDS[_IDX[line] + n]["s"]


def cut(line, n=0):
    """A cut lands two frames before the word, on the frame grid, so the picture never drifts off the voice."""
    return max(0.0, round((said(line, n) - 0.07) * FPS) / FPS)


CUTS = [("sale", 0.0), ("tag", cut(0, 4)), ("scrap", cut(1)), ("paris", cut(2)), ("victor", cut(2, 2)), ("notown", cut(3)), ("paper", cut(4)), ("cracks", cut(5)),
        ("paint", cut(5, 7)), ("forger", cut(6)), ("letter", cut(7)), ("title", cut(7, 2)), ("deputy", cut(8)), ("invitations", cut(9)), ("hotel", cut(9, 5)),
        ("gentlemen", cut(10)), ("hush", cut(10, 6)), ("leans", cut(11)), ("nervous", cut(12)), ("sighs", cut(13)), ("wallet", cut(13, 3)), ("bribe", cut(14)), ("sure", cut(15)),
        ("credentials", cut(15, 5)), ("pays", cut(16)), ("luggage", cut(17)), ("austria", cut(17, 4)), ("waits", cut(18)), ("ashamed", cut(19, 3)), ("fish", cut(20)), ("back", cut(21)),
        ("again", cut(22)), ("police", cut(23)), ("gone", cut(24)), ("america", cut(24, 4)), ("rivet", cut(25)), ("anyway", cut(26)),
        ("sold", round((WORDS[-1]["e"] + 0.53) * FPS) / FPS)]
END = round((WORDS[-1]["e"] + 1.7) * FPS) / FPS
START = dict(CUTS)
DUR = {n: round((CUTS[i + 1][1] if i + 1 < len(CUTS) else END) - t, 4) for i, (n, t) in enumerate(CUTS)}

film = Film(out=os.path.join(HERE, "out"), seed="eiffel", fps=FPS, whoosh=False)     # scene changes stay silent


def rel(name):
    """word time -> seconds into the shot `name`."""
    s = START[name]
    return lambda line, n=0: said(line, n) - s


def shot(name, into="cut", sfx=(), **kw):
    return film.shot(name, DUR[name], into=into, sfx=[(max(0.0, round(t, 3)), s) for t, s in sfx], **kw)


# ------------------------------------------------------------------ helpers
ARMS = ("upper_l", "fore_l", "hand_l", "cuff_l", "upper_r", "fore_r", "hand_r", "cuff_r")
COOL = grade(mul=(0.72, 0.74, 1.0), add=(0.0, 0.0, 0.05))
SLEEVE = prop("sleeve", lambda pen, st: pinstripe(pen, limb(pen, 0, 0, 0, 900, 190, 270, SUIT)), (-160, -20, 160, 920))
D_HAND = prop("dealer_hand", big_hand(mix(SKIN, SKIN_SH, 0.2), "#c5d1ec", "#192d55"), (-340, -620, 320, 480))


def _fan(pen, st):
    for k in range(5):
        with pen.at(0, 0, rot=-58 + k * 27):
            with pen.at(0, -190):
                note(pen, {})


FAN = prop("fan", lambda pen, st: (pen.c.rotate(-90), _fan(pen, st)), (-420, -420, 420, 200))
PRINT = Set("print", bg="#e3c8a8")


@PRINT.layer("page", box=BOX, depth=1.0)
def print_page(pen):
    pen.fill(rect(-300, -300, 1680, 2520), "#e9d0b1", smooth=False, jitter=0)
    for r in range(64):                                             # the dots of a cheap halftone
        for c in range(44):
            x, y = -300 + c * 39 + (19 if r % 2 else 0), -300 + r * 39
            pen.fill(ellipse(x, y, 3.2 + 2.4 * (y / 2200.0)), "#cdb98c", jitter=0)
    pen.ink(rect(40, 150, 1000, 1700), 7, closed=True, smooth=False, breaks=3)
    pen.ink(rect(62, 172, 956, 1656), 2.6, closed=True, smooth=False, breaks=3)


def face(E, a, b=None, k=0.0, t=0.0, seed=1, **kw):
    """Expression a (or a blend a -> b), with a blink on top."""
    e = dict(E[a] if isinstance(a, str) else a)
    if b is not None:
        e = mixd(e, E[b] if isinstance(b, str) else b, k)
    e.update(kw)
    e["open"] = e["open"] * (1 - blink(t, seed))
    return e


def talk(e, t2, t0, t1, amount=22.0):
    """Flap the jaw between two moments, on twos."""
    if t0 <= t2 < t1:
        e["jaw"] = e.get("jaw", 0) * 0.3 + amount * abs(math.sin((t2 - t0) * 19))
        e["part"] = max(e.get("part", 0), 6)
    return e


def glow(fr, x, y, r=320, depth=1.0, col="#ffc496", a=0.5):
    with fr.on(depth, "glow") as pen:
        pen.glow(x, y, r * (1 + 0.035 * wiggle(fr.t2, 0.7)), col, a, blend="screen")


def puff(pen, x, y, r, a=0.9, col="#fdeadb"):
    pen.fill([(x - r, y), (x - r * 0.6, y - r * 0.8), (x, y - r), (x + r * 0.7, y - r * 0.7), (x + r, y), (x + r * 0.5, y + r * 0.7),
              (x - r * 0.5, y + r * 0.7)], col, alpha=a, jitter=1.2)


WIN = WINDOW_LIGHT
BARS = ([(760, -200), (960, -200), (330, 1700), (130, 1700)], [(1040, -200), (1130, -200), (560, 1700), (470, 1700)])


def paris_layers(fr, *names):
    """Paris, with the far skyline and the foreground lamp a little out of focus."""
    for name in names:
        if name == "far":
            fr.layer(PARIS.layers["horizon"], blur=3.0)
        if name == "lamp":
            fr.layer(PARIS.layers[name], blur=5.0, dx=65, alpha=.77)
        else:
            fr.layer(PARIS.layers[name], blur=1.6 if name == "far" else 0.0)


def take(name):
    """A generated take for this shot, if one has been dropped into hybrid/ (see hybrid/PROMPTS.md)."""
    return os.path.join(HERE, "hybrid", name + ".mp4")


def open_arms(p, k, wide=900, high=-1150):
    for side, sx in (("l", -1), ("r", 1)):
        S = p.parts["upper_" + side].at
        reach(p, side, lerp(S[0] + sx * 40, sx * wide, k), lerp(S[1] + 930, high, k), fingers=-sx * lerp(0, 105, k), pose="open")


# ================================================================== the film
# 1 ---------------------------------------------------------------- A man is selling the Eiffel Tower.
w = rel("sale")


@shot("sale", "cut", [(0.0, "Paris square ambience in the 1920s, distant motor cars, pigeons, light breeze"),
                      (w(0, 3), "cartoon ta-da, two muted trumpet notes, short")])
def sale(fr, w=w):
    t, t2 = fr.t, fr.t2
    if fr.clip(take("sale"), start=0.1, speed=1.25):                             # hybrid: a generated take, if there is one
        return
    fr.camera3(540 + ease(t, 0, fr.dur, -70, 40), 960 - ease(t, 0, fr.dur, 70, 0, "out"), z=ease(t, 0, fr.dur, -430, 40, "out"),
               tilt=ease(t, 0, fr.dur, 2.5, 0, "out"), pan=ease(t, 0, fr.dur, -1.5, 1.0))
    paris_layers(fr, "sky", "far", "tower")
    TAG.set("main", st={"sold": False})
    fr.puppet(TAG, 624, 356, depth=4.5, rot=-14 + 8 * math.sin(t2 * 2.6), scale=0.95)
    paris_layers(fr, "roofs", "rail")
    fr.plane(PARIS.layers["paving"], *PAVING)
    k = snap(t2, w(0, 3), 0, 1, over=0.2, settle=0.3, antic=0.1)
    rest(LUSTIG, t)
    LUSTIG.set("head", rot=lerp(2, -5, k), st=face(LUSTIG_E, "neutral", "pitch", k, t, 1, turn=0.45 * k))
    reach(LUSTIG, "r", lerp(470, 960, k), lerp(-40, -1330, k), fingers=lerp(0, -150, k), pose="open")
    fr.floor_shadow(LUSTIG, 300, 1380, foot=1114, floor=PAVING, scale=0.36, sun=(0.9, -0.42), length=0.55)
    fr.puppet(LUSTIG, 300, 1380, scale=0.36)
    paris_layers(fr, "lamp")


def price_tag(fr, sold=False):
    """Match the two sides of the story on the same swinging price tag."""
    fr.camera(540, 960, zoom=1 + 0.035 * fr.u)
    fr.layers(GIRDER)
    TAG.set("main", st={"sold": sold})
    fr.puppet(TAG, 510, 245, scale=1.65, rot=-7 + 7 * math.sin(fr.t * 3.2))


@shot("tag")
def tag_detail(fr):
    price_tag(fr)


# 2 ---------------------------------------------------------------- For scrap.
@shot("scrap", "zoom", [(0.1, "heavy iron girder crashes onto a pile of scrap metal")])
def scrap(fr):
    t = fr.t
    hit = snap(t, 0.1, 0, 1, over=0.5, settle=0.2)
    fr.camera(790, 1440, zoom=1.2 + 0.05 * hit + 0.04 * fr.u, shake=shake(t, 0.1, 24, 0.35, 3))
    paris_layers(fr, "sky", "far")
    fr.layers(YARD, "fence")
    y = lerp(500, 1500, clamp(t / 0.1) ** 2) - 30 * math.sin(math.pi * clamp((t - 0.1) / 0.22)) * (t > 0.1)
    with fr.on(1.0, "girder") as pen:
        with pen.at(820, y, rot=lerp(34, 24, hit)):
            ibeam(pen, -300, 0, 300, 0, 78, YARD_LIT)
    fr.layers(YARD, "heap")
    if t > 0.1:
        a = clamp((t - 0.1) / 0.5)
        with fr.on(1.0, "dust%d" % int(fr.t2 * 12)) as pen:
            for dx in (-260, -90, 120, 300):
                puff(pen, 820 + dx * (1 + a), 1560 - 120 * a, 50 + 90 * a, 0.8 * (1 - a))


# 3 ---------------------------------------------------------------- Paris, 1925.
@shot("paris", "whip-u", [(0.12, "one distant church bell toll, warm")])
def paris(fr):
    t = fr.t
    fr.camera(560 + 14 * math.sin(t), ease(t, 0, fr.dur, 700, 980, "out"), zoom=ease(t, 0, fr.dur, 1.32, 1.0, "out"))
    fr.layer(PARIS.layers["sky"], dx=-30 * t)
    paris_layers(fr, "far", "tower", "roofs")
    with fr.on(6.0, "birds") as pen:
        flap = int(fr.t2 * 12) % 2
        for i in range(4):
            x, y = -80 + t * 240 + i * 63 + 24 * math.sin(i * 2.1), 760 - t * 90 + 56 * math.sin(i * 1.7) - i * 14
            pen.ink([(x - 15, y - (9 if flap else -4)), (x, y), (x + 15, y - (10 if flap else -5))], 3, "#2f4c84")


# 4 ---------------------------------------------------------------- His name is Victor Lustig.
w = rel("victor")


@shot("victor", "whip", [(w(2, 5), "sly clarinet slide up, short, cartoon")])
def victor(fr, w=w):
    t, t2 = fr.t, fr.t2
    fr.camera(540 + 8 * math.sin(t * 1.1), 960, zoom=ease(t, 0, fr.dur, 1.0, 1.08))
    fr.layer(PARIS.layers["sky"])
    fr.layer(PARIS.layers["tower"], blur=5, dx=240, dy=80)
    fr.layer(PARIS.layers["roofs"], blur=6, dy=40)
    k = snap(t2, w(2, 5), 0, 1, over=0.2, settle=0.3, antic=0.08)              # the hat comes off on his own name
    rest(LUSTIG, t)
    LUSTIG.set("head", rot=lerp(-1, 4, k), dy=-8 * k, st=face(LUSTIG_E, "neutral", "smug", ease(t2, w(2, 5), w(2, 5) + 0.2), t, 2, turn=lerp(-0.25, 0.2, k)))
    tip_hat(LUSTIG, k, "r", head_rot=lerp(-1, 4, k), head_dy=-8 * k)
    fr.puppet(LUSTIG, 500, 2640, scale=1.28)


# 5 ---------------------------------------------------------------- He does not own the tower.
w = rel("notown")


@shot("notown", "whip-r", [(w(3, 2), "comic slide whistle going down, short")], cap_y=0.72)
def notown(fr, w=w):
    t, t2 = fr.t, fr.t2
    fr.camera3(540 + ease(t, 0, fr.dur, 90, -70), 950, z=ease(t, 0, fr.dur, -220, 60), pan=ease(t, 0, fr.dur, 2.5, -2.0))
    paris_layers(fr, "sky", "far")
    fr.layer(PARIS.layers["tower"], dx=-250)
    paris_layers(fr, "roofs", "rail")
    fr.plane(PARIS.layers["paving"], *PAVING)
    k = snap(t2, w(3, 2), 0, 1, over=0.22, settle=0.3, antic=0.08)              # the shrug
    rest(LUSTIG, t)
    innocent = ex(L0, smile=-0.45, skew=0, lid=0.72, bi=-18, bo=6, gy=0.2)
    LUSTIG.set("head", rot=lerp(0, 9, k), dy=6 * k, st=face(LUSTIG_E, "neutral", innocent, k, t, 3, turn=-0.5 * k))
    for side, sx in (("l", -1), ("r", 1)):
        reach(LUSTIG, side, sx * lerp(450, 800, k), lerp(-20, -860, k), fingers=-sx * lerp(0, 95, k), pose="palm" if k > 0.5 else "relaxed")
    fr.floor_shadow(LUSTIG, 690, 1380, foot=1114, floor=PAVING, scale=0.36, sun=(0.9, -0.42), length=0.55)
    fr.puppet(LUSTIG, 690, 1380, scale=0.36)


# 6 ---------------------------------------------------------------- He owns a newspaper.
@shot("paper", "whip", [(0.08, "newspaper snapped open, crisp paper")])
def paper(fr):
    t, t2 = fr.t, fr.t2
    k = snap(t2, 0.08, 0, 1, over=0.25, settle=0.3)
    fr.camera(540, 960, zoom=ease(t, 0, fr.dur, 1.0, 1.07))
    fr.layer(PARIS.layers["sky"])
    fr.layer(PARIS.layers["roofs"], blur=8, dy=-300)
    kx = lerp(0.16, 1.0, k)
    for sx in (-1, 1):
        fr.puppet(SLEEVE, 540 + sx * 520 * kx, 1520, rot=-sx * 8)
    NEWS.set("main", sx=kx)
    fr.puppet(NEWS, 540, 930, rot=lerp(-7, 1.5, k) + 1.2 * math.sin(t * 5), scale=1.22)
    for sx in (-1, 1):
        fr.puppet(GRIP, 540 + sx * 510 * kx, 1470, rot=sx * 8, flip=sx < 0)


# 7 ---------------------------------------------------------------- It says the tower is falling apart,
w = rel("cracks")


@shot("cracks", "zoom", [(w(5, 3), "stone cracking sharply, then crumbs falling")])
def cracks(fr, w=w):
    t, t2 = fr.t, fr.t2
    t0 = w(5, 3)
    fr.camera(540 + 6 * math.sin(t * 1.3), 960, zoom=ease(t, 0, fr.dur, 1.0, 1.12), shake=shake(t, t0, 10, 0.3, 2))
    fr.layers(PRINT)
    tilt = ease(t2, t0, fr.dur, 0, 6.0, "in")
    fr.puppet(ENGRAVING, 540, 1800, rot=tilt)
    with fr.on(1.0, "cracks") as pen:
        with pen.at(540, 1800, rot=tilt):
            for i, (x, y, a, ln, d) in enumerate(((-150, -250, 250, 340, 0.0), (120, -520, -40, 300, 0.1), (-30, -900, 200, 240, 0.26),
                                                  (70, -150, 20, 280, 0.18))):
                k = ease(t2, t0 + d, t0 + d + 0.4, 0, 1, "out")
                if k > 0:
                    pen.reseed("crack%d" % i)
                    pen.crack(x, y, a, ln * k, w=6, branch=0, color="#3a2018")
            for i in range(7):                                              # rivets letting go
                tt = t2 - t0 - 0.05 * i
                if tt > 0:
                    x, y = (-120 + 40 * i) + (60 * i - 180) * tt, -300 - 90 * i + 900 * tt * tt - 200 * tt
                    pen.fill(ellipse(x, y, 9), "#3a2018", jitter=0.3)


# 8 ---------------------------------------------------------------- and Paris can barely afford the paint.
w = rel("paint")


@shot("paint", "whip", [(w(5, 10), "empty tin paint bucket knocked over, hollow clank"), (w(5, 13), "one drop of paint, plop")])
def paint(fr, w=w):
    t, t2 = fr.t, fr.t2
    px, py = 474, 1240                                                      # a spot on the tower's left leg, in its own layer
    fr.camera(540 + (px - 540) * 4.5 + 30 * fr.u, 960 + (py - 960) * 4.5 - 40 * fr.u, zoom=2.5)
    paris_layers(fr, "sky", "tower")
    fr.camera(540, 960, zoom=1.0 + 0.04 * fr.u)
    with fr.on(1.0, "scaffold") as pen:                                     # a painter's plank, hung on two ropes
        for x in (120, 600):
            pen.ink([(x, -100), (x + 6, 1500)], 9, "#8a4a32", taper=(0, 0))
        pen.planks(-300, 1500, 1010, 96, n=1, vertical=False, base="#c98a5a")
        pen.ink(rect(-300, 1500, 1010, 96), 4, closed=True, smooth=False, breaks=2)
        pen.fill(rect(-300, 1580, 1010, 16), "#8a4a32", smooth=False, jitter=0.4)
    t0 = w(5, 10)
    k = snap(t2, t0, 0, 1, over=0.16, settle=0.4, antic=0.12)
    fr.puppet(BUCKET, lerp(470, 430, k), lerp(1500, 1262, k), rot=95 * k, scale=1.5)
    td = t - t0 - 0.3
    if td > 0:                                                              # all the paint there is
        y = 1505 + 2600 * td * td
        with fr.on(1.0, "drop") as pen:
            pen.shape([(790, y - 44), (810, y), (790, y + 22), (770, y)], OCHRE, 3, breaks=0)
    else:
        with fr.on(1.0, "drop") as pen:
            pen.shape(ellipse(790, 1498, 12 * clamp((t - t0) / 0.3), 16 * clamp((t - t0) / 0.3)), OCHRE, 2.6, breaks=0)


# 9 ---------------------------------------------------------------- So Lustig hires a forger.
w = rel("forger")


@shot("forger", "whip", [(0.0, "silence"), (0.42, "thick wad of banknotes slapped on a wooden desk"),
                         (w(6, 4), "low sly chuckle, old man, short")], cap_y=0.745)
def forger(fr, w=w):
    t, t2 = fr.t, fr.t2
    fr.camera(540 + ease(t, 0, fr.dur, -14, 14), 1010, dolly=ease(t, 0, fr.dur, 0, 0.1))
    fr.layers(DEN, "wall")
    k = snap(t2, 0.42, 0, 1, over=0.2, settle=0.3)                           # the money lands
    g = ease(t2, w(6, 4) - 0.1, w(6, 4) + 0.1)
    FORGER.reset()
    FORGER.lit(0.9, -0.25)
    FORGER.set("head", rot=lerp(9, -7, k), dy=4 * math.sin(t2 * 30) * (1 - k), st={"grin": round(g * 5) / 5, "up": 1 if k > 0.5 else 0})
    FORGER.set("arm", rot=lerp(26 + 5 * math.sin(t2 * 31), 20, k))
    fr.puppet(FORGER, 430, 1600, scale=1.3, skip=("arm", "hand"))
    fr.layers(DEN, "desk")
    glow(fr, 960, 1340, 330)
    fr.puppet(DIP_PEN, 560 + 8 * math.sin(t2 * 31) * (1 - k), 1672, rot=-24, scale=0.5)
    fr.puppet(FORGER, 430, 1600, scale=1.3, only=("arm", "hand"))
    fr.puppet(CASH, lerp(1500, 760, k), lerp(1180, 1606, k), rot=lerp(-30, 6, k), scale=0.8)
    off = ease(t2, 0.75, 1.15, 0, 1, "in")
    fr.puppet(L_HAND, lerp(1750, 1010, k) + 500 * off, lerp(1150, 1560, k) - 120 * off, rot=-98, scale=0.6, depth=0.9)


# 10 --------------------------------------------------------------- Official letterhead.
w = rel("letter")
_TS = max(0.2, w(7, 1) - 0.02)


@shot("letter", "whip", [(_TS, "heavy rubber stamp thumps down on paper")])
def letter_(fr, ts=_TS):
    t, t2 = fr.t, fr.t2
    hit = snap(t, ts, 0, 1, over=0.5, settle=0.2)
    fr.camera(540, 960, zoom=1.0 + 0.04 * fr.u + 0.05 * hit, shake=shake(t, ts, 20, 0.3, 5))
    fr.layers(TOP, "wood")
    LETTER.set("main", st={"seal": 1 if t >= ts else 0})
    fr.puppet(LETTER, 530, 960, rot=-4, scale=1.5)
    y = lerp(520, 1330, ease(t, ts - 0.2, ts, 0, 1, "in")) if t < ts + 0.12 else lerp(1330, 760, ease(t, ts + 0.12, ts + 0.5, 0, 1, "out"))
    x = 338 if t < ts + 0.12 else lerp(338, 460, ease(t, ts + 0.12, ts + 0.5))
    fr.puppet(STAMP, x, y, rot=-6, scale=1.5)
    fr.puppet(F_HAND, x + 30, y - 300, rot=-84, scale=1.0)


# 11 --------------------------------------------------------------- An official title.
@shot("title", "whip-r", [(0.12, "fountain pen signs a name with a flourish, scratchy")])
def title(fr):
    t, t2 = fr.t, fr.t2
    fr.camera(540 + 10 * fr.u, 960, zoom=ease(t, 0, fr.dur, 1.02, 1.1))
    fr.layer(TOP.layers["wood"], dx=160, dy=-140)
    p = ease(t2, 0.12, fr.dur - 0.25)
    CARD.set("main", st={"sign": round(p * 7) / 7})
    fr.puppet(CARD, 520, 900, rot=3, scale=1.8)
    sig = [(-70, 96), (-30, 60), (0, 108), (34, 64), (70, 104), (110, 70), (150, 100), (210, 84)]
    u = p * (len(sig) - 1)
    i = min(len(sig) - 2, int(u))
    sx, sy = lerp(sig[i][0], sig[i + 1][0], u - i), lerp(sig[i][1], sig[i + 1][1], u - i)
    tx, ty = 520 + 1.8 * sx, 900 + 1.8 * sy + 10
    fr.puppet(DIP_PEN, tx, ty, rot=6 * math.sin(t2 * 20), scale=1.5)
    fr.puppet(F_HAND, tx + 250, ty - 250, rot=-36, scale=1.0)


# 12 --------------------------------------------------------------- Deputy Director-General of Posts and Telegraphs.
w = rel("deputy")


@shot("deputy", "zoom", [(w(8, 1), "pompous fanfare, two muted trumpets, short, comic"), (w(8, 4), "bright idea ding, small bell")])
def deputy(fr, w=w):
    t, t2 = fr.t, fr.t2
    fr.camera3(540 + ease(t, 0, fr.dur, -60, 60), 960 - ease(t, 0, fr.dur, 0, 24), z=ease(t, 0, fr.dur, 0, 140), pan=ease(t, 0, fr.dur, -2.0, 2.0))
    salon_room(fr, dx=250, dy=60, blur=6)
    k = snap(t2, w(8, 1), 0, 1, over=0.2, settle=0.35, antic=0.1)             # he swells into the title
    m = snap(t2, w(8, 4), 0, 1, over=0.35, settle=0.25)                       # and decorates himself
    rest(LUSTIG, t, arm=7, light=WIN)
    LUSTIG.set("hat", hide=True)
    LUSTIG.set("body", sy=1 + 0.035 * k)
    LUSTIG.set("head", rot=-5 * k, dy=-12 * k, st=face(LUSTIG_E, "neutral", "smug", k, t, 4, turn=lerp(-0.3, 0.25, k)))
    if k < 0.5:
        reach(LUSTIG, "r", 70 + 5 * math.sin(t2 * 16), -900, fingers=160, pose="cup", z=9)         # straightening the tie
    fr.puppet(LUSTIG, 540, 2360, scale=1.05)
    fr.shafts(BARS, alpha=0.16)
    if m > 0:
        fr.puppet(MEDAL, 300, 1350 - 36 * k, scale=m, rot=-6)
        with fr.on(1.0, "ping") as pen:
            pen.glint(284, 1330 - 36 * k, 26 * (2 - m) * m + 8 * math.sin(t2 * 30))


# 13 --------------------------------------------------------------- He invites the city's scrap dealers to an expensive hotel.
@shot("invitations", "cut", [(0.12, "paper envelopes sliding across a desk")])
def invitations(fr):
    fr.camera(540, 960, zoom=1 + 0.04 * fr.u)
    fr.layers(TOP, "wood")
    LETTER.set("main", st={"seal": 1})
    for i, angle in enumerate((-16, -3, 10)):
        slide = ease(fr.t, i * 0.15, i * 0.15 + 0.36, 0, 1, "out")
        fr.puppet(LETTER, 260 + 150 * i - 480 * (1 - slide),
                  840 + 95 * i, scale=1.05, rot=angle - 18 * (1 - slide))


def salon_wide(fr, t, t2, k, kinds, look="pitch"):
    salon_room(fr, depth=1.5)
    fr.puppet(CHANDELIER, 400, -160, depth=1.3, rot=3 * math.sin(t * 1.7), scale=1.25)
    rest(LUSTIG, t, light=WIN)
    LUSTIG.set("hat", hide=True)
    LUSTIG.set("head", rot=-3 * k, st=face(LUSTIG_E, "neutral", look, k, t, 5))
    open_arms(LUSTIG, k)
    fr.cast(LUSTIG, 440, 1565, dx=-90, dy=24, depth=1.5, scale=0.5, alpha=0.38)
    fr.puppet(LUSTIG, 440, 1565, scale=0.5, skip=ARMS)
    fr.layers(SALON, "table")
    fr.puppet(LUSTIG, 440, 1565, scale=0.5, only=ARMS)
    fr.shafts(BARS, alpha=0.2)
    for i, (x, kind) in enumerate(zip((140, 560, 960), kinds)):
        fr.puppet(DEALERS[kind], x, 2170 + 6 * breathe(t, 2.2 + 0.4 * i, i * 0.37), depth=0.62, scale=1.2, rot=1.6 * math.sin(t * 1.3 + i * 2))


@shot("hotel", "whip", [(0.0, "hotel salon, a few men murmuring, glasses clinking, 1920s"), (0.13, "champagne cork pop")])
def hotel(fr):
    t, t2 = fr.t, fr.t2
    fr.camera3(540 + ease(t, 0, fr.dur, -160, 40), 960 + ease(t, 0, fr.dur, -40, 10), z=ease(t, 0, fr.dur, -640, 130, "out"),
               pan=ease(t, 0, fr.dur, -7.0, 1.0, "out"), tilt=ease(t, 0, fr.dur, 2.0, 0.0, "out"))
    salon_wide(fr, t, t2, snap(t2, 0.13, 0, 1, over=0.2, settle=0.3, antic=0.08), (0, 1, 2))


# 14 --------------------------------------------------------------- Gentlemen. The tower is coming down. Tell no one.
w = rel("gentlemen")


@shot("gentlemen", "cut", [(w(10, 4), "low timpani thud, single")], cap_y=0.72)
def gentlemen(fr, w=w):
    t, t2 = fr.t, fr.t2
    b2, b3, b4 = w(10, 1), w(10, 4), w(10, 6)
    k4 = snap(t2, b4, 0, 1, over=0.2, settle=0.3, antic=0.08)
    fr.camera3(540 + 40 * math.sin(t * 0.8), 940, z=ease(t, 0, fr.dur, 0, 120) + 90 * snap(t, b4, 0, 1, over=0.3, settle=0.2),
               pan=2.0 * math.sin(t * 0.8))
    salon_room(fr, dx=150)
    rest(LUSTIG, t, light=WIN)
    LUSTIG.set("hat", hide=True)
    tn = 0.6 * snap(t2, b2, 0, 1, over=0.15, settle=0.25) * (1 - snap(t2, b3, 0, 1, over=0.1, settle=0.25)) - 0.3 * k4
    e = face(LUSTIG_E, "pitch", "hush", k4, t, 6, turn=tn)
    e = talk(talk(e, t2, w(10, 0), w(10, 0) + 0.5), t2, b2, b4 - 0.25)
    LUSTIG.set("head", rot=lerp(-3, 5, k4), dy=10 * k4, s=1 + 0.03 * k4, st=e)
    if t2 < b2:
        open_arms(LUSTIG, snap(t2, w(10, 0), 0, 1, over=0.2, settle=0.3), 860, -1040)
    elif t2 < b4:
        k2 = snap(t2, b2, 0, 1, over=0.2, settle=0.25)
        k3 = snap(t2, b3, 0, 1, over=0.25, settle=0.3, antic=0.12)             # "coming down": the hand chops
        reach(LUSTIG, "r", lerp(860, 420, k3), lerp(lerp(-1040, -1420, k2), -330, k3), fingers=lerp(-150, 60, k3), pose="open", z=9)
        reach(LUSTIG, "l", -430, -310, fingers=-60, pose="open", z=9)
    else:
        reach(LUSTIG, "r", -57, lerp(-700, -985, k4), fingers=180, pose="point", z=9)                  # a finger to the lips
        reach(LUSTIG, "l", -430, -310, fingers=-60, pose="open", z=9)
    fr.cast(LUSTIG, 500, 1640, dx=-130, dy=30, depth=1.5, scale=0.8, alpha=0.38)
    fr.puppet(LUSTIG, 500, 1640, scale=0.8, skip=ARMS)
    fr.layers(SALON, "table")
    fr.puppet(LUSTIG, 500, 1640, scale=0.8, only=ARMS)
    fr.shafts(BARS, alpha=0.18)


@shot("hush", "cut", [(0.07, "shh, a whispered hush")], cap_y=0.73)
def hush(fr):
    fr.camera3(540, 960, z=40 * fr.u)
    salon_room(fr, dx=150, blur=4)
    rest(LUSTIG, fr.t, light=WIN)
    LUSTIG.set("hat", hide=True)
    LUSTIG.set("head", rot=3, st=face(LUSTIG_E, "hush", t=fr.t, seed=6))
    rise = ease(fr.t2, 0, 0.16, 0, 1, "out")
    reach(LUSTIG, "r", -57, lerp(-720, -985, rise), fingers=180, pose="point", z=9)
    fr.puppet(LUSTIG, 510, 2350, scale=1.25)


# 15 --------------------------------------------------------------- One dealer leans closer. André Poisson.
w = rel("leans")


@shot("leans", "whip", [(w(11, 2), "wooden chair scraped forward on parquet")], cap_y=0.72)
def leans(fr, w=w):
    t, t2 = fr.t, fr.t2
    k = snap(t2, w(11, 2), 0, 1, over=0.14, settle=0.35, antic=0.1)
    n = snap(t, w(11, 4), 0, 1, over=0.4, settle=0.25)
    fr.camera3(540 - 40 * k, 960, z=45 * fr.u + 130 * n, pan=-1.5 * k)
    salon_room(fr, dx=-260, dy=80, blur=4)
    rest(POISSON, t, 0.5, light=WIN)
    POISSON.set("body", rot=lerp(0, -7, k))
    POISSON.set("head", rot=lerp(4, -4, k), dy=8 * n, st=face(POISSON_E, "neutral", "eager", k, t, 7, turn=-0.5 * k + 0.3 * n))
    fr.puppet(POISSON, lerp(1130, 640, k), 2180, scale=1.55)
    fr.puppet(DEALERS[4], 60, 2330, depth=0.8, scale=1.6, blur=3, rot=1.5 * math.sin(t * 1.4))


# 16 --------------------------------------------------------------- A nervous man who badly wants to be somebody.
w = rel("nervous")


@shot("nervous", "cut", [(0.1, "nervous cartoon gulp")], cap_y=0.72)
def nervous(fr, w=w):
    t, t2 = fr.t, fr.t2
    k = snap(t2, w(12, 5), 0, 1, over=0.2, settle=0.3, antic=0.1)              # for a second he is somebody
    fr.camera3(540 + ease(t, 0, fr.dur, -35, 35), 960, z=ease(t, 0, fr.dur, 0, 90), pan=ease(t, 0, fr.dur, -1.5, 1.5))
    salon_room(fr, dx=150, dy=40, blur=3)
    rest(POISSON, t, 0.5, light=WIN)
    dab = math.sin(t2 * 22)
    jitter = ex(P0, sweat=2, gx=0.7 * math.sin(t2 * 5), turn=0.4 * math.sin(t2 * 5))
    proud = ex(P0, smile=0.55, lid=0.36, bi=-2, bo=-14, sweat=0, div=0, blush=0.6)
    POISSON.set("body", sy=1 + 0.05 * k, rot=1.5 * math.sin(t2 * 9) * (1 - k))
    POISSON.set("head", rot=lerp(3, -6, k), dy=-10 * k, st=face(POISSON_E, jitter, proud, k, t, 8))
    if k < 0.5:
        reach(POISSON, "l", -350 + 14 * dab, -850 + 8 * dab, fingers=176, pose="cup", z=9)            # mopping his brow
        reach(POISSON, "r", 380, -390, fingers=80, pose="relaxed")
    else:
        reach(POISSON, "r", 372, -870, fingers=176, pose="cup", z=9)                                   # setting his hat straight
        reach(POISSON, "l", -380, -390, fingers=-80, pose="relaxed")
        POISSON.set("hat", rot=-5)
    fr.cast(POISSON, 520, 1830, dx=-150, dy=30, depth=1.5, scale=1.2, alpha=0.35)
    fr.puppet(POISSON, 520, 1830, scale=1.2, skip=ARMS)
    fr.layers(SALON, "table")
    fr.puppet(POISSON, 520, 1830, scale=1.2, only=ARMS)
    if k < 0.5:
        fr.puppet(HANKY, 520 + 1.2 * (-350 + 14 * dab) + 60, 1830 + 1.2 * (-850 + 8 * dab) - 250, rot=10 * dab, scale=1.5)


# 17 --------------------------------------------------------------- Then Lustig sighs. A government salary is so small.
w = rel("sighs")


@shot("sighs", "whip-r", [(w(13, 2) - 0.1, "long weary sigh, man")], cap_y=0.72)
def sighs(fr, w=w):
    t, t2 = fr.t, fr.t2
    s = snap(t2, w(13, 2) - 0.1, 0, 1, over=0.1, settle=0.5)
    o = snap(t2, w(13, 5), 0, 1, over=0.22, settle=0.3, antic=0.1)              # the wallet opens
    fr.camera3(540 + ease(t, 0, fr.dur, 35, -35), 940, z=ease(t, 0, fr.dur, 0, 105), pan=ease(t, 0, fr.dur, 1.5, -1.5))
    salon_room(fr, dx=150)
    rest(LUSTIG, t, light=WIN)
    LUSTIG.set("hat", hide=True)
    LUSTIG.set("body", sy=1 - 0.02 * s + 0.01 * o)
    LUSTIG.set("head", rot=8 * s - 3 * o, dy=14 * s, st=face(LUSTIG_E, "neutral", "sigh", s, t, 9, turn=-0.35 * s + 0.2 * o))
    reach(LUSTIG, "r", lerp(430, 460, o), lerp(-330, -820, o), fingers=165, pose="hold", z=9)
    reach(LUSTIG, "l", -330, lerp(-300, -640, s), fingers=lerp(70, -105, s), pose="open", z=9)        # a hand on his heart
    fr.cast(LUSTIG, 520, 1640, dx=-130, dy=30, depth=1.5, scale=0.8, alpha=0.38)
    fr.puppet(LUSTIG, 520, 1640, scale=0.8, skip=ARMS)
    fr.layers(SALON, "table")
    wx, wy = 520 + 0.8 * lerp(430, 460, o), 1640 + 0.8 * lerp(-330, -820, o)
    WALLET.set("main", sx=lerp(0.14, 1.0, o))
    fr.puppet(WALLET, wx - 4, wy - 200, rot=8, scale=1.0)
    fr.puppet(LUSTIG, 520, 1640, scale=0.8, only=ARMS)
    tm = t2 - w(13, 5) - 0.3
    if 0 < tm < 1.4:
        MOTH.set("main", st={"flap": int(t2 * 12) % 2})
        fr.puppet(MOTH, wx + 20 + 70 * math.sin(tm * 9) + 60 * tm, wy - 190 - 520 * tm, rot=20 * math.sin(tm * 9), scale=1.3)
    ts = t - (w(13, 2) - 0.1)
    if 0 < ts < 0.8:
        with fr.on(1.0, "sigh%d" % int(fr.t2 * 12)) as pen:
            puff(pen, 560 + 160 * ts, 660 + 120 * ts, 26 + 50 * ts, 0.7 * (1 - ts / 0.8))


@shot("wallet", "cut", [(rel("wallet")(13, 5), "leather wallet flaps open, empty")])
def empty_wallet(fr):
    fr.camera(540, 960, zoom=1 + 0.045 * fr.u)
    fr.layers(TOP, "cloth")
    opened = rel("wallet")(13, 5)
    spread = snap(fr.t2, opened, 0, 1, over=0.13, settle=0.24)
    WALLET.set("main", sx=lerp(0.12, 1, spread))
    fr.puppet(WALLET, 505, 975, scale=1.8, rot=-7 + 4 * spread)
    flight = fr.t - opened - 0.12
    if flight > 0:
        MOTH.set("main", st={"flap": int(fr.t2 * 12) % 2})
        fr.puppet(MOTH, 530 + 78 * math.sin(flight * 7), 974 - 520 * flight,
                  rot=18 * math.sin(flight * 7), scale=1.65)


# 18 --------------------------------------------------------------- He is asking for a bribe.
@shot("bribe", "whip-d", [(0.12, "sneaky pizzicato strings, two notes, cartoon")])
def bribe(fr):
    t, t2 = fr.t, fr.t2
    k = snap(t2, 0.12, 0, 1, over=0.18, settle=0.3)
    fr.camera(540 + 10 * k, 960, zoom=ease(t, 0, fr.dur, 1.0, 1.1))
    fr.layers(TOP, "under")
    beckon = int(t2 * 6) % 2 if t2 > 0.5 else 0                                # the fingers ask: a small wag of the whole hand
    L_HAND.set("main", st={"pose": "open"})
    fr.puppet(L_HAND, lerp(-700, 270, k), 1180 - 22 * beckon, rot=90 - 9 * beckon, depth=0.9)


# 19 --------------------------------------------------------------- And now Poisson is sure. This is how real deals are made.
w = rel("sure")


@shot("sure", "cut", [(w(15, 4), "bright idea ding, small bell")], cap_y=0.72)
def sure(fr, w=w):
    t, t2 = fr.t, fr.t2
    t0, tap = w(15, 4), w(15, 8)
    k = snap(t2, t0, 0, 1, over=0.22, settle=0.35, antic=0.1)
    fr.camera3(540, 960, z=ease(t, 0, fr.dur, 0, 90) + 75 * snap(t, t0, 0, 1, over=0.4, settle=0.2), shake=shake(t, t0, 8, 0.25, 2))
    salon_room(fr, dx=-300, dy=100, blur=5)
    rest(POISSON, t, 0.5, light=WIN)
    wary = ex(P0, lid=0.4, bi=16, bo=-8, gx=-0.7, smile=-0.6, div=0.0, pupil=6, turn=-0.5)
    nod = math.sin((t2 - w(15, 5)) * 13) if w(15, 5) < t2 < tap else 0.0
    POISSON.set("head", rot=lerp(5, -3, k), dy=14 * max(0.0, nod), s=pop(t, t0, 0.06), st=face(POISSON_E, wary, "sure", k, t, 10))
    if t2 >= tap:
        reach(POISSON, "r", 110, -524 + 12 * (int((t2 - tap) * 12) % 2), fingers=162, pose="point", z=9)   # a tap on the side of the nose
    fr.puppet(POISSON, 540, 2282, scale=1.7)


@shot("credentials")
def credentials(fr):
    """The buyer weighs a counterfeit seal against a real banknote."""
    fr.camera(540, 960, zoom=1 + 0.05 * fr.u)
    fr.layers(TOP, "wood")
    LETTER.set("main", st={"seal": 1})
    fr.puppet(LETTER, 510, 760, scale=1.18, rot=-8)
    slide = ease(fr.t, 0.25, 0.84, 0, 1, "out")
    fr.puppet(NOTE, lerp(1200, 580, slide), lerp(1280, 1050, slide),
              scale=1.4, rot=lerp(28, 12, slide))


# 20 --------------------------------------------------------------- He pays. About seventy thousand francs.
w = rel("pays")
_HITS = [w(16, 1), w(16, 3), w(16, 4), w(16, 5)]


@shot("pays", "whip", [(_HITS[0], "thick wad of banknotes slapped into an open palm"), (_HITS[1], "bundle of banknotes thumps down"),
                       (_HITS[2], "bundle of banknotes thumps down"), (_HITS[3], "bundle of banknotes thumps down")])
def pays(fr, hits=_HITS):
    t, t2 = fr.t, fr.t2
    sh = [shake(t, h, 12, 0.22, i) for i, h in enumerate(hits)]
    fr.camera(540, 960, zoom=ease(t, 0, fr.dur, 1.0, 1.08), shake=(sum(s[0] for s in sh), sum(s[1] for s in sh)))
    fr.layers(TOP, "cloth")
    k0 = snap(t2, hits[0], 0, 1, over=0.2, settle=0.3)
    L_HAND.set("main", st={"pose": "open"})
    fr.puppet(L_HAND, 300, 1130 + 16 * k0, rot=70, depth=0.95)
    CASH.set("main", st={"n": 6})
    fr.puppet(CASH, lerp(1500, 530, k0), lerp(600, 1020, k0), rot=lerp(20, -12, k0), scale=1.3)
    away = ease(t2, hits[0] + 0.3, hits[0] + 0.7, 0, 1, "in")
    fr.puppet(P_HAND, lerp(1900, 900, k0) + 900 * away, lerp(640, 1060, k0) - 60 * away, rot=-80 - 8 * away, depth=0.92)
    for i, h in enumerate(hits[1:]):                                          # seventy. thousand. francs.
        if t2 >= h - 0.1:
            ki = snap(t2, h, 0, 1, over=0.16, settle=0.25)
            fr.puppet(CASH, 540 + 16 * i, lerp(-260, 938 - 84 * i, ki), rot=(9, -7, 5)[i], scale=1.3)
    tf = t2 - hits[3] - 0.1
    if tf > 0:
        for i in range(3):
            fr.puppet(NOTE, 300 + 260 * i + 60 * math.sin(tf * 5 + i), 300 + 700 * tf + 80 * i, rot=40 * math.sin(tf * 4 + i * 2), scale=0.9)


# 21 --------------------------------------------------------------- Lustig takes the money and leaves for Austria.
@shot("luggage", "cut", [(0.1, "leather suitcase set down, brass clasp rattling")])
def luggage(fr):
    fr.camera(540, 960, zoom=1 + 0.05 * fr.u)
    fr.layers(TOP, "wood")
    land = snap(fr.t, 0.1, 0, 1, over=0.12, settle=0.25)
    fr.puppet(SUITCASE, 495, lerp(650, 950, land), scale=1.55, rot=lerp(-8, 2, land))


w = rel("austria")


def train(fr, t, x0=900, speed=620, blur=0.0):
    fr.layer(TRAIN.layers["alps"], dx=-x0 - speed * t, depth=3.0)
    with fr.on(1.6, "poles") as pen:                                          # telegraph poles flick past
        x = 1700 - ((t * 2900 + 300) % 2300)
        pen.ink([(x, 200), (x + 8, 1250)], 20, "#132240", taper=(0, 0))
        pen.ink([(x - 70, 420), (x + 80, 410)], 12, "#132240", taper=(0, 0))
    fr.layer(TRAIN.layers["cabin"], blur=blur)


@shot("austria", "whip", [(0.0, "steam train interior ambience, wheels clacking on rails, steady"), (0.6, "steam locomotive whistle, far ahead")], cap_y=0.72)
def austria(fr, w=w):
    t, t2 = fr.t, fr.t2
    fr.camera(540, 960 + 3 * math.sin(t * 43), zoom=ease(t, 0, fr.dur, 1.0, 1.05))
    train(fr, t)
    fr.puppet(SUITCASE, 700, 124 + 5 * math.sin(t * 43 + 1), rot=1.5 * math.sin(t * 21), scale=0.8)
    k = snap(t2, w(17, 5), 0, 1, over=0.2, settle=0.3)                         # the hat comes down over his eyes
    rest(LUSTIG, t)
    LUSTIG.set("body", rot=1.2 * math.sin(t * 21))
    LUSTIG.set("hat", dy=46 * k, rot=9 * k)
    LUSTIG.set("head", rot=-4 + 3 * k, st=face(LUSTIG_E, "smug", None, 0, t, 11, open=1 - k))
    reach(LUSTIG, "l", 40, -850, fingers=-80, pose="relaxed", z=9)             # hands folded over the waistcoat
    reach(LUSTIG, "r", -20, -790, fingers=80, pose="relaxed", z=9)
    fr.puppet(LUSTIG, 600, 2200, scale=1.0)


# 22 --------------------------------------------------------------- He waits for the scandal. It never comes.
w = rel("waits")


@shot("waits", "cut", [(0.0, "newspaper snapped open, crisp paper"), (w(18, 1), "clock ticking, four ticks"), (w(19, 1), "single cricket chirp")])
def waits(fr, w=w):
    t, t2 = fr.t, fr.t2
    peek = snap(t2, w(18, 1), 0, 1, over=0.15, settle=0.3)
    drop = snap(t2, w(19, 0), 0, 1, over=0.2, settle=0.3)
    fr.camera(540, 960 + 3 * math.sin(t * 43), zoom=ease(t, 0, fr.dur, 1.0, 1.06))
    train(fr, t, 1700, 420, blur=4)
    rest(LUSTIG, t)
    scan = ex(L0, lid=0.2, gx=0.8 * math.sin(t2 * 7), smile=0, skew=0, turn=0.45 * math.sin(t2 * 7))
    puzzled = ex(L0, smile=-0.5, skew=-0.6, cock=28, lid=0.3, bi=6)
    LUSTIG.set("head", rot=3 * drop, st=face(LUSTIG_E, scan, puzzled, drop, t, 12))
    fr.puppet(LUSTIG, 540, 2640, scale=1.3, skip=ARMS)
    py = lerp(lerp(1250, 1500, peek), 1810, drop)
    for sx in (-1, 1):
        fr.puppet(SLEEVE, 540 + sx * 534, py + 300, rot=-sx * 8)
    fr.puppet(NEWS, 540, py, rot=-2 + 2 * math.sin(t * 3), scale=1.25)
    for sx in (-1, 1):
        fr.puppet(GRIP, 540 + sx * 524, py + 250, rot=sx * 8, flip=sx < 0)


# 23 --------------------------------------------------------------- Poisson is too ashamed to tell anyone.
w = rel("ashamed")


@shot("ashamed", "whip", [(0.0, "Paris square ambience in the 1920s, distant motor cars, pigeons, light breeze"), (w(19, 6), "sad trombone, one short wah")])
def ashamed(fr, w=w):
    t, t2 = fr.t, fr.t2
    k = snap(t2, w(19, 6), 0, 1, over=0.15, settle=0.4, antic=0.1)
    fr.camera(540 + ease(t, 0, fr.dur, -14, 14), 960, dolly=ease(t, 0, fr.dur, 0, 0.08))
    paris_layers(fr, "sky", "far", "tower")
    fr.layers(YARD, "fence", "heap")
    rest(POISSON, t, 0.5)
    POISSON.set("body", sy=1 - 0.06 * k)
    POISSON.set("head", rot=6 * k, dy=10 * k, st=face(POISSON_E, ex(P0, blush=0.7), "shame", ease(t2, 0, 0.35), t, 13, turn=0.5 * k))
    POISSON.set("hat", dy=150 * k, rot=-4 * k)                                 # he pulls the bowler down over his eyes
    for side, sx in (("l", -1), ("r", 1)):
        reach(POISSON, side, sx * 320, lerp(-200, -880 + 150 * k, ease(t2, 0, 0.3)), fingers=-sx * 150, pose="cup", z=9)
    fr.shadow(POISSON, 330, 1500, foot=836, scale=0.5, lean=1.15, squash=0.22, alpha=0.5)
    fr.puppet(POISSON, 330, 1500, scale=0.5)


# 24 --------------------------------------------------------------- In French, by the way, Poisson means fish.
w = rel("fish")


@shot("fish", "whip-u", [(0.0, "silence"), (0.05, "underwater bubbles, muffled"), (w(20, 6), "cartoon gulp bite, wet"),
                         (w(20, 7), "fishing reel zips and a splash")])
def fish_(fr, w=w):
    t, t2 = fr.t, fr.t2
    bite = w(20, 6)
    swim = ease(t2, 0, bite - 0.15, 0, 1, "out")
    lunge = snap(t2, bite, 0, 1, over=0.2, settle=0.2, antic=0.12)
    yank = ease(t, w(20, 7) - 0.04, w(20, 7) + 0.3, 0, 1, "in")
    fr.camera(540, 960 - 70 * yank, zoom=ease(t, 0, fr.dur, 1.0, 1.06))
    fr.layers(WATER, "deep")
    with fr.on(1.0, "bubbles") as pen:
        for i in range(12):
            a = (t2 * (0.22 + 0.02 * i) + i * 0.37) % 1
            x, y, r = 120 + 80 * i + 26 * math.sin(a * 9 + i), 1900 - 1900 * a, 8 + 3 * (i % 4)
            pen.ink(ellipse(x, y, r), 3, "#dfe6ff", 0.8, closed=True, breaks=1)
    hx, hy = 330 + 14 * math.sin(t * 2.2), 880 + 10 * math.sin(t * 3.1) - 1900 * yank
    fr.puppet(HOOK, hx, hy, rot=3 * math.sin(t * 2.2))
    r = 90 * yank
    nx, ny = hx - 30, hy + 150
    fx = lerp(lerp(1560, 900, swim), nx + 366, lunge) if yank == 0 else nx + 366 * math.cos(math.radians(r))
    fy = 1040 + 14 * math.sin(t2 * 5) * (1 - lunge) if yank == 0 else ny + 366 * math.sin(math.radians(r))
    FISH.set("main", st={"gape": 1.0 if t2 < bite + 0.06 else 0.15})
    fr.puppet(FISH, fx, fy, rot=r - 4 * lunge * (1 - yank), scale=1.3)


# 25 --------------------------------------------------------------- So that same year, Lustig comes back.
w = rel("back")


@shot("back", "whip-r", [(0.0, "Paris square ambience in the 1920s, distant motor cars, pigeons, light breeze"), (0.1, "jaunty footsteps on stone, four steps"), (w(21, 4), "sly clarinet slide up, short, cartoon")], cap_y=0.72)
def back(fr, w=w):
    t, t2 = fr.t, fr.t2
    if fr.clip(take("back"), start=0.2, speed=1.6):                              # hybrid: he walks at the camera
        return
    stop = w(21, 4) - 0.12
    go = ease(t, 0, stop, 0, 1, "out")
    k = snap(t2, w(21, 4), 0, 1, over=0.2, settle=0.3, antic=0.08)
    fr.camera3(540 + lerp(-240, 40, go) + 36 * fr.u, 950 - 10 * fr.u, z=lerp(-260, 60, go) + 110 * fr.u, pan=lerp(-3.0, 1.0, go))
    paris_layers(fr, "sky", "far", "tower", "roofs", "rail")
    fr.plane(PARIS.layers["paving"], *PAVING)
    lx_ = lerp(-420, 400, go)
    ph = (lx_ + 420) / 300.0 * math.pi                                         # the legs follow the ground he covers
    amt = clamp((1 - go) * 6)
    rest(LUSTIG, t)
    bob = walk(LUSTIG, ph, amt)
    swing = math.sin(ph) * amt
    LUSTIG.set("body", rot=2.0 * swing)
    LUSTIG.set("upper_l", rot=5 + 20 * swing)
    LUSTIG.set("head", rot=lerp(-2, 4, k), st=face(LUSTIG_E, "neutral", "smug", k, t, 14, turn=0.55 * amt))
    if k > 0:
        tip_hat(LUSTIG, min(1.0, k), "r", head_rot=lerp(-2, 4, k))
    else:
        LUSTIG.set("upper_r", rot=-5 - 20 * swing)
    fr.floor_shadow(LUSTIG, lx_, 1380, foot=1114, floor=PAVING, scale=0.36, sun=(0.9, -0.42), length=0.55)
    fr.puppet(LUSTIG, lx_, 1380 + 9 * (1 - bob) * amt, scale=0.36)
    paris_layers(fr, "lamp")


# 26 --------------------------------------------------------------- New dealers. Same tower.
w = rel("again")


@shot("again", "whip", [(0.0, "hotel salon, a few men murmuring, glasses clinking, 1920s"), (0.05, "champagne cork pop")], cap_y=0.72)
def again(fr, w=w):
    t, t2 = fr.t, fr.t2
    z = ease(t, w(22, 2) - 0.1, w(22, 2) + 0.42, 0, 1, "io")                    # the camera flies past him to the window
    fr.camera3(lerp(540, 800, z), lerp(960, 700, z), z=lerp(-260, 1560, z) + 50 * fr.u, pan=lerp(-3.0, 0.0, z))
    salon_wide(fr, t, t2, snap(t2, 0.1, 0, 1, over=0.2, settle=0.3), (3, 4, 5))


# 27 --------------------------------------------------------------- This time, somebody calls the police.
w = rel("police")


@shot("police", "cut", [(w(23, 2), "old telephone receiver lifted off its hook, click"), (w(23, 5), "police whistle, two sharp blasts")])
def police(fr, w=w):
    t, t2 = fr.t, fr.t2
    k = snap(t2, w(23, 2), 0, 1, over=0.2, settle=0.3, antic=0.08)
    ring = t2 >= w(23, 5)
    fr.camera3(540 + ease(t, 0, fr.dur, -30, 30), 960, z=ease(t, 0, fr.dur, 0, 130), pan=ease(t, 0, fr.dur, -1.5, 1.5), shake=shake(t, w(23, 5), 7, 0.4, 3))
    salon_room(fr, dx=290, dy=-60, blur=5, grade=COOL)
    with fr.on(1.0, "stand") as pen:                                            # a side table
        pen.shape([(120, 1560, 1), (860, 1560, 1), (900, 1640, 1), (80, 1640, 1)], "#a14931", 4, smooth=False)
        pen.fill(rect(80, 1640, 820, 600), "#182552", smooth=False, jitter=0.6)
        pen.ink([(80, 1640), (900, 1640)], 4, taper=(0, 0))
    fr.puppet(PHONE, 470, 1590, scale=1.5)
    rx, ry, rr = lerp(680, 830, k), lerp(968, 760, k), lerp(0, -38, k)
    with fr.on(1.0, "cord") as pen:
        ex_, ey_ = rx - 300 * 1.2 * math.sin(math.radians(rr)), ry + 300 * 1.2 * math.cos(math.radians(rr))
        pen.ink([(600, 1560), (760, 1620 + 30 * math.sin(t2 * 9)), (ex_ + 60, ey_ + 160), (ex_, ey_)], 5, "#132240", taper=(0, 0))
    fr.puppet(RECEIVER, rx, ry, rot=rr, scale=1.2)
    D_HAND.set("main", st={"pose": "hold"})
    fr.puppet(D_HAND, lerp(1700, rx + 150, k), ry + 200, rot=-96, scale=0.62, depth=0.95)
    if ring:
        with fr.on(1.0, "ring%d" % (int(t2 * 12) % 3)) as pen:
            for a in (150, 185, 220, 255):
                r0, r1 = 110 + pen.rng.u(0, 20), 190 + pen.rng.u(0, 40)
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                pen.ink([(270 + r0 * c, 720 + r0 * s), (270 + r1 * c, 720 + r1 * s)], 7, BRICK, taper=(0.4, 1.2))


# 28 --------------------------------------------------------------- Lustig is already gone.
@shot("gone", "whip-r", [(0.06, "door kicked open, wooden bang")])
def gone(fr):
    t, t2 = fr.t, fr.t2
    k1 = snap(t2, 0.08, 0, 1, over=0.18, settle=0.3)
    k2 = snap(t2, 0.24, 0, 1, over=0.18, settle=0.3)
    fr.camera3(540 - 60 * fr.u, 1010, z=ease(t, 0, fr.dur, -520, -330, "out"), pan=ease(t, 0, fr.dur, 6.0, 2.0, "out"), tilt=2.0,
               shake=shake(t, 0.06, 14, 0.3, 6))
    floor = salon_room(fr, depth=1.3, dx=-170, dy=-12)
    rest(LUSTIG, 0.0)
    LUSTIG.set("head", st=LUSTIG_E["smug"])
    fade = 1 - ease(t, 0.15, 0.95)
    if fade > 0.02:                                                            # the shape of the man who was just here
        fr.puppet(LUSTIG, 380, 1565, scale=0.5, grade=grade(flat="#ffe9cb", k=1.0), alpha=0.55 * fade, skip=("hat",))
    fall = ease(t, 0.3, 1.25, 0, 1, "in")
    LUSTIG.set("hat", dy=1150 * fall, rot=-40 + 250 * fall)                     # all he left is the hat
    fr.puppet(LUSTIG, 380, 1565, scale=0.5, only=("hat",))
    with fr.on(1.0, "dust%d" % int(t2 * 12)) as pen:
        a = clamp(t / 0.9)
        for dx in (-120, 0, 130):
            puff(pen, 380 + dx * (1 + a), 1860 - 40 * a, 40 + 60 * a, 0.7 * (1 - a))
    for i, (kk, x1, y, s) in enumerate(((k1, 760, 1890, 0.92), (k2, 990, 1960, 1.04))):
        COP.reset()
        COP.lit(*WIN)
        COP.set("body", rot=lerp(-14, 5, kk))
        COP.set("arm", rot=-150 + 12 * math.sin(t2 * 20 + i))
        COP.set("head", rot=-6, st={"shout": 1.0})
        fr.floor_shadow(COP, lerp(1700, x1, kk), 1958, foot=0, floor=floor, scale=s, flip=True, sun=(-0.9, -0.42), length=0.5)
        fr.puppet(COP, lerp(1700, x1, kk), 1958, scale=s, flip=True)


# 29 --------------------------------------------------------------- America.
@shot("america", "whip", [(0.0, "open sea, waves and gulls"), (0.06, "ocean liner horn, one deep blast")])
def america(fr):
    t = fr.t
    fr.camera(540 + 24 * fr.u, 960, zoom=1.0 + 0.05 * fr.u)
    fr.layer(PARIS.layers["sky"])
    fr.layer(SEA.layers["far"], dx=24 * math.sin(t * 2))
    with fr.on(1.0, "smoke%d" % int(fr.t2 * 12)) as pen:
        for f in (-198, -36, 126):
            for j in range(4):
                a = (t * 0.9 + j / 4) % 1
                puff(pen, 560 - 40 * fr.u + f + 150 * a, 760 - 110 * a, 28 + 44 * a, 0.75 * (1 - a), "#4e699f")
    fr.puppet(LINER, 560 - 40 * fr.u, 1160 + 8 * math.sin(t * 3), rot=1.4 * math.sin(t * 3), scale=0.9)
    fr.layer(SEA.layers["mid"], dx=-34 * math.sin(t * 2.2), dy=6 * math.sin(t * 3))
    fr.layer(SEA.layers["near"], dx=44 * math.sin(t * 1.8), dy=-8 * math.sin(t * 2.6))


# 30 --------------------------------------------------------------- He never owned one rivet of that tower.
w = rel("rivet")


@shot("rivet", "whip", [(w(25, 4), "bright metallic ping with a sparkle")])
def rivet(fr, w=w):
    t, t2 = fr.t, fr.t2
    k = snap(t2, w(25, 4), 0, 1, over=0.3, settle=0.25)
    p = ease(t, 0, fr.dur)
    fr.camera(lerp(520, RIVET[0], p), lerp(1000, RIVET[1], p), zoom=lerp(1.0, 1.5, p))
    fr.layers(GIRDER)
    if k > 0:
        with fr.on(1.0, "glint") as pen:
            pen.glow(RIVET[0], RIVET[1], 200 * k, "#ffe9cb", 0.5, blend="screen")
            pen.glint(RIVET[0] - 12, RIVET[1] - 14, 84 * k * (1 + 0.14 * math.sin(t2 * 30)))


# 31 --------------------------------------------------------------- He sold it anyway.
w = rel("anyway")


@shot("anyway", "whip", [(w(26, 3), "cash register cha-ching")], cap_y=0.72)
def anyway(fr, w=w):
    t, t2 = fr.t, fr.t2
    if fr.clip(take("anyway"), start=0.3, speed=1.3):                            # hybrid: he turns to us
        return
    k = snap(t2, w(26, 3), 0, 1, over=0.2, settle=0.3, antic=0.08)
    fr.camera(540, 960, zoom=ease(t, 0, fr.dur, 1.0, 1.12))
    fr.layer(PARIS.layers["sky"])
    fr.layer(SEA.layers["far"], dx=24 * math.sin(t * 2), dy=-80)
    fr.layer(SEA.layers["mid"], dx=-34 * math.sin(t * 2.2), dy=-70 + 6 * math.sin(t * 3))
    fr.layers(SEA, "rail")
    rest(LUSTIG, t)
    LUSTIG.set("head", rot=lerp(1, -4, k), st=face(LUSTIG_E, "smug", "wink", k, t, 15, turn=lerp(0.35, 0.0, k)))
    fan = 9 * math.sin(t2 * 11)
    if k > 0:
        tip_hat(LUSTIG, min(1.0, k), "l", head_rot=lerp(1, -4, k))
    reach(LUSTIG, "r", 330, -900 + 0.5 * fan, fingers=170, pose="hold", z=9, mirror=True)
    fr.puppet(LUSTIG, 500, 2640, scale=1.28)
    fr.puppet(FAN, 500 + 1.28 * 330 - 150, 2640 + 1.28 * (-900) - 200, rot=6 + fan, scale=1.25)
    fr.puppet(LUSTIG, 500, 2640, scale=1.28, only=("hand_r", "cuff_r"))


@shot("sold")
def sold(fr):
    price_tag(fr, sold=True)


# ------------------------------------------------------------------ the model sheet
def _head(p, E, name, hat=True):
    return lambda: (rest(p, 0.0), p.set("head", st=E[name]), p.set("hat", hide=not hat))


def _extra(p, st):
    return lambda: (p.reset(), p.set("head", st=st))


film.cast([("LUSTIG, the con man: long chin, needle moustache, eyes never fully open", LUSTIG, 0.36, (0, -1500),
            [(n, _head(LUSTIG, LUSTIG_E, n, n in ("neutral", "wink"))) for n in ("neutral", "blink", "smug", "pitch", "sigh", "shock", "wink")],
            ("head", "hat")),
           ("POISSON, the buyer: wide soft face, far-apart eyes, a bowler a size too small", POISSON, 0.4, (0, -880),
            [(n, _head(POISSON, POISSON_E, n, n != "shame")) for n in ("neutral", "blink", "eager", "sure", "shame", "fish")],
            ("head", "hat")),
           ("THE FORGER (an extra; two policemen and six dealers are in the storyboard)", FORGER, 0.6, (0, -420),
            [("at work", _extra(FORGER, {"grin": 0, "up": 0})), ("paid", _extra(FORGER, {"grin": 1.0, "up": 1}))], ("head", "body"))],
          palette={"cobalt": COBALT, "periwinkle": PERI, "skin": SKIN, "blush": BLUSH, "peach": PEACH, "brick": BRICK, "ochre": OCHRE, "ink": INK})

film.words(WORDS)
# Set the premise on screen while the wide shot establishes the landmark.
# Keep the rest of the cues tied to the original word timings.
scrap_reveal = said(1)
film.captions([(0.0, scrap_reveal, "A man is selling\nthe Eiffel Tower.")] +
              [(start, end, text) for start, end, text in film.caps if start >= scrap_reveal])

if __name__ == "__main__":
    film.run()
