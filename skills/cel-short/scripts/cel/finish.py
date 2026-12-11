"""The old-cartoon finish (run on the whole frame) and the captions (burned on top afterwards, so they stay crisp)."""
import math
import os

import numpy as np
import skia

from .geom import Rand
from .pen import rgba
from .rig import SAMPLING

FONT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts", "Montserrat-Black.ttf"))


# Clean SDR grade in sRGB code values; applied to artwork before captions.
# 1.05 contrast, 1.03 saturation, modest midtone lift. Alpha unchanged.
CLEAN_COLOR_MATRIX = (
    1.0748031, -0.0225288, -0.0022743, 0, -0.015,
    -0.0066969, 1.0589712, -0.0022743, 0, -0.015,
    -0.0066969, -0.0225288, 1.0792257, 0, -0.015,
    0, 0, 0, 1, 0,
)


# 1.08 saturation with luma held steady and a small lift in midtones.
# The scene palette provides most of the colour separation.
VIVID_COLOR_MATRIX = (
    1.059362, -0.056644, -0.005718, 0, 0.016,
    -0.016838, 1.019556, -0.005718, 0, 0.016,
    -0.016838, -0.056644, 1.070482, 0, 0.016,
    0, 0, 0, 1, 0,
)


class Finish:
    """Cel shot on film: fine grain, a little gate weave and flicker, soft halation around the lights,
    uneven paint, a light vignette, the odd speck of dust. Keep it quiet: it should be felt, not noticed."""

    def __init__(self, grain=0.035, weave=0.0, flicker=0.004, bleed=0.0, paper=0.025, vignette=0.08, dust=0.02, seed="finish", clean_color=True, *, color_matrix=CLEAN_COLOR_MATRIX):
        self.grain, self.weave, self.flicker, self.bleed = grain, weave, flicker, bleed
        self.paper, self.vignette, self.dust, self.seed = paper, vignette, dust, seed
        self._size = None
        self.color_matrix = color_matrix if clean_color else None

    @classmethod
    def classic(cls, seed="finish"):
        """Original film finish for exact A/B comparison or a deliberately vintage episode."""
        return cls(grain=0.09, weave=0.7, flicker=0.012, bleed=0.10, paper=0.06,
                   vignette=0.2, dust=0.12, seed=seed, clean_color=False)

    @classmethod
    def vivid(cls, seed="finish"):
        """Brighter historical cel look with clean paint and a pre-caption grade."""
        return cls(grain=0, flicker=0, bleed=0, paper=0, dust=0,
                   vignette=0.075, seed=seed, color_matrix=VIVID_COLOR_MATRIX)

    def _setup(self, w, h):
        self._size = (w, h)
        g = np.random.default_rng(7)
        self._grains = []
        gw, gh = max(2, w // 2), max(2, h // 2)
        for _ in range(8):
            a = np.clip(128 + g.normal(0, 46, (gh, gw)), 0, 255).astype(np.uint8)
            self._grains.append(skia.Image.fromarray(np.dstack([a, a, a, np.full_like(a, 255)]).copy()))
        pw, ph = max(2, w // 40), max(2, h // 40)
        a = np.clip(128 + g.normal(0, 34, (ph, pw)), 0, 255).astype(np.uint8)
        self._paper = skia.Image.fromarray(np.dstack([a, a, a, np.full_like(a, 255)]).copy())

    def apply(self, canvas, image, index, w, h):
        if (self.grain or self.paper) and self._size != (w, h):
            self._setup(w, h)
        if self.color_matrix is not None:
            grade = skia.Paint()
            grade.setColorFilter(skia.ColorFilters.Matrix(list(self.color_matrix)))
            canvas.saveLayer(None, grade)
        two = index // 2
        r = Rand(self.seed, "weave", two)
        dx, dy = r.n(self.weave * w / 1080.0), r.n(self.weave * w / 1080.0)
        m = skia.Matrix()
        m.setTranslate(dx, dy)
        p = skia.Paint()
        p.setShader(image.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, SAMPLING, m))
        if self.flicker:
            k = 1.0 + r.n(self.flicker)
            p.setColorFilter(skia.ColorFilters.Matrix([k, 0, 0, 0, 0, 0, k, 0, 0, 0, 0, 0, k, 0, 0, 0, 0, 0, 1, 0]))
        canvas.drawPaint(p)
        if self.bleed:
            b = skia.Paint()
            b.setShader(image.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, SAMPLING, m))
            b.setImageFilter(skia.ImageFilters.Blur(9.0 * w / 1080.0, 9.0 * w / 1080.0, skia.TileMode.kClamp))
            b.setBlendMode(skia.BlendMode.kScreen)
            b.setAlphaf(self.bleed)
            canvas.saveLayer(None, b)
            canvas.drawPaint(skia.Paint(Shader=image.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, SAMPLING, m)))
            canvas.restore()
        full = skia.Rect.MakeWH(w, h)
        if self.paper:
            q = skia.Paint(BlendMode=skia.BlendMode.kSoftLight)
            q.setAlphaf(self.paper)
            canvas.drawImageRect(self._paper, full, skia.SamplingOptions(skia.CubicResampler.Mitchell()), q)
        if self.grain:
            q = skia.Paint(BlendMode=skia.BlendMode.kOverlay)
            q.setAlphaf(self.grain)
            canvas.drawImageRect(self._grains[index % len(self._grains)], full, SAMPLING, q)
        if self.vignette:
            q = skia.Paint()
            R = math.hypot(w, h) / 2
            q.setShader(skia.GradientShader.MakeRadial(skia.Point(w / 2, h / 2), R, [rgba("#0a0612", 0.0), rgba("#0a0612", 0.0),
                                                                                    rgba("#0a0612", self.vignette)], [0.0, 0.55, 1.0]))
            canvas.drawPaint(q)
        if self.dust:
            d = Rand(self.seed, "dust", two)
            if d.chance(self.dust):
                q = skia.Paint(AntiAlias=True, Color=rgba("#170b08", 0.5))
                for _ in range(d.i(1, 3)):
                    canvas.drawCircle(d.u(0, w), d.u(0, h), d.u(0.8, 2.2) * w / 1080.0, q)

        if self.color_matrix is not None:
            canvas.restore()


