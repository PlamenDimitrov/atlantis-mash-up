"""The 3D level of Port Mercy, the drowned pirate harbour (server map 4, folder watercity2), from its walk map: one light model per 32 m, one painted picture.

1. python game/unreal_export/build_port_mercy_level.py      picture, models as numbers (watercity2_level.npz), checks
2. blender -b --python game/unreal_export/export_port_mercy_level.py      the FBX files level/SM_PT_* (or a preview with -- --look file,x,y,size)

The way of build_dungeon_level.py: painted light in the corners' colours, alpha 1 plain, 0 glows. The walk map, places and props.json are only read.
All ground is flat at height 0. What is blocked is the deep: quay walls, piles and rock fall 1.9 m to a dark sea floor, where the props stand too.
In this script a tile (x, y) reaches from x to x + 1; its middle, where the server puts things, is x + .5. The camera looks to +x +y.
"""
import json
import math
import os
import random
import re

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import build_dungeon_level as D
from build_dungeon_level import CELL, METAL, PAD, PLAIN, SIDE, X, Y, blocks, rgb, soft, spot, surface

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "maps", "watercity2")
rnd, rng = random.Random(11), np.random.default_rng(11)
QUAY, DOCK, DECK, IRON, SAND, REEF, COBBLE, ROCK, WALL, PILES, PLATE, BED, CORAL, POOL, BEAM = range(15)
ROPE, SHELL = (15, 2), (15, 1)
COOL, WARM, TEAL = np.array((.74, 1.0, 1.24)), rgb("ffb45e"), rgb("35d6c8")
SEA = -1.85
# where what is paved, how far (m); between them lies sand
PAVED = [(20, 17, QUAY, 17), (29, 66, QUAY, 17), (83, 20, DOCK, 19), (34, 112, DOCK, 19), (110, 59, QUAY, 9), (70, 72, QUAY, 19), (77, 113, DOCK, 15), (141, 27, DOCK, 15), (120, 107, COBBLE, 14),
         (180, 43, REEF, 21), (207, 109, QUAY, 17), (65, 180, REEF, 21), (150, 74, QUAY, 12), (97, 151, IRON, 17), (219, 60, IRON, 19), (17, 174, IRON, 17), (249, 109, QUAY, 13), (217, 149, COBBLE, 10),
         (161, 116, DECK, 12), (176, 155, DOCK, 10), (229, 208, DOCK, 14), (190, 194, DECK, 20)]
DRYDOCK = (4, 12)


def picture():
    c = [None] * 16
    def moss(img, seed, k=.5, col="4f8a68", at=.7):
        m = np.clip(soft(13, seed) - at, 0, 1)[..., None] * k
        return img * (1 - m) + rgb(col) * m
    def dots(img, seed, n, lo, hi, colors):
        r = np.random.default_rng(seed)
        for _ in range(n):
            x, y, s, col = r.random() * 4, r.random() * 4, r.uniform(lo, hi), rgb(colors[r.integers(len(colors))])
            dx, dy = (X - x + 2) % 4 - 2, (Y - y + 2) % 4 - 2
            d, a = np.hypot(dx, dy) / s, np.arctan2(dy, dx)
            img = np.where((np.hypot(dx - .03, dy - .04) / s < 1)[..., None], img * .72, img)
            img = np.where((d < 1)[..., None], col * (1.05 - .25 * d + .10 * np.sign(np.sin(a * 5)))[..., None], img)
        return img
    def planks(col, seed, wide=.5, wear=.5):
        t, j = blocks(4, wide, 1.3, seed, .02, .04)
        cut = np.random.default_rng(seed).random(16)[np.floor(Y / wide).astype(int) % 16] * 4
        d = abs((X - cut + 2) % 4 - 2)
        grain = ndi.gaussian_filter(np.random.default_rng(seed + 1).random((CELL, CELL)), (1.0, 22), mode="wrap")
        grain = (grain - grain.mean()) / grain.std()
        img = surface(col, 1 + (t - 1) * .9 + grain * .085, j | (d < .018), seed=seed + 2, joint_k=.34)
        nail = np.hypot(abs(d - .10), (abs(Y % wide - wide / 2) - wide * .27)) < .026
        return moss(np.where(nail[..., None], rgb("2c2a2c"), img), seed + 3, wear)
    t, j = blocks(4 / 3, 1, .5, 3, .03, .06)
    crack = (abs(soft(17, 4)) < .022) & (soft(30, 5) > .3)
    c[QUAY] = dots(moss(surface(rgb("8fa0a4"), 1 + (t - 1) * 1.0 + soft(9, 6) * .03, j | crack, seed=7, joint_k=.52), 8, .55), 9, 7, .04, .08, ("d8d4c0", "c8b8a0"))
    c[DOCK] = dots(planks(rgb("93866e"), 12, .5, .45), 13, 6, .04, .07, ("d8d4c0",))
    c[DECK] = planks(rgb("8a6a4a"), 20, 4 / 12, .3)
    t, j = blocks(2, 2, 0, 28, .035, .06)
    a, b = X % 2, Y % 2
    rivet = (np.minimum(a, 2 - a) < .20) & (np.minimum(a, 2 - a) > .11) & ((b * 3) % 1 < .24) | (np.minimum(b, 2 - b) < .20) & (np.minimum(b, 2 - b) > .11) & ((a * 3) % 1 < .24)
    grate = (X > 2.35) & (X < 3.65) & (Y > .35) & (Y < 1.65) & ((X - 2.35) % .26 < .12)
    tread = ((np.floor(X * 4) + np.floor(Y * 4)) % 2 > 0) * (abs(((X + Y) * 4) % 1 - .5) < .16)
    iron = surface(rgb("6d7880"), 1 + (t - 1) * 1.3 + rivet * .35 + tread * .07, j | grate, grain=.06, seed=29, joint_k=.38)
    rust, soot = np.clip(soft(12, 30) - .6, 0, 1)[..., None] * .75, np.clip(soft(22, 31) - .2, 0, 1)[..., None] * .35
    c[IRON] = (iron * (1 - rust) + rgb("9a6244") * rust) * (1 - soot)
    q = np.sin((Y + .22 * np.sin(X * math.pi / 2) + .10 * np.sin(X * math.pi + 1) + soft(26, 32) * .05) * math.tau * 2)
    c[SAND] = dots(surface(rgb("b3a988"), 1 + q * .055 + soft(24, 33) * .05, grain=.05, seed=34), 35, 16, .035, .09, ("f0e6cc", "e0a890", "c8d0c4", "f0d8b0"))
    p = np.random.default_rng(36).random((40, 2)) * 4
    dd = np.stack([np.hypot((X - u + 2) % 4 - 2, (Y - v + 2) % 4 - 2) for u, v in p])
    near, two = dd.argmin(0), np.partition(dd, 1, axis=0)[:2]
    lump = np.random.default_rng(37).random(40)[near]
    reef = surface(rgb("8d9298"), .88 + lump * .22 - two[0] * .18 + soft(4, 38) * .05, (two[1] - two[0]) < .05, seed=39, joint_k=.62)
    pink = np.clip(soft(12, 40) - .55, 0, 1)[..., None] * .8
    c[REEF] = dots(moss(reef * (1 - pink) + rgb("c88a8c") * pink, 41, .5, "3f9a90", .8), 42, 10, .05, .11, ("e8a48c", "e8d8b0", "7fc8bc"))
    p = (np.stack(np.meshgrid(np.arange(8), np.arange(8)), -1).reshape(-1, 2) + .5 + np.random.default_rng(43).uniform(-.28, .28, (64, 2))) * .5
    dd = np.stack([np.hypot((X - u + 2) % 4 - 2, (Y - v + 2) % 4 - 2) for u, v in p])
    near, two = dd.argmin(0), np.partition(dd, 1, axis=0)[:2]
    c[COBBLE] = moss(surface(rgb("85888c"), .90 + np.random.default_rng(44).random(64)[near] * .26 - two[0] * .35, (two[1] - two[0]) < .06, seed=45, joint_k=.5), 46, .6)
    layer = ndi.gaussian_filter(np.random.default_rng(47).random((CELL, CELL)), (6, 24), mode="wrap")
    layer = (layer - layer.mean()) / layer.std()
    c[ROCK] = dots(moss(surface(rgb("7e8a92"), 1 + layer * .13 + soft(5, 48) * .07, abs(layer) < .05, seed=49, joint_k=.66), 50, .6, "3f8a78"), 51, 14, .03, .07, ("d8d4c0", "c89890"))
    t, j = blocks(1, .5, .5, 52, .025, .045)
    c[WALL] = dots(moss(surface(rgb("7f9096"), 1 + (t - 1) * 1.2, j, seed=53, joint_k=.45), 54, .75, "3c7f64", .3), 55, 22, .03, .07, ("dcd8c4",))
    x = X % .5
    c[PILES] = dots(moss(surface(rgb("7c6850"), (.62 + .5 * np.sin(x / .5 * math.pi)) * (1 + (np.random.default_rng(56).random(8)[np.floor(X * 2).astype(int) % 8] - .5) * .25 + soft(3, 57) * .05), x < .03, seed=58, joint_k=.4), 59, .7, "3c7f64", .4), 60, 18, .03, .07, ("dcd8c4",))
    t, j = blocks(2, 1, .5, 61, .03, .05)
    r = np.clip(soft(12, 62) - .2, 0, 1)[..., None] * .7
    c[PLATE] = surface(rgb("667078"), t + ((np.minimum(X % 2, 2 - X % 2) < .18) & (Y % .33 < .10)) * .3, j, seed=63) * (1 - r) + rgb("8e5a40") * r
    web = abs(soft(20, 64)) < .10
    c[BED] = surface(rgb("8fa8a8"), 1 + soft(12, 65) * .10 + web * .10 + (soft(4, 66) > 1.5) * .25, grain=.05, seed=67)
    pol = np.random.default_rng(68).random((90, 2)) * 4
    dd = np.stack([np.hypot((X - u + 2) % 4 - 2, (Y - v + 2) % 4 - 2) for u, v in pol]).min(0)
    c[CORAL] = surface((.88, .88, .88), 1.05 - np.clip(dd, 0, .3) * 1.0 + (dd < .06) * .18, seed=69)
    w = abs(soft(16, 70)) < .12
    c[POOL] = surface(rgb("46b0b4"), 1 + soft(26, 71) * .10 + w * .35, grain=.01, seed=72)
    c[BEAM] = planks(rgb("806a50"), 73, .5, .3)
    fine, h = np.ones((CELL, CELL, 3)) * .92, CELL // 2
    fine[:h, h:] = np.array((.95, .93, .86)) * (.78 + .22 * abs(np.sin(X[:h, h:] * math.pi / .25)))[..., None]
    fine[h:, :h] = rgb("c8ac78") * (.75 + .3 * abs(np.sin((X + Y)[h:, :h] * math.pi / .25)))[..., None]
    t, j = blocks(1, 1, 0, 74, .03, .05)
    fine[h:, h:] = surface(rgb("a8824c"), t, j, grain=.08, seed=75)[h:, h:]
    c[15] = fine
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap" if i != 15 else "edge")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "watercity2_surfaces.png"))


