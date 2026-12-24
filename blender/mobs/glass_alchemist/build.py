"""Glass Alchemist: a hunched man in a gas mask and apron with two big bottles of light on his back and a glowing flask."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

CO = ("#43597c", "#1a2538", "#96b2d6")
L = Look(metal=BRASS, skin=("#c39a80", "#69443a", "#ecc9ae"), trim=GOLD, leather=("#76482e", "#301b13", "#b57d52"), crack=0)
S5 = "spine_05"


def bottle(m, x, y, z, s, h, far=True):
    st = [(z, .62), (z + 5, 1), (z + h, 1), (z + h + 9, .74), (z + h + 16, .42), (z + h + 28, .42)]
    m.limb("tank", [(x, y, a, r * s, r * s, S5) for a, r in st], 10, up=(0, 1, 0), caps=(1, None), size=(90, 110), fn=5, fr=[0, 1, 2, 4])
    m.limb("cork", [(x, y, z + h + 26, .5 * s, .5 * s, S5), (x, y, z + h + 38, .6 * s, .6 * s, S5)], 7, up=(0, 1, 0), caps=(None, 1), size=(26, 16), skip=True)


def shape(m):
    torso(m, 1.08, 1.05, MAN_, n=16)
    arms(m, 1.14, 10, fore=1.12)
    fists(m, 1.34)
    legs(m, 1.08, 10, low=1.12)
    feet(m, 1.28)
    human_head(m, 1.12, 14, nose=False)
    m.dish("goggle", (6.2, -15.6, 241.4), (.22, -.96, .1), 6.6, 6.6, 3, on("head"), n=10, rings=(0, .66, 1), lip=4, mirror=True, size=(26, 26), fn=4)
    m.limb("mask", [(0, -12, 231, 10, 8, "head"), (0, -20, 230, 8, 7, "head"), (0, -25, 229, 5.4, 5, "head")], 8, up=(0, 0, 1), caps=(None, 1), size=(44, 24), fn=4, fr=[0, 2])
    m.limb("filter", [(6, -20, 229, 3.6, 3.6, "head"), (11, -26, 226, 3.6, 3.6, "head"), (11.4, -26.5, 225.8, 5, 5, "head"), (14.6, -30, 223.6, 5, 5, "head")], 7, up=(0, 0, 1), mirror=True, caps=(None, 0), size=(30, 22), skip=True)
    collar_up(m, 1.16, 1.14, 221, skip=True)
    m.dish("patch", (34, 3, 206), (.62, -.05, .78), 14, 15, 7, on("clavicle_l"), n=9, rings=(0, .6, 1), lip=5, up=(0, -1, 0), mirror=True, skip=True)
    skirt(m, [(150, -2, 22.6, 17.4, 17), (118, -2, 31, 23, 24.6), (50, 0, 41, 29, 35)], 16, part="coat", fn=6, fr=[0, 2])
    belt(m, .96, .96, True, 150, 11)
    m.limb("vials", [(x, -19 + .3 * (abs(x) - 20), z, r, r, "pelvis") for x, z, r in ((-22, 150, 2.8), (-23, 128, 2.8), (-23.2, 125, 1.4))], 6, up=(0, -1, 0), caps=(1, 1), size=(24, 40), skip=True)
    m.limb("vials", [(x, y, z, r, r, "pelvis") for x, y, z, r in ((-29, -13, 150, 2.8), (-30.4, -13.4, 128, 2.8), (-30.8, -13.4, 125, 1.4))], 6, up=(0, -1, 0), caps=(1, 1), size=(24, 40), skip=True)
    # The bottles.
    m.limb("pack", [(0, 23, z, a, b, S5) for z, a, b in ((150, 18, 6), (156, 23, 8), (206, 23, 8), (212, 18, 6))], 8, up=(0, 1, 0), plane=(0, 0, 1), caps=(0, 0), e=.45, size=(100, 70), skip=True)
    bottle(m, -20, 36, 152, 14.5, 62)
    bottle(m, 21, 35, 156, 12, 44)
    for s, pts in ((1, [(21, 35, 236), (30, 34, 256), (46, 28, 246), (44, 22, 212), (30, 22, 196)]), (1, [(-24, 40, 152), (-36, 40, 138), (-52, 30, 160), (-48, 20, 196), (-34, 20, 212)]), (1, [(14, 40, 158), (8, 46, 140), (-6, 46, 140), (-14, 42, 152)])):
        m.limb("tube", [(x, y, z, 2.7, 2.7, S5) for x, y, z in curve(pts, 9)], 6, up=(.3, .8, .3), size=(20, 90), fn=3, fr=[0, 4, 8], skip=pts[0][0] == 14)
    m.dish("dial", (0, 32, 196), (0, 1, .15), 7.6, 7.6, 2, on(S5), n=9, rings=(0, 1), lip=3, skip=True, size=(24, 24))
    # The flask: held at its neck.
    x, y, z = C + (-2, -3, 0)
    w = "hand_r"
    m.limb("flask", [(x, y, z - 44, 9, 9, w), (x, y, z - 40, 13.4, 13.4, w), (x, y, z - 29, 17.4, 17.4, w), (x, y, z - 18, 13, 13, w), (x, y, z - 11, 5.4, 5.4, w), (x, y, z + 15, 4.4, 4.4, w), (x, y, z + 16, 6, 6, w), (x, y, z + 19, 6, 6, w)], 10, up=(0, -1, 0), caps=(0, 0), size=(90, 84), fn=5, fr=[0, 2, 4])
    m.limb("cork", [(x, y, z + 18, 4.2, 4.2, w), (x, y, z + 27, 5, 5, w)], 7, up=(0, -1, 0), caps=(None, 1), size=(26, 16), skip=True)


def torso_p(q):
    cloth(q, *CO, 6, 2, .7)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    k = f * step(16, 15.5, x - .12 * np.maximum(0, 176 - z)) * step(194, 193, z)
    over(q, k, lambda q: L.hide(q)), L.trim(q, np.where((f > .5) & (z < 194), x - 16 - .12 * np.maximum(0, 176 - z), 99), .8), L.trim(q, np.where((f > .5) & (x < 16), z - 194, 99), .9)
    d, _ = line(np.c_[x, z], [(17, 212), (14, 193)])
    over(q, f * step(3, 2.6, d), L.hide), dot(q, (14, -18, 193), 2.4, GOLD[1], stretch=(1, 9, 1))


def head_p(q):
    man_p(q, L, "#2a2420", 0, 1.12, hairs=None)
    over(q, np.maximum(step(247.5, 248.3, q.z), step(-4, -3, q.y)), L.hide), q.mix(INK, .85 * step(.8, .3, np.abs(q.z - 248)) * step(-3, -4, q.y))
    L.trim(q, np.where(q.z > 248, q.x, 99), 1.2), q.mix(BLACK[0], step(2.4, 2, np.abs(q.z - 241)) * step(-10, -8, q.y))


def goggle_p(q):
    r, a = disc(q)
    brass(q, 2), q.mix(INK, step(.72, .68, r)), q.mix("#1fae9e", step(.64, .6, r)), q.mix(TEAL_L, step(.5, .1, np.hypot(q.S - .44, q.T - .42) * 2.4)), q.G.__setitem__(slice(None), step(.64, .58, r))


PAINT = dict(torso=torso_p, arm=lambda q: (cloth(q, *CO, 5, 3, .8), over(q, step(.62, .63, q.T), L.hide), L.trim(q, (q.T - .64) * 80, 1.4), L.trim(q, (q.T - .80) * 80, 1.4)), hand=lambda q: (L.hide(q), fist_lines(q, L.H[1])), thumb=L.hide, leg=lambda q: (cloth(q, "#514b4c", "#231f22", "#8d8586", 4, 3, .7), over(q, step(.6, .61, q.T), L.hide)), foot=lambda q: shoe_p(q, L.H), head=head_p, goggle=goggle_p, mask=lambda q: (metal(q, *BLACK, 3), L.trim(q, (q.T - .8) * 24, 1.)), filter=lambda q: (brass(q, 3), q.mix(INK, step(.9, .92, q.T)), q.mix(BRASS[1], .8 * step(.25, .4, np.abs(q.S * 9 % 1 - .5)) * step(.55, .6, q.T))),
             collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 16, .9)), patch=lambda q: (L.hide(q), L.trim(q, (disc(q)[0] - .85) * 15, 1.2)), coat=lambda q: (cloth(q, *CO, 11, 4, 1.), over(q, step(19 + 14 * q.T, 18.5 + 14 * q.T, np.abs(q.x)) * step(0, -4, q.y), lambda q: (L.hide(q), folds(q, 11, L.H[1], L.H[2], .7))), L.trim(q, np.where(q.y < 0, np.abs(q.x) - 19 - 14 * q.T, 99), .9), L.trim(q, (q.T - .955) * 100, 1.4), L.trim(q, np.where(q.y > 5, q.x, 99), .9)),
             belt=lambda q: L.belt(q, 13), buckle=L.plate, vials=lambda q: liquid_p(q, 5, ((.08, .06),)), pack=lambda q: (brass(q, 3), rivets(q, q.S * 100, (q.T - .2) * 70, 11, 1.4, GOLD[1]), rivets(q, q.S * 100, (q.T - .8) * 70, 11, 1.4, GOLD[1])), tank=lambda q: liquid_p(q, 3, ((.10, .035), (.40, .02), (.62, .025))), cork=lambda q: tone(q, "#b98a5a", "#5f3f26", "#e6bf8c", 3, 4), tube=lambda q: liquid_p(q, 7, ((.03, .03), (.97, .03))), dial=lambda q: clock_p(q, 2, 5), flask=lambda q: liquid_p(q, 9, (), .5))
make_monster("glass_alchemist", "hero", 230, (3500, 400), shape, PAINT, apart=("tank", "cork", "tube", "flask", "pack"), sizes={"head": 1.14, "neck_02": 1.05, "hand": 1.05}, shift={"head": (0, -5, -8)})
