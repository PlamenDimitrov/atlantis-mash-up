"""Matchlock Captain: an officer with a golden horn crest and a long red coat, two guns crossed on his back, a gun and a war fan in his hands."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

L = Look(metal=LACQ, skin=SKIN, trim=GOLD, leather=BROWN_, crack=0)
R = 1.16


def shape(m):
    torso(m, 1.12, 1.08, MAN_)
    arms(m, 1.12, fore=1.12)
    fists(m, 1.3)
    shins(m, 1.06)
    hakama(m, .98)
    feet(m, 1.3)
    human_head(m, R, 12)
    kabuto(m, R, 14)
    maedate(m, R, 1.05)
    sode(m, 1.0, 42)
    kusazuri(m, 1.0, .98, 98, 14)
    skirt(m, [(152, -1, 26, 20, 24), (110, 0, 39, 29, 35), (44, 3, 50, 33, 45)], 14, part="coat", arc=(48, 312), fn=6, fr=[0, 2], jag=5)
    rope_belt(m, .98, .98, 151, 11)
    sheath(m, ((27, -20, 154), (34, -2, 140), (42, 30, 118), (45, 48, 108)), 3.2)
    c = np.array((0, 34, 194.))
    for s in (1, -1):
        D = unit((.62 * s, .04, .78))
        gun(m, "spine_05", c + D * 12 + (0, 3 * s, 0), D, .72, front=(0, 1, 0), skip=False, lock=False)
    gear(m, "cog", (0, 27, 194), (0, 1, 0), 17, on("spine_05"), 10, 3, 6, skip=True)
    gun(m, "hand_r", C, (-.05, -.03, 1), 1.02)
    d = unit((.16, -.30, 1))
    o = HAND
    x = (1, 0, 0)
    m.limb("rod", [(*(o + d * t), 2.4, 2.4, "hand_l") for t in (-18, 40)], 6, up=(0, -1, 0), caps=(None, None) if m.far else (1, 0), size=(16, 60), fn=3)
    half = [(3, 0), (13, 3), (20, 12), (20, 22), (13, 30), (15, 38), (12, 46), (4, 50)]
    if m.far:
        half = [half[i] for i in (0, 2, 3, 5, 7)]
    m.slab("fan", half + [(-a, b) for a, b in half[::-1]], o + d * 14, x, d, 2.4, on("hand_l"), mid=(0, 22), size=(60, 74), big=1.3)
    m.limb("tassel", [(*(o - d * 18), 1.4, 1.4, "hand_l"), (*(o - d * 18 + np.array((2, 0, -8))), 3.6, 3.6, "hand_l"), (*(o - d * 18 + np.array((2, 0, -28))), 4.6, 4.6, "hand_l")], 5, up=(0, -1, 0), caps=(None, 1), size=(16, 30), skip=True)


def fan_p(q):
    metal(q, *LACQ, 3)
    x, y = (q.S - .5) * 40, q.T * 50
    a = np.maximum(np.abs(x) / 20, np.abs(y - 25) / 25)
    edge(q, np.abs(x) - 1, 1., *GOLD)
    d = np.hypot(x, y - 19)
    L.trim(q, d - 11, 1.1), dot(q, (0, 0, 0), 0.01, INK, 0) if False else None
    q.mix(RED[0], step(8, 7.4, d)), q.mix(GOLD[0], step(4, 3.6, d))


def coat_p(q):
    cloth(q, *RED, 12, 5, 1.), flame_hem(q, .74, 9), L.trim(q, (q.T - .975) * 110, 1.6)
    s = np.abs(q.S - .5)
    L.trim(q, (s - .365) * 230, 1.6), q.mix(INK, .7 * step(.008, .003, s))


PAINT = {**GUN, **dict(torso=lambda q: do_p(q, RED), arm=lambda q: (cloth(q, *RED, 5, 3, .9), over(q, step(.64, .65, q.T), lambda q: (metal(q, *LACQ, 4), q.mix(INK, .8 * step(.36, .47, np.abs(q.S * 8 % 1 - .5))))), [L.trim(q, (q.T - t) * 80, 1.4) for t in (.65, .94)]), hand=lambda q: (L.hide(q), fist_lines(q, BROWN_[1])), thumb=L.hide,
             leg=lambda q: (lames(q, RED, 14, None), [L.trim(q, (q.T - t) * 110, 1.6) for t in (.62, .92)]), hakama=lambda q: cloth(q, *CHAR, 5, 4, 1.), foot=L.boot, head=lambda q: (face(q, L, R, hairs=("#2f2a2c", "#121013", "#6b6468")), brush(q, [(1., -17, 237.4), (4.6, -15.6, 236.6), (9.4, -12, 232.6)], 1.1, "#1c1518", 1.)), nose=L.skin,
             bowl=lambda q: (metal(q, *LACQ, 4), [L.trim(q, (np.abs(q.S * 8 % 1 - .5) - .5) * 13, .9)], L.trim(q, (q.T - .06) * 44, 1.4)), peak=lambda q: (metal(q, *LACQ, 5), L.trim(q, (q.T - .9) * 18, 1.4)), shikoro=lambda q: (lames(q, RED, 4, w=22), plate_edge(q, .95, 0)), ear=lambda q: (metal(q, *RED, 5), L.trim(q, (disc(q)[0] - .85) * 9, 1.)), ear_back=lambda q: metal(q, *RED, 5), crest=lambda q: (brass(q, 3), q.mix("#fff0b0", .5 * step(.3, .8, q.T))), sun=gear_p, cog=gear_p,
             sode=lambda q: (lames(q, RED, 5, w=9), plate_edge(q, .95, .03, 60, w=1.8)), kusa=lambda q: (lames(q, RED, 5, w=26), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), plate_edge(q, .95, 0)), coat=coat_p, belt=lambda q: (tone(q, *WHITE_, 3, 8, .7), q.mix(WHITE_[1], .6 * step(.3, .45, np.abs(q.T * 2 % 1 - .5)))), knot=lambda q: cloth(q, *WHITE_, 2, 3, .7), sheath=lambda q: (metal(q, *LACQ, 4), over(q, step(.12, .11, q.T) + step(.9, .91, q.T), lambda q: brass(q, 3))),
             rod=lambda q: (metal(q, *LACQ, 3), L.trim(q, (q.T - .05) * 60, 2)), fan=fan_p, tassel=lambda q: hair(q, RED, 6, 3, 1))}
make_monster("matchlock_captain", "hero", 240, (3500, 400), shape, PAINT, apart=("crest", "sun", "stock", "barrel", "lock", "fan", "rod", "tassel"))
