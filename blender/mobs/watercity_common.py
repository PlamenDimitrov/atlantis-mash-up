"""Shared code of the Water City monsters: modelling, painting, export and the picture sheet.

A monster's build.py gives shape(m, far) and paint(part, q). Everything is modelled in its own centimetres, then scaled to its size.
The paint is made in 3D: every pixel of the texture knows its place on the model, so eyes, stripes and shadows fit across parts.
Mirrored halves and like parts share one place in the texture.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector as V

sys.dont_write_bytecode = True
import watercity_rigs as rigs

HERE = os.path.dirname(os.path.abspath(__file__))
TEX, PAD = 1024, 8


# ---------------------------------------------------------------- modelling
def blend(keys):
    """Weights along Y: keys are (position, bone); between two keys the weight goes over evenly."""
    def w(p, *_):
        c = p[1]
        if c <= keys[0][0]:
            return {keys[0][1]: 1.0}
        for (a, m), (b, n) in zip(keys, keys[1:]):
            if c <= b:
                t = (c - a) / (b - a)
                return {n: 1.0} if m == n else {m: 1 - t, n: t}
        return {keys[-1][1]: 1.0}
    return w


def on(bone):
    return lambda p, *_: {bone: 1.0}


def twin(bone):
    """The same bone on the other side: _l and _r, and the Kraken's arms 1 and 8, 2 and 7 ..."""
    if bone.startswith("arm_"):
        return f"arm_{9 - int(bone[4])}{bone[5:]}"
    return rigs.mirrored(bone) or bone


def rooted(base, bone, t, at=.35):
    """A fin: its root follows the body, the rest its own bone."""
    k = min(1, max(0, t / at))
    out = {b: w * (1 - k) for b, w in base.items()}
    out[bone] = out.get(bone, 0) + k
    return out


