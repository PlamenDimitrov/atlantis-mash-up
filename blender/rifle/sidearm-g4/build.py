"""Frost Narwhal, grade 4 side arm of the Rifle hero: short iron tube with two bands and a wide mouth, twisted narwhal horn under it, curved
bone grip wrapped in leather, trigger lever, burning cord, ice blue rune on each side. blender -b --factory-startup --python build.py
Static mesh in metres, barrel +X, up +Z, origin and grip as blender/rifle/sidearm-g3 and revolver-water."""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

def hx(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
S, PAD = 4, 8

class Canvas:
    def __init__(c, w, h, bg):
        from PIL import Image
        c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
    def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in P]
    def mask(c, P):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=255); return m
    def put_mask(c, m, col, blur, glow):
        from PIL import Image, ImageFilter
        m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
        if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
    def fill(c, P, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, hx(col), blur, glow)
    def line(c, P, w, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P)
        d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*cos(t/18*pi), y + ry*sin(t/18*pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, IL); c.ell(x - r*.3, y - r*.35, r*.4, r*.4, ILL)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

LN = "#1d1410"
IR, ID, IL, ILL = "#565b61", "#373b41", "#838a92", "#c3cad0"
WO, WD, WL, WS = "#9a7248", "#5c3f25", "#bd9566", "#d8b585"
BO, BOD, BOL, BOE = "#d9caa4", "#a08c66", "#f6edd3", "#6d5a3e"
DL, DD, DLL = "#6a4430", "#33221a", "#936346"
RO, ROD, ROL = "#b28c57", "#6e5030", "#dcbb84"
IC1, IC2, IC3 = "#2a8fc4", "#55c4ee", "#f0fcff"

ISL = dict(tube=(8, 8, 260, 120), body=(8, 144, 300, 124), grip=(324, 8, 180, 240), horn=(8, 284, 240, 70), mouth=(264, 284, 96, 96), band=(376, 284, 40, 110),
           iron=(8, 370, 156, 40), wood=(180, 396, 156, 30), cord=(8, 426, 156, 24))
SPAN = dict(grip=(-.102, .008, -.131, .016), body=(-.058, .156, -.008, .086), mouth=(-.045, .045, -.045, .045))
def pos(isl, x, z): a, b, c, d = SPAN[isl]; return (x - a)/(b - a), (d - z)/(d - c)
def on(isl): w, h = ISL[isl][2:]; return lambda pts: [(u*w, v*h) for u, v in (pos(isl, *p) for p in pts)]
def tilt(cx, cz, deg):
    c, s = cos(math.radians(deg)), sin(math.radians(deg))
    return lambda a, b: (cx + a*c + b*s, cz - a*s + b*c)

GR = tilt(-.035, -.045, 24)
GRIP = [GR(a, b) for a, b in ((-.026, .060), (-.030, .030), (-.032, -.004), (-.030, -.034), (-.025, -.060), (.030, -.060), (.024, -.034), (.021, -.004), (.023, .030), (.028, .060))]
CAP = [GR(a, b) for a, b in ((-.029, -.053), (-.030, -.074), (-.024, -.0785), (.030, -.0785), (.036, -.074), (.034, -.053))]
RECV = [(-.050, .014), (-.038, -.004), (.042, -.006), (.058, .002), (.150, .002), (.154, .010), (.154, .034), (.052, .040), (.020, .080), (-.022, .082), (-.044, .062), (-.054, .038)]
ZT = .058        # height of the tube's middle

def inset(poly, d):
    p = [np.array(q, float) for q in poly]; n = len(p)
    s = 1 if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else -1
    out = []
    for i in range(n):
        e, f = p[i] - p[i-1], p[(i+1) % n] - p[i]; e, f = e/np.linalg.norm(e), f/np.linalg.norm(f)
        a, b = s*np.array((-e[1], e[0])), s*np.array((-f[1], f[0])); m = a + b
        out.append(tuple(p[i] + m*d/max(1 + a.dot(b), .5)))
    return out

