"""Shield Maiden: a blonde warrior in chain mail and leather, long stiff braid, round shield and spear."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=STEEL, skin=("#dba683", "#8a5442", "#fbdcbc"), trim=("#8c98a2", "#e4eef2"), leather=HIDES, crack=0)
BLOND = ("#d9ae55", "#7d5423", "#ffe9a0")
SLIM = [(124, -1, 18.5, 12, 14.5), (134, -1, 20.5, 14, 16), (147, -2, 16, 12, 11.5), (160, -2, 18.5, 13.5, 12), (174, -2, 23.5, 19, 14), (186, -1, 26, 18.5, 15.5), (198, 1, 25, 14, 15.5), (208, 2, 15.5, 9.5, 12), (216, 1, 8.6, 7.6, 8.6), (229, -1, 7.8, 7.2, 8.4)]


def shape(m):
    torso(m, 1.03, 1.03, SLIM)
    arms(m, 1., fore=1.08)
    fists(m, 1.08)
    legs(m, 1.02, low=1.1)
    feet(m, 1.14)
    human_head(m, 1.0, 12)
    m.limb("hair", [(0, 0, 263, 6, 5.5, "head", dict(bb=6.5)), (0, -.6, 255, 12.2, 11.6, "head", dict(bb=14.8)), (0, 0, 243, 13.6, 11.4, "head", dict(bb=16.8)), (0, 1, 228, 12.6, 8, "head", dict(bb=15.4)), (0, 2, 217, 9, 5, {"head": .6, "neck_01": .4}, dict(bb=13))], 12, plane=(0, 0, -1), arc=(44, 316), both=True, caps=(2, None), size=(90, 56), fn=5, fr=[0, 2, 4])
    m.limb("braid", [(0, 14, 244, 4.4, 4, "head"), (0, 19, 230, 6.4, 5, "head"), (0, 24, 214, 6.2, 5, "spine_05"), (0, 27, 196, 5.8, 4.8, "spine_05"), (0, 26, 178, 5, 4.4, "spine_05"), (0, 24.5, 164, 3.4, 3.2, "spine_05"), (0, 24, 152, 4, 3, "spine_05"), (0, 23.5, 143, .4, .4, "spine_05")], 6, up=(0, 1, 0), size=(30, 100), fn=3, fr=[1, 4, 7])
    fur_collar(m, 1.05, 1.02, 201, 9)
    m.dish("plate", (40, 3, 189), (.88, -.05, .45), 11, 14, 5, on("upperarm_l"), n=8, rings=(0, 1), lip=4, up=(0, -1, 0), mirror=True, skip=True)
    skirt(m, [(149, -2, 21, 16.4, 16), (126, -2, 27, 20, 20), (94, -3, 33, 24, 24)], 12, jag=5, fn=5)
    belt(m, .9, .92)
    cuffs(m, 60, 11.4)
    round_shield(m, 32)
    d = unit((-.05, -.03, 1))
    m.limb("pole", [(*(C + d * t), r, r, "hand_r") for t, r in ((-134, .4), (-126, 3), (-124, 2.4), (92, 2.4))], 6, caps=(None, None), size=(16, 190), fn=3, fr=[0, 3])
    X = unit(np.cross(d, (0, -1, 0)))
    m.slab("tip", [(-2.6, 0), (-3.4, 9), (-7.5, 18), (-5, 36), (0, 54), (5, 36), (7.5, 18), (3.4, 9), (2.6, 0)] if not m.far else [(0, 0), (-7.5, 18), (0, 54), (7.5, 18)], C + d * 90, X, d, 2.4, on("hand_r"), mid=(0, 22), size=(20, 60))


def torso_p(q):
    mail(q)
    over(q, step(190, 193, q.z), L.hide)
    f = step(.1, -.1, q.N[:, 1])
    d, _ = line(np.c_[np.abs(q.x), q.z], [(0, 170), (13, 168), (25, 176)])
    q.mix(INK, .55 * f * step(2, .5, d))
    for s in (1, -1):
        d, _ = line(np.c_[q.x * s, q.z], [(26, 206), (0, 178), (-22, 154)])
        over(q, step(2.8, 2.4, d), L.hide), q.mix(INK, .85 * step(.5, .2, np.abs(d - 2.7)))


def head_p(q):
    L.skin(q)
    human_face(q, L.K[1], L.K[2], "#3c6f94", 0, "#b5524c", r=1.7, brow=False)
    brush(q, [(1.8, -16, 243.8), (5, -14.5, 245.4), (9.5, -11.5, 244)], .9, "#8a5a28", .95)
    brush(q, [(1.6, -16, 241.6), (5, -14.6, 243.1), (8.6, -12, 242)], .7, INK, .9)
    over(q, np.maximum(step(249.5, 251, q.z + .06 * q.x ** 2 * .5), step(-3, 0, q.y)), lambda q: locks(q, 16))


def locks(q, n):
    q.base(BLOND[0])
    s = np.abs((q.S * n + .25 * np.sin(q.T * 9)) % 1 - .5)
    q.mix(BLOND[1], .8 * step(.3, .47, s)), q.mix(BLOND[2], .7 * step(.18, .04, s)), q.shade(.86 + .2 * step(-.5, .6, q.N[:, 2]))


def braid_p(q):
    locks(q, 5)
    k = np.abs((q.T * 9 + np.abs(q.S * 2 % 1 - .5) * 1.6) % 1 - .5)
    q.mix(BLOND[1], .95 * step(.34, .47, k)), q.mix(BLOND[2], .5 * step(.2, .04, k))
    over(q, step(.03, .02, np.abs(q.T - .78)), L.hide)


PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, 0, 1.), over(q, step(.36, .35, q.T), L.hide), L.trim(q, (q.T - .36) * 80, 1.), L.wraps(q, .6)), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1, ("#574237", "#251a17", "#8b6d5a")), L.wraps(q, .6)), foot=L.hide, head=head_p, nose=L.skin, hair=lambda q: locks(q, 17), braid=braid_p,
             collar=lambda q: hair(q, PALE, 18, 5, 2), plate=lambda q: (L.hide(q), L.trim(q, (np.hypot(q.S - .5, q.T - .5) - .43) * 28)), skirt=lambda q: (mail(q, np.c_[q.S * 190, q.z]), over(q, step(.78, .8, q.T), L.hide), L.trim(q, (q.T - .79) * 55, .9)), belt=L.belt, buckle=L.plate, cuff=lambda q: hair(q, PALE, 10, 3, 1),
             shield=lambda q: planks(q, L, 32), shield_back=lambda q: wood(q), boss=L.plate, pole=lambda q: pole_p(q, L, (.52, .64)), tip=lambda q: (L.metal(q, 3), q.mix(L.M[2], .8 * step(.3, .44, np.abs(q.S - .5))), q.mix(L.M[1], .8 * step(.04, .015, np.abs(q.S - .5)))))
make_monster("shield_maiden", "hero", 190, (2500, 250), shape, PAINT, apart=("pole", "tip"))
