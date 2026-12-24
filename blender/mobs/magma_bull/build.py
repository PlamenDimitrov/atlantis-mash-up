"""Magma Bull: a massive bull of black stone plates with lava between them, wide horns and a nose ring."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

AT = np.array((0, -74, -125.))                      # from the head of a bull man to that of this bull
R = 1.3
F = lambda p: tuple(np.array((0, 0, 227.)) + (np.array(p, float) - (0, 0, 227)) * R + BULL)


def shape(m):
    st = [(70, 84, 13, 13, 15), (58, 88, 23, 20, 26), (36, 88, 26, 23, 29), (8, 90, 28.5, 27, 33), (-18, 94, 33, 34, 39), (-40, 97, 32.5, 36, 40), (-58, 99, 26, 29, 33), (-76, 104, 17, 19, 21)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 16, W=trunk_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(3, 1), fn=7, fr=[0, 1, 3, 5, 7], big=1.4)
    beast_legs(m, 1.42, 10, "hoof", low=1.02)
    m.move = (np.eye(3), AT)
    bull_head(m, R, 14)
    bull_kit(m, [(9, 0, 247, 6.6), (22, -1, 246, 6.4), (36, -5, 250, 5.4), (43, -10, 262, 3.8), (41, -14, 275, .3)], R, mane=False, n=8)
    a = np.array(F((0, -38.4, 224)))
    m.limb("ring", [(*(a + (7 * math.sin(t), -1.5 + 1.5 * math.cos(t), -4 + 7 * math.cos(t))), 1.5, 1.5, "head") for t in np.linspace(0, math.tau, 11)], 5, up=(0, -1, 0), size=(12, 50), skip=True)
    m.move = None
    if not m.far:
        for y, z, h in ((-52, 125, 13), (-36, 131, 15), (-19, 126, 13)):              # rough plates on the hump
            m.horn("rock", [(0, y - 4, z - 3, 9), (0, y + 7, z + h, .4)], trunk_w if 0 else on("spine_03"), n=5, mirror=False, size=(26, 22))
    t = [(0, 66, 92, 4, "tail_01"), (0, 82, 86, 3.2, "tail_01"), (0, 96, 68, 2.8, "tail_02"), (0, 103, 50, 2.8, "tail_03"), (0, 106, 40, 6.4, "tail_03"), (0, 108, 18, .3, "tail_03")]
    m.limb("tail", [(x, y, z, r, r, w) for x, y, z, r, w in t], 6, up=(0, 1, .3), fn=3, fr=[0, 2, 5], size=(26, 90))


def body_p(q):
    tone(q, *COAL, 1, 11, .9)
    a = np.arctan2(q.x, q.z - 88) * 26
    lava(q, np.c_[q.y, a], 23, 1.7, 4, .8, plain=.5)
    q.mix(COAL[1], .5 * step(70, 56, q.z))


def head_p(q):
    tone(q, *COAL, 2, 9, .9)
    moved(q, -AT)
    lava(q, np.c_[q.y, q.z + np.abs(q.x)], 17, 1.2, 9, .5, plain=.35, k=step(-26, -14, q.y))
    bull_face(q, COAL[1], COAL[2], "#ffa52e", 1., "#5d5a62", False, None, R)


coal = lambda q: tone(q, *COAL, 5, 8, .9)
PAINT = dict(body=body_p, head=head_p, leg=lambda q: beast_leg_p(q, COAL, 3, .62, size=17), hind=lambda q: beast_leg_p(q, COAL, 6, .62, size=17), hoof=lambda q: (tone(q, "#3a3436", "#141114", "#7c7274", 4, 7, .8), q.mix(INK, .9 * step(.035, .015, np.abs(q.S - .5)) * step(.2, .35, q.T)), glow(q, .8 * step(.16, .04, q.T), HOT, None)),
             horn=lambda q: bone(q, "#b8946a", "#4a3022", "#f6e0b4", 6), ear=coal, ring=lambda q: metal(q, *BRONZE), rock=lambda q: (coal(q), glow(q, step(.25, .05, q.T), HOT, HOT_L)), tail=lambda q: (coal(q), fur(q, COAL[1], COAL[2], 4, step(.5, .6, q.T)), glow(q, .7 * step(.93, 1, q.T), HOT, None)))
make_monster("magma_bull", "hound", 300, (3500, 400), shape, PAINT, axis=1)
