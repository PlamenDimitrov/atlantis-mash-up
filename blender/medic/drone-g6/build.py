"""The Medic's Jellyfish Drone, grade 6: blender -b --factory-startup --python build.py
Static mesh in metres, front -Y, up +Z. Shapes below in cm. Mesh, export and sheet from ../drone-g5/build.py."""
import math, os, subprocess, sys
import numpy as np
from math import pi, sin, cos

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = .5420         # metres over the rotors, like the grade 1 drone
ISL = dict(dome=(8, 8, 360, 190), rotor=(384, 8, 120, 120), eye=(384, 144, 104, 104), rim=(8, 214, 300, 40), skirt=(8, 270, 300, 60), belly=(324, 264, 90, 60), blade=(430, 264, 70, 60), cord=(8, 346, 240, 34), metal=(264, 346, 100, 40), hub=(380, 340, 60, 60), coral=(456, 340, 44, 60))
DOME = [(14.6, 0, 0), (13.7, 5.6, .22), (10.6, 10.3, .5), (5.8, 13.4, .77), (.4, 14.5, 1)]        # height, radius, v
def lerp(a, b, t): return a + (b - a) * t
nrm = lambda v: np.array(v, float) / np.linalg.norm(v)

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    S = 4; PAD = 8
    A = Image.new("RGB", (512, 512), hx("#83591f")); GL = Image.new("L", (512, 512), 0)
    CO, COD, COL, COX = hx("#dc5a52"), hx("#a63a3c"), hx("#f7988c"), hx("#6e2328")       # coral red metal
    GO, GOD, GOL, GOX, GOW = hx("#c4923c"), hx("#83591f"), hx("#edcb78"), hx("#4b3013"), hx("#fff2c4")      # old brass
    RP, RPD, RPL, RPX = hx("#b8925c"), hx("#805f38"), hx("#dfc08e"), hx("#503a20")       # rope
    TE, TED, TEL, TEW = hx("#34cfb5"), hx("#148a88"), hx("#93f7de"), hx("#eafffa")       # glowing teal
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


    def rivet(c, x, y, r=3): c.ell(x + .5, y + .7, r + 1.2, r + 1.2, GOX, .4); c.ell(x, y, r, r, GO); c.ell(x - .7, y - .8, r*.5, r*.5, GOW)
    # ---- dome: x front 0 .. 360 back (both sides alike), y 0 top .. 190 rim
    c = C("dome", TE); V = lambda v: v*190; X = lambda a: a*2; rad = lambda v: float(np.interp(v, [d[2] for d in DOME], [d[1] for d in DOME]))
    c.rect(-9, -9, X(103), 199, TED, 0, 1, 120); G_ = [(X(-6), X(26)), (X(26), X(62)), (X(62), X(101))]
    for x0, x1 in G_:
        for y0, y1 in ((V(.24), V(.66)), (V(.70), V(1.03))):
            xm, ym, w, h = (x0 + x1)/2, (y0 + y1)/2, (x1 - x0)/2, (y1 - y0)/2; c.ell(xm, ym, w*.86, h*.88, TE, 7, 1, 185); c.ell(xm + w*.15, ym + h*.35, w*.55, h*.42, TEL, 8, .95, 235); c.line([(xm - w*.55, ym + h*.1), (xm - w*.42, ym - h*.42), (xm - w*.05, ym - h*.62)], 5.5, TEW, 1.2, .95, 250); c.ell(xm + w*.35, ym - h*.1, 2.6, 2.4, TEW, .5, .9, 250); c.ell(xm + w*.1, ym + h*.05, 1.7, 1.6, TEW, .4, .8, 250)
    def coral(x0, y0, x1, y1): c.rect(x0, y0, x1, y1, CO, 0, 1, 0); h = y1 - y0; c.rect(x0, y0, x1, y0 + h*.35, COL, h*.12, .75); c.rect(x0, y0 + h*.72, x1, y1, COD, h*.12, .85)
    coral(-9, V(.70), X(26), 199); coral(X(101), V(.22), 369, 199); coral(-9, -9, 369, V(.22)); c.rect(-9, -9, 369, V(.08), COL, 5, .8)
    for a in (121, 160): c.ell(X(a) - 8, V(.42), 15, 11, hx("#ffc2b6"), 6, .75)
    def bar(P, w):         # thick brass bar with a light and a dark side
        L, R = [(x - w(y), y) for x, y in P], [(x + w(y), y) for x, y in P]; sh = lambda k: [(x - w(y) - k, y) for x, y in P] + [(x + w(y) + k, y) for x, y in P][::-1]
        c.fill(sh(3.2), GOX, 1.6, .75, 0); c.fill(sh(.9), GOX, .3, 1, 0); c.fill(L + R[::-1], GO); c.fill([(x - w(y)*.75, y) for x, y in P] + [(x - w(y)*.05, y) for x, y in P][::-1], GOL, .8); c.fill([(x + w(y)*.45, y) for x, y in P] + R[::-1], GOD, .6, .9)
    for a in (0, 26, 62, 101, 140, 180): bar([(X(a), V(v)) for v in np.linspace(.2, 1.03, 14)], lambda y: math.degrees(1.15/max(rad(y/190), 3))*2)
    def hbar(y, x0, x1, h): c.rect(x0, y - h - 3, x1, y + h + 3, GOX, 1.6, .7, 0); c.rect(x0, y - h - 1, x1, y + h + 1, GOX, .3, 1, 0); c.rect(x0, y - h, x1, y + h, GO); c.rect(x0, y - h, x1, y - h*.1, GOL, 1); c.rect(x0, y + h*.5, x1, y + h, GOD, .8)
    hbar(V(.685), -9, X(101), 7); hbar(V(.235), -9, 369, 7.5)
    for a in (26, 62, 101, 140): rivet(c, X(a), V(.235), 3); rivet(c, X(a), V(.93), 3)
    for a in (26, 62, 101): rivet(c, X(a), V(.685), 3)
    for a in (110, 131, 149, 171): rivet(c, X(a), V(.86), 2.2); rivet(c, X(a), V(.36), 2)
    c.put()
    # ---- rim, coral edge below it, glowing belly
    c = C("rim", GO); c.rect(-9, -9, 309, 15, GOL, 3); c.rect(-9, 3, 309, 7, GOW, 1.2, .7); c.rect(-9, 27, 309, 49, GOD, 3); c.rect(-9, -9, 309, .8, GOX); [(c.ell(x + .3, 20, 2.2, 7.5, GOX, .4), c.ell(x, 19, 1.6, 6, GO), c.ell(x - .3, 17, .8, 2.6, GOW, .3)) for x in range(12, 300, 25)]; c.put()
    c = C("skirt", CO); c.rect(-9, 34, 309, 69, COD, 6, .9); c.rect(-9, 4, 309, 16, COL, 4, .8)
    for x in range(0, 301, 30): c.fill([(x - 13, 69), (x - 9, 50), (x, 44), (x + 9, 50), (x + 13, 69)], COX, 1); c.ell(x + 15.3, 23, 1.7, 5, COX, .4); c.ell(x + 15, 22, 1.3, 4, GOL, .2)
    c.put()
    c = C("belly", TE); c.rect(-9, -9, 99, 12, TED, 5, 1, 140); c.rect(-9, 12, 99, 69, TE, 6, 1, 190); c.rect(-9, 34, 99, 69, TEL, 10, .9, 230); c.put()
    # ---- eye: porthole
    c = C("eye", GOD); c.ell(52, 52, 52, 52, GO); c.ell(49, 48, 49, 47, GOL, 2, .85); c.ell(52, 53, 42, 42, GO, 1.5)
    for i in range(8): rivet(c, 52 + 44*cos(i*pi/4 + .39), 52 + 44*sin(i*pi/4 + .39), 3.6)
    c.ell(52, 52, 36.5, 36.5, GOX); c.ell(52, 52, 33.5, 33.5, TED, 0, 1, 200); c.ell(52, 53, 28, 28, TE, 3, 1, 230); c.ell(52, 53, 15, 15, hx("#0c5f66"), 1.5, 1, 90); c.ell(52, 58, 9, 8, TEL, 3, 1, 240); c.ell(40, 38, 9, 7.5, TEW, .8, 1, 255); c.ell(65, 67, 4, 3.6, TEW, .8, 1, 255); c.put()
    # ---- rotor as one picture (LOD2), and its real parts
    c = C("rotor", hx("#83591f")); c.ell(60, 60, 60, 60, GOD); c.ell(60, 60, 58, 58, GO); c.ell(58, 57, 55, 54, GOL, 2, .7); c.ell(60, 60, 47, 47, GOX, 1); c.ell(60, 60, 45, 45, hx("#6b4a20"), 2)
    for k in range(3):
        q = lambda l, w: (60 + l*cos(k*2*pi/3 - pi/2) - w*sin(k*2*pi/3 - pi/2), 60 + l*sin(k*2*pi/3 - pi/2) + w*cos(k*2*pi/3 - pi/2)); c.fill([q(4, -5), q(16, -12), q(32, -17), q(44, -12), q(47, 0), q(40, 9), q(20, 8), q(4, 5)], GOX); c.fill([q(4, -4), q(16, -10), q(32, -15), q(43, -11), q(45, 0), q(39, 7), q(20, 6), q(4, 4)], GOL)
    c.ell(60, 60, 13, 13, GOX); c.ell(60, 60, 11, 11, GO); c.ell(58, 57, 6, 6, GOW, 1.5); c.put()
    c = C("blade", GOL); c.rect(-9, 34, 79, 69, GO, 6); c.rect(-9, -9, 5, 69, GOD, 4); c.rect(20, 10, 62, 17, GOW, 3, .9); c.line([(0, 30), (70, 30)], 2, GOD, .8, .8); c.rect(-9, 55, 79, 69, GOD, 2); c.put()
    c = C("cord", RP); c.rect(-9, 24, 249, 43, RPD, 5, .7)
    for x in np.arange(-14, 256, 15): c.line([(x, 40), (x + 6, 22), (x + 14, 11), (x + 19, -5)], 2.4, RPX, .4); c.line([(x + 6, 32), (x + 11, 19), (x + 18, 8)], 4.4, RPL, 1, .9)
    c.put()
    c = C("metal", GO); c.rect(-9, -9, 109, 13, GOL, 3); c.rect(-9, 4, 109, 8, GOW, 1.5, .8); c.rect(-9, 27, 109, 49, GOD, 4); c.put()
    c = C("hub", GO); c.ell(30, 30, 30, 30, GO); c.ell(27, 26, 26, 25, GOL, 3, .8); c.ell(30, 30, 17, 17, GOX); c.ell(30, 30, 15.5, 15.5, GO); c.ell(28, 28, 7, 7, GOW, 1); c.put()
    c = C("coral", CO); c.rect(-9, -9, 53, 18, COL, 5); c.rect(-9, 42, 53, 69, COD, 5); [c.ell(x, y, 2, 2, hx("#ffc2b6")) for x, y in ((8, 24), (22, 12), (34, 28), (16, 38), (30, 48))]; c.put()
    A.save(os.path.join(HERE, "medic_drone-g6.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_drone-g6_glow.png")); print("PAINTED")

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
    m = Mesh(); far = lod == 2; AZ = (0, 35, 101, 140, 180) if far else (0, 26, 62, 101, 120.5, 140, 180); AZ = sorted(set(AZ) | {360 - x for x in AZ if x}); AZ.append(AZ[0] + 360); n = len(AZ) - 1; Q = [math.radians(x) for x in AZ]; dv = lambda q: abs((math.degrees(q) + 180) % 360 - 180)/180        # 0 front .. 1 back
    ring = lambda r, z: [(r*sin(q), -r*cos(q), z) for q in Q]; U = lambda isl, v: [uv(isl, dv(q), v) for q in Q]
    D = [(14.8, 0, 0), (10.8, 10.6, .5), (-1.4, 15.2, 1)] if far else DOME; m.grid([ring(r, z) for z, r, v in D], [U("dome", v) for z, r, v in D], (0, 0, 0))
    if far: m.grid([ring(15.2, -1.4), ring(0, -5.4)], [U("skirt", .1), U("skirt", .9)], (0, 0, 3))
    else:
        m.grid([ring(14.3, .9), ring(15.5, -.1), ring(15.2, -1.7)], [[uv("rim", i/n, v) for i in range(n + 1)] for v in (0, .35, 1)], lambda q: (q[0]*.9, q[1]*.9, -.6))
        m.grid([ring(15.2, -1.7), ring(10.6, -4.8)], [[uv("skirt", i/n, v) for i in range(n + 1)] for v in (0, 1)], (0, 0, 2)); m.grid([ring(10.6, -4.8), ring(0, -7.6)], [[uv("belly", i/n, v) for i in range(n + 1)] for v in (.1, 1)], (0, 0, 0))
    # porthole eye in front
    ax = nrm((0, -.86, .50)); c = np.array([0, -12.6, 7.4]); a = np.array([1., 0, 0]); b = np.cross(a, ax); b = b if b[2] > 0 else -b; eu = lambda x, z: uv("eye", .5 + .5*x, .5 - .5*z)
    if far: m.grid([[c + ax*1.6 + a*x*4.4 + b*z*4.4 for x in (-.9, .9)] for z in (.9, -.9)], [[eu(x, z) for x in (-.70, .70)] for z in (.70, -.70)], tuple(c - ax*9))
    else:
        E = [2*pi*i/8 for i in range(9)]; g = lambda r, h: [c + ax*h + (a*cos(q) + b*sin(q))*r for q in E]; u = lambda r: [eu(r*cos(q), r*sin(q)) for q in E]
        m.grid([g(4.9, -2.4), g(4.9, 1.7), g(3.5, 1.9)], [u(.99), u(.95), u(.68)], tuple(c - ax*8)); m.grid([g(3.5, 1.9), g(0, 3.0)], [u(.68), u(0)], tuple(c - ax*8))
    # ring rotors at the sides, lying nearly flat, leaning a little outwards and forwards
    for s in (1, -1):
        c = np.array([s*21.4, -.6, 2.6]); up = nrm((s*.16, -.14, 1)); a = nrm(np.cross((0, 1, 0), up)); b = np.cross(up, a); P = lambda r, q, h=0: c + (a*cos(q) + b*sin(q))*r + up*h
        if far:
            E = [2*pi*(i + .5)/6 for i in range(7)]
            for h in (.6, -.6): m.grid([[P(6.8, q, h) for q in E], [c + up*h]*7], [[uv("rotor", .5 + .5*cos(q), .5 + .5*sin(q)) for q in E], [uv("rotor", .5, .5)]*7], tuple(c - up*h*20))
            continue
        E = [2*pi*i/10 for i in range(11)]; T = [(6.45, .95), (6.45, -.95), (5.05, 0), (6.45, .95)]; m.grid([[P(r, q, h) for q in E] for r, h in T], [[uv("metal", i/10, v) for i in range(11)] for v in (.0, .95, .45, 0)], lambda q: c + nrm((np.array(q) - c) - up*(np.array(q) - c).dot(up))*5.9)
        for k in range(3):        # wide solid blades, pitched
            q0 = 2*pi*k/3 + pi/2; d = a*cos(q0) + b*sin(q0); w = np.cross(up, d); w = nrm(w + up*.35); t = np.cross(d, w); rows = [[c + d*l + w*x + t*y for x, y in ((-hw, 0), (0, th), (hw, 0), (0, -th), (-hw, 0))] for l, hw, th in ((.8, 1.0, .62), (3.4, 2.1, .6), (5.4, 1.9, .5))]
            m.grid(rows, [[uv("blade", u, v) for v in (0, .5, 1, .5, 0)] for u in (0, .55, 1)], lambda q, d=d: c + d*(np.array(q) - c).dot(d))
        H = [2*pi*i/5 for i in range(6)]; g = lambda r, h: [P(r, q, h) for q in H]; u = lambda r: [uv("hub", .5 + .5*r*cos(q), .5 + .5*r*sin(q)) for q in H]; m.grid([g(1.5, -1.2), g(1.5, 1.0), g(0, 1.7)], [u(.98), u(.8), u(0)], tuple(c - up*4))
        m.loft("metal", [((s*13.4, 0, .2), 1.5, 1.5), ((s*15.9, -.2, 1.4), 1.2, 1.2)], 4, cap=False, rot=.5)        # short arm: sits in rim and ring
    # six short rope tentacles, three with a brass weight
    for i in range(6):
        q = pi*(i*60 + 30)/180; o = np.array([sin(q), -cos(q), 0]); L = (0, 1.4, -.8, .6, 1.0, -.6)[i]; z1 = -14.2 - L; p = [o*8.6 + (0, 0, -4.0), o*10.6 + (0, 0, -9.2), o*10.0 + (0, 0, z1)]
        if far: t = o*9 + (0, 0, z1 - 1); f = np.array([-o[1], o[0], 0]); T = [o*10.4 + (0, 0, -3), o*7 + f*2 + (0, 0, -3.2), o*7 - f*2 + (0, 0, -3.2), o*10.4 + (0, 0, -3)]; m.grid([T, [t]*4], [[uv("cord", x, .1) for x in (0, .1, .2, .3)], [uv("cord", x, .9) for x in (0, .1, .2, .3)]], tuple(o*8.4 + (0, 0, -6))); continue
        if i % 2 == 0:
            m.loft("cord", [(p[0], 1.05, 1.05), (p[1], .95, .95), (p[2], .9, .9)], 3, up=(1, .2, 0), cap=False, v1=.6); e = p[2]; H = [2*pi*j/5 for j in range(6)]; W = [(1.0, 1.0), (.6, 1.75), (-1.6, 1.6), (-2.4, 0)]; m.grid([[e + (r*cos(h), r*sin(h), z) for h in H] for z, r in W], [[uv("metal", j/5, v) for j in range(6)] for v in (.0, .2, .8, 1)], tuple(e + (0, 0, -.6)))
        else: m.loft("cord", [(p[0], 1.05, 1.05), (p[1], .95, .95), (p[2] + (0, 0, 1.6), .85, .85), (p[2] + (0, 0, .4), 1.4, 1.4), (p[2] - (0, 0, 1.2), .15, .15)], 3, up=(1, .2, 0), cap=False, v1=.7)
    if far: return finish(m)
    for base, dirs in ((np.array([8.9, 10.4, .2]), ((.35, .35, 1, 5.0), (.95, .1, .75, 4.0))), (np.array([-9.6, 9.8, .2]), ((-.5, .5, 1, 4.2),))):        # small corals growing on the rim at the back
        for x, y, z, l in dirs: d = nrm((x, y, z)); m.loft("coral", [(base - d*.6, 1.15, 1.15), (base + d*l*.6, .85, .85), (base + d*l, .75, .75)], 3, up=(0, 1, .1))
    return finish(m)
