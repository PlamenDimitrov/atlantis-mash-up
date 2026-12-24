"""Styx Crossbow, grade 2 main weapon of the Rifle hero. blender -b --factory-startup --python build.py"""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi
HERE = os.path.dirname(os.path.abspath(__file__))
# Gun space in cm from the right wrist: a = to the weapon's right, u = up, t = to the muzzle. The middle plane is 5.3 cm left of the wrist.
ISL = dict(side=(8, 8, 488, 176), fore=(8, 200, 488, 84), boxs=(8, 300, 240, 60), boxt=(264, 300, 232, 60), bow=(8, 376, 280, 80), gear=(304, 376, 80, 80),
           front=(400, 376, 80, 80), bronze=(8, 472, 100, 28), dark=(124, 472, 100, 28), wood=(240, 472, 100, 28), string=(356, 472, 60, 28), green=(432, 472, 64, 28))
BOX = dict(side=(-23, 12, 38, -10), fore=(34, 9.2, 98.2, -1.85), boxs=(8, 15.4, 33, 9), boxt=(9.4, 3.6, 31.6, -3.6), gear=(-4.6, 4.6, 4.6, -4.6), front=(-4.4, 9, 4.4, -1.5))
BIG = (21, .9)                                   # middle of the real gear (t, u)
STOCK = [(-20.4, -6.7, 6.5, 3.5), (-11.5, -4.6, 6.3, 3.2), (-3.5, -.4, 6.5, 2.7), (5, .4, 7.4, 2.7)]            # t, bottom, top, half width
BODY = [(4, .2, 8, 3.2), (8.2, -2.6, 9, 4.2), (33, -2.6, 9, 4.2), (36.5, .2, 8.2, 3.9)]
GRIP = [(2.4, 1.6, 8.6, 2.5), (-3, 1.2, 8.3, 2.5), (-8.1, 1.0, 8.4, 2.6)]                                      # u, back, front, half width
BOW = [(3.5, 90.5, 2.5, 2.9, 2.6), (11, 92, 2.3, 2.9, 2.3), (18.5, 89.3, 1.9, 2.5, 2.4), (24.5, 84, 1.4, 1.9, 3.1), (29, 79.6, 1.0, 1.4, 4)]   # a, t, half thickness, half height, u

