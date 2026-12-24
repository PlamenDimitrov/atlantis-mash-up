r"""Port dressing of Port Mercy (map 4): broken piers, cargo, a warehouse ruin, mooring posts, a crane, wrecks and the captain's flagship, all in one painted picture.

1. blender -b --python game/unreal_export/build_props_port_mercy.py       picture, models (game/maps/watercity2/props), props.json, previews
2. import_props_port_mercy.py in the open editor
After "--": "place" only finds the places again, "look" only draws the previews.

Lengths are metres (1 tile). In this script x and y are those of the tiles; the FBX has y turned round, as the level pieces have.
Beside the land is nothing but dark water 1.9 m deeper, so everything that stands there has posts or a keel down to -2.1 m.
The camera looks to +x +y: what stands in front of a path is low, tall things stand where the ground behind them is blocked too.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAP = os.path.join(ROOT, "game", "maps", "watercity2")
OUT = os.path.join(MAP, "props")
TMP = os.path.join(ROOT, "tmp", "agents", "portmercy")
PNG = os.path.join(OUT, "port_mercy_props.png")
DEEP = -2.1
V = Vector
rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
PLANK, HULL, DECK, CRATE, STAVES, POST, ROPE, IRON, BRASS, STONE, ROOF, SAIL, WINDOW, DARK, WEED, GEAR = range(16)

# ---------------------------------------------------------------- the picture: 4 x 4 fields of 256
N = 256
v_, u_ = np.mgrid[0:N, 0:N] / N                     # u to the right, v down


def noise(sx, sy, seed):
    f = np.fft.fftfreq(N) * 2 * math.pi
    g = np.exp(-.5 * (f[None] * sx) ** 2) * np.exp(-.5 * (f[:, None] * sy) ** 2)
    n = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).random((N, N))) * g))
    return (n - n.mean()) / n.std()


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Field:
    def __init__(self, color):
        self.c, self.g = np.ones((N, N, 3)) * rgb(color), np.zeros((N, N))

    def mix(self, color, k):
        k = np.clip(k, 0, 1)[..., None] * np.ones((N, N, 1))
        self.c = self.c * (1 - k) + rgb(color) * k

    def boards(self, n, dark, light, seed, upright=False, grain=1.):
        """Planks with dark seams, a lit upper edge, grain, nails and butt joints."""
        a, b = (u_, v_) if upright else (v_, u_)
        r = np.random.default_rng(seed)
        i, f = np.floor(a * n).astype(int) % n, a * n % 1
        t, cut = r.random(n)[i], r.random(n)[i]
        g = noise(1.2, 22, seed) if upright else noise(22, 1.2, seed)
        self.mix(dark, .35 * step(.45, 1, t)), self.mix(light, .35 * step(.5, 0, t))
        self.mix(dark, .4 * grain * step(.4, 1.6, g)), self.mix(light, .35 * grain * step(.6, 1.8, -g))
        self.mix(light, .55 * step(.24, .12, f) * step(.05, .10, f))
        d = np.abs((b - cut + .5) % 1 - .5) * N
        self.mix("120e10", .9 * np.maximum(step(.09, .03, np.minimum(f, 1 - f)), step(2.6, 1.2, d)))
        self.mix("241a16", .9 * step(3.2, 2.2, np.hypot(d - 9, (f - .5) * N / n)))

    def shells(self, n, seed, where=1.):
        r = np.random.default_rng(seed)
        for x, y, s in zip(r.random(n), r.random(n), r.uniform(3.5, 8, n)):
            d = np.hypot((u_ - x + .5) % 1 - .5, (v_ - y + .5) % 1 - .5) * N / s
            k = where if np.isscalar(where) else where[int(y * N) % N, int(x * N) % N]
            if k > .4:
                self.mix("2a2622", step(1.25, 1.0, d)), self.mix("d9cfb8", step(1.02, .85, d)), self.mix("fff9ea", .7 * step(.3, .0, np.abs(d - .72))), self.mix("2c2624", step(.42, .3, d))

    def weed(self, seed, amount=.5, down=True):
        k = step(1.2 - amount, 1.7 - amount, noise(4, 15, seed) + (1.4 * (v_ - .5) if down else 0))
        self.mix("2b5140", .8 * k), self.mix("7fae58", .55 * k * step(.3, 1.4, noise(2, 9, seed + 1)))


def picture():
    F = [None] * 16
    f = F[PLANK] = Field("80664c"); f.boards(5, "41332a", "b99a72", 1); f.weed(2, .1); f.shells(5, 3)
    f = F[HULL] = Field("35506a"); f.boards(6, "16263a", "6f93ad", 4); f.mix("7a5a3c", .85 * step(.7, .85, noise(14, 5, 5))); f.weed(6, .2); f.shells(14, 7, step(.35, .6, v_))
    f = F[DECK] = Field("a3835c"); f.boards(6, "5a432f", "dcbd8c", 8); f.weed(9, .0, False)
    f = F[CRATE] = Field("9a7148"); f.boards(5, "55391f", "d0a06a", 10, True)
    e = np.minimum(np.minimum(u_, 1 - u_), np.minimum(v_, 1 - v_))
    d = np.abs(u_ - v_) * .7
    for k, edge in ((step(.10, .085, d), d - .092), (step(.15, .14, e), e - .145)):
        f.mix("7e5933", k), f.mix("d9ae74", .5 * k * step(.5, 1.6, noise(16, 2, 11))), f.mix("1c130d", .95 * step(.016, .006, np.abs(edge)))
    f.mix("d8c08a", .8 * step(.012, .004, np.abs(e - .02))); f.weed(12, -.1)
    for x in (.07, .93):
        for y in (.07, .93):
            f.mix("20201f", step(6.5, 5, np.hypot(u_ - x, v_ - y) * N)), f.mix("a9a49a", step(4, 2.5, np.hypot(u_ - x + .004, v_ - y + .004) * N))
    f = F[STAVES] = Field("8c5f3b"); f.boards(8, "4a2d1b", "c8935e", 13, True)
    for y in (.10, .33, .67, .90):
        d = np.abs(v_ - y)
        f.mix("14110f", step(.048, .042, d)), f.mix("73665c", step(.036, .032, d)), f.mix("c4b6a4", .8 * step(.010, .003, np.abs(v_ - y + .016))), f.mix("8d5436", .6 * step(.036, .032, d) * step(.4, .9, noise(8, 3, 14)))
    f = F[POST] = Field("6b533f"); f.boards(5, "33261d", "a1805d", 15, True); f.weed(16, .45); f.shells(12, 17, step(.45, .7, v_))
    f = F[ROPE] = Field("b0905f")
    s = (u_ * 6 + v_ * 6) % 1
    f.mix("5e4426", step(.32, .48, np.abs(s - .5))), f.mix("ecd3a0", .8 * step(.18, .04, np.abs(s - .45)))
    f = F[IRON] = Field("59626a"); n = noise(9, 9, 18); f.mix("8a4f30", .85 * step(.2, .7, n)), f.mix("c98554", .5 * step(1., 1.5, noise(4, 4, 19))), f.mix("2a3036", .6 * step(.4, 1.4, noise(12, 12, 20))), f.mix("aeb9bd", .5 * step(.05, .02, np.abs(u_ - .25)))
    f = F[BRASS] = Field("c18f3c"); f.mix("6e4517", .6 * step(.2, 1.5, noise(10, 10, 21))), f.mix("4fa08c", .7 * step(.7, 1.1, noise(8, 8, 22))), f.mix("fff0b0", .8 * step(.09, .03, np.abs(u_ - .3)))
    for y in (.06, .94):
        f.mix("3b2410", step(.022, .012, np.abs(v_ - y)))
    f = F[STONE] = Field("7d8c90")
    row = np.floor(v_ * 4).astype(int)
    x = (u_ * 2 + row * .5) % 2
    t = np.random.default_rng(23).random((4, 2))[row, np.floor(x).astype(int)]
    a, b = np.minimum(x % 1, 1 - x % 1) * N / 2, np.minimum(v_ * 4 % 1, 1 - v_ * 4 % 1) * N / 4
    f.mix("4b5b63", .6 * step(.4, 1, t)), f.mix("a9b6b2", .4 * step(.4, 0, t)), f.mix("3a474e", .5 * step(.5, 1.6, noise(5, 5, 24))), f.mix("d3dcd6", .5 * step(8, 5, np.minimum(a, b)) * (v_ * 4 % 1 < .5)), f.mix("172025", step(4, 2, np.minimum(a, b))), f.weed(25, .15), f.shells(5, 26)
    f = F[ROOF] = Field("4e6a78")
    row = np.floor(v_ * 6).astype(int)
    x = u_ * 6 + (row % 2) * .5
    t = np.random.default_rng(27).random((6, 8))[row, np.floor(x).astype(int) % 6]
    f.mix("26404e", .7 * step(.5, .9, t)), f.mix("8fb0b4", .5 * step(.35, .1, t)), f.mix("7a5a3c", .7 * step(.90, .92, t)), f.mix("b9d4d2", .5 * step(.62, .78, v_ * 6 % 1) * step(.88, .80, v_ * 6 % 1)), f.mix("0f1a20", np.maximum(step(.09, .04, np.minimum(x % 1, 1 - x % 1)), step(.86, .95, v_ * 6 % 1))), f.weed(28, .1, False)
    f = F[SAIL] = Field("cfc4a6"); f.mix("8a7f66", .6 * step(.1, 1.6, noise(30, 9, 29))), f.mix("f4ecd2", .6 * step(.3, 1.6, noise(24, 10, 30))), f.mix("5f8a7a", .5 * step(.8, 1.6, noise(16, 16, 31)) + .4 * step(.7, 1, v_))
    for x in (.25, .5, .75):
        f.mix("6d614a", .8 * step(.010, .004, np.abs(u_ - x)))
    f = F[WINDOW] = Field("1fcdbb"); f.mix("c9fff4", step(.55, .1, np.hypot(u_ - .45, v_ - .42)))
    bar = np.minimum(np.abs((u_ * 2) % 1 - .5) * -1 + .5, np.abs((v_ * 3) % 1 - .5) * -1 + .5)
    k = np.maximum(step(.10, .07, bar), step(.11, .10, np.minimum(np.minimum(u_, 1 - u_), np.minimum(v_, 1 - v_))))
    f.mix("5e3c18", k), f.mix("dba650", k * step(.4, .8, noise(3, 3, 32)) * .8); f.g = (1 - k) * .9
    f = F[DARK] = Field("16202a"); f.boards(5, "080c12", "2b3b48", 33); f.g = .0 * u_
    f = F[WEED] = Field("3f7a4e"); f.mix("1d4434", .8 * step(.1, 1.2, noise(3, 18, 34))), f.mix("a2cc6a", .8 * step(.6, 1.6, noise(2, 14, 35)))
    f = F[GEAR] = Field("d89a3a"); f.mix("fff2b4", .8 * step(.5, 1.6, noise(6, 6, 36))), f.mix("5fe6d2", .8 * step(.03, .012, np.abs(noise(14, 14, 37)) * .1)); f.g = .55 + 0 * u_
    for name, get in (("", lambda f: f.c), ("_glow", lambda f: np.repeat(f.g[..., None], 3, 2))):
        whole = np.concatenate([np.concatenate([get(f) for f in F[i:i + 4]], 1) for i in (0, 4, 8, 12)], 0)
        im = bpy.data.images.new("p" + name, 4 * N, 4 * N)
        im.pixels = np.concatenate([np.clip(whole, 0, 1), np.ones((4 * N, 4 * N, 1))], 2)[::-1].astype(np.float32).ravel()
        im.filepath_raw, im.file_format = PNG.replace(".png", name + ".png"), "PNG"
        im.save()


# ---------------------------------------------------------------- shapes
class Mesh:
    def __init__(self, seed=1):
        self.v, self.f, self.uv = [], [], []
        self.r = random.Random(seed)
        self.M = Matrix()

    def poly(self, pts, cell, uv=None, back=False):
        """A flat face, corners against the clock seen from outside. uv: places in the field (0..1, v down); None: by its size."""
        P = [V(p) for p in pts]
        if uv is None:
            a = (P[1] - P[0]).normalized()
            n = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
            b = n.cross(a)
            q = [((p - P[0]).dot(a), (p - P[0]).dot(b)) for p in P]
            lo, hi = [min(x[i] for x in q) for i in (0, 1)], [max(x[i] for x in q) for i in (0, 1)]
            k = [1 / max(hi[i] - lo[i], 2.) for i in (0, 1)]                 # a field is 2 m; bigger faces stretch it
            uv = [((x - lo[0]) * k[0], 1 - (y - lo[1]) * k[1]) for x, y in q]
        g = lambda t: .02 + .96 * min(max(t, 0), 1)
        uv = [((cell % 4 + g(u)) / 4, 1 - (cell // 4 + g(w)) / 4) for u, w in uv]
        for pp, qq in ((P, uv), (P[::-1], uv[::-1])) if back else ((P, uv),):
            i = len(self.v)
            self.v += [self.M @ p for p in pp]
            self.f.append(tuple(range(i, i + len(pp))))
            self.uv.append(qq)

    def box(self, c, s, cell, turn=(0, 0, 0), skip="", top=None):
        """c: middle, s: full sizes. skip: faces to leave out (d below, u above, e w n s)."""
        R = Matrix.Rotation(turn[2], 3, "Z") @ Matrix.Rotation(turn[1], 3, "Y") @ Matrix.Rotation(turn[0], 3, "X")
        p = lambda x, y, z: V(c) + R @ V((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2))
        F = dict(u=((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), d=((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)), s=((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
                 n=((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), e=((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), w=((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)))
        for k, q in F.items():
            if k not in skip:
                self.poly([p(*a) for a in q], top if top is not None and k == "u" else cell, [(0, 1), (1, 1), (1, 0), (0, 0)] if cell in (CRATE, WINDOW) else None)

    def tube(self, pts, cell, n=6, caps=(None, None), wraps=1.):
        """Rings (x, y, z, radius) joined to a tube; caps: field of the end faces."""
        P = [V(p[:3]) for p in pts]
        rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            a = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((0, 1, 0))).normalized()
            b = d.cross(a)
            rings.append([p + (a * math.cos(t) + b * math.sin(t)) * pts[i][3] for t in (2 * math.pi * (j + .5) / n for j in range(n))])
        for i in range(len(P) - 1):
            w0, w1 = 1 - i / (len(P) - 1), 1 - (i + 1) / (len(P) - 1)
            for j in range(n):
                k, u0, u1 = (j + 1) % n, j / n * wraps % 1, (j / n * wraps % 1) + wraps / n
                self.poly([rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], cell, [(u0, w0), (u1, w0), (u1, w1), (u0, w1)])
        for ring, c, turn in ((rings[0][::-1], caps[0], 1), (rings[-1], caps[1], 0)):
            if c is not None:
                self.poly(ring, c, [(.5 + .48 * math.cos(2 * math.pi * j / n), .5 + .48 * math.sin(2 * math.pi * j / n)) for j in range(n)])

    # ---- small things
    def post(self, x, y, top, r=.16, low=DEEP, lean=(0, 0), n=6):
        self.tube([(x, y, low, r * 1.1), (x + lean[0], y + lean[1], top, r)], POST, n, (None, DECK))

    def sag(self, a, b, drop=.4, r=.045, n=5):
        a, b = V(a), V(b)
        self.tube([(*(a.lerp(b, t) - V((0, 0, 4 * drop * t * (1 - t)))), r) for t in (i / n for i in range(n + 1))], ROPE, 3)

    def coil(self, x, y, z, r=.17):
        self.tube([(x, y, z - .11, r * 1.25), (x, y, z, r * 1.42), (x, y, z + .11, r * 1.25)], ROPE, 6)

    def barrel(self, c, r=.36, h=.95, turn=(0, 0, 0)):
        keep = self.M
        self.M = keep @ Matrix.Translation(V(c)) @ Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[0], 4, "X")
        self.tube([(0, 0, 0, r * .82), (0, 0, h * .3, r), (0, 0, h * .7, r), (0, 0, h, r * .82)], STAVES, 8, (DECK, DECK))
        self.M = keep

    def crate(self, c, s, turn=0., tip=0.):
        self.box((c[0], c[1], c[2] + s / 2), (s, s, s), CRATE, (tip, 0, turn), "d" if not tip else "")

    def deck(self, x0, x1, y0, y1, z=.12, broken=0., wide=.5, posts=True):
        """Planks across x with some short or gone, two beams and posts to the ground."""
        n = round((x1 - x0) / wide)
        for i in range(n):
            if self.r.random() < broken:
                continue
            a, b = (self.r.uniform(0, .35) if self.r.random() < .5 else 0 for _ in "ab")
            x = x0 + (i + .5) * wide
            self.box((x, (y0 + a + y1 - b) / 2, z - .05 + self.r.uniform(-.02, .02)), (wide * .92, y1 - y0 - a - b, .1), DECK if i % 3 else PLANK, (0, self.r.uniform(-.03, .03), self.r.uniform(-.03, .03)), "d")
        for y in (y0 + .35, y1 - .35):
            self.box(((x0 + x1) / 2, y, z - .2), (x1 - x0, .16, .2), PLANK, skip="u")
            if posts:
                for x in np.linspace(x0 + .25, x1 - .25, max(2, round((x1 - x0) / 2.6) + 1)):
                    self.post(x, y, z - .1, .13, n=5)

    def fronds(self, x, y, z, k=1., n=3):
        for i in range(n):
            a = self.r.uniform(0, 6.3)
            d, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)) * .13 * k
            o, h = V((x, y, z)) + d * .12 * k, self.r.uniform(.6, 1.1) * k
            self.poly([o - w, o + w, o + d * .22 * k + V((0, 0, h * .6)) + w * .8, o + d * .1 * k + V((0, 0, h))], WEED, back=True)


def pier():
    m = Mesh(2)
    m.deck(-2.5, 2.5, -1.3, 1.3, .14, .22)
    m.post(-2.3, -1.3, .95, .17), m.post(2.3, 1.3, .7, .17, lean=(.15, .1)), m.post(2.2, -1.3, .45, .17), m.coil(-2.3, -1.3, .6)
    m.sag((-2.3, -1.3, .75), (2.2, -1.3, .4), .35)
    return m


def pier_end():
    m = Mesh(5)
    m.deck(-2, .4, -1.2, 1.2, .14, .1)
    m.box((1.2, -.3, -.35), (2.2, .42, .1), DECK, (0, .5, .1)), m.box((1.3, .55, -.6), (2.1, .42, .1), PLANK, (0, .75, -.15))
    for x, y, h, l in ((1.1, -1.1, .5, (.25, .1)), (1.6, 1, .15, (.3, -.1)), (2.4, 0, -.4, (.1, .2)), (-1.9, -1.2, 1, (0, 0))):
        m.post(x, y, h, .17, lean=l)
    m.coil(-1.9, -1.2, .7), m.fronds(1.7, -.9, -1.6, 1.3)
    return m


def posts():
    m = Mesh(3)
    P = ((-1.8, 0, .95, (.08, 0)), (0, .15, 1.1, (-.05, .05)), (1.8, -.05, .8, (.15, 0)))
    for x, y, h, l in P:
        m.post(x, y, h, .2, lean=l, n=7), m.coil(x + l[0] * .9, y + l[1] * .9, h - .32, .2)
    m.sag((-1.72, 0, .65), (-.05, .2, .8), .4), m.sag((-.05, .2, .8), (1.95, -.05, .5), .45), m.fronds(-1.8, -.3, -1.9, 1.4)
    return m


def cargo():
    m = Mesh(4)
    m.deck(-1.5, 1.5, -1.2, 1.2, .1, 0)
    m.crate((-.75, .35, .1), 1.05, .15), m.crate((.45, .5, .1), .9, -.25), m.crate((-.45, .4, 1.15), .75, .5), m.crate((.95, -.65, .1), .62, .7)
    m.barrel((-.8, -.75, .1)), m.barrel((.05, -.55, .46), turn=(math.pi / 2, 0, .9))
    return m


def barrels():
    m = Mesh(6)
    m.deck(-1.25, 1.25, -1, 1, .1, .0)
    m.barrel((-.7, .4, .1)), m.barrel((.1, .5, .1)), m.barrel((-.3, .42, 1.05), .32, .8), m.barrel((.75, -.1, .1)), m.barrel((-.3, -.62, .46), turn=(math.pi / 2, 0, 1.75))
    m.tube([(.75, -.75, .1, .3), (.75, -.75, .22, .34), (.75, -.75, .34, .3)], ROPE, 8, (None, ROPE))
    return m


def boat():
    """A rowing boat that lies on its side on the edge."""
    m = Mesh(7)
    m.M = Matrix.Translation((0, 0, -.05)) @ Matrix.Rotation(-.42, 4, "X") @ Matrix.Rotation(.08, 4, "Y")
    S = [(-1.9, .55, .62), (-1.1, .82, .55), (0, .9, .52), (1.1, .7, .6), (2.0, .03, .85)]
    row = lambda x, w, h: [V((x, -w, h)), V((x, -w * .72, .12)), V((x, 0, 0)), V((x, w * .72, .12)), V((x, w, h))]
    R = [row(*s) for s in S]
    for i, (a, b) in enumerate(zip(R, R[1:])):
        for j in range(4):
            q = [a[j], a[j + 1], b[j + 1], b[j]]
            if (i, j) != (1, 1):
                m.poly(q, HULL if j in (0, 3) else PLANK)
            m.poly([p + V((0, 0, .05)) for p in q[::-1]], DECK)
    m.poly(R[0][::-1], PLANK, back=True)
    for x, w in ((-1, .78), (.35, .84)):
        m.box((x, 0, .42), (.3, w * 1.9, .06), DECK)
    m.box((.3, -.75, .62), (2.6, .07, .07), PLANK, (0, .1, .35)), m.box((1.5, -1.15, .5), (.5, .2, .04), PLANK, (0, .1, .35))
    m.M = Matrix()
    m.post(-1.3, .3, .1, .18), m.post(1.2, .4, 0, .18), m.post(.2, -.7, -.35, .18)
    return m


def stumps():
    """Broken posts for the small holes in the ground."""
    m = Mesh(14)
    for x, y, h, l in ((-.3, .15, 1.0, (.1, .05)), (.3, .25, .55, (.05, .1)), (.12, -.32, .3, (.06, -.08))):
        m.post(x, y, h, .17, lean=l)
    m.coil(-.24, .18, .7, .15), m.fronds(.3, -.1, -.3, .8)
    return m


def anchor():
    m = Mesh(8)
    m.tube([(0, 0, DEEP, 1.15), (0, 0, -.35, 1.0), (0, 0, .02, .8)], STONE, 7, (None, STONE), 2.)
    m.M = Matrix.Translation((0, 0, .1)) @ Matrix.Rotation(.32, 4, "X") @ Matrix.Rotation(-.25, 4, "Y")
    m.tube([(0, 0, .1, .15), (0, 0, 2.5, .11)], IRON, 6, (None, IRON))
    m.box((0, 0, 2.15), (.15, 1.5, .15), PLANK)
    A = [(-1.15, 0, .95, .03), (-.95, 0, .5, .13), (-.5, 0, .14, .16), (0, 0, .02, .18), (.5, 0, .14, .16), (.95, 0, .5, .13), (1.15, 0, .95, .03)]
    m.tube(A, IRON, 6)
    for s in (1, -1):
        m.poly([(s * .72, -.22, .55), (s * .72, .22, .55), (s * 1.2, 0, 1.05)], IRON, back=True)
    m.tube([(.24 * math.cos(t), 0, 2.72 + .24 * math.sin(t), .045) for t in np.linspace(0, 2 * math.pi, 8)], IRON, 4)
    m.M = Matrix()
    m.sag((.25, .8, 2.5), (1.0, -.7, -.2), .2, .06), m.fronds(-.6, -.6, 0, .8)
    return m


def lantern():
    m = Mesh(9)
    m.post(0, 0, 2.35, .13, n=6), m.box((.32, 0, 2.2), (.85, .1, .1), PLANK), m.box((.2, 0, 1.95), (.5, .07, .07), PLANK, (0, -.8, 0))
    m.tube([(.62, 0, 1.45, .17), (.62, 0, 1.9, .2)], WINDOW, 6), m.tube([(.62, 0, 1.9, .27), (.62, 0, 2.12, .04)], BRASS, 6, (BRASS, None)), m.tube([(.62, 0, 1.34, .1), (.62, 0, 1.45, .22)], BRASS, 6, (BRASS, BRASS))
    m.coil(0, 0, .5, .13)
    return m


def mast():
    """A mast that stands crooked in the deep, with a yard and a torn sail."""
    m = Mesh(10)
    m.M = Matrix.Rotation(.16, 4, "Y") @ Matrix.Rotation(-.1, 4, "X")
    m.tube([(0, 0, DEEP - .3, .3), (0, 0, 3, .24), (0, 0, 6.2, .17)], POST, 7, (None, DECK))
    m.tube([(-2.3, -.22, 4.75, .07), (0, -.25, 4.95, .12), (2.3, -.22, 5.15, .07)], PLANK, 5, (DECK, DECK))
    top, low = [(-2.1, 4.7), (-1, 4.8), (0, 4.9), (1, 5.0), (2.1, 5.1)], [(-1.9, 2.3), (-1.1, 3.1), (-.1, 1.7), (.8, 2.6), (2.0, 3.6)]
    y = lambda i, d: -.32 - d * (.35 + .25 * (i % 2))
    for i in range(4):
        a, b, c, d = top[i], top[i + 1], low[i + 1], low[i]
        m.poly([(d[0], y(i, 1), d[1]), (c[0], y(i + 1, 1), c[1]), (b[0], y(i + 1, 0), b[1]), (a[0], y(i, 0), a[1])], SAIL, [(i / 4, 1), (i / 4 + .25, 1), (i / 4 + .25, 0), (i / 4, 0)], True)
    m.tube([(0, 0, 5.4, .42), (0, 0, 5.9, .55)], PLANK, 7, (DARK, DECK))
    m.sag((-2.2, -.22, 4.75), (0, 0, 6.1), .1), m.sag((2.2, -.22, 5.1), (0, 0, 6.1), .1), m.sag((0, 0, 5.5), (1.9, 1.2, -.8), .3)
    return m


def crane():
    m = Mesh(11)
    m.box((0, 0, -1), (2.6, 2.6, 2.2), STONE, skip="d")
    for s in (1, -1):
        m.box((s * .62, 0, 1.5), (.24, .3, 3.1), POST, (0, -s * .12, 0), "d")
        m.box((s * .5, .8, 1.1), (.18, .18, 2.5), PLANK, (.62, 0, 0), "d")
    m.box((0, 0, 3), (1.2, .4, .3), PLANK)
    m.box((0, -1.35, 3.95), (.26, 5.2, .3), PLANK, (-.42, 0, 0)), m.box((0, -.7, 3.0), (.16, 2, .16), PLANK, (-1.0, 0, 0))
    m.tube([(-.62, .1, 1.35, .32), (.62, .1, 1.35, .32)], ROPE, 8, (IRON, IRON)), m.tube([(.62, .1, 1.35, .06), (.95, .1, 1.35, .06)], IRON, 5, (None, IRON)), m.box((.95, .1, 1.35), (.08, .9, .1), IRON, (.6, 0, 0))
    m.tube([(-.16, -3.7, 5.05, .3), (.16, -3.7, 5.05, .3)], IRON, 8, (IRON, IRON))
    m.sag((0, .1, 1.7), (0, -3.6, 5.3), 0, .05, 1), m.sag((0, -3.95, 5.0), (0, -3.95, 2.5), 0, .05, 1)
    m.box((0, -3.95, 1.75), (.95, .95, .95), CRATE, (.12, .1, .5)), m.sag((-.4, -4.1, 2.2), (0, -3.95, 2.75), 0, .035, 1), m.sag((.4, -3.8, 2.2), (0, -3.95, 2.75), 0, .035, 1)
    m.fronds(1.2, -1.2, .1, .8)
    return m


def warehouse():
    """The corner of a store: two walls at the back, low ones in front, half of its roof, cargo inside. 8 x 6 m."""
    m = Mesh(12)
    m.box((0, 0, -1), (8.4, 6.4, 2.2), STONE, skip="d", top=DECK)

    def wall(a, b, tops, cell=PLANK, door=None):
        a, b = V((*a, .1)), V((*b, .1))
        n = len(tops) - 1
        d = (b - a) / n
        o = V((d.y, -d.x, 0)).normalized() * .12
        for i in range(n):
            if i == door:
                continue
            p, q, h0, h1 = a + d * i, a + d * (i + 1), V((0, 0, tops[i])), V((0, 0, tops[i + 1]))
            m.poly([p + o, q + o, q + o + h1, p + o + h0], cell), m.poly([q - o, p - o, p - o + h0, q - o + h1], cell), m.poly([p + o + h0, q + o + h1, q - o + h1, p - o + h0], DECK)
            for e in ((p, h0, -1), (q, h1, 1)):
                if (i == 0 and e[2] < 0) or (i == n - 1 and e[2] > 0) or i + e[2] == door:
                    m.poly([e[0] - o, e[0] + o, e[0] + o + e[1], e[0] - o + e[1]][::e[2]], cell)
    wall((-4, 3), (4, 3), (3.4, 3.4, 3.3, 3.4, 2.5, 3.2, 1.6))
    wall((4, 3), (4, -3), (1.6, 2.2, 1.2, .8, .35), STONE)
    wall((-4, -3), (-4, 3), (.6, 1.3, 2.4, 3.4, 3.4), STONE)
    wall((-4, -3), (4, -3), (.6, .4, .75, .5, .3, .6, .35), STONE, 3)
    for x, h in ((-4, 3.6), (-1.35, 3.6), (1.35, 3.6), (4, 1.9)):
        m.box((x, 3, h / 2), (.3, .36, h), POST, skip="d")
    # the roof: beams to a ridge, tiles on the left half
    m.box((-1.9, .2, 4.9), (4.6, .22, .22), PLANK, (0, .04, 0))
    for x in (-4, -2, .2):
        m.box((x, 1.6, 4.2), (.16, 3.2, .18), PLANK, (-.46, 0, 0))
    m.box((-4, -1.1, 4.25), (.16, 2.8, .18), PLANK, (.46, 0, 0)), m.box((-4, -2.3, 1.9), (.26, .26, 3.7), POST, skip="d")
    for a, b, lo in ((-4.4, -2.9, 3.3), (-2.9, -1.6, 2.7), (-1.6, -.5, 3.3)):
        p = lambda x, y: (x, y, 5.05 - .5 * (y - .2))
        m.poly([p(a, .2), p(b, .2), p(b, lo), p(a, lo + .1)], ROOF, back=True)
    for s, x in ((1, -2.7), (1, .1)):
        m.box((x, 2.84, 1.9), (.9, .1, 1.0), WINDOW, skip="dn"), m.box((x, 2.8, 1.35), (1.1, .2, .1), PLANK)
    m.crate((-3, 1.9, .1), 1.1, .1), m.crate((-1.7, 2, .1), .9, -.2), m.crate((-3, 2, 1.2), .8, .4), m.barrel((2.9, 2.2, .1)), m.barrel((2.1, 2.35, .1)), m.barrel((2.4, .9, .46), turn=(math.pi / 2, 0, .6))
    m.box((1.6, -.6, .3), (3.4, .2, .16), PLANK, (0, .1, .7)), m.box((2.3, .1, .4), (2.6, .16, .16), PLANK, (0, -.14, -.5))
    m.fronds(3.6, -2.4, .1, 1.1), m.fronds(-3.4, -2.3, .1, .9)
    return m


def flagship():
    """The captain's ship, 30 m, broken amidships; a piece of the great clock shines in the breach. The bow is at +x, the side it shows at -y."""
    m = Mesh(13)
    m.M = Matrix.Translation((0, 0, .1)) @ Matrix.Rotation(-.15, 4, "X") @ Matrix.Rotation(-.035, 4, "Y")
    # x, half width at the rail, half width at the water, height of the rail, height of the keel
    S = [(-14, 2.5, 1.0, 6.9, .6), (-12, 3.1, 2.0, 6.6, -1.2), (-10, 3.5, 2.8, 6.2, -2.2), (-8, 3.75, 3.4, 5.9, -2.4), (-6.2, 3.9, 3.7, 4.3, -2.5), (-4.2, 4.0, 3.9, 4.0, -2.5), (-2.2, 4.05, 4.0, 3.85, -2.5), (-.2, 4.05, 4.0, 3.8, -2.5),
         (1.8, 4.0, 3.95, 3.85, -2.5), (3.8, 3.9, 3.7, 4.0, -2.5), (5.8, 3.7, 3.2, 4.3, -2.4), (7.6, 3.4, 2.6, 5.3, -2.3), (9.6, 2.7, 1.7, 5.7, -2.0), (11.6, 1.6, .8, 6.2, -1.4), (13.4, .12, .08, 6.8, .4)]
    H = (0, .16, .36, .56, .72, .86, 1.)                       # rows from the keel to the rail

    def at(i, j, s, inn=0.):
        x, rail, water, top, keel = S[i]
        t = H[j]
        w = rail * (.06 + (water / rail - .06) * math.sin(min(t / .5, 1) * math.pi / 2)) if t < .5 else water + (rail - water) * ((t - .5) / .5) ** 1.3 + .22 * math.sin((t - .5) / .5 * math.pi)
        return V((x, s * max(w - inn, .02), keel + (top - keel) * t + (inn * .5 if j == 0 else 0)))
    hole = {(6, 2), (6, 3), (6, 4), (7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 6), (8, 2), (8, 3), (8, 4), (8, 5), (8, 6), (5, 3), (9, 3)}
    other = {(6, 5), (7, 5), (7, 4)}
    for s in (-1, 1):
        for i in range(len(S) - 1):
            for j in range(1, 6):                              # nobody sees the bottom
                q = [at(i, j, s), at(i + 1, j, s), at(i + 1, j + 1, s), at(i, j + 1, s)]
                gone = (i, j + 0) in (hole if s < 0 else other)
                uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
                if not gone:
                    m.poly(q if s < 0 else q[::-1], HULL if j not in (4,) else PLANK, uv if s < 0 else uv[::-1])
                if 4 <= i <= 9:                               # the inner skin
                    q = [at(i, j, s, .22), at(i + 1, j, s, .22), at(i + 1, j + 1, s, .22), at(i, j + 1, s, .22)]
                    if not gone:
                        m.poly(q[::-1] if s < 0 else q, DARK if j < 4 else PLANK, uv[::-1] if s < 0 else uv)
            # rail and the gold line under it
            if (i, 5) not in (hole if s < 0 else other):
                for z, r, cell in ((.06, .13, DECK), (-.9, .09, BRASS)):
                    a, b = at(i, 6, s), at(i + 1, 6, s)
                    m.tube([(a.x, a.y + s * (.03 if z > 0 else -.02), a.z + z, r), (b.x, b.y + s * (.03 if z > 0 else -.02), b.z + z, r)], cell, 3)
    # splinters round the breach, and the ribs that show in it
    for i, j, dx, dz in ((5, 3, .9, .2), (5, 4, .7, -.3), (6, 1, .5, .8), (9, 2, -.8, .5), (9, 4, -1, .1), (9, 5, -.8, .3), (6, 5, .8, .2), (6, 6, .9, -.2), (9, 6, -.9, -.4), (8, 1, -.3, .8)):
        p = at(i + 1 if dx > 0 and i < 6 else i, j, -1)
        m.poly([p + V((0, -.03, -.35)), p + V((0, -.03, .35)), p + V((dx, -.12, dz))][::(-1 if dx > 0 else 1)], HULL, back=True)
    for x in (-1.8, -.7, .5, 1.7, 2.9):
        i = max(k for k in range(len(S)) if S[k][0] <= x)
        f = (x - S[i][0]) / (S[i + 1][0] - S[i][0])
        c = [at(i, j, -1, .16).lerp(at(i + 1, j, -1, .16), f) for j in range(6)]
        k = m.r.choice((4, 5, 6)) if abs(x) > 1 else 4
        m.tube([(*p, .13) for p in c[:k]], PLANK, 4, (None, DECK))
    # decks
    D = lambda i, z, inn=.2: [(S[i][0], s * (S[i][1] - inn), z) for s in (-1, 1)]

    def deck(i, z0, z1, cell=DECK, cut=None):
        a, b = D(i, z0), D(i + 1, z1)
        if cut:
            a[0], b[0] = (a[0][0], cut[0], z0), (b[0][0], cut[1], z1)
        for k in range(2):
            p, q = [V(a[0]).lerp(V(a[1]), t) for t in (k / 2, k / 2 + .5)], [V(b[0]).lerp(V(b[1]), t) for t in (k / 2, k / 2 + .5)]
            m.poly([p[0], q[0], q[1], p[1]], cell, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i, cut in ((4, None), (5, (-3.8, -2.6)), (6, (-2.6, .2)), (7, (.2, .6)), (8, (.6, -2)), (9, (-2, -3.6)), (10, None)):
        deck(i, 3.0, 3.0, cut=cut)
    for i in (0, 1, 2, 3):
        deck(i, 5.9 - .1 * i, 5.8 - .1 * i)
    for i in (11, 12):
        deck(i, 4.6 + .2 * (i - 11), 4.8 + .2 * (i - 11))
    for i, z, x, f in ((4, 5.5, S[4][0], 1), (11, 4.6, S[11][0], -1)):            # the walls under the high decks, with doors
        w = S[i][1] - .2
        q = [(x, -w, 3.0), (x, w, 3.0), (x, w, z), (x, -w, z)]
        m.poly(q[::f], PLANK, [(0, 1), (1, 1), (1, 0), (0, 0)][::f]), m.box((x + f * .05, 0, 3.75), (.12, 1.1, 1.5), DARK), m.box((x + f * .06, 0, 4.58), (.16, 1.5, .16), BRASS)
        for y in (-1.9, 1.9):
            m.box((x + f * .05, y, 3.95), (.1, .8, .8), WINDOW, skip="d")
    m.box((-7.1, 0, 5.75), (.2, 6.8, .16), DECK)
    for y in np.linspace(-3.2, 3.2, 8):
        m.box((-6.35, y, 5.95), (.1, .1, .8), BRASS, skip="d")
    m.box((-6.35, 0, 6.38), (.18, 6.7, .12), DECK)
    for k in range(5):                                           # stairs to the quarter deck
        m.box((-5.9 + k * .3, 2.6, 5.2 - k * .5), (.34, 1.1, .1), DECK)
    # stern: a wall of lit windows with gold
    a, b = S[0], [at(0, j, 1) for j in range(7)]
    back = [V((p.x - .0, -p.y, p.z)) for p in b[::-1]] + b
    m.poly(back[::1], HULL, [(.5 + p.y / 6, 1 - (p.z - .6) / 6.4) for p in back])
    for z, w, n in ((5.3, 4.2, 5), (3.9, 3.7, 4)):
        for y in np.linspace(-w / 2 + w / n / 2, w / 2 - w / n / 2, n):
            m.box((-14.08, y, z), (.16, w / n * .82, .95), WINDOW, skip="e")
        m.box((-14.2, 0, z - .62), (.5, w + .7, .16), BRASS, skip="e"), m.box((-14.12, 0, z + .6), (.3, w + .4, .13), BRASS, skip="e")
    for x in (-12.9, -11.2, -9.5):                               # windows in the side of the cabin
        for s in (-1, 1):
            i = max(k for k in range(len(S)) if S[k][0] <= x)
            p = at(i, 5, s).lerp(at(i + 1, 5, s), (x - S[i][0]) / (S[i + 1][0] - S[i][0]))
            m.box((x, p.y + s * .05, p.z - .15), (.95, .2, .8), WINDOW, skip="n" if s < 0 else "s"), m.box((x, p.y + s * .08, p.z + .33), (1.2, .3, .12), BRASS)
    for s in (-1, 0, 1):                                         # three lanterns over the stern
        y, z = s * 1.9, 7.35 + (.5 if not s else 0)
        m.tube([(-14, y, 6.6, .06), (-14.2, y, z, .06)], BRASS, 4), m.tube([(-14.2, y, z, .2), (-14.2, y, z + .55, .26)], WINDOW, 6), m.tube([(-14.2, y, z + .55, .36), (-14.2, y, z + .9, .05)], BRASS, 6, (BRASS, None)), m.tube([(-14.2, y, z - .12, .12), (-14.2, y, z, .28)], BRASS, 6, (BRASS, BRASS))
    # gun ports
    for x in (-8.7, -6.9, -5.2, 5.0, 6.8, 8.5):
        for s in (-1, 1):
            i = max(k for k in range(len(S)) if S[k][0] <= x)
            p = at(i, 3, s).lerp(at(i + 1, 3, s), (x - S[i][0]) / (S[i + 1][0] - S[i][0])).lerp(at(i, 4, s), .4)
            m.box((x, p.y + s * .02, p.z), (.85, .16, .75), DARK, skip="n" if s < 0 else "s"), m.box((x, p.y + s * .3, p.z + .6), (.9, .75, .08), HULL, (s * .5, 0, 0))
            if m.r.random() < .75:
                m.tube([(x, p.y - s * .1, p.z, .2), (x, p.y + s * .75, p.z - .05, .16), (x, p.y + s * .9, p.z - .06, .22)], IRON, 7, (None, DARK))
    # masts: the main one is broken, the front one keeps a yard and a torn sail, the last one has fallen over the side
    m.tube([(-1.2, 1.1, .5, .42), (-1.2, 1.1, 7.6, .36)], POST, 7, (None, DECK)), m.tube([(-1.2, 1.1, 3, .7), (-1.2, 1.1, 3.3, .55)], IRON, 8)
    for a in range(5):
        m.poly([(-1.2 + .36 * math.cos(a * 1.26), 1.1 + .36 * math.sin(a * 1.26), 7.5), (-1.2 + .36 * math.cos(a * 1.26 + 1), 1.1 + .36 * math.sin(a * 1.26 + 1), 7.5), (-1.2 + .3 * math.cos(a * 1.26 + .5), 1.1 + .3 * math.sin(a * 1.26 + .5), 8.1 + .5 * (a % 2))], PLANK, back=True)
    m.tube([(6.9, 0, 2.6, .38), (6.7, 0, 8, .3), (6.4, 0, 13, .2)], POST, 7, (None, DECK))
    m.tube([(6.52, 0, 10.7, .6), (6.5, 0, 11.2, .78)], PLANK, 7, (DARK, DECK))
    for z, w, low, t in ((9.9, 3.9, (5.3, 6.6, 4.9, 7.2, 5.8, 7.6), .06), (12.3, 2.5, (10.9, 11.2, 10.6, 11.4, 11.0, 11.6), -.05)):
        x = 6.95 - .05 * z
        m.tube([(x - .4, -w, z - t * w, .09), (x - .4, 0, z, .16), (x - .4, w, z + t * w, .09)], PLANK, 5, (DECK, DECK))
        Y = np.linspace(-w * .92, w * .92, 6)
        for k in range(5):
            f = lambda k, d: (x - .5 - d * (.55 + .3 * (k % 2)), Y[k] * (1 - .04 * d), (z + t * Y[k]) * (1 - d) + low[k] * d)
            m.poly([f(k, 1), f(k, 0), f(k + 1, 0), f(k + 1, 1)], SAIL, [(k / 5, 1), (k / 5, 0), (k / 5 + .2, 0), (k / 5 + .2, 1)], True)
    m.tube([(-9.2, 0, 5.6, .32), (-9.2, 0, 7.1, .3)], POST, 7, (None, DECK)), m.tube([(-9.0, .4, 7.0, .3), (-5.0, -3.3, 5.0, .25), (-2.0, -6.2, 2.4, .16)], POST, 7, (DECK, DECK))
    m.tube([(-5.4, -5.1, 4.4, .09), (-3.4, -2.9, 5.0, .1)], PLANK, 4, (DECK, DECK))
    m.tube([(12.9, 0, 6.2, .28), (17.2, 0, 8.6, .12)], POST, 6, (None, DECK)), m.tube([(12.6, 0, 5.4, .3), (13.9, 0, 5.9, .1)], BRASS, 6, (None, BRASS))         # the figurehead is gone: she walks
    for a, b, d in (((16.8, 0, 8.4), (6.4, 0, 12.9), .5), ((6.45, 0, 11.3), (-1.2, 1.1, 7.4), 1.4), ((6.5, 0, 11), (4.4, -3.8, 4.1), .1), ((6.5, 0, 11), (4.4, 3.8, 4.1), .1), ((6.5, 0, 11), (8.0, -3.3, 5.3), .1), ((6.5, 0, 11), (8.0, 3.3, 5.3), .1), ((-1.2, 1.1, 7.2), (-4, 3.9, 4), .2)):
        m.sag(a, b, d, .05, 4)
    # the piece of the clock in the breach: a broken wheel, tilted
    keep = m.M
    m.M = keep @ Matrix.Translation((.7, -2.3, 1.5)) @ Matrix.Rotation(-.55, 4, "X") @ Matrix.Rotation(.25, 4, "Y")
    P = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))
    n = 18
    for k in range(n - 5):
        a0, a1 = 2 * math.pi * (k - .5) / n, 2 * math.pi * (k + .5) / n
        out = 1.85 if k % 2 else 1.55
        for y, f in ((-.16, 1), (.16, -1)):
            m.poly([P(1.05, a0, y), P(out, a0, y), P(out, a1, y), P(1.05, a1, y)][::f], GEAR)
        m.poly([P(out, a0, -.16), P(out, a0, .16), P(out, a1, .16), P(out, a1, -.16)], GEAR), m.poly([P(1.05, a1, -.16), P(1.05, a1, .16), P(1.05, a0, .16), P(1.05, a0, -.16)], GEAR)
    for a in (.35, 1.75, 3.1):
        m.box(P(.62, a, 0), (1.05, .2, .22), GEAR, (0, -a, 0))
    m.tube([(0, -.3, 0, .32), (0, .3, 0, .32)], GEAR, 8, (GEAR, GEAR))
    m.M = keep
    # cargo on the deck and what fell out
    m.barrel((3.2, 2.4, 3.0)), m.barrel((3.9, 2.7, 3.0)), m.crate((4.4, 1.4, 3), .9, .3), m.crate((-3.6, 2.6, 3), 1, .2), m.barrel((-4.6, .6, 3.36), turn=(math.pi / 2, 0, .5)), m.box((1.5, 2.3, 3.2), (2.1, 1.7, .35), PLANK, (0, 0, .1), "d", DARK)
    m.M = Matrix()
    m.crate((-.9, -4.7, DEEP + .5), 1.1, .5), m.barrel((1.4, -5, DEEP + .5)), m.crate((2.6, -4.8, DEEP + .3), .9, -.4), m.fronds(-6.5, -4.2, -1.6, 2.2, 5), m.fronds(5.2, -4, -1.8, 2.4, 5), m.fronds(10.5, -2.6, -1.6, 2, 4), m.fronds(-10.5, -3.4, -1.6, 2.2, 4)
    m.tube([(11.6, -1.2, 5.3, .06), (11.9, -2.6, 1.5, .06), (12.2, -3.0, DEEP, .06)], IRON, 4)
    return m


