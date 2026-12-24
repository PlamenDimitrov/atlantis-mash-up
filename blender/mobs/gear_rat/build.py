"""Gear Rat: a wide golden rat machine on two short legs, with big ears, teal eyes and a stiff tail that curves up."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

GO = ("#c8963a", "#5a3817", "#ffe79a")
L = Look(metal=GO, skin=GO, trim=("#d9a94c", "#fff0b8"), leather=COPPER, pat="#6f9a86", am=.1, crack=0)
FAT = [(z, y, a * 1.04, f * 1.12, b) for z, y, a, f, b in BIG]


def shape(m):
    torso(m, 1.16, 1.1, FAT)
    arms(m, 1.36, fore=1.2)
    for s in "lr":
        open_hand(m, 1.5, s, 5)
    legs(m, 1.36, low=1.2)
    feet(m, 1.5)
    for x in (-6, 0, 6):
        m.horn("toe", [(22 + x, -34, 5.4, 3.2), (22.6 + x * 1.1, -42, 4.6, 2.6), (23 + x * 1.2, -50, .5, .3)], on("ball_l"), n=4, size=(14, 18), up=(0, 0, 1), skip=True)
    st = [(14, 236, 12, 12, 13), (3, 241, 17.5, 16, 17), (-9, 241, 18, 15, 16), (-20, 236, 13.5, 11.5, 12), (-31, 230, 9, 8, 8.4), (-41, 226.5, 6, 5.6, 6)]
    m.limb("head", [(0, y, z, a, b, "head", dict(bb=c)) for y, z, a, b, c in st], 12, up=(0, 0, 1), plane=(0, -1, 0), caps=(3, 1.6), big=2., fn=5, fr=[0, 2, 5], e=.92)
    m.limb("snout", [(0, -40, 230.5, 3.4, 3, "head"), (0, -45, 229.5, 3, 2.6, "head")], 6, up=(0, 0, 1), caps=(None, 1.4), size=(16, 10), skip=True)
    m.slab("teeth", [(-4.4, 1), (-4.6, -9), (0, -10), (4.6, -9), (4.4, 1)], (0, -39, 222.6), (1, 0, 0), (0, -.1, 1), 1.4, on("head"), skip=True, size=(16, 18))
    m.dish("ear", (19, 3, 259), (.42, -.86, .28), 12.5, 14, 2, on("head"), n=10, rings=(0, .72, 1), lip=2.5, back=True, mirror=True, fn=4, big=1.4)
    roman_shoulders(m, 1.24, c=(37, 3, 204))
    m.dish("knee", (17.8, -16, 73), (.1, -1, .15), 10, 12, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    m.dish("hip", (27, -2, 112), (1, -.1, .1), 13, 15, 4, on("thigh_l"), n=10, rings=(0, 1), lip=4, mirror=True, skip=True)
    gear(m, "cog", (0, 27, 206), (0, .62, .78), 15, on("spine_05"), 10, 3, 6, skip=True)
    m.limb("tail", [(x, y, z, r, r, "pelvis") for x, y, z, r in curve([(0, 12, 132, 9), (0, 34, 112, 8), (0, 56, 102, 7), (3, 76, 112, 6), (8, 86, 138, 5), (10, 82, 166, 4), (7, 70, 186, 3), (4, 56, 198, .4)], 13)], 7, up=(0, 0, 1), size=(44, 190), fn=3, fr=[0, 4, 8, 12])


def g(q, seed=1):
    L.metal(q, seed)


def torso_p(q):
    g(q), muscles(q, GO[1], GO[2], .8, False)
    x, z, f = np.abs(q.x), q.z, step(.15, -.1, q.N[:, 1])
    k = step(170, 168, z + .10 * x) * step(144, 146, z)
    over(q, k * f, lambda q: metal(q, *COPPER, 5))
    q.mix(INK, .8 * k * f * step(.40, .46, np.abs((z + .12 * x) / 7.5 % 1 - .5)))
    L.trim(q, np.where(f > .5, z - 170 + .10 * x, 99), 1.5), L.trim(q, z - 144, 1.6)
    q.mix(GO[1], .9 * f * step(1.1, .4, x) * step(170, 172, z))
    d = np.hypot(q.x - 17, z - 188)
    q.mix(INK, .85 * f * step(8, 7.2, d)), q.mix(COPPER[0], f * step(6.8, 6.2, d)), q.mix(GO[2], f * step(.9, .4, np.abs(d - 4.4))), q.mix(INK, f * step(2, 1.4, d))
    rivets(q, x, np.where(f > .5, z - 175 + .1 * x, 99), 8, 1.1, GO[2]), rivets(q, x + 4, np.where(f < .5, z - 200, 99), 9, 1.2, GO[2])
    k = step(6.6, 6, x) * step(178, 176, z) * (1 - f)
    q.mix("#2d2422", k), q.mix(COPPER[2], k * step(.2, .38, np.abs(z / 6 % 1 - .5)))


def head_p(q):
    g(q, 6)
    x, y, z = np.abs(q.x), q.y, q.z
    L.trim(q, np.where(z > 238, y - 2.5, 99), 1.), L.trim(q, np.where((y < 2) & (z > 236), x - 5.6 - .05 * (y + 40), 99), .8)
    eyes(q, (12.4, -15.5, 242), 4.2, TEAL, TEAL_L, stretch=(1, 1.4, .95), glows=1., big=1.45)
    brush(q, [(5, -24, 246), (12, -17, 251), (18, -7, 248)], 1.7, GO[1], 1.)
    brush(q, [(1, -45, 222.6), (6, -34, 224.6), (12, -20, 228), (15, -8, 231)], 1.1, INK, .95)
    for a in (0, 1, 2):
        brush(q, [(5, -40, 227 - a), (9.5, -29, 228 + 2.4 * (1 - a)), (14, -19, 230 + 4 * (1 - a))], .5, "#3a2412", .9, thin=False)
    rivets(q, y, x - 16 + .03 * y * 0, 7, 1., GO[2])


def cog_plate(q):
    L.plate(q), gear_mark(q)


def gear_mark(q):
    r, a = disc(q)
    q.mix(INK, .85 * step(.62, .58, r + .06 * np.sign(np.sin(a * 10)))), q.mix(COPPER[0], step(.55, .51, r + .06 * np.sign(np.sin(a * 10)))), q.mix(COPPER[2], .8 * step(.05, .02, np.abs(r - .36))), q.mix(INK, step(.2, .17, r))


def limb_p(q, cut, seed):
    g(q, seed)
    k = step(cut - .06, cut - .05, q.T) * step(cut + .06, cut + .05, q.T)
    q.mix("#2d2422", k), q.mix(COPPER[2], k * step(.22, .4, np.abs(q.T * 34 % 1 - .5)))
    for t in (cut - .07, cut + .07, .95):
        L.trim(q, (q.T - t) * 90, 1.4)
    over(q, step(.8, .81, q.T) * step(.92, .91, q.T), lambda q: metal(q, *COPPER, 3))
    rivets(q, q.S * 56, (q.T - .74) * 90, 11, 1.2, GO[2])


PAINT = dict(torso=torso_p, arm=lambda q: limb_p(q, .5, 2), hand=lambda q: (g(q, 7), q.mix(COPPER[0], step(.3, .25, q.T))), finger=lambda q: (g(q, 8), q.mix(GO[1], .8 * step(.06, .02, np.abs(q.T - .45)))), leg=lambda q: limb_p(q, .5, 3), foot=lambda q: (g(q, 9), mace_rings(q, (.35, .55, .75), .014, GO[1])), toe=lambda q: metal(q, *COPPER, 4),
             head=head_p, snout=lambda q: tone(q, "#a85f4c", "#4e241f", "#e3a48e"), teeth=lambda q: (bone(q, "#efe4c4", "#9c8a66", "#fffdf0"), q.mix(INK, step(.05, .02, np.abs(q.S - .5)))), ear=lambda q: (g(q, 5), over(q, step(.74, .70, disc(q)[0]), lambda q: tone(q, "#a8604c", "#542a24", "#dd9a80", 3, 9, .9)), q.mix(INK, .7 * step(.05, .02, np.abs(disc(q)[0] - .73)))), ear_back=g,
             pauldron=cog_plate, plate=L.plate, knee=lambda q: metal(q, *COPPER, 6), hip=cog_plate, cog=gear_p, tail=lambda q: (metal(q, *COPPER, 5), q.mix(INK, .9 * step(.38, .46, np.abs(q.T * 24 % 1 - .5))), q.mix(COPPER[2], .6 * step(.2, .3, q.T * 24 % 1) * step(.45, .35, q.T * 24 % 1))))
make_monster("gear_rat", "hero", 170, (2500, 250), shape, PAINT, apart=("tail",), sizes={"head": 1.12, "neck_02": 1., "hand": 1.05, "thigh": (.74, 1.), "calf": (.74, 1.)}, shift={"head": (0, -5, -9)})