def chunk_words(words, max_words=4, max_chars=18, pause=0.55, hold=0.8, min_read=0.48):
    """Group timed words into readable cues. Prefer natural breaks and a minimum
    reading time. Every new cue still starts on its own first spoken word."""
    norm = []
    for word in words:
        text = (word.get("w") or word.get("word") or word.get("text") or "").strip()
        if text:
            start = float(word.get("t0", word.get("s", word.get("start", 0.0))))
            end = float(word.get("t1", word.get("e", word.get("end", 0.0))))
            norm.append((start, end, text))

    # Choose line breaks together. A greedy full line often leaves the last
    # syllable or a surname flashing alone before the next sentence.
    count = len(norm)
    cost = [0.0] * (count + 1)
    next_break = [count] * count
    for start in range(count - 1, -1, -1):
        best = math.inf
        chars = 0
        for end in range(start, min(start + max(1, max_words), count)):
            _, spoken_end, text = norm[end]
            chars += len(text) + (end > start)
            last = text.rstrip("”»’\"')]")
            sentence_end = last.endswith((".", "!", "?", "…"))
            clause_end = last.endswith((",", ":", ";", "—"))
            # The renderer can fit a slightly longer line for a sentence
            # ending. Keep the final word with its phrase when possible.
            char_limit = max_chars + (6 if sentence_end else 0)
            if chars > char_limit and end > start:
                break
            after = norm[end + 1][0] if end + 1 < count else math.inf
            duration = min(spoken_end + hold, after) - norm[start][0]
            # One cost per cue favours phrases. Short flashes and isolated
            # words cost more; a comma is a good place for the eye to reset.
            penalty = 1.0 + 8.0 * max(0.0, min_read - duration)
            if end == start:
                penalty += 0.35
            if clause_end:
                penalty -= 0.45
            score = penalty + cost[end + 1]
            if score <= best:
                best = score
                next_break[start] = end + 1
            if sentence_end or after - spoken_end > pause:
                break
        cost[start] = best

    cues = []
    start = 0
    while start < count:
        stop = next_break[start]
        onset = norm[start][0]
        end = max(norm[stop - 1][1] + hold, onset + 0.25)
        if stop < count:
            end = min(end, norm[stop][0])
        cues.append((onset, end, " ".join(w[2] for w in norm[start:stop])))
        start = stop
    return cues