def gear_line(r0, r1, n):
    return [(r*cos(2*pi*(i + o)/n), r*sin(2*pi*(i + o)/n)) for i in range(n) for r, o in ((r0, -.30), (r1, -.17), (r1, .17), (r0, .30))]

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    S, PAD = 4, 8; rng = np.random.default_rng(7)
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    INK, BK, B2, B3 = "#1c1512", "#2f2824", "#5a4d44", "#85766a"
    LOW, MID, HIGH, SHINE = "#52351f", "#8d6540", "#bd9160", "#f2d29c"
    WD, WM, WL = "#3f2718", "#6e4629", "#98683f"
    G1, G2, G3, GD = "#5cc497", "#a9f5cf", "#d8ffea", "#226b52"
    A = Image.new("RGB", (512, 512), hx(MID)); GL = Image.new("L", (512, 512))
    class C:
        def __init__(c, key, bg):
            c.key = key; c.w, c.h = ISL[key][2:]; c.b = BOX.get(key, (0, 0, 1, 1)); c.k = abs(c.w/(c.b[2] - c.b[0])) if key in BOX else 1
            c.im = Image.new("RGB", ((c.w + 2*PAD)*S, (c.h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
        def q(c, P):
            x0, y0, x1, y1 = c.b; return [(((x - x0)/(x1 - x0)*c.w + PAD)*S, ((y - y0)/(y1 - y0)*c.h + PAD)*S) for x, y in P]
        def lay(c, m, col, blur, glow):
            if blur: m = m.filter(ImageFilter.GaussianBlur(blur*S))
            c.im.paste(Image.new("RGB", c.im.size, hx(col)), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.lay(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):              # w in pixels of the texture
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); r = w*S/2; d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=round(255*al))
            c.lay(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, *r, **k): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], *r, **k)
        def disc(c, x, y, r, col, *z, **k): c.fill([(x + r*cos(i*pi/18), y + r*sin(i*pi/18)) for i in range(36)], col, *z, **k)
        def ring(c, x, y, r, w, col, *z, **k): c.line([(x + r*cos(i*pi/18), y + r*sin(i*pi/18)) for i in range(37)], w, col, *z, **k)
        def rivet(c, x, y, r=.42): c.disc(x, y, r*1.45, INK); c.disc(x, y, r, HIGH); c.disc(x - r*.2, y + r*.3, r*.45, SHINE)
        def edge(c, P, w=5):                                          # polished bronze edge
            c.line(P, w + 2.4, INK); c.line(P, w, MID); c.line(P, w*.6, HIGH); c.line(P, w*.22, SHINE)
        def gear(c, x, y, r, n=9):
            P = [(x + a, y + b) for a, b in gear_line(r*.78, r, n)]; c.line(P + P[:1], 3, INK); c.fill(P, MID); c.ring(x, y, r*.62, 2, HIGH); c.disc(x, y, r*.4, INK); c.disc(x, y, r*.27, HIGH); c.disc(x - r*.06, y + r*.08, r*.1, SHINE)
        def scratch(c, n, x0, y0, x1, y1):
            for _ in range(n): x, y, l = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(.5, 1.6); c.line([(x, y), (x + l, y + l*rng.uniform(.2, .8))], .8, B3, 0, .6)
        def grain(c, x0, x1, mid, n, y0, y1):                         # wood: long soft waves along the stock; mid(x) = height, spread over n lines
            for i in range(n):
                f = (i + .5)/n + rng.uniform(-.03, .03); p = rng.uniform(0, 6); X = np.linspace(x0, x1, 40); a = rng.uniform(.1, .35)
                s, e = sorted(rng.integers(0, 40, 2)); e = max(e, min(s + 14, 40)); s = min(s, 26)
                Y = [y0(x) + (y1(x) - y0(x))*f + a*sin(x*.35 + p) for x in X]
                c.line(list(zip(X[s:e], Y[s:e])), rng.uniform(.9, 1.7), WD, .2, .75); c.line([(x, y - .22) for x, y in zip(X[s:e], Y[s:e])], .8, WL, .3, .5)
        def put(c):
            x, y, w, h = ISL[c.key]
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))
    ip = lambda rows, j: (lambda x: float(np.interp(x, [r[0] for r in rows], [r[j] for r in rows])))
    # stock, trigger grip and metal body from the side
    c = C("side", WM); bot, top = ip(STOCK, 1), ip(STOCK, 2); X = [-23, -20.4, -11.5, -3.5, 5]
    c.fill([(x, top(x) + 2) for x in X] + [(x, top(x) - 1.9) for x in X[::-1]], WL, 1.6, .85); c.fill([(x, bot(x) - 2) for x in X] + [(x, bot(x) + 2.4) for x in X[::-1]], WD, 2.4, .85)
    c.grain(-22, 5, None, 11, bot, top)
    c.ring(-14.5, 1.6, .55, 1.2, WD); c.ring(-14.5, 1.6, 1.1, 1, WD, .2, .7)
    c.rect(-23, 12, -20.0, -10, INK, .5, .6)
    c.fill([(.4, -1.2), (9.4, -2.6), (9.4, -10), (.4, -10)], WM); c.rect(.4, 0, 2.8, -10, WL, 1.6, .7); c.rect(7, -1, 9.6, -10, WD, 1.8, .85)
    for i in range(5): c.line([(1.2 + i*1.7, -1.6), (1.6 + i*1.7 + .3*sin(i), -5), (1.1 + i*1.7, -9)], 1.2, WD, .2, .7)
    c.line([(.2, .1), (4, -.3), (8.6, -3.1)], 7, WD, 1.6, .8)
    body = [(4, .2), (8.2, -2.6), (33, -2.6), (38, -.6), (38, 12), (4, 12)]
    c.fill(body, BK); c.fill([(4, 9.5), (38, 9.5), (38, 4.5), (4, 4.5)], B2, 4, .9); c.rect(8, -.6, 34, -3, INK, 3, .7)
    c.scratch(16, 7, -1.5, 34, 7.5)
    c.edge([(38, 8.6), (8, 8.6), (4.4, 7.4), (4.4, .6), (8.3, -2.2), (33, -2.2), (38, .8)], 5)
    y = 5.2; c.line([(12.5, y + 1.75), (30.5, y + 1.75)], 7, INK, .8, .7); c.line([(12.5, y - 1.75), (30.5, y - 1.75)], 7, INK, .8, .7)      # chain between the painted gears
    for i in range(13):
        for s in (1, -1):
            x = 12.8 + i*1.46; c.line([(x, y + s*1.75), (x + .55, y + s*1.75)], 5, INK); c.line([(x, y + s*1.75), (x + .55, y + s*1.75)], 3.4, HIGH if i % 2 else MID); c.line([(x + .05, y + s*1.75), (x + .5, y + s*1.75)], 1, INK if i % 2 else SHINE)
    c.gear(12.3, y, 2.5); c.gear(31, y, 2.7)
    for x, z in ((6.2, 1.4), (6.2, 6.4), (11, -.6), (32, -.6), (27.5, -.4)): c.rivet(x, z)
    c.disc(BIG[0], BIG[1], 5, INK, 2.5, .75); c.put()
    # fore-end: plain wood, then the dark metal head from t = 84
    c = C("fore", WM); c.rect(33, 11, 100, 6, WL, 2, .85); c.rect(33, 2.2, 100, -3, WD, 2.4, .85); c.grain(34, 84, None, 9, lambda x: .8, lambda x: 7.8)
    for x in (37.2, 57, 69): c.rect(x - .9, 12, x + .9, -4, INK); c.rect(x - .7, 12, x + .7, -4, MID); c.rect(x - .7, 7.2, x + .7, 4.6, HIGH, .8); c.rect(x - .5, 6.6, x + .5, 5.8, SHINE, .5); c.rivet(x, 3.6, .3)
    c.rect(83.4, 12, 100, -4, BK); c.rect(83.4, 8, 100, 4, B2, 3, .9); c.scratch(5, 86, 0, 95, 7)
    c.edge([(84.6, 10), (84.6, -3)], 6); c.edge([(97.4, 10), (97.4, -3)], 6); c.edge([(84.6, -1.1), (97.4, -1.1)], 4); c.edge([(84.6, 8.5), (97.4, 8.5)], 4)
    for x, z in ((86.6, 6.9), (95.4, 6.9), (86.6, .6), (95.4, .6)): c.rivet(x, z)
    c.put()
    # bolt box
    c = C("boxs", BK); c.rect(7, 16, 34, 12, B2, 3, .9); c.rect(7, 10.4, 34, 8, INK, 2, .6); c.scratch(7, 9, 10, 31, 14)
    c.rect(7, 17, 34, 14.6, INK, 1.2, .8); c.edge([(7, 9.4), (34, 9.4)], 5); c.edge([(8.4, 17), (8.4, 8)], 5); c.edge([(32.6, 17), (32.6, 8)], 5)
    for x in (13.8, 20.5, 27.2):
        c.line([(x, 13.5), (x, 11.3)], 17, G1, 3, .35, 40); c.line([(x, 13.5), (x, 11.3)], 11.5, INK, glow=0); c.line([(x, 13.5), (x, 11.3)], 9.5, HIGH, glow=0); c.line([(x, 13.5), (x, 11.3)], 6.6, G1, glow=220); c.line([(x, 13.3), (x, 11.8)], 3, G3, .6, 1, 255)
    for x in (10.2, 17.1, 23.9, 30.8): c.rivet(x, 10.6, .32); c.rivet(x, 14, .32)
    c.put()
    c = C("boxt", G1); c.rect(8, 5, 33, -5, G1, glow=190); c.rect(11, 1.6, 30, -1.6, G2, 5, 1, 225); c.rect(8, 5, 33, 2.9, GD, 2.5, .8, 90); c.rect(8, -2.9, 33, -5, GD, 2.5, .8, 90); c.rect(8, 5, 10, -5, GD, 2.5, .7, 90); c.rect(31, 5, 33, -5, GD, 2.5, .7, 90)
    for y in (1.35, -1.35):                                                        # the bolts waiting inside
        c.line([(12, y), (27.6, y)], 3.4, GD, .3, .9, 70); c.fill([(27, y + 1), (30.2, y), (27, y - 1)], GD, .3, .95, 70)
        for s in (1, -1): c.fill([(11, y + s*1.05), (14.4, y + s*1.05), (15.8, y), (12, y)], GD, .3, .9, 70)
    c.fill([(17, 4), (19, 4), (15.6, -4), (13.6, -4)], "#ffffff", 1, .45, 255); c.fill([(20, 4), (20.7, 4), (17.3, -4), (16.6, -4)], "#ffffff", .6, .4, 255); c.put()
    # bow arm: x along, y 0 front ridge, .35 and .65 the edges of the upper face, 1 the back
    c = C("bow", BK); c.rect(-1, .34, 2, .66, B2); c.rect(-1, -.2, 2, .2, B2, 6, .9); c.rect(-1, .85, 2, 1.2, INK, 5, .7)
    c.scratch(0, 0, 0, 0, 0)
    for x in (.14, .3, .38, .52, .6, .7): c.line([(x, .1 + .2*x), (x + .03, .16 + .2*x)], .9, B3, 0, .7); c.line([(x + .04, .42), (x + .07, .55)], .9, B3, 0, .6)
    for y in (.35, .65): c.line([(-.05, y), (1.05, y)], 6, INK, .5, .8); c.line([(-.05, y), (1.05, y)], 4, MID); c.line([(-.05, y), (1.05, y)], 1.6, SHINE, .3)
    c.line([(-.05, 0), (1.05, 0)], 4, B3, .8)
    for x in (.17, .84): c.rect(x - .028, -.2, x + .028, 1.2, INK); c.rect(x - .022, -.2, x + .022, 1.2, MID); c.rect(x - .014, -.2, x + .006, 1.2, HIGH, .6); c.rect(x - .009, -.2, x - .002, 1.2, SHINE, .4)
    c.put()
    # big gear
    c = C("gear", LOW); c.disc(0, 0, 4.7, MID); c.ring(0, 0, 3.05, 5, HIGH, 1); c.ring(0, 0, 3.2, 1.6, SHINE, .5, .8); c.disc(0, 0, 2.45, INK)
    for i in range(5): a = i*2*pi/5 + .3; c.line([(0, 0), (2.7*cos(a), 2.7*sin(a))], 7, MID); c.line([(0, 0), (2.7*cos(a), 2.7*sin(a))], 2.6, HIGH, .4)
    c.disc(0, 0, 1.35, INK); c.disc(0, 0, 1.15, HIGH); c.disc(-.2, .3, .5, SHINE, 1)
    for i in range(8): a = 2*pi*i/8; c.line([(3.5*cos(a), 3.5*sin(a)), (4.3*cos(a), 4.3*sin(a))], 4, HIGH, .8)
    c.put()
    # front plate with the bore
    c = C("front", BK); c.rect(-5, 10, 5, 4, B2, 5, .8); P = [(-3.9, 8.5), (3.9, 8.5), (3.9, -1), (-3.9, -1)]; c.edge(P + P[:1], 8); c.disc(0, 3.6, 2.35, INK); c.ring(0, 3.6, 1.95, 5.5, MID); c.ring(0, 3.6, 2.0, 2.6, HIGH); c.disc(0, 3.6, 1.4, "#120d0b")
    for x in (-2.6, 2.6):
        for z in (7.1, .3): c.rivet(x, z, .4)
    c.put()
    def strip(key, base, low, high, shine, y=.36):
        c = C(key, base); c.rect(-1, .62, 2, 2, low, 4, .9); c.rect(-1, .16, 2, .5, high, 3, .9)
        if shine: c.rect(-1, y - .05, 2, y + .05, shine, 1, .9)
        return c
    strip("bronze", MID, LOW, HIGH, SHINE).put(); strip("dark", BK, INK, B2, B3).put()
    c = strip("wood", WM, WD, WL, None)
    for i in range(6): c.line([(-.1, .1 + i*.16), (.5, .13 + i*.16), (1.1, .09 + i*.16)], 1, WD, .2, .7)
    c.put(); c = strip("string", "#a08a68", "#5f4c36", "#d6c39c", None)
    for i in range(-2, 16): c.line([(i*.09, 1.1), (i*.09 + .1, -.1)], 1.2, "#5f4c36", .2, .8)
    c.put(); c = C("green", G2); c.rect(-1, -1, 2, 2, G2, glow=200); c.rect(-1, .5, 2, 2, G1, 1, 1, 180); c.rect(-1, .4, 2, .54, G3, .6, 1, 255); c.put()
    A.save(os.path.join(HERE, "rifle_weapon-g2.png")); GL.convert("RGB").save(os.path.join(HERE, "rifle_weapon-g2_glow.png")); print("PAINTED")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix

