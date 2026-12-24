"""The blueprint of Hinokawa, the river of fire (map 7, level 400 to 500): game/maps/hinokawa/blueprint.json and blueprint.png.
One river winds in a great S through the whole land and cuts it into four banks. A hero crosses it on red arched bridges, bank by bank, from the
shrine in one corner to the Demon Shogun's castle in the other. One pixel is one tile; u to the right and v down, 0 to 255; tiles are x = 255 - u, y = 255 - v."""
import heapq
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "hinokawa")
AREA = {"V": ("Lantern Village", "c08a4a", "410-425"), "W": ("Old Battlefield", "8a7064", "430-440"), "T": ("Temple Hill", "b0a48c", "430-455"),
        "B": ("Bamboo Grove", "5f9a58", "445-475"), "R": ("Rice Terraces", "9aa84a", "450-465"), "F": ("Gun Foundry", "a8603c", "480-485"),
        "M": ("Moon Garden", "b86a86", "480"), "C": ("Shogun's Castle", "8a4a58", "495-500")}
# key: middle, area, who stands there, its level, tier (0 group, 1 elite, 2 boss, -1 quiet), how many, half width of the clearing
SPOTS = {
    "ash": ((230, 179), "V", "Ashigaru Gunner", 410, 0, 7, 13), "cap": ((178, 233), "V", "Matchlock Captain", 415, 1, 1, 12), "gho": ((183, 187), "V", "Lantern Ghost", 425, 0, 7, 13),
    "ten": ((236, 134), "T", "Tengu Swordmaster", 430, 1, 1, 12), "bon": ((129, 229), "W", "The Bone Giant", 430, 2, 1, 18), "ron": ((76, 234), "W", "Ronin", 440, 0, 7, 13),
    "bri": ((183, 138), "B", "Spider Bride", 445, 1, 1, 13), "kit": ((70, 191), "R", "Kitsune Inquisitor", 450, 0, 7, 13), "bel": ((219, 82), "T", "Bell Monk", 455, 1, 1, 13),
    "dra": ((131, 133), "R", "River Dragon", 460, 2, 1, 18), "kap": ((128, 180), "R", "Kappa", 465, 0, 7, 13), "fox": ((22, 226), "R", "Nine-Tail Fox", 465, 1, 1, 13),
    "shi": ((173, 95), "B", "Bamboo Shinobi", 475, 1, 1, 12), "on1": ((184, 32), "F", "Steam Oni", 480, 0, 10, 15), "on2": ((79, 134), "F", "Steam Oni", 480, 0, 10, 15),
    "on3": ((32, 148), "F", "Steam Oni", 480, 0, 10, 14), "yard": ((137, 54), "F", "quiet", 0, -1, 0, 12), "moo": ((231, 25), "M", "Lady of the Red Moon", 480, 2, 1, 18),
    "clo": ((96, 90), "F", "Clockwork Samurai", 485, 1, 1, 13), "dr1": ((28, 91), "C", "Thunder Drummer", 495, 1, 1, 11), "dr2": ((91, 28), "C", "Thunder Drummer", 495, 1, 1, 11),
    "sho": ((34, 34), "C", "The Demon Shogun", 500, 2, 1, 21)}
SHRINE = (229, 229)
RIVER = [(98, 262), (103, 232), (122, 206), (150, 200), (160, 170), (182, 162), (206, 154), (212, 124), (228, 110), (246, 98), (247, 66), (228, 52), (202, 58), (178, 64), (150, 82),
         (128, 104), (106, 116), (102, 142), (80, 160), (54, 168), (30, 176), (9, 168), (10, 140), (14, 118), (40, 112), (54, 88), (71, 71), (88, 54), (109, 44), (114, 22), (110, -8)]
BRIDGES = {"b1": ((110, 236), (95, 234)), "b2": ((217, 138), (202, 138)), "b3": ((177, 73), (180, 55)), "b4": ((75, 170), (78, 152)), "great": ((79, 79), (63, 63))}
# every path: places, bridge ends and points between them
PATHS = [("shrine", (236, 203), "ash"), ("shrine", (203, 236), "cap"), ("ash", (206, 178), "gho"), ("cap", (184, 210), "gho"), ("cap", (152, 238), "bon"), ("ash", (240, 156), "ten"),
         ("bon", "b1", "ron"), ("ten", "b2", "bri"), ("ron", (64, 212), "kit"), ("kit", (46, 200), (36, 214), "fox"), ("kit", (98, 194), "kap"), ("kap", (138, 158), "dra"), ("dra", (158, 146), "bri"),
         ("bri", (196, 112), "bel"), ("bel", (198, 80), "shi"), ("kit", "b4", "on2"), ("on2", (56, 146), "on3"), ("on2", (80, 112), "clo"), ("clo", (110, 66), "yard"), ("yard", (160, 36), "on1"),
         ("shi", "b3", "on1"), ("on1", (208, 34), "moo"), ("clo", "great"), ("great-", (46, 70), "dr1"), ("great-", (70, 46), "dr2"), ("dr1", (22, 66), "sho"), ("dr2", (66, 22), "sho")]
