"""Nine Tail Fox: a white fox spirit in red armour with nine thick tails, spread like a fan, that burn orange and teal at the tips."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

WH = ("#ece4d8", "#a08c84", "#ffffff")
OG = "#e8792a"
L = Look(metal=BRASS, trim=GOLD, crack=0)
R = 1.12


def shape(m):
    limb = m.limb
    m.limb = lambda part, *a, **k: None if part == "tail" or m.far and part in ("jaw", "maw") else limb(part, *a, **k)
    try:
        rav.wolf(m, .86, R, 1.06, tufts=False)
    finally:
        del m.limb
    m.limb("armor", [(0, y, z, a, b, "spine_03" if y < -12 else "spine_02", dict(bb=c)) for y, z, a, b, c in ((12, 85, 17, 17, 18), (-6, 86, 19.6, 19.6, 24), (-30, 88, 21.6, 22, 27.6))], 12, up=(0, 0, 1), plane=(0, -1, 0), both=True, size=(150, 60), fn=5, fr=[0, 2])
    m.dish("plate", (20.5, -43, 84), (1, -.15, .25), 13, 17, 5, lambda *_: {"fl_upper_l": .6, "spine_03": .4}, n=9, rings=(0, .6, 1), lip=3, mirror=True, skip=True, size=(40, 50), big=1.2)
    gear(m, "cog", (0, -14, 107), (0, 0, 1), 9, on("spine_02"), 9, 2, 4, skip=True, up=(0, -1, 0))
    # The middle tail follows the tail bones, the others are stiff on the pelvis.
    n = 7 if not m.far else 4
    mid = [(60, 84, 5, "tail_01"), (78, 88, 8, "tail_01"), (100, 90, 12.5, "tail_02"), (120, 97, 14, "tail_02"), (138, 109, 11, "tail_03"), (149, 124, 6, "tail_03"), (151, 138, .3, "tail_03")]
    m.limb("tail_o", [(0, y, z, r * .8, r, w) for y, z, r, w in mid], n, up=(1, 0, 0), size=(56, 120), fn=3, fr=[0, 3, 6])
    for i, a in enumerate((24, 50, 75, 99)):
        for s in (1, -1):
            u = np.array((s * math.sin(rad(a)), 0, math.cos(rad(a))))
            q = [(0, 0, 4.6), (12, 10, 6.4), (36, 26, 11), (62, 34, 13.6), (86, 32, 11), (103, 24, 6), (116, 13, .3)]
            m.limb("tail_t" if i % 2 == 0 else "tail_o", [(*(np.array((0, 60, 84)) + u * t + (0, y, 0) + np.array((0, 0, 5)) * (t / 116) ** 2), r * .8, r, "pelvis") for t, y, r in q], n, up=(0, 1, 0), size=(56, 120), fn=3, fr=[0, 3, 6])


def swirl(q, seed=3):
    n = noise(q.P, 13, seed)
    q.mix(OG, .95 * step(.035, .02, np.abs(n - .50)) * step(.40, .45, noise(q.P, 22, seed + 4)))


def body_p(q):
    coat(q, WH, 2, size=1.6), swirl(q)


def head_p(q):
    coat(q, WH, 2, size=1.4)
    headspace(q, R)
    eyes(q, (10.6, -90.4, 110.6), 2.8, "#ffb52a", "#fff2b0", stretch=(1.2, 1.5, .7), glows=1., big=1.6)
    brush(q, [(2, -97, 113), (9, -90, 116.5), (15, -78, 118.5)], 1.7, OG, 1.), brush(q, [(0, -84, 121), (0, -94, 114)], 2., OG, 1.), brush(q, [(14, -82, 104), (18, -72, 101)], 1.6, OG, 1.), brush(q, [(14, -82, 108), (19, -72, 107)], 1.2, OG, 1.)
    dot(q, (0, -111, 105), 4.2, INK, stretch=(1.1, 1, .8))


def paw(q):
    coat(q, WH, 3, size=1.5)


def tail_p(q, fire):
    hair(q, WH, 7, 3, 5)
    s = q.T + .05 * np.sin(q.S * 6 * math.tau)
    edge(q, (q.T - .16) * 130, 2.4, *GOLD)
    over(q, step(.60, .62, s), fire), q.mix(INK, .6 * step(.012, .004, np.abs(s - .61)))


def tip(q, a, b, c):
    s = q.T + .04 * np.sin(q.S * 5 * math.tau + 1)
    q.base(a), q.mix(b, step(.70, .74, s)), q.mix(c, step(.84, .88, s)), q.G.__setitem__(slice(None), .55)


oc = lambda q: q.mix(OG, .95 * step(.62, .68, q.T + .05 * np.sin(q.S * 30)))
PAINT = {**rav.wolf_paint(WH, "#4a4038"), **dict(body=body_p, head=head_p, ruff=lambda q: (hair(q, WH, 22, 5, 3), q.mix(OG, .8 * step(.90, .95, q.T))), leg=lambda q: (coat(q, WH, 3, size=1.8), oc(q)), hind=lambda q: (coat(q, WH, 6, size=1.8), oc(q)), paw=lambda q: tone(q, "#d8702a", "#6a2a14", "#ffb878", 4), ear=lambda q: (coat(q, WH, 3), q.mix("#8a3a22", .9 * step(.18, .1, np.abs(q.S - .5))), q.mix(OG, step(.5, .56, q.T))),
         armor=lambda q: (lames(q, RED, 3, "#d8b25a", 24), L.trim(q, (q.T - .05) * 60, 1.6), L.trim(q, (q.T - .95) * 60, 1.6), over(q, step(.07, .065, np.abs(q.S - .5)), lambda q: metal(q, *RED, 4)), L.trim(q, (np.abs(q.S - .5) - .07) * 150, 1.4)), plate=lambda q: (lames(q, RED, 4, None), L.trim(q, (disc(q)[0] - .86) * 17, 1.6)), cog=gear_p,
         tail_o=lambda q: tail_p(q, lambda q: tip(q, "#e8571a", "#ff962a", "#ffe48c")), tail_t=lambda q: tail_p(q, lambda q: tip(q, "#128a90", "#2cd3c4", "#c8fff2")))}
make_monster("nine_tail_fox", "hound", 280, (3500, 400), shape, PAINT, axis=1, apart=("tail_o", "tail_t"))
