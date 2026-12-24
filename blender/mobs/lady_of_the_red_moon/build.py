"""Lady of the Red Moon: a pale sorceress in a red and black robe before a burning crescent moon of gears, with a war fan and a paper seal."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

BLK = ("#33303a", "#121015", "#7c7890")
RR = ("#b02c30", "#480f18", "#f58070")
L = Look(metal=BRASS, skin=("#f0d8cc", "#a87a78", "#fffaf2"), trim=GOLD, leather=BROWN_, crack=0)
R = 1.18
MC = np.array((0, 36, 250.))                             # the moon
MN = unit((0, -1, .42))
MV = unit(np.array((0, 0, 1.)) - MN * MN[2])
RO = 66
moon = lambda a, r: MC + (MV * math.cos(rad(a)) + np.array((1, 0, 0)) * math.sin(rad(a))) * r
wide = lambda t: 1.2 + 14.5 * math.sin(math.pi * t) ** .8


def shape(m):
    torso(m, 1.06, 1.06, LADY)
    arms(m, .9, fr=(0, 4, 7))
    sleeve(m, 1.22, 62, jag=0, n=10, wide=1.2, big=1.3)
    m.limb("puff", [(27, 3, 200, 9, 10, "upperarm_l"), (33, 3, 193, 13, 13.5, "upperarm_l"), (44, 2, 176, 14, 14, {"upperarm_l": .6, "lowerarm_l": .4})], 9, up=(0, -1, .2), mirror=True, caps=(-1, None), size=(70, 40), fn=4, fr=[0, 2])
    fists(m, 1.16)
    if not m.far:                                        # the gown hides them
        legs(m, .8, 7), feet(m, 1.1)
    f = lambda h: FH(h, R)
    human_head(m, R, 13)
    m.limb("hair", [(0, -2.6 * R, f(271), 6 * R, 6 * R, "head", dict(bb=7 * R)), (0, -2.6 * R, f(263), 12 * R, 12.4 * R, "head", dict(bb=15 * R)), (0, -2.6 * R, f(250), 14.4 * R, 11 * R, "head", dict(bb=18 * R)), (0, -1 * R, f(232), 14.4 * R, 8 * R, "head", dict(bb=18 * R)), (0, 2, 196, 17, 9, {"spine_05": 1.}, dict(bb=20)), (0, 5, 150, 19, 8, "spine_03", dict(bb=21)), (0, 10, 104, 13, 4, {"pelvis": .8, "thigh_l": .1, "thigh_r": .1}, dict(bb=23))], 12, plane=(0, 0, -1), arc=(46, 314), both=True, caps=(2, None), jag=12, size=(110, 170), fn=6, fr=[0, 2, 4, 6], big=1.1)
    maedate(m, R, .72, disc=5.6, z=256)
    m.limb("circlet", [(0, -2.6 * R, f(h), 15.2 * R, 15.6 * R, "head", dict(bb=18.4 * R)) for h in (253, 258.5)], 12, plane=(0, 0, 1), caps=(-1, -1), size=(100, 12), skip=True)
    for s in (1, -1):
        m.limb("tassel", [(15.6 * R * s, -8 * R, f(254), 1.4, 1.4, "head"), (17 * R * s, -9 * R, f(243), 2.8, 2.8, "head"), (17 * R * s, -9 * R, f(222), 3.6, 3.6, "head")], 5, up=(0, -1, 0), caps=(None, 1), size=(14, 34), skip=True)
    skirt(m, [(152, -2, 18, 14.6, 14.6), (118, -2, 31, 24, 27), (62, 0, 42, 31, 40), (9, 3, 53, 38, 56)], 16, part="gown", fn=8, fr=[0, 2, 3])
    skirt(m, [(153, -2, 20, 16.4, 16.4), (118, -2, 33.5, 26.5, 29.5), (62, 0, 46, 34, 44), (20, 5, 60, 40, 66)], 16, part="robe", arc=(24, 336), jag=8, fn=8, fr=[0, 2, 3], big=1.3)
    m.limb("obi", [(0, -2, 170, 20.4, 17.6, None, dict(bb=14.6)), (0, -2, 146, 21, 17.6, None, dict(bb=17.6))], 12, W=torso_w, plane=(0, 0, -1), caps=(-1, -1), size=(110, 30), fn=6)
    gear(m, "cog", (0, -20.5, 159), (0, -1, .1), 10, on("spine_02"), 10, 2, 4, skip=True)
    for s in (1, -1):
        m.limb("ribbon", [(3 * s, -20, 152, 3.6, 1.4, "pelvis"), (6 * s, -27, 122, 4.4, 1.4, {"pelvis": .5, "thigh_l": .25 + .1 * s, "thigh_r": .25 - .1 * s}), (9 * s, -33, 78, 5, 1.4, {"pelvis": .4, "thigh_l": .3 + .15 * s, "thigh_r": .3 - .15 * s})], 4, up=(0, -1, 0), caps=(None, 0), size=(16, 70), skip=True)
    # The moon: a crescent, open to the upper right of the lady, with gears and flames.
    S5 = "spine_05"
    A = np.linspace(-6, 276, 19)
    m.limb("moon", [(*moon(a, RO - wide(i / 18)), wide(i / 18), 3.4 if 0 < i < 18 else .4, S5, dict(e=1.)) for i, a in enumerate(A)], 6, up=tuple(MN), plane=None, size=(70, 300), fn=4, fr=[0, 3, 6, 9, 12, 15, 18], big=1.3)
    for a, r in ((60, 12), (135, 17), (205, 12)):
        gear(m, "cog", moon(a, RO - 15) - MN * -3.4, MN, r, on(S5), 10, 3, 9, back=True, skip=a != 135, fn=6)
    for i, a in enumerate((8, 38, 68, 98, 128, 158, 188, 218, 250)):
        o, d = moon(a, RO - 3), unit(moon(a - 26, RO + 12) - moon(a, RO - 3))
        l = (26, 32, 36, 34, 32, 30, 30, 28, 24)[i]
        flame(m, "fire", [(*(o - d * 5), 7), (*(o + d * l * .4), 6.4), (*(o + d * l), .3)], S5, up=tuple(MN), thin=.45, n=5, size=(34, 44), skip=i % 2 == 1, fr=[0, 2])
    m.limb("arm_m", [(0, 12, 196, 4, 4, S5), (*moon(180, RO - 20), 4, 4, S5)], 6, up=(1, 0, 0), size=(16, 40), skip=True)
    # Open fan.
    ey = unit((-.42, -.34, .84))
    ex = unit(np.cross(ey, (.25, -1, .1)))
    k = 5 if m.far else 11
    m.slab("fan", [(-4, -2)] + [(62 * math.sin(rad(a)), 62 * math.cos(rad(a))) for a in np.linspace(-80, 80, k)] + [(4, -2)], C - ey * 4, ex, ey, 2, on("hand_r"), mid=(0, 28), size=(130, 70), big=1.3)
    d = unit((.30, -.30, -1))
    m.slab("seal", [(-8, 0), (8, 0), (8, 36), (0, 34), (-8, 37)], HAND + (4, -3, -4), unit(np.cross(d, (.2, -1, .3))), d, .8, on("hand_l"), size=(30, 60), big=1.3)


def torso_p(q):
    L.skin(q)
    f, x, z = step(.3, 0, q.N[:, 1]), q.x, q.z
    top = 193 - 9 * step(16, 0, np.abs(x)) * f
    over(q, step(top, top - 1, z), lambda q: cloth(q, *BLK, 6, 2, .5)), L.trim(q, z - top, 1.4)
    over(q, step(17, 18, np.abs(x) - .2 * (200 - z)) * step(top, top - 1, z), lambda q: cloth(q, *RR, 6, 3, .7))
    q.mix(L.K[1], .4 * f * step(2, 0, np.abs(x)) * step(top - 1, top + 1, z) * step(198, 194, z))


def head_p(q):
    L.skin(q), head_space(q, R)
    human_face(q, "#8f5a68", "#ffffff", "#ff9a2a", 1., "#a5182a", r=2.1)
    brush(q, [(2, -17, 246), (6, -15, 248.4), (11, -11, 247.4)], 1., "#1e1518", 1.), dot(q, (0, -15, 251), 1.6, "#a5182a", 1., stretch=(.7, 2, 1.4))


def moon_p(q):
    metal(q, *RR, 4)
    s = np.abs(q.S - .5)
    d = np.linalg.norm(q.P - MC, axis=1)
    w = np.array([wide(t) for t in np.clip(q.T, 0, 1)])
    v = (RO - d) / (2 * w)                                  # 0 = outer edge, 1 = inner edge
    edge(q, (v - .06) * 30, 2., *GOLD), edge(q, (v - .94) * 30, 2., *GOLD)
    k = step(.16, .22, v) * step(.86, .80, v) * step(.30, .22, np.abs(q.T * 15 % 1 - .5))
    glow(q, k, "#ff7a1e", None, .6), q.mix(INK, .8 * step(.05, .02, np.abs(np.abs(q.T * 15 % 1 - .5) - .31)) * step(.14, .2, v) * step(.88, .82, v))


def fan_p(q):
    cloth(q, *RR, 1, 1, 0)
    x, y = (q.S - .5) * 122, q.T * 64 - 2
    a, d = np.arctan2(x, y), np.hypot(x, y)
    k = np.abs(a / math.tau * 32 % 1 - .5)
    q.mix(RR[1], .6 * step(.3, .5, k)), q.mix(RR[2], .4 * step(.2, 0, k))
    over(q, step(20, 19, d), lambda q: brass(q, 3)), q.mix(INK, .8 * step(.8, .3, np.abs(d - 19.6)) + .7 * step(.36, .46, k) * step(20, 19, d))
    y0 = 46 + 4 * np.sin(a * 11)
    q.mix(GOLD[0], .95 * step(y0, y0 + .8, d)), q.mix(INK, .7 * step(.7, .3, np.abs(d - y0))), edge(q, d - 33, 1.1, *GOLD), edge(q, d - 60, 1.4, *GOLD)


red = lambda q, n=6, s=3: cloth(q, *RR, n, s, .9)
PAINT = dict(torso=torso_p, arm=lambda q: red(q), puff=lambda q: (red(q), L.trim(q, (q.T - .1) * 40, 1.4)), sleeve=lambda q: (red(q, 7), flame_hem(q, .70, 6), L.trim(q, (q.T - .96) * 60, 1.4)), hand=L.hand, thumb=L.skin, leg=L.skin, foot=L.skin, head=head_p, nose=L.skin, hair=lambda q: hair(q, BLK, 15, 4, 6, .8), crest=lambda q: (brass(q, 3), q.mix("#fff0b0", .5 * step(.3, .8, q.T))), sun=gear_p, circlet=lambda q: brass(q, 4), tassel=lambda q: hair(q, RED, 6, 3, 1), gown=lambda q: (cloth(q, *BLK, 14, 4, 1.), L.trim(q, (q.T - .96) * 150, 1.6), q.mix(GOLD[0], .85 * step(.16, .11, np.hypot(q.S * 16 % 1 - .5, (q.T * 14 % 1 - .5) * .8)) * step(.80, .82, q.T))),
             robe=lambda q: (red(q, 15, 5), flame_hem(q, .74, 11), L.trim(q, (np.abs(q.S - .5) - .425) * 300, 1.8), L.trim(q, (q.T - .975) * 150, 1.6)), obi=lambda q: (cloth(q, *BLK, 4, 3, .4), [L.trim(q, (q.T - t) * 30, 1.3) for t in (.1, .9)], over(q, step(.10, .09, np.abs(q.T - .5)), lambda q: tone(q, *RR, 3))), cog=gear_p, cog_back=gear_p, ribbon=lambda q: (red(q, 2), L.trim(q, (q.T - .93) * 70, 1.4)), moon=moon_p, fire=fire_t, arm_m=lambda q: brass(q, 4), fan=fan_p, seal=seal_p)
make_monster("lady_of_the_red_moon", "hero", 300, (5000, 600), shape, PAINT, apart=("crest", "sun", "moon", "cog", "fire", "arm_m", "fan", "seal"))
