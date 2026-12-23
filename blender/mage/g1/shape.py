"""Grade 1 blue clothes of the Mage, from mage set g1.jpeg, on the same body as ../g0 (copied from there). Centimetres on the game's skeleton, front is -Y.
Everything on one side is built for her left (+X) and mirrored with Mesh.s = -1."""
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
# texture islands: x, y, w, h in the 1024 atlas
ISL = dict(tfront=(8, 8, 440, 440), tback=(464, 8, 200, 440), capeout=(680, 8, 160, 330), capein=(856, 8, 160, 330), guard=(680, 354, 200, 176), arm=(896, 354, 120, 176), panel=(8, 464, 150, 300),
           skirt=(174, 464, 270, 264), short=(460, 464, 200, 150), belt=(224, 744, 440, 48), gem=(460, 630, 96, 96), pelvis=(574, 630, 90, 96), leg=(680, 546, 160, 250), plate=(856, 546, 110, 190),
           fore=(8, 780, 200, 130), fist=(224, 808, 180, 110), palm=(420, 808, 120, 110), finger=(556, 808, 100, 60), boot=(888, 752, 128, 264), cuff=(680, 812, 192, 76), foot=(680, 904, 192, 112),
           collar=(8, 926, 200, 56), dark=(224, 934, 60, 60), skin=(300, 934, 60, 60))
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
TOR = [(80, 15.0, -7.6, 9.5), (88, 16.7, -8.4, 10.6), (93, 16.4, -8.8, 10.8), (97, 15.0, -9.0, 9.8), (102, 12.2, -8.8, 7.4), (106, 10.4, -8.7, 5.6), (110, 9.7, -8.8, 5.0), (114, 10.6, -9.2, 5.5), (118, 11.7, -9.7, 6.8), (123, 12.7, -9.9, 8.4),
       (128, 13.2, -8.4, 9.3), (131.5, 13.8, -6.7, 9.3), (134.5, 13.4, -4.9, 8.8), (136.6, 10.4, -3.8, 8.0), (138.2, 6.6, -3.1, 6.9), (139.6, 4.7, -2.95, 6.2), (141.6, 4.45, -2.9, 6.25)]
def torso(a, z, off=0):
    w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = lerp(f, b, .5) + 0; x = (w + off) * math.copysign(abs(s) ** .92, s); y = yc - ((yc - f) if c > 0 else (b - yc)) * math.copysign(abs(c) ** .85, c) - off * c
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
def tuv(a, z):
    v = (141.6 - z) / 41.6; return uv("tfront", .5 + a / 180, v)
def shell(m, zs, off, FA, BA, grp, hem=None):
    zz = lambda a: [lerp(hem(a), 118.2, t) for t in (0, .5, 1)] + [z for z in zs if z > 119] if hem else zs
    for A, f in ((FA, tuv), (BA, lambda a, z: uv("tback", (180 - a) / 90, (141.6 - z) / 41.6)), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180) / 90, (141.6 - z) / 41.6))):
        cols = [[(torso(a, z, off), f(a, z)) for z in zz(a if a <= 180 else a - 360)] for a in A]
        m.grid([[c[r][0] for c in cols] for r in range(len(cols[0]))], [[c[r][1] for c in cols] for r in range(len(cols[0]))], w_tor, lambda p: (0, 0, p[2]), grp)
        if hem: m.grid([[torso(a, zz(a if a <= 180 else a - 360)[0], o) for a in A] for o in (off, -.2)], [[f(a, zz(a if a <= 180 else a - 360)[0]) for a in A]] * 2, w_tor, (0, 0, 125))
def hem(a): a = abs(a); x = 11 * math.sin(math.radians(min(a, 90))); return ip([(0, 111.7), (4.2, 114.9), (11, 113.2)], x) if a < 90 else lerp(113.2, 111.4, (a - 90) / 90)

# ---- arm: along the bones from the clavicle to the wrist; angle 0 is the outer side, +90 the front
SH, EL, WR = np.array([17.8, 0, 133.7]), np.array([32.1, -.6, 113.4]), np.array([41.4, -13.4, 101.4]); L1, L2 = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
def path(s):
    f = lambda q: np.array([10.5, .8, 134.6]) + (SH - np.array([10.5, .8, 134.6])) * (q + 7.4) / 7.4 if q < 0 else SH + (EL - SH) * q / L1 if q < L1 else EL + (WR - EL) * (q - L1) / L2
    return sum(f(s + d) for d in (-2.4, -1.2, 0, 1.2, 2.4)) / 5
