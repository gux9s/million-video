"""Timing helpers. Everything is a pure function of time, so any frame can be drawn alone, in any order."""
import math

from .geom import Rand, clamp, smooth

_EASE = {
    "lin": lambda k: k,
    "io": lambda k: k * k * (3 - 2 * k),
    "in": lambda k: k * k,
    "out": lambda k: 1 - (1 - k) ** 2,
    "in3": lambda k: k ** 3,
    "out3": lambda k: 1 - (1 - k) ** 3,
}


def ease(t, t0, t1, a=0.0, b=1.0, kind="io"):
    """a before t0, b after t1, eased in between."""
    if t1 <= t0:
        return b if t >= t0 else a
    return a + (b - a) * _EASE[kind](clamp((t - t0) / (t1 - t0)))


def snap(t, t0, a=0.0, b=1.0, over=0.18, settle=0.3, antic=0.0, lead=0.12):
    """Cartoon pose change: arrive in ONE frame, overshoot, settle. Optional anticipation the other way first.
    Use it for jaws, heads, hands, brows: anything that reacts."""
    if t < t0:
        if antic and t > t0 - lead:
            return a - (b - a) * antic * float(smooth((t - (t0 - lead)) / lead))
        return a
    x = t - t0
    return b + (b - a) * over * math.exp(-x / (settle / 3.0)) * math.cos(x / settle * math.pi * 1.5)


def keys(t, ks, kind="io"):
    """Keyframes [(time, value), ...]; values are numbers or tuples. Holds before the first and after the last."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, a), (t1, b) in zip(ks[:-1], ks[1:]):
        if t <= t1:
            k = _EASE[kind](clamp((t - t0) / (t1 - t0))) if t1 > t0 else 1.0
            if isinstance(a, (tuple, list)):
                return tuple(x + (y - x) * k for x, y in zip(a, b))
            return a + (b - a) * k
    return ks[-1][1]


def steps(t, ks):
    """[(time, name), ...] -> (current name, seconds since it started, previous name)."""
    cur, since, prev = ks[0][1], t - ks[0][0], ks[0][1]
    for i, (t0, name) in enumerate(ks):
        if t >= t0:
            cur, since, prev = name, t - t0, ks[i - 1][1] if i else name
    return cur, since, prev


def twos(t, fps=12.0):
    """Hold drawings for two frames (12 a second), the way cels were shot. Keep the camera on ones."""
    return math.floor(t * fps + 1e-6) / fps


def breathe(t, period=3.4, phase=0.0):
    return math.sin(2 * math.pi * (t / period + phase))


def wiggle(t, period=1.0, seed=0.0):
    """Smooth, never-repeating drift in -1..1: smoke, flags, lamp flicker, a nervous hand."""
    return (math.sin(2 * math.pi * (t / period + seed)) * 0.6 + math.sin(2 * math.pi * (t / (period * 0.37) + seed * 3.1)) * 0.3
            + math.sin(2 * math.pi * (t / (period * 2.3) + seed * 7.7)) * 0.3) / 1.2


def blink(t, seed=0, every=(2.2, 4.4), dur=0.13):
    """0 = eyes open, 1 = closed. A character that is calm breathes and blinks."""
    r = Rand("blink", seed)
    x = r.u(0.4, every[0])
    while x < t - dur:
        x += r.u(*every)
    return 1.0 if x <= t <= x + dur else 0.0


def shake(t, t0, amp=16.0, dur=0.35, seed=0):
    """Camera or prop shake after an impact at t0 -> (dx, dy). Changes on twos, dies away."""
    if t < t0 or t > t0 + dur:
        return (0.0, 0.0)
    k = 1 - (t - t0) / dur
    r = Rand("shake", seed, int((t - t0) * 15))
    return (r.n(amp * k * 0.7), r.n(amp * k))


def pop(t, t0, amount=0.08, dur=0.14):
    """Scale bump when a head or a prop swaps drawing: 1 + amount for a frame or two, then back."""
    if t < t0 or t > t0 + dur:
        return 1.0
    return 1.0 + amount * (1 - (t - t0) / dur) ** 2


def mixd(a, b, k):
    """Blend two expression dicts. k may run past 1 (overshoot). Non-numbers switch at the halfway point."""
    out = dict(a)
    for key, vb in b.items():
        va = a.get(key, vb)
        if isinstance(vb, bool) or not isinstance(vb, (int, float)) or not isinstance(va, (int, float)):
            out[key] = vb if k >= 0.5 else va
        else:
            out[key] = va + (vb - va) * k
    return out