def strip(c, w, h, base, dark, lite):
    c.rect(-8, -8, w + 8, h + 8, base); c.rect(-8, h*.62, w + 8, h + 8, dark, h*.07, .9); c.rect(-8, h*.14, w + 8, h*.34, lite, h*.05, .9)

def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(IR)); GL = Image.new("L", (512, 512)); rng = np.random.default_rng(5)
    def new(name, bg): w, h = ISL[name][2:]; return Canvas(w, h, bg), w, h
    # ---- iron tube: x along, y the angle from the top (0) to the bottom (h), both sides alike
    c, w, h = new("tube", IR); c.rect(-8, -8, w + 8, h*.26, IL, 7, .9); c.rect(-8, h*.12, w + 8, h*.19, ILL, 4, .6); c.rect(-8, h*.55, w + 8, h + 8, ID, 14, .95)
    for i in range(24): x, y = rng.uniform(0, w), rng.uniform(h*.1, h*.85); c.ell(x, y, rng.uniform(2, 5), rng.uniform(1, 3), (ID, IL)[i % 2], 2, .5)
    for x, y in ((70, 30), (110, 62), (150, 26), (185, 55), (60, 70), (220, 40)): c.line([(x, y), (x + 9, y + 11)], 1.4, ILL, .2, .8); c.line([(x + 2, y), (x + 11, y + 11)], .9, LN, .2, .5)
    for x in (.905, .02): c.line([(w*x, -8), (w*x, h + 8)], 2.6, LN)
    c.put(A, GL, ISL["tube"])
    # ---- wood frame with the rune
    c, w, h = new("body", WO); P = on("body"); X = lambda x, z: P([(x, z)])[0]
    c.rect(-8, -8, w + 8, h*.3, WL, 8, .8); c.rect(-8, h*.82, w + 8, h + 8, WD, 6, .85); c.rect(120, h*.5, w + 8, h*.68, WL, 5, .8)
    for i in range(16):
        y = 6 + i*7.4; x0 = rng.uniform(-10, 160); L = rng.uniform(60, 150); q = [(x0 + L*t, y + 2.2*sin(t*5 + i)) for t in np.linspace(0, 1, 12)]; c.line(q, 1.3, WD, .3, .7); c.line([(a, b + 1.6) for a, b in q], .9, WS, .3, .5)
    for s_ in (1, -1):         # carved band on the fore-end
        q = [(x, h*.72 + s_*7*sin((x - 165)/14*pi/2)) for x in np.linspace(165, 249, 60)]; c.line([(a + .6, b + 1) for a, b in q], 2.2, WS, .3, .7); c.line(q, 2, WD)
    for x, z in ((-.046, .022), (.030, .004)): c.rivet(*X(x, z), 4.2)
    cx, cz, k = -.024, .035, .0122          # rune: diamond with two legs
    for q in ([(-1, .55), (0, 1.55), (1, .55), (-1, -1.1)], [(1, -1.1), (-1, .55)]):
        q = P([(cx + a*k*.8, cz + b*k) for a, b in q]); c.line(q, 9, IC1, 3.2, .7); c.line(q, 4.6, IC2, .5, 1, 200); c.line(q, 2.2, IC3, .3, 1, 255)
    c.put(A, GL, ISL["body"])
    # ---- grip: bone, leather wound crosswise, iron cap
    c, w, h = new("grip", BO); P = on("grip"); mid = lambda b: float(np.interp(b, (-.06, -.034, -.004, .03, .06), (.002, -.003, -.0055, -.003, .001)))
    c.line(P([GR(mid(b) - .010, b) for b in (.07, .03, 0, -.03, -.07)]), 22, BOL, 7, .9); c.line(P([GR(mid(b) + .022, b) for b in (.07, .03, 0, -.03, -.07)]), 16, BOD, 6, .85); c.line(P([GR(mid(b) - .030, b) for b in (.07, .03, 0, -.03, -.07)]), 9, BOD, 4, .8)
    for a in (-.016, -.004, .008): c.line(P([GR(a, .06), GR(a - .004, .03), GR(a - .002, -.05)]), 1.5, BOE, .3, .6)
    for i, (b0, b1) in enumerate(((.030, .018), (-.002, .012), (.004, -.010), (-.028, -.016), (-.022, -.038))):
        q = P([GR(-.045, b0), GR(.040, b1)]); c.line(q, 17, LN, .6, .9); c.line(q, 14, DL); c.line([(x, y - 3.5) for x, y in q], 3, DLL, .8, .9); c.line([(x, y + 5) for x, y in q], 2.4, DD, .8, .9)
    q = P([GR(-.06, -.052), GR(.06, -.052), GR(.06, -.095), GR(-.06, -.095)]); c.fill(q, IR)
    for b, k, col in ((-.0525, 3, LN), (-.057, 7, IL), (-.075, 10, ID)): c.line(P([GR(-.06, b), GR(.06, b)]), k, col, 1.2)
    c.rivet(*P([GR(.002, -.065)])[0], 4); c.put(A, GL, ISL["grip"])
    # ---- horn: x along to the tip, y round it; twisted grooves
    c, w, h = new("horn", BO)
    for i in range(-3, 10):
        x = i*w/8.5; sl = w/8.5; q = lambda d: [(x + d, -8), (x + d + sl*(h + 16)/h, h + 8)]
        c.line(q(9), 9, BOL, 2.5, .95); c.line(q(-3), 7, BOD, 2, .9); c.line(q(0), 2.4, BOE, .6, .9)
    c.put(A, GL, ISL["horn"])
    # ---- muzzle: wide iron ring round a dark bore
    c, w, h = new("mouth", IR); c.ell(w/2, h/2, w*.47, h*.47, IL); c.ell(w/2, h*.54, w*.44, h*.42, IR, 3); c.ell(w/2, h/2, w*.35, h*.35, LN); c.ell(w/2, h/2, w*.32, h*.32, "#0c0d10"); c.ell(w/2, h*.7, w*.2, h*.07, ID, 3, .8); c.put(A, GL, ISL["mouth"])
    c, w, h = new("band", IR); c.rect(-8, -8, w + 8, h*.3, IL, 5, .85); c.rect(-8, h*.6, w + 8, h + 8, ID, 8, .9); [c.line([(x, -8), (x, h + 8)], 5, LN) for x in (0, w)]; [c.rivet(w/2, h*y, 5) for y in (.22, .52, .82)]; c.put(A, GL, ISL["band"])
    for name, col in (("iron", (IR, ID, IL)), ("wood", (WO, WD, WL))): c, w, h = new(name, col[0]); strip(c, w, h, *col); c.put(A, GL, ISL[name])
    c, w, h = new("cord", RO)
    for i in range(-1, 14): x = i*w/13; c.line([(x, -4), (x + 10, h + 4)], 2, ROD, .3); c.line([(x + 5, -4), (x + 15, h + 4)], 2.6, ROL, .5, .85)
    c.rect(w*.74, -8, w*.84, h + 8, LN, 2, .8); c.rect(w*.84, -8, w + 8, h + 8, IC2, 1.5, 1, 220); c.rect(w*.9, -8, w + 8, h + 8, IC3, 1.5, 1, 255); c.put(A, GL, ISL["cord"])
    A.save(os.path.join(HERE, "rifle_sidearm-g4.png")); GL.convert("RGB").save(os.path.join(HERE, "rifle_sidearm-g4_glow.png")); print("PAINTED")

