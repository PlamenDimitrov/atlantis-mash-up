"""Frost armor set of the Mage, grade 4 (Revnsfjord), Viking snow queen.
Body, seams, skirt cone, hand and band fit from ../g3/shape.py.
Centimetres on the game's skeleton, front is -Y. Left is +X, right is -X."""
import math
import numpy as np

def ip(rows, x, c=1): return float(np.interp(x, [r[0] for r in rows], [r[c] for r in rows]))
def lerp(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def smooth(rows, x, c=1):
    k = [r[0] for r in rows]; v = [r[c] for r in rows]; x = min(max(x, k[0]), k[-1])
    i = min(max(int(np.searchsorted(k, x)) - 1, 0), len(k) - 2); h = k[i+1] - k[i]; t = (x - k[i]) / h
    m = lambda j: (v[min(j+1, len(v)-1)] - v[max(j-1, 0)]) / (k[min(j+1, len(k)-1)] - k[max(j-1, 0)])
    return (2*t**3 - 3*t*t + 1)*v[i] + (t**3 - 2*t*t + t)*h*m(i) + (-2*t**3 + 3*t*t)*v[i+1] + (t**3 - t*t)*h*m(i+1)

SIZE = dict(
    tfront=(300, 320), tback=(190, 210), collar=(200, 40), flake=(76, 150),
    capeA=(340, 124), capeB=(340, 130), capeC=(340, 170), capein=(170, 100), arm=(90, 130),
    skirt=(300, 330), over=(300, 270), plate=(300, 170), panel=(120, 300), under=(110, 110),
    belt=(330, 68), rope=(220, 22), skull=(120, 156), bone=(40, 60), pelvis=(24, 24), leg=(110, 160),
    fore=(110, 130), cuff=(170, 44), fist=(150, 70), palm=(40, 30), finger=(44, 40), spike=(56, 90),
    boot=(170, 200), bcuff=(170, 84), foot=(180, 110), hoof=(84, 72),
    band=(300, 40), antler=(76, 220), gem=(72, 96), drop=(36, 50), silver=(24, 24), dark=(16, 16),
)

def pack():
    order = sorted(SIZE, key=lambda k: (-SIZE[k][1], -SIZE[k][0], k))
    for sc in np.arange(1.15, .55, -.01):
        occ = np.zeros((256, 256), int); out = {}
        for k in order:
            w, h = (math.ceil((x*sc + 16)/4) for x in SIZE[k])
            I = np.pad(occ.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
            F = I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w]
            free = np.argwhere(F == 0)
            if not len(free): break
            y, x = free[0]; occ[y:y+h, x:x+w] = 1
            out[k] = (int(x)*4 + 8, int(y)*4 + 8, w*4 - 16, h*4 - 16)
        else:
            return out
    raise RuntimeError("Atlas pack failed")

ISL = pack()
def uv(isl, u, v):
    x, y, w, h = ISL[isl]
    return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)
DARK = lambda u, v: uv("dark", u, v)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2])
        w = {(k[:-2] + "_r" if m.s < 0 and k.endswith("_l") else k[:-2] + "_l" if m.s < 0 and k.endswith("_r") else k): x for k, x in w.items() if x > .004}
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
            U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i]))
                    for t in ((a, b, c), (a, c, d)): m.tri([k[0] for k in t], [k[1] for k in t], flat)
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3
                q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s
                tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# ---- torso: z, half width, front y, back y (exact G2 body)
TOR = [(80, 15.0, -7.6, 9.5), (88, 16.7, -8.4, 10.6), (93, 16.4, -8.8, 10.8), (97, 15.0, -9.0, 9.8), (102, 12.2, -8.8, 7.4),
       (106, 10.4, -8.7, 5.6), (110, 9.7, -8.8, 5.0), (114, 10.6, -9.2, 5.5), (118, 11.7, -9.7, 6.8), (123, 12.7, -9.9, 8.4),
       (128, 13.2, -8.4, 9.3), (131.5, 13.8, -6.7, 9.3), (134.5, 13.4, -4.9, 8.8), (136.6, 10.4, -3.8, 8.0), (138.2, 6.6, -3.1, 6.9),
       (139.6, 4.7, -2.95, 6.2), (141.6, 4.45, -2.9, 6.25)]

def torso(a, z, off=0):
    w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = lerp(f, b, .5)
    x = (w + off) * math.copysign(abs(s) ** .92, s)
    y = yc - ((yc - f) if c > 0 else (b - yc)) * math.copysign(abs(c) ** .85, c) - off * c
    if c > 0:
        for k in (-1, 1): y -= 4.6 * math.exp(-((x - k * 6.0) / 4.1) ** 2 - ((z - 122.3) / (3.6 if z < 122.3 else 5.0)) ** 2) * c ** .3
    return (x, y, z)

