"""Grade 1 Water set of the Medic (medic face.webp, medic g1 boots.png, colours of her drone). Body and base code from ../g0/shape.py. Centimetres on the game's skeleton, front is -Y.
Everything on one side is built for her left (+X) and mirrored with Mesh.s = -1. Mesh code from ../../mage/g0/shape.py."""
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
# texture islands: wanted w, h; packed into the 1024 atlas with 8 px of paint around each
SIZE = dict(tfront=(340, 372), tback=(160, 372), pauld=(196, 196), window=(156, 156), tankf=(200, 170), tanks=(60, 170), brass=(120, 40), collar=(230, 56), arm=(120, 200), leg=(100, 130), plate=(130, 216), shin=(144, 280), panelf=(168, 280), panelb=(168, 280),
            side=(240, 216), teal=(230, 76), belt=(240, 44), sash=(230, 28), buckle=(96, 80), pelvis=(50, 40), fore=(150, 100), pouch=(84, 100), pside=(50, 100), vial=(56, 160), boot=(160, 216), cuff=(130, 60), knee=(130, 56), foot=(180, 116), fist=(130, 76), palm=(76, 56),
            finger=(50, 36), hand=(70, 48), dark=(32, 32), hcup=(100, 100), hside=(96, 150), hstrap=(50, 140), hyoke=(48, 70), hband=(230, 44), hgem=(60, 60), hleaf=(70, 40), hdark=(20, 20))
def pack():
    order = sorted(SIZE, key=lambda k: (-SIZE[k][1], -SIZE[k][0], k))
    for sc in np.arange(1.15, .6, -.01):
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

# ---- torso: z, half width, front y, back y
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
            if z > 131.5 and abs(p[0]) > 6: k = sst(6, 10, abs(p[0])); w = {**{n: v * (1 - k) for n, v in w.items()}}; w["spine_05"] = w.get("spine_05", 0) + k        # the shoulders do not turn with the neck
            return w
    return {"neck_02": 1.0}
def tuv(a, z): return uv("tfront", .5 + a / 180, (Z1 - z) / (Z1 - Z0))
def shell(m, zs, off, FA, BA, grp):
    tb = lambda f: lambda a, z: uv("tback", f(a), (Z1 - z) / (Z1 - Z0))
    for A, f in ((FA, tuv), (BA, tb(lambda a: (180 - a) / 90)), ([360 - a for a in BA], tb(lambda a: (a - 180) / 90))): m.grid([[torso(a, z, off) for a in A] for z in zs], [[f(a, z) for a in A] for z in zs], w_tor, lambda p: (0, 0, p[2]), grp)

# ---- arm: along the bones from the clavicle to the wrist; angle 0 is the outer side, +90 the front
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
def bump(x, z): return 3.3*math.exp(-(max(abs(x) - 4, 0)/4.0)**2 - ((z - 120)/(6.2 if z < 120 else 5.5))**2)
def cuir(a, z, off):        # torso under one smooth breastplate instead of two cups
    x, y, _ = torso(a, z, off); c = math.cos(math.radians(a))
    if c > 0:
        for k in (-1, 1): y += 4.9 * math.exp(-((x - k * 6.3) / 4.4) ** 2 - ((z - 121.0) / (3.7 if z < 121.0 else 5.2)) ** 2) * c ** .3
        y -= bump(x, z)*c**.3
    return (x, y, z)
def cshell(m, rows, FA, BA, grp):        # rows: z, offset, how much the point in front hangs down
    zz = lambda r, a: r[0] - r[2]*max(0, 1 - min(a, 360 - a if a > 180 else abs(a))/42)
    for A, f in ((FA, tuv), (BA, lambda a, z: uv("tback", (180 - a)/90, (Z1 - z)/(Z1 - Z0))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, (Z1 - z)/(Z1 - Z0)))):
        m.grid([[cuir(a, zz(r, abs(a) if a <= 180 else a), r[1]) for a in A] for r in rows], [[f(a, zz(r, abs(a) if a <= 180 else a)) for a in A] for r in rows], w_tor, lambda p: (0, 0, p[2]), grp)
