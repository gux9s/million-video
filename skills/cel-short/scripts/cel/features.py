"""Face and hand parts in the house style. A character composes these on its own head outline.

All coordinates are local to the part being drawn (a head: origin at the neck pivot, up is -y;
a hand: origin at the wrist, fingers point to -y, back of the hand towards us).
"""
import math

import numpy as np
import skia

from .geom import ellipse, lerp, smooth
from .pen import FINE, INK, mix, rgba

LILAC = "#cfc8ec"      # eye whites are lilac, never white
GOLD = "#e0b23a"


# ---------------------------------------------------------------- jaw
def jaw_warp(hinge_y, mouth_y, drop, narrow=0.06, cx=0.0):
    """Warp for the lower face. Nothing above `hinge_y` moves; everything below the mouth line drops by `drop` px.
    Draw the face outline, jowls, folds, stubble, chin and beard inside `with pen.warped(jaw_warp(...))`
    so they move together with the mouth. Upper lip, upper teeth, moustache and nose stay outside it."""
    def fn(P):
        k = smooth((P[:, 1] - hinge_y) / max(1e-6, mouth_y - hinge_y))
        Q = P.copy()
        Q[:, 1] += k * drop
        if narrow and drop > 0:
            Q[:, 0] = cx + (Q[:, 0] - cx) * (1 - narrow * k * min(1.0, drop / 100.0))
        return Q
    return fn


# ---------------------------------------------------------------- eyes
def eye(pen, x, y, rx=30.0, ry=20.0, open=1.0, lid=0.35, wide=0.0, pupil=7.0, gaze=(0.0, 0.0), skin="#f08a7e",
        white=LILAC, lash=1.0, bags=2, crease=True, happy=False, tilt=0.0, flip=False):
    """One eye. Hooded lid, lilac white, heavy lash line, stacked bags.
    open 1..0 (blink), lid = how much the upper lid hoods the eye at rest, wide 0..1 turns it into a big disc
    with a pinprick pupil (shock). happy=True draws a closed, smiling arc."""
    with pen.at(x, y, rot=tilt, flip=flip):
        _eye(pen, rx, ry, open, lid, wide, pupil, gaze, skin, white, lash, bags, crease, happy)


def _eye(pen, rx, ry, open, lid, wide, pupil, gaze, skin, white, lash, bags, crease, happy):
    L = pen.line
    rxx = rx * (1 + 0.42 * wide)
    ryy = lerp(ry, rxx * 0.98, wide)
    cover = lerp(1.0, lid * (1 - wide), max(0.0, min(1.0, open)))
    if happy:
        pen.ink([(-rx * 1.05, 4), (-rx * 0.4, -ry * 0.55), (rx * 0.35, -ry * 0.6), (rx * 1.1, 6)], L * 1.6 * lash)
        pen.ink([(-rx * 0.8, ry * 0.75), (0, ry * 0.95), (rx * 0.8, ry * 0.7)], L * 0.55, FINE)
        return
    if cover > 0.94:
        pen.ink([(-rx * 1.05, -2), (-rx * 0.3, ry * 0.32), (rx * 0.4, ry * 0.3), (rx * 1.1, -4)], L * 1.6 * lash)
        for k in (-0.5, 0.1, 0.65):
            pen.ink([(rx * k, ry * 0.3), (rx * (k + 0.1), ry * 0.72)], L * 0.6, taper=(0, 1.5))
        return
    ring = ellipse(0, 0, rxx, ryy, n=12)
    with pen.clip(pen.fill(ring, white, jitter=0.4)):
        r = pupil * (1 - 0.55 * wide)
        gx, gy = gaze[0] * (rxx - r) * 0.8, gaze[1] * (ryy - r) * 0.8
        pen.fill(ellipse(gx, gy, r, r * 1.05, n=8), INK, jitter=0.2)
        yl = -ryy + cover * 2 * ryy
        if cover > 0.02:
            pen.fill([(-rxx - 8, -ryy - 10, 1), (rxx + 8, -ryy - 10, 1), (rxx + 8, yl - ryy * 0.10, 1), (rxx * 0.35, yl + ryy * 0.04),
                      (-rxx * 0.4, yl), (-rxx - 8, yl - ryy * 0.16, 1)], mix(skin, "#7a2a3c", 0.10), jitter=0)
    yl = -ryy + cover * 2 * ryy
    k = max(-0.96, min(0.96, yl / ryy))
    hw = rxx * math.sqrt(1 - k * k)
    th = math.degrees(math.asin(k))
    if th < 80:
        pen.ink(ellipse(0, 0, rxx, ryy, n=9, a0=th + 4, a1=176 - th), L * 0.8)
    if cover > 0.02:
        pen.ink([(-hw * 1.06, yl - ryy * 0.14), (-rxx * 0.4, yl), (rxx * 0.35, yl + ryy * 0.04), (hw * 1.12, yl - ryy * 0.12)],
                L * 1.7 * lash, taper=(0.7, 0.5))
        if crease:
            pen.ink([(-rxx * 0.9, yl - ryy * 0.5), (0, yl - ryy * 0.85), (rxx * 0.95, yl - ryy * 0.45)], L * 0.55, FINE, 0.9)
    else:
        pen.ink(ellipse(0, 0, rxx, ryy, n=9, a0=188, a1=352), L * 1.25 * lash)
    for i in range(bags):
        yb = ryy + 7 + i * 7.5
        pen.ink([(-rxx * (0.78 - 0.14 * i), yb - 3), (0, yb + 3.5), (rxx * (0.84 - 0.16 * i), yb - 4)], L * 0.55, FINE, 0.9)


