"""Shapes of the Medic's head, black hair with braids and headphones (from the Mage's head; picture: medic/medic skin.webp).
Points are (X, D, P): X = picture pixels from the middle of the face (+ is her left), D = pixel column in the side view
(depth), P = pixel row (both views share it). cm() turns them into centimetres on the game's skeleton."""
import math
import numpy as np
K = .0700
def cm(p): return (p[0] * K, 3.0 + (p[1] - 1000) * K, 168.4 - (p[2] - 82) * K)
def ip(rows, x): return float(np.interp(x, [r[0] for r in rows], [r[1] for r in rows]))
def smooth(rows, x):        # Catmull-Rom through the key points
    k = [r[0] for r in rows]; v = [r[1] for r in rows]; x = min(max(x, k[0]), k[-1]); i = min(max(int(np.searchsorted(k, x)) - 1, 0), len(k) - 2)
    t = (x - k[i]) / (k[i + 1] - k[i]); h = k[i + 1] - k[i]
    m = lambda j: (v[min(j + 1, len(v) - 1)] - v[max(j - 1, 0)]) / (k[min(j + 1, len(k) - 1)] - k[max(j - 1, 0)])
    return (2*t**3 - 3*t*t + 1) * v[i] + (t**3 - 2*t*t + t) * h * m(i) + (-2*t**3 + 3*t*t) * v[i + 1] + (t**3 - t*t) * h * m(i + 1)
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)

# ---- texture islands: x, y, w, h in pixels from the top left of the 1024 atlas
ISL = {"face": (8, 8, 624, 688), "mantle": (8, 712, 388, 216), "band": (8, 944, 388, 68), "dark": (412, 712, 84, 84), "gem": (412, 812, 84, 84),
       "strap": (512, 712, 50, 188), "yoke": (578, 712, 54, 90), "neck": (412, 912, 220, 100), "braid": (776, 520, 108, 490), "cup": (900, 520, 108, 108), "side": (900, 644, 108, 200), "leaf": (900, 860, 108, 60)}
