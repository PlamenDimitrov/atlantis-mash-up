"""Lava Slinger: a masked arena slave in a torn tunic with a sling and a molten stone."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(crack=.22)
C = right(HAND)


def shape(m):
    torso(m, .98, .98, add=.6)
    arms(m, .98, fore=1.12)
    fists(m, 1.2)
    legs(m, .98)
    feet(m, 1.15)
    human_head(m, 1.12, 14, nose=False)
    m.limb("nose", [(0, -17, 243, 1.4, 1.4, "head"), (0, -21, 235.5, 2.6, 2.4, "head"), (0, -17, 233, 1.8, 1.2, "head")], 5, plane=(0, 0, 1), size=(16, 14), skip=True)
    m.limb("crown", [(0, -2, 254, 13.6, 13.6, "head", dict(bb=15)), (0, -2, 259, 12.6, 12.6, "head", dict(bb=14)), (0, -1.5, 266, 5, 5, "head")], 10, plane=(0, 0, 1), caps=(None, 1.5), size=(60, 20), skip=True)
    skirt(m, [(152, -2, 21.5, 16.5, 15.5), (130, -2, 27, 19.5, 19), (98, -3, 34, 24, 24)], 14, jag=20, fn=6)
    belt(m, .9, .88, False, 149, 8)
    shoulder(m, "drape", c=(27, 2, 205), d=(.45, -.1, .88), rx=17, ry=17, high=8, n=9, lip=7, mirror=False)
    # The sling: two straps to a leather pocket with the stone.
    s = C + np.array((-15, -14, -58.))
    for i, x in enumerate((4.5, -4.5)):
        m.limb("strap", [(*(C + (0, 0, 2)), 1.5, 1., "hand_r"), (*(C + (s - C) * .55 + (x * .5, x * .3, 0)), 1.5, 1., "hand_r"), (*(s + (x, x * .5, 9)), 1.8, 1.2, "hand_r")], 4, size=(10, 60), fn=3, fr=[0, 2], skip=i > 0)
    m.dish("pocket", s + (0, 0, -4), (0, 0, -1), 13, 11, 8, on("hand_r"), n=9, up=(0, 1, 0), rings=(0, .7, 1), lip=-4, skip=True)
    m.limb("stone", [(*(s + (0, 0, z)), a, b, "hand_r") for z, a, b in ((-9, 6, 5), (-2, 11, 9.6), (5, 10.4, 9.6), (11, 5.4, 5))], 7, plane=(0, 0, 1), caps=(1, 1), flat=True, fn=4, fr=[0, 1, 3], big=1.6)
    m.limb("strap", [(*(C + (1, 0, -4)), 1.8, 1.2, "hand_r"), (*(C + (4, 2, -22)), 1.6, 1., "hand_r")], 4, size=(10, 60), skip=True, caps=(0, 0))


def tunic(q, n=9):
    cloth(q, "#6a4a40", "#301e1e", "#9a7464", n, 4, .9)
    q.mix("#241616", .6 * step(.6, .8, noise(q.P, 9, 12)))


def torso_p(q):
    L.chest(q)
    d = q.z - (190 + .85 * q.x)                                   # the tunic leaves the right shoulder free
    over(q, step(1, -1, d), tunic)
    edge(q, d, 1.5, "#8a6250", "#c49a80")


def mask_p(q):
    L.skin(q)
    f = step(.45, .25, q.N[:, 1])
    over(q, f, lambda q: L.metal(q, 3))
    L.trim(q, np.where(f > .1, (q.N[:, 1] - .35) * 14, 99), 1.2)
    dot(q, (5.4, -16, 243), 4.4, L.R[1], .9, stretch=(1.15, 2, 1))
    dot(q, (5.4, -16, 243), 3.5, "#120d10", 1., stretch=(1.15, 2, 1))
    eyes(q, (5.2, -16, 242.8), 1.4, "#ffa52e", "#fff2b8", stretch=(1.2, 2, 1), glows=1., big=1.)
    brush(q, [(0, -18, 229), (4.4, -17, 229.6)], 1.3, "#120d10")
    for z in (225, 227.4, 231.5):
        brush(q, [(0, -18, z), (5, -16, z + .4)], .4, L.M[1], .7)
    brush(q, [(1.5, -18, 247), (6, -16, 249.5), (11, -11, 247)], 1., L.M[1])


def stone_p(q):
    q.base("#5a2a1e")
    n = noise(q.P, 5, 3)
    glow(q, step(.36, .52, n), "#ff7a1c", None)
    q.mix("#ffe48c", step(.55, .72, n))
    q.G[:] = np.maximum(q.G, step(.36, .5, n))


hide = lambda q: L.hide(q)
PAINT = dict(torso=torso_p, drape=lambda q: (tunic(q, 5), edge(q, (np.hypot(q.S - .5, q.T - .5) - .43) * 34, 1.1, "#8a6250", "#c49a80")), arm=lambda q: L.arm(q, 0, .62), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1), L.wraps(q, .72)), foot=L.sandal, head=mask_p, nose=lambda q: L.metal(q, 3), crown=lambda q: (L.metal(q, 4), L.trim(q, (q.T - .1) * 20, 1.4)),
             skirt=lambda q: (tunic(q, 11), torn(q, "#1d1214", .9, .75)), belt=L.belt, strap=hide, pocket=hide, stone=stone_p)
make_monster("lava_slinger", "hero", 180, (2000, 250), shape, PAINT, apart=("strap", "stone", "pocket"))
