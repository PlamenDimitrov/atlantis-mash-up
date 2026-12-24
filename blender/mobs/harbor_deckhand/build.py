"""Harbor Deckhand: a sailor in a striped shirt with bare arms, a dark head scarf, round goggles and a pistol."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=TAN, trim=GOLD, leather=BOOT, crack=0)
R = 1.14
DE = ("#5d7290", "#26334a", "#a3bcd8")


def shape(m):
    torso(m, 1.06, 1.04, MAN_)
    arms(m, 1.10)
    bracers(m, 12.6, "wrap", 8)
    fists(m, 1.3)
    legs(m, 1.10)
    boot_tops(m, 1.02)
    feet(m, 1.3)
    human_head(m, R, 13)
    f = lambda h: FH(h, R)
    crown(m, [(247, 13, 13, 15.6), (253, 13.2, 13, 16), (258.5, 11.4, 11.2, 13.6), (262.5, 6, 6, 7.4)], R, part="scarf", top=2, n=12, fr=[0, 3], size=(100, 40), fn=6)
    for s in (1, -1):
        m.limb("tails", [(1.5 * s, 14, f(248), 3, 1.6, "head"), (6 * s, 23, f(241), 5, 1.6, "head"), (10 * s, 27, f(226), 4.4, 1.2, "head")], 5, up=(0, 1, 0), caps=(None, 0), size=(20, 34), skip=True)
    belt(m, .96, .96, True, 150, 12)
    m.limb("pouch", [(-26, -8, 148, 5, 7, "pelvis"), (-28, -8, 142, 7, 9, "pelvis"), (-28.5, -8, 128, 6, 8, "pelvis")], 6, up=(0, -1, 0), plane=(0, 0, -1), mirror=True, caps=(1, 1), size=(40, 26), skip=True)
    pistol(m, "hand_r", C, (-.52, -.56, -.64), 1.2)


def torso_p(q):
    L.skin(q), muscles(q, TAN[1], TAN[2], .9)
    f, x, z = step(.25, 0, q.N[:, 1]), np.abs(q.x), q.z
    w = 5 + .16 * np.maximum(0, z - 158)
    k = 1 - f * step(w + .3, w - .3, x)
    k *= step(24.6, 23.6, x + np.maximum(0, 186 - z) * -.3) * step(209, 208, z)
    over(q, k, lambda q: (cloth(q, "#e8e2d2", "#8d8878", "#ffffff", 5, 4, .5), q.mix("#3f6a9c", .95 * step(.06, .10, (z + 1.5 * np.sin(q.x * .2)) / 9 % 1 - .4)), q.mix(INK, .25 * step(.3, .45, np.abs(q.S * 9 % 1 - .5)))))
    q.mix(INK, .85 * f * step(.8, .3, np.abs(x - w))), q.mix(INK, .8 * step(.8, .3, np.abs(x + np.maximum(0, 186 - z) * -.3 - 24)))


def head_p(q):
    man_p(q, L, "#efe6da", 0, R, hairs=HAIR_D)
    k = step(-13, -11, q.y) * 0 + step(234.6, 233.6, q.z + .22 * np.abs(q.x) * -1 + 1.4) * step(1, -1, q.y)
    q.mix("#5e4030", .95 * k), q.mix("#8a6248", .5 * k * step(.2, .05, np.abs(q.x * .5 % 1 - .5))), brush(q, [(0, -16, 234.6), (4, -15, 234), (8, -12, 232)], 1.6, "#4a3024", 1.), brush(q, [(0, -16, 231.6), (3.4, -15.4, 231.8)], .7, "#8a4a40", 1.)
    d = np.hypot((np.abs(q.x) - 5.2) / 1.05, q.z - 241.4)
    f = step(0, -2, q.y)
    q.mix(INK, f * step(5.3, 4.9, d)), q.mix(BRASS[0], f * step(4.8, 4.4, d)), q.mix("#20303a", f * step(3.5, 3.1, d)), q.mix("#a8dce0", f * step(1.2, .8, np.hypot(np.abs(q.x) - 4.2, q.z - 242.6))), q.mix("#3a2418", step(1.2, .8, np.abs(q.z - 241.4)) * (1 - f) + 0)


PAINT = dict(torso=torso_p, arm=lambda q: (L.skin(q), q.mix(TAN[1], .5 * step(.03, .01, np.abs(q.T - .36)))), wrap=lambda q: (L.hide(q), edge(q, (np.abs(q.T - .5) - .36) * 14, .8, *GOLD)), hand=lambda q: (L.hide(q), fist_lines(q, BOOT[1])), thumb=L.hide, leg=lambda q: sea_leg(q, DE), boottop=boot_top, foot=boot_f, head=head_p, nose=L.skin, scarf=lambda q: (cloth(q, *BLACKH, 7, 4, .9), q.mix(BLACKH[2], .5 * step(.2, .05, q.T))), tails=lambda q: cloth(q, *BLACKH, 2, 4, .9),
             belt=lambda q: (L.hide(q), q.mix(INK, .9 * step(.32, .42, np.abs(q.S * 22 % 1 - .5)) * step(.42, .38, np.abs(q.T - .5))), q.mix(BRASS[0], step(.26, .22, np.abs(q.S * 22 % 1 - .5)) * step(.36, .32, np.abs(q.T - .5))), q.mix(BRASS[2], step(.10, .06, np.abs(q.S * 22 % 1 - .45)) * step(.30, .26, np.abs(q.T - .5)))), buckle=L.plate, pouch=L.hide, stock=lambda q: (wood(q, *GUNWOOD), L.trim(q, (q.T - .06) * 60, 2.4)), barrel=lambda q: (brass(q, 4), L.trim(q, (q.T - .5) * 70, 1.4), q.mix(INK, step(.97, .985, q.T))), lock=lambda q: metal(q, *IRON, 3))
make_monster("harbor_deckhand", "hero", 190, (2300, 250), shape, PAINT, apart=("stock", "barrel", "lock"))