PC, PO, PT = np.array([20.4, .3, 131.2]), nrm((.62, 0, .78)), nrm((.78, 0, -.62)); W_P = lambda p: {"clavicle_l": .72, "upperarm_l": .28}
def pauldron(m, far):        # dome over the shoulder: its axis looks out and up
    n = 5 if far else 12; A = np.linspace(0, 360, n + 1); R = [(0, 1), (60, 1), (95, 1.05)] if far else [(0, 1), (28, 1), (55, 1), (79, 1), (80, 1.06), (97, 1.08), (98, .5)]
    def P(ph, k, d): q, e = math.radians(ph), math.radians(d); return tuple(PC + (PO*8.0*math.cos(q) + (PT*8.4*math.cos(e) + np.array([0, 1, 0])*8.3*math.sin(e))*math.sin(q))*k)
    U = lambda ph, k, d: uv("dark", .5, .5) if k == .5 else uv("pauld", .5 + .5*ph/97*math.sin(math.radians(d)), .5 + .5*ph/97*math.cos(math.radians(d)))
    m.grid([[P(*r, d) for d in A] for r in R], [[U(*r, d) for d in A] for r in R], W_P, lambda p: tuple(PC) if np.dot(np.array(p) - PC, PO) > -.6 else tuple(PC + PO*3))
def disc(m, c, ax, rows, n, isl, rmax, wf):        # round window: rows of radius, height along the axis
    ax = nrm(ax); u = nrm(np.cross([0, 0, 1.], ax)); v = np.cross(ax, u); c = np.array(c); A = np.linspace(0, 360, n + 1); D = [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in A]
    m.grid([[tuple(c + ax*h + (u*x + v*y)*r) for x, y in D] for r, h in rows], [[uv(isl, .5 + .5*x*min(r, rmax*.9)/rmax, .5 - .5*y*min(r, rmax*.9)/rmax) for x, y in D] for r, h in rows], wf, tuple(c - ax*4))
W_T = lambda p: {"spine_03": .45, "spine_04": .55}
def slab(m, x, y0, y1, z0, z1, back, side, bev=0):        # box on her back, open towards the body
    ref = (0, (y0 + y1)/2, (z0 + z1)/2); q = lambda k, y: [(-x + k, y, z1 - k), (x - k, y, z1 - k), (x - k, y, z0 + k), (-x + k, y, z0 + k)]; B = q(bev, y1)
    m.grid([[B[1], B[0]], [B[2], B[3]]], [[uv(back, 0, 0), uv(back, 1, 0)], [uv(back, 0, 1), uv(back, 1, 1)]], W_T, ref); R = [q(0, y0), q(0, y1 - bev)] + ([B] if bev else [])
    for i in range(4):
        P = [(r[i], r[(i + 1) % 4]) for r in R]; vert = i in (1, 3); isl = side if vert else "brass"; V = np.linspace(0, 1, len(R)); fl = i == 3
        m.grid([list(p) for p in P], [[uv(isl, t, 1.0*fl), uv(isl, t, 1.0*(not fl))] if vert else [uv(isl, 0, t), uv(isl, 1, t)] for t in V], W_T, ref, flat=True)
