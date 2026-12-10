"""Jointed cut-out puppets. Every part is drawn once per state into its own transparent layer and then only moved,
so drawings never shimmer: what you move is the only thing that moves."""
import math
from collections import OrderedDict

import skia

from .pen import Pen, rgb

SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
_RES = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0)
_BUDGET = 140e6  # cached pixels per puppet before old drawings are dropped


def res_for(scale):
    for r in _RES:
        if r >= scale * 0.98:
            return r
    return _RES[-1]


def total_scale(canvas):
    m = canvas.getTotalMatrix()
    return math.sqrt(abs(m.getScaleX() * m.getScaleY() - m.getSkewX() * m.getSkewY()))


def _freeze(st):
    if not st:
        return ()
    return tuple(sorted((k, round(v, 3) if isinstance(v, float) else v) for k, v in st.items()))


def grade(mul=(1.0, 1.0, 1.0), add=(0.0, 0.0, 0.0), flat=None, k=0.0):
    """Relight a finished drawing. mul/add tint it (night: mul=(.55,.6,1.0)); flat + k pushes it towards a
    single colour (k=1 is a pure silhouette, e.g. a figure against a bright doorway)."""
    f = [c / 255.0 for c in rgb(flat)] if flat else (0.0, 0.0, 0.0)
    m = []
    for i in range(3):
        row = [0.0, 0.0, 0.0, 0.0, add[i] * (1 - k) + f[i] * k]
        row[i] = mul[i] * (1 - k)
        m += row
    m += [0.0, 0.0, 0.0, 1.0, 0.0]
    return skia.ColorFilters.Matrix(m)


class Part:
    def __init__(self, name, draw, box, parent, at, z):
        self.name, self.draw, self.box, self.parent, self.at, self.z = name, draw, box, parent, at, z