SP = [("pelvis", 95), ("spine_01", 98), ("spine_02", 102.5), ("spine_03", 109), ("spine_04", 117), ("spine_05", 127), ("spine_05", 136.5), ("neck_01", 139), ("neck_02", 142)]
def w_tor(p):
    z = p[2]
    if z <= SP[0][1]: return {"pelvis": 1.0}
    for (a, za), (b, zb) in zip(SP, SP[1:]):
        if z <= zb: t = (z - za) / (zb - za); return {a: 1.0} if a == b else {a: 1 - t, b: t}
    return {"neck_02": 1.0}

Z1, Z0 = 142.0, 99.0
def tuv(a, z): return uv("tfront", .5 + a/180, (Z1 - z)/(Z1 - Z0))
def buv_t(a, z):
    # a in [90..270] where 180 is spine, 90 is left (+X), 270 is right (-X)
    return uv("tback", (a - 90)/180, (Z1 - z)/(Z1 - Z0))

# ---- arm: exact G2 skeleton path (+X = left)
SH, EL, WR = np.array([17.8, 0, 133.7]), np.array([32.1, -.6, 113.4]), np.array([41.4, -13.4, 101.4])
L1, L2 = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
def path(s):
    f = lambda q: np.array([10.5, .8, 134.6]) + (SH - np.array([10.5, .8, 134.6])) * (q + 7.4) / 7.4 if q < 0 else SH + (EL - SH) * q / L1 if q < L1 else EL + (WR - EL) * (q - L1) / L2
    return sum(f(s + d) for d in (-2.4, -1.2, 0, 1.2, 2.4)) / 5
ARM = [(-6, 2.4), (0, 3.2), (5, 3.7), (12, 3.75), (20, 3.35), (24.8, 3.35), (29, 3.6), (35, 3.25), (41, 2.55), (45.5, 2.35)]
def frame(s):
    t = nrm(path(s + .8) - path(s - .8)); o = np.array([.9, 0, .45]); o = nrm(o - t * o.dot(t)); b = np.cross(t, o); return t, o, b if b[1] < 0 else -b
def arm_pt(s, deg, off=0):
    t, o, b = frame(s); q = math.radians(deg); r = smooth(ARM, s) + off
    return tuple(path(s) + o * r * math.cos(q) + b * r * math.sin(q))
def arm_s(p):
    p = np.array(p); q = np.linspace(-6, 46, 105); return q[np.argmin([np.linalg.norm(path(x) - p) for x in q])]
def w_arm(p):
    s = arm_s(p)
    if s < 4: t = sst(-4, 4, s); return {"clavicle_l": 1 - t, "upperarm_l": t}
    if s < 35: t = sst(L1 - 4, L1 + 4, s); return {"upperarm_l": 1 - t, "lowerarm_l": t}
    t = sst(42.5, 46.5, s); return {"lowerarm_l": 1 - t, "hand_l": t}
def arm(m, ss, n, isl, s0, s1, off=0, grp="arm"):
    D = np.linspace(-180, 180, n + 1)
    m.grid([[arm_pt(s, d, off) for d in D] for s in ss], [[uv(isl, .5 + d/360, (s - s0)/(s1 - s0)) for d in D] for s in ss], w_arm, lambda p: path(arm_s(p)), grp)

def horn(m, C_, R, n, isl, wf, up=(0, 1, 0), flat=True, tip=.6, v0=0, v1=1):
    """Tapering tube along the points C_ with the radii R, closed to a point."""
    C_ = [np.array(c, float) for c in C_]; up = np.array(up, float); pts, uvs = [], []; A = np.linspace(0, 360, n + 1); L = [0] + list(np.cumsum([np.linalg.norm(b - a) for a, b in zip(C_, C_[1:])])); v = lambda l: lerp(v0, v1, l/L[-1]*.96)
    for i, c in enumerate(C_):
        t = nrm(C_[min(i+1, len(C_)-1)] - C_[max(i-1, 0)]); a = nrm(up - t*up.dot(t)); b = np.cross(t, a)
        pts.append([tuple(c + (a*math.cos(math.radians(d)) + b*math.sin(math.radians(d)))*R[i]) for d in A]); uvs.append([uv(isl, d/360, v(L[i])) for d in A])
    if tip: pts.append([tuple(C_[-1] + nrm(C_[-1] - C_[-2])*tip)]*(n + 1)); uvs.append([uv(isl, d/360, v1) for d in A])
    def ref(p):
        p = np.array(p); q = [a + (b - a)*min(max((p - a).dot(b - a)/(b - a).dot(b - a), 0), 1) for a, b in zip(C_, C_[1:])]; return min(q, key=lambda x: np.linalg.norm(x - p))
    m.grid(pts, uvs, wf, ref, flat=flat)

