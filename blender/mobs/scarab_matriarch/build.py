"""Scarab Matriarch: a huge teal beetle with scythe legs, grey spikes and a glowing abdomen."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

TE, TE_D, TE_L = "#23807f", "#0f3f4a", "#62d3c2"
GR, GR_D, GR_L = "#6b6460", "#332e30", "#b7aea6"
SPOTS = [(9, 30, 0), (25, 34, 0), (14, 44, 0), (30, 22, 0), (10, 17, 0)]


def shape(m):
    sp = [((0, -40, 88), (0, -30, 116), 7), ((0, -10, 97), (0, 4, 128), 8), ((0, 12, 92), (0, 26, 114), 7), ((22, -26, 86), (31, -14, 110), 6.5), ((26, 0, 86), (38, 14, 108), 6.5), ((40, -22, 70), (56, -12, 86), 6),
          ((44, 2, 66), (62, 12, 80), 6), ((40, 24, 62), (54, 38, 74), 5), ((22, 24, 80), (30, 38, 96), 5), ((52, -28, 50), (66, -24, 58), 4.5), ((52, 6, 48), (67, 12, 55), 4.5)]
    scarab(m, sp, scythe=True, mid=.22, n=20, horn=((-68, 40, 8.5), (-86, 38, 8), (-102, 48, 7), (-110, 66, 5), (-104, 88, .3)))
    if not m.far:
        m.horn("crystal", [(9, -92, 40, 3), (14, -102, 50, 2.4), (13, -106, 62, .3)], on("body"), n=5, size=(20, 24))


def shell_p(q):
    tone(q, TE, TE_D, TE_L, 1, 20, .85)
    n = noise(q.P, 9, 4)
    q.mix(TE_L, .5 * step(.58, .75, n))
    q.mix(TE_D, .6 * step(.4, .25, n))
    k = step(6, 7.5, q.y) * step(45, 47, q.z)                       # wing cases: honeycomb of light
    a = np.zeros(len(q.x))
    for c in SPOTS:
        d = np.hypot((np.abs(q.x) - c[0]) / 1., (q.y - c[1]) / 1.5)
        a = np.maximum(a, step(8, 2.5, d) * k)
        q.mix(TE_D, .5 * k * np.exp(-((d - 8) / .9) ** 2))
    glow(q, a * .95, "#3fe0c4", "#d8fff0", .9)
    for y in (5.5, -15.5):
        edge(q, q.y - y - 1.7 - .9 * np.sin(np.abs(q.x) * .35), 1.6, "#8f9a94", "#e4efe8")
        q.mix(TE_D, .75 * step(11, 0, q.y - y - 3.5) * (q.y > y + 3))
    edge(q, np.where(q.z > 41, q.x, 99), 1.1, "#4fb7ae", "#c4fff2")
    edge(q, np.where(np.abs(q.x) > 18, q.z - 45, 99), 1.8, "#8f9a94", "#e4efe8")
    u = step(43, 41, q.z)
    q.mix("#4b3a34", u)
    q.mix("#8a6f5e", .7 * u * step(.3, .42, np.abs(q.y / 11 % 1 - .5)))
    q.G[:] *= 1 - u


def head_p(q):
    tone(q, "#3f4a4c", "#1c2226", "#7fa39e", 2)
    q.mix(TE, step(37, 39, q.z))
    q.mix(TE_L, .6 * step(42, 50, q.z))
    edge(q, np.where(q.z > 34, np.abs(q.x) - 8 - (q.y + 60) * .35, 99), 1.1, "#8f9a94", "#e4efe8")
    eyes(q, (13.5, -68, 38), 3.6, "#ff9d1f", "#fff2b0", stretch=(1, 1.4, .8), glows=1)


def grey(q, seed=3):
    tone(q, GR, GR_D, GR_L, seed, 7, .85)


def leg_p(q):
    grey(q)
    q.mix(TE, step(.06, .1, q.T) * step(.57, .55, q.T))
    q.mix(TE_L, .6 * step(.06, .1, q.T) * step(.57, .55, q.T) * step(.2, .05, np.abs(q.S - .5)))
    q.mix(INK, .85 * step(.03, .015, np.abs(q.T - .575)))


def scythe_p(q):
    tone(q, TE, TE_D, TE_L, 5, 9, .7)
    n = noise(q.P, 6, 14)
    q.mix(TE_L, .5 * step(.55, .75, n))
    d = q.S - (.42 + .3 * q.T)
    q.mix(GR, step(-.02, -.1, d))
    q.mix(GR_L, .8 * step(-.22, -.34, d))
    q.mix("#d8d2c8", step(.80, .97, 1 - q.T) * 0 + .9 * step(.9, 1., 1 - q.T))
    q.mix(TE_D, .6 * step(.02, .005, np.abs(d)))


PAINT = dict(shell=shell_p, head=head_p, crystal=lambda q: (bone(q, "#8f918f", "#33413f", "#e6ebe6"), q.mix("#33413f", .35 * ((np.floor(q.S * 5) % 2) == 1))), leg_a=grey, leg_b=leg_p, arm=lambda q: (grey(q, 6), mace_rings(q, (.35, .68), .02), q.mix(TE, .6 * step(.8, 1, q.T))),
             scythe=scythe_p, horn=lambda q: (tone(q, TE, TE_D, TE_L, 7), q.mix("#9aa5a0", step(.35, .7, q.T)), q.mix("#eef4ee", step(.8, 1, q.T))), jaw=lambda q: bone(q, "#a08d80", "#3a2f2c", "#e9dccb"))
build("scarab_matriarch", "crab", 320, (3500, 400), shape, PAINT, SCARAB_JOINTS, axis=1)