def brow(pen, x0, y0, x1, y1, thick=14.0, arch=8.0, color=INK, barbs=True, taper=0.35):
    """Solid brow from its inner end (x0, y0) to its outer end (x1, y1). Anger = inner end low, sorrow = inner end high."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - arch
    t = thick / 2
    pts = [(x0, y0 - t, 1), (mx, my - t * 0.95), (x1, y1 - t * taper, 1), (x1, y1 + t * taper, 1), (mx, my + t * 0.8), (x0, y0 + t, 1)]

    def top(x, y):
        u = (x - x0) / (x1 - x0) if x1 != x0 else 0.0
        return 1.0 if y < lerp(y0, y1, u) - arch * (1 - (2 * u - 1) ** 2) else 0.0

    if barbs:
        pen.barbed(pts, color, depth=thick * 0.34, pitch=8, where=top, lean=0.5 if x1 > x0 else -0.5)
    else:
        pen.fill(pts, color, jitter=0.6)


# ---------------------------------------------------------------- noses
def nose_hook(pen, x, y_top, y_tip, out=28.0, side=1, w=None, nostril=True):
    """One long line from between the brows to the tip, hooking back under to the nostril."""
    L = pen.line if w is None else w
    s = side
    pen.ink([(x - s * 3, y_top), (x + s * out * 0.30, lerp(y_top, y_tip, 0.55)), (x + s * out, y_tip - 12),
             (x + s * out * 0.92, y_tip + 3), (x + s * out * 0.35, y_tip + 9), (x - s * out * 0.2, y_tip + 2)], L, taper=(1.4, 0.6))
    if nostril:
        pen.fill(ellipse(x + s * out * 0.3, y_tip + 1, 6.5, 3.6, rot_deg=-18 * s, n=7), INK, jitter=0.3)
        pen.ink([(x - s * out * 0.5, y_tip - 12), (x - s * out * 0.72, y_tip - 2), (x - s * out * 0.45, y_tip + 6)], L * 0.8)


def nose_wedge(pen, x, y_top, y_tip, w=44.0, color="#e2603c"):
    """A darker flat wedge with two nostrils: the nose as a coloured shape."""
    pen.fill([(x - w * 0.16, y_top, 1), (x + w * 0.16, y_top, 1), (x + w * 0.5, y_tip - 6), (x + w * 0.34, y_tip + 6),
              (x, y_tip + 2), (x - w * 0.34, y_tip + 6), (x - w * 0.5, y_tip - 6)], color, jitter=0.8)
    for s in (-1, 1):
        pen.fill(ellipse(x + s * w * 0.2, y_tip - 1, 5.5, 4.2, rot_deg=20 * s, n=7), INK, jitter=0.3)
        pen.ink([(x + s * w * 0.3, y_tip - 26), (x + s * w * 0.56, y_tip - 8), (x + s * w * 0.36, y_tip + 7)], pen.line * 0.8)


def nose_button(pen, x, y, w=34.0):
    """A small round nose: an arc under the tip, a wing on each side, two nostrils."""
    L = pen.line
    pen.ink([(x - w * 0.34, y - 2), (x - w * 0.12, y + 7), (x + w * 0.14, y + 7), (x + w * 0.36, y - 2)], L * 0.9)
    for s in (-1, 1):
        pen.ink([(x + s * w * 0.42, y - 16), (x + s * w * 0.62, y - 4), (x + s * w * 0.42, y + 5)], L * 0.8)
        pen.fill(ellipse(x + s * w * 0.2, y, 4.6, 3.2, rot_deg=15 * s, n=7), INK, jitter=0.3)


def ear(pen, x, y, h=74.0, side=-1, skin="#f08a7e", w=None):
    """Ear sticking out to the left (side=-1) or right (side=1); (x, y) is where it joins the head, mid-height."""
    s, hh, ww = side, h / 2, h * 0.5
    pen.shape([(x, y - hh * 0.9), (x + s * ww * 0.7, y - hh), (x + s * ww, y - hh * 0.3), (x + s * ww * 0.8, y + hh * 0.55),
               (x + s * ww * 0.3, y + hh), (x, y + hh * 0.7)], skin, w, breaks=0)
    pen.ink([(x + s * ww * 0.25, y - hh * 0.45), (x + s * ww * 0.68, y - hh * 0.4), (x + s * ww * 0.62, y + hh * 0.2),
             (x + s * ww * 0.3, y + hh * 0.3)], pen.line * 0.65, FINE)
    pen.ink([(x + s * ww * 0.5, y - hh * 0.1), (x + s * ww * 0.25, y + hh * 0.05)], pen.line * 0.6, FINE)


# ---------------------------------------------------------------- mouth
def mouth(pen, x, y, hw=60.0, smile=0.0, part=0.0, jaw=0.0, pucker=0.0, teeth="both", n=7, tooth_h=22.0, gold=(), missing=(),
          tongue=True, gums=0.0, lip=None, inside="#2a0c12", tooth="#f2e8cf", gum="#c8475c", tongue_c="#de5c70",
          skew=0.0):
    """Mouth with a lip rim, dark interior, tongue and two rows of separate teeth.
    The upper lip stays put; the lower lip drops by `part` (lips parting) + `jaw` (pass the same jaw drop you gave
    jaw_warp). smile -1..1 lifts or drops the corners, pucker 0..1 narrows it to an 'o'.
    gums 0..1 shows gum above the top teeth (big grins). gold / missing = tooth indices in the top row."""
    L = pen.line
    hwe = hw * (1 - 0.5 * pucker)
    gap = max(0.0, part + jaw)
    s = np.linspace(-1, 1, 33)
    ux = x + s * hwe
    uy = y - smile * hw * 0.42 * s * s + skew * hw * 0.15 * s - pucker * hw * 0.22 * (1 - s * s) - 2.5 * np.exp(-(s / 0.22) ** 2)
    ly = uy + gap * np.sqrt(np.maximum(0.0, 1 - np.abs(s) ** 2.4)) + pucker * hw * 0.2 * (1 - s * s)
    U, Lo = np.stack([ux, uy], 1), np.stack([ux, ly], 1)
    if gap < 3 and pucker < 0.05:
        pen.ink(U, L * 1.15, taper=(0.8, 0.8))
        if smile > 0.25:
            for sg in (-1, 1):
                cx, cy = x + sg * hwe, y - smile * hw * 0.42
                pen.ink([(cx - sg * 4, cy - 9), (cx + sg * 5, cy), (cx + sg * 1, cy + 9)], L * 0.7)
        pen.ink([(x - hw * 0.28, y + 13), (x, y + 17), (x + hw * 0.28, y + 13)], L * 0.6, FINE, 0.9)
        return {"low": y, "hw": hwe}
    hole = np.vstack([U, Lo[::-1]])
    if lip:
        up = np.stack([ux, uy - hw * 0.14 * (1 - s * s) ** 0.6 - 1], 1)
        dn = np.stack([ux, ly + hw * 0.22 * (1 - s * s) ** 0.6 + 1], 1)
        pen.fill(np.vstack([up, dn[::-1]]), lip, jitter=0)
    with pen.clip(pen.fill(hole, inside, jitter=0)):
        mid_lo = float(ly[16])
        if tongue and gap > 26:
            pen.fill(ellipse(x + hw * 0.04, mid_lo - gap * 0.06, hwe * 0.56, gap * 0.34, n=9), tongue_c, jitter=0.5)
            pen.ink([(x, mid_lo - gap * 0.32), (x + 2, mid_lo - gap * 0.08)], L * 0.6, FINE)
        g = gums * tooth_h * 0.42
        if teeth in ("both", "up"):
            th = min(tooth_h, max(4.0, gap * 0.5))
            if g > 0.5:
                pen.fill(np.vstack([U, (U + [0, g + 3])[::-1]]), gum, jitter=0)
            e = np.linspace(-0.88, 0.88, n + 1)
            for i in range(n):
                if i in missing:
                    continue
                a, b = e[i] + 0.012, e[i + 1] - 0.012
                c = 1 - abs((a + b) / 2)
                h = th * (0.62 + 0.42 * c) * pen.rng.u(0.9, 1.08)
                xa, xb = x + a * hwe, x + b * hwe
                ya = float(np.interp(a, s, uy)) + g - 2
                yb = float(np.interp(b, s, uy)) + g - 2
                q = (xb - xa) * 0.24
                pen.fill([(xa, ya, 1), (xb, yb, 1), (xb, yb + h * 0.72), (xb - q, yb + h), (xa + q, ya + h), (xa, ya + h * 0.72)],
                         GOLD if i in gold else tooth, jitter=0.4)
                pen.ink([(xb + 1, yb), (xb + 1, yb + h * 0.8)], L * 0.45, FINE, 0.8, taper=(0, 1))
        if teeth in ("both", "down") and gap > 14:
            tl = min(tooth_h * 0.72, gap * 0.3)
            m = max(3, n - 1)
            e = np.linspace(-0.74, 0.74, m + 1)
            for i in range(m):
                a, b = e[i] + 0.015, e[i + 1] - 0.015
                xa, xb = x + a * hwe, x + b * hwe
                ya, yb = float(np.interp(a, s, ly)) + 2, float(np.interp(b, s, ly)) + 2
                h = tl * pen.rng.u(0.85, 1.1)
                q = (xb - xa) * 0.24
                pen.fill([(xa, ya, 1), (xa, ya - h * 0.72), (xa + q, ya - h), (xb - q, yb - h), (xb, yb - h * 0.72), (xb, yb, 1)],
                         tooth, jitter=0.4)
                pen.ink([(xb + 1, yb), (xb + 1, yb - h * 0.75)], L * 0.45, FINE, 0.8, taper=(0, 1))
    pen.ink(U, L * 1.0, taper=(0.7, 0.7))
    pen.ink(Lo, L * 1.0, taper=(0.7, 0.7))
    low = float(ly[16])
    pen.ink([(x - hwe * 0.34, low + 12), (x, low + 17), (x + hwe * 0.34, low + 12)], L * 0.6, FINE, 0.9)
    return {"low": low, "hw": hwe}


# ---------------------------------------------------------------- skin
def blush(pen, x, y, rx, ry, color="#e2604c", skin="#ec8591", strength=1.0):
    """A blotch of orange-red with a speckled edge and pale flecks in it: cheeks, a drinker's nose, knuckles."""
    pen.fill(ellipse(x, y, rx, ry, n=12), color, alpha=min(1.0, 0.6 * strength), jitter=3.0)
    pen.stipple(x, y, rx * 2.3, ry * 2.3, int(110 * strength), r=(1.4, 4.0), color=color, alpha=0.8)
    pen.stipple(x, y, rx * 1.5, ry * 1.5, int(24 * strength), r=(1.4, 3.4), color=mix(skin, "#fff0ea", 0.35), alpha=0.9)


