"""Forge Golem: a walking furnace of sooty bricks and riveted iron with fire behind the grate in its chest."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=IRON, skin=COAL, trim=("#8a868c", "#d8d4da"), crack=0, eye="#ffa52e")
BOX = [(124, -1, 20, 16, 16), (134, -1, 26, 20, 20), (147, -2, 27, 21, 19), (160, -2, 31, 24, 21), (174, -1.5, 40, 29, 26), (188, 0, 45, 30, 29), (201, 1.5, 41, 25, 28), (212, 1, 29, 17, 21), (220, -1, 17, 13, 15), (229, -2, 11, 10, 11)]


def shape(m):
    torso(m, 1, 1, BOX, n=16, big=1.6, e=.74)
    arms(m, 1.75, fore=1.34, n=10)
    fists(m, 1.8)
    legs(m, 1.6, n=10, low=1.2)
    feet(m, 1.65)
    helmet(m, 1.02, 14, dz=-7, dy=-3)
    m.limb("ridge", [(0, -18.5, 247, 2, 2, "head"), (0, -14, 257, 2, 2.4, "head"), (0, -3, 263.5, 2, 2.4, "head"), (0, 9, 257, 2, 2.4, "head"), (0, 14, 244, 2, 2, "head")], 4, up=(0, -.3, 1), caps=(1, 1), size=(14, 60), skip=True)
    m.limb("collar", [(0, -1, 229, 24, 22, None, dict(bb=24)), (0, -1, 222, 27, 25, None, dict(bb=27)), (0, 0, 214, 31, 24, None, dict(bb=28))], 14, W=torso_w, plane=(0, 0, -1), size=(120, 22), both=True, fn=5, fr=[0, 2])
    shoulder(m, c=(47, 3, 207), d=(.66, -.05, .75), rx=28, ry=29, high=18, n=12, lip=9, fn=5, big=1.4)
    m.limb("rail", [(29, -22, 200, 3.8, 7, "clavicle_l"), (28, -11, 222, 3.8, 8, "clavicle_l"), (28, 11, 224, 3.8, 8, "clavicle_l"), (29, 27, 203, 3.8, 7, "clavicle_l")], 5, up=(0, -.4, 1), mirror=True, caps=(1, 1), size=(24, 70), fn=3, skip=True)
    for t, r in ((0, 1),):
        a, d = np.array((58.5, -11, 156.)), unit((17.6, -22.9, -22.9))
        for i, (p, q) in enumerate(((-13, 18.5), (6, 16.6))):
            m.limb("cuff", [(*(a + d * (p - 3.6)), q, q, "lowerarm_l"), (*(a + d * (p + 3.6)), q, q, "lowerarm_l")], 10, mirror=True, caps=(-1, -1), size=(90, 10), skip=True)
    belt(m, 1.2, 1.16, True, 143, 15)
    m.dish("tasset", (0, -21, 128), (0, -1, -.15), 15, 16, 4, on("pelvis"), corners=[(-17, 13), (17, 13), (11, -8), (0, -17), (-11, -8)], rings=(0, 1), lip=3, skip=True)
    m.dish("knee", (18, -19, 72), (.1, -1, .15), 12, 14, 6, on("calf_l"), n=6, rings=(0, .7, 1), lip=5, mirror=True, skip=True)


def fire(q, k, up):
    """Painted fire where k is 1; up: 0 at the floor of the fire, 1 at its top."""
    n = noise(q.P * (1, 1, .5), 6, 3)
    q.mix("#5a180c", k)
    glow(q, k * step(1.25, .55, up + .6 * (n - .5)), "#ff7414", None)
    q.mix("#ffcf66", k * step(.75, .3, up + .7 * (n - .5)))
    q.G[:] = np.maximum(q.G, .75 * k)


def iron(q, k, seed=2):
    over(q, k, lambda q: L.metal(q, seed))


def torso_p(q):
    x, z, f = np.abs(q.x), q.z, step(.1, -.1, q.N[:, 1])
    bricks(q, np.arctan2(q.x, -q.y) * 34, z, 15, 8, 4, .6)
    top = 178 - .010 * x * x                                          # the opening of the furnace
    k = step(-.5, .5, top - z) * step(-.5, .5, z - 153) * step(27.5, 26.5, x)
    fire(q, k, (z - 153) / 26)
    bar = f * k * step(.17, .12, np.abs(q.x / 7.4 % 1 - .5))
    q.mix("#1c1213", bar), q.G.__imul__(1 - bar)
    e = np.where(x < 29, np.minimum(np.abs(z - top), np.abs(z - 153)), 99)
    e = np.minimum(e, np.where((z > 153) & (z < 176), np.abs(x - 28), 99))
    iron(q, step(3.6, 3.1, e) * (1 - k * 0))
    q.mix(INK, .8 * step(.9, .4, np.abs(e - 3.6)))
    rivets(q, q.x, np.where(z > 160, z - top - .4, 99), 9, 1.2, "#d8d4da")
    s = np.where(z > top + 2, x, 99)
    iron(q, step(5.2, 4.7, s)), q.mix(INK, .8 * step(.9, .4, np.abs(s - 5.2))), rivets(q, z, s, 9, 1.4, "#d8d4da")
    q.mix("#ff9a3c", .5 * f * step(213, 224, z)), q.G.__setitem__(slice(None), np.maximum(q.G, .7 * f * step(216, 226, z)))


def limb_p(q, joint, wide, long, seed):
    bricks(q, q.S * wide, q.T * long, 13, 8, seed, .6)
    a, b = joint
    k = step(a, a + .015, q.T) * step(b, b - .015, q.T)
    fire(q, k, .35 + .3 * np.abs(q.S - .5))
    for t in (a, b, .95):
        iron(q, step(2.6, 2.2, np.abs(q.T - t) * long)), q.mix(INK, .8 * step(.8, .3, np.abs(np.abs(q.T - t) * long - 2.6)))


def helm_p(q):
    L.metal(q, 4)
    moved(q, (0, 3 / 1.02, 2))
    helm_slits(q, "#ffa52e", 1., gap=2, trim="#8a868c", r=2.4)


def plate_p(q):
    bricks(q, (q.S - .5) * 62, (q.T - .5) * 62, 14, 8, 9, .5)
    r = np.hypot(q.S - .5, q.T - .5) * 2
    k = step(.72, .76, r)
    iron(q, k), q.mix(INK, .85 * step(.03, .01, np.abs(r - .74)))
    rivets(q, np.arctan2(q.S - .5, q.T - .5) * 25, (r - .86) * 28, 13.1, 1.8, "#d8d4da")


iron_p = lambda q: L.metal(q, 6)
PAINT = dict(torso=torso_p, arm=lambda q: limb_p(q, (.45, .57), 78, 92, 5), leg=lambda q: limb_p(q, (.47, .55), 84, 124, 7), hand=lambda q: (iron_p(q), fist_lines(q, IRON[1])), thumb=iron_p, foot=lambda q: (iron_p(q), mace_rings(q, (.4, .7), .014, IRON[1])), helm=helm_p, ridge=lambda q: (iron_p(q), rivets(q, q.T * 60, (q.S - .5) * 14, 9, 1.2, "#d8d4da")),
             collar=lambda q: (iron_p(q), glow(q, .8 * step(.12, .02, q.T), "#ff8a2a", None), rivets(q, q.S * 120, (q.T - .55) * 22, 12, 1.7, "#d8d4da")), pauldron=plate_p, rail=lambda q: (iron_p(q), rivets(q, q.T * 70, (np.abs(q.S - .5) - .12) * 24, 11, 1.3, "#d8d4da")), cuff=lambda q: (iron_p(q), rivets(q, q.S * 90, (q.T - .5) * 10, 11, 1.6, "#d8d4da")),
             belt=lambda q: (iron_p(q), rivets(q, q.S * 110, (q.T - .5) * 18, 11, 1.8, "#d8d4da")), buckle=L.plate, tasset=lambda q: (iron_p(q), L.trim(q, (np.maximum(np.abs(q.S - .5) * 1.0, np.abs(q.T - .5)) - .43) * 32)), knee=L.plate)
make_monster("forge_golem", "hero", 270, (3500, 400), shape, PAINT, sizes={"head": 1.08, "neck_01": .8}, shift={"head": (0, -4, -8)}, apart=("ridge",))
