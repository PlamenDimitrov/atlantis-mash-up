"""The Under-Labyrinth (map 3): its walk map and the places of its monsters.

Run: python game/unreal_export/build_under_labyrinth.py
A dense dungeon along the tile axes (the game camera sees it turned 45 degrees): six districts, one room per place. Every room holds a spot (6 or 7 mobs), an elite,
or, four rooms wide, a boss. Writes game/maps/dungeon/walkmap.bin, places.json and a preview, and the client's copy.
Drawn as the admin map shows it (u to the right, v down); tiles are x = 255 - u, y = 255 - v.
"""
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
SAFE, BLOCKED, LOW = 1, 4, 8

# C Crystal Caverns, K Colonnade Crypts, S Styx Passage, M Tartarus Maze, F Forges of Hephaestus, H Hades Sanctum
GRID = ["..KKCCC..FFF.",
        "KKKKCCCMMFFFF",
        "KKKKCCMMMFFFF",
        ".KKSSMMMFFFFH",
        ".SSSSMMMFHHHH",
        "..SS.MHHHHHHH",
        ".......HHHH.."]
PITCH, C0, R0 = 19.0, 6.0, 1.53
BOSS = {"K": (0, 1), "M": (6, 2), "F": (11, 1), "H": (9, 5)}          # the first column and row of a 2 x 2 hall
KINDS = {"C": ("crystal_satyr", ["scarab_matriarch"], None),
         "K": ("labyrinth_scarab", ["crypt_captain"], "cerberon"),
         "S": ("drowned_oarsman", ["lantern_ferryman"], None),
         "M": ("minotaur_slave", ["chainbreaker"], "gear_gorgon"),
         "F": ("bronze_hoplite", ["clockwork_centurion", "furnace_cyclops"], "labyrinth_overseer"),
         "H": ("maze_spectre", ["gear_hound", "oracle_of_hades"], "talos")}
GATES = [((3, 0), (4, 0)), ((3, 2), (4, 2)),          # Caverns - Crypts
         ((2, 3), (3, 3)), ((1, 3), (1, 4)),          # Crypts - Styx
         ((4, 3), (5, 3)), ((4, 4), (5, 4)),          # Styx - Maze
         ((8, 1), (9, 1)), ((7, 4), (8, 4)),          # Maze - Forges
         ((12, 2), (12, 3)), ((8, 4), (9, 4)), ((10, 3), (10, 4))]   # Forges - Sanctum
CAMP, CAMP_R, EXIT = (5.0, -2.3), 19, (11.0, 6.0)

rnd = random.Random(7)
yy, xx = np.mgrid[0:256, 0:256]


def at(c, r):
    """The middle of a cell on the picture."""
    p, q = (c - C0) * PITCH, (r - R0) * PITCH
    return 127.5 + p, 127.5 + q


def turned(u, v):
    """Distances from a point along the two directions of the grid."""
    return xx - u, yy - v


def box(c, r, half_p, half_q):
    p, q = turned(*at(c, r))
    return (abs(p) <= half_p) & (abs(q) <= half_q)


def disc(u, v, radius):
    return (xx - u) ** 2 + (yy - v) ** 2 <= radius ** 2


def road(a, b, width):
    pic = Image.new("L", (256, 256))
    (u1, v1), (u2, v2) = at(*a), at(*b)
    length = math.hypot(u2 - u1, v2 - v1)
    nu, nv = -(v2 - v1) / length * width / 2, (u2 - u1) / length * width / 2
    ImageDraw.Draw(pic).polygon([(u1 + nu, v1 + nv), (u2 + nu, v2 + nv), (u2 - nu, v2 - nv), (u1 - nu, v1 - nv)], fill=255)
    return np.array(pic) > 0


