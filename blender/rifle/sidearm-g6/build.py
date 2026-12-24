"""Deep Water Flare Pistol, grade 6 side arm of the Rifle hero: short flintlock with a wide brass funnel, teal light inside, curved wooden
grip with brass cap, rope knot at the front of the guard. blender -b --factory-startup --python build.py
Static mesh in metres, barrel +X, up +Z, origin and grip as blender/rifle/sidearm-g5 and revolver-water."""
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
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, G_); c.ell(x - r*.3, y - r*.35, r*.4, r*.4, GLL)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

LN = "#17161c"
W_, WD, WDD, WL, WLL = "#7d4c2d", "#55301b", "#331b10", "#a4693f", "#cb9260"       # ship's wood, as the rifle
G_, GD, GDD, GL_, GLL = "#bf8d3c", "#7e5523", "#472d13", "#efc668", "#fff3c8"      # old brass
T_, TD, TL, TLL = "#2ecfbb", "#0f827c", "#93f7e6", "#f0fffb"                       # teal light
RO, ROD, ROL = "#b8945c", "#6e4f2b", "#e6cb94"                                     # rope
ST, SD, SL = "#8f979c", "#5a6167", "#d5dcdf"                                       # steel
K_ = W_

ISL = dict(barrel=(8, 8, 300, 90), body=(8, 114, 250, 160), grip=(324, 8, 180, 240), mouth=(8, 290, 110, 110), lock=(134, 290, 120, 70), gold=(270, 290, 120, 36),
           lac=(270, 342, 120, 24), cord=(270, 382, 124, 24), steel=(134, 376, 60, 30))
SPAN = dict(grip=(-.102, .008, -.131, .016), body=(-.058, .166, -.012, .090), mouth=(-.050, .050, -.050, .050), lock=(-.036, .046, .012, .064))
def pos(isl, x, z): a, b, c, d = SPAN[isl]; return (x - a)/(b - a), (d - z)/(d - c)
def on(isl): w, h = ISL[isl][2:]; return lambda pts: [(u*w, v*h) for u, v in (pos(isl, *p) for p in pts)]
def tilt(cx, cz, deg):
    c, s = cos(math.radians(deg)), sin(math.radians(deg))
    return lambda a, b: (cx + a*c + b*s, cz - a*s + b*c)