KIND = dict(block=0, street=1, river=2, bridge=3, safe=5)
yy, xx = np.mgrid[0:256, 0:256]


def curve(pts, step=1.0):
    """A soft line through the points (Catmull-Rom)."""
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, max(2, int(math.dist(b, c) / step)), endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def far_from(line):
    m = np.ones((276, 276), bool)
    q = np.round(line).astype(int) + 10
    q = q[((q >= 0) & (q < 276)).all(1)]
    m[q[:, 1], q[:, 0]] = False
    return ndi.distance_transform_edt(m)[10:266, 10:266]


def plan():
    """What every tile is, and the area it belongs to."""
    names = list(AREA)
    soft = lambda s, seed: (lambda n: (n - n.mean()) / n.std())(ndi.gaussian_filter(np.random.default_rng(seed).random((256, 256)), s))
    wave = np.clip(soft(5, 3), -1.6, 1.6)
    land = np.zeros((256, 256), bool)
    at = lambda k: SPOTS[k][0] if k in SPOTS else SHRINE
    for path in PATHS:
        pts = []
        for i, k in enumerate(path):
            if isinstance(k, str) and k.rstrip("-") in BRIDGES:
                a, b = BRIDGES[k.rstrip("-")]
                pts += [b] if k.endswith("-") else [a, b]
            else:
                pts.append(k if isinstance(k, tuple) else at(k))
        wide = 4.3 if at(path[-1])[0] < 100 and path[-1] in ("dr1", "dr2", "sho") else 4.7
        land |= far_from(curve(pts)) <= wide + wave * .7
    for k, ((u, v), z, name, lv, tier, count, s) in SPOTS.items():
        dx, dy = abs(xx - u), abs(yy - v)
        if z == "C":                                                  # the castle is built by hand: straight walls, cut corners
            land |= (dx <= s) & (dy <= s) & (dx + dy <= s * 1.5)
        else:
            land |= (dx ** 2.6 + dy ** 2.6) ** (1 / 2.6) <= s + wave * (1.5 if tier < 2 else 1.0)
    dx, dy = abs(xx - SHRINE[0]), abs(yy - SHRINE[1])
    safe = (dx <= 19) & (dy <= 19) & (dx + dy <= 31)
    river = far_from(curve(RIVER)) <= 4.6 + np.clip(soft(9, 5), -1, 1) * .8
    what = np.where(river, KIND["river"], np.where(land, 1, 0))
    what[safe & ~river] = KIND["safe"]
    for a, b in BRIDGES.values():
        a, b = np.array(a, float), np.array(b, float)
        w = 5.2 if a[0] == 79 else 4.4
        t = ((xx - a[0]) * (b - a)[0] + (yy - a[1]) * (b - a)[1]) / ((b - a) ** 2).sum()
        k = (np.hypot(xx - a[0] - t * (b - a)[0], yy - a[1] - t * (b - a)[1]) <= w) & (t >= -.1) & (t <= 1.1)
        side = (np.hypot(xx - a[0] - t * (b - a)[0], yy - a[1] - t * (b - a)[1]) <= w + 2.5) & (t > .2) & (t < .8)
        what[k] = np.where(what[k] == 2, KIND["bridge"], 1)
        what[side & ~k & (what != 5)] = 2
    for k, ((u, v), z, name, lv, tier, count, s) in SPOTS.items():
        if tier == 2:                                                 # stone lanterns in the boss courts
            for i in range(8 if k == "sho" else 6):
                n = 8 if k == "sho" else 6
                x, y = u + s * .74 * math.cos((i + .5) * math.tau / n), v + s * .74 * math.sin((i + .5) * math.tau / n)
                what[(abs(xx - round(x)) <= 1) & (abs(yy - round(y)) <= 1)] = 0
    for u, v in ((137, 54),):                                         # the great cannon in the foundry's yard
        what[(abs(xx - u) <= 2) & (abs(yy - v) <= 2)] = 0
    what[[0, 1, 254, 255]] = np.where(what[[0, 1, 254, 255]] == 2, 2, 0)
    what[:, [0, 1, 254, 255]] = np.where(what[:, [0, 1, 254, 255]] == 2, 2, 0)
    # the area of a tile: that of the nearest place on the same bank of the river
    cut = np.isin(what, (2, 3)) | ((xx >= 249) & (yy > 60) & (yy < 102)) | ((xx <= 7) & (yy > 134) & (yy < 174))
    banks, _ = ndi.label(~cut)
    banks = banks.ravel()[ndi.distance_transform_edt(cut, return_distances=False, return_indices=True)[0] * 256 + ndi.distance_transform_edt(cut, return_distances=False, return_indices=True)[1]]
    d = np.stack([np.hypot(xx - s[0][0], yy - s[0][1]) + 999 * (banks != banks[s[0][1], s[0][0] + 5]) for s in SPOTS.values()])
    of = np.array([names.index(s[1]) for s in SPOTS.values()])
    return what, of[d.argmin(0)]


