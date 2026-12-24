"""River Dragon: a long blue dragon on four short legs with a raised neck, antlers, a pale mane and a golden collar with a teal gem."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

BL = ("#3a7fae", "#12304f", "#9adcf0")
BY = ("#a9dcd2", "#4a8890", "#eafff6")
CR = ("#ecdcb4", "#a07c50", "#fffbe6")
L = Look(metal=BRASS, trim=GOLD, crack=0)
R = 1.24
HD = np.array((0, -88., 142.))                          # the head joint
hs = lambda x, y, z: (x * R, HD[1] + (y + 75.6) * R, HD[2] + (z - 101.8) * R)


def at(n, h):
    """Where the hound's joints lie in this longer, lower body with its neck up."""
    x, y, z = h
    put = {"neck_01": (0, -50, 72), "neck_02": (0, -70, 104), "tail_01": (0, 104, 64), "tail_02": (6, 146, 53), "tail_03": (2, 192, 31)}
    if n in put:
        return put[n]
    if n.startswith(("head", "jaw")):
        return hs(x, y, z)
    y = y if y < 0 else y * 2.1 if y < 40 else y + 54
    return (x, y, z * .7 if z < 76 else z - 18)


lab.skeleton = reposed(at, lambda n: {"neck_01": 1.9, "neck_02": 2.4, "tail_01": 1.5, "tail_02": 2., "tail_03": 2., "spine_01": 2.1, "pelvis": 1.8}.get(n, .75 if n[1:3] == "l_" else 1.))


def low_legs(m, r):
    """The legs of a beast, shorter and set further apart."""
    go = lambda p: (p[0] * 1.12, p[1] if p[1] < 0 else p[1] + 54, p[2] * .7 if p[2] < 76 else p[2] - 22.8)
    back = lambda p: (p[0] / 1.12, p[1] if p[1] < 0 else p[1] - 54, p[2] / .7 if p[2] < 53.2 else p[2] + 22.8)

    def grid(part, P, ST, W, out, A=None, mirror=False, group=None, first=None):
        Mesh.grid(m, part, [[go(p) for p in row] for row in P], ST, W, lambda q: out(back(q)), A, mirror, group, first)
    m.grid = grid
    try:
        beast_legs(m, r)
    finally:
        del m.grid