class Mesh:
    def __init__(m):
        m.v, m.w, m.f, m.st, m.part, m.first, m.a = [], [], [], [], [], [], []
        m.parts, m.key, m.n, m.seen = {}, {}, 0, set()

    def island(m, part, w, h):
        """Size of a part's place in the texture, relative to the other parts."""
        m.parts.setdefault(part, (w, h))

    def grid(m, part, P, ST, W, out, A=None, mirror=False, group=None, first=None):
        """P: rows of points; ST: rows of (s, t) in the part's island; W: point, s, t -> weights; out: face centre -> direction it looks to."""
        first = part not in m.seen if first is None else first
        m.seen.add(part)
        for side in ((1, -1) if mirror else (1,)):
            m.n += 1
            g = group or m.n
            ids, start = [], len(m.f)
            for r, row in enumerate(P):
                ids.append([])
                for c, p in enumerate(row):
                    q = (side * p[0], p[1], p[2])
                    k = (g, tuple(round(x, 2) + 0. for x in q))
                    if k not in m.key:
                        m.key[k] = len(m.v)
                        m.v.append(q)
                        w = {b: x for b, x in W(p, *ST[r][c]).items() if x > .004}
                        if side < 0:
                            w = {twin(b): x for b, x in w.items()}
                        m.w.append(w)
                    ids[-1].append(m.key[k])
            total = 0
            for r in range(len(P) - 1):
                for c in range(len(P[0]) - 1):
                    q = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
                    for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                        i = [ids[a][b] for a, b in t]
                        X, Y, Z = (np.array(m.v[k]) for k in i)
                        nn = np.cross(Y - X, Z - X)
                        if np.linalg.norm(nn) < 1e-2 or len(set(i)) < 3:
                            continue
                        c3 = (X + Y + Z) / 3
                        o = np.array(out((side * c3[0], c3[1], c3[2])), float)
                        o[0] *= side
                        total += nn.dot(o)
                        m.f.append(i)
                        m.st.append([ST[a][b] for a, b in t])
                        m.a.append([A[a][b] if A else 0 for a, b in t])
                        m.part.append(part)
                        m.first.append(first and side > 0)
            if total < 0:
                for i in range(start, len(m.f)):
                    for L in (m.f, m.st, m.a):
                        L[i] = L[i][::-1]

    def loft(m, part, rows, angles, W, size=None, group="skin", s_range=None, **kw):
        """A body along Y. Row: (y, top, bottom, half width, height of the widest place, half width of the bottom edge = 0, roundness = 1)."""
        lo, hi = s_range or (rows[0][0], rows[-1][0])
        P, ST, A = [], [], []
        for row in rows:
            fine = [section(row, t) for t in np.linspace(0, 1, 41)]
            arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(fine), axis=0), axis=1))])
            P.append([section(row, t) for t in angles])
            ST.append([((row[0] - lo) / (hi - lo), t) for t in angles])
            A.append([float(np.interp(t, np.linspace(0, 1, 41), arc)) for t in angles])
        m.island(part, *(size or (hi - lo, max(max(a) for a in A))))

        def out(c):
            r = min(rows, key=lambda r: abs(r[0] - c[1]))
            return (c[0], 0, c[2] - (r[1] + r[2]) / 2)
        m.grid(part, P, ST, lambda p, s, t: W(p), out, A, mirror=True, group=group, **kw)

    def fin(m, part, root, tip, W, thick=1.6, rows=(0, .5, 1), mirror=False, size=None, pick=None):
        """A solid thin fin between two edges, both sides modelled, closed round its rim."""
        root, tip = np.array(root, float), np.array(tip, float)
        k = np.linspace(0, 1, len(root))
        if pick:
            root, tip, k = root[pick], tip[pick], k[pick]
        span, up = root[-1] - root[0], tip.mean(0) - root.mean(0)
        nn = np.cross(span, up)
        nn = nn / np.linalg.norm(nn)
        m.island(part, *(size or (max(np.linalg.norm(span), np.linalg.norm(tip[-1] - tip[0])) * .8, np.linalg.norm(tip - root, axis=1).max())))
        m.n += 1
        g = f"fin{m.n}"
        for side in (1, -1):
            P, ST = [], []
            for t in rows:
                half = thick / 2 * (1 - .75 * t) if 0 < t < 1 else (thick / 2 if t == 0 else 0)
                P.append([tuple(r + (q - r) * t + nn * side * (half if 0 < i < len(k) - 1 else 0)) for i, (r, q) in enumerate(zip(root, tip))])
                ST.append([(float(x), t) for x in k])

            def out(c, side=side):
                return nn * side
            m.grid(part, P, ST, W, out, mirror=mirror, group=g, first=None if side > 0 else False)

    def tube(m, part, path, n, W, up=(0, 0, 1), flat=1., mirror=False, size=None, s_range=(0, 1), group=None, close=False):
        """A limb, horn or bolt. Path: (x, y, z, radius) or (x, y, z, radius, flat). It ends in a point where the radius is 0."""
        c = np.array([p[:3] for p in path], float)
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        P, ST = [], []
        u = np.array(up, float)
        for i, p in enumerate(path):
            d = c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]
            d = d / np.linalg.norm(d)
            u = u - d * u.dot(d)
            u = u / np.linalg.norm(u)
            side = np.cross(d, u)
            f = p[4] if len(p) > 4 else flat
            t = s_range[0] + (s_range[1] - s_range[0]) * length[i] / length[-1]
            P.append([tuple(c[i] + p[3] * (u * math.cos(a) * f + side * math.sin(a))) for a in np.linspace(-math.pi, math.pi, n + 1)])
            ST.append([(j / n, t) for j in range(n + 1)])
        if close:
            P.append([tuple(c[-1])] * (n + 1))
            ST.append([(j / n, ST[-1][0][1]) for j in range(n + 1)])
        m.island(part, *(size or (2 * math.pi * max(p[3] for p in path), length[-1])))

        def out(q):
            q = np.array(q)
            return q - min((a + (b - a) * min(1, max(0, (q - a).dot(b - a) / max(1e-6, (b - a).dot(b - a)))) for a, b in zip(c, c[1:])),
                           key=lambda x: np.linalg.norm(x - q))
        m.grid(part, P, ST, W, out, mirror=mirror, group=group)

    def dome(m, part, centre, normal, r, high, W, n=10, rings=(0, .6, 1), mirror=True, up=(0, 0, 1), size=None, stretch=1., rows=None):
        """An eye: a low dome. In its island s, t run from 0 to 1 across the disc, t = 0 is up. rows: the body it lies on, so its rim never sticks out."""
        c, d, u = (np.array(x, float) for x in (centre, normal, up))
        d = d / np.linalg.norm(d)
        u = u - d * u.dot(d)
        u = u / np.linalg.norm(u)
        x = np.cross(u, d)
        if rows:
            c[0] = surface(rows, c[1], c[2])
        P, ST = [], []
        for k in rings:
            ang = np.linspace(0, 2 * math.pi, n + 1)
            P.append([tuple(c + r * k * (x * math.cos(a) * stretch + u * math.sin(a)) + d * high * math.sqrt(1 - k * k * .999)) for a in ang])
            if rows:
                P[-1] = [tuple(np.array((surface(rows, p[1], p[2]) - .4, p[1], p[2])) + d * high * math.sqrt(1 - k * k * .999))
                         for p in (c + r * k * (x * math.cos(a) * stretch + u * math.sin(a)) for a in ang)]
            ST.append([(.5 + .5 * k * math.cos(a), .5 - .5 * k * math.sin(a)) for a in ang])
        m.island(part, *(size or (2 * r, 2 * r)))
        m.grid(part, P, ST, W, lambda q: d, mirror=mirror)

    def cone(m, part, base, tip, r, W, n=4, mirror=True, size=None, up=(0, .3, 1)):
        m.tube(part, [(*base, r), (*tip, 0)], n, W, up=up, mirror=mirror, size=size)


