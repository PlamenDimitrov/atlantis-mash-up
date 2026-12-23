"""Hammerhead Crusher: a shark like carved stone, with a wide hammer for a head."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1080, 300, .292)
H = P.head((748, 196, 196, 0, 0), (752, 172, 232, 54, 48), (775, 150, 235, 78, 70), (802, 139, 238, 93, 84), (832, 131, 243, 101, 90))
B = P.body((836, 130, 286, 102), (880, 115, 295, 110), (940, 98, 299, 115), (1010, 90, 298, 113), (1085, 99, 291, 103), (1160, 121, 278, 82), (1240, 146, 254, 56), (1310, 166, 229, 34), (1370, 179, 213, 17),
           (1402, 186, 206, 7))
J = P.jaw((752, 252, 252, 0), (757, 247, 259, 42), (780, 248, 270, 68), (806, 250, 279, 87), (834, 250, 285, 100), (890, 246, 288, 92))
SPINE, JOINTS = fish_rig(P(680, 0)[0], H[-1][0], P(900, 0)[0], [P(x, 0)[0] for x in (1080, 1190, 1290, 1385, 1490)], lambda y: P(0, 196)[1], (*P(836, 250), 24), (*P.at(98, 990, 256), 36),
                         (*P(1055, 92), 24), (*P(760, 150), 8))
EYE = P.at(203, 753, 187)


def shape(m, far):
    fish(m, far, H, B, J, SPINE, teeth=((8, 5, 3.5), (8, 5, 3.5)), r=1.5, density=.95)
    bar = [P.at(x, y, z) + (r * P.k, f) for x, y, z, r, f in ((0, 752, 186, 74, .5), (55, 752, 185, 72, .46), (110, 752, 185, 60, .5), (148, 753, 186, 52, .62), (176, 753, 187, 60, .72), (196, 753, 187, 58, .68),
                                                              (206, 753, 187, 40, .7))]
    m.tube("hammer", [bar[i] for i in (0, 3, 6)] if far else bar, 4 if far else 12, on("head"), mirror=True, size=(110, 70), close=True)
    m.dome("eye", EYE, (1, -.15, .1), 5.4, 2.6, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(18, 18))
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    fins(m, far, "back", P.flat((992, 96), (1125, 114)), P.flat((1025, 58), (1064, 22), (1110, 2), (1101, 40), (1107, 62), (1106, 88), (1130, 110)), top, 4, size=(40, 28))
    fins(m, far, "small", P.flat((1242, 152), (1302, 168)), P.flat((1266, 138), (1286, 128), (1290, 146), (1308, 162)), SPINE, 3)
    fins(m, far, "small", P.flat((1160, 274), (1232, 254)), P.flat((1192, 288), (1228, 290), (1222, 270), (1240, 256)), SPINE, 3)
    fins(m, far, "tail", P.flat((1382, 184), (1394, 198), (1382, 212)), P.flat((1504, 44), (1488, 78), (1462, 116), (1430, 165), (1422, 200), (1440, 248), (1462, 306)), SPINE, 3.5, size=(60, 34))
    fins(m, far, "side", P.side((100, 1030, 244), (98, 952, 262)), P.side((168, 1068, 286), (206, 1086, 318), (226, 1096, 350), (196, 1050, 344), (170, 1022, 318), (136, 978, 298)),
         lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), 4, mirror=True, size=(28, 40))
    if not far:
        # Stone knobs: a row along each flank and three ridges behind the head.
        for x, z, r in ((952, 138, 15), (1034, 134, 21), (1088, 146, 17), (1160, 158, 13)):
            y, h = P(x, z)
            a = np.array((surface(B, y, h) - 1.5, y, h))
            m.cone("knob", a, a + np.array((22, 16, -16)) * (1, 1, -1) * P.k * (r / 15), r * P.k, lambda v, *_, a=a: SPINE(a), n=5, size=(16, 16))
        for x, z in ((838, 138), (890, 118), (946, 101)):
            a = (0, *P(x, z))
            m.cone("knob", a, (0, a[1] + 5.5, a[2] + 8.5), 5.5, lambda v, *_, a=a: SPINE(a), n=5, mirror=False)


STONE, DARK, SAND, PALE, INK = "#857b6d", "#544c45", "#b3a68f", "#cfc6b4", "#2a2523"


def stone(q, uv, seed=0):
    n = noise(q.P, 14, seed) * .5 + noise(q.P, 5, seed + 1) * .3 + noise(q.P, 1.8, seed + 2) * .2
    q.base(STONE)
    q.mix(DARK, .75 * step(.5, .3, n))
    q.mix(SAND, .7 * step(.55, .72, n))
    d, who = cracks(uv, 17, seed)
    q.mix(INK, .6 * step(.5, .15, d) * step(.35, .6, noise(q.P, 12, seed + 5)))
    q.mix(SAND, .4 * step(1.3, .6, d) * step(.5, .7, d) * step(.35, .6, noise(q.P, 12, seed + 5)))


def paint(part, q):
    if part in ("body", "jaw"):
        stone(q, np.c_[q.y, q.A])
        belly = np.interp(q.y, [P(x, 0)[0] for x in (750, 860, 1050, 1200, 1400)], [P(0, y)[1] for y in (222, 236, 244, 226, 204)])
        q.mix(PALE, .85 * step(1.5, -3, q.z - belly + 6 * (noise(q.P, 6, 7) - .5)))
        yz = np.c_[q.y, q.z]
        if part == "body":
            for i in range(5):                                          # gills
                x = 872 + i * 17
                g = [P(*j) for j in ((x, 180), (x + 9, 205), (x + 8, 232), (x - 4, 256))]
                stroke(q, yz, g, 1.25, INK, .95)
                stroke(q, yz - (1.6, 0), g, .5, SAND, .7)
            line_z = np.interp(q.y, [r[0] for r in B], [r[1] - (r[1] - r[4]) * .55 for r in B])
            for i in range(9):                                          # broken plates on the back
                e = q.y - P(850 + i * 56, 0)[0] - 3.2 * np.abs(((q.A / 13) % 1) - .5) * 2
                k = step(line_z - 1, line_z + 1, q.z) * (q.y > H[-1][0]) * (q.y < 78)
                q.mix(INK, .85 * step(1.0, .4, np.abs(e)) * k)
                q.mix(PALE, .5 * step(2.6, 1, e) * (e > .7) * k)
        lips(q, part, H, B, J, "#9b7d72", INK, "#2a0f14", 3)
        q.light(.7, 1.14)
    elif part == "hammer":
        stone(q, np.c_[q.x, q.y + q.z], 3)
        q.mix(PALE, .7 * step(-.1, -.7, q.N[:, 2]))
        q.mix(SAND, .7 * step(.35, .1, np.abs(q.N[:, 2])) * step(0, -.6, q.N[:, 1]))
        for x in (14, 27, 39):
            q.mix(INK, .8 * step(1.4, .5, np.hypot(q.x - x, q.z - EYE[2] + 6)) * (q.N[:, 1] < 0))
        c = np.array(EYE)
        r = np.linalg.norm((q.P - c) * (.4, 1, 1), axis=1)
        q.mix(INK, .8 * step(9, 5.4, r))
        q.light(.68, 1.16)
    elif part == "mouth":
        q.base("#8a4144")
        q.mix("#220a0d", step(.3, .9, q.T))
    elif part == "tooth":
        ivory(q)
    elif part == "eye":
        round_eye(q, "#4e7fc0", "#a9d2f2", .17)
    elif part == "knob":
        q.base("#c9ad7c")
        q.mix(DARK, .9 * step(.4, 0, q.T))
        q.mix(PALE, .6 * step(.6, 1, q.T))
        q.shade(.84 + .2 * np.cos((q.S - .5) * 2 * np.pi))
    else:
        web(q, {"back": 5, "tail": 7, "side": 5, "small": 3}[part], STONE, SAND, DARK, INK, STONE, .45)
        d, _ = cracks(np.c_[q.S * 40, q.T * 28], 11, 2)
        q.mix(INK, .6 * step(.5, .15, d) * step(.4, .7, noise(np.c_[q.S * 40, q.T * 28], 9, 4)))


build("hammerhead_crusher", "fish", shape, paint, JOINTS, 240, pose=[("jaw", "X", 18)] + SWIM)
