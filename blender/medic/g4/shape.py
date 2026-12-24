"""Grade 4 Frost set of the Medic (Revnsfjord). Body, seams and mesh code from ../g3/shape.py; hood in hood.py, poncho drape in drape.py.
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
    tfront=(180, 230), tback=(90, 230), poncho=(390, 200), furb=(400, 60), furg=(400, 60), brooch=(140, 140), iron=(40, 20), arm=(110, 120),
    hood=(300, 270), collar=(260, 40), tabs=(260, 72), pelvis=(32, 24), leg=(120, 140), skirt=(350, 200), under=(24, 24), belt=(260, 40),
    bottle=(110, 140), horn=(130, 110), mouth=(44, 44), pouch=(76, 76), herb=(90, 130), stone=(54, 70),
    fore=(150, 120), fist=(130, 76), palm=(70, 50), finger=(50, 36), boot=(170, 210), cuff=(200, 84), foot=(190, 100), dark=(24, 24)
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
        m.grid([[torso(a, z, off) for a in A] for z in zs], [[f(a, z) for a in A] for z in zs], w_tor, lambda p: (0, 0, p[2]), grp)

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

# ---- fur border: P points on the edge, D direction over the edge, N outwards; a real rounded strip with a zigzag outline
def fur(m, P, D, N, isl, wf, inn=1.9, hi=1.1, out=1.4, zig=.5, tile=8, ref=None, far=False, grp=None, i0=0, tuck=.55, base=.2):
    rows = [[], [], [], []]; U = []
    for i, (p, d, n) in enumerate(zip(P, D, N)):
        p, d, n = (np.array(x, float) for x in (p, d, n)); z = 0 if far else zig*(1 if i % 2 else -1)
        for r, q in zip(rows, (p - d*(inn - z*.5) + n*base, p - d*.35 + n*(hi + z*.15), p + d*(out + z) + n*.35, p + d*.3 - n*tuck)): r.append(tuple(q))
        k = ((i + i0)/tile) % 2; U.append(k if k <= 1 else 2 - k)
    V = (0, .36, .8, 1); C = [np.array(p, float) - np.array(n)*1.2 for p, n in zip(P, N)]
    if far: rows = [rows[0], rows[2]]; V = (0, .8)
    m.grid(rows, [[uv(isl, u, v) for u in U] for v in V], wf, ref or (lambda p: min(C, key=lambda c: np.linalg.norm(c - np.array(p)))), grp)

import drape
def armor(lod):
    m = Mesh(); far = lod == 2; PO = drape.Poncho(lod)
    if far: shell(m, [96.5, 118, 138.2], .3, [-90, 0, 90], [90, 180], "+t")
    else: shell(m, [96.0, 100, 104.5, 109, 114, 121, 129, 134.8, 136.6, 138.2], .25, [-90, -60, -36, -15, 0, 15, 36, 60, 90], [90, 118, 148, 180], "+b")
    for m.s in (1, -1):
        n = 3 if far else 8; D = np.linspace(-180, 180, n + 1); R = [(12, -1.2), (29.5, .35)] if far else [(2, -.35), (9, -.25), (14.5, .1), (20, .15), (24.5, .1), (29.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s - A0)/(A1 - A0)) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p) - .5), "arm")
        if not far:     # fur ring just under the elbow
            R = [(25.0, .1, 0), (25.7, .95, .36), (28.3, 1.0, .75), (29.2, .3, 1)]; m.grid([[arm_pt(s + (.35*(-1)**i if 0 < k < 3 else 0), d, o) for i, d in enumerate(D)] for k, (s, o, v) in enumerate(R)], [[uv("furg", i/8, v) for i in range(9)] for _, _, v in R], w_arm, lambda p: path(arm_s(p)))
        PO.build(m)
    m.s = 1; c = np.array(PO.at(0, 124.6)); ax = nrm((0, -1, .22))
    if far: m.grid([[tuple(c + ax*.9 + np.array([x, 0, 0]) + np.array([0, .22, 1])*z) for x in (-4, 4)] for z in (4, -4)], [[uv("brooch", u, v) for u in (.08, .92)] for v in (.08, .92)], lambda p: w_tor((0, 0, 125)), tuple(c + (0, 9, 0)))
    else:
        disc(m, c + ax*.5, ax, [(4.9, -1.0), (4.9, .6), (4.1, 1.15), (0, 1.3)], 12, "brooch", 4.9, lambda p: w_tor((0, 0, 125)))
        X = (-6.4, -5.8, 5.8, 6.4); m.grid([[tuple(np.array([x, PO.front(x, 124.6 + z)[1] - (.2 if abs(x) > 6 else .8), 124.6 + z])) for x in X] for z in (1.0, -1.0)], [[uv("iron", (x + 6.4)/12.8, v) for x in X] for v in (0, 1)], lambda p: w_tor((0, 0, 125)), tuple(c + (0, 9, 0)))
    return m

# ---- legs, pelvis, asymmetric crimson wrap skirt, belt, 4 hip bottles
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

SLIT = -13
def hemz(t): return smooth([(0, 62.5), (.1, 65.0), (.25, 67.5), (.5, 66.0), (.75, 68.0), (.93, 67.0), (1, 65.5)], t)
def skp(t, v, off=.5):      # t 0..1 from the slit round over her left side; the slit opens below z 86
    top = 100; z = lerp(top, hemz(t), v); o = sst(86, 60, z); a = lerp(SLIT + 9*o, SLIT + 360 - 9*o, t); return sk(a, z, off + .9*v + (.5 if t < .1 else 0)*(1 - v))
def ring_band(m, isl, rows, n, wf, grp=None):
    A = np.linspace(-180, 180, n + 1); m.grid([[sk(a, z(a), o) for a in A] for z, o, v in rows], [[uv(isl, abs(a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, p[2]), grp)
def bottle(m, a, z, far, r=2.85):
    q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); c = np.array(sk(a, 88, 2.7)); c[2] = z; W = w_skirt((c[0], c[1], 88)); up = nrm(np.array([0, 0, 1.]) + o*.09)
    rows = [(0, r*1.1, .97), (12.0, 1.2, .05)] if far else [(0, 0, 1), (.2, r*.85, .97), (1.6, r, .83), (5.0, r*.98, .55), (7.2, 1.35, .36), (8.8, 1.2, .24), (9.1, 1.6, .2), (9.9, 1.5, .16), (10.0, 1.05, .14), (11.8, 1.15, .03), (12.0, 0, 0)]
    lathe2(m, c, up, o, rows, 3 if far else 8, "bottle", lambda p: W)

def pants(lod):
    m = Mesh(); far = lod == 2; ax = lambda p: (0, .5, p[2]); suv = lambda t, v: uv("skirt", 1 - abs(2*t - 1), v)
    if far:
        T = [0, .12, .26, .38, .5, .62, .74, .88, 1]; m.grid([[skp(t, v) for t in T] for v in (0, .86)], [[suv(t, v) for t in T] for v in (0, .86)], w_skirt, ax, "sk")
        m.grid([[skp(t, .86) for t in T], [skp(t, 1.03, 1.2) for t in T]], [[uv("furg", i % 2, v) for i in range(9)] for v in (.12, .85)], w_skirt, ax)
        for m.s in (1, -1): leg(m, [70, 46], 4, -.5)
        m.s = 1; bottle(m, 74, 82.5, True)
        m.grid([[sk(a, z, o) for a, z, o in ((-16, 93, 2.6), (-42, 86, 4), (-76, 91, 2.6))], [sk(a, z, o) for a, z, o in ((-20, 87, 3), (-42, 81, 3), (-76, 90, 2.6))]], [[uv("horn", u, v) for v in (0, .5, 1)] for u in (.2, .5)], lambda p: w_skirt((-12, 0, 86)), ax); return m
    zs = [102, 96, 89, 82]; A = np.linspace(-180, 180, 13)
    m.grid([[torso(a, z, -.15) for a in A] for z in zs] + [[(0, 1, 79.5)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 92 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    T = np.linspace(0, 1, 23); V = [0, .22, .48, .74, 1]
    m.grid([[skp(t, v) for t in T] for v in V], [[suv(t, v) for t in T] for v in V], w_skirt, ax)
    m.grid([[skp(t, v, .25) for t in T] for v in (.45, 1)], [[uv("under", .5, v) for t in T] for v in (.45, 1)], w_skirt, lambda p: tuple(np.array(p)*(3, 3, 1)), None)       # inside, seen between the legs
    P, D, N = [], [], []; nz = lambda t, v: nrm(np.array(skp(t, v, 1.5)) - np.array(skp(t, v, .5)))
    side = lambda t, s, v: nrm(np.array(skp(t, v)) - np.array(skp(t + s*.02, v)))
    for v in (.42, .56, .70, .84): P.append(skp(0, v)); D.append(side(0, 1, v)); N.append(nz(0, v))
    dn = lambda t: nrm(np.array(skp(t, 1)) - np.array(skp(t, .9)))
    for t in np.linspace(0, 1, 37): c = nrm(dn(t) + side(0, 1, 1)) if t == 0 else nrm(dn(t) + side(1, -1, 1)) if t == 1 else dn(t); P.append(skp(t, 1)); D.append(c); N.append(nz(t, 1))
    for v in (.84, .70, .56, .42): P.append(skp(1, v)); D.append(side(1, -1, v)); N.append(nz(1, v))
    fur(m, P, D, N, "furg", w_skirt, inn=2.5, hi=1.1, out=1.4, zig=.45)
    for m.s in (1, -1): leg(m, [88, 80, 72, 64, 57, 51, 46], 10, .15)
    m.s = 1
    ring_band(m, "belt", [(lambda a: 101.3, .3, 0), (lambda a: 101.2, 1.5, .08), (lambda a: 97.2, 1.7, .92), (lambda a: 97.1, .3, 1)], 18, PEL)
    dip = lambda a: 1.5 - 4.6*sst(20, -75, a) - 4.6*sst(40, 175, a) if a > -75 else -3.1       # crossing hip strap, low on her right
    ring_band(m, "belt", [(lambda a: 95.8 + dip(a), .5, 0), (lambda a: 95.7 + dip(a), 1.35, .1), (lambda a: 93.4 + dip(a), 1.45, .9), (lambda a: 93.3 + dip(a), .5, 1)], 18, w_skirt)
    c = np.array(sk(0, 99.2, 1.75)); X = (-2.3, -2.1, 2.1, 2.3)       # iron buckle
    m.grid([[tuple(c + (x, -.55 if 0 < i < 3 else .2, z)) for i, x in enumerate(X)] for z in (2.4, -2.4)], [[uv("pouch", .5 + x/4.6*.94, v) for x in X] for v in (.52, .98)], PEL, tuple(c + (0, 6, 0)))
    for a, z in ((63, 81.5), (89, 83.0)): bottle(m, a, z, False)
    # herbs, bound at the top, leaves in a jagged fan
    a = 36; q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]); H = [(97.5, .7, .5, 0), (94.5, 1.3, .9, .15), (92.3, .9, .8, .27), (88, 2.3, 1.2, .5), (82.5, 2.9, 1.2, .78), (78.5, 1.6, .5, 1)]; B = [math.radians(x) for x in (-100, -50, 0, 50, 100)]; W = lambda p: w_skirt((10, 0, 87)); rows = []
    for j, (z, w, h, v) in enumerate(H): c = np.array(sk(a, z, 1.35)); rows.append([tuple(c + s*w*math.sin(b) + o*h*math.cos(b) + (0, 0, (1.0 if i % 2 else -.7) if j == 5 else 0)) for i, b in enumerate(B)])
    m.grid(rows, [[uv("herb", i/4, h[3]) for i in range(5)] for h in H], W, tuple(np.array(sk(a, 87, -5))))
    # drinking horn on her right, tip up at the side; pouch behind it
    K = [(-15, 93.0, 3.6), (-24, 88.6, 3.5), (-36, 85.2, 3.1), (-50, 84.0, 2.7), (-64, 85.6, 2.3), (-76, 89.2, 2.0), (-82, 92.6, 1.9)]; P = [np.array(sk(*k)) for k in K]; R = [2.5, 2.25, 1.95, 1.6, 1.2, .75, .3]; W = lambda p: w_skirt((-12, 0, 86))
    tube(m, P, [(r, r) for r in R], 7, "horn", W, np.array([0, 0, 1.]), np.array([-.6, -.8, 0])); disc(m, P[0], P[0] - P[1], [(2.75, -.7), (2.75, .15), (2.1, .2), (0, -.6)], 7, "mouth", 2.75, W)
    q = math.radians(-97); o = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]); c = np.array(sk(-97, 93, 1.0)); sec = [(-2.6, 0), (-2.3, 1.7), (2.3, 1.7), (2.6, 0)]
    m.grid([[tuple(c + s*x*k + o*y*d + (0, 0, z)) for x, y in sec] for z, k, d in ((3.4, .9, 0), (3.2, .95, 1), (-3.2, 1, 1.15), (-3.4, .95, 0))], [[uv("pouch", u, v) for u in (0, .1, .9, 1)] for v in (0, .05, .46, .5)], W, tuple(c - o*4))
    return m

# ---- gloves: bandage-wrapped forearms & hands (closed fists matching g1/g2 grip), brown leather wrist strap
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
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        arm(m, [27, 52.5] if far else [25, 29, 34, 40, 44.5, 47.5], 3 if far else 10, "fore", F0, F1, .22); fist(m, far)
        if m.s == 1 and not far:        # three rune stones on a cord, flat on the outside of her left wrist
            for d in (-52, 0, 52):
                c, ct = np.array(arm_pt(44.0, d, .2)), path(44.0); t, _, _ = frame(44.0); n = nrm(c - ct); n = nrm(n - t*n.dot(t)); b = np.cross(t, n); A = [math.radians(k) for k in range(0, 361, 60)]; f = lambda r, h: [tuple(c + n*h + b*r*1.05*math.sin(a) + t*r*1.55*math.cos(a)) for a in A]; g = lambda r: [uv("stone", .5 + r*.5*math.sin(a), .5 + r*.5*math.cos(a)) for a in A]
                m.grid([f(1, -.1), f(.88, .5), [tuple(c + n*.6)]*7], [g(.98), g(.82), g(0)], w_arm, tuple(c - n*3))
    m.s = 1; return m

# ---- boots: felt boots, folded knotwork cuff, toes gently turned up (last column: lift of the sole)
FOOT = [(8.6, 12.3, 2.9, 5.5, 0), (7.6, 12.3, 3.9, 9, 0), (3.5, 12.4, 4.4, 11.8, 0), (-.8, 12.8, 4.3, 10.2, 0), (-6, 13.5, 4.7, 7.4, 0), (-11.5, 14.1, 4.7, 5.8, 0), (-15.6, 14.5, 3.7, 4.4, .6), (-18.3, 14.7, 2.3, 3.0, 2.1), (-19.9, 14.8, .8, 1.5, 4.4)]
BZ0, BZ1 = 56.0, 12.0
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1))
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5) if far else np.linspace(-180, 180, 13)
        zs = [51.5, 38, 5] if far else [50.0, 45.0, 38.0, 27.0, 13.0]
        rows = [[leg_pt(d, z, {51.5: 1.4, 38: 1.0}.get(z, .65) if far else .65) for d in D] for z in zs]; uvs = [[buv(d, z) for d in D] for z in zs]
        if not far: rows = [[leg_pt(d, 49.6, -.2) for d in D]] + rows + [[leg_pt(d, 7, .2) for d in D]]; uvs = [uvs[0]] + uvs + [[buv(d, 13.5) for d in D]]
        m.grid(rows, uvs, w_leg, lambda p: leg_c(p[2]), "b")
        # Flared folded-over leather top cuff (z = 41..52)
        if not far:
            crows = [
                (51.0, .3, 0),
                (51.6, 2.1, .12),
                (48.0, 2.2, .45),
                (41.2, 1.75, .92),
                (40.6, .55, 1.0)
            ]
            m.grid([[leg_pt(d, z + (.8*math.cos(math.radians(d)) if z > 50 else 0), o) for d in D] for z, o, _ in crows],
                   [[uv("cuff", abs(d)/180, v) for d in D] for _, _, v in crows], w_leg, lambda p: leg_c(46.0))
        if far:
            B = [(8.6, 12.3, 3.9, 3.0, 9.0), (-5.0, 13.4, 4.8, 3.6, 7.4), (-18.6, 14.6, 2.6, 1.8, 2.4)]; w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
            R = [[(x - a, y, l), (x - b, y, h + l), (x + b, y, h + l), (x + a, y, l)] for y, x, a, b, h in B for l in [1.8 if y < -15 else 0]]; ref = lambda p: (13.4, p[1]*.9, 2.5); m.grid(R, [[uv("foot", (8.6 - q[0])/28.5, v) for v in (1, .2, .2, 1)] for q in B], w, ref, "s")
            for r, u in ((R[0], .02), (R[2], .96)): m.grid([[r[0], r[1]], [r[3], r[2]]], [[uv("foot", u, 1), uv("foot", u, .3)]]*2, w, (13.4, -4, 2.5), "s")
            continue
        Q = [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h, l = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; k = math.sin(min(r, math.pi/2)); sole = q in (91, 269); return (x + s*w*(1.06 if sole else k), y, l + (0 if sole else max(min(1.9, h*.5), h*max(0, math.cos(r))**.62)))
        w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
        rows = [[fp(f, q) for q in Q] for f in FOOT]; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.8); uvs = [[uv("foot", (8.6 - f[0])/28.5, fv(q)) for q in Q] for f in FOOT]; c0 = lambda f: [(f[1], f[0], f[4] + min(1.5, f[3]/2))]*len(Q)
        rows = [c0(FOOT[0])] + rows + [c0(FOOT[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
    m.s = 1; return m

import hood
PIECES = {"helm_g4": hood.helm, "armor_g4": armor, "pants_g4": pants, "gloves_g4": gloves, "boots_g4": boots}
