# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["opencv-contrib-python-headless", "numpy"]
# ///
"""Turn a drawn sheet of hands into the engine's vector hands.

    uv run trace_hands.py sheet.png [--out cel/hands_data.py] [--poses open,spread,relaxed,cup,palm,fist,point,hold]

The sheet is the one `hand_sheet.py` renders (or the same sheet redrawn by hand, in an editor, by a model): a blue
panel, one hand per cell, each hand standing on a pale cuff, poses left to right and top to bottom. For every hand
this finds the skin shape, the nails and the dark lines inside it, and writes them as polygons and centre lines in
the engine's units (wrist at (0, 0), fingers towards -y, 80 units = the width of the cuff). The engine then inks
them with its own pen, so the line stays the same weight at every size.
"""
import sys

import cv2
import numpy as np


def graph_lines(skel):
    """A one-pixel skeleton -> polylines [(x, y), ...], split at ends and junctions."""
    pts = set(map(tuple, np.argwhere(skel > 0)))

    def nbrs(p):
        out = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = (p[0] + dy, p[1] + dx)
                if (dy or dx) and q in pts:
                    if dy and dx and ((p[0] + dy, p[1]) in pts or (p[0], p[1] + dx) in pts):
                        continue                                     # a diagonal that a straight step already covers
                    out.append(q)
        return out

    N = {p: nbrs(p) for p in pts}
    nodes = {p for p in pts if len(N[p]) != 2}
    seen, lines = set(), []

    def walk(a, b):
        path, prev, cur = [a, b], a, b
        seen.add((a, b))
        while cur not in nodes and cur != a:
            nx = [r for r in N[cur] if r != prev]
            if not nx:
                break
            prev, cur = cur, nx[0]
            path.append(cur)
        seen.add((cur, prev))
        return path

    for n in nodes:
        for q in N[n]:
            if (n, q) not in seen:
                lines.append(walk(n, q))
    used = {p for ln in lines for p in ln}
    for p in pts - used:                                             # closed rings
        if p in used:
            continue
        ring = walk(p, N[p][0]) if N[p] else [p]
        used.update(ring)
        lines.append(ring)
    return [[(x, y) for y, x in ln] for ln in lines]


def simplify(P, eps, closed):
    a = cv2.approxPolyDP(np.array(P, np.float32).reshape(-1, 1, 2), eps, closed).reshape(-1, 2)
    return a


def smooth_loop(P, k=5):
    P = np.asarray(P, float)
    w = np.hanning(2 * k + 1)
    w /= w.sum()
    E = np.vstack([P[-k:], P, P[:k]])
    return np.stack([np.convolve(E[:, 0], w, "valid"), np.convolve(E[:, 1], w, "valid")], 1)


def corners(P, closed, deg=118.0):
    """Flag the sharp vertices so the engine's spline keeps them sharp."""
    out, n = [], len(P)
    for i in range(n):
        if not closed and i in (0, n - 1):
            out.append((round(float(P[i][0]), 1), round(float(P[i][1]), 1)))
            continue
        a, b, c = P[(i - 1) % n], P[i], P[(i + 1) % n]
        u, v = a - b, c - b
        den = (np.hypot(*u) * np.hypot(*v)) or 1.0
        ang = np.degrees(np.arccos(np.clip(float(u @ v) / den, -1, 1)))
        p = (round(float(b[0]), 1), round(float(b[1]), 1))
        out.append(p + (1,) if ang < deg else p)
    return out


