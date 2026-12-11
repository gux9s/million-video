"""The film: shots on one timeline, whips between them, finish, captions, per-shot encoding, stills and QA."""
import json
import os
from statistics import median
import subprocess
import sys
import time

import numpy as np
import skia

from .finish import FONT, Caption, Finish, chunk_words
from .rig import SAMPLING
from .stage import Frame

WHIPS = ("whip", "whip-l", "whip-r", "whip-u", "whip-d", "zoom")

# Approximate portrait UI, for review only. Actual app overlays vary.
PHONE_OVERLAYS = (
    (0.0, 0.0, 1.0, 0.10),
    (0.84, 0.38, 1.0, 0.80),
    (0.0, 0.80, 1.0, 1.0),
)


def _phone_overlay_rects(w, h):
    return [(left*w, top*h, right*w, bottom*h)
            for left, top, right, bottom in PHONE_OVERLAYS]


def _hits_phone_overlay(rect, zones):
    left, top, right, bottom = rect
    return any(left < x1 and right > x0 and top < y1 and bottom > y0
               for x0, y0, x1, y1 in zones)


def _phone_preview(img):
    w, h = img.width(), img.height()
    surface = skia.Surface(w, h)
    canvas = surface.getCanvas()
    canvas.drawImage(img, 0, 0)
    shade = skia.Paint(Color=skia.Color(17, 26, 43, 110))
    edge = skia.Paint(Color=skia.Color(244, 202, 117, 200),
                      Style=skia.Paint.kStroke_Style, StrokeWidth=max(1, w / 270))
    for coords in _phone_overlay_rects(w, h):
        board = skia.Rect.MakeLTRB(*coords)
        canvas.drawRect(board, shade)
        canvas.drawRect(board, edge)
    return surface.makeImageSnapshot()


def raw_pixel_format():
    """FFmpeg format for the native byte order returned by skia.Surface snapshots."""
    color_type = skia.Surface(1, 1).imageInfo().colorType()
    return {skia.kRGBA_8888_ColorType: "rgba", skia.kBGRA_8888_ColorType: "bgra"}[color_type]


class Shot:
    def __init__(self, name, dur, draw, into, sfx, cap_y, still):
        self.name, self.dur, self.draw, self.into, self.sfx, self.cap_y, self.still = name, dur, draw, into, sfx, cap_y, still


def whip_fx(img, kind, k, sign):
    """k 0..1 = how deep into the transition, sign +1 leaving the shot, -1 arriving."""
    w, h = img.width(), img.height()
    e = k * k
    dx = dy = 0.0
    sc, bx, by = 1.0, 0.5, 0.5
    if kind in ("whip", "whip-l"):
        dx, bx = -sign * e * w * 0.95, 170.0 * k * w / 1080.0
    elif kind == "whip-r":
        dx, bx = sign * e * w * 0.95, 170.0 * k * w / 1080.0
    elif kind == "whip-u":
        dy, by = -sign * e * h * 0.7, 210.0 * k * w / 1080.0
    elif kind == "whip-d":
        dy, by = sign * e * h * 0.7, 210.0 * k * w / 1080.0
    elif kind == "zoom":
        sc = (1 + 1.5 * e) if sign > 0 else 1.0 / (1 + 1.2 * e)
        bx = by = 46.0 * k * w / 1080.0
    m = skia.Matrix()
    m.setTranslate(w / 2 + dx, h / 2 + dy)
    m.preScale(sc, sc)
    m.preTranslate(-w / 2, -h / 2)
    surf = skia.Surface(w, h)
    c = surf.getCanvas()
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(bx, by, skia.TileMode.kClamp)))
    c.drawPaint(skia.Paint(Shader=img.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, SAMPLING, m)))
    c.restore()
    return surf.makeImageSnapshot()


