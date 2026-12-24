"""The blueprint of the wider Under-Labyrinth: game/maps/dungeon/blueprint.json (the plan) and blueprint.png (the drawing).
Places are in the picture's tiles, u to the right and v down, 0 to 255, the same way round as the painted plan."""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "dungeon")
P, M0 = 41.0, 25.5                               # a cell, and the middle of the first one
at = lambda r, c: (M0 + c * P, M0 + r * P)
AREA = {"C": ("Crystal Caverns", "4f7fa8"), "K": ("Colonnade Crypts", "a3976f"), "S": ("Styx Passage", "3f8f80"), "M": ("Tartarus Maze", "a06a3c"),
        "F": ("Forges of Hephaestus", "9c3f2c"), "H": ("Hades Sanctum", "6c4fa3")}
MOB = dict(C="Crystal Satyr", K="Labyrinth Scarab", S="Drowned Oarsman", M="Minotaur Slave", F="Bronze Hoplite", H="Maze Spectre")
# row, column: area and what stands there ("mob", the elite's name, or "" for a quiet room)
CELLS = {(0, 1): ("C", "mob"), (0, 2): ("C", ""), (1, 1): ("C", ""), (1, 2): ("C", "Scarab Matriarch"),
         (0, 3): ("K", "mob"), (0, 4): ("K", ""), (1, 3): ("K", ""), (1, 4): ("K", "Crypt Captain"),
         (1, 5): ("S", ""), (2, 5): ("S", ""), (2, 4): ("S", "mob"), (3, 5): ("S", "Lantern Ferryman"),
         (2, 1): ("M", ""), (3, 1): ("M", "Chainbreaker"), (2, 0): ("M", "mob"),
         (3, 0): ("F", ""), (4, 0): ("F", "mob"), (4, 1): ("F", ""), (4, 2): ("F", "Clockwork Centurion"), (5, 1): ("F", "Furnace Cyclops"), (5, 2): ("F", ""),
         (4, 3): ("H", "mob"), (3, 4): ("H", "Oracle of Hades"), (4, 4): ("H", "Gear Hound"), (4, 5): ("H", "mob"), (5, 3): ("H", "Oracle of Hades"),
         (5, 4): ("H", "mob")}
MID = (2.5, 2.5)
BOSS = {(0, 5): ("K", "Cerberon"), MID: ("M", "The Gear Gorgon"), (5, 0): ("F", "Labyrinth Overseer"), (5, 5): ("H", "Talos")}
CAMP = (0, 0)
WAYS = [((0, 0), (0, 1)), ((0, 1), (0, 2)), ((0, 1), (1, 1)), ((1, 1), (1, 2)), ((0, 2), (1, 2)), ((0, 2), (0, 3)), ((0, 3), (0, 4)), ((0, 3), (1, 3)),
        ((1, 3), (1, 4)), ((0, 4), (0, 5)), ((1, 4), (1, 5)), ((1, 5), (2, 5)), ((2, 5), (2, 4)), ((2, 5), (3, 5)), ((2, 4), MID), (MID, (2, 1)),
        ((2, 1), (2, 0)), ((2, 1), (3, 1)), ((2, 0), (3, 0)), ((3, 1), (4, 1)), ((3, 0), (4, 0)), ((4, 0), (4, 1)), ((4, 0), (5, 0)),
        ((4, 1), (4, 2)), ((4, 1), (5, 1)), ((5, 1), (5, 2)), ((4, 2), (5, 2)), ((4, 2), (4, 3)), ((4, 3), (4, 4)), ((4, 3), (5, 3)), ((3, 4), (4, 4)),
        ((4, 4), (4, 5)), ((5, 3), (5, 4)), ((4, 5), (5, 5))]
RIVER = [(253, 86), (212, 88), (178, 86), (169, 94), (169, 121), (178, 129), (212, 127), (253, 129)]          # round the two rooms of the ferry
BRIDGES = [((230.5, 80), (230.5, 94)), ((230.5, 121), (230.5, 135)), ((176, 107.5), (162, 107.5))]
LAVA = [(44, 172), (87, 211), (123, 210), (47, 210)]
TUNNELS = [((87, 66.5), (87, 107.5)), ((128, 128), (128, 189.5))]          # shortcuts under the ground, walked slowly
ROOM, HALL, WIDE = 9, 17, 7


