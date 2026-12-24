"""Ice Bear: a massive white bear in iron plates, with a glowing rune on its brow."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

WH = ("#c4cdd3", "#5f7384", "#fbfcfa")
L = Look(metal=("#4d535c", "#1b1f26", "#99a5af"), trim=("#76818b", "#ccd8df"), crack=0)


def shape(m):
    st = [(74, 80, 15, 15, 18), (60, 88, 27, 26, 30), (38, 90, 31, 28, 33), (12, 90, 31, 28, 33), (-14, 92, 32, 31, 35), (-36, 95, 31, 32, 35), (-54, 99, 25, 26, 28), (-68, 104, 18, 19, 20)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 14, W=trunk_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(3, 1), fn=6, fr=[0, 1, 3, 5, 7], big=1.35)
    beast_legs(m, 1.6, 10, low=1.36)
    beast_head(m, [(-58, 104, 20, 18, 19), (-72, 108, 22, 19, 18), (-85, 107, 18.5, 16, 13), (-94, 102, 12, 11.5, 9), (-105, 99.4, 10, 9, 7.6), (-113, 98.6, 7.8, 7, 6)],
               [(-78, 93, 14, 5, 9), (-93, 88, 10.4, 4, 7), (-103, 86, 8.6, 3.4, 5.6), (-109, 86, 6, 3, 4.4)], [(-80, 97, 14, 5, 6), (-95, 94.5, 9.8, 5, 6.6), (-104, 92.6, 7.6, 4, 6.4)],
               ((6, -110, 93.6, 9), (7.8, -103, 93.6, 5), (5.4, -106, 87, -7), (7, -99, 88, -4)), 14)
    m.limb("ear", [(17, -66, 122, 6, 3.4, "head"), (21, -65, 130, 7, 3.4, "head"), (23, -65, 136, 3.4, 1.6, "head")], 6, mirror=True, up=(0, -1, .2), caps=(None, 1), size=(26, 20), fn=3, fr=[0, 2])
    m.limb("stub", [(0, 72, 92, 6, 5, "pelvis"), (0, 80, 90, 6, 5, "pelvis"), (0, 86, 84, 2.4, 2, "pelvis")], 6, up=(0, 0, 1), caps=(None, 1), skip=True)
    # Iron: plates over the back, shoulders, breast and forelegs.
    m.limb("barding", [(0, 44, 89, 32.4, 30, "pelvis"), (0, 41, 90, 35, 32.4, "pelvis"), (0, 24, 90, 35.4, 33, "spine_01"), (0, 6, 91, 36, 34, "spine_02"), (0, -14, 93, 36.4, 36, "spine_03"), (0, -17, 93, 33.4, 33, "spine_03")], 12, up=(0, 0, 1), arc=(-88, 88), both=True, size=(120, 74), big=1.1, fn=5, fr=[1, 4])
    m.dish("shoulderplate", (31, -40, 103), (.86, -.12, .5), 22, 23, 9, on("spine_03"), n=10, rings=(0, .65, 1), lip=8, up=(0, 0, 1), mirror=True, fn=5, big=1.2)
    for a, b, r in (((38, -38, 117), (56, -36, 138), 5), ((44, -50, 106), (66, -56, 119), 5), ((44, -26, 108), (66, -18, 122), 4.6)):
        m.horn("spike", [(*a, r), (*b, .3)], on("spine_03"), n=5, size=(18, 28), fr=[0, 1], skip=a[1] != -50)
    m.dish("breast", (0, -62, 82), (0, -.93, -.36), 21, 19, 8, on("spine_03"), corners=[(-20, 14), (-8, 18), (8, 18), (20, 14), (17, -5), (0, -20), (-17, -5)], rings=(0, .6, 1), lip=6, up=(0, 0, 1), skip=True)
    m.limb("greave", [(17.6, -44, 52, 14, 15, "fl_lower_l"), (17.6, -44.4, 49, 16, 17, "fl_lower_l"), (17.4, -43.4, 32, 14.6, 15.6, "fl_lower_l"), (17.2, -42.8, 22, 15.4, 16.4, "fl_lower_l"), (17.2, -42.8, 20, 12, 13, "fl_lower_l")], 9, up=(0, -1, 0), plane=(0, 0, -1), mirror=True, size=(100, 40), fn=4, fr=[1, 3])


def body_p(q):
    coat(q, WH, 1, size=2.4)
    q.mix(WH[1], .5 * step(-.3, -.9, q.N[:, 2]))
    d = np.abs(q.y + 50 + .1 * (q.z - 90))
    over(q, step(3.6, 3.2, d), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d - 3.5)))


def head_p(q):
    coat(q, WH, 2, size=1.8)
    x, y, z = np.abs(q.x), q.y, q.z
    d = 113 - .30 * (y + 85) - .12 * x - z                                  # iron mask over brow and cheeks
    k = step(1, -1, d + 5) * step(-97, -94.5, y)
    over(q, k, L.metal), q.mix(INK, .85 * step(1., .3, np.abs(d + 5)) * step(-97, -94, y)), rivets(q, y, np.where(k > .5, d + 8.5, 99), 6, .9, L.R[1])
    eyes(q, (11.8, -92.4, 108.4), 2.5, LIT, "#f0ffff", stretch=(1.2, 1.5, .8), glows=1., big=1.8)
    dot(q, (0, -115, 102.4), 4.6, INK, stretch=(1.2, 1, .85))
    brush(q, [(0, -116, 99), (0, -114, 94.6)], .8, INK)
    runes(q, np.c_[q.x, y * -1 + (z - 120) * .3], ((0, 83, 17, 1),), 1.2, step(.2, .5, q.N[:, 2]))


def plate_p(q, n):
    """Overlapping iron bands along the back."""
    L.metal(q, 6)
    k = q.T * n % 1
    q.mix(INK, .9 * step(.12, .04, k)), q.mix(L.M[2], .7 * step(.1, .18, k) * step(.4, .26, k)), rivets(q, q.S * 120, (k - .62) * 74 / n, 13, 1.4, L.R[1])
    L.trim(q, (np.abs(q.S - .5) - .46) * 120, 1.6), L.trim(q, (np.abs(q.S - .5) - .02) * 120, 1.2)


wh = lambda q: coat(q, WH, 5, size=2.)
PAINT = dict(body=body_p, head=head_p, jaw=wh, maw=lambda q: (q.base("#8c3040"), q.mix("#2a0e18", step(.7, .1, q.T))), tooth=lambda q: bone(q, "#f4efe0", "#9a8c78", "#ffffff"), ear=lambda q: (wh(q), q.mix("#54606c", .8 * step(.2, .08, np.abs(q.S - .5)))), stub=wh, leg=lambda q: (beast_leg_p(q, WH, 3, 0), fur(q, WH[1], WH[2], 3, .35, 2.4)), hind=lambda q: (beast_leg_p(q, WH, 6, 0), fur(q, WH[1], WH[2], 6, .35, 2.4)),
             paw=lambda q: paw_p(q, WH), claw=lambda q: bone(q, "#39414d", "#14181f", "#8a99a8"), barding=lambda q: plate_p(q, 4), shoulderplate=lambda q: (L.plate(q, 50), rivets(q, np.arctan2(q.S - .5, q.T - .5) * 17, (np.hypot(q.S - .5, q.T - .5) - .34) * 48, 8.9, 1.2, L.R[1])), spike=lambda q: metal(q, "#8b959e", "#30363e", "#e2ebf0"),
             breast=lambda q: (L.metal(q, 5), L.trim(q, (np.hypot(q.S - .5, q.T - .5) - .4) * 40, 1.4)), greave=lambda q: (L.metal(q, 4), L.trim(q, (q.T - .2) * 40, 1.3), L.trim(q, (q.T - .82) * 40, 1.3), rivets(q, q.S * 100, (q.T - .5) * 40, 14, 1.3, L.R[1])))
make_monster("ice_bear", "hound", 300, (3500, 400), shape, PAINT, axis=1, sizes={"tail_01": .3, "tail_02": .3, "tail_03": .3}, shift={"tail_01": (0, -14, 4)}, apart=("spike",))