def uv(key, u, v):
    x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, x, y):
    x0, y0, x1, y1 = BOX[key]; return uv(key, (x - x0)/(x1 - x0), (y - y0)/(y1 - y0))
class Mesh:                                      # triangles in gun space (a, u, t); every triangle is told where it looks
    def __init__(m): m.F = []; m.part = 0
    def new(m): m.part += 1
    def tri(m, P, U, out, flat=True):
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-6: return
        if n.dot(np.array(out, float)) < 0: P, U = P[::-1], U[::-1]
        m.F.append((m.part, P, list(U), flat))
    def quad(m, P, U, out, flat=True):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], out, flat)
def loft(m, rings, side, flat, caps=(None, None), n8=True, axis="t", k=.55, strip="dark"):
    """Eight-sided (or four-sided) body. rings: (t, bottom, top, half width), or for axis u: (u, back, front, half width).
    side(t, u) gives the uv of the faces seen from the side; narrow top and bottom faces take the strip."""
    m.new(); at = (lambda a, y, s: (a, y, s)) if axis == "t" else (lambda a, y, s: (a, s, y))
    R = []
    for s, lo, hi, w in rings:
        c, h = (lo + hi)/2, (hi - lo)/2
        q = [(w, -h*k), (w, h*k), (w*k, h), (-w*k, h), (-w, h*k), (-w, -h*k), (-w*k, -h), (w*k, -h)] if n8 else [(w, -h), (w, h), (-w, h), (-w, -h)]
        R.append([np.array(at(x, c + y, s)) for x, y in q])
    n = len(R[0]); S = [r[0] for r in rings]; tops = (2, 6) if n8 else (1, 3)
    for j in range(len(R) - 1):
        mid = (R[j].copy()[0]*0 + sum(R[j]) + sum(R[j+1]))/(2*n)
        for i in range(n):
            P = [R[j][i], R[j][(i+1) % n], R[j+1][(i+1) % n], R[j+1][i]]
            if i in tops: f = [(s - S[0])/(S[-1] - S[0]) for s in (S[j], S[j], S[j+1], S[j+1])]; U = [uv(strip, f[q], (.15, .85, .85, .15)[q] if i == tops[0] else .85) for q in range(4)]
            else: U = [side(p[2], p[1]) for p in P]
            m.quad(P, U, sum(P)/4 - mid, flat)
    for e, cap in ((0, caps[0]), (-1, caps[1])):
        if cap:
            out = sum(R[e]) - sum(R[-1 - e if e == 0 else 0])
            for i in range(1, n - 1): m.tri([R[e][0], R[e][i], R[e][i+1]], [cap(p) for p in (R[e][0], R[e][i], R[e][i+1])], out, True)
