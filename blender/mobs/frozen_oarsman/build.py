"""Frozen Oarsman: a dead blue rower, both legs in thick blocks of ice, with a broken oar."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=DARK, skin=DEAD, trim=("#7d8994", "#cfdde4"), leather=("#54402f", "#231712", "#86694c"), crack=0)
D = unit((-.36, -.34, .87))


def shape(m):
    torso(m, 1.06, 1.06)
    arms(m, 1.16, fore=1.1)
    fists(m, 1.25)
    legs(m, 1.1, fr=(0, 3, 4))
    human_head(m, 1.05, 12)
    cap(m, 1.05, peak=7)
    beard(m, 1.05, 30, .9)
    fur_collar(m, 1.08, 1.08, 203, 9)
    skirt(m, [(149, -2, 24, 18.5, 17.5), (126, -2, 29, 21, 20), (96, -3, 34, 24, 23)], 12, jag=22, fn=5)
    belt(m, 1.02, 1.)
    bracers(m, 9)
    K = {"calf_l": .5, "foot_l": .5}
    m.limb("block", [(17.6, -2, 76, 9, 10, "calf_l"), (17.8, -2, 73, 14, 14.5, "calf_l"), (18, -2, 46, 13.4, 15.5, "calf_l"), (18.8, -4, 20, 14.5, 19, K, dict(bb=16)), (20, -6, 0, 17.4, 28, "foot_l", dict(bb=18))], 7, plane=(0, 0, -1), mirror=True, caps=(-1, 0), size=(100, 90), flat=True, fn=4, fr=[1, 4])
    ices(m, [((26, -8, 62), (36, -12, 86), 6, "calf_l", True, False), ((13, -14, 56), (12, -23, 78), 5, "calf_l", True, False), ((24, -18, 12), (36, -34, 26), 7, "foot_l", True, False),
             ((-35, 0, 208), (-50, -4, 236), 8, "clavicle_r", False, True), ((-41, 6, 203), (-64, 4, 220), 7, "clavicle_r", False, False), ((-36, -10, 204), (-48, -24, 218), 6, "clavicle_r", False, False), ((55, -4, 160), (66, 8, 172), 5, "lowerarm_l", False, False)])
    m.limb("pole", [(*(C + D * t), r, r, "hand_r") for t, r in ((-70, 4.4), (-64, 4.4), (-62, 2.9), (62, 2.9))], 6, caps=(1, None), size=(20, 130), fn=3, fr=[0, 3])
    X = unit(np.cross(D, (.35, -.9, .2)))
    pts = [(-3, 0), (-12, 18), (-13.5, 62), (-6, 55), (-1, 68), (5, 58), (9, 74), (13.5, 60), (12, 18), (3, 0)]
    if m.far:
        pts = [(-3, 0), (-13, 18), (-13, 62), (9, 72), (13, 18), (3, 0)]
    m.slab("blade", pts, C + D * 56, X, D, 3, on("hand_r"), mid=(0, 34), size=(40, 90))
    if not m.far:
        for x, y, l in ((-12, 30, 15), (11, 38, 18), (11.5, 22, 11)):
            a = C + D * (56 + y) + X * x
            m.crystal("ice", a + (0, 0, 2), a - (0, 0, l), 3, on("hand_r"), mid=.2)


def torso_p(q):
    leather(q, *L.H)
    muscles(q, L.H[1], L.H[2], .6)
    over(q, step(.55, .68, noise(q.P, 12, 9)) * step(196, 190, q.z), L.skin)
    d, _ = line(np.c_[q.x, q.z], [(30, 208), (0, 181), (-28, 152)])
    over(q, step(3.8, 3.4, d), L.metal), q.mix(INK, .85 * step(.5, .2, np.abs(d - 3.7))), rivets(q, q.z, d, 8, 1., "#cfdde4")
    q.mix(ICE[2], .45 * step(.6, .9, noise(q.P, 5, 21)))


def frosty(q, f):
    f(q), q.mix(ICE[2], .5 * step(.55, .9, noise(q.P, 5, 13)))


PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, .2, 1.), L.wraps(q, .64)), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q, 1, ("#3d4a57", "#192029", "#6f8090")), head=lambda q: (viking(q, L, LIT, 1., 1.05, mask=False, lips=DEAD[1], old=True)), nose=L.skin, cap=lambda q: frosty(q, lambda q: cap_p(q, L)), beard=lambda q: beard_p(q, ("#a9bfcd", "#4f6b80", "#eefaff")),
             collar=lambda q: hair(q, PALE, 18, 5, 2), skirt=lambda q: (cloth(q, *L.H, 9, 4, .9), torn(q, "#1a1210"), q.mix(ICE[2], .5 * step(.55, .9, noise(q.P, 6, 3)) * step(.7, .3, q.T))), belt=L.belt, buckle=L.plate, cuff=lambda q: hair(q, PALE, 10, 3, 1),
             block=lambda q: ice_p(q, 0, 19), ice=shard, pole=lambda q: pole_p(q, L, (.42, .58)), blade=lambda q: (wood(q, "#7a5438", "#38211a", "#ab7e56"), q.mix(INK, .7 * step(.03, .01, np.abs(q.S - .5))), q.mix(ICE[2], .5 * step(.55, .9, noise(q.P, 6, 3)))))
make_monster("frozen_oarsman", "hero", 200, (2300, 250), shape, PAINT, apart=("ice", "pole", "blade"))
