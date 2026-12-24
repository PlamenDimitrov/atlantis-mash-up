"""Shogun Firecracker, grade 5 side arm of the Rifle hero: three bamboo tubes tied with red cord, gold muzzle rings, curved black lacquer
grip with gold cap, small brass matchlock on the left side. blender -b --factory-startup --python build.py
Static mesh in metres, barrel +X, up +Z, origin and grip as blender/rifle/sidearm-g4 and revolver-water."""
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

LN = "#1c1210"
R_, RD, RDD, RL, RLL = "#cb3328", "#94201c", "#561110", "#ec6048", "#ffc2a6"       # red, as the armor
K_, KD, KL, KLL = "#3a3634", "#262322", "#625c57", "#a8a29a"                       # black lacquer
G_, GD, GDD, GL_, GLL = "#dca63a", "#9a6a22", "#5a3a12", "#fbd878", "#fff6cf"      # gold
BA, BAD, BAL, BAS = "#c9a45e", "#8a6530", "#ecd498", "#a88445"                     # bamboo

ISL = dict(bamboo=(8, 8, 300, 90), body=(8, 114, 250, 160), grip=(324, 8, 180, 240), mouth=(8, 290, 84, 84), lock=(108, 290, 120, 70), gold=(244, 290, 120, 36),
           lac=(244, 342, 120, 24), cord=(380, 264, 124, 24), breech=(380, 304, 110, 110), match=(244, 382, 120, 20))
SPAN = dict(grip=(-.102, .008, -.131, .016), body=(-.058, .116, -.010, .102), mouth=(-.024, .024, -.024, .024), lock=(-.036, .046, .012, .064), breech=(-.05, .05, .012, .112))
def pos(isl, x, z): a, b, c, d = SPAN[isl]; return (x - a)/(b - a), (d - z)/(d - c)
def on(isl): w, h = ISL[isl][2:]; return lambda pts: [(u*w, v*h) for u, v in (pos(isl, *p) for p in pts)]
def tilt(cx, cz, deg):
    c, s = cos(math.radians(deg)), sin(math.radians(deg))
    return lambda a, b: (cx + a*c + b*s, cz - a*s + b*c)