def tube(m, path, r, key, n=4, flat=True, side=(1, 0, 0), ends=False):
    """Round bar along a path; r: radius or one per point."""
    m.new(); P = [np.array(p, float) for p in path]; r = r if isinstance(r, (list, tuple)) else [r]*len(P); R = []
    for j, p in enumerate(P):
        d = P[min(j+1, len(P)-1)] - P[max(j-1, 0)]; d /= np.linalg.norm(d); s = np.array(side, float); s -= d*s.dot(d); s /= np.linalg.norm(s); w = np.cross(d, s)
        R.append([p + r[j]*(s*cos(2*pi*(i+.5)/n) + w*sin(2*pi*(i+.5)/n)) for i in range(n)])
    for j in range(len(P) - 1):
        for i in range(n):
            k = (i+1) % n; q = [R[j][i], R[j][k], R[j+1][k], R[j+1][i]]; o = sum(q)/4 - (P[j] + P[j+1])/2
            v = (.75, .1) if o[1] < 0 else (.1, .6); m.quad(q, [uv(key, .1, v[0]), uv(key, .1, v[1]), uv(key, .9, v[1]), uv(key, .9, v[0])], o, flat)
    if ends:
        for e, o in ((0, P[0] - P[1]), (-1, P[-1] - P[-2])):
            for i in range(1, n - 1): m.tri([R[e][0], R[e][i], R[e][i+1]], [uv(key, .3, .3), uv(key, .6, .3), uv(key, .6, .5)], o)
