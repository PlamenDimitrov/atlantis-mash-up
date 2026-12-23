"""Chainbreaker: a huge scarred bull man with a glowing iron hammer and a burning broken shackle."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

SK, SK_D, SK_L = "#8f6250", "#432823", "#cda08a"
C = right(HAND)
D = unit((-.80, -.30, .16))
U = unit(np.array((0, -.1, 1.)) - D * np.array((0, -.1, 1.)).dot(D))
BULK = [(124, -1, 18, 14, 14), (134, -1, 23, 18, 18), (147, -2, 24, 19, 16), (160, -2, 26, 20, 17), (174, -2, 31, 23, 21), (188, 0, 35, 24, 25), (201, 3, 33, 20, 26), (212, 3, 27, 15, 25), (221, -2, 19, 13, 23), (229, -8, 14, 11, 17)]


def shape(m):
    torso(m, 1.16, 1.05, BULK)
    arms(m, 1.55, fore=1.05)
    fists(m, 1.42)
    legs(m, 1.36, beast=True)
    hooves(m, 1.28)
    bull_head(m, 1.05, 12)
    bull_kit(m, [(8, 0, 250, 6.8), (22, -4, 251, 6.6), (36, -10, 254, 5.6), (45, -17, 263, 3.8), (47, -21, 276, .3)], 1.05, n=7)
    skirt(m, [(150, -2, 29, 21, 19), (128, -2, 36, 24, 23), (98, -3, 42, 28, 27)], 16, jag=21, fn=6)
    m.dish("buckle", (0, -23, 147), (0, -1, .05), 11, 9, 3, on("pelvis"), n=6, rings=(0, .7, 1), lip=2, skip=True, big=1.5)
    m.limb("tail", [(0, 17, 134, 3, 3, "pelvis"), (0, 31, 120, 2.6, 2.6, "pelvis"), (3, 36, 98, 2.4, 2.4, "pelvis"), (5, 35, 88, 6, 6, "pelvis"), (6, 34, 70, .3, .3, "pelvis")], 5, up=(0, 1, .3), size=(20, 60), skip=True)
    # One shoulder plate with spikes, on the left.
    shoulder(m, c=(38, 2, 209), d=(.6, -.08, .8), rx=23, ry=23, high=13, n=11, lip=7, mirror=False)
    for a, b, r in (((42, 0, 218), (56, -2, 246), 5.5), ((52, -6, 207), (74, -10, 222), 4.6), ((36, 12, 218), (42, 22, 240), 4.4)):
        m.horn("spike", [(*a, r), (*b, .3)], on("clavicle_l"), n=5, mirror=False, size=(18, 28), fr=[0, 1], skip=r < 5)
    for s, w, part in ((1, "lowerarm_l", "hot"), (-1, "lowerarm_r", "cuff")):
        a, d = np.array((58 * s, -10.5, 156.5)), unit((17.6 * s, -22.9, -22.9))
        m.limb(part, [(*(a - d * 9), 14, 14, w), (*(a - d * 3), 15, 15, w), (*(a + d * 3), 14.6, 14.6, w), (*(a + d * 9), 13, 13, w)], 9, caps=(-1, -1), size=(80, 34), fr=[0, 3], skip=s < 0)
    m.chain("chain", [(66, -8, 146), (68, -7, 134), (69, -7, 122), (70, -6, 110), (71, -6, 98), (72, -5, 86), (72, -5, 74)], "lowerarm_l", 3.6, (16, 80))
    # Hammer.
    shaft(m, C - D * 44, C + D * 62, 3.4, "hand_r", size=(20, 130))
    h = C + D * 66
    st = [(-38, 17), (-22, 17.5), (-21, 13.5), (17, 13.5), (18, 17.5), (32, 16.5)]
    m.limb("hammer", [(*(h + U * t), r, r, "hand_r") for t, r in st], 8, up=D, e=.45, caps=(0, 0), big=1.25, flat=True, fn=4, fr=[0, 2, 3, 5])
    for i, (x, y) in enumerate(((8, 6), (-8, 5), (0, -9))):
        p = h + D * x + unit(np.cross(D, U)) * y
        m.horn("nail", [(*(p + U * 30), 4.4), (*(p + U * 46), .3)], on("hand_r"), n=4, mirror=False, size=(16, 20), skip=True)
        m.horn("ember", [(*(p - U * 36), 5), (*(p - U * 53), .3)], on("hand_r"), n=4, mirror=False, size=(16, 20), skip=i > 0, up=D)


def skin(q):
    tone(q, SK, SK_D, SK_L, 1, 11, .85)


def scars(q, lines):
    for l in lines:
        brush(q, l, 1.5, "#e0b3a0", .9, sym=False)
        brush(q, l, .6, "#6b2f2a", .9, sym=False)


def torso_p(q):
    skin(q)
    muscles(q, SK_D, SK_L, 1.)
    fur(q, "#1f1412", "#4a302a", 2, .9 * step(-.1, .3, q.N[:, 1]) * step(200, 214, q.z) + .6 * step(214, 224, q.z))
    f = q.N[:, 1] < 0
    xz = np.c_[q.x, 0 * q.x, q.z]
    for pts in ([(-20, 0, 196), (-6, 0, 180)], [(-24, 0, 188), (-12, 0, 172)], [(10, 0, 168), (19, 0, 158)], [(4, 0, 196), (14, 0, 190)]):
        d, at = line(xz, pts)
        w = np.sin(np.pi * np.clip(at, .06, .94))
        q.mix("#e0b3a0", .9 * f * step(1.6 * w + .4, 1.6 * w - .4, d))
        q.mix("#6b2f2a", .9 * f * step(.7 * w + .3, .7 * w - .3, d))
    for pts in ([(34, 212), (0, 182), (-28, 152)], [(-34, 212), (0, 182), (28, 152)]):
        d, _ = line(np.c_[q.x, q.z], pts)
        if pts[0][0] < 0:
            d = np.where(f, 99, d)
        edge(q, d, 3.6, "#4e3226", "#82593f")
        rivets(q, q.z, d, 8, 1.0, "#c9c4b8")


def arm_p(q):
    skin(q)
    limb_lines(q, SK_D, SK_L, .95)
    brush(q, [(36, -9, 192), (45, -8, 182)], 1.3, "#e0b3a0", .85)
    brush(q, [(36, -9, 192), (45, -8, 182)], .5, "#6b2f2a", .9)


def leg_p(q):
    tone(q, "#6a4337", "#2f1b18", "#a47361", 3, 9, .8)
    limb_lines(q, "#2f1b18", "#a47361", .6, False)
    fur(q, "#2f1b18", "#8a5c4c", 3, .85 * step(.3, .7, q.T), 1.2)


def head_p(q):
    tone(q, "#73493b", "#2f1b18", "#b58270", 5, 9, .8)
    fur(q, "#2f1b18", "#94614f", 5, .5, 1., (0, 1, 0))
    bull_face(q, "#1f1210", "#d09a84", "#ff8a24", 1., "#4a2c26", ring="#d5cfc0", r=1.05)
    brush(q, [(5, -30, 238), (11, -20, 226)], 1.2, "#e0b3a0", .9, sym=False)


def skirt_p(q):
    leather(q, "#5e3d2c", "#2a1916", "#8c6148")
    folds(q, 10, "#2a1916", "#8c6148", .7)
    torn(q, "#1c100e", .8)
    edge(q, (q.T - .09) * 55, 4.6, "#4e3226", "#82593f")
    rivets(q, q.S * 190, (q.T - .09) * 55, 12, 1.4, "#c9c4b8")


def iron(q, seed=6):
    steel(q, "#5c5a5c", "#262528", "#a9a6a4", seed)
    q.mix("#6b4032", .45 * step(.55, .7, noise(q.P, 6, 12)))


def hot(q):
    iron(q)
    n = noise(q.P, 6, 15)
    a = step(.38, .62, n + .25 * np.sin(q.T * math.pi) - .1)
    glow(q, a, "#f0641c", "#ffd56a")
    edge(q, (np.abs(q.T - .5) - .36) * 34, 1.8, "#4a4648", "#a9a6a4")
    q.G[:] *= step(.42, .38, np.abs(q.T - .5))


def hammer_p(q):
    iron(q, 9)
    t = q.T
    for x in (.33, .70):
        edge(q, (t - x) * 90, 1.6, "#8a8688", "#dedad6")
    s = q.S * 4 % 1
    dot_ = np.hypot((s - .5) * 26, (t - .515) * 90)
    q.mix(INK, .8 * step(5.6, 4.6, dot_))
    q.mix("#a86a3c", step(4.6, 3.8, dot_))
    q.mix("#eab27a", step(2.4, 1.4, dot_))
    n = noise(q.P, 8, 16)
    lava = step(.30, .06, t + .3 * (n - .5))
    glow(q, lava, "#f0641c", "#ffd56a")
    c = step(.03, .01, np.abs(n - .5)) * step(.34, .3, t)
    glow(q, np.maximum(c, 0), "#ffb03a", None, .9)


PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (skin(q), fist_lines(q, SK_D)), thumb=skin, leg=leg_p, head=head_p, skirt=skirt_p, chain=iron, cuff=lambda q: (iron(q), edge(q, (np.abs(q.T - .5) - .36) * 34, 1.8, "#8a8688", "#dedad6"), rivets(q, q.S * 80, (q.T - .5) * 34, 11, 1.6, "#d5dadc")),
             hot=hot, hammer=hammer_p, nail=lambda q: bone(q, "#8f8c8a", "#2f2d30", "#e9e6e2"), spike=lambda q: bone(q, "#b8b0a0", "#4b443e", "#f0eadc"), ember=lambda q: (q.base("#ff8a24"), q.mix("#ffe08a", step(.5, 1, q.T)), glow(q, 1 + 0 * q.T, None or "#ff9a2e", "#ffd56a")),
             hoof=lambda q: (tone(q, "#33262a", "#141014", "#6b585a", 4, 7, .8), fur(q, "#2f1b18", "#8a5c4c", 3, step(.35, .15, q.T)), q.mix(INK, .9 * step(.035, .015, np.abs(q.S - .5)) * step(.3, .42, q.T))),
             ear=lambda q: tone(q, "#73493b", "#2f1b18", "#b58270"), horn=lambda q: bone(q, "#a89a86", "#3a2f2a", "#e9dfca", 7, "#4a3e36"), mane=lambda q: (q.base("#2f1f1b"), fur(q, "#150d0c", "#64463c", 8, 1., 1.3)),
             tail=lambda q: (skin(q), q.mix("#2f1f1b", step(.52, .6, q.T))), buckle=lambda q: (iron(q), edge(q, (np.hypot(q.S - .5, q.T - .5) - .38) * 20, 1., "#c9c4b8", "#ffffff"), q.mix("#dedad6", step(.17, .13, np.abs(q.S - .5) + np.abs(q.T - .5)))),
             pauldron=lambda q: (metal(q, "#4c7f7c", "#1f3f45", "#a6d6c8", 8, "#a0643c", .6), edge(q, (np.hypot(q.S - .5, q.T - .5) - .43) * 46, 2., "#a0643c", "#eab27a"), rivets(q, np.arctan2(q.S - .5, q.T - .5) * 17, (np.hypot(q.S - .5, q.T - .5) - .43) * 46, 8.9, 1., "#ffe0b0")),
             shaft=lambda q: (wood(q, "#4c3428", "#1f1412", "#7d5b46"), q.mix("#1f1412", .8 * step(.25, .4, np.abs((q.T * 36 + q.S) % 1 - .5)) * step(.62, .6, q.T))))
build("chainbreaker", "hero", 270, (3500, 400), shape, PAINT, apart=("shaft", "hammer", "nail", "ember"))
