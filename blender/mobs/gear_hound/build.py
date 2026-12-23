"""Gear Hound: a bronze machine wolf with two chimneys, spikes and glowing ribs."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

BZ, BZ_D, BZ_L = "#a87440", "#452a1b", "#f0c281"
TE = "#35d8d8"


def shape(m):
    st = [(64, 79, 9, 10, 11), (54, 81, 15, 14, 16), (40, 82, 16, 14.5, 16), (39, 82, 13, 12, 13), (14, 82, 13.5, 13, 15), (13, 82, 20, 19, 20), (-6, 83, 22, 22, 23), (-30, 84, 23.5, 24, 25), (-48, 85, 21, 21, 23), (-58, 88, 14, 15, 16)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 16, W=hound_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1), fn=6, fr=[0, 2, 4, 7, 9], big=1.35)
    wolf_head(m, r=1.14)
    hound_legs(m)
    m.limb("tail", [(0, 60, 82, 6, 6, "tail_01"), (0, 78, 80, 5, 5, "tail_01"), (0, 98, 73, 4.2, 4.2, "tail_02"), (0, 118, 60, 3.2, 3.2, "tail_03"), (0, 134, 50, 2.2, 2.2, "tail_03"), (0, 148, 52, .3, .3, "tail_03")], 7, up=(0, 0, 1), fn=3, fr=[0, 2, 5], size=(30, 100))
    for y, z, h, t, b in ((-46, 105, 20, -40, "spine_03"), (-34, 107, 27, -24, "spine_03"), (-20, 106, 28, -7, "spine_02"), (-6, 103, 22, 8, "spine_02"), (6, 100, 15, 19, "spine_01")):
        m.horn("spike", [(0, y, z - 3, 4.6), (0, (y * 1.2 + t) / 2.2, z + h * .5, 3.2), (0, t, z + h, .3)], on(b), n=5, mirror=False, size=(18, 36), fr=[0, 2], skip=h < 21)
    for s in (1, -1):
        prof = [(0, 5), (6, 7), (22, 7), (23, 5.6), (46, 5.4), (47, 7), (54, 7)]
        d = unit((.12 * s, .74, .66))
        o = np.array((13.5 * s, 4, 92.))
        m.limb("chimney", [(*(o + d * t), r, r, "spine_01") for t, r in prof], 8, up=(1, 0, 0), fn=4, fr=[0, 3, 6], size=(44, 74))
        m.mouth("bore", o + d * 54, d, 7, 4, "spine_01", n=8, size=(16, 16))


def bronze(q, seed=1):
    metal(q, BZ, BZ_D, BZ_L, seed)


def body_p(q):
    bronze(q)
    y, z = q.y, q.z
    g = step(13.5, 14.5, y) * step(39.5, 38.5, y)                        # the open waist: ribs over blue light
    q.mix("#22282b", g)
    r = np.abs((y + .25 * (z - 82)) / 6.2 % 1 - .5)
    side = step(12, 8, np.abs(z - 80))
    a = g * side * step(.30, .22, r)
    glow(q, a, TE, "#dcffff", .9)
    q.mix("#7d868c", g * step(.36, .42, r))
    for c in (-6, -30):
        edge(q, y - c, 1.0, "#c98f50", "#ffe3ac")
    for c in (12, -57, 41):
        edge(q, y - c, 1.9, "#c98f50", "#ffe3ac")
    edge(q, np.where((y < 12) & (z > 80), q.x, 99), 1.4, "#c98f50", "#ffe3ac")
    edge(q, np.where((y < 12) | (y > 40), np.abs(z - 74 - .1 * y), 99), 1.2, "#c98f50", "#ffe3ac")
    for c in ((21, -18, 96), (12, -36, 104), (20, -52, 92), (12, 50, 93)):
        dot(q, c, 4.2, INK)
        dot(q, c, 3.4, "#8b959b")
        dot(q, c, 1.6, "#2a3034")
    q.mix(BZ_D, .6 * step(68, 60, z))


def head_p(q):
    bronze(q, 2)
    headspace(q, 1.14)
    y, z = q.y, q.z
    eyes(q, (9.6, -88, 110.5), 2.4, TE, "#ffffff", stretch=(1.2, 1.5, .75), glows=1., big=1.7)
    brush(q, [(3, -97, 109), (8, -90, 114.5), (13, -78, 116)], 1.7, BZ_D)
    brush(q, [(3, -97, 111), (8, -90, 117), (12, -78, 119)], .9, "#ffe3ac", .8)
    dot(q, (0, -115, 104), 4.2, INK, stretch=(1, 1, .8))
    q.mix("#2a1c18", .8 * 0 * z)
    for yy in (-99, -103, -107):
        brush(q, [(0, yy, 107), (4, yy + 1, 106), (6.5, yy + 1, 102)], .7, BZ_D, .7)
    edge(q, np.where(np.abs(q.x) < 9, q.x, 99), .8, "#c98f50", "#ffe3ac")
    edge(q, y + 76, 1.2, "#c98f50", "#ffe3ac")
    q.mix(BZ_D, .8 * step(97, 95, z) * step(-90, -94, y))


def leg_p(q):
    bronze(q, 3)
    t = q.T
    j = step(.43, .44, t) * step(.55, .54, t)
    q.mix("#2b3033", j)
    q.mix("#8b959b", j * step(.2, .4, np.abs(t * 40 % 1 - .5)))
    for c in (.42, .56, .95):
        edge(q, (t - c) * 90, 1.4, "#c98f50", "#ffe3ac")
    q.mix(BZ_D, .8 * step(.025, .01, np.abs(np.abs(q.S - .5) - .17)) * step(.6, .62, t) * step(.92, .9, t))
    q.mix("#ffe3ac", .5 * step(.06, .02, np.abs(q.S - .5)) * step(.6, .62, t) * step(.92, .9, t))


def neck_p(q):
    steel(q, "#5f676c", "#24292c", "#aab4b8")
    k = np.abs(q.T * 5 % 1 - .5)
    q.mix(INK, .9 * step(.36, .44, k))
    q.mix(BZ, .85 * step(.30, .26, k) * step(1.3, 0, q.T * 1.5))


def segments(q, n, base=BZ, dark=BZ_D, light=BZ_L):
    metal(q, base, dark, light, 5)
    k = q.T * n % 1
    q.mix(INK, .85 * step(.14, .06, k))
    q.mix(light, .6 * step(.12, .2, k) * step(.42, .3, k))


def maw_p(q):
    q.base("#0f4a55")
    glow(q, .25 + .75 * step(.2, .8, q.T + .3 * (noise(q.P, 5, 3) - .5)), TE, "#eaffff")


PAINT = dict(body=body_p, neck=neck_p, head=head_p, jaw=lambda q: (metal(q, "#b98a5c", BZ_D, "#f6dcb0", 6), q.mix(BZ_D, .7 * step(.5, .9, q.N[:, 2]))), maw=maw_p, ear=lambda q: (bronze(q), q.mix(BZ_D, .8 * step(.18, .1, np.abs(q.S - .5)) * step(.05, .2, q.T))), tooth=lambda q: bone(q, "#dfe8e4", "#7a8a88", "#ffffff"),
             leg=leg_p, hind=leg_p, paw=lambda q: (bronze(q, 7), mace_rings(q, (.4, .62), .02), q.mix(INK, .8 * step(.02, .008, np.abs(np.abs(q.S - .5) - .07)) * step(.6, .7, q.T))), claw=lambda q: bone(q, "#b8b2a4", "#4a4640", "#f4efe2"), bolt=lambda q: bolt_p(q, BZ, BZ_D, BZ_L, TE),
             tail=lambda q: segments(q, 13), spike=lambda q: bone(q, "#a7abaa", "#3c4042", "#eff3f2"), chimney=lambda q: (steel(q, "#6b7378", "#2b3033", "#bfc8cc"), [edge(q, (q.T - t) * 74, 1.4, "#c98f50", "#ffe3ac") for t in (.12, .36, .76)], 0), bore=lambda q: (q.base("#8b959b"), q.mix(INK, step(.40, .37, np.hypot(q.S - .5, q.T - .5))), glow(q, step(.24, .1, np.hypot(q.S - .5, q.T - .5)), "#ff7a1f", "#ffd27a", .8)))
if __name__ == "__main__":
    build("gear_hound", "hound", 260, (3500, 400), shape, PAINT, axis=1)
