"""Clock Spider: a brass spider on eight legs that carries a big clock face on its back."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

L = Look(metal=BRASS, trim=GOLD, crack=0)
LEGS = [("claw_l_01", "claw_l_02", (24, -36, 60), (50, -76, 88), (62, -104, 0)), ("leg_l_1a", "leg_l_1b", (32, -18, 60), (76, -38, 92), (100, -54, 0)), ("leg_l_2a", "leg_l_2b", (34, 4, 60), (82, 8, 92), (110, 12, 0)), ("leg_l_3a", "leg_l_3b", (28, 24, 60), (66, 56, 90), (88, 84, 0))]
J = dict(body=(0, 10, 70, 40), claw_l_pinch=(56, -90, 44, 18), **{b: (*p, l) for a, c, p, k, f in LEGS for b, p, l in ((a, p, 36), (c, k, 60))})
N = unit((0, -.50, .86))
O = np.array((0, 4, 134.))


def shape(m):
    B = "body"
    m.limb("belly", [(0, y, z, a, b, B, dict(bb=c)) for y, z, a, b, c in ((68, 88, 9, 9, 9), (60, 90, 27, 26, 26), (40, 93, 43, 38, 37), (14, 92, 48, 36, 40), (-10, 88, 40, 24, 33), (-24, 86, 24, 20, 22))], 14, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1), big=1.3, fn=6, fr=[0, 2, 4, 5])
    m.limb("head", [(0, y, z, a, b, B, dict(bb=c)) for y, z, a, b, c in ((-12, 76, 22, 17, 19), (-32, 74, 28, 21, 22), (-50, 68, 24, 19, 18), (-63, 61, 15, 12, 12))], 12, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 2.5), big=1.7, fn=5, fr=[0, 1, 3])
    clock(m, "clock", O, N, 46, on(B), n=20, high=2, lip=24, big=1.9, up=(0, .8, .5), fn=10, back=True)
    m.limb("neck", [(*(O - N * 46), 30, 30, B), (*(O - N * 18), 36, 36, B)], 10, up=(0, 1, 0), size=(90, 24), skip=True)
    m.limb("pin", [(*(O + N * 2), 4.5, 4.5, B), (*(O + N * 7), 3, 3, B)], 7, up=(0, 1, 0), caps=(None, 1), size=(16, 10), skip=True)
    m.horn("fang", [(9, -62, 53, 5), (13, -76, 48, 4.4), (11, -82, 36, 3), (6, -80, 25, .3)], on(B), n=6, size=(26, 34), fr=[0, 1, 3])
    for x, y, d in ((26, 44, (.5, .5, .7)), (0, 56, (0, .7, .7))):
        d = unit(d)
        o = np.array((x, y, 122.)) if x else np.array((0, 56, 118.))
        m.limb("pipe", [(*(o + d * t), r, r, B) for t, r in ((-6, 6), (12, 6), (12.5, 8), (18, 8))], 7, up=(0, 0, 1), mirror=x > 0, caps=(None, -2), size=(40, 26), skip=True)
    m.horn("sting", [(0, 66, 82, 8), (0, 76, 80, 5), (0, 77, 80, 6.4), (0, 90, 76, .4)], on(B), n=7, mirror=False, size=(30, 30), skip=True, up=(0, 0, 1))
    gear(m, "cog", (46, 2, 92), (.95, -.25, .1), 19, on(B), 11, 3, 5, mirror=True, skip=True)
    k = 7
    for a, b, p, q, f in LEGS:
        p, q, f = (np.array(v, float) for v in (p, q, f))
        o = unit((q - p) * (1, 1, 0))
        i = p - o * 8
        m.limb("leg_a", [(*i, 6, 6, a), (*(p + (q - p) * .22), 6.4, 7, a), (*(p + (q - p) * .30), 8, 8.8, a), (*(p + (q - p) * .82), 6.4, 7, a), (*(q + o * 2), 7.6, 8, a)], k, up=(0, 0, 1), mirror=True, size=(46, 60), caps=(None, 2), fn=3, fr=[0, 2, 4])
        m.limb("leg_b", [(*(q + (0, 0, 5)), 6, 6, b), (*(q + (f - q) * .12 + o * 2), 7.4, 8, b), (*(q + (f - q) * .46 + o * 4), 6, 6.6, b), (*(q + (f - q) * .50 + o * 4), 4.4, 4.8, b), (*(q + (f - q) * .56 + o * 4), 6.2, 6.8, b), (*(q + (f - q) * .86 + o * 2), 4.4, 4.8, b), (*f, .6, .6, b)], k, up=o, mirror=True, size=(46, 90), caps=(1, None), fn=3, fr=[0, 4, 6])


def belly_p(q):
    brass(q, 2)
    over(q, step(82, 80, q.z), lambda q: metal(q, *IRON, 3)), L.trim(q, q.z - 82, 1.8)
    for y in (24, 46):
        L.trim(q, np.where(q.z > 82, q.y - y, 99), 1.6), rivets(q, np.arctan2(q.x, q.z - 92) * 40, np.where(q.z > 84, q.y - y - 5, 99), 11, 1.4, GOLD[1])
    L.trim(q, np.where((q.z > 82) & (q.y > 46), q.x, 99), 1.4)


def head_p(q):
    brass(q, 4)
    L.trim(q, np.where(q.z > 60, q.y + 34, 99), 1.5), L.trim(q, np.where((q.z > 74) & (q.y < -34), q.x, 99), 1.1)
    for c, r in (((9.5, -63, 68), 4.6), ((19, -54, 70), 2.6), ((6, -58, 80), 2.2), ((16, -50, 82), 1.9)):
        eyes(q, c, r, TEAL, TEAL_L, stretch=(1, 1.7, 1), glows=1., big=1.45)
    over(q, step(56, 55, q.z), lambda q: metal(q, *IRON, 3))


def leg_a(q):
    brass(q, 5)
    over(q, step(.24, .23, q.T), lambda q: metal(q, *IRON, 3)), [L.trim(q, (q.T - t) * 60, 1.2) for t in (.28, .78)]
    q.mix(BRASS[1], .8 * step(.03, .015, np.abs(np.abs(q.S - .5) - .14)) * step(.32, .36, q.T) * step(.74, .70, q.T)), rivets(q, q.S * 46, (q.T - .92) * 60, 11, 1.6, GOLD[1])


def leg_b(q):
    brass(q, 6)
    k = step(.44, .45, q.T) * step(.56, .55, q.T)
    over(q, k, lambda q: metal(q, *IRON, 3)), [L.trim(q, (q.T - t) * 90, 1.3) for t in (.14, .43, .58)], over(q, step(.84, .85, q.T), lambda q: metal(q, *IRON, 5)), q.mix(IRON[2], .6 * step(.9, 1, q.T))


PAINT = dict(belly=belly_p, head=head_p, clock=lambda q: (clock_p(q, 10, 9), rivets(q, disc(q)[1] * 40, (disc(q)[0] - .91) * 43, 40 * math.tau / 12, 2, GOLD[1])), pin=L.metal, clock_back=lambda q: (brass(q, 3), L.trim(q, (disc(q)[0] - .8) * 43, 1.6)), neck=lambda q: (metal(q, *IRON, 3), q.mix(IRON[1], .7 * step(.3, .45, np.abs(q.S * 16 % 1 - .5)))), fang=lambda q: metal(q, *IRON, 5), pipe=lambda q: (metal(q, *COPPER, 3), q.mix(INK, step(.92, .94, q.T))), sting=lambda q: (metal(q, *IRON, 3), mace_rings(q, (.3, .5), .03)), cog=gear_p, leg_a=leg_a, leg_b=leg_b)
lab.build("clock_spider", "crab", 200, (3500, 400), shape, PAINT, J, axis=2)
