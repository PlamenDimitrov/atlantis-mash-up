"""Paints The Under-Labyrinth as a coloured map with every spot, elite and boss: game/maps/dungeon/painted_map.png.

Run after build_under_labyrinth.py: it reads walkmap.bin and places.json, so the picture always shows the real layout.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "maps", "dungeon")
MARKS = os.path.join(HERE, "..", "ui", "map-marks")
FACES = os.path.join(HERE, "..", "..", "server", "admin-ui", "public", "mobs")
S, N, PANEL = 8, 2048, 860          # pixels per tile, the map, the list beside it
rnd, rng = random.Random(3), np.random.default_rng(3)
DISTRICTS = [   # name, levels, floor, accent, mob, elites, boss
    ("Crystal Caverns", "100-115", (74, 116, 150), (130, 235, 255), "crystal_satyr", ["scarab_matriarch"], None),
    ("Colonnade Crypts", "115-130", (150, 140, 112), (236, 222, 170), "labyrinth_scarab", ["crypt_captain"], "cerberon"),
    ("Styx Passage", "130-145", (70, 118, 108), (110, 225, 195), "drowned_oarsman", ["lantern_ferryman"], None),
    ("Tartarus Maze", "145-160", (146, 104, 74), (240, 178, 120), "minotaur_slave", ["chainbreaker"], "gear_gorgon"),
    ("Forges of Hephaestus", "160-180", (128, 62, 44), (255, 142, 66), "bronze_hoplite", ["clockwork_centurion", "furnace_cyclops"], "labyrinth_overseer"),
    ("Hades Sanctum", "180-200", (92, 70, 132), (200, 160, 255), "maze_spectre", ["gear_hound", "oracle_of_hades"], "talos")]
NAMES = {"gear_gorgon": "The Gear Gorgon", "oracle_of_hades": "Oracle of Hades"}
title = lambda code: NAMES.get(code, code.replace("_", " ").title())
font = lambda size, name="seguisb.ttf": ImageFont.truetype("C:/Windows/Fonts/" + name, size)


def noise(*sizes):
    out = np.zeros((N, N), np.float32)
    for s in sizes:
        n = ndi.zoom(rng.random((N // s + 3, N // s + 3)).astype(np.float32), s, order=1)[:N, :N]
        out += n / len(sizes)
    return out - .5


def smooth(mask, sigma=5.0, cut=.5):
    big = np.kron(mask.astype(np.float32), np.ones((S, S), np.float32))
    return np.clip((ndi.gaussian_filter(big, sigma) - cut) * 7 + .5, 0, 1)


def over(img, color, alpha):
    return img + (np.asarray(color, np.float32) - img) * alpha[..., None]


def main():
    tiles = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)[::-1, ::-1]
    data = json.load(open(os.path.join(DIR, "places.json")))
    walk, camp, low = (tiles & 4) == 0, (tiles & 1) > 0, (tiles & 8) > 0
    which = {m: i for i, d in enumerate(DISTRICTS) for m in [d[4], *d[5], d[6]] if m}
    spots = [dict(p, u=(255.5 - p["x"]) * S, v=(255.5 - p["y"]) * S, d=which[p["mob"]]) for p in data["places"]]

    # which district a tile belongs to: the nearest place
    yy, xx = np.mgrid[0:256, 0:256] * S + S / 2
    dist = np.stack([np.hypot(xx - s["u"], yy - s["v"]) - (70 if s["tier"] == 2 else 0) for s in spots])
    near = np.array([s["d"] for s in spots])[dist.argmin(0)]
    floor = np.stack([np.array([d[2] for d in DISTRICTS], np.float32)[near][..., i] for i in range(3)], -1)
    floor[ndi.binary_dilation(camp, iterations=9) & ~ndi.binary_dilation(walk & ~camp & (dist.min(0) < 80), iterations=2)] = (150, 128, 84)
    floor = np.stack([ndi.zoom(ndi.gaussian_filter(floor[..., i], 2.2), S, order=1) for i in range(3)], -1)

    fine, broad = noise(3, 8), noise(64, 160, 24)
    img = np.zeros((N, N, 3), np.float32) + np.array((27, 32, 42), np.float32)
    img *= (1 + broad * .9 + fine * .25)[..., None]                                   # the rock around the halls
    ground = smooth(walk)
    solid = ground > .5
    out = ndi.distance_transform_edt(~solid).astype(np.float32)
    glow = np.stack([ndi.gaussian_filter(floor[..., i] * ground, 34) for i in range(3)], -1)
    img += glow * .35                                                                   # light that leaves the halls
    drop = np.roll(np.clip(1 - out / 26, 0, 1), 20, 0)
    img *= (1 - .75 * np.clip(drop * 1.6, 0, 1))[..., None]                             # the shadow of the walls

    # river and lava, below the halls
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
    lava = low & (yy > 1050)
    river = low & ~lava
    river = smooth(ndi.binary_dilation(river, iterations=1) | ndi.binary_closing(river, iterations=7), 7)
    lava = smooth(ndi.binary_dilation(lava, iterations=1), 9)
    flow = np.sin((X - Y) / 9 + broad * 22) * .5 + .5
    img = over(img, (8, 24, 40), np.clip(ndi.gaussian_filter(river, 12) * 1.4, 0, 1))
    img = img + (np.array((22, 96, 142), np.float32) + flow[..., None] * np.array((26, 60, 66)) - img) * river[..., None]
    img += ndi.gaussian_filter(lava, 40)[..., None] * np.array((190, 66, 10), np.float32)
    veins = np.clip(1 - abs(broad + noise(20, 40)) * 9, 0, 1)
    img = img + (np.array((214, 72, 12), np.float32) + veins[..., None] * np.array((41, 150, 80)) - img) * lava[..., None]

    # walls: a stone rim with a lit top and a dark foot
    rim = np.clip((17 - out) / 2, 0, 1) * (1 - ground)
    foot = np.roll(rim, 10, 0) * (1 - ground)
    img = over(img, (16, 17, 23), foot)
    bricks = (((X + Y) // 22 + (X - Y) // 22) % 2) * .10
    stone = floor * .55 + np.array((78, 80, 88), np.float32) * .6
    light = (1.08 + np.clip((np.roll(rim, 5, 0) - np.roll(rim, -5, 0)) * -.35, -.4, .4) + bricks + fine * .4)[..., None]
    img = img + (stone * light - img) * rim[..., None]
    edge = np.clip(1 - abs(out - 16) / 1.6, 0, 1) * (1 - ground)
    img = over(img, (12, 13, 18), edge * .8)

    # floor: slabs turned like the halls, darker along the walls
    inner = ndi.distance_transform_edt(solid).astype(np.float32)
    p, q = (X + Y) / math.sqrt(2), (Y - X) / math.sqrt(2)
    seam = np.minimum(np.minimum(p % 26, 26 - p % 26), np.minimum(q % 26, 26 - q % 26))
    slab = rng.random((160, 260)).astype(np.float32)[((q // 26) % 160).astype(int), ((p // 26) % 260).astype(int)]
    dcell = np.kron(near, np.ones((S, S), int))
    paved = np.where(dcell == 0, .15, 1.0)                                                # the caves have no slabs
    tone = 1 + (slab - .5) * .16 * paved + fine * .28 + broad * .5 - np.clip(1 - seam / 1.5, 0, 1) * .22 * paved
    tone *= .62 + .38 * np.clip(inner / 34, 0, 1)
    shade = np.clip(np.roll(1 - ground, 14, 0) + np.roll(1 - ground, 8, 0), 0, 1)          # the shadow of the upper wall
    tone *= 1 - .3 * ndi.gaussian_filter(shade, 4)
    img = img + (floor * 1.06 * tone[..., None] - img) * ground[..., None]
    for s in spots:                                                                       # a pool of light round every place
        r = (150, 130, 210)[s["tier"]]
        a = np.clip(1 - np.hypot(X - s["u"], Y - s["v"]) / r, 0, 1) ** 1.5
        img += (a * ground * (.16, .24, .34)[s["tier"]])[..., None] * np.array(DISTRICTS[s["d"]][3], np.float32)
    pic = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

    # things standing about
    lit = Image.new("RGB", (N, N))
    draw, glows = ImageDraw.Draw(pic, "RGBA"), ImageDraw.Draw(lit)
    here = lambda u, v: 0 <= int(v) < N and 0 <= int(u) < N and solid[int(v), int(u)]
    bridge = river > .5
    lab, count = ndi.label(bridge & solid)
    for i in range(1, count + 1):                                                         # planks where a hall crosses the river
        vs, us = np.where(lab == i)
        if len(vs) > 900:
            u, v = us.mean(), vs.mean()
            for k in range(-4, 5):
                a = (u - k * 8, v + k * 8)
                draw.line([(a[0] - 19, a[1] - 19), (a[0] + 19, a[1] + 19)], fill=(112, 76, 44, 235), width=9)
                draw.line([(a[0] - 19, a[1] - 19), (a[0] + 19, a[1] + 19)], fill=(66, 42, 24, 255), width=1)
    rims = np.argwhere((inner > 9) & (inner < 15))
    rnd.shuffle(rims := rims[:: 23].tolist())
    placed = []
    for v, u in rims:
        d = dcell[v, u]
        if camp[v // S, u // S] or any(math.hypot(u - a, v - b) < (46 if d in (0, 1) else 84) for a, b in placed) \
                or any(math.hypot(u - s["u"], v - s["v"]) < (40, 40, 60)[s["tier"]] for s in spots):
            continue
        placed.append((u, v))
        c = DISTRICTS[d][3]
        if d == 0:                                                                        # crystals
            for k in range(3):
                h, w, x = rnd.randint(18, 34), rnd.randint(5, 8), u + (k - 1) * 9
                body = [(140, 238, 255), (188, 150, 255), (100, 190, 250)][rnd.randrange(3)]
                draw.polygon([(x - w, v), (x - w * .7, v - h * .7), (x, v - h), (x + w * .7, v - h * .7), (x + w, v)], fill=body + (245,), outline=(24, 60, 92, 255))
                draw.line([(x, v - h), (x, v)], fill=(255, 255, 255, 150), width=2)
            glows.ellipse((u - 26, v - 40, u + 26, v + 12), fill=(40, 96, 120))
        elif d == 1:                                                                      # broken columns
            draw.ellipse((u - 12, v - 6, u + 12, v + 8), fill=(40, 36, 28, 150))
            top = v - rnd.randint(12, 34)
            draw.rectangle((u - 8, top, u + 8, v), fill=(206, 196, 166, 255), outline=(82, 74, 56, 255))
            draw.line([(u - 3, top), (u - 3, v)], fill=(150, 140, 112, 255), width=2)
            draw.line([(u + 3, top), (u + 3, v)], fill=(150, 140, 112, 255), width=2)
            draw.ellipse((u - 11, top - 5, u + 11, top + 5), fill=(232, 224, 196, 255), outline=(82, 74, 56, 255))
        else:                                                                             # lanterns, torches, braziers, soul fires
            flame = {2: (110, 255, 214), 3: (255, 190, 96), 4: (255, 120, 40), 5: (196, 130, 255)}[d]
            draw.ellipse((u - 9, v - 3, u + 9, v + 7), fill=(44, 38, 36, 255), outline=(14, 12, 12, 255))
            draw.polygon([(u - 6, v), (u, v - 20), (u + 6, v)], fill=flame + (255,))
            draw.polygon([(u - 3, v), (u, v - 11), (u + 3, v)], fill=(255, 250, 226, 255))
            glows.ellipse((u - 24, v - 34, u + 24, v + 14), fill=tuple(int(x * .5) for x in flame))

    # the camp
    cu, cv = [np.where(camp)[i].mean() * S + S / 2 for i in (1, 0)]
    for k in range(7):
        a = 2.05 + k * .84
        if k == 1:
            continue
        u, v = cu + 100 * math.cos(a), cv + 100 * math.sin(a) * .95 + 10
        draw.ellipse((u - 30, v + 4, u + 30, v + 20), fill=(30, 24, 14, 120))
        draw.polygon([(u - 28, v + 14), (u, v - 26), (u, v + 14)], fill=(214, 190, 142, 255), outline=(74, 54, 30, 255))
        draw.polygon([(u, v - 26), (u + 28, v + 14), (u, v + 14)], fill=(164, 136, 92, 255), outline=(74, 54, 30, 255))
        draw.polygon([(u - 5, v + 14), (u, v - 4), (u + 5, v + 14)], fill=(52, 36, 22, 255))
    draw.ellipse((cu - 20, cv - 12, cu + 20, cv + 16), fill=(52, 46, 44, 255), outline=(20, 16, 14, 255), width=3)
    draw.polygon([(cu - 12, cv + 6), (cu - 5, cv - 26), (cu + 2, cv - 14), (cu + 8, cv - 32), (cu + 13, cv + 6)], fill=(255, 150, 44, 255))
    draw.polygon([(cu - 6, cv + 6), (cu + 1, cv - 12), (cu + 7, cv + 6)], fill=(255, 240, 170, 255))
    glows.ellipse((cu - 70, cv - 74, cu + 70, cv + 66), fill=(130, 74, 20))

    def portal(u, v, c):
        for r, a in ((34, 70), (27, 130), (19, 220)):
            draw.ellipse((u - r, v - r * .6, u + r, v + r * .6), outline=c + (255,), width=4, fill=c + (a // 2,))
        draw.polygon([(u - 11, v + 4), (u - 6, v - 34), (u, v - 54), (u + 6, v - 34), (u + 11, v + 4)], fill=(236, 246, 255, 225))
        glows.ellipse((u - 60, v - 70, u + 60, v + 44), fill=tuple(x // 2 for x in c))
    gate, way = (cu + 62, cv - 62), ((255.5 - data["exit"][0]) * S, (255.5 - data["exit"][1]) * S)
    portal(*gate, (90, 170, 255))
    portal(*way, (180, 110, 255))
    lit = np.asarray(lit.filter(ImageFilter.GaussianBlur(26)), np.float32)
    img = np.asarray(pic, np.float32)
    vig = np.clip(1.08 - (np.hypot(X - N / 2, Y - N / 2) / (N * .74)) ** 3, .35, 1)[..., None]
    pic = Image.fromarray(np.clip((img + lit * .95) * vig, 0, 255).astype(np.uint8)).convert("RGBA")

    # marks and names
    draw = ImageDraw.Draw(pic)

    def text(u, v, words, f, color, stroke=4, anchor="mm"):
        draw.text((u, v), words, font=f, fill=color, anchor=anchor, stroke_width=stroke, stroke_fill=(10, 11, 16))
    marks = [Image.open(os.path.join(MARKS, n + ".png")).convert("RGBA") for n in ("mob", "elite", "boss")]
    for s in sorted(spots, key=lambda s: (s["tier"], s["v"])):
        r = (33, 38, 58)[s["tier"]]
        mark = marks[s["tier"]].resize((r * 2, r * 2), Image.LANCZOS)
        shadow = Image.new("RGBA", mark.size, (0, 0, 0, 170))
        pic.paste(shadow, (int(s["u"] - r) + 3, int(s["v"] - r) + 7), mark.getchannel("A").filter(ImageFilter.GaussianBlur(3)))
        pic.paste(mark, (int(s["u"] - r), int(s["v"] - r)), mark)
    for s in spots:
        if s["tier"] == 0:
            text(s["u"], s["v"] + 46, f"{title(s['mob'])} x{s['count']}", font(20), (150, 236, 246), 3)
        elif s["tier"] == 1:
            text(s["u"], s["v"] + 50, title(s["mob"]), font(21), (255, 208, 104), 3)
        else:
            for j, line in enumerate(title(s["mob"]).upper().rsplit(" ", 1)):
                text(s["u"], s["v"] + 80 + j * 34, line, font(33, "georgiab.ttf"), (255, 120, 96), 5)
    big = font(40, "georgiab.ttf")
    for i, (u, v) in enumerate(((1665, 775), (700, 118), (250, 1035), (400, 1195), (1740, 965), (800, 1900))):
        text(u, v, DISTRICTS[i][0], big, DISTRICTS[i][3], 6)
        text(u, v + 40, "Level " + DISTRICTS[i][1], font(27), (232, 232, 236), 4)
    text(cu, cv + 178, "Dungeon Camp", big, (255, 232, 176), 6)
    text(cu, cv + 216, "safe zone", font(27), (200, 226, 190), 4)
    text(gate[0] + 48, gate[1] - 60, "To Land City", font(26), (170, 212, 255), 4)
    text(way[0] + 50, way[1] + 4, "Way out", font(26), (214, 176, 255), 4, "lm")

    # the list beside it: who lives where
    full = Image.new("RGBA", (N + PANEL, N), (17, 20, 27, 255))
    full.paste(pic, (0, 0))
    draw = ImageDraw.Draw(full)
    draw.line([(N, 0), (N, N)], fill=(120, 98, 58), width=4)
    x0 = N + 40
    text(x0, 60, "The Under-Labyrinth", font(58, "georgiab.ttf"), (244, 222, 164), 0, "lm")
    x = x0
    counts = [sum(s["tier"] == t for s in spots) for t in (0, 1, 2)]
    for m, words in zip(marks, (f"{counts[0]} mob spots", f"{counts[1]} elites", f"{counts[2]} bosses")):
        icon = m.resize((54, 54), Image.LANCZOS)
        full.paste(icon, (x, 112), icon)
        text(x + 64, 139, words, font(29), (232, 232, 236), 0, "lm")
        x += 100 + int(draw.textlength(words, font=font(29)))

    def face(code, u, v, size, color):
        f = Image.open(os.path.join(FACES, code + ".png")).convert("RGB").resize((size, size), Image.LANCZOS)
        cut = Image.new("L", (size * 4, size * 4))
        ImageDraw.Draw(cut).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), 80, fill=255)
        full.paste(f, (u, v), cut.resize((size, size), Image.LANCZOS))
        draw.rounded_rectangle((u - 2, v - 2, u + size + 1, v + size + 1), 22, outline=color, width=4)
    y = 200
    for i, (name, levels, _, accent, mob, elites, boss) in enumerate(DISTRICTS):
        draw.rounded_rectangle((N + 24, y, N + PANEL - 24, y + 290), 18, fill=(27, 32, 42), outline=tuple(c // 3 for c in accent), width=3)
        text(x0 + 6, y + 33, name, font(33, "georgiab.ttf"), accent, 0, "lm")
        text(N + PANEL - 46, y + 33, "Level " + levels, font(25), (190, 196, 206), 0, "rm")
        for k, (code, color, kind) in enumerate([(mob, (60, 206, 226), "mob")] + [(e, (240, 170, 60), "elite") for e in elites] + ([(boss, (232, 78, 60), "boss")] if boss else [])):
            u = x0 + 6 + k * 192
            face(code, u, y + 62, 150, color)
            words = title(code).split(" ")
            half = len(words) if len(title(code)) <= 13 else max(1, len(words) - 1) if len(words) < 4 else 2
            for j, line in enumerate((" ".join(words[:half]), " ".join(words[half:]))):
                text(u + 75, y + 233 + j * 25, line, font(22), color, 0)
        y += 304
    full.convert("RGB").save(os.path.join(DIR, "painted_map.png"), optimize=True)
    print(full.size, count)


if __name__ == "__main__":
    main()
