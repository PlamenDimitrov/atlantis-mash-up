"""The Medic's Shogun Koi Drone, grade 5: blender -b --factory-startup --python build.py
Static mesh in metres, front -Y, up +Z. Shapes below in cm. Mesh, export and sheet from ../drone-g4/build.py."""
import math, os, subprocess, sys
import numpy as np
from math import pi

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = .5420         # metres over the side fins, like the grade 1 drone
ISL = dict(body=(8, 8, 376, 210), fan=(8, 234, 300, 140), tail=(8, 390, 230, 112), dorsal=(254, 390, 180, 80), eye=(400, 8, 104, 104), metal=(400, 128, 100, 40), chim=(400, 184, 100, 70), hole=(400, 270, 44, 44), hub=(324, 234, 60, 60), pelv=(324, 310, 100, 60))
def lerp(a, b, t): return a + (b - a) * t
nrm = lambda v: np.array(v, float) / np.linalg.norm(v)
# body from the nose to the root of the tail: y, middle height, half width, half height
BODY = [(-19.6, -1.2, 0, 0), (-18.9, -1.1, 3.7, 3.0), (-16.6, -.3, 7.0, 6.2), (-12.5, .4, 9.3, 8.7), (-6, .8, 10.6, 10.2), (1, 1.0, 10.1, 9.9), (7.5, 1.6, 7.7, 7.9), (13, 2.4, 4.6, 5.0), (17.5, 3.1, 2.5, 3.0)]
Y0, Y1 = BODY[0][0], BODY[-1][0]
bo = lambda y, k: float(np.interp(y, [r[0] for r in BODY], [r[k] for r in BODY]))

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    import random
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    S = 4; PAD = 8
    A = Image.new("RGB", (512, 512), hx("#c4302a")); GL = Image.new("L", (512, 512), 0)
    WH, WHD, WHL, WHX = hx("#ece3d5"), hx("#c4b4a3"), hx("#fbf6ec"), hx("#96877a")       # white lacquer
    RD, RDD, RDL, RDX = hx("#c4302a"), hx("#8d1c1e"), hx("#ee6a58"), hx("#5e1216")       # red lacquer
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

    def cat(P, n=60, closed=False):       # smooth curve through points
        P = [np.array(p, float) for p in P]; Q = [P[-1]] + P + P[:2] if closed else [P[0]] + P + [P[-1]]; o = []
        for i in range(len(Q) - 3):
            a, b, c, d = Q[i:i+4]
            for t in np.linspace(0, 1, 10, endpoint=False): o.append(tuple(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3)))
        return o + ([o[0]] if closed else [tuple(P[-1])])
    def edge(c, Q, w=6.5): c.line(Q, w + 2.6, GOX, .4); c.line(Q, w, GO); c.line([(x - .9, y - 1.1) for x, y in Q], w*.36, GOL, .3)
    def rivet(c, x, y, r=3): c.ell(x, y, r + 1, r + 1, GOX); c.ell(x, y, r, r, GO); c.ell(x - .8, y - .9, r*.45, r*.45, GOW)
    def flower(c, x, y, r, col, rot=0):
        for k in range(5):
            q = rot + k*2*pi/5; f = lambda p, w: (x + r*(p*math.cos(q) - w*math.sin(q)), y + r*(p*math.sin(q) + w*math.cos(q))); c.fill([f(.1, 0), f(.5, .34), f(.86, .36), f(1, .15), f(.85, 0), f(1, -.15), f(.86, -.36), f(.5, -.34)], col)
        c.ell(x, y, r*.18, r*.18, GOL)
    # ---- body: x nose .. tail, y 0 back .. 210 belly, both sides alike
    c = C("body", WH); c.rect(-9, -9, 385, 40, WHL, 14, .8); c.rect(-9, 160, 385, 219, WHD, 22, .95); c.rect(330, -9, 385, 219, WHD, 14, .5)
    for Q in ([(150, 118), (172, 150), (164, 219)], [(214, 110), (232, 146), (222, 219)], [(276, 112), (292, 146), (284, 219)], [(140, 160), (385, 158)]): c.line(cat(Q), 1.8, WHX, .4, .8)
    def patch(P, sh=True):
        Q = cat(P, closed=True); c.fill(Q, RD); m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(Q), fill=255); o = Image.new("RGB", c.im.size, RD); d = ImageDraw.Draw(o)
        G_ = lambda x0, y0, x1, y1: tuple(k for q in c.q([(x0, y0), (x1, y1)]) for k in q); d.rectangle(G_(-9, -9, 385, 34), fill=RDL); d.rectangle(G_(-9, 84, 385, 219), fill=RDD); o = o.filter(ImageFilter.GaussianBlur(17*S)); c.im.paste(o, (0, 0), m); return Q
    H_ = patch([(-40, -40), (118, -40), (120, 4), (104, 40), (118, 78), (132, 104), (112, 132), (78, 138), (40, 116), (8, 108), (-40, 108)])        # head plate
    B_ = patch([(206, -40), (202, 6), (190, 34), (206, 62), (232, 78), (262, 98), (292, 88), (318, 104), (350, 96), (420, 100), (420, -40)])            # back plates
    F_ = patch([(150, 84), (176, 74), (196, 92), (190, 122), (164, 130), (146, 110)])                                                             # flank
    for Q in ([(252, -9), (244, 22), (256, 50), (246, 86)], [(304, -9), (296, 26), (308, 54), (300, 90)], [(346, -9), (340, 26), (350, 54), (344, 94)]): edge(c, cat(Q), 4)
    W_ = cat([(262, -30), (290, -30), (292, 10), (278, 26), (264, 12)], closed=True); c.fill(W_, WHL); edge(c, W_, 4)          # white spot on the back
    M_ = cat([(28, -40), (74, -40), (80, 4), (62, 18), (40, 10)], closed=True); c.fill(M_, WHL); edge(c, M_, 4)       # white brow
    for Q in (H_, B_, F_): edge(c, Q)
    for x, y in ((100, 16), (102, 116), (216, 20), (220, 58), (268, 72), (322, 20), (324, 82), (364, 40), (170, 102)): rivet(c, x, y)
    for x, y, r, al in ((226, 14, 11, .9), (324, 44, 9, .7), (92, 60, 9, .7), (274, 48, 8, .7)): c.ell(x, y, r, r*.55, hx("#ffb5a4"), 3, al)
    # friendly mouth: gold lips that curl up at the corner; rosy cheek
    c.ell(66, 116, 14, 9, RDL, 5, .85); P = cat([(-9, 126), (12, 129), (30, 126), (46, 115), (54, 99)]); c.line(P, 13, GOX, .4); c.line(P, 10.6, GO); c.line([(x, y - 3) for x, y in P], 2.6, GOL, .5); c.line([(x, y + .8) for x, y in P], 3.6, LN, .3); c.ell(54, 97, 4.4, 4.4, GO); c.ell(53, 96, 2, 2, GOW, .4)
    c.ell(20, 92, 3, 2.4, RDX, .4); c.put()
    # ---- paper fans: x across the six folds, y 0 at the hub .. 140 rim
    def folds(c, n, base, dark, light, y0):
        for i in range(-1, n + 1): x = i*c.w/n; w = c.w/n; c.rect(x, y0, x + w, c.h + 9, light if i % 2 else dark, 0, .55); 
        for i in range(n + 1): x = i*c.w/n; c.line([(x, y0), (x, c.h + 9)], 1.6, RDX, .3, .8)
    c = C("fan", RD); folds(c, 6, RD, RDD, RDL, 40); c.rect(-9, 92, 309, 126, WH); [c.rect(i*50, 92, i*50 + 50, 126, WHD if i % 2 == 0 else WHL, 0, .8) for i in range(-1, 7)]; c.line([(-9, 91), (309, 91)], 3, GO)
    for x, y, r in ((25, 109, 10), (75, 109, 10), (125, 109, 10), (175, 109, 10), (225, 109, 10), (275, 109, 10)): flower(c, x, y, r, RD, x)
    for x, y, r in ((50, 68, 9), (150, 66, 10), (250, 68, 9)): flower(c, x, y, r, WHL, x)
    c.rect(-9, -9, 309, 44, RDX)
    for i in range(7): x = i*50; c.fill([(x - 13, -9), (x + 13, -9), (x + 5, 50), (x - 5, 50)], GOX); c.fill([(x - 11, -9), (x + 11, -9), (x + 3.6, 48), (x - 3.6, 48)], GO); c.line([(x - 3, -9), (x - 1, 46)], 2.6, GOL, .4)
    c.rect(-9, 126, 309, 150, GOX); c.rect(-9, 128, 309, 150, GO); c.rect(-9, 128, 309, 133, GOL, .5); c.put()
    c = C("tail", WH); folds(c, 4, WH, WHD, WHL, -9); c.fill(cat([(-20, -20), (250, -20), (250, 34), (212, 62), (180, 40), (148, 78), (112, 48), (78, 84), (40, 52), (-20, 70)], closed=True), RD); c.rect(-9, -9, 239, 14, RDD, 6, .8)
    for i in range(5): x = i*57.5; c.line([(x, -9), (x, 121)], 6, GOX, .3); c.line([(x, -9), (x, 121)], 4, GO); c.line([(x - .8, -9), (x - .8, 121)], 1.4, GOL)
    c.rect(-9, 99, 239, 121, GOX); c.rect(-9, 101, 239, 121, GO); c.rect(-9, 101, 239, 105, GOL, .5); c.put()
    c = C("dorsal", WH, lambda p: (p[0], 80 - p[1])); folds(c, 4, WH, WHD, WHL, -9); c.fill(cat([(-20, 100), (-20, 40), (22, 52), (45, 30), (68, 50), (90, 28), (112, 50), (135, 32), (158, 52), (200, 40), (200, 100)], closed=True), RD)
    for i in range(5): x = i*45; c.line([(x, -9), (x, 89)], 6, GOX, .3); c.line([(x, -9), (x, 89)], 4, GO); c.line([(x - .8, -9), (x - .8, 89)], 1.4, GOL)
    c.rect(-9, -9, 189, 7, GO); c.rect(-9, 6, 189, 8, GOX); c.rect(-9, -9, 189, 1, GOL); c.put()
    c = C("pelv", RD); c.rect(-9, 26, 109, 69, WH); [c.line([(x, -9), (x, 69)], 3, GO) for x in (0, 33, 66, 100)]; c.rect(-9, 50, 109, 69, GO); c.put()
    # ---- eye: gold ring, warm light; chimney of brass
    c = C("eye", GOD); c.ell(52, 52, 52, 52, GO); c.ell(49, 48, 49, 47, GOL, 2, .8); c.ell(52, 53, 45, 45, GO, 1.5); c.ell(52, 52, 41, 41, GOX); c.ell(52, 52, 38, 38, TED, 0, 1, 225); c.ell(52, 52, 33, 33, TE, 3.5, 1, 240); c.ell(52, 60, 22, 18, TEL, 6, 1, 255); c.ell(41, 38, 10, 9, TEW, .8, 1, 255); c.ell(64, 68, 4.5, 4, TEW, .8, 1, 255); c.put()
    c = C("metal", GO); c.rect(-9, -9, 109, 12, GOL, 3); c.rect(-9, 28, 109, 49, GOD, 4); c.put()
    c = C("chim", GO); c.rect(-9, -9, 109, 79, GOD, 0, .35); c.rect(-9, -9, 109, 26, GO, 8); c.rect(10, -9, 30, 79, GOL, 5, .95); c.rect(16, -9, 22, 79, GOW, 2, .8); c.rect(60, -9, 92, 79, GOX, 9, .55)
    for y in (12, 38, 62): c.rect(-9, y - 1, 109, y + 1, GOX, .4); c.rect(-9, y + 1, 109, y + 3.4, GOL, .5, .8)
    c.put(); c = C("hole", GO); c.ell(22, 22, 22, 22, GOL); c.ell(22, 22, 17, 17, hx("#6a2a0c"), .5, 1, 60); c.ell(22, 23, 12, 12, hx("#e8791c"), 3, 1, 80); c.put()
    c = C("hub", GO); c.ell(30, 30, 30, 30, GO); c.ell(27, 26, 26, 25, GOL, 3, .8); c.ell(30, 30, 19, 19, GOX); c.ell(30, 30, 17.5, 17.5, GO); c.ell(30, 30, 8, 8, GOX); c.ell(29, 29, 6.5, 6.5, GOL); c.put()
    A.save(os.path.join(HERE, "medic_drone-g5.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_drone-g5_glow.png")); print("PAINTED")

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