def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
W0 = lambda isl: (lambda i, t: uv(isl, .2 + .5*(i % 2), .15 + .7*t))

class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat, m.key = [], [], [], [], {}
    def id(m, p):
        k = tuple(round(float(x), 5) for x in p)
        if k not in m.key: m.key[k] = len(m.v); m.v.append(k)
        return m.key[k]
    def tri(m, P, U, flat, out=None):
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-7: return
        ids = [m.id(p) for p in P]
        if len(set(ids)) < 3: return
        if out is not None and n.dot(np.array(out, float)) < 0: ids, U = ids[::-1], U[::-1]
        m.f.append(ids); m.uv.append(list(U)); m.flat.append(flat)
    def quad(m, P, U, flat, out=None):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], flat, out)

def prism(m, poly, to3, lo, hi, cap_uv, wall_uv, caps=(True, True), flat=True):
    area = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if area < 0: poly = poly[::-1]
    T = lambda a, b, c: np.array(to3(a, b, c), float); axis = T(0, 0, 1) - T(0, 0, 0)
    tris = tessellate_polygon([[V((a, b, 0)) for a, b in poly]])
    for c, sign, on_ in ((hi, 1, caps[1]), (lo, -1, caps[0])):
        if on_:
            for t in tris: m.tri([T(*poly[i], c) for i in t], [cap_uv(*poly[i], c) for i in t], flat, sign*axis)
    for i, p in enumerate(poly):
        j = (i + 1) % len(poly); q = poly[j]; d = np.array(q, float) - np.array(p, float)
        out = T(d[1], -d[0], 0) - T(0, 0, 0)
        m.quad([T(*p, lo), T(*q, lo), T(*q, hi), T(*p, hi)], [wall_uv(i, 0), wall_uv(i + 1, 0), wall_uv(i + 1, 1), wall_uv(i, 1)], flat, out)

