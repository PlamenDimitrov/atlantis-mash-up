"""Paints the game's maps as tilted, cut-away pictures with a frame, a title and names.

Run: python game/unreal_export/paint_maps.py [landcity watercity1 watercity2 dungeon meridian cinderforum ravnsfjord hinokawa] [--draft] [--names]
--names: only the frame, names and marks again, on the last render (kept in tmp/map-renders): a few seconds a map.
Each map becomes a small 3D model made from its real walk map, rendered by Blender (paint_maps_blender.py) from the
direction of the game camera (yaw 45), so a tile has an exact place on the picture (see place(); MiniMap.cpp has the same numbers).
Writes game/ui/maps/<Level>.png (for the game, which draws the marks itself) and game/maps/<map>/painted_map.png (with the marks).
Names and places of the monsters come from the server's database.
Cinder Forum, Ravnsfjord and Hinokawa (CITIES) show their real level (game/maps/<map>/<map>_level.npz) and take the monsters from places.json.
"""
import json
import math
import os
import random
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
W, H, FLAT, TALL = 2048, 1360, 0.62, 0.785          # the picture and its tilt
PX, U0, V0 = 5.3, 1024.0, 706.0                     # pixels per tile, and where the middle of the map lies; fit() sets them for each map
MAPS = {"landcity": (1, "LandCity", "LAND CITY", "LVL 1–100"), "watercity1": (2, "WaterCity1", "WATER CITY", "LVL 1–100"),
        "dungeon": (3, "Dungeon", "THE UNDER-LABYRINTH", "LVL 100–200"), "watercity2": (4, "WaterCity2", "PORT MERCY", "LVL 500–600"),
        "meridian": (8, "Meridian", "MERIDIAN", "LVL 600–700"), "cinderforum": (5, "CinderForum", "CINDER FORUM", "LVL 200–300"),
        "ravnsfjord": (6, "Ravnsfjord", "RAVNSFJORD", "LVL 300–400"), "hinokawa": (7, "Hinokawa", "HINOKAWA", "LVL 400–500")}
rnd, rng = random.Random(5), np.random.default_rng(5)
yy, xx = np.mgrid[0:256, 0:256]


def place(x, y, z=0.0):
    """Where a tile is on the picture."""
    a, b = x - 128, y - 128
    return U0 + (b - a) / math.sqrt(2) * PX, V0 - (a + b) / math.sqrt(2) * PX * FLAT - z * PX * TALL


def fit(walk, whole):
    """The largest view that shows everything a hero can reach (or the whole map) and leaves room for the title."""
    global PX, U0, V0
    ys, xs = np.where(walk | whole)
    a, b = xs - 128, ys - 128
    u, v = (b - a) / math.sqrt(2), -(a + b) / math.sqrt(2) * FLAT
    PX = min((W - 130) / np.ptp(u), (H - 235) / np.ptp(v), 7.4)
    U0, V0 = W / 2 - PX * (u.min() + u.max()) / 2, 682 - PX * (v.min() + v.max()) / 2


