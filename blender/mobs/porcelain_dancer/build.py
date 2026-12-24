"""Porcelain Dancer: a white doll in a wide blue skirt with a long curved blade in each hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

L = Look(metal=BRASS, skin=PORC, trim=GOLD, leather=BROWN_, crack=0)
DR = ("#2a52a8", "#122459", "#7ba3ee")
HA = ("#34406e", "#13182f", "#7f90cc")
D = unit((.34, -.42, -.84))


def shape(m):
    torso(m, .98, 1., LADY)
    arms(m, .80, fr=(0, 4, 7))
    fists(m, 1.02)
    legs(m, .84, low=.95)
    feet(m, .95)
    human_head(m, 1.1, 12)
    m.limb("hair", [(0, 0, 262, 6.6, 6, "head", dict(bb=7)), (0, -.6, 254, 13.6, 13.4, "head", dict(bb=16)), (0, 0, 243, 15, 12, "head", dict(bb=18.5)), (0, 2, 230, 13, 7, "head", dict(bb=16)), (0, 3, 222, 8, 4, "head", dict(bb=11))], 12, plane=(0, 0, -1), arc=(42, 318), both=True, caps=(2, None), size=(90, 50), fn=5, fr=[0, 2, 4])
    m.limb("bun", [(0, 11, 258, 6, 6, "head"), (0, 14, 263, 9.6, 9.6, "head"), (0, 17, 269, 9, 9, "head"), (0, 19, 274, 4, 4, "head")], 8, up=(0, -1, .3), caps=(None, 1.4), size=(50, 30), fn=4, fr=[0, 3])
    m.dish("tiara", (0, -13.6, 256), (0, -.8, .6), 9, 5, 2, on("head"), corners=[(-10, -2), (-6, 3), (0, 6), (6, 3), (10, -2), (0, -3)], rings=(0, 1), lip=2, skip=True, size=(24, 14))
    for x, y in ((1, 17), (-1, 12)):
        m.limb("pin", [(-19 * x, y, 262 + 3 * x, 1.5, 1.5, "head"), (19 * x, y, 272 + 3 * x, 1.5, 1.5, "head")], 4, up=(0, 0, 1), caps=(1, 1), size=(8, 40), skip=True)
    shoulder(m, "pauldron", (29, 3, 203), (.7, -.05, .7), 11.5, 13, 6, 8, 6, fn=3)
    skirt(m, [(151, -2, 15.5, 12.6, 12), (143, -2, 26, 22, 22), (124, -2, 40, 36, 37), (100, -2, 53, 48, 50)], 16, fn=7, fr=[0, 3], big=1.1)
    skirt(m, [(144, -2, 26, 22.6, 22.6), (130, -2, 38, 33, 34), (122, -2, 41, 36, 37)], 12, part="over", jag=5, skip=True)
    key(m, (0, 12, 186), .72, long=7, skip=True)
    m.dish("knee", (17.4, -9.5, 72), (.1, -1, .1), 6.6, 8.6, 3, on("calf_l"), n=7, rings=(0, 1), lip=3, mirror=True, skip=True)
    X = unit(np.cross(D, (.35, -.9, .2)))
    pts = [(-3, 4), (-6, 14), (-6.4, 40), (-2, 68), (7, 92), (18, 110), (10, 84), (6, 58), (5.6, 34), (6.6, 14), (3, 4)]
    m.slab("blade", pts if not m.far else [(-3, 4), (-6.4, 40), (18, 110), (6, 40)], HAND, X, D, 1.7, on("hand_l"), mirror=True, mid=(0, 44), size=(36, 130))
    m.slab("guard", [(-3, 8), (-8, 4), (-7, -8), (-12, -26), (-10, -42), (-19, -26), (-15, -6), (-9, 14), (0, 22), (7, 14), (5, 4)], HAND, X, D, 3., on("hand_l"), mirror=True, skip=True, mid=(-7, 3), size=(36, 60))


def torso_p(q):
    porcelain(q, 2, .4)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    top = 172 + np.where(f > .5, .0045 * (x - 11) ** 2 * 3 - 5 * step(6, 0, x), 0)
    k = step(top + .5, top - .5, z)
    over(q, k, lambda q: cloth(q, *DR, 8, 3, .5)), L.trim(q, z - top, 1.2)
    for a in (0, 9):
        L.trim(q, np.where((k > .5) & (f > .5), x - a, 99), .8)
    n = (1 - f) * k
    q.mix(GOLD[1], n * step(.8, .3, np.abs(np.abs(((z / 6) % 2) - 1) * 6 - x)) * step(6.4, 5.8, x))
    d, _ = line(np.c_[x, z], [(0, 183), (7, 192), (17, 206)])
    L.trim(q, np.where(f > .5, d, 99), .8)
    brush(q, [(12, -16, 196), (16, -14, 199), (19, -12, 196)], .8, "#4f7fd0", .9)


def limb_p(q, joint, seed):
    porcelain(q, seed, .6, .7)
    k = step(joint - .05, joint - .04, q.T) * step(joint + .05, joint + .04, q.T)
    over(q, k, lambda q: metal(q, *BRASS, 4)), q.mix(INK, .8 * k * step(.3, .45, np.abs(q.S * 8 % 1 - .5)))
    for t in (joint - .05, joint + .05, .95):
        L.trim(q, (q.T - t) * 90, 1.)


def head_p(q):
    mask_p(q, 1.1, None, "#5c7fd0", 0, "#c0605c")
    brush(q, [(9, -12, 238), (10, -11, 234), (7.6, -13, 231)], .7, "#4f7fd0", .9)
    dot(q, (0, -15.6, 248.5), 1.4, "#4f7fd0")
    over(q, np.maximum(step(251, 251.8, q.z - .02 * q.x ** 2), step(-3.6, -2.4, q.y)), lambda q: hair(q, HA, 14, 4, 2, .5))


def skirt_p(q):
    cloth(q, *DR, 13, 4, .9)
    for i in range(1):
        L.trim(q, (np.abs(q.S * 8 % 1 - .5) - .47) * 34, .9)
    L.trim(q, (q.T - .85) * 70, 1.2)
    k = step(.86, .87, q.T)
    q.mix("#0e1636", .75 * k), q.mix(DR[2], .5 * step(.02, .01, np.abs(q.T - .74 - .03 * np.cos(q.S * 8 * math.tau))))
    L.trim(q, (q.T - .97) * 70, 1.7), L.trim(q, np.where(k > .5, (np.abs(q.S * 16 % 1 - .5) - .48) * 17, 99), .7)


hair_ = lambda q: hair(q, HA, 14, 4, 2, .5)
PAINT = dict(torso=torso_p, arm=lambda q: limb_p(q, .54, 3), hand=lambda q: (porcelain(q, 7, .3), fist_lines(q, PORC[1])), thumb=lambda q: porcelain(q, 7, 0), leg=lambda q: limb_p(q, .52, 5), foot=lambda q: (metal(q, *BRASS, 6), q.mix(PORC[0], step(.3, .27, q.T))), head=head_p, nose=lambda q: porcelain(q, 2, 0), hair=hair_, bun=lambda q: (hair_(q), q.mix(HA[1], .8 * step(.3, .45, np.abs((q.S * 4 + q.T * 2) % 1 - .5)))), tiara=L.metal, pin=L.metal,
             pauldron=lambda q: (porcelain(q, 4, .4, 1.), L.trim(q, (disc(q)[0] - .9) * 13, 1.2)), skirt=skirt_p, over=lambda q: (cloth(q, *DR, 9, 7, .8), q.mix(DR[2], .25), L.trim(q, (q.T - .93) * 30, 1.2)), key=key_p, stem=L.metal, knee=lambda q: (porcelain(q, 3, 0), L.trim(q, (disc(q)[0] - .85) * 8, .9)),
             blade=lambda q: (steel(q, "#b4c0ca", "#5a6673", "#ffffff"), q.mix("#ffffff", .7 * step(.25, .05, q.S))), guard=lambda q: metal(q, *BRASS, 8))
make_monster("porcelain_dancer", "hero", 190, (2500, 250), shape, PAINT, apart=("blade", "guard", "pin", "bun"))
