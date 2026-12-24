"""Raven Shaman: a sorcerer with the skull of a giant bird as his mask, a cloak of black feathers and a staff with a blue gem."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=("#7d6a4c", "#33281d", "#c8b184"), skin=("#a87a60", "#5a372d", "#d9ab88"), trim=("#b7a37c", "#f0e2bd"), leather=("#59402f", "#251812", "#8d6a4c"), crack=0)
SK = ("#d9cdb0", "#75634a", "#fbf5e2")


def shape(m):
    torso(m, 1., 1.)
    arms(m, 1.05)
    fists(m, 1.1)
    legs(m, 1.02)
    feet(m, 1.12)
    m.limb("mask", [(0, 11, 238, 9, 13, "head", dict(bb=13)), (0, 3, 242, 13.4, 15, "head", dict(bb=16)), (0, -9, 243, 13, 13, "head", dict(bb=14)), (0, -17, 241, 8.6, 8.8, "head", dict(bb=9.5)), (0, -27, 236, 4.8, 5.4, "head"), (0, -38, 227, 3, 3.6, "head"), (0, -45, 216, .3, .3, "head")], 10, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, None), size=(96, 84), fn=5, fr=[0, 2, 4, 6])
    pts = [(-1.5, 0), (-5, 16), (0, 40), (5, 16), (1.5, 0)] if m.far else [(-1.5, 0), (-5, 14), (-4, 28), (0, 40), (4, 26), (5, 12), (1.5, 0)]
    for x, y, z, d in ((6, 4, 254, (.32, .25, .9)), (11, 6, 248, (.62, .35, .7)), (3, 10, 254, (.12, .75, .65))):
        m.slab("plume", pts, (x, y, z), np.cross(d, (0, -1, .3)), d, 1.4, on("head"), mirror=True, skip=d[2] < .8, size=(18, 46))
    fur_collar(m, 1.2, 1.2, 196, 20, 14, "mantle", 6)
    cape(m, 1.0, 54, 30)
    skirt(m, [(149, -2, 22.5, 17, 16.5), (126, -2, 27, 20, 19), (84, -3, 34, 24, 23)], 11, jag=26, fn=4)
    belt(m, .98, .96)
    x, y, z = C
    staff(m, [(x + 4, y + 2, 9, 2.6), (x + 1, y, 70, 2.6), (x, y, 140, 2.7), (x - 1, y, 205, 2.6), (x, y, 238, 3)], count=9, knots=.2)
    for s in (1, -1):
        m.limb("prong", [(*p, r, r, "hand_r") for p, r in (((x, y, 236), 3.2), ((x + 12 * s, y, 248), 3), ((x + 14 * s, y, 264), 2.4), ((x + 6 * s, y, 280), .3))], 5, up=(0, -1, 0), size=(18, 44), skip=True)
    m.crystal("gem", (x, y, 240), (x, y, 280), 7.5, on("hand_r"), mid=.5, n=6, size=(40, 40))


def mask_p(q):
    bone(q, SK[0], SK[1], SK[2])
    q.mix(SK[1], .5 * step(.6, .75, noise(q.P, 6, 3)))
    over(q, step(2, 5, q.y), lambda q: plumes(q, RAVEN, 9, 9))
    dot(q, (8, -13, 245), 5.4, INK, stretch=(1.3, 1.5, 1), soft=.8)
    eyes(q, (8, -14, 244.6), 1.9, LIT, socket=INK, stretch=(1.4, 1.6, 1), glows=1.)
    brush(q, [(3, -22, 246), (8, -14, 251.5), (13, -6, 249)], 1.6, SK[2], .9)
    dot(q, (3.6, -26, 239), 1.7, INK, stretch=(1, 2.2, .9))
    brush(q, [(5, -20, 234), (4, -30, 230), (1, -42, 219)], .9, SK[1], 1.)
    brush(q, [(0, -18, 252), (0, -6, 257)], .8, SK[1], .8)


def torso_p(q):
    L.hide(q), muscles(q, L.H[1], L.H[2], .6)
    f = step(.1, -.1, q.N[:, 1])
    over(q, f * step(11, 10, np.abs(q.x)) * step(178, 182, q.z), L.skin)
    for i in range(3):                                                 # necklaces of bones
        d, at = line(np.c_[np.abs(q.x), q.z], [(0, 186 - 9 * i), (11, 192 - 7 * i), (18, 205)])
        rivets(q, at * 26, np.where(f > .5, d, 99), 5.2, 1.7, SK[0])


PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, 0, 1.), L.wraps(q, .5)), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1, ("#3b3238", "#181418", "#6c5f68")), L.wraps(q, .58)), foot=L.hide, mask=mask_p, plume=feather, mantle=lambda q: plumes(q, RAVEN, 14, 3), cape=lambda q: (plumes(q, RAVEN, 9, 7), torn(q, RAVEN[1], .5, .9)),
             skirt=lambda q: (cloth(q, "#4b3a3a", "#1d1517", "#7f6765", 9, 4, 1.), torn(q, "#171013")), belt=L.belt, buckle=lambda q: (bone(q, *SK), dot(q, (3, -23, 149), 1.6, INK, stretch=(1, 4, 1))), staff=lambda q: wood(q, "#6b5038", "#2c1d14", "#a5835c"), prong=lambda q: bone(q, "#b39a6c", "#4b3a26", "#ead9ac"), gem=lambda q: shard(q, 1.) or q.mix(LIT, .45))
make_monster("raven_shaman", "hero", 190, (2300, 250), shape, PAINT, apart=("plume", "staff", "prong", "gem"))
