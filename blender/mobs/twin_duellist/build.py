"""Twin Duellist: one of two porcelain fencers: white mask, three-cornered hat, silver-edged coat and a thin sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

CO = ("#3a4680", "#161b3a", "#8f9ddc")
SI = ("#aab6c6", "#f4f9ff")
L = Look(metal=IRON, skin=PORC, trim=SI, leather=BROWN_, crack=0)
VE = ("#c3c8d4", "#6d7488", "#ffffff")
D = unit((-.70, -.46, -.42))


def shape(m):
    torso(m, 1.0, 1., MAN_, n=16)
    arms(m, 1.0, 10, fore=1.08)
    fists(m, 1.16)
    legs(m, 1.0, 10, low=1.15)
    feet(m, 1.18)
    human_head(m, 1.12, 14)
    crown(m, [(248, 13, 13.4, 15.2), (254, 13, 13.4, 15), (261, 10.4, 10.8, 12)], 1.12, top=2, fr=[0, 2], size=(90, 30))
    tricorne(m, 1.12, 249)
    m.limb("queue", [(0, 13, 238, 5, 5, "head"), (0, 18, 230, 4.4, 4.4, "head"), (0, 20, 226, 2.6, 2.6, "head"), (0, 21, 218, 4.6, 4, "head"), (0, 22, 204, .4, .4, "head")], 6, up=(0, 1, 0), size=(26, 40), skip=True)
    collar_up(m, 1.1, 1.1, 225, skip=True)
    epaulets(m, 1.12, (34, 3, 206), 9, 12)
    skirt(m, [(151, -2, 20.4, 15.6, 15.6), (120, -2, 30, 21, 23), (62, 2, 41, 27, 37)], 14, part="coat", arc=(24, 336), jag=6, fn=6, fr=[0, 2])
    m.limb("vest", [(0, -3, 150, 19, 14.6, "pelvis"), (0, -4, 124, 17, 18, "pelvis")], 6, plane=(0, 0, -1), arc=(-60, 60), both=True, jag=8, size=(40, 26), skip=True)
    belt(m, .87, .88, True, 150, 9)
    m.dish("knee", (17.6, -12.5, 73), (.1, -1, .15), 9.4, 12, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    m.limb("sheath", [(27, 0, 146, 2.6, 3.2, "pelvis"), (36, 16, 108, 2.4, 3, "pelvis"), (42, 30, 74, 2, 2.6, "pelvis"), (43, 32, 68, .6, .8, "pelvis")], 6, up=(0, -1, 0), caps=(1, 1), size=(20, 90), skip=True)
    m.limb("blade", [(*(C + D * t), a, a * .8, "hand_r") for t, a in ((10, 1.9), (60, 1.6), (118, 1.2), (140, .2))], 4, up=(.3, -.9, .3), size=(14, 160), fn=3, fr=[0, 3], flat=True)
    m.dish("bowl", C + D * 11, D, 9.4, 9.4, -5, on("hand_r"), n=10, rings=(0, .6, 1), back=True, lip=.6, fn=5, size=(34, 34))
    m.limb("guard", [(*(C + D * a + np.array((0, 0, 1.)) * b), 1.3, 1.3, "hand_r") for a, b in ((10, 9), (2, 13), (-8, 9), (-13, 0))], 5, up=(1, 0, 0), size=(10, 36), skip=True)
    m.limb("hilt", [(*(C + D * t), 2.2, 2.2, "hand_r") for t in (-14, 9)], 6, caps=(2, 0), size=(14, 24), skip=True)


def torso_p(q):
    cloth(q, *CO, 6, 2, .7)
    f, x, z = step(.25, .05, q.N[:, 1]), np.abs(q.x), q.z
    w = 5 + .20 * (z - 146)
    k = f * step(w + .5, w - .5, x)
    over(q, k, lambda q: tone(q, *VE, 4, 8, .7)), q.mix(INK, .8 * k * step(.8, .3, x)), rivets(q, z, np.where(k > .5, x - 3, 99), 7, 1.1, "#6d7488")
    u = f * step(9, 8, x + .3 * (212 - z)) * step(188, 190, z)
    over(q, u, lambda q: tone(q, "#f2f2f0", "#9a9caa", "#ffffff", 4, 5, .8)), q.mix("#9a9caa", .8 * u * step(.35, .45, np.abs((z + 1.2 * x) / 5 % 1 - .5)))
    L.trim(q, np.where(f > .5, x - w, 99), 1.3)
    for h in range(156, 200, 8):
        L.trim(q, np.where((f > .5) & (x > w + 2) & (x < w + 9), z - h, 99), .7)
    d, _ = line(np.c_[q.x, z], [(-24, 208), (0, 182), (24, 150)])
    over(q, step(2.4, 2, d), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d - 2.3)))


PAINT = dict(torso=torso_p, arm=lambda q: (sleeve_p(q, CO, VE, SI, .74), over(q, step(.36, .37, q.T) * step(.5, .49, q.T), lambda q: brass(q, 3))), hand=lambda q: (porcelain(q, 7, .3), fist_lines(q, PORC[1])), thumb=lambda q: porcelain(q, 7, 0), leg=lambda q: boots_p(q, L, .54, ("#3d4060", "#17182b", "#8388b4")), foot=shoe_p, head=lambda q: mask_p(q, 1.12, eye="#23253a", glows=0, lips="#8b7f96"), nose=lambda q: porcelain(q, 2, 0),
             hat=lambda q: cloth(q, *CO, 3, 6, .4), brim=lambda q: (cloth(q, *CO, 3, 7, .4), L.trim(q, (q.T - .9) * 22, 1.5)), queue=lambda q: (hair(q, ("#c8ced6", "#6d7785", "#ffffff"), 6, 5, 3), q.mix("#1c1e48", step(.07, .05, np.abs(q.T - .45)))), collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 16, 1.2)), epaulet=epaulet_p, coat=lambda q: (coat_hem(q, CO, SI, n=10, w=1.8), L.trim(q, np.where(q.y > 5, q.x, 99), 1.)), vest=lambda q: (tone(q, *VE, 4, 8, .7), L.trim(q, (q.T - .9) * 26, .8)),
             belt=L.hide, buckle=lambda q: metal(q, *BRASS, 2), knee=lambda q: L.plate(q), sheath=lambda q: (L.hide(q), over(q, step(.1, .09, q.T) + step(.88, .89, q.T), lambda q: brass(q, 3))), blade=lambda q: (steel(q, "#c4ced8", "#5a6570", "#ffffff")), bowl=lambda q: brass(q, 4), bowl_back=lambda q: (brass(q, 4), L.trim(q, (disc(q)[0] - .8) * 9, .8)), guard=lambda q: brass(q, 5), hilt=L.hide)
make_monster("twin_duellist", "hero", 220, (3000, 400), shape, PAINT, apart=("hat", "brim", "blade", "bowl", "guard", "hilt"))
