"""Deep Water Beacon Gun, grade 6 main weapon of the Rifle hero. blender -b --factory-startup --python build.py
Same grip, origin and axes as weapon-g5 / rifle_male_weapon_g1_hq.fbx. Mesh space: a (his right +), u (up), t (forward), cm."""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

ISL = dict(side=(8, 8, 488, 176), fore=(8, 200, 380, 60), lock=(404, 200, 92, 60), lamp=(8, 276, 300, 150), barrel=(8, 442, 180, 56), scope=(204, 442, 104, 56),
           lens=(324, 276, 110, 110), eye=(450, 276, 50, 50), coral=(450, 342, 50, 44), gold=(324, 402, 90, 44), lac=(324, 462, 90, 36), rope=(430, 402, 74, 96))
BOX = dict(side=(-23, 12, 38, -10), fore=(36, 6.5, 82, -1.0), lock=(10, 10, 33, 0), lamp=(77, 90, 99.2, -90), barrel=(7, 90, 78, -90), scope=(7, 90, 32, -90), lens=(-8, 8, 8, -8), eye=(-1, 1, 1, -1), rope=(31.8, 1, 39, 0))
STOCK = [(-20.4, -6.7, 6.5, 3.5), (-11.5, -4.6, 6.3, 3.2), (-3.5, -.4, 6.5, 2.7), (5.5, .4, 7.6, 2.8)]
GRIP = [(2.4, 1.6, 8.6, 2.5), (-3, 1.2, 8.3, 2.5), (-8.1, 1.0, 8.4, 2.6)]
CU = 7.2         # height of the barrel's middle

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    S, PAD = 4, 8
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    INK = "#17161c"
    W_, WD, WDD, WL, WLL = "#7d4c2d", "#55301b", "#331b10", "#a4693f", "#cb9260"       # ship's wood
    G_, GD, GDD, GL_, GLL = "#bf8d3c", "#7e5523", "#472d13", "#efc668", "#fff3c8"      # old brass
    T_, TD, TL, TLL = "#2ecfbb", "#0f827c", "#93f7e6", "#f0fffb"                       # teal light
    RO, ROD, ROL = "#b8945c", "#6e4f2b", "#e6cb94"                                     # rope
    IR, IL, ILL = GD, G_, GLL; K_ = W_
    A = Image.new("RGB", (512, 512), hx(K_)); GL = Image.new("L", (512, 512))

    class C:
        def __init__(c, key, bg):
            c.key = key; c.w, c.h = ISL[key][2:]; c.b = BOX.get(key, (0, 0, 1, 1))
            c.im = Image.new("RGB", ((c.w + 2*PAD)*S, (c.h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
        def q(c, P):
            x0, y0, x1, y1 = c.b
            return [(((x - x0)/(x1 - x0)*c.w + PAD)*S, ((y - y0)/(y1 - y0)*c.h + PAD)*S) for x, y in P]
        def lay(c, m, col, blur, glow):
            if blur: m = m.filter(ImageFilter.GaussianBlur(blur*S))
            c.im.paste(Image.new("RGB", c.im.size, hx(col)), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.lay(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); r = w*S/2
            d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=round(255*al))
            c.lay(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, *r, **k): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], *r, **k)
        def disc(c, x, y, r, col, *z, **k): c.fill([(x + r*cos(i*pi/18), y + r*sin(i*pi/18)) for i in range(36)], col, *z, **k)
        def rivet(c, x, y, r=.45): c.disc(x, y, r*1.45, INK); c.disc(x, y, r, IL); c.disc(x - r*.2, y + r*.3, r*.45, ILL)
        def put(c):
            x, y, w, h = ISL[c.key]
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

    ip = lambda rows, j: (lambda x: float(np.interp(x, [r[0] for r in rows], [r[j] for r in rows])))
    def brass(c, P, w): c.line(P, w*1.5, INK); c.line(P, w, G_); c.line(P, w*.35, GLL)
    rng = np.random.default_rng(6)
    def grain(c, x0, x1, y0, y1, n, slope=0):
        for i in range(n):
            x, y, L = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(4, 12); c.line([(x, y), (x + L*.5, y + slope*L*.5 + rng.uniform(-.12, .12)), (x + L, y + slope*L)], rng.uniform(.8, 1.7), (WD, WL, WD, WDD)[i % 4], .35, .6)
    def barn(c, x, y, r): c.disc(x, y, r*1.3, INK); c.disc(x, y, r, "#a59c90"); c.disc(x - r*.2, y + r*.25, r*.55, "#dcd5c9", .3); c.disc(x, y, r*.36, "#5c534b")
    # ---- stock, grip, receiver: brown ship's wood with a brass butt plate and brass corner
    c = C("side", W_); bot, top = ip(STOCK, 1), ip(STOCK, 2); X = [-23, -20.4, -11.5, -3.5, 5.5]
    c.fill([(x, bot(x) - 2) for x in X] + [(x, bot(x) + 2.6) for x in X[::-1]], WD, 3, .9); c.fill([(x, top(x) + 1) for x in X] + [(x, top(x) - 2.4) for x in X[::-1]], WL, 3, .8); c.line([(-18, 5.2), (-10, 5.0), (-4, 5.2), (4, 6.2)], 3, WLL, 1.4, .75)
    grain(c, -20, 2, -5, 6, 26, .05); c.line([(-17, -2.2), (-11, -.6), (-5, 1.6)], 2.2, WDD, .8, .55); c.line([(-17, -1.6), (-11, 0), (-5, 2.2)], 1.6, WLL, .6, .55)
    c.fill([(.2, -1.0), (9.6, -2.4), (9.6, -10), (.2, -10)], W_); c.rect(.2, .5, 2.8, -10, WL, 1.8, .9); c.line([(1.7, -1), (1.7, -7)], 2, WLL, .8, .8); c.rect(7.0, -1, 9.8, -10, WD, 1.8, .95)
    for y in (-2.6, -4.2, -5.8): c.line([(1.2, y), (8.4, y - .5)], 1.3, WDD, .2, .75); c.line([(1.2, y + .28), (8.4, y - .22)], .8, WLL, .2, .6)          # carved grooves on the grip
    c.rect(0, -7.6, 10, -10, G_); c.rect(0, -7.8, 10, -8.3, GLL, .4); c.rect(0, -8.7, 10, -10, GD, .5, .9); c.line([(0, -7.55), (10, -7.55)], 1.6, INK)
    c.rect(-23, 12, -18.6, -10, G_); c.rect(-22.6, 12, -21.6, -10, GLL, .6, .9); c.rect(-20.2, 12, -18.8, -10, GD, .8, .8); c.rect(-18.9, 12, -18.5, -10, INK)
    for y in (4.6, -4.4): c.rivet(-20.6, y, .5)
    c.fill([(-18.7, 9), (-13.6, 9), (-15.6, 5.2), (-18.7, 2.6)], G_); c.fill([(-18.7, 9), (-14, 9), (-15.4, 6), (-18.7, 5.6)], GL_, .8, .8); c.line([(-13.6, 9), (-15.6, 5.2), (-18.7, 2.6)], 1.8, INK); c.rivet(-17, 5.2, .4)
    c.rect(9.6, 12, 39, -10, W_); c.rect(9.6, 6.6, 39, 4.2, WL, 1.6, .85); c.rect(9.6, 1.0, 39, -10, WD, 2, .9); grain(c, 8, 34, -.5, 6.5, 24); c.line([(9, 5.6), (30, 5.0)], 1.4, WLL, .8, .6)
    P = [(7, 7.6), (7, 5.0), (9.6, 3.8), (31, 3.0), (39, 3.0)]; c.line([(x, y + .3) for x, y in P[1:]], 1.3, WDD, .3, .8); c.line(P[1:], 1.0, WLL, .3, .7)
    Q = [(12, 1.4), (13.2, -.1), (29, -.1), (31, 1.8), (29, 4.6), (14, 4.8)]; c.fill(Q, INK); c.fill([(x*.96 + .85, y*.86 + .3) for x, y in Q], G_); c.fill([(14, 4.4), (28.6, 4.2), (28.6, 3.1), (13.6, 3.2)], GLL, .8, .8); c.fill([(14, 1.0), (29, 1.0), (28.6, .1), (14, .1)], GD, .6, .9); [c.rivet(x, 2.4, .42) for x in (14.6, 21.4, 28.2)]          # side plate, shown on his right side
    c.put()
    # ---- fore-end: the same wood, brass cap at the front
    c = C("fore", W_); c.rect(35, 6.2, 84, 4.0, WL, 1.2, .85); c.rect(35, 1.2, 84, -2, WD, 1.4, .9); grain(c, 34, 72, .4, 5.8, 34); c.line([(36, 4.9), (70, 4.9)], 1.5, WLL, .7, .7); c.line([(36, 1.9), (70, 1.9)], 1.1, WDD, .3, .8); c.line([(36, 2.2), (70, 2.2)], .8, WLL, .3, .7)
    barn(c, 66.5, 3.4, .55); barn(c, 68.2, 2.9, .4); c.rect(71, 7, 84, -2, G_); c.rect(71, 5.6, 84, 4.2, GLL, 1, .8); c.rect(71, 1.4, 84, -2, GD, 1.2, .9); c.line([(71, 7), (71, -2)], 1.8, INK); c.put()
    # ---- polished brass: x along, y the angle round it (90 top)
    def shine(c, x0, x1):
        c.rect(x0, 95, x1, 58, GL_, 1.2, .9); c.rect(x0, 50, x1, 30, GLL, 2, .95); c.rect(x0, 12, x1, -20, G_, 2); c.rect(x0, -22, x1, -60, GD, 3, .95); c.rect(x0, -60, x1, -95, GDD, 3, .8)
    c = C("barrel", G_); shine(c, 6, 80)
    for t in (41.5, 45, 58.5, 62): c.line([(t, 95), (t, -95)], 1.3, INK); c.line([(t + .7, 95), (t + .7, -95)], .9, GLL, .2, .8)
    for t in (43.2, 60.2): c.rect(t - 1.1, 95, t + 1.1, -95, GL_, .8, .4)
    c.rect(50, 20, 54, -5, GD, 3, .5); c.put()
    c = C("scope", G_); shine(c, 6, 33); c.rect(13.5, 95, 24.5, -95, W_); c.rect(13.5, 95, 24.5, 50, WL, 2, .9); c.rect(13.5, 46, 24.5, 32, WLL, 2, .7); c.rect(13.5, -20, 24.5, -95, WD, 3, .9)
    for t in (9.6, 13.5, 24.5, 28.4): c.line([(t, 95), (t, -95)], 1.6, INK)
    c.put()
    # ---- ship's lantern: collar, ring, glass with brass bars, ring
    c = C("lamp", G_); shine(c, 76, 100); [barn(c, x, y, 0) for x, y in ()]; c.rect(87.05, 95, 96.45, -95, T_, 0, 1, 255); c.rect(87.05, 95, 96.45, 60, TL, 4, .9); c.rect(88, 40, 95.6, -10, TL, 5, .95); c.rect(90, 32, 94, 4, TLL, 4, .9); c.rect(87.05, -40, 96.45, -95, TD, 5, .75)
    for t in (87.05, 96.45): c.rect(t - .3 if t < 90 else t - .75, 95, t + .75 if t < 90 else t + .3, -95, TD, .6, .7)
    for y in (90, 60, 30, 0, -30, -60, -90): c.rect(86, y + 5.4, 97.4, y - 5.4, INK, 0, 1, 0); c.rect(86, y + 3.8, 97.4, y - 3.8, G_, 0, 1, 0); c.rect(86, y + 2.6, 97.4, y + .3, GLL, .3, .95, 0)
    for a, b in ((84.4, 87.1), (96.4, 99.4)):
        c.rect(a, 95, b, -95, G_, 0, 1, 0); c.rect(a, 95, b, 30, GL_, 2, .8, 0); c.rect(a, -20, b, -95, GD, 3, .9, 0); c.rect(a + .5, 95, a + 1.1, -95, GLL, .5, .85, 0); [c.line([(t, 95), (t, -95)], 1.6, INK, 0, 1, 0) for t in (a, b)]
        for y in (75, 45, 15, -15, -45, -75):
            for k, z in ((1.45, INK), (1, GL_)): c.fill([((a + b)/2 + .55*k*cos(q), y + 5.4*k*sin(q)) for q in np.linspace(0, 2*pi, 16)], z)
    for x, y, r in ((82.4, -2, .8), (80.8, -24, .6), (83.2, -34, .55)):
        for k, z in ((1.3, INK), (1, "#a59c90"), (.6, "#dcd5c9"), (.32, "#5c534b")): c.fill([(x + r*k*cos(q), y + 8.5*r*k*sin(q)) for q in np.linspace(0, 2*pi, 18)], z)
    c.put()
    c = C("lens", TD); c.disc(0, 0, 9, TD, 0, 1, glow=255); c.disc(0, 0, 7.2, T_, .6)
    for r, col, w in ((6.4, TL, 2), (5.4, TD, 1.6), (4.5, TL, 2.2), (3.4, TD, 1.4)): c.line([(r*cos(q), r*sin(q)) for q in np.linspace(0, 2*pi, 44)], w, col, .4, .85)
    c.disc(0, 0, 2.9, TL, 1.5); c.disc(-.2, .3, 1.7, TLL, 1.6); c.line([(6.0*cos(q), 6.0*sin(q)) for q in np.linspace(1.9, 2.9, 12)], 3, TLL, .6, .95); c.put()
    c = C("eye", GDD); c.disc(0, 0, .95, G_); c.disc(0, 0, .78, INK); c.disc(0, 0, .7, "#2f7d84"); c.disc(.1, -.15, .45, "#8fded8", 2); c.disc(-.25, .3, .16, TLL, .5); c.put()
    c = C("coral", "#d5706a"); c.rect(-1, -1, 2, .35, "#ee9c90", 4, .9); c.rect(-1, .75, 2, 2, "#9c4246", 4, .9); c.put()
    c = C("gold", G_); c.rect(-1, .62, 2, 2, GD, 3, .95); c.rect(-1, .1, 2, .42, GL_, 2.4, .95); c.rect(-1, .17, 2, .3, GLL, 1, .95); c.put()
    c = C("lac", W_); c.rect(-1, .62, 2, 2, WD, 3, .9); c.rect(-1, .14, 2, .44, WL, 2, .9); c.put()
    # ---- rope: turns side by side and two slanted ones on top
    c = C("rope", ROD)
    def cord(P, w):
        a, b = np.array(P[0], float), np.array(P[1], float); sc = np.array((74/7.2, 96)); L = np.linalg.norm((b - a)*sc); d = (b - a)*sc/L; n = np.array((-d[1], d[0])); c.line(P, w*1.35, INK); c.line(P, w, RO)
        for s in np.arange(0, L, w*.7): m_ = a*sc + d*s; f = lambda q: tuple(q/sc); c.line([f(m_ - n*w*.42 - d*w*.25), f(m_ + n*w*.42 + d*w*.25)], 1.3, ROD, .1); c.line([f(m_ - n*w*.25 + d*w*.2), f(m_ + n*w*.25 + d*w*.45)], 1.5, ROL, .2, .9)
    for i in range(7): x = 32.3 + i*1.03; cord([(x, -.08), (x, 1.08)], 9)
    cord([(32.4, -.05), (38.4, 1.05)], 9); cord([(38.4, -.05), (32.4, 1.05)], 9); c.put()
    # ---- lock plate, steel
    c = C("lock", G_); c.rect(9, 11, 34, 6.0, GL_, 2, .8); c.rect(9, 5.6, 34, 4.8, GLL, 1, .9); c.rect(9, 2.4, 34, -1, GD, 2, .9); c.line([(13, 1.8), (20, 1.3), (30, 1.7)], 1.2, GDD, .2); [c.rivet(x, 3.4, .5) for x in (20.5, 29)]; c.rect(9, 11, 12, 8.2, "#8f979c"); c.rect(9, 11, 12, 9.6, "#d5dcdf", 1); c.put()
    A.save(os.path.join(HERE, "rifle_weapon-g6.png"))
    GL.convert("RGB").save(os.path.join(HERE, "rifle_weapon-g6_glow.png"))
    print("PAINTED")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix

def uv(key, u, v):
    x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, x, y):
    x0, y0, x1, y1 = BOX[key]; return uv(key, (x - x0)/(x1 - x0), (y - y0)/(y1 - y0))