def zstrap(a): return 111.2 + 3.6*math.sin(math.radians(a))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: cshell(m, [(97, .2, 0), (107, 1.2, 0), (120, 1.2, 0), (131, 1.0, 0), (138.2, 0, 0)], [-90, -30, 30, 90], [90, 180], "+t")
    else:
        cshell(m, [(96.5, .1, 0), (100, .1, 0), (103.5, .1, 0), (107.4, .1, 2.6), (107.3, 1.4, 2.6), (110.5, 1.3, 1), (114.5, 1.2, 0), (118, 1.2, 0), (121.5, 1.2, 0), (125, 1.2, 0), (128.6, 1.2, 0), (131.4, 1.1, 0), (131.6, .1, 0), (134.4, .05, 0), (136.4, 0, 0), (138.2, 0, 0)],
               [-90, -68, -48, -31, -15, 0, 15, 31, 48, 68, 90], [90, 118, 148, 180], "+b")
        A = np.linspace(22, 338, 11); CO = lambda a, w, d, y, z: (w*math.sin(math.radians(a)), y - d*math.cos(math.radians(a)), z); top = lambda a: 139.5 - 1.3*max(0, math.cos(math.radians(a))); W_C = lambda p: {"spine_05": .6, "neck_01": .4}        # high collar, open in front
        m.grid([[CO(a, 8.8, 7.4, 1.9, 133.7) for a in A], [CO(a, 6.3, 6.3, 1.8, top(a)) for a in A], [CO(a, 5.6, 5.6, 1.8, top(a) - .2) for a in A], [CO(a, 5.6, 5.4, 1.8, 135) for a in A]], [[uv("collar", (a - 22)/316, v) for a in A] for v in (1, .06, 0, .5)], W_C,
               lambda p: (p[0]*.8, 1.8 + (p[1] - 1.8)*.8, p[2] - 1), "col")
        disc(m, (0, cuir(0, 119.6, 1.2)[1], 119.6), (0, -1, .12), [(5.9, -2.6), (5.9, .7), (5.2, 1.25), (4.5, .8), (2.6, 1.3), (0, 1.5)], 14, "window", 5.9, lambda p: w_tor((0, 0, 119)))
        S = np.linspace(-92, 92, 13); m.grid([[cuir(a, zstrap(a) + dz, o) for a in S] for dz, o in ((1.8, 1.0), (1.7, 2.1), (-1.7, 2.1), (-1.8, 1.0))], [[uv("belt", .55 + .4*i/12, v) for i in range(13)] for v in (0, .06, .94, 1)], w_tor, lambda p: (0, 0, p[2]))
        for a in (-20, -36, -53, 27): z = zstrap(a); lathe(m, cuir(a, z, 3.0), (.25, .1, 1), [(4.7, 0, 0), (4.7, .95, .04), (3.2, .9, .2), (2.5, 1.3, .3), (-3.3, 1.3, .92), (-4.1, 0, 1)], 6, "vial", lambda p, z=z: w_tor((0, 0, z)))
    slab(m, 8.4, 5.5, 11.0, 103, 115.6, "tankf", "tanks", 0 if far else .7)
    if not far:
        for a, b in ((114.4, 116.3), (102.4, 104.3)): slab(m, 8.95, 5.5, 11.6, a, b, "brass", "brass", 0)
    for m.s in (1, -1):
        n = 3 if far else 8; D = np.linspace(-180, 180, n + 1); R = [(4, .5), (18, .6), (29.5, 0)] if far else [(-8, .3), (-1, .3), (6, .3), (13, .3), (13.1, .75), (17.4, .75), (17.5, 0), (21, 0), (25, 0), (29.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s - A0)/(A1 - A0)) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p) - .5), "arm"); pauldron(m, far)
    m.s = 1; return m

# ---- legs, pelvis, skirt
LEG = [(3, 12.4, 3.5, 3.1), (8, 12.4, 3.5, 3.0), (14, 12.1, 3.2, 3.2), (20, 11.9, 2.8, 3.8), (27, 11.7, 2.4, 4.8), (34, 11.4, 1.8, 5.4), (41, 11.1, .8, 5.0), (46, 10.9, -.3, 4.9), (51, 10.6, -.8, 5.4), (57, 10.3, -.5, 6.2), (64, 10.0, 0, 7.1), (74, 9.5, .4, 8.0), (84, 8.8, .9, 8.4), (92, 8.2, 1.0, 8.0)]
def leg_c(z): return (smooth(LEG, z, 1), smooth(LEG, z, 2), z)
def leg_pt(deg, z, off=0): r = smooth(LEG, z, 3) + off; q = math.radians(deg); c = leg_c(z); return (c[0] + r*math.sin(q), c[1] - r*math.cos(q), z)
def w_leg(p):
    z = p[2]
    if z > 82: t = sst(94, 83, z); return {"pelvis": 1 - t, "thigh_l": t}
    if z > 40: t = sst(54, 44, z); return {"thigh_l": 1 - t, "calf_l": t}
    t = sst(12.5, 6.5, z); return {"calf_l": 1 - t, "foot_l": t}
def leg(m, zs, n, off=0, grp="leg"):
    D = np.linspace(-180, 180, n + 1); m.grid([[leg_pt(d, z, off) for d in D] for z in zs], [[uv("leg", .5 + d/360, (92 - z)/45) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]), grp)
