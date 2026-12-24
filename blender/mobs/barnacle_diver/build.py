"""Barnacle Diver: an old diving suit, brown and gold, with blue coral on one shoulder, two air tanks and a harpoon."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

SU = ("#b98a48", "#573718", "#f0cc88")
L = Look(metal=BRASS, skin=SU, trim=GOLD, leather=BOOT, crack=0)
D = unit((-.60, -.60, -.38))


def shape(m):
    torso(m, 1.22, 1.22, MAN_)
    arms(m, 1.42, fore=1.18)
    fists(m, 1.6)
    legs(m, 1.36, 8, low=1.2)
    feet(m, 1.6)
    human_head(m, .9, 6, nose=False) if False else None
    dive_helm(m, 1.08, 19.5, 243)
    gorget(m, 1.0, 1.05)
    belt(m, 1.12, 1.16, True, 148, 13)
    tank(m, 11, 31, 156, 190, 10, mirror=True, n=9)
    hose(m, [(10, 32, 202), (16, 34, 224), (15, 20, 236), (12, 10, 236)], 2.4, w="spine_05")
    for z in (72,):
        m.dish("knee", (17, -15.6, z), (.1, -1, .1), 8.6, 9, 4, on("calf_l"), n=9, rings=(0, 1), lip=5, mirror=True, skip=True, size=(30, 30))
    coral(m, "coral", (-30, 2, 210), (-.35, .1, 1), 1.15, {"clavicle_r": .8, "upperarm_r": .2}, (-1, 0, .3), r=3.4)
    coral(m, "coral", (-37, -4, 206), (-.9, -.2, .6), .75, {"clavicle_r": .6, "upperarm_r": .4}, (0, -1, .2), skip=True, r=3.4)
    coral(m, "coral", (6, -20, 192), (.2, -.9, .5), .42, "spine_05", (1, 0, 0), skip=True, r=4)
    m.limb("pole", [(*(C + D * t), 2.7, 2.7, "hand_r") for t in (-62, 62)], 6, up=(0, 0, 1), caps=(1, 0), size=(18, 130), fn=3)
    N = unit(np.cross(D, (1, -1, 0)))
    X = unit(np.cross(D, N))
    pts = [(-3, 56), (-13, 60), (-4.6, 72), (-10.4, 80), (0, 112), (10.4, 80), (4.6, 72), (13, 60), (3, 56)]
    m.slab("tip", pts if not m.far else [(-13, 60), (0, 112), (13, 60)], C, X, D, 3, on("hand_r"), mid=(0, 76), size=(40, 70))


suit = lambda q, s=3: (cloth(q, *SU, 5, s, .7), q.mix(SU[1], .6 * step(.62, .72, noise(q.P, 9, s + 5))))
patch = lambda q, z=None: barnacles(q, 15, .09, 8, None, (CO_B[0], CO_B[1], CO_B[2]))


def torso_p(q):
    suit(q), patch(q), q.mix(INK, .8 * step(.8, .3, np.abs(q.x)) * step(195, 190, q.z))


PAINT = dict(torso=torso_p, arm=lambda q: (suit(q, 4), [edge(q, (q.T - t) * 80, 1.5, *BRASS[::2]) for t in (.52, .92)], patch(q)), hand=lambda q: (L.hide(q), fist_lines(q, BOOT[1])), thumb=L.hide, leg=lambda q: (suit(q, 6), [edge(q, (q.T - t) * 100, 1.7, *BOOT[::2]) for t in (.40, .62, .9)], patch(q)), foot=lambda q: (metal(q, *IRON, 5), edge(q, (q.T - .4) * 40, 1.4, *GOLD)), dome=dome_p, win=lambda q: window(q, 3), wins=lambda q: window(q, 2, .5), cap=lambda q: brass(q, 4),
             gorget=lambda q: (metal(q, *BRASS, 3, "#4fa08c", .3), L.trim(q, (q.T - .92) * 40, 1.6), rivets(q, q.S * 150, (q.T - .66) * 40, 12.5, 2., GOLD[1])), belt=L.belt, buckle=L.plate, tank=lambda q: tank_p(q, ("#c4a678", "#5e4a30", "#f6e4bc")), hose=hose_p, knee=lambda q: (window(q, 0, .25)), coral=lambda q: coral_p(q, CO_B), pole=lambda q: (wood(q, "#6b4630", "#2c1a12", "#a9775a"), [L.trim(q, (q.T - t) * 130, 2) for t in (.04, .94)]), tip=lambda q: (steel(q, "#c2ccd4", "#5d6873", "#ffffff"), q.mix("#ffffff", .5 * step(.1, .02, np.abs(q.S - .5)))))
make_monster("barnacle_diver", "hero", 200, (2500, 250), shape, PAINT, apart=("coral", "pole", "tip", "tank"))