def section(row, t):
    """Half a cross section: t = 0 top middle, .5 the widest place, 1 the bottom edge."""
    y, top, bottom, w, mid = row[:5]
    edge = row[5] if len(row) > 5 else 0
    e = row[6] if len(row) > 6 else 1
    a = t * math.pi
    if t <= .5:
        return (w * abs(math.sin(a)) ** e, y, mid + (top - mid) * abs(math.cos(a)) ** (e if e < 1 else 1))
    s, c = abs(math.sin(a)), abs(math.cos(a))
    return (edge + (w - edge) * s ** e, y, mid - (mid - bottom) * c ** (e if e < 1 else 1))


def surface(rows, y, z):
    """Half width of a lofted body at a place seen from the side."""
    i = min(len(rows) - 2, max(0, sum(r[0] <= y for r in rows) - 1))
    k = min(1, max(0, (y - rows[i][0]) / (rows[i + 1][0] - rows[i][0])))
    p = [(1 - k) * np.array(section(rows[i], t)) + k * np.array(section(rows[i + 1], t)) for t in np.linspace(0, 1, 60)]
    return float(np.interp(-z, [-q[2] for q in p], [q[0] for q in p]))


# ---------------------------------------------------------------- fish
class Px:
    """Reads places from a side picture: (x, y) in its pixels becomes (y, z) in centimetres."""
    def __init__(p, x0, z0, k):
        p.x0, p.z0, p.k = x0, z0, k

    def __call__(p, x, y):
        return (x - p.x0) * p.k, (p.z0 - y) * p.k

    def at(p, wide, x, y):
        return (wide * p.k, *p(x, y))

    def flat(p, *pts):
        return [(0, *p(*q)) for q in pts]

    def side(p, *pts):
        return [p.at(*q) for q in pts]

    def body(p, *rows):
        return [((x - p.x0) * p.k, (p.z0 - t) * p.k, (p.z0 - b) * p.k, w * p.k, (p.z0 - (t + b) / 2) * p.k) for x, t, b, w in rows]

    def head(p, *rows):
        """Upper head: x, top, lip, half width, half width at the lip."""
        return [((x - p.x0) * p.k, (p.z0 - t) * p.k, (p.z0 - b) * p.k, w * p.k, (p.z0 - b + .35 * (b - t)) * p.k, e * p.k) for x, t, b, w, e in rows]

    def jaw(p, *rows):
        """Lower jaw: x, lip, bottom, half width."""
        return [((x - p.x0) * p.k, (p.z0 - t) * p.k, (p.z0 - b) * p.k, w * p.k, (p.z0 - t) * p.k, 0, .85) for x, t, b, w in rows]


def few(rows, n):
    return [rows[int(round(i))] for i in np.linspace(0, len(rows) - 1, n)]


