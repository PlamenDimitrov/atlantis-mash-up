"""Bamboo Shinobi: a thin masked assassin in dark green with armour of split bamboo, a sickle and a ball on a short stiff chain."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

GN = ("#3f6a50", "#14291f", "#86bd94")
BM = ("#b9ae52", "#54531f", "#eee79a")
LF = ("#5f9a3c", "#1f431c", "#b4e070")
L = Look(metal=BRASS, skin=SKIN, trim=GOLD, leather=BROWN_, crack=0)
R = 1.12


def shape(m):
    torso(m, .94, .94, MAN_)
    arms(m, .92, fore=1.12)
    fists(m, 1.2)
    shins(m, .92)
    hakama(m, .82, 56)
    feet(m, 1.2)
    f = lambda h: FH(h, R)
    human_head(m, R, 12, nose=False)
    crown(m, [(228, 12.4, 12, 13), (240, 14, 13.6, 15.6), (252, 13.8, 13.6, 16.4), (262, 10.6, 11, 13), (268, 5, 5.4, 6)], R, part="cowl", top=2, n=12, size=(120, 70), fr=[0, 2, 4], big=1.8)
    for s in (1, -1):
        m.limb("tails", [(3 * s, 14, f(248), 3, 1.4, "head"), (9 * s, 24, f(240), 4.4, 1.4, "head"), (14 * s, 30, f(218), 5, 1.2, "head")], 4, up=(0, 1, 0), caps=(None, 0), size=(16, 40), skip=True)
    fur_collar(m, .98, 1.06, 196, 10, 14, "straw", 7)
    for i, (x, y, z, dx, dy, dz, l) in enumerate(((22, -8, 212, .9, -.3, .35, 30), (18, -14, 208, .55, -.75, .1, 28), (24, 8, 212, .9, .4, .45, 32), (13, 18, 212, .4, .8, .35, 30))):
        d = unit((dx, dy, dz))
        x_ = unit(np.cross(d, (0, .2, 1)))
        m.slab("leaf", [(0, 0), (-4.4, l * .35), (0, l), (4.4, l * .35)], (x, y, z), x_, d, 1., on("spine_05"), mirror=True, mid=(0, l * .4), size=(18, 34), skip=i > 0, big=1.2)
    sode(m, .80, 38, (32, 3, 210), 16)
    kusazuri(m, .88, .9, 92, 13, jag=8)
    rope_belt(m, .82, .86, 151, 11)
    D = unit((.55, .05, .84))
    c = np.array((0, 21, 186.))
    m.limb("sheath", [(*(c + D * t), 2.6, 3.6, "spine_05") for t in (-52, 30)], 6, up=(0, 1, 0), caps=(1, 0), size=(24, 90), skip=True)
    m.limb("hilt", [(*(c + D * t), 2.4, 2.8, "spine_05") for t in (31, 54)], 6, up=(0, 1, 0), caps=(0, 1), size=(18, 34), skip=True)
    # Sickle: a wooden handle with a hooked blade.
    G = unit((-.18, -.25, 1))
    X = unit(np.cross((0, 1, .1), G))
    X = X if X[0] < 0 else -X
    m.limb("grip", [(*(C + G * t), 2.6, 2.8, "hand_r") for t in (-34, 40)], 6, up=(0, -1, 0), caps=(1, 1), size=(18, 90), fn=3)
    N = unit(np.cross(X, G))
    o = C + G * 38
    P = [(-3, 0, 4), (8, 3, 5.6), (22, 2, 6), (35, -6, 5.2), (44, -20, 3.6), (47, -36, .3)]
    m.limb("sickle", [(*(o + X * a + G * b), r, .9 if r > 1 else .2, "hand_r") for a, b, r in P], 4, up=tuple(N), caps=(0, None), size=(24, 90), fn=4, fr=[0, 2, 4, 5], e=1., big=1.3)
    k = unit((.35, -.35, -1))
    pts = [HAND + k * t for t in (-12, -2, 8, 18, 28, 38)]
    m.chain("link", pts, "hand_l", 3.2, size=(16, 60))
    b = HAND + k * 47
    m.limb("ball", [(*(b + k * t), r, r, "hand_l") for t, r in ((-10, 3), (-7, 8), (0, 10.6), (7, 8), (10, 3))], 8, up=(0, -1, 0), caps=(None, None) if m.far else (1, 1), size=(60, 40), fn=4, fr=[0, 2, 4])


def bamboo(q, n, v=None, joints=2.3, seed=3):
    u = q.S * n if v is None else v
    tone(q, *BM, seed, 9, .7)
    x = np.abs(u % 1 - .5)
    q.mix("#8fa046", .5 * step(.4, .6, noise(np.c_[np.floor(u), 0 * u, 0 * u], 1.7, seed))), q.mix(BM[2], .7 * step(.24, .08, x)), q.mix(INK, .95 * step(.38, .46, x))
    j = np.abs((q.T * joints + .37 * (np.floor(u) % 2)) % 1 - .5)
    q.mix(BM[1], .95 * step(.455, .475, j)), q.mix(BM[2], .6 * step(.40, .43, j) * step(.46, .45, j))


dark = lambda q, n=5: cloth(q, *GN, n, 3, .9)
tie = lambda q, *t: [edge(q, (q.T - a) * 70, 1.7, *GN[:2]) for a in t]


def torso_p(q):
    dark(q)
    f = step(.35, .15, np.abs(q.N[:, 1]) * -1 + .5)
    over(q, step(196, 195, q.z) * step(26, 25, np.abs(q.x)), lambda q: bamboo(q, 0, q.x / 7.4, 3))
    for z in (190, 170):
        edge(q, np.where(np.abs(q.x) < 26, q.z - z, 99), 1.5, *GN[:2])
    d, _ = line(np.c_[q.x, q.z], [(24, 208), (-22, 152)])
    over(q, step(2.6, 2.2, d), L.hide), q.mix(INK, .8 * step(.6, .2, np.abs(d - 2.6)))


def head_p(q):
    L.skin(q)
    head_space(q, R)
    over(q, step(238.6, 238, q.z), dark), dot(q, (5, -14, 242), 5, L.K[1], .7, soft=1.6)


def cowl_p(q):
    dark(q, 8)
    head_space(q, R)
    f = step(.3, 0, q.N[:, 1]) * step(11, 10, np.abs(q.x))
    k = f * step(238, 238.8, q.z) * step(246, 245.2, q.z)
    over(q, k, lambda q: L.skin(q)), q.mix(L.K[1], .6 * k), eyes(q, (4.8, -15, 242), 1.9, "#ffb52a", "#fff2b0", stretch=(1.5, 3, .7), glows=1., big=1.3), q.mix(INK, .9 * f * step(.6, .2, np.minimum(np.abs(q.z - 238.2), np.abs(q.z - 245.8))))
    over(q, step(247, 247.6, q.z) * step(253, 252.4, q.z), lambda q: metal(q, *GOLD[:2], "#fff0b0", 3)), q.mix(INK, .9 * step(.5, .2, np.minimum(np.abs(q.z - 247.2), np.abs(q.z - 252.8))))


PAINT = dict(torso=torso_p, arm=lambda q: (dark(q), over(q, step(.62, .63, q.T), lambda q: bamboo(q, 7, None, 5)), tie(q, .64, .78, .93)), hand=lambda q: (tone(q, *GN, 3), fist_lines(q, GN[1])), thumb=lambda q: tone(q, *GN, 3), leg=lambda q: (dark(q), over(q, step(.58, .59, q.T), lambda q: bamboo(q, 7, None, 6)), tie(q, .66, .78, .9)), hakama=dark, foot=lambda q: (tone(q, *CHAR, 3), q.mix(STRAW[0], .9 * step(.3, .2, np.abs(q.T * 5 % 1 - .5)) * step(.4, .5, q.T))), head=head_p, cowl=cowl_p, tails=lambda q: dark(q, 2), straw=lambda q: straw_p(q, 20, 2),
             leaf=lambda q: (q.base(LF[0]), q.mix(LF[2], step(.03, .1, q.S - .5)), q.mix(LF[1], step(.05, .03, np.abs(q.S - .5)))), sode=lambda q: (bamboo(q, 7, None, 2), tie(q, .2, .8)), kusa=lambda q: (bamboo(q, 17, None, 2.4), tie(q, .3, .72)), belt=lambda q: (cloth(q, *LF, 3, 3, .4), q.mix(INK, .5 * step(.3, .45, np.abs(q.T * 2 % 1 - .5)))), knot=lambda q: cloth(q, *LF, 2, 3, .7), sheath=lambda q: metal(q, *LACQ, 4), hilt=lambda q: (tone(q, *CHAR, 3), q.mix(STRAW[2], .8 * step(.2, .1, np.abs((q.T * 5 + np.abs(q.S * 2 % 1 - .5)) % 1 - .5)))),
             grip=lambda q: (wood(q), [L.trim(q, (q.T - t) * 80, 2) for t in (.06, .9)]), sickle=lambda q: (steel(q, "#b9c4cd", "#59646f", "#ffffff"), q.mix("#ffffff", .7 * step(.2, .1, np.abs(q.S - .5)))), link=lambda q: metal(q, *IRON, 3), ball=lambda q: (brass(q, 4), [q.mix(INK, .8 * step(.04, .02, np.abs(q.T - .5))) for _ in (0,)], rivets(q, q.S * 60, (q.T - .5) * 36, 7.5, 1.6, GOLD[1])))
make_monster("bamboo_shinobi", "hero", 220, (3000, 400), shape, PAINT, apart=("leaf", "sickle", "grip", "ball", "link", "sheath", "hilt", "tails"))