def slab(m, poly, half, isl, wall, cham=0, flat=True):
    U = lambda a, b, c=0: uv(isl, *pos(isl, a, b)) if isl in SPAN else uv(isl, (a*16) % 1, .15 + (b*9) % .6)
    T = lambda a, b, c: (a, c, b)
    if not cham: prism(m, poly, T, -half, half, U, wall, flat=flat); return
    I = inset(poly, cham); n = len(poly)
    prism(m, poly, T, -half + cham*1.3, half - cham*1.3, U, wall, (False, False), flat)
    for s in (1, -1):
        for t in tessellate_polygon([[V((a, b, 0)) for a, b in I]]): m.tri([T(*I[i], s*half) for i in t], [U(*I[i]) for i in t], flat, (0, s, 0))
        for i in range(n):
            j = (i + 1) % n
            m.quad([T(*poly[i], s*(half - cham*1.3)), T(*poly[j], s*(half - cham*1.3)), T(*I[j], s*half), T(*I[i], s*half)],
                   [U(*poly[i]), U(*poly[j]), U(*I[j]), U(*I[i])], flat, (0, s, 0))

def cyl_x(m, rings, n, zc, uvf, cap=None, flat=False):
    """Round body along +X: rings = [(x, radius)]; uvf(x, i/n from the top) -> uv; cap: (y, z) -> uv of the front face."""
    A = [2*pi*i/n for i in range(n + 1)]; R = [[np.array((x, r*sin(a), zc + r*cos(a))) for a in A] for x, r in rings]
    for j in range(len(R) - 1):
        dx, dr = rings[j+1][0] - rings[j][0], rings[j+1][1] - rings[j][1]
        for i in range(n): am = (A[i] + A[i+1])/2; m.quad([R[j][i], R[j][i+1], R[j+1][i+1], R[j+1][i]], [uvf(rings[j][0], i/n), uvf(rings[j][0], (i+1)/n), uvf(rings[j+1][0], (i+1)/n), uvf(rings[j+1][0], i/n)], flat, (-dr, dx*sin(am), dx*cos(am)))
    if cap:
        x = rings[-1][0]
        for i in range(n): P = [np.array((x, 0, zc)), R[-1][i], R[-1][i+1]]; m.tri(P, [cap(p[1], p[2] - zc) for p in P], True, (1, 0, 0))

