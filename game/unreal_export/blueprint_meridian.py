"""The blueprint of Meridian, the city of clocks: game/maps/meridian/blueprint.json (the plan) and blueprint.png (the drawing).
The city is a clock face: twelve squares on the outer street, a canal, six squares on the inner street and the Clockmaker's tower.
One pixel of the plan is one tile; u to the right and v down, 0 to 255, the same way round as the other blueprints."""
import heapq
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "meridian")
C, OUT, IN, CANAL = 128, 104, 57, 81
hour = lambda h, r: (C + r * math.sin(math.radians(30 * h)), C - r * math.cos(math.radians(30 * h)))
AREA = {"T": ("Toy Quarter", "4a78c4"), "B": ("Brass Sewers", "b98a34"), "F": ("Foggy Row", "5f8f92"), "M": ("Music Hall", "b8a9c9"),
        "S": ("Chimney Works", "8a4a35"), "D": ("The Dial", "2f9f96")}
LEVELS = {"T": "600-620", "B": "620-635", "F": "635-655", "M": "655-665", "S": "665-680", "D": "685-700"}
# key: middle, area, what stands there, its level, tier (0 group, 1 elite, 2 boss, -1 quiet), how many
SPOTS = {f"o{h}": (hour(h, OUT), a, n, lv, t, k) for h, a, n, lv, t, k in (
    (11, "T", "Wind-Up Soldier", 610, 0, 7), (0, "T", "Toy General", 615, 1, 1), (1, "B", "Gear Rat", 625, 0, 7), (2, "B", "Clock Spider", 630, 1, 1),
    (3, "F", "Lamplighter", 640, 0, 7), (4, "F", "The Organ Player", 645, 1, 1), (5, "F", "Iron Coachman", 655, 1, 1), (6, "M", "Porcelain Dancer", 655, 0, 7),
    (7, "M", "Glass Alchemist", 665, 1, 1), (8, "S", "Chimney Stalker", 670, 0, 7), (9, "S", "Pendulum Executioner", 675, 1, 1), (10, "S", "quiet", 0, -1, 0))}
SPOTS.update({f"i{h}": (hour(h, IN), "D", n, lv, t, k) for h, n, lv, t, k in (
    (10, "Brass Constable", 685, 0, 10), (0, "Twin Duellists", 685, 1, 2), (2, "Brass Constable", 685, 0, 10), (4, "Tower Guard", 695, 1, 1),
    (6, "Brass Constable", 685, 0, 10), (8, "Tower Guard", 695, 1, 1))})
SPOTS.update(ne=((231, 25), "B", "The Puppet Mistress", 630, 2, 1), se=((231, 231), "F", "The Midnight Bell", 660, 2, 1),
             sw=((25, 231), "S", "The Other Hero", 680, 2, 1), mid=((C, C), "D", "The Clockmaker", 700, 2, 1))
STATION = (25, 25)
STREETS = [("station", "o11"), ("ne", "o2"), ("se", "o5"), ("sw", "o8"), ("o10", "i10"), ("i8", "mid")]
TUNNELS = [("station", "o10"), ("o4", "i4")]          # the steam line under the streets, walked slowly
SIZE = {-1: 8, 0: 10, 1: 10, 2: 18}
KIND = dict(block=0, street=1, canal=2, bridge=3, tunnel=4, safe=5)


def plan():
    """What every tile is, and the area it belongs to."""
    yy, xx = np.mgrid[0:256, 0:256]
    what, area = np.zeros((256, 256), int), np.zeros((256, 256), int)
    names = list(AREA)
    r, a = np.hypot(xx - C, yy - C), np.degrees(np.arctan2(xx - C, C - yy)) % 360
    where = {k: s[0] for k, s in SPOTS.items()} | {"station": STATION}

    def band(p, q, wide):
        p, q = np.array(p, float), np.array(q, float)
        t = np.clip(((xx - p[0]) * (q - p)[0] + (yy - p[1]) * (q - p)[1]) / ((q - p) ** 2).sum(), 0, 1)
        return np.hypot(xx - p[0] - t * (q - p)[0], yy - p[1] - t * (q - p)[1]) <= wide / 2
    what[abs(r - CANAL) < 3.9] = KIND["canal"]
    what[(abs(r - OUT) < 4.4) & ((a >= 330) | (a <= 300))] = 1          # the outer street, open between 10 and 11
    what[(abs(r - IN) < 4.4) & ((a >= 300) | (a <= 240))] = 1           # the inner street, open between 8 and 10
    for p, q in TUNNELS:
        k = band(where[p], where[q], 5)
        what[k & (what != 1)] = KIND["tunnel"]
    for p, q in STREETS:
        k = band(where[p], where[q], 9)
        what[k] = np.where(what[k] == 2, KIND["bridge"], 1)
    for k, ((u, v), z, name, lv, tier, count) in SPOTS.items():
        s = SIZE[tier] + (3 if count > 7 else 0)
        dx, dy = abs(xx - round(u)), abs(yy - round(v))
        what[(dx <= s) & (dy <= s) & (dx + dy <= s * 1.55)] = 1
        if tier == 2:                                                 # pillars
            for i in range(8):
                x, y = u + s * .72 * math.cos((i + .5) * math.pi / 4), v + s * .72 * math.sin((i + .5) * math.pi / 4)
                what[(abs(xx - round(x)) <= 1) & (abs(yy - round(y)) <= 1)] = 0
    dx, dy = abs(xx - STATION[0]), abs(yy - STATION[1])
    what[(dx <= 19) & (dy <= 19) & (dx + dy <= 29)] = KIND["safe"]
    d = np.stack([np.hypot(xx - s[0][0], yy - s[0][1]) for s in SPOTS.values()])
    of = np.array([names.index(s[1]) for s in SPOTS.values()])
    area[:] = of[d.argmin(0)]
    area[r < CANAL] = names.index("D")
    return what, area