# ---- what is where -----------------------------------------------------------------------------------------------------------------
att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
data = json.load(open(os.path.join(DIR, "places.json"), encoding="utf-8"))
props = json.load(open(os.path.join(DIR, "props.json"), encoding="utf-8"))
floor = (att & 4) == 0
yy, xx = np.mgrid[0:256, 0:256]
sizes = {"SM_PM_" + n: (float(a), float(b)) for n, a, b in re.findall(r"(\w+)=\(([\d.]+), ([\d.]+), [\d.]+, \d+, \d+\)", open(os.path.join(HERE, "build_props_port_mercy.py"), encoding="utf-8").read())}
sizes["SM_PM_Flagship"] = (15.5, 5.6)
taken = np.zeros((256, 256), bool)                                # under or close to a prop
for o in props:
    c, s, (a, b) = math.cos(math.radians(o["yaw"])), math.sin(math.radians(o["yaw"])), sizes[o["mesh"]]
    u, v = (xx - o["x"]) * c + (yy - o["y"]) * s, -(xx - o["x"]) * s + (yy - o["y"]) * c
    if o["mesh"] == "SM_PM_Crane":
        taken |= (abs(u) < 1.3) & (v < 0) & (v > -5.2)
    taken |= (abs(u) < a * o["scale"] + .7) & (abs(v) < b * o["scale"] + .7)
holes, count = ndi.label(~floor)
area = np.bincount(holes.ravel())
pool = (area[holes] <= 14) & ~floor                               # a small hole is a tide pool
deep = ~floor & ~pool
out, inside = ndi.distance_transform_edt(~floor), ndi.distance_transform_edt(np.pad(floor, 1))[1:-1, 1:-1]
free = np.full((256, 256), 60.0)                                  # how far behind a tile, as the camera sees it, the next path begins
for dx, dy in ((.707, .707), (.87, .5), (.5, .87)):
    for t in np.arange(.5, 26, .5):
        a, b = np.clip((xx + dx * t + .5).astype(int), 0, 255), np.clip((yy + dy * t + .5).astype(int), 0, 255)
        free = np.where(floor[b, a] & (free > t), t, free)


def corners(a):
    """From tiles to their corners."""
    p = np.pad(a.astype(float), 1, mode="edge")
    return (p[1:, 1:] + p[:-1, 1:] + p[1:, :-1] + p[:-1, :-1]) / 4


J, I = np.mgrid[0:257, 0:257].astype(float)
wave = ndi.gaussian_filter(rng.random((257, 257)), 3)
wave = (wave - wave.mean()) / wave.std()
inC, outC = corners(inside), corners(out)
dist = np.stack([np.hypot(I - x - .5, J - y - .5) for x, y, _, _ in PAVED])
order = np.sort(dist, 0)
first = dist.argmin(0)
fields = {}
for i, (x, y, k, r) in enumerate(PAVED):
    f = np.where(first == i, np.minimum(r - dist[i] + wave * 1.7, (order[1] - order[0]) / 2 - 1.2 + wave * .5), -9.0)
    if i in DRYDOCK:                                              # stone in the middle, sand, and a boardwalk along the edges
        f = np.minimum(f, inC - 4.4)
        fields[DOCK] = np.maximum(fields.get(DOCK, -9.0), np.where(dist[i] < 34, 2.7 - inC, -9.0) * np.where(first == i, 1, np.where(dist[i] < 24, 1, 9)))
    fields[k] = np.maximum(fields.get(k, -9.0), f)
