"""Puppet Mistress: a porcelain lady in a dark blue ball gown; a wooden cross hangs above her and two dolls from each hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

DR = ("#2c4c8c", "#101f45", "#7fa3e4")
HA = ("#a9b0c0", "#545b70", "#eef2fa")
L = Look(metal=BRASS, skin=PORC, trim=GOLD, leather=BROWN_, crack=0)
S5 = "spine_05"


def doll(m, x, y, z, w, s=1.):
    """A little jointed doll whose head hangs at (x, y, z)."""
    P = lambda a, b, c: (x + a * s, y + b * s, z + c * s)
    m.limb("d_head", [(*P(0, 0, -5), 3 * s, 3 * s, w), (*P(0, 0, 0), 5.6 * s, 5.6 * s, w), (*P(0, 0, 5), 4 * s, 4 * s, w)], 7, up=(0, -1, 0), caps=(1, 1.6), size=(30, 18), big=1.6, fn=4, fr=[0, 2])
    m.limb("d_body", [(*P(0, 0, -5), 3.6 * s, 3 * s, w), (*P(0, 0, -9), 5 * s, 4 * s, w), (*P(0, 0, -17), 3.2 * s, 3 * s, w), (*P(0, 0, -31), 10 * s, 9 * s, w)], 7, up=(0, -1, 0), caps=(None, 0), size=(40, 34), big=1.4, fn=4, fr=[1, 3])
    for t in (1, -1):
        m.limb("d_arm", [(*P(4.6 * t, 0, -8), 1.9 * s, 1.9 * s, w), (*P(10 * t, -1, -15), 1.6 * s, 1.6 * s, w), (*P(12 * t, -5, -23), 2 * s, 2 * s, w)], 5, caps=(None, 1), size=(12, 24), skip=True)
        m.limb("d_leg", [(*P(4 * t, 0, -29), 2.2 * s, 2.2 * s, w), (*P(4.6 * t, 0, -45), 2 * s, 2 * s, w), (*P(4.8 * t, -3, -49), 2.2 * s, 2.6 * s, w)], 5, caps=(None, 1), size=(12, 24), skip=True)


def string(m, a, b, w, r=1.5):
    m.limb("string", [(*a, r, r, w), (*b, r, r, w)], 3, up=(0, -1, .1), size=(4, 60), skip=True)


def shape(m):
    torso(m, 1.0, 1.02, LADY, n=16)
    arms(m, .86, 10, fore=1.0)
    fists(m, 1.12)
    legs(m, .8, 8)
    feet(m, 1.0)
    human_head(m, 1.12, 14)
    m.limb("hair", [(0, 1, 266, 10, 9, "head", dict(bb=11)), (0, -.6, 257, 15, 14.4, "head", dict(bb=18)), (0, 0, 245, 15.6, 12.4, "head", dict(bb=19.5)), (0, 2, 233, 13, 7, "head", dict(bb=16)), (0, 3, 225, 7, 4, "head", dict(bb=10))], 12, plane=(0, 0, -1), arc=(42, 318), both=True, caps=(3, None), size=(90, 50), fn=5, fr=[0, 2, 4])
    m.limb("bun", [(0, 9, 262, 9, 9, "head"), (0, 11, 270, 12, 12, "head"), (0, 12, 279, 8, 8, "head")], 9, up=(0, -1, .3), caps=(None, 3), size=(60, 30), skip=True)
    fan = [(-13, -3), (-20, 9), (-16.5, 12), (-15, 22), (-9.6, 18), (-6, 30), (0, 24), (6, 30), (9.6, 18), (15, 22), (16.5, 12), (20, 9), (13, -3)]
    m.slab("fan", fan if not m.far else [(-13, -3), (-20, 9), (-6, 30), (6, 30), (20, 9), (13, -3)], (0, -6, 260), (1, 0, 0), (0, .22, 1), 2.6, on("head"), mid=(0, 7), size=(80, 64))
    m.dish("puff", (36, 3, 197), (.72, -.05, .7), 14.5, 15, 10, on("upperarm_l"), n=11, rings=(0, .55, 1), lip=11, up=(0, -1, 0), mirror=True, fn=5)
    m.limb("lace", [(*(np.array((53, -4, 163.)) + FORE * t), r, r, "lowerarm_l") for t, r in ((-2, 7), (10, 13))], 9, mirror=True, both=True, size=(60, 16), jag=4, skip=True)
    # The gown: three layers.
    skirt(m, [(151, -2, 16, 13, 12.6), (142, -2, 29, 24, 25), (112, -2, 45, 38, 42), (56, 0, 57, 48, 57), (7, 2, 66, 55, 68)], 20, part="gown", fn=9, fr=[0, 2, 4], big=1.1, e=1.)
    skirt(m, [(149, -2, 20, 17.5, 17), (140, -2, 36, 32, 33), (98, -1, 60, 53, 59)], 16, part="over", jag=10, fn=7, fr=[0, 2], e=1.)
    key(m, (0, 13, 188), 1.1, long=9, skip=True)
    # The frame and the cross.
    m.limb("frame", [(0, 13, 172, 3.4, 3.4, S5), (0, 26, 200, 3.4, 3.4, S5), (0, 30, 250, 3, 3, S5), (0, 22, 300, 3, 3, S5), (0, 6, 326, 3, 3, S5)], 7, up=(0, -1, 0), size=(24, 150), fn=3, fr=[0, 2, 4])
    for a, b in (((-62, 6, 326), (62, 6, 326)), ((0, -36, 326), (0, 46, 326))):
        a, b = np.array(a, float), np.array(b, float)
        m.limb("cross", [(*(a + (b - a) * t), r, r * .7, S5) for t, r in ((0, 4), (.05, 6), (.42, 4.6), (.58, 4.6), (.95, 6), (1, 4))], 7, up=(0, 0, 1), caps=(1, 1), size=(36, 120), fn=4, fr=[0, 5])
    gear(m, "cog", (0, 4, 330), (0, -.3, 1), 15, on(S5), 10, 3, 8, skip=True)
    for s in (1, -1):
        string(m, (56 * s, 6, 324), (38 * s, 3, 209), S5)
        string(m, (34 * s, 6, 324), (28 * s, 5, 209), S5)
    string(m, (0, 42, 324), (0, 30, 215), S5)
    # Dolls.
    x, y, z = HAND
    for s, w in ((1, "hand_l"), (-1, "hand_r")):
        for k, (dx, dy, dz) in enumerate(((3, -12, -34), (24, 2, -26))):
            string(m, (s * (x + dx * .3), y + dy * .3, z - 4), (s * (x + dx), y + dy, z + dz + 5), w)
            doll(m, s * (x + dx), y + dy, z + dz, w, 1.12)


def torso_p(q):
    porcelain(q, 2, .4)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    top = 184 + np.where(f > .5, .02 * (x - 10) ** 2 - 5 * step(6, 0, x), 4)
    k = step(top + .5, top - .5, z)
    over(q, k, lambda q: cloth(q, *DR, 8, 3, .5)), L.trim(q, z - top, 1.6)
    q.mix("#f1f3f8", .9 * f * step(top + 5, top + 4, z) * step(top + 1.4, top + 1.8, z))
    L.trim(q, np.where((k > .5) & (f > .5), x - 2 - .12 * (z - 146), 99), 1.)
    d, _ = line(np.c_[x, z], [(0, 206), (7, 210), (14, 214)])
    L.trim(q, np.where(f > .5, d, 99), 1.2), dot(q, (0, -16, 203), 2.6, TEAL)
    q.G[:] = np.maximum(q.G, f * step(2.2, 1.4, np.hypot(q.x, z - 203)))


def scallop(q, t, k, n, col, h):
    """A golden scalloped border at height t."""
    e = q.T - t + k * np.abs(np.cos(q.S * n * math.pi))
    L.trim(q, e * h, 1.5)
    return step(0, .005, e)


def gown_p(q):
    cloth(q, *DR, 15, 4, .9)
    f = step(.13 + .02 * q.T, .125 + .02 * q.T, np.abs(q.S - .5)) * step(0, -1, q.y)
    over(q, f, lambda q: cloth(q, "#7a5340", "#33201a", "#b98a6a", 5, 6, .8)), L.trim(q, np.where(q.y < 0, (np.abs(q.S - .5) - .13 - .02 * q.T) * 330, 99), 1.6)
    scallop(q, .72, .05, 14, None, 160)
    k = scallop(q, .93, .03, 22, None, 160)
    q.mix("#0c1226", .8 * k)


def fan_p(q):
    metal(q, "#d2a040", "#5e3c18", "#fff0b0", 4)
    x, y = (q.S - .5) * 40, (1 - q.T) * 33 - 3
    a = np.arctan2(x, y + 14)
    q.mix(DR[0], step(.30, .24, np.abs(a * 7 / 1.9 % 1 - .5)) * step(3, 4, y) * step(17, 15, y - 4 * np.cos(a * 4))), q.mix("#5e3c18", .8 * step(1, .5, np.abs(y - 2)))
    d = np.hypot(x, y - 6)
    q.mix(INK, step(4.4, 3.8, d)), glow(q, step(3.4, 2.8, d), TEAL, TEAL_L)


hair_ = lambda q: hair(q, HA, 14, 4, 2, .6)
PAINT = dict(torso=torso_p, arm=lambda q: (porcelain(q, 3, .5), over(q, step(.45, .44, q.T), lambda q: cloth(q, *DR, 5, 3, .8)), L.trim(q, (q.T - .45) * 80, 1.3), over(q, step(.56, .57, q.T) * step(.62, .61, q.T), lambda q: metal(q, *BRASS, 3))), hand=lambda q: (porcelain(q, 7, .3), fist_lines(q, PORC[1])), thumb=lambda q: porcelain(q, 7, 0), leg=lambda q: cloth(q, "#7a5340", "#33201a", "#b98a6a", 4, 3, .6), foot=lambda q: shoe_p(q, BROWN_), head=lambda q: (mask_p(q, 1.12, HA, "#3fa79c", .5, "#b04a50"), dot(q, (8, -12.4, 233), 1.8, "#e09a9a", .6, soft=1.4)), nose=lambda q: porcelain(q, 2, 0), hair=hair_, bun=hair_, fan=fan_p,
             puff=lambda q: (cloth(q, *DR, 9, 5, 1.), L.trim(q, (disc(q)[0] - .93) * 15, 1.4)), lace=lambda q: (tone(q, "#e9ecf3", "#8f97ad", "#ffffff", 3, 5, .8), q.mix("#8f97ad", .6 * step(.3, .45, np.abs(q.S * 12 % 1 - .5)))), gown=gown_p, over=lambda q: (cloth(q, *DR, 11, 7, 1.), q.mix(DR[2], .22), L.trim(q, (q.T - .92) * 60, 2.), q.mix(GOLD[0], .7 * step(.012, .005, np.abs(q.T - .78 + .04 * np.abs(np.cos(q.S * 12 * math.pi)))))), key=key_p, stem=L.metal, frame=lambda q: (brass(q, 3), mace_rings(q, (.25, .5, .75), .012, GOLD[1])),
             cross=lambda q: (wood(q, "#9a6238", "#462517", "#d89c62"), over(q, step(.12, .11, q.T) + step(.88, .89, q.T) + step(.1, .09, np.abs(q.T - .5)), lambda q: brass(q, 4))), cog=gear_p, string=lambda q: q.base("#e8e2cf"),
             d_head=lambda q: (porcelain(q, 4, 0), q.mix("#7a4a2c", np.maximum(step(.55, .6, q.T), step(.2, .24, np.abs(q.S - .5)))), q.mix(INK, step(.035, .02, np.hypot(np.abs(q.S - .5) - .07, (q.T - .42) * .5))), q.mix("#b04a50", step(.03, .015, np.hypot(q.S - .5, (q.T - .24) * .6)))), d_body=lambda q: (metal(q, "#d2a040", "#5e3c18", "#fff0b0", 4), over(q, step(.5, .52, q.T), lambda q: cloth(q, "#b23a3a", "#541820", "#ee8f7c", 5, 3, .8)), L.trim(q, (q.T - .5) * 30, .8), L.trim(q, (q.T - .9) * 30, .9)), d_arm=lambda q: (brass(q, 3), mace_rings(q, (.5,), .05, BRASS[1])), d_leg=lambda q: (brass(q, 3), mace_rings(q, (.45,), .05, BRASS[1])))
make_monster("puppet_mistress", "hero", 320, (5000, 600), shape, PAINT, apart=("fan", "frame", "cross", "string", "cog", "bun", "d_head", "d_body", "d_arm", "d_leg"))