def block(m, a0, a1, u0, u1, t0, t1, key, skip=()):
    m.new(); c = np.array(((a0+a1)/2, (u0+u1)/2, (t0+t1)/2)); h = np.array((a1-a0, u1-u0, t1-t0))/2
    for ax in range(3):
        for s in (1, -1):
            if (ax, s) in skip: continue
            b, d = [i for i in range(3) if i != ax]; P = []
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = c.copy(); q[ax] += s*h[ax]; q[b] += x*h[b]; q[d] += y*h[d]; P.append(q)
            o = np.zeros(3); o[ax] = s; lite = (.2, .45) if ax == 1 and s > 0 else (.4, .7); m.quad(P, [uv(key, .1, lite[1]), uv(key, .1, lite[0]), uv(key, .9, lite[0]), uv(key, .9, lite[1])], o)
def bow(m, side, rows, six):
    m.new(); L = [0]
    for p, q in zip(BOW, BOW[1:]): L.append(L[-1] + math.dist(p[:2], q[:2]))
    R = []
    for j in rows:
        a, t, th, hh, u = BOW[j]; p, q = BOW[max(j-1, 0)], BOW[min(j+1, len(BOW)-1)]; d = np.array((q[0]-p[0], q[1]-p[1])); d = d/np.linalg.norm(d); f = np.array((-d[1], d[0]))
        S = [(1, 0, 0), (.6, 1, .35), (-.6, 1, .65), (-1, 0, 1), (-.6, -1, .65), (.6, -1, .35)] if six else [(1, 1, .3), (-1, 1, .7), (-1, -1, .7), (1, -1, .3)]
        R.append([(np.array((side*(a + f[0]*x*th), u + y*hh, t + f[1]*x*th)), uv("bow", L[j]/L[-1], v)) for x, y, v in S])
    n = len(R[0])
    for r0, r1 in zip(R, R[1:]):
        mid = sum(p for p, _ in r0 + r1)/(2*n)
        for i in range(n): q = [r0[i], r0[(i+1) % n], r1[(i+1) % n], r1[i]]; P = [p for p, _ in q]; m.quad(P, [w for _, w in q], sum(P)/4 - mid, True)
    e = R[-1] if six else []
    for i in range(1, len(e) - 1): m.tri([e[0][0], e[i][0], e[i+1][0]], [uv("dark", .5, .3)]*3, (side, 0, -1))
def gear(m, side):
    m.new(); L = gear_line(3.35, 4.5, 8); a0, a1 = side*4.1, side*5.4; at = lambda p, a: (a, BIG[1] + p[1], BIG[0] + p[0])
    from mathutils.geometry import tessellate_polygon
    for t in tessellate_polygon([[V((*p, 0)) for p in L]]): m.tri([at(L[i], a1) for i in t], [proj("gear", *L[i]) for i in t], (side, 0, 0))
    for i, p in enumerate(L):
        q = L[(i+1) % len(L)]; o = (0, -(q[0]-p[0]), q[1]-p[1]); v = .3 if o[1] > 0 else .75
        m.quad([at(p, a0), at(q, a0), at(q, a1), at(p, a1)], [uv("bronze", .1, v), uv("bronze", .9, v), uv("bronze", .9, v - .1), uv("bronze", .1, v - .1)], o)