narrow = floor & ~ndi.binary_opening(floor, np.ones((5, 5)))      # old jetties and small ways
fields[DOCK] = np.maximum(fields[DOCK], ndi.gaussian_filter(corners(ndi.binary_dilation(ndi.binary_opening(narrow, np.ones((2, 2)))) & floor), .7) * 6 - 3)
kinds = sorted(fields)
F = np.stack([fields[k] for k in kinds])
f_, kind_ = F.max(0), np.array(kinds)[F.argmax(0)]                 # how deep inside a paved place, and which

# ---- soft edges: every corner on an edge moves to the middle of its neighbours, and a little outward -------------------------------
P_ = np.pad(floor, 1)
links, normal = {}, {}
for j in range(257):
    for i in range(257):
        for q, a, b, n in (((i, j + 1), P_[j + 1, i], P_[j + 1, i + 1], (1, 0)), ((i + 1, j), P_[j, i + 1], P_[j + 1, i + 1], (0, 1))):
            if a != b:
                n = n if a else (-n[0], -n[1])                    # from the ground to the deep
                links.setdefault((i, j), []).append((q, n)), links.setdefault(q, []).append(((i, j), n))
isPool = lambda i, j: any(0 <= a < 256 and 0 <= b < 256 and pool[b, a] for a in (i - 1, i) for b in (j - 1, j))
pos = {c: np.array(c, float) for c in links}
for step in range(5):
    pos.update({c: pos[c] * .4 + (pos[n[0][0]] + pos[n[1][0]]) * .3 for c, n in links.items() if len(n) == 2 and (step < 1 or not isPool(*c))})
for c, n in links.items():
    if len(n) == 2:
        a, b = pos[n[0][0]], pos[n[1][0]]
        t = np.array((b[1] - a[1], a[0] - b[0]))
        m = np.array(n[0][1], float) + n[1][1]
        t = t if t @ m > 0 else -t
        t = t / (np.hypot(*t) + 1e-9) if np.hypot(*t) > .05 and abs(t @ m) > .05 else m / (np.hypot(*m) + 1e-9)
        normal[c] = t
for c, n in normal.items():
    pos[c] = pos[c] + n * (.05 if isPool(*c) else .20)
for again in range(8):                                            # but the middle of every walkable tile keeps its ground
    for y, x in np.argwhere(floor & (inside < 1.5)):
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        q = [np.array(pos.get(a, a), float) - (x + .5, y + .5) for a in c]
        if min(a[0] * b[1] - a[1] * b[0] for a, b in zip(q, q[1:] + q[:1])) < .12:
            for a in c:
                if a in pos:
                    pos[a] = pos[a] * .75 + np.array(a, float) * .25
place = lambda i, j: pos.get((i, j), (i, j))

# ---- light -------------------------------------------------------------------------------------------------------------------------
clearance = lambda x, y: min([math.hypot(max(a - x, 0, x - a - 1), max(b - y, 0, y - b - 1)) for b in range(max(0, int(y) - 2), min(256, int(y) + 3)) for a in range(max(0, int(x) - 2), min(256, int(x) + 3)) if floor[b, a]] or [9])
edges = [(x, y, dx, dy) for y in range(3, 253) for x in range(3, 253) if floor[y, x] for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) if deep[y + dy, x + dx]]
rnd.shuffle(edges)
posts, old = [], [(o["x"] + .5, o["y"] + .5) for o in props if o["mesh"] == "SM_PM_Lantern"]
for x, y, dx, dy in edges:
    px, py = x + .5 + dx * 1.45, y + .5 + dy * 1.45
    if not deep[int(py), int(px)] or taken[int(py), int(px)] or free[int(py), int(px)] < 1 and dx + dy < 0 and rnd.random() < .6 or clearance(px, py) < .47:
        continue
    if all(math.hypot(px - a, py - b) > 12 for a, b in posts) and all(math.hypot(px - a, py - b) > 7 for a, b in old):
        posts.append((px, py))
lamps = [(x, y, 9.5, .95, WARM) for x, y in posts] + [(x, y, 6.5, .55, rgb("9ff0d8")) for x, y in old]
lamps += [(p["x"] + .5, p["y"] + .5, (8, 8, 15)[p["tier"]], (.12, .2, .30)[p["tier"]], (WARM + TEAL) / 2) for p in data["places"]]
lamps += [(data["spawn"][0] + .5, data["spawn"][1] + .5, 15, .32, WARM)] + [(data[k][0] + .5, data[k][1] + .5, 7, .5, TEAL) for k in ("gate", "exit")]
lamps += [(o["x"] + .5, o["y"] + .5, 11 if "Ware" in o["mesh"] else 17, .4, TEAL) for o in props if o["mesh"] in ("SM_PM_Warehouse", "SM_PM_Flagship")]
glows = np.zeros((257, 257, 3))
for x, y, r, k, c in lamps:
    glows += (np.clip(1 - np.hypot(I - x, J - y) / r, 0, 1) ** 1.35 * k)[..., None] * c
for y, x in np.argwhere(pool):
    glows += (np.exp(-np.hypot(I - x - .5, J - y - .5) / 1.0) * .10)[..., None] * TEAL
glows = np.minimum(glows, 1.2)
caustic = ndi.gaussian_filter(rng.random((257, 257)), 1.6)
caustic = np.clip((caustic - caustic.mean()) / caustic.std(), -1.5, 1.5)          # the sea lets the light through in patches
big = ndi.gaussian_filter(rng.random((257, 257)), 9)
big = (big - big.mean()) / big.std()
SUN = np.array((-.45, -.30, .84))


def at(grid, x, y):
    x, y = min(255.999, max(0, x)), min(255.999, max(0, y))
    i, j = int(x), int(y)
    u, v = x - i, y - j
    return (grid[j, i] * (1 - u) + grid[j, i + 1] * u) * (1 - v) + (grid[j + 1, i] * (1 - u) + grid[j + 1, i + 1] * u) * v


def lit(p, n=1.0):
    """Painted light at a place; it fades with the depth."""
    x, y, z = p
    d = min(1, max(0, -z / 1.85))
    cool = COOL * (.44 + .035 * at(caustic, x, y) + .03 * at(big, x, y)) * np.array((1 - .86 * d ** .6, 1 - .74 * d ** .6, 1 - .60 * d ** .6))
    return cool * n + at(glows, x, y) * (.60 * (1 - .55 * d)) * (.5 + .5 * n)


def piece(x, y):
    return D.at_chunk(min(255, max(0, x)), min(255, max(0, y)))