for i in range(4): ISL[f"lock{i}"] = (652 + 124 * (i % 3), 8 + 512 * (i // 3), 108, 490)
def uv(isl, u, v):
    x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)

# ---- face
WID = [(150, 60), (165, 74), (180, 83), (200, 91), (230, 98), (260, 103), (290, 108), (320, 110.5), (350, 109), (385, 107), (410, 101), (430, 90), (450, 73), (460, 61), (470, 48), (480, 29), (485, 15)]
FRONT = [(150, 850), (165, 836), (180, 826), (200, 816), (220, 809), (240, 804.5), (260, 801.5), (278, 801), (290, 803.5), (302, 808), (314, 811.5), (330, 813.5), (350, 813.5), (375, 812), (390, 810.5), (399, 811.5), (411, 813), (422, 814.5), (433, 816.5), (447, 820), (457, 824.5), (464, 828), (471, 832), (477, 837), (481, 842), (485, 850)]
# lips and chin stand out from that only round the mouth, MSIG wide; with FRONT and NOSE they give the profile traced from medic face.webp
MOUTH = [(390, 0), (399, 4.5), (405, 5.5), (411, 9), (417, 10.5), (422, 9), (427, 4.5), (433, 5.5), (440, 7.5), (447, 7), (452, 3), (457, 1), (464, 2.5), (471, 6), (477, 8), (481, 7), (485, 3)]
MSIG = [(390, 9), (400, 11), (411, 26), (420, 31), (428, 34), (440, 25), (450, 23), (460, 26), (475, 28), (485, 18)]
NOSE = [(318, 0), (326, 1), (337, 3), (342, 5), (347, 7.5), (352, 10.5), (358, 14.5), (363, 19), (368, 23), (373, 26), (378, 27.5), (383, 26), (389, 21), (394, 13.5), (399, 4), (403, 0)]
NSIG = [(310, 9), (350, 10), (372, 12), (386, 16), (396, 16)]
JAW = [(150, 930), (200, 950), (300, 965), (385, 968), (410, 959), (435, 944), (458, 924), (470, 903), (480, 876), (485, 856)]
PTOP, PBOT, USIDE = 160, 485, 1.22
def soften(rows, a, b):
    q = np.arange(rows[0][0], rows[-1][0] + 1); v = np.array([smooth(rows, x) for x in q]); k = np.exp(-(np.arange(-30, 31) / 11) ** 2 / 2); k /= k.sum(); w = np.convolve(np.pad(v, 30, 'edge'), k, 'valid')
    return [(int(x), float(lerp(o, n, sst(a - 30, a, x) * (1 - sst(b - 20, b, x))))) for x, o, n in zip(q, v, w)]
def lerp(a, b, t): return a + (b - a) * t
WID, JAW = soften(WID, 330, 462), soften(JAW, 330, 462)
def face_pt(u, P):
    """u: -1..1 across the front to the jaw line; beyond that the side of the head goes back under the hair."""
    W, F, J = smooth(WID, P), smooth(FRONT, P), smooth(JAW, P); a = min(abs(u), 1); s = 1 if u >= 0 else -1; X = W * a
    k = sst(275, 325, P); D = J - (J - F) * max(0, 1 - a ** lerp(2.2, 1.9, k)) ** lerp(.43, .475, k)      # rounder from the eyes down, so eyes and mouth wrap round in the side view
    if 306 < P < 402: D -= smooth(NOSE, P) * math.exp(-(X / ip(NSIG, P)) ** 2)
    if P > 390: D -= smooth(MOUTH, P) * math.exp(-(X / ip(MSIG, P)) ** 2)
    D += 4.5 * math.exp(-((X - 58) / 26) ** 2 - ((P - 318) / 15) ** 2)
    if abs(u) > 1: k = (abs(u) - 1) / (USIDE - 1); D += 60 * k; X -= 4 * k
    return (s * X, D, P)
UCOL = [0, .11, .22, .36, .52, .70, .86, .96, 1.0]
PROW = [160, 190, 222, 252, 278, 298, 316, 334, 350, 364, 375, 383, 391, 398, 405, 411, 417, 427, 433, 441, 450, 457, 467, 478, 485]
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
    z = z_of(p); k = [("spine_05", 131.5), ("neck_01", 134.8), ("neck_02", 138.39), ("head", 141.86)]
    if z <= k[0][1]: return {"spine_05": 1.0}
    for (a, za), (b, zb) in zip(k, k[1:]):
        if z <= zb: t = (z - za) / (zb - za); return {a: 1 - t, b: t}
    return {"head": 1.0}
def w_hair(p): k = .92 * sst(141.5, 124, z_of(p)); return {"head": 1 - k, "spine_05": k} if k > .01 else {"head": 1.0}

NECK = [(432, 58, 60, 985), (500, 61, 63, 981), (530, 61, 62, 980), (560, 61, 60, 979)]      # P, half width, half depth, centre
def neck_pt(deg, P, k=1):
    w, d, c = (ip([(r[0], r[i]) for r in NECK], P) for i in (1, 2, 3)); q = math.radians(deg); return (w * k * math.sin(q), c - d * k * math.cos(q), P)

def skin(m, lod):
    far = lod == 2; us = [0, .5, 1.0] if far else UCOL; us = [-u for u in reversed(us[1:])] + us; rows = [165, 304, 375, 423, 485] if far else PROW
    m.grid([[face_pt(u, P) for u in us] for P in rows], [[face_uv(u, P) for u in us] for P in rows], HEAD, out=(0, 985, 330))
    if not far:
        rs = [P for P in rows if P <= 391]
        for s in (-1, 1): m.grid([[face_pt(s * u, P) for u in (1.0, USIDE)] for P in rs], [[face_uv(s * u, P) for u in (1.0, USIDE)] for P in rs], HEAD, out=(0, 985, 330))
        low = [P for P in rows if P >= 391]; chain = [face_pt(-USIDE, 391)] + [face_pt(-1, P) for P in low[:-1]] + [face_pt(u, 485) for u in us[::3]] + [face_pt(1, P) for P in reversed(low[:-1])] + [face_pt(USIDE, 391)]
        n = len(chain); th = [lerp(-125, 125, i / (n - 1)) for i in range(n)]
        inn = [neck_pt(t, 452 + 38 * max(0, math.cos(math.radians(t))) ** .8, .93) for t in th]; mid = [tuple(lerp(a[k], b[k], .55) + (0, 0, 1.5)[k] for k in range(3)) for a, b in zip(chain, inn)]
        nu = lambda t: .5 + t / 360
        m.grid([chain, mid, inn], [[uv("neck", nu(t), v) for t in th] for v in (0, .10, .22)], HEAD, out=(0, 940, 250))
    N = 3 if far else 12; dg = [360 * i / N - 180 for i in range(N + 1)]; rs = [415, 590] if far else [372, 440, 500, 535, 590]
    m.grid([[neck_pt(d, P) for d in dg[:-1]] for P in rs], [[uv("neck", .5 + d / 360, .30 + .70 * (P - 440) / 120) for d in dg] for P in rs], w_neck, closed=True, out=(0, 981, 500))
def lerp(a, b, t): return a + (b - a) * t

# ---- hair: one mantle from the crown over the back, with big locks on it
HALF = [(96, 40), (106, 78), (125, 106), (150, 127), (180, 142), (215, 149), (260, 153), (310, 154), (360, 156), (410, 166), (480, 196), (545, 212), (605, 206), (655, 190), (710, 172), (765, 150), (820, 128), (880, 104)]
BACK = [(96, 1020), (106, 1052), (125, 1082), (150, 1105), (180, 1124), (215, 1139), (260, 1147), (310, 1148), (360, 1141), (410, 1130), (480, 1124), (550, 1129), (610, 1135), (670, 1135), (730, 1133), (790, 1131), (880, 1131)]        # close to the nape, just clear of the back
FRNT = [(96, 880), (106, 846), (125, 820), (150, 809), (180, 808), (215, 814), (260, 850), (900, 850)]

CY = 985
def mantle_pt(deg, P, off=0):
    q = math.radians(deg); w = smooth(HALF, P) + off; s, c = math.sin(q), math.cos(q); f = CY - smooth(FRNT, P) + off if P < 262 else 135; b = smooth(BACK, P) - CY + off
    X = w * math.copysign(abs(s) ** .9, s); D = CY - (f if c > 0 else b) * math.copysign(abs(c) ** .9, c)
    Q = P
    if P < 160: Q = P + (15 * sst(5, 70, X) - 6 * sst(10, -60, X)) * sst(160, 100, P) + 9 * math.exp(-((X - 43) / 14) ** 2) * sst(975, 860, D)     # two mounds and the parting
    return (X, D, Q - 9 * (1 - sst(96, 122, P)))        # a round crown
def hem(deg):       # lower edge: long at the back, short at the sides, in points
    d = abs(deg); return lerp(630, 765, sst(125, 178, d)) + 26 * math.cos(math.radians(deg * 10))
def wave(deg, t): return 7 * math.sin(math.radians(deg * 7) + 9 * t) * sst(.35, .9, t)
def mantle(m, lod):
    far = lod == 2; C = 5 if far else 18; T = [0, .10, .24, .45, 1] if far else [0, .033, .066, .095, .122, .150, .180, .215, .255, .30, .35, .41, .48, .56, .65, .75, .87, 1]; rows, uvs = [], []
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
def lock(m, pts, isl, rings, thick=.42, sec=8, mirror=False, zig=0, v=(0, 1)):
    """pts: (X, D, P, half width). A flat soft lock that follows the head; the tip is a point."""
    q = catmull(pts, 90); k = np.exp(-(np.arange(-15, 16) / 4.5) ** 2 / 2); k /= k.sum(); ext = np.concatenate([2 * q[0] - q[15:0:-1], q, 2 * q[-1] - q[-2:-17:-1]]); q = np.stack([np.convolve(ext[:, c], k, "valid") for c in range(4)], 1)      # no corners
    a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]); a /= a[-1]; q = np.stack([np.interp(np.linspace(0, 1, rings), a, q[:, c]) for c in range(4)], 1); rows, uvs = [], []
    ang = {8: [180, 135, 90, 45, 0, -50, -130], 6: [180, 120, 60, 0, -90], 3: [180, 90, 0]}[sec]; A = [math.radians(a) for a in ang]
    prev = None
    for i, c in enumerate(q):
        t = q[min(i + 1, rings - 1)][:3] - q[max(i - 1, 0)][:3]; t /= np.linalg.norm(t); o = np.array([c[0], c[1] - CY, min(0, c[2] - 300) * .8]); o -= t * o.dot(t); o /= np.linalg.norm(o)
        s = np.cross(t, o); w = max(c[3], .6); h = w * thick if w > 14 else w * lerp(.8, thick, w / 14)
        z = lambda a: 1 if i / (rings - 1) >= zig or abs(math.cos(a)) < .1 else 1.2 if (i % 2) == (math.cos(a) > 0) else .9
        rows.append([tuple(c[:3] + s * w * z(a) * math.cos(a) + o * h * math.sin(a) * (1 if math.sin(a) > 0 else .55)) for a in A])
        U = [.5 - .5 * math.cos(a) for a in A]; U = [1 - u for u in U] if mirror else U; uvs.append([uv(isl, u, lerp(*v, i / (rings - 1))) for u in U + U[:1]])
    # the ring runs clockwise or not depending on the frame: test one face
    a, b, c = (np.array(rows[1][0]), np.array(rows[1][1]), np.array(rows[2][1])); A3 = [np.array(cm(x)) for x in (a, b, c)]; n = np.cross(A3[1] - A3[0], A3[2] - A3[0]); cen = np.mean([cm(x) for x in rows[1]], 0)
    ids = m.grid(rows, uvs, w_hair, closed=True, flip=n.dot(A3[0] - cen) < 0)
    return ids
