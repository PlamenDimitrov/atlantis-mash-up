"""Shared code of the Port Mercy enemies, on top of hinokawa_common: ragged sea coats, three-cornered hats, boots, barnacles, coral,
anchors, divers' helmets and air tanks. Running this file makes the picture of all 18.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hinokawa_common import *

NAVYC = ("#3f629c", "#182b50", "#93bcec")
SEAC = ("#2c8d86", "#0f3d42", "#8ce6d2")
WHITE_C = ("#e6dfcc", "#938670", "#fffdf0")
GHOST = ("#5cc8ba", "#1d6a72", "#c6fff0")
GREY = ("#9fb6ae", "#4c635f", "#e0f0e6")
TAN = ("#d99c74", "#7a4632", "#f9d0aa")
BOOT = ("#7a5238", "#33200f", "#b98a60")
TROU = ("#6b6552", "#2e2b22", "#a49c80")
WEED = ("#6f9440", "#26401c", "#b9dc72")
BLACKH = ("#4a4644", "#1a1819", "#8f8884")
HAIR_D = ("#4a3a34", "#1c1412", "#8a7060")
BARN = ("#e2d9c4", "#857a66", "#fffaf0")
RUST = ("#8a5a3e", "#35201a", "#cf9a70")
CO_R = ("#d8544a", "#701f2a", "#ff9c86")
CO_O = ("#e8963a", "#7a3c18", "#ffd080")
CO_T = ("#3cc0b4", "#14545c", "#a8fff0")
CO_B = ("#3f9ade", "#173f78", "#a6e0ff")
GL = "#1fd0be"


# ---------------------------------------------------------------- painters
def barnacles(q, size=10., keep=.3, seed=5, where=None, col=BARN):
    """White shells with a dark hole, strewn over the surface."""
    rs = np.random.RandomState(seed)
    J, R = rs.rand(32, 32, 32, 3), rs.rand(32, 32, 32)
    p = q.P / size + 16
    i = np.floor(p).astype(int)
    best, tone_ = np.full(len(p), 9.), np.zeros(len(p))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                k = i + (a, b, c)
                x, y, z = (k % 32).T
                d = np.linalg.norm(k + .2 + .6 * J[x, y, z] - p, axis=1) / (.26 + .2 * J[x, y, z, 0])
                d = np.where(R[x, y, z] < keep, d, 9.)
                n = d < best
                best, tone_ = np.where(n, d, best), np.where(n, J[x, y, z, 1], tone_)
    w = 1. if where is None else where
    q.mix(INK, .85 * w * step(1.35, 1.15, best)), q.mix(col[0], w * step(1.12, 1.0, best)), q.mix(col[2], .8 * w * step(.95, .75, best) * step(.4, .55, best)), q.mix(col[1], .7 * w * step(1.05, .9, best) * step(.3, .7, tone_) * step(.6, .8, best)), q.mix("#2a2220", w * step(.42, .34, best))
    q.G[:] *= 1 - w * step(1.2, 1.0, best)


def weed(q, k=1., seed=7, at=None):
    """Green seaweed in patches."""
    n = noise(q.P * (1, 1, .4), 7, seed)
    a = step(.60, .66, n) * k * (1. if at is None else at)
    q.mix(WEED[0], a), q.mix(WEED[2], .6 * a * step(.70, .76, n)), q.mix(WEED[1], .8 * a * step(.63, .605, n))


def rips(q, seed=9, size=20, k=1.):
    """A few holes in the cloth with ghost light behind."""
    n = .75 * noise(q.P * (1, 1, .5), size * .36, seed) + .25 * noise(q.P, 2.6, seed + 1)
    q.mix(INK, .9 * step(.70, .725, n) * k), glow(q, step(.735, .755, n) * k, GL, None, .8)


def pupils(q, brow="#2a1a14", eye="#1a1216", r=1.5):
    """Dark pupils under a heavy lid, after man_p."""
    dot(q, (4.5, -14.5, 240.8), r, eye, 1., stretch=(1, 3, 1)), brush(q, [(1.4, -17, 241.8), (4.8, -15.5, 243.2), (9.4, -12, 242.8)], 1.5, brow, 1.), brush(q, [(2, -17, 238.6), (4.8, -15.5, 238), (7.6, -13, 238.6)], .7, brow, .6)


def coat_t(q, col, trim=GOLD, shirt=WHITE_C, open_=8., vest=None, strap=None, laps=True, skin=None):
    """The trunk of an open coat: shirt, lapels, buttons, a strap across the chest."""
    cloth(q, *col, 7, 2, .8)
    f, x, z = step(.25, 0, q.N[:, 1]), np.abs(q.x), q.z
    w = open_ + .10 * np.maximum(0, z - 160)
    k = f * step(w + .3, w - .3, x)
    over(q, k, lambda q: cloth(q, *(vest or shirt), 5, 4, .7))
    if vest:
        over(q, k * step(188, 189, z + x * -1.2), lambda q: cloth(q, *shirt, 5, 4, .7))
        q.mix(INK, .8 * k * step(.7, .3, x) * step(188, 186, z)), [dot(q, (0, -17, h), 1.3, GOLD[1], stretch=(1, 9, 1)) for h in (158, 166, 174, 182)]
    if skin:
        over(q, k * step(192, 193, z - x * 1.5), lambda q: tone(q, *skin, 3))
    if laps:
        l = w + 9 * step(170, 200, z)
        q.mix(col[2], .35 * f * step(l, l - .5, x) * step(w, w + .5, x)), edge(q, np.where((f > .5) & (z > 172), x - l, 99), 1., *trim)
    edge(q, np.where(f > .5, x - w, 99), 1.2, *trim)
    for h in (154, 163, 172, 181, 190):
        a = f * step(2.2, 1.8, np.hypot(x - w - 5, z - h))
        q.mix(INK, f * step(3., 2.5, np.hypot(x - w - 5, z - h))), q.mix(GOLD[1], a)
    if strap:
        d, _ = line(np.c_[q.x * (-1 if strap < 0 else 1), z], [(-24, 210), (2, 180), (24, 150)])
        q.mix(INK, .9 * step(4.6, 4., d)), over(q, step(3.8, 3.4, d), lambda q: tone(q, *BOOT, 3)), q.mix(BOOT[2], .7 * step(.7, .3, np.abs(d - 2.6)))


def coat_low(q, col, trim=GOLD, dirt="#4d4a34", n=11, at=.78, lining=None):
    coat_hem(q, col, trim, n=n), torn(q, dirt, .75, at)
    edge(q, np.where(q.T > .45, (q.S - .5) * 170, 99), 1.2, *trim)
    weed(q, .8, 11, step(.62, .8, q.T)), barnacles(q, 11, .22, 4, step(.35, .5, q.T))


def coat_arm(q, col, cuff=None, trim=GOLD, at=.70):
    sleeve_p(q, col, cuff or col, trim, at)


def sea_leg(q, col=TROU, boot=BOOT, top=.55, patch=True):
    cloth(q, *col, 5, 3, .8)
    if patch:
        q.mix(col[2], .6 * step(.64, .67, noise(q.P, 8, 21)))
    over(q, step(top, top + .01, q.T), lambda q: (tone(q, *boot, 4, 8, .8), q.mix(boot[1], .7 * step(.3, .45, np.abs((q.T * 13 + .3 * np.sin(q.S * 9)) % 1 - .5)))))


def boot_f(q, col=BOOT, buckle=True):
    tone(q, *col, 6, 8, .8)
    q.mix(col[1], .8 * step(.05, .03, np.abs(q.T - .36))), q.mix(col[2], .5 * step(.10, .03, np.abs(q.S - .44)) * step(.5, .7, q.T))


def boot_top(q, col=BOOT):
    tone(q, *col, 8, 8, .9), q.mix(col[2], .7 * step(.80, .92, q.T)), q.mix(INK, .7 * step(.05, .02, q.T))


def hat_c(q, col=BLACKH, trim=GOLD):
    cloth(q, *col, 3, 6, .5), edge(q, (q.T - .12) * 30, 1.2, *trim)


def hat_b(q, col=BLACKH, trim=GOLD, shells=True):
    cloth(q, *col, 4, 7, .5), edge(q, (q.T - .90) * 24, 1.5, *trim)
    if shells:
        barnacles(q, 8, .30, 6, step(.85, .7, q.T))


def dome_p(q, col=BRASS, pat=.25):
    metal(q, *col, 4, "#4fa08c", pat)
    for a in (.25, .75):
        L_ = np.abs(q.S - a)
        edge(q, L_ * 120, 1.2, *GOLD)
    edge(q, (q.T - .16) * 60, 1.8, *GOLD), rivets(q, q.S * 120, (q.T - .25) * 60, 10, 1.5, GOLD[0])


def window(q, bars=2, lit=.85, col=BRASS):
    """A round barred window with teal light."""
    r, a = disc(q)
    metal(q, *col, 3)
    x, y = (q.S - .5) / .47, (q.T - .5) / .47
    k = step(.70, .67, r)
    q.mix(INK, step(.76, .73, r))
    b = np.maximum(*(step(.05, .03, np.abs((v * bars * .72) % 1 - .5) * .72) for v in (x, y))) if bars else 0 * r
    glow(q, k, GL, None, lit), q.mix("#c4fff2", .75 * k * step(.55, .1, np.hypot(x + .15, y + .15)))
    q.mix(col[0], k * b), q.G.__imul__(1 - k * b), rivets(q, a * 10, (r - .87) * 11, 10 * math.tau / 10, 1.1, GOLD[1])


def coral_p(q, col, tip=None):
    tone(q, *col, 4, 5, .8), q.mix(tip or col[2], .8 * step(.70, 1, q.T)), q.mix(col[2], .8 * step(.66, .72, noise(q.P, 2.2, 8)))


def rusty(q, col=IRON, k=.8, seed=5):
    metal(q, *col, seed)
    q.mix(RUST[0], k * step(.50, .62, noise(q.P, 9, seed + 3))), q.mix(RUST[2], .5 * k * step(.64, .72, noise(q.P, 5, seed + 5)))


def glow_edge(q, k):
    """Teal light where k is 1, on a blade."""
    glow(q, k, GL, None, .85), q.mix("#d4fff6", .7 * step(.75, 1., k))


def cracked(q, P, size, seed, w=.55, keep=.5):
    d, who = cracks(P, size, seed)
    k = step(w + .3, w - .1, d) * step(keep, keep + .06, noise(q.P, 13, seed + 2))
    q.mix(INK, .8 * step(w + 1.1, w + .4, d) * step(keep, keep + .06, noise(q.P, 13, seed + 2))), glow(q, k, GL, None, .9)


plank = lambda q, n=7, col=("#9a6a42", "#46291a", "#d3a273"): (wood(q, *col), q.mix(INK, .85 * step(.44, .485, np.abs(q.S * n % 1 - .5))))


# ---------------------------------------------------------------- pieces
def tri(m, r=1., z=248., wide=1., high=1., part="brim", n=15, front=-1, top=4):
    """A three-cornered hat on human_head(m, r): the raised side is in front."""
    crown(m, [(z - 1, 13, 13.6, 15.4), (z + 6, 13.2, 13.6, 15.4), (z + 14, 10.4, 10.8, 12.4)], r, top=top, fr=[0, 2], size=(90, 30), fn=3 if m.poor else 5)
    A = np.linspace(-math.pi, math.pi, (6 if m.far else n) + 1)
    P, ST = [], []
    for t, R, up in ((0, 12.8, -1), (.45, 17.5 * wide, -1.5), (1, 21 * wide, 8.5 * high)):
        c = [front * math.cos(3 * a) for a in A]
        P.append([(math.sin(a) * (R + 8 * t * k) * r, (-2.6 - math.cos(a) * (R + 1 + 6.5 * t * k)) * r, 222 + (z - 222 + up - (5.5 * high) * t * k) * r) for a, k in zip(A, c)])
        ST.append([(j / (len(A) - 1), t) for j in range(len(A))])
    if m.far:
        P, ST = P[::2], ST[::2]
    m.island(part, 130, 28)
    for s in (1, -1):
        m.grid(part, P, ST, on("head"), lambda q, s=s: (-.4 * q[0] * s, -.4 * (q[1] + 2.6) * s, 12 * s), first=None if s > 0 else False)


def plume(m, r, part="feather", s=1., side=1, skip=False, z=258.):
    """A big feather that sweeps back over the hat."""
    f = lambda h: FH(h, r)
    p = [(11, -8, z - 4, 2), (15, -4, z + 10, 7), (17, 8, z + 20, 9), (17, 24, z + 22, 7.6), (16, 38, z + 13, .4)]
    m.limb(part, [(x * r * side, (y * (s if y > 0 else 1)) * r, f(z + (h - z) * s), k * s * r, k * .42 * s * r, "head") for x, y, h, k in p], 6, up=(1 * side, 0, .5), caps=(1, None), size=(40, 80), fn=3, fr=[0, 2, 4], skip=skip)


def feather_t(q, col=CO_T, lit=0.):
    x = np.abs(q.S % .5 - .25) * 2
    q.base(col[0]), q.mix(col[1], .7 * step(.28, .45, np.abs((q.T * 9 + x * 1.6) % 1 - .5))), q.mix(col[2], .7 * step(.3, 1, q.T))
    if lit:
        q.G[:] = lit


def boot_tops(m, r=1., z=66, jag=4, n=8, part="boottop"):
    """The folded tops of high boots."""
    m.limb(part, [(17.3, -4, z + 2, 9.4 * r, 10.4 * r, {"calf_l": .7, "thigh_l": .3}), (17.6, -3, z - 4, 12.4 * r, 13.6 * r, "calf_l"), (17.9, -1.4, z - 19, 12.8 * r, 14 * r, "calf_l")], n, plane=(0, 0, -1), mirror=True, both=not m.far, jag=jag, size=(70, 34), skip=m.poor, fn=4, fr=[1, 2])


def sea_coat(m, w=1., d=1., low=50, n=14, jag=8, part="coat", gap=26, back=1.):
    """The lower part of a long coat, open in front."""
    skirt(m, [(151, -2, 22.6 * w, 17.6 * d, 17 * d), (112, -1.5, 34 * w, 24.5 * d, 27 * d * back), (low, 1, 42 * w, 29 * d, 36 * d * back)], n, part=part, arc=(gap, 360 - gap), jag=jag, fn=6, fr=[0, 2], big=1.2)


def coral(m, part, o, d, s=1., w="spine_05", side=(1, 0, 0), mirror=False, n=5, skip=False, r=3.):
    """A branch of coral from o along d."""
    o, d = np.array(o, float), unit(d)
    e = unit(np.array(side, float) - d * np.array(side, float).dot(d))
    W = w if isinstance(w, dict) else {w: 1.}
    f = lambda *P: [(*(o + (d * a + e * b) * s), c * s) for a, b, c in P]
    m.horn(part, f((-3, 0, r * 1.2), (12, 1, r), (24, -1, r * .85), (36, 2, .4)), lambda *_: W, n=n, mirror=mirror, skip=skip, fr=[0, 3], size=(26, 40), up=tuple(e))
    for P in (((8, 0, r * .8), (16, 9, r * .7), (28, 13, .4)), ((15, 0, r * .8), (23, -9, r * .66), (33, -12, .4))):
        m.horn(part, f(*P), lambda *_: W, n=4, mirror=mirror, skip=True, size=(26, 40), up=tuple(np.cross(d, e)))


def shell(m, part, c, N, r, w, mirror=False, high=.7):
    """One big barnacle: a blunt cone."""
    N, c = unit(N), np.array(c, float)
    W = w if isinstance(w, dict) else {w: 1.}
    m.limb(part, [(*(c - N * r * .4), r, r, W), (*(c + N * r * high), r * .5, r * .5, W)], 6, up=(0, .3, 1) if abs(N[2]) < .9 else (0, 1, 0), mirror=mirror, caps=(None, -r * .4), size=(44, 20), skip=True)


def shell_c(q):
    tone(q, *BARN, 3, 5, .6), q.mix(BARN[1], .8 * step(.3, .46, np.abs(q.S * 8 % 1 - .5))), q.mix("#2a2220", step(.93, .97, q.T))


def dive_helm(m, r=1., R=19., z=243., y=-4., win=11.):
    """A diver's helmet: a ball with a front window, side windows and a top cap."""
    h = lambda t: math.sqrt(max(0, 1 - t * t))
    m.limb("dome", [(0, y, FH(z, r) + t * R * r, h(t) * R * r, h(t) * R * r, "head" if t > -.7 else {"head": .7, "neck_01": .3}) for t in (-.92, -.6, -.2, .25, .62, .88)], 14, plane=(0, 0, 1), caps=(None, 2.4 * r), size=(150, 70), big=1.5, fn=6, fr=[0, 2, 4, 5] if not m.poor else [0, 2, 4])
    N = unit((0, -1, .06))
    c = np.array((0, y, FH(z, r)))
    m.dish("win", c + N * R * 1.05 * r, N, win * r, win * r, 2.4, on("head"), n=12, rings=(0, .72, 1), lip=6 * r, fn=6, big=1.9, size=(50, 50))
    m.dish("wins", c + unit((1, -.12, .1)) * R * 1.02 * r, (1, -.12, .1), win * .62 * r, win * .62 * r, 2, on("head"), n=9, rings=(0, 1), lip=5 * r, mirror=True, skip=True, size=(30, 30))
    m.limb("cap", [(0, y, FH(z, r) + R * r * a, b * r, b * r, "head") for a, b in ((.90, 8), (1.06, 8), (1.1, 6))], 9, plane=(0, 0, 1), caps=(None, 0), size=(50, 14), skip=True)