def face(pts, region, uv, tint, alpha=1.0, k=1.0, where=None, flat=None):
    """One cornered face with painted light; corners with the clock seen on the map (y down) are its upper side."""
    if any(p[2] > .18 for p in pts):                              # nothing hangs low over the way
        pts = [(p[0], p[1], .18) if .18 < p[2] < 2 and floor[min(255, max(0, int(p[1]))), min(255, max(0, int(p[0])))] else p for p in pts]
    a = np.array(pts, float)
    n = np.cross(a[1] - a[0], a[2] - a[0])
    n = n / (np.linalg.norm(n) + 1e-9)
    s = (.70 + .36 * float(n @ SUN)) if flat is None else flat
    tint = np.asarray(tint, float)
    tints = tint if tint.ndim == 2 else [tint] * len(pts)
    ks = k if hasattr(k, "__len__") else [k] * len(pts)
    cols = [tuple(np.clip((lit(p, s) if alpha == 1 else np.ones(3)) * t * q, 0, 1)) + (alpha,) for p, t, q in zip(pts, tints, ks)]
    m = where or a.mean(0)
    piece(m[0], m[1]).poly([tuple(map(float, p)) for p in pts], [spot(region, *q) for q in uv], cols)


def tube(rings, n, region, tint, alpha=1.0, cap=True, turn=0.0, wide=1.0, jitter=0.0, k=1.0):
    """A round body through rings (x, y, z, radius), from below to above."""
    R = []
    for x, y, z, r in rings:
        R.append([(x + r * math.cos(t) * (1 + rnd.uniform(-jitter, jitter)), y + r * math.sin(t) * (1 + rnd.uniform(-jitter, jitter)), z + (rnd.uniform(-jitter, jitter) * r * .5)) for t in (turn + i * math.tau / n for i in range(n))])
    c = rings[0]
    for A, B, a, b in zip(R, R[1:], rings, rings[1:]):
        h = min(3.8, max(.1, math.dist(a[:3], b[:3])))
        for i in range(n):
            j, u = (i + 1) % n, min(3.0, max(a[3], b[3]) * math.tau / n * wide)
            u0 = (i * u) % max(.01, (2 if isinstance(region, tuple) else 4) - u)
            pts, uv = [A[i], A[j], B[j], B[i]], [(u0, h), (u0 + u, h), (u0 + u, 0), (u0, 0)]
            if b[3] < .02:
                pts, uv = pts[:3], uv[:3]
            face(pts, region, uv, tint, alpha, k, c)
    if cap and rings[-1][3] > .02:
        r = min(.9, rings[-1][3])
        face(R[-1], region, [(1 + r * math.cos(i * math.tau / n), 1 + r * math.sin(i * math.tau / n)) for i in range(n)], np.asarray(tint) * 1.05, alpha, k, c)


def box(x, y, z, sx, sy, sz, region, tint, turn=0.0, tip=0.0, alpha=1.0):
    """A box on its foot; tip lifts its +x end."""
    c, s, ct, st = math.cos(turn), math.sin(turn), math.cos(tip), math.sin(tip)
    def p(a, b, h):
        u, v, w = a * sx / 2 * ct - h * sz * st, b * sy / 2, a * sx / 2 * st + h * sz * ct
        return (x + u * c - v * s, y + u * s + v * c, z + w)
    for q, w, h in (([p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)], sx, sy), ([p(-1, 1, 0), p(-1, -1, 0), p(-1, -1, 1), p(-1, 1, 1)], sy, sz), ([p(1, -1, 0), p(1, 1, 0), p(1, 1, 1), p(1, -1, 1)], sy, sz),
                    ([p(-1, -1, 0), p(1, -1, 0), p(1, -1, 1), p(-1, -1, 1)], sx, sz), ([p(1, 1, 0), p(-1, 1, 0), p(-1, 1, 1), p(1, 1, 1)], sx, sz)):
        w, h = min(3.9, w), min(3.9, h)
        face(q, region, [(0, h), (w, h), (w, 0), (0, 0)], tint, alpha, 1.0, (x, y))


# ---- ground --------------------------------------------------------------------------------------------------------------------------
TINT = {SAND: (1.0, 1.0, 1.0), REEF: (1.0, .98, 1.0), DECK: (1.12, 1.06, 1.0), DOCK: (1.08, 1.04, 1.0), IRON: (1.0, 1.0, 1.02), QUAY: (1.02, 1.02, 1.02), COBBLE: (1, 1, 1)}
KERB = {QUAY: "7a8a90", COBBLE: "6a7478", DOCK: "5a4c3c", DECK: "584028", IRON: "4c5258", REEF: None}


def ground():
    ao = .70 + .30 * np.clip(inC / 2.2, 0, 1)
    done = np.zeros((256, 256), bool)
    for y in range(0, 256, 2):
        for x in range(0, 256, 2):
            p = slice(y, y + 2), slice(x, x + 2)
            q = slice(y, y + 3), slice(x, x + 3)
            if inside[p].min() < 1.5:
                continue
            k = SAND if f_[q].max() < 0 else int(kind_[y, x]) if f_[q].min() > .3 and (kind_[q] == kind_[y, x]).all() else None
            if k is None:
                continue
            done[p] = True
            c, u, v = [(x, y), (x + 2, y), (x + 2, y + 2), (x, y + 2)], x % 4, y % 4
            face([(*a, 0.0) for a in c], k, [(u, v), (u + 2, v), (u + 2, v + 2), (u, v + 2)], TINT[k], k=[ao[b, a] * (1 - .2 * math.exp(f_[b, a] / .8) if k == SAND else 1) for a, b in c], flat=1.0)
    for y, x in np.argwhere(floor & ~done):
        x, y = int(x), int(y)
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        Q, g = [np.array(place(*a), float) for a in c], [f_[b, a] for a, b in c]
        k = int(np.bincount([kind_[b, a] for a, b in c], weights=[max(.01, 3 + t) for t in g]).argmax())
        band = [(-99, 0, SAND, None), (0, .28, PLAIN, KERB[k]), (.28, 99, k, None)] if KERB[k] else [(-99, 0, SAND, None), (0, 99, k, None)]
        for lo, hi, region, col in band:
            poly = [((0., 0.), g[0]), ((1., 0.), g[1]), ((1., 1.), g[2]), ((0., 1.), g[3])]
            for level, sign in ((lo, 1), (hi, -1)):               # cut along the soft line
                new = []
                for (p, a), (q, b) in zip(poly, poly[1:] + poly[:1]):
                    ina, inb = (a - level) * sign >= 0, (b - level) * sign >= 0
                    if ina:
                        new.append((p, a))
                    if ina != inb:
                        t = (level - a) / (b - a)
                        new.append(((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), level))
                poly = new
            if len(poly) < 3:
                continue
            pts = [Q[0] * (1 - u) * (1 - v) + Q[1] * u * (1 - v) + Q[2] * u * v + Q[3] * (1 - u) * v for (u, v), _ in poly]
            aos = [(ao[y, x] * (1 - u) * (1 - v) + ao[y, x + 1] * u * (1 - v) + ao[y + 1, x + 1] * u * v + ao[y + 1, x] * (1 - u) * v) * (1 - .2 * math.exp(min(0, w) / .8) if region == SAND else 1) for (u, v), w in poly]
            uv = [(1, 1)] * len(poly) if col else [(x % 4 + u, y % 4 + v) for (u, v), _ in poly]
            face([(*p, 0.0) for p in pts], region, uv, rgb(col) if col else TINT[region], k=aos, where=(x, y), flat=1.0)