def stubble(pen, region, density=3.0, color="#6a1f33", length=(5, 10)):
    """Short dark-red ticks scattered evenly: a jaw that was shaved yesterday, a hairy forearm."""
    pen.ticks(region, density=density, length=length, w=2.3, angle=95, spread=38, color=color, alpha=0.9, curve=0.05)


# ---------------------------------------------------------------- hands and limbs
def hand(pen, pose="open", skin="#ec8591", s=1.0, flip=False, ring=False, nails=True, cuff=None, wrist=44.0):
    """A drawn hand. The wrist is at (0, 0), the arm comes from +y, the thumb is on the -x side (flip mirrors it).
    Seen from the back: open, spread, relaxed (fingers together, a little curled), cup (curled over something: a hat
    brim, a handkerchief). Seen from the palm: palm (the "stop" hand). Curled: fist, point (the index up), hold
    (fingers wrapped round an edge that runs along the arm: a newspaper, a wallet, a bundle).

    The drawings are not built from rules: they are traced from a drawn sheet (assets/hands_sheet.jpg ->
    cel/hands_data.py, by scripts/trace_hands.py), so a hand is as good as the sheet. To change a pose, redraw the
    sheet and trace it again. The pen inks the traced lines itself, so the line keeps its weight at every size.
    Give the far hand a skin one step deeper.

    The wrist has no edge of its own: below the traced outline the skin runs on for `wrist` units (hand units, before
    s) and fades to nothing, and the two side lines thin out as they go, so the hand grows out of a bare forearm
    instead of sitting on it like a sticker. Make the forearm end about as wide as the wrist (about 62 * s) and
    round (limb(..., round1=True) without arc1), with the same skin; a cuff, when there is one, still goes on top."""
    from .hands_data import HANDS
    D = HANDS.get({"grip": "hold"}.get(pose, pose)) or HANDS["open"]
    with pen.at(0, 0, s=s, flip=flip):
        L = pen.line
        e = D["edge"]                                                # round the hand, from one side of the wrist to the other
        (xa, ya), (xb, yb) = e[0][:2], e[-1][:2]
        yw = max(ya, yb) + 3.0                                       # just under the traced wrist
        pen.fill([(xa, yw, 1), (xa, ya, 1)] + list(e[1:-1]) + [(xb, yb, 1), (xb, yw, 1)], skin, jitter=0)
        if wrist > 0:                                                # the wrist runs on under the forearm and fades out
            g = skia.Paint(AntiAlias=True)
            g.setShader(skia.GradientShader.MakeLinear([skia.Point(0, yw - 4), skia.Point(0, yw + wrist)], [rgba(skin, 1.0), rgba(skin, 0.0)]))
            pen.c.drawPath(pen.path([(xa, yw - 6), (xb, yw - 6), (xb * 0.82, yw + wrist), (xa * 0.82, yw + wrist)], smooth=False), g)   # narrows to sit inside the arm
            pen.seam([(xa * 1.6, yw - 4), (xb * 1.6, yw - 4), (xb * 1.6, yw + wrist + 30), (xa * 1.6, yw + wrist + 30)])
        if nails:
            for n in D["nails"]:
                pen.fill(n, mix(skin, "#fff6f2", 0.62), jitter=0)
        for ln in D["lines"]:
            pen.ink(ln, L * 0.55, taper=(0.2, 0.2), wobble=0.1, swell=0.06)
        run = 0.45 * wrist if wrist > 0 else 33.0                     # the side lines go a little way down the wrist and thin out
        outline = [(xa, yw + run), (xa, ya)] + list(e[1:-1]) + [(xb, yb), (xb, yw + run)]
        pen.ink(outline, L * 0.9, taper=(0.9, 0.9) if wrist > 0 else (0, 0), wobble=0.1, swell=0.06)
        if ring and D["ring"]:
            pen.shape(D["ring"], GOLD, L * 0.5, jitter=0)
        if cuff:
            pen.shape([(-40, 52), (40, 52), (38, 14), (-38, 14)], cuff)