def sweep(m, path, r, isl, n=4):
    """Bent rod in the middle plane (y = 0); path = [(x, z)], the island runs along it."""
    P = [np.array((x, 0, z), float) for x, z in path]; R = []; k = len(P)
    for j, p in enumerate(P):
        d = P[min(j+1, k-1)] - P[max(j-1, 0)]; d /= np.linalg.norm(d); w = np.cross(d, (0, 1, 0)); R.append([p + r*(np.array((0, 1, 0))*cos(2*pi*(i + .5)/n) + w*sin(2*pi*(i + .5)/n)) for i in range(n + 1)])
    for j in range(k - 1):
        for i in range(n): q = [R[j][i], R[j][i+1], R[j+1][i+1], R[j+1][i]]; m.quad(q, [uv(isl, (j + a)/(k - 1), b) for a, b in ((0, .15), (0, .75), (1, .75), (1, .15))], True, sum(q)/4 - (P[j] + P[j+1])/2)
    for e, o in ((0, P[0] - P[1]), (-1, P[-1] - P[-2])): [m.tri([R[e][0], R[e][i], R[e][i+1]], [uv(isl, .97 if e else .03, .4)]*3, True, o) for i in range(1, n - 1)]

if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(GRIP, GRIP[1:] + GRIP[:1])) < 0: GRIP = GRIP[::-1]
def model(lod):
    m = Mesh(); full = not lod; fold = lambda f: 2*min(f, 1 - f)
    TB = lambda x, f: uv("tube", x/.214, fold(f)); HO = lambda x, f: uv("horn", (x - .15)/.196, f); MO = lambda y, z: uv("mouth", *pos("mouth", y, z))
    if lod:
        slab(m, [GR(-.030, .062), GR(-.030, -.0785), GR(.034, -.0785), GR(.026, .062)], .022, "grip", lambda i, t: uv("grip", .45, .75))
        slab(m, [(-.052, .010), (.154, .000), (.154, .040), (-.030, .080)], .020, "body", W0("wood"))
        cyl_x(m, [(.0, .034), (.214, .038)], 6, ZT, TB, MO, True); cyl_x(m, [(.150, .015), (.346, 0)], 4, .019, HO, None, True); return m
    # grip with leather and iron cap, wood frame, tube
    slab(m, GRIP, .022, "grip", lambda i, t: uv("grip", *pos("grip", *GRIP[i % len(GRIP)])), .007, False); slab(m, CAP, .025, "grip", W0("iron")); slab(m, RECV, .020, "body", W0("wood"), .003)
    cyl_x(m, [(-.004, 0), (-.002, .024), (.008, .034), (.192, .034), (.194, .042), (.214, .043)], 10, ZT, TB, MO)
    for x in (.040, .138):          # iron bands round tube and wood
        BD = lambda q, f, x=x: uv("band", .5 + (q - x)/.022, fold(f)*.62); cyl_x(m, [(x - .009, .033), (x - .009, .0385), (x + .009, .0385), (x + .009, .033)], 10, ZT, BD, None, True)
        z0 = -.009 if x < .1 else -.002; m_ = .0225
        for s in (1, -1): m.quad([(x - .009, s*m_, .050), (x + .009, s*m_, .050), (x + .009, s*m_, z0), (x - .009, s*m_, z0)], [uv("band", u, v) for u, v in ((0, .55), (1, .55), (1, 1), (0, 1))], True, (0, s, 0)); [m.quad([(x + e*.009, s*m_, .050), (x + e*.009, s*.015, .050), (x + e*.009, s*.015, z0), (x + e*.009, s*m_, z0)], [uv("band", .03, v) for v in (.6, .6, 1, 1)], True, (e, 0, 0)) for e in (1, -1)]
        m.quad([(x - .009, m_, z0), (x + .009, m_, z0), (x + .009, -m_, z0), (x - .009, -m_, z0)], [uv("band", u, v) for u, v in ((0, .9), (1, .9), (1, 1), (0, 1))], True, (0, 0, -1))
    # narwhal horn in an iron ring under the tube
    cyl_x(m, [(.150, .0185), (.162, .0185), (.163, .014)], 6, .019, lambda x, f: uv("iron", (x - .15)*40, fold(f)*.8), None, True)
    cyl_x(m, [(.160, .0145), (.205, .0125), (.255, .0092), (.305, .005), (.346, 0)], 6, .019, HO)
    # hammer, trigger, lever, burning cord
    slab(m, [(-.024, .068), (-.046, .076), (-.058, .094), (-.050, .100), (-.040, .088), (-.018, .084)], .007, "iron", W0("iron"))
    slab(m, [(.016, -.002), (.028, -.002), (.026, -.022), (.030, -.038), (.022, -.036), (.016, -.020)], .005, "iron", W0("iron"))
    sweep(m, [(.050, .002), (.050, -.030), (.036, -.050), (.010, -.053), (-.008, -.040)], .0052, "iron", 3)
    sweep(m, [(.012, .088), (.012, .098)], .010, "iron", 4); sweep(m, [(.012, .096), (.010, .108), (.003, .117), (-.008, .121)], .0046, "cord", 3)
    return m

