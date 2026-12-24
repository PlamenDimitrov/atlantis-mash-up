"""The Medic's Frost Longship Drone, grade 4 (Revnsfjord): blender -b --factory-startup --python build.py
Static mesh in metres, front -Y, up +Z. Shapes below in cm. Mesh, export and sheet from ../drone-g3/build.py."""
import math, os, subprocess, sys
import numpy as np
from math import pi

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = .5420         # metres over the oars, like the grade 1 drone
ISL = dict(hull=(8, 8, 300, 150), deck=(8, 174, 300, 110), rim=(8, 300, 300, 28), keel=(8, 344, 200, 20), globe=(8, 380, 224, 90), oar=(324, 8, 60, 140), shield=(400, 8, 104, 104),
           head=(324, 164, 180, 100), neck=(324, 280, 180, 70), stern=(324, 366, 180, 40), iron=(248, 380, 60, 60), eye=(324, 422, 64, 64), horn=(404, 422, 100, 30), mast=(404, 468, 100, 28))

def lerp(a, b, t): return a + (b - a) * t
nrm = lambda v: np.array(v, float) / np.linalg.norm(v)
# hull: t -1 bow .. 1 stern
HW = lambda t: .9 + 10.6*max(0, 1 - abs(t)**2.5)**.62
ZT = lambda t: 1.5 + (7.0 if t < 0 else 6.5)*abs(t)**2.2
ZB = lambda t: -14.5 + 15.0*abs(t)**3.2
YY = lambda t: 15.8*t + .5

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    import random
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    S = 4; PAD = 8
    A = Image.new("RGB", (512, 512), hx("#5a4a38")); GL = Image.new("L", (512, 512), 0)
    WD, WDD, WDL, WDX = hx("#b8956a"), hx("#83633f"), hx("#dcbd91"), hx("#523c26")       # pale wood
    FE, FED, FEL, FES = hx("#59616a"), hx("#2f353b"), hx("#87919b"), hx("#c4ced6")       # dark iron
    HO, HOD, HOL, HOX = hx("#dfcda4"), hx("#a58a60"), hx("#f8efd4"), hx("#5a4030")       # cream horn
    DL, DLD, DLL = hx("#6e432b"), hx("#38231a"), hx("#9c6844")                           # leather
    ICE, ICED, ICEL, ICEW = hx("#7cc4e2"), hx("#3d82a8"), hx("#b9e8f7"), hx("#f4fdff")   # ice blue
    BRZ, BRZL, LN = hx("#a8743a"), hx("#e8bd78"), hx("#241a14")
    class C:
        def __init__(c, isl, bg, f=None):
            c.isl = isl; x, y, c.w, c.h = ISL[isl]
            c.im = Image.new("RGB", ((c.w + 2 * PAD) * S, (c.h + 2 * PAD) * S), bg)
            c.gl = Image.new("L", c.im.size, 0); c.f = f or (lambda p: p)
        def q(c, P): return [((x + PAD) * S, (y + PAD) * S) for x, y in map(c.f, P)]
        def put_mask(c, m, col, blur, glow):
            m = m.filter(ImageFilter.GaussianBlur(max(blur * S, 1)))
            c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255 * al)); c.put_mask(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P)
            d.line(Q, fill=round(255 * al), width=max(1, round(w * S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=round(255 * al))
            c.put_mask(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None):
            c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
        def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None):
            c.fill([(x + rx * math.cos(t / 18 * math.pi), y + ry * math.sin(t / 18 * math.pi)) for t in range(36)], col, blur, al, glow)
        def put(c):
            x, y, w, h = ISL[c.isl]; box = (x - PAD, y - PAD)
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2 * PAD, h + 2 * PAD), Image.LANCZOS), box)

    def grain(c, n, seed, ax=0, al=.35, d=None, l=None):
        r = random.Random(seed)
        for _ in range(n):
            x, y, k = r.uniform(-6, c.w + 6), r.uniform(-6, c.h + 6), r.uniform(12, 40); P = [(x, y), (x + k, y + r.uniform(-1, 1))] if ax == 0 else [(x, y), (x + r.uniform(-1, 1), y + k)]
            c.line(P, r.uniform(.6, 1.3), r.choice((d or WDD, l or WDL)), .3, al)
    def rivet(c, x, y, r=2.6, a=BRZ, b=BRZL): c.ell(x, y, r + 1, r + 1, LN); c.ell(x, y, r, r, a); c.ell(x - r*.25, y - r*.3, r*.5, r*.5, b)
    # ---- hull side: planks along the ship, x bow .. stern, y 0 rim .. 150 keel
    c = C("hull", WD); c.rect(-9, -9, 309, 30, WDL, 12, .7); c.rect(-9, 95, 309, 160, WDD, 22, .85); grain(c, 130, 5)
    for k in range(1, 7):
        P = [(x, k*150/6.6 + 5*math.cos((x/300 - .5)*pi)) for x in range(-9, 311, 16)]; c.line(P, 3, WDX, .4); c.line([(x, y + 3) for x, y in P], 1.8, WDL, .5, .85)
        for x in range(20 + 31*(k % 2), 300, 62): c.ell(x, k*150/6.6 - 8, 1.6, 1.6, WDX)
    for x0 in (12,):       # carved plait at the bow
        for off, col, lw in ((1.2, WDX, 5), (0, WDL, 2.6)):
            for sg in (1, -1): c.line([(x0 + 62*t, 62 + off + sg*8*math.sin(t*4*pi)) for t in np.linspace(0, 1, 40)], lw, col)
    c.put()
    c = C("deck", WD); grain(c, 80, 6)
    for y in np.arange(5, 110, 14.3): c.rect(-9, y - 1.4, 309, y + 1.4, WDX); c.rect(-9, y + 1.4, 309, y + 3.4, WDL, .4, .8)
    r = random.Random(1)
    for j in range(8):
        for x in range(30 + 40*(j % 2), 300, 80): c.rect(x - 1, 5 + j*14.3, x + 1, 19.3 + j*14.3, WDX); c.ell(x - 5, 12 + j*14.3, 1.5, 1.5, WDX); c.ell(x + 5, 12 + j*14.3, 1.5, 1.5, WDX)
    c.rect(-9, -9, 309, 8, WDX, 5, .7); c.rect(-9, 102, 309, 119, WDX, 5, .7); c.ell(150, 55, 34, 24, ICE, 14, .35); c.put()
    c = C("rim", FE); c.rect(-9, -9, 309, 12, FEL, 2); c.rect(-9, -9, 309, 2.5, FES, .8); c.rect(-9, 24, 309, 37, FED, 1.5); c.line([(-9, 13), (309, 13)], 1.4, FED)
    for x in range(12, 300, 25): c.ell(x, 19, 3, 3, FED); c.ell(x - .5, 18.5, 2, 2, FES)
    c.put(); c = C("keel", FE); c.rect(-9, -9, 209, 5, FED, 2); c.rect(-9, 15, 209, 29, FED, 2); c.rect(-9, 7, 209, 12, FEL, 1.5); c.put()
    # ---- lantern glass with iron bars
    c = C("globe", hx("#4a9ac4")); c.gl.paste(205, (0, 0, *c.gl.size)); c.rect(-9, 24, 233, 72, ICE, 12, .9, 215)
    for i in range(8):
        x = i*32 + 16; c.fill([(x, 16), (x + 8, 40), (x + 7, 62), (x, 72), (x - 7, 62), (x - 8, 40)], ICEL, 3, 1, 235); c.ell(x, 54, 4, 10, ICEW, 2, 1, 255)
        x = i*32; c.rect(x - 3.4, -9, x + 3.4, 99, FED, 0, 1, 0); c.rect(x - 1.6, -9, x + .6, 99, FEL, .3, .9, 0)
    c.rect(-9, -9, 233, 5, FED, 0, 1, 0); c.rect(-9, 85, 233, 99, FED, 0, 1, 0); c.put()
    c = C("iron", FE); c.rect(-9, -9, 69, 20, FEL, 5); c.rect(-9, 42, 69, 69, FED, 5); c.rect(-9, 27, 69, 30, FED, .5); c.rect(-9, 24, 69, 27, FES, .5, .8); c.put()
    # ---- oars: shaft, then the blade; shield with iron edge
    c = C("oar", WD); c.rect(-9, -9, 69, 62, WDD, 4, .5); c.rect(18, -9, 34, 62, WDL, 4, .8); c.rect(-9, 50, 69, 70, FED); c.rect(-9, 52, 69, 66, FE); c.rect(-9, 54, 69, 58, FES, .6, .8); c.rect(-9, 70, 69, 149, WDL, 0); grain(c, 36, 9, 1)
    c.line([(30, 72), (30, 149)], 2.2, WDD, .4, .9); c.line([(1, 70), (1, 149)], 3, WDX, .8, .8); c.line([(59, 70), (59, 149)], 3, WDX, .8, .8); c.rect(-9, 134, 69, 149, WDD, 2, .8); c.put()
    c = C("shield", FED); c.ell(52, 52, 51, 51, FE); c.ell(50, 49, 48, 47, FES, 2, .7); c.ell(52, 53, 45, 45, FE, 2); c.ell(52, 52, 38.5, 38.5, LN); c.ell(52, 52, 37, 37, WD); c.ell(46, 44, 22, 20, WDL, 8, .8)
    for x in (27, 43.5, 60.5, 77): h = math.sqrt(37**2 - (x - 52)**2); c.line([(x, 52 - h), (x, 52 + h)], 2, WDX)
    for k in range(8): c.ell(52 + 44.5*math.cos(k*pi/4 + .39), 52 + 44.5*math.sin(k*pi/4 + .39), 2.6, 2.6, FED)
    c.ell(52, 52, 14, 14, LN); c.ell(52, 52, 12, 12, FE); c.ell(49, 48, 6, 5, FES, 2); c.put()
    # ---- dragon: x 0 skull .. 180 nose; y 0 top .. 100 chin
    c = C("head", WD); c.rect(-9, -9, 189, 26, WDL, 10, .95); c.rect(-9, 72, 189, 109, WDD, 8, .8); grain(c, 40, 11)
    for x in (4, 24, 44): c.line([(x, 4), (x + 15, 18), (x + 4, 34)], 2.4, WDD, .5); c.line([(x, 38), (x + 14, 50), (x + 2, 66)], 2.2, WDD, .5)
    c.line([(72, 24), (96, 15), (122, 24), (136, 34)], 5, WDX, .8); c.line([(72, 19), (96, 10), (122, 19)], 3, WDL, .6)       # brow
    c.line([(68, 60), (84, 72), (120, 70), (150, 64), (189, 62)], 4.6, LN, .3); c.line([(68, 56), (84, 68), (120, 66), (150, 60), (189, 58)], 1.8, WDL, .3)       # friendly smile
    for x in (128, 146, 164): c.fill([(x - 4, 65), (x + 4, 65), (x, 75)], HOL)
    c.ell(168, 24, 6, 4.5, LN, .5); c.ell(166, 20, 6, 3, WDL, 1, .8); c.put()
    c = C("neck", WD); c.rect(-9, 48, 189, 79, WDD, 8, .8); c.rect(-9, -9, 189, 16, WDL, 7, .8)
    for y in range(3):
        for x in range(-1, 11): q = [(x*18 + 9*(y % 2), y*17 + 6), (x*18 + 10 + 9*(y % 2), y*17 + 14), (x*18 + 9*(y % 2), y*17 + 23)]; c.line(q, 2.4, WDX, .4, .8); c.line([(a - 2, b) for a, b in q], 1.4, WDL, .4, .8)
    for x in range(0, 190, 15): c.line([(x, 60), (x + 6, 79)], 2.4, WDX, .4)
    c.put(); c = C("stern", WD); c.rect(-9, -9, 189, 10, WDL, 4, .8); c.rect(-9, 30, 189, 49, WDD, 4, .8); grain(c, 26, 14); c.line([(-9, 5), (189, 5)], 2, WDX, .4, .8); c.line([(-9, 35), (189, 35)], 2, WDX, .4, .8)
    for x in range(0, 184, 16): c.line([(x, 28), (x + 8, 14), (x + 16, 28)], 2, WDX, .4, .7)
    c.put(); c = C("horn", HO); c.rect(-9, 18, 109, 39, HOD, 4); c.rect(70, -9, 109, 39, HOX, 12); c.put()
    c = C("mast", WD); c.rect(-9, -9, 109, 8, WDD, 3); c.rect(-9, 20, 109, 37, WDD, 3); grain(c, 14, 15); c.put()
    c = C("eye", WD); c.fill([(2, 34), (14, 12), (38, 4), (62, 20), (58, 46), (34, 60), (12, 54)], LN); c.fill([(6, 34), (16, 16), (38, 8), (58, 22), (54, 44), (34, 56), (14, 50)], ICED, 0, 1, 255); c.ell(33, 33, 20, 19, ICE, 2, 1, 255); c.ell(33, 38, 13, 11, ICEL, 3, 1, 255); c.ell(34, 32, 7, 9, hx("#16455f"), .6, 1, 40); c.ell(26, 23, 6, 5.5, ICEW, .4, 1, 255); c.put()
    A.save(os.path.join(HERE, "medic_drone-g4.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_drone-g4_glow.png")); print("PAINTED")

