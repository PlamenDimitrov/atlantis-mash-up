"""Frost Whale Harpoon, grade 4 main weapon of the Rifle hero. blender -b --factory-startup --python build.py
Same grip, origin and axes as weapon-g3 / rifle_male_weapon_g1_hq.fbx. Mesh space: a (his right +), u (up), t (forward), cm."""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

ISL = dict(side=(8, 8, 488, 176), fore=(8, 200, 488, 64), tube=(8, 280, 488, 80), ice=(8, 376, 190, 120), disc=(214, 376, 80, 80), band=(310, 376, 44, 120),
           rope=(370, 376, 134, 44), iron=(370, 436, 134, 30), cord=(370, 482, 134, 22), wood=(214, 472, 80, 32))
BOX = dict(side=(-23, 12, 38, -10), fore=(36, 6.5, 74, -1.0), tube=(9, 90, 93, -90), ice=(97, 14.4, 118, -2.0), disc=(-5, 5, 5, -5))
STOCK = [(-20.4, -6.7, 6.5, 3.5), (-11.5, -4.6, 6.3, 3.2), (-3.5, -.4, 6.5, 2.7), (5.5, .4, 7.6, 2.8)]
GRIP = [(2.4, 1.6, 8.6, 2.5), (-3, 1.2, 8.3, 2.5), (-8.1, 1.0, 8.4, 2.6)]

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    S, PAD = 4, 8; rng = np.random.default_rng(13)
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    INK, IR, ID, IL, ILL = "#1d1410", "#565b61", "#373b41", "#838a92", "#c3cad0"
    WM, WD, WL, WS = "#9a7248", "#5c3f25", "#bd9566", "#d8b585"
    RO, ROD, ROL = "#b28c57", "#6e5030", "#dcbb84"
    BO, BOD, BOL, BOE = "#d9caa4", "#a08c66", "#f6edd3", "#6d5a3e"
    IC0, IC1, IC2, IC3, IC4 = "#2f7fa8", "#62b4d8", "#a4dcf0", "#d2f1fb", "#ffffff"
    A = Image.new("RGB", (512, 512), hx(WM)); GL = Image.new("L", (512, 512))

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
        def grain(c, x0, x1, n, y0, y1):
            for i in range(n):
                f = (i + .5)/n + rng.uniform(-.03, .03); p = rng.uniform(0, 6); X = np.linspace(x0, x1, 36); a = rng.uniform(.1, .35)
                s, e = sorted(rng.integers(0, 36, 2)); e = max(e, min(s + 12, 36)); s = min(s, 24)
                Y = [y0(x) + (y1(x) - y0(x))*f + a*sin(x*.35 + p) for x in X]
                c.line(list(zip(X[s:e], Y[s:e])), rng.uniform(.9, 1.7), WD, .2, .75)
                c.line([(x, y - .22) for x, y in zip(X[s:e], Y[s:e])], .8, WL, .3, .5)
        def put(c):
            x, y, w, h = ISL[c.key]
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

    ip = lambda rows, j: (lambda x: float(np.interp(x, [r[0] for r in rows], [r[j] for r in rows])))

    def knot(c, x, y, r, w=1.6):         # carved three-cornered knot
        P = [(x + r*(sin(t) + 2*sin(2*t))/3, y + r*(cos(t) - 2*cos(2*t))/3) for t in np.linspace(0, 2*pi, 60)]
        c.line([(p + .14, q - .16) for p, q in P], w*1.5, WS, .3, .8); c.line(P, w*1.5, WD); c.line(P, w*.5, "#3c2716")
        c.line([(x + r*.5*cos(t), y + r*.5*sin(t)) for t in np.linspace(0, 2*pi, 30)], w*.8, WD)
    def braid(c, x0, x1, y, h, w=1.5):   # carved band of two crossing lines
        X = np.linspace(x0, x1, 60); n = max(2, round((x1 - x0)/(h*2.6)))
        for s in (1, -1):
            P = [(x, y + s*h*sin((x - x0)/(x1 - x0)*n*pi)) for x in X]; c.line([(p + .1, q - .16) for p, q in P], w*1.4, WS, .3, .7); c.line(P, w*1.3, WD)
    # ---- stock, grip and the wood under the tube
    c = C("side", WM); bot, top = ip(STOCK, 1), ip(STOCK, 2); X = [-23, -20.4, -11.5, -3.5, 5.5]
    c.fill([(x, top(x) + 2) for x in X] + [(x, top(x) - 1.9) for x in X[::-1]], WL, 1.6, .9); c.fill([(x, bot(x) - 2) for x in X] + [(x, bot(x) + 2.2) for x in X[::-1]], WD, 2.4, .75)
    c.grain(-22, 6, 11, bot, top); knot(c, -14.6, -.2, 3.6); c.fill([(.4, -1.2), (9.4, -2.6), (9.4, -10), (.4, -10)], WM); c.rect(.4, 0, 2.8, -10, WL, 1.6, .7); c.rect(7, -1, 9.6, -10, WD, 1.8, .8)
    for i in range(5): c.line([(1.2 + i*1.7, -1.6), (1.6 + i*1.7 + .3*sin(i), -5), (1.1 + i*1.7, -9)], 1.2, WD, .2, .7)
    c.rect(-23, 12, -18.6, -10, ID); c.rect(-22.6, 12, -20.6, -10, IR, 1); c.rect(-22.4, 12, -21.6, -10, IL, .6, .9); c.rect(-18.9, 12, -18.5, -10, INK)
    for y in (4.6, -4.4): c.rivet(-20.4, y, .5)
    c.rect(9.6, 12, 38, -10, WM); c.rect(9.6, 6, 38, 2.6, WL, 2, .8); c.rect(9.6, .4, 38, -10, WD, 2, .8); c.grain(8, 38, 5, lambda x: -.8, lambda x: 4.5); braid(c, 3.0, 13.5, 3.4, 1.0); c.rivet(1.2, 3.4, .55); c.put()
    c = C("fore", WM); c.rect(35, 8, 76, 3.2, WL, 2, .85); c.rect(35, 1.2, 76, -2, WD, 2, .85); c.grain(36, 74, 7, lambda x: -.2, lambda x: 5.5); c.rect(35, 7, 76, 5.6, "#3c2716", 1.2, .7); c.put()

    # ---- iron tube: x along, y the angle round it (90 top, -90 bottom); both sides alike
    c = C("tube", IR); c.rect(8, 95, 94, 52, IL, 5, .85); c.rect(8, 70, 94, 60, ILL, 3, .6); c.rect(8, 0, 94, -95, ID, 9, .95)
    for i in range(26):
        x, y = rng.uniform(10, 92), rng.uniform(-60, 80); c.disc(x, y, rng.uniform(.3, 1.0), (ID, IL)[i % 2], 1.2, .5)
    for x, y in ((18, 40), (30, 10), (47, 55), (58, 25), (66, 60), (80, 15), (86, 50)): c.line([(x, y), (x + 1.6, y - 14)], 1.1, ILL, .2, .8); c.line([(x + .3, y), (x + 1.9, y - 14)], .8, INK, .2, .5)
    for x in (87.4, 11.2): c.line([(x, 95), (x, -95)], 1.6, INK)
    c.put()
    c = C("band", IR); c.rect(-1, -1, 2, .3, IL, 3, .9); c.rect(-1, .7, 2, 2, ID, 5, .9); c.rect(-1, .12, 2, .2, ILL, 1.5, .6)
    for x in (0, 1): c.line([(x, -1), (x, 2)], 4.5, INK)
    for y in (.2, .5, .8): c.fill([(.5 + .17*cos(i*pi/9), y + .062*sin(i*pi/9)) for i in range(18)], INK); c.fill([(.5 + .12*cos(i*pi/9), y + .044*sin(i*pi/9)) for i in range(18)], IL); c.fill([(.46 + .05*cos(i*pi/9), y - .012 + .018*sin(i*pi/9)) for i in range(18)], ILL)
    c.put()

    # ---- harpoon head: pale ice with facets, bright along the edges
    c = C("ice", IC2); cu = 6.2
    c.fill([(97, cu), (118, cu), (118, -3), (97, -3)], IC1, 1.5, .85); c.fill([(100, cu), (118, cu), (106, cu + 3.2)], IC3, .8, .9)
    for s in (1, -1):
        c.line([(104, cu), (99, cu + s*8.2)], 3, IC0 if s < 0 else IC1, .8, .8); c.line([(104, cu), (109.5, cu + s*4.4)], 1.6, IC4 if s > 0 else IC2, .4, .8)
        c.line([(117.8, cu), (109.5, cu + s*4.4), (99, cu + s*8.2)], 5, IC3, .8, .9); c.line([(117.8, cu), (109.5, cu + s*4.4), (99, cu + s*8.2)], 2.4, IC4)
        c.line([(102, cu + s*2), (104.5, cu + s*3.6), (104, cu + s*5)], .9, IC4, .1, .8); c.line([(108, cu + s*1.2), (111, cu + s*2.0)], .9, IC4, .1, .8)
    c.line([(98, cu), (117.8, cu)], 2.2, IC4, .3); c.gl.paste(70, (0, 0) + c.gl.size)
    m = Image.new("L", c.im.size); d = ImageDraw.Draw(m)
    for s in (1, -1): d.line(c.q([(117.8, cu), (109.5, cu + s*4.4), (99, cu + s*8.2)]), fill=255, width=4*S, joint="curve")
    d.line(c.q([(100, cu), (117.8, cu)]), fill=255, width=3*S); c.gl.paste(200, (0, 0), m.filter(ImageFilter.GaussianBlur(1.2*S))); c.put()

    # ---- side of the rope drum: bone disc with iron hub
    c = C("disc", BO); c.disc(-1, 1, 3.4, BOL, 3, .8); c.disc(0, 0, 5.0, BOD, 0, .0)
    for i in range(5): t = i*1.3 + .4; c.line([(4.8*cos(t), 4.8*sin(t)), (3.6*cos(t + .1), 3.6*sin(t + .1)), (2.6*cos(t), 2.6*sin(t))], 1, BOE)
    c.line([(4.8*cos(t), 4.8*sin(t)) for t in np.linspace(0, 2*pi, 40)], 3.4, BOE); c.disc(0, 0, 2.0, INK); c.disc(0, 0, 1.65, IR); c.disc(-.2, .25, .9, ILL); c.put()

    # ---- strips
    c = C("rope", RO); c.rect(-1, .7, 2, 2, ROD, 3, .7)
    for i in range(-2, 16):
        x = i/13; c.line([(x, -.1), (x + .09, 1.1)], 2.2, ROD, .2); c.line([(x + .035, -.1), (x + .125, 1.1)], 3, ROL, .5, .85)
    c.put()
    c = C("cord", RO)
    for i in range(-1, 14): x = i/14; c.line([(x, -.1), (x + .07, 1.1)], 1.6, ROD, .2); c.line([(x + .03, -.1), (x + .1, 1.1)], 2, ROL, .4, .8)
    c.rect(.76, -1, .84, 2, INK, 1.5, .8); c.rect(.84, -1, 2, 2, "#55c4ee", 1.5, 1, 220); c.rect(.9, -1, 2, 2, "#f0fcff", 1.5, 1, 255); c.put()
    for key, q, w, e, r in (("iron", IR, ID, IL, ILL), ("wood", WM, WD, WL, WS)): c = C(key, q); c.rect(-1, .62, 2, 2, w, 3, .9); c.rect(-1, .14, 2, .48, e, 2.4, .9); c.rect(-1, .26, 2, .36, r, 1, .6); c.put()

    A.save(os.path.join(HERE, "rifle_weapon-g4.png"))
    GL.convert("RGB").save(os.path.join(HERE, "rifle_weapon-g4_glow.png"))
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

