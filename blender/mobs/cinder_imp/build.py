"""Cinder Imp: a small demon of cracked coal with a big head, a glowing grin and an iron hammer."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=IRON, skin=("#5a4a4c", "#231a20", "#948084"), crack=.62)
C = right(HAND)
D = unit((-.55, -.35, .75))
X = unit(np.cross(D, (0, -1, 0)))
FAT = [(124, -1, 19, 15, 15), (136, -2, 24, 20, 17), (150, -3, 25, 22, 17), (165, -3, 24, 20, 16), (182, -1, 26, 18, 17), (197, 1, 25, 14, 16), (207, 2, 17, 11, 13), (216, 1, 10, 9, 10), (229, -1, 9, 8, 9)]
TAIL = [(0, 13, 134, 4), (0, 34, 122, 3.2), (0, 54, 122, 2.6), (0, 66, 138, 2.2), (0, 70, 156, 1.8)]


def shape(m):
    torso(m, 1, 1, FAT, fr=(0, 2, 5, 8))
    arms(m, 1.05, fore=1.25)
    fists(m, 1.4)
    legs(m, 1.05, low=1.1)
    feet(m, 1.35)
    human_head(m, 1.12, 14, nose=False)
    m.limb("nose", [(0, -17, 238, 1.6, 1.4, "head"), (0, -21, 233.5, 3.4, 3, "head"), (0, -17, 231, 2, 1.4, "head")], 5, plane=(0, 0, 1), size=(16, 14), skip=True)
    m.horn("horn", curve([(7, -7, 256, 4.4), (11, -9, 264, 3.8), (13, -9, 271, 2.6), (12, -10, 279, .3)], 5), on("head"), n=6, size=(26, 30), fr=[0, 4])
    m.limb("ear", [(11, -2, 241, 3, 2, "head"), (20, 1, 247, 5.6, 1.6, "head"), (33, 5, 256, .2, .2, "head")], 5, mirror=True, up=(0, -1, .2), size=(24, 22), fn=3, fr=[0, 2])
    skirt(m, [(139, -2, 26, 22, 19), (122, -3, 28, 23, 21), (102, -3, 30, 24, 22)], 12, jag=20, fn=5)
    m.limb("tail", [(*p[:3], p[3], p[3], "pelvis") for p in TAIL], 5, up=(1, 0, 0), size=(18, 70), fr=[0, 2, 4], fn=3)
    m.slab("arrow", [(0, 24), (12, 0), (0, 5), (-12, 0)], (0, 70, 153), (0, .9, -.2), (0, .2, .97), 2.4, on("pelvis"), big=1.6, mid=(0, 8), skip=True)
    shaft(m, C - D * 26, C + D * 44, 3.4, "hand_r", size=(18, 90))
    h = C + D * 48
    m.limb("hammer", [(*(h + X * t), a, b, "hand_r") for t, a, b in ((-23, 9.4, 9.4), (-20, 11.4, 11.4), (-9, 11.4, 11.4), (-8, 9.2, 9.2), (8, 9.2, 9.2), (9, 11.4, 11.4), (20, 11.4, 11.4), (23, 9.4, 9.4))], 4 if m.far else 8, up=D, e=.35, caps=(0, 0), fn=4, fr=[1, 6], flat=True, big=1.2)


def torso_p(q):
    L.skin(q)
    muscles(q, L.K[1], L.K[2], .7)
    lava(q, around(q), 17, 1.5, 5, .72)


def head_p(q):
    L.skin(q)
    lava(q, np.c_[q.x + 2, q.y * .8 + q.z * .7], 13, 1., 8, .5 , k=step(247, 252, q.z))
    dot(q, (5.6, -16, 243), 5.4, INK, .8, stretch=(1.3, 1.4, .8), soft=1.5)
    eyes(q, (5.4, -16, 242.6), 2.9, "#ffa52e", "#fff2b8", stretch=(1.4, 2, .85), glows=1., big=1.25)
    brush(q, [(1, -19, 243.6), (5, -17, 247), (11, -12, 249.6)], 2., L.K[1], 1.)
    f, X_ = step(.2, -.1, q.N[:, 1]), np.abs(q.x)
    y = q.z - (228.4 + .055 * X_ ** 2)
    m = f * step(9.6, 8.6, X_) * step(2.9, 2.4, np.abs(y))
    q.mix(INK, f * step(10.6, 9.8, X_) * step(3.7, 3.1, np.abs(y)))
    glow(q, m, "#ff8a1e", None)
    t = m * step(.0, .3, np.sign(y) * (np.abs(y) - 2.4 * np.abs(q.x / 2.6 % 1 - .5) * 1.7))
    q.mix("#fff0c8", t)


L2 = lambda q: L.skin(q, 5)
PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, 0, 1, .7), hand=lambda q: (L.hand(q), lava(q, along(q, 30, 20), 9, .8, 3, .4)), thumb=L2, leg=lambda q: L.leg(q, 1, None, .7), foot=lambda q: (L2(q), q.mix(INK, .7 * step(.02, .008, np.abs(q.S * 7 % 1 - .5) / 7) * step(.8, .85, q.T))), head=head_p, nose=L2,
             horn=lambda q: bone(q, "#b39a80", "#4a3530", "#f2e2c4", 5), ear=lambda q: (L2(q), q.mix("#9a4a38", .7 * step(.22, .1, np.abs(q.S - .5)))), skirt=lambda q: (cloth(q, "#5e3a2c", "#2a1716", "#8c5c44", 8, 4, 1.), torn(q, "#1c1012", .9, .7), edge(q, (q.T - .06) * 40, 1.8, "#3a2320", "#7d5646")),
             tail=lambda q: (L2(q), lava(q, along(q, 16, 70), 10, .8, 4, .5)), arrow=lambda q: (L2(q), q.mix(L.K[2], .6 * step(.3, .42, np.abs(q.S - .5)))), shaft=lambda q: L.shaft(q, .95),
             hammer=lambda q: (L.metal(q, 3), mace_rings(q, (.33, .67), .012), q.mix(L.M[2], .7 * step(.06, .02, np.abs(q.S * 4 % 1 - .0) % 1))))
make_monster("cinder_imp", "hero", 140, (2000, 250), shape, PAINT, apart=("hammer", "shaft"), sizes={"thigh": (.58, 1.05), "calf": (.58, 1.05), "head": 1.6, "neck_01": .8, "hand": 1.1})
