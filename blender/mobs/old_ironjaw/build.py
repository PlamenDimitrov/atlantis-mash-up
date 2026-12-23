"""Old Ironjaw, the elite: an ancient fish in bone armour, with broken harpoons in its back and a bronze bell on its jaw."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1060, 300, .4457)
H = P.head((742, 164, 164, 0, 0), (746, 149, 177, 32, 29), (764, 130, 185, 57, 52), (788, 115, 197, 77, 69), (812, 103, 212, 92, 81), (832, 96, 227, 101, 88))
B = P.body((837, 94, 290, 103), (880, 80, 297, 113), (940, 72, 300, 118), (1010, 75, 299, 114), (1085, 87, 292, 102), (1160, 111, 276, 82), (1240, 139, 251, 56), (1300, 157, 232, 33), (1342, 168, 219, 15), (1356, 173, 213, 7))
J = P.jaw((737, 246, 246, 0), (742, 237, 256, 32), (762, 235, 270, 55), (788, 235, 279, 76), (812, 234, 285, 92), (836, 232, 289, 104), (886, 226, 290, 94))
EYE = (0, *P(808, 163))
SPINE, JOINTS = fish_rig(P(737, 0)[0], H[-1][0], P(890, 0)[0], [P(x, 0)[0] for x in (1070, 1170, 1260, 1338, 1450)], lambda y: P(0, 192)[1], (*P(834, 232), 40), (*P.at(108, 985, 244), 52),
                         (*P(1010, 76), 30), (*P(800, 108), 14))
BANDS = [882, 936, 990, 1042, 1094, 1144, 1192, 1238, 1282, 1326]


def around(px, t, out):
    """A place on the body, pushed out from its middle."""
    y = P(px, 0)[0]
    p = np.array([np.interp(y, [r[0] for r in B], [section(r, t)[k] for r in B]) for k in range(3)])
    c = np.array((0, y, np.interp(y, [r[0] for r in B], [r[4] for r in B])))
    d = p - c
    return p + d / np.linalg.norm(d) * out


def harpoon(m, a, b, k):
    """A broken harpoon: shaft, and a barbed iron head at its free end."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    w = lambda *_: SPINE(a)
    m.tube("shaft", [(*(a - d * 6), 1.7), (*b, 1.5)], 5, w, up=(0, 1, .2), size=(12, 40))
    side = np.cross(d, (0, 1, 0))
    side = side / np.linalg.norm(side)
    m.tube("iron", [(*(b - d * 1), 1.8, 1), (*(b + d * 4), 5.4 * k, .3), (*(b + d * 20 * k), 0, .3)], 4, w, up=np.cross(d, side), size=(20, 22))
    for s in (1, -1):
        m.cone("iron", b + d * 5, b - d * 7 * k + side * s * 7.5 * k, 1.9, w, n=3, mirror=False)


