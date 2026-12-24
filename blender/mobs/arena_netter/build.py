"""Arena Netter: a retiarius with bronze shoulder guard, trident and a folded net of hot chain."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(crack=.25)
C = right(HAND)
D = unit((-.10, -.03, 1))


def shape(m):
    torso(m, 1.04, 1.02, chest=1.05)
    arms(m, 1.08, fore=1.12)
    fists(m, 1.15)
    legs(m, 1.02, low=1.12)
    feet(m, 1.1)
    helmet(m, 1.06, 14)
    brim(m, 1.0, 249, wide=17.5) if not m.far else None
    m.limb("fin", [(0, -15, 262, 1.6, 4, "head"), (0, -4, 268, 1.8, 6, "head"), (0, 8, 264, 1.8, 5, "head"), (0, 14, 252, 1.4, 2, "head")], 4, up=(0, 0, 1), caps=(1, 1), size=(18, 40), skip=True)
    roman_shoulders(m, 1.12, c=(34, 3, 206), mirror=False)
    m.dish("collar", (24, 0, 217), (-.75, -.1, .6), 9, 15, 3, on("clavicle_l"), n=8, rings=(0, 1), lip=2, up=(0, -1, 0), skip=True)
    skirt(m, [(150, -2, 23, 18, 17), (130, -2, 28.5, 20.5, 20), (100, -3, 34, 24, 24)], 14, jag=17, fn=5)
    belt(m, .96, .93, True, 149, 15)
    a, b = C - D * 134, C + D * 92
    shaft(m, a, b, 2.6, "hand_r", part="pole", size=(16, 200))
    X = unit(np.cross(D, (0, -1, 0)))
    T = "hand_r"
    m.limb("fork", [(*(b - D * 4), 3.6, 3.6, T), (*(b + D * 6), 4.4, 4.4, T), (*(b + D * 14), 2.4, 2.4, T), (*(b + D * 38), 2.2, 2.2, T), (*(b + D * 40), 5.6, 1.8, T), (*(b + D * 58), .2, .2, T)], 5, size=(20, 70), fn=3, fr=[0, 3, 5])
    for s in (1, -1):
        p = [b + D * 8, b + D * 12 + X * s * 11, b + D * 22 + X * s * 17, b + D * 36 + X * s * 17, b + D * 38 + X * s * 17.5, b + D * 54 + X * s * 16]
        m.limb("fork", [(*q, r, r * .6 if r > 3 else r, T) for q, r in zip(p, (2.6, 2.6, 2.4, 2, 4.8, .2))], 5, size=(20, 70), up=(0, -1, 0), fn=3, fr=[0, 5])
    # The net: one folded cloth of chain that hangs from the left fist.
    H = HAND
    m.limb("net", [(*(H + (0, 0, 9)), 6, 5, "hand_l"), (*(H + (1, -1, 0)), 8.5, 8, "hand_l"), (*(H + (4, 0, -14)), 8, 7, "hand_l"), (*(H + (10, 3, -42)), 15, 11, "hand_l"), (*(H + (16, 6, -74)), 21, 14, "hand_l"), (*(H + (20, 9, -100)), 25, 16, "hand_l")],
           11, plane=(0, 0, -1), jag=15, caps=(2, None), both=True, fn=5, fr=[0, 2, 5], big=1.3)


def net_p(q):
    q.base("#2a1c1c")
    q.mix("#5a3426", .6 * step(.25, .0, np.abs(q.S * 6 % 1 - .5)))
    u, v = q.S * 15, q.T * 15
    a, b = u + v, u - v
    da, db = np.abs(a % 1 - .5), np.abs(b % 1 - .5)
    for d, t in ((da, b), (db, a)):
        link = step(.20, .13, d)
        q.mix(INK, step(.26, .2, d))
        q.mix("#a8441c", link)
        q.mix("#ff8a2e", link * step(.38, .22, np.abs(t * 2 % 1 - .5)))
        q.mix("#ffd98a", link * step(.18, .06, np.abs(t * 2 % 1 - .5)))
    k = np.maximum(step(.2, .13, da), step(.2, .13, db))
    q.G[:] = .85 * k * step(.05, .3, q.T)


def torso_p(q):
    L.chest(q, .28, (1,))


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, 0, .6), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q), foot=L.sandal, helm=lambda q: L.helm(q), brim=lambda q: (L.metal(q, 5), L.trim(q, (q.T - .9) * 12)), fin=lambda q: (L.metal(q, 6), q.mix(L.M[1], .6 * step(.25, .4, np.abs(q.T * 9 % 1 - .5)))),
             pauldron=L.bands, plate=L.bands, collar=L.plate, skirt=lambda q: (cloth(q, "#6b4034", "#2c1a1a", "#9c6a58", 10, 4, 1.), torn(q, "#1d1214", .8, .8)), belt=L.belt, buckle=L.plate, pole=lambda q: L.shaft(q), fork=lambda q: (metal(q, *IRON, 4), q.mix("#dcd8da", .7 * step(.72, .95, q.T))), net=net_p)
make_monster("arena_netter", "hero", 200, (2500, 250), shape, PAINT, apart=("pole", "fork", "net", "fin"))
