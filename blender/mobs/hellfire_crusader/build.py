"""Hellfire Crusader: a knight in black armour with orange horns, a burning sword and a tattered cape that smoulders."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#3d3a42", "#141217", "#8a858f"), skin=COAL, trim=("#a5713a", "#f2c67e"), crack=.2)
C = right(HAND)
D = unit((-.74, -.34, -.54))
N = unit((.46, -.87, .18))


def shape(m):
    torso(m, 1.05, 1.05, add=1.4, chest=1.07)
    arms(m, 1.08, fore=1.18)
    fists(m, 1.18)
    legs(m, 1.06, low=1.22)
    feet(m, 1.2)
    helmet(m, 1.08, 14)
    m.horn("horn", curve([(10, -3, 250, 4.8), (18, -4, 255, 4.4), (21, -5, 266, 3.2), (17, -6, 278, .3)], 6), on("head"), n=6, size=(26, 44), fr=[0, 2, 5])
    roman_shoulders(m, 1.05)
    m.horn("spike", [(38, 2, 210, 4.4), (47, 1, 219, 3), (54, 1, 231, .3)], on("clavicle_l"), n=5, size=(18, 24), skip=True)
    skirt(m, [(150, -2, 24, 19, 18), (130, -2, 29, 21, 20.5), (102, -3, 34, 24, 23)], 12, fn=4 if m.far else 6, jag=8)
    if not m.far:
        m.limb("tabard", [(0, -21, 146, 8, .8, None), (0, -25, 114, 9.6, .8, None), (0, -28, 76, 9.6, .8, None)], 6, W=skirt_w, plane=(0, 0, -1), size=(26, 70), jag=16)
    belt(m, 1, .98)
    m.dish("knee", (17.6, -14.4, 73), (.1, -1, .15), 8.4, 10.5, 4, on("calf_l"), n=7, rings=(0, 1), lip=4, mirror=True, skip=True)
    m.limb("cape", [(0, 6, 214, 22, 11, None), (0, 9, 204, 31, 16, None), (0, 15, 172, 34, 19, None), (0, 24, 118, 41, 24, None), (0, 34, 60, 50, 28, None)], 11, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-84, 84), both=True, jag=28, size=(110, 120), fn=4, fr=[0, 2, 4])
    pts = [(0, 52), (13, 42), (30, 44), (30, 6), (20, -32), (0, -62), (-20, -32), (-30, 6), (-30, 44), (-13, 42)]
    if m.far:
        pts = [(0, 52), (30, 44), (24, -24), (0, -62), (-24, -24), (-30, 44)]
    m.dish("shield", HAND + N * 10 + np.array((3, 0, -2)), N, 0, 0, 10, on("hand_l"), corners=pts, rings=(0, .55, .88, 1), lip=2.5, back=not m.far, fn=6, big=1.25)
    sword(m, "hand_r", C, D, (.2, -.9, .3), 100, 9, guard=15)


def torso_p(q):
    L.cuirass(q, .0)
    P = np.c_[np.abs(q.x), q.z]
    f = step(.1, -.1, q.N[:, 1])
    seam(q, P, [(1, 180), (12, 187), (25, 182)], 1.5, f)
    seam(q, P, [(0, 172), (8, 166), (13, 155)], 1.2, f)


def shield_p(q):
    L.metal(q, 8)
    x, y = (q.S - .5) * 64, (.5 - q.T) * 121 - 5
    P = np.c_[np.abs(x), y]
    d, _ = line(P, [(0, 52), (13, 42), (29, 43), (29, 6), (20, -30), (0, -58)])
    L.trim(q, d, 2.4)
    L.trim(q, np.where(np.abs(y - 8) > 11, x, 99), 1.8)
    r = np.hypot(x, y - 8)
    a = np.arctan2(y - 8, x)
    k = step(1, -1, r - (6 + 8 * np.abs(np.cos(a * 2)) ** 3))
    glow(q, k, HOT, HOT_L)
    lava(q, np.c_[x, y], 22, 1., 6, .3, plain=0)


def cape_p(q):
    cloth(q, "#2f2a30", "#121015", "#5f5660", 8, 5, .9)
    t = q.T + .16 * (noise(q.P, 9, 77) - .5)
    q.mix("#7a2414", step(.58, .8, t)), glow(q, .85 * step(.76, .95, t), HOT, HOT_L)
    f = step(.2, .5, q.N[:, 1])
    r = np.maximum(np.abs(q.x) * 1.1 + np.abs(q.z - 168) * .7 - 9, 0)
    glow(q, f * step(1.4, .4, r), HOT, HOT_L)


PAINT = dict(torso=torso_p, arm=lambda q: (L.metal(q, 2), mace_rings(q, (.36, .44, .52), .012), L.trim(q, (q.T - .6) * 80), L.trim(q, (q.T - .95) * 80), lava(q, along(q), 20, .9, 8, .3, plain=0)), hand=L.glove, thumb=L.metal, leg=lambda q: (L.leg(q, .5, COAL), lava(q, along(q, 55, 120), 24, 1., 3, .28, plain=0, k=step(.55, .6, q.T))), foot=L.boot,
             helm=L.helm, horn=lambda q: (bone(q, "#ff8a2a", "#7a2a14", "#ffe08a"), glow(q, step(.15, .6, q.T), "#ff9430", HOT_L, .9)), spike=lambda q: (bone(q, "#ff8a2a", "#7a2a14", "#ffe08a"), glow(q, step(.3, .8, q.T), "#ff9430", HOT_L, .9)), pauldron=L.plate, plate=L.plate, knee=L.plate, belt=L.belt, buckle=lambda q: (L.plate(q), glow(q, step(.16, .1, np.hypot(q.S - .5, q.T - .5)), HOT, HOT_L)),
             skirt=lambda q: L.strips(q, 12, ("#37333a", "#141217", "#77717c"), False), tabard=lambda q: (cloth(q, "#7d2a1e", "#3a1214", "#b8543c", 3, 6, .8), glow(q, .8 * step(.8, 1, q.T), HOT, None)), cape=cape_p, shield=shield_p, shield_back=lambda q: L.hide(q), blade=hot_iron, hilt=L.hilt, guard=lambda q: L.plate(q))
make_monster("hellfire_crusader", "hero", 210, (2500, 250), shape, PAINT, apart=("horn", "blade", "hilt", "guard"))