def main():
    where = {c: at(*c) for c in list(CELLS) + list(BOSS) + [CAMP]}
    pts = [where[c] for c in list(CELLS) + list(BOSS) if c in BOSS or CELLS[c][1]]
    near = [min(math.dist(a, b) for b in pts if b != a) for a in pts]
    old = json.load(open(os.path.join(DIR, "places.json")))["places"]
    q = [(p["x"], p["y"]) for p in old]
    was = [min(math.dist(a, b) for b in q if b != a) for a in q]
    print(f"now: {len(q)} places, nearest neighbour {min(was):.0f} to {max(was):.0f}, average {sum(was) / len(was):.1f} tiles, {sum(p['count'] for p in old)} monsters")
    print(f"new: {len(pts)} places, nearest neighbour {min(near):.0f} to {max(near):.0f}, average {sum(near) / len(near):.1f} tiles")
    seen, todo = {CAMP}, [CAMP]
    while todo:
        a = todo.pop()
        for w in WAYS:
            if a in w:
                b = w[1] if w[0] == a else w[0]
                if b not in seen:
                    seen.add(b)
                    todo.append(b)
    assert seen == set(where), set(where) - seen

    k, X0, Y0 = 6, 30, 90
    img = Image.new("RGB", (256 * k + 60 + 470, 256 * k + 120), "#14191d")
    d = ImageDraw.Draw(img)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    s = lambda u, v: (X0 + u * k, Y0 + v * k)
    d.text((X0, 22), "THE UNDER-LABYRINTH  -  blueprint of the wider map", font=font(38), fill="#eaf6fb")
    d.rectangle([*s(0, 0), *s(256, 256)], fill="#1c2327", outline="#5b6b73", width=3)
    area = lambda c: "C" if c == CAMP else (CELLS.get(c) or BOSS.get(c))[0]
    for a, b in WAYS:
        (x0, y0), (x1, y1) = where[a], where[b]
        mid = ((x0 + x1) / 2, (y0 + y1) / 2)
        if b == MID or a == MID:                  # along the outer room's row, then round a corner into the side of the hall
            o, m = (a, b) if b == MID else (b, a)
            yy, turn = where[o][1], where[m][0] + math.copysign(27, where[o][0] - where[m][0])
            d.line([s(where[o][0], yy), s(turn, yy), s(turn, where[m][1]), s(*where[m])], fill="#" + AREA[area(o)][1], width=WIDE * k, joint="curve")
            continue
        for p, z in ((a, mid), (b, mid)):
            d.line([s(*where[p]), s(*z)], fill="#" + AREA[area(p)][1], width=WIDE * k)
    d.line([s(*p) for p in RIVER], fill="#2b7fd0", width=5 * k, joint="curve")
    for a, b in BRIDGES:
        d.line([s(*a), s(*b)], fill="#8a6238", width=WIDE * k)
    for (x0, y0), (x1, y1) in TUNNELS:
        a, b = y0 + (17 if y0 == 128 else 4), y1 - 4
        for i in range(int((b - a) / 3) + 1):
            d.rectangle([*s(x0 - 2, a + i * 3), *s(x0 + 2, min(b, a + i * 3 + 1.7))], fill="#c9b48a")
    for x, y in LAVA:
        d.ellipse([*s(x - 5, y - 5), *s(x + 5, y + 5)], fill="#ff7a1c")

    def shape(c, r, cut):
        x, y = where[c]
        return [s(x + a * r, y + b * r) for a, b in ((-1, -cut), (-cut, -1), (cut, -1), (1, -cut), (1, cut), (cut, 1), (-cut, 1), (-1, cut))]

    for c, (z, what) in CELLS.items():
        d.polygon(shape(c, 7 if not what else ROOM if what == "mob" else ROOM + 1, .6), fill="#" + AREA[z][1])
        x, y = s(*where[c])
        if not what:
            d.text((x, y), "quiet", font=font(17, False), fill="#dfe8ea", anchor="mm", stroke_width=2, stroke_fill="#14191d")
            continue
        name = MOB[z] if what == "mob" else what
        if what == "mob":
            d.ellipse([x - 21, y - 34, x + 21, y + 8], outline="#5fe6ff", width=5)
            d.ellipse([x - 6, y - 19, x + 6, y - 7], fill="#5fe6ff")
        else:
            d.polygon([(x, y - 38), (x + 25, y - 13), (x, y + 12), (x - 25, y - 13)], fill="#ff9d2e", outline="#5a2d05")
        w = max(name.split(), key=len)
        for i, line in enumerate((" ".join(name.split()[:-1]), name.split()[-1])):
            d.text((x, y + 22 + i * 18), line, font=font(17), fill="white", anchor="mm", stroke_width=3, stroke_fill="#14191d")
    for c, (z, name) in BOSS.items():
        d.polygon(shape(c, HALL, .6), fill="#" + AREA[z][1], outline="#ff4b4b", width=5)
        x, y = where[c]
        for i in range(8):
            a = (i + .5) * math.pi / 4
            p = s(x + 12.5 * math.cos(a), y + 12.5 * math.sin(a))
            d.rectangle([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill="#14191d")
        x, y = s(x, y)
        d.polygon([(x - 32, y - 38), (x - 16, y - 18), (x, y - 44), (x + 16, y - 18), (x + 32, y - 38), (x + 24, y + 4), (x - 24, y + 4)], fill="#ff4b4b", outline="#4d0707")
        d.text((x, y + 26), name, font=font(20), fill="white", anchor="mm", stroke_width=3, stroke_fill="#14191d")
    d.polygon(shape(CAMP, 19, .45), fill="#b39a55")
    x, y = s(*where[CAMP])
    d.text((x, y - 12), "SAFE CAMP", font=font(26), fill="white", anchor="mm", stroke_width=3, stroke_fill="#14191d")
    d.text((x, y + 20), "portal to Land City", font=font(17), fill="white", anchor="mm", stroke_width=3, stroke_fill="#14191d")
    x, y = s(where[(5, 5)][0], where[(5, 5)][1] + 10)
    d.text((x, y), "+ way out", font=font(17), fill="#8dffb0", anchor="mm", stroke_width=3, stroke_fill="#14191d")

    x, y = s(262, 2)
    d.text((x, y), "Areas, in the order you walk", font=font(26), fill="#eaf6fb")
    y += 48
    for i, (z, (name, col)) in enumerate(AREA.items()):
        d.rectangle([x, y, x + 30, y + 30], fill="#" + col)
        d.text((x + 44, y + 1), f"{i + 1}. {name}", font=font(21), fill="white")
        y += 44
    y += 24
    for kind, text in (("mob", f"Group of 6 to 7 mobs: {sum(w == 'mob' for _, w in CELLS.values())}"), ("elite", f"Elite: {sum(w not in ('mob', '') for _, w in CELLS.values())}"), ("boss", "Boss: 4")):
        if kind == "mob":
            d.ellipse([x, y, x + 32, y + 32], outline="#5fe6ff", width=5)
        elif kind == "elite":
            d.polygon([(x + 16, y), (x + 33, y + 17), (x + 16, y + 34), (x, y + 17)], fill="#ff9d2e")
        else:
            d.polygon([(x, y + 4), (x + 8, y + 15), (x + 16, y), (x + 24, y + 15), (x + 32, y + 4), (x + 28, y + 30), (x + 4, y + 30)], fill="#ff4b4b")
        d.text((x + 48, y + 2), text, font=font(21), fill="white")
        y += 50
    for col, text in (("#2b7fd0", "River Styx"), ("#8a6238", "Bridge"), ("#ff7a1c", "Lava"), ("#c9b48a", "Tunnel: shortcut, you walk slowly")):
        d.rectangle([x, y, x + 30, y + 30], fill=col)
        d.text((x + 48, y + 1), text, font=font(21), fill="white")
        y += 44
    y += 26
    for line in (f"Distance between places", f"now: about {sum(was) / len(was):.0f} tiles", f"new: {min(near):.0f} tiles or more"):
        d.text((x, y), line, font=font(23), fill="#ffe08a")
        y += 34
    img.save(os.path.join(DIR, "blueprint.png"))
    json.dump(dict(cell=P, rooms=[dict(area=AREA[z][0], what=MOB[z] if w == "mob" else w, tier=-1 if not w else int(w != "mob"), at=where[c]) for c, (z, w) in CELLS.items()]
                   + [dict(area=AREA[z][0], what=n, tier=2, at=where[c]) for c, (z, n) in BOSS.items()], camp=where[CAMP],
                   ways=[[where[a], where[b]] for a, b in WAYS], river=RIVER, bridges=BRIDGES, tunnels=TUNNELS, lava=LAVA), open(os.path.join(DIR, "blueprint.json"), "w"), indent=1)


main()
