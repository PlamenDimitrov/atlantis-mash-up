"""Thornback Ray: a wide grey ray with thorns on its back and a glowing barbed tail."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1000, 760, .307)
# From the middle out to the wing tip: distance, front edge, back edge, height, half thickness (pixels of the picture).
SPAN = [(0, 736, 1205, 690, 66), (30, 738, 1200, 690, 64), (62, 752, 1184, 691, 55), (92, 792, 1160, 693, 42), (126, 842, 1138, 692, 30), (168, 890, 1120, 684, 21), (212, 938, 1106, 665, 14), (256, 990, 1096, 636, 8.5),
        (294, 1052, 1084, 598, 2)]
TOP = [0, .04, .12, .24, .38, .54, .70, .86, 1]
UNDER = [.86, .6, .32, .1, 0]


def station(x):
    return [float(np.interp(x, [s[0] for s in SPAN], [s[i] for s in SPAN])) for i in range(1, 5)]


def skin_at(x, c, side):
    """A place on the ray: x across, c from the front edge (0) to the back edge (1), side 1 above and -1 below."""
    a, b, z, t = station(x)
    f = math.sin(math.pi * min(1, c) ** .62) ** .75 if 0 < c < 1 else 0
    return P.at(x, a + (b - a) * c, z - side * t * f * (1 if side > 0 else .8))


def place(x, px, up=0):
    a, b, *_ = station(x)
    p = skin_at(x, (px - a) / (b - a), 1)
    return np.array((p[0], p[1], p[2] + up))


TAIL = [(1150, 688, 30, .8), (1200, 696, 24, .85), (1262, 701, 17, 1), (1325, 697, 12, 1), (1388, 682, 9, 1), (1438, 666, 6, 1), (1478, 650, 0, 1)]
YS = [P(x, 0)[0] for x in (1180, 1255, 1330, 1405, 1478)]
KEYS = blend([(P(1165, 0)[0], "body")] + [((a + b) / 2, f"tail_0{i}") for i, (a, b) in enumerate(zip(YS, YS[1:]), 1)])


def W(p, *_):
    x = p[0] / P.k
    if x > 80:
        k = [(80, "body"), (150, "wing_l_01"), (190, "wing_l_01"), (245, "wing_l_02"), (300, "wing_l_02")]
        for (a, m), (b, n) in zip(k, k[1:]):
            if x <= b:
                t = (x - a) / (b - a)
                return {m: 1.} if m == n else {m: 1 - t, n: t}
    h = max(0, min(1, (P(850, 0)[0] - p[1]) / (P(850, 0)[0] - P(790, 0)[0]))) * max(0, min(1, (110 - x) / 40))
    return {"head": h, "body": 1 - h}


def shape(m, far):
    span = [SPAN[i] for i in (0, 2, 4, 6, 8)] if far else SPAN
    top = [0, .24, .6, 1] if far else TOP
    under = [.5, 0] if far else UNDER
    rows, st = [], []
    for s in span:
        rows.append([skin_at(s[0], c, 1) for c in top] + [skin_at(s[0], c, -1) for c in under])
        st.append([(c * .5, s[0] / 294) for c in top] + [(1 - c * .5, s[0] / 294) for c in under])
    m.island("skin", 230, 100)
    zs = [(s[0] * P.k, P(0, s[3])[1]) for s in SPAN]
    m.grid("skin", rows, st, W, lambda c: (0, 0, c[2] - np.interp(c[0], [z[0] for z in zs], [z[1] for z in zs])), mirror=True, group="skin")
    t = [(0, *P(x, z), r * P.k, f) for x, z, r, f in TAIL]
    m.tube("tail", t[::3] if far else t, 4 if far else 7, lambda p, *_: KEYS(p), size=(40, 100))
    m.dome("eye", place(66, 806, -2.2), (.75, -.5, .5), 5.6, 3.6, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(16, 16))
    # The two horns beside the mouth.
    horn = [P.at(*p) + (r * P.k, .6) for *p, r in ((52, 792, 700, 25), (50, 752, 716, 20), (42, 724, 738, 13), (28, 712, 762, 0))]
    m.tube("horn", horn[::3] if far else horn, 3 if far else 6, on("head"), up=(1, 0, 0), mirror=True, size=(34, 34))
    if far:
        for x in (900, 990):
            a = place(0, x, -1)
            m.cone("thorn", a, a + (0, 5, 9), 3.4, W, n=3, mirror=False, size=(12, 14))
        return
    for x, h in ((836, 6), (886, 9), (960, 12), (1036, 9), (1092, 7)):
        a = place(0, x, -1.2)
        m.cone("thorn", a, a + (0, h * .55, h + 1), 1.6 + h * .24, lambda *_, a=a: W(a), n=5, mirror=False, size=(14, 16))
    for x, h in ((1140, 6), (1180, 5), (1222, 4.5), (1268, 3.5)):
        z = float(np.interp(x, [t[0] for t in TAIL], [t[1] - t[2] * t[3] for t in TAIL]))
        a = (0, *P(x, z + 5))
        m.cone("thorn", a, (0, a[1] + h * .5, a[2] + h + 1.5), 2.2, lambda *_, a=a: KEYS(a), n=4, mirror=False)
    for x, y, h in ((44, 870, 6), (58, 930, 7.5), (56, 1000, 6), (40, 1066, 5)):
        a = place(x, y, -1)
        m.cone("thorn", a, a + (1.5, h * .5, h + 1), 2.4, lambda *_, a=a: W(a), n=4)
    for x, s in ((1352, .8), (1386, 1), (1420, .85)):                   # poison barbs
        z = float(np.interp(x, [t[0] for t in TAIL], [t[1] for t in TAIL]))
        a = np.array((0, *P(x, z)))
        w = lambda *_, a=a: KEYS(a)
        m.cone("barb", a, a + (0, 7 * s, 13 * s), 1.9, w, n=4, mirror=False, size=(10, 18))
        m.cone("barb", a, a + (10 * s, 7 * s, -3 * s), 1.8, w, n=4)
    fins(m, far, "low", P.side((22, 1118, 712), (52, 1160, 704)), P.side((40, 1172, 742), (58, 1192, 742), (76, 1198, 728), (78, 1186, 712)), on("body"), 3, mirror=True)


GREY, DARK, SAND, PALE, INK, GLOW = "#6f6a68", "#3d3b3f", "#a39a8c", "#b9c2cc", "#1b1a1f", "#6ff0e6"


def paint(part, q):
    if part == "skin":
        xy = np.c_[q.x, q.y]
        n = noise(q.P, 13, 1) * .55 + noise(q.P, 5, 2) * .3 + noise(q.P, 1.7, 3) * .15
        below = q.S > .5
        q.base(GREY)
        q.mix(DARK, .8 * step(.52, .3, n))
        q.mix(SAND, .55 * step(.55, .72, n))
        q.mix(DARK, .55 * step(.09, .02, q.S) + .5 * step(.40, .48, q.S) * (q.S < .5))
        d, who = cells(xy, 9, 5)
        q.mix("#d9d2c0", .9 * step(1.5 * who + .1, 1.5 * who - .5, d) * (who > .6) * (q.x > 14))
        q.mix(INK, .4 * step(2.8, 1.8, d) * step(1.5 * who, 1.5 * who + .5, d) * (who > .6) * (q.x > 14))
        for a in (.28, .42, .56, .70):                                  # muscles of the wing
            q.mix(DARK, .45 * step(.012, .004, np.abs(q.S - a * .5 - .02 * np.sin(q.x * .06))) * step(22, 34, q.x) * step(84, 60, q.x))
        r = np.linalg.norm(q.P - place(66, 806, -2.2), axis=1)
        q.mix(SAND, .7 * step(12, 9, r))
        q.mix(INK, .8 * step(8.5, 6, r))
        q.light(.72, 1.16)
        q.mix(PALE, below * step(.5, .52, q.S) * step(1, .975, q.S))
        q.mix("#8b95a3", .6 * below * step(.4, .7, noise(q.P, 12, 6)))
        for i in range(4):                                              # gills below
            e = np.abs(q.y - P(890 + i * 26, 0)[0] - .2 * (q.x - 14))
            q.mix("#4b5260", .85 * step(.9, .4, e) * below * (q.x > 8) * (q.x < 19))
        m = np.hypot(q.x / 13.5, (q.S - .955) / .032)                   # the mouth, just under the front edge
        q.mix("#dfe4e8", .8 * step(1.35, 1.1, m) * below)
        q.mix("#2a1418", step(1.05, .9, m) * below)
    elif part == "tail":
        n = noise(q.P, 6, 2)
        q.base(GREY)
        q.mix(DARK, .8 * step(.55, .3, n))
        q.mix(SAND, .5 * step(.55, .75, n))
        q.mix(PALE, .6 * step(-.4, -.9, q.N[:, 2]))
        q.mix(DARK, .5 * step(.12, .03, np.abs((q.T * 16) % 1 - .5)))
        q.mix("#2f6f74", .6 * step(.62, .75, q.T))
        q.light(.72, 1.16)
    elif part == "horn":
        q.base(GREY)
        q.mix(PALE, .7 * step(.4, 1, q.T))
        q.mix(DARK, .5 * step(.5, .2, noise(q.P, 5, 4)))
        q.light(.72, 1.14)
    elif part == "thorn":
        q.base("#d8cdb4")
        q.mix(DARK, step(.45, .05, q.T))
        q.shade(.84 + .2 * np.cos((q.S - .5) * 2 * np.pi))
    elif part == "barb":
        q.base("#2f8f96")
        q.mix(GLOW, step(.1, .5, q.T))
        q.mix("#e8fffc", .8 * step(.6, 1, q.T))
        q.G[:] = .9 * step(.1, .5, q.T)
    elif part == "eye":
        round_eye(q, "#3c5a86", "#8fb4e0", .2)
        lid(q, DARK, .2, .18)
    else:
        web(q, 4, GREY, SAND, DARK, DARK, GREY, .5)


JOINTS = dict(body=(0, *P(960, 690), 30), head=(0, *P(850, 692), 34), wing_l_01=(*P.at(92, 985, 693), 30), wing_l_02=(*P.at(192, 1015, 675), 32),
              **{f"tail_0{i}": (0, a, float(np.interp(a, [P(t[0], 0)[0] for t in TAIL], [P(0, t[1])[1] for t in TAIL])), b - a) for i, (a, b) in enumerate(zip(YS, YS[1:]), 1)})
build("thornback_ray", "ray", shape, paint, JOINTS, 180, axis=0,
      pose=[("wing_l_01", "Y", 20), ("wing_l_02", "Y", 28), ("wing_r_01", "Y", -20), ("wing_r_02", "Y", -28), ("tail_01", "X", 14), ("tail_02", "Z", 18), ("tail_03", "Z", 22), ("tail_04", "Z", 24)])
