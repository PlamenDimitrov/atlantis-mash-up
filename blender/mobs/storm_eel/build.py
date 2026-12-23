"""Storm Eel: a long dark eel with a wavy back fin and lightning along its sides."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

SPINE = blend([(-84, "head"), (-64, "body"), (-38, "body"), (-16, "tail_01"), (9, "tail_02"), (33, "tail_03"), (56, "tail_04"), (76, "tail_05"), (96, "tail_06")])
HEAD = [(-121, 28, 28, 0, 28, 0), (-119.5, 32, 25.5, 6.5, 28.5, 6), (-115, 36.5, 24.5, 11, 29, 10), (-107, 41, 23, 14.5, 30, 13), (-97, 46, 21.5, 18, 30, 16), (-88, 49, 20, 19.5, 30, 17)]
BODY = [(-86, 49.5, 8, 20, 29), (-74, 52, 6, 21, 29), (-58, 55, 4, 22.5, 29), (-40, 56, 2, 23.5, 28), (-20, 53, -2, 23, 25), (0, 46, -6, 21.5, 20), (20, 38, -8, 19.5, 15), (40, 31, -7, 16.5, 12),
        (58, 29, -2, 13.5, 13), (75, 32, 6, 10, 19), (91, 37, 16, 6.5, 26.5), (106, 39, 25, 2.5, 32)]
JAW = [(-117, 12, 12, 0), (-115.5, 14, 9, 6), (-110, 14, 6, 10.5), (-102, 15, 4.5, 14.5), (-93, 17, 4, 17.5), (-85, 19, 5.5, 18), (-74, 18, 9, 13)]
EYE = np.array((14.6, -104.5, 36.5))
BOLTS = [[(9, -92, 46, 1.8), (13, -84, 58, 1.5), (9, -86, 62, 1.3), (17, -75, 75, 0)], [(8, -48, 54, 1.8), (13, -40, 66, 1.5), (8, -39, 71, 1.3), (12, -22, 88, 0)],
         [(9, 6, 41, 1.6), (15, 14, 51, 1.3), (11, 17, 55, 1.1), (15, 32, 67, 0)]]


def ridge(y):
    return float(np.interp(y, [r[0] for r in HEAD + BODY], [r[1] for r in HEAD + BODY]))


def belly(y):
    return float(np.interp(y, [r[0] for r in HEAD + BODY], [r[2] for r in HEAD + BODY]))


def shape(m, far):
    ang = [0, .33, .67, 1] if far else [0, .12, .25, .38, .5, .62, .75, .88, 1]
    head = [HEAD[i] for i in (0, 2, 5)] if far else HEAD
    body = [BODY[i] for i in (0, 3, 5, 7, 9, 11)] if far else BODY
    m.loft("body", head + body, ang, SPINE, s_range=(-121, 106), size=(300, 85))
    jaw = [JAW[i] for i in (0, 2, 4, 6)] if far else JAW
    m.loft("jaw", [(y, t, b, w, t, 0, .85) for y, t, b, w in jaw], [.5, .75, 1] if far else [.5, .62, .8, 1], on("jaw"), group="jaw", s_range=(-117, -74), size=(55, 28))
    top = [(HEAD[i][0], HEAD[i][5], HEAD[i][2]) for i in ((0, 2, 5) if far else range(6))]
    top.append((-86.2, 11, 11))
    m.island("mouth", 20, 30)
    m.grid("mouth", [[(x * k, y, z + (1 - k) * 2) for k in (1, 0)] for y, x, z in top], [[(j, i / (len(top) - 1)) for j in range(2)] for i in range(len(top))],
           on("head"), lambda c: (0, -1, -1), mirror=True, group="palate")
    m.grid("mouth", [[(w * k, y, t - (1 - k) * 3) for k in (1, 0)] for y, t, b, w in jaw], [[(j, i / (len(jaw) - 1)) for j in range(2)] for i in range(len(jaw))],
           on("jaw"), lambda c: (0, 0, 1), mirror=True, group="tongue")
    if not far:
        for rows, xi, zi, bone, s in ((HEAD, 5, 2, "head", -1), (JAW[:-1], 3, 1, "jaw", 1)):
            edge = np.array([(r[xi], r[0], r[zi]) for r in rows])
            for at, h in zip((1.0, 1.75, 2.4, 3.0, 3.6, 4.2), (7, 4.5, 5, 4.5, 4, 3.5)):
                i = int(at)
                p = edge[i] + (edge[i + 1] - edge[i]) * (at - i)
                p = p * (.93, 1, 1) + (0, 1, -s)
                m.cone("tooth", p, p + (0, -.5, s * (h + 1)), 1.7, on(bone), n=3, size=(4, 7))
        for b in BOLTS:
            y = b[0][1]
            m.tube("bolt", b, 3, lambda p, *_, y=y: SPINE((0, y, 0)), up=(1, 0, 0), mirror=True, size=(6, 40))
    m.dome("eye", EYE, (.8, -.4, .45), 5, 2.2, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(12, 12), rows=HEAD + BODY)

    def spine(p, *_):
        return SPINE(p)
    # The long back fin, one spike for every pair of columns.
    ys = np.linspace(-80, 100, 23)
    high = np.interp(ys, [-80, -58, -40, 0, 40, 75, 100], [7, 21, 22, 15, 14, 17, 13]) * np.where(np.arange(23) % 2, 1, .62)
    root = [(0, y, ridge(y) - 1.5) for y in ys]
    tip = [(0, y + 7, ridge(y) + h) for y, h in zip(ys, high)]
    rows = (0, 1) if far else (0, .5, 1)
    m.fin("back", root, tip, spine, 3, rows, size=(215, 26), pick=[0, 3, 7, 11, 15, 19, 22] if far else None)
    ys = np.linspace(46, 100, 9)
    high = np.interp(ys, [46, 62, 85, 100], [4, 13, 13, 9]) * np.where(np.arange(9) % 2, 1, .65)
    m.fin("under", [(0, y, belly(y) + 1.5) for y in ys], [(0, y + 6, belly(y) - h) for y, h in zip(ys, high)], spine, 2.5, rows, size=(60, 20), pick=[0, 3, 8] if far else None)
    m.fin("tail", [(0, 102, z) for z in (39, 36.5, 34, 31.5, 29, 26, 24)], [(0, y, z) for y, z in ((125, 57), (119, 46), (116, 39), (112, 31), (115, 23), (118, 15), (124, 4))],
          spine, 2.5, rows, size=(40, 24), pick=[0, 3, 6] if far else None)
    root = [(19, y, z) for y, z in ((-54, 19), (-57, 17), (-60, 14.5), (-63, 12), (-66, 10))]
    tip = [(45, -30, 6), (43, -37, 1), (43, -40, -4), (38, -47, -5), (34, -52, -9)]
    m.fin("side", root, tip, lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), 2.5, rows, mirror=True, size=(24, 34), pick=[0, 2, 4] if far else None)


def lightning(seed, start, end, wander, steps, forks):
    """One jagged line along the side, in (length, distance from the back's middle), and its short branches."""
    r = np.random.RandomState(seed)
    y = np.linspace(start, end, steps)
    a = 21 + 9 * np.sin(np.linspace(0, 7, steps) + seed) + r.uniform(-wander, wander, steps)
    main = np.c_[y, a]
    out = [(main, 1.)]
    for i in r.choice(np.arange(1, steps - 2), forks, replace=False):
        s = r.choice((-1, 1))
        p, b = main[i], []
        for _ in range(4):
            b.append(p)
            p = p + (r.uniform(2, 8), s * r.uniform(3, 7))
        out.append((np.array(b), .6))
    return out


STORM = lightning(3, -92, 96, 5, 30, 12) + [(p + (4, 13), .5) for p, _ in lightning(8, -62, 40, 4, 15, 3)]
DARK, SLATE, HAZE, ELECTRIC, WHITE = "#1d2838", "#33465e", "#5f7d9c", "#3fa9f5", "#dff6ff"


def paint(part, q):
    if part in ("body", "jaw"):
        n = noise(q.P, 12, 1) * .6 + noise(q.P, 4, 2) * .4
        q.base(SLATE)
        mid = np.interp(q.y, [r[0] for r in BODY], [(r[1] + r[2]) / 2 for r in BODY])
        q.mix(DARK, step(.35, .75, n) * .75)
        q.mix(HAZE, .55 * step(4, -16, q.z - mid))
        q.mix(HAZE, .35 * step(.62, .8, noise(q.P, 6, 5)))
        yz = np.c_[q.y, q.z]
        if part == "body":
            for i in range(5):                                          # gill slits
                y = -80 + i * 4.6
                d, at = line(yz, [(y, 40 - i), (y + 3, 32), (y + 2, 22), (y - 2, 14)])
                w = .9 * np.sin(np.pi * np.clip(at, .02, .98)) + .1
                q.mix("#0c121c", .9 * step(w + .4, w - .2, d))
                q.mix("#7f9dbb", .5 * step(1.2, .3, np.abs(d - 1.7)) * (q.y > y + 1.5) * step(0, .3, at) * step(1, .7, at))
            r = np.linalg.norm(q.P - EYE, axis=1)
            q.mix("#0c121c", .8 * step(8.5, 5, r))
            d, _ = line(yz, [(-114, 35), (-106, 41.5), (-97, 43)])
            q.mix("#7f9dbb", .8 * step(1.8, .9, d) * (q.x > 4))
            q.mix("#0c121c", step(1.1, .6, np.hypot(q.y + 117, q.x - 4)) * (q.z > 30))
            lip = np.interp(q.y, [r[0] for r in HEAD], [r[2] for r in HEAD])
            q.mix("#8fa9c0", .6 * step(2.6, 1.6, q.z - lip) * (q.y < -87.5))
            q.mix("#0c121c", step(1.1, .5, q.z - lip) * (q.y < -87.5))
            q.mix("#2a0d1a", step(-87.9, -87.3, q.y) * step(-84.5, -85.9, q.y) * step(23, 20.5, q.z))
        else:
            top = np.interp(q.y, [r[0] for r in JAW], [r[1] for r in JAW])
            q.mix("#8fa9c0", .6 * step(2.8, 1.6, top - q.z))
            q.mix("#0c121c", step(1.1, .5, top - q.z))
        q.light(.72, 1.15)
        if part == "body":
            ya = np.c_[q.y, q.A]
            for pts, k in STORM:
                d, at = line(ya, pts)
                w = k * (1.15 if k == 1 else 1.1 * (1 - .8 * at))
                q.mix("#2368b8", .7 * step(6 * k, 0, d))
                q.mix(ELECTRIC, step(w + .9, w, d))
                q.mix(WHITE, step(w * .7 + .2, w * .4, d))
                q.G = np.maximum(q.G, np.maximum(step(w + .9, w * .6, d), .35 * step(5 * k, 0, d)))
    elif part == "mouth":
        q.base("#8a3440")
        q.mix("#2a0d1a", step(.3, .95, q.T))
    elif part == "tooth":
        q.base("#eef3ee")
        q.mix("#8b98a0", step(.35, 0, q.T))
    elif part == "bolt":
        q.base("#5cbcff")
        q.mix(WHITE, .7 * step(.3, .05, np.abs(q.S - .5)))
        q.G[:] = .7
    elif part == "eye":
        r = np.hypot(q.S - .5, q.T - .5)
        q.base("#0c121c")
        q.mix("#58c4ff", step(.42, .38, r))
        q.mix("#ffffff", step(.33, .2, r))
        q.G[:] = step(.44, .36, r)
        k = step(-.12, -.17, q.T - .5 + .35 * (q.S - .5))
        q.mix("#24344a", k)
        q.G *= 1 - k
    else:
        n = {"back": 22, "under": 8, "tail": 7, "side": 5}[part]
        q.base("#2f6ea6")
        q.mix("#8fd6ff", .85 * step(.25, .95, q.T))
        q.rays(n, "#1c3f69", .75, .2)
        q.mix(SLATE, step(.28, .02, q.T))
        edge = step(.88, .97, q.T)
        q.mix("#c8f0ff", edge)
        q.G[:] = .35 * edge + .12 * step(.4, .9, q.T)


JOINTS = dict(body=(0, -50, 29, 22), head=(0, -76, 29, 40), jaw=(0, -84, 18, 28), tail_01=(0, -28, 26, 24), tail_02=(0, -4, 20, 24), tail_03=(0, 20, 15, 22), tail_04=(0, 44, 12, 20),
              tail_05=(0, 66, 16, 20), tail_06=(0, 86, 25, 20), fin_l=(19, -60, 13, 22))
build("storm_eel", "eel", shape, paint, JOINTS, 240,
      pose=[("jaw", "X", 16), ("head", "Z", 14), ("tail_01", "Z", -14), ("tail_02", "Z", -14), ("tail_03", "Z", 14), ("tail_04", "Z", 26), ("tail_05", "Z", 26), ("tail_06", "Z", 20),
            ("fin_l", "Y", -25), ("fin_r", "Y", 25)])