def model(lod):
    m = Mesh(); S = lambda t, u: proj("side", t, u); F = lambda t, u: proj("fore", t, u); full = not lod
    metal = lambda key: (lambda p: uv(key, .5 + p[0]/12, .5 - (p[1] - 3)/20)); face = lambda p: proj("front", p[0], p[1])
    br = lambda t, u: uv("bronze", .5 + t*.0, .5 - u*.055)
    loft(m, STOCK if full else [STOCK[0], STOCK[2], STOCK[3]], S, False, n8=full, strip="wood", caps=(None if full else metal("bronze"), None))
    if full: loft(m, [(-22.3, -6.6, 6.5, 3.3), (-21.7, -7.0, 6.9, 3.8), (-19.9, -6.9, 6.8, 3.75), (-19.7, -6.4, 6.2, 3.3)], br, True, (metal("bronze"), None), strip="bronze")
    loft(m, GRIP if full else GRIP[::2], S, False, n8=full, axis="u", strip="wood", caps=(None, None if full else metal("bronze")))
    if full: loft(m, [(-7.9, .7, 8.7, 2.85), (-9, .9, 8.5, 2.6)], lambda t, u: uv("bronze", t/9, .35 if u > -8.5 else .7), True, (None, metal("bronze")), axis="u", strip="bronze")
    loft(m, BODY if full else [(4.5, -2.6, 9, 4.6), (36, -2.6, 9, 4.6)], S, True, n8=full, caps=(metal("dark"), metal("dark")))
    loft(m, [(34, .7, 7.9, 3.6), (85, .7, 7.9, 3.6)], F, False, n8=full, strip="wood")
    if lod: m.F = [f for f in m.F if f[0] != m.part or min(p[1] for p in f[1]) != max(p[1] for p in f[1]) or f[1][0][1] > 4]    # its underside is never seen far away
    loft(m, [(84, -1.5, 8.8, 4.4), (98, -1.5, 8.8, 4.4)], F, True, (metal("dark") if full else None, face), n8=full, k=.78)
    for s in (1, -1): bow(m, s, range(5) if full else (0, 2, 4), full)
    z = 78.9
    if full:
        tube(m, [(-28.3, 4.1, z), (-3.4, 8.5, z), (3.4, 8.5, z), (28.3, 4.1, z)], .5, "string", side=(0, 0, 1))
        for s in (1, -1):
            tube(m, [(s*26.3, 3.5, 82.2), (s*28.4, 3.9, 80.2)], [2.3, 2.0], "bronze", 4, side=(0, 1, 0), ends=True)            # knob holding the string
            block(m, *sorted((s*1.5, s*3.2)), 8.6, 10.8, 85, 97, "dark", ((1, -1),))                                        # fork beside the bolt
            block(m, *sorted((s*3.3, s*4.7)), 17.2, 18.7, 9.2, 10.8, "bronze", ((1, -1),)); block(m, *sorted((s*3.3, s*4.7)), 17.2, 18.7, 30.2, 31.8, "bronze", ((1, -1),))
            gear(m, s)
        tube(m, [(0, 9.4, 66), (0, 9.4, 98)], .6, "wood")                                                                # the bolt on its rail
        for t0, t1, w in ((66.5, 73, 1.7),):
            m.new()
            for s in (1, -1):
                for o in (1, -1): m.quad([(0, 9.5, t0 + .8), (s*w, 9.9, t0), (s*w, 9.9, t1 - 2), (0, 9.5, t1)], [uv("string", .1, .2), uv("string", .1, .8), uv("string", .9, .8), uv("string", .9, .2)], (0, o, 0))
        block(m, -1.5, 1.5, 8.4, 11.6, 4.6, 7.2, "bronze", ((1, -1),))                                                     # rear catch
        tube(m, [(0, -2.2, 17.4), (0, -6.6, 16.4), (0, -9.0, 12.8), (0, -8.5, 8)], .75, "bronze")                              # loop under the body
        tube(m, [(0, -2.2, 12.6), (0, -5.6, 11.2)], [.8, .4], "bronze")                                                        # trigger
        b, c = BIG[1], BIG[0]                                                                                               # small crank on the right side
        tube(m, [(5.2, b, c), (6.7, b, c)], 1.3, "bronze", 6, side=(0, 1, 0), ends=True)
        tube(m, [(6.5, b + .3, c - .2), (6.5, b + 3.6, c + 5)], .75, "bronze", side=(1, 0, 0), ends=True)
        tube(m, [(6.6, b + 3.4, c + 4.7), (9.4, b + 3.4, c + 4.7)], [.7, 1.05], "wood", 6, side=(0, 1, 0), ends=True)
    tip = [(0, 9.4, 105.5), [(1.75, 9.4, 97.9), (0, 10.5, 97.9), (-1.75, 9.4, 97.9), (0, 8.3, 97.9)], (0, 9.4, 97)]; m.new()
    for i in range(4):
        p, q = tip[1][i], tip[1][(i+1) % 4]; o = np.array(p) + np.array(q) - 2*np.array((0, 9.4, 97.9)); v = (.25, .45) if o[1] > 0 else (.6, .9)
        m.tri([tip[0], p, q], [uv("green", .95, .45), uv("green", .1, v[0]), uv("green", .1, v[1])], o)
        if full: m.tri([tip[2], p, q], [uv("green", .3, .9)]*3, o)
    # foot loop
    w = [(4.0, 1.2, 93.5), (6.3, .8, 97.5), (6.7, .3, 104.6), (4.9, .2, 106.8)] if full else [(4.0, 1.2, 94), (6.4, .3, 106.6)]
    tube(m, w + [(-a, u, t) for a, u, t in w[::-1]], .85, "bronze", 4 if full else 3, side=(0, 1, 0))
    # bolt box: dark walls, bronze rim, sunk window
    sd = lambda t, u: proj("boxs", t, u); m.new(); W, T0, T1 = 4.1, 8, 33
    for s in (1, -1):
        m.quad([(s*W, 8.8, T0), (s*W, 8.8, T1), (s*W, 15.6, T1), (s*W, 15.6, T0)], [sd(T0, 9), sd(T1, 9), sd(T1, 15.4), sd(T0, 15.4)], (s, 0, 0))
        t = T1 if s > 0 else T0; m.quad([(-W, 8.8, t), (W, 8.8, t), (W, 15.6, t), (-W, 15.6, t)], [uv("dark", .1, .8), uv("dark", .9, .8), uv("dark", .9, .2), uv("dark", .1, .2)], (0, 0, s))
    box = lambda w, t0, t1, u: [(w, u, t0), (w, u, t1), (-w, u, t1), (-w, u, t0)]; g = 0 if full else 1
    rim = [(box(W, T0, T1, 15.4), 1), (box(5, 7.1, 33.9, 15.4), 1), (box(4.9, 7.2, 33.8, 17.4), 0), (box(3.6, 9.4, 31.6, 17.4), 0), (box(3.6, 9.4, 31.6, 16.7), 0)] if full else []
    m.new()
    for j in range(len(rim) - 1):
        for i in range(4):
            k = (i+1) % 4; P = [np.array(p, float) for p in (rim[j][0][i], rim[j][0][k], rim[j+1][0][k], rim[j+1][0][i])]; c = sum(P)/4 - (0, 0, 20.5); o = [(0, -1, 0), (c[0], 0, c[2]) if i in (0, 2) else (0, 0, c[2]), (0, 1, 0), (-c[0], 0, 0) if i in (0, 2) else (0, 0, -c[2])][j]
            v = ((.9, .9), (.65, .2), (.3, .45), (.8, .95))[j]; m.quad(P, [uv("bronze", .05, v[0]), uv("bronze", .95, v[0]), uv("bronze", .95, v[1]), uv("bronze", .05, v[1])], o)
    top = rim[-1][0] if full else box(W, T0, T1, 15.6); m.quad(top, [proj("boxt", 9.4, 3.6), proj("boxt", 31.6, 3.6), proj("boxt", 31.6, -3.6), proj("boxt", 9.4, -3.6)], (0, 1, 0))
    return m

