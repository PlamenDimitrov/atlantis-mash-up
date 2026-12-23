"""Warrior's head, beard and hair, traced from warrior-leater.jpg (adapted from the Mage's head and g0 scripts).
Points are (X, D, P): X picture pixels from the middle of the face (+ his left), D depth (- front), P row. cm() puts them on the skeleton."""
import math
import numpy as np
K = .0705
def cm(p): return (p[0]*K, p[1]*K, 202.7 - (p[2] - 45)*K)
def ip(rows, x, c=1): return float(np.interp(x, [r[0] for r in rows], [r[c] for r in rows]))
def lerp(a, b, t): return a + (b - a)*t
def sst(a, b, x): t = min(max((x - a)/(b - a), 0), 1); return t*t*(3 - 2*t)
def smooth(rows, x, c=1):
    k = [r[0] for r in rows]; v = [r[c] for r in rows]; x = min(max(x, k[0]), k[-1]); i = min(max(int(np.searchsorted(k, x)) - 1, 0), len(k) - 2); h = k[i+1] - k[i]; t = (x - k[i])/h
    m = lambda j: (v[min(j+1, len(v)-1)] - v[max(j-1, 0)])/(k[min(j+1, len(k)-1)] - k[max(j-1, 0)])
    return (2*t**3 - 3*t*t + 1)*v[i] + (t**3 - 2*t*t + t)*h*m(i) + (-2*t**3 + 3*t*t)*v[i+1] + (t**3 - t*t)*h*m(i+1)
def catmull(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)
ISL = dict(face=(8, 8, 624, 688), hair=(648, 8, 368, 688), lock0=(8, 712, 180, 304), lock1=(204, 712, 180, 304), dark=(400, 712, 120, 120), ear=(536, 712, 120, 150), under=(672, 712, 120, 100), neck=(400, 880, 256, 136))
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/1024, 1 - (y + min(max(v, 0), 1)*h)/1024)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s*p[0], p[1], p[2]); w = {(k[:-2] + "_r" if m.s < 0 and k.endswith("_l") else k[:-2] + "_l" if m.s < 0 and k.endswith("_r") else k): x for k, x in w.items() if x > .004}; k = (grp, m.s if grp[0] != "+" else 0, tuple(round(float(c), 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(tuple(float(c) for c in p)); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None, inward=False):
        """ref: point, or function point -> point, that the faces look away from. back: uv function for a second side with its own vertices."""
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0]); ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]; U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i])); q = [np.array(m.v[k[0]]) for k in (a, b, c, d)]
                    for t in (((a, b, c), (a, c, d)) if np.linalg.norm(q[0] - q[2]) <= np.linalg.norm(q[1] - q[3]) + 1e-6 else ((a, b, d), (b, c, d))): m.tri([k[0] for k in t], [k[1] for k in t], flat)
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3)/3; q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s; tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != (bool(side) != inward):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# ---- face and beard: one surface
WID = [(130, 120), (165, 138), (200, 148), (250, 152), (300, 152), (340, 154), (380, 158), (420, 159), (450, 163), (480, 166), (510, 164), (540, 154), (570, 134), (600, 102), (625, 60), (645, 14)]
FRONT = [(130, -150), (165, -176), (200, -182), (240, -192), (270, -203), (286, -208), (305, -201), (325, -196), (360, -198), (400, -198), (430, -203), (450, -212), (466, -210), (478, -200), (490, -204), (500, -200), (515, -194), (535, -204), (560, -217), (600, -231), (645, -236)]
NOSE = [(292, 0), (315, 9), (335, 20), (360, 44), (386, 68), (406, 70), (420, 58), (431, 28), (440, 0)]; NSIG = [(300, 17), (340, 22), (362, 33), (390, 43), (410, 43), (440, 34)]       # a round clay nose
JAW = [(130, 0), (250, -30), (340, -25), (420, -20), (480, -25), (520, -45), (560, -90), (600, -150), (625, -190), (645, -225)]
PTOP, PBOT, US = 130, 645, 1.3
def face_pt(u, P):
    W, F, J = smooth(WID, P), smooth(FRONT, P), smooth(JAW, P); a = min(abs(u), 1); s = 1 if u >= 0 else -1; X = W*a; D = J - (J - F)*max(0, 1 - a**2.3)**.5
    if 292 < P < 440: D -= smooth(NOSE, P)*math.exp(-(X/ip(NSIG, P))**2)
    D += 13*math.exp(-((X - 66)/30)**2 - ((P - 336)/20)**2) - 17*math.exp(-((X - 96)/27)**2 - ((P - 384)/24)**2) - 19*math.exp(-((P - 300)/14)**2)*sst(4, 22, X)*sst(146, 112, X) - 24*math.exp(-((P - 525)/50)**2 - (X/90)**2)       # eye sockets, cheek bones
    if abs(u) > 1: k = (abs(u) - 1)/(US - 1); D += (125 - J)*k; X -= 7*k
    return (s*X, D, P)
