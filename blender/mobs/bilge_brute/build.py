"""Bilge Brute: a huge bare-chested sailor with a brown beard and tattoos who swings an anchor on a pole like an axe."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=IRON, skin=("#dba07a", "#7c4835", "#fbd4b0"), trim=GOLD, leather=BOOT, crack=0)
R = 1.18
HB = ("#7a4a2e", "#32190f", "#b9804f")
DE = ("#54709c", "#22304a", "#9cbce4")
FAT = [(z, y, a * (1.08 if z < 176 else 1.), f * (1.22 if 140 < z < 176 else 1.), b) for z, y, a, f, b in BIG]


def shape(m):
    torso(m, 1.24, 1.12, FAT)
    arms(m, 1.62, fore=1.12)
    bracers(m, 18.4, "wrap", 6, 8), bracers(m, 16, "wrap", 14, 8)
    fists(m, 1.8)
    legs(m, 1.36, 8)
    feet(m, 1.5)
    human_head(m, R, 13)
    beard(m, R, 17, 1.06, 9)
    m.limb("tail", [(0, 13 * R, FH(250, R), 4.4, 4.4, "head"), (0, 18 * R, FH(246, R), 5, 5, "head"), (0, 21 * R, FH(232, R), .4, .4, "head")], 6, up=(0, 1, 0), size=(24, 34), skip=True)
    belt(m, 1.26, 1.36, True, 146, 15)
    m.limb("pouch", [(35, -8, 146, 5, 8, "pelvis"), (38, -8, 139, 7, 10, "pelvis"), (38, -8, 122, 6, 9, "pelvis")], 6, up=(0, -1, 0), plane=(0, 0, -1), mirror=True, caps=(1, 1), size=(40, 26), skip=True)
    m.limb("chain", [(x, y, z, 3, 3, w) for x, y, z, w in ((-33, 4, 211, "spine_05"), (-27, -17, 205, "spine_05"), (-8, -29, 188, "spine_04"), (10, -30, 172, "spine_03"), (26, -26, 158, "spine_02"), (36, -10, 150, "spine_01"))], 4, up=(0, -1, .3), size=(16, 120), skip=True)
    p = anchor(m, "hand_r", C, (-.26, -.24, .94), (0, -1, .2), 92, 52, 1.16, bar=False)
    e = p(0, -64)
    m.chain("link", [e + np.array((0, 0, -9 * i)) for i in range(5)], "hand_r", 3.4, size=(16, 60))


def ink_(q, a, b, r, w):
    """One curl of a tattoo at the point (a, b) of the front (x, z)."""
    d, t = np.hypot(q.x - a, q.z - b), np.arctan2(q.x - a, q.z - b)
    return step(w + .4, w - .2, np.abs(d - r * (.35 + .65 * ((t / math.tau) % 1)))) * step(.3, 0, q.N[:, 1])


def torso_p(q):
    L.skin(q), muscles(q, L.K[1], L.K[2], 1.1)
    for a, b, r in ((18, 192, 9), (25, 200, 7), (-19, 194, 8), (-27, 200, 6), (13, 202, 5)):
        q.mix("#2d5570", .85 * ink_(q, a, b, r, 1.1))
    q.mix(L.K[1], .6 * step(1.3, .8, np.hypot(np.abs(q.x) - 15, q.z - 186)) * step(0, -.2, q.N[:, 1])), q.mix(HB[0], .4 * step(8, 2, np.abs(q.x)) * step(170, 190, q.z) * step(204, 196, q.z) * step(.45, .6, noise(q.P, 2, 4)) * step(0, -.2, q.N[:, 1]))


def arm_p(q):
    L.skin(q)
    v = q.T * 100
    k = step(.22, .28, q.T) * step(.44, .40, q.T)
    q.mix("#2d5570", .85 * k * step(1.6, 1., np.abs(v - 31 - 4 * np.sin(q.S * 5 * math.tau)))), q.mix("#2d5570", .85 * k * step(1.4, .8, np.abs(v - 38 - 3 * np.sin(q.S * 5 * math.tau + 2))))


PAINT = dict(torso=torso_p, arm=arm_p, wrap=lambda q: (L.hide(q), rivets(q, q.S * 66, (q.T - .5) * 14, 8.2, 2., BRASS[0])), hand=L.hand, thumb=L.skin, leg=lambda q: (L.skin(q), over(q, step(.64, .63, q.T + .02 * np.sin(q.S * 40)), lambda q: (cloth(q, *DE, 5, 4, 1.), q.mix(DE[2], .7 * step(.64, .67, noise(q.P, 8, 21))))), q.mix(BOOT[0], .9 * step(.03, .02, np.abs(q.T - .60)))), foot=L.skin, head=lambda q: (man_p(q, L, "#efe6da", 0, R, hairs=HB, old=True), pupils(q)), nose=L.skin, beard=lambda q: beard_p(q, HB), tail=lambda q: hair(q, HB, 6, 4, 2),
             belt=L.belt, buckle=L.plate, pouch=L.hide, chain=lambda q: chain_p(q, 14), shank=lambda q: (rusty(q), over(q, step(.44, .43, q.T), lambda q: cord_p(q, 34, ("#8a6a48", "#3a2618", "#c8a878")))), arm_a=lambda q: (rusty(q, seed=6), q.mix(IRON[2], .6 * step(.12, .04, np.abs(q.S - .5)))), fluke=lambda q: (metal(q, *IRON, 5), q.mix("#dfe8ee", .5 * step(.35, .1, q.T))), ring=lambda q: rusty(q), link=lambda q: metal(q, *IRON, 3))
make_monster("bilge_brute", "hero", 220, (2300, 250), shape, PAINT, apart=("shank", "arm_a", "fluke", "ring", "link"), sizes={"head": 1.10, "neck_02": 1., "hand": 1.05, "thigh": (.80, 1.), "calf": (.80, 1.)}, shift={"head": (0, -4, -8)})
