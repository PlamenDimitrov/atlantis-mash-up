"""The Clockmaker: an old man in a huge brass body; the clock piece glows in his chest and six more arms stand out like clock hands."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

IR = ("#5a6474", "#1d232e", "#b0becf")
L = Look(metal=BRASS, skin=("#d9a98a", "#7d4c3e", "#f8dac0"), trim=GOLD, leather=BROWN_, crack=0)
S5 = "spine_05"
GL = ("#d2a040", "#5e3c18", "#fff0b0")


def tool(m, kind, o, d, n):
    """A clock hand, a key or a pair of shears, from the fist at o along d; n: the way its broad side looks."""
    x = unit(np.cross(d, n))
    if kind == "hand":
        p = [(-2.4, 4), (-2.4, 14), (-9, 24), (-3.4, 36), (0, 66), (3.4, 36), (9, 24), (2.4, 14), (2.4, 4)]
        m.slab("hands", p if not m.far else [(-2.4, 4), (-9, 24), (0, 66), (9, 24), (2.4, 4)], o, x, d, 2.6, on(S5), mid=(0, 24), size=(30, 80))
    elif kind == "key":
        m.limb("stem", [(*(o + d * t), 2.6, 2.6, S5) for t in (4, 28)], 6, up=tuple(n), size=(18, 26), skip=True)
        m.slab("key", [(a * .95, b * .95) for a, b in KEY] if not m.far else [(0, 0), (-21, 15), (-13, 30), (13, 30), (21, 15)], o + d * (26 if not m.far else 16), x, d, 3.6, on(S5), mid=(0, 18), size=(60, 44))
    else:
        for s in (1, -1):
            p = [(0, 4), (5, 12), (13, 32), (11, 52), (5, 62), (8, 46), (7, 32), (-1, 14)]
            m.slab("shear", [(a * s, b) for a, b in p] if not m.far else [(0, 4), (13, 32), (5, 62)], o, x, d, 2.4, on(S5), mid=(7, 30 if not m.far else 36), size=(24, 70))


def extra(m, ang, y, kind, bend=16, l1=52, l2=46, s=1):
    """A thin stiff arm on the back: ang from straight up, s: side."""
    a, b = rad(ang), rad(ang - bend)
    o = np.array((s * 24 * math.sin(a) + 6 * s, y, 196 + 14 * math.cos(a)))
    d1, d2 = np.array((s * math.sin(a), .10, math.cos(a))), np.array((s * math.sin(b), -.22, math.cos(b)))
    d1, d2 = unit(d1), unit(d2)
    e = o + d1 * l1
    h = e + d2 * l2
    m.limb("xarm", [(*(o - d1 * 8), 5, 5, S5), (*(o + d1 * l1 * .5), 5.4, 5.4, S5), (*(e - d1 * 5), 4, 4, S5), (*e, 7.4, 7.4, S5), (*(e + d2 * 6), 4.4, 4.4, S5), (*(e + d2 * l2 * .55), 5.6, 5.6, S5), (*(h - d2 * 3), 3.6, 3.6, S5)], 6, up=(0, -1, 0), size=(40, 100), fn=3, fr=[0, 3, 6])
    m.limb("xhand", [(*(h - d2 * 4), 5, 5, S5), (*(h + d2 * 1), 8, 8, S5), (*(h + d2 * 8), 6.4, 6.4, S5)], 7, up=(0, -1, 0), caps=(None, 1), size=(36, 20), fn=4, fr=[0, 2])
    tool(m, kind, h + d2 * 2, d2, (0, -1, .1))


def shape(m):
    egg = [(112, 0, 24, 20, 20), (122, 0, 33, 27, 27), (138, -1, 41, 34, 33), (158, -2, 45, 39, 35), (178, -2, 45, 39, 34), (196, 0, 40, 33, 30), (209, 1, 33, 26, 25), (216, 1, 28, 23, 23), (212, 0, 20, 17, 18)]
    m.limb("torso", [(0, y, z, a, f, None, dict(bb=b)) for z, y, a, f, b in egg], 20, W=torso_w, plane=(0, 0, 1), caps=(1, 0), big=1.2, fn=9, fr=[0, 2, 4, 6, 7])
    m.limb("ring", [(0, 1, z, a, b, None, dict(bb=c)) for z, a, b, c in ((211, 34, 27, 27), (218, 36, 29, 29), (223, 32, 26, 26), (219, 25, 20, 21))], 16, W=on(S5), plane=(0, 0, 1), size=(150, 26), skip=True)
    m.limb("neck", [(0, 0, 208, 9, 9, S5), (0, -1, 224, 8, 8, {"neck_01": .5, "head": .5})], 8, size=(50, 20), skip=True)
    arms(m, 1.92, 11, fore=1.24)
    for s in "lr":
        open_hand(m, 1.95, s, 3)
    legs(m, 1.78, 11, low=1.16)
    feet(m, 1.95)
    human_head(m, 1.22, 14)
    m.limb("tuft", [(14, 2, 246, 3, 7, "head"), (18, 4, 243, 5.6, 9, "head"), (20, 6, 236, 5, 7.6, "head"), (17, 8, 228, 1, 2, "head")], 7, up=(0, -1, 0), mirror=True, caps=(1, None), size=(34, 30), fn=3, fr=[0, 1, 3])
    m.dish("goggle", (6.6, -15.6, 243), (.2, -.97, .08), 6.8, 6.6, 3, on("head"), n=10, rings=(0, .66, 1), lip=4, mirror=True, size=(26, 26), skip=True)
    # The clock piece.
    clock(m, "piece", (0, -46, 179), (0, -.88, .47), 29, on("spine_04"), n=20, high=4, lip=22, big=2., fn=10)
    roman_shoulders(m, 2.0, c=(50, 3, 204))
    m.dish("elbow", (55, 5, 167), (.62, .7, .35), 15, 16, 6, on("lowerarm_l"), n=9, rings=(0, 1), lip=5, mirror=True, skip=True)
    m.dish("knee", (18, -22.5, 73), (.1, -1, .15), 15, 18, 8, on("calf_l"), n=9, rings=(0, .7, 1), lip=5, mirror=True, skip=True)
    m.dish("hip", (33, -4, 116), (.9, -.4, .1), 17, 19, 6, on("thigh_l"), n=9, rings=(0, 1), lip=5, mirror=True, skip=True)
    belt(m, 1.5, 1.66, False, 134, 12)
    # Behind him.
    gear(m, "halo", (0, 31, 232), (0, -.97, .24), 42, on(S5), 16, 3, 7, back=True, big=1.5, fine=True, fn=10)
    gear(m, "cog", (0, 37, 176), (0, 1, .12), 24, on(S5), 12, 4, 6, skip=True, fine=True)
    key(m, (0, 36, 176), 1.7, long=12)
    m.limb("pipe", [(x, y, z, r, r, S5) for x, y, z, r in ((25, 30, 186, 6.6), (28, 38, 206, 6.6), (30, 40, 262, 6.6), (30, 40, 262.5, 8.6), (30, 40, 270, 8.6))], 7, up=(0, 1, 0), mirror=True, caps=(None, -2), size=(44, 90), fn=4, fr=[0, 1, 4])
    for s, k in ((1, ("hand", "key", "shear")), (-1, ("key", "hand", "hand"))):
        for (ang, y, l1, l2), kind in zip(((38, 28, 50, 44), (76, 30, 58, 46), (116, 26, 56, 44)), k):
            extra(m, ang, y, kind, 14, l1, l2, s)


def torso_p(q):
    metal(q, *GL, 2)
    f, x, z = step(.15, -.1, q.N[:, 1]), np.abs(q.x), q.z
    over(q, step(146, 145, z + .10 * x), lambda q: metal(q, *IR, 4)), L.trim(q, z + .10 * x - 146, 2.), L.trim(q, np.where(z > 146, z - 205, 99), 1.8)
    a = np.arctan2(q.x, -q.y)
    rivets(q, a * 40, z - 152 + .10 * x, 10.5, 1.8, GOLD[1]), rivets(q, a * 36, z - 201, 11.3, 1.6, GOLD[1])
    for t in (.95, 2.1):
        L.trim(q, np.where(z > 147, (np.abs(a) - t) * 38, 99), 1.6)
    k = step(.24, .23, np.abs(np.abs(a) - 1.5)) * step(168, 169, z) * step(192, 191, z)
    q.mix(INK, step(.28, .26, np.abs(np.abs(a) - 1.5)) * step(166, 167, z) * step(194, 193, z)), q.mix(COPPER[0], k * step(.42, .30, np.abs(z / 6 % 1 - .5)))
    q.mix("#16161c", step(26, 24.5, np.hypot(q.x, q.y)) * step(208, 210, z))


def piece_p(q):
    r, a = disc(q)
    metal(q, *GL, 4)
    k = step(.79, .77, r)
    glow(q, k, "#2ad6c6", None, .9), q.mix("#c9fff6", .85 * k * step(.55, .05, r)), q.mix("#118b8c", .6 * k * step(.6, .78, r))
    ink = "#0a3a44"
    n = step(.085, .06, np.abs(a / math.tau * 12 - np.round(a / math.tau * 12)) * r * 1.0) * step(.52, .54, r) * step(.72, .70, r)
    n = np.maximum(n, step(.03, .015, np.abs(r - .46)) * .8)
    P = np.c_[r * np.sin(a), r * np.cos(a)]
    for ang, l, w in ((-32, .42, .06), (48, .66, .045)):
        d, at = line(P, [(0, 0), (l * math.sin(rad(ang)), l * math.cos(rad(ang)))])
        n = np.maximum(n, step(w * (1.3 - at) + .012, w * (1.3 - at) - .008, d))
    n = np.maximum(n, step(.10, .08, r)) * k
    q.mix(ink, n), q.G.__imul__(1 - n)
    q.mix(INK, .9 * step(.035, .015, np.abs(r - .79))), rivets(q, a * 26, (r - .9) * 27, 26 * math.tau / 12, 1.6, GOLD[1])


def head_p(q):
    man_p(q, L, "#2a2420", 0, 1.22, hairs=None, old=True)
    over(q, step(247, 244, q.z + .25 * q.y) * step(-3, 0, q.y), lambda q: coat(q, HAIR, 4, (0, 0, 1), 1.6, .9)), q.mix(BROWN_[1], step(2., 1.5, np.abs(q.z - 243)) * step(-13, -11, q.y))
    d, at = line(np.c_[np.abs(q.x), q.z], [(0, 230.6), (5, 229.6), (9, 226.6)])
    q.mix("#eef0f4", step(2.6 - at, 2 - at, d) * step(0, -.3, q.N[:, 1]))


HAIR = ("#d3d8e0", "#7b8496", "#ffffff")


def goggle_p(q):
    r, a = disc(q)
    brass(q, 2), q.mix(INK, step(.72, .68, r)), q.mix("#1fae9e", step(.64, .6, r)), q.mix(TEAL_L, step(.5, .1, np.hypot(q.S - .44, q.T - .42) * 2.4)), q.G.__setitem__(slice(None), step(.64, .58, r))


def limb_p(q, a, b, seed):
    metal(q, *GL, seed)
    k = step(a, a + .01, q.T) * step(b, b - .01, q.T)
    over(q, k, lambda q: metal(q, *IR, 3)), q.mix(IR[1], .7 * k * step(.3, .45, np.abs(q.S * 9 % 1 - .5)))
    for t in (a, b, .95):
        L.trim(q, (q.T - t) * 100, 1.8)
    rivets(q, q.S * 90, (q.T - b - .07) * 100, 11.2, 1.8, GOLD[1])


def shoulder_p(q):
    metal(q, *GL, 7)
    r, a = disc(q)
    g = r + .05 * np.sign(np.sin(a * 12))
    L.trim(q, (r - .88) * 34, 2.), q.mix(INK, .85 * step(.62, .58, g)), over(q, step(.55, .52, g), lambda q: metal(q, *IR, 3)), q.mix(GOLD[1], .9 * step(.04, .015, np.abs(r - .32))), rivets(q, a * 24, (r - .75) * 34, 24 * math.tau / 10, 1.9, GOLD[1])


PAINT = dict(torso=torso_p, ring=lambda q: (metal(q, *GL, 5), rivets(q, q.S * 160, (q.T - .3) * 26, 13.3, 1.8, INK), L.trim(q, (q.T - .55) * 26, 1.4)), neck=lambda q: tone(q, "#e6e2d8", "#8f8a86", "#ffffff", 3, 5), arm=lambda q: limb_p(q, .42, .58, 3), hand=lambda q: (metal(q, *GL, 7), fist_lines(q, GL[1])), finger=lambda q: (metal(q, *GL, 8), q.mix(GL[1], .8 * step(.06, .02, np.abs(q.T - .45)))), leg=lambda q: (limb_p(q, .42, .56, 5), over(q, step(.70, .71, q.T) * step(.88, .87, q.T), lambda q: metal(q, *IR, 4))), foot=L.boot, head=head_p, nose=L.skin, tuft=lambda q: hair(q, HAIR, 7, 4, 2), goggle=goggle_p, piece=piece_p,
             pauldron=shoulder_p, plate=lambda q: (metal(q, *IR, 7), L.trim(q, (disc(q)[0] - .86) * 24, 1.8)), elbow=L.plate, knee=lambda q: (metal(q, *GL, 6), L.trim(q, (disc(q)[0] - .86) * 16, 1.8), L.trim(q, (disc(q)[0] - .4) * 16, 1.2)), hip=lambda q: (metal(q, *IR, 6), L.trim(q, (disc(q)[0] - .84) * 17, 1.7)), belt=lambda q: L.belt(q, 22), halo=lambda q: gear_p(q, spokes=8, inner=.74), halo_back=lambda q: gear_p(q, spokes=8, inner=.74), cog=lambda q: gear_p(q, spokes=6, col=COPPER), key=key_p, stem=L.metal, pipe=lambda q: (metal(q, *COPPER, 3), mace_rings(q, (.2, .85), .02, BRASS[2]), q.mix(INK, step(.97, .98, q.T))),
             xarm=lambda q: (metal(q, *IR, 3), over(q, step(.10, .09, np.abs(q.T - .52)) + step(.08, .07, q.T), lambda q: metal(q, *GL, 3)), [L.trim(q, (q.T - t) * 100, 1.2) for t in (.25, .78, .95)]), xhand=lambda q: (metal(q, *GL, 4), q.mix(GL[1], .8 * step(.3, .45, np.abs(q.S * 7 % 1 - .5)) * step(.45, .5, q.T))), hands=lambda q: (metal(q, "#e0b454", "#5e3c18", "#fff6cc", 3), q.mix("#2a1a12", step(.13, .10, np.hypot(q.S - .5, (q.T - .68) * 2.2)))), shear=lambda q: (steel(q, "#aab7c2", "#4f5a66", "#ffffff"), over(q, step(.72, .74, q.T), lambda q: brass(q, 3))))
make_monster("the_clockmaker", "hero", 400, (6000, 600), shape, PAINT, apart=("halo", "halo_back", "key", "stem", "pipe", "xarm", "xhand", "hands", "shear"))
