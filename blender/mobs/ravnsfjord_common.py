"""Shared code of the Ravnsfjord enemies, on top of cinder_common: ice, fur, runes, chain mail, feathers, beards, Viking helmets,
axes, round shields, a small rider (`mini`) and the serpent's own skeleton (`make_serpent`).
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cinder_common as cin
from cinder_common import *

lab = cin.lab
ICE = ("#5fb2da", "#1f5c8a", "#d6f3ff")
LIT, LIT_L = "#4cc6f4", "#dcfbff"
WHITE = ("#b2c4d3", "#516a84", "#f0f7fb")
PALE = ("#cbbca2", "#75624e", "#f5ecd8")
BROWN = ("#6e4b34", "#2e1c16", "#a67b52")
GREY = ("#626b7a", "#252a36", "#a3aebd")
STEEL = ("#6c7580", "#282e37", "#c0ccd4")
DARK = ("#474d58", "#1a1e26", "#8c97a4")
HIDES = ("#6a4631", "#2b1a14", "#a07350")
MAN = ("#c98e6c", "#703f31", "#f4c9a5")
DEAD = ("#5b91b1", "#234a68", "#a9d6e6")
RAVEN = ("#343949", "#11131b", "#707c98")
C = right(HAND)


# ---------------------------------------------------------------- painters
def ice_p(q, lit=0., size=12, seed=3, col=ICE):
    """Cut ice: big planes in their own tone with light edges. lit: how much it glows."""
    P = np.c_[q.x + .7 * q.y, q.z + .45 * q.y]
    d, who = cracks(P, size, seed)
    q.base(col[0])
    q.mix(col[1], .75 * step(.55, .8, who))
    q.mix(col[2], .55 * step(.32, .12, who))
    q.mix(col[2], .5 * step(.35, .9, q.N[:, 2]))
    q.mix(col[1], .55 * step(-.1, -.8, q.N[:, 2]))
    q.mix(col[2], .85 * step(1., .25, d))
    q.mix("#ffffff", .7 * step(.72, .8, noise(q.P * (1, 1, .3), 2.2, seed)))
    if lit:
        q.mix(LIT, .35 * lit)
        q.G[:] = np.maximum(q.G, lit * (.55 + .45 * step(.6, .1, who)))


def shard(q, lit=0.):
    """A crystal from m.crystal: five faces, dark root, light tip."""
    crystal(q, ICE[0], ICE[1], ICE[2], 0)
    q.G[:] = lit * (.4 + .6 * q.T)


def coat(q, col, seed=2, tilt=(0, 1, 0), size=2., k=.5):
    """Short fur on a body; hair along tilt."""
    tone(q, *col, seed, 11, .9)
    fur(q, col[1], col[2], seed, k, size, tilt)


def hair(q, col, n=20, seed=8, rows=4, k=.65):
    """Long fur in tufts that overlap; hair along T, n tufts round."""
    q.base(col[0])
    s = noise(np.c_[q.S * n * 3, q.T * 9, 0 * q.S], 1.6, seed)
    q.mix(col[1], .8 * step(.55, .75, s)), q.mix(col[2], .8 * step(.44, .26, s))
    u = q.S * n
    t = (q.T * rows + noise(np.c_[np.floor(u) * 7, 0 * u, 0 * u], 1.2, seed + 2) * 3 + .5 * np.abs(u % 1 - .5)) % 1
    q.mix(col[1], k * step(.8, 1, t) * step(.5, .3, np.abs(u % 1 - .5)))
    q.shade(.86 + .2 * step(-.5, .6, q.N[:, 2]))


def beard_p(q, col=("#c9d2d8", "#6b7a88", "#ffffff"), n=11, knots=()):
    """Strands along T with a moustache on top; knots: rings of a braid."""
    q.base(col[0])
    s = np.abs((q.S * n + .4 * np.sin(q.T * 8 + q.S * 7)) % 1 - .5)
    q.mix(col[1], .85 * step(.32, .47, s)), q.mix(col[2], .7 * step(.18, .03, s))
    q.mix(col[1], .7 * step(.75, 1., q.T))
    x = np.abs(q.S - .5)
    d = np.abs(q.T - (.10 + 1.4 * x))
    q.mix(col[2], .7 * step(.05, .02, d) * step(.2, .16, x)), q.mix(col[1], .9 * step(.02, .008, np.abs(d - .06)) * step(.2, .16, x))
    for t in knots:
        q.mix(INK, step(.05, .04, np.abs(q.T - t))), q.mix("#9aa6ae", step(.035, .025, np.abs(q.T - t)))


def mail(q, uv=None, size=4.2, col=DARK, seed=5):
    """Chain mail: rows of small rings."""
    metal(q, *col, seed)
    uv = around(q) if uv is None else uv
    v = uv[:, 1] / size * 1.5
    row = np.floor(v)
    r = np.hypot((uv[:, 0] / size + .5 * (row % 2)) % 1 - .5, (v % 1 - .5) * .8)
    q.mix(col[1], .75 * step(.24, .14, r) + .7 * step(.42, .5, r))
    q.mix(col[2], .6 * step(.1, .03, np.abs(r - .32)) * step(-.1, .4, v % 1 - .4))


def plumes(q, col=RAVEN, nx=9, ny=6, seed=4):
    """Feathers that overlap like tiles, points down (T)."""
    tone(q, *col, seed, 9, .6)
    v = q.T * ny
    odd = np.floor(v) % 2
    x = np.abs((q.S * nx + .5 * odd) % 1 - .5)
    k = (v - .55 * (.5 - x)) % 1
    q.mix(col[1], .95 * step(.16, .02, k)), q.mix(col[2], .75 * step(.70, .95, k) * step(.5, .3, x))
    q.mix(col[2], .5 * step(.05, .02, x) * step(.3, .5, k))
    q.mix(col[1], .4 * step(.3, .45, np.abs((q.S * nx * 5 + v * 1.5) % 1 - .5)) * step(.2, .5, k))


def feather(q, col=RAVEN, tip=None):
    """One big feather from m.slab: T = 1 at the root end of the picture is up to the shape, the shaft lies at S = .5."""
    x = np.abs(q.S - .5)
    q.base(col[0])
    q.mix(col[2], .5 * step(.42, .5, x) + .45 * step(.25, .05, x))
    q.mix(col[1], .7 * step(.28, .45, np.abs((q.T * 13 + x * 7) % 1 - .5)))
    q.mix(col[2], step(.035, .015, x)), q.mix(col[1], .6 * step(.5, 0, q.T))
    if tip:
        q.mix(tip, .6 * step(.7, 1, q.T))


GLYPHS = [[[(0, -1), (0, 1)], [(-.5, .4), (0, 1), (.5, .4)]], [[(-.55, -1), (.5, .25), (0, 1), (-.5, .25), (.55, -1)]], [[(-.4, -1), (-.4, 1), (.45, .5), (-.4, 0), (.45, -.5), (-.4, -1)]], [[(0, -1), (0, 1)], [(-.55, 1), (0, .1), (.55, 1)]],
          [[(.45, 1), (-.35, .3), (.35, -.3), (-.45, -1)]], [[(-.6, -1), (.6, -1), (.6, .9), (-.6, .9), (-.6, -.45), (.15, -.45), (.15, .35)]], [[(-.45, -1), (-.45, 1), (.45, .45), (-.45, 0), (.5, -1)]]]


def runes(q, P, places, w=.9, k=1.):
    """Glowing signs. P: flat places (n, 2); places: (u, v, height, number of the sign)."""
    for u, v, h, g in places:
        for pts in GLYPHS[g]:
            d, _ = line(P, [(u + a * h * .5, v + b * h * .5) for a, b in pts])
            q.mix("#12395c", .75 * k * step(w + 2.2, w + .3, d))
            glow(q, k * step(w + .4, w * .35, d), LIT, LIT_L)


def head_space(q, r):
    """Paint points of human_head(m, r), as if r were 1."""
    q.P = (q.P - (0, 0, 222)) / r + (0, 0, 222)
    q.x, q.y, q.z = q.P.T


def viking(q, L, eye="#3f6f9a", glows=0., r=1., cap=True, mask=True, lips="#8a4a40", old=False, hairs=("#aab4bc", "#5d6a76", "#e6edf1")):
    """A face, the helmet above it and iron rings round the eyes."""
    L.skin(q)
    head_space(q, r)
    human_face(q, L.K[1], L.K[2], eye, glows, lips, r=1.8)
    if old:
        for a, b in (((2.5, -16, 250), (9, -13, 250.6)), ((2, -16, 253), (8, -13, 253.6)), ((8.6, -12, 237), (11, -8, 234))):
            brush(q, [a, b], .7, L.K[1], .7)
    if hairs:
        over(q, np.maximum(step(-1, 1, q.y), step(250, 253, q.z) * 0), lambda q: coat(q, hairs, 4, (0, 0, 1), 1.6, .9))
    f = step(.3, 0, q.N[:, 1])
    if mask:
        d = np.hypot((np.abs(q.x) - 5) / 1.15, q.z - 241.2)
        k = f * step(3.6, 4.1, d) * step(6.4, 5.9, d) * step(233, 235, q.z)
        over(q, k, L.metal)
        q.mix(INK, .85 * f * (step(.7, .3, np.abs(d - 3.7)) + step(.7, .3, np.abs(d - 6.3))) * step(234, 236, q.z))
    if cap:
        over(q, step(244.6, 245.4, q.z), L.metal)
        q.mix(INK, .8 * step(.8, .3, np.abs(q.z - 244.8)))


def cap_p(q, L, ribs=True):
    """The dome of a Viking helmet: a rim with rivets and two bands across."""
    L.metal(q, 4)
    if ribs:
        for d in (np.abs(q.x), np.where(q.T > .3, np.abs(q.y + 2), 99)):
            L.trim(q, d, 1.7)
    L.trim(q, (q.T - .24) * 26, 2.2)
    rivets(q, q.S * 90, (q.T - .24) * 26, 9, .9, L.R[1])


def planks(q, L, r, lit=False, wood_=("#7a5236", "#37211a", "#ab7c54"), cross=True):
    """A round wooden shield with iron rim and bands."""
    x, y = (q.S - .5) * 2 * r / .94, (.5 - q.T) * 2 * r / .94
    tone(q, *wood_, 6, 10, .5)
    g = noise(np.c_[x, y * .15, 0 * x], 1.7, 5)
    q.mix(wood_[1], .6 * step(.58, .74, g)), q.mix(wood_[2], .5 * step(.4, .26, g))
    q.mix(INK, .9 * step(.8, .3, np.abs((x / 10.5 + .5) % 1 - .5) * 10.5))
    if cross:
        for d in (x, y):
            over(q, step(3.2, 2.8, np.abs(d)), L.metal), q.mix(INK, .85 * step(.6, .2, np.abs(np.abs(d) - 3.2)))
            rivets(q, x + y, d, 8.5, .9, L.R[1])
    d = np.hypot(x, y)
    over(q, step(r - 5, r - 4.6, d), L.metal), q.mix(INK, .9 * step(.7, .2, np.abs(d - r + 4.8)))
    rivets(q, np.arctan2(y, x) * r, d - r + 2.2, r * math.tau / 18, 1.1, L.R[1])


def pole_p(q, L, wraps=(.3, .45), lit=False):
    wood(q, "#6b4630", "#2d1a13", "#9c6f4a")
    k = step(wraps[0], wraps[0] + .01, q.T) * step(wraps[1], wraps[1] - .01, q.T)
    over(q, k, L.hide), q.mix(L.H[1], .85 * k * step(.25, .42, np.abs((q.T * 40 + q.S) % 1 - .5)))
    over(q, np.minimum(1, step(.05, .04, q.T) + step(.94, .95, q.T)), L.metal)


def axe_p(q, L, sign=None):
    """An iron axe blade: the edge is at S = 1."""
    L.metal(q, 3)
    q.mix(L.M[2], .85 * step(.72, .92, q.S)), q.mix(INK, .7 * step(.02, .006, np.abs(q.S - .72)))
    if sign is not None:
        runes(q, np.c_[q.S * 28, -q.T * 38], [(12, -16, 10, sign)], .8)


def ice_axe(q):
    ice_p(q, .55, 9)
    q.mix(LIT_L, .8 * step(.78, .98, q.S)), q.mix(ICE[1], .5 * step(.35, .05, q.S))
    q.G[:] = np.maximum(q.G, step(.75, 1, q.S))


# ---------------------------------------------------------------- pieces
def cap(m, r=1., z=246., peak=4.5, n=12, part="cap", dy=0.):
    """The dome of an open helmet over human_head."""
    f = lambda h: 222 + (h - 222) * r
    st = [(z + .8, 11., 11.2, 13.2), (z, 13.4, 14., 15.8), (z + 5, 13.2, 13.6, 15.6), (z + 10.5, 10.8, 11.2, 12.8), (z + 15, 6.2, 6.4, 7.4)]
    m.limb(part, [(0, -2.6 * r + dy, f(h), a * r, b * r, "head", dict(bb=c * r)) for h, a, b, c in st], n, plane=(0, 0, 1), caps=(None, peak * r), size=(96, 44), skip=True)


def bull_horns(m, pts, r=1., n=6, part="horn", far=(0, 2, 5)):
    m.horn(part, curve(pts, 6), on("head"), n=n, size=(24, 48), fr=list(far))


def beard(m, r=1., long=34, wide=1., n=9, part="beard", out=0., skip=False, dy=0.):
    W = {"head": .85, "neck_02": .15}
    st = [(-5.4, 235, 11.4, 11.6), (-8, 226, 12.6 * wide, 12.6), (-12.5 - out * .5, 226 - long * .45, 12 * wide, 11), (-16 - out, 226 - long * .8, 7.4 * wide, 7), (-18 - out, 226 - long, .5, .5)]
    m.limb(part, [(0, y * r + dy, 222 + (z - 222) * r, a * r, b * r, W) for y, z, a, b in st], n, plane=(0, 0, -1), size=(64, 62), caps=(1, None), fn=4, fr=[0, 3, 4] if not m.poor else [0, 4], skip=skip)


def fur_collar(m, w=1., d=1., low=202, jag=8, n=12, part="collar", fn=6, skip=False, arc=None, up=(0, -1, 0)):
    m.limb(part, [(0, 1, 222, 14, 12, None, dict(bb=15)), (0, 1, 216, 25 * w, 17 * d, None, dict(bb=21 * d)), (0, 1, low, 34 * w, 20 * d, None, dict(bb=27 * d))], n, W=torso_w, plane=(0, 0, -1), up=up, jag=jag, both=True, arc=arc, size=(120, 36), fn=fn, fr=[0, 2], skip=skip)


def cuffs(m, z=52, r=11., part="cuff", n=7):
    """Fur rings at the top of the boots."""
    m.limb(part, [(17.7, -1.4, z + 5, r * .8, r * .84, "calf_l"), (17.8, -1, z + 1, r, r * 1.06, "calf_l"), (18, -.4, z - 6, r * .86, r * .95, "calf_l")], n, plane=(0, 0, -1), mirror=True, caps=(-1, -1), size=(66, 14), skip=True)


def bracers(m, r=9., part="cuff", at=0., n=7):
    """Fur rings at the elbow end of the forearm."""
    a = np.array((52.5, -3.5, 163.5)) + FORE * at
    m.limb(part, [(*(a + FORE * t), k * r, k * r, "lowerarm_l") for t, k in ((-3, .85), (0, 1), (5, .82))], n, mirror=True, caps=(-1, -1), size=(66, 14), skip=True)


def ices(m, items, part="ice"):
    """Crystals: (from, to, radius, bone, mirrored, in the far model)."""
    for a, b, r, w, mir, far in items:
        m.crystal(part, a, b, r, on(w), mirror=mir, skip=not far)


def axe(m, w, grip, D, B, up=44., down=22., r=2.3, k=1., part="axe", pole="pole", back=False, thick=2.6):
    """An axe from the fist along D, its edge towards B."""
    D = unit(D)
    B = unit(np.array(B, float) - D * np.array(B, float).dot(D))
    top = up + 9 * k
    m.limb(pole, [(*(grip + D * t), a, a, w) for t, a in ((-down, r * 1.5), (-down + 5, r * 1.5), (-down + 6, r), (top, r))], 6, up=tuple(B), caps=(None, None) if m.poor else (1, 1), size=(18, 120), fn=3, fr=[0, 3])
    pts = [(-3, -6), (-3, 7), (6, 6), (14, 15), (20, 16), (24.5, 2), (24, -13), (17, -24), (12, -11), (5, -6)]
    if m.far:
        pts = [(-3, -6), (-3, 7), (19, 16), (25, -4), (16, -24)]
    m.slab(part, [(x * k, y * k) for x, y in pts], grip + D * up, B, D, thick * k ** .5, on(w), mid=(10 * k, -1 * k), size=(40, 56))
    return grip + D * up, B, D


SHIELD_N = unit((.46, -.87, .18))


def round_shield(m, r=34., n=14, at=8., big=1.2, N=SHIELD_N, off=(2, 0, 0)):
    c = HAND + N * at + np.array(off, float)
    m.dish("shield", c, N, r, r, r * .2, on("hand_l"), n=n, rings=(0, .5, 1), lip=3, back=not m.far, fn=6 if m.poor else 8, big=big)
    m.dish("boss", c + N * r * .16, N, r * .24, r * .24, r * .13, on("hand_l"), n=8, rings=(0, .7, 1), lip=2, skip=True, size=(20, 20))


def staff(m, pts, w="hand_r", n=6, part="staff", size=(24, 230), fr=None, count=13, knots=.14):
    """A crooked staff through points (x, y, z, radius)."""
    q = curve(pts, count)
    m.limb(part, [(*a[:3], a[3] * (1 + knots * (i % 2)), a[3] * (1 + knots * (i % 2)), w) for i, a in enumerate(q)], n, up=(0, -1, 0), caps=(1, 1), size=size, fn=3, fr=fr or [0, count // 2, count - 1])


def hammer(m, w, grip, D, B, up=46., down=24., r=2.6, half=17., wide=10., part="hammer", pole="pole"):
    """A square hammer; its head lies along B."""
    D = unit(D)
    B = unit(np.array(B, float) - D * np.array(B, float).dot(D))
    m.limb(pole, [(*(grip + D * t), a, a, w) for t, a in ((-down, r * 1.5), (-down + 5, r * 1.5), (-down + 6, r), (up, r))], 6, up=tuple(B), caps=(1, 1), size=(18, 120), fn=3, fr=[0, 3])
    o = grip + D * (up + wide * .7)
    m.limb(part, [(*(o + B * t * half), wide * k, wide * k, w) for t, k in ((-1, .86), (-.86, 1), (.86, 1), (1, .86))], 8, up=tuple(D), e=.4, caps=(0, 0), size=(90, 60), flat=True, fn=4, fr=[0, 3])
    return o, D, B


def wolf(m, fat=1., r=1.15, leg=1.05, tufts=True):
    """A wolf with a thick ruff, on the hound skeleton. fat: width of the body; r: size of the head."""
    st = [(66, 81, 9, 10, 11), (53, 84, 15, 14, 17), (34, 84, 14.5, 13.5, 15), (14, 84, 15.5, 15, 19), (-8, 85, 18, 17, 23), (-28, 87, 20, 20, 27), (-46, 90, 18, 18, 22), (-60, 94, 12.5, 13, 14)]
    m.limb("body", [(0, y, z, a * fat, b * fat, None, dict(bb=c * fat)) for y, z, a, b, c in st], 12, W=trunk_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1), fn=5 if m.poor else 6, fr=[0, 2, 5, 7], big=1.35)
    f = lambda y, z, a, b, c: (-70 + (y + 70) * r, 104 + (z - 104) * r, a * r, b * r, c * r)
    beast_head(m, [f(*s) for s in ((-58, 106, 13, 12, 13), (-72, 109, 17.5, 14.5, 14), (-84, 108.5, 16, 12.5, 10), (-92, 105, 10.4, 9.8, 7), (-102, 102.6, 8.4, 7.8, 5.6), (-109, 102, 6.6, 6, 4.6))],
               [f(*s) for s in ((-76, 95, 11, 5, 8), (-90, 90, 8.4, 3.6, 6), (-99, 87.6, 6.8, 3, 4.8), (-105, 87.4, 4.8, 2.6, 3.8))], [f(*s) for s in ((-78, 100, 11, 5, 5), (-92, 96.6, 8.2, 5, 6.4), (-101, 95, 6, 4, 6))],
               [(x * r, *f(y, z, 0, 0, 0)[:2], l * r) for x, y, z, l in ((5, -107, 98.6, 8), (6.4, -100, 98.6, 4.6), (4.4, -103, 89, -7), (5.8, -96, 90, -4))], 12)
    k = lambda x, y, z: (x * r, -70 + (y + 70) * r, 104 + (z - 104) * r)
    m.horn("ear", [(*k(10, -68, 118), 6.6 * r), (*k(12.5, -66, 127), 5 * r), (*k(15, -64, 139), .3)], on("head"), n=5, size=(24, 26), fr=[0, 2], up=(0, -1, .2))
    q = fat * .5 + .5
    m.limb("ruff", [(0, -80, 107, 14 * r, 13 * r, "head", dict(bb=14 * r)), (0, -70, 104, 23 * q, 21 * q, {"head": .4, "neck_02": .6}, dict(bb=25 * q)), (0, -50, 97, 27 * q, 25 * q, {"neck_01": .6, "spine_03": .4}, dict(bb=31 * q)), (0, -28, 90, 19 * fat, 19 * fat, "spine_03", dict(bb=26 * fat))], 12, up=(0, 0, 1), plane=(0, 1, 0), size=(150, 60), skip=m.poor, fn=6)
    if tufts and not m.far:
        for y, z, R, w in ((-68, 104, 21 * q, {"neck_02": .6, "head": .4}), (-46, 97, 25 * q, {"neck_01": .6, "spine_03": .4})):
            for i, a in enumerate((18, 58, 98, 138)):
                a = rad(a + (20 if y > -50 else 0))
                d = np.array((math.sin(a), 0, math.cos(a)))
                o = np.array((0, y, z)) + d * R * (.92 if a < 2 else 1.02)
                flame(m, "tuft", [(*(o - d * 3 - (0, 5, 0)), 9), (*(o + d * 3 + (0, 7, 0)), 7.5), (*(o + d * 7 + (0, 21, 0)), .3)], w, up=tuple(d), thin=.35, n=5, mirror=True, size=(26, 34))
    beast_legs(m, leg)
    t = [(0, 58, 84, 6, "tail_01"), (0, 78, 80, 8, "tail_01"), (0, 98, 70, 11, "tail_02"), (0, 120, 58, 10.5, "tail_03"), (0, 138, 48, 6, "tail_03"), (0, 152, 42, .3, "tail_03")]
    m.limb("tail", [(x, y, z, a * q, a * q, w) for x, y, z, a, w in t], 7, up=(0, 0, 1), fn=3, fr=[0, 3, 5], size=(44, 90))


def wolf_face(q, col, r=1.15):
    coat(q, col, 2, size=1.4)
    headspace(q, r)
    q.mix(col[2], .6 * step(103, 99, q.z) * step(-80, -88, q.y))
    q.mix(col[1], .5 * step(108, 114, q.z) * step(-104, -92, q.y))
    eyes(q, (10.6, -90.4, 110.6), 2.7, LIT, "#f0ffff", stretch=(1.2, 1.5, .75), glows=1., big=1.7)
    brush(q, [(2, -97, 110.5), (9, -91, 115), (15, -80, 116.5)], 2.2, col[1], 1.)
    brush(q, [(2, -97, 113.5), (9, -89, 118), (15, -78, 119)], 1.3, col[2], .9)
    dot(q, (0, -111, 105), 4.2, INK, stretch=(1.1, 1, .8))
    for y in (-98, -102):
        brush(q, [(0, y, 111), (4.5, y + 1, 110), (7.5, y + 1, 105)], .7, col[1], .8)


def wolf_paint(col, claws="#39414d"):
    c = lambda q: coat(q, col, 5)
    return dict(neck=c, ruff=lambda q: hair(q, col, 22, 5, 3), tuft=lambda q: (hair(q, col, 3, 6, 1), q.mix(col[2], .6 * step(.5, 1, q.T))), jaw=lambda q: (c(q), q.mix(col[2], .5)), maw=lambda q: (q.base("#8c3040"), q.mix("#2a0e18", step(.7, .1, q.T))), ear=lambda q: (c(q), q.mix(col[1], .9 * step(.2, .08, np.abs(q.S - .5)))),
                tooth=lambda q: bone(q, "#f4efe0", "#9a8c78", "#ffffff"), leg=lambda q: (beast_leg_p(q, col, 3, 0), fur(q, col[1], col[2], 3, .3, 2.)), hind=lambda q: (beast_leg_p(q, col, 6, 0), fur(q, col[1], col[2], 6, .3, 2.)), paw=lambda q: paw_p(q, col), claw=lambda q: bone(q, claws, "#14181f", "#8a99a8"), tail=lambda q: hair(q, col, 8, 3, 5))


def feather_pts(l, w=1.):
    return [(-2.5 * w, 0), (-6.2 * w, 13), (-7 * w, l * .7), (-3 * w, l * .93), (1 * w, l), (5 * w, l * .87), (6.8 * w, l * .6), (5.4 * w, 12), (2.5 * w, 0)]


def mini(m, s, t, bone, build):
    """Runs build(m) for a hero body made s times smaller, moved by t (x must be 0) and hung stiffly on one bone."""
    t = np.array(t, float)

    def grid(part, P, ST, W, out, A=None, mirror=False, group=None, first=None):
        P = [[tuple(np.array(p, float) * s + t) for p in row] for row in P]
        Mesh.grid(m, part, P, ST, on(bone), lambda q: out(tuple((np.array(q) - t) / s)), A, mirror, group, first)
    m.grid = grid
    try:
        build(m)
    finally:
        del m.grid


def in_mini(q, s, t):
    """Paint points of a mini body, back in hero size."""
    q.P = (q.P - np.array(t, float)) / s
    q.x, q.y, q.z = q.P.T


def make_serpent(name, size, limits, shape, PAINT, bones, apart=()):
    """build() with a skeleton of its own. bones: (name, parent, head, tail) in the mesh's centimetres."""
    old = lab.skeleton

    def skeleton(kind, k, joints):
        data = bpy.data.armatures.new("root")
        arm = bpy.data.objects.new("root", data)
        bpy.context.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n, p, a, b in bones:
            e = data.edit_bones.new(n)
            e.head, e.tail = V(a) * k, V(b) * k
            d = (V(b) - V(a)).normalized()
            e.align_roll(V((0, 0, 1)) if abs(d.z) < .9 else V((0, -1, 0)))
            if p:
                e.parent = data.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT")
        return arm
    lab.skeleton = skeleton
    try:
        lab.build(name, "serpent", size, limits, shape, PAINT, axis=2, apart=apart)
    finally:
        lab.skeleton = old


if __name__ == "__main__":
    lab.max = lambda *a: 580. if a == (330., 470.) else max(*a)          # all_sheet: a higher last row, for the horns of the serpent
    all_sheet([[(n, 50 if n == "ice_wolf" else 0) for n in ("ice_wolf", "fjord_reaver", "frozen_oarsman", "raven_shaman", "shield_maiden", "frost_troll")],
               [(n, 45 if n in ("alpha_direwolf", "ice_bear", "mammoth_rider") else 0) for n in ("alpha_direwolf", "berserker_bjorn", "rune_carver", "draugr_captain", "raven_mother", "ice_bear", "mammoth_rider", "hearth_guard")],
               [(n, 0) for n in ("hels_ferrywoman", "frost_giant", "jarl_ragnar", "frost_serpent")]], os.path.join(HERE, "ravnsfjord_all.png"))