# ---- fur cape: one guide surface, column by column from the middle of the back over the shoulder to the front edge; five places each from the neck down
def ac(top, d, S=(-2, 4, 9.5, 14.5), O=(2.6, 3.1, 3.4, 3.8), k=(1, 1, 1, 1)): return [top] + [arm_pt(s, d*q, o) for s, o, q in zip(S, O, k)]
GU = [0, .2, .37, .52, .63, .72, .82, .91, 1]
GP = [[(0, 9.0, 138.4), (0, 12.6, 131), (0, 13.8, 122.5), (0, 14.4, 112.5), (0, 14.9, 103.5)],
      [(4.8, 8.6, 138.6), (8, 12.0, 131.5), (9.6, 13.0, 123.5), (10.4, 13.5, 117), (11.0, 13.8, 110)],
      [(7.6, 6.4, 139.0), (13.6, 9.8, 133.5), (16.4, 11.2, 126), (18.0, 11.9, 120), (19.4, 12.2, 115)],
      ac((8.4, 4.4, 139.3), -72, k=(1, 1.02, 1.05, 1.08)), ac((8.7, 2.6, 139.6), -40), ac((8.7, .6, 139.5), -5), ac((8.5, -1.4, 139.0), 30), ac((8.2, -3.0, 138.0), 62, k=(1, 1, 1.03, 1.06)), ac((7.8, -4.3, 136.4), 88, k=(1, 1.04, 1.1, 1.14))]
GK = [0, .05, .38, .8, 1, 1, 1, 1, 1]        # how much the arm moves the column
def cpt(u, v):
    p = np.array([smooth([(j/4, smooth([(GU[i],) + tuple(GP[i][j]) for i in range(9)], u, c)) for j in range(5)], min(v, 1)) for c in (1, 2, 3)])
    if v > 1: p = p + (p - cpt(u, .9))*(v - 1)/.1
    return p
def cw(u, v, z):
    a = ip(list(zip(GU, GK)), u); k = lerp(.25, .85, sst(.15, .9, v)); b = .45*sst(125, 85, z)
    return {"clavicle_l": a*(1 - k), "upperarm_l": a*k, "spine_05": (1 - a)*(1 - b), "spine_02": (1 - a)*b}
CLAY = [("capeA", 0, .44, .13, 1.5), ("capeB", .2, .73, .13, .75), ("capeC", .3, .99, .15, 0)]        # island, start, hem, length of the tips, distance from the layer below
def cape(m, far):
    N = 5 if far else 16
    for isl, a, h, tip, off in (CLAY[0], CLAY[2]) if far else CLAY:
        if far and isl == "capeC": a = .3
        W, R, U = {}, [], []
        rows = ([0, 1] if isl == "capeA" else [0, .5, 1]) if far else [0, .4, .72, 1]
        for t in rows:
            r, q = [], []
            for i in range(N + 1):
                u = i/N; e = h + (tip*(1 if i % 2 == 0 else -.9)*(1.25 if i == 0 else 1) if t == 1 and not far else tip*.6*(i % 2 == 0) if t == 1 else 0)
                v = lerp(a, e, t); p = cpt(u, v); n = nrm(p - (p[0]*.6, 1.5, p[2] - 4)); n[0] *= u > 0
                p = p + n*(off + (0 if far else .7*math.sin(math.pi*min(t, .85)) + (.35 if i % 2 == 0 else -.25)*(t > .5)))
                if u == 0: p[0] = 0
                p = tuple(p); W[p] = cw(u, v, p[2]); r.append(p); q.append(uv(isl, u, .03 + .97*(v - a)/(h + tip - a)))
            R.append(r); U.append(q)
        m.grid(R, U, lambda p: W[p], lambda p: (p[0]*.6, 1.5, p[2] - 4), "+" + isl, back=(lambda u, v: uv("capein", u, v)) if isl == "capeC" and not far else None)

# ---- snowflake: six ridged arms lying on the chest
def chest(x, z, o):
    w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); s = min(abs(x)/w, .97)**(1/.92); c = math.sqrt(1 - s*s); yc = (f + b)/2
    return (x, yc - (yc - f)*c**.85 - 4.5*math.exp(-(max(abs(x) - 5, 0)/4.1)**2 - ((z - 122.3)/(3.8 if z < 122.3 else 5.2))**2)*c**.3 - .5 - o, z)
FZ, FR = 127.6, 9.4
def flake(m, far):
    for k in range(6):
        q = math.radians(60*k); d, s = np.array([math.sin(q), math.cos(q)]), np.array([math.cos(q), -math.sin(q)])
        P = lambda r, w, o: chest(*(np.array([0, FZ]) + d*r + s*w), o)
        wf = lambda p: w_tor((0, 0, min(p[2], 136)))
        if far:
            a, b, c = P(0, -1.6, 1.0), P(0, 1.6, 1.0), P(FR, 0, 1.0); m.grid([[a, b], [c, c]], [[uv("flake", .2, 0), uv("flake", .8, 0)], [uv("flake", .5, 1)]*2], wf, (0, 0, FZ)); continue
        rows = [(0, .9, 1.7), (3.0, 1.0, 1.5), (5.6, .85, 1.3), (6.1, 2.0, 1.2), (FR, .12, .7)]
        G4 = [[P(r, -w, .45), P(r, 0, o), P(r, w, .45)] for r, w, o in rows]; m.grid(G4, [[uv("flake", .5 + x*w/4.2, r/FR) for x in (-1, 0, 1)] for r, w, o in rows], wf, (0, 0, FZ), flat=True)
        for e in (-1, 1): m.grid([[P(2.3, e*.5, 1.2), P(4.1, e*.5, 1.2)], [P(4.7, e*2.75, .6), P(5.7, e*2.55, .6)]], [[uv("flake", .62, .30), uv("flake", .62, .42)], [uv("flake", .95, .42), uv("flake", .95, .5)]], wf, (0, 0, FZ), flat=True)

