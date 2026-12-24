"""Frost Horn of Healing, grade 4 relic of the Medic. Grip, armature, export and sheet from ../weapon-g3/build.py.
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(body=(8, 8, 104, 496), horn=(128, 8, 256, 240), band=(400, 8, 104, 44), cross=(400, 68, 64, 64), bone=(400, 148, 104, 100),
           mouth=(128, 264, 256, 56), ice=(128, 336, 256, 64), top=(400, 264, 104, 104), rim=(128, 416, 256, 24))
S0, S1 = -13.0, 24.6          # shaft along the staff axis (cm)
# horn in the plane of the staff: forward (away from her arm), along the staff, radius; tip first
HORN = [(-14.9, 31.6, 0), (-13.4, 29.6, 1.0), (-11.3, 27.8, 1.65), (-8.2, 26.6, 2.35), (-4.6, 26.5, 3.1), (-.6, 27.4, 3.9), (3.6, 29.5, 4.6), (7.0, 32.9, 5.15), (8.9, 36.6, 5.5)]
MD = np.array([.36, .933])      # the way the mouth looks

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
    fy = lambda s: (S1 - s)/(S1 - S0)*496
    # ---- staff: pale wood, leather grip, iron rings
    c = C("body", WD); c.rect(-8, -8, 22, 504, WDD, 8, .7); c.rect(84, -8, 112, 504, WDD, 8, .7); c.rect(40, -8, 62, 504, WDL, 7, .8); grain(c, 70, 2, 1)
    a, b = fy(10.5), fy(-6.6); c.rect(-9, a - 3, 113, b + 3, LN); c.rect(-9, a, 113, b, DL); c.rect(34, a, 66, b, DLL, 7, .7); c.rect(-9, a, 14, b, DLD, 7, .6); c.rect(92, a, 113, b, DLD, 7, .6)
    for y in np.arange(a + 14, b - 8, 27):
        for q in ([(-9, y + 9), (52, y - 9), (113, y + 9)],): c.line(q, 3.2, DLD, .4); c.line([(x, z + 3.2) for x, z in q], 2, hx("#bb8259"), .6, .8)
    for s0, s1 in ((24.7, 22.0), (21.8, 17.4), (-7.0, -9.6)):
        y0, y1 = fy(s0), fy(s1); c.rect(-9, y0 - 2, 113, y1 + 2, LN); c.rect(-9, y0, 113, y1, FE); c.rect(36, y0, 66, y1, FEL, 6, .8); c.rect(-9, y0, 113, y0 + 4, FES, .5, .8); c.rect(-9, y1 - 4, 113, y1, FED, .5, .9)
    y0, y1 = fy(21.2), fy(18.0); m = (y0 + y1)/2
    for x in range(-13, 120, 26): q = [(x, m), (x + 13, y0 + 4), (x + 26, m), (x + 13, y1 - 4), (x, m)]; c.line(q, 3.4, FED); c.line([(p, z - 1) for p, z in q], 1.4, FES); c.ell(x + 13, m, 3, 3, FES)
    for x in (13, 65): rivet(c, x, fy(-8.3), 5)
    c.put()
    # ---- horn: u round it (.5 = upper side), v 0 tip .. 1 mouth
    c = C("horn", HO); c.rect(-8, -8, 46, 250, HOD, 16, .85); c.rect(210, -8, 264, 250, HOD, 16, .85); c.rect(92, -8, 160, 250, HOL, 14, .9); grain(c, 110, 4, 1, .35, HOD, HOL)
    c.rect(-9, -9, 265, 70, hx("#8b6a49"), 20, .8); c.rect(-9, -9, 265, 30, HOX, 9, .95)
    for y, k in ((60, 5), (128, 7), (236, 7)): c.rect(-9, y - k, 265, y + k, HOX, 3, .45)
    c.rect(-9, 226, 265, 250, ICE, 8, .3); c.put()
    c = C("band", FE); c.rect(-9, -9, 113, 14, FEL, 4, .9); c.rect(-9, 33, 113, 53, FED, 4, .9); c.rect(-9, -9, 113, 3, FES, .5); c.rect(-9, 40, 113, 53, LN, .6, .8)
    for x in (0, 26, 52, 78, 104): rivet(c, x, 22, 5)
    c.put()
    c = C("mouth", FE); c.rect(-9, -9, 265, 9, FES, 1.5); c.rect(-9, 46, 265, 66, FED, 2); c.line([(-9, 10), (265, 10)], 1.6, LN); c.line([(-9, 46), (265, 46)], 1.6, LN)
    for k in range(4):
        x = k*64; rivet(c, x, 28, 5.5); rivet(c, x + 256, 28, 5.5)
        for off, col, lw in ((1, FED, 4), (0, FES, 2)):
            for sg in (1, -1): c.line([(x + 12 + 40*t, 28 + off + sg*10*math.sin(t*2*pi)) for t in np.linspace(0, 1, 25)], lw, col)
    c.put()
    c = C("cross", FE); c.rect(-9, -9, 73, 28, FEL, 9, .9); c.rect(-9, 54, 73, 73, FED, 6, .7)
    P = [(22, 2), (42, 2), (42, 22), (62, 22), (62, 42), (42, 42), (42, 62), (22, 62), (22, 42), (2, 42), (2, 22), (22, 22), (22, 2)]; c.line(P, 7, FED, .5); c.line([(x - 1, y - 1) for x, y in P], 2.4, FES, .4); c.put()
    c = C("bone", HO); c.rect(-9, -9, 113, 22, HOD, 6, .7); c.ell(34, 56, 22, 22, HOL, 7, .95); c.rect(-9, 84, 113, 109, HOD, 9, .8); c.line([(70, 24), (76, 50), (68, 78)], 2, HOD, .8, .7); c.put()
    # ---- the ice: solid light
    c = C("ice", ICE); c.rect(-9, -9, 265, 14, ICEL, 6, .7); c.rect(-9, 36, 265, 73, hx("#3f8fb8"), 9, .9)
    for x, k in ((14, 8), (52, -7), (92, 9), (134, -8), (170, 7), (214, -9), (244, 6)): c.fill([(x, -9), (x + 13, -9), (x + 7 + k, 72), (x + k, 72)], ICEL, 1.5, .55); c.line([(x, -9), (x + k*.6, 28), (x + k*1.6, 73)], 2, ICEW, .5, .95)
    c.gl.paste(225, (0, 0, *c.gl.size)); c.rect(-9, -9, 265, 9, ICEW, 3, .9, 255); c.put()
    c = C("rim", ICEL); c.rect(-9, 12, 265, 34, ICE, 4); c.gl.paste(255, (0, 0, *c.gl.size)); c.put()
    c = C("top", ICE); c.gl.paste(255, (0, 0, *c.gl.size)); c.ell(52, 52, 47, 47, hx("#4f9fc6"), 4, .9); c.ell(52, 52, 32, 32, ICE, 9); c.ell(52, 52, 15, 15, ICEL, 7)
    for q in ([(52, 50), (30, 30), (14, 32)], [(52, 50), (74, 36), (80, 14)], [(52, 50), (58, 76), (46, 100)], [(30, 30), (34, 12)], [(74, 36), (98, 44)]): c.line(q, 2, ICEW, .4)
    c.put()
    A.save(os.path.join(HERE, "medic_weapon-g4.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_weapon-g4_glow.png")); print("PAINTED")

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
    def lathe(rows, n, key="body", hi=S1, lo=S0, off=(0, 0), sq=(1, 1), grp=None):
        F = np.linspace(-pi, pi, n + 1)
        for (s0, r0), (s1, r1) in zip(rows, rows[1:]):
            c = (s0 + s1)/2 + ((2 if r1 > r0 else -2) if abs(s1 - s0) < .05 else 0)
            m.grid([[(off[0] + r*sin(f)*sq[0], off[1] - r*cos(f)*sq[1], s) for f in F] for s, r in ((s0, r0), (s1, r1))], [[uv(key, i/n, (hi - s)/(hi - lo)) for i in range(n + 1)] for s in (s0, s1)], HAND, (*off, c), grp)
    def ring(p, r, n, d):       # ring round the horn: p (forward, along), d its direction there; angle 0 / 360 below, 180 above
        d = nrm(d); up = np.array([-d[1], d[0]]); up = up if up[1] > 0 or (abs(up[1]) < .2 and up[0] < 0) else -up
        return [(r*sin(q), -(p[0] - up[0]*r*cos(q)), p[1] - up[1]*r*cos(q)) for q in np.linspace(0, 2*pi, n + 1)]
    P = np.array(HORN); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))])
    def at(l): return np.array([np.interp(l, L, P[:, k]) for k in range(3)])
    def dr(l): a, b = at(max(l - 1.6, 0)), at(min(l + 1.6, L[-1])); return (b - a)[:2] if l < L[-1] - .5 else MD
    def rings(rows, n, key, vs):
        R = [ring(p, r, n, d) for p, r, d in rows]; cen = [np.array([0, -p[0], p[1]]) for p, r, d in rows]; mid = [sum(cen)/len(cen)] if len(cen) < 6 else cen
        m.grid(R, [[uv(key, i/n, v) for i in range(n + 1)] for v in vs], HAND, lambda q: min(mid, key=lambda c: np.linalg.norm(c - np.array(q))))
    if low:
        lathe([(-13, .8), (-11.6, 2.5), (-8.5, 1.9), (17, 1.75), (24.6, 2.4)], 4); I = [0, 3, 5, 8]; rings([(P[i], P[i][2]*1.08, dr(L[i])) for i in I], 6, "horn", [L[i]/L[-1] for i in I])
    else:
        lathe([(-10.4, 1.5), (-9.6, 1.9), (-9.6, 2.4), (-7.0, 2.4), (-7.0, 1.82), (10.5, 1.82), (10.5, 1.65), (17.4, 1.75), (17.4, 2.55), (21.8, 2.55), (22.0, 2.1), (24.2, 2.75)], 8)
        for y in (-1.45, 1.45): lathe([(-9.4, 1.0), (-10.6, 1.65), (-11.9, 2.05), (-13, .5), (-13, .0)], 7, "bone", -9, -13.2, (0, y), (.95, .95))     # two knobs of the bone
        rings([(p, p[2], dr(l)) for p, l in zip(P, L)], 10, "horn", L/L[-1])
        for l, h, n, o in ((5.4, .8, 8, .4), (15.6, 1.7, 10, .5)):       # iron bands
            rows = [(at(l + k*h), at(l + k*h)[2] + e, dr(l)) for k, e in ((-1, -.2), (-.92, o), (.92, o), (1, -.2))]; rings(rows, n, "band", (0, .08, .92, 1))
    # iron mouth band and the ice standing out of it; same tilt as the mouth
    M = P[-1][:2]; q = lambda h: M + MD*h; n = 6 if low else 12
    rings([(q(-1.8), 5.9, MD), (q(1.4), 6.15, MD)] if low else [(q(-2.0), 5.2, MD), (q(-1.8), 5.95, MD), (q(1.5), 6.15, MD), (q(1.6), 5.2, MD)], n, "mouth", (1, 0) if low else (1, .94, .06, 0))
    T = 4.95; J = [0]*(n + 1) if low else [.25*(-1)**i for i in range(n)] + [.25]; side = [ring(q(1.3), 5.35, n, MD), ring(q(T), 5.5, n, MD)]; ax = np.array([0, -MD[0], MD[1]])
    side[1] = [tuple(np.array(p) + ax*j) for p, j in zip(side[1], J)]; cc = np.array([0, -q(3)[0], q(3)[1]]); low_ = tuple(cc - ax*30)
    m.grid(side, [[uv("ice", i/n, v) for i in range(n + 1)] for v in (1, 0)], HAND, tuple(cc))
    tu = lambda k: [uv("top", .5 + .5*k*sin(a), .5 + .5*k*cos(a)) for a in np.linspace(0, 2*pi, n + 1)]; cen = lambda h: [tuple(np.array([0, -q(h)[0], q(h)[1]]))]*(n + 1)
    if low: m.grid([side[1], cen(T - .3)], [tu(1), tu(0)], HAND, low_)
    else:
        inn = ring(q(T - .1), 4.3, n, MD); m.grid([side[1], inn], [[uv("rim", i/n, v) for i in range(n + 1)] for v in (0, 1)], HAND, low_); m.grid([inn, cen(T - 1.3)], [tu(.98), tu(0)], HAND, low_)
    # iron cross on both flat sides
    l = L[6] + 1.2; p = at(l); d = nrm(dr(l)); e = np.array([-d[1], d[0]])
    for s in (1, -1):
        x0 = p[2]; W = lambda a, b, h: (s*(math.sqrt(max(x0**2 - b*b, 1)) + h), -(p[0] + d[0]*a + e[0]*b), p[1] + d[1]*a + e[1]*b); a, k = .75, 2.35
        O = [(-a, k), (a, k), (a, a), (k, a), (k, -a), (a, -a), (a, -k), (-a, -k), (-a, -a), (-k, -a), (-k, a), (-a, a)]; cu = lambda x, y: uv("cross", .5 + x/5, .5 - y/5)
        if low: m.grid([[W(-1.9, 1.9, .5), W(1.9, 1.9, .5)], [W(-1.9, -1.9, .5), W(1.9, -1.9, .5)]], [[cu(-a, a), cu(a, a)], [cu(-a, -a), cu(a, -a)]], HAND, (0, -p[0], p[1])); continue
        for X, Y in (((-k, -a, a, k), (a, -a)), ((-a, a), (k, a)), ((-a, a), (-a, -k))): m.grid([[W(x, y, .55) for x in X] for y in Y], [[cu(x, y) for x in X] for y in Y], HAND, (0, -p[0], p[1]))
        O.append(O[0]); m.grid([[W(x, y, h) for x, y in O] for h in (.55, -.35)], [[cu(x*1.25, y*1.25) for x, y in O], [cu(x*1.25, y*1.25) for x, y in O]], HAND, lambda q_: (q_[0], -(p[0]), p[1]))
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_weapon_g1.fbx"))
LIMIT = {"weapon_g4": (900, 120)}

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
    mat = bpy.data.materials.new("M_medic_weapon_g4"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g4.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g4_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for piece, fn in {"weapon_g4": relic}.items():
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g4.blend"), compress=True); print("SAVED")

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
g_fbx = os.path.join(HERE, "../g4/medic_female_gloves_g4_hq.fbx")
g_tex = os.path.join(HERE, "../g4/medic_g4.png")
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

n = "medic_female_weapon_g4_hq"
out = [shot(540, 15.3, 62, n, -90), shot(300, 15.3, 59, n, 0), shot(540, 15.3, 62, n, 90), shot(500, 15.3, 62, n, -50, 28), shot(860, 33, 34, n, -65, 25),
       np.concatenate([shot(460, 2, 38, n, -90, 0, 540, True), shot(460, 16, 75, n, 0, 0, 360, True, True)], 0), shot(540, 15.3, 62, n + "_lod2", -90)]
if os.path.exists(os.path.join(HERE, "_v.png")): os.remove(os.path.join(HERE, "_v.png"))
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
