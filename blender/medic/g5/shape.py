"""Grade 5 Shogun set of the Medic, "The Tea Alchemist". Body, seams and mesh code from ../g4/shape.py; headpiece in helm.py.
Centimetres on the game's skeleton, front is -Y. Mirrored parts are built on her left (+X) and mirrored with Mesh.s = -1."""
import math
import numpy as np
def ip(rows, x, c=1): return float(np.interp(x, [r[0] for r in rows], [r[c] for r in rows]))
def lerp(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def smooth(rows, x, c=1):
    k = [r[0] for r in rows]; v = [r[c] for r in rows]; x = min(max(x, k[0]), k[-1]); i = min(max(int(np.searchsorted(k, x)) - 1, 0), len(k) - 2); h = k[i+1] - k[i]; t = (x - k[i]) / h
    m = lambda j: (v[min(j+1, len(v)-1)] - v[max(j-1, 0)]) / (k[min(j+1, len(k)-1)] - k[max(j-1, 0)])
    return (2*t**3 - 3*t*t + 1)*v[i] + (t**3 - 2*t*t + t)*h*m(i) + (-2*t**3 + 3*t*t)*v[i+1] + (t**3 - t*t)*h*m(i+1)

# texture islands packed into the 1024 atlas with 8 px of paint around each
SIZE = dict(
    tfront=(270, 250), tback=(90, 200), neck=(330, 42), sleeve=(170, 110), cuff=(200, 44), askin=(60, 70), lacq=(150, 76), cord=(30, 230), knot=(110, 110), gtas=(26, 60),
    cab=(210, 236), cabs=(76, 200), gold=(30, 30), band=(420, 48), ray=(34, 130), blossom=(116, 116), base=(210, 110), tassel=(36, 90), pad=(100, 100), fmask=(190, 290),
    pelvis=(24, 24), leg=(130, 160), skirt=(370, 220), white=(370, 60), under=(24, 24), sash=(300, 70), rope=(220, 24), bow=(80, 80), tail=(50, 130), pot=(150, 90), brown=(24, 24), bottle=(110, 110),
    fore=(140, 110), needle=(120, 130), wrap=(160, 40), fist=(130, 76), palm=(70, 50), finger=(50, 36), sock=(170, 210), foot=(190, 110), sole=(130, 20), dark=(24, 24)
)
def pack():
    order = sorted(SIZE, key=lambda k: (-SIZE[k][1], -SIZE[k][0], k))
    for sc in np.arange(1.15, .55, -.01):
        occ = np.zeros((256, 256), int); out = {}
        for k in order:
            w, h = (math.ceil((x*sc + 16)/4) for x in SIZE[k]); I = np.pad(occ.cumsum(0).cumsum(1), ((1, 0), (1, 0))); F = I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w]; free = np.argwhere(F == 0)
            if not len(free): break
            y, x = free[0]; occ[y:y+h, x:x+w] = 1; out[k] = (int(x)*4 + 8, int(y)*4 + 8, w*4 - 16, h*4 - 16)
        else: return out
