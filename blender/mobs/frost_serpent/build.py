"""Frost Serpent: a giant sea serpent of ice, coiled round a bronze gear with a glowing blue gem: the lost piece of the clock."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

SC = ("#5aa3cb", "#16405f", "#c3ecfb")
GOLD = ("#a8733a", "#3d2413", "#f0c680")
L = Look(metal=("#6a7480", "#242a33", "#b6c2cb"), crack=0)
# x, y, z, radius, direction of the back
NECK = [(0, -75, 58, 41, 0, .8, .6), (0, -70, 110, 40, 0, 1, 0), (0, -44, 165, 38, 0, 1, 0), (0, -2, 215, 36, 0, 1, .2), (0, 34, 270, 34, 0, 1, .1), (0, 44, 328, 32, 0, 1, 0), (0, 22, 382, 29, 0, .7, .7), (0, -24, 404, 26, 0, .1, 1), (0, -62, 400, 23, 0, 0, 1)]
COIL = [(0, -75, 58, 41, 0, .8, .6), (52, -86, 42, 41, 0, .3, 1), (112, -62, 40, 40, 0, 0, 1), (138, 10, 39, 39, 0, 0, 1), (100, 88, 37, 37, 0, 0, 1), (8, 118, 35, 35, 0, 0, 1), (-88, 92, 33, 33, 0, 0, 1), (-132, 18, 30, 30, 0, 0, 1), (-124, -62, 27, 27, 0, 0, 1)]
TAIL = [(-124, -62, 27, 27, 0, 0, 1), (-152, -112, 27, 23, .3, 0, 1), (-198, -112, 44, 19, .8, 0, .6), (-218, -78, 84, 15, 1, 0, .2), (-210, -48, 128, 11, 1, 0, 0), (-196, -42, 170, 7, 1, 0, 0), (-194, -50, 204, 1, 1, 0, 0)]


def even(pts, n):
    """n points on the curve, all the same distance apart."""
    q = np.array(curve(pts, 160))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]
    return np.array([np.interp(np.linspace(0, s[-1], n), s, q[:, i]) for i in range(q.shape[1])]).T, s[-1]


def chainw(names, first, last):
    """Weights along a chain of bones, u = 0..1; half shared with the neighbour at each end."""
    def f(u):
        x = u * len(names) - .5
        i = int(math.floor(x))
        get = lambda i: first if i < 0 else last if i >= len(names) else names[i]
        return mixw({get(i): 1.}, {get(i + 1): 1.}, x - i)
    return f


NK = ["neck_%02d" % i for i in range(1, 7)]
TL = ["tail_%02d" % i for i in range(1, 5)]
WN = chainw(NK, "body", "head")
WT = chainw(TL, "body", "tail_04")
WC = lambda u: {"body": 1.} if .1 < u < .9 else mixw({"neck_01": .5, "body": .5}, {"body": 1.}, u / .1) if u <= .1 else mixw({"body": 1.}, {"body": .5, "tail_01": .5}, (u - .9) / .1)


def snake(m, part, pts, n, rings, W, far, tip=False):
    q, long = even(pts, far if m.far else rings)
    k = 6 if m.far else n
    P, ST, C_ = [], [], q[:, :3]
    A = np.linspace(-math.pi, math.pi, k + 1)
    for i, a in enumerate(q):
        d = unit(C_[min(i + 1, len(q) - 1)] - C_[max(i - 1, 0)])
        if part in ("neck", "coil") and i == 0:
            d = unit((.35, -.1, -.93)) * (1 if part == "coil" else -1)       # neck and coil meet on one ring
        if (part == "coil" and i == len(q) - 1) or (part == "tail" and i == 0):
            d = unit((-.15, -1, 0))                                          # and so do coil and tail
        v = unit(a[4:7] - d * a[4:7].dot(d))
        x = np.cross(d, v) * (1 if part != "neck" else -1)
        P.append([tuple(a[:3] + x * math.sin(b) * a[3] + v * math.cos(b) * a[3]) for b in A])
        ST.append([(j / k, i / (len(q) - 1)) for j in range(k + 1)])
    m.island(part, 210, long * .8)
    m.grid(part, P, ST, lambda p, s, t: W(t), lambda p: np.array(p) - C_[int(np.argmin(np.linalg.norm(C_ - np.array(p), axis=1)))])
    return q


def crest(m, q, W, a, b, count, size, part="fin"):
    """Shards of ice along the back; a, b: from and to on the curve."""
    n = len(q) - 1
    for i in range(count):
        u = a + (b - a) * i / (count - 1)
        p = np.array([np.interp(u * n, range(n + 1), q[:, j]) for j in range(7)])
        o = np.array([np.interp(min(1, u + .03) * n, range(n + 1), q[:, j]) for j in range(3)]) - p[:3]
        d = unit(o)
        v = unit(p[4:7] - d * p[4:7].dot(d))
        s = size(u) * (1 if i % 2 == 0 else .72)
        w = W(u)
        back = -d if part == "fin" else d
        pts = [(-.42, -.3), (-.5, .25), (.35, 1.05), (.5, -.3)]
        m.slab(part, [(x * s, y * s) for x, y in pts], p[:3] + v * p[3] * .96, back, v, s * .13, lambda *_: w, size=(30, 36), skip=m.far and i % 2 == 1)


GN, GC = unit((.22, -.62, .75)), np.array((76, 24, 96.))


def shape(m):
    q = snake(m, "neck", NECK, 14, 25, WN, 11)
    crest(m, q, WN, .2, .96, 14, lambda u: 26 + 18 * u)
    q = snake(m, "coil", COIL, 14, 27, WC, 10)
    crest(m, q, WC, .12, .97, 11, lambda u: 24 - 6 * u, "ridge")
    q = snake(m, "tail", TAIL, 12, 15, WT, 7)
    crest(m, q, WT, .1, .72, 6, lambda u: 19 - 5 * u, "ridge")
    for a, b, l in (((-203, -44, 150), (-.55, .1, .85), 46), ((-200, -44, 158), (.55, .35, .8), 44), ((-196, -46, 172), (-.15, -.3, 1), 50)):
        m.slab("fluke", [(-4, 0), (-10, l * .45), (0, l), (7, l * .5), (4, 0)], a, np.cross(b, (0, 1, .2)), b, 2.4, on("tail_04"), size=(26, 60), skip=l == 44)
    # The head.
    st = [(-46, 401, 21, 20, 21), (-66, 405, 29, 23, 19), (-88, 404, 28, 21, 14), (-108, 397, 20, 16, 11), (-128, 390, 15.6, 12.5, 9), (-146, 386, 13.5, 11, 8), (-157, 383, 8, 7, 5.6)]
    m.limb("head", [(0, y, z, a, b, "head", dict(bb=c)) for y, z, a, b, c in st], 14, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 2), big=1.6, fn=6, fr=[0, 1, 3, 6], e=.86)
    m.limb("jaw", [(0, y, z, a, b, "jaw", dict(bb=c)) for y, z, a, b, c in ((-72, 384, 24, 7, 13), (-92, 372, 19, 5, 11), (-114, 361, 14, 4, 8), (-132, 354, 11.5, 4, 7), (-142, 352, 6, 3.4, 5))], 10, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 1.5), big=1.2, fn=4, fr=[0, 2, 4], e=.84)
    m.limb("maw", [(0, y, z, a, b, w, dict(bb=c)) for y, z, a, b, c, w in ((-74, 392, 22, 8, 8, "head"), (-98, 381, 15.6, 9, 11, {"head": .5, "jaw": .5}), (-120, 373, 11.6, 9, 12, {"head": .5, "jaw": .5}))], 8, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 1), size=(60, 40), fn=4, fr=[0, 2])
    for x, y, z, l in ((9.5, -148, 379, 19), (13.5, -134, 383, 11), (16, -120, 387, 10), (18, -106, 390, 9), (8.6, -134, 356, -15), (12, -118, 363, -9), (15, -104, 369, -8)):
        m.horn("tooth", [(x, y, z, 2.8), (x * .97, y + 1, z - l * .6, 2), (x * .93, y + 2.4, z - l, .15)], on("head" if l > 0 else "jaw"), n=5, size=(14, 20), fr=[0, 2], skip=abs(l) != 19)
    m.horn("horn", curve([(14, -66, 422, 8.4), (24, -50, 440, 7.6), (35, -36, 462, 6), (36, -36, 484, 4), (28, -46, 502, .4)], 8), on("head"), n=8, size=(44, 90), fr=[0, 3, 7])
    for a, b, r, far in (((25, -72, 408), (56, -40, 428), 8, True), ((26, -72, 396), (58, -40, 398), 7.5, True), ((23, -72, 384), (46, -44, 368), 6.5, False), ((16, -88, 420), (25, -66, 442), 5.5, False), ((9, -80, 424), (10, -56, 452), 6, False), ((18, -100, 366), (30, -80, 352), 4.6, False)):
        m.crystal("spike", a, b, r, on("jaw" if b[2] == 352 else "head"), mirror=True, skip=not far, mid=.35)
    m.crystal("spike", (0, -134, 400), (0, -122, 420), 5, on("head"), skip=True, mid=.4)
    m.limb("brow", [(7, -112, 412, 3, 3, "head"), (15, -100, 419, 5, 4, "head"), (23, -84, 420, 4.4, 4, "head"), (28, -68, 420, .5, .5, "head")], 6, up=(0, 0, 1), mirror=True, caps=(1, None), size=(24, 44), skip=True)
    # The gear of the great clock.
    teeth = lambda a: 1. if (a / math.tau * 12 + .12) % 1 < .5 else .83
    m.dish("gear", GC, GN, 74, 74, 5, on("body"), n=48, rings=(0, .34, .66, 1), outline=teeth if not m.far else None, lip=13, back=True, fn=12, up=(0, .3, 1), big=1.5)
    m.dish("gem", GC + GN * 4, GN, 21, 21, 15, on("body"), n=8, rings=(0, .6, 1), fn=6, up=(0, .3, 1), flat=True, size=(50, 50))
    m.dish("gem", GC - GN * 12, -GN, 21, 21, 13, on("body"), n=8, rings=(0, .6, 1), fn=6, up=(0, .3, 1), flat=True, size=(50, 50), skip=True)


def scales(q, long, n=15, seed=3):
    """Broad plates of ice in rows; the belly has wide pale bands."""
    tone(q, *SC, seed, 24, .7)
    v = q.T * long / 13
    row = np.floor(v)
    x = q.S * n + .5 * (row % 2)
    d = np.hypot((x % 1 - .5) * 1.15, (v % 1) * .8)
    who = noise(np.c_[np.floor(x) * 9, row * 9, 0 * x], 2, seed)
    q.mix(SC[1], .35 * step(.55, .75, who)), q.mix(SC[2], .4 * step(.45, .28, who))
    q.mix(SC[2], .75 * step(.36, .54, d) * step(.68, .6, d)), q.mix(SC[1], .95 * step(.62, .72, d))
    b = np.abs(q.S - .5)
    q.mix(SC[1], .35 * step(.18, .02, b))

    def belly(q):
        k = v * .8 % 1
        tone(q, "#a5cfe0", "#3f7493", "#f0fbff", seed, 20, .6)
        q.mix("#f0fbff", .6 * step(.1, .4, k) * step(.75, .5, k)), q.mix(SC[1], .85 * step(.12, .02, k) + .4 * step(.8, 1, k))
    over(q, step(.355, .365, b), belly), q.mix(SC[1], .9 * step(.014, .005, np.abs(b - .36)))


def head_p(q):
    tone(q, *SC, 6, 18, .8)
    x, y, z = np.abs(q.x), q.y, q.z
    d, who = cracks(np.c_[q.y + .5 * x, q.z * 1.2 + .3 * x], 13, 7)
    q.mix(SC[1], .7 * step(1., .2, d) * step(-150, -120, y)), q.mix(SC[2], .45 * step(.68, .9, who)), q.mix(SC[1], .35 * step(.3, .1, who))
    q.mix(SC[2], .5 * step(.5, 1, q.N[:, 2]))
    eyes(q, (20.4, -100, 406), 4.4, LIT, "#ffffff", stretch=(1.6, 1.8, .8), glows=1., big=1.8)
    dot(q, (6.4, -156, 389), 2.6, INK, stretch=(1, 1.6, .8))
    e = z - np.interp(-y, [70, 88, 108, 128, 146, 157], [388, 392, 387.6, 382.4, 379.6, 379])
    q.mix("#e9f8fd", .8 * step(4.4, 2.6, e) * step(-74, -80, y)), q.mix(SC[1], .85 * step(1, .3, np.abs(e - 4.4)) * step(-74, -80, y))


def gear_p(q):
    r = np.hypot(q.S - .5, q.T - .5) / .47
    a = np.arctan2(q.T - .5, q.S - .5)
    metal(q, *GOLD, 4, "#4d8f8c", .3)
    s = np.abs((a / math.tau * 8) % 1 - .5) * r                            # distance from the middle of a hole
    hole = step(.42, .44, r) * step(.70, .68, r) * step(.40 * 1, .385, np.abs((a / math.tau * 8) % 1 - .5) + .05 * .5 / np.maximum(r, .2))
    q.mix("#0f1d2b", hole), q.mix("#1d5f86", .6 * hole * step(.6, .45, r))
    for t, w in ((.42, .016), (.70, .016), (.80, .012), (.33, .014)):
        q.mix(GOLD[1], .95 * step(w * 1.9, w, np.abs(r - t))), q.mix(GOLD[2], .8 * step(w, w * .4, np.abs(r - t - w * 1.6)))
    q.mix(GOLD[2], .6 * step(.94, 1., r)), q.mix(GOLD[1], .8 * step(.012, .004, np.abs(r - .86)) * step(.25, .3, np.abs((a / math.tau * 12) % 1 - .5)))
    k = step(.024, .018, np.hypot((r - .75), ((a / math.tau * 24) % 1 - .5) / 24 * math.tau * r))
    q.mix(GOLD[1], k), glow(q, .8 * step(.03, .01, np.abs(r - .37)), LIT, None)


def gem_p(q):
    r, a = np.hypot(q.S - .5, q.T - .5) * 2, np.arctan2(q.T - .5, q.S - .5)
    q.base("#3fbdf2"), q.mix("#1474b4", .7 * (np.floor(a / math.tau * 8) % 2 == 0) * step(.5, .6, r)), q.mix("#eafcff", .9 * step(.55, .2, r) + .6 * step(.06, .02, np.abs(r - .57)))
    q.G[:] = .75 + .25 * step(.6, .2, r)


fin = lambda q: (q.base(ICE[0]), q.mix(ICE[1], .7 * step(.45, 1, q.T) + .5 * step(.3, .45, np.abs(q.S * 5 % 1 - .5))), q.mix("#effbff", .85 * step(.4, .0, q.T)))
PAINT = dict(neck=lambda q: scales(q, 410), coil=lambda q: scales(q, 760, 15, 5), tail=lambda q: scales(q, 330, 11, 7), fin=fin, ridge=fin, fluke=fin, head=head_p, brow=lambda q: (q.base(ICE[0]), q.mix(ICE[2], .7 * step(0, .8, q.N[:, 2])), q.mix(ICE[1], .7 * step(0, -.6, q.N[:, 2]))), jaw=lambda q: (tone(q, *SC, 8, 14, .8), q.mix("#cfeaf5", .6 * step(-.2, -.8, q.N[:, 2]))), maw=lambda q: (q.base("#5b3a78"), q.mix("#1c1030", step(.7, .1, q.T)), None),
             tooth=lambda q: bone(q, "#eef4f2", "#7f97a4", "#ffffff"), horn=lambda q: (bone(q, "#8d95a0", "#2f3641", "#d8dfe5", 9)), spike=lambda q: shard(q, .15), gear=gear_p, gem=gem_p)
qn, _ = even(NECK, 7)
qt, _ = even(TAIL, 5)
P = lambda a: tuple(float(x) for x in a[:3])
BONES = [("body", None, (0, 0, 20), (0, 0, 70))] + [(NK[i], NK[i - 1] if i else "body", P(qn[i]), P(qn[i + 1])) for i in range(6)] + [("head", "neck_06", P(qn[6]), (0, -157, 390)), ("jaw", "head", (0, -76, 388), (0, -142, 354))] + [(TL[i], TL[i - 1] if i else "body", P(qt[i]), P(qt[i + 1])) for i in range(4)]
make_serpent("frost_serpent", 450, (6000, 600), shape, PAINT, BONES, apart=("horn", "fin", "ridge", "spike", "fluke"))