class Film:
    """
        film = Film(out="out")

        @film.shot("office", 2.8, into="cut", sfx=[(0.0, "night ambience")])
        def office(fr):
            fr.camera(540, 960, zoom=ease(fr.t, 0, fr.dur, 1.0, 1.08))
            fr.layers(OFFICE)
            ...

        film.words(json.load(open("words.json")))   # or film.captions([(t0, t1, "text"), ...])
        film.run()                                   # python build.py stills | sheet | strip | render | frame
    """

    def __init__(self, out="out", size=(1080, 1920), fps=30, seed="film", finish=None, caption=None, whip=3, whoosh=True):
        self.out, self.size, self.fps, self.seed = out, size, fps, seed
        self.whoosh = whoosh      # False: whip transitions stay silent (no "whoosh" event on every change of scene)
        self.finish = Finish(seed=seed) if finish is None else finish
        self.caption = caption
        self.whip = whip          # frames on each side of a cut: 3 + 3 = a 6-frame whip
        self.shots, self.caps, self.extra_events = [], [], []
        self._cast = None

    # ------------------------------------------------------------ building
    def shot(self, name, dur, into="whip", sfx=(), cap_y=None, still=None):
        """Register a shot. into = how we ARRIVE in it: cut, whip (left), whip-r, whip-u, whip-d, zoom.
        sfx = [(seconds into the shot, "what it sounds like"), ...] - one sound per event, on its impact frame."""
        def deco(fn):
            self.shots.append(Shot(name, float(dur), fn, into, list(sfx), cap_y, still))
            return fn
        return deco

    def words(self, words, **kw):
        self.caps = chunk_words(words, **kw)

    def captions(self, chunks):
        self.caps = [tuple(c) for c in chunks]

    def sfx(self, t, name):
        self.extra_events.append({"t": float(t), "name": name})

    def nframes(self, i):
        return max(1, int(round(self.shots[i].dur * self.fps)))

    def start(self, i):
        return sum(self.nframes(j) for j in range(i))

    @property
    def duration(self):
        return self.start(len(self.shots)) / self.fps

    def events(self):
        ev = list(self.extra_events)
        for i, sh in enumerate(self.shots):
            t0 = self.start(i) / self.fps
            if i and sh.into in WHIPS and self.whoosh:
                ev.append({"t": round(max(0.0, t0 - self.whip / self.fps), 3), "name": "whoosh", "shot": sh.name})
            for t, name in sh.sfx:
                ev.append({"t": round(t0 + t, 3), "name": name, "shot": sh.name})
        return sorted(ev, key=lambda e: e["t"])

    # ------------------------------------------------------------ frames
    def frame(self, i, f, scale=1.0, finish=True, captions=True):
        """Render frame f of shot i -> (final image, Frame, image before finish, caption rect or None)."""
        W, H = self.size
        w, h = int(round(W * scale)), int(round(H * scale))
        sh, n = self.shots[i], self.nframes(i)
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        c.clear(skia.ColorBLACK)
        c.scale(scale, scale)
        fr = Frame(c, f / self.fps, n / self.fps, (W, H), self.fps, seed=self.seed + "/" + sh.name)
        sh.draw(fr)
        raw = surf.makeImageSnapshot()
        img = raw
        if i and sh.into in WHIPS and f < self.whip:
            img = whip_fx(img, sh.into, 1 - (f + 0.5) / self.whip, -1)
        elif i + 1 < len(self.shots) and self.shots[i + 1].into in WHIPS and f >= n - self.whip:
            img = whip_fx(img, self.shots[i + 1].into, (f - (n - self.whip) + 0.5) / self.whip, +1)
        g = self.start(i) + f
        out = skia.Surface(w, h)
        oc = out.getCanvas()
        if finish and self.finish:
            self.finish.apply(oc, img, g, w, h)
        else:
            oc.drawImage(img, 0, 0)
        rect = None
        if captions and self.caps:
            if self.caption is None:
                self.caption = Caption()
            T = g / self.fps
            for t0, t1, text in self.caps:
                if t0 <= T < t1:
                    r = self.caption.draw(oc, text, T - t0, w, h, sh.cap_y)
                    rect = tuple(v / scale for v in r)
                    break
        return out.makeImageSnapshot(), fr, raw, rect

    def at(self, T):
        """Global time -> (shot index, frame in shot)."""
        g = int(round(T * self.fps))
        for i in range(len(self.shots)):
            n = self.nframes(i)
            if g < n:
                return i, g
            g -= n
        return len(self.shots) - 1, self.nframes(len(self.shots) - 1) - 1

    # ------------------------------------------------------------ outputs
    def _shot_path(self, i):
        return os.path.join(self.out, "shots", "%02d_%s.mp4" % (i + 1, self.shots[i].name))

    def render_shot(self, i, scale=1.0):
        W, H = self.size
        w, h = int(round(W * scale)), int(round(H * scale))
        w, h = w - w % 2, h - h % 2
        os.makedirs(os.path.join(self.out, "shots"), exist_ok=True)
        path = self._shot_path(i)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", raw_pixel_format(), "-s", "%dx%d" % (w, h),
                               "-r", str(self.fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-maxrate", "18M", "-bufsize", "36M", "-g", str(self.fps * 2),
                               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                               "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                               "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
        n, moving, prev, sh = self.nframes(i), 0, None, self.shots[i]
        gaps, over = {}, {}
        phone_zones = _phone_overlay_rects(W, H) if W * 16 == H * 9 else ()
        phone_hits = 0
        for f in range(n):
            img, fr, raw, rect = self.frame(i, f, w / W)
            ff.stdin.write(img.tobytes())
            a = raw.toarray()[::8, ::8, :3].astype(np.int16)
            if prev is not None and float(np.abs(a - prev).mean()) > 0.12:
                moving += 1
            prev = a
            for msg, gap in fr.warnings:
                gaps[msg] = max(gaps.get(msg, 0.0), gap)
            if rect:
                phone_hits += _hits_phone_overlay(rect, phone_zones)
                for name in _covered(rect, fr.boxes):
                    over[name] = over.get(name, 0) + 1
        ff.stdin.close()
        if ff.wait() != 0:
            raise SystemExit("ffmpeg failed on shot " + sh.name)
        warns = ["%s (up to %.0f px)" % (m, g) for m, g in gaps.items()]
        warns += ["caption sits on %s for %d frames: move cap_y for this shot or reframe" % (k, v) for k, v in over.items() if v >= 5]
        if phone_hits:
            warns.append(f"caption enters the phone UI guide for {phone_hits} frames: review with contact --phone")
        info = {"shot": sh.name, "frames": n, "moving": moving, "warnings": warns}
        with open(path.replace(".mp4", ".json"), "w") as fh:
            json.dump(info, fh)
        return info

    def render(self, only=None, scale=1.0, workers=None):
        """Encode one mp4 per shot (in parallel, whips inside the shot files), then join them with the concat demuxer."""
        t0 = time.time()
        os.makedirs(os.path.join(self.out, "shots"), exist_ok=True)
        jobs = [i for i, sh in enumerate(self.shots) if not only or sh.name in only]
        workers = workers or max(1, min(6, (os.cpu_count() or 4) - 2, len(jobs)))
        running, failed = [], []
        todo = list(jobs)
        while todo or running:
            while todo and len(running) < workers:
                i = todo.pop(0)
                cmd = [sys.executable, os.path.abspath(sys.argv[0]), "_shot", str(i), "--scale", str(scale)]
                running.append((i, subprocess.Popen(cmd)))
            time.sleep(0.2)
            for i, p in list(running):
                if p.poll() is not None:
                    running.remove((i, p))
                    if p.returncode:
                        failed.append(self.shots[i].name)
        if failed:
            raise SystemExit("render failed for: " + ", ".join(failed))
        lst = os.path.join(self.out, "shots", "list.txt")
        with open(lst, "w") as fh:
            for i in range(len(self.shots)):
                if not os.path.exists(self._shot_path(i)):
                    raise SystemExit("missing %s - render every shot once before using --only" % self._shot_path(i))
                fh.write("file '%s'\n" % os.path.abspath(self._shot_path(i)).replace("'", "'\\''"))
        video = os.path.join(self.out, "video.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                               "-movflags", "+faststart", video])
        self.write_meta()
        self.qa()
        print("rendered %s  (%.1f s of film in %.0f s)" % (video, self.duration, time.time() - t0))
        return video

    def write_meta(self):
        os.makedirs(self.out, exist_ok=True)
        with open(os.path.join(self.out, "events.json"), "w") as fh:
            json.dump({"fps": self.fps, "duration": self.duration, "events": self.events(),
                       "shots": [{"name": s.name, "t": self.start(i) / self.fps, "dur": self.nframes(i) / self.fps, "into": s.into}
                                 for i, s in enumerate(self.shots)]}, fh, indent=1)
        with open(os.path.join(self.out, "captions.srt"), "w") as fh:
            for k, (a, b, text) in enumerate(self.caps):
                fh.write("%d\n%s --> %s\n%s\n\n" % (k + 1, _srt(a), _srt(b), text))

    def pace(self):
        """Review the edit from the shot and caption timings, before drawing any frames."""
        durations = [self.nframes(i) / self.fps for i in range(len(self.shots))]
        if not durations:
            print("Pace: no shots registered")
            return

        total = sum(durations)
        short = sum(d < 1 for d in durations)
        long = sum(d > 3 for d in durations)
        print(f"Pace: {len(durations)} shots in {total:.2f} s, "
              f"mean {total / len(durations):.2f} s, median {median(durations):.2f} s")
        print(f"Shot lengths: {short} under 1 s, {len(durations) - short - long} from 1 to 3 s, "
              f"{long} over 3 s")
        print(f"Opening hold: {self.shots[0].name} ({durations[0]:.2f} s)")

        start = 0.0
        for i, (shot, duration) in enumerate(zip(self.shots, durations)):
            end = start + duration
            # The opening can use a detail sooner. Leave room to read both sides of any cut.
            if duration > 3 or (i == 0 and duration > 1.5):
                pivot = start + (min(1.0, duration / 2) if i == 0 else duration / 2)
                # Compare and report on the same frame grid the renderer uses.
                beats = [(np.ceil(t * self.fps) / self.fps, text) for t, _, text in self.caps
                         if start + 0.6 <= t <= end - 0.6]
                if beats:
                    moment, text = min(beats, key=lambda beat: abs(beat[0] - pivot))
                    cue = f'on "{text}"'
                else:
                    moment = round(pivot * self.fps) / self.fps
                    cue = "on a change of action"
                print(f"Review {start:.2f}–{end:.2f} s ({shot.name}): try a detail or reaction "
                      f"at {moment:.2f} s {cue}, or hold for the action.")
            start = end

    def qa(self):
        """Print the numbers the format lives on: picture change rate, motion, sounds, warnings."""
        infos = []
        for i in range(len(self.shots)):
            p = self._shot_path(i).replace(".mp4", ".json")
            if os.path.exists(p):
                infos.append(json.load(open(p)))
        frames = sum(x["frames"] for x in infos) or 1
        moving = sum(x["moving"] for x in infos) + len(infos)
        n_ev = len(self.events())
        self.pace()
        print("QA: movement in %.0f%% of frames (target 95%%+)" % (100.0 * min(frames, moving) / frames))
        print("QA: %d sound events = %.1f per 10 s (target about 8)" % (n_ev, n_ev / max(0.1, self.duration) * 10))
        bad = 0
        for x in infos:
            if x["frames"] > 12 and x["moving"] < 0.9 * (x["frames"] - 1):
                print("QA: shot '%s' sits still for %d of %d frames: add a drift, a blink, something in the background" % (
                    x["shot"], x["frames"] - 1 - x["moving"], x["frames"]))
                bad += 1
            for wmsg in x["warnings"]:
                print("QA: shot '%s': %s" % (x["shot"], wmsg))
                bad += 1
        print("QA: clean" if not bad else "QA: %d thing(s) to fix" % bad)

    # ------------------------------------------------------------ cast and palette sheet
    def cast(self, rows, palette=None):
        """Declare the model sheet: rows = [(label, puppet, scale, focus, [(state name, pose_fn), ...], only), ...].
        focus = the point of the puppet (in its root coordinates) to centre in each cell, e.g. the middle of the head;
        only = part names to show (None = the whole figure). palette = {"name": "#hex", ...} - the locked colours."""
        self._cast = (rows, palette or {})

    def cast_sheet(self, cell=(330, 400)):
        """out/cast.jpg: every lead's head drawings side by side + the locked palette. Show it before any animation."""
        if not self._cast:
            raise SystemExit("no cast declared: call film.cast([...], palette={...}) in build.py")
        rows, palette = self._cast
        cw, ch = cell
        cols = max(len(r[4]) for r in rows)
        W, H = cols * cw, len(rows) * (ch + 46) + (120 if palette else 0)
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        c.clear(skia.Color(233, 226, 208))
        tf = skia.Typeface.MakeFromFile(FONT)
        big, small = skia.Font(tf, 24), skia.Font(tf, 17)
        ink = skia.Paint(AntiAlias=True, Color=skia.Color(23, 11, 8))
        for r, (label, puppet, scale, focus, states, only) in enumerate(rows):
            y0 = r * (ch + 46)
            c.drawString(label, 12, y0 + 30, big, ink)
            for k, (name, pose) in enumerate(states):
                pose()
                c.save()
                c.clipRect(skia.Rect.MakeXYWH(k * cw, y0 + 40, cw, ch))
                puppet.draw(c, k * cw + cw / 2 - focus[0] * scale, y0 + 40 + ch / 2 - focus[1] * scale, scale, only=only)
                c.restore()
                c.drawString(name, k * cw + 12, y0 + ch + 34, small, ink)
        x, y = 12, H - 104
        for name, col in palette.items():
            from .pen import rgba
            c.drawRect(skia.Rect.MakeXYWH(x, y, 118, 56), skia.Paint(Color=rgba(col)))
            c.drawString(name, x, y + 76, small, ink)
            c.drawString(col, x, y + 96, small, ink)
            x += 134
        os.makedirs(self.out, exist_ok=True)
        path = os.path.join(self.out, "cast.jpg")
        surf.makeImageSnapshot().save(path, skia.kJPEG, 90)
        print("cast sheet ->", path)

    # ------------------------------------------------------------ review sheets
    def _sheet(self, cells, path, cols=4, tw=360):
        """cells = [(image, label)] -> one tiled JPEG."""
        W, H = self.size
        th = int(tw * H / W)
        rows = (len(cells) + cols - 1) // cols
        surf = skia.Surface(cols * tw, rows * (th + 34))
        c = surf.getCanvas()
        c.clear(skia.Color(24, 22, 28))
        font = skia.Font(skia.Typeface.MakeFromFile(FONT), 19)
        white = skia.Paint(AntiAlias=True, Color=skia.Color(235, 230, 220))
        for k, (img, label) in enumerate(cells):
            x, y = (k % cols) * tw, (k // cols) * (th + 34)
            c.drawImageRect(img, skia.Rect.MakeXYWH(x + 2, y + 2, tw - 4, th - 4), SAMPLING)
            c.drawString(label, x + 8, y + th + 23, font, white)
        surf.makeImageSnapshot().save(path, skia.kJPEG, 88)
        return path

    def stills(self):
        """One still per shot (at its `still` time, default 60% through) + out/sheet.jpg. Show these before rendering."""
        os.makedirs(os.path.join(self.out, "stills"), exist_ok=True)
        cells = []
        for i, sh in enumerate(self.shots):
            t = sh.dur * 0.6 if sh.still is None else sh.still
            f = min(self.nframes(i) - 1, max(self.whip, int(t * self.fps)))
            img, fr, _, rect = self.frame(i, f)
            img.save(os.path.join(self.out, "stills", "%02d_%s.png" % (i + 1, sh.name)), skia.kPNG)
            cells.append((img, "%d %s  %.1fs  %s" % (i + 1, sh.name, sh.dur, sh.into)))
            for msg in sorted({m for m, _ in fr.warnings}):
                print("QA: shot '%s': %s" % (sh.name, msg))
            if rect:
                for name in _covered(rect, fr.boxes):
                    print("QA: shot '%s': caption sits on %s in the still" % (sh.name, name))
        print("stills ->", self._sheet(cells, os.path.join(self.out, "sheet.jpg")))

    def plate(self, name, t=None):
        """One clean frame of a shot, without captions and without the film finish -> out/plates/<shot>.png.
        This is the start frame (or the style and character reference) to hand to an image or video model."""
        i = [s.name for s in self.shots].index(name)
        sh = self.shots[i]
        tt = sh.dur * 0.6 if t is None else t
        f = min(self.nframes(i) - 1, max(0, int(tt * self.fps)))
        img = self.frame(i, f, finish=False, captions=False)[2]
        os.makedirs(os.path.join(self.out, "plates"), exist_ok=True)
        p = os.path.join(self.out, "plates", "%s.png" % name)
        img.save(p, skia.kPNG)
        print("plate ->", p)
        return p

    def contact(self, every=0.5, scale=0.5, first=None, phone=False):
        """Sample the whole film or just the opening on a contact sheet."""
        if not np.isfinite(every) or every <= 0 or not self.shots:
            raise SystemExit("contact needs a positive sampling interval and at least one shot")
        if first is not None and (not np.isfinite(first) or first <= 0):
            raise SystemExit("--first needs a positive duration in seconds")
        cells, T = [], 0.0
        zones = _phone_overlay_rects(*self.size)
        end = self.duration if first is None else min(self.duration, first)
        while T < end:
            i, f = self.at(T)
            img, _, _, rect = self.frame(i, f, scale)
            actual_time = (self.start(i) + f) / self.fps
            label = f"{actual_time:.2f}s {self.shots[i].name}"
            if phone:
                img = _phone_preview(img)
                if rect and _hits_phone_overlay(rect, zones):
                    print(f"Phone preview: caption overlaps UI guide at {actual_time:.2f}s ({self.shots[i].name})")
            cells.append((img, label))
            T += every
        name = "contact" if first is None else "contact-opening"
        name += "-phone.jpg" if phone else ".jpg"
        os.makedirs(self.out, exist_ok=True)
        print("contact sheet ->", self._sheet(cells, os.path.join(self.out, name), cols=6, tw=270))

    def strip(self, name, t0=None, t1=None, step=None, scale=0.5):
        """Frame-by-frame strip of one action (step defaults to 2 frames). The way to check a snap, a hand-over, a whip."""
        i = [s.name for s in self.shots].index(name)
        n = self.nframes(i)
        a = 0 if t0 is None else int(t0 * self.fps)
        b = n if t1 is None else min(n, int(t1 * self.fps) + 1)
        st = 2 if step is None else max(1, int(round(step * self.fps)))
        cells = [(self.frame(i, f, scale)[0], "%s %.2fs" % (name, f / self.fps)) for f in range(a, b, st)]
        print("strip ->", self._sheet(cells, os.path.join(self.out, "strip_%s.jpg" % name), cols=6, tw=270))

    # ------------------------------------------------------------ command line
    def run(self, argv=None):
        a = list(sys.argv[1:] if argv is None else argv)
        cmd = a.pop(0) if a else "stills"

        def opt(flag, default=None, cast=str):
            if flag in a:
                k = a.index(flag)
                v = cast(a[k + 1])
                del a[k:k + 2]
                return v
            return default

        if cmd == "_shot":
            self.render_shot(int(a[0]), opt("--scale", 1.0, float))
        elif cmd == "animatic":
            from .animatic import render_animatic
            render_animatic(self, first=opt("--first", None, float), voice=opt("--voice"))
        elif cmd == "cast":
            self.cast_sheet()
        elif cmd == "stills":
            self.stills()
        elif cmd == "contact":
            self.contact(opt("--every", 0.5, float), first=opt("--first", None, float), phone="--phone" in a)
        elif cmd == "strip":
            self.strip(a[0], opt("--from", None, float), opt("--to", None, float), opt("--step", None, float))
        elif cmd == "plate":
            self.plate(a[0], opt("--at", None, float))
        elif cmd == "frame":
            i, f = self.at(float(a[0]))
            p = os.path.join(self.out, "frame_%s.png" % a[0])
            os.makedirs(self.out, exist_ok=True)
            self.frame(i, f)[0].save(p, skia.kPNG)
            print("frame ->", p)
        elif cmd == "render":
            only = opt("--only")
            self.render(only.split(",") if only else None, 0.5 if "--half" in a else 1.0, opt("--workers", None, int))
        elif cmd == "pace":
            self.pace()
        elif cmd == "qa":
            self.qa()
        elif cmd == "meta":
            self.write_meta()
            print("wrote events.json and captions.srt in", self.out)
        else:
            raise SystemExit("usage: build.py cast | stills | contact [--every s] [--first s] [--phone] | strip <shot> [--from s --to s --step s] | frame <t> | "
                             "plate <shot> [--at s] | animatic [--first seconds] [--voice file] | "
                             "render [--half] [--only a,b] [--workers n] | pace | qa | meta")


def _covered(rect, boxes):
    """Names of faces and hands the caption rect really sits on (part boxes are roomy, so they are shrunk first)."""
    out = []
    area = (rect[2] - rect[0]) * (rect[3] - rect[1])
    for name, b in boxes:
        if "head" in name or "hand" in name:
            mx, my = (b[2] - b[0]) * 0.16, (b[3] - b[1]) * 0.16
            ix = min(rect[2], b[2] - mx) - max(rect[0], b[0] + mx)
            iy = min(rect[3], b[3] - my) - max(rect[1], b[1] + my)
            if ix > 0 and iy > 0 and ix * iy > 0.2 * area and name not in out:
                out.append(name)
    return out


def _srt(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
