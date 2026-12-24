"""Shogun Teapot Relic, grade 5 relic of the Medic. Grip, armature, export and sheet from ../weapon-g4/build.py.
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(body=(8, 8, 104, 300), pot=(128, 8, 376, 150), lid=(128, 174, 180, 60), plate=(324, 174, 120, 120), lotus=(8, 324, 240, 76), arch=(128, 250, 180, 56), spout=(264, 324, 150, 60), gold=(460, 174, 44, 44),
           cord=(8, 416, 240, 28), tassel=(460, 234, 44, 70), mouth=(430, 324, 60, 60), knob=(264, 400, 100, 44))
S0, S1 = -10.4, 19.4          # shaft along the staff axis (cm)
PC, PR, SQ = 28.0, 6.9, .84   # middle of the pot on the axis, its radius forwards, and how much flatter it is sideways

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    import random
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    S = 4; PAD = 8
    A = Image.new("RGB", (512, 512), hx("#91601f")); GL = Image.new("L", (512, 512), 0)
    RD, RDD, RDL, RDX = hx("#c4302a"), hx("#8d1c1e"), hx("#ee6a58"), hx("#5e1216")       # red lacquer
    BK, BKD, BKL, BKS = hx("#322d2b"), hx("#1c1918"), hx("#4d4642"), hx("#8a7f78")       # black lacquer
    GO, GOD, GOL, GOX, GOW = hx("#d6a03c"), hx("#91601f"), hx("#f3cf73"), hx("#573611"), hx("#fff1b8")      # gold
    TE, TED, TEL, TEW = hx("#ffc72e"), hx("#e08a14"), hx("#ffe27a"), hx("#fffbe2"); LN = hx("#1a1413")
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

    fy = lambda v: (S1 - v)/(S1 - S0)*300
    def gold(c, y0, y1, x0=-9, x1=None):        # gold band lying across the island, light from above
        x1 = x1 or c.w + 9; h = y1 - y0; c.rect(x0, y0, x1, y1, GO); c.rect(x0, y0, x1, y0 + h*.3, GOL, h*.06); c.rect(x0, y0 + h*.7, x1, y1, GOD, h*.08, .9); c.line([(x0, y0), (x1, y0)], 1.4, GOX); c.line([(x0, y1), (x1, y1)], 1.4, GOX)
    # ---- shaft: black lacquer with gold rings
    c = C("body", BK); c.rect(-9, -9, 18, 309, BKD, 7, .8); c.rect(86, -9, 113, 309, BKD, 7, .8)
    for x in (30, 78): c.rect(x - 5, -9, x + 5, 309, BKS, 2.5, .7); c.rect(x - 1.5, -9, x + 1.5, 309, hx("#c9beb4"), 1, .6)
    for s0, s1 in ((19.4, 17.6), (12.4, 11.0), (-6.6, -8.4), (-8.4, -10.4)): gold(c, fy(s0), fy(s1))
    c.put()
    # ---- pot: u round it, v 0 rim .. 1 bottom. Gold above, red lacquer below
    c = C("pot", GO); c.rect(-9, -9, 385, 34, GOD, 9, .5); c.rect(-9, 30, 385, 58, GOL, 9, .95); c.rect(-9, 62, 385, 82, GOD, 7, .75)
    for x in (47, 141, 235, 329): c.ell(x, 42, 20, 10, GOW, 6, .9)
    c.rect(-9, 90, 385, 162, RD); c.rect(-9, 122, 385, 162, RDD, 11, .95); c.rect(-9, 94, 385, 104, RDL, 4, .7)
    for x in (47, 141, 235, 329): c.ell(x, 106, 14, 4.5, hx("#ffb5a4"), 3, .85)
    gold(c, 78, 92); c.put()
    c = C("lid", RD); c.rect(-9, 38, 189, 69, RDD, 6, .8); [c.ell(x, 24, 13, 7, RDL, 4, .95) or c.ell(x - 2, 21, 5, 3, hx("#ffc4b5"), 1.5, .9) for x in (22, 67, 112, 157)]; gold(c, 48, 69); c.put()
    c = C("knob", GO); c.rect(-9, -9, 109, 14, GOL, 3); c.rect(-9, 28, 109, 53, GOD, 4); [c.ell(x, 12, 7, 5, GOW, 2, .9) for x in (25, 75)]; c.put()
    # ---- glowing plate: gold rim, yellow light, cross
    c = C("plate", GOD); c.ell(60, 60, 60, 60, GO); c.ell(57, 56, 57, 55, GOL, 2.5, .8); c.ell(60, 61, 53, 53, GO, 2); c.ell(60, 60, 49, 49, GOX)
    c.ell(60, 60, 46.5, 46.5, TED, 0, 1, 215); c.ell(60, 60, 41, 41, TE, 4, 1, 235); c.ell(60, 60, 30, 30, TEL, 8, 1, 250)
    X = lambda a, k: [(60 - a, 60 - k), (60 + a, 60 - k), (60 + a, 60 - a), (60 + k, 60 - a), (60 + k, 60 + a), (60 + a, 60 + a), (60 + a, 60 + k), (60 - a, 60 + k), (60 - a, 60 + a), (60 - k, 60 + a), (60 - k, 60 - a), (60 - a, 60 - a)]
    c.fill(X(13.5, 34.5), hx("#b8660c"), .6, 1, 90); c.fill(X(10, 31), TEW, .5, 1, 255); c.put()
    # ---- lotus: seven petals, each 240/7 wide; the texture starts between two petals
    c = C("lotus", GOD); W = 240/7
    for i in range(-1, 8):
        x = (i + .5)*W; P = [(x - W*.5, 80), (x - W*.52, 44), (x - W*.3, 18), (x, -4), (x + W*.3, 18), (x + W*.52, 44), (x + W*.5, 80)]; c.fill([(a + 1, b + 2) for a, b in P], GOX, 1); c.fill(P, GO); c.fill([(x - W*.38, 60), (x - W*.4, 42), (x - W*.2, 20), (x, 4), (x + 2, 30), (x - 2, 62)], GOL, 3, .95); c.line([(x, 14), (x, 66)], 1.5, GOD, .6, .8); c.line(P, 1.8, GOX, .3)
    c.rect(-9, 60, 249, 86, GOD, 6, .7); c.put()
    # ---- handle: gold ends, middle wrapped in red cord; spout, mouth, small gold
    c = C("arch", GO); c.rect(-9, 36, 189, 65, GOD, 6, .8); c.rect(-9, 4, 189, 18, GOL, 5, .9); c.rect(44, -9, 136, 65, RDX)
    for x in np.arange(47, 134, 9.4): c.fill([(x, -9), (x + 7.6, -9), (x + 11, 65), (x + 3.4, 65)], RD, .5); c.line([(x + 2.6, -9), (x + 6, 65)], 2.2, RDL, .8, .9)
    for x in (41, 139): c.rect(x - 5, -9, x + 5, 65, GOX); c.rect(x - 3.8, -9, x + 3.8, 65, GO); c.rect(x - 3, -9, x - .4, 65, GOW, .6)
    c.put()
    c = C("spout", GO); c.rect(-9, 38, 159, 69, GOD, 7, .85); c.rect(-9, 6, 159, 22, GOL, 5, .95); c.rect(60, 9, 130, 15, GOW, 3, .8); c.rect(136, -9, 159, 69, GOL); c.rect(134, -9, 136.5, 69, GOX); c.put()
    c = C("gold", GO); c.rect(-9, -9, 53, 14, GOL, 4); c.rect(-9, 30, 53, 53, GOD, 4); c.put()
    c = C("mouth", GO); c.ell(30, 30, 30, 30, GOL); c.ell(30, 30, 23, 23, GOX, .5); c.ell(30, 33, 18, 17, LN, 2); c.put()
    # ---- red cord, tassel ends
    c = C("cord", RD); c.rect(-9, 18, 249, 37, RDD, 4, .9)
    for x in np.arange(-10, 252, 10.5): c.line([(x, 34), (x + 9, -6)], 2.6, RDX, .5); c.line([(x + 4.2, 24), (x + 9.4, 1)], 2.4, RDL, .8, .85)
    c.put()
    c = C("tassel", RD); gold(c, 8, 24)
    for x in np.arange(-2, 50, 6): c.line([(x, 26), (x, 79)], 1.8, RDX, .3); c.line([(x + 3, 26), (x + 3, 79)], 1.6, RDL, .3)
    c.put()
    A.save(os.path.join(HERE, "medic_weapon-g5.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_weapon-g5_glow.png")); print("PAINTED")

if "--paint" in sys.argv:
    paint()
    sys.exit()

import bpy
from mathutils import Vector as V, Matrix, Quaternion

def lerp(a, b, t): return a + (b - a) * t
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2]); w = {k: x for k, x in w.items() if x > .004}
        k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0])
            ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]
            U = uvs if not side else [[back(i / (C - 1), r / (R - 1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i + 1], U[r][i + 1]), (ids[r + 1][i + 1], U[r + 1][i + 1]), (ids[r + 1][i], U[r + 1][i]))
                    [m.tri([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3
                q = np.array(ref((m.s * c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s
                tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# Grip of the Medic's relic (identical to weapon-g1 / weapon-g2)
G, D = np.array([-47.47, -20.37, 95.28]), nrm((-.0995, -.597, .796))
E2 = nrm(np.array([0, 1, 0]) - D * D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1 * p[0] + E2 * p[1] + D * p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}

def relic(lod):
    m = Mesh(); low = lod == 2
    # local: x sideways, y = -forward, z along the staff
    def lathe(rows, n, key, vs, sq=(1, 1), grp=None, flat=False):          # rows (s, r) from the bottom upwards or reverse; vs: v of each row
        F = np.linspace(-pi, pi, n + 1); lo, hi = min(r[0] for r in rows), max(r[0] for r in rows); g = grp or f"+{key}{rows[0]}"
        for (s0, r0), (s1, r1), v0, v1 in zip(rows, rows[1:], vs, vs[1:]):
            c = (s0 + s1)/2 + ((2 if r1 > r0 else -2) if abs(s1 - s0) < .05 else -.9*(s1 - s0) if False else 0)
            m.grid([[(r*sin(f)*sq[0], -r*cos(f)*sq[1], z) for f in F] for z, r in ((s0, r0), (s1, r1))], [[uv(key, i/n, v) for i in range(n + 1)] for v in (v0, v1)], HAND, (0, 0, c), g, flat)
    def tube(P, R, n, key, vs, up, cap=True, along=True, grp=None):         # P points, R radii (a, b); along: the island's x runs along the tube
        P = [np.array(p, float) for p in P]; A = np.linspace(0, 2*pi, n + 1); pts, U = [], []
        for i, p in enumerate(P):
            t = nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); a = np.array(up, float); a = nrm(a - t*t.dot(a)); b = np.cross(t, a); r = R[i] if isinstance(R[i], tuple) else (R[i], R[i])
            pts.append([tuple(p + a*r[0]*cos(q) + b*r[1]*sin(q)) for q in A]); w = [(1 - cos(q))/2 for q in A]; U.append([uv(key, vs[i], x) if along else uv(key, x, vs[i]) for x in w])
        if cap: pts.append([tuple(P[-1])]*(n + 1)); U.append([U[-1][0]]*(n + 1))
        m.grid(pts, U, HAND, lambda q: min((P[i]*(1 - k) + P[i+1]*k for i in range(len(P) - 1) for k in (.05, .5, .95)), key=lambda c: np.linalg.norm(c - np.array(q))))
    bv = lambda rows: [(S1 - z)/(S1 - S0) for z, r in rows]; pv = lambda rows: [(33.0 - z)/(33.0 - 22.0) for z, r in rows]
    F = lambda f, z, x=0: (x, -f, z)          # forward, along the staff, sideways
    if low:
        R = [(-13.0, .5), (-10.4, 2.3), (-6.6, 1.85), (19.4, 1.85)]; lathe(R, 4, "body", bv(R)); lathe([(18.2, 2.0), (24.0, 6.0)], 5, "lotus", (1, 0)); R = [(22.2, 4.2), (PC - .3, PR*1.05), (33.0, 4.4), (37.2, 0)]; lathe(R, 6, "pot", (1, .56, .1, .0), (SQ, 1))
        tube([F(5.2, 26), F(11.6, 33.0)], [1.7, .9], 3, "spout", (0, 1), (0, 0, 1), False); tube([F(5.0, 31.5), F(4.0, 40.6), F(0, 43.4), F(-4.0, 40.6), F(-5.0, 31.5)], [1.0]*5, 3, "arch", (0, .28, .5, .72, 1), (1, 0, 0), False)
        tube([F(4.4, 13.0, -1.6), F(0, 15.8, -2.3), F(-4.4, 13.0, -1.6)], [(1.0, .8)]*3, 3, "cord", (0, .5, 1), (0, 0, 1), False)
        for s in (1, -1): m.grid([[(s*(PR*SQ + .35), -y, PC + .1 + z) for y in (-2.9, 2.9)] for z in (2.9, -2.9)], [[uv("plate", .5 + y*.41, .5 - z*.41) for y in (-1, 1)] for z in (1, -1)], HAND, (0, 0, PC))
        return place(m)
    R = [(-10.4, .9), (-10.0, 2.25), (-8.5, 2.35), (-6.7, 1.95), (-6.6, 1.82), (10.9, 1.82), (11.0, 2.15), (12.4, 2.15), (12.5, 1.75), (17.5, 1.85), (17.6, 2.5), (19.4, 2.7)]
    R = [R[i] for i in (0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11)]; [lathe(R[i:j], 8, "body", bv(R[i:j]), grp=f"+b{i}") for i, j in ((0, 4), (3, 5), (4, 8), (7, 9), (8, 11))]
    # ring in the gold end: solid and short
    A = np.linspace(-.18*pi, 1.18*pi, 6); tube([F(1.75*cos(q), -11.0 - 1.75*sin(q)) for q in A], [.72]*6, 4, "gold", np.linspace(0, 1, 6), (1, 0, 0), False)
    # lotus: seven petals round the foot of the pot
    n = 14; f = [i/n*2*pi for i in range(n + 1)]; k = [0, 1]*7 + [0]; ring = lambda r, z, dr=0, dz=0: [((r + dr*j)*sin(q)*.86, -(r + dr*j)*cos(q), z + dz*j) for q, j in zip(f, k)]
    L = [ring(2.4, 18.6), ring(4.7, 20.4, .3), ring(5.7, 22.7, .75, 1.9)]; m.grid(L, [[uv("lotus", i/n, v) for i in range(n + 1)] for v in (1, .62, .0)], HAND, (0, 0, 23)); m.grid([L[2], ring(4.6, 22.6)], [[uv("lotus", i/n, v) for i in range(n + 1)] for v in (.05, .75)], HAND, (0, 0, 18))
    # pot, rim, red lid, knob
    R = [(21.8, 3.6), (23.6, 5.55), (25.8, 6.65), (PC, PR), (30.4, 6.2), (32.2, 4.8), (32.9, 3.9)]; lathe(R, 12, "pot", pv(R), (SQ, 1), "+pot"); R = [(32.6, 4.25), (33.4, 4.15), (34.5, 2.9), (35.1, 1.0)]; lathe(R, 10, "lid", (1, .78, .4, 0), (SQ, 1)); R = [(34.9, .7), (35.9, 1.15), (36.8, .85), (37.1, 0)]; lathe(R, 5, "knob", (1, .55, .2, 0))
    # curved spout, pointing forwards; arched handle
    tube([F(5.0, 25.4), F(8.4, 26.8), F(10.0, 30.0), F(12.2, 33.2)], [(2.1, 1.9), (1.6, 1.45), (1.1, 1.05), (1.15, 1.15)], 6, "spout", (0, .35, .7, 1), (0, 0, 1), False)
    e = np.array(F(12.2, 33.2)); t = nrm(np.array(F(12.2, 33.2)) - F(10.0, 30.0)); a = nrm(np.array([0, 0, 1.]) - t*t[2]); b = np.cross(t, a); q = np.linspace(0, 2*pi, 7); m.grid([[tuple(e + (a*cos(w) + b*sin(w))*1.15) for w in q], [tuple(e - t*.35)]*7], [[uv("mouth", .5 + .5*cos(w), .5 + .5*sin(w)) for w in q], [uv("mouth", .5, .5)]*7], HAND, tuple(e - t*9))
    H = [(5.2, 30.6), (6.1, 34.6), (5.0, 39.0), (2.3, 41.9), (-2.3, 41.9), (-5.0, 39.0), (-6.1, 34.6), (-5.2, 30.6)]; tube([F(*p) for p in H], [.8, .72, .85, 1.0, 1.0, .85, .72, .8], 6, "arch", (0, .13, .27, .42, .58, .73, .87, 1), (1, 0, 0), False)
    # glowing plate on both flat sides
    q = [i/10*2*pi for i in range(11)]
    for s in (1, -1):
        W = lambda r, h: [(s*(PR*SQ + h), -r*sin(w), PC + .1 + r*cos(w)) for w in q]; U = lambda r: [uv("plate", .5 + s*.5*r*sin(w), .5 - .5*r*cos(w)) for w in q]
        m.grid([W(3.35, -1.6), W(3.35, .15), W(2.75, .35)], [U(.98), U(.96), U(.80)], HAND, (0, 0, PC)); m.grid([W(2.75, .35), W(0, .5)], [U(.80), U(0)], HAND, (0, 0, PC))
    # one bow of red cord, on the side away from her: two turns, knot, loops and ends close to the shaft
    R = [(13.1, 1.7), (13.5, 2.45), (15.3, 2.45), (15.7, 1.7)]; lathe(R, 7, "cord", (1, .7, .3, 0))
    for s in (1, -1):
        tube([F(s*.3, 14.6, -2.6), F(s*3.0, 16.0, -2.5), F(s*4.7, 14.9, -2.0), F(s*3.6, 13.3, -2.2), F(s*.3, 14.0, -2.7)], [.6, .62, .62, .62, .6], 4, "cord", (0, .12, .24, .36, .48), (1, 0, 0), False)
        tube([F(s*.5, 14.2, -2.7), F(s*1.7, 11.4, -2.6), F(s*2.0, 8.9, -2.5)], [.45, .75, .9], 4, "tassel", (0, .35, 1), (1, 0, 0), True, False)
    tube([F(0, 13.2, -3.0), F(0, 15.6, -3.0)], [.95, .95], 4, "cord", (.6, .7), (1, 0, 0), False)
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_weapon_g1.fbx"))
LIMIT = {"weapon_g5": (900, 120)}

def make(M, name, arm, mat):
    me = bpy.data.meshes.new(name); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}
    me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
    for p, u, fl in zip(me.polygons, M.uv, M.flat):
        p.use_smooth = not fl
        for l, q in zip(p.loop_indices, u): lay[l].uv = q
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); G_ = {}
    for i in used:
        s = sum(M.w[i].values())
        for b, w in M.w[i].items():
            assert b in arm.data.bones, b
            G_[b] = G_.get(b) or ob.vertex_groups.new(name=b); G_[b].add([ix[i]], w / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_medic_weapon_g5"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g5.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g5_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for piece, fn in {"weapon_g5": relic}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"medic_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob)
            n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD",
                  "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b) * c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g5.blend"), compress=True); print("SAVED")

main()

if "--nosheet" in sys.argv: sys.exit()
s = bpy.context.scene
own = [o for o in s.objects if o.type == "MESH"]
for o in own: o.hide_viewport = False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 900
before = set(bpy.data.objects)
g_fbx = os.path.join(HERE, "../g5/medic_female_gloves_g5_hq.fbx")
g_tex = os.path.join(HERE, "../g5/medic_g5.png")
if not os.path.exists(g_fbx):
    g_fbx = os.path.join(HERE, "../g1/medic_female_gloves_g1_hq.fbx")
    g_tex = os.path.join(HERE, "../g1/medic_g1.png")
bpy.ops.import_scene.fbx(filepath=g_fbx)
glove = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(g_tex)
gb = gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Roughness"].default_value = .8; gm.node_tree.links.new(tx.outputs[0], gb.inputs["Base Color"])
for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"

def shot(wd, mid, sc, show, turn=0, tilt=0, h=H, hand=False, world=False):
    for o in own: o.hide_render = o.name != show
    for o in glove: o.hide_render = not hand
    r = Quaternion(D, math.radians(turn)) @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-tilt), 3, "X")
    if world: R = Matrix.Rotation(math.radians(35), 3, "X")
    cam.matrix_world = Matrix.Translation(G + D * mid + R.col[2] * 1000) @ R.to_4x4(); cam.data.ortho_scale = sc * max(wd, h) / h
    k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, h; p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]
    return np.concatenate([A[..., :3] * al + np.array([35, 44, 63]) / 255 * (1 - al), np.ones_like(al)], 2)

n = "medic_female_weapon_g5_hq"
out = [shot(540, 15.3, 62, n, -90), shot(300, 15.3, 59, n, 0), shot(540, 15.3, 62, n, 90), shot(500, 15.3, 62, n, 130, 28), shot(860, 31, 34, n, 50, 22),
       np.concatenate([shot(460, 2, 38, n, -90, 0, 540, True), shot(460, 16, 75, n, 0, 0, 360, True, True)], 0), shot(540, 15.3, 62, n + "_lod2", -90)]
if os.path.exists(os.path.join(HERE, "_v.png")): os.remove(os.path.join(HERE, "_v.png"))
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