def gorget(m, w=1., d=1., part="gorget", n=14, low=194):
    """The round metal collar of a diving suit."""
    m.limb(part, [(0, 0, 226, 14 * w, 14 * d, None, dict(bb=15 * d)), (0, 0, 214, 22 * w, 18 * d, None, dict(bb=19 * d)), (0, 0, 205, 32 * w, 21 * d, None, dict(bb=23 * d)), (0, 0, low, 31 * w, 22.5 * d, None, dict(bb=22 * d))], n, W=torso_w, plane=(0, 0, -1), caps=(None, -2), size=(150, 40), big=1.2, fn=6, fr=[0, 2, 3] if not m.poor else [0, 3], skip=m.poor)


def tank(m, x, y, z0, z1, r, part="tank", n=10, mirror=False, skip=False, w="spine_05"):
    m.limb(part, [(x, y, z, a, a, w) for z, a in ((z0 - r * .7, r * .45), (z0, r), (z1, r), (z1 + r * .7, r * .5), (z1 + r * .72, r * .28), (z1 + r * 1.3, r * .28))], n, up=(0, 1, 0), plane=(0, 0, 1), mirror=mirror, caps=(0, 0), size=(90, 90), fn=4, fr=[0, 2, 4] if m.poor else [0, 1, 2, 5], skip=skip)