GR = tilt(-.035, -.045, 24)
GRIP = [GR(a, b) for a, b in ((-.026, .060), (-.030, .030), (-.032, -.004), (-.030, -.034), (-.025, -.060), (.030, -.060), (.024, -.034), (.021, -.004), (.023, .030), (.028, .060))]
CAP = [GR(a, b) for a, b in ((-.029, -.053), (-.030, -.074), (-.024, -.0785), (.030, -.0785), (.036, -.074), (.034, -.053))]
RECV = [(-.050, .014), (-.038, -.004), (.042, -.006), (.106, .008), (.112, .016), (.110, .030), (.050, .036), (.046, .096), (.016, .099), (-.024, .086), (-.046, .062), (-.054, .038)]
RT = .0195; TUBES = [(0, .0835), (RT, .0497), (-RT, .0497)]; X0, X1 = .046, .312          # the three tubes: middle (y, z), start, muzzle
def hull(r):       # outline round the three tubes, 9 points (y, z)
    return [(c[0] + r*1.1*cos(math.radians(a)), c[1] + r*1.1*sin(math.radians(a))) for c, A in ((TUBES[1], (270, 330, 30)), (TUBES[0], (30, 90, 150)), (TUBES[2], (150, 210, 270))) for a in A]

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
    # ---- bamboo: x along, y the angle from the top (0) to the bottom (h)
    c, w, h = new("bamboo", BA); c.rect(-8, h*.1, w + 8, h*.32, BAL, 6, .95); c.rect(-8, h*.62, w + 8, h + 8, BAD, 10, .9)
    for i in range(34): x, y = rng.uniform(-10, w), rng.uniform(4, h - 4); c.line([(x, y), (x + rng.uniform(14, 50), y)], 1.2, (BAS, BAL, BAD)[i % 3], .3, .6)
    for x in (.24, .50, .76): x *= w; c.rect(x - 7, -8, x - 2, h + 8, BAD, 1.4, .7); c.rect(x + 1.5, -8, x + 5, h + 8, BAL, .8, .95); c.line([(x, -8), (x, h + 8)], 2.2, "#5a3d18", .2)
    c.rect(w - 14, -8, w + 8, h + 8, LN, 4, .55); c.rect(-8, -8, 10, h + 8, LN, 5, .6); c.put(A, GL, ISL["bamboo"])
    # ---- black lacquer frame with a gold edge line and a blossom
    c, w, h = new("body", K_); P = on("body"); X = lambda x, z: P([(x, z)])[0]
    c.rect(-8, -8, w + 8, h*.3, KL, 9, .8); c.line(P([(-.05, .04), (-.040, .064), (-.02, .082), (.02, .094)]), 7, KL, 3, .9); c.line(P([(-.046, .044), (-.036, .064), (-.018, .079)]), 2.4, KLL, 1, .9); c.rect(-8, h*.84, w + 8, h + 8, KD, 5, .9); c.rect(120, h*.64, w + 8, h*.71, KL, 3, .9)
    for x, z, r in ((.062, .018, 11), (.086, .020, 8)):
        x, y = X(x, z)
        for q in range(5): a = q*2*pi/5 - pi/2; c.ell(x + r*.56*cos(a), y + r*.56*sin(a), r*.46, r*.46, RL)
        c.ell(x, y, r*.24, r*.24, GL_)
    c.line(P([(.069, .013), (.076, .012), (.082, .016)]), 1.6, G_, .2); c.line(P([(.044, .100), (.044, .036), (.054, .030), (.116, .026)]), 4.4, LN); c.line(P([(.044, .100), (.044, .036), (.054, .030), (.116, .026)]), 2.6, G_); c.put(A, GL, ISL["body"])
    # ---- grip: black lacquer, red cord, gold cap
    c, w, h = new("grip", K_); P = on("grip"); B5 = (.07, .03, 0, -.03, -.07)
    c.line(P([GR(.024, b) for b in B5]), 20, KD, 7, .9); c.line(P([GR(-.030, b) for b in B5]), 10, KD, 4, .7); c.line(P([GR(-.010, b) for b in B5]), 20, KL, 6, .95); c.line(P([GR(-.012, b) for b in (.05, .03, 0, -.03)]), 4.5, KLL, 1.8, .9)
    def turn(b0, b1):
        q = P([GR(-.045, b0), GR(.040, b1)]); a, b = np.array(q[0]), np.array(q[1]); d = (b - a)/np.linalg.norm(b - a); n = np.array((-d[1], d[0])); c.line(q, 9.5, LN); c.line(q, 7, R_)
        for s in np.arange(0, np.linalg.norm(b - a), 6): m = a + d*s; c.line([tuple(m - n*3 - d*1.5), tuple(m + n*3 + d*1.5)], 1.2, RDD, .2); c.line([tuple(m - n*1.6 + d*2.4), tuple(m + n*.6 + d*3.2)], 1.4, RL, .3)
    for b in (.0205, .0135): turn(b, b)
    for b0, b1 in ((-.018, -.036), (-.036, -.018), (-.042, -.042), (-.0485, -.0485), (-.012, -.012)): turn(b0, b1)
    c.fill(P([GR(-.06, -.052), GR(.06, -.052), GR(.06, -.095), GR(-.06, -.095)]), G_)
    for b, k, col in ((-.0525, 3, LN), (-.058, 6, GLL), (-.075, 11, GD)): c.line(P([GR(-.06, b), GR(.06, b)]), k, col, 1.2)
    c.rivet(*P([GR(.002, -.066)])[0], 4); c.put(A, GL, ISL["grip"])
    # ---- muzzle: gold ring round a dark bore
    c, w, h = new("mouth", G_); c.ell(w/2, h/2, w*.48, h*.48, G_); c.ell(w/2, h*.38, w*.40, h*.30, GL_, 3, .8); c.ell(w/2, h/2, w*.345, h*.345, GDD); c.ell(w/2, h/2, w*.315, h*.315, "#120c0a"); c.ell(w/2, h*.7, w*.19, h*.07, "#4a321c", 3, .9); c.put(A, GL, ISL["mouth"])
    c, w, h = new("lock", G_); P = on("lock"); c.rect(-8, -8, w + 8, h*.3, GL_, 5, .9); c.rect(-8, h*.72, w + 8, h + 8, GD, 6, .9); X = lambda x, z: P([(x, z)])[0]
    for x, z, r, s in ((.006, .040, 9, 1), (.022, .040, 7, -1)): x, y = X(x, z); c.line([(x + s*r*(1 - q/9)*cos(q), y - r*(1 - q/9)*sin(q)) for q in np.linspace(0, 6.5, 24)], 2, GDD, .3)
    c.line(P([(-.026, .026), (.004, .022), (.038, .027)]), 1.8, GDD, .3); c.put(A, GL, ISL["lock"])
    c, w, h = new("breech", G_); c.rect(-8, -8, w + 8, h*.4, GL_, 8, .8); c.rect(-8, h*.7, w + 8, h + 8, GD, 8, .9); c.put(A, GL, ISL["breech"])
    for name, col in (("gold", (G_, GD, GL_)), ("lac", (K_, KD, KL))): c, w, h = new(name, col[0]); strip(c, w, h, *col); c.put(A, GL, ISL[name])
    c, w, h = new("cord", R_); c.rect(-8, h*.74, w + 8, h + 8, RD, 2, .9)       # three strands side by side, twisted
    for k in range(3):
        y0, y1 = h*k/3, h*(k + 1)/3; c.line([(-8, y0), (w + 8, y0)], 1.6, RDD, .2)
        for i in range(-1, 18): x = i*w/17; c.line([(x, y0 + 1), (x + 4, y1 - 1)], 1.3, RDD, .2, .9); c.line([(x + 3, y0 + 2), (x + 6, y1 - 2)], 1.4, RL, .3, .85)
    c.put(A, GL, ISL["cord"])
    c, w, h = new("match", R_); [c.line([(i*w/9, -4), (i*w/9 + 8, h + 4)], 2.2, RDD, .3) for i in range(-1, 7)]; c.rect(w*.6, -8, w*.72, h + 8, LN, 2, .9); c.rect(w*.72, -8, w + 8, h + 8, "#ff9a24", 2, 1, 200); c.rect(w*.84, -8, w + 8, h + 8, "#fff0b8", 2, 1, 255); c.put(A, GL, ISL["match"])
    A.save(os.path.join(HERE, "rifle_sidearm-g5.png")); GL.convert("RGB").save(os.path.join(HERE, "rifle_sidearm-g5_glow.png")); print("PAINTED")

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
def loop(m, x0, lean, w):          # red cord round the three tubes, a low ridge; lean: slanted turns
    p, q = hull(RT + .0002), hull(RT + .0042); n = len(p); X = lambda z: x0 + lean*(z - .062)
    for i in range(n):
        j = (i + 1) % n; o = (0, (p[i][0] + p[j][0])/2, (p[i][1] + p[j][1])/2 - .062)
        for s, v in ((-1, .0), (1, 1.0)):
            m.quad([(X(p[i][1]) + s*w, *p[i]), (X(p[j][1]) + s*w, *p[j]), (X(q[j][1]), *q[j]), (X(q[i][1]), *q[i])], [uv("cord", 0, v), uv("cord", .9, v), uv("cord", .9, .5), uv("cord", 0, .5)], False, np.array(o) + (s*.004, 0, 0))
