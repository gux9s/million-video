"""Geometry for hand-inked drawing: seeded randomness, splines, ink outlines, hand-cut edges.

Everything here is plain numpy. Points are (x, y) in pixels, y grows down.
A control point may carry a third truthy item to mark a sharp corner: (x, y, 1).
"""
import math
import zlib

import numpy as np


# ---------------------------------------------------------------- randomness
def seed_of(*parts):
    """Stable across processes (Python's hash() is salted per run)."""
    return zlib.crc32("/".join(str(p) for p in parts).encode()) & 0xFFFFFFFF


class Rand:
    """Seeded RNG. Reseed at the start of every body part so it redraws the same way every frame."""

    def __init__(self, *seed):
        self.g = np.random.default_rng(seed_of(*seed))

    def u(self, a=0.0, b=1.0):
        return float(self.g.uniform(a, b))

    def n(self, s=1.0):
        return float(self.g.normal(0.0, s))

    def i(self, a, b):
        return int(self.g.integers(a, b))

    def pick(self, seq):
        return seq[int(self.g.integers(0, len(seq)))]

    def chance(self, p):
        return bool(self.g.random() < p)


# ---------------------------------------------------------------- scalars
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, k):
    return a + (b - a) * k


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def rot(p, deg, about=(0.0, 0.0)):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    x, y = p[0] - about[0], p[1] - about[1]
    return (about[0] + x * c - y * s, about[1] + x * s + y * c)


def mirror(pts, x=0.0):
    """Mirror control points about a vertical line (keeps corner flags), reversed so winding is kept."""
    return [(2 * x - p[0], p[1], *p[2:]) for p in pts][::-1]


# ---------------------------------------------------------------- splines
def _cr_segment(p0, p1, p2, p3, n, alpha=0.5):
    def tj(ti, a, b):
        return ti + max(float(np.hypot(*(b - a))), 1e-4) ** alpha

    t0 = 0.0
    t1 = tj(t0, p0, p1)
    t2 = tj(t1, p1, p2)
    t3 = tj(t2, p2, p3)
    t = np.linspace(t1, t2, n, endpoint=False)[:, None]
    a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
    a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
    a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
    b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
    b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
    return (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2


def _line(a, b, step):
    n = max(2, int(np.hypot(*(b - a)) / step) + 1)
    return a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None]


def _smooth_open(P, step):
    if len(P) == 2:
        return np.vstack([_line(P[0], P[1], step), P[1:]])
    E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(E) - 2):
        n = max(2, int(np.hypot(*(E[i + 1] - E[i])) / step) + 1)
        out.append(_cr_segment(E[i - 1], E[i], E[i + 1], E[i + 2], n))
    out.append(P[-1:])
    return np.vstack(out)


def spline(pts, closed=False, step=3.0):
    """Centripetal Catmull-Rom through the control points -> dense polyline (N, 2).
    Points flagged as corners stay sharp. A closed result does not repeat its first point."""
    if isinstance(pts, np.ndarray):
        return pts
    xy = np.array([[p[0], p[1]] for p in pts], float)
    corner = [len(p) > 2 and bool(p[2]) for p in pts]
    n = len(xy)
    if n < 2:
        return xy
    if not any(corner):
        if not closed:
            return _smooth_open(xy, step)
        if n < 3:
            return xy
        E = np.vstack([xy[-1], xy, xy[0], xy[1]])
        out = []
        for i in range(1, n + 1):
            m = max(2, int(np.hypot(*(E[i + 1] - E[i])) / step) + 1)
            out.append(_cr_segment(E[i - 1], E[i], E[i + 1], E[i + 2], m))
        return np.vstack(out)
    if closed:
        k = corner.index(True)
        xy = np.vstack([np.roll(xy, -k, 0), xy[k:k + 1]])
        corner = corner[k:] + corner[:k] + [True]
    idx = [i for i, c in enumerate(corner) if c]
    if not closed:
        idx = sorted(set([0] + idx + [n - 1]))
    out = []
    for a, b in zip(idx[:-1], idx[1:]):
        out.append(_smooth_open(xy[a:b + 1], step)[:-1])
    if not closed:
        out.append(xy[-1:])
    return np.vstack(out)


def polyline(pts, closed=False, step=6.0):
    """Straight segments, densified (so edges can still be jittered)."""
    xy = np.array([[p[0], p[1]] for p in pts], float)
    if closed:
        xy = np.vstack([xy, xy[:1]])
    out = [_line(xy[i], xy[i + 1], step) for i in range(len(xy) - 1)]
    if not closed:
        out.append(xy[-1:])
    return np.vstack(out)


def length(P):
    return float(np.hypot(*np.diff(P, axis=0).T).sum())


