"""The Under-Labyrinth (map 3): its walk map and the places of its monsters, from the blueprint.

Run: python game/unreal_export/blueprint_under_labyrinth.py, then python game/unreal_export/build_under_labyrinth.py
Writes game/maps/dungeon/walkmap.bin, places.json and a preview, the client's copy, and prints the rows of mob_spot.
Drawn as the admin map shows it (u to the right, v down); tiles are x = 255 - u, y = 255 - v.
"""
import collections
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "maps", "dungeon")
CLIENT = os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", "Dungeon.bin")
SAFE, BLOCKED, LOW, TUNNEL, BRIDGE, LAVA = 1, 4, 8, 32, 64, 128          # in a tunnel a hero only walks (WalkMaps.java)
CAMP_R, WIDE = 19, 7
TENTS = (-90, 0, 90, 132, -132)                 # round the fire, clear of the road and the portal
MOBS = ["crystal_satyr", "labyrinth_scarab", "drowned_oarsman", "minotaur_slave", "bronze_hoplite", "maze_spectre", "scarab_matriarch", "crypt_captain", "lantern_ferryman",
        "chainbreaker", "clockwork_centurion", "furnace_cyclops", "gear_hound", "oracle_of_hades", "cerberon", "gear_gorgon", "labyrinth_overseer", "talos"]          # from id 30
rnd = random.Random(7)
yy, xx = np.mgrid[0:256, 0:256]


def band(points, width):
    """A road of straight pieces with full corners."""
    out = np.zeros((256, 256), bool)
    for (u0, v0), (u1, v1) in zip(points, points[1:]):
        t = np.clip(((xx - u0) * (u1 - u0) + (yy - v0) * (v1 - v0)) / max(1e-6, (u1 - u0) ** 2 + (v1 - v0) ** 2), 0, 1)
        out |= np.maximum(abs(xx - u0 - t * (u1 - u0)), abs(yy - v0 - t * (v1 - v0))) <= width / 2
    return out


def steps(walk, slow, a):
    """Seconds, in running tiles, from a tile to every other one; a tunnel tile counts twice."""
    import heapq
    best, todo = np.full((256, 256), 1e9), [(0, a)]
    best[a[1], a[0]] = 0
    while todo:
        d, (x, y) = heapq.heappop(todo)
        if d > best[y, x]:
            continue
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            if walk[y + j, x + i] and walk[y, x + i] and walk[y + j, x]:
                n = d + (2 if slow[y, x] else 1)
                if n < best[y + j, x + i]:
                    best[y + j, x + i] = n
                    heapq.heappush(todo, (n, (x + i, y + j)))
    return best