KINDS = dict(Pier=pier, PierEnd=pier_end, Posts=posts, Cargo=cargo, Barrels=barrels, Boat=boat, Stumps=stumps, Anchor=anchor, Lantern=lantern, Mast=mast, Crane=crane, Warehouse=warehouse, Flagship=flagship)


def make(name):
    m = KINDS[name]()
    me = bpy.data.meshes.new("SM_PM_" + name)
    me.from_pydata([(p.x, -p.y, p.z) for p in m.v], [], [f[::-1] for f in m.f])
    lay = me.uv_layers.new(name="UVMap")
    for p, uv in zip(me.polygons, m.uv):
        for l, q in zip(p.loop_indices, uv[::-1]):
            lay.data[l].uv = q
    me.validate(), me.update()
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.get("M_PM_Props")
    if not mat:
        mat = bpy.data.materials.new("M_PM_Props")
        mat.use_nodes = True
        mat.use_backface_culling = True
        t = mat.node_tree
        b = t.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .9, .1
        c, g = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeTexImage")
        c.image, g.image = bpy.data.images.load(PNG), bpy.data.images.load(PNG.replace(".png", "_glow.png"))
        t.links.new(c.outputs[0], b.inputs["Base Color"]), t.links.new(c.outputs[0], b.inputs["Emission Color"]), t.links.new(g.outputs[0], b.inputs["Emission Strength"])
    me.materials.append(mat)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    z = [v.co.z for v in me.vertices]
    print("PROP", me.name, tris, "triangles, size", [round(d, 1) for d in ob.dimensions], "z %.1f to %.1f" % (min(z), max(z)))
    return ob


