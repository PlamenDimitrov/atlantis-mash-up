"""Ironclad Bosun: a man in closed green-grey plates with spikes on the shoulders, an axe and a round shield."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

AR = ("#7d9d8e", "#2f4840", "#cfe8d8")
CP = ("#b8744a", "#54301e", "#f0b488")
L = Look(metal=AR, skin=TAN, trim=(CP[0], CP[2]), leather=BOOT, crack=0)
R = 1.14


def shape(m):
    torso(m, 1.22, 1.16, MAN_)
    arms(m, 1.32, fore=1.16)
    fists(m, 1.5)
    legs(m, 1.26, 8, low=1.22)
    feet(m, 1.5)
    f = lambda h: FH(h, R)
    m.limb("helm", [(0, y * R, f(h), a * R, b * R, "head", dict(bb=c * R, ridge=g)) for y, h, a, b, c, g in ((-3, 220, 12.4, 14, 12, 1.5), (-3, 230, 14, 16, 14, 3), (-3, 240, 14.6, 16.4, 15, 3), (-3, 249, 14.6, 15.4, 15.6, 2), (-2.6, 259, 11, 11.4, 12.4, 1), (-2.4, 267, 5, 5.4, 6, 0))], 14, plane=(0, 0, 1), caps=(None, 3), big=2., fn=6, fr=[0, 2, 5], size=None)
    m.limb("fin", [(0, y * R, f(z), 1.4, r, "head") for y, z, r in ((-17, 252, 1.6), (-12, 264, 3), (-1, 271, 3.6), (10, 264, 3), (15, 250, 1.6))], 4, up=(0, 0, 1) if False else (0, -.3, 1), size=(20, 50), skip=True)
    gorget(m, .92, 1.02, "gorget", 12, 199)
    shoulder(m, "pauldron", (35, 3, 208), (.62, -.05, .78), 19, 19, 12, 11, 10, big=1.3, fn=5, rings=(0, .6, 1))
    for i, (x, y, z, d) in enumerate(((33, 2, 219, (.25, 0, 1)), (43, -6, 214, (.8, -.5, .6)), (44, 9, 213, (.8, .5, .6)), (31, -12, 212, (.2, -.8, .7)))):
        d = unit(d)
        o = np.array((x, y, z), float)
        m.horn("spike", [(*(o - d * 3), 4.6), (*(o + d * 15), .3)], lambda *_: {"clavicle_l": .5, "upperarm_l": .5}, n=5, size=(20, 24), skip=i > 1 or m.poor and i > 0)
    skirt(m, [(151, -2, 27, 21, 20), (128, -2, 33, 25.4, 25.4), (104, -2.5, 36, 27, 28)], 13, part="tasset", fn=5, fr=[0, 2])
    m.limb("fur", [(0, -26, 146, 9, 1.8, "pelvis"), (0, -29.6, 120, 9, 1.8, {"pelvis": .5, "thigh_l": .25, "thigh_r": .25}), (0, -31, 92, 8, 1.4, {"pelvis": .4, "thigh_l": .3, "thigh_r": .3})], 6, up=(0, -1, 0), caps=(None, 0), size=(30, 50), skip=True, jag=3)
    belt(m, 1.10, 1.12, True, 150, 12)
    m.dish("knee", (17, -14.6, 71), (.1, -1, .1), 9.6, 11, 5, on("calf_l"), n=9, rings=(0, .6, 1), lip=5, mirror=True, skip=True, size=(30, 34))
    axe(m, "hand_r", C, (-.30, -.30, .90), (-.8, -.5, 0), 56, 44, 2.6, 1.45, thick=3)
    round_shield(m, 32, 14, 9)


def plate(q, seed=3):
    metal(q, *AR, seed, "#8a5a3e", .3)


def torso_p(q):
    plate(q)
    L.trim(q, np.where(q.N[:, 1] < .3, q.z - 172 - .25 * np.abs(q.x), 99), 1.4), q.mix(INK, .8 * step(.7, .3, np.abs(q.z - 160))), L.trim(q, np.where((q.z > 173) & (q.N[:, 1] < .2), q.x, 99), 1.1)
    for z in (180, 192):
        rivets(q, q.x, np.where(q.z > 173, q.z - z, 99), 11, 1.5, CP[2])
    d, _ = line(np.c_[np.abs(q.x), q.z], [(0, 178), (28, 212)])
    over(q, step(-.1, .1, q.N[:, 1]) * step(3, 2.6, d), L.hide)


def helm_p(q):
    plate(q, 4)
    head_space(q, R)
    f = step(.2, -.1, q.N[:, 1])
    L.trim(q, np.where(q.z > 246, q.x, 99), 1.4), L.trim(q, np.where(np.abs(q.x) < 15, q.z - 246.4 - .12 * np.abs(q.x), 99), 1.2)
    k = f * step(1.9, 1.5, np.abs(q.z - 241.6 - .10 * np.abs(q.x))) * step(11.6, 11, np.abs(q.x))
    q.mix(INK, f * step(2.9, 2.4, np.abs(q.z - 241.6 - .10 * np.abs(q.x))) * step(12.6, 12, np.abs(q.x))), glow(q, k, GL, None, .9), q.mix("#d4fff6", .8 * f * step(2.4, 1.6, np.hypot((np.abs(q.x) - 5.4) * .8, (q.z - 242.1) * 1.4)))
    q.mix(INK, f * step(.7, .4, np.abs(np.abs(q.x) * .45 % 1 - .5) * 2) * step(234, 233, q.z) * step(224, 225, q.z) * step(9, 8, np.abs(q.x)))


def shield_p(q):
    r, a = disc(q)
    metal(q, *CP, 3, "#4fa08c", .35), L.trim(q, (r - .92) * 32, 2.), edge(q, (r - .52) * 32, 1.4, *AR[::2]), rivets(q, a * 20, (r - .74) * 32, 20 * math.tau / 10, 1.9, AR[2])


PAINT = dict(torso=torso_p, arm=lambda q: (cloth(q, *CHAR, 5, 3, .7), over(q, step(.54, .55, q.T), plate), [L.trim(q, (q.T - t) * 80, 1.7) for t in (.55, .94)], rivets(q, q.S * 44, (q.T - .75) * 80, 11, 1.6, CP[2])), hand=lambda q: (L.hide(q), fist_lines(q, BOOT[1])), thumb=L.hide, leg=lambda q: (plate(q, 5), over(q, step(.40, .39, q.T), lambda q: cloth(q, *CHAR, 5, 4, .9)), [L.trim(q, (q.T - t) * 110, 1.8) for t in (.62, .92)]), foot=lambda q: (plate(q, 6), L.trim(q, (q.T - .38) * 40, 1.3)), helm=helm_p, fin=lambda q: metal(q, *CP, 3), gorget=lambda q: (plate(q, 3), L.trim(q, (q.T - .92) * 40, 1.7)),
             pauldron=lambda q: (plate(q, 7), L.trim(q, (disc(q)[0] - .86) * 18, 1.8), L.trim(q, (disc(q)[0] - .5) * 18, 1.1)), spike=lambda q: (metal(q, *IRON, 3), q.mix("#f2f8f6", .7 * step(.4, 1, q.T))), tasset=lambda q: (plate(q, 8), q.mix(INK, .85 * step(.45, .485, np.abs(q.S * 7 % 1 - .5))), L.trim(q, (q.T - .94) * 48, 1.7), L.trim(q, (q.T - .5) * 48, 1.2)), fur=lambda q: hair(q, ("#a08a70", "#4c3c2c", "#dccab0"), 4, 4, 3), belt=L.belt, buckle=lambda q: metal(q, *CP, 3), knee=lambda q: (plate(q, 3), L.trim(q, (disc(q)[0] - .8) * 10, 1.3)),
             axe=lambda q: (rusty(q, ("#9aa6ac", "#424d55", "#e2ecf0"), .4), q.mix("#f4fafc", .85 * step(.72, .92, q.S)), q.mix(INK, .7 * step(.02, .006, np.abs(q.S - .72)))), pole=lambda q: (wood(q, "#6b4630", "#2c1a12", "#a9775a"), over(q, step(.28, .29, q.T) * step(.52, .51, q.T), lambda q: cord_p(q, 40)), [metal(q, *IRON, 3)] if False else None), shield=shield_p, boss=lambda q: metal(q, *AR, 3))
make_monster("ironclad_bosun", "hero", 220, (2500, 250), shape, PAINT, apart=("axe", "pole", "shield", "boss", "spike", "fin"))
