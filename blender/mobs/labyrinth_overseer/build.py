"""Labyrinth Overseer: the bull lord in full green armour with gold scrolls, two axes and chimneys on his shoulders."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

TE, TE_D, TE_L = "#2f827a", "#12363c", "#86d6c4"
GO, GO_D, GO_L = "#b98d42", "#523618", "#ffe39c"
SK, SK_D, SK_L = "#7a4a35", "#351c17", "#b57e5e"
D = unit((.42, -.66, -.52))
X = unit(np.cross(D, (0, -1, 0)))
BULK = [(124, -1, 19, 15, 15), (134, -1, 24, 19, 18), (147, -2, 25, 20, 17), (160, -2, 28, 22, 18), (174, -2, 34, 26, 23), (188, 0, 38, 27, 27), (201, 3, 36, 22, 28), (212, 3, 28, 16, 26), (221, -2, 19, 13, 23), (229, -8, 14, 11, 17)]


def shape(m):
    torso(m, 1.16, 1.08, BULK, n=16, big=1.4, fr=(0, 2, 4, 5, 7, 9))
    arms(m, 1.55, fore=1.18)
    fists(m, 1.45)
    legs(m, 1.45, beast=True, n=10)
    hooves(m, 1.4)
    bull_head(m, 1.1, 14)
    bull_kit(m, [(8, 0, 249, 7), (20, -1, 249, 7), (32, -3, 254, 6.2), (38, -5, 266, 5), (35, -7, 279, 3.2), (29, -9, 290, .3)], 1.1, n=8)
    skirt(m, [(150, -2, 30, 23, 20.5), (131, -2, 36, 26, 24), (106, -3, 41, 30, 28)], 18, fn=6)
    for y0, y1, y2, f in ((-23.5, -30, -35, 1), (19, 26, 32, -1)):
        m.limb("tabard", [(0, y0, 148, 12, .9, None), (0, y1, 118, 13, .9, None), (0, y2, 74, 14, .9, None)], 6, W=skirt_w, plane=(0, 0, -1), size=(30, 74), jag=14, skip=f < 0)
    for s in (1, -1):
        w = {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}
        m.limb("tasset", [(26 * s, -10, 148, 13, 4, "pelvis"), (32 * s, -12, 126, 17, 6, w), (36 * s, -13, 104, 16, 5, w)], 6, up=(s, -.45, 0), size=(40, 48), plane=(0, 0, -1), e=.75, caps=(None, 0), fr=[0, 2], fn=4)
    m.limb("belt", [(0, -2, 153, 31, 24, None, dict(bb=21)), (0, -2, 142, 32, 25, None, dict(bb=22))], 14, W=lambda *a: {"pelvis": .6, "spine_01": .4}, plane=(0, 0, -1), caps=(-1, -1), size=(130, 16), skip=True)
    m.dish("buckle", (0, -27, 147), (0, -1, .03), 11, 11, 4, on("pelvis"), n=8, rings=(0, .7, 1), lip=3, skip=True, big=1.6)
    m.limb("tail", [(0, 19, 134, 3.2, 3.2, "pelvis"), (0, 36, 118, 2.8, 2.8, "pelvis"), (4, 43, 94, 2.4, 2.4, "pelvis"), (7, 42, 84, 7, 7, "pelvis"), (8, 41, 64, .3, .3, "pelvis")], 6, up=(0, 1, .3), size=(24, 70), skip=True)
    m.limb("collar", [(0, 1, 224, 23, 17, None, dict(bb=27)), (0, 2, 214, 31, 21, None, dict(bb=31))], 14, W=torso_w, plane=(0, 0, -1), size=(110, 16), both=True, skip=True)
    shoulder(m, c=(42, 3, 205), d=(.80, -.06, .60), rx=21, ry=24, high=10, n=12, lip=8, part="plate")
    shoulder(m, c=(38, 3, 212), d=(.58, -.06, .81), rx=24, ry=25, high=15, n=12, lip=9)
    for a, d in (((37, 8, 224), (.35, .35, .87)),):
        a, d = np.array(a, float), unit(d)
        m.limb("chimney", [(*(a + d * t), r, r, "clavicle_l") for t, r in ((0, 8.4), (6, 8.4), (7, 6), (17, 6), (18, 7.8), (24, 7.8))], 9, up=(0, 1, 0), mirror=True, size=(44, 40), fn=4, fr=[0, 5])
        m.mouth("bore", a + d * 24, d, 7.8, 4, "clavicle_l", 9, True, (18, 18), up=(0, 1, 0))
    m.dish("elbow", (60, 1, 169), (.75, .5, .4), 9, 10, 5, on("lowerarm_l"), n=8, rings=(0, 1), lip=3, mirror=True, skip=True)
    m.dish("knee", (18, -20, 74), (.12, -1, .2), 11, 13, 5, on("calf_l"), n=6, rings=(0, .7, 1), lip=5, mirror=True, skip=True)
    # The two axes.
    h = "hand_l"
    m.limb("shaft", [(*(HAND + D * t), r, r, h) for t, r in ((-42, 5), (-37, 5), (-36, 3.2), (76, 3.2), (77, 4.6), (84, 1))], 7, up=(0, 0, 1), mirror=True, size=(22, 150), caps=(1, 0), fn=3, fr=[2, 5])
    pts = [(-5, -11), (-17, -22), (-33, -30), (-41, -13), (-42, 6), (-35, 27), (-18, 15), (-5, 9), (5, 9), (18, 15), (35, 27), (42, 6), (41, -13), (33, -30), (17, -22), (5, -11)]
    far = [(-5, -9), (-33, -30), (-42, 0), (-35, 27), (-5, 9), (5, 9), (35, 27), (42, 0), (33, -30), (5, -9)]
    m.slab("axe", far if m.far else pts, HAND + D * 60, X, D, 3.6, on(h), big=1.5, mirror=True, mid=(0, 0))
    m.limb("socket", [(*(HAND + D * t), 5.2, 5.2, h) for t in (47, 72)], 8, up=(0, 0, 1), mirror=True, caps=(0, 0), size=(34, 26), skip=True)


def green(q, seed=1):
    metal(q, TE, TE_D, TE_L, seed, "#8a6a3a", .22)


def gold(q, seed=2):
    metal(q, GO, GO_D, GO_L, seed)


def scroll(q, u, v, r, turn=1, k=1., w=1.1):
    """A golden spiral of radius r in the flat coordinates u, v."""
    a = np.arctan2(v, u * turn)
    d = np.hypot(u, v)
    p = r / 2.2
    e = (d / p - a / math.tau) % 1
    e = np.minimum(e, 1 - e) * p
    q.mix(INK, .8 * k * step(w + .9, w + .3, e) * step(r + 1, r, d))
    a = k * step(w + .2, w - .2, e) * step(r + .6, r - .4, d)
    q.mix(GO, a), q.mix(GO_L, .6 * a * step(0, r, v + d * .3))


def torso_p(q):
    green(q)
    x, z, f = np.abs(q.x), q.z, step(.15, -.1, q.N[:, 1])
    sk = step(-.5, .5, z - 217 + .0 * x)
    scroll(q, x - 17, z - 194, 9.5, 1, f)
    scroll(q, x - 27, z - 183, 5.5, -1, f, .9)
    scroll(q, x - 17, z - 192, 11, 1, 1 - f)
    for pts in ([(0, 183), (9, 178), (22, 175), (38, 180)], [(0, 172), (12, 166), (30, 168)], [(0, 205), (8, 190), (0, 176)]):
        d, _ = line(np.c_[x, z], pts)
        edge(q, np.where(f > .5, d, 99), 1.5, GO, GO_L)
    for pts in ([(0, 170), (18, 176), (40, 172)], [(0, 202), (16, 211), (32, 212)]):
        d, _ = line(np.c_[x, z], pts)
        edge(q, np.where(f < .5, d, 99), 1.5, GO, GO_L)
    for zz in (160, 152):
        edge(q, np.where(z < 168, z - zz - .012 * x * x * -1, 99), 1., TE_L)
    c = q.C.copy()
    tone(q, SK, SK_D, SK_L, 3, 9, .8)
    fur(q, "#2a1613", "#8a5a44", 4, .9)
    q.C[:] = c * (1 - sk[:, None]) + q.C * sk[:, None]


def arm_p(q):
    tone(q, SK, SK_D, SK_L, 1, 9, .85)
    limb_lines(q, SK_D, SK_L, .9)
    w = step(.52, .53, q.T)
    q.mix("#4b3428", w), q.mix("#7d5b46", .8 * w * step(.2, .4, np.abs(q.T * 24 + q.S) % 1 - .3))
    k = step(.56, .57, q.T) * step(.95, .94, q.T) * step(.30, .29, np.abs(q.S - .5))
    c = q.C.copy()
    green(q, 5)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    s, t = (np.abs(q.S - .5) - .28) * 60, q.T
    ins = (t > .55) & (t < .955)
    edge(q, np.where(ins, s, 99), 1.6, GO, GO_L)
    for a in (.57, .94):
        edge(q, np.where(np.abs(q.S - .5) < .29, (t - a) * 80, 99), 1.6, GO, GO_L)
    scroll(q, (q.S - .5) * 60, (t - .74) * 80, 6, 1, 1., .9)


def leg_p(q):
    tone(q, "#50342b", "#251512", "#7d5646", 3, 9, .8)
    fur(q, "#251512", "#7d5646", 3, .7, 1.2)
    k = step(.60, .61, q.T) * step(.96, .95, q.T)
    c = q.C.copy()
    green(q, 6)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    for t in (.61, .95):
        edge(q, (q.T - t) * 110, 1.8, GO, GO_L)
    edge(q, np.where((q.T > .61) & (q.T < .95), (q.S - .5) * 60, 99), 1.2, GO, GO_L)


def head_p(q):
    tone(q, SK, SK_D, SK_L, 5, 9, .8)
    fur(q, "#2f1a15", "#8a5a44", 5, .5, 1., (0, 1, 0))
    x, top = np.abs(q.x), step(.1, .3, q.N[:, 2])                        # green plate on the forehead
    r = np.maximum(x / (10 + .28 * (q.y + 22)), np.abs(q.y + 21) / 12)
    k = top * step(1.02, .98, r)
    c = q.C.copy()
    green(q, 3)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    edge(q, np.where(q.N[:, 2] > .2, (r - 1) * 10, 99), 1.2, GO, GO_L)
    edge(q, np.where(k > .5, q.x, 99), 1., GO, GO_L)
    bull_face(q, "#1f1210", "#c08a6a", "#e8fbff", 1., "#8a5a44", r=1.1)


def plate_p(q):
    green(q, 7)
    r = np.hypot(q.S - .5, q.T - .5) * 2
    edge(q, (r - .88) * 25, 2., GO, GO_L)
    scroll(q, (q.S - .5) * 50, (q.T - .5) * 50, 11, 1, 1., 1.2)


def small_p(q):
    green(q, 8)
    r = np.hypot(q.S - .5, q.T - .5) * 2
    edge(q, (r - .84) * 12, 1.6, GO, GO_L)
    q.mix(TE_L, .6 * step(.4, .1, r))


def axe_p(q):
    steel(q, "#a8b2b6", "#4d575d", "#f2f8f9", 4)
    x, y = (q.S - .5) * 84, (q.T - .5) * 57
    k = step(33, 32, np.abs(x) + .012 * y * y)
    c = q.C.copy()
    metal(q, "#7a6238", "#33261a", "#cda866", 5)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    q.mix(INK, .8 * step(1.2, .5, np.abs(np.abs(x) + .012 * y * y - 33)))
    scroll(q, np.abs(x) - 20, y - 1, 8.5, 1, 1., 1.)


PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (tone(q, SK, SK_D, SK_L, 1, 9, .85), fist_lines(q, SK_D)), thumb=lambda q: tone(q, SK, SK_D, SK_L), leg=leg_p, head=head_p,
             hoof=lambda q: (tone(q, "#4a3a34", "#1c1412", "#85705f", 4, 7, .8), q.mix(INK, .9 * step(.035, .015, np.abs(q.S - .5)) * step(.3, .42, q.T))), ear=lambda q: tone(q, SK, SK_D, SK_L), horn=lambda q: bone(q, "#ddd0ae", "#7d6748", "#fbf4dc", 6), mane=lambda q: (q.base("#3a221c"), fur(q, "#1a0f0d", "#7a4e3c", 8, 1., 1.3)),
             skirt=lambda q: (leather(q, "#4b3428", "#231512", "#7d5b46"), folds(q, 12, "#231512", "#7d5b46", .7)), tabard=lambda q: (cloth(q, "#6b3f30", "#341c18", "#a06a50", 4, 6, .7, "#2a1614"), edge(q, (np.abs((q.S * 2) % 1 - .5) - .40) * 30, 1.2, GO, GO_L)),
             tasset=lambda q: (green(q, 9), edge(q, (np.abs(q.S - .5) - .24) * 60, 1.8, GO, GO_L), [edge(q, (q.T - t) * 48, 1.7, GO, GO_L) for t in (.5, .93)]), belt=lambda q: (leather(q, "#5b3828"), edge(q, (np.abs(q.T - .5) - .36) * 18, 1.2, GO, GO_L), rivets(q, q.S * 130, (q.T - .5) * 16, 13, 1.7, GO_L)),
             buckle=lambda q: (gold(q), edge(q, (np.hypot(q.S - .5, q.T - .5) - .30) * 24, 1., GO_D), q.mix(TE, step(.27, .24, np.hypot(q.S - .5, q.T - .5))), q.mix(TE_L, step(.13, .08, np.hypot(q.S - .53, q.T - .56)))), tail=lambda q: (tone(q, SK, SK_D, SK_L), q.mix("#2a1613", step(.52, .6, q.T))),
             collar=lambda q: (green(q, 4), edge(q, (q.T - .12) * 16, 1.4, GO, GO_L)), plate=plate_p, pauldron=plate_p, chimney=lambda q: (gold(q, 5), mace_rings(q, (.24, .62), .025, GO_D)), bore=lambda q: (gold(q), q.mix(INK, step(.40, .37, np.hypot(q.S - .5, q.T - .5)))), elbow=small_p, knee=small_p,
             shaft=lambda q: (wood(q, "#4c3428", "#1f1412", "#7d5b46"), q.mix(GO, step(.05, .04, q.T) + step(.93, .94, q.T)), mace_rings(q, (.06, .45, .72), .01, GO_L)), socket=lambda q: (gold(q, 6), mace_rings(q, (.3, .7), .03), q.mix(TE, step(.1, .06, np.abs(q.T - .5)))), axe=axe_p)
build("labyrinth_overseer", "hero", 320, (5000, 600), shape, PAINT, apart=("shaft", "axe", "socket"))