def tank_p(q, col=BRASS):
    metal(q, *col, 4, "#4fa08c", .25), q.mix(col[2], .5 * step(.05, .02, np.abs(q.S - .3)))
    for t in (.24, .56):
        edge(q, (q.T - t) * 90, 2., *GOLD), rivets(q, q.S * 90, (q.T - t) * 90, 9, 1., GOLD[1])


def hose(m, pts, r=2.6, w="spine_05", mirror=False, part="hose", n=8):
    m.limb(part, [(*p, r, r, w) for p in curve(pts, n)], 5, up=(0, 1, .2), mirror=mirror, size=(16, 80), skip=True)


hose_p = lambda q, col=COPPER: (metal(q, *col, 3), q.mix(INK, .5 * step(.3, .46, np.abs(q.T * 14 % 1 - .5))))


def anchor(m, w, o, D, flat, reach=90., grip=30., s=1., blade=0., ring=True, bar=True, stock_at=14.):
    """An anchor from the fist along D. blade: half width of a flat sword blade in place of the round shank. Parts shank, fluke, bar, ring, blade."""
    D = unit(D)
    N = unit(np.array(flat, float) - D * np.array(flat, float).dot(D))
    X = unit(np.cross(D, N))
    p = lambda u, t: o + X * u + D * t
    m.limb("shank", [(*p(0, t), r, r, w) for t, r in ((-grip, 3 * s ** .5), ((stock_at if blade else reach + 2), 3 * s ** .5))], 6, up=tuple(N), caps=(1, 0), size=(22, 160), fn=3)
    if blade:
        b = blade
        pts = [(-b * .8, stock_at), (-b, reach * .5), (-b * 1.15, reach), (b * 1.15, reach), (b, reach * .5), (b * .8, stock_at)]
        m.slab("blade", pts if not m.far else [pts[i] for i in (0, 2, 3, 5)], o, X, D, 3 * s, on(w), mid=(0, reach * .55), size=(34, 120), big=1.2)
    A = [(-34, -18, 2.6), (-29, -5, 5), (-17, 5, 6.6), (0, 10, 8.4), (17, 5, 6.6), (29, -5, 5), (34, -18, 2.6)]
    m.limb("arm_a", [(*p(u * s, reach + t * s), a * s, 3.4 * s, w) for u, t, a in A], 6, up=tuple(N), caps=(0, 0), size=(34, 120), fn=4, fr=[0, 3, 6], flat=True, big=1.2)
    for k in (1, -1):
        m.slab("fluke", [(k * u * s, t * s) for u, t in ((25, -14), (31, -8), (45, -14), (38, -42))], p(0, reach), X, D, 2.8 * s, on(w), mid=(k * 34 * s, -20 * s), size=(34, 50))
    if bar:
        m.limb("bar", [(*p(u * s, stock_at), a * s, a * s, w) for u, a in ((-25, 4), (-19, 4), (-18, 2.6), (18, 2.6), (19, 4), (25, 4))], 6, up=tuple(D), caps=(1, 1), size=(24, 60), fn=3, fr=[0, 5], skip=m.poor)
    if ring:
        circle(m, "ring", p(0, -grip - 6 * s), tuple(N), 7 * s, 1.8 * s, w, 8, 4, size=(16, 60), skip=True, up0=tuple(D))
    return p