ISL = pack()
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)
DARK = lambda u, v: uv("dark", u, v)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2]); w = {(k[:-2] + "_r" if m.s < 0 and k.endswith("_l") else k[:-2] + "_l" if m.s < 0 and k.endswith("_r") else k): x for k, x in w.items() if x > .004}; k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        """ref: point, or function point -> point, that the faces look away from. back: uv function for a second side with its own vertices."""
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0]); ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]; U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1): a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i])); [m.tri([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3; q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s; tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# ---- torso: z, half width, front y, back y (identical to g0/g1/g2 for seamless mixing)
TOR = [(80, 15.2, -7.6, 9.5), (88, 16.9, -8.4, 10.6), (93, 16.4, -8.8, 10.6), (97, 14.9, -9.0, 9.4), (102, 12.6, -9.0, 7.4), (106, 11.4, -9.0, 6.0), (110, 11.3, -9.2, 5.8), (114, 12.1, -9.6, 6.5), (118, 13.2, -10, 7.7), (122, 14.0, -10, 8.6),
       (126, 14.7, -8.5, 9.3), (129.5, 15.3, -6.9, 9.3), (132.5, 14.8, -5.2, 8.9), (134.6, 12.6, -4.1, 8.2), (136.0, 9.2, -3.5, 7.2), (137.0, 6.4, -3.15, 6.5), (138.2, 4.85, -2.95, 6.1)]
Z1 = 138.2; Z0 = 96.0
def torso(a, z, off=0):
    w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = lerp(f, b, .5); x = (w + off) * math.copysign(abs(s) ** .92, s); y = yc - ((yc - f) if c > 0 else (b - yc)) * math.copysign(abs(c) ** .85, c) - off * c
    if c > 0:
        for k in (-1, 1): y -= 4.9 * math.exp(-((x - k * 6.3) / 4.4) ** 2 - ((z - 121.0) / (3.7 if z < 121.0 else 5.2)) ** 2) * c ** .3
    return (x, y, z)
SP = [("pelvis", 94), ("spine_01", 97.5), ("spine_02", 101.7), ("spine_03", 108), ("spine_04", 115.5), ("spine_05", 125), ("spine_05", 131.5), ("neck_01", 134.8), ("neck_02", 138.39)]
def w_tor(p):
    z = p[2]
    if z <= SP[0][1]: return {"pelvis": 1.0}
    for (a, za), (b, zb) in zip(SP, SP[1:]):
        if z <= zb:
            t = (z - za) / (zb - za); w = {a: 1.0} if a == b else {a: 1 - t, b: t}
            if z > 131.5 and abs(p[0]) > 6: k = sst(6, 10, abs(p[0])); w = {**{n: v * (1 - k) for n, v in w.items()}}; w["spine_05"] = w.get("spine_05", 0) + k
            return w
    return {"neck_02": 1.0}
def tuv(a, z): return uv("tfront", .5 + a / 180, (Z1 - z) / (Z1 - Z0))
def shell(m, zs, off, FA, BA, grp):
    tb = lambda f: lambda a, z: uv("tback", f(a), (Z1 - z) / (Z1 - Z0))
    for A, f in ((FA, tuv), (BA, tb(lambda a: (180 - a) / 90)), ([360 - a for a in BA], tb(lambda a: (a - 180) / 90))):
        m.grid([[torso(a, z, off(z)) for a in A] for z in zs], [[f(a, z) for a in A] for z in zs], w_tor, lambda p: (0, 0, p[2]), grp)

# ---- arm: along the bones from the clavicle to the wrist; angle 0 is outer side, +90 front
P0, SH, EL, WR = np.array([8.6, 1.4, 133.6]), np.array([19.4, .2, 133.5]), np.array([34.42, -.59, 114.57]), np.array([45.46, -15.82, 100.36]); L0, L1, L2 = np.linalg.norm(SH - P0), np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
def path(s):
    f = lambda q: P0 + (SH - P0) * (q + L0) / L0 if q < 0 else SH + (EL - SH) * q / L1 if q < L1 else EL + (WR - EL) * (q - L1) / L2
    return sum(f(s + d) for d in (-2.4, -1.2, 0, 1.2, 2.4)) / 5
ARM = [(-10, 1.4), (-6, 2.6), (-2, 3.55), (2, 4.1), (7, 4.35), (13, 4.05), (20, 3.6), (24.5, 3.5), (29, 3.75), (35, 3.4), (42, 2.65), (47.5, 2.4)]
def frame(s): t = nrm(path(s + .8) - path(s - .8)); o = np.array([.9, 0, .45]) if s > 2 else np.array([.45, 0, .9]); o = nrm(o - t * o.dot(t)); b = np.cross(t, o); return t, o, b if b[1] < 0 else -b
def arm_pt(s, deg, off=0): t, o, b = frame(s); q = math.radians(deg); r = smooth(ARM, s) + off; return tuple(path(s) + o * r * math.cos(q) + b * r * math.sin(q))
SS = np.linspace(-10, 48, 117); PP = np.array([path(x) for x in SS])
def arm_s(p): return SS[np.argmin(np.linalg.norm(PP - np.array(p), axis=1))]
def w_arm(p):
    s = arm_s(p)
    if s < 4: t = sst(-5, 4, s); k = sst(-4, -9, s); return {"clavicle_l": (1 - t) * (1 - k), "spine_05": (1 - t) * k, "upperarm_l": t}
    if s < 36: t = sst(L1 - 4, L1 + 4, s); return {"upperarm_l": 1 - t, "lowerarm_l": t}
    t = sst(44, 48, s); return {"lowerarm_l": 1 - t, "hand_l": t}
A0, A1 = -10, 30
def arm(m, ss, n, isl, s0, s1, off=0, grp="arm"):
    D = np.linspace(-180, 180, n + 1); m.grid([[arm_pt(s, d, off) for d in D] for s in ss], [[uv(isl, .5 + d/360, (s - s0)/(s1 - s0)) for d in D] for s in ss], w_arm, lambda p: path(arm_s(p)), grp)

def disc(m, c, ax, rows, n, isl, rmax, wf):
    ax = nrm(ax); u = nrm(np.cross([0, 0, 1.], ax)); v = np.cross(ax, u); c = np.array(c); A = np.linspace(0, 360, n + 1); D = [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in A]
    m.grid([[tuple(c + ax*h + (u*x + v*y)*r) for x, y in D] for r, h in rows], [[uv(isl, .5 + .5*x*min(r, rmax*.95)/rmax, .5 - .5*y*min(r, rmax*.95)/rmax) for x, y in D] for r, h in rows], wf, tuple(c - ax*4))
def lathe2(m, c, up, front, rows, n, isl, wf):
    c, up = np.array(c, float), nrm(up); a = np.array(front, float); a = nrm(a - up*a.dot(up)); b = np.cross(up, a); A = np.linspace(-180, 180, n + 1)
    m.grid([[tuple(c + up*h + (a*math.cos(math.radians(d)) + b*math.sin(math.radians(d)))*r) for d in A] for h, r, v in rows], [[uv(isl, .5 + d/360, v) for d in A] for h, r, v in rows], wf, lambda p: tuple(c + up*np.dot(np.array(p) - c, up)*.99))


# ---- kimono jacket
loose = lambda z: .25 + .75*math.exp(-((z - 110.5)/3.2)**2)        # a little blouse over the sash
NECK = [(180, 137.7), (135, 137.4), (100, 137.3), (70, 136.9), (46, 135.4), (31, 132.2), (21, 128.4), (10, 124.2), (0, 120.8), (-13, 116.6), (-26, 112.0), (-38, 106.8), (-44, 102.0)]     # her left side lies on top
def band_on(m, path_, isl, hw, o, wf, u0=0, u1=1):
    """raised cloth band on the torso along (angle, z) points"""
    P = [np.array(torso(a, z)) for a, z in path_]; n = len(P); rows = [[], [], [], []]; L = np.concatenate([[0], np.cumsum([np.linalg.norm(P[i+1] - P[i]) for i in range(n - 1)])]); L /= L[-1]
    for i, (a, z) in enumerate(path_):
        t = nrm(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); pa = (np.array(torso(a + 1, z)) - torso(a - 1, z))/2; pz = (np.array(torso(a, z + .2)) - torso(a, z - .2))/.4; s = nrm(np.cross(nrm(np.cross(pa, pz)), t)); da, dz = np.linalg.lstsq(np.stack([pa, pz], 1), s, rcond=None)[0]
        for r, (k, d) in zip(rows, ((-1.05, o - .6), (-1, o), (1, o), (1.05, o - .6))): r.append(torso(a + da*hw*k, z + dz*hw*k, loose(z) - .2 + d))
    m.grid(rows, [[uv(isl, lerp(u0, u1, l), v) for l in L] for v in (0, .08, .92, 1)], wf, lambda p: (0, .5, p[2] - 1))
def on_x(x, z, off):        # torso front at a given x
    lo, hi = 0, 90
    for _ in range(30): a = (lo + hi)/2; lo, hi = (a, hi) if torso(a, z, off)[0] < x else (lo, a)
    return torso(a, z, off)
# pauldron: her left shoulder only, three red lacquer plates
PD = [-76, -67, -34, 0, 34, 67, 76]
PW = [lambda p: {"clavicle_l": .72, "upperarm_l": .28}, lambda p: {"clavicle_l": .40, "upperarm_l": .60}, lambda p: {"clavicle_l": .18, "upperarm_l": .82}]
def plate(m, rows, D, wf, lip=1.1):
    e = max(abs(d) for d in D); m.grid([[arm_pt(s, d*k, lip if abs(d) == e and len(D) > 5 else o) for d in D] for s, o, k, v in rows], [[uv("lacq", .5 - d/2/e, v) for d in D] for s, o, k, v in rows], wf, lambda p: path(arm_s(p)))
# cabinet: leans with the hanging hair, which falls between it and the jacket
CT = math.atan(.238); CU, CN = np.array([0, math.sin(CT), math.cos(CT)]), np.array([0, math.cos(CT), -math.sin(CT)]); CO = np.array([0, 9.5, 107.0]); CW, CH, CD = 11.5, 25.6, 8.8
cab = lambda x, h, d: tuple(CO + np.array([x, 0, 0]) + CU*h + CN*d)
W_C = lambda p: {"spine_05": .6, "spine_04": .4}
def cabinet(m, far):
    mid = np.array(cab(0, CH/2, CD/2)); q = lambda pts, isl, us, vs: m.grid(pts, [[uv(isl, u, v) for u in us] for v in vs], W_C, tuple(mid), flat=True)
    if far: q([[cab(x, h, CD) for x in (CW, -CW)] for h in (CH, 0)], "cab", (0, 1), (0, 1))
    else:
        X, H = (CW, CW - 1.2, -CW + 1.2, -CW), (CH, CH - 1.2, 1.2, 0); q([[cab(x, h, CD - (.55 if abs(x) < CW - .5 and 0 < h < CH - .5 else 0)) for x in X] for h in H], "cab", [.5 - x/2/CW for x in X], [1 - h/CH for h in H])
    for s in (1, -1): q([[cab(s*CW, h, d) for d in (0, CD)] for h in (CH, 0)], "cabs", (0, 1), (0, 1))
    for h in (CH, 0): q([[cab(x, h, d) for x in (CW, -CW)] for d in (0, CD)], "cabs", (.3, .3), (.12, .88)) if h else q([[cab(x, h, d) for x in (CW, -CW)] for d in (0, CD)], "cabs", (.45, .55), (.45, .5))
    # solid padded back board between jacket and box, below the hair tips; higher at both sides, where no hair hangs
    def back(x, z):        # jacket at the back at a given x
        lo, hi = 90, 180
        for _ in range(30): a = (lo + hi)/2; lo, hi = (a, hi) if torso(a, z, loose(z))[0] > abs(x) else (lo, a)
        return np.array([x, torso(a, z, loose(z))[1] - .7, z])
    box = lambda x, z: np.array([x, CO[1] + (z - CO[2])*math.tan(CT) + .3, z]); W = lambda p: W_C(p) if p[1] > box(0, p[2])[1] - .1 else w_tor(p); X0 = 10.7; Z = (107.2, 119) if far else (106.8, 111, 115.5, 120, 124.5)
    for s in (1, -1): m.grid([[tuple(back(s*X0, z))] + ([] if far else [tuple((back(s*X0, z) + box(s*X0, z))/2 + (s*(.7 if 107 < z < 124 else .2), 0, 0))]) + [tuple(box(s*X0, z))] for z in Z], [[uv("pad", u, (Z[-1] - z)/18) for u in ((.05, .95) if far else (.05, .5, .95))] for z in Z], W, lambda p: (0, p[1], p[2]))
    T = [(X0, 119), (-X0, 119)] if far else [(X0, 124.5), (8.9, 124.0), (7.3, 116.4), (0, 115.4), (-7.3, 116.4), (-8.9, 124.0), (-X0, 124.5)]
    m.grid([[tuple(f(x, z)) for x, z in T] for f in (back, box)], [[uv("pad", .5 + x/24, v) for x, z in T] for v in (.1, .45)], W, (0, 9, 60))
    if far: return
    m.grid([[tuple(f(x, Z[0])) for x in (X0, -X0)] for f in (back, box)], [[uv("pad", u, v) for u in (0, 1)] for v in (.8, 1)], W, (0, 9, 160)); q([[cab(x, h, 0) for x in (CW, -CW)] for h in (CH, 0)], "cabs", (.45, .55), (.45, .5))
    e = .28; k = 3.3
    for sx in (1, -1):
        for h0, sh in ((CH, 1), (0, -1)):      # gold corner caps, a real edge in the outline
            x1, x0, h1, h2, d1, d0 = sx*(CW + e), sx*(CW - k), h0 + sh*e, h0 - sh*k, CD + e, CD - k; g = lambda pts: m.grid(pts, [[uv("gold", u, v) for u in (0, 1)] for v in (0, 1)], W_C, tuple(mid), flat=True)
            g([[cab(x1, h1, d1), cab(x0, h1, d1)], [cab(x1, h2, d1), cab(x0, h2, d1)]]); g([[cab(x1, h1, d1), cab(x1, h1, d0)], [cab(x1, h2, d1), cab(x1, h2, d0)]]); g([[cab(x1, h1, d1), cab(x0, h1, d1)], [cab(x1, h1, d0), cab(x0, h1, d0)]])
KZ = 121.3
def knot(m, far):
    c = np.array([0, -14.0, KZ]); W = lambda p: w_tor((0, 0, KZ)); f = lambda x, z, d=0: tuple(c + (x, -d, z)); ku = lambda x, z: uv("knot", .5 + x/7.6, .5 - z/7.6)
    if far:
        for a, b in ((3.6, 1.3), (1.3, 3.6)): m.grid([[f(x, z) for x in (-a, a)] for z in (b, -b)], [[ku(x, z) for x in (-a, a)] for z in (b, -b)], W, (0, 0, KZ))
        return
    P = [(1.05, 1.05), (1.5, 2.6), (.8, 3.6), (-.8, 3.6), (-1.5, 2.6), (-1.05, 1.05)]; O = []       # one arm with a rounded end, turned four times
    for k in range(4): O += [(x*math.cos(-k*math.pi/2) - z*math.sin(-k*math.pi/2), x*math.sin(-k*math.pi/2) + z*math.cos(-k*math.pi/2)) for x, z in P[::-1][:-1]]
    O.append(O[0]); m.grid([[f(0, 0, 1.0)]*len(O), [f(x, z, .35) for x, z in O], [f(x*1.03, z*1.03, -1.5) for x, z in O]], [[ku(0, 0)]*len(O), [ku(x*.93, z*.93) for x, z in O], [ku(x, z) for x, z in O]], W, tuple(c + (0, 6, 0)))
    for s in (1, -1): lathe2(m, (s*1.2, -13.2, 111.8), (-s*.04, -.09, 1), (0, -1, 0), [(0, 0, 1), (.1, .95, .97), (3.6, .55, .4), (6.6, .3, 0)], 4, "gtas", W)
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: shell(m, [96.5, 109.5, 121, 131, 138.2], loose, [-90, -32, 32, 90], [90, 180], "+t")
    else: shell(m, [96.0, 104, 107, 110.5, 114.5, 118, 121.5, 126, 130.5, 134.8, 136.6, 138.2], loose, [-90, -62, -38, -17, 0, 17, 38, 62, 90], [90, 118, 148, 180], "+b")
    slim = lambda d, o: .2 + (o - .2)*(.62 + .38*math.cos(math.radians(d)))         # less cloth in the armpit
    for m.s in (1, -1):
        n = 3 if far else 10; D = np.linspace(-180, 180, n + 1); G = lambda R, isl, ref=None: m.grid([[arm_pt(s, d, slim(d, o)) for d in D] for s, o, v in R], [[uv(isl, .5 + d/360, v) for d in D] for s, o, v in R], w_arm, ref or (lambda p: path(arm_s(p) - .5)))
        sv = lambda s: (s + 8)/24; av = lambda s: (s - 12)/18
        G([(-8, .9, 0), (14, 2.1, 1)] if far else [(-8, .3, 0), (-2, .6, sv(-2)), (4, 1.0, sv(4)), (10, 1.35, sv(10)), (14.8, 1.6, sv(14.8))], "sleeve")
        G([(14, 2.1, 0), (18.4, 2.4, 1)] if far else [(14.2, 1.3, 0), (14.4, 2.1, .08), (18.3, 2.35, .9), (18.4, 1.8, 1)], "cuff")
        G([(16, .2, av(16)), (29.5, .2, 1)] if far else [(13.5, .15, av(13.5)), (20, .15, av(20)), (24.5, .1, av(24.5)), (29.5, 0, 1)], "askin")
        if not far: G([(18.35, 2.0, .5), (17.0, .1, .5)], "dark", tuple(path(8)))        # closes the sleeve from below
    m.s = 1
    if far: plate(m, [(-4.4, 3.8, .85, .1), (5, 3.8, 1, .95)], [-70, 0, 70], PW[0]); plate(m, [(4.6, 3.2, 1, .1), (13.8, 3.8, 1, .95)], [-70, 0, 70], PW[1])
    else:
        for (a, b, o0, o1), w in zip(((-4.0, 5.0, 2.9, 3.6), (3.8, 9.6, 2.4, 3.5), (8.4, 14.2, 2.4, 3.5)), PW): plate(m, ([(a - 1.4, 4.3, .8, 0)] if a < 0 else []) + [(a, o0, .86 if a < 0 else 1, .12), (b - .35, o1, 1, .93), (b, 1.3, 1, 1)], PD, w)
        band_on(m, [(-a, z) for a, z in NECK[:9]] + [(5, 119.0)], "neck", 2.1, .62, w_tor, 0, .72); band_on(m, NECK, "neck", 2.1, .98, w_tor)
        for m.s in (1, -1):        # shoulder cords, from the lower cabinet edge under the arm, over the shoulder to its top
            K = [cab(CW + .5, 3.6, 1.4), (11.9, 7.0, 110.6), torso(74, 113.5, 1.4), torso(57, 118.5, 1.1), torso(51, 125.5, 1.1), on_x(11.0, 131.0, .9), (10.6, -1.0, 136.3), (10.2, 3.2, 137.2), (9.6, 8.4, 135.8), cab(8.8, CH - .4, .3)]
            tube(m, K, [(1.0, 1.0)]*len(K), 5, "cord", lambda p: W_C(p) if p[1] > 9 else w_tor((0, 0, min(p[2], 131.4))), np.array([1., 0, .2]), np.array([0, -1., 0]), vs=None, cap=False)
            for Q in ([(2.4, KZ + 1.2, -13.6), on_x(7.0, KZ + 2.4, 1.3), on_x(11.2, KZ + 4.4, 1.3)], [(2.4, KZ - 1.4, -13.4), on_x(7.0, KZ - 4.0, 1.5), on_x(11.4, KZ - 7.0, 1.7)]):
                Q[0] = (Q[0][0], Q[0][2], Q[0][1]); m.grid([[(x, y, z + d) for x, y, z in Q] for d in (.6, -.6)], [[uv("cord", v, i/2) for i in range(3)] for v in (.1, .4)], w_tor, lambda p: (0, 3, p[2]))
        m.s = 1
    cabinet(m, far); knot(m, far); return m

# ---- legs, pelvis, skirt profile
LEG = [(3, 12.4, 3.5, 3.1), (8, 12.4, 3.5, 3.0), (14, 12.1, 3.2, 3.2), (20, 11.9, 2.8, 3.8), (27, 11.7, 2.4, 4.8), (34, 11.4, 1.8, 5.4), (41, 11.1, .8, 5.0), (46, 10.9, -.3, 4.9), (51, 10.6, -.8, 5.4), (57, 10.3, -.5, 6.2), (64, 10.0, 0, 7.1), (74, 9.5, .4, 8.0), (84, 8.8, .9, 8.4), (92, 8.2, 1.0, 8.0)]
def leg_c(z): return (smooth(LEG, z, 1), smooth(LEG, z, 2), z)
def leg_pt(deg, z, off=0): r = smooth(LEG, z, 3) + off; q = math.radians(deg); c = leg_c(z); return (c[0] + r*math.sin(q), c[1] - r*math.cos(q), z)
def w_leg(p):
    z = p[2]
    if z > 82: t = sst(94, 83, z); return {"pelvis": 1 - t, "thigh_l": t}
    if z > 40: t = sst(54, 44, z); return {"thigh_l": 1 - t, "calf_l": t}
    t = sst(12.5, 6.5, z); return {"calf_l": 1 - t, "foot_l": t}
def leg(m, zs, n, off=0, grp="leg"):
    D = np.linspace(-180, 180, n + 1); m.grid([[leg_pt(d, z, off) for d in D] for z in zs], [[uv("leg", .5 + d/360, (92 - z)/46) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]), grp)

SK = [(60, 23.0, -9.8, 10.9), (66, 22.2, -10.2, 11.3), (80, 19.8, -10.9, 12.2), (90, 17.8, -10.7, 11.9), (96, 16.2, -10.2, 10.9), (102, 13.6, -9.9, 8.3), (106, 12.0, -9.8, 6.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*s, yc - ((b - f)/2 + off)*c, z)
def w_skirt(p):
    k = .62*sst(95, 70, p[2]); l = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
PEL = lambda p: {"pelvis": 1.0}

SLIT = -4
hemw = lambda t: .9*math.cos(2*math.pi*t) + .5*math.sin(6*math.pi*t)
def skp(t, v, white=False, off=0):      # t 0..1 from the front opening round over her left side
    top, hem = (93, 60.2) if white else (97, 64.2); z = lerp(top, hem - hemw(t), v); o = (6.5 if white else 14)*sst(92, 63, z); a = lerp(SLIT + o, SLIT + 360 - o, t); return sk(a, z, off + (lerp(-.3, .75, v) if white else lerp(.4, 1.35, v)))
def skx(x, z, off): w = ip(SK, z, 1) + off; return np.array(sk(math.degrees(math.asin(x/w)), z, off))
def ring_band(m, isl, rows, n, wf, grp=None):
    A = np.linspace(-180, 180, n + 1); m.grid([[sk(a, z, o) for a in A] for z, o, v in rows], [[uv(isl, abs(a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, p[2]), grp)
def hang(a): q = math.radians(a); return np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0])
def bottle(m, a, z, far, r=2.75):
    o, _ = hang(a); c = np.array(sk(a, z, r + 1.0)); c[2] = z; W = w_skirt((c[0], c[1], 88))
    rows = [(0, r*1.15, .97), (8.8, .9, .03)] if far else [(0, 0, 1), (.2, r*.5, .97), (1.1, r*.86, .86), (2.7, r, .68), (4.3, r*.8, .5), (5.4, 1.05, .37), (7.0, .95, .25), (7.1, 1.25, .22), (8.4, 1.15, .06), (8.5, 0, 0)]
    lathe2(m, c, (0, 0, 1.), o, rows, 3 if far else 8, "bottle", lambda p: W)
    if not far: t = np.array(sk(a, 95.8, 1.5)); tube(m, [c + (0, 0, 7.6), t], [(.35, .35)]*2, 3, "brown", lambda p: W, o, hang(a)[1], cap=False)
def teapot(m, far):
    a = -50; o, s = hang(a); z0 = 80.0; c = np.array(sk(a, z0 + 3, 4.5)); c[2] = z0; W = lambda p: w_skirt((-12, 0, 86)); A = np.linspace(0, 360, 4 if far else 11)
    R = [(0, 4.4, 1), (6.8, 0, .1)] if far else [(0, 0, 1), (0, 2.7, .97), (1.3, 4.0, .82), (3.0, 4.45, .6), (4.7, 3.6, .38), (5.3, 2.3, .27), (5.7, 2.2, .22), (6.3, .6, .1), (7.1, .6, .05), (7.3, 0, 0)]
    m.grid([[tuple(c + (s*math.cos(math.radians(d)) + o*.8*math.sin(math.radians(d)))*r + (0, 0, h)) for d in A] for h, r, v in R], [[uv("pot", d/360, v) for d in A] for h, r, v in R], W, lambda p: tuple(c + (0, 0, min(max(p[2] - z0, 1), 5))))
    if far: return
    P = lambda x, h: c + s*x + (0, 0, h); up = np.array([0, 0, 1.])
    tube(m, [P(3.3, 2.0), P(5.3, 3.2), P(6.2, 5.2), P(7.2, 6.0)], [(1.2, 1.1), (.85, .85), (.6, .6), (.7, .7)], 6, "pot", W, up, o, vs=[.66, .55, .46, .40])
    tube(m, [P(3.0, 5.0), P(3.6, 7.6), P(2.0, 10.4), P(-2.0, 10.4), P(-3.6, 7.6), P(-3.0, 5.0)], [(.42, .42)]*6, 4, "pot", W, o, up, vs=[.66, .5, .42, .42, .5, .66], cap=False)
    tube(m, [P(0, 10.0), np.array(sk(a, 97, 1.6))], [(.5, .5)]*2, 4, "brown", W, o, s, cap=False)
def bow(m):
    f = lambda x, z, d: tuple(skx(x, z, d)); far0 = lambda p: (p[0]*.6, 2, p[2])
    for s in (1, -1):
        L = [(.6, 100.6, .9, 2.6, 3.2), (3.0, 99.6, 1.7, 2.3, 4.6), (5.6, 97.0, 2.1, 2.0, 4.4), (6.9, 94.2, 1.5, 1.9, 2.9)]; r = [[], [], []]      # hanging loop: x, z, half width, off at the edge and in the middle
        for i, (x, z, w, e, h) in enumerate(L): d = nrm((s*.62, .78)) if i else np.array([0, 1.]); [q.append(f(s*x + d[0]*w*k, z + d[1]*w*k, h if k == 0 else e)) for q, k in zip(r, (1, 0, -1))]
        m.grid(r, [[uv("bow", u, v) for u in (0, .33, .7, 1)] for v in (0, .5, 1)], PEL, far0)
        T = [(1.3, 98.5, 2.2), (2.5, 91.5, 2.6), (3.6, 85.0, 2.5), (4.4, 80.2, 2.4)]; r = [[], [], [], []]
        for i, (x, z, e) in enumerate(T): w = 1.0 + .22*i; [q.append(f(s*x + k*w, z + (s*k*1.1 if i == 3 else 0), e + d)) for q, (k, d) in zip(r, ((-1, -.7), (-.95, .25), (.95, .25), (1, -.7)))]
        m.grid(r, [[uv("tail", .5 + s*(u - .5), v) for v in (0, .36, .7, 1)] for u in (0, .06, .94, 1)], w_skirt, far0)
    X = (-1.7, -1.35, 1.35, 1.7); Z = (102.4, 102.0, 98.4, 98.0); m.grid([[f(x, z, 4.3 if abs(x) < 1.5 and 98.2 < z < 102.2 else 2.0) for x in X] for z in Z], [[uv("bow", .5 + x/8, .5 + (100 - z)/9) for x in X] for z in Z], PEL, far0)

def pants(lod):
    m = Mesh(); far = lod == 2; ax = lambda p: (0, .5, p[2]); suv = lambda i, t, v: uv(i, 1 - abs(2*t - 1), v)
    if far:
        T = np.linspace(0, 1, 8); m.grid([[skp(t, v) for t in T] for v in (0, 1)], [[suv("skirt", t, v) for t in T] for v in (0, 1)], w_skirt, ax); m.grid([[skp(t, v, True) for t in T] for v in (.85, 1)], [[suv("white", t, v) for t in T] for v in (.5, 1)], w_skirt, ax)
        A = [30, 90, 150, 210, 270, 330, 390]; m.grid([[sk(a, z, o) for a in A] for z, o in ((105.3, 2.1), (95.2, 2.7))], [[uv("sash", i % 2*.4, v) for i in range(7)] for v in (0, 1)], PEL, ax)
        for m.s in (1, -1): leg(m, [85, 46], 4, .3)
        m.s = 1; bottle(m, 62, 82.5, True, 3.2); teapot(m, True); return m
    zs = [102, 96, 89, 82]; A = np.linspace(-180, 180, 13)
    m.grid([[torso(a, z, -.15) for a in A] for z in zs] + [[(0, 1, 79.5)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 92 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    T = np.linspace(0, 1, 23); V = [0, .25, .5, .75, 1]; m.grid([[skp(t, v) for t in T] for v in V], [[suv("skirt", t, v) for t in T] for v in V], w_skirt, ax)
    T = np.linspace(0, 1, 21); V = [.1, .5, .75, 1]; m.grid([[skp(t, v, True) for t in T] for v in V], [[suv("white", t, v) for t in T] for v in V], w_skirt, ax)
    m.grid([[skp(t, v, True, -.3) for t in T] for v in (.12, 1)], [[uv("under", .5, .5)]*len(T)]*2, w_skirt, lambda p: tuple(np.array(p)*(3, 3, 1)))       # inside, seen between the legs
    D = np.linspace(-180, 180, 11)       # loose trousers, gathered at the knee and tucked into the socks
    for m.s in (1, -1): R = [(88, .15), (78, .3), (70, .7), (64, 1.2), (59.5, 1.6), (55.5, 1.35), (52.3, .45), (50.5, .3), (46, .1)]; m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[uv("leg", .5 + d/360, (92 - z)/46) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "leg")
    m.s = 1
    ring_band(m, "sash", [(105.2, .3, 0), (105.4, 1.35, .06), (100.4, 1.75, .5), (95.3, 1.95, .95), (95.0, .5, 1)], 18, PEL); ring_band(m, "rope", [(102.3, 1.4, 0), (100.7, 2.6, .5), (99.1, 1.6, 1)], 18, PEL)
    bow(m); teapot(m, False)
    for a, z in ((40, 81.0), (61, 84.0), (81, 81.6)): bottle(m, a, z, False)
    return m

# ---- gloves: the closed fists of every grade
FF = nrm(WR - EL)
HANDS = {1: (np.array([47.36, -20.28, 94.78]), nrm((0, -.825, .522))), -1: (np.array([47.47, -20.37, 95.28]), nrm((.1, -.597, .796)))}
HAND = lambda p: {"hand_l": 1.0}
def axes(s):
    G, D = HANDS[s]; FP = nrm(FF - D*FF.dot(D)); PS = np.cross(D, FP); return G, D, FP, PS if PS[0] < 0 else -PS
def tube(m, c, r, n, isl, wf, up, PS, vs=None, cap=True):
    c = [np.array(x, float) for x in c]; A = np.linspace(0, 360, n + 1); pts, uvs = [], []; vs = vs or np.linspace(0, 1, len(c))
    for i, p in enumerate(c): t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = nrm(up - t*np.dot(up, t)); b = np.cross(t, a); b = b if b.dot(PS) > 0 else -b; pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A]); uvs.append([uv(isl, d/360, vs[i]) for d in A])
    if cap: pts.append([tuple(c[-1] + nrm(c[-1] - c[-2])*min(r[-1])*.6)]*(n + 1)); uvs.append([uv(isl, d/360, 1) for d in A])
    m.grid(pts, uvs, wf, lambda p: min(c, key=lambda q: np.linalg.norm(q - np.array(p))))
def fist(m, far):
    G, DD, FP, PS = axes(m.s); A = np.linspace(0, 360, 4 if far else 10); H = [-3.7, 3.7] if far else [-4.1, -3.1, -1.85, -.85, .15, 1.15, 2.15, 3.1, 4.1]; pts, uvs = [], []
    for h in H:
        k = .8 if abs(h) > 4 and not far else .94 if h in (-1.85, .15, 2.15) else 1.02 if not far else 1; pts.append([tuple(G + DD*h + (-PS*2.9*math.cos(math.radians(a)) + FP*3.15*math.sin(math.radians(a)))*k) for a in A]); uvs.append([uv("fist", a/360, (h + 4.2)/8.4) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]; m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [WR - FF*1, WR + FF*1.6, G - FP*1.6 - PS*.4], [(2.4, 2.35), (2.8, 2.1), (3.8, 2.2)], 8, "palm", HAND, DD, PS, cap=False)
    tube(m, [G + DD*2.7 - FP*2.3 + PS*.8, G + DD*3.8 - FP*.2 + PS*2.7, G + DD*3.0 + FP*2.1 + PS*3.1], [(1.15, 1.15), (1.05, 1.05), (.8, .8)], 6, "finger", HAND, DD, PS)

F0, F1 = 25.0, 47.5
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 11)
    for m.s in (1, -1):
        arm(m, [27, 52.5] if far else [25, 29, 34, 40, 44.5, 47.5], 3 if far else 10, "fore", F0, F1, .36); fist(m, far)
        if far: continue
        if m.s == 1:        # needle roll, flat on the outside of her left forearm
            A = [-66, -56, -19, 19, 56, 66]; R = [(28.2, .2, 0), (28.5, 1.15, .04), (34, 1.1, .5), (39.4, 1.0, .96), (39.7, .2, 1)]; m.grid([[arm_pt(s, d, .2 if abs(d) > 60 else o) for d in A] for s, o, v in R], [[uv("needle", .5 + d/132, v) for d in A] for s, o, v in R], w_arm, lambda p: path(arm_s(p)))
        else: R = [(40.8, .2, 0), (41.0, .95, .08), (43.4, 1.15, .5), (45.8, .95, .92), (46.0, .2, 1)]; m.grid([[arm_pt(s, d, o) for d in D] for s, o, v in R], [[uv("wrap", .5 + d/360, v) for d in D] for s, o, v in R], w_arm, lambda p: path(43.5))
    m.s = 1; return m

# ---- boots: white split-toe socks on low black sandals; the sole stands at height 0. y, x, half width, height
FOOT = [(8.4, 12.3, 2.7, 5.5), (7.3, 12.3, 3.5, 9), (3.5, 12.4, 3.9, 11.8), (-.8, 12.8, 3.9, 10.2), (-6, 13.5, 4.3, 7.6), (-11.5, 14.1, 4.4, 6.0), (-14.8, 14.4, 3.7, 5.0), (-16.6, 14.5, 2.4, 3.7)]
SOLE = [(8.7, 12.3, 2.6), (6.6, 12.3, 3.9), (0, 12.8, 4.3), (-6, 13.5, 4.8), (-12, 14.2, 4.9), (-15.8, 14.5, 4.0), (-17.6, 14.6, 2.4)]
BZ0, BZ1, SH0 = 52.0, 10.0, 2.0
W_F = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("sock", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1)); fu = lambda y: (8.7 - y)/26.3
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5) if far else np.linspace(-180, 180, 13)
        R = [(51.5, 1.4), (38, 1.0), (5, .65)] if far else [(50.2, -.2), (51.0, .75), (50.6, 1.25), (46.8, 1.05), (46.2, .7), (38, .65), (27, .65), (17, .65), (11, .5), (7, .2)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[buv(d, z) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "b")
        if far:
            B = [(8.6, 12.3, 3.9, 3.0, 9.0), (-5.0, 13.4, 4.8, 3.6, 7.6), (-17.2, 14.5, 3.8, 2.8, 3.6)]; Q = [[(x - a, y, 0), (x - b, y, h), (x + b, y, h), (x + a, y, 0)] for y, x, a, b, h in B]; m.grid(Q, [[uv("foot", fu(q[0]), v) for v in (1, .2, .2, 1)] for q in B], W_F, lambda p: (13.4, p[1]*.9, 2.5))
            for r, u in ((Q[0], .02), (Q[2], .96)): m.grid([[r[0], r[1]], [r[3], r[2]]], [[uv("foot", u, 1), uv("foot", u, .3)]]*2, W_F, (13.4, -4, 2.5))
            continue
        C = [0, 30, 60, 90, 270, 298, 322, 343, 360]        # 343: the split between the big toe (inner side) and the others
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; k = sst(-11, -15, y) if q == 343 else 0; return (x + s*w*math.sin(r), y + 1.0*k*sst(-14, -16.6, y), SH0 - .1 + (h - SH0)*max(0, math.cos(r))**.62 - 1.15*k)
        C = C[4:] + C[1:4]; rows = [[fp(f, q) for q in C] for f in FOOT]; U = [[uv("foot", fu(f[0]), min(q, 360 - q)/90*.8) for q in C] for f in FOOT]; c0 = lambda f, z: [(f[1], f[0] + (.6 if f[0] < 0 else 0), z)]*len(C)
        m.grid([c0(FOOT[0], 2.2)] + rows + [c0(FOOT[-1], 2.2)], [U[0]] + U + [U[-1]], W_F, lambda p: (13, p[1]*.8, 2.5))
        L = [(x + w, y) for y, x, w in SOLE] + [(x - w, y) for y, x, w in SOLE[::-1]]; L.append(L[0]); cx = 13.4; t = np.linspace(0, 1, len(L))
        m.grid([[(cx + (x - cx)*.7, y*.8 - .7, SH0 - .05) for x, y in L], [(x, y, SH0) for x, y in L]], [[uv("sole", u, v) for u in t] for v in (.05, .25)], W_F, (cx, -4, -9), flat=True); m.grid([[(x, y, SH0) for x, y in L], [(cx + (x - cx)*.97, y*.985, 0) for x, y in L]], [[uv("sole", u, v) for u in t] for v in (.35, .95)], W_F, (cx, -4, 1), flat=True)
        m.grid([[(x + k*w*.97, y*.985, 0) for k in (-1, 1)] for y, x, w in SOLE], [[uv("dark", .5, .5)]*2]*len(SOLE), W_F, (cx, -4, 9), flat=True)
    m.s = 1; return m

import helm as helm_mod
PIECES = {"helm_g5": helm_mod.helm, "armor_g5": armor, "pants_g5": pants, "gloves_g5": gloves, "boots_g5": boots}

