"""Hinokawa (map 7): its walk map and the places of its monsters, from the blueprint, and the allocation picture.

Run: python game/unreal_export/blueprint_hinokawa.py, then python game/unreal_export/build_hinokawa.py
Writes game/maps/hinokawa/walkmap.bin, places.json, allocation.png and the client's copy (Content/WalkMaps/Hinokawa.bin).
"""
import json
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

import blueprint_hinokawa as bp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = bp.DIR
CLIENT = os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", "Hinokawa.bin")
SAFE, BLOCKED, LOW, BRIDGE = 1, 4, 8, 64
FIRST = 120
CODES = ("ashigaru_gunner lantern_ghost ronin kitsune_inquisitor kappa steam_oni matchlock_captain tengu_swordmaster spider_bride bell_monk nine_tail_fox bamboo_shinobi "
         "clockwork_samurai thunder_drummer bone_giant river_dragon lady_of_the_red_moon demon_shogun").split()
BACK = {0: "2 s", 1: "30 s", 2: "5 min"}


def main():
    what, area = bp.plan()
    K, (xx, yy) = bp.KIND, (bp.xx, bp.yy)
    walk = np.isin(what, (K["street"], K["bridge"], K["safe"]))
    u, v = bp.SHRINE
    for a, b in ((-9, -9), (9, -9), (-9, 9), (9, 9)):              # four stone lanterns in the shrine court
        walk[v + b, u + a] = False
    walk[(xx - u) ** 2 + (yy - v) ** 2 <= 2.3 ** 2] = False       # the old cherry tree in the middle
    att = np.where(walk, 0, BLOCKED).astype(np.uint8)
    for bit, kind, on in ((SAFE, "safe", walk), (LOW, "river", ~walk), (BRIDGE, "bridge", walk)):
        att[(what == K[kind]) & on] |= bit
    first, _ = ndi.label((att & BLOCKED) == 0)                     # a corner cut off by the river is no ground
    lost = (first > 0) & (first != first[v, u + 6])
    print("cut off tiles closed:", int(lost.sum()))
    att[lost], walk = BLOCKED, walk & ~lost
    tiles = att[::-1, ::-1]
    names, places, areas = list(bp.AREA), [], []
    turn = lambda p: (255 - round(p[0]), 255 - round(p[1]))
    for (a, b), z, name, lv, tier, count, half in bp.SPOTS.values():
        x, y = turn((a, b))
        areas.append(dict(area=bp.AREA[z][0], x=x, y=y))
        if tier >= 0:
            code = name.lower().removeprefix("the ").replace("-", "_").replace(" ", "_")
            places.append(dict(mob=code, id=FIRST + CODES.index(code), name=name, level=lv, tier=tier, x=x, y=y, radius=(4 if count <= 7 else 7) if tier == 0 else 1, count=count, region=bp.AREA[z][0], half=half))
    cx, cy = 255 - u, 255 - v
    last = next(s for s in places if s["mob"] == "demon_shogun")
    spawn, gate, out = (cx + 6, cy), (cx - 11, cy), (last["x"], last["y"] - 11)
    comp, _ = ndi.label((tiles & BLOCKED) == 0)
    for s in places + [dict(x=a, y=b) for a, b in (spawn, gate, out)]:
        assert not (tiles[s["y"] - 1:s["y"] + 2, s["x"] - 1:s["x"] + 2] & BLOCKED).any() and comp[s["y"], s["x"]] == comp[spawn[1], spawn[0]], s
    assert tiles[spawn[1], spawn[0]] == SAFE == tiles[gate[1], gate[0]]
    assert sorted({s["id"] for s in places}) == list(range(FIRST, FIRST + 18))
    tiles.tofile(os.path.join(OUT, "walkmap.bin"))
    tiles.tofile(CLIENT)
    line = [(255 - a, 255 - b) for a, b in bp.RIVER]
    bridges = [dict(name=k, a=turn(a), b=turn(b), half=5.2 if k == "great" else 4.4) for k, (a, b) in bp.BRIDGES.items()]
    json.dump(dict(spawn=spawn, gate=gate, exit=out, camp=[cx, cy], areas=areas, places=places, bridges=bridges, river=line, cannon=turn(bp.SPOTS["yard"][0])), open(os.path.join(OUT, "places.json"), "w"), indent=1)
    np.save(os.path.join(OUT, "areas.npy"), area[::-1, ::-1].astype(np.uint8))          # the area of every tile, for the level
    print("spawn", spawn, "gate", gate, "exit", out, "walkable", int(walk.sum()), "monsters", sum(s["count"] for s in places))

    # the monsters where World.place would put them: open ground, not beside each other
    free, rnd, stand = (tiles & BLOCKED) == 0, random.Random(8), []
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
    img = Image.new("RGB", (256 * k + 1010, 256 * k + 130), "#14191d")
    pix = np.zeros((256, 256, 3), np.uint8) + np.array((30, 38, 36), np.uint8)
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    for i, z in enumerate(names):
        pix[walk & (area == i)] = np.array(rgb(bp.AREA[z][1])) * .62
    for kind, col in (("river", "1f7f90"), ("bridge", "b03428"), ("safe", "9c8850")):
        pix[(what == K[kind]) & (walk | (kind == "river"))] = rgb(col)
    img.paste(Image.fromarray(pix).resize((256 * k, 256 * k), Image.NEAREST), (X0, Y0))
    d = ImageDraw.Draw(img)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    s_ = lambda x, y: (X0 + (255 - x + .5) * k, Y0 + (255 - y + .5) * k)
    line = dict(stroke_width=3, stroke_fill="#14191d", anchor="mm")
    COL = ("#5fe6ff", "#ff9d2e", "#ff4b4b")
    order = sorted(range(len(places)), key=lambda i: (places[i]["level"], places[i]["id"]))
    places, stand = [places[i] for i in order], [stand[i] for i in order]
    d.text((X0, 22), "HINOKAWA  -  allocation: every dot is one monster", font=font(36), fill="#eaf6fb")
    for n, (s, mine) in enumerate(zip(places, stand), 1):
        x, y = s_(s["x"], s["y"])
        if s["tier"] == 0:
            r = (s["radius"] + .5) * k
            d.rectangle([x - r, y - r, x + r, y + r], outline="#5fe6ff", width=2)
        for a, b in mine:
            p, q = s_(a, b)
            r = (6, 10, 16)[s["tier"]]
            d.ellipse([p - r, q - r, p + r, q + r], fill=COL[s["tier"]], outline="#14191d", width=2)
        top = (s["radius"] + 2.6) * k + (12 if s["tier"] else 0)
        d.text((x, y - top), str(n), font=font(27), fill="white", **line)
        d.text((x, y + top), f"lvl {s['level']}", font=font(17), fill="#ffe08a", **line)
    for (a, b), label in ((spawn, "you arrive"), (gate, "portal"), (out, "way out")):
        x, y = s_(a, b)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill="#8dffb0", outline="#14191d", width=2)
        d.text((x, y + 20), label, font=font(16), fill="#8dffb0", **line)
    cols = (0, 48, 340, 430, 510, 590, 690, 800)
    X, y = X0 + 256 * k + 36, Y0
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
    mobs = [sum(s["count"] for s in places if s["tier"] == t) for t in (0, 1, 2)]
    for text in (f"{sum(mobs)} monsters at once: {mobs[0]} mobs, {mobs[1]} elites, {mobs[2]} bosses",
                 "Each kind has one place. Only the last mob (Steam Oni) has three and the last elite (Thunder Drummer) two.",
                 "Blue square: where the group can stand. Groups of 7 use 9 x 9 tiles, groups of 10 use 15 x 15."):
        d.text((X, y), text, font=font(18, False), fill="#eaf6fb")
        y += 32
    img.save(os.path.join(OUT, "allocation.png"))


if __name__ == "__main__":
    main()