GR = tilt(-.035, -.045, 24)
GRIP = [GR(a, b) for a, b in ((-.026, .060), (-.030, .030), (-.032, -.004), (-.030, -.034), (-.025, -.060), (.030, -.060), (.024, -.034), (.021, -.004), (.023, .030), (.028, .060))]
CAP = [GR(a, b) for a, b in ((-.029, -.053), (-.030, -.074), (-.024, -.0785), (.030, -.0785), (.036, -.074), (.034, -.053))]
RECV = [(-.050, .014), (-.038, -.004), (.042, -.006), (.100, .010), (.158, .020), (.164, .034), (.160, .052), (.014, .054), (.004, .086), (-.024, .082), (-.046, .062), (-.054, .038)]
BZ, X0, X1 = .0625, 0, .312          # height of the barrel's middle, its start and the muzzle
BR = [(X0, .0202), (.200, .0205), (.2005, .0265), (.217, .0265), (.2175, .0215), (.262, .0275), (.295, .0410), (X1, .0500)]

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
    A = Image.new("RGB", (512, 512), hx(K_)); GL = Image.new("L", (512, 512)); rng = np.random.default_rng(5)
    def new(name, bg): w, h = ISL[name][2:]; return Canvas(w, h, bg), w, h
    # ---- brass barrel: x along, y the angle from the top (0) to the bottom (h)
    c, w, h = new("barrel", G_); X = lambda x: (x - X0)/(X1 - X0)*w
    c.rect(-8, -8, w + 8, h*.2, GL_, 4, .9); c.rect(-8, h*.24, w + 8, h*.36, GLL, 4, .95); c.rect(-8, h*.60, w + 8, h*.84, GD, 7, .95); c.rect(-8, h*.86, w + 8, h + 8, GDD, 5, .85)
    c.rect(X(.262), h*.1, X(.306), h*.30, GLL, 5, .6); c.rect(X(.222), -8, X(.236), h + 8, GDD, 5, .5)
    for a, b in ((.092, .1065), (.2002, .2173)): c.rect(X(a), h*.18, X(b), h*.38, GLL, 2, .9); [c.line([(X(t), -8), (X(t), h + 8)], 2, LN) for t in (a, b)]
    c.line([(X(.297), -8), (X(.297), h + 8)], 2, LN); c.rect(X(.299), -8, w + 8, h*.5, GLL, 1.5, .8); c.line([(X(.012), -8), (X(.012), h + 8)], 1.8, GDD, .2); c.put(A, GL, ISL["barrel"])
    def grain(c, w, h, n, sl=0):
        for i in range(n): x, y, L = rng.uniform(-10, w), rng.uniform(0, h), rng.uniform(18, 60); c.line([(x, y), (x + L/2, y + sl*L/2 + rng.uniform(-1.2, 1.2)), (x + L, y + sl*L)], rng.uniform(.9, 1.8), (WD, WL, WD, WDD)[i % 4], .4, .6)
    # ---- wooden body with a brass side plate
    c, w, h = new("body", W_); P = on("body"); c.rect(-8, -8, w + 8, h*.34, WL, 9, .8); c.rect(-8, h*.72, w + 8, h + 8, WD, 8, .95); grain(c, w, h, 34, -.05)
    c.line(P([(-.046, .046), (-.036, .066), (-.018, .078)]), 5, WLL, 2.4, .8); c.line(P([(.03, .047), (.150, .045)]), 3.4, WLL, 1.6, .8); c.line(P([(-.03, .004), (.045, .002), (.10, .016), (.155, .026)]), 2, WDD, .6, .7)
    Q = [(-.024, .033), (-.016, .026), (.038, .024), (.047, .034), (.038, .046), (-.018, .046)]; c.line(P(Q + Q[:1]), 4, LN); c.fill(P(Q), G_); c.fill(P([(-.017, .0445), (.037, .0445), (.042, .038), (-.020, .038)]), GLL, 2.4, .85); c.fill(P([(-.016, .029), (.040, .028), (.038, .0245), (-.014, .0265)]), GD, 2, .9)
    for x, z in ((-.013, .035), (.034, .034)): c.rivet(*P([(x, z)])[0], 3)
    c.put(A, GL, ISL["body"])
    # ---- grip: wood with grooves, barnacles, brass cap
    c, w, h = new("grip", W_); P = on("grip"); B5 = (.07, .03, 0, -.03, -.07)
    c.line(P([GR(.024, b) for b in B5]), 22, WD, 7, .95); c.line(P([GR(-.030, b) for b in B5]), 11, WD, 4, .8); c.line(P([GR(-.010, b) for b in B5]), 22, WL, 6, .95); c.line(P([GR(-.013, b) for b in (.05, .03, 0, -.03)]), 6, WLL, 2.4, .85)
    for k in range(18): a, b, L = rng.uniform(-.028, .026), rng.uniform(-.045, .05), rng.uniform(.012, .035); c.line(P([GR(a, b), GR(a + rng.uniform(-.002, .002), b - L)]), rng.uniform(1, 1.9), (WD, WL, WDD)[k % 3], .4, .65)
    for a, b, r in ((-.004, .024, 5.4), (.006, .012, 4), (-.008, .008, 3.4)): x, y = P([GR(a, b)])[0]; c.ell(x, y, r*1.3, r*1.3, LN); c.ell(x, y, r, r, "#a59c90"); c.ell(x - r*.2, y - r*.25, r*.6, r*.55, "#dcd5c9", .3); c.ell(x, y, r*.36, r*.36, "#5c534b")
    c.fill(P([GR(-.06, -.052), GR(.06, -.052), GR(.06, -.095), GR(-.06, -.095)]), G_)
    for b, k, col in ((-.0525, 3, LN), (-.059, 6, GLL), (-.075, 11, GD)): c.line(P([GR(-.06, b), GR(.06, b)]), k, col, 1.2 if k > 3 else 0)
    c.rivet(*P([GR(.002, -.066)])[0], 4); c.put(A, GL, ISL["grip"])
    # ---- inside of the funnel: brass edge, teal light
    c, w, h = new("mouth", G_); c.ell(w/2, h/2, w*.47, h*.47, GLL, 2, .7); c.ell(w/2, h/2, w*.42, h*.42, GD, 3); c.ell(w/2, h/2, w*.36, h*.36, GDD, 2.5); c.ell(w/2, h/2, w*.325, h*.325, TD, 1, 1, 255); c.ell(w/2, h/2, w*.28, h*.28, T_, 2, 1, 255); c.ell(w/2, h/2, w*.19, h*.19, TL, 4, 1, 255); c.ell(w*.48, h*.47, w*.09, h*.09, TLL, 3, 1, 255); c.put(A, GL, ISL["mouth"])
    c, w, h = new("lock", G_); P = on("lock"); c.rect(-8, -8, w + 8, h*.3, GL_, 5, .9); c.rect(-8, h*.32, w + 8, h*.42, GLL, 2, .9); c.rect(-8, h*.72, w + 8, h + 8, GD, 6, .9)
    c.line(P([(-.026, .027), (.004, .024), (.038, .027)]), 1.8, GDD, .3); [c.rivet(*P([(x, .038)])[0], 3.4) for x in (.012, .032)]; c.put(A, GL, ISL["lock"])
    for name, col in (("gold", (G_, GD, GL_)), ("lac", (W_, WD, WL)), ("steel", (ST, SD, SL))): c, w, h = new(name, col[0]); strip(c, w, h, *col); c.put(A, GL, ISL[name])
    c, w, h = new("cord", RO)
    for i in range(-2, 15): x = i*w/13; c.line([(x, -4), (x + 9, h + 4)], 2, ROD, .3); c.line([(x + 4, -4), (x + 13, h + 4)], 2, ROL, .4, .9)
    c.put(A, GL, ISL["cord"])
    A.save(os.path.join(HERE, "rifle_sidearm-g6.png")); GL.convert("RGB").save(os.path.join(HERE, "rifle_sidearm-g6_glow.png")); print("PAINTED")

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