def fish(m, far, H, B, J, W, teeth=(), r=2., density=1., gum=.5, around=9, tooth_n=4):
    """Body, lower jaw, inside of the mouth and teeth. teeth: (number on each side, height in front, height at the back), upper then lower."""
    ang = np.linspace(0, 1, 5 if far else around + 1)
    s_range = (H[0][0], B[-1][0])
    long, high = s_range[1] - s_range[0], max(2.2 * (r[1] - r[2]) for r in B) * .62
    top, body, jaw = (few(H, 3), few(B, 4), few(J, 4)) if far else (H, B, J)
    m.loft("body", top + body, ang, W, s_range=s_range, size=(long * density, high * density))
    m.loft("jaw", jaw, np.linspace(.5, 1, 3 if far else 5), on("jaw"), group="jaw", s_range=(J[0][0], J[-1][0]),
           size=((J[-1][0] - J[0][0]) * density, 1.3 * max(r[3] for r in J) * density))
    y = B[0][0]
    lip, low = (float(np.interp(y, [r[0] for r in J], [r[i] for r in J])) for i in (1, 2))
    rows = [(r[0], r[5], r[2]) for r in top] + [(y - .1, H[-1][5] * .7, low + .35 * (lip - low))]
    deep = (H[-1][1] - H[-1][2]) * .12
    m.island("mouth", 22, 22)
    m.grid("mouth", [[(x * k, a, z + (1 - k) * deep) for k in (1, .5, 0)] for a, x, z in rows], [[(j / 2, i / (len(rows) - 1)) for j in range(3)] for i in range(len(rows))],
           on("head"), lambda c: (0, -1, -1), mirror=True, group="palate")
    m.grid("mouth", [[(q[3] * k, q[0], q[1] - (1 - k) * .35 * (q[1] - q[2])) for k in (1, .7, 0)] for q in jaw], [[(j / 2, i / (len(jaw) - 1)) for j in range(3)] for i in range(len(jaw))],
           on("jaw"), lambda c: (0, 0, 1), mirror=True, group="tongue")
    if far:
        return
    for (n, front, back), edge, bone, s in zip(teeth, ([(r[5], r[0], r[2]) for r in H], [(r[3], r[0], r[1]) for r in J if r[0] <= H[-1][0]]), ("head", "jaw"), (-1, 1)):
        edge = np.array(edge)
        for j, at in enumerate(np.linspace(.35, len(edge) - 1.25, n)):
            i = int(at)
            p = (edge[i] + (edge[i + 1] - edge[i]) * (at - i)) * (.94, 1, 1) + (0, .5, -s * gum)
            h = front + (back - front) * j / max(1, n - 1)
            m.cone("tooth", p, p + (-p[0] * .04, -h * .12, s * (h * (1 if j % 2 else .8) + gum)), r * (1 if j % 2 else .85), on(bone), n=tooth_n, size=(5, 10))


def spread(pts, n):
    """n points evenly along a line."""
    pts = np.array(pts, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, L[-1], n), L, pts[:, i]) for i in range(3)], 1)


