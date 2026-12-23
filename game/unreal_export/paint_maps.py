"""Paints the game's maps as tilted, cut-away pictures with a frame, a title and names.

Run: python game/unreal_export/paint_maps.py [landcity watercity1 watercity2 dungeon] [--draft]
Each map becomes a small 3D model made from its real walk map, rendered by Blender (paint_maps_blender.py) from the
direction of the game camera (yaw 45), so a tile has an exact place on the picture (see place(); MiniMap.cpp has the same numbers).
Writes game/ui/maps/<Level>.png (for the game, which draws the marks itself) and game/maps/<map>/painted_map.png (with the marks).
Names and places of the monsters come from the server's database.
"""
import math
import os
import random
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
W, H, FLAT, TALL = 2048, 1360, 0.62, 0.785          # the picture and its tilt
PX, U0, V0 = 5.3, 1024.0, 706.0                     # pixels per tile, and where the middle of the map lies; fit() sets them for each map
MAPS = {"landcity": (1, "LandCity", "LAND CITY", "LVL 1–100"), "watercity1": (2, "WaterCity1", "WATER CITY", "LVL 1–100"),
        "dungeon": (3, "Dungeon", "THE UNDER-LABYRINTH", "LVL 100–200"), "watercity2": (4, "WaterCity2", "PORT MERCY", "LVL 500–600")}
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
    dist = np.stack([np.hypot(xx - s["x"], yy - s["y"]) - (9 if s["tier"] == 2 else 0) for s in mobs])
    names = list(DUNGEON)
    near = np.array([names.index(s["region"]) for s in mobs])[dist.argmin(0)]
    floor = np.array([rgb(DUNGEON[n][0]) for n in names])[near]
    floor[ndi.binary_dilation(camp, iterations=3)] = rgb("a98f5e")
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
    for k in range(8):
        a = k * math.pi / 4 + .39
        props.append(("tent", cx + 13 * math.cos(a), cy + 13 * math.sin(a), 0, 3.0, a, rnd.choice(("d9c08c", "c9a66e", "b98f62"))))
    props.append(("fire", cx, cy, 0, 2.2, 0, "ff9a35"))
    lights = [(s["x"], s["y"], 5, (170, 300, 700)[s["tier"]], DUNGEON[s["region"]][1]) for s in mobs] + [(cx, cy, 6, 900, "ffb45e")]
    return h, col, glow, hole, props, lights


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


# ---- frame, title, names -------------------------------------------------------------------------------------------

