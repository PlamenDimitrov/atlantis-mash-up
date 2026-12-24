"""The Medic's Styx Owl Drone, grade 2 (under-labyrinth/set/medic, bottom row): blender -b --factory-startup --python build.py
Static mesh in metres, front -Y, up +Z, origin in the middle of the body. Gears, plates, rivets and rotor blades are painted. Method from ../drone/build.py."""
import math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WIDTH = .5420        # metres, as wide as the grade 1 drone
ISL = dict(head=(8, 8, 496, 150), body=(8, 174, 496, 140), eye=(8, 330, 112, 112), discT=(136, 330, 100, 100), discB=(252, 330, 84, 84), wing=(368, 330, 136, 144), brow=(8, 458, 112, 46), tail=(136, 446, 100, 58), ring=(252, 430, 100, 24), gold=(252, 470, 50, 34), knob=(318, 470, 34, 34), claw=(368, 490, 136, 14))
def lerp(a, b, t): return a + (b - a)*t
# picture row, radius, shift to the back
MID = 1120; HEAD = [(928, 0, -10), (941, 52, -10), (970, 89, -10), (1020, 107, -10), (1072, 91, -8), (1106, 60, -4)]
BODY = [(1080, 66, -2), (1118, 93, 5), (1170, 102, 16), (1226, 87, 30), (1260, 52, 38), (1276, 0, 40)]
class Prof:
    def __init__(s, T): s.T = T; a = np.concatenate([[0], np.cumsum([math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(T, T[1:])])]); s.a = a/a[-1]; s.y0, s.y1 = T[0][0], T[-1][0]
    def v(s, P): return float(np.interp(P, [t[0] for t in s.T], s.a))
    def r(s, P): return float(np.interp(P, [t[0] for t in s.T], [t[1] for t in s.T]))
