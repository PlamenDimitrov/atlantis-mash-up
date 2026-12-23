"""Shapes of the Mage's head, hair and tiara, traced from game/inspiring images/mage/mage face.jpeg.
Points are (X, D, P): X = picture pixels from the middle of the face (+ is her left), D = pixel column in the side view
(depth), P = pixel row (both views share it). cm() turns them into centimetres on the game's skeleton."""
import math
import numpy as np
K = .0700
def cm(p): return (p[0] * K, 3.0 + (p[1] - 1000) * K, 171.3 - (p[2] - 82) * K)
def ip(rows, x): return float(np.interp(x, [r[0] for r in rows], [r[1] for r in rows]))
def smooth(rows, x):        # Catmull-Rom through the key points
    k = [r[0] for r in rows]; v = [r[1] for r in rows]; x = min(max(x, k[0]), k[-1]); i = min(max(int(np.searchsorted(k, x)) - 1, 0), len(k) - 2)
    t = (x - k[i]) / (k[i + 1] - k[i]); h = k[i + 1] - k[i]
    m = lambda j: (v[min(j + 1, len(v) - 1)] - v[max(j - 1, 0)]) / (k[min(j + 1, len(k) - 1)] - k[max(j - 1, 0)])
    return (2*t**3 - 3*t*t + 1) * v[i] + (t**3 - 2*t*t + t) * h * m(i) + (-2*t**3 + 3*t*t) * v[i + 1] + (t**3 - t*t) * h * m(i + 1)
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)

# ---- texture islands: x, y, w, h in pixels from the top left of the 1024 atlas
ISL = {"face": (8, 8, 624, 688), "mantle": (8, 712, 388, 216), "band": (8, 944, 388, 68), "dark": (412, 712, 84, 84), "gem": (412, 812, 84, 84),
       "ear": (512, 712, 120, 150), "neck": (412, 912, 220, 100)}
