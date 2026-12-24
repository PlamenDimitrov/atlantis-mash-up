"""Port Mercy (map 4): where its monsters stand, on the land that is already built, and the allocation picture.

Run: python game/unreal_export/plan_port_mercy.py [search]
search: looks again for the 21 places (45 s): at least 41 tiles apart, bosses and the last mob on the widest ground, levels rising with the way from the arrival.
Writes game/maps/watercity2/places.json (search: new places; else the ids, codes, portals and areas are filled in and the places stay), allocation.png,
tmp/agents/portmercy/walkmap.bin (the live walk map with the safe zone in bit 1) and tmp/agents/portmercy/mobs.json (kinds, places, spells).
"""
import json
import os
import random
import sys
import time
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "game", "maps", "watercity2")
TMP = os.path.join(ROOT, "tmp", "agents", "portmercy")
SPAWN, SAFE_R = (20, 17), 14
GATE, EXIT = (18, 25), (197, 201)       # back to Land City, beside the way out of the safe zone; the way out at the gangway of the flagship
AREA = ["The Landing", "Customs Quay", "Bilge Docks", "Harpoon Wharf", "The Dry Dock", "Powder Stores", "Coral Breakwater", "Officers' Quay", "Siren Shoals", "The Ironworks", "Wreckers' Reach", "The Flagship"]
# name: id, code, area, range, strike, height in cm, skeleton, spells (name, shape, effect)
MOBS = {
    "Harbor Deckhand": (66, "harbor_deckhand", "Customs Quay", 5, "Spear", 190, "manny", [("Lead Volley", "LINE", "BLEED")]),
    "Bilge Brute": (67, "bilge_brute", "Bilge Docks", 1, "ClubPound", 220, "manny", [("Anchor Swing", "CONE", "STUN")]),
    "Barnacle Diver": (68, "barnacle_diver", "Bilge Docks", 1, "Spear", 200, "manny", [("Harpoon Thrust", "LINE", "BLEED")]),
    "Powder Monkey": (69, "powder_monkey", "Powder Stores", 1, "FireBite", 148, "manny", [("Lit Powder Keg", "CIRCLE", "BURN")]),
    "Aether Musketeer": (70, "aether_musketeer", "Officers' Quay", 5, "Shock", 194, "manny", [("Aether Shot", "LINE", "SLOW")]),
    "Ironclad Bosun": (71, "ironclad_bosun", "The Ironworks", 1, "Axe", 225, "manny", [("Shield Ram", "CONE", "SUNDER")]),
    "Harpooner Queen": (72, "harpooner_queen", "Harpoon Wharf", 5, "Spear", 245, "manny", [("Harpoon Line", "LINE", "ROOT"), ("Barbed Volley", "CIRCLE", "BLEED")]),
    "Cannon Carrier": (73, "cannon_carrier", "The Dry Dock", 5, "Boulder", 282, "manny", [("Cannonball", "CIRCLE", "STUN"), ("Grapeshot", "CONE", "BLEED")]),
    "Drowned Surgeon": (74, "drowned_surgeon", "Harpoon Wharf", 2, "Sword", 245, "manny", [("Bone Saw", "CONE", "BLEED"), ("Foul Medicine", "CIRCLE", "POISON")]),
    "Coral Hulk": (75, "coral_hulk", "Coral Breakwater", 2, "RockPound", 304, "manny", [("Reef Slam", "RING", "STUN"), ("Coral Spikes", "LINE", "BLEED")]),
    "Siren of the Wreck": (76, "siren_of_the_wreck", "Siren Shoals", 5, "Shock", 249, "manny", [("Drowning Song", "CIRCLE", "SLOW"), ("Siren's Call", "CONE", "ROOT")]),
    "Anchor Knight": (77, "anchor_knight", "Officers' Quay", 2, "Axe", 260, "manny", [("Anchor Cleave", "CONE", "SUNDER"), ("Dropped Anchor", "RING", "STUN")]),
    "Quartermaster Hook": (78, "quartermaster_hook", "Wreckers' Reach", 2, "Sword", 245, "manny", [("Hook and Drag", "LINE", "ROOT"), ("Cutlass Fan", "CONE", "BLEED")]),
    "First Mate Vance": (79, "first_mate_vance", "Wreckers' Reach", 2, "Sword", 256, "manny", [("Glowing Lunge", "LINE", "BURN"), ("Crystal Burst", "RING", "SLOW")]),
    "The Customs Judge": (80, "customs_judge", "Customs Quay", 2, "ClubPound", 332, "manny", [("Gavel Fall", "CIRCLE", "STUN"), ("Chain of Locks", "LINE", "ROOT"), ("Final Verdict", "RING", "SUNDER")]),
    "Old Barnacle": (81, "old_barnacle", "The Dry Dock", 2, "Claws", 400, "own", [("Claw Crush", "CONE", "SUNDER"), ("Lantern Burst", "CIRCLE", "BURN"), ("Shell Quake", "RING", "STUN")]),
    "The Figurehead": (82, "the_figurehead", "Wreckers' Reach", 2, "Spear", 405, "manny", [("Trident Thrust", "LINE", "BLEED"), ("Creeping Roots", "CIRCLE", "ROOT"), ("Broadside", "CIRCLE", "BURN")]),
    "Captain Dreadtide": (83, "captain_dreadtide", "The Flagship", 2, "Axe", 422, "manny", [("Hand Cannon", "CIRCLE", None), ("Anchor Blade", "CONE", "BLEED"), ("The Tide That Never Came", "RING", "SLOW")])}