UCOL = [0, .07, .16, .28, .43, .59, .75, .89, 1]; PROW = [130, 165, 200, 235, 265, 284, 302, 320, 340, 362, 386, 406, 420, 431, 450, 467, 480, 492, 514, 540, 570, 605, 645]
_us = np.linspace(0, US, 200); _q = np.array([face_pt(x, 370) for x in _us]); _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_q[:, 0]), np.diff(_q[:, 1])*.5))]); _s /= _s[-1]
def u2s(u): return .5 + .5*math.copysign(float(np.interp(abs(u), _us, _s)), u)
def s2u(s): a = np.abs(np.asarray(s)*2 - 1); return np.sign(np.asarray(s) - .5)*np.interp(a, _s, _us)
def fuv(u, P): return uv("face", u2s(u), (P - PTOP)/(PBOT - PTOP))
HEAD = lambda p: {"head": 1.0}
def w_neck(p):
    z = p[2]; k = [("neck_01", 168.5), ("neck_02", 173.7), ("head", 178.6)]
    if z <= k[0][1]: return {"neck_01": 1.0}
    for (a, za), (b, zb) in zip(k, k[1:]):
        if z <= zb: t = (z - za)/(zb - za); return {a: 1 - t, b: t}
    return {"head": 1.0}
def w_hair(p): k = .85*sst(174, 158, p[2]); return {"head": 1 - k, "spine_05": k}
NECK = [(440, 116, 100, 40), (500, 124, 104, 38), (560, 130, 108, 36), (620, 138, 112, 36)]      # P, half width, half depth, centre
def neck_pt(deg, P, k=1): w, d, c = (ip(NECK, P, i) for i in (1, 2, 3)); q = math.radians(deg); return (w*k*math.sin(q), c - d*k*math.cos(q), P)
CEN = lambda p: (0, 2.5, min(p[2], 188))
G = lambda m, pts, uvs, wf, ref, **k: m.grid([[cm(p) for p in r] for r in pts], uvs, wf, ref, **k)

def skin(m, far):
    us = [0, .55, 1] if far else UCOL; us = [-u for u in reversed(us[1:])] + us; rows = [165, 290, 410, 500, 645] if far else PROW
    F = [[face_pt(u, P) for u in us] for P in rows]
    if far: F[0] = [(x*.85, d + 45, p) for x, d, p in F[0]]        # the brow stays under the simple hair
    G(m, F, [[fuv(u, P) for u in us] for P in rows], HEAD, (0, 0, 180), grp="f")
    n = 5 if far else 14; dg = np.linspace(-180, 180, n + 1); rs = [470, 610] if far else [445, 505, 560, 615]
    G(m, [[neck_pt(d, P) for d in dg] for P in rs], [[uv("neck", .5 + d/360, (P - 445)/170) for d in dg] for P in rs], w_neck, lambda p: (0, 2.5, p[2]))
    if far: return
    for s in (-1, 1): R = [P for P in rows if P <= 480]; G(m, [[face_pt(s*u, P) for u in (1, US)] for P in R], [[fuv(s*u, P) for u in (1, US)] for P in R], HEAD, (0, 2, 180), grp="f")
    low = [P for P in rows if P >= 480]; chain = [face_pt(-US, 480)] + [face_pt(-1, P) for P in low[:-1]] + [face_pt(u, 645) for u in (-1, 0, 1)] + [face_pt(1, P) for P in reversed(low[:-1])] + [face_pt(US, 480)]
    k = len(chain); th = [lerp(-120, 120, i/(k - 1)) for i in range(k)]; inn = [neck_pt(t, 490 + 60*max(0, math.cos(math.radians(t)))**.8, .95) for t in th]
    G(m, [chain, inn], [[uv("under", i/(k - 1), v) for i in range(k)] for v in (0, 1)], HEAD, (0, 0, 184))
    for m.s in (1, -1):           # ears
        o = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2*math.pi, 11)]; c = lambda a, b, k, h: (156 + h + 16*max(0, a)*k, 78 + 38*a*k + 6*b, 360 + 64*b*k*(1 - .12*(b > 0)*abs(a)))
        rr = [[c(a, b, k, h) for a, b in o] for k, h in ((.85, -14), (1, 14), (.74, 17), (.4, 6), (0, 6))]
        G(m, rr, [[uv("ear", .5 + .48*a*k, .5 + .48*b*k) for a, b in o] for k in (.99, .97, .74, .4, 0)], HEAD, (8, 5.5, 180.5))
    m.s = 1