PH, PB = Prof(HEAD), Prof(BODY)

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5)); S = 4; PAD = 8; A = Image.new("RGB", (512, 512), hx("#4a3a2c")); GL = Image.new("L", (512, 512))
    BR, BD, BL, BS, LN = hx("#a97b4d"), hx("#6e4b2e"), hx("#d2a271"), hx("#f0cd9c"), hx("#1e1713"); DK, DD, DL, DS = hx("#3b3430"), hx("#231e1c"), hx("#544a43"), hx("#857668"); CY, CL, CD = hx("#86eab8"), hx("#e2fff0"), hx("#3da77c")
    class C:
        def __init__(c, isl, bg, f=None): c.isl = isl; x, y, c.w, c.h = ISL[isl]; c.im = Image.new("RGB", ((c.w + 2*PAD)*S, (c.h + 2*PAD)*S), bg); c.gl = Image.new("L", c.im.size); c.f = f or (lambda p: p)
        def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in map(c.f, P)]
        def put_mask(c, m, col, blur, glow):
            m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None): m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
            c.put_mask(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
        def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
        def put(c):
            x, y, w, h = ISL[c.isl]; box = (x - PAD, y - PAD)
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), box)
    circ = lambda r, n=30, ry=None: [(r*math.cos(2*math.pi*i/n), (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
    X = list(range(-200, 201, 4)); rr = np.random.RandomState(5)
    def wrap(isl, pr):        # canvas in (degrees round it, 0 = front, + = its left; picture row)
        W, H = ISL[isl][2:]; c = C(isl, DK, lambda p: ((p[0] + 180)/360*W, pr.v(p[1])*H if pr.y0 <= p[1] <= pr.y1 else (p[1] - pr.y0)*.8 if p[1] < pr.y0 else H + (p[1] - pr.y1)*.8))
        c.at = lambda a, P, pts: [(a + 57.3*x/max(pr.r(P), 30), P + y) for x, y in pts]
        def each(a, fn): [fn(a + d) for d in (-360, 0, 360) if -230 < a + d < 230]
        c.each = each
        def band(P, w=6):
            for d in (-360, 0, 360):
                Q = [(a + d, y) for a, y in P]
                if max(q[0] for q in Q) < -190 or min(q[0] for q in Q) > 190: continue
                c.line(Q, w + 2.4, LN); c.line(Q, w, BR); c.line([(a, y - w*.24) for a, y in Q], w*.34, BL, .3); c.line([(a, y + w*.34) for a, y in Q], w*.2, BD, .3)
        c.band = band; c.seam = lambda P: [(c.line([(a + d, y) for a, y in P], 1.5, LN, .1), c.line([(a + d + 1.6, y) for a, y in P], .8, DS, .2, .6)) for d in (-360, 0, 360)]
        def rivet(a, P, r=3): each(a, lambda a: (c.fill(c.at(a, P, circ(r + 1, 14)), LN), c.fill(c.at(a, P, circ(r, 14)), BR), c.fill(c.at(a, P, [(x - .6, y - .8) for x, y in circ(r*.55, 10)]), BS)))
        c.rivet = rivet; return c
    def gear(c, a, P, R, n=8):
        def G(R, k=0): return [(R*q*math.cos(t), R*q*math.sin(t) + k) for i in range(n) for q, w in ((.76, -.30), (1, -.19), (1, .19), (.76, .30)) for t in [2*math.pi*(i + w)/n + .2]]
        F = lambda pts, *k: c.each(a, lambda a: c.fill(c.at(a, P, pts), *k))
        F(G(R + 3.4, 2), DD, 1, .8); F(G(R + 1.8), LN); F(G(R), BD); F(G(R*.95, -1), BR); F(circ(R*.68), BL, .5); F([(x, y + 1.4) for x, y in circ(R*.63)], BR, .5); F(circ(R*.48), LN); F(circ(R*.43), DK); F(circ(R*.31), LN); F(circ(R*.26), BR); F([(x - R*.05, y - R*.07) for x, y in circ(R*.13, 12)], BS, .4)
    def shade(c, pr, lo):
        c.rect(-230, pr.y0 - 20, 230, pr.y0 + (pr.y1 - pr.y0)*.42, DL, 9, .75); c.rect(-230, lerp(pr.y0, pr.y1, lo), 230, pr.y1 + 20, DD, 9, .85)
    # ---- head
    c = wrap("head", PH); shade(c, PH, .62); c.rect(-230, 900, 230, 943, DS, 5, .55)
    for a in (-120, 118, -152, 158): c.each(a, lambda a: c.fill([(a - 13, 962), (a + 9, 958), (a + 12, 1000), (a - 9, 1008)], DS, 5, .55))
    for a in (-72, 72): c.seam([(a, 930), (a, 1108)])
    c.seam([(-128, 1020), (-118, 1108)]); c.seam([(128, 1020), (118, 1108)])
    c.band([(-24, 936), (-20, 972), (0, 984), (20, 972), (24, 936)], 5); c.rivet(-10, 962); c.rivet(10, 962)
    c.band([(126, 936), (138, 978), (164, 990), (180, 1003), (196, 990), (222, 978), (234, 936)], 6.5); [c.rivet(a, 976, 3.2) for a in (152, -152)]; c.rivet(180, 988, 3.2)
    [c.rivet(a, P) for a in (-80, 80) for P in (965, 1078)]; [c.rivet(a, 1062) for a in (-134, 134)]
    for s in (-1, 1): c.fill(c.at(s*30, 1032, circ(54)), LN, 2.5, .8); c.fill(c.at(s*97, 1032, circ(29)), DD, 2, .8)
    c.rect(-230, 1090, 230, 1130, LN, 4, .75); c.put()
    # ---- body
    c = wrap("body", PB); shade(c, PB, .60)
    for a in (-40, 42, 150, -150): c.each(a, lambda a: c.fill([(a - 9, 1150), (a + 7, 1147), (a + 9, 1196), (a - 6, 1203)], DS, 5, .45))
    for a in (-62, 62, 128, -128): c.seam([(a, 1100), (a*.97, 1240)])
    c.seam([(-20, 1212), (-28, 1262)]); c.seam([(20, 1212), (28, 1262)])
    c.band([(-90, 1112), (-52, 1122), (-34, 1146), (0, 1156), (34, 1146), (52, 1122), (90, 1112)], 6); c.band([(-90, 1196), (-48, 1202), (0, 1226), (48, 1202), (90, 1196)], 6.5)
    c.band([(90, 1200), (128, 1200), (156, 1204), (204, 1204), (232, 1200), (270, 1200)], 6.5); c.band([(150, 1205), (160, 1226), (180, 1236), (200, 1226), (210, 1205)], 5)
    c.rect(-230, 1060, 230, 1098, LN); c.band([(a, 1090) for a in X], 11); [c.rivet(a, 1090, 2.6) for a in range(-170, 190, 20)]
    [c.rivet(a, P) for a in (-54, 54, 140, -140) for P in (1138, 1188)]; [c.rivet(a, 1214) for a in (-36, 36, 168, -168)]
    gear(c, 0, 1178, 38); gear(c, 33, 1132, 19); gear(c, 180, 1150, 40)
    for a in (122, -122): c.fill(c.at(a, 1122, circ(20)), LN); c.fill(c.at(a, 1122, circ(18)), BR); c.fill(c.at(a, 1122, [(x - 1, y - 2) for x, y in circ(14)]), BL, 1)
    c.put()
    # ---- eye: ring with rivets and the ghost green glass
    c = C("eye", BD); m = 56; E = lambda r, k, b=0, al=1, g=None, dx=0, dy=0: c.ell(m + dx, m + dy, r, r, k, b, al, g)
    E(70, BD); E(55, LN); E(53.5, BR); E(50, BL, 1.5, .9, None, -1, -2); E(49, BR, 1.5); E(41, BD, 1); E(39.5, BL, .6, 1, None, 0, 1)
    for i in range(10): t = math.radians(36*i + 18); x, y = 45.5*math.cos(t), 45.5*math.sin(t); c.ell(m + x, m + y, 3.1, 3.1, LN); c.ell(m + x, m + y, 2.2, 2.2, BL); c.ell(m + x - .5, m + y - .6, .9, .9, BS)
    E(37, LN); E(35, CD, 0, 1, 255); E(32, CY, 2.5, 1, 255); E(19, hx("#b9f8d6"), 5, 1, 255, 4, 7); E(9, CL, 3, .9, 255, 5, 8)
    c.ell(m - 11, m - 13, 9, 7, (255, 255, 255), .8, .95, 255); c.ell(m - 1, m - 20, 3, 2.4, (255, 255, 255), .5, .9, 255); c.put()
    # ---- rotor discs
    for isl in ("discT", "discB"):
        c = C(isl, hx("#231f1d")); k = ISL[isl][2]/100; m = 50*k; r = lambda R_, d: (m + k*R_*math.cos(math.radians(d)), m + k*R_*math.sin(math.radians(d))); e = lambda R_, *a: c.ell(m, m, R_*k, R_*k, *a)
        e(70, hx("#2a2522")); e(36, hx("#38332e"), 6)
        if isl == "discB": e(51, BR); e(43, LN); e(41, hx("#2a2522"))
        o = 49 if isl == "discT" else 40
        for i in range(4):
            t = 90*i + 25; B = [r(6, t - 40), r(o*.5, t - 17), r(o - 3, t - 9), r(o, t + 3), r(o*.9, t + 12), r(o*.5, t + 15), r(6, t + 40)]; ce = np.array(r(o*.55, t))
            c.fill(B, LN); c.fill([lerp(np.array(q), ce, .1) for q in B], hx("#86a894")); c.fill([r(8, t), r(o*.5, t + 1), r(o*.9, t + 3), r(o*.84, t + 9), r(o*.5, t + 11), r(8, t + 26)], hx("#587364"), .7); c.line([r(9, t - 12), r(o*.86, t - 5)], 1.4*k, hx("#c4ddcd"), .4)
        e(14, LN); e(12.4, BR); c.ell(m - 1.5, m - 2, 8*k, 7*k, BL, 1.2); e(4.4, LN); e(3.2, BS); c.put()
    # ---- wing, seen from its side: u to the back, v down, in picture pixels
    w, h = ISL["wing"][2:]; c = C("wing", BD, lambda p: ((p[0] + 32)/170*w, (p[1] - 1086)/180*h)); T = (142, 1268)
    for i in range(5):        # long feathers, the lowest in front
        a = [(-22, 1192), (0, 1190), (28, 1180), (58, 1165), (88, 1145)][4 - i]; b = [(84, 1256), (108, 1262), (T), (150, 1250), (150, 1222)][4 - i]; n = np.array([-(b[1] - a[1]), b[0] - a[0]], float); n = n/np.linalg.norm(n)*17; a, b = np.array(a, float), np.array(b, float); d = b - a
        Q = [a - n, a + d*.7 - n, b, a + d*.75 + n*1.6, a + n*1.6]; c.fill(Q, LN); q = [lerp(np.array(p), a + d*.5, .05) for p in Q]; c.fill(q, BR); c.fill([a + n*.3, a + d*.8 + n*.3, a + d*.74 + n*1.5, a + n*1.5], BD, 1, .75); c.line([a - n*.5, a + d*.68 - n*.5], 3, BL, .8); c.line([a, b], 1, BD, .2)
    SH = lambda k: [(27 + (x - 27)*k, 1140 + (y - 1140)*k) for x, y in ((-60, 1070), (120, 1070), (92, 1160), (62, 1184), (28, 1206), (-6, 1186), (-60, 1176))]
    c.fill([(x, y + 4) for x, y in SH(1.05)], LN, 2, .8); c.fill(SH(1.03), LN); c.fill(SH(1), BR); c.line(SH(.97)[2:6], 2.6, BL, .4); c.fill(SH(.87), LN); c.fill(SH(.85), DK); c.fill([(-20, 1086), (85, 1086), (70, 1118), (-15, 1122)], DL, 5, .9); [(c.ell(x, y, 4.2, 4.2, LN), c.ell(x, y, 3, 3, BL)) for x, y in ((28, 1186), (76, 1150), (-14, 1160), (28, 1098))]
    c.at = lambda a, P, pts: [(a + x, P + y) for x, y in pts]; c.each = lambda a, fn: fn(a); gear(c, 28, 1142, 32); c.put()
    # ---- small islands
    def metal(isl, base=BR, dark=BD, lite=BL):
        x, y, w, h = ISL[isl]; c = C(isl, base); c.rect(-9, h*.62, w + 9, h + 9, dark, h*.07, .9); c.rect(-9, h*.10, w + 9, h*.34, lite, h*.05, .95); return c, w, h
    c, w, h = metal("ring")
    for i in range(6): c.rect(i*20 - 3, -9, i*20 + 5, h + 9, BL if i % 2 else BD, 2.5, .4)
    for y in (1, h - 1): c.line([(-9, y), (w + 9, y)], 1.6, LN)
    c.put(); c, w, h = metal("gold"); c.put(); c, w, h = metal("claw", hx("#8a6140"), hx("#54382a"), hx("#c08f60")); [c.rect(x, -9, x + 2, h + 9, LN, .2) for x in (52, 88)]; c.put()
    c = C("brow", BR); w, h = ISL["brow"][2:]; c.rect(-9, -9, w + 9, h*.33, BL, 1); c.rect(-9, h*.33, w + 9, h*.42, BS, .8); c.rect(-9, h*.74, w + 9, h + 9, BD, 3); c.rect(-9, h*.93, w + 9, h + 9, LN, .5)
    for i in range(4): c.line([(w*(.22 + .19*i), h*.88), (w*(.42 + .19*i), h*.60), (w*(.62 + .19*i), h*.48)], 1.3, LN, .2, .85); c.line([(w*(.22 + .19*i), h*.88 - 2), (w*(.42 + .19*i), h*.60 - 2)], 1, BS, .3, .7)
    c.put(); c = C("tail", DK); w, h = ISL["tail"][2:]
    for i in range(5):
        x0, x1 = w*i/5, w*(i + 1)/5; c.rect(x0 - (9 if i == 0 else 0), -9, x1 + 9, h + 9, LN); c.rect(x0 + (1 if i else -9), -9, x1 - 1 + (9 if i == 4 else 0), h + 9, DK); c.rect(x0 + 3, -9, x0 + 8, h*.9, DS, 1.5, .8); c.rect(x1 - 6, -9, x1 - 1.5, h + 9, DD, 1.5, .9); c.line([((x0 + x1)/2, 0), ((x0 + x1)/2, h)], 1, LN, .1, .8)
    c.rect(-9, h - 5, w + 9, h + 9, BR, .4); c.line([(-9, h - 5.6), (w + 9, h - 5.6)], 1.2, LN); c.rect(-9, -9, w + 9, 8, DD, 3, .8); c.put()
    c = C("knob", BR); c.ell(17, 17, 30, 30, BD); c.ell(17, 17, 15.5, 15.5, BR); c.ell(16, 15, 12, 11, BL, 1.5); c.ell(17, 17, 9.6, 9.6, LN); c.ell(17, 17, 8.4, 8.4, BR); c.line([(11.5, 22), (22.5, 12)], 3, LN); c.put()
    A.save(os.path.join(HERE, "medic_drone-g2.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_drone-g2_glow.png")); print("PAINTED")
if "--paint" in sys.argv: paint(); sys.exit()

nrm = lambda v: np.array(v, float)/np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
class Mesh:        # picture pixels: x its left, y back, z = MID - row
    def __init__(m): m.v, m.f, m.uv, m.flat = [], [], [], []
    def add(m, ids, uvs, flat):
        P = [np.array(m.v[i]) for i in ids]
        if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) > .05: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, ref, flat=False):       # faces look away from ref(point)
        n0 = len(m.f); key = {}; ids = []
        for r in pts:
            row = []
            for p in r:
                k = tuple(round(float(x), 2) for x in p)
                if k not in key: key[k] = len(m.v); m.v.append(k)
                row.append(key[k])
            ids.append(row)
        for r in range(len(pts) - 1):
            for i in range(len(pts[0]) - 1): a, b, c, d = ((ids[y][x], uvs[y][x]) for y, x in ((r, i), (r, i+1), (r+1, i+1), (r+1, i))); [m.add([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
        m.orient(n0, ref)
    def orient(m, n0, ref):
        tot = 0
        for f in m.f[n0:]: A, B, C = (np.array(m.v[i]) for i in f); q = (A + B + C)/3; tot += np.cross(B - A, C - A).dot(q - np.array(ref(q)))
        if tot < 0:
            for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]
    def tube(m, path, n, isl, u=(0, 1), turn=0, vv=None, flat=True, end=None):        # path: (x, y, z, radius); strip islands run along u, light on top
        P = [np.array(p[:3], float) for p in path]; rows, uvs = [], []; A = np.linspace(0, 360, n + 1) + turn
        for i, c in enumerate(P):
            t = nrm(P[min(i+1, len(P)-1)] - P[max(i-1, 0)]); s = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([0, -1., 0]); a = nrm(s - t*t.dot(s)); b = np.cross(t, a); rows.append([c + path[i][3]*(a*math.cos(math.radians(d)) + b*math.sin(math.radians(d))) for d in A])
            k = i/(len(P) - 1); uvs.append([uv(isl, lerp(*u, k), abs(1 - abs(1 - ((d % 360)/180)))*.9 + .05) if vv is None else uv(isl, j/n, vv[i]) for j, d in enumerate(A)])
        m.grid(rows, uvs, lambda q: min(((P[i] + (P[i+1] - P[i])*np.clip((q - P[i]).dot(P[i+1] - P[i])/max((P[i+1] - P[i]).dot(P[i+1] - P[i]), 1e-6), 0, 1)) for i in range(len(P) - 1)), key=lambda c: np.linalg.norm(c - q)), flat)
        if end: m.fan(rows[-1][:-1], end, P[0])
    def fan(m, ring, isl, inside):        # flat cap with a round picture
        c = np.mean(ring, 0); n0 = len(m.f); i0 = len(m.v); m.v += [tuple(p) for p in ring]; q = nrm(ring[0] - c); b = nrm(np.cross(nrm(c - np.array(inside)), q)); r = np.linalg.norm(ring[0] - c); U = [uv(isl, .5 + .5*(p - c).dot(q)/r, .5 + .5*(p - c).dot(b)/r) for p in ring]
        for i in range(1, len(ring) - 1): m.add([i0, i0 + i, i0 + i + 1], [U[0], U[i], U[i+1]], True)
        m.orient(n0, lambda q: inside)
def drone(lod):        # points as (x, picture row, y) are turned into picture pixels by Z
    m = Mesh(); far = lod == 2; Z = lambda x, row, y: np.array([x, y, MID - row], float)
    def skin(isl, pr, T, N):
        D = np.linspace(-180, 180, N + 1); m.grid([[(r*math.sin(math.radians(d)), y - r*math.cos(math.radians(d)), MID - P) for d in D] for P, r, y in T], [[uv(isl, d/360 + .5, pr.v(P)) for d in D] for P, r, y in T], lambda q: (0, T[len(T)//2][2], np.clip(q[2], MID - T[-1][0] + 60, MID - T[0][0] - 60) if T[-1][0] - T[0][0] > 120 else MID - T[len(T)//2][0]))
    skin("head", PH, [HEAD[0], (985, 106, -10), (1100, 78, -6)] if far else HEAD, 6 if far else 12)
    for s in (-1, 1):
        c = Z(52*s, 1030, -100); n = nrm([.30*s, -1, .34]); a = nrm(np.array([1, 0, 0]) - n*n[0]); b = np.cross(a, n); b = b if b[2] > 0 else -b; N = 5 if far else 10; A = [math.radians(d) for d in np.linspace(0, 360, N + 1) + 18]
        R = lambda r, h: [c + n*h + r*(a*math.cos(t) + b*math.sin(t)) for t in A]; U = lambda r: [uv("eye", .5 + .5*r/48*math.cos(t), .5 - .5*r/48*math.sin(t)) for t in A]; IN = lambda q: c - n*40
        if far: m.fan(R(50, 4)[:-1], "eye", c - n*40)
        else: m.grid([R(48, -24), R(48, 13)], [[uv("ring", i/N, v) for i in range(N + 1)] for v in (1, 0)], IN, False); m.grid([R(48, 13), R(32, 9)], [U(48), U(32)], IN, True); m.grid([R(32, 9), R(0, 20)], [U(32), U(0)], IN)
        # brow and horn: lower, upper and rear edge
        L = [(0, 1034, -128), (45, 992, -118), (90, 974, -68), (109, 951, -30), (127, 902, 16)]; Up = [(0, 1000, -119), (48, 960, -103), (85, 940, -56), (104, 929, -26), (127, 902, 16)]; B = [(0, 1004, -88), (44, 966, -72), (62, 957, -30), (70, 957, -2), (127, 902, 16)]
        P = lambda p: Z(p[0]*s, p[1], p[2]); k = [0, .28, .55, .78, 1]; ax = lambda q: np.mean([[P(e[i]) for e in (L, Up, B)] for i in [int(np.argmin([abs(abs(q[0]) - .5*(L[j][0] + L[j+1][0])) for j in range(4)]))] for i in (i, i + 1)], (0, 1)); J = (1, 4) if far else range(5)
        if far: L[1], Up[1], B[1] = (6, 1024, -128), (30, 958, -100), (60, 958, -30)
        m.grid([[P(L[i]), P(Up[i]), P(B[i])] for i in J], [[uv("brow", k[i], v) for v in (.88, .36, .04)] for i in J], ax, True); m.grid([[P(B[i]), P(L[i])] for i in J], [[uv("brow", k[i], v) for v in (.96, .82)] for i in J], ax, True)
        if not far:
            q = [P((88, 978, -66)), P((100, 950, -38)), P((82, 962, -30))]; t = P((130, 942, 4)); m.grid([q + q[:1], [t]*4], [[uv("brow", .5, v) for v in (.8, .4, .6, .8)], [uv("brow", 1, .6)]*4], lambda _: np.mean(q, 0), True)
            m.tube([(*Z(96*s, 1032, 8), 25), (*Z(116*s, 1032, 8), 22)], 6, "gold", end="knob")
    if far: m.tube([(*Z(0, 1040, -108), 18), (*Z(0, 1104, -132), 0)], 3, "gold")
    else: m.tube([(*Z(0, 1034, -106), 17), (*Z(0, 1066, -127), 13), (*Z(0, 1108, -130), 0)], 4, "gold", turn=45, vv=None)
    h = Z(0, 1045, -8); m.v = [tuple(h + 1.06*(np.array(p) - h)) for p in m.v]        # the head a little larger than drawn
    skin("body", PB, [(1090, 80, 0), (1180, 104, 18), BODY[-1]] if far else BODY, 5 if far else 10)
    for s in (-1, 1):
        # folded wing: front edge, ridge, rear edge
        F = [(92, 1100, 0), (99, 1142, -28), (103, 1188, -18), (110, 1226, 42), (112, 1264, 138)]; M = [(106, 1090, 25), (143, 1136, 22), (143, 1184, 38), (131, 1222, 78), (112, 1264, 138)]; B = [(90, 1100, 50), (86, 1132, 76), (88, 1172, 96), (98, 1210, 122), (112, 1264, 138)]
        P = lambda p: Z(p[0]*s, p[1], p[2]); W = lambda p: uv("wing", (p[2] + 32)/170, (p[1] - 1086)/180); IN = lambda q: (60*s, q[1], q[2])
        if far: m.grid([[P(M[0]), P(F[1])], [P((126, 1165, 98)), P(M[4])]], [[W(M[0]), W(F[1])], [W((0, 1165, 98)), W(M[4])]], IN, True)
        else: m.grid([[P(e[i]) for e in (F, M, B)] for i in range(5)], [[W(e[i]) for e in (F, M, B)] for i in range(5)], IN); m.grid([[P(F[i]), P(B[i])] for i in range(5)], [[W(F[i]), W(B[i])] for i in range(5)], lambda q: (200*s, q[1], q[2]))
        # leg and toes
        if far: m.tube([(*Z(42*s, 1222, 36), 22), (*Z(58*s, 1340, -10), 0)], 3, "claw", (0, .6))
        else:
            m.tube([(*Z(50*s, 1248, 46), 15), (*Z(56*s, 1316, 20), 9)], 3, "claw", (0, .55)); m.tube([(*Z(56*s, 1318, 16), 10), (*Z(58*s, 1340, 68), 0)], 3, "claw", (.4, 1))
            for d in (-1, 0, 1): m.tube([(*Z(56*s + 5*d, 1320, 24), 9), (*Z(56*s + 21*d, 1317, -14), 9), (*Z(56*s + 30*d, 1342, -42 + 6*abs(d)), 0)], 3, "claw", (.38, 1))
        # rotor
        c = Z(221*s, 1066, 62); up = nrm([-.12*s, -.20, 1]); a = nrm(np.cross([0, 1, 0], up)); b = np.cross(up, a); n = 6 if far else 10; A = np.linspace(0, 360, n + 1); ring = lambda r, h: [c + up*h + r*(a*math.cos(math.radians(d)) + b*math.sin(math.radians(d))) for d in A]; IN = lambda q: c
        if far: m.fan(ring(86, 5)[:-1], "discT", c - up*30); m.fan(ring(86, -5)[:-1], "discB", c + up*30); m.tube([(*Z(80*s, 1125, 50), 14), (*(c - a*70*np.sign(a[0])*s), 0)], 3, "gold")
        else:
            m.grid([ring(86, 13), ring(86, -13)], [[uv("ring", i/n, v) for i in range(n + 1)] for v in (0, 1)], IN); m.grid([ring(86, 13), ring(74, 13)], [[uv("gold", i/n, v) for i in range(n + 1)] for v in (.2, .3)], lambda q: q - up*20, True); m.grid([ring(74, 13), ring(74, -2)], [[uv("ring", i/n, v) for i in range(n + 1)] for v in (.4, 1)], lambda q: q + (q - c), True); m.fan(ring(74, -2)[:-1], "discT", c - up*30); m.fan(ring(86, -13)[:-1], "discB", c)
            m.tube([(*Z(78*s, 1122, 52), 10), (*(c - np.array([s, 0, 0])*82 - up*4), 8)], 4, "gold")
    e = [(-62, 1284, 184), (-32, 1296, 200), (0, 1304, 210), (32, 1296, 200), (62, 1284, 184)]; r = [(x*.55, 1212 - (6 if abs(x) < 40 else 0), 92) for x, _, _ in e]; J = (0, 4) if far else range(5)
    for d in (0, 1): m.grid([[Z(*t[j]) + (0, 0, -9*d*(t is r)) for j in J] for t in (r, e)], [[uv("tail", j/4, v) for j in J] for v in (0, 1)], lambda q: q + (0, -30, -60 if d == 0 else 60), True)
    K = WIDTH/(max(p[0] for p in m.v) - min(p[0] for p in m.v)); m.v = [tuple(K*np.array(p)) for p in m.v]; return m

import bpy
from mathutils import Vector as V
def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_medic_drone_g2"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True; t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image, e.image = (bpy.data.images.load(os.path.join(HERE, f)) for f in ("medic_drone-g2.png", "medic_drone-g2_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5; obs = []
    for lod, name, mx in ((0, "medic_drone_g2_hq", 700), (2, "medic_drone_g2_hq_lod2", 84)):
        M = drone(lod); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}; me = bpy.data.meshes.new(name); me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob); P = np.array([v.co for v in me.vertices]); print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(3), "to", P.max(0).round(3), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "drone-g2.blend"), compress=True); print("SAVED")
    if "--nosheet" in sys.argv: return
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = .60; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False; N = 560; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod, zoom in ((0, 0, 0, .6), (90, 0, 0, .6), (180, 0, 0, .6), (0, 89.9, 0, .6), (-35, 25, 0, .6), (145, 35, 0, .6), (-35, 25, 1, .6), (-20, 55, 0, 1.8)):
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; cam.data.ortho_scale = zoom; q, e = math.radians(az), math.radians(el); d = V((math.sin(q)*math.cos(e), -math.cos(q)*math.cos(e), math.sin(e))); cam.location = V((0, .02, 0)) + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k)*math.cos(f), -math.cos(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([88, 98, 120])/255*(1 - al), np.ones_like(al)], 2))
    os.remove(p); S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
main()