ARM = [(-6, 2.4), (0, 3.2), (5, 3.7), (12, 3.75), (20, 3.35), (24.8, 3.35), (29, 3.6), (35, 3.25), (41, 2.55), (45.5, 2.35)]
def frame(s): t = nrm(path(s + .8) - path(s - .8)); o = np.array([.9, 0, .45]); o = nrm(o - t * o.dot(t)); b = np.cross(t, o); return t, o, b if b[1] < 0 else -b
def arm_pt(s, deg, off=0): t, o, b = frame(s); q = math.radians(deg); r = smooth(ARM, s) + off; return tuple(path(s) + o * r * math.cos(q) + b * r * math.sin(q))
def arm_s(p): p = np.array(p); q = np.linspace(-6, 46, 105); return q[np.argmin([np.linalg.norm(path(x) - p) for x in q])]
def w_arm(p):
    s = arm_s(p)
    if s < 4: t = sst(-4, 4, s); return {"clavicle_l": 1 - t, "upperarm_l": t}
    if s < 35: t = sst(L1 - 4, L1 + 4, s); return {"upperarm_l": 1 - t, "lowerarm_l": t}
    t = sst(42.5, 46.5, s); return {"lowerarm_l": 1 - t, "hand_l": t}
def arm(m, ss, n, isl, s0, s1, off=0, grp="arm"):
    D = np.linspace(-180, 180, n + 1); m.grid([[arm_pt(s, d, off) for d in D] for s in ss], [[uv(isl, .5 + d/360, (s - s0)/(s1 - s0)) for d in D] for s in ss], w_arm, lambda p: path(arm_s(p)), grp)

def guard(m, far):
    U = np.linspace(-1, 1, 3 if far else 9); V = [0, .55, 1] if far else [0, .1, .22, .38, .55, .72, .88, 1.0]; pts, uvs = [], []
    for v in V:
        r = []
        for u in U:
            a = abs(u); i = np.array([12.8 + .7*a, 1 + 7.4*u, 137.4 - 8.6*a**1.7]); o = np.array([27.4 - 6.6*a*a, 1 + 7.9*u, 124.4 + .6*a]); p = i + (o - i)*v + np.array([.62, .25*u, .78]) * 4.7 * math.sin(math.pi*min(1, v*1.03))**.8 * (1 - .93*a**2.4); r.append(tuple(p + np.array([.9, .4*u, .1]) * sst(.6, 1, v)))
        pts.append(r); uvs.append([uv("guard", .5 + u/2, v) for u in U])
    m.grid(pts, uvs, lambda p: {"clavicle_l": .45, "upperarm_l": .55}, (16, 1, 124), back=None if far else DARK)
def cape(m, far):
    U = [-1, 0, 1] if far else np.linspace(-1, 1, 11); T = [0, .5, 1] if far else [0, .06, .16, .32, .5, .68, .84, 1]; pts, uo = [], []
    for t in T:
        r = []
        for u in U:
            a = abs(u); W = lerp(13.6, 29.5, t**.85); z = lerp(136.2 - 1.8*a, 69 - 8.5*a**3, t); y = ip([(0, 8.6), (.06, 10.6), (.2, 12.4), (.5, 17.5), (1, 28)], t) - 3.2*a*a*(1 - .5*t); y += 1.7*t*math.cos(u*math.pi*3.5) if not far else 0; r.append((u*W, y, z))
        pts.append(r); uo.append([uv("capeout", abs(u), t) for u in U])
    def w(p): k = .45 * sst(125, 85, p[2]); return {"spine_05": 1 - k, "spine_02": k}
    m.grid(pts, uo, w, lambda p: (p[0], p[1] - 10, p[2]), back=lambda u, v: uv("capein", abs(2*u - 1), v))
