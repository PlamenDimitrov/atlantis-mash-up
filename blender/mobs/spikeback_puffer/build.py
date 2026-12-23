"""Spikeback Puffer: a round yellow ball with a pouting mouth and glowing spikes."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

P = Px(1040, 370, .235)
B = P.body((861, 205, 205, 0), (865, 176, 234, 32), (879, 144, 268, 64), (905, 114, 301, 97), (945, 88, 333, 123), (1000, 72, 355, 141), (1060, 68, 362, 146), (1115, 80, 350, 135), (1165, 113, 318, 107),
           (1205, 148, 276, 73), (1240, 172, 241, 36), (1272, 180, 231, 13))
EYES = [(0, *P(908, 163))]
SPINE, JOINTS = fish_rig(P(861, 0)[0], P(925, 0)[0], P(960, 0)[0], [P(x, 0)[0] for x in (1130, 1185, 1225, 1265, 1345)], lambda y: P(0, 207)[1], (*P(885, 208), 7), (*P.at(135, 1010, 190), 18),
                         (*P(1060, 68), 12), (*P(920, 100), 8))


def shape(m, far):
    m.loft("body", few(B, 7) if far else B, np.linspace(0, 1, 5 if far else 11), SPINE, size=(100, 105))
    m.dome("eye", EYES[0], (.72, -.68, .15), 8.2, 3, on("head"), n=5 if far else 12, rings=(0, 1) if far else (0, .6, 1), size=(26, 26), rows=B)
    # Pouting lips: the lower one is the jaw.
    for bone, s in (("head", 1), ("jaw", -1)):
        lip = [(a * P.k, *P(b, 208 - s * c), r * P.k) for a, b, c, r in ((0, 852, 20, 13), (12, 852, 20, 13), (30, 857, 16, 12), (45, 868, 5, 11), (50, 878, -4, 6))]
        m.tube("lip", lip[::4] if far else lip, 3 if far else 6, on(bone), mirror=True, size=(16, 14))
    if not far:
        low, high = B[0][0], B[-1][0]
        n = 60
        for i in range(n):                                              # spikes, evenly over the ball
            z = 1 - 2 * (i + .5) / n
            a = i * 2.39996
            d = np.array((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
            if d[0] < .06:
                continue
            y = P(1040, 0)[0] + d[1] * 40
            if d[1] < -.55 and d[2] > -.45 or d[0] > .82 and -.7 < d[1] < .35 and abs(d[2]) < .35 or d[1] > .9:
                continue
            row = min(B, key=lambda r: abs(r[0] - y))
            t = math.atan2(d[0], d[2]) / math.pi
            p = np.array([np.interp(y, [r[0] for r in B], [section(r, t)[k] for r in B]) for k in range(3)])
            q = p + d * (13 if d[2] > .2 else 10) + (0, 2.5, 0)
            m.cone("spike", p - d * 1, q, 1.9, lambda v, *_, p=p: SPINE(p), size=(8, 16))
    for x, h in ((925, 38), (965, 48), (1010, 56), (1055, 62), (1105, 54), (1150, 40))[::5 if far else 1]:
        z = float(np.interp(P(x, 0)[0], [r[0] for r in B], [r[1] for r in B]))
        a = (0, P(x, 0)[0], z - .8)
        m.cone("spike", a, (0, a[1] + (x - 1000) * .06, z + h * P.k), 2.1, lambda v, *_, a=a: SPINE(a), n=3 if far else 4, mirror=False, size=(8, 16))
    fins(m, far, "small", P.flat((1172, 124), (1222, 166)), P.flat((1192, 88), (1218, 78), (1243, 86), (1250, 112), (1244, 142)), SPINE)
    fins(m, far, "small", P.flat((1172, 308), (1222, 254)), P.flat((1195, 324), (1222, 332), (1245, 320), (1250, 295), (1242, 268)), SPINE)
    fins(m, far, "tail", P.flat((1264, 182), (1268, 206), (1264, 230)), P.flat((1337, 128), (1343, 150), (1355, 168), (1350, 188), (1360, 206), (1350, 226), (1353, 246), (1340, 256), (1335, 274)), SPINE, size=(34, 22))
    fins(m, far, "side", P.side((128, 1010, 172), (128, 1010, 215)), P.side((190, 1070, 134), (200, 1084, 152), (197, 1086, 176), (202, 1090, 196), (194, 1080, 220), (190, 1068, 248)), lambda p, s, t: rooted({"body": 1}, "fin_l", t, .5),
         mirror=True, size=(28, 22))


GOLD, OCHRE, CREAM, BROWN, INK, MINT = "#e0ac38", "#a86f22", "#f1e6b8", "#6b4215", "#2a1a10", "#c9f5d8"


def paint(part, q):
    if part == "body":
        n = noise(q.P, 9, 1) * .6 + noise(q.P, 3, 2) * .4
        zc = P(0, 235)[1]
        q.base(GOLD)
        q.mix(OCHRE, .75 * step(zc + 18, zc + 34, q.z + 9 * n))
        q.mix(CREAM, step(zc + 4, zc - 9, q.z + 7 * n - .06 * q.y))
        q.mix(BROWN, .55 * step(.62, .74, noise(q.P, 7, 5)) * step(zc + 10, zc + 24, q.z))
        d, who = cells(np.c_[q.y, q.A], 7, 4)
        q.mix(BROWN, .75 * step(1.6 * who + .3, 1.6 * who - .3, d) * (who > .5) * step(zc, zc + 8, q.z))
        front = np.c_[q.x, q.z]
        face = q.y < P(925, 0)[0]
        ez = EYES[0][2]
        d = np.linalg.norm(q.P - (surface(B, EYES[0][1], ez), EYES[0][1], ez), axis=1)
        q.mix("#f5cf6a", .8 * step(14, 10.5, d))
        q.mix(BROWN, .7 * step(10.5, 8.4, d))
        stroke(q, np.c_[q.y, q.z], [P(*i) for i in ((980, 145), (1002, 185), (1000, 225), (975, 255))], .8, BROWN, .8)
        m = np.hypot(q.x / 11.5, (q.z - P(0, 207)[1]) / 6.5)
        q.mix(OCHRE, .7 * step(1.6, 1.1, m) * face)
        q.mix("#3a1210", step(1.05, .9, m) * face)
        for x, z in ((3.4, 140), (3.8, 150), (7, 132)):
            q.mix(BROWN, .8 * step(1.1, .6, np.hypot(q.x - x, q.z - P(0, z)[1])) * face)
        q.light(.76, 1.12)
    elif part == "lip":
        q.base("#eec56a")
        q.mix(OCHRE, .7 * step(.1, -.8, q.N[:, 2]))
        q.mix("#fff0bd", .7 * step(.4, .95, q.N[:, 2]))
    elif part == "spike":
        q.base("#e9d694")
        q.mix(OCHRE, .8 * step(.2, 0, q.T))
        q.mix(MINT, step(.25, .6, q.T))
        q.shade(.9 + .12 * np.cos(q.S * 2 * np.pi))
        q.G[:] = .75 * step(.4, .85, q.T)
    elif part == "eye":
        round_eye(q, "#8a5222", "#c98436", .25)
        q.mix("#ffffff", .7 * step(.05, .03, np.hypot(q.S - .62, q.T - .64)))
        k = step(.17, .14, q.T + .12 * (q.S - .5))
        q.mix(OCHRE, k)
    else:
        web(q, {"tail": 9, "side": 6, "small": 5}[part], "#d9b45a", "#d8ecc0", BROWN, MINT, OCHRE, .55)


build("spikeback_puffer", "fish", shape, paint, JOINTS, 120, pose=[("jaw", "X", 25), ("tail_01", "Z", 10), ("tail_02", "Z", 14), ("tail_03", "Z", 20), ("tail_fin", "Z", 22), ("fin_l", "Z", -25), ("fin_r", "Z", 25)])
