"""Frost Troll: a hunched blue brute with long ears, tusks, a white mane and a club with ice in it."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

SK = ("#4f86b6", "#1f3f66", "#9ccbe6")
L = Look(metal=STEEL, skin=SK, trim=("#8c98a2", "#e4eef2"), leather=HIDES, crack=0)
D = unit((-.62, -.66, -.10))
MANE = ("#c4d6e2", "#5a7c9a", "#ffffff")
FAT = [(124, -1, 20, 15, 15), (134, -2, 24, 19, 17), (147, -4, 25, 21, 16), (160, -4, 27, 22, 17), (174, -3, 33, 24, 22), (188, 0, 37, 24, 26), (199, 2, 34, 18, 25), (209, 1, 23, 14, 20), (217, -2, 14, 12, 15), (229, -5, 11, 10, 12)]


def shape(m):
    torso(m, 1.08, 1.05, FAT)
    arms(m, 1.62, fore=1.22)
    fists(m, 1.75)
    legs(m, 1.32)
    feet(m, 1.5)
    human_head(m, 1.12, 12, nose=False)
    m.limb("snout", [(0, -14, 243, 2.4, 2.4, "head"), (0, -21, 235, 5, 4.4, "head"), (0, -18, 229, 4, 3, "head"), (0, -13, 227, 1, 1, "head")], 6, plane=(0, 0, -1), size=(26, 22), skip=True)
    ears(m, (12, -3, 238), (36, 4, 250), 6.5)
    m.horn("tusk", [(6, -15, 226, 2.4), (8.4, -20, 230, 2.1), (9, -20.5, 239, .2)], on("head"), n=5, size=(12, 20), skip=True)
    m.limb("mane", [(0, -13, 257, 5, 4, "head"), (0, -5, 268, 8, 8, "head"), (0, 10, 264, 12, 9, "head"), (0, 20, 246, 16, 10, {"head": .5, "neck_01": .5}), (0, 28, 222, 22, 9, "spine_05"), (0, 32, 198, 16, 7, "spine_05"), (0, 30, 172, .5, .5, "spine_04")], 8, up=(0, .6, .8), size=(70, 100), caps=(1, None), fn=3, fr=[0, 2, 4, 6])
    beard(m, 1.1, 24, .8, skip=True, dy=-1)
    ices(m, [((36, 6, 212), (50, 4, 238), 8, "clavicle_l", True, True), ((44, 4, 205), (68, 2, 220), 7.5, "clavicle_l", True, False), ((40, 16, 206), (56, 30, 222), 6.5, "clavicle_l", True, False)])
    skirt(m, [(147, -3, 28, 24, 19), (126, -3, 32, 24, 22), (92, -4, 34, 25, 24)], 11, jag=28, fn=5)
    belt(m, 1.12, 1.15)
    w = "hand_r"
    m.limb("club", [(*(C + D * t), r, r, w) for t, r in ((-24, 5.5), (-18, 5.5), (-15, 4), (20, 5), (38, 10), (62, 13), (78, 11))], 7, caps=(1, 3), size=(70, 110), fn=4, fr=[0, 3, 5])
    X = unit(np.cross(D, (0, 0, 1)))
    Y = np.cross(X, D)
    for a, t, l, r in ((20, 60, 27, 7), (100, 52, 24, 6.5), (180, 64, 26, 7), (265, 56, 22, 6), (310, 70, 22, 6), (60, 74, 22, 6)):
        o = X * math.cos(rad(a)) + Y * math.sin(rad(a))
        m.crystal("spike", C + D * t + o * 8, C + D * (t + 8) + o * (10 + l), r, on(w), skip=a not in (100, 20))
    m.crystal("spike", C + D * 72, C + D * 108, 8.5, on(w))


def head_p(q):
    L.skin(q)
    head_space(q, 1.12)
    human_face(q, SK[1], SK[2], LIT, 1., "#1c2f4c", r=2.1)
    brush(q, [(1, -17, 243.5), (6, -15.5, 246.5), (11, -10, 247.5)], 2.2, SK[1], 1.)
    brush(q, [(1.5, -17, 246.6), (6, -15, 249.4), (11, -10, 250)], 1.2, SK[2], .8)


def torso_p(q):
    L.skin(q), muscles(q, SK[1], SK[2], 1.)
    q.mix("#7fb0d2", .5 * step(.1, -.3, q.N[:, 1]) * step(16, 8, np.abs(q.x)) * step(178, 168, q.z))
    for x, z, r in ((21, 196, 1.8), (27, 191, 1.4), (17, 203, 1.4), (24, 202, 1.2)):
        dot(q, (x, -18, z), r, SK[1], .7, stretch=(1, 9, 1))


PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, 0, 1.), L.wraps(q, .66, .9)), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q, 1), foot=lambda q: (L.skin(q), q.mix(INK, .7 * step(.02, .008, np.abs(q.S * 7 % 1 - .5) / 7) * step(.82, .87, q.T))), head=head_p, snout=lambda q: (L.skin(q), q.mix(SK[1], .7 * step(.6, .9, q.T))), ear=lambda q: (L.skin(q), q.mix("#2c4c74", .8 * step(.2, .08, np.abs(q.S - .5)))),
             tusk=lambda q: bone(q, "#ead9b0", "#8a7048", "#fffbe8"), mane=lambda q: hair(q, MANE, 12, 4, 5), beard=lambda q: beard_p(q, MANE), ice=shard, spike=lambda q: shard(q, .9), skirt=lambda q: (hair(q, BROWN, 12, 5, 3), torn(q, BROWN[1])), belt=L.belt, buckle=lambda q: bone(q, "#d9cdb0", "#75634a"),
             club=lambda q: (wood(q, "#6b4a34", "#2c1b14", "#9c7450"), over(q, step(.36, .35, q.T), L.hide), q.mix(HIDES[1], .8 * step(.36, .35, q.T) * step(.25, .42, np.abs(q.T * 22 % 1 - .5))), [over(q, step(.02, .016, np.abs(q.T - t)), L.metal) for t in (.55, .72)]))
make_monster("frost_troll", "hero", 230, (2300, 250), shape, PAINT, apart=("mane", "ice", "club", "spike"), sizes={"head": 1.12, "neck_02": 1., "hand": 1.05, "thigh": (.9, 1.), "calf": (.9, 1.)}, shift={"head": (0, -7, -9)})