def collar(m):
    A = np.linspace(22, 338, 13); R = [(138.0, 5.0, 5.0), (141.0, 5.3, 5.4), (144.0, 6.0, 6.2)]; h = lambda a, z: z + 1.0*math.cos(math.radians(a))*(z > 142)*-1
    m.grid([[(w*math.sin(math.radians(a)), 1.6 - d*math.cos(math.radians(a)), h(a, z)) for a in A] for z, w, d in R[::-1]], [[uv("collar", (180 - abs(180 - a) - 22)/158, v) for a in A] for v in (0, .5, 1)], lambda p: {"neck_01": .6, "spine_05": .4}, (0, 1.6, 141), back=DARK)

def armor(lod):
    m = Mesh(); far = lod == 2
    if far: shell(m, [100, 110, 122.3, 131.5, 137.5, 141.6], .3, [-90, -30, 30, 90], [90, 180], "+t")
    else:
        FA = [-90, -72, -56, -42, -30, -19, -8, 0, 8, 19, 30, 42, 56, 72, 90]; BA = [90, 110, 132, 156, 180]; shell(m, [100, 103, 106, 110, 114, 118.2, 120.3, 122.3, 124.6, 127.4, 130.3, 132.6, 134.5, 136.6, 138.2, 139.6, 141.6], .4, FA, BA, "+v"); collar(m)
    cape(m, far)
    for m.s in (1, -1):
        arm(m, [0, 14, 30] if far else [-5, -1, 3, 8, 13, 13.1, 16, 16.1, 20, 23, 25.5, 28.5], 4 if far else 10, "arm", -5, 30, 0)
        if not far: arm(m, [12.4, 12.4001, 15.6, 15.6001], 10, "arm", -5, 30, .35, "band")
        guard(m, far)
    m.v = [(x, y, 137.5 + (z - 137.5)*.5) if z > 137.5 and abs(x) < 8.5 else (x, y, z) for x, y, z in m.v]      # a low collar: the neck shows
    m.s = 1; return m

# ---- legs, pelvis, skirt
LEG = [(3, 12.4, 3.5, 3.1), (8, 12.4, 3.5, 3.0), (14, 12.1, 3.2, 3.0), (20, 11.9, 2.8, 3.5), (27, 11.7, 2.4, 4.6), (34, 11.4, 1.8, 5.3), (41, 11.1, .8, 4.8), (46, 10.9, -.3, 4.6), (51, 10.6, -.8, 5.1), (57, 10.3, -.5, 5.8), (64, 10.0, 0, 6.7), (74, 9.4, .4, 7.7), (84, 8.7, .9, 8.2), (92, 8.2, 1.0, 8.0)]
def leg_c(z): return (smooth(LEG, z, 1), smooth(LEG, z, 2), z)
def leg_pt(deg, z, off=0): r = smooth(LEG, z, 3) + off; q = math.radians(deg); c = leg_c(z); return (c[0] + r*math.sin(q), c[1] - r*math.cos(q), z)
def w_leg(p):
    z = p[2]
    if z > 82: t = sst(94, 83, z); return {"pelvis": 1 - t, "thigh_l": t}
    if z > 40: t = sst(54.5, 44.5, z); return {"thigh_l": 1 - t, "calf_l": t}
    t = sst(12.5, 6.5, z); return {"calf_l": 1 - t, "foot_l": t}
def leg(m, zs, n, off=0, grp="leg"):
    D = np.linspace(-180, 180, n + 1); m.grid([[leg_pt(d, z, off) for d in D] for z in zs], [[uv("leg", .5 + d/360, (92 - z)/45) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]), grp)
