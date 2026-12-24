"""Siren of the Wreck: a singing ghost with teal skin, long wild hair, a torn dark blue dress and a brass speaking trumpet."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

SK = ("#7fd4c8", "#2c7a80", "#d4fff4")
L = Look(metal=BRASS, skin=SK, trim=GOLD, leather=BOOT, crack=0)
R = 1.14
HB = ("#2a9c94", "#0c4450", "#7cf0dc")
DR = ("#46599a", "#1a2248", "#94a8e4")
UN = ("#2f8f90", "#124650", "#90e4d4")
D = unit((-.62, -.42, -.66))


def shape(m):
    torso(m, 1.0, 1.0, LADY)
    arms(m, .84)
    fists(m, 1.06, side="r")
    open_hand(m, 1.12, "l", 1, palm_up=True)
    human_head(m, R, 14)
    # Hair: a cap and few big locks that float back.
    f = lambda h: FH(h, R)
    m.limb("hair", [(0, -2.4 * R, f(262), 7 * R, 6 * R, "head", dict(bb=9 * R)), (0, -3 * R, f(254.5), 12.4 * R, 11.4 * R, "head", dict(bb=15.6 * R)), (0, -1.6 * R, f(242), 14.6 * R, 10 * R, "head", dict(bb=17.4 * R)), (0, 3, f(222), 16 * R, 7 * R, "head", dict(bb=19 * R))], 13, plane=(0, 0, -1), arc=(34, 326), both=not m.far, jag=6, caps=(1, None) if False else (None, None), size=(120, 60), big=1.2, fn=6, fr=[0, 1, 3])
    m.limb("haircap", [(0, -1.6 * R, f(258), 11.4 * R, 11 * R, "head", dict(bb=14.4 * R)), (0, -1.2 * R, f(264.6), 8 * R, 8 * R, "head", dict(bb=10 * R))], 10, plane=(0, 0, 1), caps=(None, 3.4 * R), size=(70, 24), fn=5)
    W = {"head": 1.}
    for s, P in ((1, [(13, 6, 236, 7), (25, 14, 222, 9), (40, 22, 214, 7), (52, 26, 220, 4), (60, 28, 232, .4)]), (1, [(12, 14, 224, 8), (24, 26, 204, 10), (36, 36, 186, 7.6), (50, 42, 178, 4), (60, 44, 186, .4)]),
                 (-1, [(13, 6, 238, 7), (26, 12, 226, 9), (42, 18, 224, 7), (54, 20, 234, 4), (58, 20, 246, .4)]), (-1, [(12, 14, 222, 8), (22, 28, 200, 10), (30, 38, 176, 7.6), (42, 46, 162, 4), (54, 48, 166, .4)]),
                 (1, [(0, 18, 226, 10), (3, 32, 202, 12), (-2, 42, 176, 9), (6, 48, 156, 5), (16, 52, 146, .4)])):
        flame(m, "lock_", [(s * x, y, z, r) for x, y, z, r in P], W, up=(-.3 * s, .7, .7), thin=.42, n=6, size=(40, 90), fr=[0, 1, 4])
    for s in (1, -1):
        flame(m, "lock_", [(s * 13.4 * R, -9 * R, f(247), 3.6), (s * 16, -13, 218, 4.4), (s * 15, -21, 200, 3.4), (s * 20, -22, 186, .3)], W, up=(s, -.6, 0), thin=.5, n=5, size=(24, 60), skip=True)
    m.limb("band", [(0, -2.6 * R, f(z), 13 * R, 12.6 * R, "head", dict(bb=15.4 * R)) for z in (252, 257)], 12, plane=(0, 0, 1), arc=(-100, 100), both=True, size=(70, 10), skip=True)
    coral(m, "coral", (-14, -7, f(257)), (-.5, -.1, 1), .72, "head", (-1, 0, .2), r=3.8)
    coral(m, "coral", (14, -7, f(257)), (.6, -.1, 1), .5, "head", (1, 0, .2), r=3.8, skip=True)
    # Dress: bare shoulders, a shawl round the arms, a dark upper and a long teal lower skirt.
    m.limb("shawl", [(0, 0, 204, 35, 17, None, dict(bb=18)), (0, 0, 196, 39, 20.6, None, dict(bb=20)), (0, 1, 181, 41, 20.4, None, dict(bb=21))], 14, W=lambda p, *_: mixw(torso_w(p), {"upperarm_l" if p[0] > 0 else "upperarm_r": 1.}, .55 * float(step(18, 34, abs(p[0])))), plane=(0, 0, -1), both=not m.far, jag=9, size=(130, 34), fn=6, fr=[0, 2])
    m.limb("sleevee", [(44, 2.4, 178, 11, 11.4, "upperarm_l"), (48, 1, 170, 12, 12.4, {"upperarm_l": .5, "lowerarm_l": .5}), (56, -5, 156, 13.4, 14, "lowerarm_l")], 8, up=(0, -1, .2), mirror=True, both=True, jag=9, size=(60, 34), skip=True)
    skirt(m, [(148, -2, 15.6, 13, 12.4), (126, -1, 28, 22, 23), (88, 0, 38, 28, 33)], 14, part="dress", jag=15, fn=6, fr=[0, 2])
    skirt(m, [(118, -1, 25, 19.6, 21), (70, 1, 37, 26, 32), (20, 6, 50, 32, 46)], 14, part="under", jag=15, fn=6, fr=[0, 2], big=1.2)
    for c, r in (((-24, -15, 137), 5.4), ((-28, -9, 131), 5), ((26, -13, 137), 5)):
        shell(m, "shell", c, np.array(c) * (1, 1, 0), r, "pelvis", high=.7)
    # Trumpet.
    p = lambda t: tuple(C + D * t)
    m.limb("horn", [(*p(t), r, r, "hand_r") for t, r in ((-36, 4.6), (-32, 4.6), (-30, 3), (-4, 3.4), (16, 5), (18, 6), (21, 6), (23, 5.4), (46, 9.6), (62, 17), (66, 20))], 11, up=(0, 0, 1), caps=(1, -22), size=(70, 120), big=1.2, fn=5, fr=[0, 4, 8, 10])
    m.limb("loop", [(*(C + D * t + np.array((.2, -.75, .5)) * u), 1.7, 2.4, "hand_r") for t, u in ((-14, 3), (-12, 12), (8, 15), (24, 12), (26, 4))], 5, up=(1, 0, 0), size=(14, 50), skip=True)


def torso_p(q):
    cloth(q, *DR, 7, 2, .8)
    f, x, z = step(.25, 0, q.N[:, 1]), np.abs(q.x), q.z
    top = 193 - 3 * np.cos(x * .25) - 6 * step(8, 0, x)
    over(q, step(top, top + .6, z), L.skin), edge(q, z - top, 1.3, *GOLD)
    edge(q, np.where((f > .5) & (z < top), x - 11 - .10 * (z - 150), 99), .8, *GOLD)
    d = np.abs((z - 150) / 8 % 1 - .5 - .035 * x) * 8
    q.mix(INK, .9 * f * step(4.6, 4.2, x) * step(1.5, 1.1, d) * step(top - 3, top - 4, z)), q.mix(GOLD[1], f * step(4.2, 3.8, x) * step(.9, .6, d) * step(top - 3, top - 4, z)), q.mix(INK, .8 * f * step(.7, .3, x) * step(top, top - 1, z))
    q.mix(SK[1], .5 * step(1.2, .4, np.hypot(x * .2, z - 205 - x * .1)) * f)


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=HB, brow="#125058", lips="#1c4a58")
    eyes(q, (4.9, -14.5, 241.4), 2.1, "#8ffff0", "#ffffff", socket="#1f6a74", stretch=(1.35, 2, .8), glows=1., big=1.6)
    f = step(0, -.2, q.N[:, 1])
    q.mix("#1c4a58", f * step(1.1, .9, np.hypot(q.x / 3.3, (q.z - 229.8) / 3.1))), q.mix("#081c24", f * step(1., .8, np.hypot(q.x / 2.2, (q.z - 229.8) / 2.)))
    q.G[:] = np.maximum(q.G, .08)


PAINT = dict(torso=torso_p, arm=L.skin, hand=L.hand, thumb=L.skin, finger=L.skin, head=head_p, nose=L.skin, hair=lambda q: hair(q, HB, 11, 4, 1, .9), haircap=lambda q: hair(q, HB, 9, 4, 1, .8), lock_=lambda q: (hair(q, HB, 4, 4, 1, .9), q.mix(HB[2], .6 * step(.4, 1, q.T))), band=lambda q: (brass(q, 3), barnacles(q, 7, .5, 5)), coral=lambda q: coral_p(q, CO_R), shawl=lambda q: (cloth(q, *DR, 11, 5, .9), L.trim(q, (q.T - .06) * 40, 1.2), torn(q, "#6f6a92", .6, .85)), sleevee=lambda q: (cloth(q, *DR, 6, 5, .9), torn(q, "#6f6a92", .6, .85)),
             dress=lambda q: (cloth(q, *DR, 11, 5, 1.), torn(q, "#7a7aa4", .7, .82), L.trim(q, (q.T - .04) * 60, 1.4), weed(q, 1, 7, step(.55, .3, q.T)), barnacles(q, 10, .22, 4)), under=lambda q: (cloth(q, *UN, 13, 6, 1.), q.mix("#c4d8a0", .6 * step(.65, 1, q.T + .2 * noise(q.P, 7, 5)))), shell=shell_c, horn=lambda q: (brass(q, 4, ("#e8b03a", "#6e4614", "#fff0a8")), [L.trim(q, (q.T - t) * 100, 1.8) for t in (.10, .54, .97)], barnacles(q, 9, .15, 6)), loop=lambda q: brass(q, 3))
make_monster("siren_of_the_wreck", "hero", 230, (3500, 400), shape, PAINT, apart=("hair", "haircap", "lock_", "band", "coral", "horn", "loop"))