def pistol(m, w, o, D, s=1.):
    D = unit(D)
    U = unit(np.array((0, -.35, 1)) - D * np.dot(D, (0, -.35, 1)))
    p = lambda t, u: o + D * t * s + U * u * s
    m.limb("stock", [(*p(t, u), a * s, b * s, w) for t, u, a, b in ((-13, -12, 3.4, 4.2), (-6, -3, 3, 4), (2, 5, 3.2, 4.6), (14, 7, 3.2, 4.2), (34, 7, 2.6, 3))], 6, up=tuple(U), caps=(1, 0), size=(34, 60), fn=3, fr=[0, 2, 4])
    m.limb("barrel", [(*p(t, 10), a * s, a * s, w) for t, a in ((6, 3), (50, 2.8), (51, 4.2), (58, 4.4))], 7, up=tuple(U), caps=(1, -2), size=(24, 70), fn=3, fr=[0, 3])
    m.limb("lock", [(*p(2, 11), 1.8 * s, 2 * s, w), (*p(-2, 17), 1.4 * s, 1.8 * s, w), (*p(2, 20), 1 * s, 1 * s, w)], 4, up=tuple(U), caps=(1, 1), size=(16, 20), skip=True)


def sabre(m, w, o, D, long=118., wide=7., flat=(.3, -.9, .35)):
    """A curved cutlass with a golden basket. Parts blade, hilt, guard."""
    D = unit(D)
    X = unit(np.cross(D, flat))
    U = unit(np.cross(X, D))
    k, b = long / 118., wide / 7.
    pts = [(-3 * b, 8), (-4.4 * b, 40 * k), (-2 * b, 74 * k), (5 * b, 102 * k), (18 * b, 126 * k), (13 * b, 98 * k), (8.6 * b, 72 * k), (5 * b, 40 * k), (3.4 * b, 8)]
    m.slab("blade", pts if not m.far else [pts[i] for i in (0, 2, 4, 6)], o, -X, D, 1.8 * b, on(w), mid=(1.6 * b, 50 * k), size=(34, 150), big=1.1)
    m.limb("hilt", [(*(o + D * t), 2.5, 2.5, w) for t in (-13, 8)], 6, caps=(3, 0), size=(14, 20), skip=True)
    m.limb("guard", [(*(o + D * t - X * u), 1.8, 3.4, w) for t, u in ((9, -9), (9, 5), (5, 12.5), (-7, 12), (-13, 2))], 5, up=tuple(U), caps=(1, 1), size=(14, 40), skip=True)