if "--paint" in sys.argv:
    paint()
    sys.exit()

def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat = [], [], [], []
    def add(m, ids, uvs, flat):
        P = [np.array(m.v[i]) for i in ids]
        if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) > .02:
            m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, ref, flat=False, back=None):
        for side in ((0, 1) if back else (0,)):
            n0 = len(m.f); key = {}; ids = []
            for r in pts:
                row = []
                for p in r:
                    k = tuple(round(float(x), 2) for x in p)
                    if k not in key: key[k] = len(m.v); m.v.append(k)
                    row.append(key[k])
                ids.append(row)
            R, C_ = len(pts), len(pts[0])
            U = uvs if not side else [[back(i / (C_ - 1), r / (R - 1)) for i in range(C_)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C_ - 1):
                    a, b, c, d = ((ids[y][x], U[y][x]) for y, x in ((r, i), (r, i + 1), (r + 1, i + 1), (r + 1, i)))
                    [m.add([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); q = (A + B + C3) / 3
                tot += np.cross(B - A, C3 - A).dot(q - np.array(ref(q) if callable(ref) else ref))
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]
    def loft(m, isl, rows, n, up=(0, 0, 1), cap=True, half=True, rot=0, v0=0, v1=1):
        """rows: (point, half width in x, half height). Section in the plane across the path; v 0 on top .. 1 below, both sides share the paint."""
        P = [np.array(r[0], float) for r in rows]; A = [2*math.pi*(i + rot)/n for i in range(n + 1)]; pts, uvs = [], []
        for i, p in enumerate(P):
            t = nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); a = np.array(up, float); a = nrm(a - t*t.dot(a)); b = np.cross(t, a); u = lerp(v0, v1, i/(len(P) - 1))
            pts.append([p + b*rows[i][1]*math.sin(q) + a*rows[i][2]*math.cos(q) for q in A]); uvs.append([uv(isl, u, (1 - math.cos(q))/2 if half else j/n) for j, q in enumerate(A)])
        if cap: pts.append([P[-1]]*(n + 1)); uvs.append([uv(isl, v1, .45)]*(n + 1))
        m.grid(pts, uvs, lambda q: min((lerp(a, b, k) for a, b in zip(P, P[1:]) for k in (.1, .5, .9)), key=lambda c: np.linalg.norm(c - q)))

def drone(lod):
    m = Mesh(); far = lod == 2; T = [-1, -.45, .45, 1] if far else [-1, -.8, -.45, 0, .45, .8, 1]; F = [math.radians(f) for f in ((-90, -48, 48, 90) if far else (-90, -62, -32, 0, 32, 62, 90))]
    hp = lambda t, f: (HW(t)*math.sin(f), YY(t), ZT(t) - (ZT(t) - ZB(t))*max(0, math.cos(f))**.8); tu = lambda t: (t + 1)/2
    m.grid([[hp(t, f) for f in F] for t in T], [[uv("hull", tu(t), 1 - abs(f)/(math.pi/2)) for f in F] for t in T], lambda q: (0, q[1]*.6, ZT(0)))
    # deck, a little sunk, and the iron rim round it
    X = (-1, 1); m.grid([[(x*(HW(t) - (0 if far else .7)), YY(t), ZT(t) + (0 if far else -.5)) for x in X] for t in T], [[uv("deck", tu(t), .5 + x*HW(t)/24) for x in X] for t in T], lambda q: (q[0], q[1], -90))
    if not far:
        for s in (1, -1): m.grid([[(s*(HW(t) + e), YY(t), ZT(t) + z) for e, z in ((.15, -2.4), (.75, .5), (-.8, .55))] for t in T], [[uv("rim", tu(t), v) for v in (1, .42, 0)] for t in T], lambda q: (0, q[1]*.8, -6))
        K = [(YY(t), ZB(t)) for t in T]; K = [(K[0][0] - .5, 7.6)] + K + [(K[-1][0] + .5, 7.0)]; rows = []
        for i, (y, z) in enumerate(K): a, b = K[max(i - 1, 0)], K[min(i + 1, len(K) - 1)]; n = nrm((a[1] - b[1], b[0] - a[0])); n = -n if n[1] > 0 or (abs(n[1]) < .3 and n[0]*y < 0) else n; rows.append([(x, y + n[0]*o, z + n[1]*o) for x, o in ((-1.2, -.6), (0, 1.1), (1.2, -.6))])
        m.grid(rows, [[uv("keel", i/8, v) for v in (0, .5, 1)] for i in range(len(rows))], lambda q: (0, q[1]*.7, 0))
    # dragon at the bow
    if far:
        m.loft("neck", [((0, -14.8, 1.5), 2.0, 2.4), ((0, -15, 17), 2.6, 2.6)], 3, (0, -1, 0), False, rot=0); m.loft("head", [((0, -11.6, 18.6), 4.6, 4.2), ((0, -24, 15.6), 2.4, 2.2)], 3)
        for s in (1, -1): m.grid([[(s*3.4, -14.6, 20.8), (s*2.2, -18.6, 19.4)], [(s*4.6, -14.6, 17.8), (s*3.4, -18.6, 16.6)]], [[uv("eye", u, v) for u in (0, 1)] for v in (0, 1)], (0, -12, 15))
    else:
        m.loft("neck", [((0, -13.6, 4.0), 2.0, 2.4), ((0, -16.9, 10.0), 2.1, 2.4), ((0, -14.2, 17.0), 2.6, 2.6)], 6, (0, 1, .3), False)
        m.loft("head", [((0, -10.8, 18.8), 0, 0), ((0, -13.4, 18.8), 4.3, 3.8), ((0, -17.0, 18.0), 4.1, 3.4), ((0, -20.2, 16.6), 2.7, 2.2), ((0, -23.4, 16.2), 2.6, 1.9)], 8)
        for s in (1, -1):
            m.loft("horn", [((s*2.4, -12.6, 21.2), 1.25, 1.25), ((s*4.6, -8.2, 25.6), 0, 0)], 4, (0, 1, 0), False); m.loft("horn", [((s*3.6, -12.4, 17.6), 1.5, .8), ((s*7.2, -9.0, 18.6), 0, 0)], 3, (0, 0, 1), False)       # horns and ears
            c = np.array([s*3.15, -17.7, 19.35]); n = nrm((s*.72, -.42, .55)); b = nrm(np.array([0, .25, 1]) - n*n.dot([0, .25, 1])); a = np.cross(b, n)*s; a = a if a[1] < 0 else -a
            m.grid([[c + n*.35 + a*x*1.85 + b*y*1.65 for x in (-1, 1)] for y in (1, -1)], [[uv("eye", .5 - x*.5, .5 - y*.5) for x in (-1, 1)] for y in (1, -1)], tuple(c - n*9))
        for z, y in ((9.5, -13.9), (14.6, -12.6)): m.loft("horn", [((0, y - 1, z - 1.2), .9, 1.7), ((0, y + 2.2, z + 1.4), 0, 0)], 3, (0, .5, 1), False)        # crest down the neck
    # curled stern
    Q = [(15.0, 4.0, 1.5), (17.4, 10.5, 1.45), (18.2, 17.2, 1.35), (21.0, 18.0, 1.2), (22.0, 15.6, 1.1), (20.2, 14.2, .8)]; Q = [Q[0], (19.5, 18.0, 1.6)] if far else Q
    m.loft("stern", [((0, y, z), r*1.05, r*1.0) for y, z, r in Q], 3 if far else 4, (0, -1, .02), False, rot=0 if far else .5)
    if not far: m.grid([[(x*.8, 20.2 + dy, 14.2 + dz) for x in (-1, 1)] for dy, dz in ((-.4, .8), (-.6, -.7))], [[uv("stern", .98, v) for v in (.2, .8)]]*2, (0, 24, 14))
    # lantern on its mast
    def lathe(isl, rows, n, off=.5):
        A = [2*math.pi*(i + off)/n for i in range(n + 1)]; z0, z1 = rows[-1][0], rows[0][0]; m.grid([[(r*math.sin(a), 1 - r*math.cos(a), z) for a in A] for z, r in rows], [[uv(isl, i/n, (z1 - z)/(z1 - z0)) for i in range(n + 1)] for z, r in rows], lambda q: (0, 1, min(max(q[2], z0 + .6), z1 - .6)))
    if far: lathe("globe", [(22.5, 4.2), (17, 7.2), (10.5, 3)], 4); lathe("iron", [(26.5, 0), (22, 5.2)], 4)
    else:
        lathe("mast", [(10.5, 1.15), (-1, 1.3)], 4); lathe("globe", [(22.0, 4.4), (18.8, 6.5), (14.4, 6.5), (11.2, 4.2)], 7); lathe("iron", [(27.4, 0), (25.4, 1.7), (23.8, 3.4), (21.7, 5.3)], 7); lathe("iron", [(11.6, 4.9), (9.4, 2.4)], 7)
    # oars, spread like wings, with the shields where they leave the ship
    for s in (1, -1):
        for y0, dy in ((-6.7, -3.4), (.5, 1.2), (7.5, 5.8)):
            t = (y0 - .5)/15.8; a = np.array([s*(HW(t) + .7), y0, ZT(t) + .1]); e = np.array([s*27.1, y0 + dy, -4.6 - .02*abs(dy)]); L = lambda k: lerp(a, e, k); d = nrm(e - a); up = nrm(np.array([0, 0, 1.]) - d*d[2]); wd = np.cross(d, up)
            B = lambda k, w, h: [L(k) + wd*x*w + up*z*h for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))]; cu = (0, 1, 1, 0, 0)
            if far: m.grid([[L(-.1) - wd*.9, L(-.1) + wd*.9], [L(1) - wd*3.5, L(1) + wd*3.5]], [[uv("oar", x, v) for x in (0, 1)] for v in (.4, 1)], tuple(L(.5) - up*5)); continue
            R = [(-.02, .75, .75, 0), (.47, .75, .75, .46), (.62, 2.9, .7, .56), (1, 3.3, .55, 1)]; m.grid([B(*r[:3]) for r in R], [[uv("oar", x, r[3]) for x in cu] for r in R], lambda q: L(np.clip(np.dot(q - a, d)/np.linalg.norm(e - a), 0, 1))); E_ = B(*R[-1][:3]); m.grid([[E_[0], E_[1]], [E_[3], E_[2]]], [[uv("oar", x, .97) for x in (0, 1)]]*2, tuple(L(.5)))
            n = nrm((s*.8, 0, .6)); c = a + (s*.1, 0, .1); u1 = np.array([0, 1., 0]); u2 = np.cross(n, u1); N = 6; A = [2*math.pi*(i + .5)/N for i in range(N + 1)]; G = lambda r, h: [c + n*h + (u1*math.cos(q) + u2*math.sin(q))*r for q in A]; U = lambda r: [uv("shield", .5 + .5*r*math.cos(q), .5 + .5*r*math.sin(q)) for q in A]
            m.grid([G(3.4, -.5), G(3.4, .45), G(0, 1.1)], [U(.99), U(.97), U(0)], tuple(c - n*4))
    K = WIDTH/(max(p[0] for p in m.v) - min(p[0] for p in m.v)); m.v = [tuple(K*(np.array(p) - (0, 0, 6.2))) for p in m.v]
    return m

