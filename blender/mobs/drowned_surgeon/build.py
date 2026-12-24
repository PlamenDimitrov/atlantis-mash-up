"""Drowned Surgeon: a grey dead ship doctor with glowing eyes, a long pale dirty apron, a doctor bag and a huge bone saw."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=GREY, trim=GOLD, leather=BOOT, crack=0)
R = 1.14
HB = ("#5a625e", "#23292a", "#93a09a")
AP = ("#e2d6b4", "#857552", "#fff8e0")
D = unit((-.62, -.44, -.62))


def shape(m):
    torso(m, 1.02, 1.0, MAN_)
    arms(m, 1.06)
    cuff_big(m, 1.04)
    fists(m, 1.28)
    legs(m, 1.02, 8, low=1.14)
    boot_tops(m, .98)
    feet(m, 1.24)
    human_head(m, R, 14)
    tri(m, R, 249, 1.05, 1.0)
    long_hair(m, R, 212, jag=10)
    collar_up(m, 1.05, 1.05, 225)
    sea_coat(m, 1.04, 1.02, 50, 14, 10, gap=48)
    skirt(m, [(152, -2.4, 23, 18.4, 14), (110, -2.4, 31, 27, 14), (44, -1, 34, 33, 14)], 8, part="apron", arc=(-66, 66), jag=9, fn=4, fr=[0, 2], big=1.3)
    belt(m, .96, .98, True, 151, 10)
    P = {"pelvis": .8, "thigh_l": .2}
    m.limb("bag", [(35, -14, z, a, b, P) for z, a, b in ((140, 6, 12), (138, 9, 14.5), (112, 10, 15.5), (110, 8, 14))], 8, up=(1, -.3, 0), plane=(0, 0, -1), caps=(1, 0), e=.35, size=(90, 40), big=1.2, fn=4, fr=[0, 3])
    m.limb("handle", [(35, y, z, 1.6, 1.6, P) for y, z in ((-21, 139), (-19, 147), (-9, 147), (-7, 139))], 4, up=(1, 0, 0), size=(10, 30), skip=True)
    # The saw.
    w = "hand_r"
    X = unit(np.cross(D, (.45, -.85, .2)))
    if X[2] < 0:
        X = -X
    p = lambda u, t: tuple(C + X * u + D * t)
    T = np.linspace(100, 30, 11)
    pts = [(9, 22), (9, 104), (-8, 108)] + [(-13 if i % 2 else -8, t) for i, t in enumerate(T)] + [(-9, 22)]
    m.slab("saw", pts if not m.far else [(9, 22), (9, 104), (-12, 106), (-11, 22)], C, X, D, 2., on(w), mid=(0, 62), size=(40, 120), big=1.3)
    m.limb("spine", [(*p(9, t), 2.6, 3, w) for t in (18, 84)], 5, up=tuple(X), caps=(1, 1), size=(16, 70), skip=True)
    m.limb("grip", [(*p(u, t), 3, a, w) for u, t, a in ((9, 26, 5), (10, 8, 3.4), (6, -10, 3.4), (-3, -12, 3.4), (-8, 0, 3.4), (-7, 18, 4.6), (0, 26, 5))], 6, up=tuple(np.cross(X, D)), caps=(1, 1), size=(24, 90), skip=True)
    if not m.far:
        for c, r in (((-31, -4, 213), 5), ((-38, 4, 207), 5.4), ((32, 6, 214), 5), ((39, -5, 206), 5)):
            s = "l" if c[0] > 0 else "r"
            shell(m, "shell", c, np.array(c) - (26 if c[0] > 0 else -26, 3, 194), r, {"clavicle_" + s: .4, "upperarm_" + s: .6}, high=.8)


def stain(q, seed=3):
    n = noise(q.P, 13, seed)
    q.mix("#9c7a4a", .55 * step(.56, .66, n)), q.mix("#7a4630", .7 * step(.68, .74, noise(q.P, 8, seed + 4)))


def torso_p(q):
    coat_t(q, NAVYC, shirt=AP, open_=13, strap=1)
    f, w = step(.25, 0, q.N[:, 1]), 13 + .10 * np.maximum(0, q.z - 160)
    over(q, f * step(w - .8, w - 1.4, np.abs(q.x)) * step(196, 195, q.z) * step(190, 172, q.z) * 0, stain)
    over(q, f * step(190, 193, q.z - .5 * np.abs(q.x)) * step(9, 8.4, np.abs(q.x)), L.skin)


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=HB, brow="#3c4c4a", lips="#4c5c60", old=True)
    eyes(q, (4.8, -14.5, 241), 1.9, "#7ff5e6", "#ffffff", socket="#2c4446", stretch=(1.2, 2, .8), glows=1., big=1.7)


PAINT = dict(torso=torso_p, arm=lambda q: (coat_arm(q, NAVYC), weed(q, 1, 5, step(.4, .2, q.T)), rips(q, 8, 16, step(.3, .36, q.T) * step(.62, .56, q.T))), cuffb=lambda q: cuff_c(q, NAVYC), hand=lambda q: (cloth(q, "#c9b48c", "#6f5b40", "#efdfb8", 3, 3, .5), q.mix(INK, .6 * step(.3, .45, np.abs((q.T * 5 + q.S) % 1 - .5)))), thumb=L.skin, leg=lambda q: sea_leg(q, CHAR), boottop=lambda q: (boot_top(q), weed(q, 1, 4)), foot=boot_f, head=head_p, nose=L.skin, hat=hat_c, brim=lambda q: (hat_b(q), weed(q, .9, 5, step(.9, .6, q.T))), hair=lambda q: hair(q, HB, 13, 4, 1, .8), collar=lambda q: (cloth(q, *NAVYC, 4, 6, .5), L.trim(q, (q.T - .9) * 14, 1.2)), coat=lambda q: (coat_low(q, NAVYC), rips(q, 6, 22)),
             apron=lambda q: (cloth(q, *AP, 5, 3, .9), stain(q), torn(q, "#7a6a48", .7, .85), edge(q, (np.abs(q.S - .5) - .475) * 80, .8, AP[1])), belt=L.belt, buckle=L.plate, bag=lambda q: (L.hide(q), L.trim(q, (q.T - .42) * 40, 1.1), q.mix(GOLD[1], step(3.6, 3.2, np.maximum(np.abs(q.S * 2 % 1 - .5) * 45, np.abs(q.T - .5) * 40))), q.mix("#4fae9c", .6 * step(.6, .7, noise(q.P, 8, 3)))), handle=L.hide, shell=shell_c,
             saw=lambda q: (steel(q, "#b9c4c8", "#5a666c", "#ffffff"), q.mix(RUST[0], .85 * step(.52, .62, noise(q.P, 9, 6))), q.mix("#f4fafc", .7 * step(.24, .14, q.S))), spine=lambda q: brass(q, 3, COPPER), grip=lambda q: (wood(q, *GUNWOOD), rivets(q, q.T * 90, (q.S % .5 - .25) * 24, 15, 1.4, GOLD[1])))
make_monster("drowned_surgeon", "hero", 240, (3000, 400), shape, PAINT, apart=("hat", "brim", "saw", "spine", "grip"))