class Mesh:
    def __init__(m): m.F = []; m.part = 0
    def new(m): m.part += 1
    def tri(m, P, U, out, flat=True):
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-6: return
        if n.dot(np.array(out, float)) < 0: P, U = P[::-1], U[::-1]
        m.F.append((m.part, P, list(U), flat))
    def quad(m, P, U, out, flat=True):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], out, flat)

def loft(m, rings, side, flat, caps=(None, None), n8=True, axis="t", k=.55, strip="lac"):
    m.new(); at = (lambda a, y, s: (a, y, s)) if axis == "t" else (lambda a, y, s: (a, s, y))
    R = []
    for s, lo, hi, w in rings:
        c, h = (lo + hi)/2, (hi - lo)/2
        q = [(w, -h*k), (w, h*k), (w*k, h), (-w*k, h), (-w, h*k), (-w, -h*k), (-w*k, -h), (w*k, -h)] if n8 else [(w, -h), (w, h), (-w, h), (-w, -h)]
        R.append([np.array(at(x, c + y, s)) for x, y in q])
    n = len(R[0]); S = [r[0] for r in rings]; tops = (2, 6) if n8 else (1, 3)
    for j in range(len(R) - 1):
        mid = (sum(R[j]) + sum(R[j+1]))/(2*n)
        for i in range(n):
            P = [R[j][i], R[j][(i+1) % n], R[j+1][(i+1) % n], R[j+1][i]]
            if i in tops:
                f = [(s - S[0])/(S[-1] - S[0]) for s in (S[j], S[j], S[j+1], S[j+1])]
                U = [uv(strip, f[q], (.15, .85, .85, .15)[q] if i == tops[0] else .85) for q in range(4)]
            else: U = [side(p[2], p[1]) for p in P]
            m.quad(P, U, sum(P)/4 - mid, flat)
    for e, cap in ((0, caps[0]), (-1, caps[1])):
        if cap:
            out = sum(R[e]) - sum(R[-1 - e if e == 0 else 0])
            for i in range(1, n - 1): m.tri([R[e][0], R[e][i], R[e][i+1]], [cap(p) for p in (R[e][0], R[e][i], R[e][i+1])], out, True)