def finish(m): K = WIDTH/(max(p[0] for p in m.v) - min(p[0] for p in m.v)); m.v = [tuple(K*(np.array(p) - (0, 0, .5))) for p in m.v]; return m

import bpy
from mathutils import Vector as V

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_medic_drone_g6"); mat.use_nodes = True; nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, f)) for f in ("medic_drone-g6.png", "medic_drone-g6_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for lod, name, mx in ((0, "medic_drone_g6_hq", 700), (2, "medic_drone_g6_hq_lod2", 84)):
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "drone-g6.blend"), compress=True); print("SAVED")
    if "--nosheet" in sys.argv: return
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = .60
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
    obs[1].hide_viewport = False; N = 560; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod, zoom in ((0, 0, 0, .6), (90, 0, 0, .6), (180, 0, 0, .6), (0, 89.9, 0, .6), (-35, 25, 0, .6), (150, 35, 0, .6), (-35, 40, 1, .6), (-20, 55, 0, 1.2)):
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; cam.data.ortho_scale = zoom
        q, e = math.radians(az), math.radians(el); d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)))
        cam.location = V((0, 0, .0)) + d * 5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k) * math.cos(f), -math.cos(k) * math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im)
        al = A[..., 3:]; out.append(np.concatenate([A[..., :3] * al + np.array([118, 136, 131]) / 255 * (1 - al), np.ones_like(al)], 2))
    os.remove(p); S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0)
    im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

main()
