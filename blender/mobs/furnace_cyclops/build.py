"""Furnace Cyclops: a huge bare-chested smith, one orange eye, a furnace in his belly and a cannon for a right arm."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

SK, SK_D, SK_L = "#b3705a", "#5a2c28", "#e6a88a"
BZ, BZ_D, BZ_L = "#a9713a", "#4d2f1c", "#f2c27a"
BIG = [(122, -1, 19, 15, 15), (134, -3, 25, 22, 19), (147, -4, 28, 26, 18), (160, -4, 29, 27, 18), (174, -2, 32, 25, 21), (188, 0, 35, 23, 24), (201, 3, 33, 19, 25), (212, 3, 25, 14, 22), (221, 0, 15, 10, 17), (232, -3, 9.5, 7, 11)]
FD = unit((17.6, -22.9, -22.9))


def shape(m):
    torso(m, 1.14, 1.05, BIG, big=1.45)
    arms(m, 1.55, fore=1.02, side="l")
    arms(m, 1.55, side="r", part="iron_arm", fr=(0, 3, 5))
    fists(m, 1.45, side="l")
    legs(m, 1.35, low=1.1)
    feet(m, 1.45)
    human_head(m, 1.25, 14, nose=False, dy=-4, dz=-3)
    if not m.far:
        m.limb("nose", [(0, -21.5, 242, 2, 1.5, "head"), (0, -25, 236, 4.4, 3.6, "head"), (0, -21, 233, 3, 1.6, "head")], 6, plane=(0, 0, 1), size=(18, 14))
        ears(m, (13.4, -4, 243), (24, -1, 252), 4.8)
    m.limb("beard", [(0, -9, 231, 13.5, 14.5, "head"), (0, -12, 220, 13.5, 14, "head"), (0, -15, 206, 8, 10, "head"), (0, -20, 193, .5, .5, "head")], 9, plane=(0, 0, -1), size=(50, 34), fn=4, fr=[0, 1, 3], jag=0)
    # Furnace door on the belly.
    m.dish("furnace", (0, -29.5, 161), (0, -1, .05), 19, 17, 5, on("spine_02"), n=14, rings=(0, .62, .66, .97, 1), lip=5, fn=7, big=1.6)
    skirt(m, [(147, -4, 32.5, 28.5, 20.5), (130, -4, 36, 30, 24), (102, -4, 41, 31, 27)], 16, part="skirt", fn=6)
    m.limb("apron", [(0, -4, 145, 32, 31.5, None), (0, -4, 128, 37, 33, None), (0, -4, 102, 42, 34, None), (0, -4, 74, 42, 36, None)], 8, W=skirt_w, plane=(0, 0, -1), arc=(-58, 58), both=True, size=(70, 74), fn=3, fr=[0, 3], e=.9)
    for s in (1, -1):
        m.limb("belt", [(21 * s, -20, 146, 3.4, 1.6, "spine_02"), (24 * s, -23, 180, 3.4, 1.6, "spine_04"), (17 * s, -12, 210, 3.4, 1.6, "spine_05"), (12 * s, 14, 216, 3.4, 1.6, "spine_05")], 4, up=(0, -1, 0), size=(14, 70), skip=True)
    shoulder(m, c=(38, 2, 208), d=(.6, -.08, .8), rx=22, ry=22, high=13, n=11, lip=8, mirror=False, side=-1)
    # The right arm: bronze, ending in a small cannon.
    a = np.array((65.5, -20, 147))
    f = lambda t: right(a + FD * t)
    prof = [(-14, 14), (-10, 17), (-3, 17), (-2, 14), (14, 13), (15, 16), (20, 16), (21, 14.5), (30, 15.5), (31, 18.5), (38, 18.5)]
    m.limb("cannon", [(*f(t), r, r, "lowerarm_r" if t < -8 else "hand_r") for t, r in prof], 10, up=(0, 0, 1), caps=(-1, None), fn=5, fr=[1, 5, 10], big=1.3)
    m.mouth("bore", f(38), right(FD), 18.5, 10, "hand_r")
    m.limb("pipe", [(-46, 10, 172, 3.4, 3.4, "lowerarm_r"), (-60, 6, 168, 3.4, 3.4, "lowerarm_r"), (-70, -8, 158, 3.4, 3.4, "hand_r"), (-74, -20, 148, 3.4, 3.4, "hand_r")], 6, up=(0, 0, 1), size=(20, 50), caps=(0, 0), skip=True)
    for x in (13, -13):
        m.limb("stack", [(x, 24, 190, 6, 6, "spine_05"), (x * 1.2, 30, 214, 5.6, 5.6, "spine_05"), (x * 1.2, 30, 215, 7.4, 7.4, "spine_05"), (x * 1.25, 31, 224, 7.4, 7.4, "spine_05")], 8, up=(0, 1, 0), caps=(None, -3), size=(40, 40), fn=4, fr=[0, 3])


def skin(q):
    tone(q, SK, SK_D, SK_L, 1, 11, .85)
    q.mix("#3a2220", .35 * step(.6, .8, noise(q.P, 9, 33)))              # soot


def torso_p(q):
    skin(q)
    muscles(q, SK_D, SK_L, .9, belly=False)
    r = np.hypot(q.x / 21, (q.z - 161) / 19)
    f = step(.1, -.2, q.N[:, 1])
    q.mix("#ff9a4a", .55 * f * step(1.55, 1., r))
    q.mix(SK_D, .8 * f * step(1.16, 1.05, r))
    edge(q, q.z - 144, 3.4, "#4e3226", "#82593f")
    fur(q, "#3a1e1a", "#5e332a", 2, .5 * f * step(182, 196, q.z) * step(16, 6, np.abs(q.x)))


def head_p(q):
    skin(q)
    f = step(.2, -.2, q.N[:, 1])
    x, z = q.x, q.z - 248
    r = np.hypot(x / 1.15, z)
    q.mix(SK_D, .8 * f * step(9.4, 7.6, r))
    q.mix(INK, f * step(7.6, 6.8, r))
    e = f * step(6.6, 6., r)
    q.mix("#fff0c8", e)
    a = f * step(5.2, 4.6, np.hypot(x, z))
    q.mix("#f27a16", a)
    q.mix("#ffd45a", a * step(4.2, 2., np.hypot(x, z + 1.4)))
    q.mix(INK, f * step(2.3, 1.7, np.hypot(x, z)))
    q.mix("#ffffff", f * step(1.4, .8, np.hypot(x + 2, z - 2)))
    q.G[:] = np.maximum(q.G, .9 * a * step(1.7, 2.3, np.hypot(x, z)))
    lid = z - 4.4 + .35 * np.abs(x)                                       # angry brow
    k = f * step(-.4, .6, lid) * step(10, 8.5, r)
    q.mix(SK, k)
    q.mix("#2a1512", f * step(1.8, 1.1, np.abs(lid - .8)) * step(9.6, 8.6, r))
    brush(q, [(0, -20, 231.5), (4, -19, 231), (7.5, -16, 229.5)], 1.4, "#3a1614")
    for zz in (260, 263):
        brush(q, [(0, -16, zz), (5, -15, zz + .7), (9, -11, zz)], .7, SK_D, .7)
    fur(q, "#2a1512", "#6b3a26", 5, .9 * step(.0, .4, q.N[:, 1]) * step(259, 250, q.z))


def furnace_p(q):
    metal(q, BZ, BZ_D, BZ_L, 4)
    x, y = (q.S - .5) * 40, (q.T - .5) * 36
    r = np.hypot(x / 19, y / 17)
    rivets(q, np.arctan2(y, x) * 15, (r - .82) * 18, 7.85, 1.3, "#ffe3ac")
    edge(q, (r - .97) * 18, 1.2, BZ_L)
    k = step(.64, .60, r)
    q.mix("#4a120a", k)
    n = noise(q.P * (1, 1, .6), 5, 3)
    glow(q, k * step(.25, .75, .8 - y / 26 * -1 * .5 + .5 * (n - .5)), "#ff7418", "#ffe27a")
    bar = step(.17, .13, np.abs(x / 5.2 % 1 - .5)) * step(.64, .60, r)
    bar = np.maximum(bar, step(1.3, .9, np.abs(y)) * k)
    q.mix("#2a1712", bar)
    q.G *= 1 - bar


def iron_arm_p(q):
    metal(q, BZ, BZ_D, BZ_L, 6)
    for t in (.2, .42, .6, .78):
        edge(q, (q.T - t) * 90, 1.6, "#d39a52", "#ffe3ac")
    q.mix("#33231e", step(.44, .45, q.T) * step(.58, .57, q.T))
    q.mix("#8a7a70", .7 * step(.44, .45, q.T) * step(.58, .57, q.T) * step(.2, .4, np.abs(q.T * 40 % 1 - .5)))


def cannon_p(q):
    metal(q, BZ, BZ_D, BZ_L, 9)
    t = q.T
    for a in (.10, .20, .43, .53, .70):
        edge(q, (t - a) * 100, 1.5, "#d39a52", "#ffe3ac")
    rivets(q, q.S * 90, (t - .32) * 100, 11.25, 1.4, "#ffe3ac")
    edge(q, (t - .92) * 100, 1.5, "#d39a52", "#ffe3ac")


def bore_p(q):
    r = np.hypot(q.S - .5, q.T - .5) * 2
    metal(q, BZ, BZ_D, BZ_L, 9)
    q.mix("#2a100c", step(.80, .76, r))
    glow(q, step(.66, .40, r), "#ff7a1f", "#ffe08a")


def boot_p(q):
    leather(q, "#4e3226", "#241412", "#82593f")
    mace_rings(q, (.4, .55), .016)


def leg_p(q):
    leather(q, "#5b4438", "#2a1d1a", "#8c6e5c", 4)
    k = step(.58, .60, q.T)
    c = q.C.copy()
    metal(q, BZ, BZ_D, BZ_L, 3)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    for t in (.59, .76, .94):
        edge(q, (q.T - t) * 110, 1.6, "#d39a52", "#ffe3ac")


def apron_p(q):
    leather(q, "#6e4430", "#331c17", "#a06a4a", 7)
    folds(q, 3, "#331c17", "#a06a4a", .5)
    e = np.minimum(np.minimum(q.S, 1 - q.S) * 70, np.minimum(1 - q.T, 1) * 74)
    q.mix("#e0b080", .9 * step(1., .5, np.abs(e - 4)) * step(.3, .2, np.abs(q.T * 24 + q.S * 20) % 1 - .5))
    q.mix("#1f1110", .5 * step(.55, .75, noise(q.P, 9, 8)))
    n = noise(q.P, 3, 9)
    glow(q, step(.86, .92, n) * step(.4, .9, q.T), "#ff7418", None, .8)


bz = lambda q: metal(q, BZ, BZ_D, BZ_L, 12)
PAINT = dict(torso=torso_p, arm=lambda q: (skin(q), limb_lines(q, SK_D, SK_L, .95), q.mix("#4e3226", step(.74, .75, q.T)), edge(q, (q.T - .75) * 80, 1., BZ_L), edge(q, (q.T - .95) * 80, 1., BZ_L)), iron_arm=iron_arm_p, hand=lambda q: (skin(q), fist_lines(q, SK_D)), thumb=skin, leg=leg_p, foot=boot_p, head=head_p,
             nose=skin, ear=skin, beard=lambda q: (q.base("#40221b"), fur(q, "#1f0f0d", "#8a4a30", 8, 1., 1.2), q.mix("#ff8a2e", .45 * step(.8, 1, q.T))), furnace=furnace_p, skirt=lambda q: (leather(q, "#5b3c30", "#2a1916", "#8c6148"), folds(q, 10, "#2a1916", "#8c6148", .7), edge(q, (q.T - .07) * 55, 3.4, "#4e3226", "#82593f")),
             apron=apron_p, belt=lambda q: (leather(q, "#4e3226"), rivets(q, q.T * 70, (q.S * 2 % 1 - .5) * 10, 8, 1., BZ_L)), pauldron=lambda q: (bz(q), edge(q, (np.hypot(q.S - .5, q.T - .5) - .43) * 46, 2., "#d39a52", "#ffe3ac"), rivets(q, np.arctan2(q.S - .5, q.T - .5) * 17, (np.hypot(q.S - .5, q.T - .5) - .30) * 46, 8.9, 1.3, "#ffe3ac")),
             cannon=cannon_p, bore=bore_p, pipe=lambda q: (bz(q), mace_rings(q, (.15, .5, .85), .03)), stack=lambda q: (bz(q), mace_rings(q, (.4,), .02), q.mix(INK, step(.90, .93, q.T))))
build("furnace_cyclops", "hero", 280, (3500, 400), shape, PAINT)
