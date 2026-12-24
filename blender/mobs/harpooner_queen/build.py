"""Harpooner Queen: a hard sea hunter with a long black braid, white barnacles on one shoulder and a big harpoon gun of brass."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=TAN, trim=GOLD, leather=BOOT, crack=0)
R = 1.14
HB = ("#3c3a44", "#121118", "#7f8296")
BG = ("#e8b03a", "#6e4614", "#fff0a8")
VE = ("#5f8d84", "#28453f", "#a8d2c4")
D = unit((-.60, -.62, -.46))


def shape(m):
    torso(m, 1.0, 1.02, MAN_)
    arms(m, 1.04)
    m.far or cuff_big(m, 1.02), frill(m, r=.92)
    fists(m, 1.22)
    legs(m, 1.06, 10, low=1.16)
    boot_tops(m, 1.0)
    feet(m, 1.24)
    human_head(m, R, 14)
    tri(m, R, 249, 1.05, 1.1)
    long_hair(m, R, 220, jag=6)
    # The braid.
    B = [((0, 17, 236), 5.4), ((0, 25, 226), 7.4), ((0, 29, 214), 5.6), ((0, 31, 206), 7.6), ((0, 31, 194), 5.4), ((0, 31, 186), 7), ((0, 30, 174), 4.8), ((0, 30, 167), 6), ((0, 30, 156), 3.6), ((0, 31, 152), 5), ((0, 32, 134), .5)]
    m.limb("braid", [(*p, r * 1.1, r * .9, {"head": 1.} if p[2] > 230 else {"head": .3, "spine_05": .7} if p[2] > 210 else "spine_05") for p, r in B], 7, up=(0, 1, 0), size=(34, 110), fn=3, fr=[0, 3, 10])
    m.far or collar_up(m, 1.05, 1.05, 224)
    sea_coat(m, 1.0, 1.02, 52, 15, 8)
    belt(m, .94, .94, True, 150, 13)
    for c, r in (((34, -8, 213), 6), ((40, -5, 205), 5.4), ((33, 6, 215), 6.4), ((41, 5, 206), 6), ((37, -11, 200), 5), ((44, 1, 195), 5), ((36, 13, 207), 5), ((27, -3, 214), 5)):
        shell(m, "shell", c, np.array(c) - (26, 3, 192), r, {"clavicle_l": .4, "upperarm_l": .6}, high=.9)
    if 1:
        m.dish("shells", (36, 1, 205), (.7, -.1, .7), 14, 15, 6, lambda *_: {"clavicle_l": .4, "upperarm_l": .6}, n=6, rings=(0, 1), lip=5, size=(30, 30))
    # Harpoon gun.
    w = "hand_r"
    U = unit(np.array((0, 0, 1.)) - D * D[2])
    X = np.cross(D, U)
    p = lambda t, u=0, v=0: tuple(C + D * t + U * u + X * v)
    m.limb("stock", [(*p(t, u), a, b, w) for t, u, a, b in ((-50, -12, 4, 9), (-34, -7, 4, 7), (-10, -1, 3.4, 5), (12, 5, 4, 7))], 6, up=tuple(U), caps=(1, 0), size=(40, 80), fn=3, fr=[0, 2, 3])
    m.limb("gun", [(*p(t, 8), r, r, w) for t, r in ((6, 7), (9, 9.4), (17, 9.4), (18, 8), (46, 8), (47, 9.4), (54, 9.4), (55, 7), (70, 6.6), (71, 8.4), (76, 8.4))], 9, up=tuple(U), caps=(1, 0), size=(70, 110), big=1.2, fn=5, fr=[0, 10])
    m.limb("tank", [(*p(t, 13, 13), r, r, w) for t, r in ((10, 3), (13, 6), (38, 6), (42, 3), (47, 2.4))], 8, up=tuple(U), caps=(0, 0), size=(50, 60), fn=4, fr=[1, 2])
    m.limb("hose", [(*p(t, u, v), 1.8, 1.8, w) for t, u, v in ((-24, -8, 2), (-26, -16, 10), (-10, -14, 18), (6, 4, 16), (12, 12, 13))], 5, up=tuple(X), size=(12, 60), skip=True)
    m.limb("pole", [(*p(t, 8), 2.2, 2.2, w) for t in (70, 92)], 5, up=tuple(U), size=(14, 30), fn=3)
    pts = [(-2.4, 88), (-13, 86), (-5, 104), (0, 126), (5, 104), (13, 86), (2.4, 88)]
    m.slab("tip", pts if not m.far else [(-13, 86), (0, 126), (13, 86)], np.array(p(0, 8)), X, D, 3.4, on(w), mid=(0, 100), size=(40, 60))


def torso_p(q):
    coat_t(q, NAVYC, vest=VE, strap=1, skin=TAN)
    barnacles(q, 9, .7, 5, step(12, 18, q.x + noise(q.P, 6, 2) * 8) * step(180, 190, q.z))


PAINT = dict(torso=torso_p, arm=lambda q: coat_arm(q, NAVYC), cuffb=lambda q: cuff_c(q, NAVYC), frill=lambda q: cloth(q, *WHITE_C, 9, 2, .7), hand=L.hand, thumb=L.skin, leg=lambda q: sea_leg(q, VE), boottop=boot_top, foot=boot_f, head=lambda q: (man_p(q, L, "#efe6da", 0, R, hairs=HB, lips="#a04a44"), pupils(q, eye="#2a6a78"), brush(q, [(7, -15, 246), (8.6, -13, 234)], .7, "#a85848", .8, sym=False)), nose=L.skin, hat=hat_c, brim=lambda q: (hat_b(q), weed(q, .9, 5, step(.9, .6, q.T))), hair=lambda q: hair(q, HB, 13, 4, 1, .8),
             braid=lambda q: (hair(q, HB, 5, 4, 10, .9), over(q, step(.87, .88, q.T) * step(.93, .92, q.T), L.metal)), collar=lambda q: (cloth(q, *NAVYC, 4, 6, .5), L.trim(q, (q.T - .9) * 14, 1.2)), coat=lambda q: coat_low(q, NAVYC), belt=L.belt, buckle=L.plate, shell=shell_c, shells=lambda q: (tone(q, *BARN, 3), barnacles(q, 8, .8, 3)), stock=lambda q: (wood(q, *GUNWOOD), over(q, step(.12, .10, q.T), lambda q: brass(q, 3, BG))),
             gun=lambda q: (brass(q, 4, BG), over(q, step(.22, .23, q.T) * step(.54, .53, q.T), lambda q: cord_p(q, 9)), [rivets(q, q.S * 56, (q.T - t) * 76, 8, 1.2, "#fff3c4") for t in (.13, .62, .96)], [q.mix(INK, .8 * step(.012, .005, np.abs(q.T - t))) for t in (.04, .185, .59, .69, .9)]), tank=lambda q: (brass(q, 3, BG), [L.trim(q, (q.T - t) * 44, 1.6) for t in (.2, .72)]), hose=lambda q: cord_p(q, 9), pole=lambda q: metal(q, *IRON, 3), tip=lambda q: (steel(q, "#c2ccd4", "#5d6873", "#ffffff"), glow(q, .8 * step(.08, .03, np.abs(q.S - .5)) * step(.1, .3, q.T), GL, None, .6)))
make_monster("harpooner_queen", "hero", 240, (3500, 400), shape, PAINT, apart=("hat", "brim", "stock", "gun", "tank", "hose", "pole", "tip"))