def cliffs():
    """The edge of the ground: a kerb on a wall where it is paved, else rock that falls into the deep."""
    made = {}
    def profile(c, n):
        key = (c, tuple(np.round(n, 3)))
        if key not in made:
            i, j = c
            p, r = np.array(place(*c), float), random.Random(i * 1009 + j)
            k = int(kind_[j, i]) if f_[j, i] > 0 else SAND
            if isPool(i, j):
                row, k = [(0, 0), (.06, .07), (.22, .05), (.30, -.42)], ROCK
            elif k in (SAND, REEF):
                a, b = r.uniform(-.12, .2), r.uniform(-.2, .25)
                row = [(0, 0), (.14 + a * .3, .05), (.42 + a, -.38 + b * .5), (.80 + a + b, -1.0 + b), (1.5 + b, SEA - .1)]
            else:
                row = [(0, 0), (.0, .13), (.34, .13), (.40, -.12), (.52, SEA - .1)]
            made[key] = [(*(p + n * d), z) for d, z in row], k
        return made[key]
    for a, n in links.items():
        for b, m in n:
            if a > b:
                continue
            m = np.array(m, float)
            na, nb = normal.get(a, m), normal.get(b, m)
            (A, ka), (B, kb) = profile(a, na), profile(b, nb)
            if len(A) != len(B):
                q = min(len(A), len(B))
                A, B = A[:q - 1] + A[-1:], B[:q - 1] + B[-1:]
            t = np.array(place(*b)) - np.array(place(*a))
            if t[0] * -m[1] + t[1] * m[0] < 0:                     # from outside the wall runs to the right
                A, B = B, A
            k = ka if ka in (SAND, REEF, ROCK) else kb
            wall = {SAND: ROCK, REEF: ROCK, ROCK: ROCK, QUAY: WALL, COBBLE: WALL, DOCK: PILES, DECK: PILES, IRON: PLATE}[k]
            u, w = (a[0] + a[1]) % 3, 0.0
            for i in range(len(A) - 1):
                h = min(1.9, math.dist(A[i], A[i + 1]))
                w = 0 if w + h > 3.9 else w
                rim = i < 2 and len(A) == 5
                tint = np.array((1.1, 1.08, 1.05)) if not rim else rgb(KERB.get(k) or "9aa09c") * 1.12 if k not in (SAND, REEF) else np.array((1.15, 1.12, 1.05))
                face([B[i], A[i], A[i + 1], B[i + 1]], PLAIN if rim and k not in (SAND, REEF, ROCK) else (SAND if k == SAND and i == 0 else wall), [(u, w), (u + 1, w), (u + 1, w + h), (u, w + h)] if not (rim and k not in (SAND, REEF, ROCK)) else [(1, 1)] * 4, tint)
                w += h


bedZ = np.minimum(SEA + ndi.gaussian_filter(rng.random((257, 257)), 4) * 0, SEA) + .13 * wave * np.clip(outC / 3, 0, 1)


def seabed():
    G = bedZ[::4, ::4]
    fine = ndi.map_coordinates(G, np.meshgrid(np.arange(257) / 4, np.arange(257) / 4, indexing="ij"), order=1)
    def tint(x, y):
        d = at(outC, x, y)
        far = math.exp(-max(0, d - 1.0) / 5.5)
        return np.array((.28, .52, .66)) * (.30 + 1.5 * far) * (1 + .12 * at(big, x, y))
    for y in range(0, 256, 4):
        for x in range(0, 256, 4):
            b = slice(y, y + 4), slice(x, x + 4)
            if inside[b].min() > 2.5:
                continue
            s = 2 if out[b].min() < 6 else 4
            for v in range(y, y + 4, s):
                for u in range(x, x + 4, s):
                    if inside[v:v + s, u:u + s].min() > 2.5:
                        continue
                    c = [(u, v), (u + s, v), (u + s, v + s), (u, v + s)]
                    face([(*p, fine[p[1], p[0]]) for p in c], BED, [(u % 4, v % 4), (u % 4 + s, v % 4), (u % 4 + s, v % 4 + s), (u % 4, v % 4 + s)], [tint(*p) for p in c], flat=1.0)
    E = 40                                                        # and dark water past the border of the map
    for t in range(0, 256, 16):
        for q in ([(t, -E), (t + 16, -E), (t + 16, 0), (t, 0)], [(t, 256), (t + 16, 256), (t + 16, 256 + E), (t, 256 + E)], [(-E, t), (0, t), (0, t + 16), (-E, t + 16)], [(256, t), (256 + E, t), (256 + E, t + 16), (256, t + 16)]):
            face([(*p, SEA) for p in q], BED, [(0, 0), (4, 0), (4, 4), (0, 4)], np.array((.28, .52, .66)) * .3, flat=1.0)
    for a, b in ((-E, -E), (256, -E), (256, 256), (-E, 256)):
        face([(a, b, SEA), (a + E, b, SEA), (a + E, b + E, SEA), (a, b + E, SEA)], BED, [(0, 0), (4, 0), (4, 4), (0, 4)], np.array((.28, .52, .66)) * .3, flat=1.0)
    for y, x in np.argwhere(ndi.binary_dilation(pool, np.ones((3, 3))) & ~deep):          # tide pools: light water, also under their rim
        if pool[y, x]:
            c = [(x - .3, y - .3), (x + 1.3, y - .3), (x + 1.3, y + 1.3), (x - .3, y + 1.3)]
            z = -.30 - .004 * ((x % 2) + 2 * (y % 2))
            face([(*p, z) for p in c], POOL, [(x % 2, y % 2), (x % 2 + 1.6, y % 2), (x % 2 + 1.6, y % 2 + 1.6), (x % 2, y % 2 + 1.6)], (.62, .72, .78), flat=1.25)


# ---- what grows and lies on the edge ---------------------------------------------------------------------------------------------------
CORALS = [rgb(c) for c in ("f08a7c", "e87898", "f0b070", "a888e0", "58c8b8", "f4d890")]


def rock(x, y, z, r, h, n=6, tone=(1.05, 1.08, 1.12)):
    a, k = rnd.random() * 6, rnd.uniform(.9, 1.15)
    ox, oy = rnd.uniform(-.15, .15) * r, rnd.uniform(-.15, .15) * r
    tube([(x, y, z, r), (x + ox * .5, y + oy * .5, z + h * .62, r * .82), (x + ox, y + oy, z + h, r * .42)], n, ROCK, np.array(tone) * k, turn=a, jitter=.13)


