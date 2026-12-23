"""Lancer Swordfish: a deep blue hunter with a barbed bronze lance for a nose."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1060, 1200, .255)
H = P.head((744, 1103, 1103, 0, 0), (746, 1091, 1114, 13, 11), (795, 1085, 1118, 20, 17), (830, 1074, 1122, 33, 29), (860, 1057, 1130, 46, 42), (885, 1043, 1141, 57, 51))
B = P.body((889, 1040, 1165, 59), (930, 1021, 1180, 71), (985, 1010, 1188, 79), (1050, 1016, 1188, 77), (1125, 1031, 1181, 66), (1205, 1050, 1167, 51), (1280, 1068, 1148, 35), (1340, 1081, 1130, 21),
           (1385, 1090, 1119, 11), (1402, 1095, 1114, 5))
J = P.jaw((774, 1138, 1138, 0), (782, 1134, 1143, 11), (815, 1136, 1152, 25), (850, 1140, 1160, 42), (886, 1146, 1167, 57), (935, 1144, 1170, 50))
EYE = (0, *P(860, 1098))
SPINE, JOINTS = fish_rig(P(745, 0)[0], H[-1][0], P(945, 0)[0], [P(x, 0)[0] for x in (1100, 1205, 1300, 1385, 1490)], lambda y: P(0, 1104)[1], (*P(888, 1144), 28), (*P.at(66, 1000, 1160), 32),
                         (*P(1040, 1012), 24), (*P(830, 1070), 8))


def shape(m, far):
    fish(m, far, H, B, J, SPINE, r=1, density=1.05)
    bill = [(0, *P(x, y), r * P.k) for x, y, r in ((752, 1103, 11), (735, 1103, 17), (700, 1103, 14), (640, 1104, 9), (555, 1104, 0))]
    m.tube("bill", bill[::2] if far else bill, 4 if far else 7, on("head"), size=(18, 50))
    for s in (1, -1):
        m.cone("barb", (0, *P(722, 1103 - 8 * s)), (0, *P(738, 1103 - 27 * s)), 2.6, on("head"), n=3 if far else 4, mirror=False, size=(8, 12))
    if not far:
        m.cone("barb", (2.5, *P(722, 1103)), (7, *P(740, 1103)), 2.4, on("head"))
    m.dome("eye", EYE, (.9, -.25, .3), 4.8, 1.9, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(16, 16), rows=H + B)
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    fins(m, far, "back", P.flat((958, 1018), (1040, 1018), (1210, 1056)), P.flat((985, 965), (1022, 918), (1066, 893), (1060, 935), (1068, 968), (1084, 990), (1108, 1006), (1140, 1016), (1175, 1030), (1212, 1050)), top,
         size=(56, 30), pick=[0, 2, 9])
    fins(m, far, "small", P.flat((1275, 1072), (1330, 1084)), P.flat((1298, 1052), (1311, 1050), (1312, 1066), (1334, 1080)), SPINE)
    fins(m, far, "small", P.flat((1188, 1164), (1258, 1148)), P.flat((1210, 1196), (1251, 1221), (1244, 1190), (1264, 1156)), SPINE)
    fins(m, far, "tail", P.flat((1380, 1086), (1392, 1104), (1380, 1122)), P.flat((1500, 960), (1457, 1016), (1430, 1070), (1424, 1104), (1430, 1140), (1452, 1186), (1482, 1240)), SPINE, size=(56, 26))
    fins(m, far, "side", P.side((66, 1030, 1150), (64, 972, 1166)), P.side((122, 1065, 1182), (158, 1098, 1232), (174, 1102, 1262), (152, 1060, 1252), (108, 1010, 1210)), lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5),
         mirror=True, size=(20, 38))


NAVY, BLUE, SKY, PALE, INK, BRASS = "#27436b", "#3a6292", "#6f97bf", "#c3ced6", "#121d2f", "#c98a45"


def paint(part, q):
    if part in ("body", "jaw"):
        n = noise(q.P, 10, 1) * .6 + noise(q.P, 3.5, 2) * .4
        q.base(BLUE)
        border = np.interp(q.y, [P(x, 0)[0] for x in (760, 880, 960, 1100, 1250, 1400)], [P(0, y)[1] for y in (1118, 1118, 1120, 1128, 1118, 1108)])
        q.mix(NAVY, .85 * step(8, 20, q.z - border + 6 * n))
        q.mix(PALE, step(1.6, -1.2, q.z - border + 9 * (n - .5)))
        q.mix("#ffffff", .3 * step(-6, -13, q.z - border) * n)
        if part == "body":
            yz = np.c_[q.y, q.z]
            band = [P(*i) for i in ((956, 1062), (1010, 1056), (1080, 1064), (1160, 1076), (1240, 1088), (1320, 1097))]
            zb = np.interp(q.y, [a for a, _ in band], [b for _, b in band])
            back = (q.z > zb) * (q.y > band[0][0]) * (q.y < band[-1][0])
            for i in range(9):                                          # armour plates on the back
                y = P(968 + i * 42, 0)[0]
                e = q.y - y - 3 * np.sin((q.z - zb) * .16)
                q.mix(INK, .85 * step(.85, .35, np.abs(e)) * back)
                q.mix(SKY, .6 * step(2.2, .8, e) * (e > .6) * back)
            stroke(q, yz, band, 1.9, INK, .9)
            stroke(q, yz, band, 1.1, BRASS, 1)
            stroke(q, yz + (0, -.5), band, .3, "#ffd79a", .8)
            for pts, wide in ((((930, 1030), (962, 1070), (968, 1120), (945, 1165)), 1.), (((893, 1060), (918, 1090), (920, 1130), (900, 1160)), .7)):
                g = [P(*i) for i in pts]
                stroke(q, yz, g, wide, INK)
                stroke(q, yz - (1.7, 0), g, .5, SKY, .7)
            stroke(q, yz, [P(*i) for i in ((790, 1092), (835, 1080), (868, 1068), (890, 1070))], 1., SKY, .8)
            q.mix(INK, .75 * step(8.5, 4.6, np.hypot(q.y - EYE[1], q.z - EYE[2])))
        lips(q, part, H, B, J, SKY, INK, "#26101c", 2.)
        q.light(.72, 1.14)
    elif part == "mouth":
        q.base("#7d3a48")
        q.mix("#200a12", step(.3, .9, q.T))
    elif part in ("bill", "barb"):
        q.base(BRASS)
        q.mix("#8a5426", .7 * step(.2, -.7, q.N[:, 2]))
        q.mix("#ffd79a", .7 * step(.5, .95, q.N[:, 2]))
        q.mix("#8a5426", .6 * step(.10, .02, np.abs((q.T * 7) % 1 - .5)) * (part == "bill"))
        if part == "bill":
            q.mix(INK, step(.06, .03, q.T))
    elif part == "eye":
        round_eye(q, "#7f97ad", "#e6eef2", .22)
        lid(q, NAVY, .35, .2)
    else:
        web(q, {"back": 11, "tail": 9, "side": 6, "small": 4}[part], BLUE, "#5d86b5", INK, INK, NAVY, .55)


build("lancer_swordfish", "fish", shape, paint, JOINTS, 240, pose=[("jaw", "X", 14)] + SWIM)
