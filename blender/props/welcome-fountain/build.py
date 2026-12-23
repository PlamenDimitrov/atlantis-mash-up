"""Welcome fountain of Land City: a granite ball turning in a stone basin with six lion heads.

Three meshes with one origin (centre, on the ground), Z up, metres: ball, basin, water; each with a far model (LOD2).
Everything goes round the vertical axis: the angle 0 is the front (-Y) and grows to the right, seen from outside.
The basin and the water repeat every 60 degrees, so one sixth is painted and used six times.
Run: blender -b --python build.py          ("-- nosheet": no picture; "-- nopaint": keep the textures; "-- ball", "basin" or "water": paint only that)
"""
import math
import os
import random
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
PAD = 8
R, CZ = 2.1, 2.45                       # ball: radius, height of its middle
FONT = r"C:\Windows\Fonts\BERNHC.TTF"
TEXT = "WELCOME TO ATLANTIX ONLINE"
rad = math.radians


# ---------------------------------------------------------------- painting helpers
def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(P, scale, seed=0):
    """Soft random spots, 0 to 1. P: (..., 3) in metres."""
    lat = np.random.RandomState(seed).rand(64, 64, 64)
    q = P / scale + 20.37 + seed
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + lat[(i[..., 0] + a) % 64, (i[..., 1] + b) % 64, (i[..., 2] + c) % 64] * abs(1 - a - f[..., 0]) * abs(1 - b - f[..., 1]) * abs(1 - c - f[..., 2])
    return r


def mix(C, c, k):
    c = rgb(c) if isinstance(c, str) else c
    k = np.clip(k, 0, 1)[..., None]
    C[...] = C * (1 - k) + c * k


def blur(a, r):
    for _ in range(2):
        for ax in (0, 1):
            a = sum(np.roll(a, k, ax) for k in range(-r, r + 1)) / (2 * r + 1)
    return a


def grow(a, r):
    out = a.copy()
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + 1:
                out = np.maximum(out, np.roll(a, (y, x), (0, 1)))
    return out


def lit(h, k):
    """Relief: light from above and a little from the left. The left and right edges join."""
    return ((np.roll(h, -1, 0) - np.roll(h, 1, 0)) + .45 * (np.roll(h, -1, 1) - np.roll(h, 1, 1))) * k


def seg(x, y, pts):
    """Distance to a drawn line, and how far along it (0 to 1)."""
    pts = np.array(pts, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    best, at = np.full(np.shape(x), 1e9), np.zeros(np.shape(x))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(1e-9, d @ d), 0, 1)
        r = np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
        k = r < best
        best, at = np.where(k, r, best), np.where(k, (L[i] + t * (L[i + 1] - L[i])) / L[-1], at)
    return best, at