def shape(m, far):
    fish(m, far, H, B, J, SPINE, teeth=((9, 13, 8), (9, 13.5, 8)), r=2.8, density=.62, gum=1.2)
    m.dome("eye", EYE, (.88, -.35, .3), 7.4, 3, on("head"), n=5 if far else 12, rings=(0, 1) if far else (0, .6, 1), size=(16, 16), rows=H + B)
    # Overlapping bone plates down the back.
    m.island("plate", 42, 44)
    if far:
        T = [0, .3, .52]
        for a, b in ((882, 1090), (1090, 1326)):
            m.grid("plate", [[around(a, t, 2) for t in T], [around(b, t, 7) for t in T]], [[(t / .52, 0) for t in T], [(t / .52, 1) for t in T]], lambda p, *_: SPINE(p), lambda c: (c[0], 0, c[2] - 50), mirror=True)
    else:
        T = [0, .13, .26, .39, .52]
        for i, (a, b) in enumerate(zip(BANDS, BANDS[1:])):
            k = 1 - .055 * i
            edge = [0, 7, 1, 8, -4]
            rows = [[around(a - 4, t, 1.5) for t in T], [around(b + 6 + e * k, t, 8.5 * k) for t, e in zip(T, edge)], [around(b + 3 + e * k, t, -1) for t, e in zip(T, edge)]]
            rows[0][-1], rows[1][-1] = around(a + 2, .5, -1), around(b - 2, .535, 1.5)
            m.grid("plate", rows, [[(t / .52, v) for t in T] for v in (0, .9, 1)], lambda p, *_: SPINE(p), lambda c: (c[0], .6, c[2] - 50), mirror=True)
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    fins(m, far, "back", P.flat((930, 78), (1010, 74), (1108, 98)), P.flat((965, 36), (1008, 0), (1014, 24), (1048, 32), (1052, 52), (1084, 60), (1086, 78), (1112, 92)), top, 5, size=(52, 24), pick=[0, 1, 7])
    fins(m, far, "small", P.flat((1190, 124), (1256, 148)), P.flat((1218, 112), (1248, 102), (1244, 122), (1264, 142)), SPINE, 4)
    fins(m, far, "small", P.flat((1168, 270), (1236, 250)), P.flat((1194, 298), (1246, 304), (1240, 270), (1250, 254)), SPINE, 4)
    fins(m, far, "tail", P.flat((1338, 167), (1350, 192), (1338, 218)), P.flat((1464, 62), (1444, 92), (1412, 134), (1398, 170), (1394, 200), (1412, 246), (1442, 308)), SPINE, 5, size=(60, 32))
    fins(m, far, "side", P.side((108, 1012, 236), (106, 942, 250)), P.side((150, 1042, 262), (180, 1062, 304), (214, 1082, 364), (184, 1044, 348), (152, 1010, 324), (124, 966, 292)),
         lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), 5, mirror=True, size=(28, 40))
    if not far:
        fins(m, far, "low", P.side((44, 1090, 288), (38, 1146, 278)), P.side((66, 1124, 318), (72, 1160, 320), (56, 1160, 296), (46, 1160, 282)), SPINE, 4, mirror=True)
        harpoon(m, around(1108, .17, 0), P.at(108, 1160, 36), 1)
        harpoon(m, around(1010, .09, 0), P.at(62, 1040, -18), .9)
        a = around(960, .22, 0)
        harpoon(m, a * (-1, 1, 1), P.at(-132, 975, 76), .8)
    # The bell, hung on a ring through the lower jaw.
    bell = [(0, *P(792, z), r * P.k) for z, r in ((280, 5), (292, 6), (296, 17), (306, 22), (326, 25), (342, 33), (352, 39), (354, 33), (344, 0))]
    m.tube("bell", [bell[i] for i in (0, 2, 4, 6, 8)] if far else bell, 5 if far else 12, on("jaw"), up=(0, -1, 0), size=(60, 44))
    if not far:
        m.tube("bell", [(0, *P(792, 344), 1.6), (0, *P(792, 358), 3.6), (0, *P(792, 366), 0)], 6, on("jaw"), up=(0, -1, 0))


BONE, SHADE, LIGHT, BROWN, INK, MOSS, SKIN, BRASS = "#ab987a", "#6f5d47", "#d9c9a6", "#453729", "#1e1814", "#6d7449", "#6b7770", "#b98a3c"


def bone(q, uv, seed=0, crack=20):
    n = noise(q.P, 16, seed) * .5 + noise(q.P, 6, seed + 1) * .3 + noise(q.P, 2.2, seed + 2) * .2
    q.base(BONE)
    q.mix(SHADE, .8 * step(.52, .32, n))
    q.mix(LIGHT, .75 * step(.52, .7, n))
    q.mix(BROWN, .45 * step(.15, .04, np.abs((uv[:, 0] * .16 + 2 * noise(q.P, 14, seed + 6)) % 1 - .5)) * step(.45, .65, noise(q.P, 9, seed + 7)))
    d, _ = cracks(uv, crack, seed)
    q.mix(INK, .7 * step(.65, .2, d) * step(.45, .65, noise(q.P, 18, seed + 5)))


