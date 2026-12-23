"""Magma Gulper: black rock with lava in its cracks and its throat."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1090, 1070, .276)
H = P.head((780, 900, 900, 0, 0), (784, 882, 914, 33, 30), (800, 868, 921, 55, 51), (825, 856, 932, 75, 69), (855, 846, 948, 92, 83), (882, 836, 966, 103, 91))
B = P.body((887, 834, 1060, 106), (930, 822, 1063, 115), (990, 816, 1059, 119), (1060, 824, 1044, 111), (1130, 846, 1022, 92), (1200, 872, 990, 64), (1260, 889, 966, 38), (1312, 898, 949, 18), (1337, 903, 942, 7))
J = P.jaw((777, 1024, 1024, 0), (782, 1015, 1035, 32), (798, 1008, 1048, 54), (824, 998, 1054, 74), (855, 984, 1058, 93), (886, 970, 1060, 106), (930, 962, 1060, 97))
EYE = (0, *P(850, 893))
SPINE, JOINTS = fish_rig(P(777, 0)[0], H[-1][0], P(930, 0)[0], [P(x, 0)[0] for x in (1080, 1165, 1240, 1318, 1425)], lambda y: P(0, 925)[1], (*P(884, 970), 30), (*P.at(104, 1015, 1000), 34),
                         (*P(1050, 826), 18), (*P(860, 846), 8))


def shape(m, far):
    fish(m, far, H, B, J, SPINE, teeth=((8, 8.5, 5.5), (8, 9.5, 5.5)), r=1.8, density=1.05)
    m.dome("eye", EYE, (.8, -.45, .35), 5.6, 2.4, on("head"), n=5 if far else 10, rings=(0, 1) if far else (0, .6, 1), size=(18, 18), rows=H + B)
    top = lambda p, s, t: rooted(SPINE(p), "fin_top", t)
    fins(m, far, "back", P.flat((960, 824), (1050, 826), (1152, 858)), P.flat((976, 784), (1012, 780), (1052, 754), (1058, 780), (1100, 782), (1100, 804), (1130, 814), (1134, 834), (1156, 850)), top, 3.5, size=(52, 20),
         pick=[0, 2, 8])
    fins(m, far, "small", P.flat((1165, 864), (1252, 892)), P.flat((1184, 846), (1212, 833), (1224, 850), (1256, 850), (1248, 868), (1262, 886)), SPINE, 3)
    fins(m, far, "small", P.flat((1160, 1006), (1238, 972)), P.flat((1184, 1022), (1210, 1032), (1258, 1032), (1250, 1008), (1260, 990), (1250, 974)), SPINE, 3)
    fins(m, far, "tail", P.flat((1322, 900), (1332, 922), (1322, 946)), P.flat((1430, 825), (1402, 858), (1396, 888), (1366, 914), (1388, 940), (1384, 972), (1420, 1020)), SPINE, 3, size=(48, 28))
    fins(m, far, "side", P.side((108, 1040, 990), (106, 986, 1004)), P.side((152, 1086, 1006), (166, 1104, 1034), (194, 1118, 1062), (206, 1136, 1090), (170, 1082, 1084), (142, 1038, 1056)),
         lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5), 3.5, mirror=True, size=(26, 34))
    if not far:
        # Broken rock standing out of the brow, the cheek and the back.
        for x, z, r, d in ((880, 868, 15, (6, 4, 11)), (835, 880, 10, (6, 0, 6)), (915, 940, 17, (8, 9, 2)), (930, 990, 15, (8, 9, -1)), (930, 856, 15, (6, 8, 7)), (990, 852, 15, (6, 8, 6)), (1050, 862, 14, (6, 8, 5)),
                           (1110, 880, 12, (5, 8, 4)), (1168, 898, 10, (4, 7, 3))):
            y, h = P(x, z)
            a = np.array((surface(H + B, y, h) - 2, y, h))
            m.cone("rock", a, a + d, r * P.k, lambda *_, a=a: SPINE(a), n=4, size=(18, 14))
        for x, z in ((868, 842), (905, 831), (940, 824)):
            a = (0, *P(x, z))
            m.cone("rock", a, (0, a[1] + 5, a[2] + 6.5), 4.2, lambda *_, a=a: SPINE(a), n=4, mirror=False)


ROCK, DARK, ASH, INK, LAVA, HOT, YELLOW = "#4a4445", "#2a2628", "#7b7270", "#120e10", "#e2521a", "#ff8f24", "#ffe27a"


def rock(q, uv, size, seed=0):
    d, who = cracks(uv, size, seed)
    n = noise(q.P, 5, seed) * .6 + noise(q.P, 1.8, seed + 2) * .4
    q.base(ROCK)
    q.mix(DARK, .7 * step(.6, .2, who) + .4 * step(.5, .3, n))
    q.mix(ASH, .6 * step(.6, .75, n) + .35 * step(2.6, 1.2, d) * (q.N[:, 2] > 0))
    return d


def lava(q, k):
    """k: 0 cold, 1 white hot."""
    q.mix(LAVA, step(.05, .3, k))
    q.mix(HOT, step(.3, .6, k))
    q.mix(YELLOW, step(.65, .95, k))
    q.G = np.maximum(q.G, step(.08, .5, k))


def paint(part, q):
    if part in ("body", "jaw"):
        uv = np.c_[q.y, q.A if part == "body" else q.z + q.x]
        d = rock(q, uv, 12.5, 2)
        q.mix(INK, .9 * step(1.0, .5, d))
        q.light(.72, 1.2)
        if part == "body":
            # The hot seam along the flank, cooling towards its ends and edges.
            mid = np.interp(q.y, [P(x, 0)[0] for x in (930, 985, 1050, 1130, 1210, 1290)], [P(0, y)[1] for y in (905, 890, 915, 930, 935, 935)])
            hot = step(17, 5, np.abs(q.z - mid + 3)) * step(P(940, 0)[0], P(1000, 0)[0], q.y) * step(P(1270, 0)[0], P(1170, 0)[0], q.y)
            w = .5 + 1.7 * hot
            lava(q, hot * step(w, 0, d) * 1.05)
            q.mix(LAVA, .35 * hot * step(5, 0, d) * step(w * .8, w, d))
            g = [P(*i) for i in ((938, 955), (968, 985), (962, 1020), (930, 1052))]
            dd, at = line(np.c_[q.y, q.z], g)
            lava(q, .8 * step(1.5 * np.sin(np.pi * np.clip(at, .05, .95)) + .3, 0, dd))
            g = [P(*i) for i in ((862, 925), (900, 950), (912, 985))]
            stroke(q, np.c_[q.y, q.z], g, 1.2, INK)
            r = np.linalg.norm(q.P - (surface(H + B, EYE[1], EYE[2]), EYE[1], EYE[2]), axis=1)
            q.mix(INK, .9 * step(9.5, 6, r))
        lips(q, part, H, B, J, "#8a3a1c", INK, HOT, 3)
        if part == "body":
            k = (q.y > H[-1][0] + .1) * (q.y < B[0][0] - .1) * (q.z < H[-1][2] + 1)
            q.G = np.maximum(q.G, k * 1.)
    elif part == "mouth":
        q.base(LAVA)
        q.mix(HOT, step(.15, .5, q.T))
        q.mix(YELLOW, step(.5, .95, q.T) * step(.1, .6, q.S))
        q.mix("#6d1d0c", .9 * step(.16, 0, q.S))
        q.G[:] = step(.05, .4, q.S) * (.45 + .55 * q.T)
    elif part == "tooth":
        ivory(q, "#ffd9a0", "#b4551f")
    elif part == "rock":
        q.base(ROCK)
        q.mix(DARK, step(.5, 0, q.T))
        q.mix(ASH, .8 * step(.45, 1, q.T))
        q.shade(.8 + .25 * np.cos((q.S - .5) * 2 * np.pi))
    elif part == "eye":
        r = np.hypot(q.S - .5, q.T - .5)
        q.base(INK)
        lava(q, step(.46, .16, r) * 1.0)
        lid(q, DARK, .4, .22)
    else:
        n = {"back": 8, "tail": 7, "side": 5, "small": 5}[part]
        q.base(DARK)
        ray = np.abs((q.S * n) % 1 - .5) * 2                            # rock rays, fire between them
        fire = step(.95, .45, ray) * step(.12, .75, q.T) * (.55 + .5 * noise(np.c_[q.S * 40, q.T * 24], 5, 3))
        lava(q, fire * .85)
        q.mix(DARK, .5 * step(.88, .97, ray))
        q.G *= .7


build("magma_gulper", "fish", shape, paint, JOINTS, 180, pose=[("jaw", "X", 12)] + SWIM)
