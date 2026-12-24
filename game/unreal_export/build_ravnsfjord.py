"""Ravnsfjord (map 6): its walk map and the places of its monsters, from blueprint_ravnsfjord.py, and the pictures of the plan.

Run: python game/unreal_export/build_ravnsfjord.py
Writes game/maps/ravnsfjord/walkmap.bin, places.json, blueprint.json, blueprint.png, allocation.png and the client's copy."""
import json
import math
import os
import random
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

import blueprint_ravnsfjord as bp

OUT = bp.DIR
CLIENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", "Ravnsfjord.bin")
SAFE, BLOCKED, LOW, TUNNEL, BRIDGE = 1, 4, 8, 32, 64
BACK = ("2 s", "30 s", "5 min")
tile = lambda u, v: (255 - round(u), 255 - round(v))


def ways(free, start, slow=None):
    """Steps from start to every tile; two for a tile of slow. No diagonal step past a blocked corner."""
    import heapq
    D = np.full((256, 256), np.inf)
    D[start[1], start[0]] = 0
    todo = [(0, *start)]
    while todo:
        c, x, y = heapq.heappop(todo)
        if c > D[y, x]:
            continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            X, Y = x + a, y + b
            if 0 <= X < 256 and 0 <= Y < 256 and free[Y, X] and free[y, X] and free[Y, x]:
                n = c + math.hypot(a, b) * (2 if slow is not None and slow[Y, X] else 1)
                if n < D[Y, X] - 1e-9:
                    D[Y, X] = n
                    heapq.heappush(todo, (n, X, Y))
    return D