def long_hair(m, r=1., low=214, part="hair", n=12, wide=1., jag=8, W=None):
    """Loose hair at the sides and back of human_head(m, r)."""
    f = lambda h: FH(h, r)
    m.limb(part, [(0, -2.6 * r, f(253), 12.6 * r, 12 * r, "head", dict(bb=15.4 * r)), (0, -1.6 * r, f(240), 14 * r * wide, 10 * r, "head", dict(bb=16.6 * r)), (0, 1, low, 15 * r * wide, 7 * r, {"head": .6, "spine_05": .4}, dict(bb=17 * r))], n, plane=(0, 0, -1), arc=(48, 312), both=not m.far, jag=jag, size=(110, 50), fn=5, fr=[0, 2])


def padlock(m, w, c, d, s=1., N=(0, -1, 0), skip=False):
    """A big lock hanging along d."""
    c, d = np.array(c, float), unit(d)
    m.limb("padlock", [(*(c + d * t * s), 8 * s, 4 * s, w) for t in (0, 14)], 6, up=N, caps=(1, 1), e=.35, size=(50, 34), fn=4, skip=skip, big=1.3)
    circle(m, "shackle", c, N, 5.4 * s, 1.6 * s, w, 6, 4, a0=-100, a1=100, size=(14, 40), skip=True, up0=tuple(-d))