SK = [(60, 23.0, -9.8, 10.9), (66, 22.2, -10.2, 11.3), (80, 19.8, -10.9, 12.2), (90, 17.8, -10.7, 11.9), (96, 16.2, -10.2, 10.9), (102, 13.6, -9.9, 8.3), (106, 12.0, -9.8, 6.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*s, yc - ((b - f)/2 + off)*c, z)
def w_skirt(p):
    k = .62*sst(95, 70, p[2]); l = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
PEL = lambda p: {"pelvis": 1.0}
def panel(m, isl, mid, h0, h1, top, corner, tip, off, nu, nv, p=1.0, back=True):
    U = np.linspace(-1, 1, nu + 1); pts = [[sk(mid + u*lerp(h0, h1, v), lerp(top, lerp(tip, corner, abs(u)**p), v), off + .5*v) for u in U] for v in np.linspace(0, 1, nv + 1)]
    m.grid(pts, [[uv(isl, .5 + u/2, (98 - q[2])/33.5 if isl.startswith("panel") else v) for u, q in zip(U, r)] for v, r in zip(np.linspace(0, 1, nv + 1), pts)], w_skirt, lambda p: (0, 0, p[2]), back=DARK if back else None)
def ring(m, isl, rows, n, wf, grp=None):       # rows: (function a -> z, offset, v); half the belt is drawn, mirrored
    A = np.linspace(-180, 180, n + 1); m.grid([[sk(a, z(a), o) for a in A] for z, o, v in rows], [[uv(isl, .5 + a/360, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, sum(r[0](0) for r in rows)/len(rows)), grp)
def strap(m, a0, a1, z0, off):
    A = np.linspace(a0, a1, 9); m.grid([[sk(a, z0(a) + dz, -.6 if o else off) for a in A] for dz, o in ((1.7, 1), (1.8, 0), (-1.8, 0), (-1.7, 1))], [[uv("belt", .02 + .2*i/8, v) for i in range(9)] for v in (0, .05, .95, 1)], w_skirt, lambda p: (0, 0, z0((a0 + a1)/2)))
def pelvis(m):
    zs = [102, 97, 92, 87, 82]; A = np.linspace(-180, 180, 17); m.grid([[torso(a, z, -.15) for a in A] for z in zs] + [[(0, 1, 79.5)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 92 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
def box(m, a, z, w, h, d, off, tilt=0):       # pouch: centre angle, middle height, size
    c = np.array(sk(a, z, off)); q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]); u = np.array([0, 0, 1.]) - o*.12; P = lambda x, y, t: tuple(c + s*x*w/2 + u*y*h/2 + o*t)
    b, f = [(-1, 1), (1, 1), (1, -1), (-1, -1)], [(-.88, .9), (.88, .9), (.88, -.9), (-.88, -.9)]; ref = tuple(c + o*d*.4)
    m.grid([[P(x*k, y*k, d) for x, y in (f[0], f[1])] for k in (1,)] + [[P(x, y, d) for x, y in (f[3], f[2])]], [[uv("pouch", 0, 0), uv("pouch", 1, 0)], [uv("pouch", 0, 1), uv("pouch", 1, 1)]], PEL, ref)
    R1 = [P(x, y, d) for x, y in f + f[:1]]; R2 = [P(x, y, d*.72) for x, y in b + b[:1]]; R3 = [P(x, y, -.6) for x, y in b + b[:1]]; V = (0, .4, 1, .4, 0)
    m.grid([R1, R2, R3], [[uv("pside", u, v) for v in V] for u in (0, .2, 1)], PEL, ref)
def lathe(m, c, up, rows, n, isl, wf):
    c, up = np.array(c, float), nrm(up); a = nrm(np.cross(up, [0, 1, .3])); b = np.cross(up, a); A = np.linspace(0, 360, n + 1); m.grid([[tuple(c + up*h + (a*math.cos(math.radians(d)) + b*math.sin(math.radians(d)))*r) for d in A] for h, r, v in rows], [[uv(isl, abs(1 - d/180) if n > 5 else d/360, v) for d in A] for h, r, v in rows], wf, lambda p: tuple(c + up*np.dot(np.array(p) - c, up)*.999))
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        panel(m, "panelf", 0, 45, 24, 101, 72, 64.5, 0, 2, 1); panel(m, "panelb", 180, 45, 26, 101, 72, 64.5, 0, 2, 1)
        for mid in (90, -90): panel(m, "side", mid, 48, 55, 101, 75, 68, 0, 2, 1)
        for m.s in (1, -1): leg(m, [88, 66, 47], 4)
        m.s = 1; return m
    pelvis(m); ring(m, "teal", [(lambda a: 97, .1, 0), (lambda a: 87, -.7, .5), (lambda a: 76.5, -1.0, 1)], 16, w_skirt); ring(m, "teal", [(lambda a: 76.5, -1.0, 1), (lambda a: 88, -1.6, .8)], 16, w_skirt)
    for k in range(len(m.f) - 32, len(m.f)): m.f[k] = m.f[k][::-1]; m.uv[k] = m.uv[k][::-1]        # the inside of the cloth skirt looks inwards
    panel(m, "panelf", 0, 31, 21, 98, 72, 64.5, 1.0, 4, 5); panel(m, "panelb", 180, 34, 24, 98, 72, 64.5, 1.0, 4, 5)
    for m.s in (1, -1): panel(m, "side", 92, 51, 53, 98, 74.5, 67.5, .6, 8, 4, 1.3); leg(m, [88, 81, 74, 68, 62, 56, 51, 46], 10)
    m.s = 1; up = lambda a: 1.6*(1 - math.cos(math.radians(a)))/2
    ring(m, "sash", [(lambda a: 102.4 + up(a), -.6, 0), (lambda a: 102.3 + up(a), .3, .1), (lambda a: 99.5, .9, 1)], 20, PEL)
    ring(m, "belt", [(lambda a: 100.4, .3, 0), (lambda a: 100.3, 1.6, .06), (lambda a: 96.3, 1.9, .94), (lambda a: 96.2, .3, 1)], 20, PEL)
    strap(m, 8, 78, lambda a: lerp(94.6, 90.5, (a - 8)/70), 1.9); strap(m, -8, -78, lambda a: lerp(94.6, 90.5, (-a - 8)/70), 1.9)
    y = sk(0, 98.3, 1.8)[1]; B = lambda k, d: [(x*k, y - d, 98.3 + z*k) for x, z in ((-4.4, 3.6), (4.4, 3.6), (4.4, -3.6), (-4.4, -3.6), (-4.4, 3.6))]; U = lambda k: [uv("buckle", .5 + x*k/2, .5 - z*k/2) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))]        # buckle
    m.grid([B(1, -1.6), B(1, .5), B(.9, 1.0), [(0, y - 1.0, 98.3)]*5], [U(1), U(.97), U(.88), [uv("buckle", .5, .5)]*5], PEL, (0, y + 1.5, 98.3), flat=True)
    box(m, 100, 91, 8.4, 11.5, 5.2, .9)
    for a in (-44, -60): lathe(m, sk(a, 92.5, 3.3), (0, 0, 1), [(5.6, 0, 0), (5.6, .95, .04), (4.1, .9, .2), (3.3, 1.35, .3), (-3.2, 1.35, .92), (-4.1, 0, 1)], 6, "vial", PEL)
    return m

# ---- gloves: both hands are closed fists; her right round the relic's grip, her left round the drone stick (built in left space)
FF = nrm(WR - EL)
HANDS = {1: (np.array([47.36, -20.28, 94.78]), nrm((0, -.825, .522))), -1: (np.array([47.47, -20.37, 95.28]), nrm((.1, -.597, .796)))}
HAND = lambda p: {"hand_l": 1.0}
def axes(s):
    G, D = HANDS[s]; FP = nrm(FF - D*FF.dot(D)); PS = np.cross(D, FP); return G, D, FP, PS if PS[0] < 0 else -PS       # middle, grip direction, knuckles, palm side
def tube(m, c, r, n, isl, wf, up, PS, vs=None, cap=True):
    c = [np.array(x, float) for x in c]; A = np.linspace(0, 360, n + 1); pts, uvs = [], []; vs = vs or np.linspace(0, 1, len(c))
    for i, p in enumerate(c): t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = nrm(up - t*np.dot(up, t)); b = np.cross(t, a); b = b if b.dot(PS) > 0 else -b; pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A]); uvs.append([uv(isl, d/360, vs[i]) for d in A])
    if cap: pts.append([tuple(c[-1] + nrm(c[-1] - c[-2])*min(r[-1])*.6)]*(n + 1)); uvs.append([uv(isl, d/360, 1) for d in A])
    m.grid(pts, uvs, wf, lambda p: min(c, key=lambda q: np.linalg.norm(q - np.array(p))))