# ---------------------------------------------------------------- places
# how far it reaches along x and y, how high it is above the ground, how many, how near another one of its kind
RULES = dict(Warehouse=(4.4, 3.4, 5.0, 7, 40), Crane=(1.5, 1.5, 6.0, 9, 28), Mast=(2.4, .9, 6.0, 12, 24), Anchor=(1.1, 1.1, 2.6, 10, 24), Boat=(2.0, 1.1, .9, 14, 20), Pier=(2.6, 1.4, .9, 22, 14), PierEnd=(2.5, 1.3, .9, 20, 14),
             Cargo=(1.6, 1.3, 1.9, 20, 14), Barrels=(1.3, 1.1, 1.9, 18, 14), Lantern=(.5, .4, 2.4, 26, 14), Stumps=(.5, .5, 1.1, 60, 4), Posts=(2.1, .4, 1.1, 34, 9))
SHIP = (183.5, 212, 4)


def place():
    tiles = np.fromfile(os.path.join(MAP, "walkmap.bin"), np.uint8).reshape(256, 256)
    free = (tiles & 4) == 0
    places = json.load(open(os.path.join(MAP, "places.json")))
    rnd = random.Random(4)
    used = ~free                                                 # True where a prop may stand
    used = used.copy()
    out = []

    def foot(x, y, hx, hy, yaw, more=0.):
        """Tiles under a turned rectangle."""
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        r = int(math.hypot(hx, hy) + more + 2)
        yy, xx = np.mgrid[int(y) - r:int(y) + r + 1, int(x) - r:int(x) + r + 1]
        a, b = (xx - x) * c + (yy - y) * s, -(xx - x) * s + (yy - y) * c
        k = (np.abs(a) <= hx + more + .45) & (np.abs(b) <= hy + more + .45)
        return yy[k], xx[k]

    def put(name, x, y, yaw, scale=1.):
        hx, hy = (15, 5.4) if name == "Flagship" else RULES[name][:2]
        f = foot(x, y, hx * scale, hy * scale, yaw)
        assert not free[f].any(), (name, x, y)
        used[foot(x, y, hx * scale, hy * scale, yaw, .6)] = False
        out.append(dict(mesh="SM_PM_" + name, x=round(float(x), 2), y=round(float(y), 2), yaw=round(float(yaw) % 360, 1), scale=round(scale, 2)))
    put("Flagship", *SHIP)
    # every blocked tile near the land, with the way to it
    pts = [(x, y) for y in range(6, 250) for x in range(6, 250) if not free[y, x] and free[y - 5:y + 6, x - 5:x + 6].any()]
    size = np.zeros((256, 256), int)                              # how big the hole is a tile belongs to
    for y0, x0 in zip(*np.nonzero(~free)):
        if not size[y0, x0]:
            todo, hole = [(y0, x0)], []
            size[y0, x0] = -1
            while todo:
                y, x = todo.pop()
                hole.append((y, x))
                for b, a in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= a < 256 and 0 <= b < 256 and not free[b, a] and not size[b, a]:
                        size[b, a] = -1
                        todo.append((b, a))
            size[tuple(np.array(hole).T)] = len(hole)
    every = pts
    for name, (hx, hy, high, count, apart) in RULES.items():
        pts = [p for p in every if name != "Stumps" or size[p[1], p[0]] < 90]
        rnd.shuffle(pts)
        got = 0
        for x, y in pts:
            if got >= count:
                break
            if any(o["mesh"][6:] == name and math.hypot(o["x"] - x, o["y"] - y) < apart for o in out):
                continue
            box = free[y - 6:y + 7, x - 6:x + 7]
            gy, gx = np.nonzero(box)
            d = np.hypot(gx - 6, gy - 6)
            near = d < d.min() + 2.5
            toward = math.degrees(math.atan2((gy[near] - 6).mean(), (gx[near] - 6).mean()))        # the way to the land
            yaw = {"Pier": toward, "PierEnd": toward + 180, "Boat": toward + 90 + rnd.uniform(-30, 30), "Posts": toward + 90, "Crane": toward + rnd.choice((-90, 0, 180)), "Lantern": toward}.get(name, 0 if name == "Warehouse" else rnd.choice((0, 90, 180, 270)) + rnd.uniform(-20, 20))
            scale = 1. if name in ("Warehouse", "Crane", "Pier", "PierEnd") else rnd.uniform(.92, 1.15)
            f = foot(x, y, hx * scale, hy * scale, yaw)
            if f[0].min() < 3 or f[0].max() > 252 or f[1].min() < 3 or f[1].max() > 252 or not used[f].all():
                continue
            arm = f
            if name == "Crane":                                   # its arm with the load reaches 4.6 m to its -y
                t = math.radians(yaw)
                arm = foot(x + 2.8 * math.sin(t), y - 2.8 * math.cos(t), .7, 2.0, yaw)
                if arm[0].min() < 3 or arm[0].max() > 252 or arm[1].min() < 3 or arm[1].max() > 252 or not used[arm].all():
                    continue
                f = tuple(np.concatenate(p) for p in zip(f, arm))
            if d.min() > (max(hx, hy) + 2.2):
                continue
            if high > 1.95 and name != "Lantern":                 # nothing to walk on behind it, as far as it hides
                reach = high * scale * .85
                if any(free[min(255, int(b + k * .707)), min(255, int(a + k * .707))] for a, b in zip(f[1], f[0]) for k in np.arange(0, reach + 1, 1.)):
                    continue
            put(name, x, y, yaw, scale)
            used[arm] = False
            got += 1
        print("PLACED", name, got, "of", count)
    s = [(p["x"], p["y"]) for p in places["places"]] + [tuple(places[k]) for k in ("spawn", "gate", "exit")]
    print("PLACED", len(out), "in all; nearest to a monster's place or a portal:", round(min(math.hypot(o["x"] - a, o["y"] - b) for o in out for a, b in s), 1))
    json.dump(out, open(os.path.join(TMP, "props.json"), "w"), indent=0)
    return out