def cyl(m, rings, n, ca, cu, uvf, caps=(None, None), flat=False):
    """Round body along t: rings = [(t, radius)]; uvf(t, angle in degrees, +90 top) -> uv; caps: (a, u) -> uv."""
    m.new(); A = [2*pi*i/n for i in range(n)]; R = [[np.array((ca + r*cos(a), cu + r*sin(a), t)) for a in A] for t, r in rings]
    fold = lambda a: math.degrees(math.asin(max(-1, min(1, sin(a)))))
    for j in range(len(R) - 1):
        for i in range(n):
            k = (i+1) % n; am = (A[i] + 2*pi*(i+1)/n)/2; dt, dr = rings[j+1][0] - rings[j][0], rings[j+1][1] - rings[j][1]
            m.quad([R[j][i], R[j][k], R[j+1][k], R[j+1][i]], [uvf(rings[j][0], fold(A[i])), uvf(rings[j][0], fold(A[k])), uvf(rings[j+1][0], fold(A[k])), uvf(rings[j+1][0], fold(A[i]))], (dt*cos(am), dt*sin(am), -dr), flat)
    for e, cap in ((0, caps[0]), (-1, caps[1])):
        if cap:
            c0 = np.array((ca, cu, rings[e][0]))
            for i in range(n): k = (i+1) % n; m.tri([c0, R[e][i], R[e][k]], [cap(*(p[:2] - c0[:2])) for p in (c0, R[e][i], R[e][k])], (0, 0, -1 if e == 0 else 1), True)