def walk(what, start):
    """Walking distance in tiles from a place to every tile."""
    cost = np.full((256, 256), np.inf)
    u, v = map(round, start)
    cost[v, u], todo = 0, [(0, u, v)]
    free = np.isin(what, (1, 3, 5))
    while todo:
        c, x, y = heapq.heappop(todo)
        if c > cost[y, x]:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            i, j = x + dx, y + dy
            if 0 <= i < 256 and 0 <= j < 256 and free[j, i] and free[y, i] and free[j, x]:
                n = c + math.hypot(dx, dy)
                if n < cost[j, i] - 1e-9:
                    cost[j, i] = n
                    heapq.heappush(todo, (n, i, j))
    return cost


def main():
    os.makedirs(DIR, exist_ok=True)
    what, area = plan()
    fights = {k: s for k, s in SPOTS.items() if s[4] >= 0}
    near = min((math.dist(a[0], b[0]), i, j) for i, a in fights.items() for j, b in fights.items() if i < j)
    far = walk(what, SHRINE)
    reach = {k: far[s[0][1], s[0][0]] if k != "yard" else far[s[0][1], s[0][0] + 5] for k, s in SPOTS.items()}
    print("places", [sum(s[4] == t for s in SPOTS.values()) for t in (0, 1, 2)], "nearest", near, "walkable", int(np.isin(what, (1, 3, 5)).sum()), "river", int((what == 2).sum()))
    for k, r in sorted(reach.items(), key=lambda i: i[1]):
        print(f"  {r:5.0f} tiles  {SPOTS[k][3]}  {SPOTS[k][2]}")
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    pix = np.zeros((256, 256, 3)) + rgb("202c28")
    for i, (_, col, _) in enumerate(AREA.values()):
        pix[area == i] = rgb("1c2624") * .8 + rgb(col) * .10
        pix[(what == 1) & (area == i)] = rgb(col)
    for kind, col in (("river", "2aa6b8"), ("bridge", "c23a2c"), ("safe", "d8c48c")):
        pix[what == KIND[kind]] = rgb(col)
    k, X0, Y0 = 6, 30, 90
    img = Image.new("RGB", (256 * k + 60 + 460, 256 * k + 120), "#14191d")
    img.paste(Image.fromarray(np.clip(pix, 0, 255).astype(np.uint8)).resize((256 * k, 256 * k), Image.NEAREST), (X0, Y0))
    d = ImageDraw.Draw(img)
    font = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
    s = lambda u, v: (X0 + u * k, Y0 + v * k)
    out = dict(stroke_width=3, stroke_fill="#14191d", anchor="mm")
    d.text((X0, 22), "HINOKAWA  -  blueprint of the river of fire (level 400 to 500)", font=font(36), fill="#eaf6fb")
    for (u, v), z, name, lv, tier, count, _ in SPOTS.values():
        x, y = s(u, v)
        if tier < 0:
            d.text((x, y + 40), "the great cannon", font=font(18, False), fill="white", **out)
            continue
        r = (21 if count <= 7 else 29, 22, 32)[tier]
        d.ellipse([x - r, y - 14 - r, x + r, y - 14 + r], fill="#14191d", outline=("#5fe6ff", "#ff9d2e", "#ff4b4b")[tier], width=6)
        d.text((x, y - 15), str(count) if tier == 0 else "E" if tier == 1 else "B", font=font(24), fill="white", anchor="mm")
        for i, line in enumerate((name, str(lv))):
            d.text((x, y + 27 + i * 20), line, font=font(18), fill="#ffe08a" if i else "white", **out)
    d.text(s(SHRINE[0], SHRINE[1]), "SAFE SHRINE COURT", font=font(20), fill="white", **out)
    x, y = s(262, 2)
    for i, (name, col, lv) in enumerate(AREA.values()):
        d.rectangle([x, y, x + 30, y + 30], fill="#" + col)
        d.text((x + 44, y + 1), name, font=font(21), fill="white")
        d.text((x + 290, y + 1), lv, font=font(21), fill="#ffe08a")
        y += 44
    for line in ("Blue ring: group of mobs", "Orange E: elite", "Red B: boss", "Red tiles: arched bridges", f"Nearest places: {near[0]:.0f} tiles", f"Shrine to the Shogun: {reach['sho']:.0f} tiles"):
        y += 36
        d.text((x, y), line, font=font(21), fill="#eaf6fb")
    img.save(os.path.join(DIR, "blueprint.png"))
    json.dump(dict(rooms=[dict(area=AREA[z][0], what=n, level=lv, tier=t, count=c, at=p) for p, z, n, lv, t, c, _ in SPOTS.values()], shrine=SHRINE, river=RIVER, bridges=BRIDGES, paths=PATHS),
              open(os.path.join(DIR, "blueprint.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
