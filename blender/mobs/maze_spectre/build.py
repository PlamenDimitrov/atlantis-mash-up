"""Maze Spectre: an empty teal robe with glowing hands and a crystal staff."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

RO, RO_D, RO_L = "#2f8583", "#123f49", "#6fd0c2"
DK, DK_D, DK_L = "#3b4a55", "#1a232c", "#667a84"
BZ, BZ_D, BZ_L = "#a8743c", "#4f3020", "#eabf7c"
C = right(HAND)
D = unit((-.07, -.02, 1))


def shape(m):
    torso(m, .92, .95)
    arms(m, .9, fr=(0, 3, 7))
    sleeve(m, 1., 12, jag=9, n=9)
    fists(m, .95, side="r")
    open_hand(m, 1.05, "l", 4)
    skirt(m, [(156, -2, 21.5, 17, 15), (138, -2, 22, 17.5, 16), (104, -2, 28, 22, 24), (62, 0, 35, 27, 34), (22, 4, 43, 31, 44)], 16, part="robe", W=robe_w, jag=21, big=1.0, fn=7, fr=[0, 2, 4])
    m.limb("tabard", [(0, -18.5, 150, 7, .8, "pelvis"), (0, -22, 122, 9, .8, None), (0, -26.5, 88, 8, .8, None), (0, -30, 60, .5, .3, None)], 4, W=skirt_w, plane=(0, 0, -1), size=(24, 60), skip=True)
    hood(m, 1.02, 12, peak=5)
    m.limb("cape", [(0, 6, 224, 13, 10, None), (0, 9, 207, 25, 13, None), (0, 13, 180, 27, 15, None), (0, 21, 130, 32, 20, None), (0, 32, 70, 34, 22, None)], 10, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-82, 82), both=True, jag=22, size=(80, 110), fn=4, fr=[0, 2, 4])
    m.limb("mantle", [(0, 0, 231, 11, 12, None), (0, 0, 221, 14, 14, None), (0, 1, 210, 23, 17, None), (0, 0, 194, 27, 21, None)], 12, W=torso_w, plane=(0, 0, -1), jag=6, size=(90, 34), skip=True)
    shoulder(m, c=(33, 3, 205), d=(.5, -.05, .87), rx=17, ry=15, high=7, n=9, lip=4)
    for a, b, r in (((31, 3, 211), (43, 5, 236), 5.6), ((38, -3, 208), (53, -4, 221), 4), ((38, 9, 208), (52, 13, 222), 4)):
        m.crystal("crystal", a, b, r, on("clavicle_l"), mirror=True, skip=r < 5)
    m.dish("buckle", (0, -19.5, 152), (0, -1, 0), 7, 7, 3, on("spine_01"), n=8, rings=(0, 1), lip=2, skip=True, big=1.4)
    shaft(m, C - D * 136, C + D * 94, 2.5, "hand_r", part="shaft", size=(16, 200))
    t = C + D * 94
    m.limb("head", [(*(t - D * 5), 3.4, 3.4, "hand_r"), (*t, 5, 5, "hand_r"), (*(t + D * 5), 3, 3, "hand_r")], 6, caps=(0, 1), size=(24, 20), skip=True)
    if not m.far:
        for i in range(4):
            x = np.array((math.cos(math.tau * (i + .5) / 4), math.sin(math.tau * (i + .5) / 4), 0))
            m.limb("prong", [(*(t + D * 2), 1.8, 1.8, "hand_r"), (*(t + D * 12 + x * 11), 2, 2, "hand_r"), (*(t + D * 25 + x * 10), 1.4, 1.4, "hand_r"), (*(t + D * 33 + x * 5), .2, .2, "hand_r")], 4, up=x, size=(12, 34))
    m.crystal("flame", t + D * 5, t + D * 48, 7.5, on("hand_r"), n=6, mid=.35, size=(34, 44))


def robe(q, n=12, seed=1):
    cloth(q, RO, RO_D, RO_L, n, seed, .75)


def robe_p(q):
    robe(q)
    k = step(.48, .95, q.T)
    q.mix("#5fe0d4", .55 * k)
    q.mix("#c8fff4", .6 * step(.82, 1.02, q.T + .1 * (noise(q.P, 6, 5) - .5)))
    q.G[:] = np.maximum(q.G, .35 * step(.6, 1, q.T))
    edge(q, (q.T - .13) * 130, 3.2, "#5b3c2a", "#8c6244")
    f = np.abs(np.abs(q.S - .5) - .10 - .05 * q.T)
    edge(q, np.where(q.T > .16, f * 110, 99), 1.4, BZ, BZ_L)


def torso_p(q):
    tone(q, DK, DK_D, DK_L, 2)
    for z in (196, 186, 176, 166):
        P = np.c_[np.abs(q.x), q.z]
        d, _ = line(P, [(0, z - 6), (13, z + 2)])
        edge(q, np.where(q.N[:, 1] < .1, d, 99), 1.3, BZ, BZ_L)
    q.mix(RO, step(14, 15, np.abs(q.x)) + (q.N[:, 1] > .1))
    folds(q, 14, RO_D, RO_L, .5 * step(14, 15, np.abs(q.x)))


def hands(q):
    q.base("#49dcdc")
    q.mix("#c9fffb", .8 * step(-.1, .8, q.N[:, 2] - .3 * q.N[:, 1]))
    q.mix("#1f8fa0", .6 * step(.1, -.7, q.N[:, 2]))
    q.G[:] = .8


def face_p(q):
    q.base("#071318")
    d = np.hypot((q.S - .5) * 26, (q.T - .5) * 40)
    q.mix("#5fe8e0", .9 * step(.9, 1.0, np.maximum(d / 14.5, 0) + .12 * (noise(q.P, 4, 2) - .5)) * (q.y < -14))
    q.G[:] = .7 * step(.9, 1.05, d / 14.5) * (q.y < -14)
    a = step(1, .7, np.hypot((np.abs(q.S - .5) * 26 - 3.4) / 1.9, (q.T - .47) * 40 / 1.0 + (np.abs(q.S - .5) * 26 - 3.4) * -.35))
    glow(q, a, "#7ffcf4", "#ffffff")


def hood_p(q):
    robe(q, 7, 4)
    edge(q, q.y + 17.4, 1.3, "#5fd6cb", "#d8fff6")


def pauldron_p(q):
    metal(q, "#3f7f80", "#173c46", "#9fe0d6", 7)
    r = np.hypot(q.S - .5, q.T - .5) * 34
    edge(q, r - 14, 1.8, BZ, BZ_L)
    edge(q, r - 9, .9, BZ, BZ_L)


bronze = lambda q: metal(q, BZ, BZ_D, BZ_L, 8)
PAINT = dict(torso=torso_p, arm=lambda q: robe(q, 5, 2), sleeve=lambda q: (robe(q, 6, 3), q.mix("#8ff2e4", .7 * step(.9, .97, q.T))), hand=lambda q: hands(q), thumb=hands, finger=hands, robe=robe_p, face=face_p, hood=hood_p, crystal=crystal, pauldron=pauldron_p,
             tabard=lambda q: (cloth(q, "#4b4038", "#241d1c", "#7b6a58", 3, 6), edge(q, (np.abs((q.S * 2) % 1 - .5) - .36) * 26, 1., BZ, BZ_L)), cape=lambda q: (robe(q, 8, 5), torn(q, "#5b4a40", .7)), mantle=lambda q: (robe(q, 9, 6), q.mix(RO_D, .7 * step(.8, 1, q.T))),
             buckle=lambda q: (bronze(q), edge(q, (np.hypot(q.S - .5, q.T - .5) - .30) * 16, .8, BZ_D), glow(q, step(.16, .12, np.hypot(q.S - .5, q.T - .5)), "#46d8d8", "#e0ffff", .8)),
             shaft=lambda q: (wood(q, "#4a4056", "#231d2c", "#7c6f8c"), q.mix(BZ, step(.92, .93, q.T) + step(.06, .05, q.T))), head=bronze, prong=bronze, flame=lambda q: crystal(q, "#45e4ea", "#1b9fc0", "#f0ffff", 1.))
build("maze_spectre", "hero", 210, (2000, 250), shape, PAINT, apart=("shaft", "head", "prong", "flame"))