def plan_words(text, t0=0.0, wps=3.0):
    """No voice yet: spread the script across time by word length (about 3 words a second)."""
    out, t = [], t0
    for w in text.split():
        d = (0.55 + 0.45 * len(w.strip(".,!?;:…\"'")) / 4.7) / wps * 0.86
        out.append({"w": w, "t0": round(t, 3), "t1": round(t + d, 3)})
        t += d + (0.3 if w[-1] in ".!?…" else 0.12 if w[-1] in ",;:" else 0.0)
    return out


def caption_typeface(font=None):
    """The caption face: a font file if one is given, else the system's Futura Bold (the geometric bold the format uses,
    present on macOS), else the bundled Montserrat Black."""
    if font:
        return skia.Typeface.MakeFromFile(font)
    try:
        tf = skia.FontMgr().matchFamilyStyle("Futura", skia.FontStyle.Bold())
        if tf is not None and tf.getFamilyName() == "Futura":
            return tf
    except Exception:
        pass
    return skia.Typeface.MakeFromFile(FONT)


class Caption:
    """Steady, outlined captions with explicit line breaks for short opening titles."""

    def __init__(self, font=None, size=64, y=0.70, fill="#f2d81c", outline="#140c10", stroke=12, shadow=5, max_w=0.68, x=0.46, animate=False):
        self.x, self.animate = x, animate
        self.tf = caption_typeface(font)
        self.size, self.y, self.fill, self.outline = size, y, fill, outline
        self.stroke, self.shadow, self.max_w = stroke, shadow, max_w

    def draw(self, canvas, text, age, w, h, y=None):
        """Draw on a w x h frame; returns the caption's rect (to check it stays off faces and hands)."""
        k = w / 1080.0
        font = skia.Font(self.tf, self.size * k)
        lines = text.splitlines() or [""]
        widths = [font.measureText(line) for line in lines]
        tw = max(widths)
        if tw > self.max_w * w:
            font.setSize(self.size * k * self.max_w * w / tw)
            widths = [font.measureText(line) for line in lines]
            tw = max(widths)
        sz = font.getSize()
        pop = 1.0
        if self.animate and age < 0.3:
            pop += 0.12 * math.exp(-age / 0.045) * math.cos(age / 0.09 * math.pi)
        cx, cy = w * self.x, (self.y if y is None else y) * h
        canvas.save()
        canvas.translate(cx, cy)
        canvas.scale(pop, pop)
        st = skia.Paint(AntiAlias=True, Color=rgba(self.outline), Style=skia.Paint.kStroke_Style, StrokeWidth=self.stroke * k * sz / (self.size * k),
                        StrokeJoin=skia.Paint.kRound_Join)
        fi = skia.Paint(AntiAlias=True, Color=rgba(self.fill))
        leading = sz * 1.12
        rise = (len(lines) - 1) * leading
        for index, (line, width) in enumerate(zip(lines, widths)):
            x0 = -width / 2
            base = sz * 0.36 - rise + index * leading
            canvas.drawString(line, x0, base + self.shadow * k, font, st)
            canvas.drawString(line, x0, base, font, st)
            canvas.drawString(line, x0, base, font, fi)
        canvas.restore()
        # Include the pop, ink and shadow when checking caption overlap.
        half_width = pop * (tw + st.getStrokeWidth()) / 2
        top = pop * (rise + sz * 0.5 + st.getStrokeWidth() / 2)
        bottom = pop * (sz * 0.55 + st.getStrokeWidth() / 2 + self.shadow * k)
        return (cx - half_width, cy - top, cx + half_width, cy + bottom)
