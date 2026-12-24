"""Hearth Guard: the Jarl's guard in full iron with a winged helmet, a white fur cape, a tower shield and an axe."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=("#5b6673", "#20262f", "#b2c0cb"), skin=("#4a4f5a", "#1f232b", "#7c8593"), trim=("#8fa2b0", "#eaf6fb"), leather=HIDES, crack=0, eye=LIT)


def shape(m):
    torso(m, 1.12, 1.08, add=1.6, chest=1.08, n=16)
    arms(m, 1.22, fore=1.18, n=10)
    fists(m, 1.3)
    legs(m, 1.18, low=1.2, n=10)
    feet(m, 1.32)
    helmet(m, 1.08, 16)
    for i, (l, a) in enumerate(((34, 74), (30, 58), (24, 42))):               # wings on the helmet
        d = unit((.16, math.cos(rad(a)) * .9, math.sin(rad(a))))
        m.slab("wing", feather_pts(l, 1.) if not m.far else [(-6, 0), (-9, l * .6), (0, l), (8, l * .6), (6, 0)], (14.4 + .5 * i, -3 + 2.4 * i, 244 - 1.4 * i), np.cross(d, (1, 0, 0)), d, 1.5, on("head"), mirror=True, skip=i > 0, size=(16, 44))
    m.dish("disc", (14.6, -3, 243), (1, -.1, .05), 6, 6, 3, on("head"), n=8, rings=(0, 1), lip=2, mirror=True, skip=True, size=(16, 16))
    roman_shoulders(m, 1.28, c=(36, 3, 206))
    cape(m, 1.08, 40, 26, n=14)
    fur_collar(m, 1.2, 1.16, 200, 11, 14)
    skirt(m, [(150, -2, 26, 21, 19.5), (128, -2, 32, 23.5, 22.5), (96, -3, 38, 27, 26)], 18, jag=6, fn=6)
    belt(m, 1.08, 1.07, True, 149, 15)
    m.dish("knee", (17.8, -16, 73), (.1, -1, .15), 10, 12.5, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    pts = [(0, 64), (17, 60), (28, 48), (30, 0), (28, -48), (17, -60), (0, -64), (-17, -60), (-28, -48), (-30, 0), (-28, 48), (-17, 60)]
    N = unit((.34, -.92, .16))
    m.dish("shield", HAND + N * 11 + np.array((5, 0, -8)), N, 0, 0, 9, on("hand_l"), corners=pts if not m.far else [(0, 64), (28, 48), (28, -48), (0, -64), (-28, -48), (-28, 48)], rings=(0, .6, 1), lip=3, back=True, fn=6, big=1.25)
    m.dish("boss", HAND + N * 18 + np.array((5, 0, -8)), N, 10, 10, 6, on("hand_l"), n=9, rings=(0, .7, 1), lip=2, skip=True, size=(24, 24))
    axe(m, "hand_r", C, (-.56, -.62, .42), (-.3, -.1, -1), 50, 30, 2.8, 1.6, thick=3)


def torso_p(q):
    L.cuirass(q, 0)
    f = step(.1, -.1, q.N[:, 1])
    d, _ = line(np.c_[np.abs(q.x), q.z], [(0, 160), (10, 170), (0, 180), (0, 160)])
    L.trim(q, np.where(f > .5, d, 99), 1.2)
    runes(q, np.c_[q.x, q.z], ((0, 191, 13, 3),), 1., f)


def shield_p(q):
    x, y = (q.S - .5) * 64, (.5 - q.T) * 136
    tone(q, "#7a5236", "#37211a", "#ab7c54", 6, 10, .5)
    g = noise(np.c_[x, y * .15, 0 * x], 1.7, 5)
    q.mix("#37211a", .6 * step(.58, .74, g)), q.mix(INK, .9 * step(.8, .3, np.abs((x / 10 + .5) % 1 - .5) * 10))
    d, _ = line(np.c_[np.abs(x), np.abs(y)], [(0, 64), (17, 60), (28, 48), (30, 0)])
    band = step(5.6, 5.2, np.abs(x))
    over(q, np.maximum(step(5.6, 5.2, d), band), L.metal)
    q.mix(INK, .9 * np.maximum(step(.7, .2, np.abs(d - 5.6)) * step(5, 6, np.abs(x)), step(.7, .2, np.abs(np.abs(x) - 5.6)) * step(4, 6, d)))
    rivets(q, y, np.where(np.abs(x) > 20, d - 2.8, 99), 9, 1.1, L.R[1])
    runes(q, np.c_[x, y], ((0, 48, 13, 0), (0, 31, 13, 6), (0, -28, 13, 2), (0, -46, 13, 1)), 1.1)
    k = step(1.4, .9, np.abs(np.abs(x) - 17)) * step(48, 44, np.abs(y))
    glow(q, .8 * k * step(.35, .3, np.abs(y / 13 % 1 - .5)), LIT, None)


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, .34, .58), hand=L.glove, thumb=L.metal, leg=lambda q: L.leg(q, .52, ("#4a3a34", "#1e1614", "#7b655b")), foot=L.boot, helm=L.helm, wing=lambda q: feather(q, ("#a9b7c2", "#4c5b69", "#f2f8fb")), disc=L.plate, pauldron=L.bands, plate=L.bands, cape=lambda q: hair(q, WHITE, 18, 5, 6), collar=lambda q: hair(q, WHITE, 18, 7, 2), skirt=lambda q: L.strips(q, 16),
             belt=lambda q: L.belt(q, 18), buckle=L.plate, knee=L.plate, shield=shield_p, shield_back=lambda q: wood(q), boss=lambda q: (L.plate(q, 24), glow(q, step(.15, .1, np.hypot(q.S - .5, q.T - .5)), LIT, LIT_L)), pole=lambda q: pole_p(q, L, (.26, .5)), axe=lambda q: axe_p(q, L, 4))
make_monster("hearth_guard", "hero", 250, (3500, 400), shape, PAINT, apart=("wing", "axe", "pole"))