def coral(x, y, z, s, kind=None):
    c, kind = CORALS[rnd.randrange(6)] * 1.25, kind or rnd.choice(("horn", "horn", "brain", "tubes", "table"))
    if kind == "horn":
        for i in range(5):
            a, o = i * 1.26 + rnd.random(), rnd.uniform(.25, .6) * s
            tube([(x, y, z, .11 * s), (x + math.cos(a) * o * .6, y + math.sin(a) * o * .6, z + .5 * s, .085 * s), (x + math.cos(a) * o, y + math.sin(a) * o, z + rnd.uniform(.8, 1.1) * s, .035 * s)], 3, CORAL, c, turn=a)
    elif kind == "brain":
        tube([(x, y, z, .46 * s), (x, y, z + .28 * s, .50 * s), (x, y, z + .52 * s, .26 * s)], 7, CORAL, c, turn=rnd.random())
    elif kind == "tubes":
        for i in range(3):
            a, h = i * 2.1 + rnd.random(), rnd.uniform(.5, 1.0) * s
            u, v = x + math.cos(a) * .2 * s, y + math.sin(a) * .2 * s
            tube([(u, v, z, .10 * s), (u + math.cos(a) * .1 * s, v + math.sin(a) * .1 * s, z + h, .17 * s)], 5, CORAL, c, cap=False)
            t = [(u + math.cos(a) * .1 * s + .15 * s * math.cos(q * 1.257), v + math.sin(a) * .1 * s + .15 * s * math.sin(q * 1.257), z + h - .03) for q in range(5)]
            face(t, PLAIN, [(1, 1)] * 5, c * .35, where=(x, y))
    else:
        for i, (h, r) in enumerate(((.45, .55), (.75, .38))):
            tube([(x + i * .1, y, z + (0 if not i else h - .3) * s, .12 * s), (x + i * .1, y, z + h * s, .10 * s), (x + i * .1, y, z + (h + .02) * s, r * s), (x + i * .1, y, z + (h + .1) * s, r * s)], 7, CORAL, c)


def kelp(x, y, z, h, n=3):
    for i in range(n):
        a, b = rnd.random() * math.tau, rnd.random() * math.tau
        w, l = np.array((math.cos(a), math.sin(a))) * .13, np.array((math.cos(b), math.sin(b))) * h * .22
        p = np.array((x, y)) + np.array((math.cos(b), math.sin(b))) * .22
        hh, col = h * rnd.uniform(.7, 1.0), rgb(rnd.choice(("5cae70", "7cb858", "3f9a80"))) * 1.2
        rows = [(p + l * t * t + w * .5 * math.sin(t * 5 + i), z + hh * t, 1 - .75 * t) for t in (0, .4, .75, 1)]
        for (p0, z0, k0), (p1, z1, k1) in zip(rows, rows[1:]):
            q = [(*(p0 - w * k0), z0), (*(p0 + w * k0), z0), (*(p1 + w * k1), z1), (*(p1 - w * k1), z1)]
            for e in (q, q[::-1]):
                face(e, PLAIN, [(1, 1)] * 4, col, where=(x, y), flat=.95)


def timber(x, y, z, h):
    a = rnd.random() * math.tau
    if h < .9 or rnd.random() < .35:
        box(x, y, z + .1, rnd.uniform(1.4, 2.6), .28, .2, BEAM, (1.15, 1.1, 1.0), a, rnd.uniform(.05, .3))
    else:
        l = rnd.uniform(.05, .28)
        tube([(x, y, z, .20), (x + math.cos(a) * l * h, y + math.sin(a) * l * h, z + h, .15)], 5, PILES, (1.2, 1.12, 1.0))


def lamp(x, y):
    d = math.atan2(*(np.array(near_floor(x, y))[::-1] - (y, x)))
    clear = lambda t: not any(floor[int(y + math.sin(t) * q + o), int(x + math.cos(t) * q + e)] for q in (.4, .6) for o in (-.22, .22) for e in (-.22, .22))
    d = next((t for t in (d, d + .8, d - .8, d + 1.6, d - 1.6, d + 2.4, d - 2.4) if clear(t)), d + math.pi)          # its light never hangs over the way
    ux, uy = math.cos(d), math.sin(d)
    tube([(x, y, SEA, .17), (x, y, 2.45, .12)], 6, PILES, (1.25, 1.12, 1.0))
    box(x + ux * .1, y + uy * .1, 2.25, .75, .10, .10, BEAM, (1.2, 1.1, 1), d)
    u, v = x + ux * .38, y + uy * .38
    tube([(u, v, 1.62, .10), (u, v, 1.68, .22), (u, v, 1.72, .17)], 6, METAL, (1.5, 1.4, 1.2))
    tube([(u, v, 1.72, .17), (u, v, 2.06, .20)], 6, PLAIN, rgb("ffc878"), .0, cap=False)
    tube([(u, v, 2.06, .27), (u, v, 2.24, .03)], 6, METAL, (1.5, 1.4, 1.2))


idx = ndi.distance_transform_edt(~floor, return_distances=False, return_indices=True)
near_floor = lambda x, y: (idx[1][int(y), int(x)] + .5, idx[0][int(y), int(x)] + .5)
bed_at = lambda x, y: at(bedZ, x, y)
tally = {}


def ribs(x, y, a, s):
    """What is left of a small ship: ribs on a keel."""
    ux, uy = math.cos(a), math.sin(a)
    box(x, y, SEA + .05, 7.5 * s, .35, .35, BEAM, (1.1, 1.0, .95), a)
    for i in range(6):
        t = (i - 2.5) * 1.25 * s
        w = s * (1.9 - .16 * (i - 2.5) ** 2)
        for q in (-1, 1):
            if rnd.random() < .22:
                continue
            row = [(x + ux * t - uy * q * w * r, y + uy * t + ux * q * w * r, SEA + .2 + h * s, .13) for r, h in ((.05, 0), (.65, .35), (1.0, 1.2), (.95, 2.3 * rnd.uniform(.7, 1)))]
            tube(row, 4, BEAM, (1.15, 1.05, .95))


