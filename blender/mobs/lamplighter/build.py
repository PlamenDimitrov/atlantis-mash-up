"""Lamplighter: a thin man in a long dark coat and top hat who carries a street lamp on a pole."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

CO = ("#2c3c54", "#0f1626", "#7391b0")
L = Look(metal=IRON, skin=("#cf9f82", "#74463a", "#f3cfae"), trim=("#4f9aa0", "#a8e2dc"), leather=BROWN_, crack=0)
VEST = ("#6a5f52", "#2d2723", "#a4957f")
D = unit((-.05, -.03, 1))


def shape(m):
    torso(m, .96, .96, MAN_)
    arms(m, .94, fore=1.06)
    fists(m, 1.1)
    legs(m, .92)
    feet(m, 1.15)
    human_head(m, 1.12, 12)
    crown(m, [(247, 13.2, 13.6, 15.4), (252, 13, 13.4, 15), (272, 14.4, 14.8, 16.4), (276, 15, 15.4, 17)], 1.12, top=1, fr=[0, 3], size=(100, 50), fn=5)
    hat_brim(m, 1.12, 247, 21.5, 22, 23.5, n=12)
    collar_up(m, 1.12, 1.1, 225, skip=True)
    skirt(m, [(151, -2, 19, 14.6, 14.6), (118, -2, 27, 19, 21), (52, 0, 36, 25, 31)], 14, part="coat", arc=(16, 344), fn=6, fr=[0, 2])
    belt(m, .82, .82, True, 150, 8)
    m.limb("bag", [(29, 6, 134, 4.6, 9, "pelvis"), (31, 6, 130, 6, 11.5, "pelvis"), (32, 6, 112, 6, 11.5, "pelvis")], 8, up=(0, -1, 0), plane=(0, 0, -1), caps=(1, 1), e=.5, size=(60, 34), skip=True)
    x, y, z = C + D * 96
    m.limb("pole", [(*(C + D * t), r, r, "hand_r") for t, r in ((-132, 3.4), (-126, 3.4), (-124, 2.3), (88, 2.3))], 6, caps=(1, None), size=(16, 200), fn=3, fr=[0, 3])
    lantern(m, (x, y, z), 1.3, "hand_r")
    for s in (1, -1):
        m.limb("hook", [(x + 2 * s, y, z - 26, 1.6, 1.6, "hand_r"), (x + 11 * s, y, z - 30, 1.5, 1.5, "hand_r"), (x + 14 * s, y, z - 20, 1.4, 1.4, "hand_r"), (x + 9 * s, y, z - 15, .4, .4, "hand_r")], 4, up=(0, -1, 0), size=(12, 30), skip=True)


def torso_p(q):
    cloth(q, *CO, 6, 2, .7)
    f, x, z = step(.25, .05, q.N[:, 1]), np.abs(q.x), q.z
    w = 2 + .30 * (z - 146)
    k = f * step(w + .5, w - .5, x)
    over(q, k, lambda q: tone(q, *VEST, 4, 8, .7)), q.mix(INK, .9 * k * step(.8, .3, x)), rivets(q, z, np.where(k > .5, x - 2.6, 99), 8, 1., "#c9b88f")
    u = f * step(10, 9, x + .5 * (212 - z)) * step(186, 188, z)
    over(q, u, lambda q: tone(q, "#c9c3b4", "#6f6a66", "#f5f1e6", 4, 5, .8)), q.mix(INK, .6 * u * step(.35, .45, np.abs((z + 1.2 * x) / 5 % 1 - .5)))
    L.trim(q, np.where(f > .5, x - w - 5 * step(165, 200, z), 99), 1.)
    q.mix(INK, .7 * f * step(1, .4, np.abs(x - w)))
    d, _ = line(np.c_[q.x, z], [(-24, 212), (0, 180), (25, 148)])
    over(q, step(2.8, 2.4, d), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d - 2.7)))


def coat_p(q):
    coat_hem(q, CO, L.R, n=10, w=1.2)
    q.mix("#5b5548", .5 * step(.75, 1, q.T) * step(.45, .7, noise(q.P, 8, 5)))
    edge(q, np.where(q.y > 5, q.x, 99) * step(.35, .4, q.T) + 99 * step(.4, .35, q.T), .8, *L.R)


hat = lambda q: (cloth(q, *CO, 3, 6, .4), q.mix(CO[2], .5 * step(.4, .9, q.N[:, 2])), over(q, step(.12, .13, q.T) * step(.30, .29, q.T), lambda q: tone(q, "#5b6e86", "#222c3d", "#a3bad0")))
PAINT = dict(torso=torso_p, arm=lambda q: sleeve_p(q, CO, NAVY, L.R, .74), hand=lambda q: (L.hand(q), over(q, step(.55, .5, q.T), L.hide)), thumb=L.skin, leg=lambda q: cloth(q, "#57534f", "#24221f", "#928c84", 4, 3, .9), foot=lambda q: shoe_p(q, BROWN_), head=lambda q: man_p(q, L, r=1.12, hairs=("#5a4434", "#251a14", "#8e705a"), eye="#d8a24a", brow="#2e2018"), nose=L.skin, hat=hat, brim=lambda q: (cloth(q, *CO, 3, 6, .4), L.trim(q, (q.T - .92) * 16, .9)),
             collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 16, 1.)), coat=coat_p, belt=lambda q: (L.hide(q), q.mix(INK, .7 * step(.38, .44, np.abs(q.T - .5)))), buckle=lambda q: metal(q, *BRASS, 2), bag=lambda q: (L.hide(q), q.mix(INK, .85 * step(.03, .015, np.abs(q.T - .5))), dot(q, (38, 6, 121), 2.6, GOLD[1])),
             pole=lambda q: (metal(q, *IRON, 3), [edge(q, (q.T - t) * 200, 1.4, *GOLD) for t in (.03, .6, .9)]), lamp=lamp_p, lamptop=lambda q: brass(q, 3), lampbase=lambda q: brass(q, 4), hook=lambda q: metal(q, *IRON, 4))
make_monster("lamplighter", "hero", 200, (2300, 250), shape, PAINT, apart=("hat", "brim", "pole", "lamp", "lamptop", "lampbase", "hook"))