def limb(pen, x0, y0, x1, y1, w0, w1, color, ink=True, folds=0, w=None, round0=False, round1=False, arc1=False):
    """A tapered arm or leg segment from (x0, y0) to (x1, y1), outlined on its two sides only.
    For a joint that bends without a cut, give the two segments the same circle: the upper one ends in it
    (round1=True, arc1=True: the circle is filled and outlined, so the outside of the bend is a clean curve) and the
    lower one starts in it (round0=True: filled, not outlined, so it covers the inside of the upper one's arc and its
    own side lines run out of the joint). Pivot the lower part on the centre of that circle.
    Returns its path so cloth texture can be clipped to it."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    a0, a1 = w0 / 2, w1 / 2
    side_a = [(x0 + nx * a0, y0 + ny * a0), ((x0 + x1) / 2 + nx * (a0 + a1) * 0.53, (y0 + y1) / 2 + ny * (a0 + a1) * 0.53),
              (x1 + nx * a1, y1 + ny * a1)]
    side_b = [(x1 - nx * a1, y1 - ny * a1), ((x0 + x1) / 2 - nx * (a0 + a1) * 0.53, (y0 + y1) / 2 - ny * (a0 + a1) * 0.53),
              (x0 - nx * a0, y0 - ny * a0)]

    def arc(cx, cy, r, sign):                                        # half a circle round an end, from one side to the other
        return [(cx + r * (math.cos(th) * nx * sign + math.sin(th) * ux * sign), cy + r * (math.cos(th) * ny * sign + math.sin(th) * uy * sign))
                for th in [math.pi * k / 8 for k in range(1, 8)]]

    cap1 = arc(x1, y1, a1, 1) if round1 else [(x1 + ux * a1 * 0.9 + nx * a1 * 0.5, y1 + uy * a1 * 0.9 + ny * a1 * 0.5),
                                              (x1 + ux * a1 * 0.9 - nx * a1 * 0.5, y1 + uy * a1 * 0.9 - ny * a1 * 0.5)]
    cap0 = arc(x0, y0, a0, -1) if round0 else [(x0 - ux * a0 * 0.9 - nx * a0 * 0.5, y0 - uy * a0 * 0.9 - ny * a0 * 0.5),
                                               (x0 - ux * a0 * 0.9 + nx * a0 * 0.5, y0 - uy * a0 * 0.9 + ny * a0 * 0.5)]
    path = pen.fill(side_a + cap1 + side_b + cap0, color, jitter=0.5)
    if ink:
        if round1 and arc1:
            pen.ink(side_a + cap1 + side_b, w, taper=(0.4, 0.4))
        else:
            pen.ink(side_a, w, taper=(0.4, 0.4))
            pen.ink(side_b, w, taper=(0.4, 0.4))
    for i in range(folds):
        t = 0.78 + 0.07 * i
        fx, fy = x0 + dx * t, y0 + dy * t
        sg = 1 if i % 2 else -1
        pen.ink([(fx + sg * nx * a1 * 0.95, fy + sg * ny * a1 * 0.95), (fx + sg * nx * a1 * 0.35 + ux * 5, fy + sg * ny * a1 * 0.35 + uy * 5)],
                pen.line * 0.7, taper=(0, 1.4))
    return path