def fist(m, far):
    G, DD, FP, PS = axes(m.s); A = np.linspace(0, 360, 5 if far else 11); H = [-3.7, 3.7] if far else [-4.1, -3.4, -2.0, -1.7, 0, .3, 2.0, 2.3, 3.6, 4.1]; pts, uvs = [], []
    for h in H:
        k = .8 if abs(h) > 4 and not far else .93 if h in (-1.7, .3, 2.3) else 1; pts.append([tuple(G + DD*h + (-PS*2.9*math.cos(math.radians(a)) + FP*3.15*math.sin(math.radians(a)))*k) for a in A]); uvs.append([uv("fist", a/360, (h + 4.2)/8.4) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]; m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [WR - FF*1, WR + FF*1.6, G - FP*1.6 - PS*.4], [(2.4, 2.35), (2.8, 2.1), (3.8, 2.2)], 8, "palm", HAND, DD, PS, cap=False)
    tube(m, [G + DD*2.7 - FP*2.3 + PS*.8, G + DD*3.8 - FP*.2 + PS*2.7, G + DD*3.0 + FP*2.1 + PS*3.1], [(1.15, 1.15), (1.05, 1.05), (.8, .8)], 6, "finger", HAND, DD, PS)
    H2 = lambda u, v: tuple(G + (-PS*3.35*math.cos(math.radians(lerp(-62, 26 - 14*abs(u), v))) + FP*3.55*math.sin(math.radians(lerp(-62, 26 - 14*abs(u), v)))) + DD*u*3.0); U = [-1, 0, 1]       # leather flap on the back of the hand
    m.grid([[H2(u, v) for u in U] for v in (0, .5, 1)], [[uv("hand", .5 + u/2, v) for u in U] for v in (0, .5, 1)], HAND, tuple(G))