def decorate():
    busy = taken.copy()
    for x, y in posts:
        lamp(x, y)
        busy[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2] = True
    high = lambda x, y: max(.10, min(2.6, (free[int(y), int(x)] - 1.2) * .42))          # how far above the ground a thing may reach here
    add = lambda k: tally.__setitem__(k, tally.get(k, 0) + 1)
    def room(x, y, r):
        a, b, c, d = int(y - r), int(y + r) + 1, int(x - r), int(x + r) + 1
        return a > 1 and c > 1 and b < 255 and d < 255 and deep[a:b, c:d].all() and not busy[a:b, c:d].any()
    # wrecks and reef stacks in the wide deep
    order = [(x + .5, y + .5) for y, x in np.argwhere(deep & (out > 4) & (out < 15))]
    rnd.shuffle(order)
    n = 0
    for x, y in order:
        if n < 14 and free[int(y), int(x)] > 7 and room(x, y, 4.2) and out[int(y), int(x)] < 9:
            ribs(x, y, rnd.random() * 3, rnd.uniform(.85, 1.1))
            busy[int(y) - 11:int(y) + 12, int(x) - 11:int(x) + 12] |= False
            busy[int(y) - 4:int(y) + 5, int(x) - 4:int(x) + 5] = True
            n += 1
            add("wrecks")
    last = []
    for x, y in order:
        if room(x, y, 2.0) and all(math.hypot(x - a, y - b) > 5 + 5 * abs(at(wave, a, b)) for a, b in last) and len(last) < 95:
            last.append((x, y))
            top, z = high(x, y), SEA - .1
            big_ = rnd.random() < .45 and top > .9                # a few stand high, most are low humps that carry coral
            h = 1.75 + (top * rnd.uniform(.6, .95) if big_ else rnd.uniform(-.75, min(.5, top)))
            a, blue = rnd.random() * math.tau, np.array((.66, .84, .98))
            r = rnd.uniform(1.5, 2.1)
            tube([(x, y, z, r), (x + .1, y, z + h * .55, r * .86), (x + rnd.uniform(-.2, .2), y, z + h * .92, r * .66), (x, y, z + h, r * .5)], 8, ROCK, blue, turn=a, jitter=.16)
            for q in range(rnd.randint(1, 3)):
                b = a + 1.6 * q + rnd.random()
                rock(x + math.cos(b) * r * 1.05, y + math.sin(b) * r * 1.05, z, rnd.uniform(.7, 1.2), h * rnd.uniform(.4, .8), 6, blue)
            for q in range(3):
                b, o = q * 2.1 + rnd.random(), r * .42
                coral(x + math.cos(b) * o, y + math.sin(b) * o, z + h * .9, rnd.uniform(.6, 1.1) if top > .9 else .45, rnd.choice(("horn", "brain", "table", "brain")))
            kelp(x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2, z, min(2.0 + top, 2.4))
            busy[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3] = True
            add("stacks")
    # the edge itself
    mine = []
    for x, y, dx, dy in edges:
        o = rnd.uniform(1.0, 1.9)
        px, py = x + .5 + dx * o + (dy != 0) * rnd.uniform(-.4, .4), y + .5 + dy * o + (dx != 0) * rnd.uniform(-.4, .4)
        if not (1 < px < 255 and 1 < py < 255) or not deep[int(py), int(px)] or busy[int(py), int(px)] or any(math.hypot(px - a, py - b) < 2.2 for a, b in mine):
            continue
        if clearance(px, py) < .45:
            continue
        mine.append((px, py))
        k = int(kind_[y, x]) if f_[y, x] > 0 else SAND
        z, top, w = bed_at(px, py) - .1, high(px, py), rnd.random()
        if clearance(px, py) < .8:
            top = .05
        if k in (SAND, REEF, COBBLE):
            if w < .42:
                r = rnd.uniform(.5, .95)
                rock(px, py, z, r, min(1.9 + top, rnd.uniform(1.0, 2.4)))
                if rnd.random() < (.75 if k == REEF else .35):
                    coral(px + dx * .7, py + dy * .7, z + .5, rnd.uniform(.9, 1.3))
            elif w < (.82 if k == REEF else .66):
                coral(px, py, z + .1, min(1.7 + top * .8, rnd.uniform(1.4, 2.1)))
            elif w < .88:
                kelp(px, py, z, min(1.95 + top, rnd.uniform(1.6, 2.6)))
            else:
                timber(px, py, z, 1.8 + top * .6)
        else:
            if w < .40:
                timber(px, py, z, min(1.9 + top, rnd.uniform(1.3, 2.7)))
            elif w < .62:
                kelp(px, py, z, min(1.95 + top, rnd.uniform(1.6, 2.5)))
            elif w < .84:
                rock(px, py, z, rnd.uniform(.45, .8), rnd.uniform(.7, 1.7))
            else:
                coral(px, py, z + .1, rnd.uniform(1.0, 1.6))
        add("on the edge")
    # the small holes: tide pools with stones on the rim, rubble or cargo where no post of the props stands
    lab, m = ndi.label(pool)
    for i in range(1, m + 1):
        ys, xs = np.where(lab == i)
        if taken[ys, xs].any():
            add("pools with posts")
            free_tiles = [(x, y) for x, y in zip(xs, ys) if not taken[y, x]]
        else:
            free_tiles = list(zip(xs, ys))
            add("pools")
        for q, (x, y) in enumerate(free_tiles):
            cx, cy = x + .5, y + .5
            w = rnd.random()
            if q % 2 and len(free_tiles) > 2:
                if w < .5:
                    coral(cx, cy, -.4, .7)
            elif w < .3 and kind_[y, x] != REEF and f_[y, x] > 0:
                box(cx, cy, -.35, .74, .74, .74, BEAM, (1.3, 1.15, 1.0), rnd.random())
                if rnd.random() < .5:
                    box(cx, cy, .39, .5, .5, .5, BEAM, (1.35, 1.2, 1.0), rnd.random())
            elif w < .75:
                rock(cx, cy, -.4, .42, rnd.uniform(.7, 1.05)), rock(cx + .22, cy - .2, -.4, .24, .55, 5)
            else:
                coral(cx, cy, -.35, .8)


# ---- signs in the ground -----------------------------------------------------------------------------------------------------------------
def signs():
    def draw(x, y, k, tone, dark, art):
        x, y = x + .5, y + .5
        def poly(points, z=.022, col=None):
            a = [(x + k * (u - v) * .7071, y + k * (u + v) * .7071, z) for u, v in points]          # up in the picture is away from the camera
            if np.cross(np.subtract(a[1], a[0])[:2], np.subtract(a[2], a[0])[:2]) < 0:
                a = a[::-1]
            piece(x, y).poly(a, [spot(PLAIN, 1, 1)] * len(a), [tuple(col if col is not None else tone) + ((.55,) if col is None else (1.0,))] * len(a))
        def ring(r0, r1, z=.022, col=None, a0=0., a1=math.tau, n=40, cx=0., cy=0.):
            for i in range(n):
                a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                p = lambda r, t: (cx + r * math.cos(t), cy + r * math.sin(t))
                poly([p(r0, a), p(r1, a), p(r1, b), p(r0, b)] if r0 > .01 else [(cx, cy), p(r1, a), p(r1, b)], z, col)
        bar = lambda p, q, w=.16: poly([(p[0] + (q[1] - p[1]) / math.dist(p, q) * w, p[1] - (q[0] - p[0]) / math.dist(p, q) * w), (q[0] + (q[1] - p[1]) / math.dist(p, q) * w, q[1] - (q[0] - p[0]) / math.dist(p, q) * w),
                                                   (q[0] - (q[1] - p[1]) / math.dist(p, q) * w, q[1] + (q[0] - p[0]) / math.dist(p, q) * w), (p[0] - (q[1] - p[1]) / math.dist(p, q) * w, p[1] + (q[0] - p[0]) / math.dist(p, q) * w)])
        ring(0, 5.6, .012, dark), ring(5.25, 5.6), ring(4.8, 4.92)
        art(poly, ring, bar)
    # in the drawings: first number away from the camera, second to the right
    def compass(poly, ring, bar):
        for i in range(8):
            a, r = i * math.pi / 4, 4.4 if i % 2 == 0 else 2.6
            p = lambda t, q: (q * math.cos(t), q * math.sin(t))
            poly([p(a, r), p(a + .39, 1.0), (0, 0)])
            poly([p(a, r), (0, 0), p(a - .39, 1.0)], col=rgb("6f7a70") * .5)
        ring(3.0, 3.12)
    def scales(poly, ring, bar):
        bar((-3.2, 0), (3.4, 0)), bar((2.4, -2.9), (2.4, 2.9)), bar((-3.2, -1.5), (-3.2, 1.5), .24), ring(0, .5, cx=3.4, n=14)
        for s in (-1, 1):
            bar((2.4, 2.9 * s), (-.4, 1.7 * s), .06), bar((2.4, 2.9 * s), (-.4, 4.1 * s), .06), ring(0, 1.35, a0=math.pi / 2, a1=math.pi * 1.5, n=12, cx=-.4, cy=2.9 * s)
    def shell(poly, ring, bar):
        n = 58
        f = lambda t: .35 * math.exp(t * .155)
        for i in range(n):
            a, b = i * .285, (i + 1) * .285
            p = lambda q, t: (q * math.cos(t) - .3, q * math.sin(t))
            poly([p(f(a) * .74, a), p(f(a), a), p(f(b), b), p(f(b) * .74, b)])
    def tail(poly, ring, bar):                                    # the wooden woman: a mermaid's tail over waves
        for s in (-1, 1):
            for q in (((.7, 0), (1.5, .8 * s), (3.9, 3.0 * s)), ((.7, 0), (3.9, 3.0 * s), (3.1, 1.2 * s)), ((.7, 0), (3.1, 1.2 * s), (2.1, 0))):
                poly(q)
        poly([(.9, -.45), (.9, .45), (-2.0, .95), (-2.0, -.95)])
        for r in (-2.3, -3.1):
            for i in range(12):
                a, b = -3.0 + i * .5, -2.5 + i * .5
                w = lambda t: r + .28 * math.sin(t * math.pi)
                poly([(w(a), a), (w(b), b), (w(b) - .3, b), (w(a) - .3, a)])
    def anchor(poly, ring, bar):
        ring(.45, .85, cx=3.3, n=20), bar((2.6, 0), (-3.2, 0), .28), bar((1.7, -1.8), (1.7, 1.8), .22), ring(2.9, 3.5, a0=math.radians(108), a1=math.radians(252), n=22, cx=-.1)
        for s in (-1, 1):
            poly([(-.1 + 3.2 * math.cos(math.radians(104)) + 1.0, s * 3.2 * math.sin(math.radians(104))), (-1.5, s * 2.1), (-1.3, s * 4.2)])
    wood, stone = rgb("3c3024") * .55, rgb("33434c") * .6
    warm, teal = WARM * .50, TEAL * .50
    draw(*data["spawn"], .80, warm, stone, compass)
    for p in data["places"]:
        if p["tier"] == 2:
            draw(p["x"], p["y"], *dict(customs_judge=(1.05, warm, stone, scales), old_barnacle=(1.05, teal, stone, shell), the_figurehead=(1.05, teal, wood, tail), captain_dreadtide=(1.3, warm, wood, anchor))[p["mob"]])


