"""Cinder Forum (map 5): the plan of the burning Roman city, its walk map, the places of its monsters and two pictures.

Run: python game/unreal_export/plan_cinderforum.py
Writes game/maps/cinderforum/blueprint.png, blueprint.json, walkmap.bin, places.json, allocation.png and the client's copy.

A Roman grid of streets and plazas, torn apart by lava that runs from the volcano behind the arena. The arrival is the temple court in the
south-west (tile 28, 28), the oval arena lies at the far end in the north-east. The way winds: Triumphal Way, Beast Market, Ember Baths,
Cinder Forum, Forges of Vulcan, The Great Arena. The great gate of the arena has fallen into the lava: heroes enter by its side gate.
Everything here is in tiles, x to the east and y to the north, as on the server; the pictures have north up.
"""
import heapq
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "maps", "cinderforum")
CLIENT = os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", "CinderForum.bin")
SAFE, BLOCKED, LOW, TUNNEL, BRIDGE = 1, 4, 8, 32, 64
FIRST = 84
AREAS = {"Triumphal Way": ("a89c8c", "215-230"), "Beast Market": ("b08c5c", "230-245"), "Ember Baths": ("8fa6b0", "255-260"),
         "Cinder Forum": ("b8a8b0", "265-275"), "Forges of Vulcan": ("a0705c", "280-285"), "The Great Arena": ("c89a5c", "285-300")}
TW, BM, EB, CF, FV, GA = AREAS
CAMP, TEMPLE = (28, 28), (38, 38)
ARENA, LONG, SHORT, WALL = (204, 204), 27.0, 21.0, 11.5          # middle, half axes of the sand, depth of the seats; the long axis runs north-west to south-east
# code, name, level, tier, tile, area, monsters, half width and half height of its plaza
SPOTS = [
    ("pit_champion", "Pit Champion", 215, 1, (78, 26), TW, 1, 11, 10), ("cinder_imp", "Cinder Imp", 220, 0, (26, 77), TW, 7, 11, 11),
    ("ash_legionary", "Ash Legionary", 230, 0, (75, 74), TW, 7, 12, 11), ("ash_centurion", "Ash Centurion", 230, 1, (123, 28), TW, 1, 11, 13),
    ("beastmaster", "The Beastmaster", 230, 2, (28, 124), BM, 1, 19, 19), ("ember_hound", "Ember Hound", 245, 0, (75, 122), BM, 7, 12, 14),
    ("magma_bull", "Magma Bull", 245, 1, (27, 170), BM, 1, 14, 11), ("lava_slinger", "Lava Slinger", 255, 0, (74, 168), EB, 7, 13, 11),
    ("vestal_of_embers", "Vestal of Embers", 255, 1, (28, 222), EB, 1, 13, 13), ("salamander_queen", "Salamander Queen", 260, 2, (77, 222), EB, 1, 18, 18),
    ("arena_netter", "Arena Netter", 265, 0, (123, 216), CF, 7, 14, 13), ("chariot_breaker", "Chariot Breaker", 265, 1, (122, 164), CF, 1, 18, 18),
    ("forge_golem", "Forge Golem", 275, 1, (122, 112), CF, 1, 18, 14), ("hellfire_crusader", "Hellfire Crusader", 280, 0, (171, 117), FV, 10, 14, 13),
    ("hellfire_crusader", "Hellfire Crusader", 280, 0, (169, 71), FV, 10, 13, 13), ("forge_master_ignis", "Forge Master Ignis", 280, 2, (172, 26), FV, 1, 18, 18),
    ("hellfire_crusader", "Hellfire Crusader", 280, 0, (226, 50), FV, 10, 14, 17), ("ash_lion", "Ash Lion", 285, 1, (227, 112), GA, 1, 14, 16),
    ("praetorian_of_cinders", "Praetorian of Cinders", 295, 1, (240, 168), GA, 1, 10, 12), ("praetorian_of_cinders", "Praetorian of Cinders", 295, 1, (168, 240), GA, 1, 12, 10),
    ("gladiator_of_ash", "Gladiator of Ash", 300, 2, ARENA, GA, 1, 0, 0)]
