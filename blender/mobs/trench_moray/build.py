"""Trench Moray: a thick green eel, scarred, with its mouth wide open."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1075, 1300, .3)
H = P.head((674, 1052, 1052, 0, 0), (678, 1036, 1076, 31, 28), (700, 1015, 1083, 51, 47), (735, 1000, 1088, 67, 61), (780, 985, 1093, 83, 75), (825, 972, 1097, 95, 83), (856, 965, 1100, 100, 86))
B = P.body((861, 964, 1178, 102), (900, 958, 1174, 106), (960, 956, 1173, 107), (1015, 964, 1188, 104), (1065, 988, 1222, 99), (1110, 1030, 1258, 92), (1155, 1082, 1284, 84), (1200, 1126, 1294, 75), (1250, 1152, 1283, 65),
           (1300, 1154, 1254, 52), (1350, 1148, 1224, 40), (1400, 1150, 1208, 27), (1440, 1166, 1212, 14), (1466, 1188, 1216, 5))
J = P.jaw((697, 1194, 1194, 0), (702, 1179, 1207, 31), (724, 1163, 1214, 48), (760, 1144, 1209, 66), (800, 1122, 1198, 84), (840, 1104, 1186, 99), (862, 1099, 1180, 103), (912, 1090, 1165, 92))
EYE = (0, *P(757, 1046))
ALL = H + B
YS = [P(x, 0)[0] for x in (1000, 1080, 1160, 1240, 1320, 1395, 1465)]


def centre(y):
    return float(np.interp(y, [r[0] for r in B], [(r[1] + r[2]) / 2 for r in B]))


def ridge(y):
    return float(np.interp(y, [r[0] for r in ALL], [r[1] for r in ALL]))


SPINE = blend([(H[-1][0] + .5, "head"), (P(945, 0)[0], "body")] + [((a + b) / 2, f"tail_0{i}") for i, (a, b) in enumerate(zip(YS, YS[1:]), 1)])
JOINTS = dict(body=(0, P(945, 0)[0], centre(P(945, 0)[0]), 20), head=(0, P(895, 0)[0], centre(P(895, 0)[0]), 60), jaw=(0, *P(858, 1100), 46), fin_l=(*P.at(100, 940, 1065), 24),
              **{f"tail_0{i}": (0, a, centre(a), b - a) for i, (a, b) in enumerate(zip(YS, YS[1:]), 1)})


def shape(m, far):
    fish(m, far, H, few(B, 7) if far else B, J, SPINE, teeth=((9, 8, 5), (9, 8.5, 5)), r=1.5, density=.95, gum=.8, around=9, tooth_n=3)
    m.dome("eye", EYE, (.85, -.4, .4), 5, 2.2, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(17, 17), rows=ALL)
    n = 25
    ys = np.linspace(P(850, 0)[0], P(1462, 0)[0], n)
    high = np.interp(ys, [ys[0], P(960, 0)[0], P(1080, 0)[0], P(1200, 0)[0], P(1330, 0)[0], ys[-1]], [5, 17, 16, 11, 14, 9]) * np.where(np.arange(n) % 2, 1, .68)
    root, tip = [], []
    for y, h in zip(ys, high):
        d = np.array((ridge(y - 3) - ridge(y + 3), 6.))                 # square to the back, so the fin follows the bend
        d = d / np.linalg.norm(d)
        root.append((0, y, ridge(y) - 2))
        tip.append((0, y + (d[0] + .35) * h, ridge(y) + d[1] * h))
    m.fin("back", root, tip, SPINE, 3, (0, 1) if far else (0, .5, 1), size=(200, 22), pick=[0, 4, 8, 12, 16, 20, 24] if far else None)
    fins(m, far, "tail", P.flat((1448, 1172), (1466, 1200), (1444, 1214)), P.flat((1474, 1160), (1486, 1188), (1494, 1230), (1466, 1236), (1430, 1240)), SPINE, size=(20, 14))
    fins(m, far, "side", P.side((102, 925, 1050), (104, 925, 1082)), P.side((126, 985, 1036), (136, 1028, 1046), (132, 1012, 1068), (124, 976, 1088)), lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), mirror=True)


GREEN, DEEP, LIME, SEA, PALE, INK, OLIVE = "#4f8250", "#1f4a40", "#a3b055", "#2c6b66", "#b3b982", "#12241e", "#8d8a4c"


def paint(part, q):
    if part in ("body", "jaw"):
        n = noise(q.P, 13, 1) * .55 + noise(q.P, 5, 2) * .3 + noise(q.P, 1.8, 3) * .15
        mid = np.interp(q.y, [r[0] for r in B], [(r[1] + r[2]) / 2 for r in B])
        half = np.interp(q.y, [r[0] for r in B], [(r[1] - r[2]) / 2 for r in B])
        v = (q.z - mid) / np.maximum(half, 1)
        q.base(GREEN)
        q.mix(SEA, .85 * step(.25, .85, v + .8 * (n - .5)))
        q.mix(DEEP, .7 * step(.48, .3, n))
        q.mix(LIME, .75 * step(.55, .7, n) * step(.7, .2, v))
        q.mix(PALE, .85 * step(-.45, -.85, v + .5 * (n - .5)))
        yz = np.c_[q.y, q.z]
        if part == "body":
            for k in np.arange(P(905, 0)[0], 118, 7.5):                  # folds of the skin
                q.mix(INK, .35 * step(.7, .2, np.abs(q.y - k - 2 * np.sin(q.A * .14 + k))) * step(-.2, -.6, v))
            for (a, b), s in zip((((930, 985), (985, 1040)), ((1010, 1000), (1050, 1080)), ((1085, 1060), (1150, 1130)), ((1230, 1190), (1290, 1175)), ((960, 1090), (1010, 1130))), (1, 1.2, 1.1, .9, 1)):
                stroke(q, yz, [P(*a), P(*b)], 1.1 * s, INK, .8)          # old scars
                stroke(q, yz + (.9, -.9), [P(*a), P(*b)], .7 * s, "#d8d7a4", .85)
            for pts, wide in ((((905, 1000), (925, 1050), (915, 1110), (880, 1160)), 1.3), (((880, 1005), (898, 1050), (890, 1090)), .7)):
                g = [P(*i) for i in pts]
                stroke(q, yz, g, wide, INK)
                stroke(q, yz - (1.8, 0), g, .7, LIME, .7)
            stroke(q, yz, [P(*i) for i in ((690, 1040), (730, 1026), (775, 1020), (810, 1030))], 1.4, LIME, .85)
            stroke(q, yz + (0, 2), [P(*i) for i in ((690, 1040), (730, 1026), (775, 1020), (810, 1030))], .8, INK, .8)
            q.mix(INK, step(1.8, 1, np.hypot(q.y - P(687, 0)[0], q.z - P(0, 1046)[1])))
            r = np.hypot(q.y - EYE[1], q.z - EYE[2])
            q.mix(INK, .75 * step(8.5, 5, r))
        lips(q, part, H, B, J, "#c2b98a", INK, "#4d1418", 3.4, .85)
        q.light(.7, 1.16)
    elif part == "mouth":
        q.base("#a8424a")
        q.mix("#c9686a", .5 * step(.5, .9, q.S) * step(.6, .2, q.T))
        q.mix("#3a0c12", step(.4, .95, q.T))
    elif part == "tooth":
        ivory(q)
    elif part == "eye":
        round_eye(q, "#d8cf9c", "#fbf6dc", .13)
        lid(q, DEEP, .4, .2)
    else:
        web(q, {"back": 24, "tail": 4, "side": 4}[part], OLIVE, "#b4ab6a", "#4c4a26", "#6d6a38", GREEN, .65)


build("trench_moray", "eel", shape, paint, JOINTS, 240,
      pose=[("jaw", "X", 6), ("head", "Z", 12), ("tail_01", "Z", -12), ("tail_02", "Z", 10), ("tail_03", "Z", 24), ("tail_04", "Z", 26), ("tail_05", "Z", 24), ("tail_06", "Z", 20), ("fin_l", "Z", -20), ("fin_r", "Z", 20)])
