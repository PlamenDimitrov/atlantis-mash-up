"""The 3D level of Cinder Forum, the burning Roman city, from its walk map: one light model per 32 m, all with one painted picture.

1. python game/unreal_export/plan_cinderforum.py             walk map and places
2. python game/unreal_export/build_cinderforum_level.py      picture, models as numbers (cinderforum_level.npz)
3. blender -b --python game/unreal_export/export_level_cinderforum.py [-- --look out.png,x,y,size ...]      the FBX files, or previews
4. import_dungeon_level.py and build_level_dungeon.py in the open editor with MAP = "cinderforum"

Uses the shapes and the way of painting light of build_dungeon_level.py. The game's camera looks to +x +y, so what stands in front of a street
is low and ruins get higher the further they stand from it. The volcano rises in the corner behind the arena. Alpha of a colour: 1 plain, 0 glows.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import build_dungeon_level as D
import plan_cinderforum as plan
from build_dungeon_level import CELL, CLOTH, FLUTE, METAL, PAD, PLAIN, SIDE, X, Y, blocks, prism, rgb, slab, soft, spot, surface

DIR = plan.DIR
D.DIR, D.DIM = DIR, .62
rnd = random.Random(5)
AREAS = list(plan.AREAS)          # 6: the temple court
TW, BM, EB, CF, FV, GA, COURT = range(7)
FLOOR = [rgb(c) for c in ("938a82", "9a8064", "7f929a", "a0969a", "866a60", "b48e60", "b4a88c")]
LIGHT = [rgb(c) for c in ("ffa850", "ff9c44", "ffb878", "ffa458", "ff7a2c", "ff9440", "ffcf80")]
LAVA = rgb("ff6a18")
BASALT, ASH, BRONZE, IRON = rgb("4c474d"), rgb("857c79"), rgb("a8763c"), rgb("3a363a")
WALLS = [("5a5258", "6a5c58", "4c474d"), ("6a5648", "5a4c46", "4c4648"), ("66727a", "545c66", "7c8488"), ("7a7078", "5c545c", "8a8084"), ("5a4640", "6c4c40", "443e42"), ("6e5a4a", "544a48"), ("8a8072", "746a62")]
ROOFS = [("7a4234", "5c3830", "44383a"), ("70503a", "583c30"), ("4a5c66", "5a4440"), ("5c4450", "6c4038"), ("4a3432", "3c3034"), ("7a4a30", "503830"), ("8a5440",)]
YARD, ROOF, LIT, DARK, STONE, ROCK, HOT, SLAB = 7, 8, 9, 10, 11, 12, 13, 14
CURB = .42


def cracks(seed, wide=.05):
    """Thin dark lines that wander, for broken stone."""
    return (abs(soft(20, seed) + soft(6, seed + 1) * .3) < wide) & (soft(34, seed + 2) > .2)


def picture():
    c = [None] * 16
    # Triumphal Way: big worn slabs. Market: small setts. Baths: marble chequers. Forum: large tiles in two tones. Forges: iron-edged slabs. Arena: raked sand.
    t, j = blocks(4 / 3, .8, .4, 61, .03, .06)
    c[TW] = surface(FLOOR[TW], 1 + (t - 1) * .8, j | cracks(100), seed=40, joint_k=.6)
    t, j = blocks(.5, .4, .25, 62, .03, .05)
    c[BM] = surface(FLOOR[BM], 1 + (t - 1) * .7, j, seed=41, joint_k=.68)
    t, j = blocks(.5, .5, 0, 63, .015, .03)
    even = (np.floor(X * 2) + np.floor(Y * 2)) % 2
    c[EB] = surface(FLOOR[EB], .90 + even * .2 + (t - 1) * .4, j | cracks(110, .035), seed=42, joint_k=.66)
    t, j = blocks(1, 1, 0, 64, .025, .05)
    even = (np.floor(X) + np.floor(Y)) % 2
    c[CF] = surface(FLOOR[CF], .91 + even * .18 + (t - 1) * .5, j | cracks(120), seed=43, joint_k=.6)
    t, j = blocks(2, 1, .5, 65, .045, .06)
    nail = (abs(abs(X % 2 - 1) - .84) < .06) & (abs(abs(Y % 1 - .5) - .36) < .06)
    c[FV] = surface(FLOOR[FV], 1 + (t - 1) * .8 + nail * .5, j, grain=.07, seed=44, joint_k=.5)
    rake = np.sin((Y + soft(30, 66) * .12) * math.tau * 2) * .06
    c[GA] = surface(FLOOR[GA], 1 + rake + soft(26, 67) * .05 - np.clip(soft(40, 68) - 1.0, 0, 1) * .15, seed=45)
    t, j = blocks(1, 1, .5, 69, .025, .05)
    c[COURT] = surface(FLOOR[COURT], 1 + (t - 1) * .7, j, seed=46, joint_k=.68)
    # the ground of the blocks: ash over black rubble; roofs; walls
    c[YARD] = surface(rgb("4b4649"), 1 + soft(5, 70) * .10 + soft(22, 71) * .12 + np.clip(soft(3, 72) - 1.2, 0, 1) * .5, seed=47)
    wave = abs(np.sin(X * math.pi / .4))                                                        # rows of round tiles
    t, j = blocks(.4, .5, 0, 73, .0, .04)
    c[ROOF] = surface((.84, .80, .80), (.66 + .42 * wave) * (.84 + .3 * (Y % .5)) * (1 + (t - 1) * .9), Y % .5 < .05, seed=48, joint_k=.55)

    def facade(lit, seed):
        """Two floors of round-headed openings in squared stone; behind some of them it burns."""
        t, j = blocks(.8, .4, .4, seed, .02, .035)
        img = surface((.80, .78, .77), t, j, seed=seed, joint_k=.55)
        for y, h in ((0, .2), (1.92, .16)):
            m = (Y >= y) & (Y < y + h)
            img = np.where(m[..., None], 1.0, img)
            img = np.where(((Y >= y + h) & (Y < y + h + .08))[..., None], img * .5, img)
        a, b = X % 2 - 1, Y % 2 - 1.2
        hole = lambda w: (abs(a) < w) & (b > 0) & (b < .72) | (np.hypot(a, b) < w) & (b <= 0)
        on = np.random.default_rng(seed + 3).random((2, 2)) < lit
        on = on[(Y // 2).astype(int) % 2, (X // 2).astype(int) % 2]
        fire = np.stack([.75 + .7 * np.clip(b + .4, 0, 1), .16 + .62 * np.clip(b + .3, 0, 1) ** 1.3, .04 + .12 * np.clip(b, 0, 1)], -1) * (1 + soft(5, seed + 5) * .12)[..., None]
        black = np.stack([.10 + 0 * b, .085 + 0 * b, .10 + 0 * b], -1)
        img = np.where(hole(.60)[..., None], np.where(hole(.60)[..., None] & ~hole(.5)[..., None], np.array((1.0, .96, .92)), img), img)
        soot = np.clip(1 - abs(a) / .5, 0, 1) * np.clip(1 - (-.5 - b) / .5, 0, 1) * (b < -.5)
        img = img * (1 - soot * .55 * on)[..., None]
        return np.where(hole(.48)[..., None], np.where(on[..., None], fire, black), img)

    c[LIT], c[DARK] = facade(.8, 80), facade(.1, 90)
    t, j = blocks(.8, .4, .4, 74, .022, .04)
    c[STONE] = surface((.80, .78, .77), t, j | cracks(130), seed=49, joint_k=.55)
    lump = soft(9, 75) * .13 + soft(26, 76) * .14
    split = abs(soft(17, 77) + soft(5, 78) * .25)
    c[ROCK] = surface((.62, .58, .60), 1 + lump, split < .06, seed=50, joint_k=.55)
    c[HOT] = surface(rgb("4a3c3c"), 1 + lump, seed=51)                                          # stone with fire in its cracks
    heat = np.clip(1 - split / .20, 0, 1)[..., None]
    c[HOT] = c[HOT] * (1 - heat) + (np.array((1.25, .34, .05)) * heat + np.array((.1, .62, .22)) * heat ** 4) * heat
    t, j = blocks(4, .8, 1.7, 79, .035, .06)
    c[SLAB] = surface(rgb("8c8078"), t, j | cracks(140), seed=52, joint_k=.5)                   # the bridges
    fine, h = np.ones((CELL, CELL, 3)) * .92, CELL // 2
    fine[:h, h:] = rgb("d8d0cc") * (.70 + .30 * abs(np.sin(X[:h, h:] * math.pi / .25)))[..., None]
    stripe = ((X[h:, :h] % 1) < .5)[..., None]
    fine[h:, :h] = np.where(stripe, rgb("c86a34"), rgb("d8c4a4")) * (1 + soft(10, 35)[h:, :h, None] * .05)
    t, j = blocks(1, 1, 0, 36, .03, .05)
    fine[h:, h:] = surface(rgb("a8763c"), t, j, grain=.08, seed=34)[h:, h:]
    c[15] = fine
    whole = np.zeros((SIDE, SIDE, 3))
    for i, img in enumerate(c):
        y, x = (i // 4) * 512, (i % 4) * 512
        whole[y:y + 512, x:x + 512] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap" if i != 15 else "edge")
    Image.fromarray((np.clip(whole, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "cinderforum_surfaces.png"))


def quad(at, pts, region, uvs, color, bright, alpha=1.0):
    """Corners with their own light each."""
    D.at_chunk(*at).poly(pts, [spot(region, u, v) for u, v in uvs], [tuple(np.clip(np.asarray(color) * b, 0, 1)) + (alpha,) for b in bright])


def facing(pts, uvs, bright, n):
    """The same face, turned so that it looks towards n."""
    c = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
    return (pts, uvs, bright) if np.dot(c, n) > 0 else (pts[::-1], uvs[::-1], bright[::-1])


def main():
    picture()
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
    data = json.load(open(os.path.join(DIR, "places.json")))
    places, (cx, cy) = data["places"], data["camp"]
    what, _ = plan.plan()
    walk, low, tunnel, bridge = (att & 4) == 0, (att & 8) > 0, (att & 32) > 0, (att & 64) > 0
    yy, xx = np.mgrid[0:256, 0:256]
    islands, count = ndi.label(~walk & ~low)
    floor, pillars = walk.copy(), []
    for i in range(1, count + 1):
        ys, xs = np.where(islands == i)
        if len(ys) <= 110 and 6 < xs.mean() < 249 and 6 < ys.mean() < 249 and what[ys, xs].max() == 0 and not low[ys.min() - 1:ys.max() + 2, xs.min() - 1:xs.max() + 2].any():
            floor[ys, xs] = True
            pillars.append((xs.mean(), ys.mean(), len(ys)))
    near = np.array([AREAS.index(a["area"]) for a in data["areas"]])[np.stack([np.hypot(xx - a["x"], yy - a["y"]) for a in data["areas"]]).argmin(0)]
    U, V = plan.oval(xx, yy)
    LO, SH, WA = plan.LONG, plan.SHORT, plan.WALL
    near[(U / (LO + WA + 3)) ** 2 + (V / (SH + WA + 3)) ** 2 <= 1] = GA
    near[(xx > 208) & (yy > 143)] = GA
    near[np.maximum(abs(xx - cx), abs(yy - cy)) <= 21] = COURT
    seats = what == plan.KIND["seats"]
    liquid = ndi.binary_dilation(low, np.ones((3, 3))) & ~floor
    block = ~(floor | liquid)
    out = ndi.distance_transform_edt(~floor)                      # tiles to the nearest street
    edge = ndi.distance_transform_edt(block)                      # and to the nearest edge of a block
    free = np.full((256, 256), 60.0)                              # how far behind a tile, as the camera sees it, the next street begins
    for dx, dy in ((.707, .707), (.87, .5), (.5, .87)):
        for t in np.arange(.5, 26, .5):
            a, b = np.clip((xx + dx * t + .5).astype(int), 0, 255), np.clip((yy + dy * t + .5).astype(int), 0, 255)
            free = np.where(floor[b, a] & (free > t), t, free)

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
    for _ in range(3):
        pos.update({c: pos[c] * .5 + (pos[n[0]] + pos[n[1]]) * .25 for c, n in links.items() if len(n) == 2})
    place = lambda i, j: pos.get((i, j), (i, j))

    # fire bowls along the streets, columns between them
    edges = [(x, y, dx, dy) for y in range(2, 254) for x in range(2, 254) if floor[y, x] and not tunnel[y, x]
             for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) if block[y + dy, x + dx] and not seats[y + dy, x + dx]]
    rnd.shuffle(edges)
    posts = []
    for x, y, dx, dy in edges:
        px, py = x + dx * 1.2, y + dy * 1.2
        if all(math.hypot(px - a, py - b) > 8.5 for a, b, _ in posts):
            posts.append((px, py, int(near[y, x])))
    lamps = [(x, y, 6.2, .75, d) for x, y, d in posts]
    lamps += [(s["x"], s["y"], (6, 7, 15)[s["tier"]], (.2, .3, .42)[s["tier"]], int(near[s["y"], s["x"]])) for s in places]
    lamps += [(cx, cy, 17, .45, COURT), (*plan.TEMPLE, 9, .6, COURT), (*plan.ARENA, 26, .22, GA)]
    lamps += [(x, y, 6, .5, int(near[int(y), int(x)])) for x, y, n in pillars if 5 < n < 12]
    arches = [(x, 27) for x in range(plan.SEWER[0][0] + 14, plan.SEWER[1][0] - 17, 5) if tunnel[27, x]]
    lamps += [(x, y, 4.5, .7, TW) for x, y in arches]
    light = np.zeros((257, 257, 3))
    J, I = np.mgrid[0:257, 0:257] - .5
    for x, y, r, k, d in lamps:
        light += (np.clip(1 - np.hypot(I - x, J - y) / r, 0, 1) ** 1.3 * k)[..., None] * LIGHT[d]
    glowing = ndi.gaussian_filter(np.pad(liquid, 1)[1:, 1:].astype(float), 2.0) * .55 + ndi.gaussian_filter(np.pad(liquid, 1)[1:, 1:].astype(float), 5) * .45
    light += glowing[..., None] * LAVA * 1.35
    light = np.minimum(light, 1.25)
    corner_d = ndi.distance_transform_edt(np.pad(floor, 1))
    ao = .68 + .32 * np.clip(corner_d[1:, 1:] / 2.2, 0, 1)
    dusk = np.array((1.0, .97, 1.02))
    drift = ndi.gaussian_filter(np.random.default_rng(12).random((257, 257)), 3.2)
    drift = np.clip(1 + (drift - drift.mean()) / drift.std() * .055, .84, 1.14)                  # paler where ash lies, darker where it burned
    ground = lambda i, j: tuple(np.clip((.44 * dusk + light[j, i] * .52) * ao[j, i] * drift[j, i], 0, 1)) + (1.0,)
    rim_line = (ndi.distance_transform_cdt(np.pad(floor, 1), "chessboard")[1:-1, 1:-1] == 3) & floor & (what != plan.KIND["tunnel"]) & (near != GA) & ~ndi.binary_dilation(bridge, iterations=2) & (np.hypot(xx - 28, yy - 124) > 21)
    yard = lambda i, j: tuple(np.clip(.30 * dusk + light[j, i] * .52, 0, 1)) + (1.0,)
    glow = lambda x, y: light[min(256, max(0, int(round(y + .5)))), min(256, max(0, int(round(x + .5))))]

    # ---- the volcano: a slope that begins behind the arena ------------------------------------------------------------------
    ratio = np.sqrt((U / (LO + WA)) ** 2 + (V / (SH + WA)) ** 2)
    wave = ndi.gaussian_filter(np.random.default_rng(9).random((256, 256)), 3.0)
    wave = (wave - wave.mean()) / wave.std()
    rise = np.clip((ratio - 1) * 32 - 2.5, 0, None) * np.clip((V - 6) / 22, 0, 1) * np.clip((out - 2) / 7, 0, 1) * .62
    rise = rise + np.clip(rise / 3, 0, 1) * wave * .9
    turn = np.arctan2(256 - yy, 262 - xx)                         # streams of fire run down from the corner
    stream = np.zeros((256, 256))
    for a in (.36, .74, 1.17):
        stream = np.maximum(stream, 1 - abs(turn + wave * .035 + .05 * np.sin(np.hypot(256 - xx, 256 - yy) / 7 + a * 9) - a) * np.hypot(260 - xx, 260 - yy) / 2.6)
    slope = (rise > .35) & block & ~seats
    slope = ndi.binary_opening(slope, np.ones((4, 4)))
    S = np.pad(rise, 1, mode="edge")
    high = lambda i, j: CURB + max(0.0, float((S[j, i] + S[j + 1, i] + S[j, i + 1] + S[j + 1, i + 1]) / 4)) if 0 <= i < 257 and 0 <= j < 257 else CURB

    # floors, and the ground of the blocks: tile by tile near an edge, in pieces of 4 x 4 inside, 2 x 2 on the volcano
    done = np.zeros((256, 256), bool)
    for y in range(0, 256, 2):
        for x in range(0, 256, 2):
            if slope[y:y + 2, x:x + 2].all():
                done[y:y + 2, x:x + 2] = True
                c = [(x, y), (x + 2, y), (x + 2, y + 2), (x, y + 2)]
                hot = stream[y:y + 2, x:x + 2].max()
                pts = [(*p, high(*p)) for p in c]
                n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[3], pts[0]))
                n = n / np.linalg.norm(n)
                k = .40 + .34 * max(0.0, float(np.dot(n, (-.62, -.40, .67))))
                u, v = x % 4, y % 4
                warm = np.clip(hot + .9, 0, 1) * .22 * LAVA
                quad((x, y), pts, HOT if hot > .1 else ROCK, [(u, v), (u + 2, v), (u + 2, v + 2), (u, v + 2)], (np.array((.70, .62, .62)) if hot > .1 else np.array((.33, .29, .31))) * k + warm * (1 if hot > .1 else .35), [1] * 4)
    for a in (.36, .74, 1.17):                                    # the streams themselves: ribbons on the slope, darker at their banks
        line = []
        for q in np.arange(2, 74, 1.5):
            b = a - .05 * math.sin(q / 7 + a * 9)
            x, y = 262 - q * math.cos(b) - 6, 256 - q * math.sin(b)
            if not (2 <= x < 254 and 2 <= y < 254 and slope[int(y), int(x)]):
                if line:
                    break
                continue
            line.append((x, y, b, 1.5 + .5 * math.sin(q * .6 + a * 5) + q * .012))
        level = lambda x, y: (lambda i, j, f, g: (high(i, j) * (1 - f) + high(i + 2, j) * f) * (1 - g) + (high(i, j + 2) * (1 - f) + high(i + 2, j + 2) * f) * g)(int(x) // 2 * 2, int(y) // 2 * 2, (x % 2) / 2, (y % 2) / 2)
        for (x, y, b, w), (x1, y1, b1, w1) in zip(line, line[1:]):
            for k, lift, col in ((1.0, .16, rgb("a83208")), (.62, .24, rgb("ee6410")), (.22, .30, rgb("ff9c30"))):
                pts = [(x - math.sin(b) * w * k, y + math.cos(b) * w * k), (x + math.sin(b) * w * k, y - math.cos(b) * w * k), (x1 + math.sin(b1) * w1 * k, y1 - math.cos(b1) * w1 * k), (x1 - math.sin(b1) * w1 * k, y1 + math.cos(b1) * w1 * k)]
                f = facing([(*p, level(*p) + lift) for p in pts], [(1, 1)] * 4, [1] * 4, (0, 0, 1))
                quad((x, y), f[0], PLAIN, f[1], col, f[2], .1)
    for y in range(0, 256, 4):
        for x in range(0, 256, 4):
            if edge[y:y + 4, x:x + 4].min() > 2.2 and not slope[y:y + 4, x:x + 4].any() and not done[y:y + 4, x:x + 4].any():
                done[y:y + 4, x:x + 4] = True
                c = [(x, y), (x + 4, y), (x + 4, y + 4), (x, y + 4)]
                D.at_chunk(x, y).poly([(*p, CURB) for p in c], [spot(YARD, 0, 0), spot(YARD, 4, 0), spot(YARD, 4, 4), spot(YARD, 0, 4)], [yard(*p) for p in c])
    by_lava = ndi.binary_dilation(liquid, iterations=2)
    for y in range(256):
        for x in range(256):
            if done[y, x] or liquid[y, x]:
                continue
            c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
            u, v = x % 4, y % 4
            r = (HOT if by_lava[y, x] else YARD) if block[y, x] else SLAB if bridge[y, x] or rim_line[y, x] else STONE if tunnel[y, x] else int(near[y, x])
            D.at_chunk(x, y).poly([(*place(*p), CURB if block[y, x] else 0.0) for p in c], [spot(r, u, v), spot(r, u + 1, v), spot(r, u + 1, v + 1), spot(r, u, v + 1)],
                                  [tuple(np.array(ground(*p)) * ((.66, .66, .70, 1) if rim_line[y, x] else (.62, .60, .62, 1) if tunnel[y, x] else 1)) if not block[y, x] else yard(*p) for p in c])
            if slope[y, x]:                                       # single tiles at the foot of the volcano: a piece of rock hides the step
                prism(x + .5, y + .5, [(CURB - .1, 1.2), (CURB + .5 + rnd.random() * .6, .5)], 5, ROCK, (.75, .68, .70), turn=rnd.random() * 6)
    # curbs and the banks of the lava
    for y in range(1, 255):
        for x in range(1, 255):
            for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (0, 1, (x, y + 1), (x + 1, y + 1)), (-1, 0, (x, y), (x, y + 1)), (0, -1, (x + 1, y), (x, y))):
                one, two = kind[y, x], kind[y + dy, x + dx]
                if not ((one == 0 and two == 2) or (one == 1 and two in (0, 2))):
                    continue
                z0, z1 = (0.0, CURB) if one == 0 else (-1.0, CURB if two == 2 else 0.0)
                pa, pb, side = place(*a), place(*b), 1.0 if dx else .82
                bank = LAVA * .55 if one == 1 else np.zeros(3)
                k = [tuple(np.clip((dusk * .42 + light[p[1], p[0]] * .6 + bank * (q < 1)) * q * side, 0, 1)) + (1.0,) for p, q in ((a, .75), (b, .75), (b, 1.05), (a, 1.05))]
                u, r = (y if dx else x) % 4, ROCK if one == 1 and two == 2 else STONE
                k = [tuple(np.array(q) * (.55, .50, .52, 1)) for q in k] if r == ROCK else k
                D.at_chunk(x, y).poly([(*pa, z0), (*pb, z0), (*pb, z1), (*pa, z1)], [spot(r, u, z1 - z0), spot(r, u + 1, z1 - z0), spot(r, u + 1, 0), spot(r, u, 0)], k)

    # ---- the arena: rings of seats, broken towards the city ---------------------------------------------------------------------
    N, tiers = 96, [0.35, 2.0, 3.7, 5.4, 7.1, 8.8, 10.6, 12.2]
    rim = lambda w, a: ((LO + w) * math.cos(a), (SH + w) * math.sin(a))
    def world(w, a):
        p, q = rim(w, a)
        return plan.ARENA[0] + (p + q) / math.sqrt(2), plan.ARENA[1] + (q - p) / math.sqrt(2)
    tall = np.zeros((N, len(tiers) - 1))
    chip = random.Random(3)
    for i in range(N):
        a = (i + .5) * math.tau / N
        u, v = rim(3, a)
        if abs(v) < 6.3 or (v < 0 and abs(rim(6, a)[0]) < 8.2):              # the side gates; the fallen gate
            tall[i] = 0 if abs(v) < 6.3 else [1.1] + [0] * (len(tiers) - 2)
            continue
        back = np.clip(.5 + v / SH, 0, 1)                                    # 0 towards the city, 1 under the volcano
        for t in range(len(tiers) - 1):
            tall[i, t] = 1.3 + t * (.50 + .42 * back)
        lost = max(0, int((1 - back) * 2.2 + chip.random() * 1.9 - .3))      # the upper rows have fallen
        for t in range(len(tiers) - 1 - lost, len(tiers) - 1):
            tall[i, t] = max(.8, tall[i, max(0, len(tiers) - 2 - lost)] - .6 - chip.random() * 1.1 * (t - len(tiers) + 2 + lost))
        if back > .75 and i % 4 != 3:                                        # the arcade over the last row
            tall[i, -1] += 3.4
    stone = [rgb("7f7068"), rgb("665a57")]
    for i in range(N):
        a0, a1 = i * math.tau / N, (i + 1) * math.tau / N
        mid = np.array(world(5, (a0 + a1) / 2))
        inner = np.array(plan.ARENA) - mid
        inner = np.append(inner / np.linalg.norm(inner), 0)
        lit = .74 + .26 * float(np.dot(inner, (-.707, -.707, 0)))
        for t in range(len(tiers) - 1):
            h = tall[i, t]
            if h <= CURB:
                continue
            w0, w1 = tiers[t], tiers[t + 1]
            p = [world(w0, a0), world(w0, a1), world(w1, a1), world(w1, a0)]
            col = stone[t % 2] * (.94 + .12 * ((i * 7 + t * 3) % 5) / 5)
            stair = i % 8 == 4
            warm = glow(*p[0]) * .30
            shade = lambda k: [np.clip(k + warm, 0, 1.2)] * 4
            wide = math.dist(p[0], p[1])
            quad(p[0], *(lambda f: (f[0], STONE, f[1], col, f[2]))(facing([(*q, h) for q in p], [(0, 0), (wide, 0), (wide, w1 - w0), (0, w1 - w0)], shade(.72 if not stair else .55), (0, 0, 1))))
            before, after = tall[i, t - 1] if t else CURB, tall[i, t + 1] if t < len(tiers) - 2 else CURB
            if h > before + .01:
                arch = t == len(tiers) - 2 and h - before > 2.5
                f = facing([(*p[0], before), (*p[1], before), (*p[1], h), (*p[0], h)], [(0, min(4, h - before)), (wide, min(4, h - before)), (wide, 0), (0, 0)] if not arch else [(0, 2), (2, 2), (2, 0), (0, 0)], shade((.34 if not arch else .60) * lit * 1.3), inner)
                quad(p[0], f[0], DARK if arch else STONE, f[1], col, f[2])
            if h > after + .01:
                z0 = after
                f = facing([(*p[3], z0), (*p[2], z0), (*p[2], h), (*p[3], h)], [(0, min(4, h - z0)), (2, min(4, h - z0)), (2, 0), (0, 0)], shade(.62), -inner)
                quad(p[3], f[0], (LIT if i % 3 else DARK) if h - z0 > 2.6 else STONE, f[1], col, f[2])
            for s, q0, q1 in ((-1, p[0], p[3]), (1, p[1], p[2])):            # the cut ends
                z0 = tall[(i + s) % N, t]
                if h > max(z0, CURB) + .15:
                    way = np.append(np.array(p[1]) - p[0], 0) * s
                    f = facing([(*q0, max(z0, CURB)), (*q1, max(z0, CURB)), (*q1, h), (*q0, h)], [(0, min(4, h - z0)), (w1 - w0, min(4, h - z0)), (w1 - w0, 0), (0, 0)], shade(.42), way)
                    quad(q0, f[0], STONE, f[1], col, f[2])

    # ---- houses and ruins ------------------------------------------------------------------------------------------------------
    taken = ~block | (edge < 1.5) | seats | (rise > .3) | (ratio < 1.06)
    for x, y, _ in posts:
        taken[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2] = True
    taken[245:, :150] = True                                      # the aqueduct along the north edge

    def box(x0, y0, x1, y1, z0, z1, wall, region, top=False):
        """Four walls with the painted front, a piece at most 4 m wide and high; z1 may be four heights, one for each corner."""
        tops = z1 if isinstance(z1, (list, tuple)) else [z1] * 4
        corner = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i, k in ((3, 1.0), (0, .80), (1, .66), (2, .74)):
            p, q, hp, hq = corner[i], corner[(i + 1) % 4], tops[i], tops[(i + 1) % 4]
            long = math.dist(p, q)
            n, m = max(1, math.ceil(long / 4 - .2)), max(1, math.ceil((max(hp, hq) - z0) / 4 - .2))
            wide = max(1, round(long / n / 2)) * 2
            for e in range(n):
                a, b = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in (e / n, (e + 1) / n)]
                ha, hb = hp + (hq - hp) * e / n, hp + (hq - hp) * (e + 1) / n
                for f in range(m):
                    la, lb, ta, tb = [z0 + (h - z0) * g / m for g, h in ((f, ha), (f, hb), (f + 1, ha), (f + 1, hb))]
                    tall_ = 2 if max(ta - la, tb - lb) < 2.7 else 4
                    r = region if region not in (LIT, DARK) else (LIT if rnd.random() < .5 else DARK)
                    s = [(dusk * .56 + glow(*c) * .80 * max(0, 1 - h / 7)) * k for c, h in ((a, la), (b, lb), (b, tb), (a, ta))]
                    va, vb = tall_ * (1 - (ta - la) / max(ta - la, tb - lb)), tall_ * (1 - (tb - lb) / max(ta - la, tb - lb))
                    quad((x0, y0), [(*a, la), (*b, lb), (*b, tb), (*a, ta)], r, [(0, tall_), (wide, tall_), (wide, vb), (0, va)], wall, s)
        if top:
            quad((x0, y0), [(*c, h) for c, h in zip(corner, tops)], ROCK, [(0, 0), (min(4, x1 - x0), 0), (min(4, x1 - x0), min(4, y1 - y0)), (0, min(4, y1 - y0))], wall, [.62] * 4)

    def roof(x0, y0, x1, y1, z, up, tint, hip):
        o = .3
        x0, y0, x1, y1 = x0 - o, y0 - o, x1 + o, y1 + o
        w, l = x1 - x0, y1 - y0
        flip = w < l                                              # the ridge runs along the longer side
        P = (lambda a, b, h: (x0 + b, y0 + a, h)) if flip else (lambda a, b, h: (x0 + a, y0 + b, h))
        w, l = max(w, l), min(w, l)
        i = l * .5 if hip else .0
        e0, e1 = P(i, l / 2, z + up), P(w - i, l / 2, z + up)
        s, u = min(4, math.hypot(l / 2, up)), min(4, w)
        lit = {(-1, 0): .98, (0, -1): .84, (1, 0): .62, (0, 1): .70}
        ends = ((-1, 0), (1, 0)) if not flip else ((0, -1), (0, 1))
        sides = ((0, -1), (0, 1)) if not flip else ((-1, 0), (1, 0))

        def side(pts, uv, n, region=ROOF, color=tint, k=.8):
            f = facing(pts, uv, [lit[n] * k] * len(pts), (n[0], n[1], .5))
            quad((x0, y0), f[0], region, f[1], color, f[2])
        side([P(0, 0, z), P(w, 0, z), e1, e0], [(0, s), (u, s), (u * (1 - i / w), 0), (u * i / w, 0)], sides[0])
        side([P(w, l, z), P(0, l, z), e0, e1], [(0, s), (u, s), (u * (1 - i / w), 0), (u * i / w, 0)], sides[1])
        for pts, n in (([P(0, l, z), P(0, 0, z), e0], ends[0]), ([P(w, 0, z), P(w, l, z), e1], ends[1])):
            if hip:
                side(pts, [(0, s), (min(4, l), s), (min(4, l) / 2, 0)], n)
            else:
                pts = [tuple(np.array(p) - np.array((n[0], n[1], 0)) * .3) for p in pts]
                side(pts, [(0, 2), (3, 2), (1.5, 0)], n, STONE, np.array((.62, .58, .58)))

    def column(x, y, z, h, r, color, whole=True, n=8):
        slab(x, y, z, r * 2.7, r * 2.7, .2, PLAIN, np.asarray(color) * .8)
        prism(x, y, [(z + .2, r), (z + h, r * .86)], n, FLUTE, color, cap=not whole)
        if whole:
            prism(x, y, [(z + h, r * .9), (z + h + .2, r * 1.35)], n, PLAIN, color, low=.85, cap=False)
            slab(x, y, z + h + .2, r * 2.9, r * 2.9, .16, PLAIN, color)

    def flame(x, y, z, k=1.0):
        prism(x, y, [(z, .10 * k), (z + .22 * k, .24 * k), (z + .85 * k, 0)], 6, PLAIN, rgb("ff8424"), .0, rnd.random())
        prism(x - .07 * k, y - .07 * k, [(z + .02, .10 * k), (z + .16 * k, .15 * k), (z + .5 * k, 0)], 5, PLAIN, rgb("ffe08a"), .0)

    def ruin(x0, y0, x1, y1, most, wall):
        """Walls without a roof, their tops broken; it still burns inside."""
        tops = [max(1.0, most * rnd.uniform(.35, 1.0)) for _ in range(4)]
        tops[0] = min(tops[0], most * .55)
        region = LIT if max(tops) > 2.4 else STONE
        box(x0, y0, x1, y1, CURB, tops, wall, region)
        t, inner = .4, .95 * wall
        a0, b0, a1, b1 = x0 + t, y0 + t, x1 - t, y1 - t
        o, c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
        fire = LAVA * .55
        for i in range(4):
            j = (i + 1) % 4
            quad((x0, y0), [(*o[i], tops[i]), (*o[j], tops[j]), (*c[j], tops[j]), (*c[i], tops[i])], STONE, [(0, 0), (3, 0), (3, .4), (0, .4)], wall, [.95] * 4)
            n = (np.array(c[(i + 2) % 4]) - np.array(c[j])).tolist() + [0]
            f = facing([(*c[i], CURB), (*c[j], CURB), (*c[j], tops[j]), (*c[i], tops[i])], [(0, 2), (3, 2), (3, 0), (0, 0)], [.35 + fire * 1.6, .35 + fire * 1.6, np.full(3, .5) + fire * .3, np.full(3, .5) + fire * .3], n)
            quad((x0, y0), f[0], STONE, f[1], inner, f[2])
        quad((x0, y0), [(*p, CURB + .12) for p in c], HOT, [(0, 0), (min(4, x1 - x0), 0), (min(4, x1 - x0), min(4, y1 - y0)), (0, min(4, y1 - y0))], (1, 1, 1), [.85] * 4, .35)
        if (x1 - x0) * (y1 - y0) > 18 and rnd.random() < .5:
            flame((x0 + x1) / 2, (y0 + y1) / 2, CURB + .1, 2.0)

    def temple(x0, y0, x1, y1, most, tint):
        """A small temple: steps, columns all round, a gable roof."""
        color = ASH * rnd.uniform(.85, 1.0)
        for k in range(2):
            slab((x0 + x1) / 2, (y0 + y1) / 2, CURB + k * .3, x1 - x0 - k * .5, y1 - y0 - k * .5, .3, PLAIN, color * .8)
        h, z = most * .56, CURB + .6
        for a, b in {(a, b) for a in np.linspace(x0 + .8, x1 - .8, max(2, round((x1 - x0) / 1.9))) for b in (y0 + .8, y1 - .8)} | {(a, b) for b in np.linspace(y0 + .8, y1 - .8, max(2, round((y1 - y0) / 1.9))) for a in (x0 + .8, x1 - .8)}:
            prism(a, b, [(z, .27), (z + h, .23)], 6, FLUTE, color, cap=False)
        box(x0 + 1.7, y0 + 1.7, x1 - 1.7, y1 - 1.7, z, z + h, WALL_OF(tint), DARK)
        slab((x0 + x1) / 2, (y0 + y1) / 2, z + h, x1 - x0 - .7, y1 - y0 - .7, .35, PLAIN, color)
        roof(x0 + .5, y0 + .5, x1 - .5, y1 - .5, z + h + .35, most * .24, tint, False)
    WALL_OF = lambda tint: rgb("8a7a74")

    def fits(x, y, w, l):
        return x + w < 254 and y + l < 254 and x > 1 and y > 1 and not taken[y:y + l, x:x + w].any()

    # victory columns, at the Forges chimneys that burn
    spots = [(free[y, x], x, y) for y in range(8, 246, 2) for x in range(8, 246, 2) if out[y, x] > 4 and free[y, x] > 9 and fits(x - 2, y - 2, 5, 5)]
    spots.sort(key=lambda s: (-min(s[0], 16), math.hypot(s[1] - 127, s[2] - 127)))
    towers = []
    for f, x, y in spots:
        if len(towers) < 30 and all(math.hypot(x - a, y - b) > 23 for a, b in towers) and fits(x - 2, y - 2, 5, 5):
            towers.append((x, y))
            taken[y - 2:y + 3, x - 2:x + 3] = True
            d, h = int(near[y, x]), min(13.0, 2 + f * .68)
            slab(x, y, CURB, 4, 4, .5, STONE, ASH * .8)
            if d == FV:
                slab(x, y, CURB + .5, 2.9, 2.9, 1.8, STONE, rgb("7a4a3c") * 1.2)
                prism(x, y, [(CURB + 2.3, 1.25), (h, .8), (h + .35, 1.05)], 8, STONE, rgb("8a5444") * 1.1, low=.8, cap=False)
                prism(x, y, [(h + .1, .85), (h + .12, .8)], 8, PLAIN, rgb("ff8424"), .0)
                flame(x, y, h, 2.6)
                quad((x, y), [(x - .5, y - 1.47, CURB + .6), (x + .5, y - 1.47, CURB + .6), (x + .5, y - 1.47, CURB + 1.7), (x - .5, y - 1.47, CURB + 1.7)], PLAIN, [(1, 1)] * 4, rgb("ff9a38"), [1] * 4, .0)
                quad((x, y), [(x - 1.47, y + .5, CURB + .6), (x - 1.47, y - .5, CURB + .6), (x - 1.47, y - .5, CURB + 1.7), (x - 1.47, y + .5, CURB + 1.7)], PLAIN, [(1, 1)] * 4, rgb("ff9a38"), [1] * 4, .0)
            else:
                slab(x, y, CURB + .5, 2.6, 2.6, 1.4, STONE, ASH)
                broken = len(towers) % 3 == 0
                if broken:
                    h *= .6
                prism(x, y, [(CURB + 1.9, .95), (h, .8)], 10, FLUTE, ASH * .95, low=.8)
                for z in np.arange(CURB + 3.4, h - .6, 2.2):
                    prism(x, y, [(z, 1.0), (z + .28, .98)], 10, METAL, BRONZE * 1.3, low=.9)
                if not broken:
                    prism(x, y, [(h, .85), (h + .4, 1.35)], 10, PLAIN, ASH, low=.9)
                    prism(x, y, [(h + .4, .5), (h + .9, 1.1)], 8, METAL, BRONZE * 1.4)
                    flame(x, y, h + .8, 2.4)

    sizes = [(10, 7), (7, 10), (8, 6), (6, 8), (7, 5), (5, 7), (6, 6), (6, 5), (5, 6), (5, 5), (5, 4), (4, 5), (4, 4), (3, 4), (4, 3), (3, 3)]
    order = [(x, y) for y in range(2, 252) for x in range(2, 252) if not taken[y, x]]
    order.sort(key=lambda p: (round(edge[p[1], p[0]] / 2), rnd.random()))      # along the streets first
    houses = dict(roof=0, ruin=0, temple=0, flat=0)
    for want, (w, l) in enumerate(sizes):
        for x, y in order:
            if taken[y, x] or not fits(x, y, w, l):
                continue
            part = (slice(y, y + l), slice(x, x + w))
            f, o, d = free[part].min(), out[part].min(), int(near[y + l // 2, x + w // 2])
            most = min(.75 + (f - .5) * .95, 3.6 + o * .5, 9.0)                # what stands in front of a street stays low
            if most < 1.6 or (want < 8 and rnd.random() < .4):
                continue
            taken[max(0, y - (rnd.random() < .5)):y + l + 1, max(0, x - (rnd.random() < .5)):x + w + 1] = True
            wall, tint = rgb(rnd.choice(WALLS[d])) * rnd.uniform(.95, 1.2), rgb(rnd.choice(ROOFS[d])) * 1.35
            x0, y0, x1, y1 = x + .15, y + .15, x + w - .15, y + l - .15
            pick = rnd.random()
            if most < 2.6:
                if pick < .6:
                    houses["ruin"] += 1
                    ruin(x0, y0, x1, y1, most, wall)
                continue
            if w * l >= 42 and most > 5 and pick < .45:
                houses["temple"] += 1
                temple(x0, y0, x1, y1, min(most, 7.5), tint)
            elif pick < (.62 if d in (CF, FV) else .52):
                houses["ruin"] += 1
                ruin(x0, y0, x1, y1, min(most, 6.5), wall)
            else:
                houses["roof"] += 1
                top = most * rnd.uniform(.8, 1.0)
                pitch = min(w, l) * .30
                z = max(1.8, top - pitch)
                box(x0, y0, x1, y1, CURB, z, wall, STONE if z < 2.0 else LIT)
                roof(x0, y0, x1, y1, z, min(pitch, max(.6, top - z + .3)), tint, rnd.random() < .5)

    # ---- things ----------------------------------------------------------------------------------------------------------------
    for x, y, d in posts:                                         # fire bowls on three-sided feet
        prism(x, y, [(CURB, .42), (CURB + .18, .22), (CURB + 1.15, .15), (CURB + 1.45, .5), (CURB + 1.6, .5)], 6, PLAIN, BRONZE * .85 if d != EB else rgb("7c8a90"))
        flame(x, y, CURB + 1.5, 1.35)

    # rows of columns along the squares, every four tiles; two whole neighbours carry a beam
    row = {}
    for x, y, dx, dy in edges:
        if (y if dx else x) % 4 == 0 and not bridge[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any() and near[y, x] != COURT or (near[y, x] == COURT and (y if dx else x) % 3 == 0):
            row[(x, y, dx, dy)] = None
    order, columns = sorted(row), 0
    for key in order:
        x, y, dx, dy = key
        d, px, py = int(near[y, x]), x + dx * 1.25, y + dy * 1.25
        if any(math.hypot(px - a, py - b) < 1.0 for a, b, _ in posts) or (d == GA and ratio[y, x] < 1.1):
            continue
        behind = dx > 0 or dy > 0
        wide_open = corner_d[min(255, max(0, y - dy * 6)) + 1, min(255, max(0, x - dx * 6)) + 1] > 5          # a square, not a street
        whole = behind and (rnd.random() < (.95 if d == COURT else .62 if wide_open else .28))
        if not wide_open and not whole and rnd.random() < .45:
            continue
        columns += 1
        tone = (ASH if d not in (FV, BM) else ASH * .82) * rnd.uniform(.88, 1.0)
        column(px, py, CURB, 3.2 if whole else rnd.uniform(.5, 1.0) if not behind else rnd.uniform(.7, 2.3), .33, tone, whole)
        row[key] = whole
        if not whole and rnd.random() < .4 and free[y, x] > 0:                  # a piece of it lies beside
            a = rnd.random() * 3
            q = (px + dx * .9 + dy * .8, py + dy * .9 + dx * .8)
            slab(*q, CURB, 1.2, .55, .5, FLUTE, tone * .9, a)
    for (x, y, dx, dy), whole in row.items():
        step = 3 if near[y, x] == COURT else 4
        other = (x, y + step, dx, dy) if dx else (x + step, y, dx, dy)
        if whole and row.get(other):
            slab(x + dx * 1.25 + (0 if dx else step / 2), y + dy * 1.25 + (step / 2 if dx else 0), CURB + 3.56, .75 if dx else step, step if dx else .75, .45, PLAIN, ASH * (.9 if near[y, x] != FV else .75))

    def statue(x, y, z, k, color):
        """A Roman in a toga, without a head."""
        prism(x, y, [(z, .75 * k), (z + 1.6 * k, .52 * k), (z + 2.5 * k, .62 * k), (z + 2.85 * k, .22 * k), (z + 3.0 * k, .18 * k)], 8, FLUTE, color, turn=.3, low=.7)
        prism(x - .45 * k, y - .45 * k, [(z + 1.3 * k, .2 * k), (z + 2.5 * k, .24 * k)], 6, PLAIN, color, lean=(-.25, -.05))
        prism(x + .5 * k, y - .4 * k, [(z + 1.7 * k, .16 * k), (z + 2.6 * k, .2 * k)], 6, PLAIN, color * .9, lean=(-.3, .1))

    for x, y, n in pillars:
        d = int(near[int(round(y)), int(round(x))])
        if n > 40:                                                # the round temple of the arrival, its fire burns for the living
            pale = rgb("d8ccb4")
            prism(x, y, [(0, 5.5), (.3, 5.5), (.3, 5.0), (.6, 5.0), (.6, 4.6), (.9, 4.6)], 20, PLAIN, pale * .8, low=.8)
            for i in range(12):
                a = i * math.tau / 12
                column(x + 3.9 * math.cos(a), y + 3.9 * math.sin(a), .9, 3.0, .30, pale)
            prism(x, y, [(.9, 2.3), (4.2, 2.3)], 12, STONE, pale * .95, low=.85, cap=False)
            prism(x, y, [(4.26, 4.5), (4.8, 4.5), (4.8, 4.75), (5.0, 4.75)], 20, PLAIN, pale, low=.95, cap=False)
            prism(x, y, [(5.0, 4.8), (6.9, .75)], 20, ROOF, rgb("9a5a44") * 1.5, low=.85)
            prism(x, y, [(6.9, .5), (7.4, .9)], 8, METAL, BRONZE * 1.5)
            flame(x, y, 7.3, 2.2)
            a = math.radians(225)                                 # its door, towards the court
            for k, w in ((0, .95), (1, .6)):
                p = [(x + 2.36 * math.cos(a) + s * w * .7071 - k * .03, y + 2.36 * math.sin(a) - s * w * .7071 - k * .03) for s in (-1, 1)]
                f = facing([(*p[0], .9), (*p[1], .9), (*p[1], 3.3 - k * .3), (*p[0], 3.3 - k * .3)], [(1, 1)] * 4, [1] * 4, (-1, -1, 0))
                quad((x, y), f[0], PLAIN, f[1], rgb("ffb050") if k else BRONZE, f[2], .0 if k else 1.0)
        elif n > 12:                                              # the emperor without a head
            for k in range(3):
                slab(x, y, k * .3, 5 - k * .7, 5 - k * .7, .3, PLAIN, ASH * .85)
            slab(x, y, .9, 2.5, 2.5, 1.5, STONE, ASH)
            slab(x, y, 2.4, 2.9, 2.9, .22, PLAIN, ASH)
            statue(x, y, 2.6, 1.15, BRONZE * 1.35)
            prism(x + 1.9, y - 2.1, [(.0, .5), (.45, .62), (.95, .42)], 7, METAL, BRONZE * 1.35)          # the head lies in front
        elif n < 5:
            if d == COURT:
                prism(x, y, [(0, .5), (.3, .5), (.3, .26), (1.5, .2), (1.85, .62), (2.0, .62)], 8, PLAIN, BRONZE * 1.1)
                flame(x, y, 1.9, 1.6)
            else:
                column(x, y, 0, rnd.choice((1.1, 1.9, 2.9, 2.9)), .40, ASH * .95, rnd.random() < .5, 10)
        elif d == FV:                                             # furnaces
            slab(x, y, 0, 2.7, 2.7, 1.5, STONE, rgb("8a5444") * 1.1)
            prism(x, y, [(1.5, 1.15), (2.6, .6), (2.85, .75)], 8, STONE, rgb("7a4a3c") * 1.1, low=.9, cap=False)
            prism(x, y, [(2.7, .6), (2.72, .55)], 8, PLAIN, rgb("ff8424"), .0)
            flame(x, y, 2.6, 1.6)
            for nx, ny in ((-1, 0), (0, -1)):
                p = [(x + nx * 1.37 + ny * s * .5, y + ny * 1.37 + nx * s * .5) for s in (-1, 1)]
                f = facing([(*p[0], .25), (*p[1], .25), (*p[1], 1.1), (*p[0], 1.1)], [(1, 1)] * 4, [1] * 4, (nx, ny, 0))
                quad((x, y), f[0], PLAIN, f[1], rgb("ff9a38"), f[2], .0)
        elif d == BM:                                             # posts with chains for the beasts
            prism(x, y, [(0, 1.35), (.35, 1.35)], 8, PLAIN, ASH * .7)
            prism(x, y, [(.35, .62), (2.3, .5)], 8, SLAB, rgb("8a6a4c") * 1.6)
            for z in (1.0, 1.8):
                prism(x, y, [(z, .68), (z + .2, .68)], 8, METAL, IRON * 2.2, low=1)
            flame(x, y, 2.3, 1.6)
        else:                                                     # broken columns on the sand
            prism(x, y, [(0, 1.35), (.35, 1.35)], 8, PLAIN, ASH * .8)
            h = rnd.uniform(1.4, 3.0)
            prism(x, y, [(.35, .82), (h, .74)], 10, FLUTE, ASH)
            flame(x, y, h - .05, 1.6)

    # low things on the strip between the curb and the houses, by district
    crowd = [(x, y) for x, y, _ in posts] + [(x + dx * 1.25, y + dy * 1.25) for x, y, dx, dy in order]
    lights = len(crowd)
    for x, y, dx, dy in edges:
        px, py, d = x + dx * 1.5, y + dy * 1.5, int(near[y, x])
        if any(math.hypot(px - a, py - b) < 1.9 for a, b in crowd) or rnd.random() < .45 or not block[min(255, y + dy * 2), min(255, x + dx * 2)]:
            continue
        crowd.append((px, py))
        a, pick = math.atan2(dy, dx) + rnd.uniform(-.2, .2), rnd.random()
        if pick < .22:                                            # a heap of stones, some still glowing
            prism(px, py, [(CURB, .7), (CURB + .35, .5), (CURB + .6, .15)], 5, HOT if pick < .1 else ROCK, (1.2, 1.1, 1.1), turn=pick * 30)
        elif d in (TW, GA) and pick < .55:                        # standards and shields
            prism(px, py, [(CURB, .06), (CURB + 2.6 if dx + dy > 0 else CURB + 1.4, .05)], 5, PLAIN, BRONZE)
            if dx + dy > 0:
                slab(px, py, CURB + 1.35, .06 if dx else .85, .85 if dx else .06, 1.05, CLOTH, (1.1, 1.0, 1.0))
        elif d == BM and pick < .6:                               # cages
            slab(px, py, CURB, 1.3, 1.3, .15, PLAIN, IRON * 1.6, a)
            for i in range(8):
                k = i * math.tau / 8 + a + .39
                prism(px + .62 * math.cos(k), py + .62 * math.sin(k), [(CURB + .15, .045), (CURB + 1.05, .045)], 4, PLAIN, IRON * 2.4, cap=False)
            prism(px, py, [(CURB + 1.05, .72), (CURB + 1.15, .68)], 8, PLAIN, IRON * 2)
        elif d == FV and pick < .7:                               # anvils and hot bars
            slab(px, py, CURB, .5, .5, .5, SLAB, rgb("8a6a4c") * 1.4, a)
            slab(px, py, CURB + .5, 1.0, .4, .3, PLAIN, IRON * 2.0, a)
            slab(px, py, CURB + .8, .7, .1, .08, PLAIN, rgb("ff9a38"), a, .0)
        elif d == EB and pick < .55:                              # small basins that smoke
            prism(px, py, [(CURB, .35), (CURB + .35, .3), (CURB + .6, .75), (CURB + .75, .75)], 8, PLAIN, rgb("a8b4b8"))
            prism(px, py, [(CURB + .76, .6), (CURB + .77, .58)], 8, PLAIN, rgb("ff8a30"), .1)
        elif pick < .8:                                           # jars
            for i in range(2):
                qx, qy = px + rnd.uniform(-.4, .4), py + rnd.uniform(-.4, .4)
                prism(qx, qy, [(CURB, .13), (CURB + .4, .3), (CURB + .7, .12), (CURB + .82, .17)], 6, PLAIN, rgb(("a8643c", "8a5038")[i]) * 1.2)
        else:
            slab(px, py, CURB, .85, .85, .7, SLAB, np.array((1.15, .95, .8)), a)

    # triumphal arches over the streets, their middles have fallen: nothing hides the hero. x, y, along x or y, half width of the street
    def arch(x, y, way, half, high=4.4, tone=ASH, whole=False):
        for s in (-1, 1):
            px, py = (x, y + s * (half + 1.5)) if way == "x" else (x + s * (half + 1.5), y)
            slab(px, py, 0, 3.0, 3.0, .5, PLAIN, tone * .8)
            slab(px, py, .5, 2.5, 2.5, high - .5, STONE, tone)
            slab(px, py, high, 2.9, 2.9, .3, PLAIN, tone)
            for q in (-1, 1):
                for t in (-1, 1):
                    prism(px + q * 1.3, py + t * 1.3, [(.5, .22), (high, .19)], 6, FLUTE, tone * 1.05, cap=False)
            slab(px, py, high + .3, 2.4, 2.4, 1.4 if s > 0 else .8, STONE, tone * .95)
            over = .8 if s > 0 else .45                            # what is left of the vault
            qx, qy = (x, py - s * (1.2 + over / 2)) if way == "x" else (px - s * (1.2 + over / 2), y)
            slab(qx, qy, high - .1, 2.2 if way == "x" else over + .2, over + .2 if way == "x" else 2.2, .9, STONE, tone * .9)
        if whole:
            slab(x, y, high + .3, 2.0 if way == "x" else half * 2 + 1, half * 2 + 1 if way == "x" else 2.0, 1.2, STONE, tone)
    gates = [(55, 27.5, "x", 5), (25.5, 54, "y", 5), (100, 26, "x", 4.5), (122.5, 191, "y", 5.5), (171, 94, "y", 4.5), (225.5, 84, "y", 5), (239.5, 151, "y", 5)]
    built = 0
    for x, y, way, half in gates:
        spots = [(x, y + s * (half + 1.5)) if way == "x" else (x + s * (half + 1.5), y) for s in (-1, 1)]
        if all(not walk[int(round(b)) - 1:int(round(b)) + 2, int(round(a)) - 1:int(round(a)) + 2].any() for a, b in spots):
            arch(x, y, way, half)
            built += 1
        else:
            print("no room for the arch at", x, y)
    for x, y in arches:                                           # the Cloaca: low vault ribs with a lamp
        for s in (-3.1, 3.1):
            slab(x, y + s, 0, .6, .5, 2.4, STONE, ASH * .75)
        slab(x, y, 2.4, .5, 6.8, .4, STONE, ASH * .75)
        prism(x, y + 1.6, [(1.8, .16), (2.3, .16)], 6, PLAIN, rgb("ffa040"), .0)
    # parapets of the bridges: square posts with a rail
    rails = []
    for y, x in np.argwhere(ndi.binary_dilation(bridge) & (kind == 1)):
        if min(math.hypot(x - a, y - b) for b, a in np.argwhere(bridge)) > 1.2 or any(math.hypot(x - a, y - b) < 1.9 for a, b in rails):
            continue
        rails.append((x, y))
        slab(x, y, -1, .55, .55, 1.75, STONE, ASH * 1.0)
        slab(x, y, .75, .7, .7, .14, PLAIN, ASH)
    for i, (x, y) in enumerate(rails):
        for a, b in rails[i + 1:]:
            if math.hypot(x - a, y - b) < 2.3 and (x == a or y == b):
                slab((x + a) / 2, (y + b) / 2, .3, abs(x - a) + .1 or .25, abs(y - b) + .1 or .25, .25, STONE, ASH * .85)

    # the aqueduct along the north edge, broken where the lava crosses it
    top, y = 6.4, 250
    for x in range(6, 146, 6):
        if liquid[y - 2:y + 3, max(0, x - 2):x + 3].any():
            continue
        slab(x, y, CURB, 1.8, 2.4, top - 1.6, STONE, ASH * .8)
        slab(x, y, top - 1.3, 2.6, 2.6, .35, PLAIN, ASH * .9)
        if x + 6 < 146 and not liquid[y - 2:y + 3, x:x + 9].any() and x % 36 != 30:
            slab(x + 3, y, top - .95, 6, 2.2, .95, STONE, ASH * .85)
            slab(x + 3, y, top - .02, 6, 1.1, .06, PLAIN, rgb("ff7a20"), alpha=.1)
            for s in (-1, 1):
                slab(x + 3 + s * 1.65, y, top - 1.55, 1.0, 2.0, .62, STONE, ASH * .75)

    def fissure(x, y, a, long, wide, dice):
        """A crack in the floor with fire in it: straight pieces that end in a point."""
        m, gone, w = D.at_chunk(x, y), 0.0, wide
        side = lambda x, y, a, w, z: ((x - math.sin(a) * w, y + math.cos(a) * w, z), (x + math.sin(a) * w, y - math.cos(a) * w, z))
        while gone < long:
            step = dice.uniform(.7, 1.3)
            b = a + dice.uniform(-.75, .75)
            x1, y1, gone = x + math.cos(b) * step, y + math.sin(b) * step, gone + step
            w1 = wide * max(0, 1 - gone / long) * dice.uniform(.8, 1.1)
            if not floor[int(round(y1)), int(round(x1))]:
                break
            for z, k, col, al in ((.016, .5, rgb("5a2414"), 1.0), (.020, .30, rgb("d8420a"), .1), (.024, .12, rgb("f48c24"), .0)):
                p0, p1 = side(x, y, b, w * k, z), side(x1, y1, b, w1 * k, z)
                m.poly([p0[1], p1[1], p1[0], p0[0]], [spot(PLAIN, 1, 1)] * 4, [tuple(col) + (al,)] * 4)
            x, y, w = x1, y1, w1
    dice, burst_at = random.Random(21), []
    inside = ndi.distance_transform_edt(floor & ~bridge & ~tunnel)
    room = [(x, y) for y, x in np.argwhere((inside > 3) & (near != COURT))]
    dice.shuffle(room)
    for x, y in room:                                             # the ground of the whole city is about to burst
        if len(burst_at) < 64 and all(math.hypot(x - a, y - b) > 15 for a, b in burst_at) and all(math.hypot(x - s["x"], y - s["y"]) > (11 if s["tier"] == 2 else 3) for s in places) and all(math.hypot(x - a, y - b) > 4 for a, b, _ in pillars):
            burst_at.append((x, y))
            a = dice.uniform(0, math.tau)
            arms = dice.choice((2, 2, 3, 4))
            for k in range(arms):
                fissure(x, y, a + k * math.tau / arms + dice.uniform(-.5, .5), dice.uniform(1.5, 6.5), .42, dice)
    crust = []
    deep = ndi.distance_transform_edt(liquid)
    room = [(x, y) for y, x in np.argwhere(deep > 1.6)]
    dice.shuffle(room)
    for x, y in room:                                             # black crust that floats on the lava
        if len(crust) < 330 and all(math.hypot(x - a, y - b) > 3.4 for a, b in crust):
            crust.append((x, y))
            r = dice.uniform(.5, min(1.5, deep[y, x] * .55))
            prism(x, y, [(-.5, r * 1.12), (-.45 + dice.uniform(.05, .2), r)], dice.choice((5, 6, 7)), ROCK, rgb("6a5a5a"), turn=dice.random() * 6, low=1.0)
            if deep[y, x] > 3.5 and dice.random() < .3:
                prism(x + .3, y + .2, [(-.5, r * .7), (dice.uniform(.3, 1.3), r * .25)], 5, ROCK, rgb("6a5c5e"), turn=dice.random() * 6)

    # an emblem in the floor of every boss hall and of the court; in the arena the ground itself has burst
    for s in places + [dict(x=cx, y=cy, tier=2, mob="")]:
        if s["tier"] != 2:
            continue
        d, m, last = int(near[s["y"], s["x"]]), D.at_chunk(s["x"], s["y"]), s["mob"] == "gladiator_of_ash"
        k = 1.5 if last else 1.0
        p = lambda r, a, z=.014: (s["x"] + k * r * math.cos(a), s["y"] + k * r * math.sin(a), z)
        tone, dark = tuple(np.clip(LIGHT[d] * .62, 0, 1)) + (.6,), tuple(FLOOR[d] * .30) + (1.0,)
        for i in range(48):
            a, b = i * math.tau / 48, (i + 1) * math.tau / 48
            for r0, r1, c in ((5.0, 6.2, dark), (6.2, 6.4, tone), (4.85, 5.0, tone)):
                m.poly([p(r0, a), p(r1, a), p(r1, b), p(r0, b)], [spot(PLAIN, 1, 1)] * 4, [c] * 4)
        for i in range(24):                                       # a wreath: two leaves at every step
            a = i * math.tau / 24
            for r0, r1 in ((5.15, 5.6), (5.65, 6.05)):
                m.poly([p(r0, a, .02), p((r0 + r1) / 2 + .1, a + .07, .02), p(r1, a + .16, .02), p((r0 + r1) / 2 - .05, a + .12, .02)], [spot(PLAIN, 1, 1)] * 4, [tone] * 4)
        burst = random.Random(7)
        for i in range(9 if last else 8):
            a = i * math.tau / (9 if last else 8) + burst.uniform(-.15, .15) * last
            if last:                                              # cracks full of fire, out to the broken columns
                fissure(s["x"] + .4 * math.cos(a), s["y"] + .4 * math.sin(a), a, burst.uniform(7, 13), .62, burst)
            else:
                m.poly([p(.9, a - .5), p(4.4 if i % 2 == 0 else 3.0, a), p(.9, a + .5)], [spot(PLAIN, 1, 1)] * 3, [tone if i % 2 == 0 else tuple(np.array(tone[:3]) * .6) + (1.0,)] * 3)

    lava = D.Mesh()
    for y, x in np.argwhere(liquid):
        lava.poly([(*place(*p), -.45) for p in [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]], [(0, 0)] * 4, [(1, 1, 1, 1)] * 4)
    save = {}
    for name, m in [(f"{a}_{b}", m) for (a, b), m in sorted(D.chunks.items())] + [("Lava", lava)]:
        v = np.array(m.v, np.float32)
        v = np.stack([v[:, 0] - 128.5, -(v[:, 1] - 128.5), v[:, 2]], 1)
        save[name + "|v"], save[name + "|uv"], save[name + "|c"] = v, np.array(m.uv, np.float32), np.array(m.c, np.float32)
    np.savez_compressed(os.path.join(DIR, "cinderforum_level.npz"), **save)
    sizes = {k[:-2]: len(v) // 3 for k, v in save.items() if k.endswith("|v")}
    print(len(D.chunks), "pieces,", sum(sizes.values()), "triangles, the largest", max(sizes.values()), "| houses", houses, "towers", len(towers), "fire bowls", len(posts), "columns", columns,
          "things", len(crowd) - lights, "arches", built, "ribs", len(arches), "rails", len(rails), "lava", sizes["Lava"], "slope", int(slope.sum()))


if __name__ == "__main__":
    main()
