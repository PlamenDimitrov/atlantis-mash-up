"""Fjord Reaver: a stocky Viking with a horned helmet, a light fur collar and an ice axe in each hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=STEEL, skin=MAN, trim=("#8c98a2", "#e4eef2"), leather=HIDES, crack=0)
PANTS = ("#4d4a4c", "#201d22", "#7f7a7c")


def shape(m):
    torso(m, 1.08, 1.08, add=1)
    arms(m, 1.3, fore=1.08)
    fists(m, 1.3)
    legs(m, 1.18)
    feet(m, 1.28)
    human_head(m, 1.05, 12)
    cap(m, 1.05)
    bull_horns(m, [(11, -2, 250, 4.8), (20, -3, 251, 4.6), (25, -4, 259, 3.6), (24, -5, 269, 2.2), (21, -6, 276, .3)], far=(0, 5))
    beard(m, 1.05, 34, 1.05)
    fur_collar(m, 1.12, 1.1, 200, 9, fn=5)
    skirt(m, [(149, -2, 25, 19.5, 18.5), (100, -3, 34, 24, 23)], 12, jag=12, fn=5)
    belt(m, 1.03, 1.02)
    cuffs(m, 48, 12)
    bracers(m, 9.5)
    m.dish("knee", (17.5, -14, 73), (.1, -1, .15), 8.5, 10, 5, on("calf_l"), n=7, rings=(0, 1), lip=4, mirror=True, skip=True)
    for s, w in ((1, "hand_l"), (-1, "hand_r")):
        axe(m, w, HAND * (s, 1, 1), np.array((.60 * s, -.66, .30)), (.25 * s, -.1, -1), 34, 20, 2.4, 1.25, thick=3)


def torso_p(q):
    leather(q, *HIDES)
    muscles(q, HIDES[1], HIDES[2], .6)
    f = step(.1, -.1, q.N[:, 1])
    over(q, f * step(18, 17, np.abs(q.x)) * step(192, 190, q.z) * step(156, 158, q.z), lambda q: mail(q))
    for s in (1, -1):
        d, _ = line(np.c_[q.x * s, q.z], [(30, 208), (0, 181), (-28, 152)])
        over(q, step(3.6, 3.2, d), lambda q: tone(q, "#4a3024", "#1f120e", "#7d583f", 4)), q.mix(INK, .85 * step(.5, .2, np.abs(d - 3.5))), rivets(q, q.z, d, 8, 1., "#dfe8ec")
    r = np.hypot(q.x, q.z - 181)
    q.mix(INK, f * step(6.6, 6, r)), over(q, f * step(5.8, 5.4, r), L.metal), q.mix(LIT, f * step(2.8, 2.2, r))


PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, 0, 1.), L.wraps(q, .62)), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1, PANTS), L.wraps(q, .6)), foot=lambda q: (L.hide(q), mace_rings(q, (.4, .65), .014)), head=lambda q: viking(q, L, LIT, .9, 1.05), nose=L.metal, cap=lambda q: cap_p(q, L),
             horn=lambda q: bone(q, "#cdb98f", "#5a4430", "#f8eed0", 5), beard=lambda q: beard_p(q), collar=lambda q: hair(q, PALE, 18, 5, 2), skirt=lambda q: (cloth(q, *HIDES, 9, 4, .9), torn(q, HIDES[1])), belt=L.belt, buckle=L.plate, cuff=lambda q: hair(q, PALE, 10, 3, 1), knee=L.plate, pole=lambda q: pole_p(q, L), axe=ice_axe)
make_monster("fjord_reaver", "hero", 200, (2500, 250), shape, PAINT, apart=("horn", "axe", "pole"))