for i in range(6): ISL[f"lock{i}"] = (652 + 124 * (i % 3), 8 + 512 * (i // 3), 108, 490)
def uv(isl, u, v):
    x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)

# ---- face
WID = [(150, 60), (165, 74), (180, 83), (200, 91), (230, 98), (260, 103), (290, 108), (320, 110.5), (350, 109), (385, 103), (410, 93), (430, 80), (450, 64), (460, 55), (470, 44), (480, 27), (485, 14)]
FRONT = [(150, 850), (165, 836), (180, 826), (200, 816), (220, 809), (240, 804.5), (260, 801.5), (278, 801), (290, 803), (302, 807.5), (314, 811), (330, 813), (350, 813), (375, 812), (390, 809), (400, 806.5), (408, 803), (413, 801.5), (419, 805), (424, 811.5), (431, 810), (438, 813), (444, 821), (451, 825.5), (460, 828), (470, 832), (478, 839), (485, 850)]
NOSE = [(310, 0), (320, 2), (330, 5), (340, 10), (350, 16.5), (360, 24), (368, 29.5), (375, 31), (381, 29), (388, 19), (394, 8), (400, 0)]
NSIG = [(310, 9), (350, 10), (372, 12), (386, 16), (396, 16)]
JAW = [(150, 930), (200, 950), (300, 965), (385, 968), (410, 957), (435, 938), (458, 908), (470, 884), (480, 862), (485, 852)]
PTOP, PBOT, USIDE = 160, 485, 1.22
def soften(rows, a, b):
    q = np.arange(rows[0][0], rows[-1][0] + 1); v = np.array([smooth(rows, x) for x in q]); k = np.exp(-(np.arange(-30, 31) / 11) ** 2 / 2); k /= k.sum(); w = np.convolve(np.pad(v, 30, 'edge'), k, 'valid')
    return [(int(x), float(lerp(o, n, sst(a - 30, a, x) * (1 - sst(b - 20, b, x))))) for x, o, n in zip(q, v, w)]
def lerp(a, b, t): return a + (b - a) * t
WID, JAW = soften(WID, 330, 462), soften(JAW, 330, 462)
def face_pt(u, P):
    """u: -1..1 across the front to the jaw line; beyond that the side of the head goes back under the hair."""
    W, F, J = smooth(WID, P), smooth(FRONT, P), smooth(JAW, P); a = min(abs(u), 1); s = 1 if u >= 0 else -1; X = W * a
    D = J - (J - F) * max(0, 1 - a ** 2.2) ** .43
    if 306 < P < 402: D -= smooth(NOSE, P) * math.exp(-(X / ip(NSIG, P)) ** 2)
    D += 4.5 * math.exp(-((X - 58) / 26) ** 2 - ((P - 318) / 15) ** 2)
    if abs(u) > 1: k = (abs(u) - 1) / (USIDE - 1); D += 60 * k; X -= 4 * k
    return (s * X, D, P)
UCOL = [0, .055, .13, .22, .36, .52, .70, .86, .96, 1.0]
PROW = [160, 185, 210, 235, 258, 278, 296, 312, 328, 344, 357, 367, 375, 383, 391, 398, 406, 414, 423, 432, 441, 452, 465, 477, 485]
_us = np.linspace(0, USIDE, 200); _q = np.array([face_pt(x, 330) for x in _us]); _q[:, 1] += 0
_s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_q[:, 0]), np.diff(_q[:, 1]) * .55))]); _s /= _s[-1]
_s = .5 * _s + .5 * _s ** 1.0
def u2s(u): return .5 + .5 * math.copysign(float(np.interp(abs(u), _us, _s)), u)
def s2u(s): a = np.abs(np.asarray(s) * 2 - 1); return np.sign(np.asarray(s) - .5) * np.interp(a, _s, _us)
def p2v(P): return (P - PTOP) / (PBOT - PTOP)
def face_uv(u, P): return uv("face", u2s(u), p2v(P))

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat = [], [], [], [], []
    def vert(m, p, w): m.v.append(p); m.w.append(w); return len(m.v) - 1
    def grid(m, pts, uvs, wf, closed=False, flip=False, flat=False, out=None, sign=1):
        n0 = len(m.f); ids = [[m.vert(p, wf(p)) for p in r] for r in pts]; n = len(pts[0])
        for r in range(len(pts) - 1):
            for i in range(n if closed else n - 1):
                j = (i + 1) % n; j2 = i + 1; q = [(ids[r][i], uvs[r][i]), (ids[r][j], uvs[r][j2]), (ids[r+1][j], uvs[r+1][j2]), (ids[r+1][i], uvs[r+1][i])]
                if flip: q = q[::-1]
                a, b, c, d = q; P = [np.array(cm(m.v[k[0]])) for k in q]
                for t in (((a, b, c), (a, c, d)) if np.linalg.norm(P[0] - P[2]) <= np.linalg.norm(P[1] - P[3]) else ((a, b, d), (b, c, d))):
                    A, B, C = (np.array(cm(m.v[k[0]])) for k in t)
                    if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append([k[0] for k in t]); m.uv.append([k[1] for k in t]); m.flat.append(flat)
        if out: m.orient(n0, out, sign)
        return ids
    def orient(m, n0, out, sign=1):        # turn the new faces so that they look away from the point 'out'
        o = np.array(cm(out)); tot = 0
        for f in m.f[n0:]: A, B, C = (np.array(cm(m.v[i])) for i in f); tot += np.cross(B - A, C - A).dot((A + B + C) / 3 - o)
        if tot * sign < 0:
            for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]
    def face(m, idx, uvs, flat=False):
        for i in range(1, len(idx) - 1): m.f.append([idx[0], idx[i], idx[i+1]]); m.uv.append([uvs[0], uvs[i], uvs[i+1]]); m.flat.append(flat)

HEAD = lambda p: {"head": 1.0}
def z_of(p): return cm(p)[2]
def w_neck(p):
    z = z_of(p); k = [("neck_01", 137.15), ("neck_02", 140.9), ("head", 144.54)]
    if z <= k[0][1]: return {"neck_01": 1.0}
    for (a, za), (b, zb) in zip(k, k[1:]):
        if z <= zb: t = (z - za) / (zb - za); return {a: 1 - t, b: t}
    return {"head": 1.0}
def w_hair(p): k = .92 * sst(144.5, 126, z_of(p)); return {"head": 1 - k, "spine_05": k} if k > .01 else {"head": 1.0}

NECK = [(432, 58, 60, 985), (500, 61.5, 64, 981), (530, 62.5, 64.5, 980), (560, 66, 66, 979)]      # P, half width, half depth, centre
def neck_pt(deg, P, k=1):
    w, d, c = (ip([(r[0], r[i]) for r in NECK], P) for i in (1, 2, 3)); q = math.radians(deg); return (w * k * math.sin(q), c - d * k * math.cos(q), P)