CODES = ["cinder_imp", "ash_legionary", "ember_hound", "lava_slinger", "arena_netter", "hellfire_crusader", "pit_champion", "ash_centurion", "magma_bull", "vestal_of_embers",
         "chariot_breaker", "forge_golem", "ash_lion", "praetorian_of_cinders", "beastmaster", "salamander_queen", "forge_master_ignis", "gladiator_of_ash"]
BACK = {0: "2 s", 1: "30 s", 2: "5 min"}
S = {}
for s in SPOTS:
    S.setdefault(s[0], []).append(s[4])
at = lambda code, i=0: S[code][i]
# streets run along the grid: from a place first along x, then along y ("xy"), or the other way ("yx")
STREETS = [(CAMP, at("pit_champion"), "xy", 10), (CAMP, at("cinder_imp"), "xy", 10), (at("pit_champion"), at("ash_legionary"), "yx", 9), (at("cinder_imp"), at("ash_legionary"), "xy", 9),
           (at("pit_champion"), at("ash_centurion"), "xy", 9), (at("cinder_imp"), at("beastmaster"), "xy", 9), (at("ash_legionary"), at("ember_hound"), "xy", 9),
           (at("beastmaster"), at("ember_hound"), "xy", 9), (at("beastmaster"), at("magma_bull"), "xy", 9), (at("ember_hound"), at("lava_slinger"), "xy", 9),
           (at("magma_bull"), at("lava_slinger"), "xy", 9), (at("magma_bull"), at("vestal_of_embers"), "xy", 9), (at("lava_slinger"), at("salamander_queen"), "yx", 9),
           (at("vestal_of_embers"), at("salamander_queen"), "xy", 9), (at("salamander_queen"), at("arena_netter"), "xy", 9), (at("arena_netter"), at("chariot_breaker"), "yx", 11),
           (at("forge_golem"), at("hellfire_crusader"), "xy", 10), (at("hellfire_crusader"), at("hellfire_crusader", 1), "yx", 9), (at("hellfire_crusader", 1), at("forge_master_ignis"), "yx", 9),
           (at("hellfire_crusader", 1), (226, 71), "xy", 9), (at("forge_master_ignis"), (226, 30), "xy", 9), ((226, 30), at("ash_lion"), "yx", 10),
           (at("ash_lion"), at("praetorian_of_cinders"), "xy", 10)]
SEWER = (at("ash_centurion"), (172, 27))          # the Cloaca under the lava: a shortcut, walked slowly
# lava: lines with a width; it bends a little
RIVERS = [([(150, 255), (146, 226), (147, 196), (158, 172), (172, 158), (190, 146), (212, 143), (255, 141)], 8.5),
          ([(164, 166), (149, 148), (147, 118), (147, 90), (134, 76)], 8), ([(122, 70), (143, 58), (147, 30), (146, 0)], 8),
          ([(122, 70), (102, 88), (99, 120), (98, 160), (100, 196), (101, 255)], 7.5), ([(0, 99), (28, 97), (56, 98), (76, 97), (100, 92)], 6.5),
          ([(0, 195), (26, 197), (52, 195), (76, 196), (100, 194)], 6.5), ([(186, 148), (196, 128), (199, 96), (200, 88)], 6.5)]
LAKES = [(122, 70, 17, 11), (164, 166, 13, 13), (50, 50, 7, 6), (201, 92, 8, 10), (52, 146, 6, 8), (50, 195, 7, 8)]
KIND = dict(block=0, street=1, lava=2, bridge=3, tunnel=4, safe=5, seats=6)


def oval(xx, yy):
    """Along the long and the short axis of the arena; negative short is towards the city."""
    a, b = xx - ARENA[0], yy - ARENA[1]
    return (a - b) / math.sqrt(2), (a + b) / math.sqrt(2)