def loft(m, rings, side, flat, caps=(None, None), n8=True, axis="t", k=.55, strip="iron"):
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

CU = 6.2         # height of the tube's middle
def model(lod):
    m = Mesh(); full = not lod
    S = lambda t, u: proj("side", t, u); F = lambda t, u: proj("fore", t, u); T = lambda t, a: proj("tube", t, a)
    flat_ = lambda key: (lambda p: uv(key, .5 + p[0]/14, .5 - (p[1] - 4)/20)); bore = lambda a, u: uv("band", .0, .5) if abs(a) + abs(u) < .1 else uv("iron", .5, .4 - u/30)
    # stock, shoulder plate, trigger grip: same shape and place as weapon-g3
    loft(m, STOCK if full else [STOCK[0], STOCK[2], STOCK[3]], S, False, n8=full, strip="wood", caps=(None if full else flat_("iron"), None))
    if full: loft(m, [(-22.4, -6.7, 6.5, 3.3), (-21.8, -7.1, 6.9, 3.8), (-18.7, -6.7, 6.8, 3.75), (-18.6, -6.2, 6.3, 3.3)], S, True, (flat_("iron"), None))
    loft(m, GRIP if full else GRIP[::2], S, False, n8=full, axis="u", strip="wood", caps=(None, None if full else flat_("iron")))
    if full: loft(m, [(-7.9, .7, 8.7, 2.85), (-9.0, .9, 8.5, 2.6)], lambda t, u: uv("iron", t/9, .35 if u > -8.5 else .7), True, (None, flat_("iron")), axis="u")
    ice = lambda t, x: proj("ice", t, CU + x)
    def blade(out, th, ax, k):          # flat harpoon blade with a ridge; ax: 0 upright, 1 lying
        P = lambda t, x, h: np.array((h, CU + x*k, t) if not ax else (x*k, CU + h, t)); m.new()
        for s in (1, -1):
            c0 = P(105, 0, s*th)
            for p, q in zip(out, out[1:] + out[:1]): m.tri([c0, P(*p, 0), P(*q, 0)], [ice(105, 0), ice(*p), ice(*q)], P(0, 0, s) - P(0, 0, 0), True)
    if not full:
        loft(m, [(5, -.6, 7.6, 3.4), (38, -.4, 6.0, 4.0)], S, True, n8=False, strip="wood"); loft(m, [(38, -.4, 6.0, 4.0), (72, .4, 5.0, 3.7)], F, True, n8=False, strip="wood", caps=(None, flat_("wood")))
        cyl(m, [(9.5, 5.3), (92.5, 4.8)], 6, 0, CU, T, (lambda a, u: uv("iron", .5, .4), bore), True)
        for ax, k in ((0, 1), (1, .8)): blade([(117.5, 0), (99, 7.6), (102.5, 0), (99, -7.6)], 1.8, ax, k)
        m.new(); tube(m, [(0, CU, 92), (0, CU, 104)], 1.4, "rope", 3)
        cyl(m, [(74, 4.2), (85.5, 4.2)], 6, -8.8, 4.6, lambda t, a: uv("rope", (t - 74)/11.5, .5 - a/200), (lambda a, u: proj("disc", a, u),)*2, True); return m
    # wood under the tube: receiver, then the free straight fore-end for the left hand
    loft(m, [(5.0, .3, 7.7, 2.9), (10, -.9, 8.0, 4.2), (30, -.9, 6.4, 4.4), (39, .3, 5.6, 4.0)], S, False, strip="wood")
    loft(m, [(39, .3, 5.6, 4.0), (70, .3, 5.6, 4.0), (73.2, 1.6, 5.6, 3.0)], F, False, strip="wood", caps=(None, flat_("wood")))
    # the iron tube, three broad bands, wide mouth
    cyl(m, [(9.5, 4.2), (11.2, 5.2), (38.5, 5.2)], 12, 0, CU, T, (lambda a, u: uv("iron", .5, .4 - u/30), None))
    cyl(m, [(38.5, 4.1), (87.4, 4.1), (87.6, 5.3), (92.6, 5.5)], 12, 0, CU, T, (None, bore))
    for t, lo, hi, w in ((15.0, -1.7, 12.0, 5.9), (38.6, -1.5, 12.0, 5.9), (71.6, -.4, 10.9, 4.8)):
        BD = lambda x, u, t=t, lo=lo, hi=hi: uv("band", .5 + (x - t)/4.6, (hi - u)/(hi - lo)); face = lambda e: (lambda p: uv("iron", .5, .5 - p[1]/60))
        loft(m, [(t - 2.0, lo, hi, w), (t + 2.0, lo, hi, w)], BD, True, (face(0), face(1)), k=.52)
    # rope wound round tube and wood in crossing turns
    for s, t0 in ((1, 27.0), (-1, 27.0)):
        tube(m, [(5.75*cos(q), 5.1 + 6.9*sin(q), t0 + s*3.2*sin(q)) for q in np.linspace(0, 2*pi, 11)], .85, "rope", 3, side=(0, 0, 1))
    # trigger, guard lever, hammer
    tube(m, [(0, -.8, 19.5), (0, -6.4, 17.4), (0, -9.2, 12.6), (0, -8.4, 7.8)], .7, "iron"); tube(m, [(0, -.8, 12.8), (0, -5.2, 11.4)], [.75, .4], "iron")
    tube(m, [(0, 6.6, 8.0), (0, 10.2, 6.4), (0, 10.8, 4.4)], [1.2, .9, .6], "iron", ends=True)
    # short burning cord on top at the back
    tube(m, [(0, 11.0, 20.6), (0, 12.6, 20.6)], [1.5, 1.2], "iron", 6, side=(0, 0, 1), ends=True)
    tube(m, [(0, 12.0, 20.6), (0, 14.6, 20.2), (0, 16.2, 18.8), (0, 17.0, 16.8)], [.6, .6, .55, .6], "cord", 4, side=(1, 0, 0), ends=True, along=True)
    # rope drum on the left side, in front of the left hand
    ca, cu = -8.8, 4.6; DS = lambda a, u: proj("disc", a, u); rim = lambda t, a: uv("disc", .5 + .46*sin(math.radians(a)), .03)
    cyl(m, [(75, 3.5), (84.6, 3.5)], 8, ca, cu, lambda t, a: uv("rope", (t - 75)/9.6, .5 - a/190))
    for t in (74.2, 84.4): cyl(m, [(t, 4.6), (t + 1.1, 4.6)], 8, ca, cu, rim, (DS, DS), True)
    for t in (73.4, 86.3): tube(m, [(-2.5, 6.4, t), (-6, 5.8, t), (ca - .6, cu, t)], [1.0, .9, 1.1], "iron", 4, side=(0, 0, 1), ends=True)
    # harpoon: shaft, rope knot, big barbed head of ice
    tube(m, [(0, CU, 92), (0, CU, 101)], 1.2, "iron", 6); cyl(m, [(94.6, 1.3), (95, 2.0), (98.6, 2.0), (99, 1.3)], 7, 0, CU, lambda t, a: uv("rope", (t - 94)/5.5*.5, .5 - a/190))
    O_ = [(117.5, 0), (109.5, 4.4), (99, 8.0), (102.6, 3.0), (99.4, 1.4)]; O_ = O_ + [(t, -x) for t, x in O_[:0:-1]]
    for ax, k in ((0, 1), (1, .8)): blade(O_, 2.0, ax, k)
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
    mat = bpy.data.materials.new("M_rifle_weapon_g4"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, "rifle_weapon-g4" + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
    obs = []
    for lod in (0, 2):
        ob = make(model(lod), "rifle_male_weapon_g4_hq" + ("_lod2" if lod else ""), arm, mat, O); obs.append(ob)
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
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g4.blend"), compress=True); print("SAVED"); sheet(obs, O)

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
    ga, glove = load(os.path.join(HERE, "../g4/rifle_male_gloves_g4_hq.fbx"))
    for a, o, mt in ((ra, ref, flat("ref", (.12, .45, 1, 1))), (ga, glove, flat("glove", img=os.path.join(HERE, "../g4/rifle_g4.png")))):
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