def skin(m, lod):
    far = lod == 2; us = [0, .5, 1.0] if far else UCOL; us = [-u for u in reversed(us[1:])] + us; rows = [165, 240, 304, 375, 423, 485] if far else PROW
    m.grid([[face_pt(u, P) for u in us] for P in rows], [[face_uv(u, P) for u in us] for P in rows], HEAD, out=(0, 985, 330))
    if not far:
        rs = [P for P in rows if P <= 391]
        for s in (-1, 1): m.grid([[face_pt(s * u, P) for u in (1.0, USIDE)] for P in rs], [[face_uv(s * u, P) for u in (1.0, USIDE)] for P in rs], HEAD, out=(0, 985, 330))
        low = [P for P in rows if P >= 391]; chain = [face_pt(-USIDE, 391)] + [face_pt(-1, P) for P in low[:-1]] + [face_pt(u, 485) for u in us[::3]] + [face_pt(1, P) for P in reversed(low[:-1])] + [face_pt(USIDE, 391)]
        n = len(chain); th = [lerp(-125, 125, i / (n - 1)) for i in range(n)]
        inn = [neck_pt(t, 452 + 38 * max(0, math.cos(math.radians(t))) ** .8, .93) for t in th]; mid = [tuple(lerp(a[k], b[k], .55) + (0, 0, 1.5)[k] for k in range(3)) for a, b in zip(chain, inn)]
        nu = lambda t: .5 + t / 360
        m.grid([chain, mid, inn], [[uv("neck", nu(t), v) for t in th] for v in (0, .10, .22)], HEAD, out=(0, 940, 250))
    N = 5 if far else 16; dg = [360 * i / N - 180 for i in range(N + 1)]; rs = [415, 590] if far else [440, 500, 535, 590]
    m.grid([[neck_pt(d, P) for d in dg[:-1]] for P in rs], [[uv("neck", .5 + d / 360, .30 + .70 * (P - 440) / 120) for d in dg] for P in rs], w_neck, closed=True, out=(0, 981, 500))
    if far: return
    for s in (-1, 1):           # ears
        o = [(math.cos(q), math.sin(q)) for q in (2 * math.pi * i / 10 for i in range(10))]; c = lambda a, b, k, h: (s * (103 + h + 9 * max(0, a) * k), 992 + 25 * a * k + 3 * b, 346 + (40 if b < 0 else 40) * b * k)
        rr = [[c(a, b * (1 - .18 * (b > 0) * abs(a)), k, h) for a, b in o] for k, h in ((.92, -6), (1.0, 7), (.72, 8), (.40, 3))]
        U = lambda a, b, k: uv("ear", .5 + .47 * a * k, .5 + .47 * b * k); uu = [[U(a, b, k) for a, b in o + o[:1]] for k in (.97, 1.0, .72, .40)]
        n0 = len(m.f); ids = m.grid(rr, uu, HEAD, closed=True); m.face(ids[-1][::-1], uu[-1][:-1][::-1]); m.orient(n0, (s * 60, 992, 346))
def lerp(a, b, t): return a + (b - a) * t

# ---- hair: one mantle from the crown over the back, with big locks on it
HALF = [(96, 40), (106, 78), (125, 108), (150, 130), (180, 146), (215, 155), (260, 164), (310, 172), (360, 168), (410, 168), (480, 200), (545, 224), (605, 214), (655, 188), (710, 176), (765, 168), (820, 140), (880, 112)]
BACK = [(96, 1020), (106, 1052), (125, 1082), (150, 1105), (180, 1124), (215, 1139), (260, 1147), (310, 1150), (360, 1157), (410, 1172), (480, 1208), (550, 1250), (610, 1262), (670, 1244), (730, 1220), (790, 1224), (880, 1250)]
FRNT = [(96, 880), (106, 846), (125, 820), (150, 809), (180, 808), (215, 814), (260, 850), (900, 850)]

CY = 985
def mantle_pt(deg, P, off=0):
    q = math.radians(deg); w = smooth(HALF, P) + off; s, c = math.sin(q), math.cos(q); f = CY - smooth(FRNT, P) + off if P < 262 else 135; b = smooth(BACK, P) - CY + off
    X = w * math.copysign(abs(s) ** .9, s); D = CY - (f if c > 0 else b) * math.copysign(abs(c) ** .9, c)
    Q = P
    if P < 160: Q = P + (15 * sst(5, 70, X) - 6 * sst(10, -60, X)) * sst(160, 100, P) + 9 * math.exp(-((X - 43) / 14) ** 2) * sst(975, 860, D)     # two mounds and the parting
    return (X, D, Q - 9 * (1 - sst(96, 122, P)))        # a round crown
