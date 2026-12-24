"""Ash Lion: a big lion of charcoal with a mane that blows back into smoke-dark flames with burning tips."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

GR = ("#64616a", "#28262d", "#a19da6")


def shape(m):
    st = [(66, 86, 10, 11, 12), (54, 88, 18, 16, 20), (34, 88, 17.5, 15.5, 17), (12, 88, 19, 16.5, 19), (-12, 89, 22, 20, 24), (-34, 91, 23.5, 22, 27), (-52, 94, 20, 20, 23), (-66, 100, 15, 15, 16)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 14, W=trunk_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1), fn=6, fr=[0, 1, 3, 5, 7], big=1.35)
    beast_legs(m, 1.22, 10, low=1.1)
    beast_head(m, [(-62, 108, 15, 14, 14), (-76, 111, 17.5, 15.5, 14), (-90, 110, 16, 12, 9), (-99, 106.5, 11.5, 9, 7), (-110, 104.5, 10.5, 7.8, 6), (-117, 104, 8, 6, 5)],
               [(-80, 96, 11, 5, 8), (-94, 89, 9.4, 4, 7), (-105, 86.5, 7.6, 3.4, 6), (-110, 86, 5.4, 3, 4.6)], [(-82, 100, 11.4, 5, 5), (-96, 97, 9.4, 5, 7), (-105, 95, 7.4, 4, 7)],
               ((6.6, -113, 100, 11), (8, -106, 100, 5), (5.6, -106, 89, -9), (7, -99, 90, -4)), 14)
    m.limb("ear", [(12, -72, 121, 4, 2.4, "head"), (16, -70, 129, 6, 2.4, "head"), (18, -69, 135, 2, 1, "head")], 6, mirror=True, up=(0, -1, .2), caps=(None, 1), size=(24, 20), skip=True)
    # Mane: one thick collar and big locks that blow back.
    m.limb("mane", [(0, -87, 109, 16, 15, "head", dict(bb=12)), (0, -81, 109, 26, 25, "head", dict(bb=26)), (0, -66, 106, 33, 31, {"neck_02": .7, "head": .3}, dict(bb=36)), (0, -46, 101, 33, 32, {"neck_01": .5, "spine_03": .5}, dict(bb=36)), (0, -24, 95, 25, 25, "spine_03", dict(bb=27)), (0, -14, 90, 18, 15, "spine_03", dict(bb=20))],
           12, up=(0, 0, 1), plane=(0, 1, 0), fn=6, fr=[0, 2, 5], size=(170, 84), big=1.1)
    w = {"neck_01": .5, "spine_03": .5}
    for i, (a, l, r) in enumerate(((0, 46, 13), (32, 44, 13), (64, 38, 12.5), (98, 33, 12), (132, 28, 11.5), (166, 22, 10))):
        for y0, k in ((-70, 1.), (-46, .86)):
            if y0 == -46 and i in (3, 5):
                continue
            a_ = a + (14 if y0 == -46 else 0)
            d = np.array((math.sin(rad(a_)), 0, math.cos(rad(a_))))
            c = np.array((0, y0, 103.)) + d * 25
            tip = d * l * .62 * k + (0, l * .95 * k, (12 if a < 90 else 0))
            flame(m, "lock", [(*c, r * k), (*(c + d * l * .3 * k + (0, l * .28 * k, 0)), r * .95 * k), (*(c + d * l * .42 * k + (0, l * .66 * k, 3)), r * .5 * k), (*(c + tip), .2)], w if y0 == -46 else "neck_02", up=tuple(np.cross(d, (0, 1, 0))), n=5, thin=.42,
                  mirror=a_ > 0, skip=y0 == -46 or i in (3, 5), fr=[0, 1, 3], size=(30, 50))
    t = [(0, 62, 90, 5, "tail_01"), (0, 82, 82, 3.6, "tail_01"), (0, 102, 64, 3.2, "tail_02"), (0, 122, 58, 3, "tail_03"), (0, 134, 64, 6.6, "tail_03"), (0, 142, 82, .3, "tail_03")]
    m.limb("tail", [(x, y, z, r, r, w) for x, y, z, r, w in t], 7, up=(0, 0, 1), fn=3, fr=[0, 2, 5], size=(26, 100))


def body_p(q):
    tone(q, *GR, 1, 11, .9)
    a = np.arctan2(q.x, q.z - 88) * 20
    lava(q, np.c_[q.y, a], 24, 1.2, 4, .34, GR[1], .15)
    for p in ([(20, -34, 104), (24, -22, 88), (20, -26, 72)], [(16, 44, 104), (20, 34, 90), (17, 38, 76)], [(20, 4, 74), (20, 22, 78)]):
        brush(q, p, 1.6, GR[1], .75)


def head_p(q):
    tone(q, *GR, 2, 8, .85)
    x, y, z = np.abs(q.x), q.y, q.z
    q.mix("#8d8991", .7 * step(-97, -104, y) * step(103, 100, z))
    dot(q, (0, -119, 107.5), 5, INK, stretch=(1.15, 1, .75))
    brush(q, [(0, -119, 104), (0, -118, 100)], .9, INK)
    dot(q, (9.6, -96, 113.6), 5.4, GR[1], .85, stretch=(1, 1.4, .9), soft=1.6)
    eyes(q, (9.8, -96.5, 113), 2.7, "#ffa52e", "#fff2b8", stretch=(1.1, 1.5, .75), glows=1., big=1.5)
    brush(q, [(2.5, -101, 112.5), (8, -97, 117.4), (14, -88, 118)], 1.9, GR[1], 1.)
    brush(q, [(2, -100, 115.4), (7, -96, 120), (12, -88, 121)], 1.1, GR[2], .8)
    brush(q, [(4.6, -98, 114), (5.4, -112, 109)], 1., GR[1], .8)
    for i in (0, 3, 6):
        dot(q, (8.6, -110 + i, 102 + .2 * i), .7, INK)
    q.mix(GR[1], .8 * step(-70, -66, y))


def strands(q, n=9):
    q.base("#4a464d")
    s = (q.S * n + .5 * np.sin(q.T * 7 + q.S * 9)) % 1
    q.mix("#1b191f", .9 * step(.3, .47, np.abs(s - .5))), q.mix("#8a858f", .6 * step(.2, .04, np.abs(s - .42)))


def mane_p(q):
    strands(q, 26)
    s = np.abs((q.S * 26 + .5 * np.sin(q.T * 7 + q.S * 9)) % 1 - .5)
    glow(q, step(.42, .48, s) * step(.42, .7, q.T) * step(.4, .6, noise(q.P, 14, 5)), HOT, HOT_L)


def lock_p(q):
    strands(q, 5)
    t = q.T + .3 * (noise(q.P, 7, 5) - .5)
    q.mix("#8a2c14", step(.32, .55, t)), glow(q, step(.45, .75, t), HOT, None), q.mix("#ffd070", step(.75, 1., t))


maw_p = lambda q: (q.base("#a82c10"), glow(q, .4 + .6 * step(.1, .8, q.T), "#ff7a1c", HOT_L))
gr = lambda q: tone(q, *GR, 5, 8, .85)
PAINT = dict(body=body_p, head=head_p, jaw=lambda q: (gr(q), fur(q, GR[1], GR[2], 4, .8 * step(.55, .8, q.T) + .3), glow(q, .8 * step(.2, 0, q.T) * 0, HOT)), maw=maw_p, tooth=lambda q: bone(q, "#f0dcb0", "#b07040", "#fffbe8"), ear=lambda q: (gr(q), q.mix(GR[1], .8 * step(.2, .1, np.abs(q.S - .5)))), mane=mane_p, lock=lock_p,
             leg=lambda q: (beast_leg_p(q, GR, 3, 0), lava(q, along(q, 52, 90), 17, 1.1, 5, .4, GR[1], .1)), hind=lambda q: (beast_leg_p(q, GR, 6, 0), lava(q, along(q, 52, 90), 17, 1.1, 9, .32, GR[1], .1)), paw=lambda q: paw_p(q, GR, .6), claw=claw_p, tail=lambda q: (gr(q), over(q, step(.62, .7, q.T), lock_p)))
make_monster("ash_lion", "hound", 280, (3500, 400), shape, PAINT, axis=1, apart=("lock",))
