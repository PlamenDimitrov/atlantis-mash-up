"""Chariot Breaker: a stooping dark giant with one golden shoulder plate and a broken chariot wheel on a pole."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#a8793a", "#46301c", "#f0c878"), skin=("#5f6068", "#26262e", "#9a9ba6"), trim=("#d0a052", "#ffe8b0"), crack=.36)
C = right(HAND)
D = unit((-.66, -.62, .42))
FAT = [(z, y, a * 1.04, f * 1.1, b * 1.1) for z, y, a, f, b in BIG[:7]] + [(209, 1, 26, 14, 19), (218, -2, 15, 12, 15), (229, -4, 12.5, 11, 13)]


def shape(m):
    torso(m, 1.12, 1.05, FAT, n=16, big=1.4)
    arms(m, 1.66, fore=1.1, n=10)
    fists(m, 1.55)
    legs(m, 1.45, n=10)
    feet(m, 1.55)
    human_head(m, 1.12, 14, dy=-3)
    ears(m, (12, -4, 240), (17, 0, 247), 4)
    m.limb("jaw_", [(0, -13, 231, 9.5, 6, "head"), (0, -15, 225, 9, 5.6, "head"), (0, -13, 221, 6, 4, "head")], 7, plane=(0, 0, -1), caps=(None, 1), size=(36, 18), skip=True)
    roman_shoulders(m, 1.36, c=(39, 3, 209), mirror=False)
    for a, b in (((44, 1, 219), (54, -3, 242)), ((56, -4, 209), (76, -8, 219))):
        m.horn("spike", [(*a, 5), (*b, .3)], on("clavicle_l"), n=5, mirror=False, size=(18, 24), skip=True)
    skirt(m, [(148, -2, 28, 22, 20), (126, -2, 35, 25, 24), (96, -3, 41, 28, 27)], 16, jag=22, fn=6)
    belt(m, 1.17, 1.12, True, 150, 22)
    m.dish("knee", (18, -17, 58), (.1, -1, .1), 11, 21, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=5, mirror=True, skip=True)
    # The wheel on its axle.
    w = "hand_r"
    m.limb("pole", [(*(C + D * t), r, r, w) for t, r in ((-52, 4.6), (-44, 4.6), (-43, 3.6), (46, 3.8))], 7, caps=(1, None), size=(22, 120), fn=3, fr=[0, 3])
    h = C + D * 56
    m.limb("hub", [(*(h + D * t), r, r, w) for t, r in ((-14, 6), (-12, 8.5), (-5, 7), (5, 7), (12, 8.5), (14, 5), (30, .4))], 8, size=(40, 40), fn=4, fr=[1, 4, 6])
    X = unit(np.cross(D, (0, 0, 1)))
    Y = np.cross(X, D)
    at = lambda a, r: h + (X * math.cos(rad(a)) + Y * math.sin(rad(a))) * r
    A = np.linspace(20, 318, 7 if m.far else 17)
    m.limb("rim", [(*at(a, 41), 4.6, 5.4, w) for a in A], 4, up=D, e=.5, caps=(1, 1), size=(36, 190), fn=4 if not m.far else 3, fr=range(7))
    for i, a in enumerate((35, 80, 125, 170, 215, 260, 305)):
        m.limb("spoke", [(*at(a, 5), 2.8, 2.8, w), (*at(a, 38), 2.4, 2.4, w)], 5 if not m.far else 3, up=D, size=(14, 34), skip=i % 2 == 1)
    m.limb("spoke", [(*at(350, 5), 2.8, 2.8, w), (*at(352, 24), 1, 1, w)], 5, up=D, size=(14, 34), caps=(None, 1), skip=True)
    for i, a in enumerate((45, 100, 155, 210, 262, 310)):
        m.horn("nail", [(*at(a, 44), 4), (*at(a, 63), .3)], on(w), n=4, mirror=False, size=(16, 22), up=tuple(D), skip=i % 2 == 1)


def head_p(q):
    L.skin(q)
    z, y = 241, -17.5
    lava(q, np.c_[q.x * 1.1, q.z + q.y * .8], 14, .9, 6, .4, L.K[1], .2, k=step(247, 251, q.z))
    dot(q, (5.4, y, z), 5.2, L.K[1], .8, stretch=(1.3, 1.3, .8), soft=2.)
    eyes(q, (5.2, y, z), 1.9, "#ffa52e", "#fff2b8", stretch=(1.4, 2, .75), glows=1.)
    brush(q, [(1, y - 3, z + 1.8), (6, y - 1, z + 4), (12, y + 4, z + 4.8)], 2.1, L.K[1], 1.)
    brush(q, [(1, y - 3, z + 5.), (6, y - 1, z + 7), (11, y + 4, z + 7.6)], 1.2, L.K[2], .7)
    brush(q, [(9, y + 4, z - 7), (6.5, y, z - 13)], 1., L.K[1], .8)


def jaw_p(q):
    L.skin(q)
    f = step(.1, -.2, q.N[:, 1])
    d = np.abs(q.z - 229.4 + .02 * q.x ** 2)
    k = f * step(8.2, 7.4, np.abs(q.x))
    q.mix(INK, k * step(2.6, 2., d)), glow(q, .8 * k * step(1.9, 1.5, d), "#ff7a1c", None)
    q.mix("#e8dcc0", k * step(1.9, 1.5, d) * step(.40, .32, np.abs(q.x / 3.2 % 1 - .5)))


def woody(q):
    wood(q, "#6b4634", "#2b1917", "#a87c5c")


PAINT = dict(torso=lambda q: L.chest(q, None, (1, -1)), arm=lambda q: L.arm(q, 0, .64), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1), L.wraps(q, .6)), foot=lambda q: (L.skin(q, 9), q.mix(INK, .7 * step(.02, .008, np.abs(q.S * 7 % 1 - .5) / 7) * step(.82, .87, q.T))), head=head_p, nose=L.skin, ear=L.skin, jaw_=jaw_p,
             pauldron=L.bands, plate=L.bands, spike=lambda q: bone(q, "#b0a89c", "#4a4240", "#f4eee2"), skirt=lambda q: (L.hide(q), folds(q, 10, L.H[1], L.H[2], .9), torn(q, "#1d1112", .9)), belt=lambda q: L.belt(q, 26), buckle=L.plate, knee=lambda q: L.plate(q),
             pole=lambda q: (woody(q), mace_rings(q, (.1, .3, .52), .012, IRON[2])), hub=lambda q: (metal(q, *IRON), mace_rings(q, (.2, .55), .03)), rim=lambda q: (woody(q), q.mix(IRON[0], step(.26, .3, np.abs(q.S - .5)) * 0), rivets(q, q.T * 190, (np.abs(q.S - .5) - .25) * 36, 14, 1.4, IRON[2]), q.mix(INK, .6 * step(.012, .004, np.abs(q.T * 7 % 1 - .5) / 7)), lava(q, along(q, 36, 190), 26, .9, 5, .22, plain=0)), spoke=woody, nail=lambda q: bone(q, "#a7a4a8", "#3d3a40", "#f2f0f2"))
make_monster("chariot_breaker", "hero", 280, (3500, 400), shape, PAINT, apart=("pole", "hub", "rim", "spoke", "nail"))
