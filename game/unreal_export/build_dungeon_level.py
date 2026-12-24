"""The 3D level of The Under-Labyrinth, from its walk map: one light model per 32 m, all with one painted picture.

1. python game/unreal_export/build_dungeon_level.py      picture, models as numbers (dungeon_level.npz), layout
2. blender -b --python game/unreal_export/export_dungeon_level.py      the FBX files and a preview
3. import_dungeon_level.py in the open editor

The camera always looks to +x +y (yaw 45). So rock in front of a room is low and rises to the room behind it: nothing hides the floor.
The light of torches and crystals is painted into the corners' colours: no lamps in the level. Alpha: 1 plain, 0 glows.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "maps", "dungeon")
rnd, rng = random.Random(5), np.random.default_rng(5)
rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
# 0 Caverns, 1 Crypts, 2 Styx, 3 Maze, 4 Forges, 5 Sanctum, 6 camp
FLOOR = [rgb(c) for c in ("5c7fa6", "b0a482", "4f8078", "9a7048", "70463a", "5e4c84", "a08454")]
LIGHT = [rgb(c) for c in ("8fe6ff", "ffdf9c", "6dffd2", "ffb060", "ff7420", "b880ff", "ffb050")]
HIGH = [3.4, 3.0, 2.7, 3.2, 3.3, 3.5, 2.6]
KIND = dict(crystal_satyr=0, scarab_matriarch=0, labyrinth_scarab=1, crypt_captain=1, cerberon=1, drowned_oarsman=2, lantern_ferryman=2,
            minotaur_slave=3, chainbreaker=3, gear_gorgon=3, bronze_hoplite=4, clockwork_centurion=4, furnace_cyclops=4, labyrinth_overseer=4,
            maze_spectre=5, gear_hound=5, oracle_of_hades=5, talos=5)
AREAS = ["Crystal Caverns", "Colonnade Crypts", "Styx Passage", "Tartarus Maze", "Forges of Hephaestus", "Hades Sanctum"]
PLANK, PLAIN, FLUTE, CLOTH, METAL, ROCK = 14, (15, 0), (15, 1), (15, 2), (15, 3), 7
CELL, PAD, SIDE = 480, 16, 2048          # a surface is 4 x 4 m, repeated 16 pixels past its edge


# ---- the picture -----------------------------------------------------------------------------------------------------
def soft(size, seed):
    n = ndi.gaussian_filter(np.random.default_rng(seed).random((CELL, CELL)), size, mode="wrap")
    return (n - n.mean()) / n.std()


Y, X = np.mgrid[0:CELL, 0:CELL] / (CELL / 4.0)          # metres


def blocks(wide, high, shift, seed, seam=.035, bevel=.05):
    """Stones in rows: their tone, and the dark joint with a lit upper edge."""
    row = np.floor(Y / high).astype(int)
    x = (X + row * shift) % 4
    col = np.floor(x / wide).astype(int)
    tone = np.random.default_rng(seed).random((64, 64))[row % 64, col % 64] - .5
    a, b = x % wide, Y % high
    d = np.minimum(np.minimum(a, wide - a), np.minimum(b, high - b))
    lit = (np.minimum(a, b) < seam + bevel) & (d >= seam)
    dark = (np.minimum(wide - a, high - b) < seam + bevel) & (d >= seam)
    return 1 + tone * .22 + lit * .16 - dark * .16, d < seam


def surface(color, shade, joint=None, grain=.05, seed=0, joint_k=.45):
    s = shade * (1 + soft(1.2, seed + 50) * grain + soft(14, seed + 51) * .05)
    out = np.asarray(color)[None, None] * s[..., None]
    if joint is not None:
        out = np.where(joint[..., None], out * joint_k, out)
    return out


def picture():
    c = [None] * 16
    n, m = soft(9, 1), soft(28, 2)
    pebbles = np.clip(soft(3.2, 3) - 1.1, 0, 1)
    c[0] = surface(FLOOR[0], 1 + n * .06 + m * .05 + pebbles * .22, abs(n + m * .5) < .035, seed=1, joint_k=.72)
    t, j = blocks(1, 1, 0, 4)
    c[1] = surface(FLOOR[1], t, j | ((abs(soft(16, 5)) < .03) & (soft(30, 6) > .6)), seed=2)
    t, j = blocks(1, .8, .5, 7)
    moss = np.clip(soft(12, 8) - .5, 0, 1)[..., None]
    c[2] = surface(FLOOR[2], t, j, seed=3) * (1 - moss * .5) + rgb("3f7a4e") * moss * .5
    t, j = blocks(1, .5, .5, 9)
    c[3] = surface(FLOOR[3], t, j, seed=4)
    t, j = blocks(2, 2, 0, 10, .05, .06)
    a, b = X % 2, Y % 2
    rivet = (abs(abs(a - 1) - .82) < .05) & (abs(abs(b - 1) - .82) < .05)
    grate = (X > 2.3) & (X < 3.7) & (Y > .3) & (Y < 1.7) & (((X - 2.3) % .28) < .12)
    c[4] = surface(FLOOR[4], t + rivet * .5, j | grate, grain=.07, seed=5)
    p, q = (X + Y) % 1.0, (X - Y) % 1.0
    d = np.minimum(np.minimum(p, 1 - p), np.minimum(q, 1 - q))
    even = (np.floor(X + Y) + np.floor(X - Y)) % 2
    vein = abs(soft(18, 11) + soft(5, 12) * .25) < .05
    c[5] = surface(FLOOR[5], .9 + even * .22 + vein * .3, d < .03, grain=.03, seed=6)
    c[6] = surface(FLOOR[6], 1 + n * .05 + m * .05 + pebbles * .18, seed=7)
    crack = abs(soft(13, 13)) < .05
    c[7] = surface((.56, .56, .60), 1 + soft(7, 14) * .10 + soft(22, 15) * .10, crack, seed=8, joint_k=.7)
    stone = [f * .6 + rgb("8d8c90") * .42 for f in FLOOR]
    tall = ndi.gaussian_filter(np.random.default_rng(16).random((CELL, CELL)), (26, 7), mode="wrap")
    tall = (tall - tall.mean()) / tall.std()
    c[8] = surface(stone[0], 1 + tall * .16 + soft(5, 17) * .05, abs(tall) < .05, seed=9, joint_k=.62)
    for k, (w, h, s, x) in enumerate(((1, .5, .5, 0), (.8, .4, .4, 0), (1, .5, .5, 0), (.8, .5, .4, 0), (2, 1, 1, 0))):
        t, j = blocks(w, h, s, 20 + k)
        c[9 + k] = surface(stone[1 + k], t, j, seed=10 + k)
    c[10] = c[10] * (1 - np.clip(soft(15, 30) - .6, 0, 1)[..., None] * .5) + rgb("2f6a46") * np.clip(soft(15, 30) - .6, 0, 1)[..., None] * .5
    band = (Y % 2 > 1.72)
    c[12] = np.where(band[..., None], surface(rgb("8a5c34"), 1 + ((X % .5 < .1) & (Y % 2 > 1.81) & (Y % 2 < 1.91)) * .7, seed=31), c[12])
    gold = (Y % 2 > 1.86)
    c[13] = np.where(gold[..., None], surface(rgb("b08a3e"), 1 + 0 * X, seed=32), c[13])
    t, j = blocks(4, 1 / 3, 1.7, 33, .025, .03)
    c[14] = surface(rgb("7c5836"), t + np.sin(X * 3 + soft(20, 34) * 2) * .05, j, seed=33)
    fine = np.ones((CELL, CELL, 3)) * .92
    h = CELL // 2
    flute = .78 + .22 * abs(np.sin(X[:h, h:] * math.pi / .25))
    fine[:h, h:] = rgb("d9cfb0") * flute[..., None]
    fine[h:, :h] = np.where(((X[h:, :h] % 1) < .5)[..., None], rgb("d9c08c"), rgb("b4553c")) * (1 + soft(10, 35)[h:, :h, None] * .05)
    t, j = blocks(1, 1, 0, 36, .03, .05)
    fine[h:, h:] = surface(rgb("a8763c"), t, j, grain=.08, seed=34)[h:, h:]
    c[15] = fine
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap" if i != 15 else "edge")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "dungeon_surfaces.png"))


def spot(region, u, v):
    """Picture place of a point u to the right and v down, in metres (0 to 4; 0 to 2 for the quarters of the last one)."""
    if isinstance(region, tuple):
        region, k = region
        u, v = .06 + np.clip(u, 0, 2) * .94 + (k % 2) * 2, .06 + np.clip(v, 0, 2) * .94 + (k // 2) * 2
    return ((region % 4) * 512 + PAD + u * CELL / 4) / SIDE, 1 - ((region // 4) * 512 + PAD + v * CELL / 4) / SIDE


# ---- the shape ---------------------------------------------------------------------------------------------------------
class Mesh:
    def __init__(self):
        self.v, self.uv, self.c = [], [], []          # three corners a triangle

    def poly(self, pts, uvs, cols):
        for k in range(1, len(pts) - 1):
            for i in (0, k, k + 1):
                self.v.append(pts[i])
                self.uv.append(uvs[i])
                self.c.append(cols[i])


chunks = {}
DIM = .50          # painted light of plain things; what glows keeps its colour


def at_chunk(x, y):
    return chunks.setdefault((int(x) // 32, int(y) // 32), Mesh())


def prism(x, y, rings, n, region, color, alpha=1.0, turn=0.0, lean=(0, 0), low=.6, cap=True):
    """A round or cornered body from rings (height, radius). All sides: the player can turn the camera."""
    m = at_chunk(x, y)
    base = rings[0][0]
    color = np.asarray(color) * (DIM if alpha == 1 else 1)
    ring = lambda z, r: [(x + lean[0] * (z - base) + r * math.cos(turn + i * 2 * math.pi / n), y + lean[1] * (z - base) + r * math.sin(turn + i * 2 * math.pi / n), z) for i in range(n)]
    for (z0, r0), (z1, r1) in zip(rings, rings[1:]):
        a, b = ring(z0, r0), ring(z1, r1)
        for i in range(n):
            j, mid = (i + 1) % n, turn + (i + .5) * 2 * math.pi / n
            side = .74 + .26 * math.cos(mid - math.radians(205))          # painted light from the left of the picture
            k0, k1 = low if z0 == base else .95, 1.0
            col = lambda k: tuple(np.clip(color * k * side, 0, 1)) + (alpha,)
            wide = 2 * math.pi * max(r0, r1) / n
            u = (i * wide) % 1.0
            pts, uvs, cols = [a[i], a[j], b[j], b[i]], [spot(region, u, 1.6), spot(region, u + wide, 1.6), spot(region, u + wide, .2), spot(region, u, .2)], [col(k0), col(k0), col(k1), col(k1)]
            if r1 < .01:
                pts, uvs, cols = pts[:3], uvs[:3], cols[:3]
            elif r0 < .01:
                pts, uvs, cols = [pts[0], pts[2], pts[3]], [uvs[0], uvs[2], uvs[3]], [cols[0], cols[2], cols[3]]
            m.poly(pts, uvs, cols)
    if cap and rings[-1][1] > .01:
        top = ring(*rings[-1])
        m.poly(top, [spot(region, 1 + .5 * math.cos(i), 1 + .5 * math.sin(i)) for i in range(n)], [tuple(np.clip(color * 1.1, 0, 1)) + (alpha,)] * n)


def slab(x, y, z, sx, sy, sz, region, color, turn=0.0, alpha=1.0):
    """A box; x y is the middle of its foot."""
    m = at_chunk(x, y)
    color = np.asarray(color) * (DIM if alpha == 1 else 1)
    c, s = math.cos(turn), math.sin(turn)
    p = lambda a, b, h: (x + (a * c - b * s) * sx / 2, y + (a * s + b * c) * sy / 2, z + h * sz)
    faces = [([p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)], 1.08, sx, sy)]
    for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        t = (-b, a)
        k = .86 if a * c - b * s < b * c + a * s else .68
        faces.append(([p(a - t[0], b - t[1], 0), p(a + t[0], b + t[1], 0), p(a + t[0], b + t[1], 1), p(a - t[0], b - t[1], 1)], k, sx if a == 0 else sy, sz))
    for pts, k, w, h in faces:
        col = tuple(np.clip(color * k, 0, 1)) + (alpha,)
        m.poly(pts, [spot(region, 0, min(h, 1.9)), spot(region, min(w, 1.9), min(h, 1.9)), spot(region, min(w, 1.9), 0), spot(region, 0, 0)], [col] * 4)


def main():
    picture()
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)          # [y][x]
    data = json.load(open(os.path.join(DIR, "places.json")))
    places = data["places"]
    walk, camp, low = (att & 4) == 0, (att & 1) > 0, (att & 8) > 0
    yy, xx = np.mgrid[0:256, 0:256]

    # small blocked islands are pillars, tents and the fire: floor with a thing on it
    islands, count = ndi.label(~walk & ~low)
    floor, pillars = walk.copy(), []
    for i in range(1, count + 1):
        ys, xs = np.where(islands == i)
        if len(ys) <= 25:
            floor[ys, xs] = True
            pillars.append((xs.mean(), ys.mean(), len(ys)))

    near = np.array([AREAS.index(a["area"]) for a in data["areas"]])[np.stack([np.hypot(xx - a["x"], yy - a["y"]) for a in data["areas"]]).argmin(0)]
    tunnel = (att & 32) > 0
    near[ndi.binary_dilation((att & 128) > 0, iterations=3)] = 4          # a lava pool and its walls belong to the Forges
    hall = np.hypot(xx - data["camp"][0], yy - data["camp"][1])
    near[hall < 24] = 6

    styx = low & (near != 4)
    bridge = (att & 64) > 0
    river = styx | bridge
    liquid = ndi.binary_dilation(low, np.ones((3, 3))) & ~floor
    out = ndi.distance_transform_edt(~(floor | liquid))
    rock = (out > 0) & (out <= 5.5)

    # corners: (i, j) lies between the tiles i-1 and i
    F = np.pad(floor, 1)
    seen = np.pad(floor | liquid, 1)
    corner_d = ndi.distance_transform_edt(np.pad(~(floor), 1))
    N = np.pad(near, 1, mode="edge")
    corner_near = N[1:, 1:]
    wave = ndi.gaussian_filter(rng.random((257, 257)), 1.3)
    wave = (wave - wave.mean()) / wave.std()
    height = np.zeros((257, 257))
    for j in range(257):
        for i in range(257):
            if not (F[j, i] and F[j + 1, i] and F[j, i + 1] and F[j + 1, i + 1]):
                free = 9.0
                for dx, dy in ((.707, .707), (.87, .5), (.5, .87)):
                    t = .15
                    while t < 6:
                        x, y = int(i - .5 + dx * t + .5), int(j - .5 + dy * t + .5)
                        if not (0 <= x < 256 and 0 <= y < 256):
                            break
                        if seen[y + 1, x + 1]:
                            free = min(free, t)
                            break
                        t += .25
                d = corner_near[j, i]
                top = HIGH[d] + (wave[j, i] * .45 if d == 0 else 0)
                height[j, i] = max(.3, min(top, .32 + free * 1.1 + (abs(wave[j, i]) * .15 if d == 0 else 0)))

    # rounder caves and straight slanted walls: every corner on an edge moves towards the middle of its two neighbours
    kind = np.where(floor, 0, np.where(liquid, 1, 2))
    K = np.pad(kind, 1, constant_values=2)
    links = {}
    for j in range(257):
        for i in range(257):
            if K[j + 1, i] != K[j + 1, i + 1] and j < 256:          # the edge from corner (i, j) to (i, j + 1)
                links.setdefault((i, j), []).append((i, j + 1))
                links.setdefault((i, j + 1), []).append((i, j))
            if i < 256 and K[j, i + 1] != K[j + 1, i + 1]:
                links.setdefault((i, j), []).append((i + 1, j))
                links.setdefault((i + 1, j), []).append((i, j))
    # one height along a slanted wall: its inner corners look past the outer ones and came out lower, like teeth
    own = height.copy()
    for (i, j), n in links.items():
        height[j, i] = max([own[j, i]] + [own[b, a] for a, b in n])
    pos = {c: np.array(c, float) for c in links}
    for step in range(3):
        new = {}
        for c, n in links.items():
            cave = corner_near[c[1], c[0]] == 0
            if len(n) == 2 and (step == 0 or cave):
                new[c] = pos[c] * .5 + (pos[n[0]] + pos[n[1]]) * .25
        pos.update(new)
    for c in pos:
        if corner_near[c[1], c[0]] == 0:
            pos[c] = pos[c] + np.array((rnd.uniform(-.13, .13), rnd.uniform(-.13, .13)))
    place = lambda i, j: pos.get((i, j), (i, j))

    # what stands on the walls and gives light: x, y, height, light radius, strength, district
    lamps, holds = [], []
    back = []
    for y in range(1, 255):
        for x in range(1, 255):
            if floor[y, x] and not camp[y, x] and not tunnel[y, x]:
                for dx, dy in ((1, 0), (0, 1)):
                    if rock[y + dy, x + dx] and height[y + dy, x + dx] > 1.9 and height[y + 1, x + 1] > 1.9:
                        back.append((x, y, dx, dy))
    rnd.shuffle(back)
    gaps = [1.9, 3.0, 5.5, 5.5, 5.5, 5.5, 6]
    for x, y, dx, dy in back:
        d = near[y, x]
        if all(math.hypot(x - a, y - b) > gaps[d] for a, b, *_ in holds) and not river[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
            holds.append((x, y, dx, dy, d))
    for k, (x, y, dx, dy, d) in enumerate(holds):
        lit = {0: 1, 1: k % 3 == 0}.get(d, 1)
        if lit:
            lamps.append((x + dx * .4, y + dy * .4, 4.2 if d else 3.2, .8 if d else .55, d))
    lamps += [(s["x"], s["y"], (5.5, 6, 13)[s["tier"]], (.35, .5, .6)[s["tier"]], KIND[s["mob"]]) for s in places]
    lamps += [(a["x"], a["y"], 5.5, .3, AREAS.index(a["area"])) for a in data["areas"]]
    lamps.append((*data["camp"], 13, 1.0, 6))
    beams = []                                    # the tunnels: props of wood with a beam and a lantern
    for t in data["tunnels"]:
        n = int(abs(t["y1"] - t["y0"]) // 4.5)
        for i in range(n + 1):
            y = t["y0"] + (t["y1"] - t["y0"]) * i / n
            beams.append((t["x"], y, i % 2 == 0))
            if i % 2 == 0:
                lamps.append((t["x"] + 1.6, y, 4.0, .55, 6))
    light = np.zeros((257, 257, 3))
    J, I = np.mgrid[0:257, 0:257] - .5
    for x, y, r, k, d in lamps:
        a = np.clip(1 - np.hypot(I - x, J - y) / r, 0, 1) ** 1.4 * k
        light += a[..., None] * LIGHT[d]
    warm = ndi.gaussian_filter(np.where(np.pad(liquid & ~river & (near == 4), 1)[1:, 1:], 1.0, 0), 2.6) * 2.4
    light += warm[..., None] * rgb("ff6a18")
    light = np.minimum(light, 1.3)

    ao = .55 + .45 * np.clip(corner_d[1:, 1:] / 2.6, 0, 1)
    ground = lambda i, j: tuple(np.clip((.31 * ao[j, i]) * np.array((.92, .96, 1.08)) + light[j, i] * .62 * ao[j, i], 0, 1)) + (1.0,)
    fade = np.clip(1 - (out - 1) / 4.2, 0, 1)
    FA = np.pad(fade, 1, mode="edge")
    dark = (FA[1:, 1:] + FA[:-1, 1:] + FA[1:, :-1] + FA[:-1, :-1]) / 4

    def upper(i, j, d, edge):
        tint = FLOOR[d] * .9 + .18
        return tuple(np.clip(tint * (.55 if edge else .30) * dark[j, i] ** 1.5 + light[j, i] * tint * (.30 if edge else .14) * dark[j, i], 0, 1)) + (1.0,)

    # floors and the tops of the rock
    for y in range(256):
        for x in range(256):
            c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
            u, v = x % 4, y % 4
            uv = lambda r: [spot(r, u, v), spot(r, u + 1, v), spot(r, u + 1, v + 1), spot(r, u, v + 1)]
            if floor[y, x]:
                r = PLANK if bridge[y, x] else ROCK if tunnel[y, x] else int(near[y, x])
                at_chunk(x, y).poly([(*place(*p), 0.0) for p in c], uv(r), [ground(*p) for p in c])
            elif rock[y, x]:
                d = int(near[y, x])
                edge = [p in links for p in c]
                at_chunk(x, y).poly([(*place(*p), height[p[1], p[0]]) for p in c], uv(ROCK), [upper(*p, d, e) for p, e in zip(c, edge)])

    # walls: along every edge between two kinds of tile, only the sides the camera can see
    for y in range(1, 255):
        for x in range(1, 255):
            for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (0, 1, (x, y + 1), (x + 1, y + 1)),
                                 (-1, 0, (x, y), (x, y + 1)), (0, -1, (x + 1, y), (x, y))):
                one, two = kind[y, x], kind[y + dy, x + dx]          # the wall belongs to "two" and looks at "one"
                if not ((one == 0 and two == 2) or (one == 1 and two in (0, 2))) or (two == 2 and not rock[y + dy, x + dx]):
                    continue
                d = int(near[y, x])
                z0 = 0.0 if one == 0 else -.9
                pa, pb = place(*a), place(*b)
                za, zb = (height[a[1], a[0]], height[b[1], b[0]]) if two == 2 else (0.0, 0.0)
                along = (a[1] if dx else a[0]) % 4
                step = 1 if (b[1] - a[1] if dx else b[0] - a[0]) > 0 else -1
                ua, ub = (along, along + 1) if step > 0 else ((along - 1) % 4 + 1, (along - 1) % 4)
                r = 8 if tunnel[y, x] else 8 + min(d, 5) if d != 6 else PLANK
                side = 1.0 if dx else .80
                glow = lambda c: light[c[1], c[0]]
                shade = lambda c, k: tuple(np.clip((np.array((.92, .96, 1.08)) * .36 + glow(c) * .66) * k * side, 0, 1)) + (1.0,)
                m = at_chunk(x, y)
                strip = .2 if d not in (0, 6) and two == 2 and min(za, zb) > .7 else 0.0
                m.poly([(*pa, z0), (*pb, z0), (*pb, zb - strip), (*pa, za - strip)],
                       [spot(r, ua, 4 - 0), spot(r, ub, 4), spot(r, ub, 4 - (zb - strip - z0)), spot(r, ua, 4 - (za - strip - z0))],
                       [shade(a, .55), shade(b, .55), shade(b, 1.0), shade(a, 1.0)])
                if strip:
                    off = np.array((-dx, -dy)) * .07
                    m.poly([(*(pa + off), za - strip), (*(pb + off), zb - strip), (*(pb + off), zb + .03), (*(pa + off), za + .03)],
                           [spot(ROCK, ua, 1.2), spot(ROCK, ub, 1.2), spot(ROCK, ub, 1), spot(ROCK, ua, 1)],
                           [tuple(np.clip(np.array(shade(c, 1.35)[:3]) * (FLOOR[d] * .5 + .7), 0, 1)) + (1.0,) for c in (a, b, b, a)])
                    m.poly([(*(pa + off), za + .03), (*(pb + off), zb + .03), (*pb, zb - .01), (*pa, za - .01)],          # no gap behind the trim
                           [spot(ROCK, ua, 1), spot(ROCK, ub, 1), spot(ROCK, ub, .9), spot(ROCK, ua, .9)],
                           [tuple(np.clip(np.array(shade(c, 1.2)[:3]) * (FLOOR[d] * .5 + .7), 0, 1)) + (1.0,) for c in (a, b, b, a)])

    # things
    flame = lambda x, y, z, d, k=1.0: (prism(x, y, [(z, .05 * k), (z + .14 * k, .15 * k), (z + .55 * k, 0)], 6, PLAIN, LIGHT[d] * .95, .0, rnd.random()),
                                       prism(x - .05, y - .05, [(z, .03 * k), (z + .1 * k, .08 * k), (z + .32 * k, 0)], 5, PLAIN, np.array((1, .97, .85)), .0))
    stone = lambda d, k=1.0: (FLOOR[d] * .5 + .38) * k

    def column(x, y, z, high, r, color, whole=True):
        slab(x, y, z, r * 2.7, r * 2.7, .22, PLAIN, color * .8)
        prism(x, y, [(z + .22, r), (z + high, r * .86)], 10, FLUTE, color)
        if whole:
            prism(x, y, [(z + high, r * .9), (z + high + .2, r * 1.35)], 10, PLAIN, color, low=.85)
            slab(x, y, z + high + .2, r * 2.8, r * 2.8, .16, PLAIN, color)

    for x, y, n in pillars:
        d = int(near[int(round(y)), int(round(x))])
        if d == 6:
            if math.hypot(x - data["camp"][0], y - data["camp"][1]) < 4:          # the fire
                for i in range(9):
                    a = i * 2 * math.pi / 9
                    prism(x + 1.05 * math.cos(a), y + 1.05 * math.sin(a), [(0, .3), (.3, .2)], 5, PLAIN, np.array((.42, .40, .40)), turn=i)
                for a in (.4, 1.5, 2.6):
                    slab(x, y, .12, 1.5, .2, .2, PLAIN, rgb("6a4426"), a)
                flame(x, y, .25, 6, 3.0)
                flame(x + .3, y - .25, .2, 6, 1.8)
                flame(x - .35, y + .2, .2, 6, 1.7)
            else:                                                                   # a tent, its door to the fire
                a = math.atan2(data["camp"][1] - y, data["camp"][0] - x)
                prism(x, y, [(0, 2.35), (1.0, 1.95), (2.9, .0)], 6, CLOTH, np.array((.80, .76, .70)), turn=a + math.pi / 6, low=.7)
                prism(x + 1.35 * math.cos(a), y + 1.35 * math.sin(a), [(0, .75), (1.6, .05)], 4, PLAIN, np.array((.10, .07, .05)), turn=a, low=1)
                prism(x, y, [(2.8, .06), (3.3, .05)], 4, PLAIN, rgb("6a4426"))
            continue
        color = {1: rgb("cfc4a2"), 3: rgb("a9835e"), 4: rgb("7d6258"), 5: rgb("8d7cb4")}.get(d, stone(d)) * .82
        if d == 1 or n < 6:
            column(x, y, 0, rnd.choice((1.1, 2.2, 2.7)) if d == 1 else 2.6, .42, color, True)
        else:
            column(x, y, 0, 2.5, .62, color)
            prism(x, y, [(1.5, .74), (1.72, .74)], 10, METAL, rgb("d9b066"), low=.9)
        if d == 5:
            flame(x, y, 2.95 if n < 6 else 2.85, 5, 1.2)

    for k, (x, y, dx, dy, d) in enumerate(holds):
        wx, wy = x + dx * .5, y + dy * .5          # on the foot of the wall behind the tile
        if d == 0:
            body = (rgb("7fe0ff"), rgb("a98cff"), rgb("5fa8ff"))[k % 3]
            for i in range(rnd.choice((3, 4, 5))):
                h, r = rnd.uniform(.7, 2.3), rnd.uniform(.14, .27)
                px, py = wx + rnd.uniform(-.75, .75) * dy - dx * rnd.uniform(-.15, .2), wy + rnd.uniform(-.75, .75) * dx - dy * rnd.uniform(-.15, .2)
                prism(px, py, [(-.05, r * .75), (h * .7, r), (h, 0)], 5, PLAIN, body * rnd.uniform(.75, 1), .55, rnd.random(), (rnd.uniform(-.25, .1), rnd.uniform(-.25, .1)), .45)
        elif d == 1:
            if k % 3 == 0:                                                          # candles on a stone coffin
                slab(wx - dx * .5, wy - dy * .5, 0, 1.0 if dx else 2.1, 2.1 if dx else 1.0, .75, PLAIN, rgb("a89c7c"))
                slab(wx - dx * .5, wy - dy * .5, .75, 1.15 if dx else 2.3, 2.3 if dx else 1.15, .16, PLAIN, rgb("c4b894"))
                for s in (-.6, 0, .6):
                    cx, cy = wx - dx * .35 + dy * s, wy - dy * .35 + dx * s
                    prism(cx, cy, [(.9, .06), (1.15 + rnd.random() * .15, .05)], 5, PLAIN, np.array((.95, .9, .75)))
                    flame(cx, cy, 1.25, 1, .55)
            else:
                column(wx, wy, 0, rnd.choice((1.5, 2.6, 2.7)), .34, rgb("cfc4a2") * .85)
        else:
            iron = np.array((.20, .18, .18))
            if d in (2, 3):                                                         # a lantern or a torch on the wall
                slab(wx - dx * .18, wy - dy * .18, 1.55, .5 if dx else .12, .12 if dx else .5, .1, PLAIN, iron)
                prism(wx - dx * .42, wy - dy * .42, [(1.5, .06), (1.82, .17)], 6, PLAIN, iron)
                flame(wx - dx * .42, wy - dy * .42, 1.8, d, 1.15)
                if d == 3 and k % 2 == 0:                                           # chains beside it
                    for s in (-1.0, 1.0):
                        for q in range(5):
                            slab(wx - dx * .06 + dy * s, wy - dy * .06 + dx * s, 2.3 - q * .3, .1, .1, .2, PLAIN, np.array((.33, .31, .30)), .78 * (q % 2))
                if d == 2 and k % 2 == 0:                                           # an old oar leaning
                    prism(wx - dx * .3 + dy * 1.1, wy - dy * .3 + dx * 1.1, [(0, .05), (1.7, .05), (1.75, .16), (2.4, .1)], 4, PLAIN, rgb("7a5636"), lean=(dx * .1, dy * .1))
            else:                                                                   # a brazier on its foot
                color = rgb("8a5c34") if d == 4 else rgb("6b5a92")
                prism(wx - dx * .35, wy - dy * .35, [(0, .32), (.12, .13), (.85, .10), (1.1, .42), (1.22, .42)], 8, METAL if d == 4 else PLAIN, color * 1.3)
                flame(wx - dx * .35, wy - dy * .35, 1.15, d, 1.7)
                if d == 4 and k % 2 == 0:                                           # a gear on the wall
                    gx, gy = wx - dx * .12 + dy * 1.5, wy - dy * .12 + dx * 1.5
                    m, z, teeth = at_chunk(gx, gy), 1.75, 20
                    q = lambda a, r: (gx + dy * r * math.cos(a), gy - dx * r * math.cos(a) if dx else gy, z + r * math.sin(a)) if dy else (gx, gy + r * math.cos(a), z + r * math.sin(a))
                    pts = [q(i * 2 * math.pi / teeth * (1 if dy else -1), .78 if i % 4 < 2 else .62) for i in range(teeth)]
                    col = tuple(rgb("b9813f") * .8) + (1.0,)
                    m.poly(pts, [spot(METAL, 1 + math.cos(i * .314) * .8, 1 + math.sin(i * .314) * .8) for i in range(teeth)], [col] * teeth)
                    hub = [tuple(np.array(q(i * math.pi / 4 * (1 if dy else -1), .24)) - np.array((dx, dy, 0)) * .05) for i in range(8)]
                    m.poly(hub, [spot(PLAIN, 1, 1)] * 8, [tuple(iron) + (1.0,)] * 8)

    # low things on the front edges: loose crystals, stones, so that they do not look empty
    front = [(x, y, dx, dy) for y in range(2, 254) for x in range(2, 254) if floor[y, x] for dx, dy in ((-1, 0), (0, -1)) if rock[y + dy, x + dx]]
    rnd.shuffle(front)
    used = []
    for x, y, dx, dy in front:
        d = int(near[y, x])
        if any(math.hypot(x - a, y - b) < (4 if d == 0 else 6) for a, b in used):
            continue
        used.append((x, y))
        px, py = x + dx * .95, y + dy * .95
        if d == 0:
            for i in range(2):
                prism(px + rnd.uniform(-.4, .4), py + rnd.uniform(-.4, .4), [(.2, .1), (rnd.uniform(.7, .95), .13), (1.1, 0)], 5, PLAIN, (rgb("7fe0ff"), rgb("a98cff"))[i], .55, low=.5)
        elif d != 6:
            prism(px, py, [(.2, .34), (.62, .2)], 5, ROCK, stone(d, .62), turn=rnd.random() * 6)

    for x, y, lit in beams:
        for s in (-2.45, 2.45):
            slab(x + s, y, 0, .28, .28, 2.75, PLAIN, rgb("6a4426"))
        slab(x, y, 2.75, 5.5, .3, .26, PLAIN, rgb("7c5836"))
        if lit:
            prism(x + 1.6, y, [(2.2, .13), (2.5, .13)], 6, PLAIN, np.array((.2, .18, .18)))
            flame(x + 1.6, y, 2.28, 6, .8)

    # an emblem in the floor of every boss hall
    for s in places:
        if s["tier"] == 2:
            d, m = KIND[s["mob"]], at_chunk(s["x"], s["y"])
            p = lambda r, i: (s["x"] + r * math.cos(i * math.pi / 24), s["y"] + r * math.sin(i * math.pi / 24), .012)
            tone = tuple(np.clip(LIGHT[d] * .42 + .04, 0, 1)) + (1.0,)
            for r0, r1 in ((5.3, 5.65), (4.7, 4.82), (1.5, 1.7)):
                for i in range(48):
                    m.poly([p(r0, i), p(r1, i), p(r1, i + 1), p(r0, i + 1)], [spot(PLAIN, 1, 1)] * 4, [tone] * 4)
            for i in range(0, 48, 6):
                m.poly([p(1.7, i - 2), p(4.7, i), p(1.7, i + 2)], [spot(PLAIN, 1, 1)] * 3, [tuple(np.array(tone[:3]) * (.8 if i % 12 else 1.0)) + (1.0,)] * 3)

    # water and lava: their own models, moved by the material
    pools = {"Styx": Mesh(), "Lava": Mesh()}
    for y, x in np.argwhere(liquid):
        m = pools["Lava" if near[y, x] == 4 else "Styx"]
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        m.poly([(*place(*p), -.55) for p in c], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)

    save = {}
    for name, m in [(f"{a}_{b}", m) for (a, b), m in sorted(chunks.items())] + list(pools.items()):
        v = np.array(m.v, np.float32)
        v = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1)          # metres; the y turns round, as in the other levels
        save[name + "|v"], save[name + "|uv"], save[name + "|c"] = v, np.array(m.uv, np.float32), np.array(m.c, np.float32)
    np.savez_compressed(os.path.join(DIR, "dungeon_level.npz"), **save)
    sizes = {k[:-2]: len(v) // 3 for k, v in save.items() if k.endswith("|v")}
    print(len(chunks), "pieces,", sum(sizes.values()), "triangles, the largest", max(sizes.values()), "| lamps", len(lamps), "things", len(holds), "pillars", len(pillars), "bridge", int(bridge.sum()), "liquid", int(liquid.sum()))


if __name__ == "__main__":
    main()
