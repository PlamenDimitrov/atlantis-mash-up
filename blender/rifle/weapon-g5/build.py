"""Shogun Carp Matchlock, grade 5 main weapon of the Rifle hero. blender -b --factory-startup --python build.py
Same grip, origin and axes as weapon-g4 / rifle_male_weapon_g1_hq.fbx. Mesh space: a (his right +), u (up), t (forward), cm."""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

ISL = dict(side=(8, 8, 488, 176), fore=(8, 200, 380, 60), lock=(404, 200, 92, 60), carp=(8, 276, 300, 150), barrel=(8, 442, 300, 56),
           gold=(324, 276, 90, 56), fin=(324, 348, 90, 80), mouth=(430, 276, 70, 70), eye=(430, 362, 58, 58), cord=(324, 444, 90, 20), lac=(324, 480, 90, 24), flame=(430, 436, 58, 58))
BOX = dict(side=(-23, 12, 38, -10), fore=(36, 6.5, 82, -1.0), lock=(10, 10, 33, 0), carp=(75, 90, 100, -90), barrel=(7, 90, 103, -90), mouth=(-4, 4, 4, -4), eye=(-1, 1, 1, -1), fin=(0, 1, 1, 0))
STOCK = [(-20.4, -6.7, 6.5, 3.5), (-11.5, -4.6, 6.3, 3.2), (-3.5, -.4, 6.5, 2.7), (5.5, .4, 7.6, 2.8)]
GRIP = [(2.4, 1.6, 8.6, 2.5), (-3, 1.2, 8.3, 2.5), (-8.1, 1.0, 8.4, 2.6)]
CU = 7.2         # height of the barrel's middle

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    S, PAD = 4, 8
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    INK = "#1c1210"
    R_, RD, RDD, RL, RLL = "#cb3328", "#94201c", "#561110", "#ec6048", "#ffc2a6"       # red lacquer, as the armor
    K_, KD, KL, KLL = "#3a3634", "#262322", "#625c57", "#a8a29a"                       # black lacquer
    G_, GD, GDD, GL_, GLL = "#dca63a", "#9a6a22", "#5a3a12", "#fbd878", "#fff6cf"      # gold
    ST, SD, SL, SLL = "#5a5653", "#35312f", "#8a8580", "#c9c3bb"                       # dark steel
    IR, IL, ILL = GD, G_, GLL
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
    def gold(c, P, w): c.line(P, w*1.5, INK); c.line(P, w, G_); c.line(P, w*.35, GL_)
    def scales(c, x0, x1, y0, y1, st, sy, pick):       # tips toward the stock, every scale over the one behind it
        for j in range(int((x1 - x0)/st) + 2):
            t = x0 + j*st
            for i in range(-1, int(abs(y1 - y0)/sy) + 2):
                y = min(y0, y1) + (i + .5*(j % 2))*sy; e, b, l = pick(t)
                arc = lambda k: [(t + st*.3, y - sy*.5*k)] + [(t - st*1.15*k*cos(q), y + sy*.5*k*sin(q)) for q in np.linspace(-pi/2, pi/2, 9)] + [(t + st*.3, y + sy*.5*k)]
                c.fill(arc(1.0), e); c.fill(arc(.8), b); c.line(arc(.58)[3:-3], 1.0, l, .2, .9)
    def blossom(c, x, y, r, col=RL, k=1.0):
        for q in range(5): a = q*2*pi/5 + pi/2; c.fill([(x + r*.55*cos(a) + r*.46*cos(z), y + (r*.55*sin(a) + r*.46*sin(z))*k) for z in np.linspace(0, 2*pi, 14)], col)
        for q in range(5): a = q*2*pi/5 + pi/2; c.line([(x, y), (x + r*.6*cos(a), y + r*.6*sin(a)*k)], .9, GL_)
        c.disc(x, y, r*.2, GLL)
    # ---- stock, grip, receiver: black lacquer; red field with a golden wave; gold butt
    c = C("side", K_); bot, top = ip(STOCK, 1), ip(STOCK, 2); X = [-23, -20.4, -11.5, -3.5, 5.5]
    c.fill([(x, bot(x) - 2) for x in X] + [(x, bot(x) + 2.0) for x in X[::-1]], KD, 2.2, .9)
    F = [(-18.6, 9), (-9.4, 9), (-10.4, 3.8), (-6.8, 1.0), (-8.6, -1.6), (-6.5, -9), (-18.6, -9)]; c.fill(F, R_); c.fill([(-18.6, 6.4), (-9.6, 6.4), (-10.6, 4.2), (-18.6, 4.2)], RL, 1.6, .8); c.fill([(-18.6, -3), (-8, -2), (-8, -9), (-18.6, -9)], RD, 2, .8)
    c.line(F[1:6], 3.6, INK); c.line(F[1:6], 2.3, G_); c.line(F[1:6], .8, GL_)
    for k in range(4): c.line([(-19, -5.6 + k*1.15), (-15, -4.4 + k*1.1), (-11.5, -3.4 + k*.8), (-8.6, -2.6 + k*.35)], 1.5, G_ if k % 2 else GL_, .15)          # the wave rises and curls
    W = [(-19, -.8), (-16.6, 1.2), (-14.4, 3.2), (-12.2, 3.4), (-11.0, 1.8), (-12.0, .3), (-13.4, .8), (-13.0, 1.9)]; c.line(W, 7.5, INK, .3); c.line(W, 6, G_); c.line([(x - .1, y + .28) for x, y in W], 2.2, GL_, .3)
    for x, y, r in ((-14.6, 4.6, .75), (-12.6, 5.0, .8), (-10.9, 4.0, .7), (-16.8, 3.2, .7), (-10.4, 2.2, .55), (-15.8, 5.2, .4), (-11.6, -.8, .4)): c.disc(x, y, r*1.3, INK); c.disc(x, y, r, GL_); c.disc(x - .1, y + .15, r*.5, GLL)
    c.fill([(-7, 6.2), (5, 7.2), (5, 6.0), (-3, 5.1), (-7, 5.0)], KL, 1.5, .95); c.line([(-6, 5.6), (-2.5, 5.7), (4.5, 6.7)], 1.6, KLL, .8, .8)
    c.fill([(.2, -1.0), (9.6, -2.4), (9.6, -10), (.2, -10)], K_); c.rect(.2, .5, 2.6, -10, KL, 1.8, .9); c.line([(1.5, -1), (1.5, -7)], 1.4, KLL, .7, .7); c.rect(7.2, -1, 9.8, -10, KD, 1.8, .9)
    for y in (-2.0, -3.0, -5.4, -6.4): c.line([(-.4, y), (10, y - .5)], 4.6, INK); c.line([(-.4, y), (10, y - .5)], 3.2, R_); c.line([(-.4, y + .13), (10, y - .37)], 1, RL)
    c.rect(0, -7.6, 10, -10, GD); c.rect(0, -7.75, 10, -8.5, GL_, .5); c.line([(0, -7.55), (10, -7.55)], 1.6, INK)
    blossom(c, -4.2, 2.6, 1.7); blossom(c, 1.4, 3.4, 1.35, R_); c.line([(-2.4, 2.4), (-1.2, 1.2), (.4, 1.6), (.2, 2.4)], 1.1, G_); c.line([(-5.6, 1.2), (-6.0, .4), (-5, .1)], 1, G_)
    c.rect(-23, 12, -18.6, -10, G_); c.rect(-22.8, 12, -21.6, -10, GL_, .6, .9); c.rect(-20.0, 12, -18.8, -10, GD, .8, .8); c.rect(-18.9, 12, -18.5, -10, INK)
    for y in (4.6, -4.4): c.rivet(-20.6, y, .5)
    c.rect(9.6, 12, 39, -10, K_); c.rect(9.6, 6.4, 39, 4.4, KL, 1.6, .85); c.rect(9.6, .6, 39, -10, KD, 2, .9); blossom(c, 14.0, 2.6, 1.8); blossom(c, 19.2, 3.6, 1.2, R_); c.line([(15.8, 2.2), (17, 1.2), (18.4, 1.8), (18.6, 2.6)], 1.1, G_)
    Q = [(39, 9), (25.6, 9), (27.4, 4.2), (24.8, 2.0), (26.4, -9), (39, -9)]; c.fill(Q, R_); c.fill([(27.4, 5.8), (39, 5.8), (39, 4.0), (27, 4.0)], RL, 1.4, .85); c.rect(26.5, .8, 39, -9, RD, 1.6, .85); c.line(Q[1:5], 3, INK); c.line(Q[1:5], 1.9, G_); blossom(c, 31.5, 2.5, 1.7, GL_); c.put()
    # ---- fore-end: red lacquer, then black and gold scales, then red and gold scales toward the muzzle
    c = C("fore", R_); c.rect(35, 5.8, 60, 3.9, RL, 1.2, .85)
    scales(c, 46.5, 84, 7, -1.6, 1.75, 1.75, lambda t: (GD, K_, KL) if t < 57 else ("#c8902e", R_, RL)); c.rect(45, 1.3, 84, -2, INK, 2, .35)
    c.fill([(35, 7), (44.5, 7), (46.4, 2.6), (43.6, -2), (35, -2)], R_); c.fill([(35, 5.6), (44.6, 5.6), (45.4, 4.0), (35, 4.0)], RL, 1.2, .85); c.fill([(35, 1.0), (44.4, 1.0), (43.6, -2), (35, -2)], RD, 1.2, .85); c.line([(44.5, 7), (46.4, 2.6), (43.6, -2)], 3, INK); c.line([(44.5, 7), (46.4, 2.6), (43.6, -2)], 1.9, GL_); blossom(c, 40.2, 2.7, 1.6, GL_); c.put()
    # ---- octagonal steel barrel: x along, y the angle round it (90 top)
    c = C("barrel", ST); c.rect(6, 95, 104, 64, SL, .8); c.rect(6, 82, 104, 74, SLL, 1.5, .7); c.rect(6, 22, 104, -22, ST); c.rect(6, -20, 104, -95, SD, 1, .95); c.rect(6, 23, 104, 19, SLL, .3, .8); c.rect(6, 68, 104, 65, SLL, .3, .8); c.rect(100.6, 95, 104, -95, SL, .5, .6); c.line([(100.2, 95), (100.2, -95)], 1.6, INK); c.put()
    # ---- carp: x along, y the angle (90 back of the fish, -90 belly)
    c = C("carp", G_); scales(c, 75, 92, 95, -95, 1.7, 21, lambda t: (GDD, R_, RL) if t < 79.4 else (GDD, G_, GL_)); c.rect(74, -45, 92, -95, GDD, 4, .45); c.rect(74, 90, 92, 55, GLL, 5, .3)
    H = [(101, 95), (89.6, 95), (88.4, 40), (89.4, -10), (92, -55), (92.5, -95), (101, -95)]; c.fill(H, G_); c.fill([(90, 95), (101, 95), (101, 45), (89.5, 45)], GL_, 3, .75); c.fill([(92, -40), (101, -40), (101, -95), (92, -95)], GD, 4, .9)
    c.line(H[1:6], 4.6, GDD, .4); c.line([(x + .28, y) for x, y in H[1:6]], 1.8, GLL, .4, .9); c.line([(91.6, 62), (91.0, 20), (92.6, -35)], 1.8, GD, .5)
    c.fill([(94.6 + 1.75*cos(q), 27 + 21*sin(q)) for q in np.linspace(0, 2*pi, 30)], GDD, .5); c.fill([(94.6 + 1.45*cos(q), 27 + 17*sin(q)) for q in np.linspace(0, 2*pi, 30)], INK)
    c.fill([(97.0, 48), (97.6, 54), (97.5, 42)], INK, .3); c.line([(94.5, -14), (96.6, -22), (98.6, -12)], 2.6, GDD, .4); c.line([(94.5, -10), (96.6, -17), (98.6, -7)], 1.4, GLL, .4)
    c.rect(98.4, 95, 101, -95, GL_, .8, .9); c.line([(98.2, 95), (98.2, -95)], 2, GDD, .3); c.put()
    c = C("eye", G_); c.disc(0, 0, 1, GDD); c.disc(0, 0, .84, GL_); c.disc(0, 0, .62, INK); c.disc(0, 0, .5, "#6b3410"); c.disc(0, 0, .3, "#0c0706"); c.disc(-.2, .26, .16, "#ffffff"); c.put()
    # ---- mouth and bore
    c = C("mouth", RDD); c.disc(0, 0, 3.4, "#2a0a08", 3); c.put()
    c = C("fin", G_); c.rect(0, .35, 1, -.1, GD, 4, .7)
    for i in range(7): x = .06 + i*.147; c.line([(.5 + (x - .5)*.55, 0), (x, 1)], 2.6, GDD, .3, .9); c.line([(.5 + (x - .5)*.55 + .04, 0), (x + .045, 1)], 1.8, GLL, .4, .8)
    c.put()
    # ---- lock plate with scrolls
    c = C("lock", G_); c.rect(9, 11, 34, 6.4, GL_, 2, .8); c.rect(9, 2.4, 34, -1, GD, 2, .9)
    for x, y, r in ((21.2, 3.9, 1.2), (24.6, 4.0, 1.1)): c.line([(x + r*(1 - q/9)*cos(q), y + r*(1 - q/9)*sin(q)) for q in np.linspace(0, 6.5, 24)], 1.4, GDD, .2)
    c.line([(11, 3.0), (20, 2.2), (31, 3.0)], 1.2, GDD, .2); c.line([(11, 2.7), (20, 1.9), (31, 2.7)], .8, GLL, .2); c.disc(29, 4.2, .6, INK); c.disc(29, 4.2, .42, GLL); c.put()
    c = C("gold", G_); c.rect(-1, .62, 2, 2, GD, 3, .95); c.rect(-1, .12, 2, .42, GL_, 2.4, .95); c.rect(-1, .2, 2, .3, GLL, 1, .8); c.put()
    c = C("lac", K_); c.rect(-1, .62, 2, 2, KD, 3, .9); c.rect(-1, .14, 2, .44, KL, 2, .9); c.rect(-1, .24, 2, .32, KLL, 1, .5); c.put()
    c = C("cord", R_)
    for i in range(-1, 11): x = i/10; c.line([(x, -.1), (x + .09, 1.1)], 1.8, RDD, .2); c.line([(x + .04, -.1), (x + .13, 1.1)], 1.8, RL, .3, .85)
    c.rect(.86, -1, 2, 2, INK, 1, .9); c.put()
    c = C("flame", "#ff9a24"); c.rect(-1, .55, 2, 2, "#ffd45e", 6); c.rect(-1, .8, 2, 2, "#fff6cc", 5); c.rect(-1, -1, 2, .18, "#f2701a", 5, .9); c.gl.paste(255, (0, 0) + c.gl.size); c.put()
    A.save(os.path.join(HERE, "rifle_weapon-g5.png"))
    GL.convert("RGB").save(os.path.join(HERE, "rifle_weapon-g5_glow.png"))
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