def tube(m, path, r, key, n=4, flat=True, side=(1, 0, 0), ends=False, along=False):
    m.new(); P = [np.array(p, float) for p in path]; r = r if isinstance(r, (list, tuple)) else [r]*len(P); R = []
    for j, p in enumerate(P):
        d = P[min(j+1, len(P)-1)] - P[max(j-1, 0)]; d /= np.linalg.norm(d)
        s = np.array(side, float); s -= d*s.dot(d); s /= np.linalg.norm(s); w = np.cross(d, s)
        R.append([p + r[j]*(s*cos(2*pi*(i+.5)/n) + w*sin(2*pi*(i+.5)/n)) for i in range(n)])
    for j in range(len(P) - 1):
        for i in range(n):
            k = (i+1) % n; q = [R[j][i], R[j][k], R[j+1][k], R[j+1][i]]; o = sum(q)/4 - (P[j] + P[j+1])/2
            v = (.75, .1) if o[1] < 0 else (.1, .6)
            x = (j/(len(P) - 1), (j + 1)/(len(P) - 1)) if along else (.1, .9)
            m.quad(q, [uv(key, x[0], v[0]), uv(key, x[0], v[1]), uv(key, x[1], v[1]), uv(key, x[1], v[0])], o, flat)
    if ends:
        for e, o in ((0, P[0] - P[1]), (-1, P[-1] - P[-2])):
            for i in range(1, n - 1): m.tri([R[e][0], R[e][i], R[e][i+1]], [uv(key, .97 if along and e else .3, .3)]*3, o)