def hem(deg):       # lower edge: long at the back, short at the sides, in points
    d = abs(deg); return lerp(640, 845, sst(125, 178, d)) + 16 * math.cos(math.radians(deg * 11))
def wave(deg, t): return 7 * math.sin(math.radians(deg * 7) + 9 * t) * sst(.35, .9, t)
def mantle(m, lod):
    far = lod == 2; C = 6 if far else 22; T = [0, .10, .24, .45, .72, 1] if far else [0, .033, .066, .095, .122, .150, .180, .215, .255, .30, .35, .41, .48, .56, .65, .75, .87, 1]; rows, uvs = [], []
    for t in T:
        r, ur = [], []
        for i in range(C + 1):
            f = i / C; P0 = 96 + (640 - 96) * t; (oL, rL), (oR, rR) = edge(1, P0), edge(-1, P0); g = 2 * f if f <= .5 else 2 - 2 * f; o = oL if f <= .5 else oR; o2 = edge(1 if f <= .5 else -1, 240)[0] * (P0 - 96) / 144 if P0 < 240 else o; d = lerp(lerp(o2, 180, g), lerp(o, 180, g), max(0, 1 - 3 * g)); d = d if f <= .5 else 360 - d; P = 96 + (hem(d if d <= 180 else d - 360) - 96) * t
            p = mantle_pt(d, P, wave(d, t) + (6 if far else 0))
            for da, rad in ((d - oL, rL), (360 - oR - d, rR)):      # run smoothly into the bang
                k = (1 - sst(0, 45, da)) * sst(155, 176, P0) * (1 - sst(346, 420, P0)); h = math.hypot(p[0], p[1] - CY); g = lerp(1, rad / h, k); p = (p[0] * g, CY + (p[1] - CY) * g, p[2])
            r.append(p); ur.append(uv("mantle", abs(2 * f - 1), t))
        if not far and t >= .48:       # flat pairs of panels low down, so that the lining behind never crosses them
            for i in range(1, C, 2): r[i] = tuple((a + b) / 2 for a, b in zip(r[i - 1], r[i + 1]))
        rows.append(r); uvs.append(ur)
    ids = m.grid(rows, uvs, w_hair, out=(0, CY, 400)); n0 = len(m.f)
    if far:
        c = m.vert((10, 955, 84), HEAD(0)); [m.face([c, ids[0][i], ids[0][i + 1]], [uv("mantle", .5, 0)] * 3) for i in range(C)]; return m.orient(n0, (0, CY, 300))
    c = m.vert((10, 950, 82), HEAD(0))
    for i in range(C): m.face([c, ids[0][i], ids[0][i + 1]], [uv("mantle", abs(2 * (i + .5) / C - 1), 0), uvs[0][i], uvs[0][i + 1]])
    m.orient(n0, (0, CY, 300))
    inner = [r[::2] for r, t in zip(rows, T) if t in (.15, .215, .30, .41) or t >= .48]; inner = [[p if i in (0, len(r) - 1) else (p[0] * .93, CY + (p[1] - CY) * .93 - 3, p[2]) for i, p in enumerate(r)] for r in inner]; inner[-1] = rows[-1][::2]
    m.grid(inner, [[uv("dark", i / 11, j / len(inner)) for i in range(len(r))] for j, r in enumerate(inner)], w_hair, out=(0, CY, 400), sign=-1)

