"""Hel's Ferrywoman: her right half alive in fur and a long robe, her left half bones and ice, with a longship lantern on her staff."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=("#6b655c", "#28241f", "#bdb29c"), skin=("#c3a596", "#6f4d46", "#efd8cc"), trim=("#8f8878", "#ddd5bf"), leather=HIDES, crack=0)
BO = ("#a9c0c9", "#2f4a5c", "#eef8fa")
RO = ("#5b453b", "#231916", "#8e7261")
TAT = ("#5f87a4", "#223c55", "#a9cfe2")
SLIM = [(124, -1, 18, 12, 14), (134, -1, 20, 14, 16), (147, -2, 15.4, 12, 11.5), (160, -2, 18, 13.5, 12), (173, -2, 22.5, 18, 13.5), (184, -2, 25, 19, 15), (196, 0, 24.5, 14.5, 15), (206, 2, 16, 9.5, 11.5), (214, 2, 8.2, 7.2, 8.2), (229, 0, 7.4, 7, 7.4)]


def shape(m):
    torso(m, 1., 1., SLIM, n=16)
    arms(m, 1.02, 10, "armr", side="r")
    sleeve(m, 1., 12, n=10, jag=8, mirror=False, side="r")
    fists(m, 1.08, part="handr", side="r")
    arms(m, .66, 8, "arml", side="l")
    open_hand(m, 1.25, "l", 4, "handl")
    legs(m, .68)
    feet(m, 1.02)
    # The robe reaches the ground and is open over the leg of bones.
    skirt(m, [(151, -2, 17.6, 13.6, 13), (136, -2, 23, 17, 18), (104, -2, 29, 20, 25), (56, 1, 35, 26, 34), (3, 4, 44, 33, 44)], 20, part="robe", W=robe_w, fn=9, fr=[0, 2, 4], arc=(64, 367))
    belt(m, .9, .94, True, 149, 14)
    fur_collar(m, 1.16, 1.12, 188, 14, 12, arc=(-14, 196), fn=5)
    skirt(m, [(150, -2, 20, 16, 15.6), (134, -2, 27, 20, 21), (108, -2, 34, 24, 29)], 8, part="furs", W=robe_w, jag=22, arc=(200, 345), skip=True)
    w = lambda p, *_: {"spine_05": 1.} if p[2] > 150 else skirt_w(p)
    J = [(-6, 0), (-8, 50), (-11, 92), (-6, 86), (-3, 104), (1, 88), (5, 97), (8, 60), (6, 0)]
    for o, d, k in (((21, 4, 150), (.36, .10, -1), 1.15), ((19, 13, 150), (.32, .34, -1), 1.3), ((8, 17, 150), (.12, .42, -1), 1.35)):
        m.slab("tatter", [(x * k, y * k) for x, y in (J if not m.far else [J[0], J[2], J[4], J[7]])], o, np.cross(d, (.6, .8, 0)), d, 1.2, w, size=(30, 110), skip=o[1] == 4)
    m.slab("tatter", [(x * .8, y * .55) for x, y in J], (36, 9, 196), (.8, -.6, 0), (.25, .35, -1), 1.2, on("upperarm_l"), skip=True)
    human_head(m, 1.02, 14)
    m.limb("hair", [(0, 0, 264, 6, 5.5, "head", dict(bb=6.5)), (0, -.6, 256, 12.4, 11.6, "head", dict(bb=15)), (0, 0, 243, 14.2, 11, "head", dict(bb=17.4)), (0, 2, 224, 14.6, 9, {"head": .6, "neck_01": .4}, dict(bb=17)), (0, 5, 204, 20, 12, "spine_05", dict(bb=21)), (0, 8, 176, 17, 10, "spine_05", dict(bb=20))], 14, plane=(0, 0, -1), arc=(48, 312), both=True, caps=(2, None), jag=20, size=(100, 100), fn=6, fr=[0, 2, 3, 5])
    ices(m, [((28, 3, 205), (36, 4, 236), 6.5, "clavicle_l", False, True), ((35, 0, 200), (56, -4, 224), 6.5, "clavicle_l", False, True), ((38, 6, 196), (62, 10, 206), 5.5, "clavicle_l", False, False), ((30, 12, 204), (40, 26, 224), 5.5, "clavicle_l", False, False), ((31, -8, 200), (42, -20, 214), 4.5, "clavicle_l", False, False)])
    # Staff and lantern.
    x, y, z = C
    staff(m, [(x + 7, y + 3, 10, 3), (x + 2, y, 60, 3.4), (x + 5, y, 105, 3), (x, y, 140, 3), (x - 4, y, 190, 3.5), (x + 2, y, 236, 3.8), (x - 3, y, 272, 4), (x - 18, y, 294, 3.6), (x - 38, y, 294, 3), (x - 50, y, 282, .8)], count=21, fr=[0, 11, 15, 20])
    m.limb("twig", [(x + 1, y, 256, 3, 3, "hand_r"), (x + 13, y - 2, 274, 2.4, 2.4, "hand_r"), (x + 10, y - 2, 296, .4, .4, "hand_r")], 5, up=(0, -1, 0), size=(18, 44), skip=True)
    m.limb("twig", [(x - 16, y, 292, 2.6, 2.6, "hand_r"), (x - 20, y - 1, 306, 2, 2, "hand_r"), (x - 14, y - 1, 318, .4, .4, "hand_r")], 5, up=(0, -1, 0), size=(18, 44), skip=True)
    a, h = x - 39, 226                                                   # middle of the ship, height of its deck
    m.chain("chain", [(a, y, 292 - 5.6 * i) for i in range(6)], "hand_r", 2.4)
    st = [(-27, 22, .6, .6, 2), (-25, 12, 1.8, 2, 4), (-19, 2, 5.4, 3, 7), (-8, -2, 8.4, 3, 9), (8, -2, 8.4, 3, 9), (19, 2, 5.4, 3, 7), (25, 12, 1.8, 2, 4), (27, 22, .6, .6, 2)]
    m.limb("ship", [(a + u, y, h + v, s, t, "hand_r", dict(bb=b)) for u, v, s, t, b in st], 8, up=(0, 0, 1), size=(56, 70), fn=4, fr=[0, 2, 5, 7])
    m.limb("mast", [(a, y, h, 1.3, 1.3, "hand_r"), (a, y, h + 36, 1.3, 1.3, "hand_r")], 4, size=(8, 40), skip=True)
    m.limb("sail", [(a, y - 1 - b, h + v, s, 3, "hand_r", dict(bb=3)) for v, s, b in ((5, 12, 0), (12, 14, 3), (22, 14.6, 3), (31, 13, 0))], 8, plane=(0, 0, 1), caps=(1, 1), e=.8, size=(60, 40), fn=4, fr=[0, 3])


def bones_p(q):
    """Ribs and spine on her left side."""
    q.base("#16293a")
    x, z = np.abs(q.x), q.z
    b = step(.1, -.1, q.N[:, 1])
    v = (z + np.where(b > .5, .42 * x, -.34 * x)) / 8.2
    k = np.abs(v % 1 - .5)
    r = step(.34, .28, k) * step(156, 160, z + .3 * x) * step(209, 205, z)
    q.mix(BO[0], r), q.mix(BO[2], .8 * r * step(.16, .05, k)), q.mix(BO[1], .8 * r * step(.24, .33, k))
    s = step(4.6, 4., x)
    q.mix(BO[0], s), q.mix(BO[2], .7 * s * step(3, 1, x)), q.mix(INK, .8 * s * step(.1, .04, np.abs(z / 6 % 1 - .5) - .38 + .02))
    d, _ = line(np.c_[x, z], [(2, 203), (16, 207), (27, 203)])
    q.mix(BO[1], step(4, 3.2, d)), q.mix(BO[2], step(2.6, 1.8, d))
    q.mix(LIT, .35 * (1 - r) * (1 - s) * step(14, 6, np.hypot(x - 11, z - 186)))


def torso_p(q):
    cloth(q, *RO, 9, 2, 1.)
    over(q, step(-.4, .4, q.x) * step(150, 152, q.z), bones_p)
    q.mix(INK, .8 * step(1.6, .6, np.abs(q.x + .4)) * step(150, 152, q.z) * step(214, 212, q.z))


def bone_limb(q, joints=(.5,), split=(.55, .92)):
    q.base(BO[0])
    n = noise(q.P, 6, 4)
    q.mix(BO[2], .6 * step(.5, .3, n)), q.mix(BO[1], .5 * step(.55, .75, n) + .5 * step(0, -.8, q.N[:, 2]))
    s = np.abs(q.S - .5)
    q.mix(INK, .9 * step(.06, .03, s) * step(split[0], split[0] + .04, q.T) * step(split[1], split[1] - .04, q.T))
    for t in joints:
        q.mix(INK, .85 * step(.018, .008, np.abs(q.T - t))), q.mix(BO[2], .7 * step(.05, .03, np.abs(q.T - t)) * step(.012, .02, np.abs(q.T - t)))


def head_p(q):
    P, x, y, z = q.P.copy(), q.x, q.y, q.z
    viking(q, L, "#4f7f9c", 0, 1.02, cap=False, mask=False, lips="#8a4a4c", hairs=None)

    def dead(q):
        q.base(BO[0]), q.mix(BO[1], .5 * step(.5, .8, noise(q.P, 6, 3)))
        skull_face(q, BO[1], LIT, 1., teeth=BO[2])
    over(q, step(-.1, .3, q.x), dead)
    over(q, np.maximum(step(249.5, 251, q.z), step(-3, 0, q.y)), lambda q: locks(q, 16))


def locks(q, n=20):
    W = ("#c2cbd1", "#667683", "#f7fbfc")
    q.base(W[0])
    s = np.abs((q.S * n + .3 * np.sin(q.T * 8)) % 1 - .5)
    q.mix(W[1], .85 * step(.3, .47, s)), q.mix(W[2], .7 * step(.18, .04, s)), q.shade(.86 + .2 * step(-.5, .6, q.N[:, 2]))


def ship_p(q):
    wood(q, "#6b4a36", "#2b1a14", "#a27a55")
    q.mix(INK, .8 * step(.4, .47, np.abs(q.S * 9 % 1 - .5)))
    glow(q, .9 * step(.09, .06, np.abs(q.S - .5)) * step(.18, .24, q.T) * step(.82, .76, q.T), LIT, LIT_L)


def sail_p(q):
    q.base("#3fb4e6"), q.mix("#a8ecff", .8 * step(.36, .05, np.hypot(q.T - .5, (q.S - .5) * 1.4))), q.mix("#2f8fc0", .7 * step(.36, .47, np.abs(q.S * 8 % 1 - .5)))
    q.G[:] = .6


tw = lambda q: wood(q, "#6a5444", "#281c16", "#a08468")
PAINT = dict(torso=torso_p, armr=lambda q: cloth(q, *RO, 6, 3, 1.), sleeve=lambda q: (cloth(q, *RO, 7, 5, 1.), over(q, step(.8, .84, q.T), lambda q: hair(q, BROWN, 9, 3, 1))), handr=L.hand, thumb=L.skin, arml=bone_limb, handl=lambda q: bone_limb(q, (.6,), (0, .01)), finger=lambda q: bone_limb(q, (.5,), (0, .01)), leg=lambda q: bone_limb(q, (.52,), (.6, .95)), foot=lambda q: (bone_limb(q, (.5,), (0, .01)), q.mix(INK, .7 * step(.35, .47, np.abs(q.S * 7 % 1 - .5)) * step(.6, .7, q.T))),
             robe=lambda q: (cloth(q, *RO, 15, 4, 1.), torn(q, RO[1], .8, .9), L.trim(q, (np.abs(q.S - .5) - .485) * 200, 1.4), q.mix("#8fb4c8", .45 * step(.8, 1, q.T) * step(.4, .7, noise(q.P, 7, 5)))), belt=lambda q: L.belt(q, 18), buckle=L.plate, collar=lambda q: hair(q, BROWN, 13, 5, 3), furs=lambda q: hair(q, PALE, 10, 6, 2),
             tatter=lambda q: (cloth(q, *TAT, 3, 6, 1.), torn(q, TAT[1], .7, .9), q.mix(TAT[2], .5 * step(.6, 1, q.T))), head=head_p, nose=L.skin, hair=locks, ice=lambda q: shard(q, .5), staff=tw, twig=tw, chain=L.metal, ship=ship_p, mast=tw, sail=sail_p)
make_monster("hels_ferrywoman", "hero", 300, (5000, 600), shape, PAINT, apart=("staff", "twig", "chain", "ship", "mast", "sail", "ice"))
