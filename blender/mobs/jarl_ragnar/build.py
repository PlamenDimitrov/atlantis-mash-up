"""Jarl Ragnar: the lord of the fjord in heavy iron and gold, ice on his shoulders, with a long glowing sword of ice."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=("#64788a", "#1f2a37", "#bdd1de"), skin=MAN, trim=("#a88647", "#f1d995"), leather=HIDES, crack=0, eye=LIT)
D = unit((-.62, -.46, -.55))
BLUE = ("#2f6690", "#112a45", "#6ea9cf")


def shape(m):
    torso(m, 1.16, 1.1, add=1.6, chest=1.08, n=18)
    arms(m, 1.3, fore=1.2, n=12)
    fists(m, 1.42)
    legs(m, 1.24, low=1.2, n=12)
    feet(m, 1.42)
    human_head(m, 1.08, 14)
    cap(m, 1.08, peak=5, n=16)
    bull_horns(m, [(12, -2, 250, 6), (24, -3, 250, 5.8), (33, -5, 258, 4.8), (35, -8, 271, 3.4), (30, -11, 284, .3)], n=8)
    beard(m, 1.1, 40, 1.08, 11)
    cape(m, 1.14, 34, 26, n=16)
    fur_collar(m, 1.24, 1.2, 199, 12, 16)
    roman_shoulders(m, 1.36, c=(37, 3, 206))
    ices(m, [((40, 6, 218), (47, 8, 254), 9, "clavicle_l", True, True), ((48, 2, 212), (74, -2, 240), 9, "clavicle_l", True, True), ((44, 16, 210), (60, 30, 236), 8, "clavicle_l", True, False), ((44, -10, 212), (58, -24, 232), 6.5, "clavicle_l", True, False), ((54, 4, 202), (78, 6, 212), 6.5, "clavicle_l", True, False)])
    skirt(m, [(150, -2, 27, 22, 20), (128, -2, 33, 24.5, 23.5), (92, -3, 40, 29, 28)], 18, jag=8, fn=6)
    belt(m, 1.12, 1.12, True, 149, 17)
    m.dish("knee", (17.8, -16.5, 73), (.1, -1, .15), 11, 14, 6, on("calf_l"), n=10, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    m.dish("elbow", (50, 6, 170), (.55, .75, .35), 9, 10, 5, on("lowerarm_l"), n=8, rings=(0, 1), lip=4, mirror=True, skip=True)
    round_shield(m, 40, 18, 10)
    X = unit(np.cross(D, (.3, -.9, .35)))
    pts = [(-6, 10), (-10, 26), (-8.6, 60), (-11, 74), (-8, 100), (-9, 116), (0, 146), (9, 112), (7.6, 92), (10.6, 66), (8.4, 40), (9.6, 24), (6, 10)]
    m.slab("blade", pts if not m.far else [(-6, 10), (-10, 60), (0, 146), (10, 60), (6, 10)], C, X, D, 3.6, on("hand_r"), mid=(0, 66), size=(40, 170))
    sword(m, "hand_r", C, D, (.3, -.9, .35), 20, 5, part="core", guard=18, hilt=12, r=2.9)
    for s in (1, -1):
        m.crystal("shards", C + D * 14 + X * s * 6, C + D * 34 + X * s * 24, 4.2, on("hand_r"), skip=True)


def torso_p(q):
    L.cuirass(q, 0)
    f = step(.1, -.1, q.N[:, 1])
    d, _ = line(np.c_[np.abs(q.x), q.z], [(0, 158), (13, 172), (13, 188), (0, 196)])
    L.trim(q, np.where(f > .5, d, 99), 1.3)
    runes(q, np.c_[q.x, q.z], ((0, 176, 20, 1),), 1.2, f)


def blade_p(q):
    ice_p(q, .6, 13, 5, ("#62c6f0", "#2277b0", "#e8fbff"))
    s = np.abs(q.S - .5)
    q.mix(LIT_L, .8 * step(.33, .46, s)), q.mix("#1c6ca4", .6 * step(.05, .02, s))
    runes(q, np.c_[(q.S - .5) * 21, -q.T * 136], ((0, -38, 13, 0), (0, -56, 13, 6), (0, -74, 13, 1), (0, -92, 13, 3)), .9)
    q.G[:] = np.maximum(q.G, .5 + .4 * step(.3, .46, s))


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, .34, .58), hand=L.glove, thumb=L.metal, leg=lambda q: L.leg(q, .52, ("#38434f", "#161c24", "#6a7a89")), foot=L.boot, head=lambda q: viking(q, L, LIT, 1., 1.08, old=True, hairs=("#c3ccd2", "#6f7d88", "#f5fafc")), nose=L.metal, cap=lambda q: cap_p(q, L), horn=lambda q: bone(q, "#c9b78f", "#54402c", "#f8eed0", 7), beard=lambda q: beard_p(q, n=13, knots=(.74,)),
             cape=lambda q: (cloth(q, *BLUE, 9, 5, 1.), torn(q, BLUE[1], .8), L.trim(q, (np.abs(q.S - .5) - .475) * 110, 1.5), q.mix("#d3eaf5", .55 * step(.78, 1, q.T) * step(.4, .7, noise(q.P, 8, 5)))), collar=lambda q: hair(q, PALE, 20, 5, 3), pauldron=L.bands, plate=L.bands, ice=lambda q: shard(q, .35), skirt=lambda q: (L.strips(q, 16),), belt=lambda q: L.belt(q, 18), buckle=L.plate, knee=L.plate, elbow=L.plate,
             shield=lambda q: (planks(q, L, 40), L.trim(q, (np.hypot(q.S - .5, q.T - .5) - .2) * 85, 1.6), runes(q, np.c_[(q.S - .5) * 85, (.5 - q.T) * 85], ((17, 17, 13, 1), (-17, 17, 13, 0), (17, -17, 13, 6), (-17, -17, 13, 2)), 1.)), shield_back=lambda q: wood(q), boss=L.plate, blade=blade_p, core=blade_p, hilt=L.hilt, guard=L.metal, shards=lambda q: shard(q, .9))
make_monster("jarl_ragnar", "hero", 320, (5000, 600), shape, PAINT, apart=("horn", "ice", "blade", "core", "hilt", "guard", "shards"))
