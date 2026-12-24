"""Praetorian of Cinders: a golden guard with a dark purple cape and crest and a long spear."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#d09a34", "#6a4218", "#fff0b0"), skin=("#6a4a58", "#2c1c2a", "#a07c8c"), trim=("#f4cd66", "#fffbe0"), crack=.12)
PU = ("#4b2f5e", "#1d1129", "#8d64a4")
C = right(HAND)
D = unit((-.05, -.02, 1))


def shape(m):
    torso(m, 1.08, 1.07, add=1.6, chest=1.08, n=16)
    arms(m, 1.14, fore=1.18)
    fists(m, 1.22)
    legs(m, 1.1, low=1.25)
    feet(m, 1.22)
    helmet(m, 1.08, 16)
    crest(m, 1.08, high=20, thick=4, n=11)
    roman_shoulders(m, 1.2, c=(35, 3, 206))
    m.limb("collar", [(0, 0, 219, 15, 14, None, dict(bb=16)), (0, 1, 210, 25, 17, None, dict(bb=20))], 12, W=torso_w, plane=(0, 0, -1), size=(80, 14), both=True, skip=True)
    skirt(m, [(150, -2, 24.5, 19.5, 18.5), (131, -2, 30, 22, 21.5), (98, -3, 36.5, 26, 25)], 18, fn=6)
    belt(m, 1.03, 1.)
    m.dish("knee", (17.8, -15.4, 73), (.1, -1, .15), 9.4, 12, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    cape(m, 1.04, 42, 20)
    T = "hand_r"
    m.limb("shaft", [(*(C + D * t), r, r, T) for t, r in ((-129, .3), (-119, 3.8), (-113, 2.8), (112, 2.8), (113, 4), (120, 4))], 7, size=(18, 230), fn=3, fr=[0, 2, 5])
    t = C + D * 118
    X = unit(np.cross(D, (0, -1, 0)))
    m.slab("tip", [(-3, 0), (-5, 8), (-10, 20), (-7, 40), (0, 66), (7, 40), (10, 20), (5, 8), (3, 0)], t, X, D, 3, on(T), big=1.4, mid=(0, 26))


def cape_p(q):
    cloth(q, *PU, 8, 5, 1.)
    L.trim(q, (np.abs(q.S - .5) - .465) * 110, 1.6)
    torn(q, "#170d1c", .8, .85)
    glow(q, .8 * step(.97, 1.02, q.T + .1 * noise(q.P, 5, 7)), HOT, None)


def torso_p(q):
    L.cuirass(q, 0)
    f = step(.1, -.1, q.N[:, 1])
    r = np.hypot(q.x, q.z - 197)
    q.mix(INK, f * step(6.2, 5.4, r)), q.mix("#8d3fae", f * step(5, 4.4, r)), q.mix("#e2b0f2", f * step(2.4, 1.2, np.hypot(q.x + 1.4, q.z - 198.6))), L.trim(q, np.where(f > .5, r - 6, 99), 1.)


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, .33, .58), hand=L.glove, thumb=L.metal, leg=lambda q: L.leg(q, .52, PU), foot=L.boot, helm=L.helm, crest=lambda q: L.feathers(q, PU[0], PU[1], PU[2], 26), pauldron=L.bands, plate=L.bands, collar=lambda q: (L.metal(q), L.trim(q, (q.T - .12) * 14)), skirt=lambda q: L.strips(q, 16, ("#5e2a3c", "#28101c", "#98566e")), belt=L.belt, buckle=lambda q: (L.plate(q), q.mix("#8d3fae", step(.16, .13, np.hypot(q.S - .5, q.T - .5)))),
             knee=L.plate, cape=cape_p, shaft=lambda q: (L.shaft(q, .955), q.mix("#6a4218", 0)), tip=lambda q: (L.metal(q, 3), q.mix("#fff6c8", .8 * step(.30, .42, np.abs(q.S - .5))), q.mix(L.M[1], .7 * step(.03, .01, np.abs(q.S - .5))), glow(q, .9 * step(.045, .015, np.abs(q.S - .5)) * step(.12, .2, q.T) * step(.8, .7, q.T), HOT, HOT_L)))
make_monster("praetorian_of_cinders", "hero", 250, (3500, 400), shape, PAINT, apart=("crest", "shaft", "tip"))
