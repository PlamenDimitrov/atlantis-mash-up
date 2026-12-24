"""Frost Giant: a colossal Jotunn of grey rock with ice blocks on shoulders, forearms and shins and a beard of icicles."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

RK = ("#6f7884", "#2b323c", "#b1bcc6")
L = Look(metal=STEEL, skin=RK, trim=("#8c98a2", "#e4eef2"), leather=HIDES, crack=0)
W_ = [(124, -1, 24, 19, 19), (134, -2, 27, 22, 20), (147, -4, 27, 24, 19), (160, -4, 31, 25, 21), (174, -3, 38, 27, 26), (188, 0, 44, 27, 30), (200, 3, 42, 21, 29), (211, 3, 30, 16, 24), (219, 0, 18, 13, 17), (229, -3, 12, 10, 12)]


def shape(m):
    torso(m, 1.04, 1.03, W_, n=18, big=1.3)
    arms(m, 2.05, n=12, fore=1.02)
    fists(m, 2.3)
    legs(m, 1.62, n=12, low=1.1)
    feet(m, 1.85)
    human_head(m, 1.12, 14)
    m.limb("brow", [(x, y, 250.5, 3, 2.4, "head") for x, y in ((-12.6, -9), (-7, -16.4), (0, -18), (7, -16.4), (12.6, -9))], 6, up=(0, 0, 1), caps=(1, 1), size=(20, 40), skip=True)
    beard(m, 1.18, 34, 1.1, 11, dy=-1)
    for x, z, l, y in ((3, 199, 24, -20), (8.5, 206, 22, -19), (13, 216, 20, -14)):
        m.horn("icicle", [(x, y, z + 12, 3.6), (x * 1.02, y - 2.4, z, 3.2), (x * .95, y - 4.4, z - l * .8, .2)], lambda p, *_: {"head": .7, "neck_02": .3}, n=5, size=(18, 36), fr=[0, 2], skip=x == 8.5)
    ices(m, [((36, 6, 212), (50, 6, 252), 13, "clavicle_l", True, True), ((44, 2, 204), (80, -4, 232), 13, "clavicle_l", True, True), ((44, 14, 204), (72, 26, 232), 11, "clavicle_l", True, False), ((38, -8, 204), (56, -26, 226), 9, "clavicle_l", True, False), ((27, 14, 212), (32, 30, 242), 9.5, "spine_05", True, False),
             ((15, 24, 198), (22, 50, 218), 9, "spine_05", True, False), ((17, 25, 178), (26, 48, 190), 7.5, "spine_04", True, False)])
    m.limb("block", [(47.5, 2, 169, 12, 13, "lowerarm_l"), (51, -2, 165, 21, 22, "lowerarm_l"), (58, -10.5, 156.6, 20, 21, "lowerarm_l"), (64, -18, 149, 14, 15, "lowerarm_l")], 7, up=(.6, .5, .6), mirror=True, caps=(1, 1), flat=True, size=(110, 70), fn=5, fr=[0, 1, 3])
    m.limb("shin", [(17.4, -4, 66, 13, 14, "calf_l"), (17.6, -3, 58, 18.6, 21, "calf_l"), (18.8, 0, 30, 18, 20, "calf_l"), (19.2, 1, 16, 14.6, 16, "calf_l")], 7, up=(.2, -1, 0), plane=(0, 0, -1), mirror=True, caps=(1, 1), flat=True, size=(110, 70), fn=5, fr=[0, 1, 3])
    f = "lowerarm_l"
    ices(m, [((62, 2, 162), (84, 14, 196), 10, f, True, True), ((68, -8, 152), (94, -4, 172), 9, f, True, False), ((54, 10, 168), (64, 26, 198), 8, f, True, False), ((18, -20, 52), (19, -30, 82), 8, "calf_l", True, True), ((30, -10, 50), (40, -14, 76), 7.5, "calf_l", True, False), ((32, 4, 34), (46, 8, 54), 6.5, "calf_l", True, False)])
    skirt(m, [(147, -3, 32, 27, 25), (126, -3, 38, 29, 31), (88, -4, 42, 31, 33)], 13, jag=34, fn=6)
    belt(m, 1.32, 1.36, True, 149, 24)


def rock(q, seed=2):
    tone(q, *RK, seed, 12, .9)
    d, who = cracks(np.c_[q.x + .6 * q.y, q.z + .4 * q.y], 17, seed)
    q.mix(RK[1], .75 * step(.9, .2, d)), q.mix(RK[2], .35 * step(.72, .9, who)), q.mix(RK[1], .3 * step(.25, .1, who))
    q.mix(ICE[0], .7 * step(.62, .78, noise(q.P, 13, seed + 5)) * step(1.6, .6, d))


def torso_p(q):
    rock(q), muscles(q, RK[1], RK[2], 1.)
    k = step(.58, .7, noise(q.P, 12, 6)) * step(24, 32, np.abs(q.x) + .5 * np.maximum(0, q.z - 180))
    over(q, k, lambda q: ice_p(q, 0, 9))


def head_p(q):
    rock(q, 5)
    head_space(q, 1.12)
    human_face(q, RK[1], RK[2], LIT, 1., "#3a424e", r=2.1)
    brush(q, [(1.5, -17, 249), (7, -15, 252), (12, -8, 252)], .9, RK[1], .9), brush(q, [(1.5, -16, 254), (7, -14, 256.4)], .8, RK[1], .8)


bl = lambda q: ice_p(q, .12, 15, 4)
PAINT = dict(torso=torso_p, arm=lambda q: (rock(q, 3), limb_lines(q, RK[1], RK[2], .9)), hand=lambda q: (L.hand(q), q.mix(RK[1], .4 * step(.55, .75, noise(q.P, 5, 2)))), thumb=lambda q: rock(q, 4), leg=lambda q: (rock(q, 6), limb_lines(q, RK[1], RK[2], .9, False)), foot=lambda q: (rock(q, 7), q.mix(INK, .7 * step(.02, .008, np.abs(q.S * 7 % 1 - .5) / 7) * step(.82, .87, q.T))),
             head=head_p, nose=lambda q: rock(q, 5), brow=lambda q: rock(q, 8), beard=lambda q: (beard_p(q, ("#86c4e2", "#2c6c98", "#e6f9ff"), 11), q.mix("#ffffff", .3 * step(.5, .9, q.T))), icicle=lambda q: (q.base(ICE[0]), q.mix(ICE[1], .6 * step(.3, .45, np.abs(q.S * 5 % 1 - .5)) + .5 * step(.3, 0, q.T)), q.mix("#f2fcff", .8 * step(.2, .05, np.abs(q.S * 5 % 1 - .5)) + .6 * step(.6, 1, q.T))),
             ice=lambda q: shard(q, .12), block=bl, shin=bl, skirt=lambda q: (hair(q, PALE, 13, 6, 3), torn(q, PALE[1])), belt=lambda q: L.belt(q, 20), buckle=L.plate)
make_monster("frost_giant", "hero", 400, (5000, 600), shape, PAINT, apart=("ice",), sizes={"head": 1.1, "neck_02": 1., "hand": 1.05, "thigh": (.84, 1.), "calf": (.84, 1.)}, shift={"head": (0, -4, -6)})
