"""Razor Barracuda: a long silver fish with a flat pointed jaw and blade-like fins."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1060, 740, .247)
H = P.head((683, 653, 653, 0, 0), (688, 645, 657, 12, 11), (705, 637, 660, 22, 20), (740, 624, 665, 35, 32), (780, 611, 673, 47, 43), (815, 602, 688, 55, 50))
B = P.body((819, 600, 714, 57), (860, 590, 728, 64), (920, 581, 732, 70), (990, 579, 730, 71), (1070, 584, 724, 66), (1150, 597, 712, 55), (1240, 613, 695, 41), (1310, 626, 684, 27),
           (1360, 633, 680, 13), (1385, 636, 677, 5))
J = P.jaw((664, 687, 687, 0), (668, 682, 691, 12), (690, 684, 700, 25), (730, 688, 707, 37), (775, 690, 712, 48), (818, 692, 716, 57), (872, 690, 720, 52))
EYE = (0, *P(806, 640))
SPINE, JOINTS = fish_rig(P(664, 0)[0], H[-1][0], P(890, 0)[0], [P(x, 0)[0] for x in (1080, 1190, 1280, 1360, 1470)], lambda y: P(0, 656)[1], (*P(822, 690), 36), (*P.at(66, 945, 672), 20),
                         (*P(1020, 582), 16), (*P(760, 618), 8))


def shape(m, far):
    fish(m, far, H, B, J, SPINE, teeth=((8, 5.5, 4), (8, 6.5, 4)), r=1.35, density=1.05)
    m.dome("eye", EYE, (.9, -.3, .3), 4.6, 1.8, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(16, 16), rows=H + B)
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    fins(m, far, "back", P.flat((952, 584), (1108, 592)), P.flat((985, 545), (1028, 500), (1030, 526), (1046, 536), (1050, 552), (1066, 558), (1070, 572), (1090, 574), (1112, 590)), top)
    fins(m, far, "back2", P.flat((1160, 602), (1262, 620)), P.flat((1195, 562), (1244, 538), (1238, 568), (1246, 592), (1266, 612)), SPINE)
    fins(m, far, "back2", P.flat((1165, 706), (1252, 690)), P.flat((1200, 742), (1248, 768), (1240, 736), (1246, 715), (1262, 700)), SPINE)
    fins(m, far, "tail", P.flat((1370, 634), (1378, 656), (1370, 680)), P.flat((1478, 538), (1447, 585), (1424, 628), (1418, 656), (1426, 690), (1448, 728), (1475, 768)), SPINE, size=(44, 26))
    fins(m, far, "side", P.side((66, 928, 660), (66, 940, 690)), P.side((142, 1040, 626), (150, 1052, 632), (128, 1030, 662), (104, 1006, 692)), lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), mirror=True)
    if not far:
        fins(m, far, "low", P.side((38, 942, 722), (32, 992, 724)), P.side((74, 985, 772), (84, 1022, 790), (66, 1014, 760), (48, 1012, 732)), SPINE, mirror=True)


STEEL, BLUE, PALE, INK, WHITE = "#7f93a8", "#4a6079", "#cbd6de", "#1f2b3a", "#eef6fa"


def paint(part, q):
    if part in ("body", "jaw"):
        n = noise(q.P, 9, 1)
        q.base(STEEL)
        mid = P(0, 656)[1]
        q.mix(BLUE, .85 * step(mid + 3, mid + 15, q.z + 4 * n))
        q.mix(PALE, .8 * step(mid - 1, mid - 13, q.z + 4 * n))
        if part == "body":
            s = scales(q.y, q.A, 5) * step(-32, -26, q.y) * step(78, 66, q.y)
            q.mix(INK, .16 * s)
            # Bright wedges down the back.
            u = (q.y + 30) / 9.5
            f = np.abs(u % 1 - .5) * 2
            line_z = np.interp(q.y, [r[0] for r in B], [r[1] - (r[1] - r[4]) * .62 for r in B])
            h = 9 * step(85, 10, q.y) + 1.5
            wedge = step(.12, -.12, f + (q.z - line_z) / h - .55) * step(-1.5, -.6, q.z - line_z + .6) * (q.y > -31) * (q.y < 72)
            q.mix(WHITE, .8 * wedge)
            stroke(q, np.c_[q.y, q.z - line_z], [(-30, -1), (76, -1)], .7, INK, .6)
            yz = np.c_[q.y, q.z]
            for o, wide in ((0, 1.0), (-11, .6)):
                g = [P(x, y) for x, y in ((895, 598), (918, 625), (928, 655), (912, 690), (880, 722))]
                g = [(a + o, b) for a, b in g]
                stroke(q, yz, g, wide, INK)
                stroke(q, yz - (1.8, 0), g, .5, WHITE, .5)
            stroke(q, yz, [P(*i) for i in ((700, 645), (760, 632), (800, 622), (830, 622))], .8, WHITE, .7)
            stroke(q, yz, [P(*i) for i in ((770, 640), (800, 652), (826, 655), (840, 640))], .7, INK, .6)
            q.mix(INK, .6 * step(8, 4.4, np.hypot(q.y - EYE[1], q.z - EYE[2])))
        lips(q, part, H, B, J, PALE, INK, "#2a0f18", 2.2)
        q.light(.72, 1.14)
    elif part == "mouth":
        q.base("#7d2f3c")
        q.mix("#22090f", step(.3, .9, q.T))
    elif part == "tooth":
        ivory(q, "#f4f6f2", "#8a97a3")
    elif part == "eye":
        round_eye(q, "#8fa3b5", "#dfe9ee", .2)
        lid(q, BLUE, .3, .2)
    else:
        web(q, {"back": 8, "tail": 9, "side": 5, "low": 4, "back2": 5}[part], "#6b8199", "#a9bccb", INK, WHITE, BLUE)


build("razor_barracuda", "fish", shape, paint, JOINTS, 200, pose=[("jaw", "X", 16)] + SWIM)