# ---- hair: strands swept back from the hair line over the crown (his left half)
STR = [[(0, -190, 184), (0, -178, 130), (0, -128, 84), (0, -40, 52), (0, 60, 47), (0, 185, 92), (0, 250, 180), (0, 270, 262), (0, 264, 345), (0, 248, 430), (0, 254, 505), (0, 284, 570), (0, 318, 645), (0, 332, 735)],
       [(52, -176, 158), (68, -160, 110), (86, -90, 74), (92, 40, 66), (88, 180, 108), (85, 243, 190), (88, 264, 280), (92, 256, 365), (98, 246, 445), (102, 258, 518), (106, 296, 595), (100, 334, 705)],
       [(100, -160, 206), (130, -130, 152), (150, -60, 116), (160, 50, 110), (150, 165, 150), (142, 222, 230), (142, 242, 305), (146, 238, 385), (150, 236, 455), (156, 254, 525), (160, 294, 595), (148, 332, 695)],
       [(157, -78, 232), (184, -40, 202), (197, 20, 198), (199, 90, 215), (184, 175, 280), (176, 206, 355), (174, 220, 435), (178, 240, 505), (184, 282, 585), (174, 318, 675)],
       [(158, -32, 288), (180, -4, 276), (196, 50, 276), (198, 105, 305), (190, 145, 365), (188, 165, 430), (190, 192, 495), (192, 244, 565), (180, 298, 655)],
       [(158, 100, 330), (166, 116, 365), (172, 134, 410), (168, 146, 460), (172, 190, 518), (182, 246, 580), (172, 290, 630)]]
def strands(T):
    out = []
    for S in STR: q = catmull(S, 80); a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); a /= a[-1]; out.append(np.stack([np.interp(T, a, q[:, c]) for c in range(3)], 1))
    return np.array(out)       # strand, row, xyz