ABOUT = dict(CIRCLE="Marks the ground under the hero and strikes everyone who still stands there.", RING="Strikes everyone close around the monster.",
             LINE="Strikes everyone on a straight line in front of the monster.", CONE="Strikes everyone in an arc in front of the monster.")
# name, level, tier, count, radius of the group
KINDS = [("Harbor Deckhand", 512, 0, 7, 4), ("Harpooner Queen", 515, 1, 1, 1), ("Bilge Brute", 528, 0, 7, 4), ("Cannon Carrier", 530, 1, 1, 1), ("The Customs Judge", 530, 2, 1, 1),
         ("Barnacle Diver", 536, 0, 7, 4), ("Drowned Surgeon", 540, 1, 1, 1), ("Powder Monkey", 544, 0, 7, 4), ("Coral Hulk", 550, 1, 1, 1), ("Aether Musketeer", 552, 0, 7, 4),
         ("Siren of the Wreck", 560, 1, 1, 1), ("Old Barnacle", 560, 2, 1, 1), ("Ironclad Bosun", 568, 0, 10, 7), ("Ironclad Bosun", 568, 0, 10, 7), ("Ironclad Bosun", 568, 0, 10, 7),
         ("Anchor Knight", 570, 1, 1, 1), ("Quartermaster Hook", 580, 1, 1, 1), ("The Figurehead", 580, 2, 1, 1), ("First Mate Vance", 592, 1, 1, 1), ("First Mate Vance", 592, 1, 1, 1), ("Captain Dreadtide", 600, 2, 1, 1)]
BIG = [k[2] == 2 or k[3] == 10 for k in KINDS]
BACK = ("2 s", "30 s", "5 min")

tiles = np.fromfile(os.path.join(OUT, "walkmap.bin"), np.uint8).reshape(256, 256)
free = (tiles & 4) == 0
room = ndi.distance_transform_edt(np.pad(free, 1))[1:-1, 1:-1]


def ways(start):
    """Steps from start to every tile."""
    D, q = np.full((256, 256), -1), deque([start])
    D[start[1], start[0]] = 0
    while q:
        x, y = q.popleft()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                X, Y = x + a, y + b
                if 0 <= X < 256 and 0 <= Y < 256 and free[Y, X] and D[Y, X] < 0:
                    D[Y, X] = D[y, x] + 1
                    q.append((X, Y))
    return D