def cyl_x(m, rings, n, zc, uvf, cap=None, flat=False, yc=0, turn=0):
    """Round body along +X: rings = [(x, radius)]; uvf(x, i/n from the top) -> uv; cap: (y, z) -> uv of the front face."""
    A = [2*pi*(i + turn)/n for i in range(n + 1)]; R = [[np.array((x, yc + r*sin(a), zc + r*cos(a))) for a in A] for x, r in rings]
    for j in range(len(R) - 1):
        dx, dr = rings[j+1][0] - rings[j][0], rings[j+1][1] - rings[j][1]
        for i in range(n): am = (A[i] + A[i+1])/2; m.quad([R[j][i], R[j][i+1], R[j+1][i+1], R[j+1][i]], [uvf(rings[j][0], i/n), uvf(rings[j][0], (i+1)/n), uvf(rings[j+1][0], (i+1)/n), uvf(rings[j+1][0], i/n)], flat, (-dr, dx*sin(am), dx*cos(am)))
    if cap:
        x = rings[-1][0]
        for i in range(n): P = [np.array((x, yc, zc)), R[-1][i], R[-1][i+1]]; m.tri(P, [cap(p[1] - yc, p[2] - zc) for p in P], True, (1, 0, 0))

def sweep(m, path, r, isl, n=4, y=0):
    """Bent rod in the middle plane (y = 0); path = [(x, z)], the island runs along it."""
    P = [np.array((x, y, z), float) for x, z in path]; R = []; k = len(P)
    for j, p in enumerate(P):
        d = P[min(j+1, k-1)] - P[max(j-1, 0)]; d /= np.linalg.norm(d); w = np.cross(d, (0, 1, 0)); R.append([p + r*(np.array((0, 1, 0))*cos(2*pi*(i + .5)/n) + w*sin(2*pi*(i + .5)/n)) for i in range(n + 1)])
    for j in range(k - 1):
        for i in range(n): q = [R[j][i], R[j][i+1], R[j+1][i+1], R[j+1][i]]; m.quad(q, [uv(isl, (j + a)/(k - 1), b) for a, b in ((0, .15), (0, .75), (1, .75), (1, .15))], True, sum(q)/4 - (P[j] + P[j+1])/2)
    for e, o in ((0, P[0] - P[1]), (-1, P[-1] - P[-2])): [m.tri([R[e][0], R[e][i], R[e][i+1]], [uv(isl, .97 if e else .03, .4)]*3, True, o) for i in range(1, n - 1)]