SK = [(23, 33.5, -14.0, 30.5), (35, 31.5, -14.0, 28.0), (50, 27.8, -13.6, 22.5), (66, 23.8, -13.0, 17.2), (80, 20.2, -11.9, 14.0), (90, 17.6, -10.8, 12.1), (96, 16.3, -10.2, 11.2), (102, 13.2, -9.8, 8.5), (106, 11.6, -9.7, 6.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*s, yc - ((b - f)/2 + off)*c, z)
def w_skirt(p):
    k = .62*sst(95, 70, p[2]); l = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
def panel(m, isl, mid, h0, h1, top, corner, tip, off, nu, nv, p=1.0, back=True):
    U = np.linspace(-1, 1, nu + 1); pts = [[sk(mid + u*lerp(h0, h1, v), lerp(top, lerp(tip, corner, abs(u)**p), v), off + .5*v) for u in U] for v in np.linspace(0, 1, nv + 1)]
    m.grid(pts, [[uv(isl, .5 + u/2, v) for u in U] for v in np.linspace(0, 1, nv + 1)], w_skirt, lambda p: (0, 0, p[2]), back=DARK if back else None)
def skirt(m, nu, nv, back=True):       # one half: from the open front edge round to the slit at the back; the edge sweeps back towards the hem
    pts, uvs = [], []; hemz = lambda u: ip([(0, 24), (.1, 28), (.2, 31), (.3, 33.2), (.5, 35.8), (1, 38.3)], u)
    for v in np.linspace(0, 1, nv + 1):
        r = []
        for u in np.linspace(0, 1, nu + 1):
            z = lerp(97, hemz(u), v); e = lerp(40, 74, v**1.1); p = list(sk(lerp(e, 180, u), z, .2 + 1.3*v*math.cos(u*math.pi*5)*(nu > 4))); gap = 3.6*max(0, (64 - z)/26) if u > .999 else 0; p[0] = max(p[0], gap); r.append(tuple(p))
        pts.append(r); uvs.append([uv("skirt", u, v) for u in np.linspace(0, 1, nu + 1)])
    m.grid(pts, uvs, w_skirt, lambda p: (0, 0, p[2]), back=DARK if back else None)
def belt(m, a0, a1, z0, off):       # one strap from angle a0 to a1 at the height z0(a)
    A = np.linspace(a0, a1, 13)
    m.grid([[sk(a, z0(a) + dz, -1.2 if o else off(a)) for a in A] for dz, o in ((2.0, 1), (2.1, 0), (-2.1, 0), (-2.0, 1))], [[uv("belt", abs(a if a <= 180 else 360 - a)/180, v) for a in A] for v in (0, .05, .95, 1)], w_skirt, lambda p: (0, 0, z0(math.degrees(math.atan2(p[0], -p[1])) % 360 if a1 > 180 else math.degrees(math.atan2(p[0], -p[1])))))
def buckle(m, far):
    y = -12.1; G = lambda x, z, d: (x, y - d, 98.0 + z); O = [(0, 4.6), (2, 2.3), (3.9, 0), (2, -2.3), (0, -4.6), (-2, -2.3), (-3.9, 0), (-2, 2.3), (0, 4.6)]; I = [(x*.62, z*.62) for x, z in O]; U = lambda x, z: uv("gem", .5 + x/9.6, .5 - z/9.6); w = lambda p: {"pelvis": 1.0}
    m.grid([[G(x, z, -2) for x, z in O], [G(x*.96, z*.96, .5) for x, z in O], [G(x, z, .2) for x, z in I], [G(0, 0, 1.3)]*9], [[U(x, z) for x, z in O], [U(x*.96, z*.96) for x, z in O], [U(x, z) for x, z in I], [U(0, 0)]*9], w, (0, 0, 98), flat=True)
def pelvis(m, far=False):
    zs = [103, 97, 88] if far else [103, 100, 97, 93, 88, 83]; A = np.linspace(-180, 180, 7 if far else 19); pts = [[torso(a, z, -.05) for a in A] for z in zs] + [[(0, 1, 80)]*len(A)]*(not far)
    m.grid(pts, [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]*(not far)], lambda p: w_tor(p) if p[2] > 93 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        panel(m, "panel", 0, 45, 18, 101, 52.7, 44, 0, 2, 1, back=False)
        for m.s in (1, -1): skirt(m, 2, 2); leg(m, [88, 66, 47], 4)
        m.s = 1; return m
    pelvis(m); panel(m, "panel", 0, 29, 17, 97, 52.7, 44, .5, 6, 8)
    for m.s in (1, -1): skirt(m, 10, 7); panel(m, "short", 90, 62, 50, 102, 87.5, 79, 1.1, 8, 4, 1.2); leg(m, [92, 86, 80, 74, 68, 62, 57, 51, 46], 12)
    m.s = 1; q = lambda a: math.sin(math.radians(abs(a)))**1.2
    belt(m, -90, 90, lambda a: lerp(98.6, 102.4, q(a)), lambda a: 1.7); belt(m, -90, 90, lambda a: lerp(97.4, 92.6, q(a)), lambda a: 2.0)
    belt(m, 90, 270, lambda a: lerp(102.4, 92.6, (a - 90)/180), lambda a: 1.7); belt(m, 90, 270, lambda a: lerp(92.6, 102.4, (a - 90)/180), lambda a: 1.7 + .9*math.sin(math.radians(a - 90))); buckle(m, far); return m

# ---- gloves with hands (left space; the right hand is mirrored and closed round the staff)
G = np.array([41.98, -18.95, 97.7]); DD = nrm((-.3924, -.5409, .7439)); FF = nrm(WR - EL); FP = nrm(FF - DD*FF.dot(DD)); PS = np.cross(DD, FP); PS = PS if PS[0] < 0 else -PS       # thumb side, forward, palm side
HAND = lambda p: {"hand_l": 1.0}
def tube(m, c, r, n, isl, wf, vs=None, up=DD, cap=True):
    """c: centres; r: (half size along 'up', half size across)"""
    c = [np.array(x, float) for x in c]; A = np.linspace(0, 360, n + 1); pts, uvs = [], []; vs = vs or np.linspace(0, 1, len(c))
    for i, p in enumerate(c): t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = nrm(up - t*np.dot(up, t)); b = np.cross(t, a); b = b if b.dot(PS) > 0 else -b; pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A]); uvs.append([uv(isl, d/360, vs[i]) for d in A])
    if cap: pts.append([tuple(c[-1] + nrm(c[-1] - c[-2])*min(r[-1])*.6)]*(n + 1)); uvs.append([uv(isl, d/360, 1) for d in A])
    m.grid(pts, uvs, wf, lambda p: min(c, key=lambda q: np.linalg.norm(q - np.array(p))))