class Puppet:
    """A character (or a prop) made of parts.

        p = Puppet("foreman")
        p.part("body", draw_body, box=(-320, -700, 320, 60), z=0)                       # root, pivot at the hips
        p.part("head", draw_head, box=(-300, -700, 300, 160), parent="body", at=(0, -640), z=5)
        p.set("head", rot=-6, st=expr)   # st is passed to draw(pen, st) and keys the cache

    draw(pen, st) draws in local coordinates with (0, 0) at the part's pivot. box = its local extents.
    """

    def __init__(self, name, line=4.0):
        self.name, self.line = name, line
        self.parts = OrderedDict()
        self.state = {}
        self._cache = OrderedDict()
        self._seams = {}          # image key -> the seam regions its drawing marked (pen.seam)
        self._pixels = 0
        self.light = None         # (dx, dy) on screen, pointing at the light: turns on two-tone shading
        self.shade = dict(color="#9aa0e6", amount=0.62, width=0.085, rim=0.0, rim_color="#fff1dc")

    def lit(self, dx, dy, **shade):
        """Light the puppet from a direction on screen, e.g. lit(-0.7, -0.7) for a sun up and to the left.
        Every part then gets a hard band of cool shadow along the edges that face away from the light (and, with
        rim=0..1, a thin warm edge on the side that faces it). The band follows each part as it turns."""
        n = math.hypot(dx, dy) or 1.0
        self.light = (dx / n, dy / n)
        self.shade.update(shade)
        return self

    def part(self, name, draw, box, parent=None, at=(0.0, 0.0), z=0):
        self.parts[name] = Part(name, draw, box, parent, at, z)
        self.state[name] = {}
        return self

    def set(self, name, **kw):
        """rot (degrees), dx, dy, s / sx / sy, st (drawing state dict), hide, z."""
        self.state[name].update(kw)
        return self

    def reset(self):
        for k in self.state:
            self.state[k] = {}
        return self

    # ------------------------------------------------------------
    def _shaded(self, part, st, res, lq, q):
        """The part's drawing with the shadow band for light direction q (in 15-degree steps, in the part's own space)."""
        sh = self.shade
        key = (part.name, _freeze(st), res, lq, q, sh["color"], sh["amount"], sh["width"], sh["rim"])
        img = self._cache.get(key)
        if img is not None:
            self._cache.move_to_end(key)
            return img
        base = self._image(part, st, res, lq)
        seams = self._seams.get((part.name, _freeze(st), res, lq), ())
        w, h = base.width(), base.height()
        a = math.radians(q * 15.0)
        lx, ly = math.cos(a), math.sin(a)
        d = max(6.0, min(90.0, sh["width"] * min(part.box[2] - part.box[0], part.box[3] - part.box[1]))) * res
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        c.clear(0)
        c.drawImage(base, 0, 0)

        def band(off, color, amount, blend):
            m = skia.Surface(w, h)
            mc = m.getCanvas()
            mc.clear(0)
            mc.drawImage(base, 0, 0)
            mc.drawImage(base, lx * off, ly * off, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kDstOut))
            for sp in seams:                                                   # no band where the part runs on into the next one
                er = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)
                er.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.0, 4.0 * res)))
                mc.drawPath(sp, er)
            p = skia.Paint(BlendMode=blend)
            p.setAlphaf(amount)
            r, g, b = rgb(color)
            p.setColorFilter(skia.ColorFilters.Blend(skia.Color(r, g, b), skia.BlendMode.kSrcIn))
            c.drawImage(m.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), p)

        band(d, sh["color"], sh["amount"], skia.BlendMode.kMultiply)          # the side away from the light
        if sh["rim"] > 0:
            band(-max(3.0, d * 0.22), sh["rim_color"], sh["rim"], skia.BlendMode.kScreen)
        img = surf.makeImageSnapshot().withDefaultMipmaps()
        self._cache[key] = img
        self._pixels += w * h
        while self._pixels > _BUDGET and len(self._cache) > 1:
            _, old = self._cache.popitem(last=False)
            self._pixels -= old.width() * old.height()
        return img

    def _image(self, part, st, res, lq=1.0):
        key = (part.name, _freeze(st), res, lq)
        img = self._cache.get(key)
        if img is not None:
            self._cache.move_to_end(key)
            return img
        x0, y0, x1, y1 = part.box
        w, h = int(math.ceil((x1 - x0) * res)) + 4, int(math.ceil((y1 - y0) * res)) + 4
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        c.clear(0)
        c.translate(2, 2)
        c.scale(res, res)
        c.translate(-x0, -y0)
        pen = Pen(c, seed=self.name, line=self.line / (lq ** 0.8))
        pen.reseed(part.name)
        part.draw(pen, st or {})
        if pen.seams:
            self._seams[key] = list(pen.seams)
        img = surf.makeImageSnapshot().withDefaultMipmaps()
        self._cache[key] = img
        self._pixels += w * h
        while self._pixels > _BUDGET and len(self._cache) > 1:
            _, old = self._cache.popitem(last=False)
            self._pixels -= old.width() * old.height()
        return img

    def _matrix(self, name, memo):
        if name in memo:
            return memo[name]
        p, s = self.parts[name], self.state[name]
        m = skia.Matrix()
        if p.parent:
            m.preConcat(self._matrix(p.parent, memo))
        m.preTranslate(p.at[0] + s.get("dx", 0.0), p.at[1] + s.get("dy", 0.0))
        if s.get("rot"):
            m.preRotate(s["rot"])
        k = s.get("s", 1.0)
        m.preScale(s.get("sx", k), s.get("sy", k))
        memo[name] = m
        return m

    def draw(self, canvas, x=0.0, y=0.0, scale=1.0, flip=False, rot=0.0, grade=None, alpha=1.0, blur=0.0, track=None,
             only=None, skip=None, light="own"):
        """Draw the posed puppet with its root pivot at (x, y) in the canvas' current space.
        only / skip = part names, to draw a puppet in two passes around a set layer (body behind a desk, hands on it).
        light = (dx, dy) overrides the puppet's own light for this draw; None draws it flat (shadows, silhouettes)."""
        L = self.light if light == "own" else light
        if L is not None:
            n = math.hypot(L[0], L[1]) or 1.0
            L = (L[0] / n, L[1] / n)
        layer = grade is not None or alpha < 1.0 or blur > 0
        if layer:
            p = skia.Paint()
            p.setAlphaf(alpha)
            if grade is not None:
                p.setColorFilter(grade)
            if blur > 0:
                p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
            canvas.saveLayer(None, p)
        canvas.save()
        canvas.translate(x, y)
        if rot:
            canvas.rotate(rot)
        canvas.scale(-scale if flip else scale, scale)
        memo = {}
        order = sorted(self.parts.values(), key=lambda q: self.state[q.name].get("z", q.z))
        base = total_scale(canvas)
        lq = max(0.3, min(4.0, round(abs(scale) * 20) / 20.0))     # line weight follows the puppet's scale in 5% steps
        for part in order:
            s = self.state[part.name]
            if s.get("hide") or (only is not None and part.name not in only) or (skip is not None and part.name in skip):
                continue
            m = self._matrix(part.name, memo)
            k = math.sqrt(abs(m.getScaleX() * m.getScaleY() - m.getSkewX() * m.getSkewY()))
            res = res_for(base * k)
            canvas.save()
            canvas.concat(m)
            if L is None:
                img = self._image(part, s.get("st"), res, lq)
            else:                                                    # the light, seen from inside this part
                tm = canvas.getTotalMatrix()
                a_, b_, c_, d_ = tm.getScaleX(), tm.getSkewY(), tm.getSkewX(), tm.getScaleY()
                det = a_ * d_ - c_ * b_ or 1e-9
                lx, ly = (d_ * L[0] - c_ * L[1]) / det, (-b_ * L[0] + a_ * L[1]) / det
                img = self._shaded(part, s.get("st"), res, lq, int(round(math.degrees(math.atan2(ly, lx)) / 15.0)) % 24)
            if track is not None:
                r = canvas.getTotalMatrix().mapRect(skia.Rect.MakeLTRB(*part.box))
                track.append((self.name + "." + part.name, (r.left(), r.top(), r.right(), r.bottom())))
            canvas.scale(1.0 / res, 1.0 / res)
            canvas.drawImage(img, part.box[0] * res - 2, part.box[1] * res - 2, SAMPLING)
            canvas.restore()
        canvas.restore()
        if layer:
            canvas.restore()


def prop(name, draw, box, line=4.0):
    """A single cached drawing (a letter, a lamp, an extra in the crowd): a puppet with one part."""
    return Puppet(name, line).part("main", draw, box)
