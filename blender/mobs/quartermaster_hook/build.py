"""Quartermaster Hook: a grim ghost sailor with a hook hand, golden shoulders, a cutlass and the skeleton of his parrot."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=GREY, trim=GOLD, leather=BOOT, crack=0)
R = 1.15
HB = ("#5c5452", "#231e20", "#978c88")
D = unit((-.55, -.58, -.44))
BO = ("#e4e0c8", "#7c7a66", "#fffff0")
GO = ("#e8b03a", "#6e4614", "#fff0a8")


def parrot(m, o, s=1.):
    """The skeleton of a parrot that looks forward."""
    w = {"clavicle_l": .7, "spine_05": .3}
    p = lambda x, y, z: (o[0] + x * s, o[1] + y * s, o[2] + z * s)
    m.limb("bird", [(*p(0, y, z), a * s, b * s, w) for y, z, a, b in ((6, 5, 2, 2), (2, 9, 6, 6), (-1, 17, 7, 7.4), (-2, 23, 3, 3), (-3, 27, 2.4, 2.4))], 7, up=(0, -1, 0), caps=(1, None), size=(44, 40), skip=True)
    m.limb("skull", [(*p(0, y, z), a * s, a * s, w) for y, z, a in ((-1, 27, 4), (-3, 32, 8), (-4, 38, 7.4), (-4, 42, 3.6))], 8, up=(0, -1, 0), caps=(1, 1), size=(50, 30), big=1.8, fn=4, fr=[0, 1, 3])
    m.horn("beak", [(*p(0, -10, 36), 4.4 * s), (*p(0, -17, 33), 3.6 * s), (*p(0, -17, 26), .4)], lambda *_: w, n=5, mirror=False, size=(18, 18), up=(1, 0, 0), skip=True)
    for k in (1, -1):
        m.limb("wing", [(*p(k * 6, 1, 21), 2 * s, 1.4 * s, w), (*p(k * 10, 6, 14), 6 * s, 1.6 * s, w), (*p(k * 10, 16, -4), 6 * s, 1.2 * s, w), (*p(k * 9, 22, -16), .5, .5, w)], 5, up=(k, 0, .2), size=(24, 50), fn=3, fr=[0, 1, 3])
    m.limb("wing", [(*p(0, 5, 7), 2 * s, 1.2 * s, w), (*p(0, 17, -9), 5 * s, 1.2 * s, w), (*p(0, 25, -24), 3 * s, .6 * s, w)], 5, up=(0, .8, .6), size=(24, 50), skip=True)


def shape(m):
    torso(m, 1.08, 1.04, MAN_)
    arms(m, 1.10)
    m.far or cuff_big(m, 1.06)
    frill(m, r=.96) if False else None
    fists(m, 1.34, side="r")
    legs(m, 1.10, 9, low=1.16)
    m.far or boot_tops(m, 1.04)
    feet(m, 1.3)
    human_head(m, R, 14)
    beard(m, R, 13, .98, 9)
    tri(m, R, 249, 1.05, 1.1)
    long_hair(m, R, 224, jag=6)
    m.limb("tail", [(0, 19, 228, 4, 4, "head"), (0, 25, 219, 5, 5, "head"), (0, 25, 200, .4, .4, "head")], 6, up=(0, 1, 0), size=(24, 34), skip=True)
    m.far or collar_up(m, 1.1, 1.08, 224)
    epaulets(m, 1.5, (36, 3, 207), 11, 13)
    parrot(m, (39, 5, 213), 1.02)
    sea_coat(m, 1.06, 1.04, 50, 15, 8)
    belt(m, 1.0, 1.0, True, 150, 12)
    # The hook hand.
    F, a = FORE, np.array((66, -20.6, 146.))
    m.limb("cup", [(*(a + F * t), r, r, "hand_l") for t, r in ((-9, 11), (-6, 11.6), (2, 11), (9, 8), (13, 4), (15, 4))], 9, up=(0, -1, .2), caps=(-2, 1), size=(70, 40), big=1.3, fn=4, fr=[0, 3])
    o, X = a + F * 14, unit(np.cross(F, (.5, -.85, 0)))
    m.limb("hook", [(*(o + F * t + X * u), r, r, "hand_l") for u, t, r in ((0, 0, 3.4), (0, 8, 3.4), (8, 15, 3.8), (13, 25, 3.6), (8, 35, 3.2), (-3, 37, 2.6), (-11, 30, 1.8), (-13, 22, .3))], 6, up=tuple(np.cross(F, X)), size=(22, 90), big=1.3, fn=3, fr=[0, 3, 5, 7])
    m.limb("sheath", [(29, 6, 146, 3, 4.4, "pelvis"), (39, 22, 112, 3, 4.6, "pelvis"), (47, 40, 76, 2.6, 4, "pelvis"), (48, 45, 68, 1, 1.4, "pelvis")], 6, up=(0, -1, 0), caps=(1, 1), size=(24, 90), skip=True)
    sabre(m, "hand_r", C, D, 122, 8.4)


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=HB, brow="#2c2626", lips="#4c5450", moustache=HB[0], old=True)
    eyes(q, (4.8, -14.5, 241), 1.6, "#7ff5e6", "#ffffff", socket="#2c4446", stretch=(1.2, 2, .75), glows=1., big=1.7)
    brush(q, [(1.4, -17, 243), (4.8, -15.5, 244.6), (9.6, -12, 245)], 1.5, "#2c2626", 1.)


def bird_p(q):
    tone(q, *BO, 3, 5, .7)
    f = step(.12, .16, q.T) * step(.72, .68, q.T)
    q.mix("#232830", .95 * f * step(.24, .32, np.abs(q.T * 11 % 1 - .5)) * step(.03, .06, np.abs(q.S - .5)))


def skull_p(q):
    tone(q, *BO, 4, 6, .6)
    d = np.minimum(np.abs(q.S - .24), np.abs(q.S - .76))
    r = np.hypot(d * 50, (q.T - .55) * 30)
    q.mix(INK, step(6.4, 5.8, r)), glow(q, step(4.6, 4, r), GL, None, .9), q.mix("#d4fff6", .8 * step(2.4, 1.4, r))


PAINT = dict(torso=lambda q: (coat_t(q, NAVYC, strap=1, skin=GREY), weed(q, 1, 7, step(0, .3, q.N[:, 1]) * step(180, 195, q.z))), arm=lambda q: (coat_arm(q, NAVYC), rips(q, 8, 16, step(.3, .36, q.T) * step(.62, .56, q.T)), barnacles(q, 10, .15, 3)), cuffb=lambda q: cuff_c(q, NAVYC), hand=L.hand, thumb=L.skin, leg=lambda q: sea_leg(q, TROU), boottop=boot_top, foot=boot_f, head=head_p, nose=L.skin, beard=lambda q: beard_p(q, HB), hat=hat_c, brim=lambda q: (hat_b(q), weed(q, .9, 5, step(.9, .6, q.T))), hair=lambda q: hair(q, HB, 13, 4, 1, .8), tail=lambda q: hair(q, HB, 4, 4, 3), collar=lambda q: (cloth(q, *NAVYC, 4, 6, .5), L.trim(q, (q.T - .9) * 14, 1.2)), epaulet=epaulet_p, bird=bird_p, skull=skull_p, beak=lambda q: tone(q, "#8f8a78", "#3c3a34", "#d8d4bc", 3), wing=lambda q: (tone(q, *BO, 3, 5, .7), q.mix("#3f5a60", .85 * step(.3, .42, np.abs((q.S * 6) % 1 - .5)) * step(.2, .35, q.T)), glow(q, .5 * step(.75, 1, q.T), GL, None, .4)),
             coat=lambda q: (coat_low(q, NAVYC), rips(q, 6, 22)), belt=L.belt, buckle=L.plate, cup=lambda q: (metal(q, *GO, 4, "#4fae9c", .4), [L.trim(q, (q.T - t) * 40, 1.6) for t in (.2, .6)], rivets(q, q.S * 60, (q.T - .4) * 40, 10, 1.4, "#fff3c4")), hook=lambda q: (metal(q, *GO, 5, "#4fae9c", .5), q.mix(GO[2], .6 * step(.12, .04, np.abs(q.S - .5)))), sheath=lambda q: (L.hide(q), over(q, step(.12, .11, q.T) + step(.86, .87, q.T), L.metal)), blade=lambda q: (steel(q, "#b7c2cb", "#5a6570", "#ffffff"), q.mix("#ffffff", .7 * step(.6, .9, q.S))), hilt=L.hide, guard=lambda q: metal(q, *GO, 3))
make_monster("quartermaster_hook", "hero", 240, (3500, 400), shape, PAINT, apart=("hat", "brim", "bird", "skull", "beak", "wing", "blade", "hilt", "guard"))