if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(GRIP, GRIP[1:] + GRIP[:1])) < 0: GRIP = GRIP[::-1]
def model(lod):
    m = Mesh(); full = not lod; fold = lambda f: 2*min(f % 1, 1 - f % 1)
    TB = lambda x, f: uv("barrel", (x - X0)/(X1 - X0), fold(f)); MO = lambda y, z: uv("mouth", *pos("mouth", y, z))
    if lod:
        slab(m, [GR(-.030, .062), GR(-.030, -.0785), GR(.034, -.0785), GR(.026, .062)], .022, "grip", W0("lac"))
        slab(m, [(-.052, .010), (.156, .020), (.160, .052), (-.024, .082)], .0205, "body", W0("lac"))
        cyl_x(m, [(X0, .0245), (.235, .0240), (X1, .053)], 6, BZ, TB, MO, True)
        for P_, k in (([(-.022, .0215, .036), (-.004, .0215, .036), (.010, .0215, .092), (-.012, .0215, .096)], "gold"), ([(.034, .0215, .050), (.050, .0215, .050), (.050, .0215, .098), (.040, .0215, .098)], "steel")):
            for y in (1, -1): m.quad(P_, [uv(k, .5, .3)]*4, True, (0, y, 0))
        return m
    slab(m, GRIP, .022, "grip", lambda i, t: uv("grip", *pos("grip", *GRIP[i % len(GRIP)])), .007, False); slab(m, CAP, .025, "grip", W0("gold")); slab(m, RECV, .0205, "body", W0("lac"), .003)
    cyl_x(m, BR, 10, BZ, TB); A_ = [2*pi*i/10 for i in range(11)]; IN = [(X1, .0500), (.3125, .0435), (.292, .0300), (.284, 0)]          # the funnel is a closed bowl
    for (x0, r0), (x1, r1) in zip(IN, IN[1:]):
        for a, b in zip(A_, A_[1:]): q = lambda x, r, t: np.array((x, r*sin(t), BZ + r*cos(t))); P_ = [q(x0, r0, a), q(x0, r0, b), q(x1, r1, b), q(x1, r1, a)]; am = (a + b)/2; m.quad(P_, [MO(p[1], p[2] - BZ) for p in P_], False, (1, -.3*sin(am), -.3*cos(am)))
    # flintlock on the left side: plate, cock with flint, pan, steel
    L_ = [(-.030, .024), (.046, .020), (.052, .036), (.042, .050), (-.024, .050)]; prism(m, L_, lambda a, b, c: (a, c, b), .0205, .0265, lambda a, b, c: uv("lock", *pos("lock", min(a, .045), b)), W0("gold"), (False, True))
    sweep(m, [(-.010, .032), (-.024, .058), (-.016, .084), (.004, .097)], .0062, "gold", 4, .0305); sweep(m, [(-.006, .093), (-.012, .112)], .0055, "gold", 4, .0305)
    F_ = [(.000, .090), (.022, .087), (.022, .094), (.002, .104)]; prism(m, F_, lambda a, b, c: (a, c, b), .0255, .0355, lambda a, b, c: uv("steel", .5, .3), W0("steel"))
    prism(m, [(.026, .048), (.056, .048), (.056, .058), (.026, .058)], lambda a, b, c: (a, c, b), .0205, .0375, lambda a, b, c: uv("gold", .5, .4), W0("gold"), (False, True)); prism(m, [(.034, .057), (.052, .057), (.048, .072), (.058, .108), (.048, .108), (.040, .076)], lambda a, b, c: (a, c, b), .0250, .0360, lambda a, b, c: uv("steel", .5, .2 + 5*(b - .057)), W0("steel"))
    # trigger, guard, rope knot
    slab(m, [(.016, -.002), (.028, -.002), (.026, -.022), (.030, -.038), (.022, -.036), (.016, -.020)], .005, "gold", W0("gold"))
    sweep(m, [(.056, .002), (.054, -.030), (.038, -.050), (.010, -.053), (-.008, -.040)], .0052, "gold", 3)
    prism(m, [(.0555 + .0125*cos(q), -.014 + .0115*sin(q)) for q in np.linspace(0, 2*pi, 7)[:-1]], lambda a, b, c: (a, c, b), -.011, .011, lambda a, b, c: uv("cord", .3 + (a - .0555)*12, .5 + (b + .014)*40), W0("cord"))         # one knot round the front of the guard, clear of the fingers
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
build_all("rifle_sidearm-g6", "rifle_sidearm_g6", (600, 70), model)
