"""Sets in layers and a multiplane camera.

World coordinates are the screen at rest: (0, 0) top-left, (1080, 1920) bottom-right. Layers are bigger than
the screen so the camera has room. Each layer has a depth: 1.0 is the plane the actors stand on, larger is
farther (moves less), smaller is foreground (moves more). Pans and dolly moves therefore give real parallax.
"""
import math
import os
from collections import OrderedDict
from contextlib import contextmanager

import skia

from .motion import twos
from .pen import Pen, rgba
from .rig import SAMPLING, res_for


class Layer:
    def __init__(self, name, draw, box, depth, seed, line, cover):
        self.name, self.draw, self.box, self.depth = name, draw, box, depth
        self.seed, self.line, self.cover = seed, line, cover
        self._cache = OrderedDict()

    def image(self, res, blur=0.0):
        key = (res, round(blur * 2) / 2)
        img = self._cache.get(key)
        if img is not None:
            self._cache.move_to_end(key)
            return img
        x0, y0, x1, y1 = self.box
        w, h = int(math.ceil((x1 - x0) * res)), int(math.ceil((y1 - y0) * res))
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        c.clear(0)
        if key[1] > 0:
            base = self.image(res, 0.0)
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(key[1] * res, key[1] * res, skia.TileMode.kClamp))
            c.drawImage(base, 0, 0, SAMPLING, p)
        else:
            c.scale(res, res)
            c.translate(-x0, -y0)
            pen = Pen(c, seed=self.seed, line=self.line)
            pen.reseed(self.name)
            self.draw(pen)
        img = surf.makeImageSnapshot().withDefaultMipmaps()
        self._cache[key] = img
        while len(self._cache) > 6:
            self._cache.popitem(last=False)
        return img


class Set:
    """A location, built in layers (sky, back, mid, foreground).

        office = Set("office", bg="#2f3f9e")

        @office.layer("wall", box=(-200, -100, 1280, 2020), depth=2.0)
        def wall(pen): ...
    """

    def __init__(self, name, bg="#101010", line=4.0):
        self.name, self.bg, self.line = name, bg, line
        self.layers = OrderedDict()

    def layer(self, name, box, depth=1.0, cover=None):
        def deco(fn):
            c = cover if cover is not None else (box[0] <= 0 and box[1] <= 0 and box[2] >= 1080 and box[3] >= 1920)
            self.layers[name] = Layer(name, fn, box, depth, self.name, self.line, c)
            return fn
        return deco


