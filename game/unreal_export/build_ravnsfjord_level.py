"""The 3D level of Ravnsfjord, the frozen fjords, from its walk map: one light model per 32 m, all with one painted picture.

1. python game/unreal_export/build_ravnsfjord_level.py      picture, models as numbers (ravnsfjord_level.npz)
2. blender -b --python game/unreal_export/export_ravnsfjord_level.py      the FBX files (or a preview with -- --look out.png,x,y,size)
3. import_dungeon_level.py and build_level_dungeon.py in the open editor with MAP = "ravnsfjord"

Uses the shapes of build_dungeon_level.py. The default camera looks to +x +y, so cliffs, trees and houses in front of a way are low and get higher
the further they stand from it (free). Alpha of a colour: 1 plain, 0 glows. Heights are only a picture: the ways are all at height 0.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import build_dungeon_level as D
from build_dungeon_level import CELL, CLOTH, METAL, PAD, PLAIN, SIDE, X, Y, blocks, prism, rgb, slab, soft, spot, surface

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "ravnsfjord")
D.DIR, D.DIM = DIR, .62
rnd, rng = random.Random(6), np.random.default_rng(6)
AREAS = ["Whitefang Woods", "Reaver Strand", "The Frozen Fleet", "Runestone Heights", "Troll Wastes", "Jarl's Hold", "Serpent's Basin"]          # 7: the camp
SNOW, ROCK, TROD, LOGS, ROOF, ICEWALL, PINE, PLANK = 7, 8, 9, 10, 11, 12, 13, 14
FLOOR_OF = [0, 1, 2, 3, 4, 5, 6, 1]
CAP = [3.2, 3.6, 4.2, 6.6, 7.6, 4.4, 7.0, 3.2]          # how high the cliffs get
TREES = [1.75, 2.8, 4.2, 3.2, 3.6, 2.9, 7.0, 2.4]          # metres between pines
FIRE, RUNE = rgb("ff9a44"), rgb("6fdcff")
LIGHT = [FIRE, FIRE, rgb("7fd0ff"), RUNE, rgb("8fc4ff"), FIRE, rgb("4fd0ff"), rgb("ffa850")]
SNOWY = np.array((.80, .90, 1.05))
EARTH = np.array((.88, .66, .47))
WOOD = rgb("8a6040")
DUSK = np.array((.88, .96, 1.10))
TAU = math.tau


def picture():
    c = [None] * 16
    n, m = soft(9, 1), soft(28, 2)
    snow = rgb("8e9fb2")
    drift = soft(5, 3)
    prints = np.zeros((CELL, CELL))                                                             # animal tracks
    r = np.random.default_rng(12)
    for a, b, da, db in ((.5, .2, .18, .30), (2.9, .1, -.12, .31)):
        for i in range(13):
            u, v = (a + da * i + (.1 if i % 2 else 0)) % 4, (b + db * i) % 4
            prints[np.hypot((X - u + 2) % 4 - 2, ((Y - v + 2) % 4 - 2) * .75) < .065] = 1
    c[0] = surface(snow, 1 + n * .045 + m * .04 - prints * .22, seed=1)
    twigs = (soft(2.2, 4) > 2.3)[..., None]
    c[0] = np.where(twigs, c[0] * .62, c[0])
    peb = np.clip(soft(3.0, 5) - 1.0, 0, 1)
    mud = np.clip(soft(20, 6) - .3, 0, 1)[..., None]
    c[1] = surface(snow * .97, 1 + n * .05 - peb * .22, seed=2) * (1 - mud * .35) + rgb("75685a") * mud * .35
    crack = np.minimum(abs(soft(24, 13)), abs(soft(19, 14)))
    c[2] = surface(rgb("6d9ab4"), 1 + soft(26, 15) * .05 + (crack < .03) * .30, seed=3, grain=.015)
    dust = np.clip(soft(16, 16) - .4, 0, 1)[..., None]
    c[2] = c[2] * (1 - dust * .45) + rgb("8faabd") * dust * .45
    t, j = blocks(1, 1, .5, 17, .035, .06)
    cover = np.clip(soft(15, 18) * .9 + .35, 0, 1)[..., None]
    c[3] = surface(rgb("6c7486"), t, j, seed=4) * (1 - cover) + surface(snow, 1 + n * .04, seed=5) * cover
    wind = np.sin((Y * 2 + X * .5 + soft(26, 19) * .5) * math.pi)
    c[4] = surface(snow * .95, 1 + wind * .055 + m * .05, seed=6)
    t, j = blocks(.5, .4, .25, 20, .03, .05)
    cover = np.clip(soft(12, 21) * .9 - .1, 0, 1)[..., None]
    c[5] = surface(rgb("77706c"), t, j, seed=7) * (1 - cover) + surface(snow, 1 + n * .04, seed=8) * cover
    a, b = abs(soft(34, 22)), abs(soft(24, 23))
    c[6] = surface(rgb("3f7896"), 1 + soft(34, 24) * .07 + (a < .03) * .55 + (b < .015) * .25, seed=9, grain=.015)
    c[SNOW] = surface(rgb("93a8bd"), 1 + drift * .03 + m * .06, seed=10, grain=.03)
    tall = ndi.gaussian_filter(np.random.default_rng(25).random((CELL, CELL)), (26, 17), mode="wrap")
    tall = (tall - tall.mean()) / tall.std()
    ledge = np.clip(soft(15, 26) * .9 + np.cos(Y * math.pi) * .5 - .9, 0, 1)[..., None]
    c[ROCK] = surface(rgb("68707f"), 1 + tall * .10 + soft(9, 27) * .05, abs(tall) < .03, seed=11, joint_k=.75) * (1 - ledge) + rgb("a3b6c8") * ledge
    c[TROD] = surface((.62, .62, .62), 1 + soft(12, 28) * .05 + soft(3, 29) * .035 - (soft(3, 30) > 1.7) * .13, seed=12)
    row = (Y % .5) / .5
    c[LOGS] = surface(rgb("8a6648"), (.62 + .5 * np.sin(row * math.pi)) * (1 + soft(4, 31) * .05), row < .06, seed=13, joint_k=.5)
    t, j = blocks(.4, .5, .5, 32, .02, .05)
    cover = np.clip(soft(14, 33) * .8 + (1.6 - Y) * .9, 0, 1)[..., None]                        # more snow towards the ridge
    c[ROOF] = surface(rgb("6d5444"), t * (.8 + .4 * (Y % .5)), j, seed=14, joint_k=.55) * (1 - cover) + surface(rgb("9db2c6"), 1 + n * .03, seed=15) * cover
    c[ICEWALL] = surface(rgb("77a5bf"), 1 + tall * .10 + (abs(soft(26, 34)) < .03) * .25, seed=16, grain=.02)
    needle = np.sin((X * 9 + soft(5, 35) * 1.2) * math.pi) * .10 + soft(2.5, 36) * .08
    cover = np.clip(soft(8, 37) * .8 + .25 + (1.2 - (Y % 2)) * .35, 0, 1)[..., None]
    c[PINE] = surface(rgb("30524e"), 1 + needle, seed=17) * (1 - cover) + rgb("a2b8c8") * cover
    t, j = blocks(4, 1 / 3, 1.7, 38, .025, .03)
    c[PLANK] = surface(rgb("7a5a3e"), t + np.sin(X * 3 + soft(20, 39) * 2) * .05, j, seed=18)
    fine, h = np.ones((CELL, CELL, 3)) * .92, CELL // 2
    weave = abs(((X[:h, h:] * 4 + np.sin(Y[:h, h:] * math.pi * 2) * .8) % 1) - .5)               # carved wood
    fine[:h, h:] = rgb("a57a50") * (.70 + .7 * weave)[..., None]
    fine[h:, :h] = np.where(((X[h:, :h] % .5) < .25)[..., None], rgb("b9c4c8"), rgb("386a8c")) * (1 + soft(10, 40)[h:, :h, None] * .05)
    t, j = blocks(1, 1, 0, 41, .03, .05)
    fine[h:, h:] = surface(rgb("8d98a2"), t, j, grain=.08, seed=19)[h:, h:]
    c[15] = fine
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap" if i != 15 else "edge")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "ravnsfjord_surfaces.png"))


CARVED = (15, 1)
RUNES = [[[(-.35, -1), (-.35, 1)], [(-.35, .1), (.45, .55)], [(-.35, .55), (.45, 1)]], [[(-.35, -1), (-.35, 1), (.4, .5), (-.35, .05), (.45, -1)]], [[(-.45, -1), (-.45, 1)], [(.45, -1), (.45, 1)], [(-.45, .3), (.45, -.2)]],
         [[(-.45, -1), (-.45, 1), (.45, .1)], [(.45, -1), (.45, 1), (-.45, .1)]], [[(.35, .8), (-.35, 0), (.35, -.8)]], [[(-.45, -.9), (-.45, .9), (.45, -.9), (.45, .9), (-.45, -.9)]]]


def face(at, pts, region, uvs, cols, out, alpha=1.0):
    """A flat piece that looks towards out. cols: a colour each, or one for all."""
    c = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
    if len(np.shape(cols)) == 1:
        cols = [cols] * len(pts)
    cols = [tuple(np.clip(k, 0, 1)) + (alpha,) for k in cols]
    uv = [spot(region, *p) for p in uvs]
    if np.dot(c, out) < 0:
        pts, uv, cols = pts[::-1], uv[::-1], cols[::-1]
    D.at_chunk(*at).poly([tuple(p) for p in pts], uv, cols)


def rune(x, y, z, high, nx, ny, sign, k=1.0):
    """A glowing sign on a wall that looks to (nx, ny)."""
    n, t = np.array((nx, ny, 0.0)), np.array((-ny, nx, 0.0))
    for line in RUNES[sign % len(RUNES)]:
        for a, b in zip(line, line[1:]):
            p, q = [np.array((x, y, z)) + t * u * high * .45 + np.array((0, 0, v * high / 2)) for u, v in (a, b)]
            w = np.cross(n, (q - p) / np.linalg.norm(q - p)) * high * .055
            face((x, y), [p - w, q - w, q + w, p + w], PLAIN, [(1, 1)] * 4, RUNE * k, n, .0)


def main():
    picture()
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
    data, plan = json.load(open(os.path.join(DIR, "places.json"))), json.load(open(os.path.join(DIR, "blueprint.json")))
    places, (cx, cy) = data["places"], data["camp"]
    walk, low, tunnel, bridge, safe = (att & 4) == 0, (att & 8) > 0, (att & 32) > 0, (att & 64) > 0, (att & 1) > 0
    yy, xx = np.mgrid[0:256, 0:256]
    floor = walk.copy()
    for kind, x, y, s in plan["things"]:
        floor[y - s:y + s + 1, x - s:x + s + 1] = True
    near = np.array([AREAS.index(a["area"]) for a in data["areas"]])[np.stack([np.hypot(xx - a["x"], yy - a["y"]) for a in data["areas"]]).argmin(0)]
    boss = {s["mob"]: s for s in places if s["tier"] == 2}
    sx, sy = boss["frost_serpent"]["x"], boss["frost_serpent"]["y"]
    jx, jy = boss["jarl_ragnar"]["x"], boss["jarl_ragnar"]["y"]
    fx, fy = boss["hels_ferrywoman"]["x"], boss["hels_ferrywoman"]["y"]
    near[np.hypot(xx - sx, yy - sy) < 38] = 6
    near[np.hypot(xx - cx, yy - cy) < 28] = 7
    hall = (abs(xx - jx) <= 18) & (abs(yy - jy) <= 14)
    liquid = low & ~floor
    ice = floor & np.isin(near, (2, 6)) & ~bridge
    wide_wet = ndi.binary_closing(np.pad(liquid, 12), iterations=11)[12:-12, 12:-12]          # a crossing between two waters is ice
    ice |= floor & (near == 4) & wide_wet & ~bridge
    block = ~(floor | liquid)
    out, edge = ndi.distance_transform_edt(~floor), ndi.distance_transform_edt(block)
    free = np.full((256, 256), 40.0)                              # how far behind a tile, as the camera sees it, the next way begins
    for dx, dy in ((.707, .707), (.87, .5), (.5, .87)):
        for t in np.arange(.5, 30, .5):
            a, b = np.clip((xx + dx * t + .5).astype(int), 0, 255), np.clip((yy + dy * t + .5).astype(int), 0, 255)
            free = np.where(floor[b, a] & (free > t), t, free)
    limit = lambda x, y: .75 + (free[min(255, int(round(y))), min(255, int(round(x)))] - .5) * .95

    # ---- houses: where, before the ground is made, because they stand on level ground ----------------------------------
    houses, yard = [], np.zeros((256, 256), bool)
    order = [(x, y) for y in range(4, 244) for x in range(4, 244) if block[y, x] and near[y, x] in (1, 5, 7) or (block[y, x] and near[y, x] == 3 and np.hypot(x - 228, y - 108) < 30)]
    order.sort(key=lambda p: (round(out[p[1], p[0]] / 2), rnd.random()))
    for want in ((14, 7), (7, 14), (11, 6), (6, 11), (9, 6), (6, 9), (7, 5), (5, 7)):
        for x, y in order:
            w, l = want
            part = (slice(y - 1, y + l + 1), slice(x - 1, x + w + 1))
            if x + w > 251 or y + l > 251 or not block[part].all() or yard[part].any() or out[y + l // 2, x + w // 2] > 13:
                continue
            if edge[y:y + l, x:x + w].min() < 1.6 or rnd.random() < .45:
                continue
            top = min(.55 + free[y:y + l, x:x + w].min() * .95, 7.4)
            if top < 3.1 + min(w, l) * .16:
                continue
            yard[part] = True
            houses.append((x, y, w, l, top))

    # ---- the ground: ways at 0, cliffs in steps with snow on them ---------------------------------------------------------
    kind = np.where(floor, 0, np.where(liquid, 1, 2))
    K = np.pad(kind, 1, constant_values=2)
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
    keep = {c for c in links if hall[min(255, max(0, c[1] - 1)):c[1] + 1, min(255, max(0, c[0] - 1)):c[0] + 1].any()}
    for _ in range(4):
        pos.update({c: pos[c] * .5 + (pos[n[0]] + pos[n[1]]) * .25 for c, n in links.items() if len(n) == 2 and c not in keep})
    place = lambda i, j: tuple(pos.get((i, j), (i, j)))
    corner = lambda a, f: f(f(np.pad(a, 1, mode="edge")[:-1, :-1], np.pad(a, 1, mode="edge")[1:, 1:]), f(np.pad(a, 1, mode="edge")[:-1, 1:], np.pad(a, 1, mode="edge")[1:, :-1]))
    cap = ndi.gaussian_filter(np.array(CAP)[near], 4)
    rough = ndi.gaussian_filter(rng.random((256, 256)), 2.4)
    rough = (rough - rough.mean()) / rough.std()
    h = np.minimum(np.minimum(.30 + free * .62, cap + rough * .5), .5 + out * 1.35 + rough * .35)
    shore = ndi.distance_transform_edt(~liquid)
    h = np.minimum(h, .5 + shore * 1.2)
    H = np.maximum(corner(np.where(block, h, 99), np.minimum), .32)
    step = 2.0
    q = H / step
    f = np.clip((q % 1 - .30) / .40, 0, 1)
    H = np.maximum(step * (np.floor(q) + f * f * (3 - 2 * f)), .32) + corner(rough, np.maximum) * .06
    for x, y, w, l, top in houses:
        H[y - 1:y + l + 2, x - 1:x + w + 2] = .42
    H = np.maximum(H, .30)
    # pieces of 2 x 2 tiles inside; the corners between lie on their edges
    coarse = np.zeros((128, 128), bool)
    same = np.where(floor, 100 + near + 10 * tunnel + 20 * bridge + 40 * ice + 200 * hall, np.where(liquid, 1, 2))
    d_edge = ndi.distance_transform_cdt(np.pad(np.ones((256, 256), bool), 1) & (ndi.maximum_filter(np.pad(kind, 1, mode="edge"), 3) == ndi.minimum_filter(np.pad(kind, 1, mode="edge"), 3)))[1:-1, 1:-1]
    for b in range(128):
        for a in range(128):
            s = same[2 * b:2 * b + 2, 2 * a:2 * a + 2]
            coarse[b, a] = (s == s[0, 0]).all() and d_edge[2 * b:2 * b + 2, 2 * a:2 * a + 2].min() >= 1
    for b, a in np.argwhere(coarse):
        if block[2 * b, 2 * a]:
            i, j = 2 * a, 2 * b
            H[j, i + 1], H[j + 2, i + 1] = (H[j, i] + H[j, i + 2]) / 2, (H[j + 2, i] + H[j + 2, i + 2]) / 2
            H[j + 1, i], H[j + 1, i + 2] = (H[j, i] + H[j + 2, i]) / 2, (H[j, i + 2] + H[j + 2, i + 2]) / 2
    Hs = lambda x, y: float(ndi.map_coordinates(H, [[min(255.9, max(0, y))], [min(255.9, max(0, x))]], order=1)[0])

    # ---- lights ------------------------------------------------------------------------------------------------------------
    edges = [(x, y, dx, dy) for y in range(2, 254) for x in range(2, 254) if floor[y, x] and not tunnel[y, x] and not bridge[y, x]
             for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) if block[y + dy, x + dx]]
    rnd.shuffle(edges)
    posts = []
    gap = [10, 8.5, 9, 7.5, 11, 7, 7, 7.5]
    for x, y, dx, dy in edges:
        d = int(near[y, x])
        if hall[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any() or yard[y + dy * 2, x + dx * 2]:
            continue
        if all(math.hypot(x - a, y - b) > gap[d] for a, b, *_ in posts):
            posts.append((x, y, dx, dy, d))
    lamps = [(x + dx * .5, y + dy * .5, 5.5, .62 if d != 4 else .40, LIGHT[d]) for x, y, dx, dy, d in posts]
    lamps += [(s["x"], s["y"], (6, 7, 14)[s["tier"]], (.10, .16, .30)[s["tier"]], LIGHT[AREAS.index(s["region"])]) for s in places]
    glowing = {"menhir": (5, .55, RUNE), "spire": (5.5, .6, LIGHT[6]), "shard": (5, .5, LIGHT[2]), "post": (4.5, .55, FIRE), "hearth": (9, .9, FIRE), "fire": (13, 1.0, FIRE)}
    lamps += [(x, y, *glowing[k]) for k, x, y, s in plan["things"] if k in glowing]
    arches = []
    for line in plan["tunnels"]:
        last = None
        for a, b in zip(line, line[1:]):
            if tunnel[int(round(a[1])), int(round(a[0]))] and (last is None or math.dist(a, last) > 3.6):
                last = a
                arches.append((*a, math.atan2(b[1] - a[1], b[0] - a[0])))
                lamps.append((*a, 4.5, .55, LIGHT[6]))
    light = np.zeros((257, 257, 3))
    J, I = np.mgrid[0:257, 0:257] - .5
    for x, y, r, k, col in lamps:
        light += (np.clip(1 - np.hypot(I - x, J - y) / r, 0, 1) ** 1.3 * k)[..., None] * col
    light = np.minimum(light, 1.2)
    corner_d = ndi.distance_transform_edt(np.pad(floor, 1))[1:, 1:]
    ao = .72 + .28 * np.clip(corner_d / 2.2, 0, 1)
    ground = lambda i, j: tuple(np.clip(.44 * ao[j, i] * DUSK + light[j, i] * .42 * ao[j, i], 0, 1)) + (1.0,)
    glow = lambda x, y: light[min(256, max(0, int(round(y + .5)))), min(256, max(0, int(round(x + .5))))]
    gy, gx = np.gradient(H)
    run_y = ndi.gaussian_filter(abs(gy), 3) > ndi.gaussian_filter(abs(gx), 3)
    sun = 1.0 + np.clip(gx * .30 + gy * .14, -.32, .30)          # a slope that looks to the left of the picture is bright

    def top(i, j, k=1.0):
        return tuple(np.clip((.43 * DUSK * sun[j, i] * (.94 + .012 * H[j, i]) + light[j, i] * .32) * k, 0, 1)) + (1.0,)

    def floor_region(x, y):
        return PLANK if bridge[y, x] or hall[y, x] else 6 if tunnel[y, x] else (6 if near[y, x] == 6 else 2) if ice[y, x] else (4 if near[y, x] == 6 else 1 if near[y, x] == 2 else FLOOR_OF[near[y, x]])

    pool = D.Mesh()

    def tile(x, y, n):
        c = [(x, y), (x + n, y), (x + n, y + n), (x, y + n)]
        if liquid[y, x]:
            pool.poly([(*place(*p), -.55) for p in c], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)
            return
        u, v = x % 4, y % 4
        flat = [(u, v), (u + n, v), (u + n, v + n), (u, v + n)]
        if floor[y, x]:
            r = floor_region(x, y)
            if r == PLANK and bridge[y, x] and not hall[y, x]:
                flat = [(b, a) for a, b in flat]
            D.at_chunk(x, y).poly([(*place(*p), 0.0) for p in c], [spot(r, *p) for p in flat], [ground(*p) for p in c])
            return
        z = [H[p[1], p[0]] for p in c]
        steep = (max(z) - min(z)) / n > .75
        if steep:
            r = ICEWALL if near[y, x] in (2, 6) else ROCK
            along = run_y[y, x]          # the slope runs along y
            flat = [((p[0] - x if along else p[1] - y) + (u if along else v), 4 - min(3.9, h_ * .45)) for p, h_ in zip(c, z)]
        else:
            r = SNOW
        # split along the diagonal that lies more level
        pts, uv, col = [(*place(*p), h_) for p, h_ in zip(c, z)], [spot(r, *p) for p in flat], [top(*p, .92 if steep else 1.0) for p in c]
        if abs(z[0] - z[2]) > abs(z[1] - z[3]):
            pts, uv, col = pts[1:] + pts[:1], uv[1:] + uv[:1], col[1:] + col[:1]
        D.at_chunk(x, y).poly(pts, uv, col)

    for b in range(128):
        for a in range(128):
            if coarse[b, a]:
                tile(2 * a, 2 * b, 2)
            else:
                for k in range(4):
                    tile(2 * a + k % 2, 2 * b + k // 2, 1)
    # the walls along every edge
    for y in range(1, 255):
        for x in range(1, 255):
            for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (0, 1, (x, y + 1), (x + 1, y + 1)), (-1, 0, (x, y), (x, y + 1)), (0, -1, (x + 1, y), (x, y))):
                one, two = kind[y, x], kind[y + dy, x + dx]
                if not ((one == 0 and two == 2) or (one == 1 and two in (0, 2))):
                    continue
                d = int(near[y, x])
                z0 = 0.0 if one == 0 else -1.0
                za, zb = (H[a[1], a[0]], H[b[1], b[0]]) if two == 2 else (0.0, 0.0)
                pa, pb, side = place(*a), place(*b), 1.0 if dx else .80
                wood = one == 0 and two == 2 and (d == 5 or d == 7)
                r = LOGS if wood else ICEWALL if d in (2, 6) or (two == 0 and ice[y + dy, x + dx]) else PLANK if two == 0 and bridge[y + dy, x + dx] else ROCK
                u = (y if dx else x) % 4
                k = [tuple(np.clip((DUSK * .46 + light[p[1], p[0]] * .55) * q * side, 0, 1)) + (1.0,) for p, q in ((a, .62), (b, .62), (b, 1.12), (a, 1.12))]
                uv = [(u, za - z0), (u + 1, zb - z0), (u + 1, 0), (u, 0)] if not wood else [(za, u), (zb, u + 1), (0, u + 1), (0, u)]
                D.at_chunk(x, y).poly([(*pa, z0), (*pb, z0), (*pb, zb), (*pa, za)], [spot(r, min(4, p), min(4, q)) for p, q in uv], k)
                if two == 0 and ice[y + dy, x + dx]:                     # a bright rim where the ice ends
                    def inner(c):
                        n_ = links[c]
                        t = np.subtract(place(*n_[1]), place(*n_[0])) if len(n_) == 2 else np.array((dy, dx), float)
                        n_ = np.array((-t[1], t[0])) / max(1e-6, np.hypot(*t))
                        return np.array(place(*c)) + n_ * (.34 if n_ @ (dx, dy) > 0 else -.34)
                    face((x, y), [(*pa, .012), (*pb, .012), (*inner(b), .012), (*inner(a), .012)], PLAIN, [(1, 1)] * 4, np.array((.34, .45, .52)), (0, 0, 1))

    # ---- trodden ways --------------------------------------------------------------------------------------------------------
    dirt = lambda x, y, k: np.clip(.44 * DUSK + glow(x, y) * .42, 0, 1) * k
    def cover(x, y):
        """The colour of the middle and of the rim of a way, so that the rim is the colour of the ground beside it."""
        a, b = min(255, max(0, int(x))), min(255, max(0, int(y)))
        if not floor[b, a] or bridge[b, a] or tunnel[b, a] or hall[b, a] or ice[b, a] or any(math.hypot(x - q["x"], y - q["y"]) < 10 for q in boss.values()):
            return None
        return (EARTH, SNOWY * (1.05 if near[b, a] in (0, 1, 4, 7) else .98))
    for n, line in enumerate(plan["paths"]):
        pts = np.array(line) + .5                                 # tiles are drawn from their corner
        t = np.gradient(pts, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
        side = np.stack([-t[:, 1], t[:, 0]], 1)
        wide = ndi.gaussian_filter1d(rng.normal(0, 1, (4, len(pts))), 1.0, axis=1) * .30
        off = np.stack([-2.9 + wide[0], -1.7 + wide[1] * .7, 1.7 + wide[2] * .7, 2.9 + wide[3]])
        z = .014 + .003 * (n % 5)
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        on = [cover(*q) for q in pts]
        gone = [i for i in range(len(pts)) if on[i] is None]
        for i in range(len(pts)):                                 # the way fades where it ends
            k = min([1.0] + [max(0, abs(length[i] - length[g]) - 1.8) / 3.5 for g in gone])
            if on[i] is not None:
                on[i] = (on[i][0] * k + on[i][1] * (1 - k), on[i][1])
        for i in range(len(pts) - 1):
            c0, c1 = on[i], on[i + 1]
            if c0 is None or c1 is None:
                continue
            v0 = length[i] % 4
            v1 = v0 + length[i + 1] - length[i]
            if v1 > 4:
                v0, v1 = v0 - (v1 - 4), 4
            for s in range(3):
                p = [(*(pts[i] + side[i] * off[s, i]), z), (*(pts[i] + side[i] * off[s + 1, i]), z), (*(pts[i + 1] + side[i + 1] * off[s + 1, i + 1]), z), (*(pts[i + 1] + side[i + 1] * off[s, i + 1]), z)]
                rim = [s == 0, s == 2, s == 2, s == 0]
                col = [dirt(q[0], q[1], c[1] if r else c[0]) for q, r, c in zip(p, rim, (c0, c0, c1, c1))]
                u = (0, .6, 3.4, 4)
                face(pts[i], p, TROD, [(u[s], v0), (u[s + 1], v0), (u[s + 1], v1), (u[s], v1)], col, (0, 0, 1))

    def disc(x, y, radii, cols, z, n=26, region=TROD, wob=.0, alpha=1.0):
        """A flat round patch from rings."""
        w = [1 + rnd.uniform(-wob, wob) for _ in range(n)]
        P = lambda r, i: (x + r * w[i % n] * math.cos(i * TAU / n), y + r * w[i % n] * math.sin(i * TAU / n), z)
        uv = lambda p: (2 + (p[0] - x) / radii[-1] * 1.9, 2 + (p[1] - y) / radii[-1] * 1.9) if region == TROD else (1, 1)
        for i in range(n):
            tri = [(x, y, z), P(radii[0], i), P(radii[0], i + 1)]
            face((x, y), tri, region, [uv(p) for p in tri], [cols[0]] * 3, (0, 0, 1), alpha)
            for k in range(1, len(radii)):
                q = [P(radii[k - 1], i), P(radii[k], i), P(radii[k], i + 1), P(radii[k - 1], i + 1)]
                face((x, y), q, region, [uv(p) for p in q], [cols[k - 1], cols[k], cols[k], cols[k - 1]], (0, 0, 1), alpha)
    for s in places:
        c = cover(s["x"], s["y"])
        if c and s["tier"] < 2:
            r = 5.6 if s["count"] == 10 else 4.6 if s["tier"] == 0 else 3.6
            disc(s["x"] + .5, s["y"] + .5, (r, r + 1.9), [dirt(s["x"], s["y"], k) for k in c], .034, wob=.05)
    disc(cx + .5, cy + .5, (8.5, 11), [dirt(cx + 9, cy, EARTH) , dirt(cx + 11, cy, SNOWY)], .034, 34, wob=.035)

    # ---- things ----------------------------------------------------------------------------------------------------------------
    def flame(x, y, z, k=1.0, col=FIRE):
        prism(x, y, [(z, .07 * k), (z + .16 * k, .18 * k), (z + .62 * k, 0)], 6, PLAIN, col, .0, rnd.random())
        prism(x - .05, y - .05, [(z, .03 * k), (z + .1 * k, .1 * k), (z + .34 * k, 0)], 5, PLAIN, np.array((1, .95, .8)), .0)

    def crystals(x, y, z, k, n, glow_=.55, wide=.5):
        for i in range(n):
            a, r = rnd.random() * TAU, rnd.uniform(.0, wide) * k
            h_, w = k * rnd.uniform(.7, 1.5) * (1.25 if i == 0 else 1), k * rnd.uniform(.20, .32)
            col = np.array((.24, .50, .66)) * rnd.uniform(.75, 1.1)
            prism(x + r * math.cos(a), y + r * math.sin(a), [(z - .1, w * .75), (z + h_ * .68, w), (z + h_, 0)], 5, PLAIN, col, glow_, rnd.random() * 6, (math.cos(a) * .22 * (i > 0), math.sin(a) * .22 * (i > 0)), .55)

    def pine(x, y, z, high):
        r, green = high * rnd.uniform(.25, .31), np.array((.62, .72, .74)) * rnd.uniform(.78, 1.08)
        turn, m = rnd.random() * 6, D.at_chunk(x, y)
        g = glow(x, y) * .25
        layers = ((.10, 1.0, .56), (.36, .74, .80), (.62, .48, 1.0)) if high > 2.6 else ((.08, 1.0, .64), (.44, .66, 1.0))
        for a, w, b in layers:
            n = 6
            ring = [(x + r * w * math.cos(turn + i * TAU / n), y + r * w * math.sin(turn + i * TAU / n), z + high * a - (.12 if i % 2 else 0)) for i in range(n)]
            tip = (x, y, z + high * b)
            for i in range(n):
                mid = turn + (i + .5) * TAU / n
                k = .74 + .26 * math.cos(mid - math.radians(200))
                c0, c1 = tuple(np.clip(green * k * .72 + g, 0, 1)) + (1.0,), tuple(np.clip(green * k * 1.25 + g * .5, 0, 1)) + (1.0,)
                u = rnd.uniform(0, 2.4)
                m.poly([ring[i], ring[(i + 1) % n], tip], [spot(PINE, u, 1.9), spot(PINE, u + 1.4, 1.9), spot(PINE, u + .7, .1)], [c0, c0, c1])
        if high > 3.2:
            prism(x, y, [(z - .1, .14), (z + high * .13, .12)], 4, PLAIN, rgb("5a4232"), cap=False)

    def boulder(x, y, z, k):
        prism(x, y, [(z - .1, k), (z + k * .5, k * .85), (z + k * .85, k * .4)], 6, ROCK, np.array((1.1, 1.12, 1.2)), turn=rnd.random() * 6, cap=False)
        prism(x, y, [(z + k * .80, k * .52), (z + k * 1.02, k * .1)], 6, SNOW, np.array((1.25, 1.28, 1.3)), low=1)

    def runestone(x, y, z, high, wide, sign, signs=2):
        """A standing stone; its broad side looks at the camera."""
        prism(x, y, [(z - .1, wide), (z + high * .8, wide * .86), (z + high, wide * .45)], 4, ROCK, np.array((1.25, 1.3, 1.45)), low=.75)
        prism(x, y, [(z + high * .97, wide * .52), (z + high * 1.05, wide * .2)], 4, SNOW, np.array((1.3, 1.35, 1.4)), low=1)
        for i in range(signs):
            for nx, ny in ((-.7071, -.7071), (.7071, -.7071)) if i == 0 else ((-.7071, -.7071),):
                o = wide * .7071 + .03
                rune(x + nx * o, y + ny * o, z + high * (.62 - .34 * i), high * .27, nx, ny, sign + i)

    def shield(x, y, z, r, nx, ny, col):
        n, t = np.array((nx, ny, .0)), np.array((-ny, nx, 0.0))
        c = np.array((x, y, z))
        for k, o, tone in ((1.0, .0, rgb("8d98a2") * .7), (.86, .02, col), (.28, .05, rgb("a8b2ba"))):
            pts = [c + n * o + (t * math.cos(i * TAU / 10) + np.array((0, 0, 1)) * math.sin(i * TAU / 10)) * r * k for i in range(10)]
            face((x, y), pts, PLAIN, [(1, 1)] * 10, tone * .62, n)
    TONES = [rgb("a04838"), rgb("3f6f94"), rgb("b98f4a"), rgb("4c6e58"), rgb("c4beb0")]

    def dragon(x, y, z, a, k):
        """A carved dragon's neck and head that rises from (x, y, z) and looks along a."""
        c, s, tone = math.cos(a), math.sin(a), rgb("9a7048")
        prism(x, y, [(z, .20 * k), (z + .6 * k, .17 * k), (z + 1.15 * k, .15 * k)], 5, CARVED, tone * 1.5, turn=a, lean=(c * .30, s * .30))
        hx, hy = x + c * .55 * k, y + s * .55 * k
        slab(hx, hy, z + 1.02 * k, .75 * k, .30 * k, .30 * k, PLAIN, tone, a)
        slab(hx + c * .40 * k, hy + s * .40 * k, z + .98 * k, .34 * k, .22 * k, .20 * k, PLAIN, tone * .85, a)
        prism(hx - c * .30 * k, hy - s * .30 * k, [(z + 1.25 * k, .11 * k), (z + 1.75 * k, 0)], 4, PLAIN, rgb("c9b48c"), lean=(-c * .5, -s * .5))

    def ship(x, y, z, a, long, sail=True, shields=True, roll=0.0, pitch=0.0):
        """A longship; roll and pitch lay it over, as the ice has taken it."""
        c, s, n = math.cos(a), math.sin(a), 8
        wide = long * .135

        def P(u, v, h_):
            h2, v2 = h_ * math.cos(roll) + v * math.sin(roll), v * math.cos(roll) - h_ * math.sin(roll)
            h2 += u * math.sin(pitch)
            return np.array((x + u * c - v2 * s, y + u * s + v2 * c, z + h2))
        st = []
        for i in range(n + 1):
            t = -1 + 2 * i / n
            b = wide * max(.04, 1 - abs(t) ** 2.6)
            st.append((t * long / 2, b, .10 * long * abs(t) ** 3.2, .085 * long + .16 * long * abs(t) ** 3.6))
        lit = lambda q, k: np.clip((DUSK * .62 + glow(q[0], q[1]) * .5) * k, 0, 1)
        for i in range(n):
            (u0, b0, k0, g0), (u1, b1, k1, g1) = st[i], st[i + 1]
            for sd in (1, -1):
                out_ = P(0, sd, 0) - P(0, 0, 0)
                A, B, C_, E = P(u0, 0, k0 - .25), P(u1, 0, k1 - .25), P(u1, sd * b1, g1), P(u0, sd * b0, g0)
                k = .95 if out_[0] * -1 + out_[1] * -.3 > 0 else .70
                v0 = i % 2 * 2
                face((x, y), [A, B, C_, E], PLANK, [(v0, 1.5), (v0 + 2, 1.5), (v0 + 2, 0), (v0, 0)], [lit(A, k * .6), lit(B, k * .6), lit(C_, k * 1.25), lit(E, k * 1.25)], out_)
                face((x, y), [P(u0, 0, k0 + .22), P(u1, 0, k1 + .22), C_, E], PLANK, [(v0, 1), (v0 + 2, 1), (v0 + 2, 0), (v0, 0)], [lit(A, .62), lit(B, .62), lit(C_, .85), lit(E, .85)], -out_ + np.array((0, 0, .8)))
                if shields and 1 < i < n - 1:
                    q = P((u0 + u1) / 2, sd * ((b0 + b1) / 2 + .06), (g0 + g1) / 2 - .05)
                    shield(*q, long * .038, out_[0], out_[1], TONES[(i + (sd > 0)) % 5])
        for e in (-1, 1):
            q = P(e * long * .49, 0, .20 * long)
            dragon(q[0], q[1], q[2], a if e > 0 else a + math.pi, long * .095)
        foot, tip = P(0, 0, .0), P(0, 0, long * (.52 if sail else .36))
        prism(foot[0], foot[1], [(foot[2], .13), (tip[2], .09)], 5, PLAIN, WOOD, lean=tuple((tip[:2] - foot[:2]) / max(.1, tip[2] - foot[2])))
        if sail:
            b, z0, z1 = long * .19, long * .20, long * .48
            for sd in (1, -1):
                q = [P(.25, -b, z0), P(.25, b, z0), P(.1, b, z1), P(.1, -b, z1)]
                face((x, y), q, CLOTH, [(0, 1.9), (1.9, 1.9), (1.9, 0), (0, 0)], [lit(p, 1.1 if sd < 0 else .85) for p in q], (P(1, 0, 0) - P(0, 0, 0)) * sd)

    def longhouse(x0, y0, w, l, top_, z=.42):
        """A long house with a high roof that rises towards both ends, the ridge along the longer side."""
        x0, y0, w, l = x0 + .3, y0 + .3, w - .6, l - .6
        flip = w < l
        P = (lambda a, b, h_: (x0 + b, y0 + a, h_)) if flip else (lambda a, b, h_: (x0 + a, y0 + b, h_))
        A, B = (l, w) if flip else (w, l)
        eave = z + max(.8, min(1.5, (top_ - z) * .30))
        at = (x0 + w / 2, y0 + l / 2)
        g = glow(*at) * .4 + DUSK * .58
        ends = ((0, -1), (0, 1)) if flip else ((-1, 0), (1, 0))
        sides = ((-1, 0), (1, 0)) if flip else ((0, -1), (0, 1))
        lit = {(-1, 0): 1.0, (0, -1): .80, (1, 0): .62, (0, 1): .70}
        n = 4
        ridge = [top_ - .22 * (top_ - z) * (1 - (2 * i / n - 1) ** 2) for i in range(n + 1)]
        s = min(4, math.hypot(B / 2, top_ - eave))
        for sd, nrm in enumerate(sides):
            b0, b1 = (0, -.35) if sd == 0 else (B, B + .35)
            q = [P(0, b0, z), P(A, b0, z), P(A, b0, eave), P(0, b0, eave)]
            face(at, q, LOGS, [(0, 1.5), (4, 1.5), (4, 0), (0, 0)], [g * lit[nrm] * k for k in (.7, .7, 1.1, 1.1)], (*nrm, 0))
            for i in range(n):
                a0, a1 = -.35 + (A + .7) * i / n, -.35 + (A + .7) * (i + 1) / n
                q = [P(a0, b1, eave - .15), P(a1, b1, eave - .15), P(a1, B / 2, ridge[i + 1]), P(a0, B / 2, ridge[i])]
                face(at, q, ROOF, [(i % 2 * 2, s), (i % 2 * 2 + 2, s), (i % 2 * 2 + 2, 0), (i % 2 * 2, 0)], [g * lit[nrm] * k for k in (1.05, 1.05, 1.35, 1.35)], (*nrm, 1))
        for e, nrm in enumerate(ends):
            a = 0 if e == 0 else A
            q = [P(a, 0, z), P(a, B, z), P(a, B, eave), P(a, B / 2, ridge[0] - .1), P(a, 0, eave)]
            face(at, q, LOGS, [(0, 3), (3, 3), (3, 1.8), (1.5, 0), (0, 1.8)], g * lit[nrm] * 1.0, (*nrm, 0))
            o = -.04 if e == 0 else .04
            face(at, [P(a + o, B / 2 - .55, z), P(a + o, B / 2 + .55, z), P(a + o, B / 2 + .55, z + 1.25), P(a + o, B / 2 - .55, z + 1.25)], PLAIN, [(1, 1)] * 4, FIRE * .9 + .08, (*nrm, 0), .1)
            o *= 9
            for sd in (0, B):                                     # crossed boards with carved ends on the gable
                b2 = B / 2 + (B / 2 - sd) * .16
                q = [P(a + o, sd, eave - .1), P(a + o, sd, eave + .22), P(a + o, b2, ridge[0] + .75), P(a + o, b2, ridge[0] + .35)]
                for way in (1, -1):
                    face(at, q, PLAIN, [(1, 1)] * 4, rgb("a87c50") * lit[nrm] * .72, (nrm[0] * way, nrm[1] * way, 0))
        if A > 8:                                                 # a smoke hole with a warm light
            m = P(A / 2, B / 2, ridge[2] - .05)
            slab(m[0], m[1], m[2], .9, .9, .35, PLAIN, rgb("5a4232"))
            slab(m[0], m[1], m[2] + .35, .6, .6, .04, PLAIN, FIRE, alpha=.1)

    for q in houses:
        longhouse(*q)

    # torches, lanterns, stones and crystals along the ways
    crowd = []
    for n, (x, y, dx, dy, d) in enumerate(posts):
        wall = min(H[y + (dy > 0), x + (dx > 0)], H[y + 1 if dy >= 0 else y, x + 1 if dx >= 0 else x])
        px, py = (x + dx * 1.1, y + dy * 1.1) if wall < 1.5 else (x + dx * .42, y + dy * .42)
        z = Hs(px + .5, py + .5) if wall < 1.5 else 0.0
        X0, Y0 = px + .5, py + .5                                 # tiles are drawn from their corner
        crowd.append((X0, Y0))
        if d in (3,):
            if wall < 1.5:
                runestone(X0, Y0, z, rnd.uniform(1.5, 2.1), .52, n)
            else:                                                 # signs cut into the cliff
                e = place(*((x + 1, y) if dx > 0 else (x, y + 1) if dy > 0 else (x, y)))
                rune(x + .5 + dx * .36, y + .5 + dy * .36, 1.0, .95, -dx, -dy, n)
        elif d in (2, 6, 4):
            crystals(X0, Y0, z, (1.0 if d != 6 else 1.25) * (1 if wall < 1.5 else 1.15), 3 if d != 6 else 4, .45)
        else:
            prism(X0, Y0, [(z, .10), (z + 1.55, .07)], 5, PLAIN, WOOD)
            prism(X0, Y0, [(z + 1.45, .10), (z + 1.72, .24)], 6, PLAIN, np.array((.24, .24, .27)), cap=False)
            flame(X0, Y0, z + 1.62, 1.35)

    for kind_, x, y, s in plan["things"]:
        x, y = x + .5, y + .5
        if kind_ == "menhir":
            back = (x - boss["frost_giant"]["x"]) + (y - boss["frost_giant"]["y"]) > 0
            runestone(x, y, 0, 3.6 if back else 1.9, 1.15 if back else 1.0, x + y > 0 and int(x + y))
        elif kind_ == "spire":
            back = (x - sx) + (y - sy) > 0
            crystals(x, y, 0, 2.5 if back else 1.25, 5, .40, .55)
        elif kind_ == "shard":
            back = (x - fx) + (y - fy) > 0
            crystals(x, y, 0, 1.7 if back else 1.0, 4, .5, .6)
            for i in range(3):                                    # ribs of a broken hull between the ice
                prism(x + .6 * i - .6, y - .6 * i + .6, [(0, .13), (1.0, .11), (1.7 if back else 1.1, .05)], 4, PLAIN, WOOD * .8, lean=(.35, .35), turn=.6)
        elif kind_ == "post":
            prism(x, y, [(0, .46), (.3, .46), (.3, .34), (3.0, .30), (3.0, .42), (3.25, .42)], 6, CARVED, np.array((1.25, 1.1, 1.0)))
            dragon(x, y, 3.2, math.atan2(jy - y, jx - x), .9)
            flame(x - .36, y - .36, 1.7, 1.0)
        elif kind_ == "throne":
            slab(x, y, 0, 3, 3, .4, PLANK, np.array((1.5, 1.4, 1.3)))
            slab(x + .2, y, .4, 1.5, 1.7, .7, CARVED, np.array((1.3, 1.1, 1.0)))
            slab(x + .85, y, .4, .3, 2.1, 2.9, CARVED, np.array((1.4, 1.2, 1.0)))
            for q in (-1, 1):
                dragon(x + .85, y + q * .95, 3.0, math.pi, .8)
            shield(x + .68, y, 2.3, .62, -1, 0, TONES[1])
        elif kind_ == "hearth":
            slab(x, y, 0, 1.9, 2.9, .32, PLAIN, rgb("6a6c74"))
            for q in (-.8, 0, .8):
                flame(x, y + q, .32, 2.2)
        elif kind_ == "fire":
            for i in range(9):
                prism(x + 1.05 * math.cos(i * TAU / 9), y + 1.05 * math.sin(i * TAU / 9), [(0, .3), (.3, .2)], 5, PLAIN, np.array((.42, .42, .46)), turn=i)
            for a in (.4, 1.5, 2.6):
                slab(x, y, .12, 1.5, .2, .2, PLAIN, WOOD, a)
            flame(x, y, .25, 3.0), flame(x + .3, y - .25, .2, 1.8), flame(x - .35, y + .2, .2, 1.7)
        elif kind_ == "tent":
            a = math.atan2(cy - y, cx - x)
            prism(x, y, [(0, 2.4), (1.0, 1.95), (2.9, .12)], 6, CLOTH, np.array((1.0, .98, .94)), turn=a + math.pi / 6, low=.7)
            prism(x + 1.35 * math.cos(a), y + 1.35 * math.sin(a), [(0, .75), (1.6, .05)], 4, PLAIN, FIRE * .7, .2, turn=a, low=1)
            prism(x, y, [(2.7, .5), (3.0, .1)], 6, SNOW, np.array((1.3, 1.35, 1.4)), low=1)

    # the Jarl's hall: shields and banners on the back walls, a low rail in front
    for x in range(jx - 18, jx + 19, 4):
        z = H[jy + 15, x]
        if block[jy + 16, x]:
            slab(x + .5, jy + 15.6, 0, .5, .5, 3.4, CARVED, np.array((1.3, 1.1, 1.0)))
            shield(x + 2.5, jy + 14.92, 1.35, .62, 0, -1, TONES[(x // 4) % 5])
    for y in range(jy - 14, jy + 15, 4):
        if block[y, jx + 20]:
            slab(jx + 19.6, y + .5, 0, .5, .5, 3.4, CARVED, np.array((1.3, 1.1, 1.0)))
            shield(jx + 18.92, y + 2.5, 1.35, .62, -1, 0, TONES[(y // 4) % 5])

    # ribs of ice over the cave
    for x, y, a in arches:
        c, s = math.cos(a), math.sin(a)
        last = None
        for i in range(7):
            t = math.pi * i / 6
            q = np.array((x + .5 - s * 3.1 * math.cos(t), y + .5 + c * 3.1 * math.cos(t), -.5 + 3.4 * math.sin(t)))
            if last is not None:
                w = np.array((c, s, 0)) * .28
                up = np.array((-s * math.cos(t - .26), c * math.cos(t - .26), math.sin(t - .26)))
                for o, k in ((up, .95), (-up, .55)):
                    face((x, y), [last - w + o * .14, q - w + o * .14, q + w + o * .14, last + w + o * .14], ICEWALL, [(0, 1), (0, 0), (1, 0), (1, 1)], DUSK * k, o, .7)
                for o in (-1, 1):
                    face((x, y), [last + w * o - up * .14, q + w * o - up * .14, q + w * o + up * .14, last + w * o + up * .14], ICEWALL, [(0, 1), (0, 0), (1, 0), (1, 1)], DUSK * (.8 if o < 0 else .6), np.array((c, s, 0)) * o, .7)
            last = q

    # ---- ships -------------------------------------------------------------------------------------------------------------------
    wet_d = ndi.distance_transform_edt(liquid)
    ships = []
    def can(x, y, a, long):
        for t in np.linspace(-.5, .5, 7):
            p, q = x + math.cos(a) * long * t, y + math.sin(a) * long * t
            if not (3 < p < 252 and 3 < q < 252) or wet_d[int(q), int(p)] < 1.7:
                return False
        return all(math.hypot(x - b[0], y - b[1]) > 9 + (long + b[3]) * .2 for b in ships)
    cand = [(int(x), int(y)) for y, x in np.argwhere(wet_d > 2.4)]
    cand.sort(key=lambda p: (0 if math.hypot(p[0] - cx, p[1] - cy) < 34 else 1 if near[p[1], p[0]] == 2 else 2, rnd.random()))
    for x, y in cand:
        d = near[y, x]
        most = 3 if math.hypot(x - cx, y - cy) < 40 else 9 if d == 2 else 99
        n_here = sum((math.hypot(b[0] - cx, b[1] - cy) < 40) if most == 3 else near[int(b[1]), int(b[0])] == d for b in ships)
        if n_here >= (3 if most == 3 else 8 if d == 2 else 1 if d in (0, 1, 3, 4) else 2 if d == 5 else 0):
            continue
        for tries in range(8):
            a, long = rnd.random() * math.pi, rnd.uniform(9, 13)
            if can(x + .5, y + .5, a, long):
                room = limit(x, y)
                sail = room > long * .5 and d not in (2,) or (d == 2 and room > long * .5 and rnd.random() < .5)
                stuck = d == 2
                ships.append((x + .5, y + .5, a, long, sail, rnd.uniform(-.28, .28) if stuck else rnd.uniform(-.05, .05), rnd.uniform(-.12, .12) if stuck else 0))
                break
    for x, y, a, long, sail, roll, pitch in ships:
        ship(x, y, -.45, a, long, sail, True, roll, pitch)
        if near[int(y), int(x)] == 2:
            for i in range(5):
                t = rnd.uniform(-.5, .5) * long
                e = rnd.choice((-1, 1)) * long * .16
                prism(x + math.cos(a) * t - math.sin(a) * e, y + math.sin(a) * t + math.cos(a) * e, [(-.6, .9), (-.32, .75)], 5, 2, np.array((1.5, 1.55, 1.6)), turn=rnd.random() * 6)

    # floes and small icebergs
    floes = []
    for x, y in [(p[0] + rnd.random(), p[1] + rnd.random()) for p in rnd.sample([(int(b), int(a)) for a, b in np.argwhere(wet_d > 1.3)], int((wet_d > 1.3).sum()))]:
        r = rnd.uniform(.5, min(1.9, wet_d[int(y), int(x)] * .8))
        if any(math.hypot(x - a, y - b) < r + c + .7 for a, b, c in floes) or any(math.hypot(x - s[0], y - s[1]) < s[3] * .55 for s in ships) or len(floes) > 420 or rnd.random() < .3:
            continue
        floes.append((x, y, r))
        if r > 1.3 and limit(x, y) > 3 and rnd.random() < .18:
            prism(x, y, [(-.6, r), (.3, r * .8), (rnd.uniform(1.0, 2.0), r * .15)], 5, ICEWALL, np.array((1.25, 1.3, 1.3)), turn=rnd.random() * 6)
        else:
            prism(x, y, [(-.6, r), (-.36, r * .93)], rnd.choice((5, 6, 7)), 2 if r > .8 else PLAIN, np.array((1.35, 1.4, 1.42)) if r > .8 else np.array((.52, .64, .72)), turn=rnd.random() * 6)

    # ---- low things beside the ways, by area ------------------------------------------------------------------------------------
    strip = [(x + .5 + dx * 1.7, y + .5 + dy * 1.7, dx, dy, int(near[y, x])) for x, y, dx, dy in edges if not yard[min(255, y + 2 * dy), min(255, x + 2 * dx)] and not hall[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()]
    things = 0
    for x, y, dx, dy, d in strip:
        z = Hs(x, y)
        if z > 1.3 or any(math.hypot(x - a, y - b) < 3.0 for a, b in crowd) or rnd.random() < .25:
            continue
        crowd.append((x, y))
        things += 1
        pick, turn = rnd.random(), rnd.random() * 3
        if d in (1, 5, 7) and pick < .75:
            if pick < .25:
                prism(x, y, [(z, .32), (z + .4, .42), (z + .85, .32)], 8, PLANK, np.array((1.6, 1.5, 1.4)))
            elif pick < .45:
                slab(x, y, z, .85, .85, .7, PLANK, np.array((1.7, 1.6, 1.5)), turn)
            elif pick < .60:                                      # a rack of spears and a shield
                for i in (-.35, 0, .35):
                    prism(x + i, y - i, [(z, .04), (z + 1.5, .04), (z + 1.5, .09), (z + 1.85, 0)], 4, PLAIN, WOOD * 1.1, lean=(.12, .12))
                shield(x - .2, y - .2, z + .55, .45, -.7071, -.7071, TONES[things % 5])
            else:                                                 # a pile of logs
                for a, b in ((-.3, 0), (.3, 0), (0, .42)):
                    slab(x + a, y, z + b, .42, 1.8, .42, LOGS, np.array((1.4, 1.35, 1.3)))
        elif d == 4 and pick < .45:                               # ribs of something large
            for i in range(4):
                for q in (-1, 1):
                    prism(x + i * .55 - .8, y + q * .7, [(z - .1, .10), (z + .7, .09), (z + 1.15 - abs(i - 1.5) * .15, .02)], 4, PLAIN, rgb("d8d2c0"), lean=(0, -q * .45))
        elif d in (2, 6) or (d == 4 and pick < .7):
            crystals(x, y, z, .75, 3, .6)
        else:
            boulder(x, y, z, rnd.uniform(.4, .75))

    # ---- pines -------------------------------------------------------------------------------------------------------------------
    pines, grid = 0, {}
    spots = [(x + rnd.random(), y + rnd.random()) for y in range(1, 255) for x in range(1, 255) if block[y, x] and edge[y, x] > 1.2 and not yard[y, x]]
    rnd.shuffle(spots)
    for x, y in spots:
        a, b = int(x), int(y)
        d = int(near[b, a])
        gap_ = TREES[d] * (1.0 if out[b, a] < 7 else 1.35)
        cell = (int(x // 4), int(y // 4))
        close = [p for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for p in grid.get((cell[0] + i, cell[1] + j), ())]
        slope = np.ptp(H[b:b + 2, a:a + 2])
        z = Hs(x, y)
        room = min(limit(a, b) - z, 6.2)
        if slope > .8 or room < 1.3 or any(math.hypot(x - p, y - q) < gap_ for p, q in close):
            continue
        grid.setdefault(cell, []).append((x, y))
        pine(x, y, z - .05, min(room, rnd.uniform(2.6, 5.6)))
        pines += 1

    # ---- signs in the floor of the boss halls ---------------------------------------------------------------------------------------
    for s in places:
        if s["tier"] < 2:
            continue
        x, y, d, m = s["x"] + .5, s["y"] + .5, AREAS.index(s["region"]), s["mob"]
        def bar(a, r0, r1, w0, w1, z, col, al):
            p = lambda r, o: (x + r * math.cos(a) - o * math.sin(a), y + r * math.sin(a) + o * math.cos(a), z)
            face((x, y), [p(r0, -w0), p(r1, -w1), p(r1, w1), p(r0, w0)], PLAIN, [(1, 1)] * 4, col, (0, 0, 1), al)
        def ring(r0, r1, z, col, al, n=40):
            for i in range(n):
                a, b = i * TAU / n, (i + 1) * TAU / n
                face((x, y), [(x + r * math.cos(t), y + r * math.sin(t), z) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], PLAIN, [(1, 1)] * 4, col, (0, 0, 1), al)
        if m == "frost_serpent":                                  # the mark of the clock piece in the ice: a gear, and cracks that run out from it
            col = rgb("4fd0ff") * .75
            ring(6.6, 7.2, .02, col, .2, 48), ring(4.4, 4.6, .02, col, .2, 40)
            for i in range(12):
                bar(i * TAU / 12, 7.2, 8.2, .75, .55, .02, col, .2)
            for i in range(11):
                a, r, px, py = (i + .8) * TAU / 11 + rnd.uniform(-.1, .1), 8.8, 0, 0
                for k in range(6):
                    q0 = (x + r * math.cos(a), y + r * math.sin(a))
                    a2, r2 = a + rnd.uniform(-.09, .09), r + 2.0
                    q1 = (x + r2 * math.cos(a2), y + r2 * math.sin(a2))
                    w0, w1 = .22 * (1 - k / 6), .22 * (1 - (k + 1) / 6)
                    n0 = (-math.sin(a), math.cos(a))
                    face((x, y), [(q0[0] - n0[0] * w0, q0[1] - n0[1] * w0, .02), (q1[0] - n0[0] * w1, q1[1] - n0[1] * w1, .02), (q1[0] + n0[0] * w1 + .01, q1[1] + n0[1] * w1, .02), (q0[0] + n0[0] * w0, q0[1] + n0[1] * w0, .02)],
                         PLAIN, [(1, 1)] * 4, col, (0, 0, 1), .2)
                    a, r = a2, r2
        elif m == "jarl_ragnar":                                  # a woven carpet from the hearth to the throne
            for a, b, w, col in ((-16, 12, 2.6, rgb("22303f")), (-15.4, 11.4, 2.2, rgb("5a2622")), (-15, 11, 1.7, rgb("22303f"))):
                z = .02 + (2.6 - w) * .012
                q = [(x - b, y - w, z), (x - a - 4, y - w, z), (x - a - 4, y + w, z), (x - b, y + w, z)]
                face((x, y), q, PLAIN, [(1, 1)] * 4, col * .62, (0, 0, 1))
            ring(3.0, 3.3, .05, rgb("c9a25a") * .6, 1.0, 28)
        else:
            col = LIGHT[d] * .62
            ring(5.6, 5.85, .02, col, .5), ring(4.0, 4.1, .02, col, .5, 32)
            for i in range(8):                                    # signs between the rings
                a = i * TAU / 8
                for line in RUNES[i % 6]:
                    for (u0, v0), (u1, v1) in zip(line, line[1:]):
                        p, q = [np.array((x + (4.85 + v * .55) * math.cos(a) - u * .6 * math.sin(a), y + (4.85 + v * .55) * math.sin(a) + u * .6 * math.cos(a))) for u, v in ((u0, v0), (u1, v1))]
                        t = (q - p) / np.linalg.norm(q - p) * .07
                        w = np.array((-t[1], t[0]))
                        face((x, y), [(*(p - w), .02), (*(q - w), .02), (*(q + w), .02), (*(p + w), .02)], PLAIN, [(1, 1)] * 4, col, (0, 0, 1), .3)

    # rails of the bridges, mooring posts of the jetties
    rails = []
    for y, x in np.argwhere(ndi.binary_dilation(bridge) & liquid):
        if all(math.hypot(x - a, y - b) >= 1.9 for a, b in rails):
            rails.append((x, y))
            q = np.argwhere(bridge[max(0, y - 1):y + 2, max(0, x - 1):x + 2])
            if len(q):
                b, a = q.mean(0) + (max(0, y - 1), max(0, x - 1))
                prism(x + .5 + (a - x) * .45, y + .5 + (b - y) * .45, [(-1, .15), (.85, .13), (.95, .2), (1.1, .04)], 6, PLAIN, WOOD * 1.1)

    save = {}
    for name, m in [(f"{a}_{b}", m) for (a, b), m in sorted(D.chunks.items())] + [("Canal", pool)]:
        v = np.array(m.v, np.float32)
        v = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1)
        assert np.isfinite(v).all(), name
        save[name + "|v"], save[name + "|uv"], save[name + "|c"] = v, np.array(m.uv, np.float32), np.array(m.c, np.float32)
    np.savez_compressed(os.path.join(DIR, "ravnsfjord_level.npz"), **save)
    sizes = {k[:-2]: len(v) // 3 for k, v in save.items() if k.endswith("|v")}
    print(len(D.chunks), "pieces,", sum(sizes.values()), "triangles, the largest", max(sizes.values()), "| houses", len(houses), "ships", len(ships), "pines", pines, "floes", len(floes), "posts", len(posts), "things", things, "water", sizes["Canal"])


if __name__ == "__main__":
    main()
