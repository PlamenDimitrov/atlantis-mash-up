"""Alpha Direwolf: a huge scarred dark grey wolf with glowing runes on its sides."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

COL = ("#5a6272", "#1f242f", "#a7b2c1")
R = 1.3


def shape(m):
    wolf(m, 1.24, R, 1.28)
    if not m.far:                                                      # ragged fur on the back and at the elbows
        for y, z, h, w in ((-12, 104, 9, "spine_02"), (6, 101, 8, "spine_01"), (24, 100, 8, "spine_01")):
            flame(m, "tuft", [(0, y - 4, z - 5, 9), (0, y + 7, z + 1, 7), (0, y + 24, z + h, .3)], w, up=(0, .3, 1), thin=.5, size=(26, 34))
        for x, y, z, w in ((22, -38, 66, "fl_upper_l"), (19, 40, 62, "hl_upper_l")):
            flame(m, "tuft", [(x, y - 3, z + 8, 7), (x + 2, y + 9, z - 2, 6), (x, y + 17, z - 16, .3)], w, up=(1, 0, 0), thin=.4, mirror=True, size=(26, 34))


def body_p(q):
    coat(q, COL, 1)
    q.mix("#b9c4d0", .55 * step(-.3, -.8, q.N[:, 2]))
    q.mix(COL[1], .6 * step(.6, 1, q.N[:, 2]))
    P = np.c_[q.y, q.z]
    k = step(.25, .5, np.abs(q.N[:, 0]))
    runes(q, P, ((-15, 90, 21, 5), (3, 91, 21, 0), (20, 90, 20, 6)), 1.5, k)
    for a, b in (((-24, 74), (-8, 71)), ((-22, 70), (-10, 67))):
        d, at = line(P, [a, b])
        q.mix("#b98a86", .8 * k * step(1., .3, d))


def leg_p(q, seed, place):
    beast_leg_p(q, COL, seed, 0), fur(q, COL[1], COL[2], seed, .3, 2.)
    q.mix("#b9c4d0", .5 * step(.6, .95, q.T))
    runes(q, np.c_[q.y, q.z], (place,), 1.5, step(.25, .5, q.N[:, 0]))


def head_p(q):
    wolf_face(q, COL, R)
    brush(q, [(5, -98, 112), (9, -92, 109), (12, -86, 103)], .9, "#c99a94", .9, sym=False)


PAINT = {**wolf_paint(COL), "body": body_p, "head": head_p, "leg": lambda q: leg_p(q, 3, (-45, 78, 20, 1)), "hind": lambda q: leg_p(q, 6, (49, 80, 22, 5))}
make_monster("alpha_direwolf", "hound", 280, (3000, 400), shape, PAINT, axis=1)