class Frame:
    """What a shot's draw function receives. fr.t = seconds into the shot, fr.t2 = the same on twos (use it for
    drawings), fr.u = 0..1 through the shot, fr.dur = shot length."""

    def __init__(self, canvas, t, dur, size, fps, seed="shot"):
        self.c, self.t, self.dur, self.fps = canvas, t, dur, fps
        self.t2 = twos(t)
        self.u = t / dur if dur else 0.0
        self.W, self.H = size
        self.seed = seed
        self.cam = dict(x=self.W / 2, y=self.H / 2, zoom=1.0, dolly=0.0, roll=0.0, sx=0.0, sy=0.0)
        self.cam3 = None          # set by camera3(): a real camera in a real room
        self.warnings = []
        self.boxes = []

    D = 1500.0                    # the distance from the resting camera to the actors' plane, in world px

    # ------------------------------------------------------------ the camera in space
    def camera3(self, x=None, y=None, z=0.0, pan=0.0, tilt=0.0, zoom=1.0, roll=0.0, shake=(0.0, 0.0)):
        """A real camera. The world is the screen at rest plus depth: x to the right, y down, z into the picture,
        the actors' plane at z = 0 and the resting camera D = 1500 px in front of it. (x, y) = where the camera is,
        z = how far it has travelled INTO the set, pan / tilt in degrees (right / down are positive).
        Every layer, puppet and drawing then goes through true perspective: flat layers keep their depths (a layer at
        depth d stands D * (d - 1) behind the actors), fr.plane() puts a layer on a floor, a side wall or a ceiling,
        and puppets stay flat cards that face the camera. With the default arguments the picture is the same as
        without a 3D camera; move it and the room moves like a room."""
        import numpy as np
        p, t = math.radians(pan), math.radians(tilt)
        r = np.array([math.cos(p), 0.0, -math.sin(p)])
        f = np.array([math.sin(p) * math.cos(t), math.sin(t), math.cos(p) * math.cos(t)])
        d = np.cross(f, r)
        self.cam3 = dict(R=np.stack([r, d, f]), C=np.array([self.W / 2 if x is None else x, self.H / 2 if y is None else y, -self.D + z]),
                         F=self.D * zoom, cx=self.W / 2 + shake[0], cy=self.H / 2 + shake[1], roll=roll)
        self.cam.update(x=self.cam3["C"][0], y=self.cam3["C"][1], zoom=zoom, dolly=0.0, roll=roll, sx=shake[0], sy=shake[1])

    def fronto(self, depth=1.0):
        """The plane a flat layer of that depth lies on: (origin, u axis, v axis) in world px."""
        import numpy as np
        return (np.array([self.W / 2 * (1 - depth), self.H / 2 * (1 - depth), self.D * (depth - 1)]), np.array([depth, 0.0, 0.0]),
                np.array([0.0, depth, 0.0]))

    def project(self, P):
        """World point -> (screen x, screen y, distance in front of the camera)."""
        import numpy as np
        c = self.cam3
        q = c["R"] @ (np.asarray(P, float) - c["C"])
        z = q[2] if abs(q[2]) > 1e-6 else 1e-6
        x, y = c["F"] * q[0] / z, c["F"] * q[1] / z
        if c["roll"]:
            a = math.radians(c["roll"])
            x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        return c["cx"] + x, c["cy"] + y, float(q[2])

    def _homography(self, O, U, V):
        """3 x 3 map from a plane's own (u, v) to the screen, and the same as a skia.Matrix normalised for drawing."""
        import numpy as np
        c = self.cam3
        A = np.stack([c["R"] @ np.asarray(U, float), c["R"] @ np.asarray(V, float), c["R"] @ (np.asarray(O, float) - c["C"])], 1)
        K = np.array([[c["F"], 0.0, 0.0], [0.0, c["F"], 0.0], [0.0, 0.0, 1.0]])
        M = K @ A
        if c["roll"]:
            a = math.radians(c["roll"])
            M = np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]]) @ M
        M = np.array([[1.0, 0.0, c["cx"]], [0.0, 1.0, c["cy"]], [0.0, 0.0, 1.0]]) @ M
        return M

    @staticmethod
    def _skia(M):
        k = M[2, 2] if abs(M[2, 2]) > 1e-9 else 1e-9
        return skia.Matrix.MakeAll(*[float(v) for v in (M / k).reshape(9)])

    @staticmethod
    def _in_front(M, box, near=60.0):
        """The part of a rectangle in plane coordinates that is in front of the camera, as a polygon (or None)."""
        x0, y0, x1, y1 = box
        poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        w = lambda p: M[2, 0] * p[0] + M[2, 1] * p[1] + M[2, 2] - near
        out = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % 4]
            wa, wb = w(a), w(b)
            if wa >= 0:
                out.append(a)
            if (wa >= 0) != (wb >= 0):
                k = wa / (wa - wb)
                out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
        return out if len(out) >= 3 else None

    def plane(self, layer, O, U, V, blur=0.0, alpha=1.0, grade=None, max_res=2.0):
        """Draw a set layer on any plane of the room: a floor, a side wall, a ceiling, a table top.
        O = the world point of the layer's (0, 0), U and V = the world vectors of one layer px to the right and down.
        A floor 2 world px per layer px that runs from the back wall towards the camera:
            fr.plane(ROOM.layers["floor"], O=(x_left, y_floor, z_wall), U=(2, 0, 0), V=(0, 0, -2))"""
        import numpy as np
        M = self._homography(O, U, V)
        poly = self._in_front(M, layer.box)
        if poly is None:
            return
        zs = [M[2, 0] * a + M[2, 1] * b + M[2, 2] for a, b in poly]
        unit = max(float(np.linalg.norm(U)), float(np.linalg.norm(V)))
        res = min(max_res, res_for(self.cam3["F"] * unit / max(60.0, min(zs)) * self._device_scale()))
        img = layer.image(res, blur)
        self.c.save()
        self.c.concat(self._skia(M))
        path = skia.Path()
        path.addPoly([skia.Point(float(a), float(b)) for a, b in poly], True)
        self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        p = None
        if alpha < 1.0 or grade is not None:
            p = skia.Paint()
            p.setAlphaf(alpha)
            if grade is not None:
                p.setColorFilter(grade)
        self.c.translate(layer.box[0], layer.box[1])
        self.c.scale(1.0 / res, 1.0 / res)
        self.c.drawImage(img, 0, 0, SAMPLING, p)
        self.c.restore()

    # ------------------------------------------------------------ camera
    def camera(self, x=None, y=None, zoom=1.0, dolly=0.0, roll=0.0, shake=(0.0, 0.0)):
        """Aim the camera. (x, y) = the world point at the centre of the screen on the actors' plane.
        zoom scales everything together; dolly (0..0.6) moves the camera INTO the set, so near layers grow
        faster than far ones. Keep it moving in every shot: a drift, a push-in, a punch-in on a reveal."""
        self.cam.update(x=self.W / 2 if x is None else x, y=self.H / 2 if y is None else y, zoom=zoom, dolly=dolly, roll=roll,
                        sx=shake[0], sy=shake[1])

    def scale_at(self, depth):
        if self.cam3 is not None:
            O, U, V = self.fronto(depth)
            mid = O + U * (self.W / 2) + V * (self.H / 2)
            return self.cam3["F"] * depth / max(60.0, self.project(mid)[2])
        return self.cam["zoom"] * depth / max(0.05, depth - self.cam["dolly"])

    def matrix(self, depth=1.0):
        if self.cam3 is not None:
            return self._skia(self._homography(*self.fronto(depth)))
        c = self.cam
        m = skia.Matrix()
        m.preTranslate(self.W / 2 + c["sx"], self.H / 2 + c["sy"])
        if c["roll"]:
            m.preRotate(c["roll"])
        k = self.scale_at(depth)
        m.preScale(k, k)
        m.preTranslate(-self.W / 2 - (c["x"] - self.W / 2) / depth, -self.H / 2 - (c["y"] - self.H / 2) / depth)
        return m

    # ------------------------------------------------------------ drawing
    def clear(self, color):
        self.c.drawColor(rgba(color))

    def layer(self, layer, blur=0.0, alpha=1.0, grade=None, dx=0.0, dy=0.0, depth=None):
        """Draw one set layer through the camera. blur softens it (backgrounds behind close-ups)."""
        d = layer.depth if depth is None else depth
        if self.cam3 is not None:                                    # a flat layer is a plane that faces the resting camera
            O, U, V = self.fronto(d)
            self.plane(layer, O + U * dx + V * dy, U, V, blur, alpha, grade, max_res=4.0)
            return
        m = self.matrix(d)
        res = res_for(self.scale_at(d) * self._device_scale())
        img = layer.image(res, blur)
        self.c.save()
        self.c.concat(m)
        if layer.cover and not self.cam["roll"]:
            inv = skia.Matrix()
            if m.invert(inv):
                r = inv.mapRect(skia.Rect.MakeWH(self.W, self.H))
                x0, y0, x1, y1 = layer.box
                gap = max(x0 + dx - r.left(), y0 + dy - r.top(), r.right() - x1 - dx, r.bottom() - y1 - dy)
                if gap > 1.0:
                    self.warnings.append(("layer '%s' does not cover the frame: clamp the camera or widen the layer" % layer.name, gap))
        p = None
        if alpha < 1.0 or grade is not None:
            p = skia.Paint()
            p.setAlphaf(alpha)
            if grade is not None:
                p.setColorFilter(grade)
        self.c.translate(layer.box[0] + dx, layer.box[1] + dy)
        self.c.scale(1.0 / res, 1.0 / res)
        self.c.drawImage(img, 0, 0, SAMPLING, p)
        self.c.restore()

    def layers(self, set_, *names, **kw):
        for n in names or list(set_.layers):
            self.layer(set_.layers[n], **kw)

    def puppet(self, p, x, y, depth=1.0, scale=1.0, flip=False, rot=0.0, grade=None, alpha=1.0, blur=0.0, only=None, skip=None,
               light="own"):
        """Draw a posed puppet (or prop) with its root pivot at world (x, y) on the plane `depth`.
        light=(dx, dy) lights it from another side for this shot, light=None draws it flat."""
        if self.cam3 is not None:                                    # a card that always faces the camera
            O, U, V = self.fronto(depth)
            X, Y, zc = self.project(O + U * x + V * y)
            if zc < 60.0:
                return
            k = self.cam3["F"] * depth / zc
            p.draw(self.c, X, Y, scale * k, flip, rot + self.cam3["roll"], grade, alpha, blur, track=self.boxes, only=only, skip=skip,
                   light=light)
            return
        self.c.save()
        self.c.concat(self.matrix(depth))
        p.draw(self.c, x, y, scale, flip, rot, grade, alpha, blur, track=self.boxes, only=only, skip=skip, light=light)
        self.c.restore()

    def at3(self, x, y, depth=1.0):
        """Where a point of the actors' space lands on screen under the 3D camera, and the scale there: (X, Y, k).
        Use it to pin a prop to a puppet: fr.puppet(PROP, ...) at the same depth already does this for you."""
        if self.cam3 is None:
            return x, y, 1.0
        O, U, V = self.fronto(depth)
        X, Y, zc = self.project(O + U * x + V * y)
        return X, Y, self.cam3["F"] * depth / max(60.0, zc)

    def floor_shadow(self, p, x, y, foot, floor, depth=1.0, scale=1.0, flip=False, sun=(0.9, -0.5), length=0.5, color="#1f3560",
                     alpha=0.45, only=None, skip=None):
        """A puppet's shadow lying on a floor plane, in true perspective. floor = (O, U, V) as given to fr.plane();
        (x, y) and scale as for fr.puppet(); foot = how far below the root pivot the feet are, in puppet units;
        sun = which way the shadow falls on the floor (world x, world z), length = shadow length per unit of height."""
        import numpy as np
        from .rig import grade
        if self.cam3 is None:
            return
        O, U, V = (np.asarray(v, float) for v in floor)
        fo, fu, fv = self.fronto(depth)
        S = scale * depth
        F = fo + fu * x + fv * (y + foot * scale)                    # where the feet are, in the world
        ux, vz = U[0], V[2]
        n = math.hypot(*sun) or 1.0
        lx, lz = sun[0] / n * length, sun[1] / n * length
        uF, vF = (F[0] - O[0]) / ux, (F[2] - O[2]) / vz
        m = skia.Matrix.MakeAll(S / ux * (-1 if flip else 1), -S * lx / ux, uF + foot * S * lx / ux,
                                0.0, -S * lz / vz, vF + foot * S * lz / vz, 0.0, 0.0, 1.0)
        self.c.save()
        self.c.concat(self._skia(self._homography(O, U, V)))
        self.c.concat(m)
        p.draw(self.c, 0.0, 0.0, 1.0, False, 0.0, grade(flat=color, k=1.0), alpha, 0.0, only=only, skip=skip, light=None)
        self.c.restore()

    def shadow(self, p, x, y, foot=0.0, depth=1.0, scale=1.0, flip=False, lean=1.1, squash=0.2, color="#1f3560", alpha=0.5,
               only=None, skip=None):
        """The puppet's shadow on the floor: its own silhouette laid flat from the point where it stands.
        foot = how far below the root pivot the feet are (in the puppet's units); lean > 0 throws the shadow to the
        right, squash is how long it is. Draw it before the puppet."""
        from .rig import grade
        gy = y + foot * scale
        self.c.save()
        self.c.concat(self.matrix(depth))
        m = skia.Matrix()
        m.setTranslate(x, gy)
        m.preSkew(-lean, 0.0)
        m.preScale(1.0, squash)
        m.preTranslate(-x, -gy)
        self.c.concat(m)
        p.draw(self.c, x, y, scale, flip, 0.0, grade(flat=color, k=1.0), alpha, 0.0, only=only, skip=skip, light=None)
        self.c.restore()

    def cast(self, p, x, y, dx=60.0, dy=30.0, depth=1.0, scale=1.0, flip=False, color="#1f3560", alpha=0.4, only=None, skip=None):
        """The puppet's shadow on a wall close behind it: the silhouette, moved over. Draw it before the puppet."""
        from .rig import grade
        self.c.save()
        self.c.concat(self.matrix(depth))
        p.draw(self.c, x + dx, y + dy, scale, flip, 0.0, grade(flat=color, k=1.0), alpha, 0.0, only=only, skip=skip, light=None)
        self.c.restore()

    def shafts(self, quads, color="#f6c58f", alpha=0.22, blur=22.0, depth=1.0):
        """Light you can see in the air: soft bars of colour on the plane `depth` (dusty rooms, doorways, water)."""
        from .pen import to_path
        self.c.save()
        self.c.concat(self.matrix(depth))
        p = skia.Paint(AntiAlias=True, Color=rgba(color, alpha), BlendMode=skia.BlendMode.kScreen)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        for q in quads:
            path = skia.Path()
            path.addPoly([skia.Point(float(a), float(b)) for a, b in q], True)
            self.c.drawPath(path, p)
        self.c.restore()

    def clip(self, path, start=0.0, speed=1.0, t=None, zoom=1.0, dx=0.0, dy=0.0, grade=None):
        """Play a video file as this shot's picture: a generated or filmed take inside a code-drawn film.
        Returns False (and draws nothing) when the file is not there, so a shot can keep its code-drawn version:

            if fr.clip("hybrid/sale.mp4", start=0.4, speed=1.5):
                return
            ...the drawn version...

        The clip is scaled to cover the frame. start = seconds into the clip where the shot begins, speed = clip
        seconds per film second (a 4-second take in a 2-second shot: speed=2, or pick the best 2 seconds with start).
        The film finish and the captions go over it like over any other shot."""
        import hashlib
        import subprocess
        import tempfile
        if not path or not os.path.exists(path):
            return False
        key = hashlib.md5(("%s|%s|%s|%sx%s" % (os.path.abspath(path), os.path.getmtime(path), self.fps, self.W, self.H)).encode()).hexdigest()[:16]
        cache = os.path.join(tempfile.gettempdir(), "cel_clips", key)
        if not os.path.isdir(cache):
            tmp = cache + ".%d" % os.getpid()
            os.makedirs(tmp, exist_ok=True)
            vf = "fps=%s,scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d" % (self.fps, self.W, self.H, self.W, self.H)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", vf, "-q:v", "2", os.path.join(tmp, "%05d.jpg")], check=True)
            try:
                os.replace(tmp, cache)
            except OSError:                                          # another shot's process got there first
                import shutil
                shutil.rmtree(tmp, ignore_errors=True)
        n = len([f for f in os.listdir(cache) if f.endswith(".jpg")])
        if n == 0:
            return False
        tt = (self.t if t is None else t) * speed + start
        k = max(1, min(n, int(round(tt * self.fps)) + 1))            # hold the last frame if the clip is short
        img = skia.Image.open(os.path.join(cache, "%05d.jpg" % k))
        self.c.save()
        self.c.translate(self.W / 2 + dx, self.H / 2 + dy)
        self.c.scale(zoom, zoom)
        p = skia.Paint(ColorFilter=grade) if grade is not None else None
        self.c.drawImageRect(img, skia.Rect.MakeXYWH(-self.W / 2, -self.H / 2, self.W, self.H), SAMPLING, p)
        self.c.restore()
        return True

    @contextmanager
    def on(self, depth=1.0, name="fx", line=4.0):
        """Draw straight onto a plane for things that change every drawing (smoke, falling paper, rain, sparks):
            with fr.on(1.0, "smoke") as pen: pen.fill(...)
        The pen is reseeded from `name`, so add the drawing index yourself if it should boil."""
        self.c.save()
        self.c.concat(self.matrix(depth))
        pen = Pen(self.c, seed=self.seed, line=line)
        pen.reseed(name)
        try:
            yield pen
        finally:
            self.c.restore()

    @contextmanager
    def screen(self, name="overlay", line=4.0):
        """Draw in screen space, ignoring the camera (light leaks, a colour wash over the whole frame)."""
        pen = Pen(self.c, seed=self.seed, line=line)
        pen.reseed(name)
        yield pen

    def _device_scale(self):
        m = self.c.getTotalMatrix()
        return math.sqrt(abs(m.getScaleX() * m.getScaleY() - m.getSkewX() * m.getSkewY()))