def search(D):
    ys, xs = np.nonzero((room >= 5) & (D > 0) & (np.hypot(np.arange(256)[None] - SPAWN[0], np.arange(256)[:, None] - SPAWN[1]) >= 34))
    c, r = np.c_[xs, ys].astype(float), room[ys, xs]
    n, big = len(KINDS), sum(BIG)
    wide = np.where(r >= 8.5)[0]
    rs, best, end = np.random.RandomState(int(sys.argv[-1]) if sys.argv[-1].isdigit() else 1), (1e9, None), time.time() + 45
    gap = lambda P: np.linalg.norm(P[:, None] - P[None], axis=2) + np.eye(len(P)) * 999
    while time.time() < end:
        p = [wide[rs.randint(len(wide))]]                       # the wide places first, then the others
        m = np.linalg.norm(c - c[p[0]], axis=1)
        for i in range(1, n):
            pick = wide if i < big else np.arange(len(c))
            p.append(pick[int(np.argmax(m[pick] + rs.rand(len(pick)) * rs.choice([0, 3, 10])))])
            m = np.minimum(m, np.linalg.norm(c - c[p[-1]], axis=1))
        P = c[p]
        for _ in range(60):
            G = gap(P)
            i, j = np.unravel_index(G.argmin(), G.shape)
            v = G.min()
            for a in (i, j):
                pick = c[wide] if a < big else c
                mm = np.linalg.norm(pick[:, None] - np.delete(P, a, 0)[None], axis=2).min(1)
                if mm.max() > v + 1e-6:
                    P[a] = pick[mm.argmax()]
                    break
            else:
                break
        if gap(P).min() < 41:
            continue
        Q = P.astype(int)                                       # of the layouts that fit, the one whose levels rise most evenly with the way
        order = np.argsort(np.argsort([D[y, x] for x, y in Q]))
        cost = np.array([[(order[i] - k) ** 2 + (1000 if BIG[k] != (i < big) else 0) + (400 * (n - 1 - order[i]) if k == n - 1 else 0) for i in range(n)] for k in range(n)])
        row, at = linear_sum_assignment(cost)
        if cost[row, at].sum() < best[0]:
            best = (cost[row, at].sum(), [tuple(int(v) for v in Q[i]) for i in at])
    print("SCORE", best[0], json.dumps(best[1]))
    return best[1]


def spell(tier, place, name, shape, effect):
    """The numbers of V51__mob_spells.sql by tier; the third spell of a boss is the big one, below half health."""
    big = place == 3
    size, wide, cast = {"CIRCLE": ((18, 0, 5), (22, 0, 6), (40, 0, 7) if big else (25, 0, 7)), "RING": ((25, 0, 1), (30, 0, 2), (50, 0, 4) if big else (35, 0, 2)),
                        "LINE": ((50, 12, 4), (60, 14, 5), (70, 18, 6)), "CONE": ((25, 90, 2), (30, 90, 3), (40, 90, 4))}[shape][tier]
    ms, value = {None: ((0, 0),) * 4, "BURN": ((4000, 25), (5000, 28), (5000, 30), (5000, 30)), "BLEED": ((4000, 20), (5000, 25), (5000, 30), (5000, 30)), "POISON": ((5000, 20), (6000, 22), (6000, 25), (6000, 25)),
                 "STUN": ((800, 0), (1000, 0), (1500, 0), (1500, 0)), "ROOT": ((1500, 0), (1500, 0), (2000, 0), (2000, 0)), "SLOW": ((3000, 35), (3000, 35), (4000, 45), (4000, 45)),
                 "SUNDER": ((6000, 25), (6000, 30), (6000, 30), (8000, 40))}[effect][3 if big else tier]
    hold = effect in ("STUN", "ROOT")
    held, free_ = (200, 220) if big else (((110, 130),), ((120, 140), (140, 160)), ((130, 150), (150, 170)))[tier][place - 1]
    damage = 190 if effect is None else held if hold else free_
    return dict(name=name, about=ABOUT[shape], shape=shape, size=size, width=wide, cast_tiles=cast, warn_ms=1500 if big else (800, 900, 1100)[tier],
                cooldown_ms=20000 if big else ((10000,), (8000, 13000), (7000, 11000))[tier][place - 1], damage=damage, effect=effect or "NONE", effect_ms=ms, effect_value=value, below_hp=50 if big else 100)