def picture(file, title, what, area, walk, places, stand, marks, allocation):
    k, X0, Y0 = 6, 30, 90
    img = Image.new("RGB", (256 * k + (1010 if allocation else 540), 256 * k + 130), "#14191d")
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    pix = np.zeros((256, 256, 3)) + (rgb("20292f") if allocation else rgb("2a3a3c"))
    pix *= (1 + bp.noise(1.2, 9) * (.05 if allocation else .14))[..., None]
    for i, c in enumerate(bp.COLOR):
        pix[walk & (area == i)] = rgb(c) * (.68 if allocation else .95)
    for kind, col in (("water", "15405f"), ("bridge", "9a6e40"), ("safe", "b39a55"), ("tunnel", "a9dcea"), ("ice", None)):
        m = what == bp.KIND[kind]
        pix[m] = rgb(col) if col else pix[m] * .72 + rgb("9fdcf2") * .28
    pix[np.isin(what, bp.WALK) & ~walk] = rgb("20292f")
    img.paste(Image.fromarray(np.clip(pix, 0, 255).astype(np.uint8)).resize((256 * k, 256 * k), Image.NEAREST), (X0, Y0))
    d = ImageDraw.Draw(img)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    s_ = lambda x, y: (X0 + (255 - x + .5) * k, Y0 + (255 - y + .5) * k)
    line = dict(stroke_width=3, stroke_fill="#14191d", anchor="mm")
    COL = ("#5fe6ff", "#ff9d2e", "#ff4b4b")
    d.text((X0, 22), title, font=font(36), fill="#eaf6fb")
    for n, (s, mine) in enumerate(zip(places, stand), 1):
        x, y = s_(s["x"], s["y"])
        if allocation and s["tier"] == 0:
            r = (s["radius"] + .5) * k
            d.rectangle([x - r, y - r, x + r, y + r], outline="#5fe6ff", width=2)
        for a, b in mine if allocation else [(s["x"], s["y"])]:
            p, q = s_(a, b)
            r = (6, 10, 16)[s["tier"]] if allocation else (13, 13, 20)[s["tier"]]
            d.ellipse([p - r, q - r, p + r, q + r], fill=COL[s["tier"]], outline="#14191d", width=2)
        if allocation:
            top = (s["radius"] + 2.6) * k + (12 if s["tier"] else 0)
            d.text((x, y - top), str(n), font=font(27), fill="white", **line)
            d.text((x, y + top), f"lvl {s['level']}", font=font(17), fill="#ffe08a", **line)
        else:
            d.text((x, y + 32), s["name"], font=font(18), fill="white", **line)
            d.text((x, y + 52), f"{s['level']}" + (f"  x{s['count']}" if s["count"] > 1 else ""), font=font(17), fill="#ffe08a", **line)
    for (a, b), label in marks:
        x, y = s_(a, b)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill="#8dffb0", outline="#14191d", width=2)
        d.text((x, y + 20), label, font=font(16), fill="#8dffb0", **line)
    X, y = X0 + 256 * k + 36, Y0
    if not allocation:
        d.text((X, y), "Areas, in the order you walk", font=font(26), fill="#eaf6fb")
        y += 48
        for i, name in enumerate(bp.AREAS):
            lv = [s["level"] for s in places if s["region"] == name]
            d.rectangle([X, y, X + 30, y + 30], fill="#" + bp.COLOR[i])
            d.text((X + 44, y + 1), f"{i + 1}. {name}", font=font(21), fill="white")
            d.text((X + 330, y + 1), f"{min(lv)}-{max(lv)}", font=font(21), fill="#ffe08a")
            y += 44
        y += 20
        for col, text in (("#15405f", "Open water, dark and deep"), ("#7fb6cf", "Thick ice: you can walk on it"), ("#9a6e40", "Bridges and jetties"), ("#a9dcea", "Ice cave: a short way, walked slowly"),
                          ("#b39a55", "Safe harbour camp"), ("#2a3a3c", "Cliffs and pine wood"), (COL[0], "Group of mobs"), (COL[1], "Elite"), (COL[2], "Boss")):
            d.rectangle([X, y, X + 30, y + 30], fill=col)
            d.text((X + 44, y + 1), text, font=font(20), fill="white")
            y += 42
    else:
        cols = (0, 48, 340, 430, 510, 590, 690, 800)
        for c, t in zip(cols, ("#", "Monster", "Level", "Tier", "Here", "In all", "Back", "Tile")):
            d.text((X + c, y), t, font=font(20), fill="#8fa3ad")
        y += 36
        total = {i: sum(s["count"] for s in places if s["id"] == i) for i in {s["id"] for s in places}}
        for n, s in enumerate(places, 1):
            d.rectangle([X - 8, y - 4, X + 916, y + 40], fill="#1b2227" if n % 2 else "#20282e")
            row = (str(n), s["name"], str(s["level"]), ("Mob", "Elite", "Boss")[s["tier"]], str(s["count"]), str(total[s["id"]]), BACK[s["tier"]], f"{s['x']}, {s['y']}")
            for c, t in zip(cols, row):
                d.text((X + c, y + 3), t, font=font(20, c not in (0, 690, 800)), fill=COL[s["tier"]] if c in (0, 48, 430) else "white")
            y += 47
        y += 24
        m = [sum(s["count"] for s in places if s["tier"] == t) for t in (0, 1, 2)]
        for text in (f"{sum(m)} monsters at once: {m[0]} mobs, {m[1]} elites, {m[2]} bosses", "Each kind has one place. Only the last mob (Frost Troll) has three and the last elite (Hearth Guard) two.",
                     "Blue square: where the group can stand. Groups of 7 use 9 x 9 tiles, groups of 10 use 15 x 15."):
            d.text((X, y), text, font=font(18, False), fill="#eaf6fb")
            y += 32
    img.save(os.path.join(OUT, file))