def slab(m, poly, uvs, off, key="fin"):
    """Flat body: poly = 3D outline, off = vector of half the thickness; the edge takes the gold strip."""
    m.new(); P = [np.array(p, float) for p in poly]; o = np.array(off, float); c = sum(P)/len(P); n = len(P)
    for s in (1, -1):
        for i in range(1, n - 1): m.tri([P[0] + o*s, P[i] + o*s, P[i+1] + o*s], [uvs[0], uvs[i], uvs[i+1]], o*s)
    for i in range(n):
        j = (i + 1) % n; e = np.cross(P[j] - P[i], o); e = e if e.dot((P[i] + P[j])/2 - c) > 0 else -e
        m.quad([P[i] - o, P[j] - o, P[j] + o, P[i] + o], [uv("gold", .1, .5), uv("gold", .9, .5), uv("gold", .9, .15), uv("gold", .1, .15)], e)
jaw = lambda t, a: t - 2.9*max(0, (t - 95)/5)*max(0, abs(cos(a)))**2.2          # the corners of the open mouth lie further back
def body(m, rings, n, key, flat=False):
    """Oval body along t: rings = (t, middle height, half height, half width, optional t in the texture)."""
    m.new(); A_ = [2*pi*i/n for i in range(n)]; f = lambda a: math.degrees(math.asin(max(-1, min(1, sin(a))))); R_ = [[np.array((r[3]*cos(a), r[1] + r[2]*sin(a), jaw(r[0], a))) for a in A_] for r in rings]
    for j in range(len(rings) - 1):
        p, q = rings[j], rings[j+1]
        for i in range(n):
            k = (i + 1) % n; am = A_[i] + pi/n; dt, dr = q[0] - p[0], (q[2] + q[3] - p[2] - p[3])/2; tp, tq = p[-1] if len(p) > 4 else p[0], q[-1] if len(q) > 4 else q[0]
            m.quad([R_[j][i], R_[j][k], R_[j+1][k], R_[j+1][i]], [proj(key, tp, f(A_[i])), proj(key, tp, f(A_[k])), proj(key, tq, f(A_[k])), proj(key, tq, f(A_[i]))], (dt*cos(am), dt*sin(am), -dr), flat)
