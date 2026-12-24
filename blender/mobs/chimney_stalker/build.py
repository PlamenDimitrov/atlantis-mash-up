"""Chimney Stalker: a sooty climber, almost black, with iron claws and a glowing stove on his back."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

SO = ("#3a3b44", "#121217", "#8b8d9c")
L = Look(metal=IRON, skin=("#c99a7a", "#6d4334", "#eecba8"), trim=("#8a8f9c", "#dfe5ee"), leather=("#6a4632", "#261712", "#a87450"), crack=0)
HOTC, HOTL = "#ff8420", "#ffe08a"


def shape(m):
    torso(m, 1.08, 1.04, MAN_)
    arms(m, 1.14, fore=1.1)
    fists(m, 1.34)
    legs(m, 1.1, low=1.1)
    feet(m, 1.24)
    human_head(m, 1.12, 12, nose=False)
    m.limb("tuft", [(0, 1, 257, 13, 13, "head", dict(bb=15)), (0, 2, 264, 11, 11, "head", dict(bb=13))], 10, plane=(0, 0, 1), caps=(None, 6), size=(80, 26), skip=True)
    m.dish("goggle", (6.4, -14.2, 256), (.25, -.92, .3), 5.8, 5.4, 2.4, on("head"), n=8, rings=(0, .65, 1), lip=3, mirror=True, skip=True, size=(18, 18))
    fur_collar(m, 1.12, 1.1, 197, 4, 10, fn=5, skip=True)
    collar_up(m, 1.16, 1.14, 226, skip=True)
    skirt(m, [(149, -2, 22, 17, 17), (124, -2, 28, 21, 22), (84, -2, 34, 25, 28)], 12, jag=12, arc=(10, 350), fn=5)
    belt(m, .94, .95, True, 149, 11)
    for x in (1, -1):
        m.limb("pouch", [(24 * x, -12, 150, 6, 5, "pelvis"), (26 * x, -13, 146, 7, 6, "pelvis"), (26 * x, -13, 133, 6.6, 6, "pelvis")], 6, up=(.7 * x, -.7, 0), plane=(0, 0, -1), caps=(1, 1), size=(30, 22), e=.7, skip=True)
    bracers(m, 13.5, "bracer", 6)
    st = [(150, 12, 6), (156, 16.5, 9), (190, 17.5, 10), (200, 15, 8.6), (203, 11, 6.4)]
    m.limb("stove", [(0, 25, z, a, b, "spine_05") for z, a, b in st], 8, up=(0, 1, 0), plane=(0, 0, 1), caps=(1, 0), e=.6, size=(110, 70), fn=4, fr=[0, 2, 4], big=1.1)
    m.limb("pipe", [(x, y, z, 3.8, 3.8, "spine_05") for x, y, z in ((14, 25, 190), (21, 26, 208), (21, 27, 236), (24, 26, 246), (33, 25, 251))], 6, up=(0, 1, 0), caps=(None, -1), size=(26, 80), fn=3, fr=[0, 2, 4])
    x, y, z = HAND
    for i, (a, b) in enumerate(((-7.5, 2), (-2.6, -1), (2.6, -1), (7.5, 3))):
        o = HAND + FORE * 5 + np.array((.55, .80, -.25)) * a
        m.limb("claw", [(*(o + (0, 0, 3)), 2.6, 2.2, "hand_l"), (*(o + FORE * 17 + (2, -3, 5)), 3, 1.8, "hand_l"), (*(o + FORE * 34 + (3, -5, -1 + b)), 2, 1.2, "hand_l"), (*(o + FORE * 45 + (2, -4, -13 + b)), .2, .2, "hand_l")], 4, up=(0, -.4, 1), mirror=True, size=(14, 60), skip=i in (0, 3), fn=3, fr=[0, 3])


def soot(q, n=6, seed=2, k=.9):
    cloth(q, *SO, n, seed, k)
    q.mix("#6b4b3a", .35 * step(.62, .8, noise(q.P, 8, seed + 4)))


def torso_p(q):
    soot(q)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    d, _ = line(np.c_[x, z], [(17, 212), (18, 180), (15, 150)])
    over(q, step(2.9, 2.5, d), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d - 2.8)))
    d, _ = line(np.c_[q.x, z], [(20, 206), (-24, 158)])
    over(q, f * step(2.9, 2.5, d), L.hide), q.mix(INK, .85 * f * step(.6, .2, np.abs(d - 2.8)))
    L.trim(q, np.where(f > .5, q.x - 2, 99), .6), rivets(q, z, np.where(f > .5, x - 9, 99), 11, 1.4, "#b98d58")


def head_p(q):
    L.skin(q)
    head_space(q, 1.12)
    human_face(q, L.K[1], L.K[2], "#ffb050", .7, r=2.1)
    m = step(237.6, 236.8, q.z + .10 * np.abs(q.x))
    k = np.maximum(np.maximum(m, step(-3, -1, q.y)), step(246.4, 247, q.z))
    over(q, k, lambda q: soot(q, 5, 7)), q.mix(SO[2], .7 * step(.9, .3, np.abs(q.z + .10 * np.abs(q.x) - 236.8)) * step(0, -2, q.y))
    over(q, step(4, 3.6, np.abs(q.z - 252)), L.hide)


def stove_p(q):
    metal(q, "#7a6a60", "#2b2422", "#c4b2a2", 3, "#4a3a36", .6)
    b, x, z = step(.2, .5, q.N[:, 1]), q.x, q.z
    k = b * step(10.5, 10, np.abs(x)) * step(158, 158.5, z) * step(176, 175.5, z)
    q.mix(INK, b * step(12, 11.5, np.abs(x)) * step(156.4, 157, z) * step(177.6, 177, z))
    glow(q, k * step(.42, .34, np.abs(x / 5.2 % 1 - .5)), HOTC, HOTL)
    for h in (182, 196):
        L.trim(q, z - h, 1.2)
    rivets(q, q.S * 100, z - 189, 10, 1.1, "#d8c8b4")
    glow(q, step(.92, .95, q.T) * step(.3, .7, q.N[:, 2]), HOTC, HOTL), glow(q, .55 * b * step(8, 2, np.abs(z - 200)), HOTC, None)


PAINT = dict(torso=torso_p, arm=lambda q: (soot(q, 5, 3), L.wraps(q, .48, .56)), bracer=lambda q: (L.metal(q, 3), L.trim(q, (np.abs(q.T - .5) - .36) * 40, 1.1), rivets(q, q.S * 60, (q.T - .5) * 40, 12, 1.3, L.R[1])), hand=lambda q: (metal(q, *IRON, 6), fist_lines(q, IRON[1])), thumb=lambda q: metal(q, *IRON, 6),
             leg=lambda q: (soot(q, 4, 5), over(q, step(.56, .57, q.T), L.hide), q.mix(INK, .9 * step(.014, .005, np.abs(q.T - .56))), q.mix(L.H[2], .5 * step(.03, .015, np.abs(q.T - .60)))), foot=lambda q: shoe_p(q, L.H), head=head_p, tuft=lambda q: hair(q, ("#4a3a34", "#181210", "#8f7566"), 11, 5, 2), goggle=lambda q: (metal(q, *BRASS, 2), q.mix(INK, step(.72, .68, disc(q)[0])), q.mix("#6f93ad", step(.6, .55, disc(q)[0])), dot(q, (4.4, -20, 257.6), 2.4, "#ffffff", .9, stretch=(1, 5, 1))),
             collar=lambda q: (soot(q, 5, 6), L.trim(q, (q.T - .9) * 24, .9)), skirt=lambda q: (soot(q, 10, 4, 1.), L.trim(q, (np.abs(q.S - .5) - .485) * 150, .9), q.mix(SO[2], .6 * step(.93, 1., q.T))), belt=lambda q: L.belt(q, 13), buckle=lambda q: metal(q, *BRASS, 2), pouch=lambda q: (L.hide(q), q.mix(INK, .8 * step(.05, .02, np.abs(q.T - .45)))), stove=stove_p,
             pipe=lambda q: (metal(q, "#7a6a60", "#2b2422", "#c4b2a2", 3), mace_rings(q, (.45, .8), .02), glow(q, step(.95, .97, q.T), HOTC, HOTL)), claw=lambda q: (steel(q, "#8d99a5", "#3b434d", "#f0f6fa"), q.mix("#ffffff", .7 * step(.6, 1, q.T))))
make_monster("chimney_stalker", "hero", 190, (2300, 250), shape, PAINT, apart=("claw", "pipe", "tuft"))
