"""Brass Constable: a wide policeman machine with golden helmet and shoulders, teal eyes and a heavy baton."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

ST = ("#4b6796", "#1b2846", "#a4c0e8")
L = Look(metal=BRASS, skin=ST, trim=GOLD, leather=BROWN_, crack=0, eye=TEAL)
D = unit((-.62, -.66, -.22))


def shape(m):
    torso(m, 1.2, 1.12, BIG)
    arms(m, 1.42, fore=1.12)
    fists(m, 1.55)
    legs(m, 1.36, low=1.12)
    feet(m, 1.5)
    human_head(m, 1.1, 12, nose=False)
    m.limb("stache", [(x, -16.2 + .09 * abs(x) ** 1.5, 233.5 - .02 * x * x, 2.4 if x else 1.8, 2.2, "head") for x in (-10, -5, 0, 5, 10)], 5, up=(0, -1, 0), caps=(1, 1), size=(14, 34), skip=True)
    crown(m, [(245, 14.6, 15, 16.6), (252, 14.6, 15, 16.4), (262, 12.6, 13, 14), (270, 7.6, 8, 8.4)], 1.1, top=2.4, n=12, fr=[0, 2, 3], size=(110, 44), fn=5)
    hat_brim(m, 1.1, 246, 20, 22, 24, n=12, skip=True)
    m.limb("ridge", [(0, y, z, 2.2, h, "head") for y, z, h in ((-20, 255, 3), (-14, 266, 4.4), (-2, 273, 5), (11, 266, 4.4), (17, 254, 3))], 5, up=(0, 0, 1), caps=(1, 1), size=(16, 60), skip=True)
    m.limb("collar", [(0, 0, 222, 17, 15, None, dict(bb=17)), (0, 1, 211, 28, 19, None, dict(bb=23))], 12, W=torso_w, plane=(0, 0, -1), size=(90, 16), both=True, skip=True)
    roman_shoulders(m, 1.42, c=(39, 3, 206))
    skirt(m, [(149, -2, 30, 24, 21), (128, -3, 35, 27, 25), (98, -3, 40, 30, 28)], 12, fn=5)
    belt(m, 1.18, 1.2, True, 150, 13)
    m.dish("knee", (17.8, -17, 73), (.1, -1, .15), 11.5, 13, 6, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    m.dish("badge", (0, -27, 190), (0, -.96, .28), 9.5, 9.5, 3, on("spine_04"), n=10, rings=(0, .6, 1), lip=3, skip=True, size=(28, 28))
    key(m, (0, 22, 192), 1.15, long=12)
    m.limb("baton", [(*(C + D * t), r, r, "hand_r") for t, r in ((-17, 4.6), (-12, 3.4), (12, 3.4), (15, 6.4), (18, 4.6), (52, 6.6), (54, 8.2), (76, 8.2))], 8, caps=(1, 2.4), size=(48, 120), fn=4, fr=[0, 4, 7])


def torso_p(q):
    metal(q, *ST, 2)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    over(q, (1 - f) * step(164, 166, z), lambda q: brass(q, 4))
    d, _ = line(np.c_[x, z], [(0, 168), (17, 170), (30, 180)])
    L.trim(q, np.where(f > .5, d, z - 165), 1.6)
    L.trim(q, np.where((f > .5) & (z > 170), x - 27, 99), 1.4)
    for h in (163, 155):
        dot(q, (9, -20, h), 1.8, GOLD[1], stretch=(1, 8, 1))
    rivets(q, x, np.where(f < .5, z - 202, 99), 9, 1.4, GOLD[1])


def head_p(q):
    brass(q, 3)
    head_space(q, 1.1)
    human_face(q, BRASS[1], BRASS[2], TEAL, 1., "#3a2412", r=2.4)
    for a in (6.2,):
        d = np.hypot((np.abs(q.x) - 4.9) / 1.2, q.z - 241.2)
        q.mix(GOLD[1], .8 * step(.7, .3, np.abs(d - 4.4)) * step(-4, -8, q.y))


def hat_p(q):
    metal(q, "#d2a040", "#5e3c18", "#fff0b0", 3)
    over(q, step(.13, .14, q.T) * step(.33, .32, q.T), lambda q: tone(q, "#33466e", "#141c33", "#7f9ccb"))
    for t in (.13, .33):
        L.trim(q, (q.T - t) * 44, .9)
    z = q.z - 264.5
    f, d = step(0, -.3, q.N[:, 1]), np.hypot(q.x, z)
    a = np.arctan2(q.x, z)
    q.mix(INK, .9 * f * step(8.2, 7.4, d + np.sign(np.sin(a * 8)))), q.mix(GOLD[1], f * step(7, 6.4, d + np.sign(np.sin(a * 8)))), q.mix(BRASS[1], f * step(3.8, 3.2, d))


def shoulder_p(q):
    metal(q, "#d2a040", "#5e3c18", "#fff0b0", 7)
    r, a = disc(q)
    L.trim(q, (r - .87) * 24, 1.8)
    g = r + .05 * np.sign(np.sin(a * 10))
    q.mix(INK, .85 * step(.56, .52, g)), q.mix(BRASS[0], step(.49, .46, g)), q.mix(GOLD[1], .9 * step(.05, .02, np.abs(r - .30))), q.mix(INK, step(.14, .11, r))
    rivets(q, a * 15, (r - .72) * 24, 11.8, 1.3, GOLD[1])


PAINT = dict(torso=torso_p, arm=lambda q: (metal(q, *ST, 3), over(q, step(.44, .45, q.T) * step(.56, .55, q.T), lambda q: (q.base("#2c2a30"), q.mix(BRASS[2], step(.25, .4, np.abs(q.T * 34 % 1 - .5))))), over(q, step(.58, .59, q.T), lambda q: brass(q, 5)), [L.trim(q, (q.T - t) * 84, 1.5) for t in (.58, .95)], rivets(q, q.S * 60, (q.T - .66) * 84, 12, 1.4, GOLD[1])), hand=L.glove, thumb=L.metal,
             leg=lambda q: (metal(q, *ST, 4), over(q, step(.56, .57, q.T), lambda q: brass(q, 6)), [L.trim(q, (q.T - t) * 110, 1.6) for t in (.56, .95)]), foot=L.boot, head=head_p, stache=lambda q: metal(q, "#e0b04e", "#6b4319", "#fff2bc", 2), hat=hat_p, brim=lambda q: (metal(q, "#d2a040", "#5e3c18", "#fff0b0", 3), L.trim(q, (q.T - .9) * 16, .9)), ridge=lambda q: metal(q, "#d2a040", "#5e3c18", "#fff0b0", 6),
             collar=lambda q: (brass(q, 5), rivets(q, q.S * 90, (q.T - .6) * 16, 9, 1.5, INK), L.trim(q, (q.T - .1) * 16, 1.)), pauldron=shoulder_p, plate=L.plate, skirt=lambda q: (metal(q, *ST, 5), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), L.trim(q, (q.T - .93) * 54, 1.7), rivets(q, q.S * 190, (q.T - .2) * 54, 16, 1.4, GOLD[1])), belt=lambda q: L.belt(q, 15), buckle=L.plate,
             knee=L.plate, badge=lambda q: (gear_p(q, spokes=8), glow(q, step(.36, .28, disc(q)[0]), TEAL, TEAL_L)), key=key_p, stem=L.metal, baton=lambda q: (tone(q, "#3c3a40", "#141318", "#8a8894", 3), over(q, step(.23, .22, q.T), L.hide), over(q, step(.68, .69, q.T) + step(.24, .25, q.T) * step(.34, .33, q.T), lambda q: brass(q, 5)), L.trim(q, (q.T - .72) * 100, 1.4)))
make_monster("brass_constable", "hero", 210, (2500, 250), shape, PAINT, apart=("hat", "brim", "ridge", "baton"))