def fins(m, far, part, root, tip, W, thick=2.5, mirror=False, pick=None, size=None):
    n = len(tip)
    m.fin(part, spread(root, n), tip, W, thick, (0, 1) if far else (0, .5, 1), mirror=mirror, pick=(pick or [0, n // 2, n - 1]) if far else None, size=size)


def fish_rig(nose, corner, neck, tails, mid, jaw, fin_l, fin_top, lure):
    """Weights along the body and the bones' places. tails: starts of the three tail bones, the tail fin and its end; mid: height of the spine there."""
    t = list(tails)
    keys = [(corner + .5, "head"), ((max(neck, corner + 1) + t[0]) / 2, "body")] + [((a + b) / 2, f"tail_0{i}") for i, (a, b) in enumerate(zip(t, t[1:4]), 1)] + [(t[3] + (t[3] - t[2]) * .4, "tail_fin")]
    z = [float(mid(y)) for y in t]
    j = dict(body=(0, (neck + t[0]) / 2, float(mid(neck)), (t[0] - neck) / 2), head=(0, neck, float(mid(neck)), neck - nose), jaw=(0, *jaw), fin_l=fin_l, fin_top=(0, *fin_top), lure=(0, *lure),
             tail_01=(0, t[0], z[0], t[1] - t[0]), tail_02=(0, t[1], z[1], t[2] - t[1]), tail_03=(0, t[2], z[2], t[3] - t[2]), tail_fin=(0, t[3], z[3], t[4] - t[3]))
    return blend(keys), j


SWIM = [("head", "X", -6), ("tail_01", "Z", 14), ("tail_02", "Z", 16), ("tail_03", "Z", 16), ("tail_fin", "Z", 16), ("fin_l", "Y", -25), ("fin_r", "Y", 25)]


# ---------------------------------------------------------------- painting helpers
def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(P, scale, seed=0):
    """Soft random spots, 0 to 1. P: (n, 2 or 3)."""
    lat = np.random.RandomState(seed).rand(64, 64, 64)
    q = np.asarray(P, float) / scale + 20.37 + seed
    if q.shape[1] == 2:
        q = np.c_[q, np.zeros(len(q))]
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + lat[(i[:, 0] + a) % 64, (i[:, 1] + b) % 64, (i[:, 2] + c) % 64] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return r


def cells(P, size, seed=0):
    """Random dots: distance to the nearest one, and that dot's random number."""
    rs = np.random.RandomState(seed)
    J, R = rs.rand(64, 64, 2), rs.rand(64, 64)
    q = np.asarray(P, float) / size + 30
    i = np.floor(q).astype(int)
    best, who = np.full(len(q), 9.), np.zeros(len(q))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            x, y = (i[:, 0] + a) % 64, (i[:, 1] + b) % 64
            d = np.hypot(i[:, 0] + a + .15 + .7 * J[x, y, 0] - q[:, 0], i[:, 1] + b + .15 + .7 * J[x, y, 1] - q[:, 1])
            k = d < best
            best, who = np.where(k, d, best), np.where(k, R[x, y], who)
    return best * size, who


def cracks(P, size, seed=0):
    """Broken plates: distance to the nearest crack, and that plate's random number."""
    rs = np.random.RandomState(seed)
    J, R = rs.rand(64, 64, 2), rs.rand(64, 64)
    q = np.asarray(P, float) / size + 30
    i = np.floor(q).astype(int)
    d1, d2, who = np.full(len(q), 9.), np.full(len(q), 9.), np.zeros(len(q))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            x, y = (i[:, 0] + a) % 64, (i[:, 1] + b) % 64
            d = np.hypot(i[:, 0] + a + .1 + .8 * J[x, y, 0] - q[:, 0], i[:, 1] + b + .1 + .8 * J[x, y, 1] - q[:, 1])
            k = d < d1
            d2 = np.where(k, d1, np.minimum(d2, d))
            d1, who = np.where(k, d, d1), np.where(k, R[x, y], who)
    return (d2 - d1) * size * .5, who


def line(P, pts):
    """Distance to a drawn line, and how far along it (0 to 1). P: (n, 2)."""
    pts = np.array(pts, float)
    best, at = np.full(len(P), 1e9), np.zeros(len(P))
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = b - a
        t = np.clip((P - a).dot(d) / max(1e-9, d.dot(d)), 0, 1)
        r = np.linalg.norm(P - a - t[:, None] * d, axis=1)
        k = r < best
        best, at = np.where(k, r, best), np.where(k, (L[i] + t * (L[i + 1] - L[i])) / L[-1], at)
    return best, at


def scales(u, v, size):
    """Fish scales: 1 on the dark edge of each scale, and 0 to 1 across it."""
    r = np.floor(v / (size * .5))
    best = np.zeros(len(u))
    for k in (0, 1):
        row = r + k
        cx = (np.floor(u / size - .5 * (row % 2)) + .5 + .5 * (row % 2)) * size
        d = np.hypot(u - cx, (v - row * size * .5) * 1.) / (size * .56)
        best = np.maximum(best, np.exp(-((d - 1) / .10) ** 2) * (v > row * size * .5 - size * .1))
    return best


class Paint:
    """The pixels of one part. q.C is the colour, q.G the glow, P place, N direction, S and T place in the island, A distance from the back's middle."""
    def __init__(q, P, N, S, T, A):
        q.P, q.N, q.S, q.T, q.A = P, N, S, T, A
        q.C, q.G = np.zeros((len(P), 3)), np.zeros(len(P))
        q.x, q.y, q.z = P.T

    def base(q, c):
        q.C[:] = rgb(c)

    def mix(q, c, k):
        c = rgb(c) if isinstance(c, str) else c
        k = np.broadcast_to(np.clip(k, 0, 1), len(q.C))[:, None]
        q.C[:] = q.C * (1 - k) + c * k

    def shade(q, k):
        q.C[:] = np.clip(q.C * k[:, None], 0, 1)

    def light(q, low=.74, high=1.1):
        q.shade(low + (high - low) * step(-1, .9, q.N[:, 2]))

    def rays(q, n, c, k=.6, wide=.12):
        """Fin rays: dark lines from the root to the rim."""
        d = np.abs((q.S * n) % 1 - .5) / n * n
        q.mix(c, k * step(.5 - wide, .5 - wide * .35, d) * step(0, .1, q.T))


def lips(q, part, H, B, J, light, dark, throat, wide=2.6, k=.7):
    """The rim of the mouth on the upper head and the lower jaw, and the dark back of the throat."""
    if part == "body":
        front = q.y < H[-1][0] + .1
        d = q.z - np.interp(q.y, [r[0] for r in H], [r[2] for r in H])
        q.mix(throat, (q.y > H[-1][0] + .1) * (q.y < B[0][0] - .1) * (q.z < H[-1][2] + 1))
    else:
        front = q.y < H[-1][0] + 2
        d = np.interp(q.y, [r[0] for r in J], [r[1] for r in J]) - q.z
    q.mix(light, k * step(wide, wide * .55, d) * front)
    q.mix(dark, step(wide * .4, wide * .15, d) * front)


def stroke(q, P, pts, wide, c, k=.9, soft=.4):
    """One brush line, thick in the middle and thin at both ends."""
    d, at = line(P, pts)
    w = wide * np.sin(np.pi * np.clip(at, .04, .96))
    q.mix(c, k * step(w + soft, w - soft * .5, d) * (d < w + soft))


def ivory(q, tip="#f1e8cf", root="#a5835c"):
    q.base(tip)
    q.mix(root, step(.4, 0, q.T))
    q.shade(.86 + .16 * np.cos(q.S * 2 * np.pi))


def web(q, n, base, tip, ray, edge, root, k=.7):
    """A painted fin: from the body's colour to the tip, with rays and a rim."""
    q.base(base)
    q.mix(tip, .75 * step(.3, .9, q.T))
    q.rays(n, ray, k, .16)
    q.mix(root, step(.3, .02, q.T))
    q.mix(edge, .9 * step(.90, .97, q.T))
    q.shade(.9 + .16 * q.T)


def round_eye(q, iris, light, pupil=.17, white=True, rim="#141018"):
    x, y = q.S - .5, q.T - .5
    r = np.hypot(x, y)
    q.base(rim)
    q.mix(iris, step(.42, .385, r))
    q.mix(light, step(.34, .14, np.hypot(x, y - .06)))
    q.mix(rim, step(pupil + .02, pupil - .01, r))
    if white:
        q.mix("#ffffff", step(.085, .06, np.hypot(x + .11, y + .11)))


def lid(q, c, slope=.35, down=.2):
    """An angry upper eyelid: skin over the top of the eye, lower towards the nose."""
    front = -(q.y - q.y.mean()) / max(1e-6, np.ptp(q.y))
    e = q.T - down - slope * front
    q.mix("#0c0a10", step(.055, .02, np.abs(e)))
    k = step(.01, -.02, e)
    q.mix(c, k)
    q.G *= 1 - k


# ---------------------------------------------------------------- texture
def pack(parts):
    """Shelves of islands, as large as fits."""
    order = sorted(parts, key=lambda p: -parts[p][1])

    def place(k):
        x, y, high, out = PAD, PAD, 0, {}
        for p in order:
            w, h = (max(12, int(v * k)) for v in parts[p])
            if w > TEX - 2 * PAD:
                return None
            if x + w + PAD > TEX:
                x, y, high = PAD, y + high + 2 * PAD, 0
            out[p] = (x, y, w, h)
            x += w + 2 * PAD
            high = max(high, h)
        return out if y + high + PAD <= TEX else None
    lo, hi = .1, 100
    for _ in range(40):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if place(k) else (lo, k)
    return place(lo)


def normals(m):
    N = np.zeros((len(m.v), 3))
    v = np.array(m.v)
    f = np.array(m.f)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(3):
        np.add.at(N, f[:, i], n)
    return N / np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]


def texture(m, places, paint, name, folder):
    buf = np.zeros((TEX, TEX, 9))
    who = np.full((TEX, TEX), -1)
    names = list(m.parts)
    N = normals(m)
    for i, f in enumerate(m.f):
        if not m.first[i]:
            continue
        X, Y, W, H = places[m.part[i]]
        p = np.array([(X + s * W, Y + t * H) for s, t in m.st[i]])
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        a, b, c = p
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        px, py = gx + .5 - a[0], gy + .5 - a[1]
        u = (px * (c[1] - a[1]) - (c[0] - a[0]) * py) / det
        v = ((b[0] - a[0]) * py - px * (b[1] - a[1])) / det
        e = 1e-4
        k = (u >= -e) & (v >= -e) & (u + v <= 1 + e)
        if not k.any():
            continue
        bc = np.stack([1 - u - v, u, v], -1)[k]
        att = np.c_[np.array([m.v[j] for j in f]), N[f], np.array(m.st[i]), np.array(m.a[i])]
        buf[gy[k], gx[k]] = bc.dot(att)
        who[gy[k], gx[k]] = names.index(m.part[i])
    img, glow = np.zeros((TEX, TEX, 3)), np.zeros((TEX, TEX))
    for i, part in enumerate(names):
        k = who == i
        if not k.any():
            raise ValueError("no pixels for " + part)
        d = buf[k]
        nn = d[:, 3:6] / np.maximum(1e-6, np.linalg.norm(d[:, 3:6], axis=1))[:, None]
        q = Paint(d[:, :3], nn, d[:, 6], d[:, 7], d[:, 8])
        paint(part, q)
        img[k], glow[k] = np.clip(q.C, 0, 1), np.clip(q.G, 0, 1)
    done = who >= 0
    fill = img[done].mean(0)
    for _ in range(PAD + 2):                      # carry the colours over the edges of the islands
        total, count, lit = np.zeros_like(img), np.zeros((TEX, TEX)), np.zeros((TEX, TEX))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            s = np.roll(done, (dy, dx), (0, 1))
            total += np.roll(img, (dy, dx), (0, 1)) * s[..., None]
            lit += np.roll(glow, (dy, dx), (0, 1)) * s
            count += s
        new = ~done & (count > 0)
        img[new], glow[new] = total[new] / count[new][:, None], lit[new] / count[new]
        done |= new
    img[~done] = fill
    out = []
    for file, a in ((name + ".png", img), (name + "_glow.png", np.repeat(glow[..., None], 3, 2))):
        im = bpy.data.images.new(file, TEX, TEX)
        im.pixels = np.concatenate([a, np.ones((TEX, TEX, 1))], 2)[::-1].astype(np.float32).ravel()
        im.filepath_raw = os.path.join(folder, file)
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
        out.append(bpy.data.images.load(os.path.join(folder, file)))
    return out


# ---------------------------------------------------------------- build
def make(m, name, places, arm, mat, put):
    me = bpy.data.meshes.new(name)
    me.from_pydata([put(p) for p in m.v], [], m.f)
    uv = me.uv_layers.new(name="UVMap").data
    for poly, st, part in zip(me.polygons, m.st, m.part):
        poly.use_smooth = True
        X, Y, W, H = places[part]
        for l, (s, t) in zip(poly.loop_indices, st):
            uv[l].uv = ((X + s * W) / TEX, 1 - (Y + t * H) / TEX)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for i, w in enumerate(m.w):
        w = dict(sorted(w.items(), key=lambda x: -x[1])[:4])
        for b, x in w.items():
            assert b in arm.data.bones, b
            (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], x / sum(w.values()), "REPLACE")
    ob.parent = arm
    ob.modifiers.new("Armature", "ARMATURE").object = arm
    return ob


def turn(arm, bone, axis, degrees):
    """Turns a bone round one of the monster's own axes, for the pose picture."""
    pb = arm.pose.bones[bone]
    r = pb.bone.matrix_local.to_3x3()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (r.inverted() @ Matrix.Rotation(math.radians(degrees), 3, axis) @ r).to_quaternion() @ pb.rotation_quaternion


def build(name, rig, shape, paint, joints, size, axis=1, floor=40, limits=(2500, 250), pose=(), high=None):
    """size: length in centimetres along the axis (1 = nose to tail, 0 = wide). floor: height of the lowest point."""
    folder = os.path.join(HERE, name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = .01
    near, far = Mesh(), Mesh()
    shape(near, False)
    shape(far, True)
    p = np.array(near.v)
    lo, hi = p.min(0), p.max(0)
    k = size / (hi[axis] - lo[axis])
    mid = (lo[1] + hi[1]) / 2

    def put(q):
        return (q[0] * k, (q[1] - mid) * k, (q[2] - lo[2]) * k + floor)
    arm = rigs.build(bpy, rig, {b: (*put(j), j[3] * k) for b, j in joints.items()})
    places = pack(near.parts)
    colour, glow = texture(near, places, paint, name, folder)
    glow.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new("M_" + name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = colour, glow
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6])
    nt.links.new(e.outputs[0], x.inputs[7])
    nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .8
    obs = []
    for mesh, tail, limit in ((near, "_hq", limits[0]), (far, "_hq_lod2", limits[1])):
        ob = make(mesh, name + tail, places, arm, mat, put)
        obs.append(ob)
        n = len(ob.data.polygons)
        W = [[g.weight for g in v.groups] for v in ob.data.vertices]
        z = np.array([put(v) for v in mesh.v])
        good = all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W)
        print("CHECK", ob.name, n, "/", limit, "| weights", "ok" if good else "BAD", "| size", np.round(np.ptp(z, axis=0), 1), "| z %.1f" % z[:, 2].min())
        if n > limit or not good:
            raise ValueError(name + ": too many triangles or bad weights")
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(folder, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                                 object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE",
                                 path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images:
        i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, name + ".blend"), compress=True)
    sheet(folder, arm, obs[0], pose)


