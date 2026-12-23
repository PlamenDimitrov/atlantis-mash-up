"""Labyrinth Scarab: a bronze beetle with crystals growing out of its plates."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

BR, BR_D, BR_L = "#8a5f38", "#45291a", "#d9a566"
SPOTS = [(24, 28, 73), (38, 24, 55), (20, 46, 63), (30, -5, 82), (44, -6, 64), (22, -30, 83), (37, -28, 68), (33, 44, 52)]


def shape(m):
    scarab(m, [((17, -4, 92), (31, 6, 130), 8), ((36, 2, 80), (52, 8, 103), 5.6), ((14, 30, 82), (18, 42, 104), 5), ((30, 34, 70), (43, 44, 88), 4.4), ((20, -28, 86), (27, -31, 106), 4.4), ((0, 14, 91), (0, 22, 108), 4.6),
               ((44, -20, 70), (60, -22, 82), 4)])


def shell_p(q):
    tone(q, "#94663c", "#54331f", "#c98f55", 1, 26, .8)
    q.mix("#56705c", .5 * step(.5, .8, noise(q.P, 20, 3)))
    g = np.abs(noise(q.P, 15, 9) - .5)
    q.mix("#45291a", .6 * step(.025, .008, g) * step(.4, .6, noise(q.P, 18, 10)))
    q.mix("#e9b877", .5 * step(.6, 1, q.N[:, 2]))
    for y in (5.5, -15.5):
        edge(q, q.y - y - 1.5 + 0 * q.x, 1.7, "#c98b4e", "#ffd595")
        q.mix(BR_D, .6 * step(9, 0, q.y - y - 3.4) * (q.y > y + 3))
    top = step(-.15, .1, q.z - 43)
    edge(q, np.where(q.z > 41, q.x, 99), 1.3, "#c98b4e", "#ffd595")
    edge(q, np.where(np.abs(q.x) > 20, q.z - 45, 99), 1.9, "#c98b4e", "#ffd595")
    q.mix("#3a2620", .85 * step(43, 41, q.z))
    q.mix("#7a5840", .7 * step(.3, .42, np.abs(q.y / 9 % 1 - .5)) * step(41, 38, q.z))
    up = q.z > 47
    for c in SPOTS:                                            # crystal eyes set in the plates, drawn from above
        d = np.where(up, np.hypot(np.abs(q.x) - c[0], (q.y - c[1]) / 1.25), 99)
        q.mix(INK, .85 * step(6.2, 5.2, d))
        q.mix("#d89a58", step(5.4, 4.8, d))
        a = step(4.1, 3.5, d)
        q.mix("#2fc4d4", a)
        q.mix("#d6ffff", step(1.8, 1.0, np.where(up, np.hypot(np.abs(q.x) - c[0] + 1, q.y - c[1] - 1), 99)))
        q.G[:] = np.maximum(q.G, .75 * a)


def head_p(q):
    metal(q, BR, BR_D, BR_L, 2)
    edge(q, np.where(q.z > 36, np.abs(q.x) - 7 - (q.y + 60) * .3, 99), 1.1, "#c98b4e", "#ffd595")
    eyes(q, (13.5, -68, 37), 3.2, "#3fd6e4", "#e0ffff", stretch=(1, 1.3, .9), glows=1)
    q.mix("#3a2620", .8 * step(26, 22, q.z))


def limb_p(q):
    metal(q, BR, BR_D, BR_L, 3)
    q.mix(BR_D, .8 * step(.12, .0, q.T))
    edge(q, (q.T - .93) * 40, 1.0, "#c98b4e")


def leg_p(q):
    limb_p(q)
    q.mix(INK, .85 * step(.03, .015, np.abs(q.T - .575)))
    q.mix(BR_D, .7 * step(.6, .9, q.T))
    a = step(1.1, .8, np.hypot((q.S - .5) * 9, (q.T - .3) * 9))
    glow(q, a, "#2fc4d4", k=.7)


PAINT = dict(shell=shell_p, head=head_p, crystal=crystal, leg_a=limb_p, leg_b=leg_p, arm=limb_p, claw=lambda q: (limb_p(q), edge(q, (q.T - .62) * 40, 1.4, "#c98b4e", "#ffd595"), glow(q, step(1.1, .8, np.hypot((q.S - .5) * 7, (q.T - .35) * 7)), "#2fc4d4", k=.7)),
             horn=lambda q: (metal(q, BR, BR_D, BR_L, 5), mace_rings(q, (.12, .28), .02), q.mix("#7fb9c4", step(.5, .85, q.T)), q.mix("#e4fbff", step(.85, 1, q.T))),
             nail=lambda q: bone(q, "#a8744a", "#45291a", "#f0cf9c"), jaw=lambda q: bone(q, "#a8744a", "#45291a", "#f0cf9c"))
build("labyrinth_scarab", "crab", 200, (2000, 250), shape, PAINT, SCARAB_JOINTS, axis=1)
