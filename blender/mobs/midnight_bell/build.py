"""Midnight Bell: a clock tower that walks on four iron legs, with a bronze bell in its open belfry."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

RO = ("#35598f", "#13233f", "#8bb0e0")
L = Look(metal=BRASS, trim=GOLD, crack=0)
B, Y = "body", 4.
LEGS = [("leg_l_1a", "leg_l_1b", (40, -34, 92), (80, -62, 104), (92, -76, 0)), ("leg_l_3a", "leg_l_3b", (40, 42, 92), (78, 70, 102), (90, 86, 0))]
J = dict(body=(0, 10, 92, 40), claw_l_01=(12, -18, 98, 20), claw_l_02=(18, -24, 98, 16), claw_l_pinch=(18, -26, 96, 10), leg_l_2a=(14, 8, 98, 16), leg_l_2b=(22, 10, 98, 14), **{b: (*p, l) for a, c, p, k, f in LEGS for b, p, l in ((a, p, 40), (c, k, 70))})


def box(m, part, rows, n=8, e=.12, caps=(0, 0), **k):
    """A square block round the middle: rows (z, half size)."""
    m.limb(part, [(0, Y, z, a, a, B) for z, a in rows], n, up=(0, -1, 0), plane=(0, 0, 1), caps=caps, e=e, flat=True, **k)


def shape(m):
    box(m, "base", [(78, 26), (84, 40), (110, 44), (111, 49), (118, 49)], big=1.2, size=(260, 66), fn=4, fr=[0, 1, 4])
    for y in (Y - 36, Y + 36):
        m.limb("pillar", [(36, y, z, a, a, B) for z, a in ((117, 8.6), (124, 8.6), (125, 6), (186, 6), (187, 8.6), (194, 8.6))], 6, up=(0, -1, 0), mirror=True, size=(44, 90), fn=4, fr=[2, 3])
    arch = [(-31, 0), (-31, -34), (-27, -20), (-18, -9), (0, 0)]
    for s in (1, -1):
        m.slab("arch", arch, (0, Y + 36 * s, 194), (1, 0, 0), (0, 0, 1), 7, on(B), mirror=True, skip=True, mid=(-23, -8), size=(40, 40))
        m.slab("arch", [(x * s, y) for x, y in arch], (36, Y, 194), (0, 1, 0), (0, 0, 1), 7, on(B), mirror=True, skip=True, mid=(-23 * s, -8), size=(40, 40))
    # The bell.
    m.limb("bell", [(0, Y, z, r, r, B) for z, r in ((194, 2.6), (188, 3), (186, 9), (181, 14), (168, 17), (150, 20.5), (137, 27), (132, 28.6))], 14, up=(0, -1, 0), caps=(None, -10), size=(180, 80), big=1.4, fn=7, fr=[2, 4, 7])
    m.limb("clapper", [(0, Y, 142, 2, 2, B), (0, Y, 130, 3, 3, B), (0, Y, 125, 6, 6, B), (0, Y, 120, 4, 4, B)], 7, caps=(None, 1), size=(24, 24), skip=True)
    # Cornice, clock house, roof.
    box(m, "cornice", [(192, 43), (194, 50), (204, 50), (206, 44)], big=1.1, size=(260, 28), fn=4, fr=[1, 2])
    box(m, "house", [(204, 38), (234, 38)], caps=(None, None), big=1.1, size=(260, 50), skip=True)
    m.limb("roof", [(0, Y, z, a, a, B) for z, a in ((228, 46), (232, 46), (246, 40), (260, 28), (270, 15), (276, 9))], 12, up=(0, -1, 0), plane=(0, 0, 1), caps=(0, None), e=.55, size=(240, 90), big=1.2, fn=6, fr=[0, 2, 3, 5])
    m.horn("spire", [(0, Y, 274, 9), (0, Y, 280, 6), (0, Y, 283, 8.4), (0, Y, 288, 3.6), (0, Y, 312, .3)], on(B), n=8, mirror=False, size=(40, 50), fr=[0, 4])
    for y in (Y - 45, Y + 45):
        m.limb("turret", [(45, y, z, a, a, B) for z, a in ((194, 5), (200, 8), (222, 8))], 6, up=(0, -1, 0), mirror=True, caps=(1, None), size=(44, 34), skip=True)
        m.limb("cone", [(45, y, 221, 10, 10, B), (45, y, 236, 4.6, 4.6, B), (45, y, 254, .3, .3, B)], 6, up=(0, -1, 0), mirror=True, caps=(0, None), size=(50, 34), fn=4, fr=[0, 2])
    N = unit((0, -.88, .47))
    clock(m, "clock", (0, Y - 61, 223), N, 30, on(B), n=18, high=2, lip=26, big=1.9, fn=10)
    clock(m, "clock_b", (0, Y + 58, 223), N * (1, -1, 1), 25, on(B), n=14, high=2, lip=22, big=1.1, skip=True)
    clock(m, "clock_s", (0, Y - 49, 99), (0, -1, .1), 16, on(B), n=14, high=2, lip=6, big=1.4, fn=7)
    # Boiler and gear behind, spouts at the corners.
    m.limb("boiler", [(0, y, z, r, r, B) for y, z, r in ((Y + 44, 104, 17), (Y + 62, 104, 17), (Y + 70, 104, 11))], 10, up=(0, 0, 1), plane=(0, 1, 0), caps=(None, 2), size=(90, 40), fn=5, fr=[0, 2])
    m.limb("pipe", [(x, y, z, 5, 5, B) for x, y, z in ((14, Y + 58, 114), (17, Y + 60, 134), (17, Y + 60, 172), (22, Y + 66, 180))], 6, up=(0, 1, 0), caps=(None, -1), size=(34, 70), fn=3, fr=[0, 2, 3])
    for y in (-1, 1):
        m.horn("spout", [(44, Y + 44 * y, 114, 6), (56, Y + 56 * y, 118, 5), (64, Y + 64 * y, 114, 5.6), (74, Y + 74 * y, 108, .5)], on(B), n=6, size=(30, 36), skip=True)
    for a, b, p, k, f in LEGS:
        p, k, f = (np.array(v, float) for v in (p, k, f))
        o = unit((k - p) * (1, 1, 0))
        m.limb("leg_a", [(*(p - o * 10), 13, 14, a), (*(p + (k - p) * .35), 13, 14, a), (*(p + (k - p) * .4), 10, 11, a), (*(k + o * 2), 13, 13.6, a)], 8, up=(0, 0, 1), mirror=True, caps=(None, 3), size=(76, 60), fn=4, fr=[0, 3])
        g = lambda t, d=0: k + (f - k) * t + o * d
        m.limb("leg_b", [(*(k + (0, 0, 9)), 9, 9, b), (*g(.08, 3), 14, 14, b), (*g(.30, 5), 9, 9.6, b), (*g(.36, 5), 13, 14, b), (*g(.74, 3), 15, 16.6, b), (*g(.78, 3), 10, 11, b), (*g(.90, 3), 12, 13, b), (*g(.93, 5), 18, 21, b), (*g(1, 5), 19, 23, b)], 8, up=o, mirror=True, caps=(2, 0), size=(90, 130), fn=4, fr=[0, 2, 4, 5, 8], big=1.1)
        n = unit((o[1], -o[0], 0)) * (1 if o[1] < 0 else -1)
        gear(m, "cog", k + o * 14, o + (0, 0, .15), 16, on(b), 10, 3, 6, mirror=True, skip=True)


def arches(q, z0, z1, n, col=None, w=.3):
    """Pointed windows painted round a square block (n per side)."""
    u, z = (q.S * 4 * n) % 1 - .5, q.z
    m_ = z0 + (z1 - z0) * .55
    f = lambda g: step(w + g, w + g - .04, np.abs(u) / np.sqrt(np.clip(1 - np.maximum(0, z - m_) / (z1 + g * 14 - m_), 1e-4, 1))) * step(z0 - g * 14, z0 - g * 14 + .6, z) * step(z1 + g * 14, z1 + g * 14 - .6, z)
    q.mix(BRASS[2], f(.09))
    k = f(0)
    q.mix(INK, k)
    if col:
        glow(q, k * step(.03, .05, np.abs(u)), *col)


def base_p(q):
    metal(q, *IRON, 3)
    over(q, step(108, 109, q.z), lambda q: brass(q, 4)), L.trim(q, q.z - 86, 1.8), L.trim(q, q.z - 109, 1.6)
    rivets(q, q.S * 300, q.z - 91, 12.5, 1.6, GOLD[1])
    q.mix(BRASS[0], .9 * step(.445, .46, np.abs((q.S * 4 + .5) % 1 - .5))), q.mix(INK, .8 * step(.012, .005, np.abs(np.abs((q.S * 4 + .5) % 1 - .5) - .445)))


def bell_p(q):
    metal(q, "#b9813c", "#4a2c17", "#ffdf98", 3, "#4f8a7c", .4)
    for t in (.32, .74, .95):
        L.trim(q, (q.T - t) * 80, 1.7)
    w = np.abs(q.T - .53 - .07 * np.sin(q.S * 8 * math.tau))
    glow(q, .9 * step(.022, .010, w), TEAL, TEAL_L), glow(q, .9 * step(.04, .02, np.hypot((q.S * 8 % 1 - .75) * .35, q.T - .56)), TEAL, TEAL_L)
    q.mix("#fff0c0", .6 * step(.04, .015, np.abs(q.S - .43)) * step(.3, .35, q.T))


def leg_b(q):
    metal(q, *IRON, 5)
    k = step(.345, .35, q.T) * step(.735, .73, q.T)
    over(q, k, lambda q: metal(q, "#cf9a42", "#5a3a1a", "#ffeab0", 6)), [L.trim(q, (q.T - t) * 130, 1.8) for t in (.35, .73)]
    q.mix(BRASS[1], .8 * k * step(.03, .015, np.abs(np.abs(q.S - .5) - .16))), L.trim(q, (q.T - .12) * 130, 1.6)
    over(q, step(.92, .93, q.T), lambda q: metal(q, *BLACK, 5)), L.trim(q, (q.T - .97) * 130, 1.4), rivets(q, q.S * 90, (q.T - .69) * 130, 11.2, 1.6, GOLD[1])


PAINT = dict(base=base_p, pillar=lambda q: (brass(q, 3), q.mix(BRASS[1], .7 * step(.25, .42, np.abs(q.S * 6 % 1 - .5)) * step(.16, .18, q.T) * step(.84, .82, q.T)), [L.trim(q, (q.T - t) * 80, 1.3) for t in (.12, .88)]), arch=lambda q: (brass(q, 5), q.mix(BRASS[2], .4 * step(.5, .9, q.T))), bell=bell_p, clapper=lambda q: metal(q, *IRON, 4), cornice=lambda q: (brass(q, 6), [L.trim(q, (q.T - t) * 26, 1.6) for t in (.2, .78)], rivets(q, q.S * 340, (q.T - .5) * 26, 11.33, 1.8, GOLD[1])), house=lambda q: (brass(q, 7), arches(q, 208, 228, 3, (LAMP, LAMP_L))),
             roof=lambda q: (metal(q, *RO, 4), q.mix(RO[1], .7 * step(.32, .46, np.abs(q.T * 9 % 1 - .5))), L.trim(q, (np.abs(q.S * 8 % 1 - .5) - .48) * 34, 1.5), L.trim(q, (q.T - .05) * 90, 1.8), L.trim(q, (q.T - .97) * 90, 1.4)), spire=lambda q: metal(q, "#d2a040", "#5e3c18", "#fff0b0", 4), turret=lambda q: (brass(q, 4), L.trim(q, (q.T - .9) * 30, 1.2), glow(q, step(.10, .08, np.abs(q.S * 2 % 1 - .5)) * step(.4, .42, q.T) * step(.78, .76, q.T), LAMP, LAMP_L)), cone=lambda q: (metal(q, *RO, 4), q.mix(RO[1], .7 * step(.3, .45, np.abs(q.T * 6 % 1 - .5))), L.trim(q, (q.T - .06) * 34, 1.3), q.mix(GOLD[1], step(.86, .9, q.T))),
             clock=lambda q: (clock_p(q, 12, 0), rivets(q, disc(q)[1] * 27, (disc(q)[0] - .91) * 28, 27 * math.tau / 12, 1.4, GOLD[1])), clock_b=lambda q: clock_p(q, 12, 0), clock_s=lambda q: clock_p(q, 11, 55), boiler=lambda q: (metal(q, *COPPER, 4), [L.trim(q, (q.T - t) * 40, 1.6) for t in (.2, .72)], rivets(q, q.S * 100, (q.T - .45) * 40, 11.1, 1.6, COPPER[2]), glow(q, step(.93, .96, q.T), LAMP, LAMP_L)), pipe=lambda q: (metal(q, *COPPER, 3), mace_rings(q, (.25, .75), .03, BRASS[2]), q.mix(INK, step(.97, .98, q.T))), spout=lambda q: (metal(q, *IRON, 6), mace_rings(q, (.35, .6), .03, IRON[1])),
             leg_a=lambda q: (metal(q, *IRON, 4), over(q, step(.72, .74, q.T), lambda q: brass(q, 5)), L.trim(q, (q.T - .42) * 60, 1.6), L.trim(q, (q.T - .73) * 60, 1.5), rivets(q, q.S * 76, (q.T - .28) * 60, 12.6, 1.8, IRON[2])), leg_b=leg_b, cog=gear_p)
lab.build("midnight_bell", "crab", 444, (5000, 600), shape, PAINT, J, axis=2)