def plan():
    yy, xx = np.mgrid[0:256, 0:256]
    what = np.zeros((256, 256), int)
    rng = np.random.default_rng(5)
    w = [ndi.gaussian_filter(rng.random((256, 256)), 9) for _ in range(2)]
    w = [(k - k.mean()) / k.std() * 1.5 for k in w]                    # the lava bends, the streets do not
    X, Y = xx + w[0], yy + w[1]
    for pts, wide in RIVERS:
        for p, q in zip(pts, pts[1:]):
            p, q = np.array(p, float), np.array(q, float)
            t = np.clip(((X - p[0]) * (q - p)[0] + (Y - p[1]) * (q - p)[1]) / ((q - p) ** 2).sum(), 0, 1)
            what[np.hypot(X - p[0] - t * (q - p)[0], Y - p[1] - t * (q - p)[1]) <= wide / 2] = KIND["lava"]
    for x, y, a, b in LAKES:
        what[((X - x) / a) ** 2 + ((Y - y) / b) ** 2 <= 1] = KIND["lava"]
    u, v = oval(xx, yy)
    seats = (u / (LONG + WALL)) ** 2 + (v / (SHORT + WALL)) ** 2 <= 1
    fallen = seats & (abs(u) < 7) & (v < -SHORT - 3.5)                 # the great gate lies in the lava
    what[seats] = KIND["seats"]
    what[fallen] = KIND["lava"]
    (ax, ay), (bx, by) = SEWER
    tube = (xx >= ax) & (xx <= bx) & (abs(yy - 27) <= 2)
    what[tube] = KIND["tunnel"]

    def band(x0, y0, x1, y1, wide):
        lo, hi = -(wide // 2), (wide - 1) // 2
        k = (xx >= min(x0, x1) + lo) & (xx <= max(x0, x1) + hi) & (yy >= min(y0, y1) + lo) & (yy <= max(y0, y1) + hi)
        what[k] = np.where((what[k] == KIND["lava"]) | (what[k] == KIND["bridge"]), KIND["bridge"], KIND["street"])
    for (x0, y0), (x1, y1), way, wide in STREETS:
        c = (x1, y0) if way == "xy" else (x0, y1)
        band(x0, y0, *c, wide)
        band(*c, x1, y1, wide)
    what[(xx >= 104) & (xx <= 140) & (yy >= 99) & (yy <= 181)] = 1     # the forum is one long square
    for code, name, lv, tier, (x, y), area, n, a, b in SPOTS:
        dx, dy = abs(xx - x), abs(yy - y)
        k = (dx <= a) & (dy <= b)
        if code == "beastmaster":                                      # a round pit
            k = dx ** 2 + dy ** 2 <= 19.5 ** 2
        elif area == EB and tier:                                      # baths: a hall with two round ends
            k = ((dx <= a) & (dy <= b - 6)) | ((dx <= a - 5) & (dy <= b)) | (np.hypot(np.maximum(dx - a + 6, 0), np.maximum(dy - b + 6, 0)) <= 6)
        what[k & (what != 1)] = 1
    sand = (u / LONG) ** 2 + (v / SHORT) ** 2 <= 1
    gates = (abs(v) <= 4.5) & (abs(u) >= LONG - 3) & (abs(u) <= LONG + WALL + 6)
    what[sand | gates] = 1
    # what stands on the plazas (islands of closed tiles)
    def post(x, y, r=1):
        what[(abs(xx - round(x)) <= r) & (abs(yy - round(y)) <= r)] = 0
    for i in range(8):
        a = (i + .5) * math.pi / 4
        x, y = at("beastmaster")
        post(x + 14 * math.cos(a), y + 14 * math.sin(a))
        x, y = at("forge_master_ignis")
        post(x + 13 * math.copysign(1, math.cos(a)) * (1 if abs(math.cos(a)) > .5 else .42), y + 13 * math.copysign(1, math.sin(a)) * (1 if abs(math.sin(a)) > .5 else .42))
    for t in (15, 55, 125, 165, 195, 235, 305, 345):                            # broken columns on the sand
        p, q = 20 * math.cos(math.radians(t)), 15 * math.sin(math.radians(t))
        post(ARENA[0] + (p + q) / math.sqrt(2), ARENA[1] + (q - p) / math.sqrt(2))
    x, y = at("salamander_queen")
    for sx in (-1, 1):                                                 # two pools of lava in the great bath
        what[(abs(xx - x - sx * 11) <= 2) & (abs(yy - y) <= 7) & (abs(yy - y) + abs(xx - x - sx * 11) <= 8)] = KIND["lava"]
    for y in range(105, 179, 12):                                      # two rows of columns in the forum
        for x in (109, 135):
            if abs(y - 117) > 2 or x == 109:
                post(x, y, .5)
    post(122, 138, 2)                                                  # the emperor without a head
    court = (abs(xx - CAMP[0]) <= 20) & (abs(yy - CAMP[1]) <= 20)
    what[court & (what != KIND["lava"]) | court & (np.maximum(abs(xx - CAMP[0]), abs(yy - CAMP[1])) <= 20)] = KIND["safe"]
    what[(xx - TEMPLE[0]) ** 2 + (yy - TEMPLE[1]) ** 2 <= 5.6 ** 2] = 0
    for x, y in ((15, 15), (15, 41), (41, 15)):
        post(x, y, .5)
    area = np.stack([np.hypot(xx - s[4][0], yy - s[4][1]) for s in SPOTS]).argmin(0)
    names = list(AREAS)
    area = np.array([names.index(s[5]) for s in SPOTS])[area]
    area[seats] = names.index(GA)
    return what, area


def ways(walk, tunnel, start, slow=True):
    """Tiles walked from start to every tile; a tunnel counts twice, or is closed."""
    cost, todo = np.full((256, 256), np.inf), [(0.0, *start)]
    cost[start[1], start[0]] = 0
    free = walk if slow else walk & ~tunnel
    while todo:
        c, x, y = heapq.heappop(todo)
        if c > cost[y, x]:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            i, j = x + dx, y + dy
            if 0 <= i < 256 and 0 <= j < 256 and free[j, i] and free[y, i] and free[j, x]:
                n = c + math.hypot(dx, dy) * (2 if tunnel[j, i] else 1)
                if n < cost[j, i] - 1e-9:
                    cost[j, i] = n
                    heapq.heappush(todo, (n, i, j))
    return cost


def main():
    os.makedirs(DIR, exist_ok=True)
    what, area = plan()
    K, names = KIND, list(AREAS)
    walk = np.isin(what, (K["street"], K["bridge"], K["tunnel"], K["safe"]))
    walk[[0, 1, 2, 253, 254, 255]] = walk[:, [0, 1, 2, 253, 254, 255]] = False
    tiles = np.where(walk, 0, BLOCKED).astype(np.uint8)
    for bit, kind, on in ((SAFE, "safe", walk), (LOW, "lava", ~walk), (TUNNEL, "tunnel", walk), (BRIDGE, "bridge", walk)):
        tiles[(what == K[kind]) & on] |= bit
    places = [dict(mob=c, id=FIRST + CODES.index(c), name=n, level=lv, tier=t, x=x, y=y, radius=(7 if k > 7 else 4) if t == 0 else 1, count=k)
              for c, n, lv, t, (x, y), a, k, *_ in SPOTS]
    areas = [dict(area=s[5], x=s[4][0], y=s[4][1]) for s in SPOTS]
    spawn, gate, out = (24, 24), (14, 28), (ARENA[0] + 9, ARENA[1] + 9)
    comp, _ = ndi.label(walk)
    for s in places + [dict(x=a, y=b) for a, b in (spawn, gate, out)]:
        assert walk[s["y"] - 1:s["y"] + 2, s["x"] - 1:s["x"] + 2].all() and comp[s["y"], s["x"]] == comp[spawn[1], spawn[0]], s
    assert tiles[spawn[1], spawn[0]] == SAFE == tiles[gate[1], gate[0]]
    lost = walk & (comp != comp[spawn[1], spawn[0]])
    assert not lost.any(), np.argwhere(lost)[:5]
    near = min(math.dist((a["x"], a["y"]), (b["x"], b["y"])) for i, a in enumerate(places) for b in places[:i])
    assert near >= 41, near
    far, short = ways(walk, what == K["tunnel"], spawn, False), ways(walk, what == K["tunnel"], spawn)
    for s in places:
        s["way"] = round(float(far[s["y"], s["x"]]))
        print(f"{s['name']:24}{s['level']}  on foot {s['way']:4}  with the sewer {short[s['y'], s['x']]:4.0f}")
    tiles.tofile(os.path.join(DIR, "walkmap.bin"))
    tiles.tofile(CLIENT)
    json.dump(dict(spawn=spawn, gate=gate, exit=out, camp=CAMP, areas=areas, places=places), open(os.path.join(DIR, "places.json"), "w"), indent=1)
    json.dump(dict(rooms=[dict(area=s[5], what=s[1], level=s[2], tier=s[3], count=s[6], at=s[4]) for s in SPOTS], streets=STREETS, tunnels=[SEWER], rivers=RIVERS, lakes=LAKES,
                   temple=TEMPLE, arena=dict(at=ARENA, long=LONG, short=SHORT, wall=WALL)), open(os.path.join(DIR, "blueprint.json"), "w"), indent=1)
    print("nearest %.1f" % near, "spawn", spawn, "gate", gate, "exit", out, "walkable", int(walk.sum()), "lava", int((what == 2).sum()), "monsters", sum(s["count"] for s in places))

    free, rnd, stand = walk, random.Random(8), []                      # the monsters where World.place would put them
    for s in places:
        mine = []
        for _ in range(s["count"]):
            for tries in range(120):
                x, y = s["x"] + rnd.randint(-s["radius"], s["radius"]), s["y"] + rnd.randint(-s["radius"], s["radius"])
                if free[y, x] and (x, y) not in mine and (tries >= 80 or free[y - 2:y + 3, x - 2:x + 3].all() and all(max(abs(x - a), abs(y - b)) > 1 for a, b in mine)):
                    mine.append((x, y))
                    break
        assert len(mine) == s["count"], s
        stand.append(mine)

    k, X0, Y0 = 6, 30, 90
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    s_ = lambda x, y: (X0 + (x + .5) * k, Y0 + (255 - y + .5) * k)
    line = dict(stroke_width=3, stroke_fill="#14100f", anchor="mm")
    COL = ("#5fe6ff", "#ffc23c", "#ff5a4b")
    rng = np.random.default_rng(4)
    pix = np.zeros((256, 256, 3)) + rgb("241f22")
    for i, z in enumerate(names):
        pix[walk & (area == i)] = rgb(AREAS[z][0]) * .8
    for _ in range(9000):                                              # roofs, only to see that it is a city
        x, y, w, h = rng.integers(3, 246), rng.integers(3, 246), rng.integers(4, 9), rng.integers(4, 9)
        if (what[y - 1:y + h + 1, x - 1:x + w + 1] == 0).all() and not walk[y - 1:y + h + 1, x - 1:x + w + 1].any() and (pix[y - 1:y + h + 1, x - 1:x + w + 1] == rgb("241f22")).all() and x + y < 424:
            pix[y:y + h, x:x + w] = rgb(("3a3236", "46393a", "33302f", "52342c")[rng.integers(4)])
    yy, xx = np.mgrid[0:256, 0:256]
    u, v = oval(xx, yy)
    ring = np.sqrt((u / LONG) ** 2 + (v / SHORT) ** 2)
    pix[(what == K["seats"])] = np.where(((ring * 11).astype(int) % 2 == 0)[..., None], rgb("7a6a5c"), rgb("5c4f48"))[what == K["seats"]]
    for kind, col in (("lava", "ff6a18"), ("bridge", "8f8178"), ("safe", "c8b88c"), ("tunnel", "8a7466")):
        pix[(what == K[kind]) & (walk | (kind == "lava"))] = rgb(col)
    base = Image.fromarray(np.clip(pix[::-1], 0, 255).astype(np.uint8)).resize((256 * k, 256 * k), Image.NEAREST)

    def words(d, x, y, text, size, fill):
        d.text((x, y), text, font=font(size), fill=fill, **line)

    def marks(d):
        for (a, b), label in ((spawn, "you arrive"), (gate, "portal"), (out, "way out")):
            x, y = s_(a, b)
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill="#8dffb0", outline="#14100f", width=2)
            words(d, x, y + 20, label, 16, "#8dffb0")

    # the blueprint: names and areas
    img = Image.new("RGB", (256 * k + 560, 256 * k + 120), "#171213")
    img.paste(base, (X0, Y0))
    d = ImageDraw.Draw(img)
    d.text((X0, 22), "CINDER FORUM  -  blueprint of the burning city (level 200 to 300)", font=font(36), fill="#ffe9d6")
    for s in places:
        x, y = s_(s["x"], s["y"])
        r = 15 if s["tier"] < 2 else 24
        shape = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
        if s["tier"] == 1:
            d.polygon(shape, fill=COL[1], outline="#14100f")
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill="#14100f" if s["tier"] == 0 else COL[2], outline=COL[s["tier"]], width=5)
        if s["tier"] == 0:
            words(d, x, y - 1, str(s["count"]), 16, COL[0])
        words(d, x, y + r + 14, s["name"], 19 if s["tier"] == 2 else 17, "white")
        words(d, x, y + r + 34, str(s["level"]), 17, "#ffe08a")
    marks(d)
    words(d, *s_(28, 45), "TEMPLE COURT (safe)", 20, "white")
    X, y = X0 + 256 * k + 30, Y0
    for i, (n, (col, lv)) in enumerate(AREAS.items()):
        d.rectangle([X, y, X + 30, y + 30], fill="#" + col)
        d.text((X + 44, y + 1), f"{i + 1}. {n}", font=font(22), fill="white")
        d.text((X + 300, y + 1), lv, font=font(22), fill="#ffe08a")
        y += 46
    for col, text in (("#ff6a18", "Lava (closed)"), ("#8f8178", "Bridge"), ("#8a7466", "Cloaca: old sewer, slow shortcut"), ("#3a3236", "Houses (closed)")):
        d.rectangle([X, y, X + 30, y + 30], fill=col)
        d.text((X + 44, y + 1), text, font=font(20), fill="white")
        y += 42
    g = places[-1]
    for text in (f"Between two places: {near:.0f} tiles or more", f"Arrival to the Gladiator: {g['way']} tiles", f"through the Cloaca: {short[g['y'], g['x']]:.0f}"):
        d.text((X, y + 16), text, font=font(20), fill="#ffe08a")
        y += 34
    img.save(os.path.join(DIR, "blueprint.png"))

    # the allocation: every monster
    img = Image.new("RGB", (256 * k + 1010, 256 * k + 130), "#171213")
    img.paste(base.point(lambda c: int(c * .75)), (X0, Y0))
    d = ImageDraw.Draw(img)
    d.text((X0, 22), "CINDER FORUM  -  allocation: every dot is one monster", font=font(36), fill="#ffe9d6")
    for n, (s, mine) in enumerate(zip(places, stand), 1):
        x, y = s_(s["x"], s["y"])
        if s["tier"] == 0:
            r = (s["radius"] + .5) * k
            d.rectangle([x - r, y - r, x + r, y + r], outline=COL[0], width=2)
        for a, b in mine:
            p, q = s_(a, b)
            r = (6, 10, 16)[s["tier"]]
            d.ellipse([p - r, q - r, p + r, q + r], fill=COL[s["tier"]], outline="#14100f", width=2)
        top = (s["radius"] + 2.6) * k + (12 if s["tier"] else 0)
        words(d, x, y - top, str(n), 27, "white")
        words(d, x, y + top, f"lvl {s['level']}", 17, "#ffe08a")
    marks(d)
    cols, X, y = (0, 48, 340, 430, 510, 590, 690, 800), X0 + 256 * k + 36, Y0
    for c, t in zip(cols, ("#", "Monster", "Level", "Tier", "Here", "In all", "Back", "Tile")):
        d.text((X + c, y), t, font=font(20), fill="#b8a498")
    y += 36
    for n, s in enumerate(places, 1):
        d.rectangle([X - 8, y - 4, X + 916, y + 40], fill="#221b1c" if n % 2 else "#2a2223")
        row = (str(n), s["name"], str(s["level"]), ("Mob", "Elite", "Boss")[s["tier"]], str(s["count"]), str(sum(p["count"] for p in places if p["id"] == s["id"])), BACK[s["tier"]], f"{s['x']}, {s['y']}")
        for c, t in zip(cols, row):
            d.text((X + c, y + 3), t, font=font(20, c not in (0, 690, 800)), fill=COL[s["tier"]] if c in (0, 48, 430) else "white")
        y += 47
    y += 24
    mobs = [sum(s["count"] for s in places if s["tier"] == t) for t in (0, 1, 2)]
    for text in (f"{sum(mobs)} monsters at once: {mobs[0]} mobs, {mobs[1]} elites, {mobs[2]} bosses",
                 "Each kind has one place. Only the last mob (Hellfire Crusader) has three and the last elite (Praetorian of Cinders) two.",
                 "Blue square: where the group can stand. Groups of 7 use 9 x 9 tiles, groups of 10 use 15 x 15."):
        d.text((X, y), text, font=font(18, False), fill="#ffe9d6")
        y += 32
    img.save(os.path.join(DIR, "allocation.png"))


if __name__ == "__main__":
    main()