def shape(m):
    U = (0, .6, .8)
    st = [(124, 65, 5, 5, 5, "pelvis"), (106, 66, 16, 14, 15, "pelvis"), (78, 62, 16, 14.5, 16, {"pelvis": .4, "spine_01": .6}), (48, 60, 17.5, 15.5, 18, "spine_01"), (16, 62, 20, 17, 20, {"spine_01": .4, "spine_02": .6}), (-12, 64, 21.5, 18.5, 22, {"spine_02": .5, "spine_03": .5}), (-38, 69, 20, 18.5, 21, "spine_03"), (-56, 82, 16, 16.5, 17, {"spine_03": .3, "neck_01": .7}), (-67, 99, 13, 13.5, 13.5, {"neck_01": .6, "neck_02": .4}), (-73, 117, 11.4, 12, 12, "neck_02"), (-79, 134, 11, 12, 11, {"neck_02": .5, "head": .5}), (-90, 146, 9, 9, 9, "head")]
    m.limb("body", [(0, y, z, a, b, w, dict(bb=c)) for y, z, a, b, c, w in st], 14, up=U, caps=(1, 1), size=(150, 330), fn=7, fr=[0, 1, 3, 5, 7, 9, 11], big=1.1)
    low_legs(m, 1.04)
    # Head with a long square muzzle and open jaws.
    f = lambda y, z, a, b, c: (*hs(0, y, z)[1:], a * R, b * R, c * R)
    beast_head(m, [f(*s) for s in ((-60, 104, 12, 11, 12), (-73, 109, 17, 14, 13), (-84, 109, 15.4, 12.6, 9.5), (-93, 105, 11.4, 9.6, 6.6), (-104, 103.6, 10.4, 8.4, 5.4), (-114, 103.6, 9.6, 8.6, 4.6), (-119, 102.6, 7, 6, 3.6))],
               [f(*s) for s in ((-76, 94, 11.4, 5, 8), (-90, 87.6, 9.6, 3.6, 6), (-102, 84.6, 8.4, 3, 4.6), (-111, 85, 6.4, 2.6, 3.6))], [f(*s) for s in ((-78, 99, 11, 5, 5), (-93, 94.6, 8.8, 5.6, 6.6), (-106, 93.6, 6.6, 4.6, 6.6))],
               [(*hs(x, y, z), l * R) for x, y, z, l in ((6.4, -115, 99.6, 8.6), (8.2, -105, 99, 5), (8.8, -96, 99, 4.4), (5.6, -108, 87, -8), (7.6, -98, 88.4, -4.6))], 12)
    h = lambda *p: hs(*p)
    for q, sk in (([(8, -70, 121, 3.4), (13, -60, 132, 3.2), (17, -48, 146, 2.8), (17, -40, 162, 2.2), (13, -38, 176, .3)], False), ([(14, -57, 135, 2.6), (24, -58, 142, 2.1), (30, -62, 153, .3)], False), ([(17, -46, 150, 2.4), (26, -38, 157, 1.9), (31, -34, 168, .3)], True)):
        m.horn("antler", [(*h(*p[:3]), p[3] * R) for p in q], on("head"), n=6, size=(26, 60), skip=sk, fr=[0, len(q) // 2, len(q) - 1])
    m.horn("ear", [(*h(15, -68, 112), 5 * R), (*h(24, -60, 115), 3.8 * R), (*h(35, -51, 119), .3)], on("head"), n=5, size=(26, 30), fr=[0, 2], up=(0, -.6, .8))
    w = [(10, -113, 106, 1.9), (22, -118, 104, 1.8), (33, -112, 96, 1.6), (37, -100, 86, 1.4), (32, -92, 72, 1.1), (39, -84, 62, .3)]
    m.limb("whisker", [(*h(*p[:3]), p[3] * R, p[3] * R, "head") for p in w], 4, up=(0, 0, 1), mirror=True, size=(16, 90), fn=3, fr=[0, 2, 5])
    # Mane: big locks from the brow down the neck, a beard, brows.
    k = lambda y, z: (0, y, z)
    for i, (x, y, z, dx, dy, dz, r, w_) in enumerate(((0, -82, 160, 0, .9, .5, 9, "head"), (10, -84, 152, .55, .8, .25, 9, "head"), (0, -64, 146, 0, .95, .25, 9.6, "neck_02"), (10, -70, 136, .5, .85, 0, 9.4, "neck_02"), (0, -56, 124, 0, .97, .1, 9.6, "neck_02"), (10, -60, 114, .5, .86, -.1, 9.4, "neck_01"), (0, -42, 104, 0, .97, .1, 9.4, "neck_01"), (11, -76, 132, .6, .5, -.7, 7, "head"))):
        d = unit((dx, dy, dz))
        o = np.array((x, y, z), float)
        n_ = unit(np.array((x * .06, .5, .8)))
        l = 40 if x == 0 else 34
        flame(m, "mane", [(*(o - d * 8), r), (*(o + d * l * .35), r * .95), (*(o + d * l * .7 + (0, 0, 2)), r * .55), (*(o + d * l + (0, 0, 6)), .3)], w_, up=tuple(n_), thin=.45, n=6, mirror=x > 0, size=(40, 60), skip=i in (3, 5, 7), fr=[0, 1, 3])
    for a, b, r in (((9, -88, 117), (20, -74, 127), 3.4), ((9, -84, 88), (15, -72, 72), 4.4), ((0, -106, 82), (0, -100, 62), 4.4)):
        a, b = np.array(h(*a)), np.array(h(*b))
        flame(m, "mane", [(*(a - (b - a) * .2), r * R), (*(a + (b - a) * .5), r * R * .8), (*b, .3)], "head" if a[2] > 135 else "jaw", up=(0, 1, 0) if a[2] < 130 else (0, -.4, 1), thin=.5, n=5, mirror=a[0] > 0, size=(40, 60), skip=True)
    # Fins on the back.
    for y, z, s in ((-20, 84, 1.0), (4, 80, 1.05), (28, 77, 1.05), (52, 76, 1.), (76, 77, .9), (98, 79, .8)):
        wt = "spine_03" if y < -10 else "spine_02" if y < 20 else "spine_01" if y < 70 else "pelvis"
        m.slab("fin", [(-10 * s, -5), (0, 11 * s), (17 * s, 17 * s), (12 * s, -5)], (0, y, z), (0, 1, 0), (0, 0, 1), 2.4, on(wt), mid=(3, 2), size=(40, 34), skip=y in (4, 52, 98))
    # Collar with the gem.
    t = unit((0, -.55, .84))
    c = np.array((0, -54, 80.))
    m.limb("gold", [(*(c + t * s), a, b, "neck_01", dict(bb=b)) for s, a, b in ((-7, 21, 20), (-5, 23, 22), (5, 21, 20.4), (7, 19, 18))], 14, up=U, caps=(-1, -1), size=(150, 30), fn=7, fr=[1, 2])
    g = c + unit((0, -.84, -.55)) * 22
    m.dish("rim", g + (0, .5, 0), (0, -.88, -.10), 12, 13, 4, on("neck_01"), n=10, rings=(0, 1), lip=5, size=(40, 40), skip=True)
    m.dish("gem", g + (0, -2.6, 0), (0, -.88, -.10), 8.4, 9.4, 5, on("neck_01"), n=8, rings=(0, .6, 1), lip=3, size=(40, 40), big=1.4)
    for p in ([(18, -56, 86, 4), (31, -58, 96, 3.4), (37, -54, 112, .3)], [(20, -48, 78, 3.6), (35, -46, 84, 3), (44, -40, 96, .3)]):
        m.horn("spike", p, on("neck_01"), n=5, size=(20, 36), skip=True)
    # Bracelets with fur over the feet.
    for x, y, w_, r in ((19.4, -43.4, "fl_lower_l", 8), (19.4, 115, "hl_lower_l", 7.6)):
        m.limb("band", [(x, y, 23, r, r * 1.1, w_), (x, y, 14.6, r * .96, r * 1.05, w_)], 8, up=(0, -1, 0), plane=(0, 0, -1), mirror=True, caps=(-1, -1), size=(50, 14), skip=True)
        flame(m, "mane", [(x + 2, y + 4, 34, 6), (x + 6, y + 16, 38, 4.6), (x + 8, y + 28, 46, .3)], w_, up=(1, 0, 0), thin=.5, n=5, mirror=True, size=(40, 60), skip=True)
    T1, T2, T3 = "tail_01", "tail_02", "tail_03"
    m.limb("tail", [(x, y, z, a, a * .96, w) for x, y, z, a, w in ((0, 102, 65, 15.2, "pelvis"), (3, 124, 61, 14.4, T1), (8, 146, 53, 12.8, T1), (10, 170, 41, 11, T2), (2, 192, 31, 9.4, T2), (-12, 212, 27, 7.8, T3), (-22, 232, 31, 6.2, T3), (-20, 250, 42, 4.6, T3))], 10, up=(0, 0, 1), size=(100, 190), fn=5, fr=[0, 2, 4, 6, 7])
    for a, b, r in (((-20, 244, 38), (-12, 296, 74), 9), ((-20, 244, 40), (-32, 284, 80), 7.6), ((-18, 244, 40), (6, 280, 58), 7)):
        a, b = np.array(a, float), np.array(b, float)
        flame(m, "tuft", [(*a, r * .7), (*(a + (b - a) * .35), r), (*(a + (b - a) * .7 + (0, 0, -3)), r * .6), (*b, .3)], T3, up=(1, 0, 0), thin=.6, n=6, size=(40, 60), skip=r < 8, fr=[0, 1, 3])
    for x, y, z, s, w_ in ((4, 132, 73, .75, T1), (10, 160, 57, .65, T2), (2, 190, 41, .55, T2)):
        m.slab("fin", [(-10 * s, -5), (0, 11 * s), (17 * s, 17 * s), (12 * s, -5)], (x, y, z), (0, 1, -.2), (0, .2, 1), 2., on(w_), mid=(3, 2), size=(40, 34), skip=True)


def scaly(q, u, v, size, col=BL):
    tone(q, *col, 3, 12, .6)
    s = lab.wc.scales(u, v, size)
    q.mix(col[1], .8 * step(.45, 1, s)), q.mix(col[2], .45 * step(.35, .0, s))


def body_p(q):
    t = np.abs(q.S - .5)
    scaly(q, (q.S - .5) * 110, q.T * 330, 9.)
    q.mix(BL[1], .45 * step(.10, 0, t))
    over(q, step(.335, .34, t), lambda q: (tone(q, *BY, 4, 10, .5), q.mix(BY[1], .9 * step(.38, .48, np.abs(q.T * 30 % 1 - .5))), q.mix(BY[2], .6 * step(.12, .3, q.T * 30 % 1) * step(.5, .3, q.T * 30 % 1)))), q.mix(INK, .8 * step(.012, .004, np.abs(t - .337)))


def tail_p(q):
    t = np.abs(q.S - .5)
    scaly(q, (q.S - .5) * 70, q.T * 190, 8.)
    over(q, step(.345, .35, t), lambda q: (tone(q, *BY, 4, 10, .5), q.mix(BY[1], .9 * step(.36, .48, np.abs(q.T * 20 % 1 - .5)))))


def head_p(q):
    q.P = (q.P - HD) / R + (0, -75.6, 101.8)
    q.x, q.y, q.z = q.P.T
    scaly(q, np.arctan2(q.x, q.z - 95) * 18, q.y, 5.5)
    q.mix(BY[0], .8 * step(102, 99, q.z)), q.mix(BL[1], .5 * step(108, 114, q.z) * step(-112, -92, q.y))
    eyes(q, (11, -88, 111.4), 3.2, "#ffc62e", "#fff6c0", stretch=(1.2, 1.4, .72), glows=1., big=1.6)
    brush(q, [(3, -98, 110), (10, -91, 116.4), (17, -78, 119)], 2.4, BL[1], 1.), brush(q, [(3, -98, 113.4), (10, -89, 119.4), (17, -76, 121)], 1.4, CR[0], 1.)
    dot(q, (4.6, -119, 107), 2.2, INK, 1., stretch=(1, 1.4, .8))
    for y in (-100, -105, -110):
        brush(q, [(0, y, 113), (5, y + 1, 112), (9, y + 1, 106)], .8, BL[1], .8)


def limb_p(q):
    scaly(q, q.S * 44, q.T * 60, 6.5), q.mix(BL[1], .4 * step(.6, 1, q.T))


def mane_p(q):
    hair(q, CR, 4, 6, 1), q.mix("#e09a48", .75 * step(.62, .95, q.T))


PAINT = dict(body=body_p, tail=tail_p, head=head_p, jaw=lambda q: (scaly(q, q.S * 40, q.T * 40, 6, BY)), maw=lambda q: (q.base("#a03440"), q.mix("#2a0e18", step(.7, .1, q.T))), tooth=lambda q: bone(q, "#f8f0da", "#b59a70", "#ffffff"), leg=limb_p, hind=limb_p, paw=limb_p, claw=lambda q: bone(q, "#e8d6a8", "#7a5c34", "#fff8dc"), antler=lambda q: (bone(q, "#a5764a", "#42281a", "#e8c08c", 6), q.mix("#f4e2b8", .8 * step(.8, 1, q.T))), ear=lambda q: (tone(q, *BL, 3), q.mix("#d98a78", .9 * step(.16, .1, np.abs(q.S - .5)))),
             whisker=lambda q: (tone(q, "#46c2b8", "#176a70", "#b8fff0", 3), q.mix("#d8fff4", .5 * step(.7, 1, q.T))), mane=mane_p, tuft=mane_p, fin=lambda q: (q.base("#eeb866"), q.mix("#c4602a", .8 * step(.35, 0, q.T)), q.mix("#8a3c1c", .8 * step(.36, .47, np.abs((q.S + q.T * .4) * 5 % 1 - .5))), q.mix("#fff0c4", .7 * step(.75, 1, q.T))), gold=lambda q: (brass(q, 3), [edge(q, (q.T - t) * 30, 1.2, *GOLD) for t in (.3, .7)], rivets(q, q.S * 150, (q.T - .5) * 30, 10.7, 2.2, RED[0])), rim=lambda q: (brass(q, 4), L.trim(q, (disc(q)[0] - .8) * 14, 1.4)), gem=lambda q: (q.base("#17c4b0"), q.mix("#7ff4e2", step(.45, .1, np.hypot(q.S - .42, q.T - .42))), q.mix("#0c7f7a", .6 * step(.7, .95, disc(q)[0])), q.G.__setitem__(slice(None), .75)), spike=lambda q: brass(q, 5), band=lambda q: (brass(q, 5), rivets(q, q.S * 50, (q.T - .5) * 14, 8.3, 1.6, RED[0])))
make_monster("river_dragon", "hound", 500, (6000, 600), shape, PAINT, axis=1, apart=("tail", "tuft", "antler", "whisker"))
