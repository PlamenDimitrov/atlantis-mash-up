"""Shared code of the Hinokawa enemies, on top of meridian_common: lacquered plates, samurai helmet, straw, guns, swords, flags,
boilers, demon faces and solid fire. Running this file makes the picture of all 18.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meridian_common import *

RED = ("#b23a2e", "#4a1412", "#f5957a")
LACQ = ("#474b58", "#17181f", "#9aa2b5")
INDIGO = ("#46598a", "#192340", "#93abdd")
CHAR = ("#454756", "#17181f", "#8b90a6")
STRAW = ("#c4a05c", "#604425", "#f3dca0")
WHITE_ = ("#e4dfd2", "#908a84", "#ffffff")
SKIN = ("#d9a07c", "#7c4a38", "#f8d3b2")
ONI = ("#c63a2c", "#561212", "#ff9a78")
ROPE = ("#b7985f", "#5c4226", "#ead09a")
GUNWOOD = ("#7a4428", "#36190f", "#b9774a")
FIRE = "#ff8a2a"


# ---------------------------------------------------------------- painters
def lames(q, col, n=5, lace="#d8b25a", w=14, seed=3, v=None, trim=GOLD, k=.9):
    """Lacquered armour plates laced together: n rows along T (or along v)."""
    metal(q, *col, seed, k=k)
    v = (q.T * n if v is None else v) % 1
    q.mix(col[2], .6 * step(.10, .17, v) * step(.36, .22, v)), q.mix(col[1], .6 * step(.7, .95, v))
    if lace:
        q.mix(lace, .85 * step(.15, .09, np.abs(q.S * w % 1 - .5)) * step(.46, .5, v) * step(.80, .76, v))
    q.mix(INK, .95 * step(.10, .04, np.minimum(v, 1 - v)))


def plate_edge(q, a=.94, b=.04, h=50, s=None, w=1.4):
    """Golden trims at the lower and upper edge, and at the sides (s: width of the piece)."""
    edge(q, (q.T - a) * h, w, *GOLD)
    if b:
        edge(q, (q.T - b) * h, w * .8, *GOLD)


def do_p(q, col, lace="#d8b25a", h=9., belly=None, gold=True):
    """A breastplate of rows, with a golden neckline."""
    lames(q, col, lace=lace, w=16, seed=2, v=(206 - q.z) / h)
    if belly:
        over(q, step(170, 169, q.z), lambda q: lames(q, belly, lace=None, seed=4, v=(206 - q.z) / h))
    if gold:
        edge(q, np.where(q.z > 180, np.hypot(q.x, (q.z - 214) * 1.1) - 15, 99), 1.3, *GOLD)
        edge(q, np.where(q.N[:, 1] < .2, np.hypot(np.abs(q.x) - 33, q.z - 186) - 13, 99), 1.1, *GOLD)


def straw_p(q, n=16, rows=3, seed=4):
    hair(q, STRAW, n, seed, rows, .8)
    q.mix(STRAW[1], .5 * step(.35, .47, np.abs(q.S * n * 3 % 1 - .5)))
    q.mix(STRAW[2], .5 * step(.75, 1, q.T))


def hat_straw(q, n=7):
    """A woven straw hat from kasa()."""
    tone(q, *STRAW, 4, 6, .5)
    q.mix(STRAW[1], .8 * step(.36, .47, np.abs(q.T * n % 1 - .5))), q.mix(STRAW[1], .55 * step(.40, .48, np.abs((q.S * 24 + q.T * .5) % 1 - .5)))
    q.mix(STRAW[2], .4 * step(.3, .9, q.N[:, 2]))


def rope_p(q, n=16, col=ROPE):
    tone(q, *col, 3, 6, .6)
    q.mix(col[1], .9 * step(.28, .44, np.abs((q.S * n + q.T * 1.) % 1 - .5))), q.mix(col[2], .5 * step(.2, .02, np.abs((q.S * n + q.T) % 1 - .5)))


def cord_p(q, n=20, col=ROPE):
    """A rope along T."""
    tone(q, *col, 3, 6, .6)
    q.mix(col[1], .9 * step(.26, .44, np.abs((q.T * n + q.S * 2) % 1 - .5)))


def chain_p(q, n=16, col=IRON):
    metal(q, *col, 4)
    q.mix(INK, .9 * step(.32, .44, np.abs(q.T * n % 1 - .5))), q.mix(INK, .8 * step(.10, .05, np.abs((q.S * 2) % 1 - .5)) * step(.3, .25, np.abs(q.T * n % 1 - .5)))


def seal_p(q, lit=1.):
    """A paper seal: a frame and a few strokes, glowing a little."""
    tone(q, "#f1ddb0", "#b58a55", "#fff8dc", 3, 5, .5)
    x, y = q.S - .5, q.T - .5
    k = np.zeros(len(x))
    for a in (((-.2, -.3), (.2, -.3)), ((0, -.36), (0, -.05)), ((-.2, -.1), (.22, -.14)), ((-.15, .08), (.18, .06)), ((.02, .02), (-.16, .34)), ((.02, .12), (.2, .34))):
        k = np.maximum(k, step(.05, .025, line(np.c_[x, y], a)[0]))
    k = np.maximum(k, step(.03, .015, np.abs(np.maximum(np.abs(x) / .9, np.abs(y)) - .43)))
    q.mix("#c23a1c", .95 * k)
    if lit:
        q.G[:] = lit * (.35 + .4 * k)


def emblem(q, x, y, r, c="#d2402a"):
    """A flame in a ring: the sign on the flags. x, y: place from its middle, y up."""
    d = np.hypot(x, y)
    q.mix(c, step(r * .62, r * .56, d) * step(r * .32, r * .38, d))
    f = r * .62 * (1 - (y / r - .2) * .85) * (1 + .35 * np.sin(y / r * 5))
    q.mix(c, step(.6, -.6, np.abs(x + .12 * r * np.sin(y / r * 4)) - f * .55) * step(r * .38, r * .45, y) * step(r * 1.35, r * 1.2, y))
    q.mix(c, step(r * .08, r * .04, np.abs(x)) * step(-.02 * r, .02 * r, y) * step(r * .3, r * .25, y)), q.mix(c, step(r * .08, r * .04, np.abs(y)) * step(-.02 * r, .02 * r, x) * step(r * .24, r * .2, x))


def flag_p(q, col=("#e6dcc2", "#9a8a6c", "#fffaea"), sign="#cf3f28", w=34, h=56, r=13):
    tone(q, *col, 4, 12, .6)
    q.mix(col[1], .5 * step(.55, .8, noise(q.P, 10, 9)) * step(.6, 0, q.T)), folds(q, 1.6, col[1], col[2], .35, 3)
    emblem(q, (q.S - .5) * w, (q.T - .52) * h, r, sign)


def flame_hem(q, at=.72, n=9, c="#f0a53a", c2="#ffe08a"):
    """Painted flames on the hem of a robe (no glow)."""
    s = q.S * n
    y = at + .10 * np.sin(s * math.tau) + .05 * np.sin(s * 2.3 * math.tau + 1) - .05 * np.abs(s % 1 - .5)
    q.mix(c, .95 * step(y, y + .02, q.T)), q.mix(INK, .7 * step(.02, .008, np.abs(q.T - y))), q.mix(c2, .7 * step(y + .10, y + .14, q.T))


def fire_t(q, tip="#ffe48c"):
    flame_p(q, "#e8481a", "#ff8a2a", tip)


def teal_t(q):
    flame_p(q, "#127f86", "#2cd3c4", "#d6fff6")


def face(q, L, r=1.12, **k):
    """man_p with dark pupils."""
    man_p(q, L, "#efe6da", 0, r, **k)
    dot(q, (4.7, -14.5, 241), 1.15, "#1a1216", 1., stretch=(1, 3, 1))


def oni_p(q, col, eye="#ffd23a", r=1.12, lips="#2a0d10", glows=1., hairs=None, tusks=True, mask=False):
    """An angry demon face with fangs. mask: the back of the head stays for hairs."""
    tone(q, *col, 1, 9, .85)
    head_space(q, r)
    f = step(0, -2, q.y)
    q.mix(col[1], .7 * step(1.2, .5, np.abs(np.abs(q.x) - 8 - .2 * (q.z - 236))) * f * step(240, 238, q.z))
    dot(q, (4.8, -14.5, 241), 4.6, col[1], .8, stretch=(1.3, 1, .9), soft=1.6)
    eyes(q, (5, -14.5, 241), 2.2, eye, "#fff6d0", stretch=(1.4, 2, .62), glows=glows, big=1.45)
    brush(q, [(1.2, -17, 242.2), (5, -15, 245), (10.5, -11, 248.6)], 2.2, col[1], 1.), brush(q, [(1.2, -17, 244.2), (5, -15, 247), (10, -11, 250.4)], 1., col[2], .9)
    brush(q, [(0, -17, 247), (0, -17, 251)], .9, col[1], .9)
    m = step(8.4, 7.4, np.abs(q.x)) * step(2.9, 2.3, np.abs(q.z - 231.6 + .035 * q.x ** 2)) * f
    q.mix(INK, m), q.mix("#f6ecd0", m * step(.40, .33, np.abs(np.abs(q.x) / 2.6 % 1 - .5)) * step(.5, .9, np.abs(q.z - 231.6 + .035 * q.x ** 2)) * step(2.5, 2.1, np.abs(q.z - 231.6 + .035 * q.x ** 2)))
    if tusks:
        for a, b in (((5.2, -15, 229.4), (5.9, -15.4, 235.6)), ((2.6, -16, 234.2), (2.6, -16.4, 230))):
            brush(q, [a, b], 1.35, "#fff4d6", 1.)
    if hairs:
        over(q, np.maximum(step(-2, 0, q.y), step(252, 253.4, q.z)), lambda q: coat(q, hairs, 4, (0, 0, 1), 1.6, .9))


# ---------------------------------------------------------------- pieces
FH = lambda h, r: 222 + (h - 222) * r


def kasa(m, r=1.12, wide=34, z=246., top=268., part="kasa", n=16, sag=.42):
    """A wide pointed hat."""
    f = lambda h: FH(h, r)
    m.limb(part, [(0, -2.6 * r, f(top), 1.6, 1.6, "head"), (0, -2.6 * r, f(top - (top - z) * sag), wide * .5, wide * .5, "head"), (0, -2.6 * r, f(z), wide, wide, "head")], n, plane=(0, 0, -1), both=True, caps=(1, None), size=(190, 70), fn=6 if m.far else 8, fr=[0, 2], big=1.2)


def kabuto(m, r=1.14, n=14, low=226., wide=1., wings=True):
    """Samurai helmet: bowl, peak, neck guard of plates, turned-back ears. The face stays open."""
    f = lambda h: FH(h, r)
    crown(m, [(247, 14.8, 14.6, 17), (255, 14.4, 14.4, 16.8), (263, 11, 11.6, 13), (268, 5.4, 6, 6.6)], r, part="bowl", top=2.6, n=n, fr=[0, 2], size=(110, 44), fn=6)
    m.limb("peak", [(0, -4 * r, f(251), 15.4 * r, 12.6 * r, "head", dict(bb=4)), (0, -5 * r, f(247), 17 * r, 19 * r, "head", dict(bb=4))], 8, plane=(0, 0, -1), arc=(-86, 86), both=True, size=(60, 18), skip=True)
    m.limb("shikoro", [(0, -2.6 * r, f(251), 15 * r, 13 * r, "head", dict(bb=17 * r)), (0, -1 * r, f(239), 21 * r * wide, 14 * r, "head", dict(bb=23 * r)), (0, 1 * r, f(low), 26 * r * wide, 15 * r, {"head": .7, "neck_01": .3}, dict(bb=28 * r))], n, plane=(0, 0, -1), arc=(54, 306), both=True, size=(150, 50), fn=6, fr=[0, 2])
    if wings:
        m.dish("ear", (17.5 * r * wide, -12.5 * r, f(243)), (.42, -.9, .1), 0, 0, 1.6, on("head"), corners=[(-5 * r, -8 * r), (-5 * r, 8 * r), (7 * r, 9 * r), (8 * r, -5 * r)], rings=(0, 1), lip=1, back=True, mirror=True, skip=True, size=(24, 24))


HORN = [(2, -2), (10, 1), (18, 9), (23, 22), (23, 36), (28, 50), (19, 45), (15, 33), (15.5, 22), (11, 13), (4, 8)]


def maedate(m, r=1.14, s=1., part="crest", pts=HORN, disc=6.4, teeth=True, z=252.):
    """The golden crest: two flat horns and a disc."""
    f = lambda h: FH(h, r)
    p = pts if not m.far else [pts[0], pts[2], pts[4], pts[5], pts[7], pts[9]]
    m.slab(part, [(x * s, y * s) for x, y in p], (0, -17.6 * r, f(z)), (1, 0, 0), (0, -.10, 1), 2.6, on("head"), mirror=True, mid=(17 * s, 20 * s), size=(50, 90), big=1.2)
    if disc:
        (gear if teeth else m.dish)(*((m, "sun", (0, -19 * r, f(z + 3)), (0, -1, .12), disc * r, on("head"), 9, 2, 3) if teeth else ("sun", (0, -19 * r, f(z + 3)), (0, -1, .12), disc * r, disc * r, 2, on("head"))), **({} if teeth else dict(n=9, rings=(0, 1), lip=3, skip=True)))


def sode(m, r=1., high=44, c=(35, 3, 213), out=17., part="sode", skip=False):
    """Hanging shoulder plates."""
    x, y, z = c
    U = {"clavicle_l": .4, "upperarm_l": .6}
    m.limb(part, [(x, y, z, 12.5 * r, 7 * r, "clavicle_l", dict(bb=8)), (x + 9 * r, y, z - 5 * r, 16 * r, 8 * r, U, dict(bb=11)), (x + out * r, y, z - high * r, 17.5 * r, 7 * r, "upperarm_l", dict(bb=11))], 7, up=(1, 0, .3), plane=None, mirror=True, caps=(None, None) if m.far else (1, 0), e=.62, size=(60, 70), fn=3 if m.far else 4, fr=[0, 2] if m.far else [0, 1, 2], skip=skip, big=1.2)


def kusazuri(m, w=1., d=1., low=100, n=14, part="kusa", jag=0, top=150, flare=1., fn=6, skip=False):
    """The armour skirt."""
    skirt(m, [(top, -2, 25 * w, 20 * d, 19 * d), ((top + low) / 2, -2.5, 30 * w * flare, 23.5 * d, 23.5 * d), (low, -3, 35 * w * flare, 26.5 * d, 27 * d)], n, part=part, jag=jag, fn=fn, skip=skip)


def hakama(m, r=1., low=52, part="hakama", n=9):
    """Wide trousers, tied under the knee."""
    T, K = "thigh_l", "calf_l"
    m.limb(part, [(13, -1.5, 130, 13 * r, 15 * r, {"pelvis": .5, T: .5}), (16, -3, 104, 16 * r, 17 * r, T), (18.6, -4.5, 76, 16.5 * r, 17.5 * r, {T: .7, K: .3}), (18.4, -2, low + 8, 14 * r, 14.6 * r, K), (18, -.6, low, 8.6 * r, 9.4 * r, K)], n, mirror=True, caps=(None, None) if m.far else (None, 0), size=(90, 80), fn=3 if m.far else 4, fr=[0, 3] if m.far else [0, 2, 4])


def shins(m, r=1., n=7, part="leg", fr=(3, 6)):
    """The legs; under hakama() only the lower half is needed far away."""
    legs(m, r, n, part=part, low=1.12, fr=fr if m.far else (0, 3, 6))


def katana(m, w, o, D, flat, long=112, wide=5., part="blade", grip=16, tsuba=7., curve_=.10, hilt="hilt", hands=1.):
    """A curved sword from the fist along D; flat: where its broad side looks."""
    D = unit(D)
    N = unit(np.array(flat, float) - D * np.array(flat, float).dot(D))
    X = unit(np.cross(D, N))
    T = np.linspace(0, 1, 3 if m.far else 6)
    c = lambda t: curve_ * long * (t ** 2)
    a = [(-wide * .5 + c(t), 9 + (long - 9) * t * 1) for t in T]
    b = [(wide * .5 + c(t), 9 + (long * (.87 if t == 1 else 1) - 9) * t) for t in T[::-1]]
    m.slab(part, a + b, o, X, D, 1.5, on(w), mid=(c(.5), long * .5), size=(26, long * 1.1))
    m.limb(hilt, [(*(o + D * t), 2.5 * hands, 2.2 * hands, w) for t in (-grip, 8)], 6, up=tuple(N), caps=(1.5, 0), size=(18, 34), skip=m.far and long < 120, fn=3, fr=[0, 1])
    m.dish("tsuba", o + D * 9, D, tsuba, tsuba, .8, on(w), n=8, rings=(0, 1), back=True, lip=.6, skip=True, size=(20, 20))


def sheath(m, pts=((25, -16, 156), (30, 2, 136), (36, 34, 112), (40, 62, 98)), r=3.4, w="pelvis", part="sheath"):
    """An empty sheath on the left hip."""
    m.limb(part, [(*p, r * .8, r * 1.15, w) for p in curve(pts, 5)], 6, up=(0, 0, 1), caps=(0, 1), size=(26, 100), skip=True)


def gun(m, w, o, D, s=1., front=(0, -1, 0), skip=False, lock=True):
    """A matchlock held at o, its barrel along D; front: the side of the barrel."""
    D = unit(D)
    F = unit(np.array(front, float) - D * np.array(front, float).dot(D))
    p = lambda t, y=0.: o + D * t * s - F * y * s
    if m.far and skip:
        return
    m.limb("stock", [(*p(t, y), a * s, b * s, w) for t, y, a, b in ((-128, 6, 4, 11), (-100, 4, 4, 8.4), (-78, 1, 3.4, 5.2), (-20, 0, 3.6, 5), (62, 0, 3, 3.6))], 6, up=tuple(F), caps=(0, 0) if m.poor or not m.far else (None, None), size=(44, 200), fn=3, fr=[0, 2, 4] if m.poor else [0, 4])
    m.limb("barrel", [(*p(t, -4), r * s, r * s, w) for t, r in ((-64, 2.6), (82, 2.6), (83, 3.8), (92, 3.8))], 6, up=tuple(F), caps=(None, 0), size=(18, 130), skip=True)
    if lock:
        Q = np.cross(D, F)
        m.limb("lock", [(*(p(-62, 1) + Q * 3.4 * s), 1.6 * s, 3 * s, w), (*(p(-44, -1) + Q * 3.8 * s), 1.8 * s, 4 * s, w), (*(p(-38, -9) + Q * 3.8 * s), 1.2 * s, 1.6 * s, w)], 5, up=tuple(F), caps=(1, 1), size=(16, 20), skip=True)


def stock_p(q):
    wood(q, *GUNWOOD)
    for t in (.02, .53, .72, .9):
        edge(q, (q.T - t) * 200, 2., *GOLD)
    q.mix(GOLD[0], .9 * step(3.4, 2.6, np.abs(np.hypot((q.S % .5 - .25) * 40, (q.T - .09) * 180) - 5)) * step(.2, .16, q.T))


GUN = dict(stock=stock_p, barrel=lambda q: (metal(q, *IRON, 4), [edge(q, (q.T - t) * 130, 1.2, *GOLD) for t in (.3, .6, .93)], q.mix(INK, step(.985, .99, q.T))), lock=lambda q: metal(q, *BRASS, 3))


def flag(m, a, b, w=34, h=56, side=1, part="flag", bar=4, out=(1, 0, 0), skip=False):
    """A flag on a pole from a to b, hanging from a cross bar along out."""
    a, b, X = np.array(a, float), np.array(b, float), unit(out) * side
    D = unit(b - a)
    X = unit(X - D * X.dot(D))
    S5 = "spine_05"
    m.limb("pole", [(*a, 1.9, 1.9, S5), (*b, 1.7, 1.7, S5)], 5, up=(0, -1, 0), caps=(None, None) if m.far else (1, 1), size=(14, 130), fn=3, fr=[0, 1])
    o = b - D * 7
    m.limb("pole", [(*(o - X * bar), 1.6, 1.6, S5), (*(o + X * (w + 3)), 1.6, 1.6, S5)], 5, up=(0, 0, 1), caps=(1, 1), size=(14, 130), skip=True)
    N = np.cross(X, D)
    pts = [(1.5, 0), (w, 0), (w - 1, -h * .5), (w + 1, -h * .93), (w * .72, -h), (w * .42, -h * .94), (1.5, -h)]
    m.slab(part, pts if not m.far else [(1.5, 0), (w, 0), (w, -h), (1.5, -h)], o - D * 1, X, D, .8, on(S5), mid=(w * .5, -h * .5), size=(60, 96), big=1.2)


pole_wood = lambda q: (wood(q, "#6b442c", "#2f1b12", "#a8754e"), [edge(q, (q.T - t) * 130, 1.2, *GOLD) for t in (.05, .95)])


def boiler(m, y=38., z0=146., z1=208., r=22., part="boiler", win=9., n=14, dome=10):
    """A brass boiler on the back."""
    S5 = "spine_05"
    m.limb(part, [(0, y, z, a, a, S5) for z, a in ((z0 - 7, r * .55), (z0, r), (z1, r), (z1 + dome * .7, r * .72), (z1 + dome, r * .3))], n, up=(0, 1, 0), plane=(0, 0, 1), caps=(None, 1) if m.far else (1, 1.5), size=(150, 90), big=1.1, fn=5 if m.far else 7, fr=[0, 2] if m.far else [0, 1, 2, 4])
    if win:
        m.dish("window", (0, y + r + .5, (z0 + z1) / 2 + 3), (0, 1, .08), win, win, 2, on(S5), n=12, rings=(0, .7, 1), lip=5, size=(40, 40), skip=m.far, fn=5)


def boiler_p(q, L):
    metal(q, "#c08d3e", "#4f3218", "#ffe3a0", 4, "#6b5a3a", .2)
    for t in (.12, .40, .74):
        edge(q, (q.T - t) * 90, 1.8, *GOLD), rivets(q, q.S * 150, (q.T - t - .05) * 90, 12.5, 1.7, GOLD[1])
    q.mix("#2a1a10", .5 * step(.35, .7, noise(q.P, 9, 6)) * step(.3, .0, q.T))


def window_p(q):
    r, a = disc(q)
    metal(q, *BRASS, 3), q.mix(INK, step(.70, .66, r))
    glow(q, step(.62, .58, r) * step(.30, .24, np.abs((q.S * 7) % 1 - .5)), FIRE, "#ffe9a0", .95), rivets(q, a * 8, (r - .85) * 9, 8 * math.tau / 8, 1., GOLD[1])


def beads(m, w=1., n=14, r=3.2, z=(217, 188), y=(9, -23), part="beads", skip=True):
    """A necklace of big beads round the neck, lying on the chest."""
    p = []
    for a in np.linspace(0, math.tau, n + 1):
        c = (1 - math.cos(a)) / 2
        p.append((math.sin(a) * 19 * w * (1 - .15 * c), y[0] + (y[1] - y[0]) * (c ** .8), z[0] + (z[1] - z[0]) * c ** 1.5, r, r, "spine_05"))
    m.limb(part, p, 5, up=(0, 0, 1), size=(20, 140), skip=skip)


def beads_p(q, n=26, col=("#7d4a2c", "#2f170f", "#c68a5c")):
    tone(q, *col, 3, 5, .6)
    u = np.abs(q.T * n % 1 - .5)
    q.mix(INK, .95 * step(.36, .47, u)), q.mix(col[2], .8 * step(.2, .05, u) * step(.2, .7, q.N[:, 2] * .6 - q.N[:, 1] * .4))


def rope_belt(m, w=1., d=1., z=149, high=9, tails=True, part="belt", knot=True):
    belt(m, w, d, False, z, high)
    if knot:
        for a, l in ((-5, 26), (5, 22)):
            m.limb("knot", [(a * .3, -24 * d, z + 2, 3.4, 3, "pelvis"), (a, -26.5 * d, z - 5, 3.6, 2.4, "pelvis"), (a * 1.4, -28.5 * d, z - l, 4, 2, {"pelvis": .7, "thigh_l": .15, "thigh_r": .15})], 5, up=(0, -1, 0), caps=(1, 0), size=(18, 34), skip=True)


def horns(m, pts, r=1.12, part="horn", n=6, skip=False):
    """Horns on the head, points in the plain head's place."""
    m.horn(part, [(x * r, (y + 2.6) * r - 2.6 * r, FH(z, r), a * r) for x, y, z, a in pts], on("head"), n=n, size=(26, 50), skip=skip, fr=[0, len(pts) - 1] if m.far else [0, len(pts) // 2, len(pts) - 1])


ONI_H = [(8, -11, 251, 4.4), (12, -14, 260, 3.8), (14.5, -13, 270, 2.6), (13, -10, 281, .3)]
horn_p = lambda q: (bone(q, "#d9c9a0", "#5a4630", "#fff6da", 6), q.mix("#3a2a20", .7 * step(.85, 1, q.T)))


def mane(m, r=1.14, part="mane", z=226., back=20., fl=True, n=11):
    """Long hair at the sides and the back of the head."""
    f = lambda h: FH(h, r)
    m.limb(part, [(0, -1, f(269), 7 * r, 8 * r, "head", dict(bb=8 * r)), (0, -1, f(258), 15.4 * r, 13.6 * r, "head", dict(bb=19 * r)), (0, 0, f(243), 17.6 * r, 10 * r, "head", dict(bb=back * r)), (0, 2, f(z), 16 * r, 5 * r, {"head": .75, "neck_01": .25}, dict(bb=back * r))], n, plane=(0, 0, -1), arc=(46, 314), both=True, caps=(None, None) if m.far else (3, None), jag=7, size=(120, 56), fn=5 if m.far else 6, fr=[1, 3] if m.far else [0, 1, 3])


def spikes(m, items, r=1.14, part="lock_", w="head"):
    """Pointed locks of hair: (from, to, width), mirrored when x is not 0."""
    for a, b, k in items:
        a, b = np.array(a, float), np.array(b, float)
        g = lambda p: (p[0] * r, p[1] * r, FH(p[2], r))
        d = b - a
        flame(m, part, [(*g(a - d * .15), k * r), (*g(a + d * .45), k * .85 * r), (*g(b), .3)], w, up=(0, 1, .3) if abs(d[0]) > abs(d[1]) else (1, 0, 0), thin=.5, n=5, mirror=a[0] != 0, size=(24, 34), skip=True)


def circle(m, part, c, N, R, r, w, n=12, k=5, a0=0., a1=360., size=(20, 160), skip=False, fr=None, up0=(0, 0, 1), caps=(None, None)):
    """A ring, or a part of one (degrees from up0)."""
    N = unit(N)
    v = unit(np.array(up0, float) - N * np.array(up0, float).dot(N))
    u = np.cross(v, N)
    c = np.array(c, float)
    m.limb(part, [(*(c + (v * math.cos(rad(a)) + u * math.sin(rad(a))) * R), r, r, w) for a in np.linspace(a0, a1, n + 1)], k, up=tuple(N), size=size, skip=skip, fn=3, fr=fr, caps=caps)


def reposed(at, longer=lambda n: 1.):
    """The hound's skeleton with its joints at other places; directions and rolls stay. at(name, head) -> head in model units."""
    old = lab.skeleton

    def skeleton(kind, k, joints):
        arm = old(kind, k, joints)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        new = {}
        for b in arm.data.edit_bones:
            h = np.array(at(b.name, np.array(b.head) / k), float) * k
            new[b.name] = (V(h), V(h) + (b.tail - b.head) * longer(b.name), b.roll)
        for b in arm.data.edit_bones:
            b.use_connect = False
        for b in arm.data.edit_bones:
            b.head, b.tail, b.roll = new[b.name]
        bpy.ops.object.mode_set(mode="OBJECT")
        return arm
    return skeleton


if __name__ == "__main__":
    lab.max = lambda *a: {(330., 330.): 385., (330., 470.): 560.}.get(a) or max(*a)          # all_sheet: higher rows
    all_sheet([[(n, 0) for n in ("ashigaru_gunner", "lantern_ghost", "ronin", "kitsune_inquisitor", "kappa", "steam_oni")],
               [(n, {"spider_bride": 25, "nine_tail_fox": 40}.get(n, 0)) for n in ("matchlock_captain", "tengu_swordmaster", "spider_bride", "bell_monk", "nine_tail_fox", "bamboo_shinobi", "clockwork_samurai", "thunder_drummer")],
               [(n, 50 if n == "river_dragon" else 0) for n in ("bone_giant", "river_dragon", "lady_of_the_red_moon", "demon_shogun")]], os.path.join(HERE, "hinokawa_all.png"))
