"""Crystal Satyr: a pale goat man with blue crystals on his shoulders and a crystal crossbow."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

SKIN, SKIN_D, SKIN_L = "#c9a893", "#7f5b50", "#eedccb"
FUR, FUR_D, FUR_L = "#8a6656", "#4c332e", "#c3a593"
R = on("hand_r")
F = unit((.28, -.95, -.06))                      # the crossbow points forward
X = unit(np.cross(F, (0, 0, 1)))
C = right(HAND) + np.array((0, -2, 3))


def shape(m):
    torso(m, .92, .95, chest=1.08)
    arms(m, .92)
    fists(m)
    legs(m, 1.0, beast=True)
    hooves(m)
    bull_head(m, .92, long=1.0, thin=.86, at=(0, 0, 0))
    ears(m, (11, 0, 246), (27, 0, 249), 5)
    m.limb("beard", [(0, -24, 226, 5, 4, "head"), (0, -25, 217, 4, 3.4, "head"), (0, -23, 206, .3, .3, "head")], 6, plane=(0, 0, -1), size=(24, 22), fn=3, fr=[0, 2])
    m.limb("mane", [(0, 2, 257, 8, 5, "head"), (0, 12, 246, 13, 6, "head"), (0, 17, 226, 12, 5, {"neck_01": .6, "spine_05": .4}), (0, 21, 205, .5, .5, "spine_05")], 7, up=(0, 1, 0), plane=(0, 0, -1), size=(46, 56), fn=3, fr=[0, 2, 3])
    m.horn("horn", curve([(6, -4, 254, 5.4), (9, 2, 268, 5.2), (14, 14, 274, 4.6), (20, 22, 264, 3.6), (24, 19, 251, 2.4), (28, 11, 247, .3)], 8), on("head"), n=6, size=(30, 74), fr=[0, 4, 7])
    for a, b, r in (((27, 6, 208), (38, 10, 238), 5.6), ((34, 4, 204), (51, 6, 224), 5), ((22, 9, 208), (24, 17, 230), 4.4), ((37, 1, 197), (55, -2, 208), 3.8), ((31, -4, 206), (40, -10, 221), 3.6)):
        m.crystal("crystal", a, b, r, lambda p: {"clavicle_l": .5, "upperarm_l": .5}, mirror=True, skip=r < 5.5)
    skirt(m, [(143, -2, 20, 15, 14.5), (127, -2, 27.5, 18, 17.5), (108, -3, 31, 21, 19)], 14, jag=13, fn=5)
    m.limb("tail", [(0, 14, 132, 4, 4, "pelvis"), (0, 22, 128, 6.5, 5, "pelvis"), (0, 27, 114, 4.5, 4, "pelvis"), (0, 26, 100, .3, .3, "pelvis")], 6, up=(0, 1, .3), size=(26, 34), skip=True)
    m.limb("quiver", [(-20, 16, 128, 4.5, 4.5, "pelvis"), (-27, 17, 146, 5.5, 5.5, "pelvis")], 6, up=(0, 1, 0), caps=(0, 0), size=(26, 26), skip=True)
    # Crossbow.
    p = lambda f, x=0, u=0: C + F * f + X * x + np.array((0, 0, 1.)) * u
    m.limb("stock", [(*p(-26, 0, -5), 2.6, 5, "hand_r"), (*p(-8), 3, 3.6, "hand_r"), (*p(20), 3.4, 3.6, "hand_r"), (*p(44), 3, 2.6, "hand_r")], 6, up=(0, 0, 1), caps=(0, 0), fr=[0, 3], fn=3, e=.7)
    for s in (1, -1):
        b = curve([(*p(38, 0), 3.4), (*p(40, 17 * s, 1), 3.2), (*p(31, 34 * s, 2), 2.4), (*p(35, 44 * s, 4), .8)], 6)
        m.limb("bow", [(*q[:3], q[3] * .8, q[3], "hand_r") for q in b], 5, up=F, fn=3, fr=[0, 5], size=(18, 56))
    if not m.far:
        for s in (1, -1):
            m.limb("string", [(*p(31, 38 * s, 3), .55, .55, "hand_r"), (*p(-4, 0, 4), .55, .55, "hand_r")], 3, up=(0, 0, 1), size=(4, 30))
    m.crystal("bolt", p(8, 0, 4.4), p(80, 0, 4.4), 1.4, R, n=4, skip=True, mid=.3)
    m.crystal("crystal", p(52, 0, 4), p(84, 0, 4), 6, R, mid=.3)
    for s in (1, -1):
        m.crystal("crystal", p(40, 9 * s, 3), p(61, 15 * s, 4), 3, R, mid=.4, skip=True)


def pale(q):
    tone(q, SKIN, SKIN_D, SKIN_L, 1, 11, .75)


def torso_p(q):
    pale(q)
    muscles(q, SKIN_D, SKIN_L)
    fur(q, FUR_D, SKIN_L, 2, .3 * step(150, 135, q.z) + .25 * step(196, 206, q.z))
    d, _ = line(np.c_[q.x, q.z], [(22, 206), (0, 176), (-20, 150)])             # strap
    edge(q, d, 3.1, "#6b4128", "#96643c")
    rivets(q, q.z, d, 7, .8, "#c9a05a")
    q.mix("#5a4a3a", .9 * step(141.5, 140.5, q.z))


def arm_p(q):
    pale(q)
    limb_lines(q, SKIN_D, SKIN_L)
    k = step(.655, .665, q.T)
    q.mix("#6b4128", k)
    q.mix("#3a2018", k * .8 * step(.3, .42, np.abs((q.T * 16 + q.S * 2) % 1 - .5)))
    edge(q, (q.T - .67) * 80, .9, "#a9793f")
    edge(q, (q.T - .97) * 80, .9, "#a9793f")
    q.shade(.8 + .25 * step(-.6, .7, q.N[:, 2] - .3 * q.N[:, 1]))


def hand_p(q):
    pale(q)
    fist_lines(q, SKIN_D)


def leg_p(q):
    tone(q, FUR, FUR_D, FUR_L, 3, 9, .8)
    fur(q, FUR_D, FUR_L, 3, .9, 1.2)
    q.mix("#d9e6ea", .8 * step(.74, .95, q.T + .14 * (noise(q.P * (1, 1, .2), 2, 4) - .5)))


def hoof_p(q):
    tone(q, "#4d7d8b", "#23424f", "#a9dbe2", 4, 7, .8)
    q.mix("#d9e6ea", step(.3, .15, q.T + .2 * (noise(q.P * (1, 1, .3), 2, 4) - .5)))
    q.mix(INK, .9 * step(.035, .015, np.abs(q.S - .5)) * step(.3, .42, q.T))


def head_p(q):
    tone(q, "#dcc8bb", "#8c6a60", "#fbf3ea", 5, 9, .8)
    fur(q, "#a88a7e", "#ffffff", 5, .35, 1., (0, 1, 0))
    q.mix("#8a5f55", .65 * step(-31, -35.5, q.y))
    brush(q, [(0, -36, 232), (0, -37, 226), (3, -34, 220), (6, -27, 221)], .8, INK)
    dot(q, (3.4, -36.5, 229), 1.3, INK, stretch=(1, 1, .7))
    brush(q, [(2, -24, 249), (7, -20, 249), (12, -12, 249)], 2.2, "#7d5a50", .7)
    eyes(q, (7.6, -19.5, 243.2), 1.9, "#62e4f2", stretch=(1, 1.4, .8))
    brush(q, [(4, -25, 243), (8, -20, 246), (11, -14, 246)], .9, INK)


def horn_p(q):
    bone(q, "#4f93a8", "#234d60", "#a9e2ea", 9)


def quiver_p(q):
    leather(q)
    mace_rings(q, (.25, .75), .04, "#a9793f")


def skirt_p(q):
    leather(q, "#6a4a34", "#38241b", "#94704e")
    folds(q, 8, "#38241b", "#94704e", .6)
    torn(q, "#2c1a15", .7)
    edge(q, (q.T - .07) * 45, 2.6, "#7d4f2c", "#b07c48")
    dot(q, (0, -17, 141), 3.4, "#46cfe0", sym=False)


PAINT = dict(
    torso=torso_p, arm=arm_p, hand=hand_p, thumb=pale, leg=leg_p, hoof=hoof_p, head=head_p, horn=horn_p, crystal=crystal, bolt=crystal, quiver=quiver_p, skirt=skirt_p,
    ear=lambda q: (tone(q, "#cdb0a2", "#8c6a60", "#f3e4d8"), q.mix("#b0766e", .8 * step(.16, .08, np.abs(q.S - .5)) * step(.1, .3, q.T))),
    beard=lambda q: (q.base("#a58a7a"), fur(q, "#6d5046", "#efe4da", 7, 1.)),
    mane=lambda q: (q.base("#c9c2bd"), fur(q, "#7f7470", "#ffffff", 8, 1., 1.4), torn(q, "#8a7a74", .6)),
    tail=lambda q: (q.base("#dfe9ec"), fur(q, "#8fb9c6", "#ffffff", 9, 1.), q.mix("#54cfe2", .7 * step(.55, 1, q.T))),
    stock=lambda q: (wood(q), mace_rings(q, (.35, .7), .02, "#c9a05a")),
    bow=lambda q: (wood(q, "#8a5a34"), mace_rings(q, (.2, .55), .02, "#c9a05a"), q.mix("#46cfe0", step(.86, .95, q.T))),
    string=lambda q: q.base("#d8d2c0"))
build("crystal_satyr", "hero", 180, (2300, 250), shape, PAINT, apart=("stock", "bow", "string", "bolt"))