def main():
    what, area, foot, safe = bp.plan()
    walk = np.isin(what, bp.WALK) & ~foot
    att = np.where(walk, 0, BLOCKED).astype(np.uint8)
    K = bp.KIND
    for bit, on in ((SAFE, safe & walk), (LOW, what == K["water"]), (TUNNEL, (what == K["tunnel"]) & walk), (BRIDGE, (what == K["bridge"]) & walk)):
        att[on] |= bit
    tiles = att[::-1, ::-1]
    places = []
    for (u, v), z, code, name, lv, tier, count in bp.SPOTS.values():
        x, y = tile(u, v)
        places.append(dict(mob=code, id=bp.FIRST + bp.CODES.index(code), name=name, region=bp.AREAS[z], level=lv, tier=tier, x=x, y=y,
                           radius=(4 if count <= 7 else 7) if tier == 0 else 1, count=count))
    areas = [dict(area=s["region"], x=s["x"], y=s["y"]) for s in places]
    cx, cy = tile(*bp.CAMP)
    spawn, gate, out = (cx - 7, cy + 2), (cx + 8, cy + 6), tile(217, 17)
    comp, _ = ndi.label((tiles & BLOCKED) == 0)
    for s in places + [dict(x=a, y=b) for a, b in (spawn, gate, out)]:
        assert not (tiles[s["y"] - 1:s["y"] + 2, s["x"] - 1:s["x"] + 2] & BLOCKED).any() and comp[s["y"], s["x"]] == comp[spawn[1], spawn[0]], s
    assert tiles[spawn[1], spawn[0]] == SAFE == tiles[gate[1], gate[0]]
    assert sorted({s["id"] for s in places}) == list(range(102, 120))
    near = min(math.hypot(a["x"] - b["x"], a["y"] - b["y"]) for a in places for b in places if a is not b)
    assert near >= 41, near
    free, slow = (tiles & BLOCKED) == 0, (tiles & TUNNEL) > 0
    long, short = ways(free & ~slow, spawn), ways(free, spawn, slow)
    for s in places:
        s["walk"], s["walk_caves"] = int(long[s["y"], s["x"]]), int(short[s["y"], s["x"]])
    places.sort(key=lambda s: (s["level"], s["tier"], s["walk"]))
    tiles.tofile(os.path.join(OUT, "walkmap.bin"))
    tiles.tofile(CLIENT)
    paths, caves = bp.lines()
    flat = lambda ls: [[[round(255 - float(u), 2), round(255 - float(v), 2)] for u, v in l[::4]] for l in ls]
    json.dump(dict(paths=flat(paths), tunnels=flat(caves), things=[[k, *tile(u, v), s] for k, u, v, s in bp.things()]), open(os.path.join(OUT, "blueprint.json"), "w"))
    json.dump(dict(spawn=spawn, gate=gate, exit=out, camp=[cx, cy], areas=areas, places=places), open(os.path.join(OUT, "places.json"), "w"), indent=1)
    print("spawn", spawn, "gate", gate, "exit", out, "walkable", int(walk.sum()), "ice", int((what == 6).sum()), "water", int((what == 2).sum()), "bridge", int((what == 3).sum()), "nearest %.1f" % near)
    for s in places:
        print(f"{s['level']} {s['name']:18} {s['region']:18} {s['x']:4}{s['y']:4}  walk {s['walk']:5}  with the caves {s['walk_caves']}")

    rnd, stand = random.Random(8), []                             # where World.place would put them
    for s in places:
        mine = []
        for _ in range(s["count"]):
            for tries in range(120):
                x, y = s["x"] + rnd.randint(-s["radius"], s["radius"]), s["y"] + rnd.randint(-s["radius"], s["radius"])
                if (x, y) not in mine and free[y - 2:y + 3, x - 2:x + 3].all() and all(max(abs(x - a), abs(y - b)) > 1 for a, b in mine):
                    mine.append((x, y))
                    break
        assert len(mine) == s["count"], s
        stand.append(mine)
    marks = ((spawn, "you arrive"), (gate, "portal"), (out, "way out"))
    picture("blueprint.png", "RAVNSFJORD  -  blueprint of the frozen fjords (level 300 to 400)", what, area, walk, places, stand, marks, False)
    picture("allocation.png", "RAVNSFJORD  -  allocation: every dot is one monster", what, area, walk, places, stand, marks, True)


if __name__ == "__main__":
    main()