SWOOP_R = [(14, 818, 178, 16), (-12, 812, 150, 22), (-50, 820, 166, 32), (-84, 842, 212, 39), (-108, 874, 256, 41), (-124, 912, 292, 40), (-136, 946, 324, 37), (-142, 962, 356, 34), (-142, 966, 390, 31), (-138, 962, 420, 28), (-136, 952, 450, 20), (-136, 948, 462, 8)]
SWOOP_L = [(12, 818, 178, 16), (42, 812, 151, 22), (74, 826, 166, 31), (98, 848, 212, 38), (116, 878, 256, 40), (128, 914, 292, 39), (137, 947, 324, 37), (142, 963, 356, 34), (142, 966, 390, 31), (138, 962, 420, 28), (136, 952, 450, 20), (136, 948, 462, 8)]
# braids: 8 painted pairs of lobes to v .8, a gold bead, then the tail
FBRAID = [(138, 962, 416, 25), (137, 936, 470, 30), (135, 896, 520, 30), (133, 850, 568, 29), (131, 810, 612, 27), (129, 784, 650, 21), (128, 770, 690, 27), (127, 764, 724, 16), (126, 764, 752, 1)]
BBRAID = [(0, 1166, 300, 26), (0, 1160, 360, 31), (0, 1149, 420, 31), (0, 1143, 480, 30), (0, 1147, 540, 28), (0, 1153, 600, 21), (0, 1153, 650, 27), (0, 1149, 700, 18), (0, 1144, 740, 1)]
SBRAID = [(118, 1012, 262, 3), (140, 1066, 274, 20), (124, 1112, 290, 25), (84, 1146, 304, 25), (40, 1166, 318, 24), (4, 1172, 330, 15)]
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
BACKS = [(-124, 742, 1, 1.0), (124, 752, -1, 1.0), (-66, 806, -1, 1.2), (68, 816, 1, 1.2)]