def trace(path, poses):
    im = cv2.imread(path)
    if im is None:
        raise SystemExit("cannot read " + path)
    rgb = im[:, :, ::-1].astype(int)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cuff = ((R > 212) & (G > 200) & (B > 222) & (B >= R - 4)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(cuff, 8)
    cuffs = [st[i] for i in range(1, n) if st[i, 4] > 0.5 * max(st[1:, 4])]
    rowh = np.median([c[3] for c in cuffs])
    cuffs.sort(key=lambda c: (round(c[1] / (rowh * 3)), c[0]))       # reading order
    if len(cuffs) < len(poses):
        raise SystemExit("found %d cuffs for %d poses" % (len(cuffs), len(poses)))
    skin = (R > 185) & (G < 178) & (B < 185) & (R - G > 45)
    nail = (R > 222) & (G > 160) & (B > 160) & (R - B > 18) & (G < 236)
    gold = (R > 175) & (G > 115) & (G < 205) & (B < 115)
    dark = (R < 178) & (B < 190)                                     # ink, down to the thinnest grey crease on pink skin
    data = {}
    for pose, (cx0, cy0, cw, chh, _) in zip(poses, cuffs):
        k = 80.0 / cw                                                # units per pixel
        x0, x1 = int(cx0 + cw / 2 - cw * 1.45), int(cx0 + cw / 2 + cw * 1.45)
        y0, y1 = int(cy0 - cw * 3.1), int(cy0 + 2)
        x0, y0 = max(0, x0), max(0, y0)
        sub = lambda m: m[y0:y1, x0:x1].astype(np.uint8)
        fill = cv2.morphologyEx(sub(skin | nail | gold), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        cs, _ = cv2.findContours(fill, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        S = np.zeros_like(fill)
        cv2.drawContours(S, [c], -1, 1, -1)
        ys, xs = np.nonzero(S)
        wy = ys.max()
        wx = xs[ys >= wy - 5].mean()
        half = (xs[ys >= wy - 5].max() - xs[ys >= wy - 5].min()) / 2.0

        def U(P):
            P = np.asarray(P, float)
            return np.stack([(P[:, 0] - wx) * k, (P[:, 1] - wy) * k], 1)

        loop = simplify(smooth_loop(c.reshape(-1, 2), 4), 0.55, True)
        Lu = U(loop)
        on_cuff = (Lu[:, 1] > -5.0) & (np.abs(Lu[:, 0]) < half * k + 4.0)    # the edge that sits on the cuff: never inked
        if on_cuff.any() and not on_cuff.all():
            j = next(i for i in range(len(Lu)) if on_cuff[i - 1] and not on_cuff[i])
            Lu = np.roll(Lu, -j, axis=0)
            on_cuff = np.roll(on_cuff, -j)
            edge = Lu[:int(np.argmax(on_cuff))]                      # from one side of the wrist round the hand to the other
        else:
            edge = Lu
        inner = cv2.erode(S, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        g = cv2.dilate(sub(gold), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        ink = (sub(dark) & inner & (1 - g)).astype(np.uint8)
        nn, lb, stt, _ = cv2.connectedComponentsWithStats(ink, 8)
        for i in range(1, nn):
            if stt[i, 4] < 10:
                ink[lb == i] = 0
        skel = cv2.ximgproc.thinning(ink * 255)
        dist = cv2.distanceTransform(S, cv2.DIST_L2, 3)
        lines = []
        for ln in graph_lines(skel):
            if len(ln) < 7:
                continue
            P = simplify(ln, 0.7, False).astype(float)
            for end in (0, -1):                                      # carry a line that stops short of the edge up to it
                a, b = P[end], P[1 if end == 0 else -2]
                d = float(dist[int(round(a[1])), int(round(a[0]))])
                v = a - b
                if d < 9.5 and np.hypot(*v) > 1e-6:
                    P[end] = a + v / np.hypot(*v) * max(0.0, d - 1.0)
            lines.append(corners(U(P), False, 100.0))
        nails = []
        nm = sub(nail) & S
        nm = cv2.morphologyEx(nm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        for q in cv2.findContours(nm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
            if cv2.contourArea(q) > 30:
                nails.append(corners(U(simplify(smooth_loop(q.reshape(-1, 2), 2), 0.5, True)), True, 100.0))
        ring = None
        gm = cv2.findContours(sub(gold), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
        gm = [q for q in gm if cv2.contourArea(q) > 60]
        if gm:
            ring = corners(U(simplify(max(gm, key=cv2.contourArea).reshape(-1, 2), 0.8, True)), True, 130.0)
        data[pose] = dict(edge=corners(edge, False), lines=lines, nails=nails, ring=ring)
        print("%-8s outline %3d pts, %2d lines, %d nails%s, wrist %.0f..%.0f" % (pose, len(edge), len(lines), len(nails), ", ring" if ring else "",
                                                                                 min(edge[0, 0], edge[-1, 0]), max(edge[0, 0], edge[-1, 0])))
    return data


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    out = a[a.index("--out") + 1] if "--out" in a else "cel/hands_data.py"
    poses = (a[a.index("--poses") + 1] if "--poses" in a else "open,spread,relaxed,cup,palm,fist,point,hold").split(",")
    data = trace(a[0], poses)
    with open(out, "w") as f:
        f.write('"""Hand drawings, traced from a drawn sheet by trace_hands.py. Do not edit by hand: redraw the sheet and trace it again.\n'
                'Units: the wrist is at (0, 0), fingers point to -y, the thumb is on the -x side, 80 units = the width of a cuff."""\n\nHANDS = {\n')
        for pose, d in data.items():
            f.write("    %r: {\n" % pose)
            for key in ("edge", "lines", "nails", "ring"):
                f.write("        %r: %r,\n" % (key, d[key]))
            f.write("    },\n")
        f.write("}\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