def smooth(pts, n=6):
    """A soft curve through the points."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def save(name, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h)
    im.pixels = np.concatenate([np.clip(a, 0, 1), np.ones((h, w, 1))], 2)[::-1].astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, name)
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


GOLD, GOLD_D, GOLD_L, EDGE = "#d9a441", "#8a5a1e", "#ffe9a6", "#2a1410"

# ================================================================ BALL
BW, BH = 2048, 1024
# Rows of the texture (top, height) and the latitudes they show.
LET, MAP, CAP = (8, 300, 28, 49), (324, 448, -50, 28), (788, 228, 49, 73)
STRIP_X, STRIP_W = 252, 1788
DISC = (8 + 114, 788 + 114, 114, rad(17) * R)              # centre, radius in pixels, radius in metres


def on_ball(lon, la):
    return np.stack([np.cos(la) * np.sin(lon) * R, -np.cos(la) * np.cos(lon) * R, np.sin(la) * R], -1)


def granite(P, calm=1.):
    """Red-brown granite; calm: strength of the grains, lower behind the letters."""
    n = P[..., 2] / R
    C = np.ones(P.shape) * rgb("#7a352c")
    mix(C, "#5e2a25", step(.45, .75, noise(P, .55, 1)) * .7)
    mix(C, "#8d443a", step(.5, .8, noise(P, .33, 2)) * .6)
    mix(C, "#4b211f", step(.60, .76, noise(P, .026, 3)) * .6 * calm)
    mix(C, "#b97a6c", step(.64, .80, noise(P, .023, 4)) * .5 * calm)
    mix(C, "#d8b3a4", step(.78, .9, noise(P, .021, 5)) * .7 * calm)
    mix(C, "#35181a", step(.76, .88, noise(P, .024, 6)) * .7 * calm)
    W = P + .16 * np.stack([noise(P, .3, s) for s in (7, 8, 9)], -1)
    for s, k in ((10, .6), (11, .4)):
        mix(C, "#e3c0b2", np.exp(-(abs(noise(W, .8, s) - .5) / .009) ** 2) * step(.5, .65, noise(P, .9, s + 3)) * k)
    C *= (.62 + .46 * step(-.75, .6, n))[..., None]         # painted light: dark below, polished shine above
    mix(C, "#f0c9ba", step(.35, .97, n + .06 * (noise(P, .5, 20) - .5)) * .17)
    return C


def gold(C, m, h, edge=3, strong=1.):
    """Raised gold with a thin dark edge. m: where it is, h: its height for the light."""
    mix(C, EDGE, grow(m, edge) * .95)
    g = np.ones(C.shape) * rgb(GOLD)
    s = lit(h, strong)
    mix(g, GOLD_L, np.clip(s, 0, 1))
    mix(g, GOLD_D, np.clip(-s, 0, 1))
    k = np.clip(m, 0, 1)[..., None]
    C[...] = C * (1 - k) + g * k


def letters_mask(w, h, cy, room):
    """The words drawn once, `room` pixels wide, middle of the letters at row cy. Drawn 3 times larger, then made smaller."""
    import blf
    import imbuf
    f = blf.load(FONT)
    k = 3
    size, track = 100, .055

    def widths(sz):
        blf.size(f, sz)
        x, out = 0, []
        for i, ch in enumerate(TEXT):
            out.append(blf.dimensions(f, TEXT[:i] + ch)[0] - blf.dimensions(f, ch)[0] + i * track * sz)
        return out, out[-1] + blf.dimensions(f, TEXT[-1])[0]
    size = int(size * room * k / widths(size)[1])
    xs, total = widths(size)
    cap = blf.dimensions(f, "E")[1]
    ib = imbuf.new((w * k, h * k))
    blf.color(f, 1, 1, 1, 1)
    with blf.bind_imbuf(f, ib):
        for x, ch in zip(xs, TEXT):
            blf.position(f, (w * k - total) / 2 + x, (h - cy) * k - cap / 2, 0)
            blf.draw_buffer(f, ch)
    tmp = os.path.join(tempfile.gettempdir(), "fountain_text.png")
    imbuf.write(ib, filepath=tmp)
    im = bpy.data.images.load(tmp)
    im.colorspace_settings.name = "Non-Color"
    a = np.array(im.pixels[:]).reshape(h * k, w * k, 4)
    a = (a[..., 0] * a[..., 3])[::-1]
    bpy.data.images.remove(im)
    os.remove(tmp)
    print("LETTERS", round(cap / k), "px high =", round(cap / k / 390, 2), "m")
    return a.reshape(h, k, w, k).mean((1, 3))


def paint_letters():
    top, h, la0, la1 = LET
    H = h + 2 * PAD
    y, x = np.mgrid[0:H, 0:BW] + .5
    y -= PAD
    la = np.radians(la1 - (la1 - la0) * y / h)
    lon = (x / BW - .5) * math.pi
    # Both halves of the ball use this picture: fade to a repeating stone near its ends, so they join.
    C = granite(on_ball(lon, la), .6)
    D = granite(on_ball(lon + np.where(x > BW / 2, -math.pi, math.pi), la), .6)
    k = (.5 * step(BW / 2 - 90, BW / 2, abs(x - BW / 2)))[..., None]
    C = C * (1 - k) + D * k
    m = letters_mask(BW, H, 150 + PAD, 1850)
    mix(C, "#1d0b0a", np.roll(blur(grow(m, 5), 4), (6, 3), (0, 1)) * .75)
    # Gold lines above and below, and a small star between the end and the beginning of the words.
    dx = np.minimum(x, BW - x)
    lines = np.zeros_like(x)
    for c, wide in ((40, 4.5), (260, 4.5), (56, 1.7), (244, 1.7)):
        lines = np.maximum(lines, step(wide + .8, wide - .8, abs(y - c)))
    dy = abs(y - 150)
    lines = np.maximum(lines, step(1.04, .96, np.minimum(dx / 34 + dy / 9, np.minimum(dx / 9 + dy / 62, 9))))
    gold(C, lines, blur(lines, 2), 3, 1.3)
    mix(C, "#25b7a8", step(1.1, .9, (dx + dy) / 8))
    gold(C, m, blur(m, 3) + .5 * blur(m, 1), 4, 2.0)
    # The face of the letters: lighter at the top, warmer at the foot.
    face = step(.93, 1, blur(m, 2))
    mix(C, GOLD_L, face * step(200, 100, y) * .35)
    mix(C, "#c07f24", face * step(130, 205, y) * .3)
    return C, np.maximum(m * .55, lines * .2)


def paint_map():
    top, h, la0, la1 = MAP
    H = h + 2 * PAD
    y, x = np.mgrid[0:H, 0:BW] + .5
    y -= PAD
    la = np.radians(la1 - (la1 - la0) * y / h)
    P = on_ball((x / BW - .5) * 2 * math.pi, la)
    stone = granite(P)
    G = np.zeros(x.shape)
    n1, n2, n3 = noise(P, .5, 31), noise(P, .18, 32), noise(P, .06, 33)
    wob = (n1 - .5) * 60 + (n2 - .5) * 26 + (n3 - .5) * 8
    dX = lambda cx: (x - cx + BW / 2) % BW - BW / 2
    land = np.minimum(y - 30, 345 - y) + wob                    # above 0: the map; below 0: bare granite
    hgt = step(-3, 3, land) * -1.2 + n2 * 1.2 + n3 * .8         # the map is carved a little into the stone
    C = np.ones(P.shape) * rgb("#6f6b34")
    mix(C, "#8b7a43", step(.4, .7, n2))
    mix(C, "#565c2a", step(.5, .75, n1) * .8)
    mix(C, "#8a5a40", step(200, 330, y + wob) * .75)

    def region(cx, cy, rx, ry, soft=.12):
        d = np.hypot(dX(cx) / rx, (y - cy) / ry) + wob / 260
        return step(1 + soft, 1 - soft, d)

    def road(pts, wide, c, k=1., rim=None, up=0., at0=0., at1=1.):
        nonlocal hgt
        pts = smooth(pts)
        best, at = np.full(x.shape, 1e9), np.zeros(x.shape)
        for s in (-BW, 0, BW):
            d, a = seg(x + s + (n3 - .5) * 9, y + (n2 - .5) * 12, pts)
            q = d < best
            best, at = np.where(q, d, best), np.where(q, a, at)
        on = step(wide + 1, wide - 1, best) * k
        if rim:
            mix(C, rim, step(wide + 4, wide + 1.5, best) * .85)
        mix(C, c, on)
        hgt = hgt + up * step(wide + 3, wide - 2, best)
        return best, at

    # Ground of the regions.
    mix(C, "#3f5a26", region(1365, 165, 185, 145) * .9)
    mix(C, "#4a4a28", region(1706, 170, 175, 140) * .8)
    mix(C, "#77706a", region(683, 160, 185, 140) * .95)
    mix(C, "#3a2624", region(341, 170, 190, 160) * .95)
    lake = np.hypot(dX(2040) / 118, (y - 175) / 70) + wob / 230
    mix(C, "#d9c48d", step(1.16, 1.06, lake))
    mix(C, "#2f86a6", step(1.03, .97, lake))
    mix(C, "#66bcc9", step(1.03, .97, lake) * step(.72, 1, lake) * .7)
    mix(C, "#a8dfe2", step(1.03, .97, lake) * np.exp(-((n2 - .5) / .03) ** 2) * .6)
    hgt = hgt - 2 * step(1.1, .95, lake)
    # Roads and river.
    for p in ([(1150, 165), (1230, 190), (1300, 170), (1400, 210), (1520, 180), (1570, 172)], [(900, 170), (850, 210), (790, 240), (700, 285), (560, 270), (500, 240)],
              [(1024, 288), (1030, 320), (1010, 345)], [(1840, 180), (1880, 215), (1930, 235)], [(1110, 265), (1180, 300), (1290, 300), (1400, 270)]):
        road(p, 4, "#c8a86c", rim="#5b4526", up=-.6)
    river = [(745, 190), (800, 150), (860, 100), (930, 40), (1024, 26), (1120, 42), (1195, 90), (1215, 160), (1200, 240), (1240, 300), (1360, 318), (1500, 300), (1560, 320), (1700, 330), (1850, 300), (1945, 215)]
    road(river, 9, "#2f8fb0", rim="#cdbb84", up=-2.4)
    road(river, 3, "#8fd6df", .75)
    # Mountains: many cones, the highest wins; grey rock and snow.
    rs = random.Random(5)
    M = np.zeros(x.shape)
    for i in range(24):
        cx, cy, r = 683 + rs.uniform(-125, 125), rs.uniform(80, 250), rs.uniform(38, 70)
        ax, ay = dX(cx), (y - cy) * 1.15
        ang = np.arctan2(ay, ax)
        d = np.hypot(ax, ay) / r * (1 + .09 * np.cos(ang * 5 + i) + .06 * np.cos(ang * 9 + 2 * i))
        M = np.maximum(M, (1 - d) * (r / 70) ** .5)
    M = np.clip(M, 0, 1)
    k = step(.02, .1, M)
    mix(C, "#8c8580", k)
    mix(C, "#5a5250", k * step(.55, .75, n3) * .6)
    mix(C, "#f3f3f0", step(.60, .70, M + (n3 - .5) * .22))
    hgt = hgt + M * 30
    # Volcano with a lava lake and three streams.
    ax, ay = dX(341), y - 150
    ang, d = np.arctan2(ay, ax), np.hypot(ax, ay * 1.1)
    cone = np.clip(1 - d / (125 * (1 + .1 * np.cos(ang * 7) + .06 * np.cos(ang * 12 + 1))), 0, .74)
    mix(C, "#54362f", step(0, .1, cone))
    mix(C, "#2b1a1a", step(.5, .7, n3) * step(0, .1, cone) * .6)
    hgt = hgt + cone * 34 - step(34, 24, d) * 6
    fire = step(29, 24, d + (n3 - .5) * 8)
    for p, w in (([(341, 160), (365, 205), (355, 250), (410, 285), (470, 300), (530, 325)], 8), ([(341, 155), (290, 190), (255, 200), (215, 245), (170, 262)], 7), ([(350, 150), (400, 160), (440, 190), (468, 196)], 5)):
        b, a = road(p, w, "#2a1310", .9)
        fire = np.maximum(fire, step(w * (1.05 - .5 * a) + 1, w * (1.05 - .5 * a) - 1.5, b))
    # City: wall with eight towers, streets, red roofs, the fountain in its middle.
    ax, ay = dX(1024), y - 160
    octo = lambda ax, ay: np.maximum(np.maximum(abs(ax), abs(ay)), (abs(ax) + abs(ay)) * .7071)
    o = octo(ax, ay)
    mix(C, "#5b4a33", step(124, 120, o))
    inside = step(113, 111, o)
    mix(C, "#ad8a62", inside)
    a6, b6 = ax / 13, ay / 11
    brick = np.minimum(abs((a6 + .5 * (np.floor(b6) % 2)) % 1 - .5), 1)
    mix(C, "#7f6246", inside * np.maximum(step(.42, .48, brick), step(.42, .48, abs(b6 % 1 - .5))) * .55)
    street = np.minimum(np.minimum(abs(ax), abs(ay)), np.minimum(abs(ax - ay), abs(ax + ay)) * .7071)
    mix(C, "#dcc293", inside * step(7, 5, street))
    wall = step(122, 120, o) * step(110, 112, o)
    mix(C, "#cdbfa0", wall)
    hgt = hgt + wall * 5
    for i in range(8):
        a = rad(22.5 + 45 * i)
        d = np.hypot(dX(1024 + 124 * math.cos(a)), y - 160 - 124 * math.sin(a))
        mix(C, EDGE, step(13, 11, d) * .8)
        mix(C, "#2b9c93", step(11, 9, d))
        hgt = hgt + np.clip(1 - d / 11, 0, 1) * 9

    def roof(cx, cy, a, w, l, c):
        nonlocal hgt
        ux, uy = dX(cx), y - cy
        p, q = ux * math.cos(a) + uy * math.sin(a), -ux * math.sin(a) + uy * math.cos(a)
        box = np.maximum(abs(p) - l, abs(q) - w)
        mix(C, EDGE, step(3, 1, box) * .75)
        mix(C, c, step(.7, -.7, box))
        hgt = hgt + step(1, -1, box) * (w - abs(q)) * .7
    for ring, n, w, l in ((56, 8, 8, 13), (90, 16, 8, 12)):
        for i in range(n):
            a = math.tau * (i + .5) / n
            roof(1024 + ring * math.cos(a), 160 + ring * math.sin(a), a + math.pi / 2, w, l, ("#b5482f", "#c65f38", "#9c3b2b")[(i * 5) % 3])
    d = np.hypot(ax, ay)
    mix(C, "#e6c98f", step(33, 31, d))
    mix(C, "#2b9c93", step(28, 26, d))
    mix(C, "#e6d2a0", step(20, 18, d) * step(15, 17, d))
    mix(C, "#a04a3e", step(13, 11, d))
    hgt = hgt + np.clip(1 - (d / 13) ** 2, 0, 1) * 7
    # Labyrinth: a real maze of light walls.
    nx, ny, c = 21, 15, 12.5
    grid = np.ones((ny, nx))
    todo, rs = [(1, 1)], random.Random(9)
    grid[1, 1] = 0
    while todo:
        gy, gx = todo[-1]
        ways = [(a, b) for a, b in ((0, 2), (0, -2), (2, 0), (-2, 0)) if 0 < gy + a < ny and 0 < gx + b < nx and grid[gy + a, gx + b]]
        if not ways:
            todo.pop()
            continue
        a, b = rs.choice(ways)
        grid[gy + a // 2, gx + b // 2] = grid[gy + a, gx + b] = 0
        todo.append((gy + a, gx + b))
    grid[ny // 2, 0] = grid[ny // 2, 1] = grid[ny // 2, -1] = grid[ny // 2, -2] = 0
    gx, gy = np.floor((dX(1706) + nx * c / 2) / c).astype(int), np.floor((y - 165 + ny * c / 2) / c).astype(int)
    ok = (gx >= 0) & (gx < nx) & (gy >= 0) & (gy < ny)
    W = np.where(ok, grid[np.clip(gy, 0, ny - 1), np.clip(gx, 0, nx - 1)], 0)
    mix(C, "#39401f", grow(ok * 1., 4))
    mix(C, "#8f8252", ok * (1 - W) * .8)
    mix(C, "#cbbd98", W)
    mix(C, "#7d8a45", W * step(.55, .7, n3) * .7)
    hgt = hgt + blur(W, 1) * 7
    # Forest: round trees, back ones first.
    trees = []
    for _ in range(900):
        cx, cy, r = 1365 + rs.uniform(-150, 150), rs.uniform(35, 290), rs.uniform(9, 15)
        if abs(cy - 190) < 26 or math.hypot((cx - 1365) / 160, (cy - 160) / 130) > 1 or any(math.hypot(cx - a, cy - b) < .8 * (r + q) for a, b, q in trees) or cx < 1236:
            continue
        trees.append((cx, cy, r))
    for i, (cx, cy, r) in enumerate(sorted(trees, key=lambda t: t[1])):
        d = np.hypot(dX(cx), y - cy) * (1 + .05 * np.cos(6 * np.arctan2(y - cy, dX(cx)) + i))
        mix(C, "#1c2a14", step(r + 3, r, np.hypot(dX(cx) - 2, y - cy - 4)) * .7)
        k = step(r, r - 1.5, d)
        mix(C, ("#3f7a2c", "#558f33", "#2f6a34", "#6f9a38")[i % 4], k)
        mix(C, "#b6cf6a", k * step(r * .75, 0, np.hypot(dX(cx) + r * .3, y - cy + r * .4)) * .75)
        hgt = hgt * (1 - k) + k * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * 4
    # Light on the relief, fire on top, granite all round with a carved dark edge.
    s = lit(blur(hgt, 1), .13)
    C *= (1 + np.clip(s, -.6, .6))[..., None]
    mix(C, "#e2501a", fire)
    mix(C, "#ff9a26", step(.45, .8, blur(fire, 2)) * fire)
    mix(C, "#ffe27a", step(.75, 1, blur(fire, 4)) * fire)
    mix(C, "#ff7a20", blur(fire, 8) * (1 - fire) * .5)
    C *= (.72 + .36 * step(-45, 15, np.degrees(la)))[..., None]
    k = step(-1.5, 1.5, land)[..., None]
    C = stone * (1 - k) + C * k
    mix(C, "#1f0d0c", np.exp(-(land / 3.2) ** 2) * .8)
    mix(C, "#d99d86", np.exp(-((land + 6) / 2.5) ** 2) * .4 * (y > 150))
    return C, np.clip(fire * .8 + blur(fire, 8) * .25, 0, 1) * k[..., 0]


def paint_disc():
    """The top of the ball: compass star with the teal trident. Up in the picture is away from the front."""
    r = DISC[2] + PAD
    n, k = 4, r * 2
    y, x = (np.mgrid[0:k * n, 0:k * n] + .5) / n - r
    m = DISC[3] / DISC[2]
    X, Y = x * m, -y * m
    d = np.hypot(X, Y)
    a = np.arctan2(X, -Y)
    C = granite(on_ball(a, math.pi / 2 - d / R))
    e = 1.4 * m
    ring = np.maximum(step(.018 + e, .018 - e, abs(d - .40)), step(.009 + e, .009 - e, abs(d - .345)))
    gold(C, ring, blur(ring, 4), 9, 2.5)
    p, q = (X + Y) * .7071, (Y - X) * .7071
    for u, v, w, L in ((p, q, .085, .47), (X, Y, .115, .585)):
        s = np.minimum(abs(u) / w + abs(v) / L, abs(v) / w + abs(u) / L)
        in_ = step(1.05, .95, s)
        mix(C, EDGE, step(1.28, 1.16, s) * .95)
        mix(C, GOLD_L, in_ * .95)
        mix(C, "#a86f24", in_ * (u * v > 0))
    mix(C, EDGE, step(.265 + e, .265 - e, d))
    mix(C, GOLD, step(.25 + e, .25 - e, d))
    mix(C, "#4a201e", step(.225 + e, .225 - e, d))
    t = np.full(X.shape, 9.)
    for pts, w in (([(0, -.19), (0, .19)], .020), (smooth([(-.105, .15), (-.115, .06), (-.075, -.01), (0, -.03), (.075, -.01), (.115, .06), (.105, .15)]), .019),
                   ([(-.045, -.10), (.045, -.10)], .014)):
        t = np.minimum(t, seg(X, Y, pts)[0] - w)
    for cx, top in ((0, .215), (-.105, .185), (.105, .185)):          # arrow points
        yy = (top - Y) / .085
        t = np.minimum(t, np.where((yy > -.2) & (yy < 1), np.maximum(abs(X - cx) - .042 * np.clip(yy, 0, 1), -.02 + 0 * X), 9))
    tri = step(e, -e, t)
    mix(C, GOLD_L, step(.016 + e, .016 - e, t))
    mix(C, "#18a79b", tri)
    mix(C, "#8ff2e0", tri * step(-.006, -.016, t) * .7)
    f = lambda a: a.reshape(k, n, k, n, -1).mean((1, 3))
    return f(C), f(tri)[..., 0] * .7


def paint_strip():
    top, h, la0, la1 = CAP
    y, x = np.mgrid[0:h + 2 * PAD, 0:STRIP_W + 2 * PAD] + .5
    la = np.radians(la1 - (la1 - la0) * (y - PAD) / h)
    C = granite(on_ball(((x - PAD) / STRIP_W - .5) * 2 * math.pi, la))
    for c, w in ((h - 14, 3.2), (h - 26, 1.4)):
        m = step(w + .8, w - .8, abs(y - PAD - c))
        gold(C, m, blur(m, 1), 2, 1.2)
    return C


def ball_texture():
    T, G = np.ones((BH, BW, 3)) * rgb("#7f3d35"), np.zeros((BH, BW))
    for (top, h, *_), f in ((LET, paint_letters), (MAP, paint_map)):
        T[top - PAD:top + h + PAD], G[top - PAD:top + h + PAD] = f()
    C, g = paint_disc()
    n = len(C)
    y0, x0 = DISC[1] - n // 2, DISC[0] - n // 2
    T[y0:y0 + n, x0:x0 + n], G[y0:y0 + n, x0:x0 + n] = C, g
    C = paint_strip()
    T[CAP[0] - PAD:CAP[0] - PAD + C.shape[0], STRIP_X - PAD:STRIP_X - PAD + C.shape[1]] = C
    save("fountain_ball.png", T)
    save("fountain_ball_glow.png", np.repeat(G[..., None], 3, 2))


# ================================================================ MODELLING
class Mesh:
    def __init__(m):
        m.v, m.f, m.uv = [], [], []

    def face(m, idx, uv):
        for i in range(1, len(idx) - 1):
            m.f.append((idx[0], idx[i], idx[i + 1]))
            m.uv.append((uv[0], uv[i], uv[i + 1]))

    def turned(m, rings, n, start, uvs):
        """Rings (radius, height) round the axis. uvs[b](i): texture place left and right, bottom and top, of band b at step i."""
        first = len(m.v)
        for r, z in rings:
            for i in range(n):
                a = rad(start + 360 * i / n)
                m.v.append((r * math.sin(a), -r * math.cos(a), z))
        for b, f in enumerate(uvs):
            for i in range(n):
                j = (i + 1) % n
                p, q = first + b * n, first + (b + 1) * n
                u0, u1, v0, v1 = f(i)
                m.face((p + i, p + j, q + j, q + i), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))

    def make(m, name, w, h, mat, angle=50):
        me = bpy.data.meshes.new(name)
        me.from_pydata(m.v, [], m.f)
        uv = me.uv_layers.new(name="UVMap").data
        for p, t in zip(me.polygons, m.uv):
            p.use_smooth = True
            for l, (x, y) in zip(p.loop_indices, t):
                uv[l].uv = (x / w, 1 - y / h)
        me.set_sharp_from_angle(angle=rad(angle))
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        return ob


def ball(far):
    n = 14 if far else 36
    # whole all round, because it rolls; below -50 it has the granite and the star of its top
    lats = [-73, -50, -10, 28, 49, 73] if far else [-81.5, -73, -61.5, -50, -37, -24, -11, 2, 15, 28, 38.5, 49, 61, 73, 81.5]
    m = Mesh()
    ring = lambda la: (R * math.cos(rad(la)), CZ + R * math.sin(rad(la)))

    def spot(i, la):
        a, r = rad(-90 + 360 * i / n), DISC[2] * (90 - abs(la)) / 17
        return DISC[0] + r * math.sin(a) * (1 if la > 0 else -1), DISC[1] + r * math.cos(a)

    for la in lats:
        r, z = ring(la)
        for i in range(n):
            a = rad(-90 + 360 * i / n)
            m.v.append((r * math.sin(a), -r * math.cos(a), z))
    for b, (a0, a1) in enumerate(zip(lats, lats[1:])):
        for i in range(n):
            j, p, q = (i + 1) % n, b * n, (b + 1) * n
            idx = (p + i, p + j, q + j, q + i)
            if a0 >= 73 or a1 <= -73:
                m.face(idx, (spot(i, a0), spot(i + 1, a0), spot(i + 1, a1), spot(i, a1)))
                continue
            under = a1 <= -50
            top, h, la0, la1 = CAP if under else next(k for k in (LET, MAP, CAP) if k[2] <= a0 and a1 <= k[3])
            v0, v1 = (top + h * (la1 - max(la0, abs(k) if under else k)) / (la1 - la0) for k in (a0, a1))
            if top == LET[0]:
                u0 = (i % (n // 2)) * 2 * BW / n
                u1 = u0 + 2 * BW / n
            else:
                x0, w = (0, BW) if top == MAP[0] else (STRIP_X, STRIP_W)
                t = i / n + .25                               # -90 degrees is a quarter into the picture
                if top == MAP[0]:
                    u0, u1 = x0 + w * t, x0 + w * (t + 1 / n)  # runs over the edge: this picture repeats sideways
                else:
                    t = (i / n + .25) % 1
                    u0, u1 = x0 + w * t, x0 + w * min(1, t + 1 / n)
            m.face(idx, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    m.v.append((0, 0, CZ + R))
    p = (len(lats) - 1) * n
    for i in range(n):
        m.face((p + i, p + (i + 1) % n, len(m.v) - 1), (spot(i, lats[-1]), spot(i + 1, lats[-1]), DISC[:2]))
    m.v.append((0, 0, CZ - R))
    for i in range(n):
        m.face(((i + 1) % n, i, len(m.v) - 1), (spot(i + 1, lats[0]), spot(i, lats[0]), DISC[:2]))
    return m


# ================================================================ BASIN
SECTOR = rad(60)
PROFILE = [(4.0, 0), (3.94, .05), (2.46, .05), (2.43, .23), (2.35, .28), (2.16, .28), (1.97, .46), (2.42, .62), (2.82, .80), (2.98, 1.0), (3.15, 1.03), (3.2, 1.11), (3.08, 1.2), (2.85, 1.18), (2.7, .98)]
FLOOR, FOOT, BOWL = (0, 2), (2, 6), (6, 14)                    # which rings each picture covers
LAY = {"bowl": (0, 1024, 8, 604), "foot": (0, 1024, 628, 152), "floor": (244, 772, 796, 220)}   # x, width, y, height
HEAD = (118, 906, 110, .46)                                   # centre, half size in pixels, half size in metres
ARC = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(PROFILE, PROFILE[1:])])]


def part_of(i):
    return ("floor", FLOOR) if i < 2 else ("foot", FOOT) if i < 6 else ("bowl", BOWL)


def tilted(th, x, up, out):
    """A place on a lion head: x to the right, up, out of the wall. The head looks up a little."""
    t = rad(12)
    r, z = 3.14 + out * math.cos(t) - up * math.sin(t), 1.0 + up * math.cos(t) + out * math.sin(t)
    return th, x, r, z


def round_place(th, x, r, z):
    return (r * math.sin(th) + x * math.cos(th), -r * math.cos(th) + x * math.sin(th), z)


def basin(far):
    m = Mesh()
    ids = [1, 2, 6, 8, 11, 13] if far else list(range(len(PROFILE)))
    n = 12 if far else 30
    uvs = []
    for a, b in zip(ids, ids[1:]):
        name, (lo, hi) = part_of(a)
        x0, w, y0, h = LAY[name]
        v = [y0 + h * (1 - (ARC[k] - ARC[lo]) / (ARC[hi] - ARC[lo])) for k in (a, b)]
        uvs.append(lambda i, v=v, x0=x0, w=w: (x0 + w * (i % (n // 6)) * 6 / n, x0 + w * (i % (n // 6) + 1) * 6 / n, *v))
    m.turned([PROFILE[k] for k in ids], n, -30, uvs)
    uv = lambda x, up: (HEAD[0] + x / HEAD[3] * HEAD[2], HEAD[1] - up / HEAD[3] * HEAD[2])
    # (half width, middle height, out of the wall)
    rings = [(.33, 0, .03), (.285, .0, .115), (.19, .01, .175), (.105, -.075, .265)]
    for h in range(6):
        th = rad(-30 + 60 * h)
        if far:
            k = len(m.v)
            pts = [(-.33, -.3, .03), (.33, -.3, .03), (.33, .33, .03), (-.33, .33, .03), (0, -.06, .27)]
            m.v += [round_place(*tilted(th, *p)) for p in pts]
            for i in range(4):
                j = (i + 1) % 4
                m.face((k + i, k + j, k + 4), (uv(*pts[i][:2]), uv(*pts[j][:2]), uv(*pts[4][:2])))
            continue
        k = len(m.v)
        T = []
        for ri, (s, mid, out) in enumerate(rings):
            for i in range(8):
                a = rad(-112.5 + 45 * i)
                q = s / math.cos(rad(22.5)) if ri == 0 else s
                x, up = q * math.cos(a), mid + q * math.sin(a)
                m.v.append(round_place(*tilted(th, x, up, out)))
                T.append(uv(x, up))
        tip = len(m.v)
        m.v.append(round_place(*tilted(th, 0, -.085, .285)))
        back = len(m.v)
        B = []
        for i in range(8):                                    # the plate bends back over the rim
            a = rad(-112.5 + 45 * i)
            q = .33 / math.cos(rad(22.5))
            x, up = q * math.cos(a), q * math.sin(a)
            _, x, r, z = tilted(th, x, up, .03)
            m.v.append(round_place(th, x, *((2.88, min(z, 1.17)) if up > 0 else (2.78, z + .03))))
            B.append(uv(x * 1.28, up * 1.28))
        for i in range(8):
            j = (i + 1) % 8
            m.face((back + i, back + j, k + j, k + i), (B[i], B[j], T[j], T[i]))
            for r in range(3):
                p, q = r * 8, r * 8 + 8
                m.face((k + p + i, k + p + j, k + q + j, k + q + i), (T[p + i], T[p + j], T[q + j], T[q + i]))
            m.face((k + 24 + i, k + 24 + j, tip), (T[24 + i], T[24 + j], uv(0, -.085)))
    return m


def sector_grid(name, lo, hi):
    """Pixels of a picture that repeats every 60 degrees: u from 0 to 1, radius, height, metres sideways, place for the noise."""
    x0, w, y0, h = LAY[name]
    side = 0 if w == 1024 else PAD
    y, x = np.mgrid[0:h + 2 * PAD, 0:w + 2 * side] + .5
    u = (x - side) / w
    s = ARC[lo] + (1 - (y - PAD) / h) * (ARC[hi] - ARC[lo])
    r, z = np.interp(s, ARC, [p[0] for p in PROFILE]), np.interp(s, ARC, [p[1] for p in PROFILE])
    c = .5
    P = np.stack([c * np.cos(u * math.tau), c * np.sin(u * math.tau), s], -1)
    return u, s, r, z, (u - .5) * SECTOR * r, P, (y0 - PAD, x0 - side)


def sandstone(P):
    C = np.ones(P.shape) * rgb("#c9a56b")
    mix(C, "#dcbd86", step(.45, .75, noise(P, .22, 40)) * .8)
    mix(C, "#a8824d", step(.5, .8, noise(P, .13, 41)) * .6)
    mix(C, "#8f6c40", step(.7, .85, noise(P, .025, 42)) * .5)
    mix(C, "#f0d8a6", step(.74, .88, noise(P, .03, 43)) * .5)
    return C


def copper(P):
    C = np.ones(P.shape) * rgb("#9a5232")
    mix(C, "#b9693f", step(.4, .7, noise(P, .12, 44)) * .8)
    mix(C, "#6a3222", step(.55, .8, noise(P, .07, 45)) * .6)
    mix(C, "#4f8a7c", step(.76, .9, noise(P, .06, 46)) * .3)
    return C


def paint_bowl():
    u, s, r, z, x, P, at = sector_grid("bowl", *BOWL)
    A = [ARC[i] for i in range(15)]
    C = sandstone(P)
    # Painted light: the bowl gets darker towards its foot, the rim is bright on top.
    C *= np.interp(s, [A[6], A[7], A[8], A[9], A[10], A[11], A[12], A[13], A[14]], [.68, .86, 1.0, .9, .85, 1.0, 1.16, 1.14, .55])[..., None]
    # Flutes: round-ended hollows, dark at the top, light on the lower lip.
    n = 8
    f = ((u * n) % 1 - .5) * SECTOR * r / n
    a, b, w = A[6] + .13, A[8] - .12, .36 * SECTOR * r / n
    d = np.hypot(f, s - np.clip(s, a + .03, b - .03)) - w
    hollow = step(.008, -.008, d)
    k = np.clip(-d / w, 0, 1)
    mix(C, "#6f4c28", hollow * (.35 + .5 * k * step(a - .05, b + .06, s)))
    mix(C, "#e8c98f", hollow * step(.25, .9, f / w + .2) * .45)
    mix(C, "#4a2f18", np.exp(-(d / .009) ** 2) * .6)
    mix(C, "#f2dcab", np.exp(-((d - .02) / .010) ** 2) * .55)
    # Stone joints of the rim.
    rim = step(A[10] - .01, A[10] + .01, s)
    j = abs((u * 3) % 1 - .5) * SECTOR * r / 3
    j = SECTOR * r / 6 - j
    j = abs(j + (noise(P, .06, 47) - .5) * .02)
    mix(C, "#6b4a28", rim * step(.011, .005, j) * .85)
    mix(C, "#f6e3b6", rim * np.exp(-((j - .02) / .008) ** 2) * .4)
    mix(C, "#7a8f7c", step(A[13], A[13] + .12, s + (noise(P, .1, 48) - .5) * .1) * .7)        # wet inside
    cr = abs(noise(P + .1 * noise(P, .1, 49)[..., None], .35, 50) - .5)
    mix(C, "#7d5930", rim * step(.008, .002, cr) * step(.5, .6, noise(P, .4, 51)) * .6)
    # Copper band with small gears.
    band = step(A[8] - .012, A[8] - .006, s) * step(A[10] + .012, A[10] + .006, s)
    B = copper(P)
    lo, hi = A[8] + .03, A[9] + .02
    mid = (lo + hi) / 2
    dark = step(lo, lo + .008, s) * step(hi, hi - .008, s)
    mix(B, "#35190f", dark * .85)
    for e in (lo, hi):
        mix(B, "#f0b083", np.exp(-((s - e - .010 * (1 if e == hi else -1)) / .007) ** 2) * .8)
    for gu, gr, teeth in ((.2, .105, 12), (.31, .07, 9), (.69, .07, 9), (.80, .105, 12), (.41, .085, 10), (.59, .085, 10), (.10, .08, 10), (.90, .08, 10), (.5, .10, 12)):
        gx, gy = (u - gu) * SECTOR * r, s - mid - (.02 if gr < .08 else 0)
        d, a = np.hypot(gx, gy), np.arctan2(gy, gx)
        out = gr * (.90 + .10 * np.clip(np.cos(a * teeth) * 4, -1, 1))
        g = step(out + .004, out - .004, d) * np.maximum(step(gr * .58, gr * .64, d), np.maximum(step(gr * .30, gr * .24, d), step(.2, .1, abs(np.sin(a * 2.5)))))
        g = g * dark * step(gr * .08, gr * .13, d)
        mix(B, "#c47a4a", g)
        mix(B, "#ffd0a0", g * step(0, gr, gy) * .7)
    mix(C, B, band)
    mix(C, "#3b2212", np.exp(-((s - A[8] + .018) / .012) ** 2) * .7)
    # Medallion with the teal gem, on the front of the rim where the camera sees it.
    d = np.hypot(x, (s - A[11] - .005))
    a = np.arctan2(s - A[11], x)
    plate = np.minimum(np.maximum(abs(x) - .30, abs(s - A[10] + .015) - .05), d - .165 - .012 * np.clip(np.cos(a * 14) * 3, -1, 1))
    mix(C, "#2f170d", step(.016, .006, plate) * .9)
    B = copper(P)
    mix(B, "#eea878", step(-.03, -.002, plate) * step(A[10], A[12], s))
    mix(C, B, step(.004, -.004, plate))
    mix(C, "#2f170d", np.exp(-((d - .125) / .008) ** 2) * .8)
    mix(C, "#e7b45a", step(.095, .088, d))
    mix(C, "#2a1510", step(.072, .066, d))
    gem = step(.064, .058, d)
    mix(C, "#169c92", gem)
    mix(C, "#6ff0dc", gem * step(-.01, .05, s - A[11] + .3 * x))
    mix(C, "#eafffb", step(.017, .010, np.hypot(x + .02, s - A[11] - .028)))
    return C, gem * .9, at


def paint_foot():
    u, s, r, z, x, P, at = sector_grid("foot", *FOOT)
    A = [ARC[i] for i in range(15)]
    C = sandstone(P)
    C *= np.interp(s, [A[2], A[3], A[4], A[5]], [.7, .95, 1.12, .95])[..., None]
    j = abs((u * 2) % 1 - .5) * SECTOR * r / 2
    mix(C, "#6b4a28", step(.014, .006, j) * .85)
    mix(C, "#5d6a58", step(A[2] + .08, A[2], s + (noise(P, .1, 52) - .5) * .06) * .6)
    B = copper(P)
    t = (s - A[5]) / (A[6] - A[5])
    B *= np.interp(t, [-.2, .1, .35, .6, 1], [.7, 1.0, 1.35, .8, .5])[..., None]
    mix(C, B, step(A[5] - .035, A[5] - .025, s))
    mix(C, "#2f170d", np.exp(-((s - A[5] + .035) / .012) ** 2) * .8)
    return C, 0 * u, at


def paint_floor():
    u, s, r, z, x, P, at = sector_grid("floor", *FLOOR)
    C = np.ones(P.shape) * rgb("#6d7f78")
    row = np.floor((r - 2.86) / .27)
    n = np.maximum(3, np.round((2.86 + .27 * (row + .5)) * SECTOR / .36))
    q = u * n + .5 * (row % 2)
    who = np.random.RandomState(3).rand(97)[((np.floor(q) % n) * 7 + row * 13).astype(int) % 97]
    dx = (.5 - abs(q % 1 - .5)) * SECTOR * r / n
    dy = (.5 - abs(((r - 2.86) / .27) % 1 - .5)) * .27
    e = np.minimum(dx, dy) + (noise(P, .07, 53) - .5) * .03
    mix(C, "#8fa096", step(.4, 1, who) * .8)
    mix(C, "#58706e", step(.5, 0, who) * .8)
    mix(C, "#93866a", step(.8, .85, who) * .5)
    C *= (.86 + .28 * noise(P, .08, 54))[..., None]
    mix(C, "#c4d3ca", np.exp(-((e - .035) / .014) ** 2) * .35)
    mix(C, "#26373a", step(.026, .010, e) * .9)
    mix(C, "#4f8d92", step(.5, .8, noise(P, .3, 55)) * .35)                                  # wet
    # Copper grille round the foot.
    g = step(2.86, 2.85, r)
    slots = abs((u * 30) % 1 - .5) * SECTOR * r / 30
    B = np.ones(P.shape) * rgb("#6b4a38")
    mix(B, "#a8785a", np.exp(-((slots - .036) / .008) ** 2) * .7)
    mix(B, "#120d0c", step(.030, .024, slots) * step(2.54, 2.56, r) * step(2.78, 2.76, r))
    for k in (2.52, 2.82):
        mix(B, "#c08a66", np.exp(-((r - k) / .012) ** 2) * .8)
    mix(C, B, g)
    mix(C, "#1a1412", np.exp(-((r - 2.855) / .012) ** 2) * .8)
    C *= (.55 + .45 * step(2.44, 2.75, r))[..., None]                                        # shadow at the foot
    return C, 0 * u, at


def paint_head():
    n, half = 4, HEAD[2] + PAD
    y, x = (np.mgrid[0:half * 2 * n, 0:half * 2 * n] + .5) / n - half
    m = HEAD[3] / HEAD[2]
    X, Y = x * m, -y * m
    P = np.stack([X, Y, 0 * X], -1)
    C = copper(P)
    C *= (.9 + .5 * Y)[..., None]
    o = np.maximum(np.maximum(abs(X), abs(Y)), (abs(X) + abs(Y)) * .7071)
    mix(C, "#8a4a2e", step(.325, .335, o))                                                   # sides of the plate
    mix(C, "#ffc596", np.exp(-((o - .322) / .009) ** 2) * .85)
    mix(C, "#3a1a10", np.exp(-((o - .300) / .007) ** 2) * .75)
    ax = abs(X)
    d, a = np.hypot(X, Y - .0), np.arctan2(X, Y)
    # Mane: locks that run outwards, two layers.
    for r0, r1, nl, tone in ((.17, .295, 17, "#a55a35"), (.12, .235, 13, "#c0713f")):
        w = a * nl / 2 + 5 * (d - r0) * np.sign(X)
        edge = r1 - .035 * abs(np.sin(w))
        on = step(edge + .006, edge - .004, d)
        mix(C, "#2c130c", step(edge + .022, edge + .004, d) * .8)
        mix(C, tone, on)
        mix(C, "#3f1c10", on * step(.35, .05, abs(np.sin(w))) * .85)
        mix(C, "#ffc48e", on * step(.75, .98, abs(np.sin(w))) * (.35 + .35 * step(-.1, .2, Y)))
    # Face.
    face = np.hypot(X / .145, (Y - .015) / .165)
    mix(C, "#4a2212", step(1.14, 1.0, face) * .8)
    mix(C, "#c97a48", step(1.02, .96, face))
    mix(C, "#f3b27c", step(.9, .1, np.hypot(X / .07, (Y - .10) / .10)) * .7)
    mix(C, "#e9a46e", step(1, .3, np.hypot(X / .035, (Y - .03) / .10)) * .8)
    for sx in (1,):
        mix(C, "#5a2a17", step(1.1, .7, np.hypot((ax - .068) / .048, (Y - .045) / .036)) * .9)     # eye hollows
        mix(C, "#ffcf95", step(1.05, .85, np.hypot((ax - .068) / .026, (Y - .040) / .014)))
        mix(C, "#1a0b08", step(.011, .008, np.hypot(ax - .066, Y - .041)))
        b, _ = seg(ax, Y, [(.028, .058), (.07, .080), (.115, .072)])
        mix(C, "#ffc790", step(.013, .007, b) * .9)
        b, _ = seg(ax, Y, [(.028, .044), (.07, .062), (.108, .055)])
        mix(C, "#2c130c", step(.008, .004, b) * .9)
    muzzle = np.hypot((ax - .042) / .062, (Y + .070) / .050)
    mix(C, "#5a2a17", step(1.16, 1.0, muzzle) * .6)
    mix(C, "#e2985f", step(1.0, .85, muzzle))
    mix(C, "#ffcb98", step(.8, .1, np.hypot((ax - .042) / .05, (Y + .055) / .035)) * .6)
    nose = np.maximum(ax - .042 * np.clip((Y + .058) / .04, 0, 1), np.maximum(Y + .016, -.058 - Y))
    mix(C, "#2c130c", step(.006, -.002, nose))
    mix(C, "#a5603c", step(-.008, -.012, nose) * (Y > -.03))
    mix(C, "#2c130c", step(.006, .003, abs(X)) * (Y < -.05) * (Y > -.10))
    mouth = np.hypot(X / .066, (Y + .125) / .036)
    mix(C, "#6e3420", step(1.4, 1.15, mouth))
    mix(C, "#160908", step(1.08, .95, mouth))
    f = lambda v: v.reshape(half * 2, n, half * 2, n, -1).mean((1, 3))
    return f(C), 0, (HEAD[1] - half, HEAD[0] - half)


def basin_texture():
    T, G = np.ones((1024, 1024, 3)) * rgb("#9a7a4c"), np.zeros((1024, 1024))
    for f in (paint_bowl, paint_foot, paint_floor, paint_head):
        C, g, (y, x) = f()
        h, w = C.shape[:2]
        T[y:y + h, x:x + w], G[y:y + h, x:x + w] = C, g
    save("fountain_basin.png", T)
    save("fountain_basin_glow.png", np.repeat(G[..., None], 3, 2))


# ================================================================ WATER
JET, SURF, SPL = (8, 128), (160, 344, 8, 232), (160 + 116, 264 + 116, 116)       # jet: x, width, whole height
R0, R1, RS = 1.5, 2.76, .37
FALL = [(3.36, .865, .045), (3.48, .80, .058), (3.57, .60, .070), (3.62, .34, .082), (3.63, .05, .105)]


def water(far):
    m = Mesh()
    n = 12 if far else 30
    x0, w, y0, h = SURF
    v = lambda r: y0 + h * (r - R0) / (R1 - R0)
    rows = [(R1 + (.05 if far else 0), 1.03), (R0 - (.1 if far else 0), 1.08)] if far else [(R1, 1.03), (1.80, 1.035), (R0, 1.11)]
    k = n // 6
    uvs = [lambda i, a=a, b=b: (x0 + w * (i % k) / k, x0 + w * (i % k + 1) / k, v(min(a, R1)), v(max(b, R0))) for (a, _), (b, _) in zip(rows, rows[1:])]
    m.turned(rows, n, -30, uvs)
    path = [FALL[0], FALL[2], FALL[4]] if far else FALL
    L = np.r_[0, np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(FALL, FALL[1:])])] / 1.75 * 512
    L = L[[0, 2, 4]] if far else L
    for q in range(6):
        th = rad(-30 + 60 * q)
        k = len(m.v)
        corners = [(-1, 0), (1, 0)] if far else [(-1, 0), (0, 1), (1, 0), (0, -1)]
        c = len(corners)
        for r, z, wide in path:
            for a, b in corners:
                m.v.append(round_place(th, a * wide * (1.2 if far else 1), r + b * wide, z))
        for s in range(len(path) - 1):
            for i in range(1 if far else 4):
                j, step_ = (i + 1) % c, JET[1] / (2 if far else 4)
                p, t = k + s * c, k + (s + 1) * c
                u0 = JET[0] + step_ * i
                m.face((t + i, t + j, p + j, p + i), ((u0, L[s + 1]), (u0 + step_, L[s + 1]), (u0 + step_, L[s]), (u0, L[s])))
        cnt = 4 if far else 10
        k = len(m.v)
        T = []
        for i in range(cnt):
            a = math.tau * (i + .5) / cnt
            s = RS * (1 if far else (1, .84, .97, .80, .93)[i % 5])
            m.v.append(round_place(th, s * math.cos(a), 3.62 - s * math.sin(a), .065))
            T.append((SPL[0] + SPL[2] * s / RS * math.cos(a), SPL[1] - SPL[2] * s / RS * math.sin(a)))
        if far:
            m.face((k, k + 1, k + 2, k + 3), T)
        else:
            m.v.append(round_place(th, 0, 3.62, .12))
            for i in range(cnt):
                j = (i + 1) % cnt
                m.face((k + i, k + j, k + cnt), (T[i], T[j], SPL[:2]))
    return m


def water_texture():
    T = np.ones((512, 512, 3)) * rgb("#4c98a0")
    # Surface: foam at the ball (top of the picture), rings and bright net lines outwards.
    x0, w, y0, h = SURF
    y, x = np.mgrid[0:h + 2 * PAD, 0:w + 2 * PAD] + .5
    u, r = (x - PAD) / w, R0 + (y - PAD) / h * (R1 - R0)
    P = np.stack([.36 * np.cos(u * math.tau), .36 * np.sin(u * math.tau), r], -1)
    n1, n2, n3 = noise(P, .25, 60), noise(P, .11, 61), noise(P, .05, 62)
    C = np.ones(P.shape) * rgb("#2c838c")
    mix(C, "#1c6470", step(.4, .7, n1) * .8)
    mix(C, "#49a9ab", step(.5, .8, n2) * .6)
    W = P + .08 * n2[..., None]
    mix(C, "#9fe0dc", np.exp(-((noise(W, .17, 63) - .5) / .035) ** 2) * .65)
    mix(C, "#d5f5ee", np.exp(-((noise(W, .17, 63) - .5) / .012) ** 2) * .5)
    wave = np.sin((r + .07 * n1 + .03 * n2) * math.tau / .27)
    mix(C, "#83cfcf", step(.55, 1, wave) * step(2.5, 1.8, r) * .55)
    foam = 1.80 + (n2 - .5) * .32 + (n3 - .5) * .22 - r
    mix(C, "#a9dbd9", step(-.10, .02, foam) * .7)
    mix(C, "#f4fbf8", step(-.02, .03, foam) * (.72 + .28 * step(.35, .6, n3)))
    mix(C, "#8cc6c9", step(.0, .06, foam) * step(.62, .75, n2) * .6)
    mix(C, "#17505c", step(2.62, 2.76, r) * .55)
    T[y0 - PAD:y0 + h + PAD, x0 - PAD:x0 + w + PAD] = C
    # Jets: long streaks; the picture joins at the top and bottom, and round the jet.
    y, x = np.mgrid[0:512, 0:JET[1] + 2 * PAD] + .5
    a, b = (x - PAD) / JET[1] * math.tau, y / 512 * math.tau
    sw = a + .35 * np.sin(b) + .2 * np.sin(2 * b + 1)
    C = np.ones(x.shape + (3,)) * rgb("#6db9c2")
    for sc, seed, col, k, lo, hi in ((.5, 70, "#3f8f9f", .8, .5, .7), (.24, 71, "#b9e6e6", .85, .5, .66), (.15, 72, "#ffffff", .9, .6, .74)):
        Q = np.stack([np.cos(sw), np.sin(sw), 0 * a], -1)
        n = noise(Q + np.stack([0 * a, 0 * a, .55 * np.cos(b)], -1) * sc * 2, sc, seed) * .5 + noise(Q + np.stack([0 * a, 0 * a, .55 * np.sin(b)], -1) * sc * 2, sc, seed + 5) * .5
        mix(C, col, step(lo, hi, n) * k)
    T[:, 0:JET[1] + 2 * PAD] = C
    # Splash: white where the jet hits, foam rings, a light uneven edge.
    cx, cy, rr = SPL
    y, x = np.mgrid[-rr - PAD:rr + PAD, -rr - PAD:rr + PAD] + .5
    d, a = np.hypot(x, y) / rr, np.arctan2(y, x)
    P = np.stack([x, y, 0 * x], -1) / rr * .37
    n2, n3 = noise(P, .07, 80), noise(P, .03, 81)
    C = np.ones(P.shape) * rgb("#5fa5a9")
    mix(C, "#3f8a92", step(.5, .7, n2) * .7)
    ray = .5 + .5 * np.cos(a * 13 + 4 * n2)
    mix(C, "#c9ece9", step(.55, .9, ray) * step(.85, .3, d) * .7)
    mix(C, "#f2fbf9", np.exp(-((d - .62 - .16 * (n2 - .5)) / .045) ** 2) * .85)
    mix(C, "#ffffff", step(.44, .26, d + .3 * (n3 - .5)))
    mix(C, "#e6f6f3", step(.80, .9, d + .16 * (n3 - .5)) * .8)
    mix(C, "#ffffff", step(.74, .82, n3) * .8)
    T[cy - rr - PAD:cy + rr + PAD, cx - rr - PAD:cx + rr + PAD] = C
    save("fountain_water.png", T)


# ================================================================ BUILD
def material(name, glow):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .9
    b.inputs["Specular IOR Level"].default_value = 0
    i = t.nodes.new("ShaderNodeTexImage")
    i.image = bpy.data.images.load(os.path.join(HERE, name + ".png"))
    t.links.new(i.outputs[0], b.inputs["Base Color"])
    if glow:
        g = t.nodes.new("ShaderNodeTexImage")
        g.image = bpy.data.images.load(os.path.join(HERE, name + "_glow.png"))
        mul = t.nodes.new("ShaderNodeVectorMath")
        mul.operation = "MULTIPLY"
        t.links.new(i.outputs[0], mul.inputs[0])
        t.links.new(g.outputs[0], mul.inputs[1])
        t.links.new(mul.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = .5
    return mat


def picture():
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 16
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .75
    s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.collection.objects.link(cam)
    s.collection.objects.link(sun)
    s.camera = cam
    sun.data.energy, sun.data.angle = 1.2, .2
    sun.rotation_euler = V((.35, .45, -1)).to_track_quat("-Z", "Y").to_euler()
    N = 1000
    s.render.resolution_x = s.render.resolution_y = N
    out = []
    file = os.path.join(HERE, "sheet.png")
    for el, az, persp in ((50, 0, True), (0, 0, False), (0, 90, False), (90, 0, False)):
        e, a = rad(el), rad(az)
        d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.data.type = "PERSP" if persp else "ORTHO"
        cam.data.angle, cam.data.ortho_scale = rad(42), 8.4
        cam.location = V((0, 0, 1.7 if persp else 2.2)) + d * (12 if persp else 30)
        cam.rotation_euler = (0, 0, 0) if el == 90 else (-d).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = file
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(file, check_existing=False)
        im.colorspace_settings.name = "Non-Color"
        p = np.array(im.pixels[:]).reshape(N, N, 4)[::-1]
        bpy.data.images.remove(im)
        out.append(p[..., :3] * p[..., 3:] + np.array([.30, .34, .36]) * (1 - p[..., 3:]))
    save("sheet.png", np.concatenate([np.concatenate(out[:2], 1), np.concatenate(out[2:], 1)], 0))
    print("SHEET", file)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    painters = {'ball': ball_texture, 'basin': basin_texture, 'water': water_texture}
    only = [k for k in painters if k in sys.argv]
    for k, f in painters.items():
        if 'nopaint' not in sys.argv and (k in only or not only):
            f()
    if only:
        return
    total = [0, 0]
    lods = []
    for name, f, w, h, glow in (("fountain_ball", ball, BW, BH, True), ("fountain_basin", basin, 1024, 1024, True), ("fountain_water", water, 512, 512, False)):
        mat = material(name, glow)
        for far in (0, 1):
            ob = f(far).make(name + ("_lod2" if far else ""), w, h, mat, 180 if name != "fountain_basin" else 50)
            total[far] += len(ob.data.polygons)
            p = np.array([v.co[:] for v in ob.data.vertices])
            print("CHECK", ob.name, len(ob.data.polygons), "triangles, size", np.ptp(p, 0).round(2), "top", p[:, 2].max().round(2))
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
                                     object_types={"MESH"}, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
            if far:
                lods.append(ob)
    print("TOTAL", total, "of 2800 and 380")
    assert total[0] <= 2800 and total[1] <= 380
    for ob in lods:
        ob.hide_render = True
        ob.hide_set(True)
    for i in bpy.data.images:
        i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "welcome_fountain.blend"), compress=True)
    if "nosheet" not in sys.argv:
        picture()


main()