def slab(m, poly, uvs, off, key="lock"):
    """Flat body: poly = 3D outline, off = vector of half the thickness; the edge takes the brass strip."""
    m.new(); P = [np.array(p, float) for p in poly]; o = np.array(off, float); c = sum(P)/len(P); n = len(P); st = key == "steel"
    for s in (1, -1):
        for i in range(1, n - 1): m.tri([P[0] + o*s, P[i] + o*s, P[i+1] + o*s], [uvs[0], uvs[i], uvs[i+1]], o*s)
    for i in range(n):
        j = (i + 1) % n; e = np.cross(P[j] - P[i], o); e = e if e.dot((P[i] + P[j])/2 - c) > 0 else -e
        m.quad([P[i] - o, P[j] - o, P[j] + o, P[i] + o], [STEEL]*4 if st else [uv("gold", .1, .5), uv("gold", .9, .5), uv("gold", .9, .15), uv("gold", .1, .15)], e)
STEEL = ((404 + 3)/512, 1 - (200 + 4)/512)
def box(m, t0, t1, u0, u1, w, a=0, key="gold", top=True):
    P = [np.array((a + x*w, 0, z)) for x, z in ((-1, t0), (1, t0), (1, t1), (-1, t1))]; o = [(0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)]; m.new()
    for i in range(4): p, q = P[i], P[(i + 1) % 4]; m.quad([p + (0, u0, 0), q + (0, u0, 0), q + (0, u1, 0), p + (0, u1, 0)], [uv(key, .2, .7), uv(key, .8, .7), uv(key, .8, .15), uv(key, .2, .15)], o[i])
    if top: m.quad([p + (0, u1, 0) for p in P], [uv(key, .2, .3)]*4, (0, 1, 0))