def noise(*sizes):
    out = np.zeros((512, 512))
    for s in sizes:
        out += ndi.zoom(rng.random((512 // s + 3, 512 // s + 3)), s, order=1)[:512, :512] / len(sizes)
    return out - .5


big = lambda a: np.kron(a, np.ones((2, 2), a.dtype))
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def spots(map_id):
    sql = ("select m.name, m.tier, m.level, m.region, coalesce(s.x, m.spawn_x), coalesce(s.y, m.spawn_y) from mob m "
           f"left join mob_spot s on s.mob_id = m.id where m.map_id = {map_id} and m.spawn_count > 0")
    text = subprocess.run(["docker", "exec", "atlantis_postgres", "psql", "-U", "atlantis", "-At", "-c", sql], capture_output=True, text=True, check=True).stdout
    rows = [line.split("|") for line in text.splitlines()]
    return [dict(name=r[0], tier=int(r[1]), level=int(r[2]), region=r[3], x=int(r[4]), y=int(r[5])) for r in rows]


def behind(walk):
    """For a blocked tile: how far the next open tile lies behind it, seen from the camera. Nothing may hide the paths."""
    n = np.where(walk, 0, 99.0)
    for y in range(254, -1, -1):
        for x in range(254, -1, -1):
            if not walk[y, x]:
                n[y, x] = min(99, n[y + 1, x + 1] + 1)
    return n


def comps(mask, low, high):
    lab, n = ndi.label(mask)
    for i, sl in enumerate(ndi.find_objects(lab)):
        size = int((lab[sl] == i + 1).sum())
        if low <= size <= high:
            yield sl[1].start, sl[0].start, sl[1].stop - sl[1].start, sl[0].stop - sl[0].start, size


def far(x, y, places, d):
    return all(math.hypot(x - s["x"], y - s["y"]) > d for s in places)


# ---- the four models: height, colour and glow of the ground (half tiles) and what stands on it -------------------------

DUNGEON = {"Crystal Caverns": ("6f93b8", "9fe9ff"), "Colonnade Crypts": ("b3a988", "ffe7b0"), "Styx Passage": ("5d8b83", "7dffd9"),
           "Tartarus Maze": ("9a7150", "ffb870"), "Forges of Hephaestus": ("7e4a3c", "ff7a2c"), "Hades Sanctum": ("625182", "c08cff")}


def dungeon(att, mobs):
    walk, camp, low = (att & 4) == 0, (att & 1) > 0, (att & 8) > 0
    data = json.load(open(os.path.join(HERE, "..", "maps", "dungeon", "places.json")))
    names, areas = list(DUNGEON), data["areas"]
    near = np.array([names.index(a["area"]) for a in areas])[np.stack([np.hypot(xx - a["x"], yy - a["y"]) for a in areas]).argmin(0)]
    near[ndi.binary_dilation((att & 128) > 0, iterations=3)] = 4          # a lava pool and its walls belong to the Forges
    floor = np.array([rgb(DUNGEON[n][0]) for n in names])[near]
    floor[ndi.binary_dilation(camp, iterations=3)] = rgb("a98f5e")
    floor[(att & 32) > 0] = rgb("4a4038")          # the tunnels
    out = ndi.distance_transform_edt(~big(walk)) / 2
    cap = big(np.minimum(3.6, .7 + (behind(walk) - 1) * 1.1))
    h = np.where(out <= 0, 0, np.where(out <= 1.7, cap, -7.0))
    slab = rng.random((90, 90))[yy // 3, xx // 3]
    seam = big((xx % 3 == 0) | (yy % 3 == 0)) & (near.repeat(2, 0).repeat(2, 1) != 0)
    col = np.stack([big(floor[..., i] * (.92 + slab * .16)) for i in range(3)], -1)
    col = col * (1 + noise(3, 9)[..., None] * .22) * np.where(seam, .87, 1)[..., None]
    wall = np.stack([big(floor[..., i]) for i in range(3)], -1) * .55 + rgb("8d8c90") * .5
    col = np.where((out > 0)[..., None], wall * (1 + noise(2, 6)[..., None] * .25), col)
    col = np.where((out > 1.7)[..., None], col * .5, col)
    lava = low & (near == names.index("Forges of Hephaestus"))
    river = low & ~lava
    river, lava = big(ndi.binary_dilation(ndi.binary_closing(river, iterations=6) & ~walk, iterations=1) & ~walk), big(ndi.binary_dilation(lava, iterations=1) & ~walk)
    glow = np.zeros((512, 512))
    for m, z, c, g in ((river, -1.2, "2b8fc4", .25), (lava, -1.2, "ff6a14", 1.0)):
        m = m & (out > .8)
        h[m], col[m], glow[m] = z, (rgb(c) * (1 + noise(5, 14)[..., None] * .8))[m], g
    hole = (out > 3.0) & ~river & ~lava
    props = []
    rim = np.argwhere(walk & (ndi.distance_transform_edt(walk) < 2.3) & ~camp)
    rnd.shuffle(rim := rim.tolist())
    placed = []
    for y, x in rim:
        d = near[y, x]
        if any(math.hypot(x - a, y - b) < (4.5 if d < 2 else 8) for a, b in placed) or not far(x, y, mobs, 4.5):
            continue
        placed.append((x, y))
        if d == 0:
            for k in range(3):
                props.append(("crystal", x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), 0, rnd.uniform(1.6, 3.6), rnd.random(), rnd.choice(("8fe8ff", "b59bff", "6fb8ff"))))
        elif d == 1:
            props.append(("column", x, y, 0, rnd.choice((1.6, 3.4, 4.2)), 0, "d8cfb2"))
        else:
            props.append(("torch", x, y, 0, 1.6, 0, DUNGEON[names[d]][1]))
    cx, cy = [np.where(camp)[i].mean() for i in (1, 0)]
    for deg in data["tents"]:
        a = math.radians(deg)
        props.append(("tent", cx + 14 * math.cos(a), cy + 14 * math.sin(a), 0, 3.0, a, rnd.choice(("d9c08c", "c9a66e", "b98f62"))))
    props.append(("fire", cx, cy, 0, 2.2, 0, "ff9a35"))
    lights = [(s["x"], s["y"], 5, (170, 300, 700)[s["tier"]], DUNGEON[s["region"]][1]) for s in mobs] + [(cx, cy, 6, 900, "ffb45e")]
    return h, col, glow, hole, props, lights


MERIDIAN = {"Toy Quarter": ("7f98c8", "ffc46a", ("4a74cc", "cc5c54", "4a9a88")), "Brass Sewers": ("b0904e", "ffb84a", ("5a9a86", "8a7048", "a87c40")), "Foggy Row": ("7e9ca4", "a8e6e0", ("4a5c72", "5c7286")),
            "Music Hall": ("a898ba", "ffc890", ("6e589c", "584a88")), "Chimney Works": ("9c6452", "ff8a3a", ("5c4e54", "74483e")), "The Dial": ("5a9a96", "5fe8d8", ("3a7090", "3e8a84", "b08c48"))}


def meridian(att, mobs):
    """The city of clocks: streets between houses, the round canal, clock towers."""
    walk, camp, low = (att & 4) == 0, (att & 1) > 0, (att & 8) > 0
    data = json.load(open(os.path.join(HERE, "..", "maps", "meridian", "places.json")))
    names, areas = list(MERIDIAN), data["areas"]
    near = np.array([names.index(a["area"]) for a in areas])[np.stack([np.hypot(xx - a["x"], yy - a["y"]) for a in areas]).argmin(0)]
    near[np.hypot(xx - 127, yy - 127) < 81] = 5
    floor = np.array([rgb(MERIDIAN[n][0]) for n in names])[near]
    floor[ndi.binary_dilation(camp, iterations=2)] = rgb("bca468")
    floor[(att & 32) > 0] = rgb("6a5a48")
    floor[(att & 64) > 0] = rgb("8a6238")
    out, canal = ndi.distance_transform_edt(~big(walk)) / 2, big(low)
    col = np.stack([big(floor[..., i]) for i in range(3)], -1) * (1 + noise(3, 9)[..., None] * .2) * np.where(big((xx % 3 == 0) | (yy % 3 == 0)), .88, 1)[..., None]
    col = np.where((out > 0)[..., None], rgb("46525c") * (1 + noise(4, 12)[..., None] * .3), col)
    col = np.where(((out > 0) & (out < .8))[..., None], rgb("b8b4a8"), col)
    h, glow = np.where(out > 0, .5, 0.0), np.zeros((512, 512))
    h[canal], col[canal], glow[canal] = -1.2, (rgb("2b7fc4") * (1 + noise(5, 14)[..., None] * .7))[canal], .2
    whole, props = ndi.binary_opening(ndi.binary_dilation(walk | low, iterations=17), iterations=2), []
    taken, room = ~(whole & ~walk & ~low) | ndi.binary_dilation(walk | low, iterations=1), behind(walk)
    taken[:3] = taken[-3:] = taken[:, :3] = taken[:, -3:] = True
    order = [(x, y) for y in range(3, 246) for x in range(3, 246)]
    rnd.shuffle(order)
    for w, d in ((8, 6), (6, 8), (6, 6), (6, 5), (5, 6), (5, 4), (4, 5), (4, 4), (3, 3)):
        for x, y in order:
            if taken[y:y + d, x:x + w].any():
                continue
            most = min(5.5, .9 + (room[y:y + d, x:x + w].min() - 1) * 1.0)
            if most < 1.6:
                continue
            taken[y:y + d + 1, x:x + w + 1] = True
            kind = MERIDIAN[names[near[y + d // 2, x + w // 2]]]
            if w == d == 4 and most > 5 and rnd.random() < .22:
                props.append(("tower", x + w / 2 - .5, y + d / 2 - .5, 0, 7.5, 0, "c8b48c"))
            else:
                props.append(("house", x + w / 2 - .5, y + d / 2 - .5, 0, most * rnd.uniform(.55, .8), (w - .9, d - .9), rnd.choice(kind[2])))
    cx, cy = data["camp"]
    props.append(("tower", cx, cy, 0, 5.0, 0, "7088b0"))
    placed = []
    rim = np.argwhere(walk & (ndi.distance_transform_edt(walk) < 1.6)).tolist()
    rnd.shuffle(rim)
    for y, x in rim:
        if far(x, y, mobs, 4.5) and all(math.hypot(x - a, y - b) > 11 for a, b in placed):
            placed.append((x, y))
            props.append(("torch", x, y, 0, 1.6, 0, MERIDIAN[names[near[y, x]]][1]))
    lights = [(s["x"], s["y"], 5, (170, 300, 700)[s["tier"]], MERIDIAN[s["region"]][1]) for s in mobs] + [(cx, cy, 7, 900, "ffc870")]
    return h, col, glow, np.zeros((512, 512), bool) | big(~whole & ~walk), props, lights


LAND = [("Steppes of Helios", (90, 112)), ("Cyclopean Mountains", (44, 180)), ("Titan Peaks", (125, 190)), ("Mount Volcanus", (222, 186)),
        ("Harpy Cliffs", (222, 122)), ("Dryad Woodlands", (118, 22)), ("Minotaur Labyrinth", (43, 40))]


def land(att, mobs):
    walk, city, low, lake = (att & 4) == 0, (att & 1) > 0, (att & 8) > 0, (att & 16) > 0
    region = np.zeros((256, 256), int)
    region[(yy > 160) & (xx < 84)] = 1
    region[(yy > 158) & (xx >= 84) & (xx < 168)] = 2
    region[(yy > 158) & (xx >= 168)] = 3
    region[(yy <= 158) & (xx > 183)] = 4
    region[(yy < 66) & (xx >= 84) & (xx < 158)] = 5
    region[(yy < 82) & (xx < 84)] = 6
    colors = np.array([rgb(c) for c in ("7f9d4a", "97805f", "c3ccd8", "5b4742", "c2a56e", "557d3f", "a07e55")])
    ground = np.stack([ndi.gaussian_filter(colors[region][..., i], 3.5) for i in range(3)], -1)
    hall = ndi.binary_fill_holes(ndi.binary_closing(city, iterations=9))
    ground[ndi.binary_erosion(hall, iterations=1)] = rgb("cdbb92")
    solid = ~walk & ~low
    ring = solid & ((att & 2) > 0)
    cap = .6 + (behind(walk | low) - 1) * 1.05
    depth = ndi.distance_transform_edt(~walk & ~low & ~hall)
    high = np.array([4, 9, 14, 11, 6, 5, 3.2])[region]
    small = np.zeros((256, 256), bool)
    for x, y, w, d, n in comps(solid & (region == 6), 1, 260):
        small[y:y + d, x:x + w] |= solid[y:y + d, x:x + w]
    rough = noise(4, 10, 24)
    hill = np.minimum(np.minimum(depth * 1.5, high), np.maximum(cap, .6))
    h = big(np.where(solid & ~hall, hill, 0.0)) * (1 + rough * .9)
    h += np.where(big(walk), noise(12, 30) * .5, 0)
    h = np.where(big(small), np.minimum(2.6, big(cap)), h)
    h = np.where(big(ring), np.minimum(4.0, big(cap)), h)
    h[big(low)] = -1.3
    h[big(lake)] = -.5
    col = np.stack([big(ground[..., i]) for i in range(3)], -1) * (1 + (noise(3, 8) * .28 + noise(20, 44) * .35)[..., None])
    rock = np.stack([big(np.array([rgb(c) for c in ("7d7a5c", "857058", "a9b2bd", "4a3b39", "a58a60", "66714a", "8d6f4a")])[region][..., i]) for i in range(3)], -1)
    snow = np.clip((h - 2.5) / 2, 0, 1) * big((region == 2).astype(float))
    col = np.where((big(solid & ~hall))[..., None], rock * (1 + noise(2, 7)[..., None] * .5) * (1 - snow[..., None]) + snow[..., None] * .84, col)
    col = np.where(big(ring)[..., None], rgb("b9ae98") * (1 + noise(2)[..., None] * .2), col)
    col = np.where(big(small)[..., None], rgb("9a7a52") * (1 + noise(2)[..., None] * .3), col)

    # roads from the city gates to the places, the shortest way over open ground
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    cost = 1.0 + (ndi.distance_transform_edt(walk) < 3) * 3 + rng.random((256, 256)) * .8
    ids, rows, cols, length = np.arange(65536).reshape(256, 256), [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a, b = np.s_[:256 - dy, max(0, -dx):256 - max(0, dx)], np.s_[dy:, max(0, dx):256 + min(0, dx)]
        ok = walk[a] & walk[b]
        rows.append(ids[a][ok]); cols.append(ids[b][ok]); length.append(((cost[a] + cost[b]) / 2 * math.hypot(dx, dy))[ok])
    net = coo_matrix((np.concatenate(length), (np.concatenate(rows), np.concatenate(cols))), shape=(65536, 65536))
    before = dijkstra(net, directed=False, indices=54 * 256 + 209, return_predecessors=True)[1]
    road = np.zeros(65536, bool)
    for s in mobs:
        k = s["y"] * 256 + s["x"]
        while s["tier"] < 2 and k >= 0:
            road[k] = True
            k = before[k]
    road = ndi.gaussian_filter(ndi.binary_dilation(road.reshape(256, 256), iterations=1).astype(float), .8) * walk * ~hall
    col = col + (rgb("d8bf8b") - col) * np.clip(big(road), 0, .85)[..., None]
    lava, water = low & (yy > 158), low & (yy <= 158)
    glow = np.zeros((512, 512))
    for m, c, g in ((water, "2f86c8", .12), (lake, "3fb3cf", .12), (lava, "ff6512", 1.0)):
        m = big(m)
        col[m], glow[m] = (rgb(c) * (1 + noise(4, 12)[..., None] * .5))[m], g
    edge = np.zeros((512, 512), bool)
    edge[[0, 1, -1, -2]] = edge[:, [0, 1, -1, -2]] = True
    h[edge], col[edge] = -5, rgb("4a3a2c")
    props = []
    for x, y, w, d, n in comps(solid & hall & ~ring, 2, 200):
        if n > 45 and abs(x + w / 2 - 208) < 9 and abs(y + d / 2 - 58) < 9:
            props.append(("fountain", x + w / 2 - .5, y + d / 2 - .5, 0, max(w, d) / 2, 0, "bfc6cc"))
        else:
            props.append(("house", x + w / 2 - .5, y + d / 2 - .5, 0, max(2.4, min(w, d) * .9), (w + 1.4, d + 1.4), rnd.choice(("b8452e", "a63c2b", "3d6fa8", "c0562f"))))
    towers = np.argwhere(ring)
    for y, x in towers[:: 34].tolist():
        props.append(("tower", x, y, 0, 5.0, 0, "c4b9a2"))
    chance = {0: .010, 5: .16, 4: .004, 1: .006, 2: .012}
    for y, x in np.argwhere((walk | (solid & (region == 5))) & ~hall & ~lake).tolist():
        r = region[y, x]
        if rnd.random() < chance.get(r, 0) and far(x, y, mobs, 6) and not (walk[y, x] and road[y, x] > .1):
            props.append(("pine" if r in (1, 2) else "tree", x, y, 0, rnd.uniform(1.6, 3.0), 0, rnd.choice(("3f7a35", "4f8f3c", "356b34", "5c9a41")) if r != 2 else "9fb8b4"))
    top = np.argwhere(lava)
    y, x = top[top[:, 0].argmax()]
    props.append(("volcano", x, min(y + 9, 244), 0, 15, 0, "5a4440"))
    lights = [(int(a[1]), int(a[0]), 4, 500, "ff7a28") for a in top[:: 60]]
    return h, col, glow, np.zeros((512, 512), bool), props, lights


WATER = [("Poseidonia", None), ("Shallow Reefs", (62, 112)), ("Triton Corridors", (100, 124)), ("Hippokampos Grove", (150, 78)),
         ("Eastern Rise", (222, 60)), ("Gorgon Depths", (212, 176)), ("Kraken Lair", (232, 226))]


def water(att, mobs):
    walk, city, ring = (att & 4) == 0, (att & 1) > 0, (att & 2) > 0
    port = not city.any()
    hall = ndi.binary_fill_holes(ndi.binary_closing(city, iterations=6)) if not port else city
    tint = np.clip((yy + xx - 150) / 260, 0, 1)[..., None]
    a, b = (rgb("4f8f97"), rgb("7f8f86")) if port else (rgb("c9b27c"), rgb("6f8f98"))
    ground = a + (b - a) * tint
    ground[hall] = rgb("a9c8c4")
    solid = ~walk & ~hall
    out = ndi.distance_transform_edt(big(solid)) / 2
    h = np.where(out > 0, -np.minimum(13, 1.5 + out * 3.4) * (1 + noise(5, 14) * .7), noise(10, 24) * .7)
    col = np.stack([big(ground[..., i]) for i in range(3)], -1) * (1 + (noise(3, 9) * .3 + noise(18, 40) * .4)[..., None])
    deep = np.clip(out / 4.0, 0, 1)[..., None]
    cliff = rgb("3f6a78") * (1 + noise(2, 6)[..., None] * .5)
    col = np.where((out > 0)[..., None], cliff + (rgb("0e3048") - cliff) * deep, col)
    cap = .7 + (behind(walk | solid) - 1) * 1.1
    h = np.where(big(ring), np.minimum(4.2, big(cap)), h)
    col = np.where(big(ring)[..., None], rgb("d9d3bd") * (1 + noise(2)[..., None] * .2), col)
    props = []
    for x, y, w, d, n in comps(~walk & hall & ~ring, 3, 200):
        props.append(("house", x + w / 2 - .5, y + d / 2 - .5, 0, max(2.4, min(w, d) * .6), (w, d), rnd.choice(("2f8fa8", "3aa39b", "c58a3e"))) if n > 14
                     else ("column", x + w / 2 - .5, y + d / 2 - .5, 0, 3, 0, "e4dcc4"))
    if not port:
        props.append(("fountain", 43, 43, 0, 3.4, 0, "c6d4d6"))
    rim = np.argwhere(walk & ~hall & (ndi.distance_transform_edt(walk) < 3.2)).tolist()
    rnd.shuffle(rim)
    placed = []
    for y, x in rim:
        if any(math.hypot(x - p, y - q) < 6 for p, q in placed) or not far(x, y, mobs, 6):
            continue
        placed.append((x, y))
        kind = rnd.random()
        if kind < (.45 if port else .62):
            for k in range(3):
                props.append(("coral", x + rnd.uniform(-1.4, 1.4), y + rnd.uniform(-1.4, 1.4), 0, rnd.uniform(1.2, 2.8), rnd.random(), rnd.choice(("ff6f7d", "ff9a5c", "d56bd6", "ff5d9a", "59d6c0"))))
        elif kind < .8:
            props.append(("column", x, y, 0, rnd.choice((1.4, 3.2, 4.4)), 0, "cfd6c4"))
        else:
            props.append(("rock", x, y, 0, rnd.uniform(1, 2), 0, "5f7f86"))
    lights = []
    return h, col, np.zeros((512, 512)), (out > 7), props, lights


# ---- the cities whose real level is the picture ---------------------------------------------------------------------------

# the name of the arrival, the liquid's piece, its colour and how much it glows, the colour of the cut edge, and of every area: colour and where its name goes
CITIES = {
    "cinderforum": dict(home="Temple Court", liquid=("Lava", "ff6410", 1.5), edge="3a3034", areas={
        "Triumphal Way": ("ffe0b8", (100, 50)), "Beast Market": ("ffc67a", (0, 150)), "Ember Baths": ("a8dcf0", (-4, 216)), "Cinder Forum": ("ffc8d8", (122, 138)),
        "Forges of Vulcan": ("ff9a68", (200, 74)), "The Great Arena": ("ffd27a", (200, 175))}),
    "ravnsfjord": dict(home="Safe Harbor", liquid=("Canal", "14587c", .25), edge="55667a", areas={
        "Whitefang Woods": ("c8f0d0", (152, 12)), "Reaver Strand": ("ffd8a0", (54, 12)), "The Frozen Fleet": ("a8e8ff", (56, 72)), "Runestone Heights": ("d0d4ff", (100, 128)),
        "Troll Wastes": ("e0ecff", (202, 192)), "Jarl's Hold": ("ffc080", (98, 178)), "Serpent's Basin": ("90f0f8", (75, 232))}),
    "hinokawa": dict(home="Shrine Court", liquid=("River", "1f9fb0", .25), edge="4c4a3c", areas={
        "Lantern Village": ("ffc070", (66, -4)), "Old Battlefield": ("e8d0c0", (152, 36)), "Temple Hill": ("f0e4c0", (20, 148)), "Bamboo Grove": ("b8f088", (80, 140)),
        "Rice Terraces": ("f0ec90", (208, 46)), "Gun Foundry": ("ffa878", (146, 190)), "Moon Garden": ("f8c0f0", (24, 206)), "Shogun's Castle": ("d8b8ff", (200, 222))})}


def city_spots(name):
    data = json.load(open(os.path.join(GAME, "maps", name, "places.json")))
    region = lambda s: min(data["areas"], key=lambda a: math.hypot(a["x"] - s["x"], a["y"] - s["y"]))["area"]
    return [dict(name=s["name"], tier=s["tier"], level=s["level"], region=region(s), x=s["x"], y=s["y"]) for s in data["places"]]


def city_labels(name):
    city, mobs = CITIES[name], city_spots(name)
    rows = []
    for area, (color, at) in city["areas"].items():
        lv = [s["level"] for s in mobs if s["region"] == area]
        rows.append((f"{area.upper()}|Level {min(lv)}" + (f"-{max(lv)}" if max(lv) > min(lv) else ""), tuple(int(c * 255) for c in rgb(color)), *place(*at)))
    return [(city["home"].upper(), (255, 226, 160), *place(*PLACES["camp"]))] + rows


PORT = {"Customs Quay": ("ffe0a8", (66, 38)), "Harpoon Wharf": ("bfe8ff", (136, 4)), "Bilge Docks": ("b8f0b0", (52, 140)), "The Dry Dock": ("ffc890", (171, 91)),
        "Powder Stores": ("ffb08a", (133, 130)), "Officers' Quay": ("c8d0ff", (236, 88)), "The Ironworks": ("ffc060", (72, 172)), "Coral Breakwater": ("ffb0c8", (200, 26)),
        "Siren Shoals": ("a0f0e0", (44, 200)), "Wreckers' Reach": ("f0d8b8", (206, 166)), "The Flagship": ("8ff4f0", (170, 212))}


def port_labels():
    mobs, rows = city_spots("watercity2"), [("THE LANDING", (255, 226, 160), *place(6, 6))]
    for area, (color, at) in PORT.items():
        lv = [s["level"] for s in mobs if s["region"] == area]
        rows.append((f"{area.upper()}|Level {min(lv)}" + (f"-{max(lv)}" if max(lv) > min(lv) else ""), tuple(int(c * 255) for c in rgb(color)), *place(*at)))
    return rows


CITY_SCENE = r"""
import math, sys
import bpy
import numpy as np
src, picture, level, out = sys.argv[sys.argv.index("--") + 1:]
data, npz = np.load(src, allow_pickle=True), np.load(level)
W, H, ACROSS, U0, V0, FLAT = [float(v) for v in data["size"]]
liquid, tint, shine, edge, peak = str(data["liquid"]), data["tint"], float(data["shine"]), data["edge"], bool(data["peak"])
Q = 1 / math.sqrt(2)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree.nodes.new, m.node_tree.links.new


def close(m, node, link, shader):
    # one-sided, as in the game: what turns its back to the camera is not there
    out, mix, clear, geo = node("ShaderNodeOutputMaterial"), node("ShaderNodeMixShader"), node("ShaderNodeBsdfTransparent"), node("ShaderNodeNewGeometry")
    link(geo.outputs["Backfacing"], mix.inputs[0]); link(shader, mix.inputs[1]); link(clear.outputs[0], mix.inputs[2]); link(mix.outputs[0], out.inputs[0])


def lit(node, link, color, own, sun):
    # painted light first, a little real sun on top so that heights throw shadows
    e, d, add, dark = node("ShaderNodeEmission"), node("ShaderNodeBsdfDiffuse"), node("ShaderNodeAddShader"), node("ShaderNodeVectorMath")
    e.inputs[1].default_value = own
    dark.operation = "SCALE"
    dark.inputs["Scale"].default_value = sun
    link(color, e.inputs[0]); link(color, dark.inputs[0]); link(dark.outputs[0], d.inputs[0]); link(e.outputs[0], add.inputs[0]); link(d.outputs[0], add.inputs[1])
    return add.outputs[0], e


stone, node, link = new("Stone")
tex, col, mul = node("ShaderNodeTexImage"), node("ShaderNodeVertexColor"), node("ShaderNodeMix")
tex.image, col.layer_name = bpy.data.images.load(picture), "Col"
tex.image.scale(1024, 1024)
mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
mul.inputs[0].default_value = 1
link(tex.outputs[0], mul.inputs[6]); link(col.outputs[0], mul.inputs[7])
end, own = lit(node, link, mul.outputs[2], 1.0, .9)
glow = node("ShaderNodeMapRange")          # alpha 1 plain, 0 glows
glow.inputs[3].default_value, glow.inputs[4].default_value = 1.9, 1.3
link(col.outputs[1], glow.inputs[0]); link(glow.outputs[0], own.inputs[1])
close(stone, node, link, end)

wet, node, link = new("Liquid")
place, noise, ramp = node("ShaderNodeTexCoord"), node("ShaderNodeTexNoise"), node("ShaderNodeValToRGB")
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = .16, 5
link(place.outputs["Object"], noise.inputs["Vector"]); link(noise.outputs[0], ramp.inputs[0])
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .36, .68
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*(tint * .5), 1), (*np.minimum(tint * 1.7, 1), 1)
end, own = lit(node, link, ramp.outputs[0], .55 + shine * .4, .45)
close(wet, node, link, end)

rim, node, link = new("Edge")
c = node("ShaderNodeRGB")
c.outputs[0].default_value = (*edge, 1)
end, own = lit(node, link, c.outputs[0], .25, 1.0)
out_ = node("ShaderNodeOutputMaterial")
link(end, out_.inputs[0])

rims = [{}, {}]                             # how high the ground is along the two near sides
for name in sorted({k.split("|")[0] for k in npz.files}):
    v, uv, c = npz[name + "|v"], npz[name + "|uv"], npz[name + "|c"]
    a, b, z = v[:, 0], -v[:, 1], v[:, 2].copy()
    if peak:                                # a mountain at the far corner would stand behind the title: lower here than in the game
        far = np.clip((a + b - 185) / 25, 0, 1)
        z *= 1 - .6 * far
    for heights, side, along in ((rims[0], b, a), (rims[1], a, b)):
        for t, high in zip(along[side < -128.45], z[side < -128.45]):
            t = round(float(t), 1)
            heights[t] = max(heights.get(t, -9), float(high))
    n = len(v)
    order = np.arange(n).reshape(-1, 3)[:, ::-1].ravel()
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", np.stack([(b - a) * Q, (a + b) * Q, z], 1).astype(np.float32).ravel())
    me.loops.add(n)
    me.loops.foreach_set("vertex_index", order.astype(np.int32))
    me.polygons.add(n // 3)
    me.polygons.foreach_set("loop_start", np.arange(0, n, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[order].ravel())
    me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER").data.foreach_set("color", c[order].ravel())
    me.materials.append(wet if name == liquid else stone)
    scene.collection.objects.link(bpy.data.objects.new(name, me))

# the cut edge under the two near sides
lo, deep, points, polys = -128.5, -6.5, [], []
spot = lambda a, b, z: ((b - a) * Q, (a + b) * Q, z)
me = bpy.data.meshes.new("Edge")
for k, heights in enumerate(rims):
    line = sorted(heights.items())
    for (t0, z0), (t1, z1) in zip(line, line[1:]):
        i = len(points)
        points += [spot(*((t, lo) if k == 0 else (lo, t)), z) for t, z in ((t0, z0), (t1, z1), (t1, deep), (t0, deep))]
        polys.append((i, i + 1, i + 2, i + 3))
me.from_pydata(points, [], polys)
me.materials.append(rim)
scene.collection.objects.link(bpy.data.objects.new("Edge", me))

sun = bpy.data.lights.new("Sun", "SUN")
sun.energy, sun.color, sun.angle = 2.6, (1.0, .95, .86), .05
obj = bpy.data.objects.new("Sun", sun)
obj.rotation_euler = (math.radians(38), math.radians(-34), 0)
scene.collection.objects.link(obj)
scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
back = next(k for k in scene.world.node_tree.nodes if k.type == "BACKGROUND")
back.inputs["Color"].default_value, back.inputs["Strength"].default_value = (.6, .62, .72, 1), .45
cam = bpy.data.cameras.new("Cam")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", ACROSS, 2000
rise = math.asin(FLAT)
cam.shift_x, cam.shift_y = (W / 2 - U0) / W, (V0 - H / 2) / W
obj = bpy.data.objects.new("Cam", cam)
obj.location = (0, -600 * math.cos(rise), 600 * math.sin(rise))
obj.rotation_euler = (math.pi / 2 - rise, 0, 0)
scene.collection.objects.link(obj)
scene.camera = obj
r = scene.render
r.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples, scene.cycles.max_bounces = "CPU", 12 if bool(data["draft"]) else 48, 2
scene.cycles.use_denoising = True
r.threads_mode, r.threads = "FIXED", 7
r.film_transparent = True
r.resolution_x, r.resolution_y, r.resolution_percentage = int(W), int(H), 50 if bool(data["draft"]) else 100
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
scene.view_settings.view_transform = "Standard"
r.filepath = out
bpy.ops.render.render(write_still=True)
"""


def city_render(name, tmp, out, draft):
    """The command that draws the real level of a city from the direction of place()."""
    piece, tint, shine = CITIES[name]["liquid"]
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    np.savez(os.path.join(tmp, "scene.npz"), size=np.array((W, H, W / PX, U0, V0, FLAT)), draft=draft, liquid=piece, tint=lin(rgb(tint)), shine=shine, edge=lin(rgb(CITIES[name]["edge"])), peak=name == "cinderforum")
    with open(os.path.join(tmp, "city.py"), "w") as f:
        f.write(CITY_SCENE)
    base = os.path.abspath(os.path.join(GAME, "maps", name, name))
    return [os.path.join(tmp, "city.py"), "--", os.path.join(tmp, "scene.npz"), base + "_surfaces.png", base + "_level.npz", out]


# ---- frame, title, names -------------------------------------------------------------------------------------------

font = lambda size, name="seguisb.ttf": ImageFont.truetype("C:/Windows/Fonts/" + name, size)
BOSS = 44          # half the size of a boss's mark on the picture; MiniMap.cpp draws it as big
BRONZE, LIGHT, TEAL = (150, 112, 62), (232, 196, 128), (34, 74, 82)


def frame(pic, title, levels):
    d = ImageDraw.Draw(pic, "RGBA")
    d.rectangle((0, 0, W - 1, H - 1), outline=(10, 16, 20, 255), width=8)
    d.rectangle((8, 8, W - 9, H - 9), outline=TEAL + (255,), width=16)
    for i, c in ((22, BRONZE), (25, LIGHT), (27, BRONZE)):
        d.rectangle((i, i, W - 1 - i, H - 1 - i), outline=c + (255,), width=2)
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        q = lambda pts: [((W - 1 - x) if sx else x, (H - 1 - y) if sy else y) for x, y in pts]
        d.polygon(q([(0, 0), (190, 0), (150, 40), (74, 40), (40, 74), (40, 150), (0, 190)]), fill=(24, 48, 56, 255), outline=BRONZE + (255,), width=4)
        d.line(q([(168, 14), (142, 30), (68, 30), (30, 68), (30, 142), (14, 168)]), fill=LIGHT + (255,), width=3)
        d.polygon(q([(26, 10), (44, 26), (26, 44), (10, 26)]), fill=(70, 214, 220, 255), outline=LIGHT + (255,), width=3)
    f = font(44, "georgiab.ttf")
    words = f"{title}  ({levels})"
    half = d.textlength(words, font=f) / 2 + 60
    m = W / 2
    for grow, fill, line in ((14, (30, 24, 18, 255), BRONZE), (0, TEAL + (255,), LIGHT)):
        d.polygon([(m - half - grow, 6), (m + half + grow, 6), (m + half + 46 + grow, 46), (m + half + grow, 86 + grow / 2), (m - half - grow, 86 + grow / 2), (m - half - 46 - grow, 46)],
                  fill=fill, outline=line + (255,), width=4)
    d.text((m, 45), words, font=f, fill=(250, 232, 190), anchor="mm", stroke_width=2, stroke_fill=(20, 16, 12))


def finish(name, render):
    map_id, level, title, levels = MAPS[name]
    mobs = city_spots(name) if name in CITIES or name == "watercity2" else spots(map_id)
    wet = name.startswith("water")
    base = np.array((14, 34, 52) if wet else (44, 35, 28), float)
    grain = ndi.zoom(rng.random((H // 90 + 3, W // 90 + 3)), 90, order=1)[:H, :W] * .5 + ndi.zoom(rng.random((H // 7 + 3, W // 7 + 3)), 7, order=1)[:H, :W] * .22
    Y, X = np.mgrid[0:H, 0:W]
    vig = 1.15 - .6 * np.hypot((X - W / 2) / W, (Y - H / 2) / H) ** 1.3
    pic = Image.fromarray(np.clip(base * ((.62 + grain) * vig)[..., None], 0, 255).astype(np.uint8)).convert("RGBA")
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 190), (0, 26), render.getchannel("A"))
    pic.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    pic.alpha_composite(render)
    light = render.convert("RGB").filter(ImageFilter.GaussianBlur(20))
    bloom = np.clip(np.asarray(light, float) - 105, 0, 255) * .35 * (np.asarray(render.getchannel("A"), float) / 255)[..., None]
    pic = Image.fromarray(np.clip(np.asarray(pic.convert("RGB"), float) + bloom, 0, 255).astype(np.uint8)).convert("RGBA")
    # The ground is 15 % darker and paler, so the names and the marks of the monsters stand out on it.
    pic = ImageEnhance.Brightness(ImageEnhance.Color(pic).enhance(.85)).enhance(.85)
    d = ImageDraw.Draw(pic)

    def text(u, v, words, f, color, stroke=3, anchor="mm"):          # d and text are looked up when called
        d.text((u, v), words, font=f, fill=color, anchor=anchor, stroke_width=stroke, stroke_fill=(14, 13, 14))

    taken = [(0, 0, W, 104), (0, H - 40, W, H), (0, 0, 40, H), (W - 40, 0, W, H), (W - 376, H - 260, W, H)]      # frame and legend

    def free(box):
        return -sum(max(0, min(box[2], b[2]) - max(box[0], b[0])) * max(0, min(box[3], b[3]) - max(box[1], b[1])) for b in taken)

    def label(u, v, lines, gap, spread=0):
        """Writes lines (words, font, color, stroke) close to a point, where they cover the least of what is there."""
        wide = max(d.textlength(w, font=f) for w, f, _, _ in lines) + 8
        steps = [f.size * 1.08 for _, f, _, _ in lines]
        tall = sum(steps)
        places = [(u, v + gap + tall / 2), (u + gap + wide / 2, v), (u - gap - wide / 2, v), (u, v - gap - tall / 2),
                  (u + gap * .8 + wide / 2, v + gap * .7), (u - gap * .8 - wide / 2, v + gap * .7), (u + gap * .8 + wide / 2, v - gap * .7), (u - gap * .8 - wide / 2, v - gap * .7)]
        if spread:
            places = [(u, v)] + [(u + k * 34 * math.cos(a * math.tau / 16) * 1.6, v + k * 34 * math.sin(a * math.tau / 16)) for k in range(1, spread + 1) for a in range(16)]
        cu, cv = max(places, key=lambda p: (free((p[0] - wide / 2, p[1] - tall / 2, p[0] + wide / 2, p[1] + tall / 2)) - .02 * math.hypot(p[0] - u, p[1] - v)))
        taken.append((cu - wide / 2, cv - tall / 2, cu + wide / 2, cv + tall / 2))
        y = cv - tall / 2
        for (words, f, color, stroke), step in zip(lines, steps):
            text(cu, y + step / 2, words, f, color, stroke)
            y += step
        return cu - wide / 2, cv - tall / 2, cu + wide / 2, cv + tall / 2

    def swirl(x, y, words, color=(170, 120, 255)):
        u, v = place(x, y)
        layer = Image.new("RGBA", (W, H))
        s = ImageDraw.Draw(layer)
        s.ellipse((u - 40, v - 70, u + 40, v + 16), fill=color + (110,))
        layer = layer.filter(ImageFilter.GaussianBlur(14))
        s = ImageDraw.Draw(layer)
        s.ellipse((u - 24, v - 5, u + 24, v + 13), fill=(40, 34, 60, 255), outline=color + (255,), width=3)
        for k in range(5):
            s.arc((u - 21 + k * 3, v - 56 + k * 4, u + 21 - k * 3, v + 2 - k * 4), 40 * k, 40 * k + 290, fill=tuple(min(255, c + k * 22) for c in color) + (255,), width=4)
        pic.alpha_composite(layer)
        taken.append((u - 28, v - 58, u + 28, v + 16))
        doors.append((u, v, words))

    doors = []
    for s in mobs:
        u, v = place(s["x"], s["y"])
        k = 24 if s["tier"] < 2 else BOSS + 8
        taken.append((u - k, v - k, u + k, v + k))
    for x, y, words in {"landcity": [(108, 116, "To Water City"), (199, 47, "To the plateau"), (76, 170, "To the city")], "watercity1": [(43, 40, "To Land City")],
                        "dungeon": [PLACES.get("gate", (0, 0)) + ("To the cities",), tuple(PLACES.get("exit", (0, 0))) + ("Way out",)], "watercity2": [(18, 25, "To the cities"), (197, 201, "Way out")],
                        **{n: [PLACES.get("gate", (0, 0)) + ("To the cities",), PLACES.get("exit", (0, 0)) + ("Way out",)] for n in CITIES},
                        "meridian": [tuple(PLACES.get("gate", (0, 0))) + ("To the cities",), tuple(PLACES.get("exit", (0, 0))) + ("Way out",)]}[name]:
        swirl(x, y, words)
    for s in sorted(mobs, key=lambda s: (-s["tier"], -s["y"] - s["x"])):
        u, v = place(s["x"], s["y"])
        level_line = [] if name == "dungeon" and s["tier"] < 2 else [(f"Level {s['level']}", font(18 if s["tier"] < 2 else 22), (232, 232, 230), 3)]
        if s["tier"] == 2:
            # the boss's name on a dark plate with a border, so that nothing on the map is stronger
            names_of = [(w, font(30, "georgiab.ttf"), (255, 236, 204), 3) for w in s["name"].replace(", ", ",|", 1).upper().split("|")]
            put = text
            text = lambda *a: None          # first only the place
            box = label(u, v, names_of + level_line, BOSS + 20)
            text = put
            box = (box[0] - 10, box[1] - 5, box[2] + 10, box[3] + 7)
            taken[-1] = box
            plate = Image.new("RGBA", (W, H))
            ImageDraw.Draw(plate).rounded_rectangle(box, 12, fill=(26, 12, 12, 205), outline=(255, 176, 92, 255), width=3)
            pic.alpha_composite(plate)
            y = box[1] + 5
            for words, f, color, stroke in names_of + level_line:
                text((box[0] + box[2]) / 2, y + f.size * .54, words, f, color, stroke)
                y += f.size * 1.08
        else:
            label(u, v, [(s["name"], font(21 + s["tier"]), ((150, 236, 246), (255, 206, 104))[s["tier"]], 3)] + level_line, 27)
    for u, v, words in doors:
        label(u, v - 18, [(words, font(22), (236, 232, 246), 3)], 34)
    # the names of the areas stay behind the monsters: small, pale and see-through
    whole, over = d, Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(over)
    for words, color, u, v in LABELS[name]():
        soft = tuple(int(c * .55 + g * .45) for c, g in zip(color, (150, 164, 172)))
        label(u, v, [(line, font(17) if line.startswith("Level") else font(24, "georgiab.ttf"), (190, 198, 202) if line.startswith("Level") else soft, 3)
                     for line in words.split("|")], 0, 7)
    over.putalpha(over.getchannel("A").point(lambda a: int(a * .74)))
    pic.alpha_composite(over)
    d = whole
    frame(pic, title, levels)
    os.makedirs(os.path.join(GAME, "ui", "maps"), exist_ok=True)
    pic.convert("RGB").save(os.path.join(GAME, "ui", "maps", level + ".png"), optimize=True)

    marks = [Image.open(os.path.join(GAME, "ui", "map-marks", n + ".png")).convert("RGBA") for n in ("mob", "elite", "boss")]
    for s in sorted(mobs, key=lambda s: s["tier"]):
        u, v = place(s["x"], s["y"])
        r = 26 if s["tier"] < 2 else BOSS
        if s["tier"] == 2:          # as in MiniMap.cpp
            ImageDraw.Draw(pic).ellipse((u - r - 5, v - r - 5, u + r + 5, v + r + 5), fill=(20, 8, 8, 255), outline=(255, 176, 92, 255), width=4)
        pic.alpha_composite(marks[s["tier"]].resize((2 * r, 2 * r), Image.LANCZOS), (int(u) - r, int(v) - r))
    counts = [sum(s["tier"] == t for s in mobs) for t in (0, 1, 2)]
    if any(counts):
        d = ImageDraw.Draw(pic, "RGBA")
        x0, y0 = W - 366, H - 250
        d.rounded_rectangle((x0, y0, W - 60, H - 60), 12, fill=(20, 28, 34, 235), outline=BRONZE + (255,), width=3)
        text(x0 + 24, y0 + 30, "LEGEND", font(25, "georgiab.ttf"), (244, 222, 170), 0, "lm")
        for t, words in enumerate((f"{counts[0]} mob spots", f"{counts[1]} elite" + "s" * (counts[1] != 1), f"{counts[2]} boss" + "es" * (counts[2] != 1))):
            pic.alpha_composite(marks[t].resize((36, 36), Image.LANCZOS), (x0 + 22, y0 + 52 + t * 42))
            text(x0 + 72, y0 + 70 + t * 42, words, font(24), (232, 232, 236), 0, "lm")
    pic.convert("RGB").save(os.path.join(GAME, "maps", name, "painted_map.png"), optimize=True)


def on_map(rows, color=(240, 214, 158)):
    return lambda: [(words.upper(), color, *place(x, y)) for words, (x, y) in rows if (x, y)]


PLACES = {}
LABELS = {
    "cinderforum": lambda: city_labels("cinderforum"), "ravnsfjord": lambda: city_labels("ravnsfjord"), "hinokawa": lambda: city_labels("hinokawa"),
    "landcity": on_map([(n, p) for n, p in LAND] + [("Land City", (207, 78))]),
    "watercity1": on_map([(n, p) for n, p in WATER if p] + [("Poseidonia", (43, 66))]),
    "watercity2": lambda: port_labels(),
    "meridian": lambda: [(f"{n.upper()}|Level {lv}", tuple(int(c * 255) for c in rgb(MERIDIAN[n][1])), *place(255 - u, 255 - v)) for n, lv, u, v in (
        ("Toy Quarter", "600-620", 103, 10), ("Brass Sewers", "620-635", 205, 60), ("Foggy Row", "635-655", 245, 165), ("Music Hall", "655-665", 105, 246),
        ("Chimney Works", "665-680", 12, 165), ("The Dial", "685-700", 128, 98))] + [("THE STATION", (255, 226, 160), *place(PLACES["camp"][0] - 21, PLACES["camp"][1] + 21))],
    "dungeon": lambda: [(f"{n.upper()}|Level {lv}", tuple(int(c * 255) for c in rgb(DUNGEON[n][1])), *place(255 - u, 255 - v)) for n, lv, u, v in (
        ("Crystal Caverns", "100-115", 87, 46), ("Colonnade Crypts", "115-130", 169, 46), ("Styx Passage", "130-145", 210, 122),
        ("Tartarus Maze", "145-160", 46, 128), ("Forges of Hephaestus", "160-180", 87, 208), ("Hades Sanctum", "180-200", 169, 208))]
    + [("DUNGEON CAMP", (255, 226, 160), *place(*PLACES["camp"]))]}


def main():
    names = [a for a in sys.argv[1:] if a in MAPS] or list(MAPS)
    draft = "--draft" in sys.argv
    for name in names:
        att = np.fromfile(os.path.join(GAME, "maps", name, "walkmap.bin"), np.uint8).reshape(256, 256)
        mobs = city_spots(name) if name in CITIES or name == "watercity2" else spots(MAPS[name][0])
        if name == "dungeon":
            data = json.load(open(os.path.join(GAME, "maps", name, "places.json")))
            ys, xs = np.where(att & 1)
            PLACES.update(exit=tuple(data["exit"]), camp=(xs.mean() - 21, ys.mean() + 21), gate=(int(xs.mean()) + 8, int(ys.mean()) + 8))
        if name == "meridian" or name in CITIES:
            data = json.load(open(os.path.join(GAME, "maps", name, "places.json")))
            PLACES.update(exit=tuple(data["exit"]), camp=data["camp"], gate=tuple(data["gate"]))
        fit((att & 4) == 0, name == "landcity" or name in CITIES)
        with open(os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", MAPS[name][1] + ".txt"), "w") as f:
            f.write(f"{W} {H} {PX:.5f} {U0:.3f} {V0:.3f} {FLAT}")        # MiniMap.cpp places the hero and the marks with these
        kept = os.path.join(HERE, "..", "..", "tmp", "map-renders", name + ".png")
        if "--names" in sys.argv and os.path.exists(kept):
            finish(name, Image.open(kept).convert("RGBA"))
            print(name, "names painted", flush=True)
            continue
        if name not in CITIES:
            h, col, glow, hole, props, lights = {"dungeon": dungeon, "landcity": land, "meridian": meridian}.get(name, water)(att, mobs)
        with tempfile.TemporaryDirectory() as tmp:
            if name not in CITIES:
                np.savez(os.path.join(tmp, "scene.npz"), h=h.astype(np.float32), col=np.clip(col, 0, 1).astype(np.float32), glow=glow.astype(np.float32), hole=hole,
                     props=np.array(props, dtype=object), lights=np.array(lights, dtype=object), wet=name.startswith("water"),
                     size=np.array((W, H, W / PX, U0, V0, FLAT)), draft=draft)
            out = os.path.join(tmp, "render.png")
            job = city_render(name, tmp, out, draft) if name in CITIES else [os.path.join(HERE, "paint_maps_blender.py"), "--", os.path.join(tmp, "scene.npz"), out]
            log = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "3", "--python", *job],
                                 capture_output=True, text=True, errors="replace")
            if log.returncode or not os.path.exists(out):
                sys.exit(log.stdout[-1500:] + log.stderr[-2500:])
            render = Image.open(out).convert("RGBA").resize((W, H), Image.LANCZOS)
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            render.save(kept)
            finish(name, render)
        print(name, "painted", flush=True)


if __name__ == "__main__":
    main()