CARP = [(76.4, 5.2, 4.2, 4.4), (80, 5.8, 5.4, 5.0), (84.5, 6.4, 6.6, 5.9), (89, 6.6, 7.1, 6.4), (93, 6.7, 6.5, 6.0), (96.4, 6.9, 5.3, 5.1), (98.4, 7.0, 4.9, 4.7), (99.5, 7.1, 5.7, 5.1), (100.1, 7.1, 5.0, 4.6)]
def octo(m, t0, t1, r, cap=False, n=8):
    a0 = pi/n; A_ = [a0 + 2*pi*i/n for i in range(n)]; f = lambda i: (67.5, 90, 67.5, 22.5, -22.5, -67.5, -90, -67.5)[i]; m.new(); P = lambda a, t: np.array((r*cos(a), CU + r*sin(a), t))
    for i in range(n):
        a, b = A_[i], A_[(i + 1) % n]; am = a + pi/n; s = math.degrees(math.asin(max(-1, min(1, sin(am))))); q = min(max(s, -80), 80); lo, hi = (q - 20, q + 20)
        ya, yb = (hi, lo) if sin(a) > sin(b) else (lo, hi)
        m.quad([P(a, t0), P(b, t0), P(b, t1), P(a, t1)], [proj("barrel", t0, ya), proj("barrel", t0, yb), proj("barrel", t1, yb), proj("barrel", t1, ya)], (cos(am), sin(am), 0))
    if cap:          # ring of steel round a dark bore
        for i in range(n):
            a, b = A_[i], A_[(i + 1) % n]; k = lambda q, z: np.array((z*cos(q), CU + z*sin(q), t1 + .02)); m.quad([k(a, r), k(b, r), k(b, r*.62), k(a, r*.62)], [proj("barrel", 102, 80), proj("barrel", 102, 80), proj("barrel", 101, 40), proj("barrel", 101, 40)], (0, 0, 1))
            m.tri([k(a, r*.62), k(b, r*.62), np.array((0, CU, t1 + .02))], [proj("mouth", 0, 0)]*3, (0, 0, 1))