def litter():
    """Flat things on the ground, lower than 6 cm: starfish, shells, a lost board."""
    keep = [(p["x"], p["y"], 8 if p["tier"] == 2 else 2) for p in data["places"]] + [(*data["spawn"], 6), (*data["gate"], 3), (*data["exit"], 3)]
    spots = [(x + .5, y + .5) for y, x in np.argwhere(inside > 1.8)]
    rnd.shuffle(spots)
    got = []
    for x, y in spots:
        if len(got) >= 330 or any(math.hypot(x - a, y - b) < r for a, b, r in keep) or any(math.hypot(x - a, y - b) < 5 for a, b in got):
            continue
        got.append((x, y))
        sand, a = f_[int(y), int(x)] < 0, rnd.random() * math.tau
        if rnd.random() < (.7 if sand else .25):
            c, r = rgb(rnd.choice(("e88a64", "e0708c", "f0c080"))) * 1.25, rnd.uniform(.22, .34)
            for i in range(5):
                t = a + i * math.tau / 5
                p = lambda q, u: (x + q * r * math.cos(u), y + q * r * math.sin(u), .03 if q < .9 else .015)
                face([(x, y, .055), p(.42, t - .62), p(1, t), p(.42, t + .62)], CORAL, [(1, 1), (1.2, 1), (1.2, 1.2), (1, 1.2)], c, where=(x, y), flat=1.05)
        else:
            box(x, y, .0, rnd.uniform(.9, 1.6), .22, .05, BEAM, (1.25, 1.15, 1.05), a)


def check(verts):
    """Every walkable tile has flat ground at height 0 under it; nothing on it is taller than 20 cm."""
    T = verts.reshape(-1, 3, 3)
    flat = T[(abs(T[:, :, 2]) < 1e-6).all(1)][:, :, :2]
    pts = [(.5, .5), (.2, .2), (.8, .2), (.8, .8), (.2, .8)]
    seen = np.zeros((256, 256, 5), bool)
    top = np.full((256, 256), -9.0)
    side = lambda a, b, x, y: (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
    def cover(t, x, y):
        s = [side(t[i], t[(i + 1) % 3], x, y) for i in range(3)]
        return min(s) >= -1e-6 or max(s) <= 1e-6
    for t in flat:
        x0, y0, x1, y1 = *t.min(0), *t.max(0)
        for y in range(max(0, int(y0)), min(255, int(y1)) + 1):
            for x in range(max(0, int(x0)), min(255, int(x1)) + 1):
                for i, (u, v) in enumerate(pts):
                    if not seen[y, x, i] and cover(t, x + u, y + v):
                        seen[y, x, i] = True
    for t in T[T[:, :, 2].max(1) > .02]:                          # tops over the inner part of a tile, along the edges and the middle of each face
        for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33)):
            p = np.dot(w, t)
            x, y = int(p[0]), int(p[1])
            if 0 <= x < 256 and 0 <= y < 256 and .1 < p[0] - x < .9 and .1 < p[1] - y < .9:
                top[y, x] = max(top[y, x], p[2])
    bad = floor & ~seen[:, :, 0]
    print("CHECK walkable tiles", int(floor.sum()), "| middle without ground:", int(bad.sum()), "| of the four points near the corners missing:", int((~seen[floor][:, 1:]).sum()), "of", 4 * int(floor.sum()))
    tall = floor & (top > .20)
    print("CHECK walkable tiles with something over 20 cm:", int(tall.sum()), [(int(x), int(y), round(float(top[y, x]), 2)) for y, x in np.argwhere(tall)][:12])
    print("CHECK blocked tiles whose middle is covered by ground:", int((~floor & seen[:, :, 0]).sum()))


def main():
    picture()
    n = lambda: sum(len(m.v) for m in D.chunks.values()) // 3
    last = 0
    for part in (ground, cliffs, seabed, signs, litter, decorate):
        part()
        print("%-9s %6d triangles" % (part.__name__, n() - last))
        last = n()
    save, whole = {}, []
    for (a, b), m in sorted(D.chunks.items()):
        v = np.array(m.v, np.float64)
        whole.append(v)
        assert np.isfinite(v).all()
        save[f"{a}_{b}|v"], save[f"{a}_{b}|uv"], save[f"{a}_{b}|c"] = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1).astype(np.float32), np.array(m.uv, np.float32), np.array(m.c, np.float32)
    np.savez_compressed(os.path.join(DIR, "watercity2_level.npz"), **save)
    sizes = sorted(len(v) // 3 for v in whole)
    print(len(whole), "pieces,", sum(sizes), "triangles, middle", sizes[len(sizes) // 2], "largest", sizes[-1], "| lamps", len(posts), tally)
    check(np.concatenate(whole))


if __name__ == "__main__":
    main()
