"""The 3D level of Hinokawa, the river of fire, from its walk map: one light model per 32 m, all with one painted picture.

1. python game/unreal_export/build_hinokawa_level.py      picture, models as numbers (hinokawa_level.npz)
2. blender -b --python game/unreal_export/export_hinokawa_level.py      the FBX files (or a preview with -- --look file,x,y,size)
3. import_dungeon_level.py and build_level_dungeon.py in the open editor with MAP = "hinokawa"

Uses the shapes and the way of painting light of build_dungeon_level.py. The default camera looks to +x +y: what stands in front of a path is low
and rises the further it stands from it. All ground a hero walks on is flat at height 0, also the bridges: only their rails arch. Alpha: 1 plain, 0 glows.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import blueprint_hinokawa as bp
import build_dungeon_level as D
from build_dungeon_level import CELL, METAL, PAD, PLAIN, SIDE, X, Y, blocks, prism, rgb, soft, spot, surface

DIR = bp.DIR
D.DIR, D.DIM = DIR, .50
rnd, rng = random.Random(7), np.random.default_rng(7)
V, W, T, B, R, F, M, C, S = range(9)          # the areas in the order of bp.AREA; S the shrine court
FLOOR = [rgb(c) for c in ("a88a68", "8c7c70", "96988c", "8c8c58", "a49660", "7c6a62", "b8a4a8", "80707c", "aaa48e")]
LIGHT = [rgb(c) for c in ("ffb45a", "ff9a5a", "ffd08a", "b8f07a", "ffcf70", "ff8030", "ff6a7a", "ff5a3a", "ffc470")]
GRASS = [rgb(c) for c in ("64843c", "806a44", "5f8a44", "44703a", "74903a", "76603f", "74844c", "5a6a42", "628840")]
BANK = [rgb(c) for c in ("b09a80", "8a786a", "a8a89c", "80785c", "a08a5e", "86706a", "b0a0a4", "8a8490", "b4ac98")]
TEAL, RED = rgb("38d8d0"), rgb("d8402c")
GROVE, ROOF, SHOJI, STONE, LEAF, PADDY, PLANK = 8, 9, 10, 11, 12, 13, 14
BAMBOO, PAPER = (15, 1), (15, 2)
DUSK = np.array((.90, .86, 1.16))


def picture():
    c = [None] * 16
    n, m = soft(9, 1), soft(28, 2)
    stones = np.clip(soft(3.2, 3) - 1.0, 0, 1)
    earth = lambda k, seed, p=.2: surface(FLOOR[k], 1 + soft(8, seed) * .06 + soft(26, seed + 1) * .06 + np.clip(soft(3, seed + 2) - 1.1, 0, 1) * p, seed=seed)
    # 0 the village: beaten earth with flat round stones
    gx, gy = (X + np.floor(Y) % 2 * .5) % 1 - .5, Y % 1 - .5
    r = np.hypot(gx * 1.0, gy * 1.15) + soft(9, 5) * .02
    c[V] = np.where((r < .43)[..., None], surface(FLOOR[V] * 1.06 + .03, 1 + (gx + gy) * -.22 + n * .04, r > .40, seed=11, joint_k=.72), earth(V, 12) * .84)
    # 1 the battlefield: burnt earth with cracks
    crack = abs(soft(15, 13)) < .035
    c[W] = np.where(crack[..., None], earth(W, 14) * .66, earth(W, 14, .3)) * (1 - np.clip(soft(24, 16) - .5, 0, 1) * .28)[..., None]
    t, j = blocks(4 / 3, 1, .5, 17, .03, .05)                                                    # 2 the temple: flagstones with moss
    moss = np.clip(soft(14, 18) - .7, 0, 1)[..., None] * .6
    c[T] = surface(FLOOR[T], .98 + (t - 1) * .7, j, seed=18, joint_k=.6) * (1 - moss) + rgb("6f8a4c") * moss
    # 3 the grove: earth under fallen leaves
    c[B] = earth(B, 20)
    lr = np.random.default_rng(21)
    leaf = np.zeros((CELL, CELL))
    for _ in range(420):
        x, y, a = lr.integers(CELL), lr.integers(CELL), lr.random() * math.pi
        for k in range(-13, 14):
            for w in range(-3, 4):
                if abs(w) <= 3.4 - abs(k) / 4:
                    leaf[int(y + math.sin(a) * k + math.cos(a) * w) % CELL, int(x + math.cos(a) * k - math.sin(a) * w) % CELL] = lr.choice((1, 2))
    c[B] = np.where((leaf == 1)[..., None], rgb("b8b85c"), np.where((leaf == 2)[..., None], rgb("76904a"), c[B]))
    c[R] = earth(R, 23)                                                                          # 4 the fields: a dry path with grass in it
    g = np.clip(soft(11, 26) - .8, 0, 1)[..., None]
    c[R] = c[R] * (1 - g * .7) + rgb("88994a") * g * .7
    t, j = blocks(1, 1, 0, 27, .03, .05)                                                         # 5 the foundry: iron plates and brick
    rivet = (abs(abs(X % 1 - .5) - .38) < .035) & (abs(abs(Y % 1 - .5) - .38) < .035)
    iron = surface(FLOOR[F] * .92, t + rivet * .5, j, grain=.08, seed=28)
    t, j = blocks(.5, .25, .5, 29, .015, .03)
    c[F] = np.where((((X // 2) + (Y // 2)) % 2 == 0)[..., None], iron, surface(rgb("94705e"), t, j, seed=30, joint_k=.7))
    q = np.sin((Y + .16 * np.sin(X * math.pi)) * math.tau * 4)                                   # 6 the moon garden: raked gravel
    c[M] = surface(FLOOR[M], 1 + q * .09, seed=31, grain=.10)
    t, j = blocks(1, 1, 0, 32, .03, .05)                                                         # 7 the castle: dark square plates, some red
    odd = np.random.default_rng(33).random((4, 4))[(Y // 1).astype(int) % 4, (X // 1).astype(int) % 4] > .78
    c[C] = np.where(odd[..., None], surface(rgb("94565a"), t, j, seed=34), surface(FLOOR[C], .98 + (t - 1) * .8, j, seed=34))
    blade = np.clip(ndi.gaussian_filter(np.random.default_rng(35).random((CELL, CELL)), (5, 1.4), mode="wrap") * 1, 0, 1)
    blade = (blade - blade.mean()) / blade.std()
    c[GROVE] = surface((.86, .88, .80), 1 + blade * .13 + m * .06, seed=36)
    x, y = X % .5, Y % .5                                                                        # 9 round roof tiles in rows
    c[ROOF] = surface((.82, .82, .84), (.66 + .5 * np.sin(x / .5 * math.pi)) * (1 - .18 * (y > .42)), seed=37)
    # 10 a wall of paper windows between dark posts; the plinth of wood
    a, b = X % 2, Y % 2
    post = (np.minimum(a, 2 - a) < .10) | (np.minimum(b, 2 - b) < .10)
    grid = (np.minimum(a % .475, .475 - a % .475) < .022) | (np.minimum(b % .475, .475 - b % .475) < .022)
    glow = np.stack([1.0 - 0 * a, .84 - abs(b - 1) * .10, .52 - abs(b - 1) * .14], -1) * (1 + soft(22, 38) * .04)[..., None]
    wood = surface(rgb("6e4632"), 1 + soft(3, 39) * .06, seed=39)
    shut = np.random.default_rng(41).random((2, 2))[(Y // 2).astype(int) % 2, (X // 2).astype(int) % 2] > .75
    c[SHOJI] = np.where(post[..., None], wood * .85, np.where((b > 1.42)[..., None], wood * (1.15 - .3 * (abs(a % .5 - .25) > .22))[..., None], np.where(grid[..., None], wood, np.where(shut[..., None], rgb("d8ccb4"), glow))))
    p = np.random.default_rng(42).random((46, 2)) * 4                                            # 11 a castle wall of fitted stones
    dd = np.stack([np.hypot((X - u + 2) % 4 - 2, ((Y - v + 2) % 4 - 2) * 1.25) for u, v in p])
    near, two = dd.argmin(0), np.partition(dd, 1, axis=0)[:2]
    c[STONE] = surface((.76, .74, .74), .84 + np.random.default_rng(43).random(46)[near] * .3 - (two[0] * .16), (two[1] - two[0]) < .05, seed=44, joint_k=.5)
    lump = np.clip(soft(5, 45), -1.5, 1.5)
    c[LEAF] = surface((.84, .84, .82), 1 + lump * .06 + (soft(4, 46) > 1.0) * .10, seed=47)
    row = np.minimum(X % .5, .5 - X % .5) < .10                                                  # 13 a flooded field with rice in rows
    tuft = row & (soft(3, 48) > -.35)
    sky = surface(rgb("88b8c0"), 1 + soft(30, 49) * .10, seed=49, grain=.01)
    c[PADDY] = np.where(tuft[..., None], surface(rgb("a8c858"), 1 + soft(2, 50) * .16, seed=50), sky)
    t, j = blocks(4, 1 / 3, 1.7, 33, .025, .03)
    c[PLANK] = surface(rgb("a05a40"), t + np.sin(X * 3 + soft(20, 34) * 2) * .05, j, seed=33)
    fine, h = np.ones((CELL, CELL, 3)) * .92, CELL // 2
    v = Y[:h, h:] % .5
    fine[:h, h:] = np.array((.92, .94, .80)) * np.where(v < .05, .55, np.where(v < .10, 1.06, .95 - .1 * v))[..., None]          # bamboo joints
    v = (Y[h:, :h] % .25) / .25
    fine[h:, :h] = np.array((1, .97, .90)) * np.where(v < .16, .66, 1.0)[..., None]                                               # paper ribs
    t, j = blocks(1, 1, 0, 36, .03, .05)
    fine[h:, h:] = surface(rgb("c08c40"), t, j, grain=.08, seed=34)[h:, h:]
    c[15] = fine
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap" if i != 15 else "edge")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "hinokawa_surfaces.png"))


def slab(x, y, z, sx, sy, sz, region, color, turn=0.0, alpha=1.0):
    """A box, also a long one that is turned; x y is the middle of its foot."""
    m, color = D.at_chunk(x, y), np.asarray(color) * (D.DIM if alpha == 1 else 1)
    c, s = math.cos(turn), math.sin(turn)
    p = lambda a, b, h: (x + a * sx / 2 * c - b * sy / 2 * s, y + a * sx / 2 * s + b * sy / 2 * c, z + h * sz)
    faces = [([p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)], 1.08, sx, sy)]
    for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        faces.append(([p(a + b, b - a, 0), p(a - b, b + a, 0), p(a - b, b + a, 1), p(a + b, b - a, 1)], .77 - .12 * (a * c - b * s) - .05 * (a * s + b * c), sx if a == 0 else sy, sz))
    for pts, k, w, h in faces:
        m.poly(pts, [spot(region, 0, min(h, 1.9)), spot(region, min(w, 1.9), min(h, 1.9)), spot(region, min(w, 1.9), 0), spot(region, 0, 0)], [tuple(np.clip(color * k, 0, 1)) + (alpha,)] * 4)


def quad(at, pts, region, uvs, cols, alpha=1.0):
    D.at_chunk(*at).poly(pts, [spot(region, u, v) for u, v in uvs], [tuple(np.clip(c, 0, 1)) + (alpha,) for c in cols])


def body(x, y, rings, region, color, turn=0.0, alpha=1.0, foot=1.0, glow=None, top=True, size=4.0):
    """A cornered body: rings of (height, half length along x, half length along y). For walls, roofs with a ridge, towers. glow: light at its foot."""
    c, s = math.cos(turn), math.sin(turn)
    color = np.asarray(color, float) * (.74 if alpha == 1 else .9)
    P = lambda z, a, b: (x + a * c - b * s, y + a * s + b * c, z)
    for (z0, a0, b0), (z1, a1, b1) in zip(rings, rings[1:]):
        for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
            tx, ty = -ny, nx
            q = lambda z, a, b, k: P(z, nx * a + tx * a * k, ny * b + ty * b * k)
            pts = [q(z0, a0, b0, -1), q(z0, a0, b0, 1), q(z1, a1, b1, 1), q(z1, a1, b1, -1)]
            w, h = math.dist(pts[0], pts[1]), math.dist(np.add(pts[0], pts[1]) / 2, np.add(pts[2], pts[3]) / 2)
            w1 = math.dist(pts[2], pts[3])
            if max(w, w1) < .02 or h < .005:
                continue
            wx, wy = nx * c - ny * s, nx * s + ny * c
            side = .80 - .19 * wx * 1.0 - .08 * wy
            up = 1.0 + .16 * (1 if z1 > z0 else -.6) * max(0, 1 - (z1 - z0) / h)
            n = max(1, math.ceil(max(w, w1) / size - .2)) if region in (SHOJI, STONE, ROOF, GROVE) else 1
            for i in range(n):
                e = [np.array(pts[0]) + (np.array(pts[1]) - pts[0]) * t for t in (i / n, (i + 1) / n)] + [np.array(pts[3]) + (np.array(pts[2]) - pts[3]) * t for t in ((i + 1) / n, i / n)]
                u = max(1, round(w / n / 2)) * 2 if region == SHOJI else min(4, w / n)
                u = min(u, 4)
                v = 2 if region == SHOJI and h < 3 else min(4, h) if region != SHOJI else 4
                k = [color * side * up * f * (1 if glow is None else 1) for f in (foot, foot, 1, 1)]
                if glow is not None:
                    k = [a + glow * color * .5 * (1 if j < 2 else .3) for j, a in enumerate(k)]
                uvs = [(0, v), (u, v), (u * (.5 + .5 * w1 / max(w, .01)) if w1 < w else u, 0), (u * (.5 - .5 * w1 / max(w, .01)) if w1 < w else 0, 0)]
                e = [tuple(p) for p in e]
                if w1 < .02:
                    e, uvs, k = e[:3], uvs[:3], k[:3]
                elif w < .02:
                    e, uvs, k = [e[0], e[2], e[3]], [uvs[0], uvs[2], uvs[3]], [k[0], k[2], k[3]]
                quad((x, y), e, region, uvs, k, alpha)
    z, a, b = rings[-1]
    if top and a > .05 and b > .05:
        quad((x, y), [P(z, -a, -b), P(z, a, -b), P(z, a, b), P(z, -a, b)], region if region not in (SHOJI,) else PLAIN, [(0, min(4, 2 * b)), (min(4, 2 * a), min(4, 2 * b)), (min(4, 2 * a), 0), (0, 0)], [color * 1.05] * 4, alpha)


def roof(x, y, z, a, b, high, tint, over=.7, turn=0.0, thatch=False):
    """A roof with raised eaves: flat at the edge, steep in the middle, a ridge along the longer side."""
    long, short = max(a, b), min(a, b)
    r = max(0, long - short * .75)
    end = (r, .04) if a >= b else (.04, r)
    body(x, y, [(z + .10, a + over, b + over), (z, a + over * .96, b + over * .96), ], PLAIN, tint * .5, turn, top=False)
    body(x, y, [(z + .10, a + over, b + over), (z + .10 + high * .30, a * .72 + .1, b * .72 + .1), (z + high, *end)], GROVE if thatch else ROOF, tint, turn, top=False)
    slab(x, y, z + high - .08, (r + .3) * 2 if a >= b else .3, (r + .3) * 2 if b > a else .3, .24, PLAIN, tint * 1.1, turn)


def main():
    picture()
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
    data = json.load(open(os.path.join(DIR, "places.json")))
    places, (cx, cy) = data["places"], data["camp"]
    walk, low, bridge = (att & 4) == 0, (att & 8) > 0, (att & 64) > 0
    yy, xx = np.mgrid[0:256, 0:256]
    islands, count = ndi.label(~walk & ~low)
    floor, pillars = walk.copy(), []
    for i in range(1, count + 1):
        ys, xs = np.where(islands == i)
        if len(ys) <= 30:
            floor[ys, xs] = True
            pillars.append((xs.mean(), ys.mean(), len(ys)))
    near = np.load(os.path.join(DIR, "areas.npy")).astype(int)
    near[np.maximum(abs(xx - cx), abs(yy - cy)) < 23] = S
    liquid = ndi.binary_dilation(low, np.ones((3, 3))) & ~floor
    block = ~(floor | liquid)
    out = ndi.distance_transform_edt(~floor)                      # tiles to the nearest path
    edge = ndi.distance_transform_edt(block)                      # and to the nearest edge of the high ground
    wet = ndi.distance_transform_edt(~liquid)
    free = np.full((256, 256), 60.0)                              # how far behind a tile, as the camera sees it, the next path begins
    for dx, dy in ((.707, .707), (.87, .5), (.5, .87)):
        for t in np.arange(.5, 26, .5):
            a, b = np.clip((xx + dx * t + .5).astype(int), 0, 255), np.clip((yy + dy * t + .5).astype(int), 0, 255)
            free = np.where(floor[b, a] & (free > t), t, free)

    kind = np.where(floor, 0, np.where(liquid, 1, 2))
    K, links = np.pad(kind, 1, constant_values=2), {}
    for j in range(257):
        for i in range(257):
            if j < 256 and K[j + 1, i] != K[j + 1, i + 1]:
                links.setdefault((i, j), []).append((i, j + 1))
                links.setdefault((i, j + 1), []).append((i, j))
            if i < 256 and K[j, i + 1] != K[j + 1, i + 1]:
                links.setdefault((i, j), []).append((i + 1, j))
                links.setdefault((i + 1, j), []).append((i, j))
    pos = {c: np.array(c, float) for c in links}
    for _ in range(4):                                            # soft banks: every corner on an edge moves to the middle of its neighbours
        pos.update({c: pos[c] * .4 + (pos[n[0]] + pos[n[1]]) * .3 for c, n in links.items() if len(n) == 2})
    place = lambda i, j: pos.get((i, j), (i, j))

    # ---- the hills: a coarse net of 4 m, so that far ground needs few triangles
    CAP, RISE = np.array((1.0, 1.5, 5.0, 1.3, .7, .8, 1.4, 1.2, 1.0)), np.array((.10, .16, .42, .14, .05, .06, .14, .10, .10))
    wave = ndi.gaussian_filter(rng.random((257, 257)), 7)
    wave = (wave - wave.mean()) / wave.std()
    big = lambda a: np.pad(a, ((0, 1), (0, 1)), mode="edge")
    want = big(np.minimum(np.minimum(.32 + (out - 1) * RISE[near], .3 + np.maximum(0, free - 1) * .42), np.minimum(CAP[near], .3 + np.maximum(0, wet - 2) * .3)))
    want = np.maximum(.3, want * (1 + .18 * wave))
    g = want[::4, ::4]
    fx, fy = np.arange(257) / 4, np.arange(257) / 4
    coarse = ndi.map_coordinates(g, np.meshgrid(fy, fx, indexing="ij"), order=1)
    corner_edge = ndi.distance_transform_edt(~np.pad(np.zeros((257, 257), bool), 0) & ~np.array([[(i, j) in links for i in range(257)] for j in range(257)]))
    height = np.where(corner_edge < .5, .26, np.minimum(coarse, .26 + corner_edge * .5))

    # ---- light
    edges = [(x, y, dx, dy) for y in range(2, 254) for x in range(2, 254) if floor[y, x] and not bridge[y, x]
             for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) if block[y + dy, x + dx]]
    rnd.shuffle(edges)
    posts, lamps = [], []
    for x, y, dx, dy in edges:
        px, py, d = x + dx * 1.3, y + dy * 1.3, int(near[y, x])
        if all(math.hypot(px - a, py - b) > (11 if d not in (W,) else 13) for a, b, _ in posts):
            posts.append((px, py, d))
    lamps += [(x, y, 8.5, .85, LIGHT[d]) for x, y, d in posts]
    lamps += [(s["x"], s["y"], (8, 8, 17)[s["tier"]], (.22, .28, .34)[s["tier"]], LIGHT[int(near[s["y"], s["x"]])]) for s in places]
    lamps += [(x, y, 6, .5, LIGHT[int(near[int(round(y)), int(round(x))])]) for x, y, n in pillars]
    lamps.append((cx, cy, 18, .4, LIGHT[S]))
    floats = []                                                   # paper boats with a light on the river
    ys, xs = np.where(ndi.binary_erosion(liquid, np.ones((3, 3))))
    for i in rng.permutation(len(xs)):
        x, y = xs[i], ys[i]
        if all(math.hypot(x - a, y - b) > 6.5 for a, b in floats) and not bridge[max(0, y - 3):y + 4, max(0, x - 3):x + 4].any():
            floats.append((int(x), int(y)))
    lamps += [(x, y, 4.5, .35, LIGHT[V]) for x, y in floats]
    light = np.zeros((257, 257, 3))
    J, I = np.mgrid[0:257, 0:257] - .5
    for x, y, r, k, c in lamps:
        light += (np.clip(1 - np.hypot(I - x, J - y) / r, 0, 1) ** 1.3 * k)[..., None] * c
    light += (np.exp(-big(wet) / 2.6) * .55)[..., None] * TEAL      # the river glows
    light = np.minimum(light, 1.25)
    ao = .74 + .26 * np.clip(ndi.distance_transform_edt(np.pad(floor, 1))[1:, 1:] / 2.0, 0, 1)
    ground = lambda i, j: np.clip(.40 * ao[j, i] * DUSK + light[j, i] * .60 * ao[j, i], 0, 1)
    glow = lambda x, y: light[min(256, max(0, int(round(y + .5)))), min(256, max(0, int(round(x + .5))))]
    slope = (np.roll(height, 1, 0) + np.roll(height, 1, 1) - np.roll(height, -1, 0) - np.roll(height, -1, 1))          # lit from the left of the picture
    N = big(near)

    def grass(i, j):
        t = GRASS[N[j, i]] * (1 + .10 * wave[j, i])
        return np.clip((.52 * DUSK * (1 - np.clip(slope[j, i], -1, 1) * .28) + light[j, i] * .62) * t * .92, 0, 1)

    deck = np.zeros((256, 256), bool)                             # planks from rail end to rail end
    for b in data["bridges"]:
        (ax, ay), (bx, by) = b["a"], b["b"]
        t = ((xx - ax) * (bx - ax) + (yy - ay) * (by - ay)) / math.hypot(bx - ax, by - ay) ** 2
        deck |= (t > -.08) & (t < 1.08) & (np.hypot(xx - ax - t * (bx - ax), yy - ay - t * (by - ay)) < b["half"] + .6) & floor
    jag = [np.round(ndi.gaussian_filter(rng.random((256, 256)), .8) * 12 - 6) for _ in range(2)]
    whole = np.zeros((256, 256), bool)
    fields = {}                                                   # rice: cells of 4 x 4 m on steps
    for y in range(0, 256, 4):
        for x in range(0, 256, 4):
            if edge[y:y + 4, x:x + 4].min() > 1.4 and np.allclose(height[y:y + 5, x:x + 5], coarse[y:y + 5, x:x + 5], atol=.004):
                whole[y:y + 4, x:x + 4] = True
                part = near[y:y + 4, x:x + 4]
                if (part == R).all():
                    f, o = free[y:y + 4, x:x + 4].min(), out[y:y + 4, x:x + 4].min()
                    k = int(min(4, max(0, (f - 2) * .42), (o - 1) * .26 + .6 + max(0, wave[y + 2, x + 2]) * .8, (wet[y:y + 4, x:x + 4].min()) * .4))
                    fields[x, y] = .42 + .5 * k
                    continue
                c = [(x, y), (x + 4, y), (x + 4, y + 4), (x, y + 4)]
                quad((x, y), [(*p, coarse[p[1], p[0]]) for p in c], GROVE, [(0, 0), (4, 0), (4, 4), (0, 4)], [grass(*p) for p in c])
    for (x, y), z in fields.items():
        c = [(x, y), (x + 4, y), (x + 4, y + 4), (x, y + 4)]
        same = [fields.get((x + dx * 4, y + dy * 4)) == z and line for dx, dy, line in ((-1, 0, (x // 4) % 3), (0, -1, (y // 4) % 2), (1, 0, (x // 4 + 1) % 3), (0, 1, (y // 4 + 1) % 2))]
        x0, y0, x1, y1 = x + (0 if same[0] else .4), y + (0 if same[1] else .4), x + (4 if same[2] else 3.6), y + (4 if same[3] else 3.6)
        for off, (p0, p1, q0, q1) in zip((same[1], same[2], same[3], same[0]), ((c[0], c[1], (x1, y0), (x0, y0)), (c[1], c[2], (x1, y1), (x1, y0)), (c[2], c[3], (x0, y1), (x1, y1)), (c[3], c[0], (x0, y0), (x0, y1)))):
            if not off:
                k = grass(*p0) * 1.15
                quad((x, y), [(*p0, z + .12), (*p1, z + .12), (*q0, z + .12), (*q1, z + .12)], GROVE, [(0, .4), (4, .4), (4, 0), (0, 0)], [k] * 4)
        quad((x, y), [(x0, y0, z + .12), (x1, y0, z + .12), (x1, y1, z + .12), (x0, y1, z + .12)], PADDY, [(x0 - x, y0 - y), (x1 - x, y0 - y), (x1 - x, y1 - y), (x0 - x, y1 - y)], [np.clip(DUSK * .50 + glow(*p) * .4, 0, 1) for p in c])
        for dx, dy, a, b in ((1, 0, c[2], c[1]), (0, 1, c[3], c[2]), (-1, 0, c[0], c[3]), (0, -1, c[1], c[0])):
            z0 = fields.get((x + dx * 4, y + dy * 4), .1)
            if z0 < z - .01:
                k = [np.clip(GRASS[R] * DUSK * f * (.8 if dx else .66), 0, 1) for f in (.55, .55, .95, .95)]
                quad((x, y), [(*b, z0), (*a, z0), (*a, z + .12), (*b, z + .12)], STONE, [(0, 1), (4, 1), (4, 0), (0, 0)], k)
    inside = ndi.distance_transform_edt(floor)
    look = np.array([[int(near[min(255, max(0, y + int(jag[0][y, x]))), min(255, max(0, x + int(jag[1][y, x])))]) for x in range(256)] for y in range(256)])
    look[(near == S) | (look == S)] = T
    for y in range(0, 256, 2):
        for x in range(0, 256, 2):
            p = (slice(y, y + 2), slice(x, x + 2))
            if inside[p].min() > 2 and not deck[p].any() and (look[p] == look[y, x]).all():
                whole[p] = True
                c, u, v = [(x, y), (x + 2, y), (x + 2, y + 2), (x, y + 2)], x % 4, y % 4
                quad((x, y), [(*q, 0.0) for q in c], int(look[y, x]), [(u, v), (u + 2, v), (u + 2, v + 2), (u, v + 2)], [ground(*q) for q in c])
    for y in range(256):
        for x in range(256):
            if whole[y, x] or liquid[y, x]:
                continue
            c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
            u, v = x % 4, y % 4
            r = GROVE if block[y, x] else PLANK if deck[y, x] else int(look[y, x])
            uv = [(u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)]
            if r == PLANK:                                        # planks across the way
                b = min(data["bridges"], key=lambda b: math.hypot((b["a"][0] + b["b"][0]) / 2 - x, (b["a"][1] + b["b"][1]) / 2 - y))
                a = math.atan2(b["b"][1] - b["a"][1], b["b"][0] - b["a"][0])
                w = [((p[0] - b["a"][0]) * math.sin(a) - (p[1] - b["a"][1]) * math.cos(a), (p[0] - b["a"][0]) * math.cos(a) + (p[1] - b["a"][1]) * math.sin(a)) for p in c]
                o = (math.floor(min(p[0] for p in w)), math.floor(min(p[1] for p in w) * 1.0))
                uv = [(min(4, p[0] - o[0] + o[0] % 2), min(4, p[1] - o[1] + o[1] % 2)) for p in w]
            quad((x, y), [(*place(*p), height[p[1], p[0]] if block[y, x] else 0.0) for p in c], r, uv, [grass(*p) if block[y, x] else ground(*p) for p in c])
    # the small step beside a path and the banks of the river; round the castle a white wall
    for y in range(1, 255):
        for x in range(1, 255):
            for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (0, 1, (x, y + 1), (x + 1, y + 1)), (-1, 0, (x, y), (x, y + 1)), (0, -1, (x + 1, y), (x, y))):
                one, two = kind[y, x], kind[y + dy, x + dx]
                if not ((one == 0 and two == 2) or (one == 1 and two in (0, 2))):
                    continue
                d = int(near[y, x])
                z0, z1 = (0.0, .26) if one == 0 else (-1.0, .26 if two == 2 else 0.0)
                pa, pb, side = np.array(place(*a)), np.array(place(*b)), 1.0 if dx else .82
                tone = lambda p, q: np.clip((DUSK * .50 + light[p[1], p[0]] * .7) * q * side * BANK[d] * 1.25, 0, 1)
                u = (y if dx else x) % 4
                quad((x, y), [(*pa, z0), (*pb, z0), (*pb, z1), (*pa, z1)], STONE, [(u, z1 - z0), (u + 1, z1 - z0), (u + 1, 0), (u, 0)], [tone(a, .7), tone(b, .7), tone(b, 1.3), tone(a, 1.3)])
                if one == 0 and two == 2 and d == C:
                    def across_wall(c):
                        t = np.subtract(*[pos[n] for n in links[c][:2]]) if len(links[c]) == 2 else np.array((dy, dx), float)
                        o = np.array((-t[1], t[0])) / (np.hypot(*t) + 1e-6)
                        return o * (.55 if o @ (dx, dy) >= 0 else -.55)

                    def wall_high(c):
                        f = [free[q, p] for q in (c[1] - 1, c[1]) for p in (c[0] - 1, c[0]) if block[q, p]]
                        return float(np.interp(max(f), (2, 9), (.75, 2.8)))
                    oa, ob, ha, hb = across_wall(a), across_wall(b), wall_high(a), wall_high(b)
                    A, B_ = (lambda q, z: (*(pa + oa * q), z)), (lambda q, z: (*(pb + ob * q), z))
                    for s0, s1, reg, k0 in ((0, .30, STONE, rgb("9a94a0") * .8), (.30, 1, PLAIN, rgb("d8cec8") * .72)):
                        k = [np.clip((DUSK * .56 + light[p[1], p[0]] * .6) * side * k0, 0, 1) for p in (a, b, b, a)]
                        quad((x, y), [A(.4, ha * s0), B_(.4, hb * s0), B_(.4, hb * s1), A(.4, ha * s1)], reg, [(u % 2, 1), (u % 2 + 1, 1), (u % 2 + 1, 0), (u % 2, 0)], k)
                    k = [np.asarray(q) * .8 for q in k]
                    quad((x, y), [B_(1.4, 0), A(1.4, 0), A(1.4, ha), B_(1.4, hb)], PLAIN, [(0, 1), (1, 1), (1, 0), (0, 0)], k)
                    k = [rgb("4a5068") * q for q in (.75, .75, 1.1, 1.1)]
                    quad((x, y), [A(-.1, ha - .06), B_(-.1, hb - .06), B_(.9, hb + .42), A(.9, ha + .42)], ROOF, [(u, .8), (u + 1, .8), (u + 1, 0), (u, 0)], k)
                    quad((x, y), [B_(1.9, hb - .06), A(1.9, ha - .06), A(.9, ha + .42), B_(.9, hb + .42)], ROOF, [(u, .8), (u + 1, .8), (u + 1, 0), (u, 0)], [q * .8 for q in k])

    # ---- things to build with ----------------------------------------------------------------------------------------------
    taken = ~block | (edge < 1.6)
    for x, y, _ in posts:
        taken[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2] = True
    H = lambda x, y: float(height[min(256, max(0, int(round(y + .5)))), min(256, max(0, int(round(x + .5))))])
    counts, tally, before = {}, {}, [0]

    def note(what):
        n = sum(len(m.v) for m in D.chunks.values()) // 3
        tally[what], before[0] = n - before[0], n
    note("ground")

    def fits(x, y, w, l=None):
        """Room for a body with half sides w and l; takes it."""
        l = l or w
        a, b, c, d = int(x - w), int(x + w + 1), int(y - l), int(y + l + 1)
        if a < 1 or c < 1 or b > 255 or d > 255 or taken[c:d, a:b].any():
            return False
        taken[c:d, a:b] = True
        return True

    def high_at(x, y, w=0):
        """How high something may be here without hiding a path behind it."""
        p = free[max(0, int(y - w)):int(y + w + 1), max(0, int(x - w)):int(x + w + 1)].min()
        return .9 + max(0, p - .5) * .95

    def flame(x, y, z, c, k=1.0):
        c = c ** 1.8
        prism(x, y, [(z, .06 * k), (z + .16 * k, .17 * k), (z + .5 * k, .02)], 6, PLAIN, c, .0)

    def lantern(x, y, z, c, r=.26, h=.62):
        """A paper lantern."""
        prism(x, y, [(z, r * .55), (z + h * .2, r), (z + h * .8, r), (z + h, r * .55)], 7, PAPER, c ** 1.5 + .06, .0, low=.95, cap=False)
        prism(x, y, [(z + h, r * .62), (z + h + .07, r * .5)], 6, PLAIN, np.array((.16, .10, .10)))

    def lamp(x, y, z, d):
        if d in (T, M, S):                                        # a stone lantern
            k = rgb("b4b0a8")
            prism(x, y, [(z, .34), (z + .22, .30), (z + .22, .15), (z + 1.05, .13), (z + 1.15, .36), (z + 1.25, .36)], 6, PLAIN, k)
            prism(x, y, [(z + 1.25, .22), (z + 1.62, .22)], 6, PLAIN, LIGHT[d], .0, low=1, cap=False)
            prism(x, y, [(z + 1.62, .50), (z + 1.72, .46), (z + 2.0, .10), (z + 2.15, .02)], 6, PLAIN, k)
        elif d in (W, C):                                         # an iron fire basket on three poles
            k = np.array((.22, .19, .20))
            for i in range(3):
                a = i * math.tau / 3
                prism(x + .34 * math.cos(a), y + .34 * math.sin(a), [(z, .05), (z + 1.5, .04)], 4, PLAIN, k, lean=(-.24 * math.cos(a), -.24 * math.sin(a)))
            prism(x, y, [(z + 1.05, .16), (z + 1.45, .36)], 7, METAL, k * 1.8)
            flame(x, y, z + 1.4, LIGHT[d], 1.7)
        elif d == F:                                              # a brass gas pipe
            prism(x, y, [(z, .22), (z + .2, .12), (z + 1.9, .09), (z + 2.0, .24), (z + 2.1, .24)], 7, METAL, rgb("d8a050"))
            flame(x, y, z + 2.1, LIGHT[d], 1.3)
        else:                                                     # a paper lantern on a bent post
            k = rgb("7a4434")
            prism(x, y, [(z, .09), (z + 2.5, .07)], 5, PLAIN, k)
            ex, ey = -.38, -.38
            slab(x + ex * .5, y + ey * .5, z + 2.38, .95, .08, .08, PLAIN, k, math.pi / 4)
            lantern(x + ex, y + ey, z + 1.62, LIGHT[V] if d != B else rgb("e8f08a"))

    def ball(x, y, z, r, c, flat=.8, n=6):
        prism(x, y, [(z - r * flat, r * .5), (z - r * flat * .05, r), (z + r * flat, .0)], n, LEAF, c, turn=rnd.random() * 6, low=.62)

    def tree(x, y, z, high, kindof):
        a, k = rnd.random() * 6.3, min(1.0, high / 5)
        if kindof == "pine":                                      # flat clouds of needles on a bent trunk
            lx, ly = .12 * math.cos(a), .12 * math.sin(a)
            prism(x, y, [(z, .20 * k + .05), (z + high * .8, .08)], 4, LEAF, rgb("80543c"), lean=(lx, ly))
            for f, r in ((.45, .36), (.68, .29), (.9, .20)) if high > 3.2 else ((.55, .38), (.86, .26)):
                h, o = high * f, high * .10 * math.cos(f * 9 + a)
                ball(x + lx * h + o, y + ly * h - o, z + h, high * r, rgb(rnd.choice(("4c8258", "5a9060", "447a5c"))) * 1.25, .42)
        elif kindof in ("cherry", "maple"):
            c = [rgb(q) for q in (("ffb4cc", "ff9cc0", "ffd0dc") if kindof == "cherry" else ("e8543c", "f07a3c", "d8403c"))]
            prism(x, y, [(z, .24 * k + .05), (z + high * .55, .12)], 5, LEAF, rgb("5c4038"), lean=(.08 * math.cos(a), .08 * math.sin(a)))
            for i in (0, 1, 2, 3) if high > 3 else (0, 1, 3):
                b, o = a + i * math.tau / 3, high * (.21 if i < 3 else 0)
                ball(x + o * math.cos(b), y + o * math.sin(b), z + high * (.62 + .05 * (i % 2) if i < 3 else .82), high * (.26 if i < 3 else .24), c[i % 3] * 1.2, .75)
        elif kindof == "dead":
            c = rgb("6a5850")
            prism(x, y, [(z, .22), (z + high * .6, .11), (z + high, .01)], 5, LEAF, c, lean=(.14 * math.cos(a), .14 * math.sin(a)))
            for i in range(3):
                b, h = a + i * 2.1, high * (.38 + .14 * i)
                prism(x + .14 * math.cos(a) * h, y + .14 * math.sin(a) * h, [(z + h, .08), (z + h + high * .28, .01)], 4, LEAF, c, lean=(.9 * math.cos(b), .9 * math.sin(b)))
        elif kindof == "bamboo":
            for i in range(rnd.choice((4, 5, 6))):
                px, py = x + rnd.uniform(-1.0, 1.0), y + rnd.uniform(-1.0, 1.0)
                h, lx, ly = high * rnd.uniform(.7, 1.0), rnd.uniform(-.09, .06), rnd.uniform(-.09, .06)
                c = rgb(rnd.choice(("9cdc54", "b8e060", "80c850"))) * 1.45
                m = D.at_chunk(px, py)
                D.prism(px, py, [(z, .11), (z + h, .07)], 3, BAMBOO, c, lean=(lx, ly), cap=False)
                for f in (.66, .98):
                    r = high * .21 * (1.35 - f * .5)
                    prism(px + lx * h * f, py + ly * h * f, [(z + h * f - r * .25, r), (z + h * f + r * .8, .0)], 5, LEAF, c * rnd.uniform(.75, 1.0), turn=rnd.random() * 6, low=.62)
        else:                                                     # a bush
            ball(x, y, z + .3, .62, GRASS[int(near[int(y), int(x)])] * 1.3, .75)

    def torii(x, y, a, wide, z=0.0, high=4.4, c=RED, k=1.0):
        """A red gate across a way that runs in direction a."""
        nx, ny = -math.sin(a), math.cos(a)
        for s in (-1, 1):
            px, py = x + nx * wide * s, y + ny * wide * s
            prism(px, py, [(z, .42 * k), (z + .5, .40 * k)], 8, PLAIN, np.array((.26, .24, .28)))
            prism(px, py, [(z + .5, .30 * k), (z + high, .24 * k)], 8, PLAIN, c * 1.15, lean=(-nx * s * .03, -ny * s * .03))
        slab(x, y, z + high * .76, .26 * k, wide * 2 + .9, .30 * k, PLAIN, c * 1.1, a)
        slab(x, y, z + high, .42 * k, wide * 2 + 1.5, .34 * k, PLAIN, c * 1.15, a)
        slab(x, y, z + high + .34 * k, .60 * k, wide * 2 + 2.3, .20 * k, PLAIN, np.array((.24, .22, .28)), a)
        for s in (-1, 1):                                         # raised ends
            slab(x + nx * (wide + 1.05) * s, y + ny * (wide + 1.05) * s, z + high + .50 * k, .60 * k, .9, .20 * k, PLAIN, np.array((.24, .22, .28)), a)

    def across(path, t):
        """Middle, direction and half width of a path at t."""
        pts = []
        for k in bp.PATHS[path]:
            q = bp.BRIDGES.get(k.rstrip("-")) if isinstance(k, str) else None
            pts += list(q) if q and not k.endswith("-") else [q[1]] if q else [k if isinstance(k, tuple) else bp.SPOTS[k][0] if k in bp.SPOTS else bp.SHRINE]
        c = 255 - bp.curve(pts)
        i = min(len(c) - 3, max(2, int(t * len(c))))
        (x, y), d = c[i], c[i + 2] - c[i - 2]
        a, s = math.atan2(d[1], d[0]), []
        for q in (1, -1):
            w = 0
            while w < 12 and floor[int(round(y + math.cos(a) * w * q)), int(round(x - math.sin(a) * w * q))]:
                w += .25
            s.append(w)
        o = (s[0] - s[1]) / 2
        return x - math.sin(a) * o, y + math.cos(a) * o, a, (s[0] + s[1]) / 2 + .35

    def gates(path, ts, **k):
        for t in ts:
            x, y, a, w = across(path, t)
            if w < 8:
                torii(x, y, a, w, **k)
                counts["gates"] = counts.get("gates", 0) + 1

    def house(x, y, a, b, z, high, wall, tint, pitch=None, turn=0.0, thatch=False):
        """Half sides a, b; the walls high; a wide roof."""
        g = glow(x - a - 1, y - b - 1) * .5 + LIGHT[V] * .15
        body(x, y, [(z - .5, a + .12, b + .12), (z + .28, a + .12, b + .12)], STONE, rgb("9a9490") * .8, turn)
        body(x, y, [(z + .28, a, b), (z + high, a, b)], SHOJI, wall, turn, glow=g, top=False, alpha=.45)
        roof(x, y, z + high, a, b, pitch or min(a, b) * .85, tint, .75, turn, thatch)

    def pagoda(x, y, z, w, floors, wall, tint, step=2.5, shrink=.82):
        body(x, y, [(z - 1, w + .7, w + .7), (z + .6, w + .5, w + .5)], STONE, rgb("a8a49c") * .8)
        z += .6
        for i in range(floors):
            body(x, y, [(z, w * .8, w * .8), (z + step * .62, w * .8, w * .8)], SHOJI, wall, glow=LIGHT[V] * .2, top=False, alpha=.35)
            z += step * .62
            body(x, y, [(z + .1, w * 1.28, w * 1.28), (z - .02, w * 1.2, w * 1.2)], PLAIN, tint * .5, top=False)
            last = i == floors - 1
            body(x, y, [(z + .1, w * 1.28, w * 1.28), (z + .42, w * .92, w * .92), (z + (step * 1.0 if last else step * .38), .05 if last else w * .66, .05 if last else w * .66)], ROOF, tint, top=not last)
            z += step * .38
            w *= shrink
        prism(x, y, [(z + step * .5, .14), (z + step * .62 + 1.2, .05)], 6, METAL, rgb("ffd070"))
        for i in range(3):
            prism(x, y, [(z + step * .62 + .3 * i, .26), (z + step * .62 + .3 * i + .1, .26)], 7, METAL, rgb("ffd070"))

    slate, teal_r, rust, black = rgb("5a6e94") * 1.15, rgb("4a8a88") * 1.1, rgb("9a5444") * 1.1, rgb("4c4858") * 1.2
    straw = rgb("c8a868")
    wood = np.array((.80, .72, .68))

    # ---- the great buildings --------------------------------------------------------------------------------------------------
    sho = next(s for s in places if s["mob"] == "demon_shogun")
    kx = ky = 246.3                                               # the Shogun's keep, behind his court
    z = 0
    body(kx, ky, [(z, 8.6, 8.6), (z + 4.2, 7.2, 7.2)], STONE, rgb("9a94a4") * .85, glow=LIGHT[C] * .3)
    z = 4.2
    for i, w in enumerate((6.4, 5.0, 3.6)):
        body(kx, ky, [(z, w, w), (z + 2.4, w, w)], SHOJI, np.array((.86, .74, .74)), glow=LIGHT[C] * .25, top=False, alpha=.3)
        z += 2.4
        if i < 2:
            body(kx, ky, [(z + .12, w + 1.3, w + 1.3), (z, w + 1.2, w + 1.2)], PLAIN, black * .5, top=False)
            body(kx, ky, [(z + .12, w + 1.3, w + 1.3), (z + .5, w + .3, w + .3), (z + 1.3, w - 1.3, w - 1.3)], ROOF, black)
            for q, r in ((-1, 0), (0, -1)):                       # small gables on the two sides that are seen
                body(kx + q * (w + .1), ky + r * (w + .1), [(z + .25, 1.0 if q else 1.7, 1.0 if r else 1.7), (z + 1.75, .9 if q else .04, .9 if r else .04)], ROOF, rgb("b8483c"), top=False)
            z += 1.0
    roof(kx, ky, z, 3.6, 3.0, 3.0, black, 1.3)
    for s in (-1, 1):
        prism(kx + s * 1.9, ky, [(z + 2.9, .22), (z + 3.7, .30), (z + 4.4, .03)], 6, METAL, rgb("ffcf60"))
        prism(kx + s * 6.6, ky - 6.6 * 1, [(4.2, .5), (9.5, .4), (9.7, .55), (9.9, .55)], 8, METAL, rgb("d8a050"))          # the steam pipes on its corners
        flame(kx + s * 6.6, ky - 6.6, 9.8, LIGHT[C], 2.2)
    taken[int(ky) - 9:255, int(kx) - 9:255] = True
    for x, y in ((sho["x"] + 25.5, sho["y"] - 4), (sho["x"] - 4, sho["y"] + 25.5)):          # two corner towers of the wall
        if fits(x, y, 2.6):
            body(x, y, [(0, 2.9, 2.9), (2.4, 2.5, 2.5)], STONE, rgb("9a94a4") * .85)
            house(x, y, 2.3, 2.3, 2.4, 2.4, np.array((.9, .8, .78)), black)
    gx = gy = 199.6                                               # the closed front gate over the great bridge
    a = math.pi / 4
    body(gx, gy, [(0, 1.0, 4.4), (1.0, .9, 4.2)], STONE, rgb("9a94a4") * .85, a)
    body(gx, gy, [(1.0, .55, 3.2), (2.7, .55, 3.2)], PLANK, np.array((.62, .50, .50)), a, glow=LIGHT[C] * .4)
    for s in (-3.4, -1.1, 1.1, 3.4):
        slab(gx - math.sin(a) * s, gy + math.cos(a) * s, .2, 1.4, .36, 2.6, PLAIN, RED * .95, a)
    roof(gx, gy, 2.8, 1.2, 4.2, 1.3, black, .7, a)
    taken[int(gy) - 4:int(gy) + 5, int(gx) - 4:int(gx) + 5] = True

    lady = next(s for s in places if s["mob"] == "lady_of_the_red_moon")
    mx, my, mr = lady["x"] + 14.6, lady["y"] + 16.2, 4.6          # a great red moon of paper behind the garden
    a = math.radians(225)
    for r, o, c, al in ((mr * 1.12, 0, rgb("5a2030"), 1.0), (mr, .14, rgb("ff5a48"), .0)):
        n = 28
        for sgn in ((1, -1) if o == 0 else (1,)):
            pts = [(mx + math.cos(a) * o * sgn - math.sin(a) * math.cos(t) * r * sgn, my + math.sin(a) * o * sgn + math.cos(a) * math.cos(t) * r * sgn, 5.2 + math.sin(t) * r) for t in np.arange(n) * math.tau / n]
            quad((mx, my), pts, PLAIN, [(1, 1)] * n, [c * (.80 + .22 * math.sin(t)) for t in np.arange(n) * math.tau / n], al)
    for i, (u, v, r) in enumerate(((-1.5, 1.2, .8), (1.3, -.6, 1.1), (.2, 2.4, .5), (-1.0, -2.0, .6))):
        pts = [(mx + math.cos(a) * .2 - math.sin(a) * (u + math.cos(t) * r), my + math.sin(a) * .2 + math.cos(a) * (u + math.cos(t) * r), 5.2 + v + math.sin(t) * r) for t in np.arange(12) * math.tau / 12]
        quad((mx, my), pts, PLAIN, [(1, 1)] * 12, [rgb("e04038")] * 12, .1)
    for s in (-1, 1):
        prism(mx - math.sin(a) * 3.2 * s, my + math.cos(a) * 3.2 * s, [(0, .3), (3, .22)], 6, PLAIN, rgb("5a2030"))
    taken[int(my) - 5:min(255, int(my) + 6), int(mx) - 5:int(mx) + 6] = True

    assert not floor[184:193, 47:56].any()
    pagoda(51, 188, H(51, 188), 3.4, 5, np.array((.95, .70, .60)), teal_r)          # the pagoda above the Bell Monk
    taken[183:194, 46:57] = True
    for x, y, a, b, h, turn in ((45.8, 45.8, 5.4, 3.0, 2.9, -math.pi / 4), (18.5, 138.2, 2.8, 2.3, 2.4, 0)):          # the hall of the shrine looks into the court; a small temple by the Tengu
        z, c, o = H(x, y), math.cos(turn), math.sin(turn)
        at = lambda u, v: (x + u * c - v * o, y + u * o + v * c)
        assert not any(floor[int(round(q[1])), int(round(q[0]))] for q in (at(u, v) for u in np.linspace(-a, a, 7) for v in (-b, 0, b))), (x, y)
        for u in np.arange(-a - 1, a + 1.1, .7):
            for v in np.arange(-b - 1, b + 1.1, .7):
                q = at(u, v)
                taken[int(round(q[1])), int(round(q[0]))] = True
        house(x, y, a, b, z, h, np.array((1.0, .72, .62)), teal_r, b * 1.15, turn)
        for s in np.linspace(-a, a, 6 if a > 4 else 4):
            prism(*at(s, -b - .5), [(z, .17), (z + h, .15)], 6, PLAIN, RED * 1.1)
            lantern(*at(s * .8, -b - .85), z + h - .9, LIGHT[S])
        slab(*at(0, -b - 1.0), z - .3, 3.0, 1.2, .5, STONE, rgb("b4aca0"), turn)

    note("great")
    # ---- gates over the ways ---------------------------------------------------------------------------------------------------
    names = {(p[0], p[-1]): i for i, p in enumerate(bp.PATHS)}
    gates(names["shrine", "ash"], (.46, .58))
    gates(names["shrine", "cap"], (.46, .60))
    gates(names["ash", "ten"], (.42,), c=rgb("c86a4c"))
    gates(names["bri", "bel"], (.66,))
    gates(names["kit", "fox"], (.36, .45, .54, .63, .72), high=3.9, k=.85)
    gates(names["on1", "moo"], (.52,), c=rgb("a8304c"))
    for p in (("dr1", "sho"), ("dr2", "sho")):
        gates(names[p], (.42,), c=rgb("7a2a30"), high=4.8, k=1.25)

    # ---- the bridges --------------------------------------------------------------------------------------------------------------
    for b in data["bridges"]:
        p, q = np.array(b["a"], float), np.array(b["b"], float)
        long, a = math.dist(p, q), math.atan2(q[1] - p[1], q[0] - p[0])
        d, n = (q - p) / long, np.array((-math.sin(a), math.cos(a)))
        great = b["name"] == "great"
        w, rise = b["half"] + .55, 2.0 if great else 1.5
        num = 8 if great else 6
        arch = lambda t: .30 + rise * math.sin(math.pi * min(1, max(0, t)))
        for e in (-.10, 1.10):                                    # a sill where the planks begin
            o = p + d * long * e
            slab(*o, -.02, 1.5, w * 2, .05, PLANK, np.array((1.25, 1.15, 1.1)), a)
        for s in (-1, 1):
            line = [p + d * (long * (t * 1.16 - .08)) + n * w * s for t in np.linspace(0, 1, num + 1)]
            tops = [arch(t) for t in np.linspace(0, 1, num + 1)]
            for i, (c, h) in enumerate(zip(line, tops)):
                prism(*c, [(-1.0, .17), (h + .62, .14)], 6, PLAIN, RED * 1.2)
                prism(*c, [(h + .62, .20), (h + .78, .20), (h + 1.0, .02)], 6, METAL, rgb("ffd070"))
            for (c, h), (e, f) in zip(zip(line, tops), list(zip(line, tops))[1:]):
                for lo, thick, wide, col in ((-.55, .55, .26, RED * .85), (.10, .10, .10, RED), (.46, .13, .20, RED * 1.2)):          # the arched beam, the lower and the upper rail
                    o = n * wide / 2
                    up, dn = [h + lo + thick, f + lo + thick], [h + lo, f + lo]
                    if lo < 0:
                        up, dn = [h, f], [h - .34, f - .34]
                    g = glow(*c)
                    for m, k in ((1, .95), (-1, .8)):
                        e0, e1 = (c, e) if m == -1 else (e, c)
                        u0, u1, d0, d1 = (up[0], up[1], dn[0], dn[1]) if m == -1 else (up[1], up[0], dn[1], dn[0])
                        quad(c, [(*(e0 + o * m), d0), (*(e1 + o * m), d1), (*(e1 + o * m), u1), (*(e0 + o * m), u0)], PLAIN, [(0, 1), (1, 1), (1, 0), (0, 0)], [np.clip(col * k * (.62 + g * .4), 0, 1)] * 4)
                    quad(c, [(*(c - o), up[0]), (*(e - o), up[1]), (*(e + o), up[1]), (*(c + o), up[0])], PLAIN, [(0, 1), (1, 1), (1, 0), (0, 0)], [np.clip(col * 1.05 * (.66 + g * .4), 0, 1)] * 4)
            for e in (line[0], line[-1]):
                lantern(*(e + n * .1 * s), 1.75, LIGHT[V] if not great else LIGHT[C], .3, .7)

    note("bridges and gates")
    # ---- lamps, pillars and the middle of the courts ------------------------------------------------------------------------------
    for x, y, d in posts:
        lamp(x, y, H(x, y) - .05, d)
    for x, y in floats:
        slab(x, y, -.46, .62, .62, .10, PLAIN, wood, rnd.random() * 3)
        prism(x, y, [(-.36, .2), (.10, .23)], 4, PAPER, LIGHT[V] ** 1.5 + .06, .0, turn=rnd.random() * 3, low=1)
    for x, y, n in pillars:
        d = int(near[int(round(y)), int(round(x))])
        if d == S and n > 9:                                      # the old cherry tree
            prism(x, y, [(0, 2.5), (.45, 2.4)], 14, STONE, rgb("b4aca0"))
            prism(x, y, [(.45, 2.1), (.6, 1.9)], 12, GROVE, GRASS[S] * 1.3)
            prism(x, y, [(.5, .52), (1.8, .32), (3.2, .22)], 7, LEAF, rgb("6a4a40"), lean=(.05, .10))
            prism(x, y, [(1.1, .47), (1.3, .47)], 8, PAPER, rgb("f0e0b0"))
            for i in range(9):
                a, o = i * 2.4, (.4 + .25 * i) if i else 0
                ball(x + o * math.cos(a) * .9, y + .2 + o * math.sin(a) * .9, 4.1 - i * .12, 1.25 - i * .05, rgb(("ffb4cc", "ff9cc0", "ffd0dc")[i % 3]) * 1.25, .7)
        elif n < 5:
            lamp(x, y, 0, d)
        elif d == F:                                              # the great cannon on its wheels
            c = rgb("c89040")
            slab(x, y, 0, 5.2, 5.2, .3, STONE, rgb("9a8c84"))
            slab(x, y, .3, 3.6, 1.5, .7, PLANK, np.array((1.0, .8, .7)), math.pi * 1.25)
            ux, uy = math.cos(math.pi * 1.25), math.sin(math.pi * 1.25)
            for t in np.linspace(-2.6, 3.4, 9):
                r = .92 - .04 * t + (.18 if abs(t - 3.4) < .1 or abs(t + 2.6) < .1 else 0)
                prism(x + ux * t, y + uy * t, [(1.95 + t * .2 - r, r * .5), (1.95 + t * .2 - r * .5, r), (1.95 + t * .2 + r * .5, r), (1.95 + t * .2 + r, r * .5)], 8, METAL, c * 1.2)
            for s in (-1, 1):
                for i in range(12):
                    b = i * math.tau / 12
                    slab(x - uy * 1.45 * s + ux * 1.3 * math.cos(b), y + ux * 1.45 * s + uy * 1.3 * math.cos(b), 1.5 + 1.3 * math.sin(b), .72, .34, .24, PLAIN, rgb("8a4a34"), math.pi * 1.25)
        elif d == C:                                              # a red pillar with a flag
            prism(x, y, [(0, 1.1), (.4, 1.1)], 8, STONE, rgb("9a94a4"))
            prism(x, y, [(.4, .62), (3.2, .55)], 10, PLAIN, rgb("a83a34") * 1.1)
            for h in (.6, 2.9):
                prism(x, y, [(h, .72), (h + .25, .72)], 10, METAL, rgb("ffcf60"))
            flame(x, y, 3.2, LIGHT[C], 2.6)
        elif d == W:                                              # great bones out of the ground
            boss = next(q for q in places if q["mob"] == "bone_giant")
            a = math.atan2(boss["y"] - y, boss["x"] - x)
            for s in (-.75, .75):
                px, py = x - math.sin(a) * s, y + math.cos(a) * s
                arc = [(2.3 * (1 - math.cos(t)) - .8, 3.6 * math.sin(t)) for t in np.radians((0, 22, 45, 68, 88))]
                for i, ((u0, z0), (u1, z1)) in enumerate(zip(arc, arc[1:])):
                    k = (u1 - u0) / (z1 - z0)
                    prism(px + math.cos(a) * u0, py + math.sin(a) * u0, [(z0, .34 - .07 * i), (z1, .27 - .07 * i)], 6, PLAIN, rgb("e8dcb8"), lean=(math.cos(a) * k, math.sin(a) * k), low=.95)
            slab(x, y, 0, 2.4, 2.4, .25, LEAF, rgb("8a786a"), .4)
        else:                                                     # a large stone lantern, in the dragon's court with water at its foot
            k = rgb("b8b4ac") if d != M else rgb("b89ca4")
            prism(x, y, [(0, 1.15), (.35, 1.1), (.35, .8), (.6, .75)], 8, STONE, k)
            prism(x, y, [(.6, .36), (1.8, .30), (2.0, .85), (2.2, .85)], 8, PLAIN, k)
            prism(x, y, [(2.2, .52), (2.95, .52)], 6, PLAIN, LIGHT[d] if d == M else TEAL * 1.1, .0, low=1, cap=False)
            prism(x, y, [(2.95, 1.12), (3.1, 1.05), (3.6, .35), (3.9, .04)], 6, PLAIN, k)

    # signs in the floors of the four halls
    for s in places:
        if s["tier"] != 2:
            continue
        d, m, k = int(near[s["y"], s["x"]]), D.at_chunk(s["x"], s["y"]), 1.5 if s["mob"] == "demon_shogun" else 1.1
        pt = lambda r, a, z=.02: (s["x"] + k * r * math.cos(a), s["y"] + k * r * math.sin(a), z)
        tone = tuple(np.clip((TEAL if d == R else rgb("e8dcb8") if d == W else LIGHT[d]) * .52, 0, 1)) + (.55,)
        dark = tuple(FLOOR[d] * .42) + (1.0,)
        def ring(r0, r1, z, col, a0=0, a1=math.tau, n=48):
            for i in range(n):
                a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                f0 = (r0(i / n), r0((i + 1) / n), r1(i / n), r1((i + 1) / n)) if callable(r0) else (r0, r0, r1, r1)
                p4 = [pt(f0[0], a, z), pt(f0[2], a, z), pt(f0[3], b, z), pt(f0[1], b, z)]
                m.poly(p4 if f0[0] > .01 else p4[:3], [spot(PLAIN, 1, 1)] * (4 if f0[0] > .01 else 3), [col] * (4 if f0[0] > .01 else 3))
        ring(0, 6.3, .010, dark), ring(6.0, 6.35, .02, tone), ring(5.5, 5.62, .02, tone)
        if d == M:                                                # a crescent
            for i in range(40):
                a, b = [math.radians(-130 + 260 * q / 40) + math.radians(45) for q in (i, i + 1)]
                f = lambda q: 4.7 - 2.9 * math.sin(math.pi * q / 40) ** .8
                m.poly([pt(f(i), a), pt(4.8, a), pt(4.8, b), pt(f(i + 1), b)], [spot(PLAIN, 1, 1)] * 4, [tone] * 4)
        elif d == R:                                              # three waves that turn
            for q in range(3):
                ring(lambda t: .5 + 4.4 * t, lambda t: .5 + 4.4 * t + 1.5 * math.sin(math.pi * t) + .02, .02, tone, q * math.tau / 3, q * math.tau / 3 + 3.6, 26)
        elif d == W:                                              # broken blades, crossed
            for q in range(4):
                a = q * math.pi / 2 + math.pi / 4
                m.poly([pt(.9, a - .30), pt(4.2, a - .06), pt(5.0, a), pt(4.2, a + .06), pt(.9, a + .30)], [spot(PLAIN, 1, 1)] * 5, [tone] * 5)
            pass
        else:                                                     # the Shogun's flame in a ring of eight tongues
            for q in range(8):
                a = q * math.pi / 4
                m.poly([pt(2.6, a - .30), pt(4.0, a + .02), pt(5.2, a + .22), pt(3.6, a + .30), pt(2.6, a + .30)], [spot(PLAIN, 1, 1)] * 5, [tone] * 5)
            ring(0, 1.5, .02, tone, n=24), ring(2.0, 2.3, .02, tone)

    note("lamps and signs")
    # ---- houses of the village, the sheds of the foundry -------------------------------------------------------------------------
    order = [(x, y) for y in range(3, 253) for x in range(3, 253) if not taken[y, x]]
    order.sort(key=lambda p: (round(edge[p[1], p[0]] / 2.5), rnd.random()))
    num = 0
    for a, b in ((4.2, 3.0), (3.0, 4.0), (3.2, 2.6), (2.4, 3.2), (2.5, 2.2), (2.0, 2.2)):
        for x, y in order:
            d = int(near[y, x])
            if d not in (V, F, C, S, W, M) or taken[y, x] or (d in (S, W, C, M) and rnd.random() < (.93 if d != C else .5)) or (d in (V, F) and rnd.random() < .25):
                continue
            most = high_at(x, y, max(a, b))
            if most < 2.9 or not fits(x, y, a + .9, b + .9):
                continue
            num += 1
            z, pitch = H(x, y), min(a, b) * (.95 if d == V else .7)
            wall_h = min(2.4 if a < 4 else 2.7, max(1.5, most - pitch * .8))
            if d == F:                                            # brick, a black roof, tall chimneys with fire, a brass boiler
                body(x, y, [(z - .4, a, b), (z + wall_h, a, b)], STONE, rgb("a86a54"), glow=LIGHT[F] * .5, top=False)
                for s in (-.5, .5):
                    slab(x + s * a, y - b - .02, z + .5, a * .5, .08, wall_h * .5, PLAIN, LIGHT[F], alpha=.05)
                    slab(x - a - .02, y + s * b, z + .5, .08, b * .5, wall_h * .5, PLAIN, LIGHT[F], alpha=.05)
                roof(x, y, z + wall_h, a, b, pitch, rgb("6a5450") * 1.1, .5)
                top = z + wall_h + pitch + min(4.5, most * .5)
                prism(x + a * .55, y + b * .5, [(z + wall_h, .62), (top, .42), (top + .1, .56), (top + .3, .56)], 8, STONE, rgb("b8705a"), low=.8)
                prism(x + a * .55, y + b * .5, [(top + .3, .4), (top + .8, .0)], 7, PLAIN, LIGHT[F], .0)
                if fits(x - a - 1.9, y, 1.0):
                    prism(x - a - 1.9, y, [(z - .2, .85), (z + 1.5, .85), (z + 2.0, .45)], 10, METAL, rgb("e0a050"))
                    slab(x - a - .9, y, z + 1.2, 1.4, .24, .24, METAL, rgb("e0a050"))
            else:
                tint = {V: rnd.choice((straw, straw, slate, rust)), C: black, M: teal_r}.get(d, straw)
                house(x, y, a, b, z, wall_h, np.array((1.0, .92, .84)), tint * rnd.uniform(.9, 1.1), pitch * (1.25 if tint is straw else 1), 0, tint is straw)
                if d == V and rnd.random() < .7:
                    lantern(x - a - .5, y - b * .4, z + wall_h - .9, rgb(rnd.choice(("ffb45a", "ff7a5a"))))
    counts["houses"] = num

    note("houses")
    # ---- small things beside the ways, by area --------------------------------------------------------------------------------------
    crowd = [(x, y) for x, y, _ in posts]
    for x, y, dx, dy in edges:
        d, px, py = int(near[y, x]), x + dx * 1.9, y + dy * 1.9
        q = int(round(py)), int(round(px))
        if not block[q] or any(math.hypot(px - a, py - b) < 4.8 for a, b in crowd) or rnd.random() < .25:
            continue
        crowd.append((px, py))
        taken[q[0] - 1:q[0] + 2, q[1] - 1:q[1] + 2] = True
        z, pick, turn, tall = H(px, py) - .04, rnd.random(), math.atan2(dy, dx) + rnd.uniform(-.3, .3), high_at(px, py)
        if d == V:
            if pick < .4:                                         # barrels of rice wine
                for o in (-.45, .45):
                    prism(px + o * dy, py + o * dx, [(z, .36), (z + .8, .42)], 8, PAPER, rgb("d8b880"))
            elif pick < .7:
                slab(px, py, z, .9, .9, .7, PLANK, np.array((1.2, 1.1, 1.0)), turn)
            else:
                tree(px, py, z, .8, "bush")
        elif d == W:
            if pick < .5 and tall > 2.0:                          # a torn banner
                h, c = min(tall, 3.6), rgb(rnd.choice(("c84a3a", "4a6aa8", "d8ccb0")))
                prism(px, py, [(z, .07), (z + h, .05)], 4, PLAIN, rgb("6a4a38"), lean=(.06, .02))
                for sgn in (1, -1):
                    f = [(px + .06 * h, py, z + h - .1), (px + .06 * h + .5, py - .5, z + h - .15), (px + .5, py - .55, z + h * .42), (px + .02 * h, py, z + h * .32)]
                    quad((px, py), f[::sgn], PAPER, [(0, 0), (1, 0), (1, 1.6), (0, 1.8)][::sgn], [c * .8] * 4)
            else:                                                 # spears and swords in the ground
                for i in range(3):
                    prism(px + rnd.uniform(-.6, .6), py + rnd.uniform(-.6, .6), [(z, .05), (z + 1.3, .04), (z + 1.35, .10), (z + 1.8, .0)], 4, PLAIN, rgb(rnd.choice(("b8b0b0", "8a5c40"))), lean=(rnd.uniform(-.4, .4), rnd.uniform(-.4, .4)))
        elif d == F:                                              # brass pipes with a red wheel, cannon balls
            if pick < .55:
                prism(px, py, [(z, .3), (z + .9, .3), (z + .9, .42), (z + 1.1, .42)], 8, METAL, rgb("e8ac58"))
                prism(px, py, [(z + 1.1, .10), (z + 1.3, .36), (z + 1.38, .36)], 8, PLAIN, RED)
            else:
                for ox, oy, h in ((-.3, -.3, 0), (.3, -.3, 0), (0, .3, 0), (0, -.1, .45)):
                    prism(px + ox, py + oy, [(z + h, .12), (z + h + .15, .3), (z + h + .4, .3), (z + h + .55, .1)], 7, PLAIN, np.array((.30, .28, .32)))
        elif d == R and pick < .5:                                # bundles of rice straw
            prism(px, py, [(z, .45), (z + .7, .28), (z + .95, .42), (z + 1.15, .1)], 7, LEAF, rgb("e8c868"))
        elif d == B:
            tree(px, py, z, min(tall, 3.0), "bamboo") if tall > 1.9 else tree(px, py, z, .8, "bush")
        elif d in (T, M, S) and pick < .5:                        # round stones and clipped bushes
            prism(px, py, [(z - .1, .6), (z + .45, .45), (z + .65, .15)], 6, LEAF, rgb("a8a49c"), turn=turn)
        else:
            tree(px, py, z, .8, "bush")

    # brass steam pipes run along the ways of the foundry
    for x, y, dx, dy in edges:
        if near[y, x] == F and (x + y) % 2 == 0 and block[min(255, y + dy), min(255, x + dx)]:
            pa, pb = [np.array(place(*c), float) for c in (((x + (dx > 0), y), (x + (dx > 0), y + 1)) if dx else ((x, y + (dy > 0)), (x + 1, y + (dy > 0))))]
            mid, a = (pa + pb) / 2 + np.array((dx, dy)) * .45, math.atan2(*(pb - pa)[::-1])
            slab(*mid, .28, 2.05, .22, .22, METAL, rgb("e8ac58"), a)

    note("small things")
    # ---- trees -----------------------------------------------------------------------------------------------------------------------
    MIX = {V: ("cherry", "cherry", "pine", "bush"), W: ("dead", "dead", "pine", "bush"), T: ("pine", "pine", "maple", "cherry"), B: ("bamboo",), R: ("cherry", "pine"), F: ("dead", "pine", "bush"),
           M: ("cherry", "maple", "cherry"), C: ("pine", "maple", "pine"), S: ("cherry", "cherry", "pine")}
    GAP = {V: 3.6, W: 4.4, T: 3.4, B: 2.7, R: 5.0, F: 4.2, M: 3.2, C: 3.3, S: 3.2}
    spots, grid = [], {}
    order = [(x, y) for y in range(2, 253) for x in range(2, 253) if block[y, x] and not taken[y, x]]
    rnd.shuffle(order)
    for x, y in order:
        d = int(near[y, x])
        if d == R and ((x // 4 * 4, y // 4 * 4) in fields):
            continue
        g = GAP[d] * 1.14
        if any(math.hypot(x - a, y - b) < g for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid.get((x // 6 + i, y // 6 + j), ())):
            continue
        tall = high_at(x, y)
        k = rnd.choice(MIX[d])
        if d == T and out[y, x] < 3:
            k = "bush"
        size = min(tall, {"pine": 6.2, "cherry": 5.0, "maple": 4.6, "dead": 4.4, "bamboo": 7.0, "bush": 1}[k]) * rnd.uniform(.82, 1.05)
        if k != "bush" and size < 1.9:
            k = "bush"
        tree(x, y, H(x, y) - .06, size, k)
        grid.setdefault((x // 6, y // 6), []).append((x, y))
        spots.append(k)
    counts["trees"] = {k: spots.count(k) for k in set(spots)}

    note("trees")
    river = D.Mesh()
    done = np.zeros((256, 256), bool)
    for y in range(0, 256, 2):
        for x in range(0, 256, 2):
            if not any((i, j) in links for i in range(x, x + 3) for j in range(y, y + 3)) and liquid[y:y + 2, x:x + 2].all():
                done[y:y + 2, x:x + 2] = True
                river.poly([(x, y, -.45), (x + 2, y, -.45), (x + 2, y + 2, -.45), (x, y + 2, -.45)], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)
    for y, x in np.argwhere(liquid & ~done):
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        river.poly([(*place(*p), -.45) for p in c], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)
    for y, x in np.argwhere(bridge):                              # and under the bridges
        if ndi.binary_dilation(liquid[max(0, y - 1):y + 2, max(0, x - 1):x + 2]).any():
            river.poly([(x, y, -.45), (x + 1, y, -.45), (x + 1, y + 1, -.45), (x, y + 1, -.45)], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)
    save = {}
    for name, m in [(f"{a}_{b}", m) for (a, b), m in sorted(D.chunks.items())] + [("River", river)]:
        v = np.array(m.v, np.float32)
        v = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1)
        save[name + "|v"], save[name + "|uv"], save[name + "|c"] = v, np.array(m.uv, np.float32), np.array(m.c, np.float32)
        assert np.isfinite(v).all()
    np.savez_compressed(os.path.join(DIR, "hinokawa_level.npz"), **save)
    sizes = {k[:-2]: len(v) // 3 for k, v in save.items() if k.endswith("|v")}
    print(tally)
    print(len(D.chunks), "pieces,", sum(sizes.values()), "triangles, the largest", max(sizes.values()), "| lamps", len(posts), "lights on the river", len(floats), "fields", len(fields), "things", len(crowd) - len(posts), counts)


if __name__ == "__main__":
    main()