def catmull(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
def lock(m, pts, isl, rings, thick=.42, sec=8, mirror=False):
    """pts: (X, D, P, half width). A flat soft lock that follows the head; the tip is a point."""
    q = catmull(pts, 90); k = np.exp(-(np.arange(-15, 16) / 4.5) ** 2 / 2); k /= k.sum(); ext = np.concatenate([2 * q[0] - q[15:0:-1], q, 2 * q[-1] - q[-2:-17:-1]]); q = np.stack([np.convolve(ext[:, c], k, "valid") for c in range(4)], 1)      # no corners
    a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]); a /= a[-1]; q = np.stack([np.interp(np.linspace(0, 1, rings), a, q[:, c]) for c in range(4)], 1); rows, uvs = [], []
    ang = {8: [180, 135, 90, 45, 0, -50, -130], 6: [180, 120, 60, 0, -90], 3: [180, 90, 0]}[sec]; A = [math.radians(a) for a in ang]
    prev = None
    for i, c in enumerate(q):
        t = q[min(i + 1, rings - 1)][:3] - q[max(i - 1, 0)][:3]; t /= np.linalg.norm(t); o = np.array([c[0], c[1] - CY, min(0, c[2] - 300) * .8]); o -= t * o.dot(t); o /= np.linalg.norm(o)
        s = np.cross(t, o); w = max(c[3], .6); h = w * thick if w > 14 else w * lerp(.8, thick, w / 14)
        rows.append([tuple(c[:3] + s * w * math.cos(a) + o * h * math.sin(a) * (1 if math.sin(a) > 0 else .55)) for a in A])
        U = [.5 - .5 * math.cos(a) for a in A]; U = [1 - u for u in U] if mirror else U; uvs.append([uv(isl, u, i / (rings - 1)) for u in U + U[:1]])
    # the ring runs clockwise or not depending on the frame: test one face
    a, b, c = (np.array(rows[1][0]), np.array(rows[1][1]), np.array(rows[2][1])); A3 = [np.array(cm(x)) for x in (a, b, c)]; n = np.cross(A3[1] - A3[0], A3[2] - A3[0]); cen = np.mean([cm(x) for x in rows[1]], 0)
    ids = m.grid(rows, uvs, w_hair, closed=True, flip=n.dot(A3[0] - cen) < 0)
    return ids
SWOOP_R = [(28, 818, 180, 16), (-4, 812, 146, 22), (-46, 820, 162, 32), (-82, 842, 210, 39), (-108, 872, 256, 41), (-130, 915, 292, 40), (-154, 962, 316, 37), (-166, 1006, 346, 37), (-160, 1036, 400, 38), (-176, 1054, 450, 37), (-216, 1064, 498, 33), (-244, 1064, 548, 22), (-226, 1060, 598, 10), (-198, 1056, 612, 1)]
SWOOP_L = [(26, 818, 180, 17), (56, 812, 150, 22), (90, 832, 166, 31), (110, 856, 212, 38), (126, 884, 258, 40), (143, 922, 294, 39), (160, 966, 318, 36), (170, 1008, 348, 36), (163, 1036, 402, 37), (180, 1054, 454, 36), (221, 1064, 502, 32), (247, 1064, 552, 21), (228, 1060, 602, 10), (200, 1056, 616, 1)]
LONG_L = [(142, 1012, 335, 14), (143, 1000, 395, 24), (134, 972, 442, 29), (108, 930, 492, 30), (114, 893, 540, 28), (147, 872, 584, 21), (138, 858, 626, 12), (102, 852, 638, 1)]
LONG_R = [(2 - x, D, P + 6 * (P > 500), w) for x, D, P, w in LONG_L]
WISP = [(112, 962, 300, 12), (112, 966, 335, 11), (109, 958, 362, 6), (106, 946, 384, 1)]
def edge(side, P):        # where the hair mass ends: under the middle of the bang, below it behind the ear
    q = (SWOOP_L if side > 0 else SWOOP_R)[1:8]; pk = [(k[2], k[0], k[1]) for k in q]
    if P <= pk[-1][0]: X, D = ip([(k[0], k[1]) for k in pk], P), ip([(k[0], k[2]) for k in pk], P)
    else: X, D = side * lerp(156, 142, sst(346, 420, P)), lerp(1007, 1032, sst(346, 420, P))
    return abs(math.degrees(math.atan2(X, CY - D))) * sst(158, 179, P) + 30 * sst(480, 620, P), math.hypot(X, D - CY)
def back_lock(x, tip, s, w):
    r = []
    for t in (0, .14, .32, .5, .68, .84, 1):
        P = lerp(235, tip, t); X = x / 158 * smooth(HALF, min(P, 860)) + s * 30 * math.sin(8.6 * t + .4) * sst(.1, .5, t); q = math.acos(max(-1, min(1, X / (smooth(HALF, min(P, 870)) + 4))))
        D = CY + (smooth(BACK, min(P, 870)) - CY) * abs(math.sin(q)) ** .9 + 5 + 14 * sst(.85, 1, t); r.append((X, D, P, [6, 24, 30, 32, 29, 19, 1][[0, .14, .32, .5, .68, .84, 1].index(t)] * w))
    return r
BACKS = [(-122, 770, 1, 1.0), (122, 785, -1, 1.0), (-64, 850, -1, 1.15), (66, 862, 1, 1.15), (0, 905, 1, 1.25)]

