"""Ash Legionary: a Roman soldier of grey ash with a tall square shield and a short sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#77757a", "#2d2b30", "#cfcbcc"), skin=("#8f8a88", "#454247", "#cbc6c2"), trim=("#a8a19a", "#f2ece2"), crack=.3)
C = right(HAND)
D = unit((-.62, -.42, -.62))
N = unit((.40, -.90, .16))


def shape(m):
    torso(m, 1.02, 1.02, add=1.6, chest=1.05)
    arms(m, 1.0, fore=1.1)
    fists(m, 1.15)
    legs(m, 1.0, low=1.12)
    feet(m, 1.1)
    helmet(m, 1.06, 14)
    neck_guard(m, 1.06)
    crest(m, 1.06, high=14, thick=3.4)
    roman_shoulders(m)
    skirt(m, [(150, -2, 23, 18, 17), (132, -2, 28, 20, 20), (102, -3, 33, 24, 23)], 16, fn=6)
    belt(m, .95, .92)
    m.dish("knee", (17.2, -13.4, 72), (.1, -1, .15), 7.4, 9, 3.5, on("calf_l"), n=7, rings=(0, 1), lip=3, mirror=True, skip=True)
    o = HAND + N * 9 + np.array((2, 0, -16))
    x = unit(np.cross((0, 0, 1), N))
    # The shield: a tall square, bent round its long middle.
    a = (-1, -.62, 0, .62, 1) if not m.far else (-1, 0, 1)
    up = np.cross(N, x)
    P = [[tuple(o + x * 32 * k + up * y + N * (13 * (1 - k * k) + b)) for k in a] for y, b in ((60, -1.5), (57, 0), (-57, 0), (-60, -1.5))]
    ST = [[(.5 + .5 * k, t) for k in a] for t in (0, .03, .97, 1)]
    if m.far:
        P, ST = [P[0], P[3]], [ST[0], ST[3]]
    m.island("shield", 74, 130)
    m.grid("shield", P, ST, on("hand_l"), lambda q: N)
    m.island("shield_back", 34, 60)
    m.grid("shield_back", [P[0], P[-1]], [ST[0], ST[-1]], on("hand_l"), lambda q: -N)
    m.dish("boss", o + N * 12, N, 9, 9, 6, on("hand_l"), n=9, rings=(0, .7, 1), lip=2, skip=True)
    sword(m, "hand_r", C, D, (.2, -.9, .3), 66, 7.4, guard=9)


def shield_p(q):
    metal(q, "#6a5a54", "#2c2424", "#a8968a", 8)
    x, y = (q.S - .5) * 66, (q.T - .5) * 120
    for d in (np.abs(x) - 30, np.abs(y) - 57):
        edge(q, d, 2.2, *L.R)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    star = r - (14 + 30 * np.abs(np.cos(a * 2)) ** 14 * (1 + .25 * (np.abs(y) > np.abs(x))))
    q.mix(INK, .85 * step(1.4, .4, star)), q.mix("#aca49c", step(-.2, -1, star)), q.mix("#f0eae0", .6 * step(-1, -5, star) * step(0, 6, x * np.sign(y) + 3))
    for s in (1, -1):                                             # wings beside the star
        for i in range(4):
            d, at = line(np.c_[np.abs(x), y * s], [(6 + i * 4.4, 14 + i * 1.5), (9 + i * 5, 30 + i * 3), (15 + i * 4, 44 - i * 2)])
            w = 1.7 * np.sin(np.pi * np.clip(at, .1, .95))
            q.mix(INK, .7 * step(w + 1, w + .3, d)), q.mix("#b0a89e", step(w + .3, w - .3, d))
    lava(q, np.c_[x, y], 30, 1.2, 6, .3, plain=.3)


PAINT = dict(torso=lambda q: L.cuirass(q), arm=lambda q: L.arm(q), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q), foot=L.sandal, helm=L.galea, guard_h=lambda q: (L.metal(q), L.trim(q, (q.T - .88) * 14)), crest=lambda q: L.feathers(q, "#4a4246", "#1a171b", "#857a7e"), pauldron=L.bands, plate=L.bands, knee=L.plate,
             skirt=lambda q: L.strips(q, 16), belt=L.belt, buckle=L.plate, shield=shield_p, shield_back=lambda q: L.hide(q), boss=L.plate, blade=L.blade, hilt=L.hilt, guard=L.metal)
make_monster("ash_legionary", "hero", 200, (2500, 250), shape, PAINT, apart=("crest", "blade", "hilt", "guard"))