def main():
    cells = {(c, r): d for r, row in enumerate(GRID) for c, d in enumerate(row) if d != "."}
    halls = {(c + i, r + j): (c, r) for c, r in BOSS.values() for i in (0, 1) for j in (0, 1)}
    node = lambda cell: halls.get(cell, cell)
    walk, low = np.zeros((256, 256), bool), np.zeros((256, 256), bool)
    places, keep = [], np.zeros((256, 256), bool)

    # which room holds what: the mob spots lie apart, the elites fill the rooms between them
    kind_of = {}
    for d, (mob, elites, boss) in KINDS.items():
        rooms = [c for c, x in cells.items() if x == d and c not in halls]
        spots = [min(rooms, key=lambda c: (c[0] + c[1] * 1.3))]
        while len(spots) < 4:
            spots.append(max((c for c in rooms if c not in spots), key=lambda c: (min(math.dist(c, s) for s in spots), c)))
        rest = sorted(c for c in rooms if c not in spots)
        kind_of.update({c: (mob, 0) for c in spots})
        kind_of.update({c: (elites[i % len(elites)], 1) for i, c in enumerate(rest)})
        if boss:
            kind_of[BOSS[d]] = (boss, 2)

    # rooms
    for cell, (code, tier) in sorted(kind_of.items(), key=lambda e: (e[1][1], e[1][0], e[0])):
        d = cells[cell]
        mid = (cell[0] + .5, cell[1] + .5) if tier == 2 else cell
        u, v = at(*mid)
        p, q = turned(u, v)
        if tier == 2:
            room = (abs(p) <= 15) & (abs(q) <= 15) & (abs(p) + abs(q) <= 24)
            for a, b in ((10, 3), (3, 10), (-10, 3), (-3, 10), (10, -3), (3, -10), (-10, -3), (-3, -10)):
                room &= ~((abs(p - a) <= 1) & (abs(q - b) <= 1))                    # pillars round the hall
        elif d == "C":                                                              # caves: no straight wall
            angle, turn = np.arctan2(q, p), rnd.random() * 6
            room = np.hypot(p, q) <= (7.4 if tier == 0 else 6.4) + 0.9 * np.sin(3 * angle + turn) + 0.5 * np.sin(5 * angle - turn)
        else:
            half = 7.0 if tier == 0 else rnd.choice((5.2, 5.8))
            room = (abs(p) <= half) & (abs(q) <= half + (rnd.choice((0, .8)) if tier else 0))
            if d == "K" and tier == 0:                                              # columns in the corners
                room &= ~((abs(abs(p) - 5) <= .8) & (abs(abs(q) - 5) <= .8))
            if d == "H":
                room &= abs(p) + abs(q) <= half * 1.6                               # cut corners
        walk |= room
        keep |= disc(u, v, 5 if tier < 2 else 6)
        x, y = 255 - round(u), 255 - round(v)
        places.append(dict(mob=code, tier=tier, x=x, y=y, radius=3 if tier == 0 else 1,
                           count=(6 + sum(p["tier"] == 0 for p in places) % 2) if tier == 0 else 1))

    # corridors: every district is one maze with a few loops, joined to the next by its gates
    links = [(a, b) for a in cells for b in ((a[0] + 1, a[1]), (a[0], a[1] + 1)) if cells.get(b) == cells[a] and node(a) != node(b)]
    rnd.shuffle(links)
    group = {c: node(c) for c in cells}

    def root(c):
        while group[c] != c:
            c = group[c]
        return c
    used = list(GATES)
    for a, b in links:
        ra, rb = root(a), root(b)
        if ra != rb:
            group[ra] = rb
            used.append((a, b))
        elif rnd.random() < .3:
            used.append((a, b))
    for a, b in used:
        walk |= road(a, b, 4.4 if cells[a] == "M" else 5.4)

    # the Styx runs between the two rows of its district (the corridors over it are bridges), lava stands in the Forges
    p, q = turned(*at(2.5, 3.5))
    low |= (abs(q + 1.2 * np.sin(p / 7)) <= 2.2) & (p > -2.2 * PITCH) & (p < 2.0 * PITCH) & ~walk
    for a in ((9.5, .5), (10.5, 2.5), (8.5, 3.5), (9.5, 2.5)):
        u, v = at(*a)
        low |= disc(u, v, 5.5) & ~walk

    # the camp, its gate road into the Caverns, and the way out below
    u, v = at(*CAMP)
    p, q = turned(u, v)
    camp = np.maximum(np.maximum(abs(p), abs(q)), (abs(p) + abs(q)) / 1.42) <= CAMP_R
    fire = disc(u, v, 1.6)
    walk |= camp | road(CAMP, (5, 0), 6)
    walk |= box(*EXIT, 5, 5) | road((10, 6), EXIT, 5)
    walk &= ~fire
    spawn = (255 - round(u) + 4, 255 - round(v) - 4)

    walk = (ndi.binary_opening(walk, np.ones((3, 3))) | keep & walk)
    walk[[0, 1, 254, 255]] = walk[:, [0, 1, 254, 255]] = False
    comp, _ = ndi.label(walk)
    walk = comp == comp[int(v) + 6, int(u)]
    att = np.where(walk, 0, BLOCKED).astype(np.uint8)
    att[camp & walk] |= SAFE
    att[low & ~walk] |= LOW
    tiles = att[::-1, ::-1]                                                         # picture to tiles
    for s in places:
        near = tiles[s["y"] - 2:s["y"] + 3, s["x"] - 2:s["x"] + 3]
        assert not (near & (BLOCKED | SAFE)).any(), s
    assert tiles[spawn[1], spawn[0]] == SAFE
    tiles.tofile(os.path.join(OUT, "walkmap.bin"))
    tiles.tofile(CLIENT)
    out = [255 - round(at(*EXIT)[0]), 255 - round(at(*EXIT)[1])]
    json.dump(dict(spawn=spawn, exit=out, places=places), open(os.path.join(OUT, "places.json"), "w"), indent=1)

    pic = np.zeros((256, 256, 3), np.uint8) + np.array((30, 32, 36), np.uint8)
    pic[walk], pic[camp & walk], pic[low & ~walk] = (58, 95, 74), (150, 140, 90), (40, 90, 120)
    img = Image.fromarray(pic).resize((1024, 1024), 0)
    draw = ImageDraw.Draw(img)
    for s in places:
        cx, cy, n = (255 - s["x"]) * 4 + 2, (255 - s["y"]) * 4 + 2, (7, 9, 15)[s["tier"]]
        draw.ellipse((cx - n, cy - n, cx + n, cy + n), fill=((220, 50, 45), (240, 190, 40), (190, 80, 230))[s["tier"]])
    img.save(os.path.join(OUT, "walkmap_preview.png"))
    count = [sum(s["tier"] == t for s in places) for t in (0, 1, 2)]
    print(f"{int(walk.sum())} walkable tiles; {count[0]} spots, {count[1]} elites, {count[2]} bosses; spawn {spawn}, exit {out}")


if __name__ == "__main__":
    main()
