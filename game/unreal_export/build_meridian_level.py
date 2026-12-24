"""The 3D level of Meridian, the city of clocks, from its walk map: one light model per 32 m, all with one painted picture.

1. python game/unreal_export/build_meridian_level.py      picture, models as numbers (meridian_level.npz)
2. blender -b --python game/unreal_export/export_dungeon_level.py -- --map meridian      the FBX files (or a preview)
3. import_dungeon_level.py and build_level_dungeon.py in the open editor with MAP = "meridian"

Uses the shapes and the way of painting light of build_dungeon_level.py. The default camera looks to +x +y, so a house in front of a street is low
and houses get higher the further they stand from it. Alpha of a colour: 1 plain, 0 glows.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import build_dungeon_level as D
from build_dungeon_level import CELL, METAL, PAD, PLAIN, FLUTE, CLOTH, SIDE, X, Y, blocks, prism, rgb, slab, soft, spot, surface

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "meridian")
D.DIR, D.DIM = DIR, .62
rnd, rng = random.Random(8), np.random.default_rng(8)
AREAS = ["Toy Quarter", "Brass Sewers", "Foggy Row", "Music Hall", "Chimney Works", "The Dial"]          # 6: the station
FLOOR = [rgb(c) for c in ("7485a0", "94835f", "6e848a", "8c8498", "86685c", "5f8584", "9c8c6c")]
LIGHT = [rgb(c) for c in ("ffc46a", "ffb84a", "a8e6e0", "ffc890", "ff8a3a", "5fe8d8", "ffc870")]
WALLS = [("7fa0d8", "d88a7a", "e0c27a", "8cc0a0"), ("b48a4a", "9a7a58", "7e8a78"), ("6a8290", "7c8c98", "586e80"), ("b8a4c8", "d8ccd8", "9684b4"),
         ("a05c48", "8a4e42", "b0705a"), ("d2c49c", "8fb0b0", "b89858"), ("c8b080", "b09068")]
ROOFS = [("3c62b8", "c04c4c", "3c8a7a"), ("4c8a78", "6a5a48", "8a6a3a"), ("38485c", "44566a"), ("5a4684", "443c70"), ("4a4048", "5c3c38"), ("2c5c78", "2f7470", "a07c38"), ("3c5a86", "4a6a94")]
soft_roof = lambda h: rgb(h) * .62 + rgb("6a6668") * .38          # the engine shows plain colours stronger than the preview
YARD, PLANK, ROOF, LIT, DARK, BRICK, IRON = 7, 14, 8, 9, 10, 11, 12
CURB = .42


def picture():
    c = [None] * 16
    for k, (w, h, s) in enumerate(((.5, .5, 0), (1, 1, 0), (.5, 1 / 3, .25), (1, 1, 0), (.5, .4, .25), (1, 1, 0), (1, .5, .5))):
        t, j = blocks(w, h, s, 60 + k, .025, .05)
        c[k] = surface(FLOOR[k], .97 + (t - 1) * .75, j, seed=40 + k, joint_k=.62)
    even = (np.floor(X) + np.floor(Y)) % 2                                                      # the Music Hall and the Dial: tiles in two tones
    c[3], c[5] = c[3] * (.86 + even * .26)[..., None], c[5] * (.88 + even * .2)[..., None]
    grate = (X > 2.2) & (X < 3.8) & (Y > .2) & (Y < 1.8) & (((X - 2.2) % .27) < .13)           # the sewers show through
    c[1] = np.where(grate[..., None], c[1] * .35, c[1])
    c[YARD] = surface(rgb("49545c"), 1 + soft(7, 70) * .07 + soft(24, 71) * .09, blocks(1, 1, .5, 72)[1], seed=48, joint_k=.8)
    row = Y % .5
    t, j = blocks(.4, .5, .5, 73, .02, .05)
    c[ROOF] = surface((.82, .82, .84), t * (.80 + .4 * row), j, seed=49, joint_k=.6)

    def facade(lit, seed):
        """Two floors of two bays: plaster with a moulding, windows with frames; most are lit in one of the two pictures."""
        t, j = blocks(.5, .25, .5, seed, .012, .02)
        low = Y > 3.3
        img = surface((.72, .71, .70), np.where(low, t, 1 + soft(9, seed + 1) * .05), j & low, seed=seed, joint_k=.8)
        for y, h in ((0, .16), (1.96, .12), (3.3, .06)):                                       # mouldings
            m = (Y >= y) & (Y < y + h)
            img = np.where(m[..., None], .92, img)
            img = np.where(((Y >= y + h) & (Y < y + h + .07))[..., None], img * .55, img)
        a, b = X % 2 - 1, Y % 2 - 1.12
        top = np.where(Y < 2, 0, .1)
        frame = (abs(a) < .47) & (abs(b + top * .5) < .62 + top * .5)
        glass = (abs(a) < .37) & (abs(b + top * .5) < .52 + top * .5)
        bars = (abs(a) < .035) | (abs(b + .12) < .035)
        sill = (abs(a) < .56) & (abs(b - .66) < .06)
        on = np.random.default_rng(seed + 3).random((2, 2)) < lit
        on = on[(Y // 2).astype(int) % 2, (X // 2).astype(int) % 2]
        warm = np.stack([1.45 - abs(b) * .25, 1.02 - abs(b) * .35, .46 - abs(b) * .3], -1)
        cold = np.stack([.13 - b * .05, .19 - b * .08, .27 - b * .10], -1)
        img = np.where(frame[..., None], np.array((.40, .32, .24)), img)
        img = np.where((glass & ~bars)[..., None], np.where(on[..., None], warm, cold), img)
        return np.where(sill[..., None], .95, img)

    c[LIT], c[DARK] = facade(.8, 80), facade(.12, 90)
    t, j = blocks(.5, .25, .5, 74, .02, .03)
    c[BRICK] = surface((.70, .66, .64), t, j, seed=50, joint_k=.6)
    t, j = blocks(1, 1, 0, 75, .03, .04)
    rivet = (abs(abs(X % 1 - .5) - .38) < .035) & (abs(abs(Y % 1 - .5) - .38) < .035)
    c[IRON] = surface((.72, .70, .66), t + rivet * .5, j, grain=.08, seed=51)
    c[13] = c[YARD]
    t, j = blocks(4, 1 / 3, 1.7, 33, .025, .03)
    c[PLANK] = surface(rgb("7c5836"), t + np.sin(X * 3 + soft(20, 34) * 2) * .05, j, seed=33)
    fine, h = np.ones((CELL, CELL, 3)) * .92, CELL // 2
    fine[:h, h:] = rgb("d9cfb0") * (.78 + .22 * abs(np.sin(X[:h, h:] * math.pi / .25)))[..., None]
    fine[h:, :h] = np.where(((X[h:, :h] % 1) < .5)[..., None], rgb("e8dcc0"), rgb("3f62b0"))
    t, j = blocks(1, 1, 0, 36, .03, .05)
    fine[h:, h:] = surface(rgb("b8863c"), t, j, grain=.08, seed=34)[h:, h:]
    c[15] = fine
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap" if i != 15 else "edge")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "meridian_surfaces.png"))


def quad(at, pts, region, uvs, color, bright, alpha=1.0):
    """Four corners with their own light each."""
    D.at_chunk(*at).poly(pts, [spot(region, u, v) for u, v in uvs], [tuple(np.clip(np.asarray(color) * b, 0, 1)) + (alpha,) for b in bright])


def main():
    picture()
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
    data = json.load(open(os.path.join(DIR, "places.json")))
    places, (cx, cy) = data["places"], data["camp"]
    walk, camp, low, tunnel, bridge = (att & 4) == 0, (att & 1) > 0, (att & 8) > 0, (att & 32) > 0, (att & 64) > 0
    yy, xx = np.mgrid[0:256, 0:256]
    islands, count = ndi.label(~walk & ~low)
    floor, pillars = walk.copy(), []
    for i in range(1, count + 1):
        ys, xs = np.where(islands == i)
        if len(ys) <= 30:
            floor[ys, xs] = True
            pillars.append((xs.mean(), ys.mean(), len(ys)))
    near = np.array([AREAS.index(a["area"]) for a in data["areas"]])[np.stack([np.hypot(xx - a["x"], yy - a["y"]) for a in data["areas"]]).argmin(0)]
    near[np.hypot(xx - 127, yy - 127) < 81] = 5
    near[np.maximum(abs(xx - cx), abs(yy - cy)) < 23] = 6
    liquid = ndi.binary_dilation(low, np.ones((3, 3))) & ~floor
    block = ~(floor | liquid)
    out = ndi.distance_transform_edt(~floor)                      # tiles to the nearest street
    edge = ndi.distance_transform_edt(block)                      # and to the nearest edge of a block
    seen = np.pad(floor, 1)
    free = np.full((256, 256), 60.0)                              # how far behind a tile, as the camera sees it, the next street begins
    for dx, dy in ((.707, .707), (.87, .5), (.5, .87)):
        for t in np.arange(.5, 26, .5):
            a, b = np.clip((xx + dx * t + .5).astype(int), 0, 255), np.clip((yy + dy * t + .5).astype(int), 0, 255)
            free = np.where(floor[b, a] & (free > t), t, free)

    kind = np.where(floor, 0, np.where(liquid, 1, 2))
    K, N = np.pad(kind, 1, constant_values=2), np.pad(near, 1, mode="edge")
    links = {}
    for j in range(257):
        for i in range(257):
            if j < 256 and K[j + 1, i] != K[j + 1, i + 1]:
                links.setdefault((i, j), []).append((i, j + 1))
                links.setdefault((i, j + 1), []).append((i, j))
            if i < 256 and K[j, i + 1] != K[j + 1, i + 1]:
                links.setdefault((i, j), []).append((i + 1, j))
                links.setdefault((i + 1, j), []).append((i, j))
    pos = {c: np.array(c, float) for c in links}
    for _ in range(3):                                            # round streets: every corner on an edge moves to the middle of its neighbours
        pos.update({c: pos[c] * .5 + (pos[n[0]] + pos[n[1]]) * .25 for c, n in links.items() if len(n) == 2})
    place = lambda i, j: pos.get((i, j), (i, j))

    # gas lamps along the curbs
    edges = [(x, y, dx, dy) for y in range(2, 254) for x in range(2, 254) if floor[y, x] and not tunnel[y, x]
             for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) if block[y + dy, x + dx]]
    rnd.shuffle(edges)
    posts, lamps = [], []
    for x, y, dx, dy in edges:
        px, py = x + dx * 1.15, y + dy * 1.15
        if all(math.hypot(px - a, py - b) > 7.5 for a, b, _ in posts):
            posts.append((px, py, int(near[y, x])))
    lamps += [(x, y, 6.0, .85, d) for x, y, d in posts]
    lamps += [(s["x"], s["y"], (6, 7, 14)[s["tier"]], (.25, .4, .5)[s["tier"]], int(near[s["y"], s["x"]])) for s in places]
    lamps.append((cx, cy, 15, .7, 6))
    beams = []
    ys, xs = np.where(tunnel)
    for x, y in zip(xs, ys):                                      # the steam tunnels: an iron arch every five tiles, across the way
        if all(math.hypot(x - a, y - b) > 4.6 for a, b, *_ in beams) and tunnel[y - 1:y + 2, x - 1:x + 2].sum() >= 9:
            near_t = tunnel[max(0, y - 6):y + 7, max(0, x - 6):x + 7]
            b, a = np.where(near_t)
            c = np.cov(np.stack([a, b]))
            w, v = np.linalg.eigh(c)
            beams.append((x, y, v[0, 1], v[1, 1]))
            lamps.append((x, y, 4.5, .7, 4))
    light = np.zeros((257, 257, 3))
    J, I = np.mgrid[0:257, 0:257] - .5
    for x, y, r, k, d in lamps:
        light += (np.clip(1 - np.hypot(I - x, J - y) / r, 0, 1) ** 1.3 * k)[..., None] * LIGHT[d]
    light = np.minimum(light, 1.25)
    corner_d = ndi.distance_transform_edt(np.pad(floor, 1))
    ao = .68 + .32 * np.clip(corner_d[1:, 1:] / 2.2, 0, 1)
    dusk = np.array((.88, .96, 1.12))
    ground = lambda i, j: tuple(np.clip(.40 * ao[j, i] * dusk + light[j, i] * .55 * ao[j, i], 0, 1)) + (1.0,)
    yard = lambda i, j: tuple(np.clip(.34 * dusk + light[j, i] * .45, 0, 1)) + (1.0,)
    glow = lambda x, y: light[min(256, max(0, int(round(y + .5)))), min(256, max(0, int(round(x + .5))))]

    # floors, and the ground of the blocks: tile by tile near an edge, in pieces of 4 x 4 inside
    whole = np.zeros((256, 256), bool)
    for y in range(0, 256, 4):
        for x in range(0, 256, 4):
            if edge[y:y + 4, x:x + 4].min() > 2.2:
                whole[y:y + 4, x:x + 4] = True
                c = [(x, y), (x + 4, y), (x + 4, y + 4), (x, y + 4)]
                D.at_chunk(x, y).poly([(*p, CURB) for p in c], [spot(YARD, 0, 0), spot(YARD, 4, 0), spot(YARD, 4, 4), spot(YARD, 0, 4)], [yard(*p) for p in c])
    for y in range(256):
        for x in range(256):
            if whole[y, x] or liquid[y, x]:
                continue
            c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
            u, v = x % 4, y % 4
            r = YARD if block[y, x] else PLANK if bridge[y, x] else IRON if tunnel[y, x] else int(near[y, x])
            D.at_chunk(x, y).poly([(*place(*p), CURB if block[y, x] else 0.0) for p in c], [spot(r, u, v), spot(r, u + 1, v), spot(r, u + 1, v + 1), spot(r, u, v + 1)],
                                  [(yard if block[y, x] else ground)(*p) for p in c])
    # curbs and the walls of the canal
    for y in range(1, 255):
        for x in range(1, 255):
            for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (0, 1, (x, y + 1), (x + 1, y + 1)), (-1, 0, (x, y), (x, y + 1)), (0, -1, (x + 1, y), (x, y))):
                one, two = kind[y, x], kind[y + dy, x + dx]
                if not ((one == 0 and two == 2) or (one == 1 and two in (0, 2))):
                    continue
                z0, z1 = (0.0, CURB) if one == 0 else (-1.0, CURB if two == 2 else 0.0)
                pa, pb, side = place(*a), place(*b), 1.0 if dx else .82
                k = [tuple(np.clip((dusk * .42 + light[p[1], p[0]] * .6) * q * side, 0, 1)) + (1.0,) for p, q in ((a, .7), (b, .7), (b, 1.3), (a, 1.3))]
                u = (y if dx else x) % 4
                D.at_chunk(x, y).poly([(*pa, z0), (*pb, z0), (*pb, z1), (*pa, z1)], [spot(BRICK, u, z1 - z0), spot(BRICK, u + 1, z1 - z0), spot(BRICK, u + 1, 0), spot(BRICK, u, 0)], k)

    # ---- houses --------------------------------------------------------------------------------------------------------
    taken = ~block | (edge < 1.5)                                 # a strip of ground stays along every street
    for x, y, _ in posts:
        taken[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2] = True

    def box(x0, y0, x1, y1, z0, z1, wall, region, top=False):
        """Four walls with the painted facade, a piece at most 4 m wide and high; the foot takes the light of the street."""
        for p, q, k in (((x0, y1), (x0, y0), 1.0), ((x0, y0), (x1, y0), .80), ((x1, y0), (x1, y1), .66), ((x1, y1), (x0, y1), .74)):
            long = math.hypot(q[0] - p[0], q[1] - p[1])
            n, m = max(1, math.ceil(long / 4 - .2)), max(1, math.ceil((z1 - z0) / 4 - .2))
            wide = max(1, round(long / n / 2)) * 2
            for i in range(n):
                a, b = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in (i / n, (i + 1) / n)]
                for f in range(m):
                    h0, h1 = z0 + (z1 - z0) * f / m, z0 + (z1 - z0) * (f + 1) / m
                    high = 2 if h1 - h0 < 2.7 else 4
                    r = region if isinstance(region, tuple) or region not in (LIT, DARK) else (LIT if rnd.random() < .55 else DARK)
                    s = [(dusk * .60 + glow(*c) * .75 * max(0, 1 - h / 7)) * k for c, h in ((a, h0), (b, h0), (b, h1), (a, h1))]
                    quad((x0, y0), [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], r, [(0, high), (wide, high), (wide, 0), (0, 0)], wall, s)
        if top:
            quad((x0, y0), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], ROOF, [(0, 0), (min(4, x1 - x0), 0), (min(4, x1 - x0), min(4, y1 - y0)), (0, min(4, y1 - y0))], wall, [.55] * 4)

    def roof(x0, y0, x1, y1, z, high, tint, hip):
        o = .28
        x0, y0, x1, y1 = x0 - o, y0 - o, x1 + o, y1 + o
        w, l = x1 - x0, y1 - y0
        flip = w < l                                              # the ridge runs along the longer side
        if flip:
            P = lambda a, b, h: (x0 + b, y0 + a, h)
            w, l = l, w
        else:
            P = lambda a, b, h: (x0 + a, y0 + b, h)
        i = l * .5 if hip else .0
        e0, e1 = P(i, l / 2, z + high), P(w - i, l / 2, z + high)
        s = math.hypot(l / 2, high)
        lit = {(-1, 0): .98, (0, -1): .84, (1, 0): .62, (0, 1): .70}
        def side(pts, uv, n):
            c = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            quad((x0, y0), pts if c[2] > 0 else pts[::-1], ROOF, uv if c[2] > 0 else uv[::-1], tint, [lit[n] * .80] * len(pts))
        ends = ((-1, 0), (1, 0)) if not flip else ((0, -1), (0, 1))
        sides = ((0, -1), (0, 1)) if not flip else ((-1, 0), (1, 0))
        u = min(4, w)
        side([P(0, 0, z), P(w, 0, z), e1, e0], [(0, min(4, s)), (u, min(4, s)), (u * (1 - i / w), 0), (u * i / w, 0)], sides[0])
        side([P(w, l, z), P(0, l, z), e0, e1], [(0, min(4, s)), (u, min(4, s)), (u * (1 - i / w), 0), (u * i / w, 0)], sides[1])
        for pts, n in (([P(0, l, z), P(0, 0, z), e0], ends[0]), ([P(w, 0, z), P(w, l, z), e1], ends[1])):
            if hip:
                side(pts, [(0, min(4, s)), (min(4, l), min(4, s)), (min(4, l) / 2, 0)], n)
            else:                                                 # the gable: a wall up to the ridge, both ways round so that it shows
                pts = [tuple(np.array(p) - np.array((n[0], n[1], 0)) * .3) for p in pts]
                c = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
                good = c[0] * n[0] + c[1] * n[1] > 0
                quad((x0, y0), pts if good else pts[::-1], BRICK, [(0, 2), (3, 2), (1.5, 0)], np.array(tint) * .4 + .4, [lit[n] * .7] * 3)

    def dial(x, y, z, r, nx, ny, d=5):
        """A lit clock face on a wall that looks to (nx, ny)."""
        q = lambda a, k, o=.0: (x + ny * -math.cos(a) * k + nx * o, y + nx * math.cos(a) * k + ny * o, z + math.sin(a) * k)
        m, n = D.at_chunk(x, y), 16
        for k, o, col, al in ((r * 1.16, .05, rgb("9a7434"), 1.0), (r, .10, np.array((1.0, .93, .72)), .15)):
            pts = [q(i * math.tau / n, k, o) for i in range(n)]
            c = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            m.poly(pts if c[0] * nx + c[1] * ny > 0 else pts[::-1], [spot(PLAIN, 1, 1)] * n, [tuple(col) + (al,)] * n)
        def hand(a, k0, k1, w, o):
            t = np.array(q(a + math.pi / 2, w, 0)) - (x, y, z)
            pts = [tuple(np.array(q(a, k, o)) + t * s) for k, s in ((k0, -1), (k0, 1), (k1, 1), (k1, -1))]
            c = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            m.poly(pts if c[0] * nx + c[1] * ny > 0 else pts[::-1], [spot(PLAIN, 1, 1)] * 4, [(.05, .05, .07, 1.0)] * 4)
        for i in range(12):
            hand(i * math.tau / 12, r * .76, r * .94, r * (.055 if i % 3 == 0 else .03), .13)
        hand(math.radians(150), -r * .1, r * .50, r * .06, .16)
        hand(math.radians(54), -r * .1, r * .74, r * .04, .18)

    def gear(x, y, z, r, color, flat=True):
        """A cogwheel lying on the ground."""
        m, n = D.at_chunk(x, y), 24
        ring = lambda h: [(x + (r if i % 4 < 2 else r * .84) * math.cos(i * math.tau / n), y + (r if i % 4 < 2 else r * .84) * math.sin(i * math.tau / n), h) for i in range(n)]
        a, b = ring(z), ring(z + .28)
        m.poly(b, [spot(METAL, 1 + .9 * math.cos(i * math.tau / n), 1 + .9 * math.sin(i * math.tau / n)) for i in range(n)], [tuple(np.clip(color * .62, 0, 1)) + (1.0,)] * n)
        for i in range(n):
            k = (i + 1) % n
            m.poly([a[i], a[k], b[k], b[i]], [spot(METAL, 0, .3), spot(METAL, .3, .3), spot(METAL, .3, 0), spot(METAL, 0, 0)], [tuple(color * .34) + (1.0,)] * 4)
        prism(x, y, [(z + .28, r * .26), (z + .5, r * .22)], 8, PLAIN, rgb("4a4038"))

    houses, towers, chimneys = 0, [], []

    def fits(x, y, w, l):
        return x + w < 254 and y + l < 254 and x > 1 and y > 1 and not taken[y:y + l, x:x + w].any()

    # clock towers first, where they hide no street
    spots = [(free[y, x], x, y) for y in range(8, 246, 2) for x in range(8, 246, 2) if out[y, x] > 6 and free[y, x] > 13 and fits(x - 3, y - 3, 7, 7)]
    spots.sort(key=lambda s: (-min(s[0], 20), math.hypot(s[1] - 127, s[2] - 127)))
    for f, x, y in spots:
        if len(towers) < 22 and all(math.hypot(x - a, y - b) > 26 for a, b in towers) and fits(x - 3, y - 3, 7, 7):
            towers.append((x, y))
            taken[y - 3:y + 4, x - 3:x + 4] = True
            d, h = int(near[y, x]), min(15.0, 3 + f * .72)
            wall, tint = rgb(rnd.choice(WALLS[d])), soft_roof(rnd.choice(ROOFS[d]))
            box(x - 2, y - 2, x + 2, y + 2, CURB, h * .62, wall, LIT)
            slab(x, y, h * .62, 4.7, 4.7, .3, PLAIN, rgb("a88a50"))
            box(x - 1.8, y - 1.8, x + 1.8, y + 1.8, h * .62 + .3, h, wall * 1.05, BRICK)
            slab(x, y, h, 4.4, 4.4, .25, PLAIN, rgb("a88a50"))
            prism(x, y, [(h + .25, 2.7), (h + 3.4, .12)], 4, ROOF, tint * 1.3, turn=math.pi / 4, low=.9, cap=False)
            prism(x, y, [(h + 3.3, .1), (h + 4.3, 0)], 5, METAL, rgb("e0b860"))
            zc, r = h * .62 + .3 + (h * .38 - .3) / 2, min(1.55, (h * .38 - .3) * .44)
            for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                dial(x + nx * 1.8, y + ny * 1.8, zc, r, nx, ny)

    sizes = [(8, 6), (6, 8), (7, 5), (5, 7), (6, 6), (6, 5), (5, 6), (5, 5), (5, 4), (4, 5), (4, 4), (3, 4), (4, 3), (3, 3)]
    order = [(x, y) for y in range(2, 252) for x in range(2, 252) if not taken[y, x]]
    order.sort(key=lambda p: (round(edge[p[1], p[0]] / 2), rnd.random()))      # along the streets first
    for want in range(len(sizes)):
        for x, y in order:
            w, l = sizes[want]
            if taken[y, x] or not fits(x, y, w, l):
                continue
            part = (slice(y, y + l), slice(x, x + w))
            f, o, d = free[part].min(), out[part].min(), int(near[y + l // 2, x + w // 2])
            most = min(.75 + (f - .5) * .95, 3.4 + o * .55, 9.5)               # what stands in front of a street stays low
            if most < 2.5 or (want < 6 and rnd.random() < .35):
                continue
            taken[max(0, y - (rnd.random() < .5)):y + l + 1, max(0, x - (rnd.random() < .5)):x + w + 1] = True
            houses += 1
            top = most * rnd.uniform(.78, 1.0)
            pitch = min(w, l) * (.42 if d != 2 else .55)
            flat = d in (1, 4) and rnd.random() < .4
            z = top if flat else max(1.7, top - pitch)
            pitch = min(pitch, max(.7, top - z + .3))
            wall, tint = rgb(rnd.choice(WALLS[d])) * rnd.uniform(.85, 1.05), soft_roof(rnd.choice(ROOFS[d])) * 1.35
            x0, y0, x1, y1 = x + .15, y + .15, x + w - .15, y + l - .15
            box(x0, y0, x1, y1, CURB, z, wall, BRICK if z < 2.0 else LIT, top=flat)
            if flat:
                for a, b, p, q in ((x0, y0, x1, y0 + .25), (x0, y1 - .25, x1, y1), (x0, y0, x0 + .25, y1), (x1 - .25, y0, x1, y1)):
                    slab((a + p) / 2, (b + q) / 2, z, p - a, q - b, .3, PLAIN, wall * .9)
                if w * l >= 25:
                    prism((x0 + x1) / 2, (y0 + y1) / 2, [(z, 1.1), (z + 1.0, 1.1), (z + 1.5, .5)], 10, METAL, rgb("b88a48"))
            else:
                roof(x0, y0, x1, y1, z, pitch, tint, rnd.random() < .55)
            if rnd.random() < (.8 if d == 4 else .4) and most > 3.4:            # a chimney; at the Works a tall one with a glowing mouth
                a, b = x0 + (x1 - x0) * rnd.choice((.25, .75)), y0 + (y1 - y0) * rnd.choice((.3, .7))
                high = z + pitch * .7 + (min(3.4, f * .45) if d == 4 else .7)
                prism(a, b, [(z, .42), (high, .32), (high + .15, .42)], 6, BRICK, rgb("8a5648"), low=.8)
                if d == 4:
                    prism(a, b, [(high + .16, .26), (high + .4, 0)], 6, PLAIN, LIGHT[4], .1)
                chimneys.append((a, b))

    # ---- things ----------------------------------------------------------------------------------------------------------
    def flame(x, y, z, d, k=1.0):
        prism(x, y, [(z, .06 * k), (z + .16 * k, .17 * k), (z + .5 * k, .02)], 6, PLAIN, LIGHT[d], .0)

    def lamp(x, y, z, d, high=2.7):
        iron = np.array((.16, .18, .22)) if d != 5 else rgb("7a5e30")
        prism(x, y, [(z, .17), (z + .3, .08), (z + high, .06)], 6, PLAIN, iron)
        prism(x, y, [(z + high, .10), (z + high + .5, .21)], 6, PLAIN, LIGHT[d], .0, low=1, cap=False)
        prism(x, y, [(z + high + .5, .27), (z + high + .78, .02)], 6, PLAIN, iron * 1.5)

    for x, y, d in posts:
        lamp(x, y, CURB, d)
    brass = rgb("b88a48")
    for x, y, n in pillars:
        d = int(near[int(round(y)), int(round(x))])
        if d == 6 and n > 9:                                                                # the station clock
            prism(x, y, [(0, 2.6), (.35, 2.6), (.35, 2.1), (.6, 2.1)], 12, PLAIN, rgb("8a8478"))
            prism(x, y, [(.6, .55), (4.2, .38)], 8, METAL, brass * 1.1)
            slab(x, y, 4.2, 2.1, 2.1, 2.1, PLAIN, rgb("3c5a86") * 1.2)
            prism(x, y, [(6.3, 1.65), (7.5, .1)], 4, ROOF, rgb("3c5a86") * 1.5, turn=math.pi / 4)
            for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                dial(x + nx * 1.05, y + ny * 1.05, 5.25, .82, nx, ny)
        elif n < 5:
            lamp(x, y, 0, d, 3.0)
        else:                                                                               # the pillars of a boss hall, each with a light
            prism(x, y, [(0, 1.3), (.35, 1.3)], 8, PLAIN, rgb("6e6a68"))
            prism(x, y, [(.35, .8), (2.6, .68)], 10, FLUTE if d == 3 else METAL, FLOOR[d] * .6 + .35)
            prism(x, y, [(2.6, .9), (2.85, .9)], 10, PLAIN, brass)
            flame(x, y, 2.85, d, 1.7)

    # low things on the strip between the curb and the houses, by district
    crowd = [(x, y) for x, y, _ in posts]
    strip = [(x + dx * 1.5, y + dy * 1.5, dx, dy, int(near[y, x])) for x, y, dx, dy in edges if block[min(255, y + dy * 2), min(255, x + dx * 2)] and not taken[y + dy * 2, x + dx * 2] or rnd.random() < .5]
    for x, y, dx, dy, d in strip:
        if any(math.hypot(x - a, y - b) < 3.4 for a, b in crowd) or rnd.random() < .3:
            continue
        crowd.append((x, y))
        turn, pick = math.atan2(dy, dx) + rnd.uniform(-.2, .2), rnd.random()
        if d == 0:                                                                          # toy blocks, drums, a ball
            tone = rgb(rnd.choice(("d85a4a", "e8b848", "4a8ad8", "5ab87a")))
            if pick < .45:
                slab(x, y, CURB, .8, .8, .8, PLAIN, tone, turn)
                slab(x + .1, y + .1, CURB + .8, .55, .55, .55, PLAIN, rgb(rnd.choice(("e8b848", "f0e8d8", "5ab87a"))), turn + .5)
            else:
                prism(x, y, [(CURB, .5), (CURB + .12, .5), (CURB + .12, .44), (CURB + .68, .44), (CURB + .68, .5), (CURB + .8, .5)], 10, PLAIN, tone)
        elif d == 1:                                                                        # pipes with a valve, cogwheels
            if pick < .5:
                gear(x, y, CURB, rnd.uniform(.55, .85), brass)
            else:
                prism(x, y, [(CURB, .3), (CURB + .9, .3), (CURB + .9, .4), (CURB + 1.1, .4)], 8, METAL, rgb("8a9a70"))
                prism(x, y, [(CURB + 1.1, .12), (CURB + 1.35, .34), (CURB + 1.42, .34)], 8, PLAIN, rgb("b8442e"))
        elif d == 3:                                                                        # flower tubs and round bushes
            prism(x, y, [(CURB, .38), (CURB + .5, .5)], 8, PLAIN, rgb("c8b890"))
            prism(x, y, [(CURB + .5, .3), (CURB + .85, .58), (CURB + 1.25, .1)], 7, YARD, rgb(rnd.choice(("6a9a5a", "a86ab0"))) * 1.9)
        elif d == 5 and pick < .6:                                                          # cogwheels and teal lights
            gear(x, y, CURB, rnd.uniform(.6, .95), brass)
            prism(x, y, [(CURB + .5, .16), (CURB + .85, .02)], 6, PLAIN, LIGHT[5], .1)
        elif pick < .5:                                                                     # barrels
            prism(x, y, [(CURB, .32), (CURB + .4, .42), (CURB + .85, .32)], 8, PLANK, rgb("b08050") * 1.4)
        else:                                                                               # crates
            slab(x, y, CURB, .85, .85, .7, PLANK, np.array((1.3, 1.2, 1.1)), turn)

    pipe = lambda x, y, z, r, col: prism(x, y, [(z, r), (z + .3, r)], 6, PLAIN, col)
    for x, y, tx, ty in beams:                                                              # an iron arch over the tunnel, with a lamp
        a = math.atan2(ty, tx)
        for s in (-3.0, 3.0):
            slab(x - ty * s, y + tx * s, 0, .32, .32, 2.9, IRON, brass * .9, a)
        slab(x, y, 2.9, .34, 6.5, .3, IRON, brass, a)
        prism(x, y, [(2.3, .16), (2.8, .16)], 6, PLAIN, LIGHT[4], .0)
    ys, xs = np.where(ndi.binary_dilation(tunnel, iterations=1) & block)                    # steam pipes along both sides
    for x, y in zip(xs, ys):
        if (x + y) % 2 == 0:
            slab(x, y, CURB, 1.5, 1.5, .28, METAL, brass * .8, math.pi / 4)
    # rails of the bridge
    ys, xs = np.where(ndi.binary_dilation(bridge) & (kind == 1))
    rails = []
    for x, y in zip(xs, ys):
        if any(math.hypot(x - a, y - b) < 1.9 for a, b in rails) or min(math.hypot(x - a, y - b) for b, a in np.argwhere(bridge)) > 1.2:
            continue
        rails.append((x, y))
        prism(x, y, [(-1, .14), (.9, .12), (1.0, .2), (1.1, .02)], 6, METAL, brass)

    # a train behind the station, where the map ends
    ty = 253
    for i in range(-19, 20, 1):
        slab(cx + i, ty - 1.2, CURB, .3, 3.0, .1, PLANK, np.array((.8, .7, .6)))
    for s in (-.8, .8):
        slab(cx, ty - 1.2 + s, CURB + .1, 40, .12, .12, PLAIN, np.array((.5, .52, .55)))
    navy = rgb("2c4c84") * 1.3
    for i, x in enumerate((cx + 6, cx - 2, cx - 10)):
        slab(x, ty - 1.2, CURB + .5, 7.2, 2.5, 2.2, PLAIN, navy if i else rgb("8a3038") * 1.3)
        slab(x, ty - 1.2, CURB + 2.7, 7.5, 2.8, .25, PLAIN, rgb("c8a860"))
        for w in (-2.4, -.8, .8, 2.4):
            slab(x + w, ty - 2.46, CURB + 1.4, .9, .06, .85, PLAIN, LIGHT[6], alpha=.1)
            prism(x + w, ty - 2.5, [(CURB + .1, .3), (CURB + .55, .3)], 8, PLAIN, np.array((.2, .2, .22)))

    # a clock in the floor of every boss hall; the largest is the Clockmaker's
    for s in places:
        if s["tier"] == 2:
            d, m, k = int(near[s["y"], s["x"]]), D.at_chunk(s["x"], s["y"]), 1.55 if s["mob"] == "the_clockmaker" else 1.0
            p = lambda r, a, z=.014: (s["x"] + k * r * math.cos(a), s["y"] + k * r * math.sin(a), z)
            tone, soft_tone = tuple(np.clip(LIGHT[d] * .62, 0, 1)) + (.6,), tuple(FLOOR[d] * .32) + (1.0,)
            for i in range(48):
                a, b = i * math.tau / 48, (i + 1) * math.tau / 48
                m.poly([p(0, a, .008), p(6.4, a, .008), p(6.4, b, .008)], [spot(PLAIN, 1, 1)] * 3, [soft_tone] * 3)
                for r0, r1 in ((6.1, 6.45), (4.3, 4.4)):
                    m.poly([p(r0, a), p(r1, a), p(r1, b), p(r0, b)], [spot(PLAIN, 1, 1)] * 4, [tone] * 4)
            def bar(a, r0, r1, w, z=.014, t=0.0):
                q = lambda r, o: (p(r, a, z)[0] - math.sin(a) * o * k, p(r, a, z)[1] + math.cos(a) * o * k, z)
                m.poly([q(r0, t - w), q(r1, t - w), q(r1, t + w), q(r0, t + w)], [spot(PLAIN, 1, 1)] * 4, [tone] * 4)
            for i in range(12):
                for t in {0: (-.3, 0, .3)}.get(i % 3, (0,)):
                    bar(i * math.tau / 12, 4.7, 5.8, .09, t=t)
            bar(math.radians(45 + 60), -.6, 2.9, .17, .02)
            bar(math.radians(45 - 6), -.8, 4.0, .11, .024)

    canal = D.Mesh()
    for y, x in np.argwhere(liquid):
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        canal.poly([(*place(*p), -.45) for p in c], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)
    save = {}
    for name, m in [(f"{a}_{b}", m) for (a, b), m in sorted(D.chunks.items())] + [("Canal", canal)]:
        v = np.array(m.v, np.float32)
        v = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1)
        save[name + "|v"], save[name + "|uv"], save[name + "|c"] = v, np.array(m.uv, np.float32), np.array(m.c, np.float32)
    np.savez_compressed(os.path.join(DIR, "meridian_level.npz"), **save)
    sizes = {k[:-2]: len(v) // 3 for k, v in save.items() if k.endswith("|v")}
    print(len(D.chunks), "pieces,", sum(sizes.values()), "triangles, the largest", max(sizes.values()), "| houses", houses, "towers", len(towers), "lamps", len(posts), "things", len(crowd) - len(posts), "arches", len(beams), "canal", sizes["Canal"])


if __name__ == "__main__":
    main()