def armor(lod):
    m = Mesh(); far = lod == 2; wool = lambda z: .45*(1 - sst(136.5, 138.5, z))
    if far: zs, FA, BA = [100, 121, 133, 141.6], [-90, -30, 30, 90], [90, 180, 270]
    else: zs, FA, BA = [100, 105, 110, 114.5, 118.5, 122.5, 126.5, 130.5, 134, 136.8, 139.2, 141.6], [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90], [90, 118, 150, 180, 210, 242, 270]
    m.grid([[torso(a, z, wool(z)) for a in FA] for z in zs], [[tuv(a, z) for a in FA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
    m.grid([[torso(a, z, wool(z)) for a in BA] for z in zs], [[buv_t(a, z) for a in BA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
    if not far:
        A = [9, 14, 40, 75, 110, 145, 180, 215, 250, 285, 320, 346, 351]; e = lambda a: min(a, 360 - a) < 10; h = lambda a: 141.3 - .9*math.cos(math.radians(a)) - 1.1*e(a)
        P = [[(r*math.sin(math.radians(a)), 1.7 - d*math.cos(math.radians(a)), h(a) if z is None else z - .9*math.cos(math.radians(a))) for a in A] for z, r, d in ((None, 5.7, 5.7), (137.2, 6.0, 5.9))]
        m.grid(P, [[uv("collar", min(a, 360 - a)/180, v) for a in A] for v in (0, 1)], lambda p: {"neck_01": .6, "spine_05": .4}, lambda p: (0, 1.7, p[2]), back=DARK)
    flake(m, far)
    for m.s in (1, -1):
        cape(m, far)
        D = np.linspace(-180, 180, 4 if far else 9); R = [(8, .1), (28.5, 0)] if far else [(-5, .1), (0, .1), (8, .1), (16, .1), (24.5, 0), (28.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s + 5)/35) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p)), "arm")
    m.s = 1; return m

# ---- legs, pelvis, skirt, hip tassets
LEG = [(3, 12.4, 3.5, 3.1), (8, 12.4, 3.5, 3.0), (14, 12.1, 3.2, 3.0), (20, 11.9, 2.8, 3.5), (27, 11.7, 2.4, 4.6), (34, 11.4, 1.8, 5.3),
       (41, 11.1, .8, 4.8), (46, 10.9, -.3, 4.6), (51, 10.6, -.8, 5.1), (57, 10.3, -.5, 5.8), (64, 10.0, 0, 6.7), (74, 9.4, .4, 7.7),
       (84, 8.7, .9, 8.2), (92, 8.2, 1.0, 8.0)]
def leg_c(z): return (smooth(LEG, z, 1), smooth(LEG, z, 2), z)
def leg_pt(deg, z, off=0): r = smooth(LEG, z, 3) + off; q = math.radians(deg); c = leg_c(z); return (c[0] + r*math.sin(q), c[1] - r*math.cos(q), z)
def w_leg(p):
    z = p[2]
    if z > 82: t = sst(94, 83, z); return {"pelvis": 1 - t, "thigh_l": t}
    if z > 40: t = sst(54.5, 44.5, z); return {"thigh_l": 1 - t, "calf_l": t}
    t = sst(12.5, 6.5, z); return {"calf_l": 1 - t, "foot_l": t}
def leg(m, zs, n, off=0, grp="leg"):
    D = np.linspace(-180, 180, n + 1)
    m.grid([[leg_pt(d, z, off) for d in D] for z in zs], [[uv("leg", .5 + d/360, (92 - z)/46) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]), grp)

SK = [(16, 27.6, -14.0, 20.5), (35, 25.8, -14.0, 18.8), (50, 23.8, -13.7, 16.8), (66, 21.4, -13.0, 14.8),
      (80, 19.2, -11.9, 13.2), (90, 17.4, -10.8, 12.1), (96, 16.3, -10.2, 11.2), (102, 13.2, -9.8, 8.5), (106, 11.6, -9.7, 6.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*s, yc - ((b - f)/2 + off)*c, z)
def w_skirt(p):
    k = .62*sst(95, 70, p[2]); l = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
PEL = lambda p: {"pelvis": 1.0}
def sheet(m, isl, R, f, back=None):
    m.grid([[sk(*q) for q in r] for r in R], [[uv(isl, *f(i/(len(r) - 1), q)) for i, q in enumerate(r)] for r in R],
           w_skirt, lambda p: (0, 0, p[2]), back=(lambda u, v: uv(back, u, v)) if back else None)

# ---- skirt in three layers. Each row: angle, z, offset; the fur starts at the same v for every column
VF = .85
def tooth(i): return -1.5 if i % 2 == 0 else 1.1
def skirt(m, far):        # longest layer: open in front
    N = 3 if far else 12; H = lambda u: ip([(0, 23.5), (.45, 28), (1, 21.5)], u); a = lambda u, v: lerp(lerp(38, 68, v), 180, u); R = []
    for v in ([0, 1] if far else [0, .45, VF, .93, 1]):
        r = []
        for i in range(N + 1):
            u = i/N; h = H(u); f = h + 6.8; z = lerp(97, f, v/VF) if v <= VF else lerp(f, h, (v - VF)/(1 - VF)); z += (tooth(i) if v == 1 and not far else 0); w = 0 if far else .8*min(v, .8)*math.cos(i*math.pi/2 + .5)*(i < N - 1)
            r.append((a(u, v), z, .2 + w + (1.3 if v == .93 else .15 if v == VF else .4 if v == 1 else 0)))
        R.append((v, r))
    sheet(m, "skirt", [r for v, r in R], lambda u, q, R=R: (u, next(v for v, r in R if q in r)), None if far else "under")
OA = [24, 30, 38, 49, 63, 79, 96, 112, 128, 144, 157, 169, 180]; OZ = [87, 79, 71, 64.5, 60, 57, 54.5, 52, 49.5, 47, 44.5, 42.5, 41]        # middle layer: its fur edge sweeps from the belt round her side to the back
def over(m, far):
    K = [0, 4, 8, 12] if far else range(13); R = []
    for v in ([0, 1] if far else [0, .5, VF, .93, 1]):
        r = []
        for i in K:
            f = min(OZ[i] + lerp(4.2, 6.4, i/12), 95); t = v/VF; e = (v - VF)/(1 - VF); z = lerp(97.5, f, t) if v <= VF else lerp(f, OZ[i], e); at = lerp(22, 180, i/12); w = min(v/VF, 1)
            r.append((lerp(at, OA[i], w) - (0 if v < .93 else 3.0*(1 - i/12)*(e if not far else 1)), z + (tooth(i) if v == 1 and not far else 0), 1.0 + .7*w + (1.3 if v == .93 else .5 if v == 1 else 0)))
        R.append((v, r))
    sheet(m, "over", [r for v, r in R], lambda u, q, R=R: (u, next(v for v, r in R if q in r)), None if far else "under")
PA = [30, 44, 60, 76, 85, 101, 119, 128, 146, 164, 180]; PZ = [87, 81.5, 77, 73, 81, 73, 66, 76, 71, 64.5, 58.5]        # top layer: ice sheets with pointed edges
def plates(m, far):
    K = [0, 3, 6, 10] if far else range(11)
    sheet(m, "plate", [[(PA[i], lerp(97, PZ[i], v), lerp(1.7, 3.0, v)) for i in K] for v in ((0, 1) if far else (0, .5, 1))], lambda u, q: ((q[0] - 30)/150, (97 - q[1])/(97 - ip(list(zip(PA, PZ)), q[0]))), None)
def sky(x, z, o):        # front of the belt at x
    w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); return (f + b)/2 - ((b - f)/2 + o)*math.sqrt(max(0, 1 - (x/(w + o))**2))
def ring(m, isl, rows, A, wf):
    m.grid([[sk(a, z(i, a), o) for i, a in enumerate(A)] for z, o, v in rows], [[uv(isl, (abs(a) if a <= 180 else 360 - a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, rows[0][0](0, 0) - 2))
SKU = [(101.6, 1.3, 1.2), (99.8, 3.1, 2.3), (97.0, 3.9, 3.0), (94.9, 3.4, 3.2), (92.8, 2.1, 3.1), (89.6, 1.7, 2.6), (87.4, 1.35, 1.9), (87.0, .4, .7)]        # skull: z, half width, height
def skull(m, far):
    y0 = lambda z: sky(0, max(z, 94), 3.0) + .3; suv = lambda x, z: uv("skull", .5 + x/8.4, (102 - z)/15.4)
    rows = [SKU[i] for i in (0, 6)] if far else SKU; X = [(-1, 1), (1, 1)] if far else [(-1, 0), (-.62, .78), (0, 1), (.62, .78), (1, 0)]
    m.grid([[(x*w, y0(z) - h*y - (1.0 if far else 0), z) for x, y in X] for z, w, h in rows], [[suv(x*w, z) for x, y in X] for z, w, h in rows], PEL, lambda p: (0, 0, p[2]))
    if far: return
    for m.s in (1, -1):        # short antlers lying on the belt
        q = lambda x, z, o=3.0: (x, sky(x, min(z, 103), o), z)
        horn(m, [q(2.2, 99.6, 3.4), q(5.4, 100.6), q(8.0, 103.2), (8.5, sky(8.5, 103, 2.6), 105.6)], [1.0, .9, .75, .4], 4, "bone", PEL, tip=.8); horn(m, [q(5.4, 100.6), q(5.3, 104.0, 2.8)], [.75, .4], 4, "bone", PEL, tip=.7)
    m.s = 1
PF = [51, 45, 49, 40, 49, 45, 51]
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        sheet(m, "panel", [[(a, 98, .6) for a in (-24, 24)], [(a, 44, 1.0) for a in (-15, 15)]], lambda u, q: (u, (98 - q[1])/58), None)
        A = [-150, -90, -30, 30, 90, 150, 210]; ring(m, "belt", [(lambda i, a: 104, 1.4, 0), (lambda i, a: 94.5, 5.0, 1)], A, PEL)
        for m.s in (1, -1): skirt(m, True); over(m, True); plates(m, True); leg(m, [88, 45], 3)
        m.s = 1; skull(m, True); return m
    A = np.linspace(-180, 180, 13); zs = [103, 97, 90, 83]
    m.grid([[torso(a, z, -.05) for a in A] for z in zs] + [[(0, 1, 80)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 93 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    n = len(PF) - 1; sheet(m, "panel", [[((2*i/n - 1)*lerp(25, 15, v), PF[i] if v == 1 else lerp(97, 54, v), .5 + .6*v) for i in range(n + 1)] for v in (0, .33, .67, 1)], lambda u, q: (u, (98 - q[1])/58), "under")
    for m.s in (1, -1): skirt(m, False); over(m, False); plates(m, False); leg(m, [92, 84, 75, 66, 58, 52, 45], 9)
    m.s = 1; A = np.linspace(-180, 180, 21); t = lambda i: .8 if i % 2 else -.5
    ring(m, "belt", [(lambda i, a: 101.8, .1, .06), (lambda i, a: 103.4 + t(i), 1.2, 0), (lambda i, a: 100.0, 2.0, .36), (lambda i, a: 96.6, 2.9, .72), (lambda i, a: 94.2 - t(i), 3.3, 1)], A, PEL)
    Z = [(12.5, 94.4), (25, 91.2), (44, 88.6), (66, 87.2), (90, 87), (114, 88.2), (136, 90.6), (156, 94), (180, 98.6)]
    for m.s in (1, -1): ring(m, "rope", [(lambda i, a: Z[i][1] + 1.35, 3.2, 0), (lambda i, a: Z[i][1], 4.4, .5), (lambda i, a: Z[i][1] - 1.35, 3.2, 1)], [a for a, z in Z], w_skirt)
    m.s = 1; skull(m, False); return m

# ---- gloves: cream wool, fingerless, fur edge under the elbow

G = np.array([41.98, -18.95, 97.7]); DD = nrm((-.3924, -.5409, .7439)); FF = nrm(WR - EL)
FP = nrm(FF - DD*FF.dot(DD)); PS = np.cross(DD, FP); PS = PS if PS[0] < 0 else -PS
HAND = lambda p: {"hand_l": 1.0}

def tube(m, c, r, n, isl, wf, vs=None, up=DD, cap=True):
    c = [np.array(x, float) for x in c]; A = np.linspace(0, 360, n + 1); pts, uvs = [], []; vs = vs or np.linspace(0, 1, len(c))
    for i, p in enumerate(c):
        t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = nrm(up - t*np.dot(up, t)); b = np.cross(t, a); b = b if b.dot(PS) > 0 else -b
        pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A])
        uvs.append([uv(isl, d/360, vs[i]) for d in A])
    if cap: pts.append([tuple(c[-1] + nrm(c[-1] - c[-2])*min(r[-1])*.6)]*(n + 1)); uvs.append([uv(isl, d/360, 1) for d in A])
    m.grid(pts, uvs, wf, lambda p: min(c, key=lambda q: np.linalg.norm(q - np.array(p))))

def fist(m, far):
    A = np.linspace(0, 360, 5 if far else 9)
    H = [-3.6, 3.6] if far else [-3.9, -3.2, -1.9, -1.6, 0, .3, 1.9, 2.2, 3.4, 3.9]
    pts, uvs = [], []
    for h in H:
        k = .8 if abs(h) > 3.6 and not far else .93 if h in (-1.6, .3, 2.2) else 1
        pts.append([tuple(G + DD*h + (-PS*2.75*math.cos(math.radians(a)) + FP*3.0*math.sin(math.radians(a)))*k) for a in A])
        uvs.append([uv("fist", a/360, (h + 4)/8) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]
    m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [WR - FF*1, WR + FF*1.6, G - FP*1.6 - PS*.4], [(2.35, 2.3), (2.7, 2.0), (3.6, 2.1)], 8, "palm", HAND, cap=False)
    tube(m, [G + DD*2.6 - FP*2.2 + PS*.8, G + DD*3.6 - FP*.2 + PS*2.6, G + DD*2.8 + FP*2.0 + PS*3.0], [(1.1, 1.1), (1.0, 1.0), (.75, .75)], 6, "finger", HAND)

F0, F1 = 25.3, 45.5
def gloves(lod):
    m = Mesh(); far = lod == 2; LOW = lambda p: {"lowerarm_l": 1.0}
    for m.s in (1, -1):
        arm(m, [25.3, 45.5] if far else [25.3, 29.5, 35, 41, 45.5], 3 if far else 8, "fore", F0, F1, .9 if far else .2)
        if not far:
            D = np.linspace(-180, 180, 13); R = [(29.2, .15, 1, 0), (28.8, 1.0, .86, 0), (26.2, 1.15, .4, 0), (24.6, .75, 0, .8)]
            m.grid([[arm_pt(s + (e if i % 2 else -e), d, o) for i, d in enumerate(D)] for s, o, v, e in R], [[uv("cuff", .5 + d/360, v) for d in D] for s, o, v, e in R], w_arm, lambda p: path(arm_s(p)), "cuff")
            # ice spike on the outer side, outward and up along the arm
            t, o, b = frame(30); q = math.radians(-22); n = o*math.cos(q) + b*math.sin(q); s = np.cross(t, n); c = np.array(arm_pt(29.6, -22, .9)); P = []
            for l, w, h in ((3.6, 0, -.5), (0, 1.25, 0), (-4.9, 0, 2.3)): p = c + t*l + n*h; P.append([tuple(p + s*w*x + n*w*.75*y) for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1), (-1, 0))])
            m.grid(P, [[uv("spike", u, v) for u in (0, .5, 1, .5, 0)] for v in (1, .62, 0)], LOW, lambda p: tuple(c + t*(np.array(p) - c).dot(t)), flat=True)
        fist(m, far)
    m.s = 1; return m

# ---- boots: fur boots with straps, one closed leg into the foot, split silver hoof tips
BZ0, BZ1 = 46.0, 5.0
FOOT = [(8.6, 12.3, 2.2, 5.5), (7.4, 12.3, 3.3, 9), (3.5, 12.4, 3.8, 11.8), (-.8, 12.7, 3.7, 9.6), (-5, 13.2, 3.9, 7.0), (-9, 13.8, 4.2, 5.4), (-13, 14.3, 3.6, 3.9), (-16, 14.6, 2.9, 3.3), (-17.4, 14.8, 1.4, 2.2)]
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1))
    def w(p):        # the top of the foot moves with the shin inside it
        t = sst(12.5, 6.5, p[2]); b = sst(-6.5, -11.5, p[1])*.9; return {"calf_l": (1 - t)*(p[1] > -4), "foot_l": (t if p[1] > -4 else 1)*(1 - b), "ball_l": b}
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 11); R = [(41, 1.0), (4, .5)] if far else [(45, .5), (39, .6), (32, .6), (25, .6), (18, .6), (12, .55), (5, .2)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[buv(d, z) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "b")
        D = np.linspace(-180, 180, 5 if far else 13); vee = lambda d: 2.2*max(0, 1 - abs(d)/60)
        C_ = [(50, 1.5, 0, 0), (41, 1.4, 1, 0)] if far else [(48.6, -.2, .03, 0), (50.2, 1.3, 0, .5), (46.6, 2.1, .4, 0), (42.6, 2.0, .78, 0), (40.2, 1.5, 1, 1.0)]
        m.grid([[leg_pt(d, z + (e if i % 2 else -e) - vee(d)*(v > .7 and not far), o) for i, d in enumerate(D)] for z, o, v, e in C_], [[uv("bcuff", abs(d)/180, v) for d in D] for z, o, v, e in C_], w_leg, lambda p: leg_c(p[2]), "c")
        F = [FOOT[i] for i in (1, 3, 7)] if far else FOOT[:7]
        Q = [0, 90, 270, 360] if far else [0, 38, 72, 90, 91, 269, 270, 288, 322, 360]
        def fp(f, q):
            y, x, fw, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; lo = 1.2 if -4.5 < y < 1 else 0; k = math.sin(min(r, math.pi/2))
            return (x + s*fw*(k if q not in (91, 269) else 1.0), y, max(0 if far else 1.6, h*max(0, math.cos(r))**.75) if q not in (91, 269) else lo)
        fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.84); rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in F]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
        if far: continue
        for e in (-1, 1):        # two hoof halves
            H = [(-9.6, 1.95, 2.35, 5.6), (-10.4, 2.0, 2.45, 5.5), (-14, 2.15, 2.25, 4.4), (-17, 1.95, 1.7, 2.9), (-18.8, 1.6, .8, 1.3)]; X = [(-1, 0), (-.9, .5), (-.45, .92), (.3, 1), (.86, .62), (1, 0)]; cx = lambda y: 14.1 - .05*(y + 12)
            P = [[(cx(y) + e*(o + hw*x), y, h*z) for x, z in X] for y, o, hw, h in H]; P.append([(cx(-19) + e*1.5, -19.0, .3)]*6)
            m.grid(P, [[uv("hoof", i/5, v) for i in range(6)] for v in (0, .1, .45, .78, .95, 1)], w, lambda p, e=e: (14.1 + e*2, p[1]*.9 - 1, .8))
    m.s = 1; return m

# ---- silver band with ice antlers; fit measured round the hair of ../head

HEAD = lambda p: {"head": 1.0}
CIR = [(0, 13.15, 158.6, 162.8), (12, 13.2, 159.8, 162.4), (28, 13.6, 160.2, 162.5), (45, 13.1, 160.3, 162.4),
       (63, 12.2, 160.3, 162.3), (81, 11.7, 160.2, 162.2), (105, 11.85, 160.0, 162.0), (135, 12.2, 159.5, 161.4), (180, 12.25, 159.0, 160.8)]
def cir(a, z, o=0): r = ip(CIR, abs(a)) + o; q = math.radians(a); return (r*math.sin(q), 1.95 - r*math.cos(q), z)

EDGE = [(0, 159.3, 161.7), (13, 160.3, 162.4), (24, 160.7, 163.0), (30, 160.1, 164.6), (37, 160.4, 162.8), (63, 160.3, 162.4), (81, 160.2, 162.2), (98, 160.0, 162.1), (106, 159.2, 163.4), (114, 159.8, 161.9), (150, 159.3, 161.3), (180, 157.8, 160.2)]        # angle, lower and upper edge
BEAM = [(10.2, -3.3, 161.4), (13.4, -2.0, 166.0), (17.4, .4, 171.0), (18.9, 3.2, 177.0), (17.6, 5.6, 183.0), (15.0, 6.8, 188.2)]; BR_ = [1.5, 1.45, 1.35, 1.2, .95, .55]
TINE = [((13.4, -2.0, 166.2), (13.0, -4.4, 170.4), (13.6, -4.6, 174.4), .5), ((17.2, .3, 170.8), (21.0, 2.0, 173.0), (23.4, 3.4, 177.6), .5), ((18.7, 3.6, 178.2), (15.4, 1.8, 180.8), (14.4, 1.2, 184.6), .5)]
def helm(lod):
    m = Mesh(); far = lod == 2; T = [EDGE[i] for i in (0, 5, 11)] if far else EDGE
    A = [-r[0] for r in T[:0:-1]] + [r[0] for r in T]; lo, hi = (lambda a: ip(EDGE, abs(a), 1)), (lambda a: ip(EDGE, abs(a), 2)); g = 1.2 if far else 0
    m.grid([[cir(a, hi(a), .3 + g) for a in A], [cir(a, lo(a), .3 + g) for a in A]], [[uv("band", abs(a)/180, v) for a in A] for v in (.03, .97)], HEAD, lambda p: (0, 1.95, p[2]), back=None if far else DARK)
    for m.s in (1, -1):
        if far:
            horn(m, [BEAM[0], BEAM[3], (15.0, 6.8, 189)], [1.7, 1.4, 0], 3, "antler", HEAD, tip=0)
            for a, b, c, r in TINE[1:]: horn(m, [a, c], [1.15, 0], 3, "antler", HEAD, tip=0, v0=.4)
            continue
        horn(m, BEAM, BR_, 6, "antler", HEAD, tip=.8)
        for a, b, c, r in TINE: horn(m, [a, b, c], [1.1, .95, .55], 4, "antler", HEAD, tip=.7, v0=.45)
    m.s = 1
    y = -11.55; O = [(0, 1), (.72, .3), (.72, -.3), (0, -1), (-.72, -.3), (-.72, .3), (0, 1)] if not far else [(0, 1), (.8, 0), (0, -1), (-.8, 0), (0, 1)]; zc = 161.3; U = lambda x, z: uv("gem", .5 + x/2*.98, .5 - z/2*.98)
    if far: m.grid([[(-1.7, y - 1.4, zc), (0, y - 1.4, zc + 2.4)], [(0, y - 1.4, zc - 2.4), (1.7, y - 1.4, zc)]], [[U(-1, 0), U(0, 1)], [U(0, -1), U(1, 0)]], HEAD, (0, 0, zc)); return m
    m.grid([[(x*1.9, y + .3, zc + z*2.4) for x, z in O], [(x*1.9, y - .35, zc + z*2.4) for x, z in O], [(0, y - .95, zc)]*7], [[U(x, z) for x, z in O]]*2 + [[U(0, 0)]*7], HEAD, (0, 0, zc), flat=True)
    D = [(0, 1), (1, .1), (0, -1), (-1, .1), (0, 1)]; z = 157.5; V = lambda x, q: uv("drop", .5 + x/2, .5 - q/2)        # the short drop
    m.grid([[(x*.75, y + .15, z + q*1.5) for x, q in D], [(0, y - .4, z + .1)]*5], [[V(x, q) for x, q in D], [V(0, 0)]*5], HEAD, (0, 0, z), flat=True)
    return m

PIECES = {"helm_g4": helm, "armor_g4": armor, "pants_g4": pants, "gloves_g4": gloves, "boots_g4": boots}

