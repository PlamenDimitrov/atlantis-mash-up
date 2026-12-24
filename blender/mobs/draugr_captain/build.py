"""Draugr Captain: a tall dead lord with blue skin, long horns, rusty mail and a torn dark cape."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=("#525a63", "#1d2127", "#94a2ac"), skin=DEAD, trim=("#7a848c", "#ccd9e0"), leather=("#4c3a2f", "#1e1512", "#7d6350"), pat="#7a4a30", am=.45, crack=0, eye=LIT)
D = unit((-.62, -.46, -.62))


def shape(m):
    torso(m, 1.1, 1.05, add=1, chest=1.06, n=16)
    arms(m, 1.2, fore=1.16, n=10)
    fists(m, 1.3)
    legs(m, 1.14, low=1.16, n=10)
    feet(m, 1.28)
    human_head(m, 1.06, 14)
    cap(m, 1.06, peak=6, n=14)
    bull_horns(m, [(12, -2, 250, 5.4), (23, -3, 250, 5.2), (32, -5, 258, 4.4), (34, -7, 272, 3.2), (30, -9, 285, 1.8), (26, -10, 292, .3)], n=7)
    beard(m, 1.06, 30, .92)
    roman_shoulders(m, 1.18, c=(35, 3, 206))
    ices(m, [((38, 6, 214), (46, 6, 236), 6.5, "clavicle_l", True, True), ((46, 0, 208), (63, -4, 222), 6, "clavicle_l", True, False), ((40, 15, 208), (50, 25, 224), 5, "clavicle_l", True, False)])
    cape(m, 1.06, 38, 34, n=14)
    skirt(m, [(149, -2, 25.5, 20, 19), (126, -2, 31, 23, 22), (92, -3, 37, 26, 25)], 16, jag=24, fn=6)
    belt(m, 1.06, 1.03)
    m.dish("knee", (17.6, -15, 73), (.1, -1, .15), 9.4, 12, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    sword(m, "hand_r", C, D, (.3, -.9, .35), 104, 8.4, guard=16, hilt=12, r=2.5)


def torso_p(q):
    mail(q, col=L.M), q.mix("#7a4a30", .5 * step(.5, .75, noise(q.P, 10, 8)))
    muscles(q, L.M[1], L.M[2], .5)
    d, _ = line(np.c_[q.x, q.z], [(30, 208), (0, 181), (-28, 152)])
    over(q, step(4., 3.6, d), L.hide), q.mix(INK, .85 * step(.5, .2, np.abs(d - 3.9))), rivets(q, q.z, d, 8, 1.1, L.R[1])
    f = step(.1, -.1, q.N[:, 1])
    over(q, f * step(150, 153, q.z) * step(171, 168, q.z) * step(.55, .7, noise(q.P, 9, 5)), L.skin)


def blade_p(q):
    metal(q, "#7c858c", "#2f353c", "#c8d4da", 4, "#7a4a30", .5)
    s = np.abs(q.S * 2 % 1 - .5)
    q.mix("#d8e6ec", .8 * step(.36, .47, s) * step(.3, .5, noise(q.P, 5, 6))), q.mix("#2a2f35", .8 * step(.07, .03, s))
    q.mix(ICE[2], .6 * step(.62, .8, noise(q.P, 7, 9)))


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, .12, .6), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q, .54, ("#36434f", "#151b22", "#667684")), foot=L.boot, head=lambda q: viking(q, L, LIT, 1., 1.06, lips=DEAD[1], hairs=("#90a9b8", "#3f5b70", "#d5ebf4")), nose=L.metal, cap=lambda q: cap_p(q, L), horn=lambda q: bone(q, "#a89a80", "#3f3428", "#e6dcc0", 7), beard=lambda q: beard_p(q, ("#8fb0c2", "#3d5f76", "#dcf3fb")),
             pauldron=L.bands, plate=L.bands, ice=shard, cape=lambda q: (cloth(q, "#343a48", "#12151c", "#5f6a7e", 8, 5, 1.), torn(q, "#0e1016", .9), q.mix(ICE[0], .5 * step(.6, .8, noise(q.P, 9, 4)) * step(.5, .9, q.T))), skirt=lambda q: (L.hide(q), folds(q, 11, L.H[1], L.H[2], 1.), torn(q, "#15100e", .9)), belt=L.belt, buckle=L.plate, knee=L.plate, blade=blade_p, hilt=L.hilt, guard=L.metal)
make_monster("draugr_captain", "hero", 250, (3500, 400), shape, PAINT, apart=("horn", "ice", "blade", "hilt", "guard"))