def main():
    plan = json.load(open(os.path.join(OUT, "blueprint.json")))
    walk, places, areas = np.zeros((256, 256), bool), [], []
    mid = next(r["at"] for r in plan["rooms"] if r["what"] == "The Gear Gorgon")
    for a, b in plan["ways"]:
        if mid in (a, b):
            o = b if a == mid else a
            turn = mid[0] + math.copysign(27, o[0] - mid[0])
            walk |= band([o, (turn, o[1]), (turn, mid[1]), mid], WIDE)
        else:
            walk |= band([a, b], WIDE)
    holes = np.zeros((256, 256), bool)
    for r in plan["rooms"]:
        (u, v), tier = r["at"], r["tier"]
        p, q = xx - u, yy - v
        half = {-1: 7, 0: 9, 1: 10, 2: 17}[tier]
        if tier == 2:
            room = (abs(p) <= half) & (abs(q) <= half) & (abs(p) + abs(q) <= 27)
            for a, b in ((11, 4.5), (4.5, 11), (-11, 4.5), (-4.5, 11), (11, -4.5), (4.5, -11), (-11, -4.5), (-4.5, -11)):
                holes |= (abs(p - a) <= 1.1) & (abs(q - b) <= 1.1)                  # pillars round the hall
        elif r["area"] == "Crystal Caverns":                                        # caves: no straight wall
            angle, turn = np.arctan2(q, p), rnd.random() * 6
            room = np.hypot(p, q) <= half + 1.2 * np.sin(3 * angle + turn) + .6 * np.sin(5 * angle - turn)
        else:
            cut = {"Colonnade Crypts": 2, "Styx Passage": 1.75, "Tartarus Maze": 1.8, "Forges of Hephaestus": 1.65, "Hades Sanctum": 1.5}[r["area"]]
            room = (abs(p) <= half) & (abs(q) <= half) & (abs(p) + abs(q) <= half * cut)
            if r["area"] == "Colonnade Crypts" and tier >= 0:                       # columns in the corners
                holes |= (abs(abs(p) - half + 2.5) <= .8) & (abs(abs(q) - half + 2.5) <= .8)
        walk |= room
        x, y = 255 - round(u), 255 - round(v)
        areas.append(dict(area=r["area"], x=x, y=y))
        if tier >= 0:
            code = r["what"].lower().removeprefix("the ").replace(" ", "_")
            assert code in MOBS, code
            places.append(dict(mob=code, tier=tier, x=x, y=y, radius=4 if tier == 0 else 1, count=6 + sum(s["tier"] == 0 for s in places) % 2 if tier == 0 else 1))

    u, v = plan["camp"]
    p, q = xx - u, yy - v
    camp = np.maximum(np.maximum(abs(p), abs(q)), (abs(p) + abs(q)) / 1.42) <= CAMP_R
    walk |= camp
    holes |= p ** 2 + q ** 2 <= 1.6 ** 2                                            # the fire
    for deg in TENTS:                                                               # angles on the tiles: x is 255 - u, y is 255 - v
        a = math.radians(deg)
        holes |= (abs(p + 14 * math.cos(a)) <= 1.6) & (abs(q + 14 * math.sin(a)) <= 1.6)

    river, bridge = band(plan["river"], 5), np.zeros((256, 256), bool)
    for a, b in plan["bridges"]:
        bridge |= band([a, b], WIDE)
    bridge &= river & walk
    low, lava = river & ~walk, np.zeros((256, 256), bool)
    for a, b in plan["lava"]:
        lava |= ((xx - a) ** 2 + (yy - b) ** 2 <= 5.2 ** 2) & ~walk
    low |= lava
    before, tunnel, ways = walk & ~holes, np.zeros((256, 256), bool), []
    for a, b in plan["tunnels"]:
        way = band([a, b], 4)
        new = way & ~walk
        tunnel |= new
        vs = np.where(new)[0]
        ways.append(dict(x=round(255 - a[0], 1), y0=255 - int(vs.max()), y1=255 - int(vs.min())))
    walk = (walk | tunnel) & ~holes
    walk[[0, 1, 254, 255]] = walk[:, [0, 1, 254, 255]] = False

    att = np.where(walk, 0, BLOCKED).astype(np.uint8)
    att[camp & walk] |= SAFE
    att[low & ~walk] |= LOW
    att[lava & ~walk] |= LAVA
    att[tunnel & walk] |= TUNNEL
    att[bridge & walk] |= BRIDGE
    tiles = att[::-1, ::-1]                                                         # picture to tiles
    cx, cy = 255 - round(u), 255 - round(v)
    spawn, gate = (cx + 4, cy - 4), (cx + 8, cy + 8)
    last = next(s for s in places if s["mob"] == "talos")
    out = (last["x"], last["y"] - 12)
    comp, _ = ndi.label((tiles & BLOCKED) == 0)
    for s in places + areas + [dict(x=a, y=b) for a, b in (spawn, gate, out)]:
        assert not (tiles[s["y"] - 1:s["y"] + 2, s["x"] - 1:s["x"] + 2] & BLOCKED).any() and comp[s["y"], s["x"]] == comp[spawn[1], spawn[0]], s
    assert tiles[spawn[1], spawn[0]] == SAFE == tiles[gate[1], gate[0]]
    tiles.tofile(os.path.join(OUT, "walkmap.bin"))
    tiles.tofile(CLIENT)
    json.dump(dict(spawn=spawn, gate=gate, exit=out, camp=[round(255 - u, 1), round(255 - v, 1)], tents=TENTS, tunnels=ways, areas=areas, places=places),
              open(os.path.join(OUT, "places.json"), "w"), indent=1)

    now, then, slow = (tiles & BLOCKED) == 0, before[::-1, ::-1].copy(), (tiles & TUNNEL) > 0
    then[[0, 1, 254, 255]] = then[:, [0, 1, 254, 255]] = False
    for t in ways:
        a, b = (int(t["x"]), t["y0"] - 2), (int(t["x"]), t["y1"] + 2)
        long, short = steps(then, slow, a)[b[1], b[0]], steps(now, slow, a)[b[1], b[0]]
        print(f"tunnel at x {t['x']}: the way round {long:.0f}, through {short:.0f}: {100 - 100 * short / long:.0f} % less")
    far = steps(now, slow, spawn)
    print("from the camp to Talos:", far[last["y"], last["x"]], "tiles; before the tunnels", steps(then, slow, spawn)[last["y"], last["x"]])

    pic = np.zeros((256, 256, 3), np.uint8) + np.array((30, 32, 36), np.uint8)
    pic[walk], pic[camp & walk], pic[low & ~walk], pic[tunnel & walk], pic[bridge & walk] = (58, 95, 74), (150, 140, 90), (40, 90, 120), (140, 120, 90), (120, 80, 45)
    img = Image.fromarray(pic).resize((1024, 1024), 0)
    draw = ImageDraw.Draw(img)
    for s in places:
        a, b, n = (255 - s["x"]) * 4 + 2, (255 - s["y"]) * 4 + 2, (7, 9, 15)[s["tier"]]
        draw.ellipse((a - n, b - n, a + n, b + n), fill=((220, 50, 45), (240, 190, 40), (190, 80, 230))[s["tier"]])
    for (x, y), c in ((spawn, "white"), (gate, "lime"), (out, "lime")):
        draw.ellipse(((255 - x) * 4 - 4, (255 - y) * 4 - 4, (255 - x) * 4 + 8, (255 - y) * 4 + 8), fill=c)
    img.save(os.path.join(OUT, "walkmap_preview.png"))
    print(int(walk.sum()), "walkable tiles;", dict(collections.Counter(s["tier"] for s in places)), "monsters", sum(s["count"] for s in places), "spawn", spawn, "gate", gate, "exit", out)
    print(",\n".join(f"    ({MOBS.index(s['mob']) + 30}, {s['x']}, {s['y']}, {s['radius']}, {s['count']})" for s in places) + ";")


if __name__ == "__main__":
    main()