def head(lod):
    m = Mesh(); skin(m, lod); mantle(m, lod)
    if lod == 2:
        for p, i in ((SWOOP_R, 0), (SWOOP_L, 1)): lock(m, [p[1], p[3], p[7], p[12]], f"lock{i}", 4, .75, 3)
        return m
    lock(m, SWOOP_R, "lock0", 18, .40); lock(m, SWOOP_L, "lock1", 18, .40); lock(m, LONG_R, "lock2", 13, .5, 6); lock(m, LONG_L, "lock3", 13, .5, 6)
    for q in (-1, 1): lock(m, [(q * a, b, c, d) for a, b, c, d in WISP], "lock4", 4, .3, 3)
    for (x, t, s, w), i in zip(BACKS, (4, 5, 2, 3, 5)): lock(m, back_lock(x, t, s, w), f"lock{i}", 11, .34, 6, s < 0)
    return m

# ---- tiara: (arc position, X, D, bottom row, top row) from the middle of the brow to the back of the head
BAND = [(12, None, 262, 224), (24, None, 253, 219), (40, None, 246, 211), (60, None, 242.5, 206.5), (82, None, 241, 206), (104, 868, 239, 206), (137, 902, 237, 206), (157, 948, 232, 200), (161, 985, 229, 190), (161, 1015, 229, 199), (157, 1055, 232, 204), (141, 1100, 240, 214), (100, 1136, 250, 224), (52, 1151, 257, 231), (0, 1155, 268, 243)]
def skin_d(X, P): W = smooth(WID, P); return face_pt(min(.999, X / W), P)[1]
def band_pts(s):
    r = []
    for X, D, b, t in BAND: r.append([(s * X, (D if D else skin_d(X, P) - 4), P) for P in (b, t)] + [D is None])
    return r
def helm(lod):
    m = Mesh(); far = lod == 2; h = band_pts(1); keep = [0, 3, 5, 8, 11, 14] if far else range(len(h))
    for s in (-1, 1):
        rows, uvs = [], []
        for i in keep:
            (b, t, sk) = band_pts(s)[i]; a = i / (len(h) - 1); cx, cy = 0, CY; e = lambda p, o: (p[0] * (1 + o / 160), CY + (p[1] - CY) * (1 + o / 160), p[2])
            rows.append([e(b, 1), e(t, 1)] if far else [e(b, -4), e(b, 2), e(t, 2), e(t, -4)]); uvs.append([uv("band", a, v) for v in ((1, 0) if far else (1, .97, .03, 0, 1))])
        m.grid(rows, uvs, HEAD, flip=s > 0, closed=not far)
        if far: m.grid(rows, uvs, HEAD, flip=s < 0)
    d0 = skin_d(0, 240); G = lambda x, P, d: (x, d0 - d, P); hexa = [(0, 203), (13, 222), (22, 240), (13, 260), (0, 279), (-13, 260), (-22, 240), (-13, 222)]; dia = [(0, 216), (7.5, 228.5), (15, 241), (7.5, 253.5), (0, 266), (-7.5, 253.5), (-15, 241), (-7.5, 228.5)]
    if far: hexa, dia = hexa[::2], dia[::2]
    n = len(hexa); fu = [(.5, 1), ] ; rim = [[G(x, P, 1) for x, P in hexa], [G(lerp(x, a, .55), lerp(P, b, .55), 11) for (x, P), (a, b) in zip(hexa, dia)], [G(a, b, 8) for a, b in dia]]
    if far: rim = rim[1:] if False else [rim[0], rim[2]]
    vv = (.98, .72, .55) if not far else (.9, .6)
    m.grid(rim, [[uv("band", .02 + .10 * abs(1 - 2 * ((i / n * 2) % 1)), v) for i in range(n + 1)] for v in vv], HEAD, closed=True, out=(0, CY, 240)); n0 = len(m.f)
    c = (0, d0 - 15, 241); U = lambda x, P: uv("gem", .5 + x / 32, .5 + (P - 241) / 52); ids = [[m.vert(p, HEAD(0)) for p in (G(a[0], a[1], 8), G(b[0], b[1], 8), c)] for a, b in zip(dia, dia[1:] + dia[:1])]
    for (a, b, k), p, q in zip(ids, dia, dia[1:] + dia[:1]): m.face([a, b, k], [U(*p), U(*q), U(0, 241)], True)
    m.orient(n0, (0, CY, 240)); return m