ROOT = os.path.normpath(os.path.join(HERE, "../../.."))
REF = os.path.join(ROOT, "game/characters/rifle/gear/rifle_male_weapon_g1_hq.fbx")
D = V((-.61, -.7832624, -.12)).normalized(); U = V((.3043, -.893, .3316))       # muzzle and top, from HOLD["rifle"] in build_manny_trial.py
U = V((.675, -.593, .442)); U = (U - D*U.dot(D)).normalized(); R = D.cross(U)     # its top after the squaring, as measured in build_rifle_water_anims.py
LIMIT = {0: 900, 2: 120}
def load(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, use_image_search=False); new = [o for o in bpy.data.objects if o not in old]
    return next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH")

def make(M, name, arm, mat, O):
    bm = bmesh.new(); lay = bm.loops.layers.uv.new("UVMap"); ids = {}
    for part, P, W, flat in M.F:
        vs = []; P, W = P[::-1], W[::-1]                                             # (right, up, muzzle) is a left-handed frame
        for p in P:
            k = (part, *(round(float(c), 3) for c in p))
            if k not in ids: ids[k] = bm.verts.new(O + R*float(p[0]) + U*float(p[1]) + D*float(p[2]))
            vs.append(ids[k])
        if bm.faces.get(vs): vs = [bm.verts.new(v.co) for v in vs]                  # back face of a thin sheet
        f = bm.faces.new(vs); f.smooth = not flat
        for l, q in zip(f.loops, W): l[lay].uv = q
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); ob.vertex_groups.new(name="hand_r").add(range(len(me.vertices)), 1.0, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); arm, ref = load(REF)
    O = arm.data.bones["hand_r"].head_local - R*5.3
    q = np.array([((v.co - O).dot(R), (v.co - O).dot(U), (v.co - O).dot(D)) for v in ref.data.vertices]); print("REFERENCE t %.1f .. %.1f length %.1f, u %.1f .. %.1f" % (q[:, 2].min(), q[:, 2].max(), np.ptp(q[:, 2]), q[:, 1].min(), q[:, 1].max()))
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_rifle_weapon_g2"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image, e.image = (bpy.data.images.load(os.path.join(HERE, "rifle_weapon-g2" + f)) for f in (".png", "_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for lod in (0, 2):
        ob = make(model(lod), "rifle_male_weapon_g2_hq" + ("_lod2" if lod else ""), arm, mat, O); obs.append(ob); n = len(ob.data.polygons); P = [v.co - O for v in ob.data.vertices]
        s = lambda ax: (min(p.dot(ax) for p in P), max(p.dot(ax) for p in P)); ok = all([g.weight for g in v.groups] == [1.0] for v in ob.data.vertices)
        print("CHECK", ob.name, n, "/", LIMIT[lod], "ok" if n <= LIMIT[lod] else "TOO MANY", "| weights", "ok" if ok else "BAD", "| t %.1f .. %.1f" % s(D), "length %.1f" % (s(D)[1] - s(D)[0]), "width %.1f" % (s(R)[1] - s(R)[0]), "u %.1f .. %.1f" % s(U))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g2.blend"), compress=True); print("SAVED"); sheet(obs, O)