def fins(m, full):
    U3 = lambda P: [uv("fin", x, y) for x, y in P]
    D_ = [((0, 12.4, 78.6), (.0, 1)), ((0, 16.6, 79.6), (.05, 0)), ((0, 17.6, 83.0), (.35, 0)), ((0, 16.0, 87.4), (.7, 0)), ((0, 12.6, 91.4), (1, 1))]
    F_ = lambda s: [((s*5.2, 4.4, 89.0), (.9, 1)), ((s*5.0, 1.6, 86.6), (.1, 1)), ((s*9.0, -1.8, 81.4), (.0, 0)), ((s*11.4, .6, 80.6), (.4, 0)), ((s*11.2, 3.4, 82.4), (.75, 0))]
    if full:
        slab(m, [(p[0], p[1] - (1.6 if u[1] else 0), p[2]) for p, u in D_], U3([u for _, u in D_]), (.65, 0, 0))
        for s in (1, -1): slab(m, [p for p, _ in F_(s)], U3([u for _, u in F_(s)]), (s*.3, .5, -.1))
        return
    m.new(); d = [np.array(D_[i][0], float) - (0, 2, 0) if i in (0, 4) else np.array(D_[i][0], float) for i in (0, 2, 4)]
    for s in (1, -1): m.tri(d, U3([D_[i][1] for i in (0, 2, 4)]), (s, 0, 0)); f_ = [np.array(F_(s)[i][0], float) for i in (0, 2, 4)]; m.tri(f_, U3([F_(s)[i][1] for i in (0, 2, 4)]), (0, 1, 0)); m.tri(f_, U3([F_(s)[i][1] for i in (0, 2, 4)]), (0, -1, 0))