def resample(P, step, closed=False):
    """Evenly spaced points along a polyline."""
    Q = np.vstack([P, P[:1]]) if closed else P
    seg = np.hypot(*np.diff(Q, axis=0).T)
    L = np.concatenate([[0.0], np.cumsum(seg)])
    if L[-1] <= 0:
        return P[:1]
    n = max(2, int(round(L[-1] / step)))
    s = np.linspace(0, L[-1], n, endpoint=not closed)
    return np.stack([np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])], 1)


def normals(P, closed=False):
    if closed:
        d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    elif len(P) > 2:
        d = np.gradient(P, axis=0)
    else:
        d = np.repeat((P[-1] - P[0])[None], len(P), 0)
    L = np.hypot(d[:, 0], d[:, 1])
    L[L == 0] = 1.0
    t = d / L[:, None]
    return np.stack([-t[:, 1], t[:, 0]], 1)


def outward_sign(P):
    """+1 if normals() point away from the inside of a closed loop, else -1."""
    x, y = P[:, 0], P[:, 1]
    area = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    return -1.0 if area > 0 else 1.0


def noise1(n, rng, feature=20.0, closed=False):
    """Smooth 1-D value noise, n samples, about one bump per `feature` samples, roughly in [-1, 1]."""
    k = max(3, int(round(n / max(feature, 1.0))) + 1)
    knots = rng.g.normal(0.0, 0.5, k + 1)
    if closed:
        knots[-1] = knots[0]
    x = np.linspace(0, k, n, endpoint=not closed)
    i = np.minimum(x.astype(int), k - 1)
    f = x - i
    f = f * f * (3 - 2 * f)
    return knots[i] * (1 - f) + knots[i + 1] * f


# ---------------------------------------------------------------- ink and edges
def ink_poly(P, w, rng, taper=(1.0, 1.0), tip=0.12, wobble=0.5, swell=0.16, closed=False):
    """Dense centre line -> contours of a filled, variable-width pen stroke.
    Pressure swells and fades, the line wobbles a little, open ends taper to a point."""
    n = len(P)
    if n < 2:
        return []
    N = normals(P, closed)
    if wobble:
        P = P + N * (noise1(n, rng, 26, closed) * wobble)[:, None]
    seg = np.hypot(*np.diff(P, axis=0).T)
    L = np.concatenate([[0.0], np.cumsum(seg)])
    tot = L[-1]
    prof = 1.0 + swell * noise1(n, rng, 34, closed)
    if not closed and tot > 0:
        cap = min(10.0 * w, tot * 0.48)
        if taper[0] > 0:
            prof = prof * (tip + (1 - tip) * smooth(L / (cap * taper[0])))
        if taper[1] > 0:
            prof = prof * (tip + (1 - tip) * smooth((tot - L) / (cap * taper[1])))
    h = (w * np.maximum(prof, 0.05) / 2.0)[:, None]
    a, b = P + N * h, P - N * h
    if closed:
        return [a, b[::-1]]
    return [np.vstack([a, b[::-1]])]


def jitter_loop(P, rng, amp=1.0, feature=12.0):
    """Push a closed dense loop in and out a little so a flat shape looks cut by hand."""
    if amp <= 0 or len(P) < 8:
        return P
    return P + normals(P, True) * (noise1(len(P), rng, feature, True) * amp)[:, None]


def barb(P, rng, depth=10.0, pitch=10.0, where=None, lean=0.25):
    """Sawtooth edge on a closed dense loop: facial hair, fur, grass, torn paper.
    `where(x, y)` returns 0..1 to limit the barbs to part of the edge."""
    Q = resample(P, pitch / 2.0, closed=True)
    N = normals(Q, True) * outward_sign(Q)
    T = np.stack([N[:, 1], -N[:, 0]], 1)
    out = []
    for i in range(len(Q)):
        k = 1.0 if where is None else float(where(Q[i, 0], Q[i, 1]))
        if i % 2 and k > 0:
            d = depth * k * rng.u(0.5, 1.25)
            out.append(Q[i] + N[i] * d + T[i] * d * lean)
        else:
            out.append(Q[i])
    return np.array(out)


def ellipse(cx, cy, rx, ry=None, rot_deg=0.0, n=10, a0=0.0, a1=360.0):
    """Control points on an ellipse (or an arc of it). Feed to a closed spline for a full ellipse."""
    ry = rx if ry is None else ry
    full = abs(a1 - a0) >= 360.0
    ang = np.linspace(math.radians(a0), math.radians(a1), n, endpoint=not full)
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c) for a in ang]


def rect(x, y, w, h):
    return [(x, y, 1), (x + w, y, 1), (x + w, y + h, 1), (x, y + h, 1)]


def bounds(P):
    P = np.asarray([[p[0], p[1]] for p in P], float)
    return float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())
