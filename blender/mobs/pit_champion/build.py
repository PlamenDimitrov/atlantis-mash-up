"""Pit Champion: a huge bare-chested gladiator of grey ash with a brimmed helmet and two short swords."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(skin=("#9a9694", "#474449", "#d8d3cf"), crack=.26)
C = right(HAND)
D = unit((-.62, -.40, .68))


def shape(m):
    torso(m, 1.1, 1.05, BIG, n=16, big=1.4)
    arms(m, 1.5, n=10)
    fists(m, 1.4)
    legs(m, 1.3, n=10, low=1.12)
    feet(m, 1.35)
    helmet(m, 1.08, 14)
    brim(m, 1.05, 248)
    crest(m, 1.08, high=15, thick=4, n=9)
    roman_shoulders(m, 1.28, c=(38, 3, 208), mirror=False, side=-1)
    m.dish("collar", (-26, 0, 219), (.75, -.1, .6), 10, 17, 3, on("clavicle_r"), n=8, rings=(0, 1), lip=2, up=(0, -1, 0), skip=True)
    skirt(m, [(148, -2, 26, 20, 19), (128, -2, 33, 23, 23), (98, -3, 39, 27, 27)], 16, jag=15, fn=6)
    belt(m, 1.12, 1.08, True, 150, 20)
    m.dish("knee", (17.8, -17, 73), (.1, -1, .15), 10, 12.5, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    for s, w in ((1, "hand_l"), (-1, "hand_r")):
        sword(m, w, HAND * (s, 1, 1), D * (-s, 1, 1), (-.2 * s, -.9, -.3), 78, 9, guard=12)


PAINT = dict(torso=lambda q: L.chest(q, None, (-1,)), arm=lambda q: L.arm(q, 0, .62), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q, .58), foot=L.sandal, helm=L.helm, brim=lambda q: (L.metal(q, 5), L.trim(q, (q.T - .9) * 14), rivets(q, q.S * 90, (q.T - .45) * 14, 9, 1.2, L.R[1])), crest=lambda q: L.feathers(q, "#8a5a34", "#38211a", "#d09a5c"),
             pauldron=L.bands, plate=L.bands, collar=L.plate, skirt=lambda q: (cloth(q, "#6e3c30", "#2c1718", "#a2664f", 11, 4, 1.), torn(q, "#1d1214", .8, .8)), belt=lambda q: L.belt(q, 24), buckle=L.plate, knee=L.plate, blade=L.blade, hilt=L.hilt, guard=L.metal)
make_monster("pit_champion", "hero", 260, (3500, 400), shape, PAINT, apart=("crest", "blade", "hilt", "guard"))