def plate(m):       # bracer plate, pointed over the elbow
    U = [-1, -.96, -.5, 0, .5, .96, 1]; pts, uvs = [], []
    for v in (0, .1, .3, .55, .8, 1):
        pts.append([arm_pt(lerp(27.0 - 4.6*(1 - abs(u))**1.1, 46.2 + 1.2*(1 - abs(u)), v), u*(80 if v > .05 else 68), 0.05 if abs(u) == 1 else lerp(2.0, 1.15, sst(0, .4, v)) + .9*sst(.75, 1, v) + .35*(1 - abs(u))) for u in U]); uvs.append([uv("plate", .5 + u/2, v) for u in U])
    m.grid(pts, uvs, w_arm, lambda p: path(arm_s(p))); a = [arm_pt(lerp(27.0 - 4.6*(1 - abs(u))**1.1, 0, 0), u*68, o) for o in (0,) for u in U]
    m.grid([a, pts[0]], [[uv("dark", .5, .5)]*7]*2, w_arm, lambda p: path(arm_s(p) + 6)); b = [arm_pt(46.2 + 1.2*(1 - abs(u)), u*80, 0) for u in U]; m.grid([pts[-1], b], [[uv("dark", .5, .5)]*7]*2, w_arm, lambda p: path(40))
F0, F1 = 25.0, 47.5
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        arm(m, [27, 52.5] if far else [25, 27.5, 31, 37, 42.5, 47.5], 3 if far else 10, "fore", F0, F1, .18)
        if not far: plate(m)
        fist(m, far)
    m.s = 1; return m