def model(lod):
    m = Mesh(); full = not lod
    S = lambda t, u: proj("side", t, u); F = lambda t, u: proj("fore", t, u); BR = lambda t, a: proj("barrel", t, a); LA = lambda t, a: proj("lamp", t, a)
    gd = lambda p: uv("gold", .5, .4 - (p[1] - 3)/40); LE_ = lambda a, u: proj("lens", a, u); EY = lambda r: (lambda a, u: proj("eye", a/r, u/r))
    # stock, butt plate, trigger grip: same shape and place as weapon-g5
    loft(m, STOCK if full else [STOCK[0], STOCK[2], STOCK[3]], S, False, n8=full, strip="lac", caps=(None if full else gd, None))
    if full: loft(m, [(-22.4, -6.7, 6.5, 3.3), (-21.8, -7.1, 6.9, 3.8), (-18.7, -6.7, 6.8, 3.75), (-18.6, -6.2, 6.3, 3.3)], S, True, (gd, None), strip="gold")
    loft(m, GRIP if full else GRIP[::2], S, False, n8=full, axis="u", strip="lac", caps=(None, None if full else gd))
    if full: loft(m, [(-7.9, .7, 8.7, 2.85), (-9.0, .9, 8.5, 2.6)], lambda t, u: uv("gold", t/9, .3 if u > -8.5 else .7), True, (None, gd), axis="u", strip="gold")
    if not full:
        loft(m, [(5, -.6, 7.6, 3.4), (38, -.2, 5.8, 4.0)], S, True, n8=False, strip="lac"); loft(m, [(38, -.2, 5.8, 4.0), (78, .4, 5.6, 3.9)], F, True, n8=False, strip="lac")
        cyl(m, [(8, 3.2), (80, 3.2)], 4, 0, CU, BR, (lambda a, u: uv("gold", .5, .7), None)); cyl(m, [(78, 3.4), (85, 8.6), (99, 8.8)], 6, 0, CU, LA, (None, LE_))
        cyl(m, [(8, 2.7), (31, 2.9)], 4, 0, 14.5, lambda t, a: proj("scope", t, a), (EY(2.6), EY(2.8))); box(m, 17, 21, 9.4, 13, 1.1, top=False)
        L_ = [(-4.7, 1.2, 12), (-4.7, 1.2, 31), (-4.7, 6.8, 30), (-4.7, 6.8, 14)]; m.new(); m.quad(L_, [proj("lock", p[2], p[1]) for p in L_], (-1, 0, 0)); m.new()
        for P_, k_ in (([(-4.8, 6.6, 14), (-4.8, 6.6, 17), (-4.8, 12.4, 21), (-4.8, 12.4, 17)], uv("gold", .5, .3)), ([(-4.8, 6.6, 26), (-4.8, 6.6, 28.6), (-4.8, 12.4, 27), (-4.8, 12.4, 25)], STEEL)):
            for s_ in (1, -1): m.quad(P_, [k_]*4, (s_, 0, 0))
        return m
    # receiver, then the free straight fore-end for the left hand (39 .. 72)
    loft(m, [(5.0, .3, 7.7, 2.9), (10, -.7, 7.8, 3.9), (30, -.7, 6.2, 4.1), (39, .3, 5.6, 4.0)], S, False, strip="lac")
    loft(m, [(39, .3, 5.6, 4.0), (72, .3, 5.6, 4.0), (78, .8, 5.8, 3.9)], F, False, strip="lac")
    cyl(m, [(7.6, 3.0), (80, 3.0)], 9, 0, CU, BR, (lambda a, u: uv("gold", .5, .7), None))
    RU = lambda t, u: proj("rope", t, .02 + .96*(u + 1.6)/12.6); loft(m, [(32.2, -.9, 10.0, 4.1), (32.7, -1.4, 10.8, 4.8), (38.3, -1.0, 10.8, 4.8), (38.8, -.1, 10.0, 4.0)], RU, False, k=.5, strip="rope")          # rope, behind the place of the left hand
    loft(m, [(73.0, -.4, 10.9, 4.6), (76.6, -.4, 10.9, 4.6)], lambda t, u: uv("gold", (t - 73)/4, (11 - u)/11.6), True, (gd, gd), k=.5, strip="gold")
    # ship's lantern at the muzzle
    cyl(m, [(77.6, 3.2), (80.2, 5.0), (84.2, 7.2), (84.5, 8.7), (87.0, 8.7), (87.1, 7.7), (96.4, 7.7), (96.5, 8.7), (99.0, 8.7)], 12, 0, CU, LA)
    m.new(); A_ = [2*pi*i/12 for i in range(13)]; LR = [(99.0, 8.7), (99.2, 7.5), (101.5, 4.6), (102.6, 0)]
    for j in range(3):
        (t0, r0), (t1, r1) = LR[j], LR[j+1]
        for a, b in zip(A_, A_[1:]): q = lambda r, z, t: np.array((r*cos(z), CU + r*sin(z), t)); am = (a + b)/2; P_ = [q(r0, a, t0), q(r0, b, t0), q(r1, b, t1), q(r1, a, t1)]; m.quad(P_, [uv("gold", .5, .2)]*4 if j == 0 else [LE_(p[0], p[1] - CU) for p in P_], (.4*cos(am), .4*sin(am), 1), j == 0)
    # telescope on two thick mounts
    cyl(m, [(8, 2.7), (10, 2.7), (10.1, 2.15), (25.6, 2.15), (27.2, 2.9), (31, 2.9)], 8, 0, 14.6, lambda t, a: proj("scope", t, a), (EY(2.7), EY(2.9)))
    for t in (13.2, 22.4): box(m, t, t + 2.4, 9.6, 13.2, 1.2, top=False)
    # trigger and guard
    tube(m, [(0, -.5, 20.5), (0, -5.4, 18.6), (0, -8.6, 13.2), (0, -8.3, 7.8)], .7, "gold"); tube(m, [(0, -.5, 13.4), (0, -5.0, 11.6)], [.75, .45], "gold")
    # flintlock on his left side, close to the gun: plate, cock with flint, pan, steel
    a = -4.55; L_ = [(11.6, 2.0), (14.6, .6), (29.6, .8), (31.4, 3.4), (30.0, 6.2), (15.4, 6.2), (12.4, 4.6)]; slab(m, [(a, u, t) for t, u in L_], [proj("lock", t, u) for t, u in L_], (.55, 0, 0))
    b = a - .95; tube(m, [(b, 3.0, 17.0), (b, 6.4, 15.2), (b, 9.6, 15.6), (b, 11.6, 18.2)], [1.2, 1.0, .95, 1.15], "gold", ends=True); tube(m, [(b, 11.0, 16.8), (b, 14.0, 16.2)], [.7, .85], "gold", ends=True)
    slab(m, [(b, 10.4, 18.0), (b, 12.6, 18.0), (b, 11.6, 21.2), (b, 10.4, 21.2)], [STEEL]*4, (.7, 0, 0), "steel")
    box(m, 22.4, 28.6, 5.6, 7.4, .95, a - .7); slab(m, [(b, 7.2, 24.6), (b, 7.2, 28.0), (b, 8.6, 27.0), (b, 13.0, 27.6), (b, 13.0, 26.2), (b, 9.6, 25.0)], [STEEL]*6, (.75, 0, 0), "steel")
    # a small coral on the collar of the lantern, on his left at the top
    r0 = np.array((-3.6, CU + 5.0, 82.6)); E_ = [((0, 0, 0), (-1.4, 3.0, -.4), (-1.6, 5.2, 1.2), .95), ((-.9, 2.0, -.2), (-3.4, 3.6, -1.6), None, .75), ((-1.2, 2.6, -.3), (.6, 4.6, -1.8), None, .75)]
    for p, q, e, r in E_: Q_ = [r0 + x for x in (p, q, e) if x is not None]; tube(m, Q_, [r]*(len(Q_) - 1) + [r*.6], "coral", 3, ends=False)
    return m

