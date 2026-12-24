"""Lantern Ghost: a paper lantern with one huge eye, a big mouth and a long red tongue. It floats over a ghost fire. Own skeleton."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

PA = ("#eab35e", "#9a5426", "#ffe2a0")
L = Look(metal=BRASS, trim=GOLD, crack=0)
BONES = [("body", None, (0, 0, 118), (0, 0, 172)), ("jaw", "body", (0, 42, 114), (0, -6, 104)), ("tongue_01", "jaw", (0, -14, 101), (0, -48, 97)), ("tongue_02", "tongue_01", (0, -48, 97), (3, -69, 76)), ("tongue_03", "tongue_02", (3, -69, 76), (12, -80, 48)), ("flame", "body", (0, 0, 66), (0, 0, 32))]
R = lambda z: float(np.interp(z, (70, 80, 92, 108, 125, 142, 156, 166, 174), (31, 41, 48, 51.5, 52, 50, 45, 38, 31)))


def smile(a):
    """How far the mouth is open at this angle (0 = front)."""
    return max(0., 1 - (abs(a) / rad(82)) ** 2.2)


def shape(m):
    n = 10 if m.far else 22
    A = np.linspace(-math.pi, math.pi, n + 1)
    top = lambda a: 112 + 15 * smile(a) + 5 * (abs(a) / rad(82)) ** 2 * smile(a)
    low = lambda a: 112 - 23 * smile(a)
    ring = lambda f, k=1., dz=0: [(math.sin(a) * R(f(a)) * k, -math.cos(a) * R(f(a)) * k, f(a) + dz) for a in A]
    S_ = lambda t: [(j / n, t) for j in range(n + 1)]
    out = lambda q: (q[0], q[1], (q[2] - 120) * .6)
    ts = (0, .5, 1) if m.far else (0, .22, .45, .7, .88, 1)
    m.island("paper", 260, 90)
    m.grid("paper", [ring(lambda a: 174 + (top(a) - 174) * t) for t in ts], [S_(t) for t in ts], on("body"), out)
    m.island("paper_l", 260, 60)
    m.grid("paper_l", [ring(lambda a: low(a) + (70 - low(a)) * t) for t in ts[::2] + ((1,) if not m.far else ())], [S_(t) for t in ts[::2] + ((1,) if not m.far else ())], on("jaw"), out)
    m.island("maw", 120, 60)
    m.grid("maw", [ring(top), ring(top, .6, 6), [(0, 4, 128)] * (n + 1)], [S_(t) for t in (0, .5, 1)], on("body"), lambda q: (0, 0, -1))
    m.island("fire", 120, 60)
    m.grid("fire", [ring(low), ring(low, .62, -6), [(0, 4, 88)] * (n + 1)], [S_(t) for t in (0, .5, 1)], on("jaw"), lambda q: (0, 0, 1))
    for z0, z1, w, p in ((172, 183, "body", "ring_t"), (72, 60, "jaw", "ring_b")):
        m.limb(p, [(0, 0, z, r, r, w) for z, r in ((z0, 31), (z0 + (z1 - z0) * .2, 34), (z1, 34), (z1, 29))], 14, up=(0, -1, 0), plane=(0, 0, 1 if z1 > z0 else -1), size=(170, 26), fn=6, fr=[1, 3])
    m.limb("ring_i", [(0, 0, 60, 29, 29, "jaw"), (0, 0, 66, 0, 0, "jaw")], 14, up=(0, -1, 0), plane=(0, 0, 1), size=(40, 20), skip=True)
    m.mouth("top", (0, 0, 183), (0, 0, 1), 29.5, 9, "body", n=14, size=(60, 60), up=(0, 1, 0))
    m.mouth("under", (0, 0, 60), (0, 0, -1), 29.5, 8, "jaw", n=14, size=(30, 30), up=(0, 1, 0))
    m.limb("handle", [(x, 0, z, 2.2, 2.2, "body") for x, z in ((-34, 178), (-35, 188), (-22, 197), (-5, 199), (5, 199), (22, 197), (35, 188), (34, 178))], 5, up=(0, -1, 0), size=(16, 110), fn=3, fr=[0, 2, 5, 7])
    circle(m, "handle", (0, 0, 204.6), (0, 1, 0), 5, 1.5, "body", 8, 4, skip=True)
    # Eye with heavy lids.
    N = unit((0, -1, .12))
    m.dish("eye", (0, -50.5, 147), N, 20, 17, 9, on("body"), n=16, rings=(0, .6, 1), lip=5, big=1.8, fn=8, size=(60, 52))
    if not m.far:
        for u, l in ((8, 9), (24, 11), (42, 9), (60, 7)):
            a = rad(u)
            for f, s, w in ((top, -1, "body"), (low, 1, "jaw")):
                z, l2 = f(a), l * (1 if s < 0 else .82)
                r = R(z) - 2
                m.horn("tooth", [(math.sin(a) * r, -math.cos(a) * r, z - s * 2, 3.8), (math.sin(a) * (r - 1), -math.cos(a) * (r - 1), z + s * l2, .25)], on(w), n=4, size=(14, 14))
    T = [(0, -8, 98, 9, 3, "jaw"), (0, -28, 101, 12, 3.6, {"jaw": .5, "tongue_01": .5}), (0, -48, 98, 12.4, 3.8, {"tongue_01": .7, "tongue_02": .3}), (1, -61, 88, 11.6, 3.8, "tongue_02"), (3, -68, 74, 11, 3.6, {"tongue_02": .5, "tongue_03": .5}), (7, -73, 60, 9.6, 3.2, "tongue_03"), (13, -80, 50, 7.4, 2.8, "tongue_03"), (21, -88, 50, 4, 2, "tongue_03"), (25, -91, 56, .4, .4, "tongue_03")]
    m.limb("tongue", T, 7, up=(0, -.5, 1), size=(50, 130), fn=4, fr=[0, 2, 4, 6, 8], big=1.2)
    gear(m, "cog", (39, 4, 171), (.75, -.3, .6), 11, on("body"), 9, 2.4, 4, back=True, skip=True)
    for x, y, d in ((47, -20, (.2, -.1, -1)), (-47, -18, (-.25, -.1, -1)), (40, 32, (.3, .3, -1))):
        d = unit(d)
        n_ = unit((x, y, 0))
        m.slab("seal", [(-6, 0), (6, 0), (6.4, 26), (0, 22), (-6, 27)], np.array((x, y, 96.)) + n_ * 4, np.cross(d, n_), d, .7, on("jaw"), skip=True, size=(24, 48))
    flame(m, "ghost", [(0, 0, 76, 17), (2, 0, 58, 16), (-3, 0, 46, 10), (3, 0, 38, 5), (0, 0, 30, .3)], "flame", up=(0, -1, 0), thin=.85, n=7, size=(60, 60), fr=[0, 2, 4])
    for x, y in ((14, -6), (-13, 8)):
        flame(m, "ghost", [(x, y, 68, 7), (x * 1.3, y, 54, 5), (x * 1.0, y, 43, .3)], "flame", up=(0, -1, 0), thin=.8, skip=True)


def paper_p(q, n0=9):
    q.base(PA[0])
    h = (q.z - 120) / 55
    q.mix(PA[2], .9 * step(.8, .1, np.abs(h) + .15 * (noise(q.P, 14, 3) - .5))), q.mix(PA[1], .55 * step(.65, 1.05, np.abs(h)))
    v = (q.z - 70) / 9.6
    q.mix(PA[1], .75 * step(.40, .48, np.abs(v % 1 - .5))), q.mix("#fff8dc", .5 * step(.2, .3, v % 1) * step(.55, .4, v % 1)), q.mix(PA[1], .45 * step(.46, .49, np.abs(q.S * 14 % 1 - .5)))
    q.G[:] = .16 + .26 * step(.9, .1, np.abs(h)) - .1 * step(.40, .48, np.abs(v % 1 - .5))


def lips(q, t):
    k = step(rad(84), rad(80), np.abs(np.arctan2(q.x, -q.y)))
    q.mix("#8c2a1c", k * step(.07, .05, t)), q.mix(INK, .9 * k * step(.018, .008, np.abs(t - .075))), q.G.__imul__(1 - k * step(.09, .07, t))


def eye_p(q):
    r, a = disc(q)
    x, y = (q.S - .5) * 2.1, (.5 - q.T) * 2.1
    q.base("#f7f0de"), q.mix("#d8a890", .7 * step(.55, .95, r)), q.G.__setitem__(slice(None), .35)
    for i in range(9):
        d, at = line(np.c_[x, y], [(math.cos(i * .7) * .92, math.sin(i * .7) * .92), (math.cos(i * .7 + .15) * .58, math.sin(i * .7 + .15) * .58)])
        q.mix("#c4402e", .8 * step(.022, .008, d))
    d = np.hypot(x, y + .04)
    q.mix(INK, step(.50, .47, d)), glow(q, step(.45, .42, d), "#e07a1c", None, .9), q.mix("#ffd65a", .8 * step(.45, .25, d)), q.mix(INK, step(.22, .19, d)), q.G.__imul__(1 - step(.22, .19, d)), q.mix("#ffffff", step(.10, .07, np.hypot(x + .16, y - .14)))
    k = np.maximum(step(.54, .58, y + .22 * x ** 2), step(-.66, -.70, y - .2 * x ** 2))
    k = np.maximum(k, step(.93, .96, r))
    q.mix("#b5552e", k), q.mix(INK, .9 * step(.035, .015, np.abs(y + .22 * x ** 2 - .55))), q.mix("#f0a868", .7 * step(.70, .76, y + .22 * x ** 2)), q.G.__imul__(1 - .8 * k)


red_ring = lambda q: (metal(q, *RED, 3), [L.trim(q, (q.T - t) * 26, 1.3) for t in (.12, .62)], rivets(q, q.S * 170, (q.T - .38) * 26, 14.2, 1.7, GOLD[1]))
PAINT = dict(paper=lambda q: (paper_p(q), lips(q, 1 - q.T)), paper_l=lambda q: (paper_p(q), lips(q, q.T)), maw=lambda q: (q.base("#5e1716"), q.mix("#1c070a", step(.1, .7, q.T))), fire=lambda q: (q.base("#c23c14"), q.mix("#ff9a2e", step(.15, .5, q.T)), q.mix("#ffe48c", step(.5, .95, q.T)), q.G.__setitem__(slice(None), .4 + .6 * q.T)), ring_t=red_ring, ring_b=red_ring, ring_i=lambda q: q.base(RED[1]),
             top=lambda q: (q.base("#ff9a2e"), q.mix("#fff0b0", step(.42, .1, np.hypot(q.S - .5, q.T - .5))), q.G.__setitem__(slice(None), 1.)), under=lambda q: q.base(RED[1]), handle=lambda q: brass(q, 4), eye=eye_p, tooth=lambda q: bone(q, "#f8f0da", "#b59a70", "#ffffff"), tongue=lambda q: (tone(q, "#d2403c", "#6d1520", "#ff9a8a", 4, 8, .8), q.mix("#6d1520", .8 * step(.035, .012, np.abs(q.S - .5))), q.mix("#ffc0b0", .5 * step(.03, .01, np.abs(q.S - .40)) * step(.2, .3, q.T))), cog=gear_p, cog_back=lambda q: brass(q, 4), seal=lambda q: seal_p(q, .5), ghost=teal_t)
rav.make_serpent("lantern_ghost", 209.6, (1500, 250), shape, PAINT, BONES)
