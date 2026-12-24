"""Ashigaru Gunner: a foot soldier in red plates with a wide black hat, one pale flag and a matchlock gun."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

L = Look(metal=BRASS, skin=SKIN, trim=GOLD, leather=("#8a6a42", "#3f2c1a", "#c9a46c"), crack=0)


def shape(m):
    torso(m, 1.06, 1.04, MAN_)
    arms(m, 1.04, fore=1.14)
    fists(m, 1.24)
    shins(m, 1.0)
    hakama(m, .92)
    feet(m, 1.24)
    human_head(m, 1.12, 11)
    kasa(m, 1.12, 35, 247, 270)
    sode(m, .84, 40)
    kusazuri(m, .96, .96, 100, 14)
    rope_belt(m, .88, .9, 151, 9)
    for x, z in ((-7, 176), (5, 184)):
        m.limb("pouch", [(x - 5, -20, z - 3, 5, 4, "spine_04"), (x + 5, -20, z + 3, 5, 4, "spine_04")], 6, up=(0, -1, 0), caps=(1, 1), size=(30, 16), e=.6, skip=True)
    m.limb("bag", [(-27, 8, 140, 5, 9, "pelvis"), (-29, 8, 136, 6, 11, "pelvis"), (-29, 8, 120, 6, 11, "pelvis")], 6, up=(0, -1, 0), plane=(0, 0, -1), caps=(1, 1), e=.6, size=(50, 30), skip=True)
    flag(m, (6, 17, 150), (16, 52, 306), 36, 58)
    gun(m, "hand_r", C, (-.05, -.03, 1))


def torso_p(q):
    do_p(q, RED)
    over(q, step(207, 208, q.z), lambda q: cloth(q, *CHAR, 5, 2, .6))
    d, _ = line(np.c_[q.x, q.z], [(24, 208), (0, 182), (-26, 152)])
    over(q, step(2.8, 2.4, d), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d - 2.7)))


PAINT = {**GUN, **dict(torso=torso_p, arm=lambda q: (cloth(q, *CHAR, 5, 3, .8), over(q, step(.66, .67, q.T), lambda q: (metal(q, *LACQ, 4), q.mix(INK, .8 * step(.36, .47, np.abs(q.S * 8 % 1 - .5))))), [edge(q, (q.T - t) * 80, 1.2, *RED[::2]) for t in (.67, .94)]), hand=L.hand, thumb=L.skin,
             leg=lambda q: (metal(q, *LACQ, 5), q.mix(INK, .8 * step(.36, .47, np.abs(q.S * 8 % 1 - .5))), [edge(q, (q.T - t) * 110, 1.4, *RED[::2]) for t in (.66, .9)]), hakama=lambda q: cloth(q, *INDIGO, 5, 4, 1.), foot=L.sandal, head=lambda q: face(q, L, 1.12, hairs=("#2f2a2c", "#121013", "#6b6468")), nose=L.skin,
             kasa=lambda q: (metal(q, "#454853", "#15161c", "#a2a9b8", 4), q.mix(INK, .7 * step(.42, .49, np.abs(q.S * 12 % 1 - .5))), edge(q, (q.T - .95) * 60, 1.3, *GOLD), dot(q, (0, -17, 257), 5.4, GOLD[0], 1., stretch=(1, 2, 1)), dot(q, (0, -17, 257), 3, GOLD[1], .8, stretch=(1, 2, 1))),
             sode=lambda q: (lames(q, RED, 5, w=9), plate_edge(q, .95, .03, 60)), kusa=lambda q: (lames(q, RED, 5, w=26), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), plate_edge(q, .95, 0)), belt=lambda q: (tone(q, *WHITE_, 3, 8, .7), q.mix(WHITE_[1], .5 * step(.3, .45, np.abs(q.T * 2 % 1 - .5)))), knot=lambda q: cloth(q, *WHITE_, 2, 3, .7), pouch=L.hide, bag=lambda q: (L.hide(q), q.mix(INK, .8 * step(.05, .02, np.abs(q.T - .5)))),
             pole=pole_wood, flag=flag_p)}
make_monster("ashigaru_gunner", "hero", 190, (2500, 250), shape, PAINT, apart=("flag", "pole", "stock", "barrel", "lock"))
