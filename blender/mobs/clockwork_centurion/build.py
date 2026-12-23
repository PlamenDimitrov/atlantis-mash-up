"""Clockwork Centurion: a golden machine soldier with red crest, tall shield, sword and a cannon on his shoulder."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

GO, GO_D, GO_L = "#bd8a3e", "#583619", "#ffe09a"
RED, RED_D, RED_L = "#a32a26", "#4a1216", "#e0644a"
C = right(HAND)
D = unit((-.72, -.32, -.58))
N = unit((.46, -.87, .18))
G = unit((.34, -.20, .90))                       # the cannon


def shape(m):
    torso(m, 1.12, 1.12, add=1.5, chest=1.1)
    arms(m, 1.14, fore=1.18)
    fists(m, 1.2)
    legs(m, 1.12, low=1.25)
    feet(m, 1.25)
    helmet(m, 1.02, 14)
    crest(m, 1.02, high=20, thick=3.6, n=10)
    m.limb("collar", [(0, 0, 219, 16, 14, None, dict(bb=16)), (0, 1, 210, 24, 16, None, dict(bb=19))], 12, W=torso_w, plane=(0, 0, -1), size=(70, 14), both=True, skip=True)
    shoulder(m, c=(35, 3, 206), d=(.62, -.05, .78), rx=20, ry=20, high=12, n=12, lip=6)
    m.dish("plate", (45, 3, 190), (.86, -.05, .5), 12, 16, 5, on("upperarm_l"), n=8, rings=(0, 1), lip=4, up=(0, -1, 0), mirror=True, skip=True)
    m.dish("knee", (17.8, -15, 74), (.1, -1, .15), 9, 11, 4, on("calf_l"), n=8, rings=(0, 1), lip=4, mirror=True, skip=True)
    skirt(m, [(150, -2, 25, 20, 19), (132, -2, 30, 22, 21), (102, -3, 37, 27, 26)], 18, fn=6)
    m.dish("buckle", (0, -21.5, 148), (0, -1, .05), 9, 8, 3, on("pelvis"), n=8, rings=(0, .6, 1), lip=2, skip=True, big=1.5)
    pts = [(-19, 56), (19, 56), (30, 42), (31, -36), (19, -58), (-19, -58), (-31, -36), (-30, 42)]
    m.dish("shield", HAND + N * 11 + np.array((3, 0, -6)), N, 0, 0, 13, on("hand_l"), corners=pts, rings=(0, .5, .86, 1), lip=2.5, back=True, fn=8, big=1.25)
    m.dish("boss", HAND + N * 23 + np.array((3, 0, -6)), N, 10, 10, 7, on("hand_l"), n=10, rings=(0, .7, 1), lip=2, skip=True)
    sword(m, "hand_r", C, D, (.2, -.9, .3), 100, 9, guard=15)
    # Cannon on the left shoulder, a boiler with an opening on the back.
    o = np.array((24, 20, 190.))
    B = "spine_05"
    prof = [(-16, 8), (-14, 13), (2, 13.5), (3, 11), (28, 10), (29, 13), (36, 13), (37, 11.5), (50, 11), (51, 14.5), (60, 14.5)]
    m.limb("cannon", [(*(o + G * t), r, r, B) for t, r in prof], 10, up=(0, 1, .2), caps=(0, None), fn=5, fr=[1, 6, 10], big=1.15)
    m.mouth("bore", o + G * 60, G, 14.5, 9, B)
    m.limb("boiler", [(0, 19, 148, 17, 6, "spine_02"), (0, 23, 154, 21, 9, "spine_03"), (0, 25, 172, 22, 10, "spine_04"), (0, 22, 192, 17, 8, "spine_05")], 10, up=(0, 1, 0), plane=(0, 0, 1), caps=(1, 2), fn=4, fr=[0, 2, 3], e=.7)
    m.limb("pipe", [(-17, 24, 188, 4.6, 4.6, B), (-20, 25, 212, 4.4, 4.4, B), (-20, 25, 213, 5.8, 5.8, B), (-20, 25, 221, 5.8, 5.8, B)], 7, up=(0, 1, 0), caps=(None, -2), size=(30, 40), skip=True)


def gold(q, seed=1):
    metal(q, GO, GO_D, GO_L, seed)


def torso_p(q):
    gold(q)
    muscles(q, GO_D, "#fff0c0", .95)
    edge(q, np.where(q.N[:, 1] < .2, np.hypot(np.abs(q.x), q.z - 218) - 18, 99), 1.5, "#ecc06a", "#fff6d0")
    edge(q, q.z - 149, 3.4, "#6b4128", "#96643c")
    for x in (12, 0):
        dot(q, (x, -22, 190 if x else 164), 3.6, GO_D, stretch=(1, 3, 1))
        dot(q, (x, -22, 190 if x else 164), 2.6, "#ffe9b0", stretch=(1, 3, 1))


def arm_p(q):
    gold(q, 2)
    q.mix("#8f5b45", step(.36, .37, q.T) * step(.56, .55, q.T))
    q.mix("#4a2a22", .7 * step(.36, .37, q.T) * step(.56, .55, q.T) * step(.3, .42, np.abs(q.T * 30 % 1 - .5)))
    for t in (.36, .57, .95):
        edge(q, (q.T - t) * 80, 1.3, "#ecc06a", "#fff6d0")
    rivets(q, q.S * 60, (q.T - .9) * 80, 12, 1.2, "#fff0c0")


def leg_p(q):
    gold(q, 3)
    q.mix("#5a2a22", step(.46, .45, q.T))
    q.mix(GO_D, .8 * step(.03, .012, np.abs(np.abs(q.S - .5) - .15)) * step(.55, .58, q.T))
    for t in (.47, .95):
        edge(q, (q.T - t) * 110, 1.5, "#ecc06a", "#fff6d0")


def helm_p(q):
    gold(q, 4)
    helm_slits(q, "#ffb53a", .9, trim="#ffe09a")
    brush(q, [(2, -16, 246), (7, -14, 248.5), (13, -6, 246)], 1.2, GO_D)
    edge(q, np.where(q.y > -6, q.z - 219, 99), 1.4, "#ecc06a", "#fff6d0")


def crest_p(q):
    q.base(RED)
    u = np.abs(q.S - .5)
    q.mix(RED_L, .7 * step(.3, .0, u))
    q.mix(RED_D, .75 * step(.22, .42, np.abs(q.T * 24 % 1 - .5)))
    q.mix("#ecc06a", step(.34, .37, u))
    q.mix(INK, step(.03, .01, np.abs(u - .34)))


def plate_p(q):
    gold(q, 7)
    r = np.hypot(q.S - .5, q.T - .5) * 40
    edge(q, r - 17, 1.6, "#ecc06a", "#fff6d0")
    edge(q, r - 9, 1., "#ecc06a", "#fff6d0")
    rivets(q, np.arctan2(q.S - .5, q.T - .5) * 13, r - 13, 8.17, 1., "#fff0c0")


def shield_p(q):
    metal(q, "#7d7468", "#38322e", "#c9bfae", 8)
    x, y = (q.S - .5) * 66, (q.T - .5) * 124
    P = np.c_[np.abs(x), np.abs(y)]
    d, _ = line(P, [(0, 56), (18, 56), (28.5, 40), (28.5, 0)])
    edge(q, d, 3.0, GO, GO_L)
    edge(q, x, 3.2, GO, GO_L)
    edge(q, np.where(np.abs(x) < 28, y, 99), 3.2, GO, GO_L)
    d, _ = line(P, [(4, 6), (26, 40)])
    edge(q, d, 1.4, GO, GO_L)
    rivets(q, np.abs(y) + 5, np.abs(x) - 28.5, 12, 1.3, "#fff6d0")


def cannon_p(q):
    gold(q, 9)
    t = q.T
    for a in (.13, .30, .57, .74):
        edge(q, (t - a) * 100, 1.6, "#ecc06a", "#fff6d0")
    rivets(q, q.S * 70, (t - .48) * 100, 10, 1.3, "#fff0c0")
    q.mix(INK, .8 * step(.05, .0, t))


def bore_p(q):
    r = np.hypot(q.S - .5, q.T - .5) * 2
    gold(q)
    q.mix("#2a100c", step(.80, .76, r))
    glow(q, step(.66, .40, r), "#ff7a1f", "#ffe08a")


def boiler_p(q):
    gold(q, 10)
    b = step(-.1, .1, q.N[:, 1])
    x, z = q.x, q.z - 170
    r = np.maximum(np.abs(x) / 15, np.abs(z) / 11)
    edge(q, np.where(b > .5, (r - 1) * 12, 99), 1.8, "#8a5a28", "#ffe09a")
    k = b * step(.95, .9, r)
    q.mix("#3a1410", k)
    f = np.clip((-z + 8) / 18 + .5 * (noise(q.P * (1, 1, .5), 4, 3) - .5), 0, 1)
    glow(q, k * step(.2, .6, f), "#ff7a1f", "#ffe58f")
    q.mix(INK, .95 * k * step(.22, .3, np.abs(x / 5 % 1 - .5) - .12))
    q.G *= 1 - k * step(.22, .3, np.abs(x / 5 % 1 - .5) - .12)


PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (gold(q, 8), fist_lines(q, GO_D)), thumb=gold, leg=leg_p, foot=lambda q: (gold(q, 9), mace_rings(q, (.35, .5, .65, .8), .014, GO_D)), helm=helm_p, crest=crest_p, collar=gold, pauldron=plate_p, plate=plate_p, knee=plate_p, buckle=plate_p, boss=plate_p,
             skirt=lambda q: (pteruges(q, 14, RED, RED_D, RED_L, None, "#ecc06a"), edge(q, (q.T - .97) * 60, 1.4, "#ecc06a")), shield=shield_p, shield_back=lambda q: leather(q, "#5b3c2a"), cannon=cannon_p, bore=bore_p, boiler=boiler_p,
             pipe=lambda q: (gold(q, 12), mace_rings(q, (.45,), .02), q.mix(INK, step(.93, .96, q.T))), blade=lambda q: (steel(q, "#a3afb6", "#56626b", "#f2f8f9"), q.mix("#ffffff", .8 * step(.2, .05, np.abs(q.S * 2 % 1 - .5))), q.mix("#56626b", .5 * step(.06, .02, np.abs(q.S * 4 % 1 - .5) - .4))),
             hilt=lambda q: (leather(q, "#4b2a22"), q.mix("#ecc06a", step(.3, .27, q.T))), guard=gold)
build("clockwork_centurion", "hero", 250, (3500, 400), shape, PAINT, apart=("blade", "hilt", "guard", "cannon", "bore"))
