"""Reef Piranha: a high, egg-shaped fish, teal above and red below, with a big toothed mouth."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

SPINE = blend([(-34, "head"), (-16, "body"), (8, "body"), (22, "tail_01"), (33, "tail_02"), (42, "tail_03"), (50, "tail_fin")])
# y, top, bottom, half width, height of the widest place, half width of the lip
HEAD = [(-63, 31, 31, 0, 31, 0), (-61.5, 35.5, 28.5, 8, 31, 7), (-58.5, 40, 27.5, 14, 32, 13), (-53, 45.5, 25.5, 19, 32, 18), (-46, 51, 21.5, 23, 31, 21.5),
        (-38, 55.5, 15.5, 25.5, 29, 23)]
BODY = [(-36, 56.5, 4, 26, 28), (-25, 60, .5, 27.5, 28), (-10, 62, -1, 27, 28), (5, 60, 0, 24, 29), (18, 54, 4, 18.5, 29), (30, 45, 12, 11.5, 29), (40, 37.5, 19.5, 6, 28.5),
        (48, 36, 21.5, 2.5, 28.5)]
JAW = [(-66, 11, 11, 0), (-64.5, 13, 6, 9), (-60, 12.5, 2.5, 15.5), (-52, 11.5, 0, 21), (-43, 12.5, -1, 24.5), (-35, 15.5, 1, 25), (-25, 15, 5, 19)]
EYE = np.array((22.6, -45.5, 36.5))


def shape(m, far):
    ang = [0, .25, .5, .75, 1] if far else [0, .09, .2, .32, .44, .56, .68, .8, .9, 1]
    head = [HEAD[i] for i in (0, 2, 5)] if far else HEAD
    body = [BODY[i] for i in (0, 2, 4, 7)] if far else BODY
    m.loft("body", head + body, ang, SPINE, s_range=(-63, 48), size=(125, 78))
    jaw = [JAW[i] for i in (0, 2, 4, 6)] if far else JAW
    rows = [(y, t, b, w, t, 0, .8) for y, t, b, w in jaw]
    m.loft("jaw", rows, [.5, .75, 1] if far else [.5, .6, .72, .86, 1], on("jaw"), group="jaw", s_range=(-66, -25), size=(44, 30))
    # Inside of the mouth: palate and tongue side, dark.
    top = [(HEAD[i][0], HEAD[i][5], HEAD[i][2]) for i in ((0, 2, 5) if far else range(6))]
    top.append((-36.2, 16, 6))                                         # the back of the throat goes down behind the tongue
    m.island("mouth", 20, 20)
    m.grid("mouth", [[(x * k, y, z + (1 - k) * 3) for k in (1, .5, 0)] for y, x, z in top], [[(j / 2, i / (len(top) - 1)) for j in range(3)] for i in range(len(top))],
           on("head"), lambda c: (0, -1, -1), mirror=True, group="palate")
    m.grid("mouth", [[(w * k, y, t - (1 - k) * 4) for k in (1, .7, 0)] for y, t, b, w in jaw], [[(j / 2, i / (len(jaw) - 1)) for j in range(3)] for i in range(len(jaw))],
           on("jaw"), lambda c: (0, 0, 1), mirror=True, group="tongue")
    if not far:
        lip = np.array([(r[5], r[0], r[2]) for r in HEAD])
        low = np.array([(r[3], r[0], r[1]) for r in JAW[:-1]])
        for edge, bone, k, long in ((lip, "head", (.35, 1.2, 2.1, 3.0, 3.75, 4.45), (7, 9.5, 8.5, 9, 7, 5)), (low, "jaw", (.3, 1.0, 1.9, 2.75, 3.4, 4.1), (8, 11, 10.5, 9, 8, 6))):
            s = -1 if bone == "head" else 1
            for at, h in zip(k, long):
                i = int(at)
                p = edge[i] + (edge[i + 1] - edge[i]) * (at - i)
                p = p * (.93, 1, 1) + (0, 1.2, -s * 1.5)
                m.cone("tooth", p, p + (-p[0] * .05, -1.5, s * (h + 1.5)), 2.5, on(bone), size=(5, 10))
    eye(m, far)

    def spine(p, *_):
        return SPINE(p)
    root = [(0, y, z) for y, z in ((-27, 57), (-19, 58), (-14, 59), (-6, 60), (0, 59), (8, 57), (14, 54), (22, 50), (27, 45))]
    tip = [(0, y, z) for y, z in ((-25, 64), (-15, 76), (-8, 70), (-3, 81), (6, 73), (13, 76), (18, 65), (26, 64), (30, 47))]
    pick = [0, 3, 8] if far else None
    rows = (0, 1) if far else (0, .5, 1)
    m.fin("back", root, tip, lambda p, s, t: rooted(SPINE(p), "fin_top", t), 3, rows, pick=pick)
    root = [(0, 45, z) for z in (36, 34, 32, 29, 26, 24, 22)]
    tip = [(0, y, z) for y, z in ((67, 62), (61.5, 52), (58.5, 41), (55.5, 31), (58, 21), (61, 10), (66, 2))]
    m.fin("tail", root, tip, spine, 3, rows, pick=[0, 3, 6] if far else None)
    root = [(0, y, z) for y, z in ((12, 4), (18, 6), (24, 9), (30, 14), (34, 17))]
    tip = [(0, y, z) for y, z in ((20, -8), (24, -4), (29, -3), (34, 5), (38, 12))]
    m.fin("anal", root, tip, spine, 2.5, rows, pick=[0, 2, 4] if far else None)
    root = [(23, y, z) for y, z in ((-9, 15), (-12, 13), (-15, 11), (-18, 9), (-21, 7))]
    tip = [(x, y, z) for x, y, z in ((43, 15, 3), (41, 8, -3), (42, 7, -9), (37, 0, -9), (34, -5, -13))]
    m.fin("side", root, tip, lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), 2.5, rows, mirror=True, pick=[0, 2, 4] if far else None)


def eye(m, far):
    m.dome("eye", EYE, (.86, -.42, .3), 7.8, 3.4, on("head"), n=5 if far else 12, rings=(0, 1) if far else (0, .55, 1), size=(17, 17), rows=HEAD + BODY)


TEAL, DEEP, PALE, RED, WINE, SHINE = "#2f8788", "#1a4d58", "#5fb5ac", "#c9403a", "#7c2230", "#ee7a62"


def skin(q):
    """Teal above, red below, with a ragged border; the same for body, jaw and eyelids."""
    n = noise(q.P, 9, 1) * .6 + noise(q.P, 3.5, 2) * .4
    q.base(TEAL)
    q.mix(PALE, .55 * step(46, 62, q.z + 10 * n))
    edge = 23 + .10 * np.clip(q.y, 0, 60) - 5 * step(-20, -45, q.y)
    q.mix(RED, step(edge + 5, edge - 4, q.z + 9 * (n - .5)))
    q.mix(SHINE, .5 * step(15, 6, q.z) * step(0, 5, q.z) + .2 * step(.55, .8, n) * (q.z < 22))
    d, who = cells(np.c_[q.y, q.z], 9, 4)
    q.mix(WINE, .75 * step(2.6 * who + .7, 2.6 * who, d) * step(-22, -16, q.y) * (who > .35) * step(edge - 2, edge + 3, q.z) * step(52, 40, q.z))


def paint(part, q):
    if part in ("body", "jaw"):
        skin(q)
        if part == "body":
            s = scales(q.y, q.A, 6.5) * step(-20, -14, q.y) * step(46, 36, q.y)
            q.mix(DEEP, .33 * s * (q.z > 24))
            q.mix(WINE, .33 * s * (q.z <= 24))
            yz = np.c_[q.y, q.z]
            for pts, wide in (([(-20, 57), (-15, 44), (-14, 30), (-18, 17), (-26, 7)], 1.3), ([(-27, 50), (-24, 38), (-24, 27), (-29, 17)], .8)):
                d, at = line(yz, pts)                                   # gill cover
                w = wide * np.sin(np.pi * np.clip(at, .03, .97)) + .25
                q.mix(WINE if wide < 1 else "#5a1c2b", .9 * step(w + .4, w - .3, d))
                d, at = line(yz - (2.4, 0), pts)
                q.mix(PALE, .45 * step(1.1, .2, d) * (q.z > 25))
                q.mix(SHINE, .5 * step(1.1, .2, d) * (q.z <= 25))
            # Angry brow and the shadow round the eye.
            r = np.linalg.norm(q.P - EYE, axis=1)
            q.mix(DEEP, .75 * step(12, 8, r))
            d, at = line(yz, [(-58, 34), (-51, 42), (-42, 47.5), (-35, 48)])
            q.mix(PALE, .85 * step(2.0, 1.0, d) * (q.x > 6))
            d, at = line(yz - (0, -2.5), [(-58, 34), (-51, 42), (-42, 47.5), (-35, 48)])
            q.mix("#123c47", .85 * step(1.6, .7, d) * (q.x > 6))
            for y in (-59, -57.4):
                q.mix("#123c47", step(1.1, .6, np.hypot(q.y - y, q.x - 4)) * (q.z > 34))
            lip = np.interp(q.y, [r[0] for r in HEAD], [r[2] for r in HEAD])
            q.mix("#9e3a3d", .8 * step(3.2, 1.8, q.z - lip) * (q.y < -37))
            q.mix("#5d1722", step(1.2, .5, q.z - lip) * (q.y < -37))
            q.mix("#3a0c17", step(-37.9, -37.3, q.y) * step(-34.5, -35.9, q.y) * step(20, 16, q.z))      # throat
        else:
            top = np.interp(q.y, [r[0] for r in JAW], [r[1] for r in JAW])
            q.mix(SHINE, .55 * step(4.2, 2.5, top - q.z))
            q.mix("#5d1722", step(1.2, .5, top - q.z))
        q.light(.7, 1.12)
    elif part == "mouth":
        q.base("#6d1a28")
        q.mix("#2a0812", step(.35, .95, q.T))
        q.mix("#a83a44", .5 * step(.4, 0, q.S))
    elif part == "tooth":
        q.base("#f3ead0")
        q.mix("#b98f62", step(.35, 0, q.T))
        q.shade(.86 + .16 * np.cos(q.S * 2 * np.pi))
    elif part == "eye":
        x, y = q.S - .5, q.T - .5
        r = np.hypot(x, y)
        q.base("#2a0f16")
        q.mix("#e8622c", step(.41, .38, r))
        q.mix("#ffb43f", step(.33, .16, np.hypot(x, y - .05)))
        q.mix("#1a0a10", step(.17, .145, np.hypot(x * 1.15, y)))
        q.mix("#ffffff", step(.075, .055, np.hypot(x + .11, y + .1)))
        front = (q.y - EYE[1]) / 7.8
        lid = EYE[2] + 3.6 + 3.2 * front                                # the lid slopes down to the nose
        q.mix("#143f4a", step(lid - 1.5, lid - .9, q.z))
        k = step(lid - .5, lid + .1, q.z)
        c = q.C.copy()
        q.base("#2a7c80")
        q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    else:
        n = {"back": 8, "tail": 9, "anal": 5, "side": 5}[part]
        q.base("#c8463f")
        q.mix("#e8806a", .6 * step(.35, .85, q.T))
        q.rays(n, WINE, .7, .16)
        q.mix(TEAL if part in ("back", "tail") else RED, step(.3, .02, q.T))
        q.mix("#2b6f78", step(.90, .96, q.T))
        q.mix("#2b6f78", step(.05, .025, q.S) + (step(.95, .975, q.S) if part != "back" else 0))
        q.shade(.9 + .16 * q.T)


JOINTS = dict(body=(0, 0, 29, 25), head=(0, -25, 29, 30), jaw=(0, -34, 14, 26), tail_01=(0, 14, 29, 14), tail_02=(0, 28, 29, 9), tail_03=(0, 37, 29, 8), tail_fin=(0, 45, 29, 18),
              fin_l=(23, -15, 11, 18), fin_top=(0, -2, 58, 18), lure=(0, -45, 52, 10))
build("reef_piranha", "fish", shape, paint, JOINTS, 130,
      pose=[("jaw", "X", 20), ("head", "X", -8), ("tail_01", "Z", 16), ("tail_02", "Z", 18), ("tail_03", "Z", 18), ("tail_fin", "Z", 16), ("fin_l", "Y", -30), ("fin_r", "Y", 30)])