def model(lod):
    m = Mesh(); full = not lod
    S = lambda t, u: proj("side", t, u); F = lambda t, u: proj("fore", t, u)
    gd = lambda p: uv("gold", .5, .4 - (p[1] - 3)/40); lc = lambda p: uv("lac", .5, .5)
    # stock, butt plate, trigger grip: same shape and place as weapon-g4
    loft(m, STOCK if full else [STOCK[0], STOCK[2], STOCK[3]], S, False, n8=full, strip="lac", caps=(None if full else gd, None))
    if full: loft(m, [(-22.4, -6.7, 6.5, 3.3), (-21.8, -7.1, 6.9, 3.8), (-18.7, -6.7, 6.8, 3.75), (-18.6, -6.2, 6.3, 3.3)], S, True, (gd, None), strip="gold")
    loft(m, GRIP if full else GRIP[::2], S, False, n8=full, axis="u", strip="lac", caps=(None, None if full else gd))
    if full: loft(m, [(-7.9, .7, 8.7, 2.85), (-9.0, .9, 8.5, 2.6)], lambda t, u: uv("gold", t/9, .3 if u > -8.5 else .7), True, (None, gd), axis="u", strip="gold")
    if not full:
        loft(m, [(5, -.6, 7.6, 3.4), (38, -.2, 5.8, 4.0)], S, True, n8=False, strip="lac"); loft(m, [(38, -.2, 5.8, 4.0), (78, .4, 5.6, 3.9)], F, True, n8=False, strip="lac")
        cyl(m, [(8, 3.0), (101.5, 3.0)], 5, 0, CU, lambda t, a: proj("barrel", t, a), (lambda a, u: uv("lac", .5, .5), lambda a, u: proj("mouth", 0, 0)), True)
        body(m, [CARP[0], CARP[3], CARP[5], CARP[7]], 6, "carp"); fins(m, False)
        L_ = [(-4.7, 1.2, 12), (-4.7, 1.2, 31), (-4.7, 6.8, 30), (-4.7, 6.8, 14)]; m.new(); m.quad(L_, [proj("lock", p[2], p[1]) for p in L_], (-1, 0, 0)); m.new()
        for P_, k_ in (([(-4.8, 6.6, 15), (-4.8, 6.6, 17), (-4.8, 12.6, 25), (-4.8, 12.6, 19.5)], ("gold", .3)), ([(-4.8, 6.6, 28.2), (-4.8, 6.6, 30.2), (-4.8, 13, 30), (-4.8, 13, 28.4)], ("cord", .5))):
            for s_ in (1, -1): m.quad(P_, [uv(k_[0], .5, k_[1])]*4, (s_, 0, 0))
        return m
    # receiver, then the free straight fore-end for the left hand
    loft(m, [(5.0, .3, 7.7, 2.9), (10, -.7, 7.8, 3.9), (30, -.7, 6.2, 4.1), (39, .3, 5.6, 4.0)], S, False, strip="lac")
    loft(m, [(39, .3, 5.6, 4.0), (72, .3, 5.6, 4.0), (78, .8, 5.8, 3.9)], F, False, strip="lac")
    octo(m, 7.6, 98, 3.0); octo(m, 95, 102.6, 3.35, True); m.new()
    for i in range(1, 7): Q_ = [np.array((3*cos(pi/8 + pi/4*j), CU + 3*sin(pi/8 + pi/4*j), 7.6)) for j in (0, i, i + 1)]; m.tri(Q_, [proj("barrel", 9, 0)]*3, (0, 0, -1))
    loft(m, [(73.0, -.5, 11.0, 4.7), (76.8, -.5, 11.0, 4.7)], lambda t, u: uv("gold", (t - 73)/4, (11 - u)/11.6), True, (gd, gd), k=.5, strip="gold")
    slab(m, [(0, 9.8, 26), (0, 12.0, 26.4), (0, 11.4, 29), (0, 9.8, 30.5)], [uv("lac", .5, .4)]*4, (.7, 0, 0))          # small rear sight
    # carp round the muzzle: body, open mouth, eyes, fins
    body(m, CARP, 12, "carp"); m.new()
    R0 = [np.array((4.6*cos(2*pi*i/12), 7.1 + 5.0*sin(2*pi*i/12), jaw(100.1, 2*pi*i/12))) for i in range(12)]; R1 = [np.array((3.2*cos(2*pi*i/12), CU + 3.2*sin(2*pi*i/12), 95.6)) for i in range(12)]
    for i in range(12): k = (i + 1) % 12; am = 2*pi*(i + .5)/12; m.quad([R0[i], R0[k], R1[k], R1[i]], [proj("mouth", 2.4*cos(q), 2.4*sin(q)) for q in (2*pi*i/12, 2*pi*k/12)] + [proj("mouth", 0, 0)]*2, (-cos(am), -sin(am), .6), False)
    for s in (1, -1):
        c = np.array((s*5.25, 9.35, 94.3)); n_ = np.array((s*.84, .46, .28)); n_ /= np.linalg.norm(n_); x = np.cross((0, 1, 0), n_); x /= np.linalg.norm(x); y = np.cross(n_, x); m.new()
        E = [(cos(q), sin(q)) for q in np.linspace(0, 2*pi, 9)]
        for p, q in zip(E, E[1:]): m.tri([c + n_*1.0, c + (x*p[0] + y*p[1])*1.75, c + (x*q[0] + y*q[1])*1.75], [proj("eye", 0, 0), proj("eye", *p), proj("eye", *q)], n_, False)
    fins(m, True)
    # trigger and guard
    tube(m, [(0, -.5, 20.5), (0, -5.4, 18.6), (0, -8.6, 13.2), (0, -8.3, 7.8)], .7, "gold"); tube(m, [(0, -.5, 13.4), (0, -5.0, 11.6)], [.75, .45], "gold")
    # matchlock on his left side, close to the gun
    a = -4.55; L_ = [(11.6, 2.0), (14.6, .6), (29.6, .8), (31.6, 3.4), (30.2, 6.4), (15.4, 6.4), (12.4, 4.6)]; slab(m, [(a, u, t) for t, u in L_], [proj("lock", t, u) for t, u in L_], (.55, 0, 0))
    b = a - 1.1; tube(m, [(b, 3.4, 16.2), (b, 7.0, 15.8), (b, 10.4, 17.6), (b, 12.6, 21.0), (b, 12.2, 24.4), (b, 9.8, 26.0)], [1.05, .9, .8, .8, .8, .95], "gold", ends=True)
    tube(m, [(b, 11.4, 18.6), (b, 14.8, 17.0)], [.75, .6], "gold", ends=True); cyl_ = [np.array((b - .9, 3.4 + 1.5*sin(q), 16.2 + 1.5*cos(q))) for q in np.linspace(0, 2*pi, 7)]; m.new()
    for p, q in zip(cyl_, cyl_[1:]): m.tri([(b - 1.4, 3.4, 16.2), p, q], [proj("lock", 29, 4.2), proj("lock", 30.6, 4.6), proj("lock", 30.6, 4.2)], (-1, 0, 0)); m.quad([p, q, q + (1, 0, 0), p + (1, 0, 0)], [uv("gold", .5, .7)]*4, (0, (p + q)[1]/2 - 3.4, (p + q)[2]/2 - 16.2))
    loft(m, [(25.2, 6.0, 8.0, 1.5), (31.4, 6.0, 8.0, 1.5)], lambda t, u: uv("gold", .5, (8 - u)/2), True, (gd, gd), n8=False, strip="gold"); part = m.part
    m.F = [(p, [q + (b, 0, 0) for q in P] if p == part else P, U_, f) for p, P, U_, f in m.F]
    tube(m, [(b, 7.8, 29.4), (b, 10.4, 29.9), (b, 12.6, 29.2)], [.75, .7, .6], "cord", 4, along=True, ends=True)
    m.new(); fl = [(12.5, .45), (13.8, .95), (17.0, 0)]; Q4 = [2*pi*i/5 for i in range(6)]
    for (u0, r0), (u1, r1) in zip(fl, fl[1:]):
        for p, q in zip(Q4, Q4[1:]): am = (p + q)/2; m.quad([(b + r0*cos(p), u0, 29.2 + r0*sin(p)), (b + r0*cos(q), u0, 29.2 + r0*sin(q)), (b + r1*cos(q), u1, 29.0 + r1*sin(q)), (b + r1*cos(p), u1, 29.0 + r1*sin(p))], [uv("flame", .5, 1 - (u - 12.5)/4.5) for u in (u0, u0, u1, u1)], (cos(am), .1, sin(am)), False)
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
    mat = bpy.data.materials.new("M_rifle_weapon_g5"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, "rifle_weapon-g5" + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
    obs = []
    for lod in (0, 2):
        ob = make(model(lod), "rifle_male_weapon_g5_hq" + ("_lod2" if lod else ""), arm, mat, O); obs.append(ob)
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
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g5.blend"), compress=True); print("SAVED"); sheet(obs, O)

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
    ga, glove = load(os.path.join(HERE, "../g5/rifle_male_gloves_g5_hq.fbx"))
    for a, o, mt in ((ra, ref, flat("ref", (.12, .45, 1, 1))), (ga, glove, flat("glove", img=os.path.join(HERE, "../g5/rifle_g5.png")))):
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