font = lambda size, name="seguisb.ttf": ImageFont.truetype("C:/Windows/Fonts/" + name, size)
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
    mobs = spots(map_id)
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
    d = ImageDraw.Draw(pic)

    def text(u, v, words, f, color, stroke=3, anchor="mm"):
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
        k = 22 if s["tier"] < 2 else 31
        taken.append((u - k, v - k, u + k, v + k))
    for x, y, words in {"landcity": [(108, 116, "To Water City"), (199, 47, "To the plateau"), (76, 170, "To the city")], "watercity1": [(43, 40, "To Land City")],
                        "dungeon": [PLACES.get("gate", (0, 0)) + ("To the cities",), tuple(PLACES.get("exit", (0, 0))) + ("Way out",)], "watercity2": [(20, 17, "Arrival")]}[name]:
        swirl(x, y, words)
    for s in sorted(mobs, key=lambda s: (-s["tier"], -s["y"] - s["x"])):
        u, v = place(s["x"], s["y"])
        level_line = [] if name == "dungeon" and s["tier"] < 2 else [(f"Level {s['level']}", font(18 if s["tier"] < 2 else 22), (232, 232, 230), 3)]
        if s["tier"] == 2:
            names_of = [(w, font(31, "georgiab.ttf"), (255, 226, 186), 4) for w in s["name"].replace(", ", ",|", 1).upper().split("|")]
            label(u, v, names_of + level_line, 34)
        else:
            label(u, v, [(s["name"], font(21 + s["tier"]), ((150, 236, 246), (255, 206, 104))[s["tier"]], 3)] + level_line, 27)
    for u, v, words in doors:
        label(u, v - 18, [(words, font(22), (236, 232, 246), 3)], 34)
    for words, color, u, v in LABELS[name]():
        label(u, v, [(line, font(24) if line.startswith("Level") else font(33, "georgiab.ttf"), (232, 230, 226) if line.startswith("Level") else color, 5)
                     for line in words.split("|")], 0, 7)
    frame(pic, title, levels)
    os.makedirs(os.path.join(GAME, "ui", "maps"), exist_ok=True)
    pic.convert("RGB").save(os.path.join(GAME, "ui", "maps", level + ".png"), optimize=True)

    marks = [Image.open(os.path.join(GAME, "ui", "map-marks", n + ".png")).convert("RGBA") for n in ("mob", "elite", "boss")]
    for s in sorted(mobs, key=lambda s: s["tier"]):
        u, v = place(s["x"], s["y"])
        r = 26 if s["tier"] < 2 else 31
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
    "landcity": on_map([(n, p) for n, p in LAND] + [("Land City", (207, 78))]),
    "watercity1": on_map([(n, p) for n, p in WATER if p] + [("Poseidonia", (43, 66))]),
    "watercity2": lambda: [],
    "dungeon": lambda: [(f"{n.upper()}|Level {lv}", tuple(int(c * 255) for c in rgb(DUNGEON[n][1])), u, v) for n, lv, u, v in (
        ("Crystal Caverns", "100-115", 1560, 500), ("Colonnade Crypts", "115-130", 480, 170), ("Styx Passage", "130-145", 230, 700),
        ("Tartarus Maze", "145-160", 520, 900), ("Forges of Hephaestus", "160-180", 1760, 640), ("Hades Sanctum", "180-200", 800, 1190))]
    + [("DUNGEON CAMP", (255, 226, 160), *place(*PLACES["camp"]))]}


def main():
    names = [a for a in sys.argv[1:] if a in MAPS] or list(MAPS)
    draft = "--draft" in sys.argv
    for name in names:
        att = np.fromfile(os.path.join(GAME, "maps", name, "walkmap.bin"), np.uint8).reshape(256, 256)
        mobs = spots(MAPS[name][0])
        if name == "dungeon":
            import json
            data = json.load(open(os.path.join(GAME, "maps", name, "places.json")))
            ys, xs = np.where(att & 1)
            PLACES.update(exit=data["exit"], camp=(xs.mean() - 21, ys.mean() + 21), gate=(int(xs.mean()) + 8, int(ys.mean()) + 8))
        fit((att & 4) == 0, name == "landcity")
        with open(os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", MAPS[name][1] + ".txt"), "w") as f:
            f.write(f"{W} {H} {PX:.5f} {U0:.3f} {V0:.3f} {FLAT}")        # MiniMap.cpp places the hero and the marks with these
        h, col, glow, hole, props, lights = {"dungeon": dungeon, "landcity": land}.get(name, water)(att, mobs)
        with tempfile.TemporaryDirectory() as tmp:
            np.savez(os.path.join(tmp, "scene.npz"), h=h.astype(np.float32), col=np.clip(col, 0, 1).astype(np.float32), glow=glow.astype(np.float32), hole=hole,
                     props=np.array(props, dtype=object), lights=np.array(lights, dtype=object), wet=name.startswith("water"),
                     size=np.array((W, H, W / PX, U0, V0, FLAT)), draft=draft)
            out = os.path.join(tmp, "render.png")
            log = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "3", "--python", os.path.join(HERE, "paint_maps_blender.py"), "--", os.path.join(tmp, "scene.npz"), out],
                                 capture_output=True, text=True, errors="replace")
            if log.returncode or not os.path.exists(out):
                sys.exit(log.stdout[-1500:] + log.stderr[-2500:])
            finish(name, Image.open(out).convert("RGBA").resize((W, H), Image.LANCZOS))
        print(name, "painted", flush=True)


if __name__ == "__main__":
    main()
