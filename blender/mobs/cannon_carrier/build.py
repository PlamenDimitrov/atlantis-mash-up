"""Cannon Carrier: a broad gunner with a grey beard who carries a whole ship cannon on his left shoulder."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=("#d99672", "#784432", "#f8cba6"), trim=GOLD, leather=BOOT, crack=0)
R = 1.16
HB = ("#8d857c", "#403a38", "#cfc8bc")
CA = ("#6d7a80", "#262e36", "#bccad0")
S5 = "spine_05"
O, D = np.array((41, 2, 233.)), unit((-.02, -.93, .36))
U = unit(np.cross(D, (1, 0, 0)))
FAT = [(z, y, a * (1.06 if z < 176 else 1.), f * (1.16 if 140 < z < 176 else 1.), b) for z, y, a, f, b in BIG]


def shape(m):
    torso(m, 1.16, 1.06, FAT)
    arms(m, 1.46, fore=1.14)
    bracers(m, 20, "roll", 2, 8), bracers(m, 17.5, "wrap", 14, 8)
    fists(m, 1.7)
    legs(m, 1.30, 8, low=1.16)
    boot_tops(m, 1.2)
    feet(m, 1.5)
    human_head(m, R, 14)
    beard(m, R, 22, 1.02, 9)
    m.limb("tail", [(0, 13 * R, FH(250, R), 4.4, 4.4, "head"), (0, 19 * R, FH(243, R), 5, 5, "head"), (0, 21 * R, FH(228, R), 3.6, 3.6, "head"), (0, 21 * R, FH(214, R), .4, .4, "head")], 6, up=(0, 1, 0), size=(24, 44), skip=True)
    collar_up(m, 1.15, 1.05, 220, skip=True)
    skirt(m, [(148, -2, 31, 25, 21), (112, -2, 39, 30, 29), (74, -1, 44, 32, 35)], 15, part="coat", arc=(26, 334), jag=9, fn=6, fr=[0, 2])
    belt(m, 1.20, 1.26, True, 147, 15)
    m.limb("bag", [(x, -10, z, a, b, "pelvis") for x, z, a, b in ((-38, 144, 8, 11), (-42, 136, 11, 13), (-41, 118, 9, 11))], 7, up=(0, -1, 0), plane=(0, 0, -1), caps=(1, 1), size=(50, 30), skip=True)
    for x, y, z in ((-43, -16, 147), (-44, -4, 147), (-38, -10, 151)):
        m.limb("ball", [(x, y, z + t * 5.4, 5.4 * r, 5.4 * r, "pelvis") for t, r in ((-.6, .8), (0, 1), (.7, .7))], 6, plane=(0, 0, 1), caps=(None, 1), size=(24, 14), skip=True)
    lantern(m, (41, -14, 112), .92, "pelvis")
    # The cannon.
    p = lambda t: tuple(O + D * t)
    m.limb("cannon", [(*p(t), r, r, S5) for t, r in ((-68, 5), (-65, 8), (-60, 5), (-56, 14), (-51, 20), (-44, 21), (-43, 19), (-18, 18), (-17, 19.6), (-11, 19.6), (-10, 17.4), (30, 15), (31, 17), (36, 17), (37, 14.6), (62, 14), (72, 19), (77, 19), (78, 13))], 13, up=tuple(U), caps=(2, None), size=(130, 170), big=1.5, fn=6, fr=[3, 5, 15, 17])
    m.mouth("bore", O + D * 78, D, 13, 12, S5, 12, size=(30, 30))
    m.limb("trunnion", [(*(np.array(p(2)) + (x, 0, 0)), 5, 5, S5) for x in (-23, 23)], 7, up=tuple(U), caps=(1, 1), size=(24, 40), skip=True)
    m.limb("grip", [(*(np.array(p(t)) + U * u), 2.4, 3.2, S5) for t, u in ((-4, 15), (-2, 25), (12, 25), (14, 15))], 5, up=(1, 0, 0), size=(16, 40), skip=True)
    m.limb("fuse", [(*(np.array(p(t)) + U * u), 1.8, 1.8, S5) for t, u in ((-48, 18), (-49, 27), (-54, 32))], 5, up=(1, 0, 0), caps=(None, 1), size=(12, 20), skip=True)


def cannon_p(q):
    rusty(q, CA, .35)
    q.mix("#4fae9c", .35 * step(.62, .72, noise(q.P, 10, 14)))
    L_ = 146.
    for t in (.12, .325, .68, .97):
        edge(q, (q.T - t) * L_, 3.4, *GOLD), rivets(q, q.S * 120, (q.T - t) * L_, 12, 1.4, "#fff3c4")
    s = q.S * 2 % 1
    for a, b in ((.17, .25), (.19, .27), (.21, .29)):
        d = np.abs(q.T - a - (b - a) * np.abs(s * 2 - 1)) * L_
        q.mix(INK, .9 * step(2.6, 2.1, d)), q.mix(ROPE[0], step(1.8, 1.4, d)), q.mix(ROPE[2], .7 * step(.6, .2, d))


def torso_p(q):
    coat_t(q, NAVYC, open_=11, strap=1, skin=L.K if hasattr(L, "K") else TAN)
    for s in (1, -1):
        f = np.abs(q.x * s - 21 - .05 * (q.z - 180))
        k = step(4, 3.6, f) * (q.x * s > 0) * step(160, 164, q.z)
        q.mix(INK, step(5, 4.6, f) * (q.x * s > 0) * step(160, 164, q.z)), over(q, k, lambda q: tone(q, *BOOT, 3))


def arm_p(q):
    L.skin(q), barnacles(q, 9, .3, 3, step(.6, .7, q.T))
    over(q, step(.50, .49, q.T), lambda q: cloth(q, *NAVYC, 5, 2, .9))


PAINT = dict(torso=torso_p, arm=arm_p, roll=lambda q: cloth(q, *WHITE_C, 3, 3, .8), wrap=L.hide, hand=L.hand, thumb=L.skin, leg=lambda q: sea_leg(q, TROU), boottop=boot_top, foot=boot_f, head=lambda q: (man_p(q, L, "#efe6da", 0, R, hairs=HB, old=True), pupils(q, "#4a4038")), nose=L.skin, beard=lambda q: beard_p(q, HB), tail=lambda q: hair(q, HB, 4, 4, 5), collar=lambda q: (cloth(q, *NAVYC, 4, 6, .5), L.trim(q, (q.T - .9) * 14, 1.2)), coat=lambda q: coat_low(q, NAVYC), belt=L.belt, buckle=L.plate, bag=L.hide, ball=lambda q: metal(q, *BLACK, 3), lamp=lambda q: lamp_p(q, GL, "#c4fff2"), lamptop=lambda q: brass(q, 3), lampbase=lambda q: brass(q, 3),
             cannon=cannon_p, bore=lambda q: q.base("#141519"), trunnion=lambda q: metal(q, *CA, 3), grip=lambda q: metal(q, *CA, 3), fuse=lambda q: cord_p(q, 6))
make_monster("cannon_carrier", "hero", 270, (3500, 400), shape, PAINT, apart=("cannon", "bore", "trunnion", "grip", "fuse"), sizes={"head": 1.12, "neck_02": 1., "hand": 1.05, "thigh": (.86, 1.), "calf": (.86, 1.)}, shift={"head": (0, -3, -6)})