def fist(m, far):
    A = np.linspace(0, 360, 5 if far else 11); H = [-3.6, 3.6] if far else [-3.9, -3.2, -1.9, -1.6, 0, .3, 1.9, 2.2, 3.4, 3.9]; pts, uvs = [], []
    for h in H:
        k = .8 if abs(h) > 3.6 and not far else .93 if h in (-1.6, .3, 2.2) else 1; pts.append([tuple(G + DD*h + (-PS*2.75*math.cos(math.radians(a)) + FP*3.0*math.sin(math.radians(a)))*k) for a in A]); uvs.append([uv("fist", a/360, (h + 4)/8) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]; m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [WR - FF*1, WR + FF*1.6, G - FP*1.6 - PS*.4], [(2.35, 2.3), (2.7, 2.0), (3.6, 2.1)], 8, "palm", HAND, cap=False)
    tube(m, [G + DD*2.6 - FP*2.2 + PS*.8, G + DD*3.6 - FP*.2 + PS*2.6, G + DD*2.8 + FP*2.0 + PS*3.0], [(1.1, 1.1), (1.0, 1.0), (.75, .75)], 6, "finger", HAND)
def relaxed(m, far):
    k = nrm(FF*.75 + np.array([0, 0, -.6])); at = lambda f, d, s: WR + k*f + DD2*d + PS*s; DD2 = nrm(DD - k*DD.dot(k))
    tube(m, [WR, at(8 if far else 3, 0, .2)] + ([] if far else [at(7.6, -.1, .5)]), [(2.4, 2.3), (3.5, 1.7), (3.5, 1.35)][:2 if far else 3], 4 if far else 8, "palm", HAND, up=DD2)
    if far: return
    for d, L in ((2.6, .92), (.88, 1), (-.88, .95), (-2.6, .8)): tube(m, [at(6.8, d, .5), at(6.8 + 3.4*L, d, 1.0), at(6.8 + 5.8*L, d*.95, 2.6), at(6.8 + 7.4*L, d*.9, 4.4)], [(.95, .95), (.88, .85), (.8, .75), (.55, .55)], 5, "finger", HAND, up=DD2)
    tube(m, [at(1.6, 1.8, .6), at(4.0, 4.1, 1.5), at(6.6, 4.9, 2.6)], [(1.3, 1.1), (1.0, .95), (.65, .65)], 6, "finger", HAND, up=PS)