def paint(part, q):
    if part in ("body", "jaw"):
        yz = np.c_[q.y, q.z]
        # Old grey skin with moss behind, bone over the whole head.
        n = noise(q.P, 12, 21) * .6 + noise(q.P, 4, 22) * .4
        bone(q, np.c_[q.y, q.A if part == "body" else q.z], 0, 26)
        head = q.C.copy()
        q.base(SKIN)
        q.mix(MOSS, .85 * step(.5, .68, n))
        q.mix("#3f4a4a", .7 * step(.48, .3, n))
        q.mix("#a9a58a", .6 * step(P(0, 255)[1], P(0, 292)[1], q.z))
        s = scales(q.y, q.A, 11)
        q.mix(INK, .35 * s)
        rim = [P(*i) for i in ((872, 78), (905, 100), (912, 140), (944, 172), (926, 214), (900, 248), (878, 272), (850, 294))]
        edge = np.interp(-q.z, [-b for _, b in rim], [a for a, _ in rim])
        k = step(.5, -.5, q.y - edge)[:, None]
        q.C[:] = q.C * (1 - k) + head * k
        q.mix(INK, .75 * step(5, 0, q.y - edge) * (q.y > edge))
        q.mix(LIGHT, .7 * step(3.4, 1.4, edge - q.y) * (q.y < edge))
        if part == "body":
            for pts, wide in ((((850, 96), (862, 130), (890, 142), (918, 136)), 1.8), (((862, 130), (876, 170), (870, 212), (838, 250)), 1.8), (((776, 124), (800, 138), (838, 134), (862, 130)), 1.4),
                              (((832, 168), (852, 178), (872, 174)), 1.2)):
                g = [P(*i) for i in pts]                                # seams between the bones of the skull
                stroke(q, yz, g, wide, INK, .95)
                stroke(q, yz - (1.6, 1.6), g, .9, LIGHT, .7)
            r = np.hypot(q.y - EYE[1], q.z - EYE[2])
            q.mix(BROWN, .9 * step(14, 9, r))
            q.mix(LIGHT, .6 * step(17, 15, r) * step(12.5, 14, r))
            stroke(q, yz, [P(*i) for i in ((764, 158), (792, 146), (822, 146))], 1.8, LIGHT, .9)
        lips(q, part, H, B, J, LIGHT, INK, "#1c0a0a", 5, .8)
        q.light(.68, 1.14)
    elif part == "plate":
        uv = np.c_[q.S * 60, q.T * 26]
        bone(q, uv, 9, 15)
        q.mix(BROWN, .75 * step(.3, 0, q.T))
        q.mix(LIGHT, .85 * step(.72, .84, q.T) * step(.92, .88, q.T))
        q.mix(INK, step(.90, .94, q.T))
        q.mix(BROWN, .7 * step(.9, 1, q.S))
        q.shade(1.12 - .34 * q.S)
    elif part == "mouth":
        q.base("#6b3230")
        q.mix("#190808", step(.25, .85, q.T))
    elif part == "tooth":
        ivory(q, "#efe3c4", "#8b6d47")
    elif part == "eye":
        round_eye(q, "#8d8a7c", "#e6e2d0", .14)
        lid(q, SHADE, .35, .2)
    elif part == "shaft":
        q.base("#7a5f43")
        q.mix("#4a3726", .7 * step(.4, .7, noise(np.c_[q.S * 10, q.T * 6], 1.2, 3)))
        q.mix("#b99a6d", .5 * step(.3, .05, np.abs(q.S - .5)))
    elif part == "iron":
        q.base("#8c8272")
        q.mix("#54493d", .8 * step(.55, .35, noise(q.P, 4, 3)))
        q.mix("#a45d34", .6 * step(.55, .7, noise(q.P, 5, 8)))
        q.mix("#ddd3bd", .6 * step(.7, 1, q.T))
    elif part == "bell":
        z = P(0, 354)[1]
        h = (q.z - z) / P.k
        q.base(BRASS)
        q.mix("#6b4a1e", .8 * step(.55, .32, noise(q.P, 5, 3)))
        q.mix("#5d8a70", .65 * step(.58, .72, noise(q.P, 6, 6)))
        q.mix("#f3cf7c", .8 * step(.35, .9, .5 * q.N[:, 0] - .75 * q.N[:, 1] + .3 * q.N[:, 2]))
        for a in (9, 16, 44):
            q.mix("#4c3212", .85 * step(1.7, .8, np.abs(h - a)))
        q.light(.75, 1.12)
        q.mix("#241606", step(-.3, -.8, q.N[:, 2]) * (h < 12))
    else:
        web(q, {"back": 8, "tail": 7, "side": 5, "small": 4, "low": 3}[part], BONE, LIGHT, BROWN, SHADE, SHADE, .75)
        q.mix(BROWN, .5 * step(.55, .72, noise(np.c_[q.S * 40, q.T * 30], 6, 3)))


build("old_ironjaw", "fish", shape, paint, JOINTS, 320, limits=(4000, 400), pose=[("jaw", "X", 16)] + SWIM)