def slab(m, G, n, t, isl, far=False, flipu=False):
    """solid fan or fin: rows of points from the root to the rim, thickness t along n; both sides painted alike"""
    n = nrm(n); R, C_ = len(G), len(G[0]); U = [[uv(isl, i/(C_ - 1), r) for i in range(C_)] for r in ([0, 1] if R == 2 else [0, .4, 1])]; o = [[np.array(p, float) + n*k*t/2 for p in r] for k in (1, -1) for r in G]; T, B = o[:R], o[R:]; c = np.mean([p for r in G for p in r], 0)
    m.grid(T, U, tuple(c - n*60), flat=True); m.grid(B, U, tuple(c + n*60), flat=True)
    if far: return
    loop = [(r, 0) for r in range(R)] + [(R - 1, i) for i in range(1, C_)] + [(r, C_ - 1) for r in range(R - 2, -1, -1)]; E = [[X[r][i] for r, i in loop] for X in (T, B)]; m.grid(E, [[uv(isl, i/(C_ - 1), .985 if r == R - 1 else r/(R - 1)) for r, i in loop]]*2, tuple(c), flat=True)

def drone(lod):
    m = Mesh(); far = lod == 2; n = 8 if far else 12; A = [2*pi*i/n for i in range(n + 1)]
    rows = [BODY[i] for i in ((0, 3, 5, 8) if far else range(9))]; END = [(18.6, 3.2, 0, 0)]; rows = rows[:3] if far else rows; k = 1.06 if far else 1; pw = lambda x: math.copysign(abs(x)**.92, x)
    m.grid([[(w*k*pw(math.sin(a)), y, z + h*k*math.cos(a)) for a in A] for y, z, w, h in rows + END], [[uv("body", (y - Y0)/(Y1 - Y0), 1 - abs(a/pi - 1)) for a in A] for y, *_ in rows + END], lambda q: (0, min(max(q[1], -15), 15), bo(q[1], 1)))
    # side fins: open fans, spread flat like wings
    for s in (1, -1):
        N = 2 if far else 6; pv = np.array([s*8.4, -2.0, .8]); up = nrm((-s*.14, 0, 1)); G = []
        for r in ((1.2, 18.75) if far else (1.2, 8.2, 18.75)):
            row = []
            for i in range(N + 1): q = math.radians(lerp(-44, 52, i/N)); d = np.array([s*math.cos(q), math.sin(q), .14*math.cos(q)]); row.append(pv + d*r + up*(0 if far else .75*(-1)**i*r/18.75))
            G.append(row)
        slab(m, G, up, 1.1, "fan", far)
        if not far:
            ax = nrm((s*.62, -.05, .78)); c = pv + (s*1.1, 0, 1.0); a = nrm(np.cross(ax, (0, 1, 0))); b = np.cross(ax, a); Q = [2*pi*i/8 for i in range(9)]; g = lambda r, h: [c + ax*h + (a*math.cos(q) + b*math.sin(q))*r for q in Q]; u = lambda r: [uv("hub", .5 + .5*r*math.cos(q), .5 + .5*r*math.sin(q)) for q in Q]
            m.grid([g(2.9, -1.6), g(2.7, .5), g(0, 1.1)], [u(.98), u(.92), u(0)], tuple(c - ax*5))
        # tail: two lobes, each lying half flat, so that it reads from the side and from above
        N = 1 if far else 4; pv = np.array([0, 15.6, 3.2]); G = []
        for f in ((.12, 1) if far else (.12, .5, 1)):
            row = []
            for i in range(N + 1): q = math.radians(lerp(3, 60, i/N)); r = lerp(9.4, 14.8, (i/N)**1.3); d = nrm((s*math.sin(q), math.cos(q), .06 + .55*math.sin(q))); row.append(pv + d*r*f + np.array([0, 0, 0 if far else .4*(-1)**i*f]))
            G.append(row)
        slab(m, G, nrm((-s*.48, 0, 1)), 1.05, "tail", far)
        # small belly fins
        if not far: slab(m, [[(s*4.6, 1.5, -6.3), (s*4.4, 5.5, -5.6)], [(s*9.6, 5.5, -10.0), (s*8.6, 10.5, -9.0)]], nrm((s*.62, -.25, .75)), 1.0, "pelv")
        # big round eyes
        q = math.radians(58); y = -13.2; c = np.array([s*bo(y, 2)*math.sin(q)*.97, y, bo(y, 1) + bo(y, 3)*math.cos(q)*.97]); ax = nrm((s*.80, -.42, .46)); a = nrm(np.cross((0, 0, 1), ax)); b = np.cross(ax, a); r0 = 3.9
        eu = lambda x, z: uv("eye", .5 + .5*x, .5 - .5*z)
        if far: m.grid([[c + ax*.9 + a*x*r0 + b*z*r0 for x in (-.9, .9)] for z in (.9, -.9)], [[eu(x, z) for x in (-.72, .72)] for z in (.72, -.72)], tuple(c - ax*9)); continue
        Q = [2*pi*i/9 for i in range(10)]; g = lambda r, h: [c + ax*h + (a*math.cos(q) + b*math.sin(q))*r for q in Q]; u = lambda r: [eu(r*math.cos(q), r*math.sin(q)) for q in Q]
        m.grid([g(r0, -1.6), g(r0, .7), g(r0*.8, .95)], [u(.99), u(.96), u(.80)], tuple(c - ax*6)); m.grid([g(r0*.8, .95), g(r0*.45, 1.75), g(0, 2.0)], [u(.80), u(.45), u(0)], tuple(c - ax*6))
    # back fin
    Yb = (-2.5, 13.0) if far else (-2.5, 1.4, 5.3, 9.2, 13.0); H = (6.5, 3.0) if far else (4.6, 8.0, 7.0, 5.2, 3.0); lean = 3.4; G = [[(.45*(-1)**i*(0 if far else 1), y + lean*(h/8), bo(y, 1) + bo(y, 3) + h) for i, (y, h) in enumerate(zip(Yb, H))], [(0, y, bo(y, 1) + bo(y, 3) - 1.0) for y in Yb]]; slab(m, G[::-1], (1, 0, 0), 1.15, "dorsal", far)
    # chimney: short bent brass pipe on the head
    P = [((0, -8.6, 9.2), 1.75), ((0, -8.6, 12.4), 1.6), ((0, -9.9, 14.8), 1.6), ((0, -10.5, 16.0), 2.15), ((0, -11.0, 17.1), 2.15)]; P = [P[0], P[4]] if far else P; N = 3 if far else 6; Q = [2*pi*i/N for i in range(N + 1)]; rows = []
    for i, (p, r) in enumerate(P): p = np.array(p, float); t = nrm(np.array(P[min(i + 1, len(P) - 1)][0], float) - P[max(i - 1, 0)][0]); b = np.cross(t, (1, 0, 0)); rows.append([p + (np.array([1., 0, 0])*math.cos(q) + b*math.sin(q))*r for q in Q])
    m.grid(rows, [[uv("chim", i/N, 1 - j/(len(P) - 1)) for i in range(N + 1)] for j in range(len(P))], lambda q: min((lerp(np.array(a[0], float), np.array(b[0], float), k) for a, b in zip(P, P[1:]) for k in (.1, .5, .9)), key=lambda c: np.linalg.norm(c - q)))
    e = np.array(P[-1][0], float); m.grid([rows[-1], [e - t*(0 if far else .7)]*(N + 1)], [[uv("hole", .5 + .5*math.cos(q), .5 + .5*math.sin(q)) for q in Q], [uv("hole", .5, .5)]*(N + 1)], tuple(e - t*9))
    K = WIDTH/(max(p[0] for p in m.v) - min(p[0] for p in m.v)); m.v = [tuple(K*(np.array(p) - (0, 3.0, 3.0))) for p in m.v]
    return m

import bpy
from mathutils import Vector as V

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_medic_drone_g5"); mat.use_nodes = True; nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, f)) for f in ("medic_drone-g5.png", "medic_drone-g5_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for lod, name, mx in ((0, "medic_drone_g5_hq", 700), (2, "medic_drone_g5_hq_lod2", 84)):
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "drone-g5.blend"), compress=True); print("SAVED")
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
        al = A[..., 3:]; out.append(np.concatenate([A[..., :3] * al + np.array([88, 98, 120]) / 255 * (1 - al), np.ones_like(al)], 2))
    os.remove(p); S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0)
    im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

main()
