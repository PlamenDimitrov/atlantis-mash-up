"""The arena of Arena EXP: two large round marble islands in the sky and one bridge between them.
Up to three heroes start side by side on the first; Zeus stands in the middle of the second.

1. python game/unreal_export/build_sky_arena.py      walk map, painted surfaces, clouds and lightning pictures, models as numbers
2. blender -b --python game/unreal_export/export_sky_arena.py      the FBX files (or a preview with -- --look file,x,y,size)
3. import_sky_arena.py in the open editor: the level /Game/Maps/L_SkyArena with moving clouds and lightning
The places of the heroes (Arena.STARTS in Arena.java) lie round the middle of the first island. The default camera looks to +x +y: what stands on that near side is low."""
import json
import math
import os
import random

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import build_dungeon_level as D
from build_dungeon_level import CELL, METAL, PAD, PLAIN, SIDE, X, Y, blocks, prism, rgb, soft, spot, surface

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "maps", "skyarena")
GAME = os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", "SkyArena.bin")
ISLANDS = [(100, 156), (156, 100)]          # left and right of each other on the screen
WALK, EDGE, HALF = 27, 30, 5.0          # radii in tiles; HALF of the bridge
D.DIM = .56
rnd = random.Random(5)
MARBLE, SLABS, KEY, DARK, FLUTED, CLIFF, STAR = 0, 1, 2, 3, 4, 5, 6
WHITE, GOLD = rgb("eef0f4"), rgb("d8b25a")
TINT = [rgb("7fb4ff"), rgb("8fe0d0")]          # the light of each island
STORM = np.array((.86, .92, 1.10))


def walk():
    w = np.full((256, 256), 4, np.uint8)
    yy, xx = np.mgrid[0:256, 0:256]
    disc = lambda c, r: (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r
    for c in ISLANDS:
        w[disc(c, WALK)] = 0
    (ax, ay), (bx, by) = ISLANDS
    n = math.hypot(bx - ax, by - ay)
    t, a = ((xx - ax) * (bx - ax) + (yy - ay) * (by - ay)) / n, abs((xx - ax) * (by - ay) - (yy - ay) * (bx - ax)) / n
    w[(t >= 0) & (t <= n) & (a <= HALF)] = 0
    w[disc(ISLANDS[1], 3.6)] = 4          # Zeus
    w.tofile(os.path.join(DIR, "walkmap.bin"))
    w.tofile(GAME)
    json.dump({"spawn": ISLANDS[0], "islands": ISLANDS}, open(os.path.join(DIR, "places.json"), "w"))
    return w


def picture():
    c = [None] * 16
    vein = np.clip(1 - abs(soft(20, 1) + soft(6, 2) * .35) * 9, 0, 1) * np.clip(soft(30, 3) + .4, 0, 1)
    fine = np.clip(1 - abs(soft(11, 4)) * 14, 0, 1) * .5
    marble = 1 + soft(26, 5) * .02 - vein * .20 - fine * .06
    c[MARBLE] = surface(WHITE * .92, marble, grain=.012, seed=1)
    t, j = blocks(1, 1, .5, 7, .02, .035)
    c[SLABS] = surface(WHITE * .84, marble * (1 + (t - 1) * .55), j, grain=.015, seed=2, joint_k=.62)
    # the Greek key: 2 m high (v 0 to 2) and twice in 2 m, blue on white with gold lines
    key = ["11111111", "10000001", "10111101", "10100101", "10101101", "10100001", "10111111", "10000000"]
    grid = np.array([[int(k) for k in row] for row in key])
    v = (Y % 2) / 2
    inner = np.clip((v - .16) / .68, 0, .999)
    on = grid[(inner * 8).astype(int), ((X % 1) * 8).astype(int)] == 1
    band = (v > .16) & (v < .84)
    line = ((v > .05) & (v < .10)) | ((v > .90) & (v < .95))
    k = np.where((band & on)[..., None], rgb("2f5f9e"), WHITE * .88)
    c[KEY] = np.where(line[..., None], GOLD, k) * marble[..., None]
    t, j = blocks(2, 1, .5, 9, .02, .04)
    c[DARK] = surface(rgb("5a708f"), t * (1 + soft(18, 6) * .05 + vein * .3), j, grain=.02, seed=3)
    flute = np.sin(X * 4 * math.tau / 2) * .5 + .5
    c[FLUTED] = surface(WHITE * .92, .70 + .34 * flute ** .7, grain=.015, seed=4)
    crack = abs(soft(16, 8) + soft(5, 9) * .3) < .05
    c[CLIFF] = surface(rgb("8e94a8"), 1 + soft(9, 10) * .10 + soft(3, 11) * .05 + np.sin(Y * math.tau + soft(24, 12)) * .06, crack, seed=5, joint_k=.62)
    # a star of rays for the middle of each island, 4 x 4 m
    a, r = np.arctan2(Y - 2, X - 2), np.hypot(X - 2, Y - 2)
    ray = 1.75 * (.42 + .58 * abs(((a / math.tau * 16) % 1) * 2 - 1))
    s = np.where((r < ray)[..., None], np.where((((a / math.tau * 32) % 2) < 1)[..., None], GOLD, GOLD * .74), rgb("2f5f9e") * 1.05)
    s = np.where((r < .52)[..., None], WHITE * .95, np.where((r < .60)[..., None], GOLD * .7, s))
    c[STAR] = np.where((r > 1.88)[..., None], GOLD, s) * marble[..., None]
    for i in range(16):
        if c[i] is None:
            c[i] = surface((.9, .9, .92), 1 + soft(8, 40 + i) * .03, grain=.02, seed=40 + i)
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "skyarena_surfaces.png"))


