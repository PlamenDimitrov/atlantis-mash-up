"""Ember Hound: a lean dog of black stone, fire between its ribs and along its back."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

R = 1.12


def shape(m):
    st = [(64, 80, 7, 8, 9), (52, 84, 12.5, 12, 14), (34, 84, 11.5, 11, 11), (16, 84, 12, 12, 13), (-6, 84, 15, 15, 19), (-28, 85, 18, 18, 23), (-46, 87, 16.5, 17, 20), (-58, 91, 11.5, 12, 13)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 12, W=hound_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1), fn=5 if m.far else 6, fr=[0, 2, 5, 7], big=1.35)
    wolf_head(m, r=R)
    beast_legs(m, .92)
    t = [(0, 58, 84, 5.4, "tail_01"), (0, 80, 82, 4.8, "tail_01"), (0, 100, 73, 4.6, "tail_02"), (0, 120, 66, 5, "tail_03"), (0, 136, 66, 3.8, "tail_03"), (0, 152, 74, .3, "tail_03")]
    m.limb("tail", [(x, y, z, r, r, w) for x, y, z, r, w in t], 6, up=(0, 0, 1), fn=3, fr=[0, 2, 5], size=(26, 90))
    F = [((-56, 103), (-54, 116), (-40, 134), 7), ((-40, 101), (-36, 116), (-20, 130), 7.5), ((-20, 98), (-14, 111), (2, 123), 7), ((0, 95), (6, 106), (22, 115), 6.5), ((22, 93), (28, 101), (44, 108), 5.5)]
    for i, (a, b, c, r) in enumerate(F):
        flame(m, "flame", [(0, a[0], a[1] - 5, r), (0, b[0], b[1], r * .8), (0, *c, .2)], hound_w, thin=.45, skip=i in (1, 3, 4))


def body_p(q):
    tone(q, *COAL, 1, 9, .9)
    a = np.arctan2(q.x, q.z - 82) * 16
    lava(q, np.c_[q.y, a], 17, 1.2, 4, .5, k=1 - step(-34, -28, q.y) * step(14, 8, q.y) * step(97, 92, q.z))
    r = np.abs((q.y + .22 * (q.z - 80)) / 8.2 % 1 - .5) * 8.2                    # fire between the ribs
    k = step(-33, -28, q.y) * step(13, 8, q.y) * step(96, 91, q.z) * step(67, 72, q.z)
    q.mix("#8f2f14", .8 * k * step(3.3, 2, r))
    glow(q, k * step(2., .9, r), HOT, HOT_L)
    q.mix(COAL[2], .5 * k * step(3.2, 4, r))
    glow(q, step(5.5, 1.5, np.abs(q.x)) * step(.2, .8, q.N[:, 2]) * step(46, 30, q.y), HOT, HOT_L)


def head_p(q):
    tone(q, *COAL, 2, 8, .9)
    headspace(q, R)
    lava(q, np.c_[q.y, q.z + np.abs(q.x)], 13, .9, 7, .38, plain=.35)
    eyes(q, (9, -89, 110), 2.8, "#ffb02e", "#fff6c8", stretch=(1.2, 1.5, .75), glows=1., big=1.6)
    brush(q, [(2, -99, 108.4), (8, -91, 115), (13, -78, 117)], 2., COAL[1])
    brush(q, [(2, -99, 110.6), (8, -90, 117.6), (12, -78, 120)], .9, COAL[2], .8)
    dot(q, (0, -114, 104), 4.2, INK, stretch=(1, 1, .8))
    for y in (-99, -103, -107):
        brush(q, [(0, y, 110), (4.5, y + 1, 109), (7.5, y + 1, 104)], .7, COAL[1], .8)


maw_p = lambda q: (q.base("#b8330f"), glow(q, .4 + .6 * step(.1, .8, q.T), "#ff8a1e", HOT_L))
coal = lambda q: tone(q, *COAL, 5, 8, .9)
PAINT = dict(body=body_p, neck=lambda q: (coal(q), lava(q, along(q, 80, 36), 14, 1.1, 5, .5)), head=head_p, jaw=lambda q: (coal(q), lava(q, along(q, 40, 40), 12, .9, 5, .4)), maw=maw_p, ear=lambda q: (coal(q), q.mix("#a8401c", .7 * step(.18, .08, np.abs(q.S - .5)))), tooth=lambda q: bone(q, "#ffe2a0", "#c86a2a", "#fffbe8"),
             leg=lambda q: beast_leg_p(q, COAL, 3, .5), hind=lambda q: beast_leg_p(q, COAL, 6, .5), paw=lambda q: paw_p(q, COAL, 1.), claw=claw_p, tail=lambda q: (flame_p(q, dark=.42), lava(q, along(q, 24, 80), 11, .9, 4, .5, k=step(.5, .4, q.T))), flame=flame_p)
make_monster("ember_hound", "hound", 200, (2000, 250), shape, PAINT, axis=1, apart=("flame",))