import bpy
from mathutils import Vector as V

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_medic_drone_g4"); mat.use_nodes = True; nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, f)) for f in ("medic_drone-g4.png", "medic_drone-g4_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for lod, name, mx in ((0, "medic_drone_g4_hq", 700), (2, "medic_drone_g4_hq_lod2", 84)):
        M = drone(lod); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}
        me = bpy.data.meshes.new(name); me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f])
        lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob)
        P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(3), "to", P.max(0).round(3), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "drone-g4.blend"), compress=True); print("SAVED")
    if "--nosheet" in sys.argv: return
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = .60
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
    obs[1].hide_viewport = False; N = 560; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod, zoom in ((0, 0, 0, .6), (90, 0, 0, .6), (180, 0, 0, .6), (0, 89.9, 0, .6), (-35, 25, 0, .6), (145, 35, 0, .6), (-35, 25, 1, .6), (-20, 55, 0, 1.8)):
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; cam.data.ortho_scale = zoom
        q, e = math.radians(az), math.radians(el); d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)))
        cam.location = V((0, 0, .0)) + d * 5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k) * math.cos(f), -math.cos(k) * math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im)
        al = A[..., 3:]; out.append(np.concatenate([A[..., :3] * al + np.array([88, 98, 120]) / 255 * (1 - al), np.ones_like(al)], 2))
    os.remove(p); S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0)
    im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

main()