def sheet(folder, arm, ob, pose):
    """Front, side, back, three quarters from above, and one pose, all at the same scale."""
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 8
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .86
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.collection.objects.link(cam)
    s.collection.objects.link(sun)
    s.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_end = 5000
    sun.data.energy = 1.1
    sun.data.angle = .3
    X, Y = 560, 560
    s.render.resolution_x, s.render.resolution_y = X, Y
    views = [(0, 0), (-90, 0), (180, 0), (-38, 30), (-38, 30)]
    shots = []
    for i, (az, el) in enumerate(views):
        if i == 4:
            for bone, axis, deg in pose:
                turn(arm, bone, axis, deg)
        bpy.context.view_layer.update()
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        q, e = math.radians(az), math.radians(el)
        d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)))
        rot = (-d).to_track_quat("-Z", "Y").to_euler()
        R = rot.to_matrix()
        p = np.array([tuple(R.transposed() @ v.co) for v in ev.data.vertices])
        shots.append((d, rot, R @ V((p.min(0) + p.max(0)) / 2) + d * 1000, max(np.ptp(p[:, 0]), np.ptp(p[:, 1])), az))
    scale = max(x[3] for x in shots) * 1.08
    out = []
    for i, (d, rot, at, _, az) in enumerate(shots):
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
        if i == 4:
            for bone, axis, deg in pose:
                turn(arm, bone, axis, deg)
        cam.location, cam.rotation_euler = at, rot
        cam.data.ortho_scale = scale
        k, f = math.radians(az - 30), math.radians(50)
        sun.rotation_euler = (-V((math.sin(k) * math.cos(f), -math.cos(k) * math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        file = os.path.join(folder, "sheet.png")
        s.render.filepath = file
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(file, check_existing=False)
        im.colorspace_settings.name = "Non-Color"
        a = np.array(im.pixels[:]).reshape(Y, X, 4)
        bpy.data.images.remove(im)
        al = a[..., 3:]
        out.append(np.concatenate([a[..., :3] * al + np.array([48, 63, 76]) / 255 * (1 - al), np.ones_like(al)], 2))
    a = np.concatenate(out, 1)
    im = bpy.data.images.new("sheet", a.shape[1], a.shape[0])
    im.pixels = a.astype(np.float32).ravel()
    im.filepath_raw = file
    im.file_format = "PNG"
    im.save()
    print("SHEET", file)