# ---------------------------------------------------------------- pictures
def light():
    s = bpy.context.scene
    s.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in s.render.bl_rna.properties["engine"].enum_items.keys())
    s.eevee.taa_render_samples = 8
    s.view_settings.view_transform = "Standard"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value, s.world.node_tree.nodes["Background"].inputs[1].default_value = (.35, .62, .75, 1), .8
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.collection.objects.link(sun)
    sun.data.energy, sun.rotation_euler = 2.6, (math.radians(38), math.radians(-18), math.radians(-10))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type, cam.data.clip_end = "ORTHO", 900
    return s, cam


def shot(s, cam, file, x, y, z, size, w, h):
    """From the game's camera: it looks to +x +y, 50 degrees down."""
    d = V((math.sqrt(.5) * math.cos(math.radians(50)), -math.sqrt(.5) * math.cos(math.radians(50)), -math.sin(math.radians(50))))
    cam.location, cam.rotation_euler, cam.data.ortho_scale = V((x, -y, z)) - d * 300, d.to_track_quat("-Z", "Y").to_euler(), size
    s.render.resolution_x, s.render.resolution_y, s.render.filepath = w, h, file
    bpy.ops.render.render(write_still=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not args:
        picture()
    obs = {n: make(n) for n in KINDS}
    if not args:
        for ob in obs.values():
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"}, path_mode="STRIP", mesh_smooth_type="FACE")
    rows = place() if "look" not in args else json.load(open(os.path.join(TMP, "props.json")))
    s, cam = light()
    X, at = 0, []
    for n, ob in obs.items():                                    # the sheet of all kinds, far from the map
        if n != "Flagship":
            ob.location = (1000 + len(at) % 4 * 8.5 + len(at) // 4 * 8.5, 1000 + len(at) % 4 * 8.5 - len(at) // 4 * 8.5, 0)
            at.append(ob.location[:])
        else:
            ob.location = (2000, 1000, 0)
    c = np.mean(at, 0)
    shot(s, cam, os.path.join(TMP, "props_kinds.png"), c[0], -c[1], 1.5, 48, 1500, 1050)
    shot(s, cam, os.path.join(TMP, "props_flagship.png"), 2000, -1000, 4, 34, 1300, 950)
    tiles = np.fromfile(os.path.join(MAP, "walkmap.bin"), np.uint8).reshape(256, 256)
    v, f = [], []
    for y in range(256):
        for x in range(256):
            if not tiles[y, x] & 4:
                i = len(v)
                v += [(x - .5, .5 - y, 0), (x - .5, -.5 - y, 0), (x + .5, -.5 - y, 0), (x + .5, .5 - y, 0)]
                f.append((i, i + 1, i + 2, i + 3))
    for name, vv, ff, col in (("land", v, f, (.20, .36, .38, 1)), ("deep", [(-90, 90, -1.9), (-90, -350, -1.9), (350, -350, -1.9), (350, 90, -1.9)], [(0, 1, 2, 3)], (.02, .05, .08, 1))):
        me = bpy.data.meshes.new(name)
        me.from_pydata(vv, [], ff)
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value, mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = col, 1
        me.materials.append(mat)
        s.collection.objects.link(bpy.data.objects.new(name, me))
    for o in rows:
        ob = bpy.data.objects.new("p", bpy.data.meshes[o["mesh"]])
        ob.location, ob.rotation_euler, ob.scale = (o["x"], -o["y"], 0), (0, 0, -math.radians(o["yaw"])), (o["scale"],) * 3
        s.collection.objects.link(ob)
    shot(s, cam, os.path.join(TMP, "props_dreadtide.png"), 190, 201, 0, 46, 1300, 950)
    shot(s, cam, os.path.join(TMP, "props_quay.png"), 48, 74, 0, 62, 1300, 950)
    shot(s, cam, os.path.join(TMP, "props_drydock.png"), 142, 62, 0, 62, 1300, 950)
    shot(s, cam, os.path.join(TMP, "props_map.png"), 128, 112, 0, 330, 1700, 1300)


main()