ROOT = os.path.normpath(os.path.join(HERE, "../../.."))
REF = os.path.join(ROOT, "game/characters/rifle/gear/rifle_male_weapon_g1_hq.fbx")
D = V((-.61, -.7832624, -.12)).normalized()
U = V((.675, -.593, .442)); U = (U - D*U.dot(D)).normalized(); R = D.cross(U)
LIMIT = {0: 900, 2: 120}

def load(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, use_image_search=False)
    new = [o for o in bpy.data.objects if o not in old]
    return next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH")

def make(M, name, arm, mat, O):
    bm = bmesh.new(); lay = bm.loops.layers.uv.new("UVMap"); ids = {}
    for part, P, W, flat in M.F:
        vs = []; P, W = P[::-1], W[::-1]
        for p in P:
            k = (part, *(round(float(c), 3) for c in p))
            if k not in ids: ids[k] = bm.verts.new(O + R*float(p[0]) + U*float(p[1]) + D*float(p[2]))
            vs.append(ids[k])
        if bm.faces.get(vs): vs = [bm.verts.new(v.co) for v in vs]
        f = bm.faces.new(vs); f.smooth = not flat
        for l, q in zip(f.loops, W): l[lay].uv = q
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.vertex_groups.new(name="hand_r").add(range(len(me.vertices)), 1.0, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); arm, ref = load(REF)
    O = arm.data.bones["hand_r"].head_local - R*5.3
    q = np.array([((v.co - O).dot(R), (v.co - O).dot(U), (v.co - O).dot(D)) for v in ref.data.vertices])
    print("REFERENCE t %.1f .. %.1f length %.1f, u %.1f .. %.1f" % (q[:, 2].min(), q[:, 2].max(), np.ptp(q[:, 2]), q[:, 1].min(), q[:, 1].max()))
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_rifle_weapon_g6"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, "rifle_weapon-g6" + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
    obs = []
    for lod in (0, 2):
        ob = make(model(lod), "rifle_male_weapon_g6_hq" + ("_lod2" if lod else ""), arm, mat, O); obs.append(ob)
        n = len(ob.data.polygons); P = [v.co - O for v in ob.data.vertices]
        s = lambda ax: (min(p.dot(ax) for p in P), max(p.dot(ax) for p in P))
        ok = all([g.weight for g in v.groups] == [1.0] for v in ob.data.vertices)
        print("CHECK", ob.name, n, "/", LIMIT[lod], "ok" if n <= LIMIT[lod] else "TOO MANY", "| weights", "ok" if ok else "BAD",
              "| t %.1f .. %.1f" % s(D), "length %.1f" % (s(D)[1] - s(D)[0]), "width %.1f" % (s(R)[1] - s(R)[0]), "u %.1f .. %.1f" % s(U))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g6.blend"), compress=True); print("SAVED"); sheet(obs, O)