def padlock_p(q, col=BRASS):
    rusty(q, col, .45)
    x = np.minimum(np.abs(q.S - .5), np.minimum(q.S, 1 - q.S)) * 50
    q.mix(INK, np.maximum(step(2.6, 2.1, np.hypot(x, (q.T - .42) * 30)), step(1.3, .9, x) * step(.42, .44, q.T) * step(.74, .72, q.T))), edge(q, (np.abs(q.T - .5) - .42) * 30, 1., *GOLD)


def frill(m, part="frill", r=1.):
    """White lace at the wrists."""
    a, b = np.array((62, -15.6, 151.6)), np.array((67, -21.6, 144.6))
    m.limb(part, [(*a, 7 * r, 7 * r, "lowerarm_l"), (*b, 10 * r, 10 * r, "hand_l")], 8, up=(0, -1, .2), mirror=True, both=True, jag=2, size=(50, 14), skip=True)


def cuff_big(m, r=1., part="cuffb", n=8, long=14):
    """The wide turned-up cuff of a coat."""
    a = np.array((55, -6.6, 160.4))
    m.limb(part, [(*(a + FORE * t), k * r, k * r, "lowerarm_l") for t, k in ((0, 12), (long, 10.6), (long + .5, 8))], n, up=(0, -1, .2), mirror=True, caps=(-2, None), size=(70, 26), skip=m.poor, fn=4, fr=[0, 1])


def cuff_c(q, col, trim=GOLD):
    cloth(q, *col, 4, 3, .6), edge(q, (q.T - .08) * 26, 1.3, *trim), edge(q, (q.T - .9) * 26, 1., *trim), rivets(q, q.S * 70, (q.T - .42) * 26, 10, 1.7, GOLD[1])


if __name__ == "__main__":
    lab.max = lambda *a: {(330., 330.): 385., (330., 470.): 520.}.get(a) or max(*a)          # all_sheet: higher rows
    all_sheet([[(n, 0) for n in ("harbor_deckhand", "bilge_brute", "barnacle_diver", "powder_monkey", "aether_musketeer", "ironclad_bosun")],
               [(n, 0) for n in ("harpooner_queen", "cannon_carrier", "drowned_surgeon", "coral_hulk", "siren_of_the_wreck", "anchor_knight", "quartermaster_hook", "first_mate_vance")],
               [(n, 25 if n == "old_barnacle" else 0) for n in ("customs_judge", "old_barnacle", "the_figurehead", "captain_dreadtide")]], os.path.join(HERE, "portmercy_all.png"))
