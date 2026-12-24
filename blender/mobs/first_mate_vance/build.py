"""First Mate Vance: an officer with a long dark red cape, a golden left arm and a glowing sabre."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=TAN, trim=GOLD, leather=BOOT, crack=0)
R = 1.15
HB = ("#6a5a52", "#2a201e", "#a8958a")
CO = ("#465484", "#1a2140", "#98a8dc")
CP = ("#a3283c", "#400d1c", "#ea6a72")
GO = ("#e8b03a", "#6e4614", "#fff0a8")
D = unit((-.58, -.56, -.46))


def shape(m):
    torso(m, 1.08, 1.04, MAN_)
    arms(m, 1.10, side="r"), arms(m, 1.42, part="gold", side="l", fore=1.2)
    fists(m, 1.34, side="r"), fists(m, 1.6, part="goldh", side="l")
    legs(m, 1.10, 9, low=1.16)
    boot_tops(m, 1.04)
    feet(m, 1.3)
    human_head(m, R, 14)
    tri(m, R, 249, 1.1, 1.3)
    long_hair(m, R, 226, jag=4)
    collar_up(m, 1.15, 1.12, 226)
    # One epaulet, one big golden shoulder with a tooth of light.
    shoulder(m, "epaulet", c=(36, 3, 207), d=(.50, -.05, .87), rx=20, ry=19, high=7, n=12, lip=14, rings=(0, .72, 1), fn=4, mirror=False, side=-1)
    shoulder(m, "pauldron", (39, 3, 210), (.55, -.05, .83), 23, 22, 14, 12, 12, big=1.6, fn=6, rings=(0, .6, 1), mirror=False)
    W = lambda *_: {"clavicle_l": .5, "upperarm_l": .5}
    for a, b, r in (((41, 3, 218), (52, 6, 254), 7), ((49, -5, 214), (66, -10, 236), 5), ((44, 12, 214), (58, 20, 238), 5)):
        m.crystal("light", a, b, r, W, 5, skip=r < 6)
    m.limb("lame", [(48, 1.8, 186, 17, 17, "upperarm_l"), (53, 0, 172, 15.4, 15.8, "upperarm_l")], 9, up=(0, -1, .2), caps=(-2, -2), size=(60, 24), skip=True)
    cape(m, 1.0, 26, 20, n=13)
    skirt(m, [(151, -2, 24, 18, 18), (112, -2, 34, 25, 24), (64, -2, 41, 28, 28)], 14, part="coat", arc=(26, 334), jag=4, fn=6, fr=[0, 2])
    belt(m, 1.0, 1.0, True, 150, 14)
    m.limb("sashe", [(-10, -21, 146, 5, 2, "pelvis"), (-15, -26, 124, 6, 1.8, {"pelvis": .5, "thigh_r": .5}), (-17, -27, 104, 5, 1.2, {"pelvis": .3, "thigh_r": .7})], 5, up=(0, -1, 0), caps=(None, 0), size=(18, 44), skip=True)
    sabre(m, "hand_r", C, D, 126, 9)


def torso_p(q):
    coat_t(q, CO, vest=("#c0a268", "#5c4526", "#f0dca4"))


def gold_p(q):
    metal(q, *GO, 4)
    for t in (.42, .55, .72, .94):
        edge(q, (q.T - t) * 90, 1.8, "#fff0a8", "#ffffff")
    d = np.abs(q.T - .635 - .05 * np.sin(q.S * 4 * math.tau)) * 90
    q.mix(INK, .8 * step(1.6, 1.2, d)), glow(q, step(1.1, .7, d), GL, None, .8)
    a = np.hypot((q.S * 3 % 1 - .5) * 18, (q.T - .83) * 90)
    q.mix(INK, step(4.6, 4.1, a)), q.mix(GO[2], step(3.8, 3.4, a)), glow(q, step(2.6, 2.1, a), GL, None, .9)


def head_p(q):
    man_p(q, L, "#efe6da", 0, R, hairs=HB, lips="#9a4a44", old=True), pupils(q, "#33241e")


def blade_p(q):
    q.base("#2fd0c0"), q.mix("#9ffff0", .8 * step(.35, .8, q.S)), q.mix("#148a90", .8 * step(.03, .015, np.abs(q.S - .36))), q.mix("#148a90", .6 * step(.12, .02, q.S))
    q.G[:] = .55 + .3 * step(.4, .9, q.S)


PAINT = dict(torso=torso_p, arm=lambda q: coat_arm(q, CO, CO), gold=gold_p, hand=lambda q: (L.hide(q), fist_lines(q, BOOT[1])), goldh=lambda q: (metal(q, *GO, 5), fist_lines(q, GO[1])), thumb=lambda q: metal(q, *GO, 5), leg=lambda q: sea_leg(q, CHAR, patch=False), boottop=boot_top, foot=boot_f, head=head_p, nose=L.skin, hat=lambda q: hat_c(q, CO), brim=lambda q: hat_b(q, CO, shells=False), hair=lambda q: hair(q, HB, 13, 4, 1, .8), collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 16, 1.6)), epaulet=epaulet_p,
             pauldron=lambda q: (metal(q, *GO, 6), L.trim(q, (disc(q)[0] - .84) * 22, 2.), L.trim(q, (disc(q)[0] - .5) * 22, 1.3), rivets(q, disc(q)[1] * 16, (disc(q)[0] - .67) * 22, 16 * math.tau / 8, 2., "#fff3c4")), light=lambda q: crystal(q, "#2fd0c0", "#128088", "#c8fff4", .8), lame=lambda q: (metal(q, *GO, 4), L.trim(q, (q.T - .85) * 20, 1.4)), cape=lambda q: (cloth(q, *CP, 11, 5, 1.), torn(q, CP[1], .6, .85), L.trim(q, (q.T - .13) * 190, 1.6)), coat=lambda q: coat_hem(q, CO, w=2.), belt=lambda q: (cloth(q, *CP, 3, 4, .6), L.trim(q, (np.abs(q.T - .5) - .42) * 16, 1.)), buckle=L.plate, sashe=lambda q: cloth(q, *CP, 2, 4, .9), blade=blade_p, hilt=L.hide, guard=lambda q: metal(q, *GO, 3))
make_monster("first_mate_vance", "hero", 250, (3500, 400), shape, PAINT, apart=("hat", "brim", "light", "blade", "hilt", "guard"))
