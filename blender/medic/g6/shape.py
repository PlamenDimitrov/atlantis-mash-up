"""Grade 6 Deep Water set of the Medic, a ship's rescuer. Body, seams and mesh code from ../g5/shape.py; headpiece in helm.py.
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
    tfront=(270, 240), tback=(100, 210), collar=(330, 90), plate=(230, 190), sleeve=(170, 110), cuff=(200, 48), askin=(60, 70), strap=(120, 24), port=(130, 130), box=(240, 150), boxs=(90, 150), gold=(30, 30), pad=(60, 60),
    cord=(130, 28), nrope=(130, 28), band=(420, 44), ring=(420, 120), pelvis=(150, 130), leg=(190, 200), skirt=(420, 170), under=(24, 24), sash=(300, 60), rope=(300, 28), flask=(200, 130), vial=(130, 100), fringe=(40, 50),
    fore=(170, 130), coil=(110, 170), fist=(130, 76), palm=(70, 50), finger=(50, 36), bcuff=(260, 76), boot=(150, 210), foot=(200, 110), dark=(24, 24)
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


# ---- rays against a mesh, to lay one piece on another
def tris(m): return np.array(m.v)[np.array(m.f)]
def cast(T, o, d):
    """distance from o along d to the first triangle, nan if there is none"""
    o, d = np.array(o, float), np.array(d, float); A, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; p = np.cross(d, e2); det = (e1*p).sum(1); det = np.where(abs(det) < 1e-9, np.nan, det); s = o - A; u = (s*p).sum(1)/det; q = np.cross(s, e1); v = (q*d).sum(1)/det; t = (e2*q).sum(1)/det
    with np.errstate(invalid="ignore"): t = t[(u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 0)]
    return t.min() if len(t) else np.nan
def rtube(m, c, r, n, isl, wf, up, rep=1.0, cap=True):
    """rope: like tube, but the island runs along the rope"""
    c = [np.array(x, float) for x in c]; L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(c, c[1:])])])/24*rep; r = [x if isinstance(x, tuple) else (x, x) for x in r]; A = np.linspace(0, 360, n + 1); pts, uvs = [], []
    for i, p in enumerate(c):
        t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = np.array(up, float); a = nrm(a - t*np.dot(a, t)); b = np.cross(t, a); pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A]); uvs.append([uv(isl, min(L[i], 1), .5 - .5*math.cos(math.radians(d))) for d in A])
    if cap:
        for e, q, k in ((0, 1, 0), (-1, -2, len(pts))): pts.insert(k, [tuple(c[e] + nrm(c[e] - c[q])*min(r[e])*.5)]*(n + 1)); uvs.insert(k, [uv(isl, min(L[e], 1), .3)]*(n + 1))
    S_ = [a*(1 - k) + b*k for a, b in zip(c, c[1:]) for k in (.02, .35, .65, .98)]; m.grid(pts, uvs, wf, lambda p: min(S_, key=lambda q: np.linalg.norm(q - np.array(p))))

# ---- sailor blouse
loose = lambda z: .25 + .75*math.exp(-((z - 110.5)/3.2)**2)        # a little blouse over the belt
def band_on(m, path_, isl, hw, o, wf, u0=0, u1=1):
    """raised strap on the torso along (angle, z) points"""
    P = [np.array(torso(a, z)) for a, z in path_]; n = len(P); rows = [[], [], [], []]; L = np.concatenate([[0], np.cumsum([np.linalg.norm(P[i+1] - P[i]) for i in range(n - 1)])]); L /= L[-1]
    for i, (a, z) in enumerate(path_):
        t = nrm(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); pa = (np.array(torso(a + 1, z)) - torso(a - 1, z))/2; pz = (np.array(torso(a, z + .2)) - torso(a, z - .2))/.4; s = nrm(np.cross(nrm(np.cross(pa, pz)), t)); da, dz = np.linalg.lstsq(np.stack([pa, pz], 1), s, rcond=None)[0]
        for r, (k, d) in zip(rows, ((-1.05, o - .6), (-1, o), (1, o), (1.05, o - .6))): r.append(torso(a + da*hw*k, z + dz*hw*k, loose(z) - .2 + d))
    m.grid(rows, [[uv(isl, lerp(u0, u1, l), v) for l in L] for v in (0, .08, .92, 1)], wf, lambda p: (0, .5, p[2] - 1))
def back_y(x, z, off=0):        # back of the torso at a given x
    lo, hi = 90, 180
    for _ in range(30): a = (lo + hi)/2; lo, hi = (a, hi) if torso(a, z, off)[0] > abs(x) else (lo, a)
    return torso(a, z, off)[1]

# sailor collar, her left half. Four outlines from the neck to the edge: columns are (view, x, second): f front (z), d front shoulder, t shoulder (y), e back shoulder, b back (z)
CV = "fffdttebbbbbb"
VIEW = dict(f=(0, -1, 0), d=(0, -.75, .66), t=(0, 0, 1), e=(0, .66, .75), b=(0, 1, 0))
CN = [(0, 124.0), (2.0, 127.6), (4.3, 131.6), (5.6, 134.6), (5.9, -.6), (5.8, 2.8), (5.5, 136.4), (4.9, 136.9), (4.0, 137.0), (3.1, 137.0), (2.1, 137.0), (1.1, 137.0), (0, 137.0)]
CI = [(0, 122.9), (2.5, 126.6), (6.7, 130.4), (10.6, 133.4), (12.5, -.8), (12.5, 3.3), (12.1, 132.4), (10.8, 126.4), (10.7, 122.8), (10.5, 120.8), (7.6, 120.4), (4.0, 120.2), (0, 120.1)]
CE = [(0, 120.9), (4.2, 124.0), (8.6, 127.8), (13.2, 131.8), (15.5, -1.0), (15.5, 3.5), (15.0, 131.6), (13.7, 126.0), (13.6, 121.6), (13.4, 117.8), (9.0, 117.2), (4.5, 116.9), (0, 116.8)]
def collar(m):
    T = tris(m); yb = lambda x, z: torso(180, z, loose(z))[1] - 2.4*(x/13.4)**2
    def at(k, x, q, off):
        d = np.array(VIEW[k]); s = np.array([x, q, 130.]) if k == "t" else np.array([x, {"d": -3., "e": 4.0}.get(k, 0), q]); o = s + d*40; h = cast(T, o, -d); p = o - d*h if not np.isnan(h) else s
        if k == "b": p = np.array([x, max(p[1] if not np.isnan(h) else -9, yb(x, q)), q])
        return tuple(p + d*off)
    mid = [tuple((a + b)/2 for a, b in zip(p, q)) for p, q in zip(CN, CI)]; rows = [[at(k, *p, o) for k, p in zip(CV, R)] for R, o in ((CN, -.5), (CN, .75), (mid, .8), (CI, .85), (CE, .95))]
    tuck = [tuple(np.array(at(k, p[0]*.97, p[1], -.4)) - (np.array(VIEW[k])*(2.6 if k == "b" and p[0] > 9 else 0))) for k, p in zip(CV, CE)]; rows.append(tuck)
    P = [np.array(p) for p in rows[4]]; L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]); L /= L[-1]; print("COLLAR u", L.round(3).tolist())
    def W(p):
        k = sst(8.5, 12.5, p[0])*sst(127, 132, p[2]); a, b = w_tor((p[0], p[1], min(p[2], 136.5))), w_arm(p); w = {n: x*(1 - k) for n, x in a.items()}
        for n, x in b.items(): w[n] = w.get(n, 0) + x*k
        w = dict(sorted(w.items(), key=lambda t: -t[1])[:4]); s = sum(w.values()); return {n: x/s for n, x in w.items()}
    vs = (0, .03, .28, .55, .96, 1)
    for m.s in (1, -1): m.grid(rows, [[uv("collar", l, v) for l in L] for v in vs], W, lambda p: (0, .5, p[2] - 4))
    m.s = 1

# brass chest plate: one dome over the breast, u -1..1 to her left, v 0 top .. 1 bottom
ptop = lambda u: 120.4 + 4.6*min(abs(u)/.62, 1)**1.2 - 2.2*max(0, (abs(u) - .62)/.38); pbot = lambda u: 106.6 + 3.6*abs(u)**1.2
pang = lambda z: ip([(106, 50), (112, 54), (118, 55), (125, 50)], z)
def plate_pt(u, v, off):
    z = lerp(ptop(u), pbot(u), v); x, y, z = torso(u*pang(z), z, loose(z) + off); return (x, y - 3.6*math.exp(-(x/3.6)**2 - ((z - 121)/6)**2)*(1 if off > .4 else 0), z)
def chest(m):
    U = [-1, -.8, -.5, -.25, 0, .25, .5, .8, 1]; V = [0, .22, .48, .74, 1]; W = lambda p: w_tor((0, 0, lerp(p[2], 115, .5)))
    G = [[plate_pt(u, v, .95) for u in U] for v in V]; m.grid(G, [[uv("plate", .5 + u/2, v) for u in U] for v in V], W, lambda p: (0, 2, p[2]))
    e = [(u, 0) for u in U] + [(1, v) for v in V[1:]] + [(u, 1) for u in U[-2::-1]] + [(-1, v) for v in V[-2::-1]]; q = lambda u, v: uv("plate", .5 + u*.49, lerp(.02, .98, v))
    m.grid([[plate_pt(u, v, .95) for u, v in e], [plate_pt(u*1.01, lerp(-.01, 1.01, v), .2) for u, v in e]], [[q(*p) for p in e]]*2, W, lambda p: (p[0]*.8, 0, lerp(p[2], 115, .3)))

# medicine chest: lies on the back below the hair tips (lowest hair z 115), over the back of the belt
BX, BZ, BY0, BY1 = 11.2, (100.4, 114.7), 6.6, 15.3
W_B = lambda p: {"spine_04": .55, "spine_03": .45}
def box(m, far):
    mid = (0, 10, 107); q = lambda pts, isl, us, vs: m.grid(pts, [[uv(isl, u, v) for u in us] for v in vs], W_B, mid, flat=True); a, b = BZ
    if far: q([[(x, BY1, z) for x in (BX, -BX)] for z in (b, a)], "box", (0, 1), (0, 1))
    else:
        e = .8; X = (BX, BX - e, e - BX, -BX); Z = (b, b - e, a + e, a); q([[(x, BY1 - (.6 if abs(x) == BX or z in (a, b) else 0), z) for x in X] for z in Z], "box", [.5 - x/2/BX for x in X], [(b - z)/(b - a) for z in Z])
    y1 = BY1 - (0 if far else .6)
    for s in (1, -1):
        q([[(s*BX, y, z) for y in (BY0, y1)] for z in (b, a)], "boxs", (0, 1), (0, 1))
        if not far:        # leather pad closes the wedge between box and ribs
            Z = (113.4, 109, 104.5, 101.5); m.grid([[(s*(BX - 1.2), back_y(9.4, z, loose(z)) - 1.6, z), (s*(BX - .7), BY0 + .4, z)] for z in Z], [[uv("pad", u, i/3) for u in (.05, .95)] for i, z in enumerate(Z)], W_B, (0, 4, 107))
    for z, v in ((b, .1), (a, .92)): q([[(x, y, z) for x in (BX, 0, -BX)] for y in (4.6, y1)] if not far else [[(x, y, z) for x in (BX, -BX)] for y in (4.6, y1)], "boxs", (.2, .8, .2) if not far else (.2, .8), (v - .05, v + .05))
    if far: return
    m.grid([[(x, BY0, z) for x in (BX, -BX)] for z in (b, a)], [[uv("pad", u, v) for u in (0, 1)] for v in (0, 1)], W_B, mid, flat=True)       # front side, seen past the ribs
    k, e = 3.0, .3
    for sx in (1, -1):
        for h0, sh in ((b, 1), (a, -1)):      # corner caps, a real edge in the outline
            x1, x0, z1, z2, y2, y3 = sx*(BX + e), sx*(BX - k), h0 + sh*e, h0 - sh*k, BY1 + .15, BY1 - k; g = lambda pts: m.grid(pts, [[uv("gold", u, v) for u in (0, 1)] for v in (0, 1)], W_B, mid, flat=True)
            g([[(x1, y2, z1), (x0, y2, z1)], [(x1, y2, z2), (x0, y2, z2)]]); g([[(x1, y2, z1), (x1, y3, z1)], [(x1, y2, z2), (x1, y3, z2)]]); g([[(x1, y2, z1), (x0, y2, z1)], [(x1, y3, z1), (x0, y3, z1)]])
    rtube(m, [(5.2, 13.9, 113.9), (4.6, 14.1, 116.6), (2.2, 14.3, 117.7), (-2.2, 14.3, 117.7), (-4.6, 14.1, 116.6), (-5.2, 13.9, 113.9)], [.7]*6, 5, "nrope", W_B, (0, 1, 0), 1, False)
    for s in (1, -1):        # two rope straps over the front of the box
        P = [(s*6.3, 9.5, b + .1), (s*6.3, BY1 - .1, b + .35), (s*6.3, BY1 + .55, b - .8), (s*6.3, BY1 + .55, a + .6), (s*6.3, BY1 - .4, a - .25)]; m.grid([[(x + dx, y - (.55 if dx else 0) * (abs(dx) > .9), z) for x, y, z in P] for dx in (-1.05, -.85, .85, 1.05)], [[uv("nrope", l, v) for l in (0, .22, .28, .85, .92)] for v in (.05, .1, .9, .95)], W_B, mid)

def port(m, far):
    c0 = np.array(arm_pt(8.2, 0, .9)); t, o, b = frame(8.2); w = w_arm(arm_pt(8.2, 0)); wf = lambda p: w
    if far: m.grid([[tuple(path(8.2) + o*3.6 + t*i*3.9 + b*j*3.9) for i in (-1, 1)] for j in (-1, 1)], [[uv("port", .5 + .42*i, .5 - .42*j) for i in (-1, 1)] for j in (-1, 1)], wf, tuple(path(8.2) - o*5)); return
    A = [2*math.pi*i/10 for i in range(11)]; g = lambda r, h: [tuple(c0 + o*h + (t*math.cos(q) + b*math.sin(q))*r) for q in A]; u = lambda r: [uv("port", .5 + .5*r*math.cos(q), .5 - .5*r*math.sin(q)) for q in A]
    m.grid([g(4.2, -1.9), g(4.2, .85), g(3.9, 1.2), g(2.95, 1.15), g(2.8, .75)], [u(.99), u(.96), u(.9), u(.71), u(.66)], wf, tuple(c0 - o*6)); m.grid([g(2.8, .75), g(0, 1.4)], [u(.66), u(0)], wf, tuple(c0 - o*6))

def armor(lod):
    m = Mesh(); far = lod == 2
    if far: shell(m, [96.5, 109.5, 121, 131, 138.2], loose, [-90, -32, 32, 90], [90, 180], "+t")
    else: shell(m, [96.0, 104, 107, 110.5, 114.5, 118, 121.5, 126, 130.5, 134.8, 136.6, 138.2], loose, [-90, -62, -38, -17, 0, 17, 38, 62, 90], [90, 118, 148, 180], "+b")
    slim = lambda d, o: .2 + (o - .2)*(.62 + .38*math.cos(math.radians(d)))         # less cloth in the armpit
    for m.s in (1, -1):
        n = 3 if far else 10; D = np.linspace(-180, 180, n + 1); G = lambda R, isl, ref=None: m.grid([[arm_pt(s, d, slim(d, o)) for d in D] for s, o, v in R], [[uv(isl, .5 + d/360, v) for d in D] for s, o, v in R], w_arm, ref or (lambda p: path(arm_s(p) - .5)))
        sv = lambda s: (s + 8)/24; av = lambda s: (s - 12)/18
        G([(-8, .9, 0), (13.6, 2.2, 1)] if far else [(-8, .3, 0), (-2, .6, sv(-2)), (4, 1.1, sv(4)), (10, 1.6, sv(10)), (14.0, 1.7, sv(14.0))], "sleeve")
        G([(13.2, 2.9, 0), (18.4, 3.0, 1)] if far else [(13.0, 1.4, 0), (13.4, 2.6, .1), (15.8, 2.9, .5), (18.2, 2.6, .92), (18.4, 1.9, 1)], "cuff")
        G([(16, .2, av(16)), (29.5, .2, 1)] if far else [(13.5, .15, av(13.5)), (20, .15, av(20)), (24.5, .1, av(24.5)), (29.5, 0, 1)], "askin")
        if not far: G([(18.35, 2.0, .5), (17.0, .1, .5)], "dark", tuple(path(8)))        # closes the sleeve from below
    m.s = 1
    if not far: collar(m)
    for m.s in (1, -1):
        port(m, far)
        if far: continue
        band_on(m, [(55, 131.0), (54, 127.5), (52.5, 123.5), (51, 120.0)], "strap", 1.15, .55, w_tor); band_on(m, [(46, 111.4), (66, 111.8), (86, 111.8), (108, 111.4), (126, 110.6)], "strap", 1.2, .6, w_tor)
    m.s = 1
    if not far: chest(m)
    box(m, far); return m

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
FRONT = lambda z: lerp(17, 31, sst(97, 64, z))        # half opening of the skirt in front, degrees
HEM = 65.0
PLT = (.13, .30, .70, .87)        # inverted pleats
def skp(t, v, off=0):      # t 0..1 from the front opening round over her left side
    z = lerp(97, HEM, v); o = FRONT(z); a = lerp(o, 360 - o, t); d = min(abs(t - p) for p in PLT); return sk(a, z, off + lerp(.4, 1.5, v) - (2.0*v if d < .004 else 0))
def skx(x, z, off): w = ip(SK, z, 1) + off; return np.array(sk(math.degrees(math.asin(x/w)), z, off))
def ring_band(m, isl, rows, n, wf, grp=None):
    A = np.linspace(-180, 180, n + 1); m.grid([[sk(a, z, o) for a in A] for z, o, v in rows], [[uv(isl, abs(a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, p[2]), grp)
def hang(a): q = math.radians(a); return np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0])
FL = [(-1, 0, 1), (-.93, .38, .96), (-.62, .80, .84), (0, 1, .62), (.6, .80, .42), (.92, .42, .32)]        # ball of a bottle: height, radius, v
def flask(m, a, z, r, isl, far):
    """round bottle, z: middle of the ball; a little flat, close to the skirt"""
    o, s = hang(a); c = np.array(sk(a, z, 1.2 + r*.78)); c[2] = z; w = w_skirt((c[0], c[1], 86)); W = lambda p: w; n = 4 if far else 9; A = np.linspace(-180, 180, n + 1); k = min(.36*r, 1.25)
    R = [(-1.15*r, .1, 1), (0, r*1.25, .62), (1.9*r, k, 0)] if far else [(h*r, q*r, v) for h, q, v in FL] + [(1.15*r, k, .27), (1.5*r, k, .20), (1.52*r, k*1.25, .18), (1.95*r, k*1.15, .04), (2.0*r, 0, 0)]
    m.grid([[tuple(c + (0, 0, h) + (o*.8*math.cos(math.radians(d)) + s*math.sin(math.radians(d)))*q) for d in A] for h, q, v in R], [[uv(isl, .5 + d/360, v) for d in A] for h, q, v in R], W, lambda p: tuple(c + (0, 0, min(max(p[2] - z, -.5*r), 1.7*r))))
    if not far: t = np.array(sk(a, 99.5, 2.0)); rtube(m, [c + (0, 0, 1.6*r), t], [.55, .55], 4, "cord", W, o, 1, False)
def rope_belt(m):
    ring_band(m, "rope", [(102.9, 1.3, 0), (102.1, 2.7, .25), (100.7, 2.9, .6), (99.4, 1.5, 1)], 18, PEL); f = lambda x, z, d: skx(x, z, d)
    for s, d in ((1, 4.0), (-1, 3.2)): rtube(m, [f(-3.1*s, 102.4, 2.2), f(-1.0*s, 102.0, d + .5), f(1.2*s, 99.6, d + .4), f(2.9*s, 98.6, 2.0)], [1.0, 1.35, 1.35, 1.0], 6, "cord", PEL, (0, -1, 0), 1, False)
    for s, z1 in ((1, 82.5), (-1, 84.5)):
        P = [f(s*1.0, 100, 2.9), f(s*2.2, 96, 2.8), f(s*3.2, 90, 2.3), f(s*3.5, z1 + 1.4, 2.0), f(s*3.5, z1, 2.0), f(s*3.5, z1 - 1.6, 2.0)]; rtube(m, P, [1.0, .95, .9, .85, 1.35, .9], 5, "cord", w_skirt, (1, 0, 0), 1, False)
        F_ = [f(s*3.5, z1 - 1.4, 2.0), f(s*3.6, z1 - 4.4, 2.1)]; tube(m, F_, [(.8, .8), (1.35, .95)], 5, "fringe", w_skirt, np.array([1., 0, 0]), np.array([0, -1., 0]), vs=[0, 1])
LR = [(92, -.6), (86, .1), (78, .5), (71, 1.0), (65, 1.9), (60.5, 2.5), (57.2, 2.1), (54.4, 1.0), (52.3, .4), (46, .1)]        # loose trousers, gathered at the knee and tucked into the boots
LZ0, LZ1 = 92, 46
def pants(lod):
    m = Mesh(); far = lod == 2; ax = lambda p: (0, .5, p[2]); suv = lambda t, v: uv("skirt", 1 - abs(2*t - 1), v)
    if far:
        T = [0, .2, .42, .58, .8, 1]; m.grid([[skp(t, v, 1.0) for t in T] for v in (0, 1)], [[suv(t, v) for t in T] for v in (0, 1)], w_skirt, ax)
        A = [30, 90, 150, 210, 270, 330, 390]; m.grid([[sk(a, z, o) for a in A] for z, o in ((105.3, 2.1), (94.5, 2.7))], [[uv("sash", i % 2*.4, v) for i in range(7)] for v in (0, 1)], PEL, ax)
        for m.s in (1, -1): D = np.linspace(-180, 180, 5); m.grid([[leg_pt(d, z, o) for d in D] for z, o in ((94, -.6), (61, 2.8), (47, .4))], [[uv("leg", .5 + d/360, (LZ0 - z)/(LZ0 - LZ1)) for d in D] for z in (92, 61, 47)], w_leg, lambda p: leg_c(p[2]), "leg")
        m.s = 1; o, s = hang(-52); c = np.array(sk(-52, 85.5, 4.6)); W = w_skirt((c[0], c[1], 86)); m.grid([[tuple(c + s*x*3.9 + (0, 0, z)) for x in (-1, 1)] for z in (7.6, -4.4)], [[uv("flask", .5 + .27*x, v) for x in (-1, 1)] for v in (0, .97)], lambda p: W, tuple(c - o*9))
        o, s = hang(58); c = np.array(sk(58, 87, 3.4)); W2 = w_skirt((c[0], c[1], 86)); m.grid([[tuple(c + s*x*2.9 + (0, 0, z)) for x in (-1, 1)] for z in (5.4, -3.2)], [[uv("vial", .5 + .27*x, v) for x in (-1, 1)] for v in (0, .97)], lambda p: W2, tuple(c - o*9)); return m
    zs = [102, 96, 89, 83]; A = np.linspace(-180, 180, 15)
    m.grid([[torso(a, z, -.1) for a in A] for z in zs] + [[(0, 1, 79.6)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/24) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 92 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    e = .0035; T = [0, .065] + [x for p in PLT[:2] for x in (p - .022, p - e, p + e, p + .022)] + [.4, .5]; T = sorted(set(T + [1 - t for t in T])); V = [0, .33, .67, 1]; m.grid([[skp(t, v) for t in T] for v in V], [[suv(t, v) for t in T] for v in V], w_skirt, ax)
    T2 = np.linspace(0, 1, 15); m.grid([[skp(t, v, -.35 - 1.3*v*(0 < t < 1)) for t in T2] for v in (.05, .55, 1)], [[uv("under", .5, .5)]*len(T2)]*3, w_skirt, lambda p: tuple(np.array(p)*(3, 3, 1)))       # inside, seen between the legs
    for t in (0, 1): m.grid([[skp(t, v, o) for o in (0, -.35)] for v in (.05, .55, 1)], [[suv(t, v)]*2 for v in (.05, .55, 1)], w_skirt, lambda p, t=t: (40 if t == 0 else -40, p[1], p[2]))
    D = np.linspace(-180, 180, 13)
    for m.s in (1, -1): m.grid([[leg_pt(d, z, o) for d in D] for z, o in LR], [[uv("leg", .5 + d/360, (LZ0 - z)/(LZ0 - LZ1)) for d in D] for z, o in LR], w_leg, lambda p: leg_c(p[2]), "leg")
    m.s = 1
    ring_band(m, "sash", [(105.2, .3, 0), (105.4, 1.35, .06), (100.4, 1.75, .5), (94.6, 1.95, .95), (94.3, .5, 1)], 18, PEL); rope_belt(m)
    flask(m, -52, 86.0, 3.9, "flask", False); flask(m, 46, 86.6, 2.75, "vial", False); flask(m, 72, 88.6, 2.55, "vial", False)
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
COIL = [(27.4, 22), (28.4, 44), (31.0, 54), (33.6, 46), (35.2, 34), (37.8, 34), (39.4, 46), (42.0, 54), (44.4, 42), (45.4, 22)]       # rope bundle on her left forearm: place along the arm, half angle
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 11)
    for m.s in (1, -1):
        arm(m, [27, 52.5] if far else [25, 29, 34, 40, 44.5, 47.5], 3 if far else 10, "fore", F0, F1, .36); fist(m, far)
        if far: continue
        for s0 in ((29.6, 42.6) if m.s == 1 else (42.6,)): R = [(s0 - 1.35, .2, 0), (s0 - 1.2, .85, .1), (s0 + 1.2, .85, .9), (s0 + 1.35, .2, 1)]; m.grid([[arm_pt(s, d, o) for d in D] for s, o, v in R], [[uv("strap", .5 + d/360, v) for d in D] for s, o, v in R], w_arm, lambda p, s0=s0: path(s0))
        if m.s == 1:
            K = (-1.12, -1, -.45, .45, 1, 1.12); H = lambda k, w: .15 if abs(k) > 1 else (1.5 if abs(k) == 1 else 2.25); cs = [(COIL[0][0] - .5, 20, 1)] + [(s, w, 0) for s, w in COIL] + [(COIL[-1][0] + .5, 20, 1)]
            m.grid([[arm_pt(s, w*k, .15 if e else H(k, w)) for k in K] for s, w, e in cs], [[uv("coil", .5 + k*w/108, (s - 26.9)/19) for k in K] for s, w, e in cs], w_arm, lambda p: path(arm_s(p)))
    m.s = 1; return m

# ---- boots: high dark blue boots with a folded cuff, slit in front
FOOT = [(8.6, 12.3, 2.9, 5.5), (7.6, 12.3, 3.9, 9), (3.5, 12.4, 4.4, 11.8), (-.8, 12.8, 4.3, 10.2), (-6, 13.5, 4.7, 7.6), (-11.5, 14.1, 4.9, 6.6), (-15.6, 14.5, 4.1, 5.6), (-17.4, 14.6, 2.6, 3.6)]
BZ0, BZ1 = 52.0, 12.0
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1)); w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5) if far else np.linspace(-180, 180, 13); R = [(51.5, 2.2), (38, 1.1), (5, .8)] if far else [(49.6, -.2), (50.0, .7), (44.0, .75), (36.0, .75), (26.0, .75), (18.0, .85), (13.0, .85), (7, .3)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[buv(d, z) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "b")
        if far:
            B = [(8.6, 12.3, 3.9, 3.0, 9.0), (-5.0, 13.4, 4.8, 3.6, 7.6), (-17.2, 14.5, 4.0, 3.0, 4.6)]; R = [[(x - a, y, 0), (x - b, y, h), (x + b, y, h), (x + a, y, 0)] for y, x, a, b, h in B]; m.grid(R, [[uv("foot", (8.6 - q[0])/26, v) for v in (1, .2, .2, 1)] for q in B], w, lambda p: (13.4, p[1]*.9, 2.5), "s")
            for r, u in ((R[0], .02), (R[2], .96)): m.grid([[r[0], r[1]], [r[3], r[2]]], [[uv("foot", u, 1), uv("foot", u, .3)]]*2, w, (13.4, -4, 2.5), "s")
            continue
        C = [0, 17, 42, 70, 100, 140, 180, 220, 260, 290, 318, 343, 360]; slit = lambda d: 6.6 if d in (0, 360) else 0        # folded cuff with a slit in front
        R = [(51.0, .2, 0), (51.8, 1.9, .08), (48.0, 2.6, .42), (40.6, 2.9, .94), (40.2, .7, 1)]; Z = lambda z, d: z + (slit(d) if z < 45 else 0)
        m.grid([[leg_pt(d, Z(z, d), o) for d in C] for z, o, v in R], [[uv("bcuff", d/360, v - (.55 if slit(d) and z < 45 else 0)) for d in C] for z, o, v in R], w_leg, lambda p: leg_c(46.0))
        Q = [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w_, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; k = math.sin(min(r, math.pi/2)); sole = q in (91, 269); return (x + s*w_*(1.06 if sole else k), y, 0 if sole else max(1.9, h*max(0, math.cos(r))**.62))
        rows = [[fp(f, q) for q in Q] for f in FOOT]; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.8); uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in FOOT]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        rows = [c0(FOOT[0])] + rows + [c0(FOOT[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]; m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
        # strap over the instep, lying on the foot; brass buckle on the outer side
        def sec(y, q, g): ys = [f[0] for f in FOOT][::-1]; f = [y] + [float(np.interp(y, ys, [t[k] for t in FOOT][::-1])) for k in (1, 2, 3)]; f[2] += g; f[3] += g; return fp(f, q)
        SQ = [270, 298, 328, 0, 32, 62, 90]; m.grid([[sec(y, q, g) for q in SQ] for y, g in ((-1.2, -.3), (-1.4, .55), (-4.4, .55), (-4.6, -.3))], [[uv("strap", k/6, v) for k in range(7)] for v in (0, .1, .9, 1)], w, lambda p: (13, p[1], 2))
        m.grid([[sec(y, q, 1.0) for y in (-1.0, -4.8)] for q in (38, 74)], [[uv("gold", u, v) for u in (0, 1)] for v in (0, 1)], w, (13, -3, 2), flat=True)
    m.s = 1; return m

import helm as helm_mod
PIECES = {"helm_g6": helm_mod.helm, "armor_g6": armor, "pants_g6": pants, "gloves_g6": gloves, "boots_g6": boots}