def finish(file):
    """Fills in ids, codes, portals and areas, and writes the walk map with the safe zone and mobs.json."""
    data = json.load(open(file))
    data.update(gate=GATE, exit=EXIT, areas=[dict(area="The Landing", x=SPAWN[0], y=SPAWN[1])] + [dict(area=MOBS[s["name"]][2], x=s["x"], y=s["y"]) for s in data["places"]])
    data["places"] = [dict(mob=MOBS[s["name"]][1], id=MOBS[s["name"]][0], **{k: v for k, v in s.items() if k not in ("mob", "id")}) for s in data["places"]]
    json.dump({k: data[k] for k in ("spawn", "gate", "exit", "safe_radius", "areas", "places")}, open(file, "w"), indent=1)
    os.makedirs(TMP, exist_ok=True)
    yy, xx = np.mgrid[0:256, 0:256]
    new = tiles & 0xFE | (free & (np.hypot(xx - SPAWN[0], yy - SPAWN[1]) <= SAFE_R)).astype(np.uint8)
    new.astype(np.uint8).tofile(os.path.join(TMP, "walkmap.bin"))
    out = []
    for name, (i, code, area, reach, strike, tall, rig, spells) in sorted(MOBS.items(), key=lambda m: m[1][0]):
        mine = [s for s in data["places"] if s["id"] == i]
        tier = mine[0]["tier"]
        out.append(dict(id=i, code=code, name=name, region=area, level=mine[0]["level"], tier=tier, attack_range=reach, strike=strike, tall=tall, rig=rig,
                        spots=[{k: s[k] for k in ("x", "y", "radius", "count")} for s in mine], spells=[spell(tier, n, *s) for n, s in enumerate(spells, 1)]))
    json.dump(out, open(os.path.join(TMP, "mobs.json"), "w"), indent=1)


