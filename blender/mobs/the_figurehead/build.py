"""The Figurehead: the wooden queen from the bow of a ship, with faded blue and gold paint, glowing cracks, a golden crown and a trident."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

WO = ("#ab7646", "#4c2c18", "#e6b680")
L = Look(metal=BRASS, skin=WO, trim=GOLD, leather=BOOT, crack=0)
R = 1.16
HA = ("#9a5c30", "#40200f", "#dca064")
GO = ("#e6b03c", "#6e4614", "#fff0a8")
BU = ("#4478b0", "#19345c", "#98c4ec")
D = unit((-.07, -.05, 1))


def shape(m):
    torso(m, 1.08, 1.04, LADY, n=16)
    arms(m, 1.0, 9)
    fists(m, 1.3)
    m.limb("puff", [(30, 3, 200, 12, 13, "upperarm_l"), (41, 3, 184, 15, 16, "upperarm_l"), (50, 1, 170, 16.6, 17, "upperarm_l")], 9, up=(0, -1, .2), mirror=True, both=True, jag=6, size=(70, 40), skip=True)
    bracers(m, 12.4, "bracer", 11, 8), bracers(m, 11.2, "bracer", 18, 8)
    legs(m, 1.0, 9), feet(m, 1.16)
    human_head(m, R, 14)
    f = lambda h: FH(h, R)
    m.limb("hair", [(0, -2.4 * R, f(263.4), 7.4 * R, 6 * R, "head", dict(bb=9 * R)), (0, -3 * R, f(255), 13 * R, 11.6 * R, "head", dict(bb=16 * R)), (0, -1.6 * R, f(242), 15.4 * R, 10 * R, "head", dict(bb=18.6 * R)), (0, 2, f(226), 15 * R, 7 * R, "head", dict(bb=18 * R))], 14, plane=(0, 0, -1), arc=(36, 324), both=not m.far, caps=(None, None), size=(120, 60), big=1.2, fn=6, fr=[0, 1, 3])
    m.limb("haircap", [(0, -1.6 * R, f(258), 12 * R, 11 * R, "head", dict(bb=15 * R)), (0, -1.2 * R, f(265), 8 * R, 8 * R, "head", dict(bb=10 * R))], 10, plane=(0, 0, 1), caps=(None, 3 * R), size=(70, 24), fn=5)
    W = {"head": 1.}
    for s, P in ((1, [(14, 6, 238, 8), (26, 16, 224, 11), (42, 24, 220, 9), (56, 28, 230, 5), (62, 30, 242, .5)]), (1, [(12, 16, 226, 9), (22, 28, 204, 12), (38, 38, 190, 9), (52, 44, 192, 5), (60, 46, 204, .5)]),
                 (-1, [(14, 6, 238, 8), (24, 18, 218, 11), (36, 28, 204, 9), (50, 32, 208, 5), (56, 34, 220, .5)]), (-1, [(10, 18, 224, 9), (16, 32, 196, 12), (26, 42, 176, 9), (40, 48, 172, 5), (50, 50, 182, .5)]),
                 (1, [(0, 20, 228, 12), (3, 34, 204, 14), (0, 42, 180, 10), (8, 48, 162, 5.6), (18, 50, 158, .5)])):
        flame(m, "lock_", [(s * x, y, z, r) for x, y, z, r in P], W, up=(-.3 * s, .7, .7), thin=.45, n=6, size=(40, 90), fr=[0, 1, 4])
    for s in (1, -1):
        flame(m, "lock_", [(s * 13.6 * R, -9 * R, f(246), 4.6), (s * 17, -13, 220, 6), (s * 14, -20, 202, 5), (s * 19, -23, 188, .5)], W, up=(s, -.6, 0), thin=.5, n=5, size=(24, 60), skip=True)
    # Crown: a golden band with five points.
    k = 5 if m.far else 15
    A_ = np.linspace(-110, 110, k)
    hi = lambda i, a: (13 + 7 * math.cos(rad(a)) if i % 2 == 0 else 5.) if not m.far else 10 + 8 * math.cos(rad(a))
    P = [[(math.sin(rad(a)) * r * R, (-2.6 - math.cos(rad(a)) * (r + .6)) * R, f(z if z else 253 + hi(i, a))) for i, a in enumerate(A_)] for z, r in ((250.5, 14.6), (256, 15.2), (0, 16.6))]
    m.island("crown", 130, 40)
    for s in (1, -1):
        m.grid("crown", P, [[(i / (k - 1), t) for i in range(k)] for t in (0, .4, 1)], on("head"), lambda q, s=s: (q[0] * s, (q[1] + 2.6) * s, 0), first=None if s > 0 else False)
    m.crystal("gem", (0, -18.6 * R, f(253)), (0, -20.4 * R, f(268)), 3.4, on("head"), 5, skip=True)
    # Golden shoulders.
    shoulder(m, "pauldron", (35, 3, 208), (.58, -.05, .8), 20, 20, 12, 12, 12, big=1.5, fn=5, rings=(0, .6, 1))
    m.limb("lame", [(43, 2.6, 194, 15, 15.4, "upperarm_l"), (48, 1.6, 183, 15.4, 15.8, "upperarm_l")], 9, up=(0, -1, .2), mirror=True, caps=(-2, -2), size=(60, 18), skip=True)
    # Skirts: carved wood below, blue paint above, a golden sash.
    skirt(m, [(120, -1, 27, 21, 22), (72, 0, 39, 28, 33), (14, 4, 52, 34, 46)], 16, part="wood", arc=(12, 348), fn=6, fr=[0, 2], big=1.2)
    skirt(m, [(150, -2, 17.4, 14, 13.4), (128, -1, 31.6, 25, 26), (66, 1, 46, 33.4, 40)], 16, part="blue", jag=12, fn=6, fr=[0, 2], big=1.2)
    m.limb("sash", [(0, -2, 136 + dz, 27 + k_, 21 + k_, None, dict(bb=22 + k_)) for dz, k_ in ((8, -2), (0, 5), (-10, 8.6))], 14, W=skirt_w, plane=(.28, 0, -1), size=(170, 26), skip=True)
    m.dish("knot", (12, -27, 135), (.2, -1, .1), 8, 8, 4, on("pelvis"), n=9, rings=(0, .6, 1), lip=3, skip=True, size=(24, 24))
    m.limb("tail", [(13, -27, 130, 6, 2, "pelvis"), (17, -33, 108, 8, 2, {"pelvis": .5, "thigh_l": .5}), (17, -37, 84, 9, 1.4, {"pelvis": .3, "thigh_l": .7})], 5, up=(0, -1, 0), caps=(None, 0), size=(24, 50), skip=True)
    # Trident.
    w = "hand_r"
    m.limb("pole", [(*(C + D * t), r, r, w) for t, r in ((-128, .5), (-118, 5), (-113, 3.4), (84, 3.4))], 7, up=(0, -1, 0), caps=(None, 0), size=(24, 220), fn=3, fr=[0, 2, 3])
    X = unit(np.cross(D, (.35, -1, 0)))
    m.limb("collar", [(*(C + D * t), r, r, w) for t, r in ((78, 4), (81, 6.6), (86, 6.6), (90, 4), (94, 7), (100, 5))], 8, up=(0, -1, 0), caps=(0, 0), size=(40, 26), skip=True)
    m.slab("prong", [(-3, 92), (-7, 116), (-4, 124), (-8, 132), (0, 166), (8, 132), (4, 124), (7, 116), (3, 92)] if not m.far else [(-4, 92), (-8, 130), (0, 166), (8, 130), (4, 92)], C, X, D, 3.6, on(w), mid=(0, 124), size=(50, 90))
    for s in (1, -1):
        m.slab("prong", [(0, 94), (s * 12, 98), (s * 22, 108), (s * 21, 122), (s * 26, 122), (s * 19, 144), (s * 15, 126), (s * 16, 112), (s * 9, 106), (0, 106)] if not m.far else [(0, 96), (s * 22, 108), (s * 20, 144), (s * 14, 112)], C, X, D, 3, on(w), mid=(s * 16, 106), size=(50, 90))


def grain(q, s=3, col=WO):
    wood(q, *col)
    q.mix(col[1], .55 * step(.32, .46, np.abs((q.S * 13 + .5 * noise(q.P, 16, s) + .1 * np.sin(q.T * 9)) % 1 - .5)))
    n = noise(q.P * (1, 1, .3), 5, s)
    q.mix(col[2], .45 * step(.62, .74, n))


def crack_v(q, seed=5, size=30, keep=.52):
    cracked(q, np.c_[around(q)[:, 0], q.z * .45], size, seed, .4, keep + .04)


def swirl(q, n, t0, h, k=1.):
    """A row of golden curls round the hem."""
    u = (q.S * n) % 1 - .5
    v = (q.T - t0) / h
    r, a = np.hypot(u * 2.6, v), np.arctan2(v, u)
    d = np.abs(r - .16 - .5 * ((a / math.tau) % 1))
    q.mix(INK, .7 * k * step(.17, .13, d) * step(.8, .7, r)), q.mix(GO[0], k * step(.11, .08, d) * step(.76, .68, r)), q.mix(GO[2], .6 * k * step(.05, .02, d) * step(.76, .68, r))


def torso_p(q):
    grain(q)
    f, x, z = step(.25, 0, q.N[:, 1]), np.abs(q.x), q.z
    top = 192 - 4 * np.cos(x * .28)
    k = f * step(top + .4, top - .4, z)
    edge(q, np.where(f > .5, z - top, 99), 1.8, *GO[::2]), edge(q, np.where((f > .5) & (z < top), x - 3 - .11 * (z - 146), 99), 1.2, *GO[::2])
    for c, r in (((9, 162), 5), ((12, 176), 5.6), ((8, 184), 4)):
        d, a = np.hypot(x - c[0], z - c[1]), np.arctan2(z - c[1], x - c[0])
        d = np.abs(d - r * (.3 + .7 * ((a / math.tau) % 1)))
        q.mix(INK, .8 * k * step(1.7, 1.3, d)), q.mix(GO[0], k * step(1.1, .8, d))
    a = np.hypot(q.x / 2.6, (z - 180) / 5)
    q.mix(INK, f * step(1.3, 1.15, a)), q.mix(GO[0], f * step(1.15, 1.05, a)), glow(q, f * step(.85, .7, a), GL, None, .9)
    q.mix(WO[1], .8 * (1 - f) * step(.8, .4, x)), crack_v(q, 7, 34, .6)


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=None, brow="#5a3018", lips="#8a4a30")
    q.mix(WO[1], .3 * step(.34, .46, np.abs((q.x * .16 + .4 * noise(q.P, 12, 3)) % 1 - .5)))
    eyes(q, (4.8, -14.5, 241), 1.9, "#7ff5e6", "#ffffff", socket="#5a3018", stretch=(1.35, 2, .75), glows=1., big=1.5)
    d, at = line(np.c_[q.x, q.z], [(3, 256), (5, 250), (3.6, 246), (7, 243)])
    glow(q, step(.9, .5, d) * step(0, -.2, q.N[:, 1]), GL, None, .8)


def blue_p(q):
    cloth(q, *BU, 11, 5, 1.)
    n = noise(q.P, 10, 14)
    over(q, step(.63, .66, n + .10 * q.T), lambda q: grain(q, 4))                     # the paint has come off here
    edge(q, (q.T - .95) * 84, 3., *GO[::2]), crack_v(q, 9, 34, .5), barnacles(q, 11, .18, 4, step(.4, .6, q.T))


def wood_p(q):
    grain(q, 6)
    q.mix(WO[1], .6 * step(.35, .48, np.abs(q.S * 12 % 1 - .5)))
    edge(q, (q.T - .965) * 108, 2.4, *GO[::2]), swirl(q, 12, .84, .10), crack_v(q, 5, 34, .48), barnacles(q, 11, .10, 8)


def gold(q, s=3):
    metal(q, *GO, s, WO[1], .3)


hair_w = lambda q, n: (hair(q, HA, n, 4, 1, .95), q.mix(HA[2], .4 * step(.62, .72, noise(q.P * (1, 1, .4), 5, 3))))
PAINT = dict(torso=torso_p, arm=lambda q: (grain(q), cracked(q, np.c_[q.S * 50, q.T * 45], 22, 5, .8, .5)), hand=lambda q: (grain(q), fist_lines(q, WO[1])), thumb=grain, puff=lambda q: (cloth(q, *BU, 6, 5, .9), edge(q, (q.T - .92) * 40, 1.7, *GO[::2])), bracer=lambda q: (gold(q, 5), edge(q, (np.abs(q.T - .5) - .36) * 14, .9, WO[1])), leg=lambda q: (grain(q), crack_v(q, 5, 26, .5)), foot=grain, head=head_p, nose=grain, hair=lambda q: hair_w(q, 13), haircap=lambda q: hair_w(q, 9), lock_=lambda q: (hair_w(q, 4), glow(q, step(.035, .02, np.abs(q.S % .5 - .25 - .06 * np.sin(q.T * 11))) * step(.25, .35, q.T) * step(.62, .52, q.T), GL, None, .7)),
             crown=lambda q: (gold(q), edge(q, (q.T - .06) * 22, 1., *GOLD), rivets(q, q.S * 100, (q.T - .24) * 22, 12, 1.7, GL)), gem=lambda q: crystal(q, "#2fd0c0", "#128088", "#c8fff4", .8), pauldron=lambda q: (gold(q, 6), L.trim(q, (disc(q)[0] - .86) * 20, 1.9), swirl(q, 1, .5, .34) if False else edge(q, (np.abs((disc(q)[1] / math.tau * 6 + disc(q)[0] * .9) % 1 - .5) - .3) * 16, .9, WO[1]), barnacles(q, 10, .14, 4)), lame=lambda q: (gold(q, 4), L.trim(q, (q.T - .85) * 16, 1.3)), wood=wood_p, blue=blue_p, sash=lambda q: (cloth(q, *GO, 3, 3, .6), q.mix(GO[1], .7 * step(.3, .45, np.abs((q.T * 3 + .3 * np.sin(q.S * 20)) % 1 - .5)))), knot=lambda q: (gold(q), edge(q, (disc(q)[0] - .6) * 8, .8, GO[1])), tail=lambda q: (cloth(q, *GO, 2, 3, 1.)),
             pole=lambda q: (wood(q, "#7a5236", "#33201a", "#b8885e"), over(q, step(.05, .04, q.T), lambda q: metal(q, *COPPER, 3)), [q.mix(WEED[0], step(1.7, 1.3, np.abs((q.T * 212 + q.S * 14 - t)))) for t in (60, 70, 150, 160)]), collar=lambda q: gold(q), prong=lambda q: (metal(q, *GO, 4, "#4fae9c", .15), q.mix(GO[2], .6 * step(.7, 1, q.T))))
make_monster("the_figurehead", "hero", 360, (5000, 600), shape, PAINT, apart=("crown", "gem", "pole", "collar", "prong"))
