"""Abyss Angler: mostly mouth, with a glowing lamp on a stalk."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1050, 720, .29)
H = P.head((866, 527, 527, 0, 0), (870, 512, 538, 38, 35), (885, 498, 545, 65, 61), (905, 487, 560, 85, 80), (930, 475, 583, 101, 94), (952, 467, 614, 111, 100), (968, 462, 648, 116, 102))
B = P.body((972, 461, 713, 117), (1015, 458, 715, 121), (1065, 466, 708, 117), (1112, 484, 690, 104), (1160, 507, 655, 80), (1200, 527, 619, 54), (1240, 541, 590, 30), (1277, 548, 580, 13))
J = P.jaw((834, 657, 657, 0), (838, 645, 676, 42), (856, 640, 691, 70), (882, 640, 700, 92), (912, 643, 707, 107), (945, 648, 711, 116), (972, 652, 714, 118), (1015, 646, 712, 104))
EYE = (0, *P(930, 522))
SPINE, JOINTS = fish_rig(P(834, 0)[0], H[-1][0], P(1010, 0)[0], [P(x, 0)[0] for x in (1105, 1160, 1215, 1268, 1380)], lambda y: P(0, 568)[1], (*P(970, 652), 38), (*P.at(116, 1052, 560), 18),
                         (*P(1070, 466), 18), (*P(944, 470), 22))
LURE = [(0, *P(x, y), r * P.k) for x, y, r in ((948, 480, 11), (938, 446, 8), (918, 416, 6.5), (890, 400, 5.5), (862, 400, 5), (838, 416, 4.8), (822, 440, 4.6), (816, 456, 5))]
LAMP = [(0, *P(x, y), r * P.k) for x, y, r in ((818, 448, 5), (813, 464, 13), (808, 484, 20), (804, 504, 15), (802, 520, 0))]


def shape(m, far):
    fish(m, far, H, B, J, SPINE, teeth=((8, 11, 7), (8, 14.5, 7)), r=1.9, density=1.05, gum=1)
    m.dome("eye", EYE, (.75, -.55, .4), 6.8, 3.4, on("head"), n=5 if far else 12, rings=(0, 1) if far else (0, .6, 1), size=(20, 20), rows=H + B)
    m.tube("stalk", LURE[::3] + LURE[-1:] if far else LURE, 3 if far else 5, lambda p, s, t: rooted({"head": 1}, "lure", t, .3), up=(1, 0, 0), size=(10, 50))
    m.tube("lamp", LAMP[::2] if far else LAMP, 4 if far else 8, on("lure"), up=(1, 0, 0), size=(26, 24))
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    fins(m, far, "back", P.flat((1000, 464), (1080, 472), (1172, 516)), P.flat((1020, 425), (1040, 394), (1052, 416), (1082, 400), (1090, 424), (1114, 414), (1120, 442), (1142, 434), (1150, 466), (1168, 470), (1178, 506)), top,
         size=(52, 22), pick=[0, 3, 10])
    fins(m, far, "small", P.flat((1172, 516), (1240, 544)), P.flat((1188, 480), (1212, 465), (1222, 480), (1244, 478), (1240, 498), (1250, 510), (1246, 532)), SPINE)
    fins(m, far, "small", P.flat((1168, 646), (1228, 604)), P.flat((1196, 648), (1222, 642), (1246, 652), (1240, 634), (1250, 622), (1240, 606)), SPINE)
    fins(m, far, "tail", P.flat((1270, 549), (1274, 564), (1270, 580)), P.flat((1344, 485), (1346, 508), (1382, 516), (1366, 536), (1390, 560), (1366, 576), (1380, 602), (1346, 606), (1342, 630)), SPINE, size=(40, 30))
    fins(m, far, "side", P.side((116, 1052, 536), (112, 1056, 584)), P.side((160, 1108, 508), (168, 1138, 526), (162, 1136, 544), (170, 1152, 564), (160, 1138, 578), (162, 1140, 602), (148, 1108, 604)),
         lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), mirror=True, size=(28, 26))
    if not far:
        fins(m, far, "low", P.side((40, 1108, 690), (36, 1158, 656)), P.side((58, 1138, 690), (64, 1168, 698), (60, 1182, 688), (54, 1184, 664)), SPINE, mirror=True)
        for x, z, r in ((1000, 478, 7), (1010, 505, 6)):
            y, h = P(x, z)
            a = np.array((surface(B, y, h) - 1, y, h))
            m.cone("horn", a, a + (3.5, 5, 7), r * P.k, SPINE_AT(a), n=4, size=(8, 12))


def SPINE_AT(a):
    return lambda *_: SPINE(a)


SLATE, DARK, HAZE, INK, CYAN, WHITE, FIN = "#3a4158", "#20243a", "#67718c", "#0d0f1a", "#52c8ee", "#e4fbff", "#5fa6bd"


def paint(part, q):
    if part in ("body", "jaw"):
        n = noise(q.P, 10, 1) * .6 + noise(q.P, 3.5, 2) * .4
        q.base(SLATE)
        q.mix(DARK, .85 * step(.5, .3, n))
        q.mix(HAZE, .55 * step(.56, .72, n))
        yz = np.c_[q.y, q.z]
        if part == "body":
            d, who = cells(np.c_[q.y, q.A], 6.5, 4)
            q.mix("#4fd0b4", .85 * step(1.3 * who + .1, 1.3 * who - .4, d) * (who > .55) * step(0, 8, q.y) * step(.45, .6, noise(q.P, 16, 9)))
            for pts, wide in ((((985, 480), (1010, 540), (1022, 610), (1005, 690)), 1.3), (((965, 500), (985, 560), (992, 630), (980, 700)), .9), (((1030, 500), (1048, 560), (1040, 640)), .8)):
                g = [P(*i) for i in pts]                                # folds of the cheek
                stroke(q, yz, g, wide, INK, .85)
                stroke(q, yz - (1.8, 0), g, .7, HAZE, .7)
            r = np.linalg.norm((q.P - (surface(H + B, EYE[1], EYE[2]), EYE[1], EYE[2])), axis=1)
            q.mix(HAZE, .8 * step(12.5, 10.5, r))
            q.mix(INK, .9 * step(10, 8, r))
            q.mix("#2f7f9e", .5 * step(20, 9, r) * (r > 10))
        lips(q, part, H, B, J, "#7d7c92", INK, "#1c070d", 3.4)
        q.light(.7, 1.18)
    elif part == "mouth":
        q.base("#5e2331")
        q.mix("#16050a", step(.25, .85, q.T))
    elif part == "tooth":
        ivory(q, "#f2e6cd", "#9d7a55")
    elif part == "eye":
        r = np.hypot(q.S - .5, q.T - .5)
        q.base(INK)
        q.mix(CYAN, step(.43, .39, r))
        q.mix(WHITE, step(.27, .12, r))
        q.G[:] = step(.45, .38, r)
        lid(q, DARK, .25, .16)
    elif part == "lamp":
        q.base(CYAN)
        q.mix(WHITE, .9 * step(.75, .3, np.abs(q.T - .55) * 2))
        q.mix(SLATE, step(.12, .04, q.T))
        q.G[:] = step(.06, .2, q.T)
    elif part in ("stalk", "horn"):
        q.base(SLATE)
        q.mix(HAZE, .5 * step(.4, .1, np.abs(q.S - .5)))
        q.mix(INK, .5 * step(.12, .03, np.abs((q.T * 11) % 1 - .5)))
    else:
        web(q, {"back": 10, "tail": 8, "side": 6, "small": 6, "low": 3}[part], FIN, "#8fd4e4", DARK, "#c4f1f8", SLATE)


# The size is nose to tail without the lamp, which hangs in front of the nose.
build("abyss_angler", "fish", shape, paint, JOINTS, 171, pose=[("jaw", "X", 14), ("lure", "X", -14)] + SWIM)
