"""The pen: every mark in a film goes through here.

Flat hand-cut fills, tapered dip-pen ink (always a filled polygon, never a stroke),
and the small textures the look is made of: ticks, dots, dash rows, plaid, planks, masonry, cracks.
"""
import math
from contextlib import contextmanager

import numpy as np
import skia

from .geom import (Rand, barb, ellipse, ink_poly, jitter_loop, noise1, polyline, rect, resample, spline)

INK = "#140c10"    # near-black: the main line, clean and even
FINE = "#4d140a"   # dark red, used slightly translucent for the finest marks

_BLEND = {
    None: skia.BlendMode.kSrcOver, "normal": skia.BlendMode.kSrcOver, "multiply": skia.BlendMode.kMultiply,
    "screen": skia.BlendMode.kScreen, "overlay": skia.BlendMode.kOverlay, "soft": skia.BlendMode.kSoftLight,
    "plus": skia.BlendMode.kPlus, "darken": skia.BlendMode.kDarken, "lighten": skia.BlendMode.kLighten,
}


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return int(c[0]), int(c[1]), int(c[2])


def rgba(c, a=1.0):
    r, g, b = rgb(c)
    return skia.Color(r, g, b, int(round(255 * max(0.0, min(1.0, a)))))


def hexc(r, g, b):
    return "#%02x%02x%02x" % (int(max(0, min(255, round(r)))), int(max(0, min(255, round(g)))), int(max(0, min(255, round(b)))))


def mix(c1, c2, k):
    a, b = rgb(c1), rgb(c2)
    return hexc(*(a[i] + (b[i] - a[i]) * k for i in range(3)))


def darker(c, k=0.15):
    return mix(c, "#1a1030", k)


def lighter(c, k=0.15):
    return mix(c, "#fff6e8", k)


def to_path(contours):
    path = skia.Path()
    for C in contours:
        if len(C) >= 3:
            path.addPoly([skia.Point(float(x), float(y)) for x, y in C], True)
    return path