def build_all(project, stem, limits, model):
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_" + project); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, project + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
    obs = []
    for lod, name, mx in ((0, stem + "_hq", limits[0]), (2, stem + "_hq_lod2", limits[1])):
        M = model(lod); me = bpy.data.meshes.new(name); me.from_pydata(M.v, [], M.f); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob)
        P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(4), "to", P.max(0).round(4), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, project.split("_", 1)[1] + ".blend"), compress=True)
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    ROOT = os.path.join(HERE, "..", "..", "..")
    for f in ("blender/rifle/revolver-water/rifle_revolver_hq.fbx", "game/characters/rifle/gear/rifle_holster_hq_lod0.fbx"):
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, f))
        obs.append(next(o for o in set(bpy.data.objects) - old if o.type == "MESH"))
        k = bpy.data.materials.new("ghost"); k.use_nodes = True
        k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = ((.1, .45, 1, 1), (.8, .16, .05, 1))[len(obs) - 3]
        obs[-1].data.materials.clear(); obs[-1].data.materials.append(k)
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2))
    cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.1; N = 600; s.render.resolution_x = s.render.resolution_y = N; BG = np.array([112, 124, 132])/255
    def shot(az, el, show):
        for i, o in enumerate(obs): o.hide_render = i != show
        q, ee = math.radians(az), math.radians(el); d = V((cos(q)*cos(ee), sin(q)*cos(ee), sin(ee)))
        cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((cos(k)*cos(f), sin(k)*cos(f), sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); return A
    def view(az, el, layers):
        c = np.ones((N, N, 3))*BG
        for show, op in layers: A = shot(az, el, show); al = A[..., 3:]*op; c = A[..., :3]*al + c*(1 - al)
        return np.concatenate([c, np.ones((N, N, 1))], 2)
    over = ((0, 1), (3, .4), (2, .4))
    top = [view(*v) for v in ((90, 0, ((0, 1),)), (0, 0, ((0, 1),)), (-90, 0, ((0, 1),)), (-90, 0, over))]
    low = [view(*v) for v in ((-50, 25, ((0, 1),)), (-90, 89.9, ((0, 1),)), (-50, 25, ((1, 1),)), (-90, 89.9, over))]
    Sh = np.concatenate([np.concatenate(low, 1), np.concatenate(top, 1)], 0)
    im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("rifle_sidearm-g4", "rifle_sidearm_g4", (600, 70), model)
