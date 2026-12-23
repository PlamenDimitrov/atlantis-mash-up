"""Cerberon: a stocky bronze machine dog with three heads, blue fire in eyes and mouths, a spiked collar and an arrow tail."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

BZ, BZ_D, BZ_L = "#b0713a", "#45281a", "#f2bf7a"
ST, ST_D, ST_L = "#62676c", "#25282c", "#b4bcc2"
TE = "#38dcf0"
RM, RO = 1.42, 1.24                              # size of the middle and the outer heads
A = rad(48)
O = np.array((0, -36, 88.))
R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1.]])
MOVE = (R, O - R @ O + np.array((20, 6, -4.)))
AT = lambda p: tuple(MOVE[0] @ np.array(p, float) + MOVE[1])
twin = lambda p: (-p[0], p[1], p[2])
NECK, HEAD, END = AT((0, -50, 88)), AT((0, -74, 104)), AT((0, -110, 100))
JOINTS = [("neck_l", "spine_03", NECK, HEAD), ("head_l", "neck_l", HEAD, END), ("neck_r", "spine_03", twin(NECK), twin(HEAD)), ("head_r", "neck_r", twin(HEAD), twin(END))]


def collar(m, r, w, n, mirror=False, move=None, spikes=10):
    m.move = move
    c, d = np.array((0, -53, 92.5)), unit((0, -30, 17))
    m.limb("collar", [(*(c - d * 6), r, r, w), (*(c - d * 5), r + 2.4, r + 2.4, w), (*(c + d * 5), r + 1.6, r + 1.6, w), (*(c + d * 6), r - 1, r - 1, w)], n, up=(0, 0, 1), mirror=mirror, fn=6, fr=[1, 3], size=(120, 16))
    v = np.cross(d, (1, 0, 0))
    for i in range(spikes):
        a = math.tau * (i + .5) / spikes
        k = np.array((1., 0, 0)) * math.sin(a) + v * math.cos(a)
        m.horn("nail", [(*(c + k * (r + 1)), 3), (*(c + k * (r + 14)), .3)], on(w), n=4, mirror=mirror, size=(14, 18), skip=True)
    m.move = None


def shape(m):
    st = [(68, 80, 10, 11, 13), (56, 83, 20, 18, 21), (40, 84, 21, 18, 21), (38, 84, 16, 15, 16), (14, 84, 17.5, 16, 19), (12, 84, 25, 24, 25), (-10, 86, 28, 28, 30), (-32, 88, 29, 28, 32), (-48, 89, 25, 23, 28), (-58, 91, 15, 14, 18)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 18, W=hound_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1), fn=8, fr=[0, 1, 2, 4, 7, 9], big=1.35)
    wolf_head(m, r=RM, n=12)
    wolf_head(m, "head_l", "head_l", ("spine_03", "neck_l", "neck_l"), 12, True, RO, MOVE, "2")
    collar(m, 23.5, "neck_01", 14, spikes=9)
    collar(m, 20.5, "neck_l", 12, True, MOVE, 7)
    hound_legs(m, 1.5, 10)
    m.chain("chain", [(0, -72, 72 - 9 * i) for i in range(6)], "spine_03", 3.4, (16, 80))
    # Tail: grey rings that swing down and up again to an arrow.
    p = [(60, 80, 8, "tail_01"), (78, 72, 6.6, "tail_01"), (96, 60, 5.6, "tail_02"), (114, 55, 4.8, "tail_02"), (130, 61, 4.2, "tail_03"), (138, 76, 3.6, "tail_03"), (136, 94, 3, "tail_03"), (133, 106, 2.4, "tail_03")]
    m.limb("tail", [(0, y, z, r, r, w) for y, z, r, w in p], 8, up=(0, 0, 1), fn=4, fr=[0, 2, 4, 7], size=(34, 130), caps=(None, 1))
    m.slab("arrow", [(0, 30), (12, 0), (4, 4), (0, -4), (-4, 4), (-12, 0)], (0, 133, 106), (.55, .8, 0), (0, -.12, 1), 2.6, on("tail_03"), big=1.6, mid=(0, 6))
    m.limb("hump", [(0, 10, 106, 12, 6, "spine_02"), (0, 2, 112, 13, 7, "spine_02"), (0, -14, 114, 12, 7, "spine_02"), (0, -22, 111, 9, 5, "spine_03")], 8, up=(0, 0, 1), caps=(1, 1), skip=True, e=.7)
    m.limb("pipe", [(15, -2, 100, 7.4, 7.4, "spine_02"), (16, 0, 112, 7.4, 7.4, "spine_02"), (16, 0, 113, 5.6, 5.6, "spine_02"), (17, 2, 134, 5.6, 5.6, "spine_02"), (17.6, 8, 144, 5.6, 5.6, "spine_02"), (18, 18, 150, 5.8, 5.8, "spine_02"), (18.2, 19, 150.5, 7.2, 7.2, "spine_02"), (18.4, 24, 152.5, 7.2, 7.2, "spine_02")],
           9, up=(1, 0, 0), mirror=True, fn=4, fr=[0, 3, 7], size=(40, 76))
    m.mouth("bore", (18.4, 24, 152.5), (.05, .93, .36), 7.2, 5, "spine_02", 9, True, (18, 18))
    for i, y in enumerate((22, 34, 46, 57)):
        z = 100 - 2 * (i == 3)
        m.horn("spike", [(0, y, z - 2, 4), (0, y + 7, z + 11 - i, .3)], on("spine_01" if y < 40 else "pelvis"), n=4, mirror=False, size=(16, 20), skip=True)


def bronze(q, seed=1):
    metal(q, BZ, BZ_D, BZ_L, seed)


def body_p(q):
    bronze(q)
    y, z = q.y, q.z
    g = step(12.5, 13.5, y) * step(39.5, 38.5, y)
    q.mix("#3a2a24", g)
    r = np.abs((y + .25 * (z - 82)) / 5.4 % 1 - .5)
    q.mix("#7a4d2c", g * step(.36, .25, r))
    q.mix("#c98f50", g * step(.2, .05, r))
    for c in (-10, -32):
        edge(q, np.where(z > 74, y - c, 99), 1.1, "#d3934c", "#ffe3ac")
    for c in (11, 41.5):
        edge(q, y - c, 2., "#d3934c", "#ffe3ac")
    edge(q, np.where((y < 11) | (y > 42), z - 74 - .12 * y, 99), 1.6, "#d3934c", "#ffe3ac")
    edge(q, np.where(z < 74, q.x, 99), 1.2, BZ_D)
    q.mix(BZ_D, .6 * step(68, 56, z))
    for c in ((26, -20, 96), (24, -42, 92), (17, 50, 96)):
        dot(q, c, 4., INK), dot(q, c, 3.2, "#8b959b"), dot(q, c, 1.4, "#2a3034")


def head_paint(r, move):
    def f(q):
        bronze(q, 2)
        N = q.N.copy()
        headspace(q, r, move)
        y, z = q.y, q.z
        eyes(q, (8.8, -89, 110), 3.1, TE, "#ffffff", stretch=(1.2, 1.5, .75), glows=1., big=1.6)
        brush(q, [(2, -99, 108), (7.5, -91, 115), (13, -78, 117)], 1.9, BZ_D)
        brush(q, [(2, -99, 110.4), (7.5, -90, 117.6), (12, -78, 120)], 1., "#ffe3ac", .8)
        dot(q, (0, -115, 105), 4.4, INK, stretch=(1, 1, .8))
        for yy in (-99, -103, -107):
            brush(q, [(0, yy, 110), (4.5, yy + 1, 109), (7.5, yy + 1, 104)], .8, BZ_D, .8)
        for a in ((3, 9), (6, 14)):
            brush(q, [(a[0], -88, 116), (a[1], -76, 118)], .8, BZ_D, .7)
        dot(q, (13, -80, 102), 5, INK), dot(q, (13, -80, 102), 4, "#d3934c"), dot(q, (13, -80, 102), 2.2, BZ_D)
        edge(q, y + 74, 1.2, "#d3934c", "#ffe3ac")
        q.N[:] = N
    return f


def leg_p(q):
    bronze(q, 3)
    t = q.T
    j = step(.43, .44, t) * step(.55, .54, t)
    q.mix("#2b3033", j)
    q.mix("#8b959b", j * step(.2, .4, np.abs(t * 40 % 1 - .5)))
    for c in (.42, .56, .95):
        edge(q, (t - c) * 90, 1.5, "#d3934c", "#ffe3ac")
    q.mix(BZ_D, .8 * step(.025, .01, np.abs(np.abs(q.S - .5) - .17)) * step(.6, .62, t) * step(.92, .9, t))
    q.mix("#ffe3ac", .5 * step(.06, .02, np.abs(q.S - .5)) * step(.6, .62, t) * step(.92, .9, t))


def neck_p(q):
    bronze(q, 5)
    q.mix(INK, .8 * step(.38, .46, np.abs(q.T * 5 % 1 - .5)))


def tail_p(q):
    steel(q, ST, ST_D, ST_L, 5)
    k = q.T * 15 % 1
    q.mix(INK, .85 * step(.16, .06, k))
    q.mix(ST_L, .6 * step(.14, .22, k) * step(.45, .3, k))


def maw_p(q):
    q.base("#0f4a6a")
    glow(q, .35 + .65 * step(.2, .8, q.T + .3 * (noise(q.P, 5, 3) - .5)), TE, "#eaffff")


jaw_p = lambda q: (bronze(q, 6), q.mix(BZ_D, .6 * step(.6, 1, q.N[:, 2])), rivets(q, q.T * 44, (np.abs(q.S - .5) - .25) * 50, 9, 1.1, "#ffe3ac"))
stl = lambda q: steel(q, ST, ST_D, ST_L, 7)
PAINT = dict(body=body_p, neck=neck_p, neck2=neck_p, head=head_paint(RM, None), head2=head_paint(RO, MOVE), jaw=jaw_p, jaw2=jaw_p, maw=maw_p, maw2=maw_p, ear=lambda q: (bronze(q), q.mix(BZ_D, .8 * step(.18, .1, np.abs(q.S - .5)) * step(.05, .2, q.T))), tooth=lambda q: bone(q, "#ece4cc", "#8a7a5a", "#ffffff"),
             leg=leg_p, hind=leg_p, paw=lambda q: (bronze(q, 7), mace_rings(q, (.4, .62), .02), q.mix(INK, .8 * step(.02, .008, np.abs(np.abs(q.S - .5) - .07)) * step(.6, .7, q.T))), claw=lambda q: bone(q, "#d8ccae", "#5a4a3a", "#fbf4e2"), bolt=lambda q: bolt_p(q, BZ, BZ_D, BZ_L),
             collar=lambda q: (stl(q), edge(q, (np.abs(q.T - .5) - .36) * 16, 1., ST_L), rivets(q, q.S * 120, (q.T - .5) * 16, 10, 1.4, "#e8eef0")), nail=lambda q: bone(q, "#9aa2a6", "#3a4044", "#f2f6f7"), chain=stl, tail=tail_p, arrow=lambda q: (stl(q), q.mix(ST_L, .7 * step(.3, .42, np.abs(q.S - .5)))),
             hump=lambda q: (bronze(q, 8), mace_rings(q, (.25, .5, .75), .03, BZ_D)), pipe=lambda q: (metal(q, "#c49242", "#5a3a1c", "#ffe39a", 9), mace_rings(q, (.17, .46, .6, .74, .9), .014)), bore=lambda q: (q.base("#c49242"), q.mix(INK, step(.41, .38, np.hypot(q.S - .5, q.T - .5)))), spike=lambda q: bone(q, "#a7abaa", "#3c4042", "#eff3f2"))
build("cerberon", "cerberon", 400, (5000, 600), shape, PAINT, JOINTS, axis=1)