def head(lod):
    m = Mesh(); skin(m, lod); mantle(m, lod); flip = lambda r: [(-a, b, c, d) for a, b, c, d in r]
    if lod == 2:
        for p, i in ((SWOOP_R, 0), (SWOOP_L, 1)): lock(m, [p[1], p[3], p[6], p[10]], f"lock{i}", 3, .75, 3)
        for p in (FBRAID, flip(FBRAID)): lock(m, [p[0], p[4], p[8]], "braid", 3, .8, 3)
        m.f.pop(); m.uv.pop(); m.flat.pop(); return m        # one hair-thin triangle at a braid tip, for the limit
    lock(m, SWOOP_R, "lock0", 15, .40); lock(m, SWOOP_L, "lock1", 15, .40)
    for p in (FBRAID, flip(FBRAID), BBRAID): lock(m, p, "braid", 21, .8, 6, zig=.78)
    for p in (SBRAID, flip(SBRAID)): lock(m, p, "braid", 13, .7, 6, zig=.95, v=(0, .6))
    for (x, t, s, w), i in zip(BACKS, (0, 1, 2, 3)): lock(m, back_lock(x, t, s, w), f"lock{i}", 9, .30, 6, s < 0)
    return m

# ---- headpiece: only the headphones (the user, 2026-12-22: no band on her brow); with bare leather she wears nothing on her head
def helm(lod): m = Mesh(); phones(m, lod == 2); return m
CUP = (1000, 318)        # middle of the ear cups: depth, row
def phones(m, far):
    q = np.linspace(-90, 90, 5 if far else 11); X = lambda a, r: 172 * math.sin(math.radians(a)) * r; P = lambda a, r: 238 - 172 * max(0, math.cos(math.radians(a))) ** .92 * r; W = lambda a: lerp(34, 24, abs(a) / 90)
    sec = [(1, 1), (1, -1)] if far else [(1.0, 1), (1.0, -1), (.92, -1), (.92, 1)]; vs = (0, 1) if far else (.06, .94, 1, 0, .06)      # headband
    m.grid([[(X(a, r), CUP[0] + d * W(a), P(a, r)) for r, d in sec] for a in q], [[uv("strap", v, abs(a) / 90) for v in vs] for a in q], HEAD, closed=not far, out=(0, CUP[0], 240))
    if far: m.grid([[(X(a, .95), CUP[0] + d * W(a), P(a, .95)) for r, d in sec] for a in q[1:-1]], [[uv("strap", v, abs(a) / 90) for v in vs] for a in q[1:-1]], HEAD, out=(0, CUP[0], 240), sign=-1)
    N = 4 if far else 8; prof = [(136, .95, .1), (190, .92, .97)] if far else [(136, .88, 0), (144, 1, .12), (163, 1, .44), (166, 1.06, .47), (174, 1.06, .61), (191, .86, .97)]
    for s in (-1, 1):
        ring = lambda x, r: [(s * x, CUP[0] + 72 * r * math.sin(2 * math.pi * i / N), CUP[1] + 86 * r * math.cos(2 * math.pi * i / N)) for i in range(N)]
        m.grid([ring(x, r) for x, r, v in prof], [[uv("side", i / N, v) for i in range(N + 1)] for x, r, v in prof], HEAD, closed=True, out=(s * 170, *CUP)); n0 = len(m.f)
        cu = [uv("cup", .5 - s * .5 * math.sin(2 * math.pi * i / N), .5 + .5 * math.cos(2 * math.pi * i / N)) for i in range(N)]; m.face([m.vert(p, HEAD(0)) for p in ring(prof[-1][0], prof[-1][1])], cu); m.orient(n0, (s * 100, *CUP))
        if far: continue
        n0 = len(m.f); m.face([m.vert(p, HEAD(0)) for p in ring(prof[0][0], prof[0][1])], [uv("side", .5 + .2 * math.sin(2 * math.pi * i / N), .2 + .08 * math.cos(2 * math.pi * i / N)) for i in range(N)]); m.orient(n0, (s * 200, *CUP))      # the cushion's inner side, seen in the bag picture
        a, b = (s * 173, CUP[0], 226), (s * 178, CUP[0], 280); R4 = lambda c, w, t: [(c[0] + s * t, c[1] - w, c[2]), (c[0] + s * t, c[1] + w, c[2]), (c[0] - s * t, c[1] + w, c[2]), (c[0] - s * t, c[1] - w, c[2])]      # gold holder between band and cup
        m.grid([R4(a, 28, 8), R4(b, 17, 8)], [[uv("yoke", u, v) for u in (.1, .9, 1, 0, .1)] for v in (0, 1)], HEAD, closed=True, out=(s * 175, CUP[0], 256))