def sheet(obs, O):
    s = bpy.context.scene; obs[1].hide_viewport = False; s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8
    s.view_settings.view_transform = "Standard"; s.render.film_transparent = True
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    def flat(name, col=None, img=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8
        if col: b.inputs["Base Color"].default_value = col
        else: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        return m
    ra, ref = load(REF)
    ga, glove = load(os.path.join(HERE, "../g6/rifle_male_gloves_g6_hq.fbx"))
    for a, o, mt in ((ra, ref, flat("ref", (.12, .45, 1, 1))), (ga, glove, flat("glove", img=os.path.join(HERE, "../g6/rifle_g6.png")))):
        a.scale = (1, 1, 1); o.data.materials.clear(); o.data.materials.append(mt)
    bm = bmesh.new(); bm.from_mesh(glove.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > 0], context="VERTS"); bm.to_mesh(glove.data); bm.free()
    p = os.path.join(HERE, "sheet.png"); allo = [obs[0], obs[1], glove, ref]; BG = np.array([35, 44, 63])/255
    def shot(wd, h, show, look, up, size, at, raw=False):
        for o in allo: o.hide_render = o not in show
        G = lambda v: R*v[0] + U*v[1] + D*v[2]; z = G(look).normalized(); y = G(up); y = (y - z*y.dot(z)).normalized(); X = y.cross(z); M = Matrix((X, y, z)).transposed()
        cam.matrix_world = Matrix.Translation(O + G(at) + z*1000) @ M.to_4x4(); cam.data.ortho_scale = size
        k = (M @ V((-.45, .75, .6))).normalized(); sun.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = wd, h; s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = a[..., 3:]
        return a if raw else np.concatenate([a[..., :3]*al + BG*(1 - al), np.ones_like(al)], 2)
    A, B, H, F = allo; mid = (0, 5, 47.5); up = (0, 1, 0); L = (-1, 0, 0)
    over = shot(1000, 300, [A], L, up, 148, mid); r = shot(1000, 300, [F], L, up, 148, mid, True); k = r[..., 3:]*.5; over[..., :3] = over[..., :3]*(1 - k) + r[..., :3]*k
    row = lambda *x: np.concatenate(x, 1)
    out = [row(shot(1000, 300, [A], L, up, 148, mid), shot(1000, 300, [A], (1, 0, 0), up, 148, mid)),
           row(over, shot(1000, 300, [B], L, up, 148, mid)),
           row(shot(1000, 470, [A], (0, 1, 0), (1, 0, 0), 148, mid), shot(500, 470, [A], (0, 0, 1), up, 52, (0, 5, 0)), shot(500, 470, [A, H], L, up, 60, (0, 3, 8))),
           row(shot(700, 520, [A], (-.75, .5, .75), up, 124, (0, 4, 47)), shot(700, 520, [A, H], (.8, .55, .35), up, 132, (0, 4, 47)), shot(600, 520, [A, H], (1, .25, -.1), up, 62, (0, 3, 10)))]
    S = np.concatenate(out[::-1], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")

main()