LOCK = [(168, 14, 282, 12), (171, 16, 345, 22), (169, 10, 410, 27), (166, 0, 455, 29), (163, -42, 490, 29), (160, -94, 522, 24), (157, -132, 554, 15), (153, -160, 584, 1)]       # in front of the ear, down beside the neck, on the chest
def hair(m, far):
    T = [0, .14, .32, .52, .76, 1] if far else [0, .05, .11, .18, .26, .35, .44, .53, .62, .71, .80, .90, 1]; S = strands(T); I = [0, 1.5, 3, 5] if far else [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5]; half = []
    for n, i in enumerate(I):
        col = np.array([[float(np.interp(i, range(6), S[:, r, c])) for c in range(3)] for r in range(len(T))])
        if not far:
            ridge = (1.0 if n % 2 == 0 else -1.0)
            for r, t in enumerate(T): k = 1 + ridge*(.012 + .022*sst(.4, 1, t))*sst(0, .1, t); col[r][0] *= k; col[r][1] = 40 + (col[r][1] - 40)*k; col[r][2] -= ridge*4*sst(0, .1, t)*sst(.5, .2, t)
            col[-1][2] += 26 if n % 2 else -14
        else: col[-1][2] += 14 if n % 2 else -12
        half.append(col)
    cols = [c*np.array([-1, 1, 1]) for c in half[:0:-1]] + half; U = [i/5 for i in I]; U = U[:0:-1] + U
    rows = [[tuple(c[r]) for c in cols] for r in range(len(T))]; uvs = [[uv("hair", u, t) for u in U] for t in T]
    if far: rows[0] = [(x*1.04, d - 10, p + 8) for x, d, p in rows[0]]
    if not far: rows = [[(x*.965, 40 + (d - 40)*.95, p + 5) for x, d, p in rows[0]]] + rows; uvs = [[uv("hair", u, 0) for u in U]] + uvs
    G(m, rows, uvs, w_hair, CEN)
    if far:        # the inside of the mass and a flat lock on each side
        inn = [[(x*(.94 if 0 < i < 6 else 1), d - (14 if 0 < i < 6 else 0), p) for i, (x, d, p) in enumerate(rows[r])] for r in (3, 5)]; G(m, inn, [[uv("dark", i/6, j) for i in range(7)] for j in (0, 1)], w_hair, CEN, inward=True)
        for m.s in (1, -1): G(m, [[(x + 6, d - w, p), (x + 6, d + w, p)] if p < 480 else [(x - w, d - 8, p), (x + w, d - 2, p)] for x, d, p, w in (LOCK[0], LOCK[3], LOCK[-2])], [[uv("lock0", u, v) for u in (.1, .9)] for v in (0, .5, 1)], w_hair, (0, 6, 172))
        m.s = 1; return
    R = [7, 9, 11, 13]; n = len(cols); inn = [[p if i in (0, n - 1) or r == 13 else (p[0]*.9, p[1] - 22, p[2]) for i, p in enumerate(rows[r])][::2] for r in R]       # lining
    G(m, inn, [[uv("dark", i/10, j/3) for i in range(len(r))] for j, r in enumerate(inn)], w_hair, CEN, inward=True)
    lock(m, LOCK, "lock0")
    lock(m, [(118, 238, 425, 10), (130, 262, 510, 32), (148, 300, 590, 30), (168, 326, 655, 18), (162, 338, 712, 1)], "lock1")
    m.s = 1; lock(m, [(40, 246, 395, 10), (52, 260, 500, 34), (36, 306, 595, 34), (50, 336, 685, 22), (40, 344, 768, 1)], "lock1", (1,))
    lock(m, [(-50, 244, 405, 10), (-40, 262, 500, 32), (-60, 302, 588, 32), (-44, 330, 665, 20), (-58, 340, 735, 1)], "lock0", (1,))
def lock(m, pts, isl, sides=(1, -1), rings=8, thick=.42):
    q = catmull(pts, 60); a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]); a /= a[-1]; q = np.stack([np.interp(np.linspace(0, 1, rings), a, q[:, c]) for c in range(4)], 1); A = [math.radians(x) for x in (180, 90, 0, -90, -180)]; rows, uvs = [], []
    for i, c in enumerate(q):
        t = q[min(i+1, rings-1)][:3] - q[max(i-1, 0)][:3]; t /= np.linalg.norm(t); o = np.array([c[0], c[1] - 40, min(0, c[2] - 480)]); o -= t*o.dot(t); o /= np.linalg.norm(o); s = np.cross(t, o); w = max(c[3], .6)
        rows.append([tuple(c[:3] + s*w*math.cos(b) + o*w*thick*math.sin(b)) for b in A]); uvs.append([uv(isl, u, i/(rings - 1)) for u in (0, .5, 1, .5, 0)])
    cc = [np.array(cm(c)) for c in q]
    for m.s in sides: G(m, rows, uvs, w_hair, lambda p: min(cc, key=lambda c: np.linalg.norm(c - np.array(p))))
    m.s = 1
def head(lod): m = Mesh(); skin(m, lod == 2); hair(m, lod == 2); return m
PIECES = {"head": (head, 3400, 130)}