def main():
    D, file = ways(SPAWN), os.path.join(OUT, "places.json")
    if "search" in sys.argv:
        spots = search(D)
        json.dump(dict(spawn=SPAWN, safe_radius=SAFE_R, places=[dict(name=k[0], level=k[1], tier=k[2], count=k[3], radius=k[4], x=x, y=y) for k, (x, y) in zip(KINDS, spots)]), open(file, "w"), indent=1)
    finish(file)
    P = json.load(open(file))["places"]
    XY = np.array([(s["x"], s["y"]) for s in P], float)
    G = np.linalg.norm(XY[:, None] - XY[None], axis=2) + np.eye(len(P)) * 999
    print("closest two places", round(G.min(), 1), "tiles")
    rnd, stand = random.Random(8), []
    for s in P:                                                 # as World.place would put them
        mine = []
        for _ in range(s["count"]):
            for tries in range(120):
                x, y = s["x"] + rnd.randint(-s["radius"], s["radius"]), s["y"] + rnd.randint(-s["radius"], s["radius"])
                if free[y, x] and (x, y) not in mine and (tries >= 80 or free[y - 2:y + 3, x - 2:x + 3].all() and all(max(abs(x - a), abs(y - b)) > 1 for a, b in mine)):
                    mine.append((x, y))
                    break
        assert len(mine) == s["count"] and D[s["y"], s["x"]] > 0, s
        stand.append(mine)
        print(f"{s['level']} {s['name']:20} {s['x']:3},{s['y']:3}  way {D[s['y'], s['x']]:3}  room {room[s['y'], s['x']]:.1f}  nearest {G[P.index(s)].min():.1f}")

    k, X0, Y0 = 6, 30, 90
    img = Image.new("RGB", (256 * k + 1010, 256 * k + 130), "#14191d")
    pix = np.zeros((256, 256, 3), np.uint8) + np.array((30, 36, 41), np.uint8)
    yy, xx = np.mgrid[0:256, 0:256]
    pix[free] = (44, 88, 104)
    pix[free & (ndi.binary_erosion(free) == 0)] = (70, 124, 140)
    pix[free & (np.hypot(xx - SPAWN[0], yy - SPAWN[1]) <= SAFE_R)] = (156, 136, 80)
    img.paste(Image.fromarray(pix[::-1]).resize((256 * k, 256 * k), Image.NEAREST), (X0, Y0))
    d = ImageDraw.Draw(img)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    at = lambda x, y: (X0 + (x + .5) * k, Y0 + (255 - y + .5) * k)
    line, COL = dict(stroke_width=3, stroke_fill="#14191d", anchor="mm"), ("#5fe6ff", "#ff9d2e", "#ff4b4b")
    d.text((X0, 22), "PORT MERCY  -  allocation: every dot is one monster", font=font(36), fill="#eaf6fb")
    for n, (s, mine) in enumerate(zip(P, stand), 1):
        x, y = at(s["x"], s["y"])
        if s["tier"] == 0:
            r = (s["radius"] + .5) * k
            d.rectangle([x - r, y - r, x + r, y + r], outline="#5fe6ff", width=2)
        for a, b in mine:
            p, q = at(a, b)
            r = (6, 10, 16)[s["tier"]]
            d.ellipse([p - r, q - r, p + r, q + r], fill=COL[s["tier"]], outline="#14191d", width=2)
        top = (s["radius"] + 2.6) * k + (12 if s["tier"] else 0)
        d.text((x, y - top), str(n), font=font(27), fill="white", **line)
        d.text((x, y + top), s["name"].removeprefix("The "), font=font(17), fill="#ffe08a", **line)
    for tile, label, side in ((SPAWN, "you arrive", 20), (GATE, "portal", -20), (EXIT, "way out", -20)):
        x, y = at(*tile)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill="#8dffb0", outline="#14191d", width=2)
        d.text((x, y + side), label, font=font(16), fill="#8dffb0", **line)
    cols, X, y = (0, 48, 340, 430, 510, 590, 690, 800), X0 + 256 * k + 36, Y0
    for c, t in zip(cols, ("#", "Monster", "Level", "Tier", "Here", "In all", "Back", "Tile")):
        d.text((X + c, y), t, font=font(20), fill="#8fa3ad")
    y += 36
    for n, s in enumerate(P, 1):
        d.rectangle([X - 8, y - 4, X + 916, y + 40], fill="#1b2227" if n % 2 else "#20282e")
        row = (str(n), s["name"], str(s["level"]), ("Mob", "Elite", "Boss")[s["tier"]], str(s["count"]), str(sum(o["count"] for o in P if o["name"] == s["name"])), BACK[s["tier"]], f"{s['x']}, {s['y']}")
        for c, t in zip(cols, row):
            d.text((X + c, y + 3), t, font=font(20, c not in (0, 690, 800)), fill=COL[s["tier"]] if c in (0, 48, 430) else "white")
        y += 47
    y += 24
    m = [sum(s["count"] for s in P if s["tier"] == t) for t in (0, 1, 2)]
    for text in (f"{sum(m)} monsters at once: {m[0]} mobs, {m[1]} elites, {m[2]} bosses. Closest two places: {G.min():.0f} tiles.",
                 "Each kind has one place. Only the last mob (Ironclad Bosun) has three and the last elite (First Mate Vance) two.",
                 "Blue square: where the group can stand. Sand: safe zone (new)."):
        d.text((X, y), text, font=font(18, False), fill="#eaf6fb")
        y += 32
    img.save(os.path.join(OUT, "allocation.png"))


if __name__ == "__main__":
    main()