def walk(what, start, tunnels=True):
    """Seconds-like cost from a place to every tile: 1 a tile, twice that in a tunnel."""
    cost = np.full((256, 256), np.inf)
    u, v = map(round, start)
    cost[v, u], todo = 0, [(0, u, v)]
    free = (what == 1) | (what == 3) | (what == 5) | ((what == 4) & tunnels)
    while todo:
        c, x, y = heapq.heappop(todo)
        if c > cost[y, x]:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            i, j = x + dx, y + dy
            if 0 <= i < 256 and 0 <= j < 256 and free[j, i] and free[y, i] and free[j, x]:
                n = c + math.hypot(dx, dy) * (2 if what[j, i] == 4 else 1)
                if n < cost[j, i] - 1e-9:
                    cost[j, i] = n
                    heapq.heappush(todo, (n, i, j))
    return cost


def main():
    what, area = plan()
    fights = {k: s for k, s in SPOTS.items() if s[4] >= 0}
    near = [min(math.dist(a[0], b[0]) for b in fights.values() if b is not a) for a in fights.values()]
    far, short = walk(what, STATION, False), walk(what, STATION)
    reach = {k: (far[round(s[0][1]), round(s[0][0])], short[round(s[0][1]), round(s[0][0])]) for k, s in SPOTS.items()}
    assert all(math.isfinite(a) for a, _ in reach.values()), reach
    kinds = [sum(s[4] == t for s in SPOTS.values()) for t in (0, 1, 2)]
    print("places", kinds, "monsters", sum(s[5] for s in SPOTS.values()), "nearest %.0f" % min(near), "walkable", int(np.isin(what, (1, 3, 4, 5)).sum()))
    for k in ("o4", "o10", "i10", "i4", "i6", "mid"):
        print(k, SPOTS[k][2], "on foot %.0f, with the tunnels %.0f" % reach[k])

    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    rng = np.random.default_rng(4)
    pix = np.zeros((256, 256, 3))
    pix[:] = rgb("1b2126")
    street = np.isin(what, (1, 3, 4, 5))
    # houses: little roofs in the blocks between the streets, only to see that it is a city
    for _ in range(9000):
        x, y, w, h = rng.integers(2, 250), rng.integers(2, 250), rng.integers(4, 8), rng.integers(4, 8)
        k = (slice(y, y + h), slice(x, x + w))
        big = (slice(max(0, y - 1), y + h + 1), slice(max(0, x - 1), x + w + 1))
        if (what[big] == 0).all() and (pix[big] == rgb("1b2126")).all():
            pix[k] = rgb(("2c353c", "323d46", "2a3238", "37424a")[rng.integers(4)])
            pix[y, x:x + w] = pix[y, x:x + w] * 1.35
    for i, (z, (_, col)) in enumerate(AREA.items()):
        pix[(what == 1) & (area == i)] = rgb(col)
    pix[what == 2] = rgb("2b7fd0")
    pix[what == 3] = rgb("9a6e40")
    pix[what == 5] = rgb("b39a55")
    yy, xx = np.mgrid[0:256, 0:256]
    pix[what == 4] = np.where((((xx + yy) // 3) % 2 == 0)[what == 4][:, None], rgb("d8c49a"), rgb("6d6350"))
    pix[street] *= rng.uniform(.94, 1.05, (256, 256))[street][:, None]
    k, X0, Y0 = 6, 30, 90
    img = Image.new("RGB", (256 * k + 60 + 500, 256 * k + 120), "#14191d")
    img.paste(Image.fromarray(np.clip(pix, 0, 255).astype(np.uint8)).resize((256 * k, 256 * k), Image.NEAREST), (X0, Y0))
    d = ImageDraw.Draw(img)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    s = lambda u, v: (X0 + u * k, Y0 + v * k)
    out = dict(stroke_width=3, stroke_fill="#14191d", anchor="mm")
    d.text((X0, 22), "MERIDIAN  -  blueprint of the city of clocks (level 600 to 700)", font=font(36), fill="#eaf6fb")
    d.rectangle([*s(0, 0), *s(256, 256)], outline="#5b6b73", width=3)
    for (u, v), z, name, lv, tier, count in SPOTS.values():
        x, y = s(u, v)
        if tier < 0:
            d.text((x, y), name, font=font(18, False), fill="white", **out)
            continue
        if tier == 0:
            r = 21 if count <= 7 else 29
            d.ellipse([x - r, y - 14 - r, x + r, y - 14 + r], fill="#14191d", outline="#5fe6ff", width=6)
            d.text((x, y - 15), str(count), font=font(22 if count <= 7 else 27), fill="#5fe6ff", anchor="mm")
        elif tier == 1:
            d.polygon([(x, y - 40), (x + 26, y - 14), (x, y + 12), (x - 26, y - 14)], fill="#ff9d2e", outline="#5a2d05")
        else:
            d.polygon([(x - 34, y - 40), (x - 17, y - 19), (x, y - 47), (x + 17, y - 19), (x + 34, y - 40), (x + 26, y + 5), (x - 26, y + 5)], fill="#ff4b4b", outline="#4d0707")
        words = name.split()
        lines = [" ".join(words[:-1]), words[-1]] + [f"{lv}"]
        for i, line in enumerate(lines):
            d.text((x, y + 24 + i * 19), line, font=font(19 if tier == 2 else 17), fill="#ffe08a" if i == 2 else "white", **out)
    for h in range(12):                                                   # the hours, on the canal
        d.text(s(*hour(h, CANAL)), str(h or 12), font=font(26), fill="#eaf6fb", **out)
    x, y = s(*STATION)
    d.text((x, y - 12), "SAFE STATION", font=font(25), fill="white", **out)
    d.text((x, y + 20), "portal to the cities", font=font(17), fill="white", **out)
    x, y = s(C, C + 14.5)
    d.text((x, y), "+ way out", font=font(17), fill="#8dffb0", **out)

    x, y = s(262, 2)
    d.text((x, y), "Areas, in the order you walk", font=font(26), fill="#eaf6fb")
    y += 48
    for i, (z, (name, col)) in enumerate(AREA.items()):
        d.rectangle([x, y, x + 30, y + 30], fill="#" + col)
        d.text((x + 44, y + 1), f"{i + 1}. {name}", font=font(21), fill="white")
        d.text((x + 300, y + 1), LEVELS[z], font=font(21), fill="#ffe08a")
        y += 44
    y += 24
    big = sum(q[4] == 0 and q[5] > 7 for q in SPOTS.values())
    for kind, text in (("mob", f"Group of 7 mobs: {kinds[0] - big}"), ("big", f"BIG group of 10 for parties: {big}"), ("elite", f"Elite: {kinds[1]}"), ("boss", f"Boss: {kinds[2]}")):
        if kind in ("mob", "big"):
            o = 4 if kind == "mob" else 0
            d.ellipse([x + o, y + o, x + 34 - o, y + 34 - o], outline="#5fe6ff", width=5)
        elif kind == "elite":
            d.polygon([(x + 16, y), (x + 33, y + 17), (x + 16, y + 34), (x, y + 17)], fill="#ff9d2e")
        else:
            d.polygon([(x, y + 4), (x + 8, y + 15), (x + 16, y), (x + 24, y + 15), (x + 32, y + 4), (x + 28, y + 30), (x + 4, y + 30)], fill="#ff4b4b")
        d.text((x + 48, y + 2), text, font=font(21), fill="white")
        y += 50
    for col, text in (("#2b7fd0", "Canal"), ("#9a6e40", "Bridge"), ("#d8c49a", "Steam tunnel: shortcut, you walk slowly"), ("#323d46", "Houses (closed)")):
        d.rectangle([x, y, x + 30, y + 30], fill=col)
        d.text((x + 48, y + 1), text, font=font(21), fill="white")
        y += 44
    y += 26
    for line in (f"Distance between places: {min(near):.0f} tiles or more", f"Station to The Clockmaker: {reach['mid'][0]:.0f} tiles", f"with the steam tunnels: {reach['mid'][1]:.0f}"):
        d.text((x, y), line, font=font(21), fill="#ffe08a")
        y += 34
    img.save(os.path.join(DIR, "blueprint.png"))
    json.dump(dict(rooms=[dict(area=AREA[z][0], what=n, level=lv, tier=t, count=c, at=[round(p[0]), round(p[1])]) for p, z, n, lv, t, c in SPOTS.values()],
                   station=STATION, streets=STREETS, tunnels=TUNNELS), open(os.path.join(DIR, "blueprint.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