def plate(m, far):
    U = [-1, 0, 1] if far else np.linspace(-1, 1, 7); pts, uvs = [], []
    for v in ([0, 1] if far else [0, .12, .3, .55, .8, 1]):
        pts.append([arm_pt(lerp(25.8 - 5.2*(1 - abs(u))**1.1, 44.2 + 1.4*(1 - abs(u)), v), u*(78 if v > .05 else 66), lerp(1.5, .8, sst(0, .4, v)) + 1.0*sst(.75, 1, v)) for u in U]); uvs.append([uv("plate", .5 + u/2, v) for u in U])
    m.grid(pts, uvs, w_arm, lambda p: path(arm_s(p)), back=None if far else DARK)
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        arm(m, [26, 45.5] if far else [23.5, 26, 28, 28.001, 31, 35, 40, 45.5], 4 if far else 10, "fore", 23.5, 45.5, .15); plate(m, far) if not far else None
        relaxed(m, far) if m.s > 0 else fist(m, far)
    m.s = 1; return m

# ---- boots
def btop(d): return 60.2 + 4.4*max(0, 1 - abs(d)/62)
FOOT = [(8.6, 12.3, 2.2, 5.5), (7.4, 12.3, 3.3, 9), (3.5, 12.4, 3.8, 11.8), (-.8, 12.7, 3.7, 9.6), (-5, 13.2, 3.9, 7.0), (-9, 13.8, 4.3, 5.4), (-13, 14.3, 4.0, 4.4), (-16, 14.6, 2.9, 3.3), (-17.4, 14.8, 1.4, 2.2)]
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (65 - z)/53)
    for m.s in (1, -1):
        n = 4 if far else 12; D = np.linspace(-180, 180, n + 1); zs = [48.5, 34, 8] if far else [48.5, 45, 40, 34, 28, 22, 16.5, 13.4]; Z = lambda z, d: btop(d) if z == 0 else z; o = lambda z: 1.0 if z == 0 else 1.1 if z == 13.4 else .6
        rows = [[leg_pt(d, Z(z, d), o(z)) for d in D] for z in zs]; uvs = [[buv(d, Z(z, d)) for d in D] for z in zs]
        if not far: rows = [[leg_pt(d, 48.3, -.3) for d in D]] + rows + [[leg_pt(d, z, -.1) for d in D] for z in (13.2, 7)]; uvs = [uvs[0]] + uvs + [[buv(d, z) for d in D] for z in (24, 19)]
        m.grid(rows, uvs, w_leg, lambda p: leg_c(p[2]), "b")
        if not far:
            C = np.linspace(13, 347, 13); low = lambda d: 36.6 - 2.2*max(0, 1 - (min(d, 360 - d) - 13)/50); fl = [(48.7, .6, 0), (45.5, 1.7, .25), (0, 2.7, .97), (0, 2.3, 1), (42, .5, 1)]
            m.grid([[leg_pt(180 + (d - 180)*(180 - lerp(9, 30, v))/167, z or low(d), of) for d in C] for z, of, v in fl], [[uv("cuff", (180 - abs(180 - d) - 13)/167, v) for d in C] for z, of, v in fl], w_leg, lambda p: leg_c(p[2]) if p[2] > 38 else (leg_c(38)))
        F = [FOOT[i] for i in (1, 3, 6, 8)] if far else FOOT; Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; lo = 1.6 if -4.5 < y < 1 else 0; k = math.sin(min(r, math.pi/2)); return (x + s*w*(k if q not in (91, 269) else 1.0), y, max(1.7, h*max(0, math.cos(r))**.75) if q not in (91, 269) else lo)
        w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
        rows = [[fp(f, q) for q in Q] for f in F]; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.84); uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in F]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
    m.s = 1; return m
def body():
    m = Mesh(); FA = [-90, -72, -56, -42, -30, -19, -8, 0, 8, 19, 30, 42, 56, 72, 90]; shell(m, [100, 103, 106, 110, 114, 118.2, 120.3, 122.3, 124.6, 127.4, 130.3, 132.6, 134.5, 136.6, 138.2, 139.6, 141.6], 0, FA, [90, 110, 132, 156, 180], "+b"); pelvis(m)
    for m.s in (1, -1): arm(m, [-5, -1, 3, 8, 13, 18, 22, 25, 28, 31, 35, 40, 45.5], 10, "arm", -5, 45.5); leg(m, [92, 86, 80, 74, 68, 62, 57, 52, 47.5, 42, 36, 30, 23, 16, 10, 4], 12); relaxed(m, 0) if m.s > 0 else fist(m, 0)
    m.s = 1; return m
PIECES = {"armor_g1": armor, "pants_g1": pants, "gloves_g1": gloves, "boots_g1": boots}