class Pen:
    def __init__(self, canvas, seed="pen", line=4.0, ink=INK):
        self.c = canvas
        self.seed = seed
        self.rng = Rand(seed)
        self.line = line          # default ink width in px at 1080 wide: keep it 3-5
        self.ink_color = ink
        self.warp = None          # optional fn(dense Nx2 array) -> array, e.g. a jaw drop
        self.seams = []           # regions (in canvas pixels) where a puppet's shadow band must not draw

    def seam(self, pts):
        """Mark a region of this drawing as a seam: where it runs on into the next part (a wrist into a forearm),
        so the puppet's light does not draw a shadow band along an edge that is not really there."""
        p = skia.Path(self.path(pts, closed=True, smooth=False))
        p.transform(self.c.getTotalMatrix())
        self.seams.append(p)

    # ------------------------------------------------------------ basics
    def reseed(self, *name):
        """Call at the start of every part: the part then redraws identically every frame."""
        self.rng = Rand(self.seed, *name)
        return self

    def dense(self, pts, closed=False, smooth=True, step=3.0):
        if isinstance(pts, np.ndarray):
            return pts
        P = spline(pts, closed, step) if smooth else polyline(pts, closed)
        return self.warp(P) if self.warp is not None else P

    def path(self, pts, closed=True, smooth=True):
        if isinstance(pts, skia.Path):
            return pts
        return to_path([self.dense(pts, closed, smooth)])

    def paint(self, color, alpha=1.0, blend=None):
        p = skia.Paint(AntiAlias=True, Color=rgba(color, alpha))
        if blend:
            p.setBlendMode(_BLEND[blend])
        return p

    # ------------------------------------------------------------ fills and ink
    def fill(self, pts, color, alpha=1.0, smooth=True, jitter=1.0, blend=None):
        """Flat, hand-cut colour shape. Returns its path (use it as a region for textures or a clip)."""
        if isinstance(pts, skia.Path):
            path = pts
        else:
            path = to_path([jitter_loop(self.dense(pts, True, smooth), self.rng, jitter)])
        self.c.drawPath(path, self.paint(color, alpha, blend))
        return path

    def ink(self, pts, w=None, color=None, alpha=1.0, closed=False, smooth=True, taper=(0.5, 0.5), wobble=0.3,
            swell=0.1, breaks=0):
        """One pen line: even and confident, a little pressure, short tapered ends.
        breaks=n lifts the pen n times along a closed outline, like a hand would."""
        w = self.line if w is None else w
        P = self.dense(pts, closed, smooth)
        if closed and breaks > 0 and len(P) > 30:
            n = len(P)
            cuts = sorted(self.rng.i(0, n) for _ in range(breaks))
            cs = []
            for k, a in enumerate(cuts):
                b = cuts[(k + 1) % len(cuts)] if len(cuts) > 1 else a
                gap = self.rng.i(2, 5)
                idx = np.arange(a + gap, (b if b > a else b + n) - gap + 1) % n
                if len(idx) > 4:
                    cs += ink_poly(P[idx], w, self.rng, (0.8, 0.8), wobble=wobble, swell=swell)
        else:
            cs = ink_poly(P, w, self.rng, taper, wobble=wobble, swell=swell, closed=closed)
        if cs:
            self.c.drawPath(to_path(cs), self.paint(color or self.ink_color, alpha))
        return P

    def shape(self, pts, color, w=None, ink=None, smooth=True, jitter=0.6, breaks=0, alpha=1.0):
        """Fill + inked outline that follows the same hand-cut edge."""
        P = jitter_loop(self.dense(pts, True, smooth), self.rng, jitter)
        path = to_path([P])
        self.c.drawPath(path, self.paint(color, alpha))
        self.ink(P, w, ink, closed=True, breaks=breaks, wobble=0.3)
        return path

    def barbed(self, pts, color, depth=10.0, pitch=10.0, where=None, lean=0.25, alpha=1.0, smooth=True):
        """Solid shape with a sawtooth edge: beards, moustaches, brows, fur, grass, torn paper."""
        P = barb(self.dense(pts, True, smooth), self.rng, depth, pitch, where, lean)
        path = to_path([P])
        self.c.drawPath(path, self.paint(color, alpha))
        return path

    # ------------------------------------------------------------ grouping
    @contextmanager
    def clip(self, region, smooth=True):
        path = self.path(region, True, smooth)
        self.c.save()
        self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        try:
            yield path
        finally:
            self.c.restore()

    @contextmanager
    def cutout(self, region, smooth=True):
        """Everything drawn inside leaves `region` untouched (a window in a wall, a hole in a fence)."""
        path = self.path(region, True, smooth)
        self.c.save()
        self.c.clipPath(path, skia.ClipOp.kDifference, True)
        try:
            yield path
        finally:
            self.c.restore()

    def two_tone(self, draw, dark, lit, light, name="set"):
        """Light and shadow as two flat tones with a hard edge: draw(pen, palette) is run in the shadow palette
        everywhere and again in the lit palette inside the `light` polygon. Same seed, so every mark lines up."""
        self.reseed(name)
        draw(self, dark)
        with self.clip(light, smooth=False):
            self.reseed(name)
            draw(self, lit)

    @contextmanager
    def group(self, alpha=1.0, blend=None, blur=0.0):
        p = skia.Paint()
        p.setAlphaf(alpha)
        if blend:
            p.setBlendMode(_BLEND[blend])
        if blur:
            p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        self.c.saveLayer(None, p)
        try:
            yield
        finally:
            self.c.restore()

    @contextmanager
    def at(self, x=0.0, y=0.0, rot=0.0, s=1.0, sy=None, flip=False, keep_line=True):
        """Move, turn, scale or mirror what is drawn inside. A scaled-up drawing keeps (nearly) the same pen width:
        a big hand in an insert must not get a marker outline."""
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        self.c.scale(-s if flip else s, s if sy is None else sy)
        old = self.line
        if keep_line and s != 1.0:
            self.line = old / (abs(s) ** 0.85)
        try:
            yield
        finally:
            self.line = old
            self.c.restore()

    @contextmanager
    def warped(self, fn):
        old, self.warp = self.warp, fn
        try:
            yield
        finally:
            self.warp = old

    # ------------------------------------------------------------ small marks
    def scatter(self, region, n=None, density=1.0):
        """Random points inside a region. density = marks per 100 x 100 px."""
        path = self.path(region)
        b = path.getBounds()
        if b.width() <= 0 or b.height() <= 0:
            return path, []
        m = n * 6 if n is not None else int(density * b.width() * b.height() / 1e4)
        xs = self.rng.g.uniform(b.left(), b.right(), m)
        ys = self.rng.g.uniform(b.top(), b.bottom(), m)
        pts = [(float(x), float(y)) for x, y in zip(xs, ys) if path.contains(float(x), float(y))]
        return path, pts[:n] if n is not None else pts

    @staticmethod
    def _tick(out, x, y, deg, ln, w, curve):
        a = math.radians(deg)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        mx, my = x + dx * ln * 0.42 + nx * curve * ln, y + dy * ln * 0.42 + ny * curve * ln
        out.addPoly([skia.Point(x, y), skia.Point(mx + nx * w / 2, my + ny * w / 2), skia.Point(x + dx * ln, y + dy * ln),
                     skia.Point(mx - nx * w / 2, my - ny * w / 2)], True)

    def ticks(self, region, n=None, density=1.0, length=(5, 10), w=2.0, angle=90.0, spread=22.0, color=None, alpha=1.0,
              curve=0.12, clip=True):
        """Short tapered strokes: stubble, pores, chest hair, grass, chips. angle in degrees (90 = down) or fn(x, y)."""
        path, pts = self.scatter(region, n, density)
        out = skia.Path()
        for x, y in pts:
            deg = (angle(x, y) if callable(angle) else angle) + self.rng.n(spread)
            self._tick(out, x, y, deg, self.rng.u(*length), w * self.rng.u(0.7, 1.2), self.rng.u(-curve, curve))
        self._marks(out, path if clip else None, color, alpha)

    def dots(self, region, n=None, density=1.0, r=(0.8, 1.8), color=None, alpha=1.0):
        """Pores, freckles, grit."""
        path, pts = self.scatter(region, n, density)
        out = skia.Path()
        for x, y in pts:
            a = self.rng.u(*r)
            out.addOval(skia.Rect.MakeXYWH(x - a, y - a * self.rng.u(0.7, 1.1), 2 * a, 2 * a * self.rng.u(0.7, 1.1)))
        self._marks(out, None, color, alpha)

    def stipple(self, cx, cy, rx, ry, n=120, r=(1.2, 3.4), color="#e2502e", alpha=0.75, region=None):
        """A cloud of irregular specks, densest in the middle: blush, rust, soot, moss."""
        out = skia.Path()
        for _ in range(n):
            x, y = cx + self.rng.n(rx * 0.42), cy + self.rng.n(ry * 0.42)
            a = self.rng.u(*r)
            k = self.rng.i(4, 7)
            ph = self.rng.u(0, 6.28)
            out.addPoly([skia.Point(x + a * self.rng.u(0.5, 1.3) * math.cos(ph + 6.283 * j / k),
                                    y + a * self.rng.u(0.5, 1.3) * math.sin(ph + 6.283 * j / k)) for j in range(k)], True)
        self._marks(out, self.path(region) if region is not None else None, color, alpha)

    def dashes(self, region, row=12.0, pitch=16.0, length=(7, 13), w=2.2, angle=90.0, spread=7.0, color=None, alpha=1.0,
               skip=0.12, curve=0.08):
        """Rows of short dashes on a loose grid: hair, fur, wool, knits, thatch. angle may be fn(x, y)."""
        path = self.path(region)
        b = path.getBounds()
        out = skia.Path()
        yy, k = b.top(), 0
        while yy < b.bottom():
            xx = b.left() + (pitch / 2 if k % 2 else 0)
            while xx < b.right():
                x, y = xx + self.rng.n(pitch * 0.18), yy + self.rng.n(row * 0.18)
                if not self.rng.chance(skip) and path.contains(x, y):
                    deg = (angle(x, y) if callable(angle) else angle) + self.rng.n(spread)
                    self._tick(out, x, y, deg, self.rng.u(*length), w * self.rng.u(0.75, 1.15), self.rng.u(-curve, curve))
                xx += pitch
            yy += row
            k += 1
        self._marks(out, path, color, alpha)

    def _marks(self, out, clip_path, color, alpha):
        if clip_path is not None:
            self.c.save()
            self.c.clipPath(clip_path, skia.ClipOp.kIntersect, True)
        self.c.drawPath(out, self.paint(color or self.ink_color, alpha))
        if clip_path is not None:
            self.c.restore()

    # ------------------------------------------------------------ cloth
    def plaid(self, region, band=46.0, colors=("#5d7fd6", "#e8a6c0"), w=4.5, angle=0.0, alpha=0.85, double=True):
        """Hand-ruled plaid: wobbly doubled lines in two directions, clipped to the garment."""
        path = self.path(region)
        b = path.getBounds()
        cx, cy = b.centerX(), b.centerY()
        R = math.hypot(b.width(), b.height()) / 2 + band
        self.c.save()
        self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        self.c.translate(cx, cy)
        self.c.rotate(angle)
        for d in range(2):
            col = colors[d % len(colors)]
            k = -R
            while k < R:
                off = k + self.rng.n(band * 0.05)
                for j in range(2 if double else 1):
                    o = off + j * w * 1.9
                    line = [(-R, o + self.rng.n(1.5)), (0, o + self.rng.n(2.0)), (R, o + self.rng.n(1.5))]
                    if d:
                        line = [(y, x) for x, y in line]
                    self.ink(line, w * self.rng.u(0.8, 1.15), col, alpha * self.rng.u(0.75, 1.0), taper=(0, 0), wobble=1.3,
                             swell=0.3)
                k += band
        self.c.restore()

    def stripes(self, region, gap=26.0, w=6.0, angle=90.0, color="#ffffff", alpha=0.9):
        path = self.path(region)
        b = path.getBounds()
        R = math.hypot(b.width(), b.height()) / 2 + gap
        self.c.save()
        self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        self.c.translate(b.centerX(), b.centerY())
        self.c.rotate(angle)
        k = -R
        while k < R:
            o = k + self.rng.n(gap * 0.04)
            self.ink([(-R, o), (0, o + self.rng.n(1.5)), (R, o)], w, color, alpha, taper=(0, 0), wobble=1.0, swell=0.25)
            k += gap
        self.c.restore()

    # ------------------------------------------------------------ sets
    def planks(self, x, y, w, h, n=6, vertical=True, base=None, tone=0.05, seam=None, grain=1.0, knots=0.2, line=None):
        """Boards: plank seams, a few short grain marks, the odd knot. No long hatching."""
        line = (self.line * 0.75) if line is None else line
        seam = seam or self.ink_color
        size = (w if vertical else h) / n
        for i in range(n):
            a = i * size
            if vertical:
                px, py, pw, ph = x + a, y, size, h
            else:
                px, py, pw, ph = x, y + a, w, size
            if base:
                self.fill(rect(px, py, pw + 0.6, ph + 0.6), mix(base, "#1a1030" if self.rng.chance(0.5) else "#fff0d8",
                                                                self.rng.u(0, tone)), smooth=False, jitter=0)
            marks = int(grain * (ph if vertical else pw) * size / 5200)
            for _ in range(marks):
                ln = self.rng.u(18, 70)
                if vertical:
                    gx, gy = px + self.rng.u(6, max(7, pw - 6)), py + self.rng.u(0, max(1, ph - ln))
                    pts = [(gx, gy), (gx + self.rng.n(1.5), gy + ln / 2), (gx + self.rng.n(1.5), gy + ln)]
                else:
                    gx, gy = px + self.rng.u(0, max(1, pw - ln)), py + self.rng.u(6, max(7, ph - 6))
                    pts = [(gx, gy), (gx + ln / 2, gy + self.rng.n(1.5)), (gx + ln, gy + self.rng.n(1.5))]
                self.ink(pts, line * 0.7, FINE, 0.55, wobble=0.4)
            if self.rng.chance(knots):
                kx, ky = px + pw * self.rng.u(0.3, 0.7), py + ph * self.rng.u(0.15, 0.85)
                r = self.rng.u(5, 9)
                self.ink(ellipse(kx, ky, r * (0.7 if vertical else 1.4), r * (1.4 if vertical else 0.7)), line * 0.7, FINE, 0.7,
                         closed=True, breaks=1)
            if i:
                self._seam((px, py), (px, py + ph) if vertical else (px + pw, py), line, seam)

    def _seam(self, p0, p1, w, color):
        """A long edge drawn the way a hand draws it: two or three strokes with small lifts."""
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        k = max(1, int(L / self.rng.u(260, 520)))
        cuts = [0.0] + sorted(self.rng.u(0.1, 0.9) for _ in range(k - 1)) + [1.0]
        for a, b in zip(cuts[:-1], cuts[1:]):
            a2, b2 = a + (8 / L if a else 0), b - (8 / L if b < 1 else 0)
            if b2 - a2 < 0.02:
                continue
            q0 = (p0[0] + (p1[0] - p0[0]) * a2, p0[1] + (p1[1] - p0[1]) * a2)
            q1 = (p0[0] + (p1[0] - p0[0]) * b2, p0[1] + (p1[1] - p0[1]) * b2)
            self.ink([q0, ((q0[0] + q1[0]) / 2 + self.rng.n(0.8), (q0[1] + q1[1]) / 2 + self.rng.n(0.8)), q1], w, color,
                     wobble=0.7)

    def masonry(self, x, y, w, h, course=64.0, block=(110, 190), base=None, tone=0.06, line=None, color=None, chips=1.0,
                cracks=2):
        """Stone or brick in courses: staggered joints, pen lifts, chips, a couple of branching cracks."""
        line = (self.line * 0.75) if line is None else line
        color = color or self.ink_color
        yy, r = y, 0
        while yy < y + h - 1:
            ch = min(course * self.rng.u(0.92, 1.08), y + h - yy)
            xx = x - (self.rng.u(0.2, 0.7) * block[0] if r % 2 else 0)
            while xx < x + w:
                bw = self.rng.u(*block)
                x0, x1 = max(x, xx), min(x + w, xx + bw)
                if base and x1 > x0:
                    self.fill(rect(x0, yy, x1 - x0 + 0.6, ch + 0.6), mix(base, "#1a1030" if self.rng.chance(0.5) else "#fff0d8",
                                                                         self.rng.u(0, tone)), smooth=False, jitter=0)
                if x < xx + bw < x + w and not self.rng.chance(0.12):
                    self._seam((xx + bw, yy + 3), (xx + bw, yy + ch - 3), line, color)
                xx += bw
            if yy > y:
                self._seam((x, yy), (x + w, yy), line, color)
            yy += ch
            r += 1
        box = rect(x, y, w, h)
        if chips:
            self.ticks(box, density=chips * 0.5, length=(3, 8), w=1.8, angle=lambda a, b: self.rng.u(0, 360), color=FINE,
                       alpha=0.6)
            self.dots(box, density=chips * 0.6, r=(0.7, 1.6), color=FINE, alpha=0.5)
        for _ in range(cracks):
            self.crack(x + self.rng.u(0.1, 0.9) * w, y + self.rng.u(0.05, 0.6) * h, self.rng.u(60, 120), self.rng.u(70, 160))

    def crack(self, x, y, angle=80.0, length=120.0, w=2.6, branch=2, color=None):
        """A branching crack in plaster or stone."""
        pts, a, d = [(x, y)], angle, 0.0
        while d < length:
            a += self.rng.n(18)
            s = self.rng.u(9, 18)
            x, y = x + math.cos(math.radians(a)) * s, y + math.sin(math.radians(a)) * s
            pts.append((x, y, 1))
            d += s
        self.ink(pts, w, color or self.ink_color, taper=(0.3, 1.6), wobble=0.2, smooth=False)
        for _ in range(branch):
            if length > 40 and len(pts) > 3:
                bx, by = pts[self.rng.i(1, len(pts) - 1)][:2]
                self.crack(bx, by, angle + self.rng.pick((-1, 1)) * self.rng.u(30, 60), length * self.rng.u(0.3, 0.5), w * 0.75,
                           branch - 1, color)

    # ------------------------------------------------------------ light
    def glow(self, x, y, r, color="#fff3d0", alpha=0.6, blend=None):
        """Soft halo: a moon, a lamp. The only soft thing in the picture."""
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [rgba(color, alpha), rgba(color, alpha * 0.35),
                                                                           rgba(color, 0.0)], [0.0, 0.45, 1.0]))
        if blend:
            p.setBlendMode(_BLEND[blend])
        self.c.drawCircle(x, y, r, p)

    def glint(self, x, y, r=10.0, color="#fffbe8"):
        """One glint per lamp, coin or blade."""
        pts = []
        for i in range(8):
            a = math.radians(45 * i + 90)
            rr = r if i % 2 == 0 else r * 0.22
            pts.append(skia.Point(x + rr * math.cos(a), y + rr * math.sin(a)))
        path = skia.Path()
        path.addPoly(pts, True)
        self.c.drawPath(path, self.paint(color))

    def text(self, s, x, y, size=40.0, color=None, rot=0.0, font=None, alpha=1.0):
        """Lettering on a prop or a sign, centred on (x, y). Keep it short; narration belongs in the captions."""
        from .finish import FONT
        f = skia.Font(skia.Typeface.MakeFromFile(font or FONT), size)
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        self.c.drawString(s, -f.measureText(s) / 2, size * 0.36, f, self.paint(color or self.ink_color, alpha))
        self.c.restore()

    def gradient(self, x, y, w, h, top, bottom):
        """Vertical two-colour wash for skies only; everything else is flat."""
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)], [rgba(top), rgba(bottom)]))
        self.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