def sky():
    """Clouds: red and green two sheets of the cloud sea (they repeat), blue one soft cloud for the passing ones. Lightning: four bolts."""
    N = 512
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N))

    def billow(seed, low, power):
        r = np.random.default_rng(seed)
        z = np.fft.fft2(r.standard_normal((N, N))) * np.where(f < low, 0, 1 / np.maximum(f, 1) ** power)
        z = np.real(np.fft.ifft2(z))
        return (z - z.min()) / (z.max() - z.min())
    a = 1 - abs(billow(1, 2, 1.9) - .5) * 2
    b = billow(2, 2, 1.75)
    yy, xx = np.mgrid[-1:1:N * 1j, -1:1:N * 1j]
    lump = np.zeros((N, N))
    r = random.Random(3)
    for _ in range(26):
        t, d = r.random() * math.tau, r.random() ** .7
        u, w, s = math.cos(t) * d * .56, math.sin(t) * d * .30, r.uniform(.14, .27)
        lump = np.maximum(lump, np.clip(1 - np.hypot(xx - u, (yy - w) * 1.15) / s, 0, 1) ** .7)
    c = np.clip(ndi.gaussian_filter(lump, 9) * (.62 + .75 * billow(4, 3, 1.5)), 0, 1)
    c *= np.clip((1 - np.maximum(abs(xx), abs(yy))) * 6, 0, 1)
    n = lambda z: (z - np.percentile(z, 1)) / (np.percentile(z, 99) - np.percentile(z, 1))
    Image.fromarray((np.clip(np.stack([np.clip(n(a), 0, 1) ** 1.6, n(b), c], -1), 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "skyarena_clouds.png"))
    H, W = 512, 512
    glow = np.zeros((H, W))
    core = np.zeros((H, W))
    for k in range(4):
        r = random.Random(20 + k)
        todo = [(64 + 128 * k + r.uniform(-14, 14), 0.0, 3.2, 0.0)]
        while todo:
            x, y, wide, drift = todo.pop()
            y0 = y
            while y < H - 1 and wide > .7 and (wide > 2 or y - y0 < 150):
                nx, ny = x + r.uniform(-17, 17) + drift, min(H - 1, y + r.uniform(12, 30))
                nx = min(max(nx, 128 * k + 14), 128 * k + 114)
                for q in np.linspace(0, 1, 34):
                    px, py = int(x + (nx - x) * q), int(y + (ny - y) * q)
                    h = max(1, int(round(wide)))
                    core[py:py + 2, max(0, px - h // 2):px + (h + 1) // 2] = max(.45, min(1, wide / 3))
                if wide > 2 and r.random() < .30:
                    todo.append((nx, ny, wide * .5, r.choice((-7, 7))))
                x, y = nx, ny
    glow = ndi.gaussian_filter(core, 9) * 3.2 + ndi.gaussian_filter(core, 3) * .9
    glow[:, [i for i in range(W) if min(i % 128, 127 - i % 128) < 3]] = 0
    Image.fromarray((np.clip(np.stack([ndi.gaussian_filter(core, .6), glow, glow * 0], -1), 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "skyarena_bolts.png"))


def at(x, y, r, a, z):
    return x + r * math.cos(a), y + r * math.sin(a), z


def shade(x, y):
    return 1 + .07 * math.sin(x * .21 + 1.3) * math.sin(y * .17) + .04 * math.sin(x * .7 + y * .5)


def ring(cx, cy, r0, r1, n, region, color, z=0.0, v0=0.0, vs=None, us=2.0, light=None, k0=1.0, k1=1.0, z1=None, skip=None):
    """A flat (or sloping) ring of n parts; each takes us metres of the picture round and the ring's width across."""
    z1 = z if z1 is None else z1
    vs = min(4, abs(r1 - r0) + abs(z - z1)) if vs is None else vs
    for i in range(n):
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        mx, my, _ = at(cx, cy, (r0 + r1) / 2, (a + b) / 2, 0)
        if skip and skip(mx, my):
            continue
        u = (i * us) % 4 if us <= 2 else 0
        pts = [at(cx, cy, r0, a, z), at(cx, cy, r1, a, z1), at(cx, cy, r1, b, z1), at(cx, cy, r0, b, z)]
        uvs = [(u, v0 + vs), (u, v0), (u + us, v0), (u + us, v0 + vs)]
        cols = []
        for (px, py, _), k in zip(pts, (k0, k1, k1, k0)):
            t = np.array(color) * D.DIM * k * shade(px, py)
            if light is not None:          # the light of the fires at the rim
                t = t * (1 - .10 * (r1 / EDGE)) + light * D.DIM * .13 * (math.hypot(px - cx, py - cy) / EDGE) ** 3
            cols.append(tuple(np.clip(t, 0, 1)) + (1.0,))
        if z != z1 and r1 >= r0 and z1 < z or r1 > r0:
            D.at_chunk(mx, my).poly(pts, [spot(region, *q) for q in uvs], cols)
        else:
            D.at_chunk(mx, my).poly(pts[::-1] if r1 < r0 and False else pts, [spot(region, *q) for q in uvs], cols)


def box(x, y, z, sx, sy, sz, region, color, turn=0.0, alpha=1.0):
    m, color = D.at_chunk(x, y), np.asarray(color) * (D.DIM if alpha == 1 else 1)
    c, s = math.cos(turn), math.sin(turn)
    p = lambda a, b, h: (x + a * sx / 2 * c - b * sy / 2 * s, y + a * sx / 2 * s + b * sy / 2 * c, z + h * sz)
    faces = [([p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)], 1.02, sx, sy)]
    for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        faces.append(([p(a + b, b - a, 0), p(a - b, b + a, 0), p(a - b, b + a, 1), p(a + b, b - a, 1)], .77 - .12 * (a * c - b * s) - .05 * (a * s + b * c), sx if a == 0 else sy, sz))
    for pts, k, w, h in faces:
        w, h = min(w, 1.9), min(h, 1.9)
        m.poly(pts, [spot(region, 0, h), spot(region, w, h), spot(region, w, 0), spot(region, 0, 0)], [tuple(np.clip(color * k, 0, 1)) + (alpha,)] * 4)


def column(x, y, tall, broken=False, wide=.62):
    prism(x, y, [(0, wide * 1.55), (.28, wide * 1.55)], 8, MARBLE, WHITE, turn=.39)
    prism(x, y, [(.28, wide * 1.25), (.55, wide * 1.05)], 10, MARBLE, WHITE)
    prism(x, y, [(.55, wide), (tall * .5, wide * .95), (tall, wide * .80)], 10, FLUTED, WHITE, low=.8, lean=(rnd.uniform(-.02, .02),) * 2 if broken else (0, 0))
    if not broken:
        prism(x, y, [(tall, wide * .85), (tall + .22, wide * 1.25)], 10, MARBLE, GOLD * 1.05)
        box(x, y, tall + .22, wide * 2.8, wide * 2.8, .26, MARBLE, WHITE)


def fire(x, y, tint):
    prism(x, y, [(0, .62), (.2, .5), (.9, .26), (1.15, .62), (1.4, .78)], 8, MARBLE, GOLD, turn=.39)
    prism(x, y, [(1.36, .60), (1.75, .52), (2.3, .22), (2.75, .03)], 7, PLAIN, tint * 1.05, alpha=.0, cap=False)
    prism(x, y, [(1.38, .34), (1.8, .28), (2.25, .05)], 6, PLAIN, np.array((1, 1, 1)), alpha=.0, cap=False)


def island(cx, cy, tint):
    edge, n = EDGE, 84
    lit = tint
    ring(cx, cy, 3.5, edge, n, MARBLE, WHITE * .8, z=-.03, vs=3.8)          # under the seams of the rings
    # the star, then rings of slabs, keys and dark stone
    m = D.at_chunk(cx, cy)
    k = 32
    for i in range(k):
        a, b = i * math.tau / k, (i + 1) * math.tau / k
        q = lambda t: spot(STAR, 2 + 1.96 * math.cos(t), 2 + 1.96 * math.sin(t))
        m.poly([(cx, cy, 0), at(cx, cy, 4.2, a, 0), at(cx, cy, 4.2, b, 0)], [spot(STAR, 2, 2), q(a), q(b)], [tuple(np.clip(WHITE * D.DIM, 0, 1)) + (1.,)] * 3)
    ring(cx, cy, 4.2, 6.2, 18, KEY, WHITE, light=lit)
    ring(cx, cy, 6.2, 8.9, 24, SLABS, WHITE, light=lit)
    ring(cx, cy, 8.9, 11.6, 36, SLABS, WHITE * .97, light=lit)
    ring(cx, cy, 11.6, 12.6, 36, DARK, WHITE, light=lit)
    ring(cx, cy, 12.6, 16.2, 48, SLABS, WHITE, light=lit)
    ring(cx, cy, 16.2, 19.6, 54, SLABS, WHITE * .97, light=lit)
    ring(cx, cy, 19.6, 23.3, 66, SLABS, WHITE, light=lit)
    ring(cx, cy, 23.3, 24.5, 74, DARK, WHITE, light=lit)
    ring(cx, cy, 24.5, 26.8, 80, KEY, WHITE, light=lit, vs=2)
    ring(cx, cy, 26.8, edge, n, MARBLE, WHITE * .95, light=lit)
    # two steps down, a band of gold, then the rock that floats
    r, z = edge, 0.0
    for step in range(3):
        ring(cx, cy, r, r + .02, n, MARBLE if step != 1 else DARK, WHITE * (1 if step != 1 else 1.1), z=z, z1=z - .55, k0=.92, k1=.66)
        z -= .55
        if step < 2:
            ring(cx, cy, r + .02, r + .9, n, MARBLE, WHITE * .9, z=z)
            r += .92
    ring(cx, cy, r, r - .01 + .03, n, PLAIN, GOLD, z=z, z1=z - .3)
    z -= .3
    noise = np.random.default_rng(int(cx * 7 + cy))
    m, parts = 36, 6
    deep = 19
    radii = [[(r + .02) * (1 - (k / parts) ** 1.5 * .93) * (1 + (noise.uniform(-.09, .09) if k else 0)) for _ in range(m)] for k in range(parts + 1)]
    highs = [[z - deep * (k / parts) ** 1.15 + (noise.uniform(-.8, .8) if 0 < k else 0) for _ in range(m)] for k in range(parts + 1)]
    for k in range(parts):
        for i in range(m):
            j = (i + 1) % m
            a, b = i * math.tau / m, (i + 1) * math.tau / m
            pts = [at(cx, cy, radii[k][i], a, highs[k][i]), at(cx, cy, radii[k + 1][i], a, highs[k + 1][i]), at(cx, cy, radii[k + 1][j], b, highs[k + 1][j]), at(cx, cy, radii[k][j], b, highs[k][j])]
            side = .74 + .26 * math.cos((a + b) / 2 - math.radians(205))
            col = [tuple(np.clip(STORM * D.DIM * (1.0 - .62 * q / parts) * side * f, 0, 1)) + (1.,) for q, f in ((k, noise.uniform(.9, 1.1)), (k + 1, 1), (k + 1, 1), (k, 1))]
            u = (i % 2) * 2.0
            D.at_chunk(*pts[0][:2]).poly(pts, [spot(CLIFF, *q) for q in ((u, (k % 2) * 2), (u, (k % 2) * 2 + 2), (u + 2, (k % 2) * 2 + 2), (u + 2, (k % 2) * 2))], col)


def zeus(x, y):
    """A great statue: a robe, a bare chest, a beard, and the bolt in the raised hand. It looks to the camera (-x -y)."""
    prism(x, y, [(0, 3.5), (.5, 3.5)], 8, SLABS, WHITE, turn=.39)
    prism(x, y, [(.5, 2.9), (1.0, 2.9)], 8, DARK, WHITE * 1.1, turn=.39)
    prism(x, y, [(1.0, 2.1), (2.5, 1.9)], 8, MARBLE, WHITE, turn=.39)
    prism(x, y, [(2.5, 2.2), (2.75, 2.2)], 8, PLAIN, GOLD, turn=.39)
    f, s = np.array((-.7071, -.7071)), np.array((-.7071, .7071))          # forward and his right
    P = lambda a, b: (x + f[0] * a + s[0] * b, y + f[1] * a + s[1] * b)
    skin = WHITE * 1.06
    prism(x, y, [(2.75, 1.45), (3.5, 1.2), (5.2, 1.0), (6.0, .92)], 12, FLUTED, WHITE)                    # robe
    prism(x, y, [(6.0, .95), (6.25, .95)], 12, PLAIN, GOLD)
    prism(x, y, [(6.25, .86), (7.3, 1.12), (8.1, 1.16), (8.5, .6)], 10, MARBLE, skin, low=.8)             # chest
    prism(*P(.1, 0), [(8.4, .34), (8.8, .36)], 8, MARBLE, skin)
    prism(*P(.16, 0), [(8.7, .40), (9.1, .56), (9.6, .54), (9.95, .28)], 9, MARBLE, skin)                  # head
    prism(*P(.46, 0), [(8.0, .08), (8.45, .30), (8.95, .36)], 7, FLUTED, WHITE * .96)                      # beard
    prism(*P(.10, 0), [(9.42, .64), (9.62, .64)], 9, PLAIN, GOLD)                                          # wreath

    def limb(a, b, r0, r1, region, color, alpha=1.0, n=7):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        for i in range(n):
            p, q = i * math.tau / n, (i + 1) * math.tau / n
            e0, e1 = u * math.cos(p) + w * math.sin(p), u * math.cos(q) + w * math.sin(q)
            pts = [a + e0 * r0, a + e1 * r0, b + e1 * r1, b + e0 * r1]
            out = (e0 + e1) / 2
            k = (.74 + .20 * float(out @ np.array((-.6, -.3, .7)))) if alpha == 1 else 1
            if np.cross(pts[1] - pts[0], pts[3] - pts[0]) @ out > 0:
                pts = pts[::-1]
            col = tuple(np.clip(np.asarray(color) * (D.DIM if alpha == 1 else 1) * k, 0, 1)) + (alpha,)
            D.at_chunk(x, y).poly([tuple(t) for t in pts], [spot(region, *t) for t in ((0, 1), (.4, 1), (.4, 0), (0, 0))], [col] * 4)
    up = lambda a, b, z: (*P(a, b), z)
    limb(up(0, 1.05, 8.0), up(-.2, 2.0, 8.5), .36, .30, MARBLE, skin)                 # the raised arm
    limb(up(-.2, 2.0, 8.5), up(.3, 2.2, 9.9), .30, .22, MARBLE, skin)
    limb(up(0, -1.05, 8.0), up(.2, -1.7, 7.0), .36, .28, MARBLE, skin)                # the other rests on a staff
    limb(up(.2, -1.7, 7.0), up(1.1, -1.8, 6.9), .28, .20, MARBLE, skin)
    limb(up(1.1, -1.85, 2.75), up(1.1, -1.85, 9.6), .09, .09, PLAIN, GOLD)
    limb(up(1.1, -1.85, 9.6), up(1.1, -1.85, 10.2), .28, .02, PLAIN, GOLD)
    blue = np.array((.62, .84, 1.0))
    zig = [(1.9, 2.5, 9.0), (1.0, 2.1, 9.7), (.95, 2.5, 9.75), (.1, 2.1, 10.2), (.05, 2.5, 10.3), (-1.2, 2.1, 11.1)]
    for i, (a, b) in enumerate(zip(zig, zig[1:])):
        limb(up(*a), up(*b), .05 + .05 * min(i, 4 - i) + .05, .05 + .05 * min(i + 1, 4 - i), PLAIN, blue, alpha=0.0, n=5)


def bridge():
    (ax, ay), (bx, by) = ((x + .5, y + .5) for x, y in ISLANDS)
    n = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / n, (by - ay) / n
    P = lambda t, s, z: (ax + dx * t - dy * s, ay + dy * t + dx * s, z)
    t0, t1 = EDGE - .3, n - EDGE + .3
    m = max(2, round((t1 - t0) / 2))
    w = HALF + .7
    under = lambda t: -.8 - 2.6 * (abs((t - t0) / (t1 - t0) * 2 - 1) ** 2)
    for i in range(m):
        a, b = t0 + (t1 - t0) * i / m, t0 + (t1 - t0) * (i + 1) / m
        col = lambda k: tuple(np.clip(WHITE * D.DIM * k, 0, 1)) + (1.,)
        q = D.at_chunk(*P((a + b) / 2, 0, 0)[:2])
        for s0, s1, reg, vs in ((-w, -w + 1.2, DARK, 1), (-w + 1.2, 0, SLABS, 3.8), (0, w - 1.2, SLABS, 3.8), (w - 1.2, w, DARK, 1)):
            u = (i % 2) * 2
            q.poly([P(a, s0, .02), P(b, s0, .02), P(b, s1, .02), P(a, s1, .02)], [spot(reg, *t) for t in ((u, 0), (u + 2, 0), (u + 2, vs), (u, vs))], [col(.98)] * 4)
        for side in (-1, 1):
            pts = [P(a, side * w, .02), P(b, side * w, .02), P(b, side * w, under(b)), P(a, side * w, under(a))]
            k = .74 + .2 * float(np.dot((-dy * side, dx * side), (-.906, -.42)))
            q.poly(pts if side < 0 else pts[::-1], [spot(MARBLE, *t) for t in (((0, 0), (2, 0), (2, 2), (0, 2)) if side < 0 else ((0, 2), (2, 2), (2, 0), (0, 0)))], [col(k)] * 2 + [col(k * .7)] * 2 if side < 0 else [col(k * .7)] * 2 + [col(k)] * 2)
        turn = math.atan2(dy, dx)
        for side in (-1, 1):          # a low rail
            x, y, _ = P((a + b) / 2, side * (w - .25), 0)
            box(x, y, .72, (b - a), .34, .16, MARBLE, WHITE, turn)
            for h in (.25, .75):
                x, y, _ = P(a + (b - a) * h, side * (w - .25), 0)
                prism(x, y, [(0, .16), (.35, .10), (.74, .15)], 5, MARBLE, WHITE * .95, cap=False)


def near_bridge(x, y, room):
    (ax, ay), (bx, by) = ISLANDS
    n = math.hypot(bx - ax, by - ay)
    t, s = ((x - ax - .5) * (bx - ax) + (y - ay - .5) * (by - ay)) / n, abs((x - ax - .5) * (by - ay) - (y - ay - .5) * (bx - ax)) / n
    return 0 < t < n and s < HALF + room


def main():
    os.makedirs(DIR, exist_ok=True)
    walk()
    picture()
    sky()
    for i, (cx, cy) in enumerate(ISLANDS):
        x, y = cx + .5, cy + .5
        island(x, y, TINT[i])
        tops = []
        for k in range(28):
            a = (k + .5) * math.tau / 28
            px, py, _ = at(x, y, 28.7, a, 0)
            if near_bridge(px, py, 1.8):
                tops.append(None)
                continue
            back = (math.cos(a) + math.sin(a)) / 1.4142          # 1: far from the camera, -1: near it
            if k % 4 == 1:
                fire(px, py, TINT[i])
                tops.append(None)
            elif back > .12:
                column(px, py, 6.0)
                tops.append((px, py))
            else:
                column(px, py, rnd.uniform(.9, 1.7), True, .56)
                tops.append(None)
        for p, q in zip(tops, tops[1:] + tops[:1]):          # a beam over two whole columns that stand together
            if p and q:
                d, turn = math.hypot(q[0] - p[0], q[1] - p[1]), math.atan2(q[1] - p[1], q[0] - p[0])
                box((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 6.48, d + 1.4, 1.35, .55, SLABS, WHITE, turn)
                box((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 7.03, d + 1.7, 1.75, .28, MARBLE, WHITE, turn)
                box((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 7.31, d + 1.4, 1.2, .16, PLAIN, GOLD, turn)
        for _ in range(4):          # broken rocks that float beside it
            a, r = rnd.random() * math.tau, rnd.uniform(37, 44)
            px, py, _ = at(x, y, r, a, 0)
            if not near_bridge(px, py, 6) and all(math.hypot(px - c[0], py - c[1]) > EDGE + 6 for c in ISLANDS):
                h, s = rnd.uniform(-5, -2), rnd.uniform(1.2, 2.6)
                prism(px, py, [(h - s * 1.8, s * .15), (h - s * .8, s * .8), (h - .2, s)], 7, CLIFF, STORM * .95, low=.4)
                prism(px, py, [(h - .2, s * 1.02), (h, s * .98)], 7, MARBLE, WHITE * .9)
    zeus(ISLANDS[1][0] + .5, ISLANDS[1][1] + .5)
    bridge()
    save = {}
    for (a, b), m in sorted(D.chunks.items()):
        v = np.array(m.v, np.float32)
        save[f"{a}_{b}|v"] = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1)
        save[f"{a}_{b}|uv"], save[f"{a}_{b}|c"] = np.array(m.uv, np.float32), np.array(m.c, np.float32)
        assert np.isfinite(v).all()
    np.savez_compressed(os.path.join(DIR, "skyarena_level.npz"), **save)
    print(len(D.chunks), "pieces,", sum(len(v) // 3 for k, v in save.items() if k.endswith("|v")), "triangles")


if __name__ == "__main__":
    main()
