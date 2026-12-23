"""Minotaur Slave: a brown bull man with broken chains and one axe."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

SK, SK_D, SK_L = "#a5613c", "#552a1d", "#dc9c6c"
C = right(HAND)
D = unit((-.60, -.25, .76))
X = unit(np.cross(D, (0, -1, 0)))
BULK = [(124, -1, 17, 12, 13), (134, -1, 21, 15, 16), (147, -2, 21, 15.5, 14), (160, -2, 24, 18, 15), (174, -2, 29.5, 21, 19), (188, 0, 32, 21, 21), (201, 2, 29, 17, 21), (211, 1, 24, 13, 20), (220, -2, 17, 11, 19), (229, -6, 13, 10, 15)]


def shape(m):
    torso(m, 1.1, 1.05, BULK)
    arms(m, 1.28)
    fists(m, 1.2)
    legs(m, 1.22, beast=True)
    hooves(m, 1.15)
    bull_head(m, 1.0)
    bull_kit(m, [(8, 0, 251, 5.8), (20, -2, 255, 5.6), (31, -5, 262, 4.6), (35, -8, 275, 2.8), (31, -11, 286, .3)])
    skirt(m, [(148, -2, 25, 18, 16.5), (127, -2, 32, 21, 21), (100, -3, 37, 25, 24)], 14, jag=20, fn=6)
    m.dish("buckle", (0, -19.5, 146), (0, -1, .05), 8, 8, 2.5, on("pelvis"), n=8, rings=(0, 1), lip=2, skip=True, big=1.5)
    m.limb("tail", [(0, 14, 134, 2.6, 2.6, "pelvis"), (0, 27, 120, 2.2, 2.2, "pelvis"), (3, 32, 98, 2, 2, "pelvis"), (5, 31, 88, 5, 5, "pelvis"), (6, 30, 72, .3, .3, "pelvis")], 5, up=(0, 1, .3), size=(20, 60), skip=True)
    for s, w in ((1, "lowerarm_l"), (-1, "lowerarm_r")):
        a = np.array((58.5 * s, -11, 156))
        d = unit((17.6 * s, -22.9, -22.9))
        m.limb("cuff", [(*(a - d * 4), 11, 11, w), (*(a + d * 4), 10.6, 10.6, w)], 8, caps=(-1, -1), size=(60, 18), skip=True)
    m.chain("chain", [(64, -12, 146), (65, -11, 137), (66, -10, 128), (65, -10, 119), (66, -10, 110), (67, -9, 101)], "lowerarm_l")
    n = [(26 * math.cos(a), 2 - 25.5 * math.sin(a), 214 - 32 * max(0, math.sin(a)) ** 1.5) for a in np.linspace(-.25, math.pi + .25, 13)]
    m.chain("collar", n, "spine_05", 2.6, (12, 90))
    shaft(m, C - D * 34, C + D * 78, 2.8, "hand_r", part="shaft")
    m.slab("axe", [(-4, -8), (-20, -20), (-31, -33), (-39, -13), (-39, 9), (-30, 25), (-19, 13), (-4, 8), (4, 6), (17, 9), (31, 22), (22, 0), (4, -6)], C + D * 62, X, D, 3.4, on("hand_r"), big=1.4, mid=(-6, 0))
    m.limb("socket", [(*(C + D * 53), 4.2, 4.2, "hand_r"), (*(C + D * 71), 4.2, 4.2, "hand_r")], 6, caps=(0, 0), size=(30, 20), skip=True)


def skin(q):
    tone(q, SK, SK_D, SK_L, 1, 10, .8)


def torso_p(q):
    skin(q)
    muscles(q, SK_D, SK_L, .9)
    fur(q, "#3a201a", "#6a4030", 2, .8 * step(212, 226, q.z))
    d, _ = line(np.c_[q.x, q.z], [(-28, 206), (0, 178), (24, 150)])
    k = step(.1, -.1, -q.N[:, 1])                              # strap on the back only
    a = np.where(q.N[:, 1] > 0, d, 99)
    edge(q, a, 3.2, "#6b4128", "#96643c")
    rivets(q, q.z, a, 8, .9, "#b9b2a4")


def arm_p(q):
    skin(q)
    limb_lines(q, SK_D, SK_L, .9)


def leg_p(q):
    tone(q, "#80492f", "#3f2018", "#b5764e", 3, 9, .8)
    limb_lines(q, "#3f2018", "#b5764e", .6, False)
    fur(q, "#3f2018", "#9c6242", 3, .85 * step(.35, .7, q.T), 1.2)


def head_p(q):
    tone(q, "#8a4c31", "#42211a", "#c07d55", 5, 9, .8)
    fur(q, "#42211a", "#b06f4a", 5, .5, 1., (0, 1, 0))
    bull_face(q, "#2e1713", "#d49a72", "#ffd56a", .5, "#6d3a2c", ring="#c9c4b8")


def skirt_p(q):
    leather(q, "#6f4a30", "#352018", "#9a6e49")
    folds(q, 9, "#352018", "#9a6e49", .7)
    torn(q, "#251512", .75)
    edge(q, (q.T - .07) * 50, 3.4, "#7f522f", "#b98650")
    rivets(q, q.S * 160, (q.T - .07) * 50, 10, 1., "#c9c4b8")


def axe_p(q):
    steel(q, "#7f8a90", "#3f474e", "#cdd6d8")
    r = noise(q.P, 7, 9)
    q.mix("#7a4a34", .75 * step(.52, .68, r))
    q.mix("#e8eeee", .8 * step(.13, .05, q.S) + .5 * step(.93, 1, q.S))
    q.mix(INK, .5 * step(.75, .85, noise(q.P, 2, 10)))


iron = lambda q: (steel(q, "#6e7378", "#2f3338", "#b9c0c4"), q.mix("#7a4a34", .45 * step(.55, .7, noise(q.P, 5, 12))))
links = lambda q: iron(q)
PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (skin(q), fist_lines(q, SK_D)), thumb=skin, leg=leg_p, head=head_p, skirt=skirt_p, axe=axe_p, chain=links, collar=links, socket=iron,
             hoof=lambda q: (tone(q, "#4a342c", "#1f1513", "#8a6a58", 4, 7, .8), fur(q, "#3f2018", "#9c6242", 3, step(.35, .15, q.T)), q.mix(INK, .9 * step(.035, .015, np.abs(q.S - .5)) * step(.3, .42, q.T))),
             ear=lambda q: (tone(q, "#8a4c31", "#42211a", "#c07d55"), q.mix("#c98f7d", .8 * step(.16, .08, np.abs(q.S - .5)) * step(.1, .3, q.T))),
             horn=lambda q: bone(q, "#cdbb95", "#5b4634", "#f3e8cb", 7, "#6a5644"), mane=lambda q: (q.base("#4a2a20"), fur(q, "#25130f", "#80503a", 8, 1., 1.3)),
             tail=lambda q: (skin(q), q.mix("#3a201a", step(.52, .6, q.T)), fur(q, "#1f100d", "#6a4030", 9, step(.55, .6, q.T))),
             buckle=lambda q: (iron(q), mace_rings(q, (), 0), edge(q, (np.hypot(q.S - .5, q.T - .5) - .36) * 16, .8, "#b9c0c4", "#ffffff"), edge(q, (np.hypot(q.S - .5, q.T - .5) - .16) * 16, .6, "#b9c0c4", "#ffffff")),
             cuff=lambda q: (iron(q), edge(q, (np.abs(q.T - .5) - .32) * 18, .9, "#a9b0b4", "#ffffff"), rivets(q, q.S * 60, (q.T - .5) * 18, 10, 1.2, "#d5dadc")), shaft=lambda q: (wood(q, "#6d452b"), q.mix("#3a2018", .8 * step(.25, .4, np.abs((q.T * 40 + q.S) % 1 - .5)) * step(.5, .45, q.T))))
build("minotaur_slave", "hero", 230, (2300, 250), shape, PAINT, apart=("shaft", "axe", "socket"))