def sheet(obs, O):
    s = bpy.context.scene; obs[1].hide_viewport = False; s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"; s.render.film_transparent = True
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    def flat(name, col=None, img=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8
        if col: b.inputs["Base Color"].default_value = col
        else: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        return m
    ra, ref = load(REF); ga, glove = load(os.path.join(HERE, "../g2/rifle_male_gloves_g2_hq.fbx"))
    for a, o, mt in ((ra, ref, flat("ref", (.12, .45, 1, 1))), (ga, glove, flat("glove", img=os.path.join(HERE, "../g2/rifle_g2.png")))): a.scale = (1, 1, 1); o.data.materials.clear(); o.data.materials.append(mt)
    bm = bmesh.new(); bm.from_mesh(glove.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > 0], context="VERTS"); bm.to_mesh(glove.data); bm.free()     # only the right hand
    p = os.path.join(HERE, "sheet.png"); allo = [obs[0], obs[1], glove, ref]; BG = np.array([35, 44, 63])/255
    def shot(wd, h, show, look, up, size, at, raw=False):         # look = where the camera stands, in gun space
        for o in allo: o.hide_render = o not in show
        G = lambda v: R*v[0] + U*v[1] + D*v[2]; z = G(look).normalized(); y = G(up); y = (y - z*y.dot(z)).normalized(); X = y.cross(z); M = Matrix((X, y, z)).transposed()
        cam.matrix_world = Matrix.Translation(O + G(at) + z*1000) @ M.to_4x4(); cam.data.ortho_scale = size; k = (M @ V((-.45, .75, .6))).normalized(); sun.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = wd, h; s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = a[..., 3:]
        return a if raw else np.concatenate([a[..., :3]*al + BG*(1 - al), np.ones_like(al)], 2)
    A, B, H, F = allo; mid = (0, 5, 42.5); up = (0, 1, 0); L = (-1, 0, 0)
    over = shot(1000, 300, [A], L, up, 136, mid); r = shot(1000, 300, [F], L, up, 136, mid, True); k = r[..., 3:]*.5; over[..., :3] = over[..., :3]*(1 - k) + r[..., :3]*k
    row = lambda *x: np.concatenate(x, 1)
    out = [row(shot(1000, 300, [A], L, up, 136, mid), shot(1000, 300, [A], (1, 0, 0), up, 136, mid)), row(over, shot(1000, 300, [B], L, up, 136, mid)),
           row(shot(1000, 470, [A], (0, 1, 0), (1, 0, 0), 136, mid), shot(500, 470, [A], (0, 0, 1), up, 64, (0, 5, 0)), shot(500, 470, [A, H], L, up, 60, (0, 3, 8))),
           row(shot(700, 520, [A], (-.75, .5, .75), up, 118, (0, 4, 44)), shot(700, 520, [A, H], (.8, .55, .35), up, 128, (0, 4, 42)), shot(600, 520, [A, H], (1, .25, -.1), up, 62, (0, 3, 10)))]
    S = np.concatenate(out[::-1], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")
main()