# ---- boots
def btop(d): return 57.6 - 5.2*max(0, 1 - abs(d)/24)
FOOT = [(8.6, 12.3, 2.9, 5.5), (7.6, 12.3, 3.9, 9), (3.5, 12.4, 4.4, 11.8), (-.8, 12.8, 4.3, 10.2), (-6, 13.5, 4.7, 7.4), (-12, 14.2, 4.8, 5.7), (-15.8, 14.5, 3.8, 4.2), (-17.2, 14.6, 2.3, 2.6)]
BZ0, BZ1 = 58.0, 12.0
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1))
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5) if far else np.array([-180, -150, -120, -90, -55, -20, 0, 20, 55, 90, 120, 150, 180]); zs = [57.6, 34, 7] if far else [0, 49, 41, 32, 22, 13]; Z = lambda z, d: btop(d) if z == 0 else z
        rows = [[leg_pt(d, Z(z, d), .7) for d in D] for z in zs]; uvs = [[buv(d, Z(z, d)) for d in D] for z in zs]
        if not far: rows = [[leg_pt(d, btop(d) - .4, -.3) for d in D]] + rows + [[leg_pt(d, 7, .2) for d in D]]; uvs = [uvs[0]] + uvs + [[buv(d, 13.5) for d in D]]
        m.grid(rows, uvs, w_leg, lambda p: leg_c(p[2]), "b")
        if not far:
            C = np.linspace(0, 1, 11)       # folded cuff, open in a V at the front
            m.grid([[leg_pt(lerp(lerp(24, 7, v), 360 - lerp(24, 7, v), c), z, o) for c in C] for z, o, v in ((58.0, .3, 0), (58.4, 1.3, .06), (52.4, 1.9, .95), (52.2, .6, 1))], [[uv("cuff", 1 - abs(2*c - 1), v) for c in C] for v in (0, .06, .95, 1)], w_leg, lambda p: leg_c(p[2]) if 52.3 < p[2] < 58.2 else leg_c(55))
            C = np.linspace(46, 314, 9); m.grid([[leg_pt(c, z, o) for c in C] for z, o, v in ((40.6, .5, 0), (40.4, 1.5, .08), (34.4, 2.2, .95), (34.2, .5, 1))], [[uv("knee", 1 - abs(180 - c)/134, v) for c in C] for v in (0, .08, .95, 1)], w_leg, lambda p: leg_c(37.4))
            U = [-1, -.95, -.5, 0, .5, .95, 1]; top, bot = (lambda u: 39.5 + 8.2*(1 - abs(u))), (lambda u: 13.8 - 2.8*(1 - abs(u))); V = (0, .13, .35, .65, 1); of = lambda u, v: .3 if abs(u) == 1 else lerp(2.4, 1.7, v) + .8*(1 - abs(u)) + 1.0*sst(.15, 0, v)        # shin guard
            G = [[leg_pt(u*lerp(50, 62, sst(0, .5, v)), lerp(top(u), bot(u), v), of(u, v)) for u in U] for v in V]; m.grid(G, [[uv("shin", .5 + u/2, v) for u in U] for v in V], w_leg, lambda p: leg_c(p[2]))
            for i, z in ((0, top), (-1, bot)): m.grid([G[i], [leg_pt(u*(50 if i == 0 else 62), z(u), .2) for u in U]], [[uv("dark", .5, .5)]*7]*2, w_leg, lambda p: leg_c(26))
        if far:        # a plain shoe: sole and upper as one block, closed at toe and heel
            B = [(8.6, 12.3, 3.9, 3.0, 9.0), (-5.0, 13.4, 4.8, 3.6, 7.4), (-16.6, 14.5, 3.9, 2.9, 3.6)]; w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
            R = [[(x - a, y, 0), (x - b, y, h), (x + b, y, h), (x + a, y, 0)] for y, x, a, b, h in B]; ref = lambda p: (13.4, p[1]*.9, 2.5); m.grid(R, [[uv("foot", (8.6 - q[0])/26, v) for v in (1, .2, .2, 1)] for q in B], w, ref, "s")
            for r, u in ((R[0], .02), (R[2], .96)): m.grid([[r[0], r[1]], [r[3], r[2]]], [[uv("foot", u, 1), uv("foot", u, .3)]]*2, w, (13.4, -4, 2.5), "s")
            continue
        F = [FOOT[i] for i in (1, 4, 7)] if far else FOOT; Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; k = math.sin(min(r, math.pi/2)); sole = q in (91, 269); return (x + s*w*(1.06 if sole else k), y, 0 if sole else max(1.9, h*max(0, math.cos(r))**.62))
        w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
        rows = [[fp(f, q) for q in Q] for f in F]; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.8); uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in F]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
    m.s = 1; return m
import helm_shape as HS
HS.uv = lambda isl, u, v: uv("h" + isl, u, v)
def helm(lod): m = HS.helm(lod); m.v = [HS.cm(p) for p in m.v]; return m
PIECES = {"helm_g1": helm, "armor_g1": armor, "pants_g1": pants, "gloves_g1": gloves, "boots_g1": boots}