def model(lod):
    m = Mesh(); full = not lod; fold = lambda f: 2*min(f % 1, 1 - f % 1)
    TB = lambda x, f: uv("bamboo", (x - X0)/(X1 - X0), fold(f)); MO = lambda y, z: uv("mouth", *pos("mouth", y, z)); RG = lambda x, f: uv("gold", .5, .1 + fold(f)*.75)
    if lod:
        slab(m, [GR(-.030, .062), GR(-.030, -.0785), GR(.034, -.0785), GR(.026, .062)], .022, "grip", W0("lac"))
        slab(m, [(-.052, .010), (.108, .004), (.050, .097), (-.034, .080)], .0205, "body", W0("lac"))
        for y, z in TUBES: cyl_x(m, [(X0 + .004, RT*1.12), (X1, RT*1.18)], 4, z, TB, MO, True, y, .5)
        A_ = [(-.018, .0215, .036), (-.006, .0215, .036), (.036, .0215, .088), (.016, .0215, .100)]; m.quad(A_, [uv("gold", .5, .3)]*4, True, (0, 1, 0)); m.quad(A_, [uv("gold", .5, .3)]*4, True, (0, -1, 0)); return m
    slab(m, GRIP, .022, "grip", lambda i, t: uv("grip", *pos("grip", *GRIP[i % len(GRIP)])), .007, False); slab(m, CAP, .025, "grip", W0("gold")); slab(m, RECV, .0205, "body", W0("lac"), .003)
    # breech ring, three tubes with gold muzzle rings, cords: one crossing pair and one straight in front
    prism(m, hull(RT + .004), lambda a, b, c: (c, a, b), .042, .058, lambda a, b, c: uv("breech", *pos("breech", a, b)), lambda i, t: uv("gold", t, .2 + .5*(i % 2)))
    for y, z in TUBES:
        cyl_x(m, [(X0, RT), (X1 - .018, RT)], 7, z, TB, None, False, y); cyl_x(m, [(X1 - .018, RT - .001), (X1 - .017, RT + .0035), (X1, RT + .0035)], 7, z, RG, MO, False, y)
    loop(m, .128, .55, .0045); loop(m, .128, -.55, .0045); loop(m, .238, 0, .0095)
    # matchlock on the left side: plate, curved arm holding the burning cord over the pan
    L_ = [(-.030, .024), (.036, .020), (.040, .046), (.030, .056), (-.024, .052)]; prism(m, L_, lambda a, b, c: (a, c, b), .0205, .0265, lambda a, b, c: uv("lock", *pos("lock", a, b)), W0("gold"), (False, True))
    sweep(m, [(-.012, .036), (-.020, .064), (-.008, .090), (.014, .100), (.030, .090)], .0048, "gold", 3, .0305); prism(m, [(-.012 + .0085*cos(q), .036 + .0085*sin(q)) for q in np.linspace(0, 2*pi, 7)[:-1]], lambda a, b, c: (a, c, b), .0265, .0365, lambda a, b, c: uv("gold", .5, .3), W0("gold"), (False, True))
    sweep(m, [(.030, .094), (.0315, .082), (.034, .070)], .0042, "match", 3, .0305); slab_ = [(.020, .056), (.041, .056), (.041, .064), (.020, .064)]; prism(m, slab_, lambda a, b, c: (a, c, b), .0205, .0385, lambda a, b, c: uv("gold", .5, .4), W0("gold"), (False, True))
    # trigger, guard
    slab(m, [(.016, -.002), (.028, -.002), (.026, -.022), (.030, -.038), (.022, -.036), (.016, -.020)], .005, "gold", W0("gold"))
    sweep(m, [(.056, .002), (.054, -.030), (.038, -.050), (.010, -.053), (-.008, -.040)], .0052, "gold", 3)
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
build_all("rifle_sidearm-g5", "rifle_sidearm_g5", (600, 70), model)
