"""Venom Lionfish: a striped fish in a crown of long glowing poison spines."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1040, 400, .239)
H = P.head((806, 262, 262, 0, 0), (811, 246, 272, 24, 22), (828, 226, 281, 43, 39), (850, 204, 292, 57, 51), (868, 190, 302, 66, 59))
B = P.body((871, 188, 325, 67), (900, 165, 333, 76), (945, 148, 337, 81), (1000, 140, 333, 82), (1060, 146, 322, 75), (1120, 160, 306, 61), (1180, 180, 290, 43), (1232, 201, 275, 25), (1272, 214, 270, 11))
J = P.jaw((804, 279, 279, 0), (809, 275, 290, 22), (828, 284, 306, 42), (850, 295, 318, 57), (868, 305, 325, 67), (905, 300, 327, 60))
EYE = (0, *P(876, 222))
SPINE, JOINTS = fish_rig(P(804, 0)[0], H[-1][0], P(920, 0)[0], [P(x, 0)[0] for x in (1080, 1150, 1210, 1262, 1385)], lambda y: P(0, 242)[1], (*P(870, 304), 14), (*P.at(74, 985, 262), 40),
                         (*P(1010, 142), 28), (*P(868, 195), 14))
SPINES = [((912, 160), (878, 108)), ((930, 152), (897, 56)), ((957, 146), (953, 18)), ((988, 142), (1022, 6)), ((1018, 142), (1080, 12)), ((1044, 144), (1122, 26)), ((1068, 148), (1152, 46)), ((1092, 154), (1172, 70)),
          ((1112, 160), (1176, 96))]
FAN = [(225, 1150, 55), (287, 1185, 117), (297, 1195, 188), (272, 1180, 260), (234, 1155, 316), (196, 1118, 354), (168, 1075, 382), (138, 1022, 394)]


def shape(m, far):
    fish(m, far, H, B, J, SPINE, r=1, density=1.25)
    m.dome("eye", EYE, (.92, -.3, .2), 5.4, 2.6, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(18, 18), rows=H + B)
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    if far:
        fins(m, far, "back", P.flat((905, 165), (1010, 146), (1130, 170)), P.flat((880, 105), (957, 30), (1090, 30), (1176, 100)), top, size=(56, 14), pick=[0, 1, 2, 3])
        root = P.side((72, 985, 225), (72, 978, 300))
        fins(m, far, "side", root, P.side(*FAN), lambda p, s, t: rooted({"body": 1}, "fin_l", t, .4), mirror=True, pick=[0, 2, 4, 7], size=(44, 40))
    else:
        for a, b in SPINES:
            a, b = np.array((0, *P(*a))), np.array((0, *P(*b)))
            c = a * .45 + b * .55 + (0, -1.2, 0)
            m.tube("spine", [(*a, 1.5), (*c, 1.9), (*b, 0)], 4, lambda p, s, t: rooted(SPINE(p), "fin_top", t), up=(0, 1, 0), size=(9, 34))
        fins(m, far, "back", P.flat((900, 170), (1000, 144), (1125, 168)), P.flat((888, 130), (908, 118), (930, 104), (952, 86), (985, 92), (1018, 82), (1040, 98), (1066, 84), (1092, 104), (1112, 100), (1128, 122), (1148, 132)), top, size=(56, 14))
        # The two big fans: a striped web half way out, and a spine along each ray.
        ends = P.side(*FAN)
        root = spread(P.side((74, 985, 225), (76, 982, 262), (72, 976, 302)), len(ends) * 2 - 1)
        tips = []
        for i in range(len(ends) * 2 - 1):
            e = np.array(ends[i // 2]) if i % 2 == 0 else (np.array(ends[i // 2]) + ends[i // 2 + 1]) / 2
            tips.append(root[i] + (e - root[i]) * (.66 if i % 2 == 0 else .5))
        fin = lambda p, s, t: rooted({"body": 1}, "fin_l", t, .4)
        m.fin("side", root, tips, fin, 2, (0, .5, 1), mirror=True, size=(44, 40))
        for i, e in enumerate(ends):
            a, e = root[i * 2], np.array(e)
            m.tube("spine", [(*(a + (e - a) * .1), 1.3), (*(a + (e - a) * .6 + (0, 0, 1.5)), 2.0), (*e, 0)], 4, fin, up=(0, 1, 0), mirror=True, size=(9, 34))
        for x, z in ((1010, 0),):
            m.tube("horn", [(3.5, *P(872, 196), 1.5), (5, *P(835, 160), 1.2), (7, *P(806, 128), 0)], 4, on("lure"), mirror=True, size=(7, 20))
        m.fin("low", spread(P.side((40, 970, 325), (36, 1025, 328)), 5), P.side((62, 1025, 372), (72, 1055, 402), (74, 1090, 408), (66, 1120, 388), (52, 1112, 352)), SPINE, 2, (0, .5, 1), mirror=True)
    fins(m, far, "round", P.flat((1138, 170), (1236, 206)), P.flat((1152, 132), (1180, 116), (1212, 113), (1240, 124), (1260, 148), (1262, 176), (1250, 200)), SPINE, size=(34, 20))
    fins(m, far, "round", P.flat((1138, 300), (1236, 272)), P.flat((1165, 335), (1192, 352), (1222, 362), (1248, 350), (1260, 325), (1258, 300), (1250, 280)), SPINE, size=(34, 20))
    fins(m, far, "tail", P.flat((1264, 214), (1270, 242), (1264, 270)), P.flat((1345, 156), (1366, 168), (1382, 192), (1392, 222), (1392, 252), (1384, 284), (1366, 308), (1342, 320)), SPINE, size=(38, 28))


WINE, DARK, CREAM, ROSE, INK, TEAL, GLOW = "#8b4030", "#4d2019", "#f0dcc2", "#d08e74", "#241210", "#7fc6c8", "#8ff3ea"


def stripes(q, u, wide=.5):
    """Cream bands with thin dark edges on red brown."""
    f = np.abs(u % 1 - .5) * 2
    q.mix(DARK, .8 * step(wide + .22, wide + .1, f) * step(wide - .12, wide, f))
    q.mix(CREAM, step(wide + .02, wide - .1, f))


def paint(part, q):
    if part in ("body", "jaw"):
        q.base(WINE)
        q.mix(DARK, .5 * step(.4, .8, noise(q.P, 8, 1)))
        w = 1.1 * (noise(q.P, 10, 3) - .5)
        # Upright bands on the body; on the face they fan out from the eye down to the mouth.
        body = (q.y + .12 * q.z) / 7.2 + w
        ang = np.arctan2(q.z - EYE[2] - 6, -(q.y - P(900, 0)[0])) * 3.4 + w * .7
        k = q.y < P(885, 0)[0]
        stripes(q, np.where(k, ang, body), .42)
        q.mix(ROSE, .45 * step(P(0, 285)[1], P(0, 330)[1], q.z))
        if part == "body":
            r = np.hypot(q.y - EYE[1], q.z - EYE[2])
            q.mix(DARK, .85 * step(8.2, 5.8, r))
            g = [P(*i) for i in ((895, 178), (935, 215), (950, 260), (925, 305), (880, 326))]
            stroke(q, np.c_[q.y, q.z], g, 1.2, INK, .9)
            stroke(q, np.c_[q.y - 2, q.z], g, .8, CREAM, .6)
        lips(q, part, H, B, J, ROSE, INK, "#2a0d10", 3)
        q.light(.72, 1.12)
    elif part == "mouth":
        q.base("#7a2b2c")
        q.mix("#22090c", step(.3, .9, q.T))
    elif part == "eye":
        round_eye(q, "#7a6a55", "#d9c49a", .24)
        lid(q, DARK, .3, .16)
    elif part in ("spine", "horn"):
        q.base(WINE)
        stripes(q, q.T * (6 if part == "spine" else 5), .5)
        q.shade(.86 + .18 * np.cos(q.S * 2 * np.pi))
        if part == "spine":
            q.mix(GLOW, step(.70, .80, q.T))
            q.mix("#e6fffb", .7 * step(.85, 1, q.T))
            q.G[:] = .85 * step(.70, .84, q.T)
    elif part in ("side", "low", "back"):
        q.base(WINE)
        q.mix(DARK, .5 * step(.5, 0, q.T))
        stripes(q, q.T * 4.5 + .3 * np.sin(q.S * 40), .42)
        q.rays({"side": 14, "low": 5, "back": 11}[part], INK, .65, .16)
        q.mix(TEAL, .8 * step(.88, .97, q.T))
        if part == "side":
            q.G[:] = .4 * step(.94, 1, q.T)
    else:
        web(q, {"round": 7, "tail": 9}[part], "#a98a80", TEAL, "#5c2f28", "#d5f2ee", WINE, .6)
        d, who = cells(np.c_[q.S * 34, q.T * 20], 3.2, 2)
        q.mix("#5c2f28", .6 * step(.9, .5, d) * (who > .45) * step(.25, .4, q.T))


build("venom_lionfish", "fish", shape, paint, JOINTS, 140, pose=[("jaw", "X", 16)] + SWIM[1:] + [("fin_l", "Z", -15), ("fin_r", "Z", 15)])
