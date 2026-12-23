"""The Medic's Skeleton Archer, from medic archer g1.jpeg. Centimetres on the skeleton of skeleton_archer_LOD0.fbx, front is -Y, left is +X.
Every part is rigid on the bone the old model used; only the neck and the backbone blend. Mesh code from ../g0/shape.py."""
import math
import numpy as np
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def ip(rows, x, c=1): return float(np.interp(x, [r[0] for r in rows], [r[c] for r in rows]))
# texture islands: x, y, w, h in the 1024 atlas
ISL = dict(face=(8, 8, 380, 400), hback=(404, 8, 170, 400), ribf=(590, 8, 426, 310), ribb=(590, 334, 426, 290), skirt=(8, 424, 566, 170), belt=(8, 610, 566, 48), quiver=(590, 640, 180, 230), bow=(786, 640, 60, 376),
           plate=(862, 640, 154, 120), pouch=(862, 776, 70, 100), tail=(948, 776, 68, 120), bottle=(862, 912, 90, 104), vial=(968, 912, 48, 104), uarm=(8, 674, 110, 220), farm=(134, 674, 140, 220), thigh=(290, 674, 110, 220),
           shin=(416, 674, 158, 220), foot=(8, 910, 170, 106), hand=(194, 910, 110, 106), spine=(320, 910, 90, 106), pelvis=(426, 910, 148, 106), feather=(590, 886, 60, 130), shaft=(666, 886, 20, 60), string=(702, 886, 16, 130),
           knot=(666, 962, 20, 54), skin=(734, 886, 36, 60), dark=(734, 962, 36, 54))
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)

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


def on(b): return lambda p: {b: 1.0}
def tube(m, a, b, rows, n, isl, wf, front=(0, -1, 0)):
    """rows: (t along a..b, radius to the front, radius to the side[, v]). Angle 0 is the front, + the side of +X (or its nearest)."""
    a, b = np.array(a, float), np.array(b, float); t = nrm(b - a); o = np.array(front, float); o = nrm(o - t * o.dot(t)); s = np.cross(t, o); s = s if s[0] >= 0 else -s; D = np.linspace(-180, 180, n + 1); P, U = [], []
    for r in rows:
        c = a + (b - a) * r[0]; P.append([tuple(c + o*r[1]*math.cos(math.radians(d)) + s*r[2]*math.sin(math.radians(d))) for d in D]); U.append([uv(isl, .5 + d/360, r[3] if len(r) > 3 else r[0]) for d in D])
    m.grid(P, U, wf if callable(wf) else on(wf), tuple((a + b)/2) if m.s > 0 else tuple((a + b)/2))

# ---- head: z, half width, front y, back y
HT, HB = 185.0, 153.0
SKULL = [(153.4, 3.4, -10.5, -4.5), (154.4, 5.4, -12.6, -2.5), (157.6, 7.6, -13.4, 1), (161.6, 8.9, -13.2, 6.5), (165.4, 10.6, -12.9, 10), (168.8, 11.2, -12.6, 11.4), (172.2, 11.2, -12.9, 11.6)]
BAND = [(172.0, 11.9, -13.7, 12.6), (176.5, 11.8, -13.0, 12.6), (180.6, 9.6, -10.2, 9.8), (183.4, 5.6, -6.4, 5.4), (184.3, .02, -.6, -.56)]
def ell(a, z, T, off=0):
    w, f, b = (ip(T, z, c) for c in (1, 2, 3)); q = math.radians(a); yc = (f + b)/2 if abs(f - b) < 6 else -.6; c = math.cos(q); return ((w + off)*math.sin(q), yc - ((yc - f) if c > 0 else (b - yc))*c - off*c, z)
def tilt(a): return -4.0 * (abs(a)/180) ** 1.3       # the bandana sits lower on the neck
def head(m, lod):
    fr = [-90, -62, -44, -27, -10, 10, 27, 44, 62, 90] if not lod else [-90, -35, 35, 90]; bk = [90, 135, 180] if not lod else [90, 180]
    sk = [r[0] for r in SKULL] if not lod else [154, 165, 172.2]; bn = [r[0] for r in BAND] if not lod else [172, 180.6, 184.3]
    def pt(a, z):
        p = np.array(ell(a, z, SKULL)); aa = abs(a); q = math.radians(a); out = np.array([math.sin(q), -math.cos(q), 0]); k = 0
        if not lod:
            if z == 168.8 and aa == 27: k = -2.2
            if z == 168.8 and aa == 10: k = -.3
            if z == 165.4: k = {10: -.4, 27: .3, 44: .9, 62: .6}.get(aa, 0)
            if z == 161.6: k = {44: -.9, 62: -1.5}.get(aa, 0)
            if z == 172.2: k = .3 if aa < 62 else 0
        return tuple(p + out*k)
    for A, isl, f in ((fr, "face", lambda a: .5 + a/180), (bk, "hback", lambda a: (180 - a)/90), ([360 - a for a in bk], "hback", lambda a: (a - 180)/90)):
        n = lambda a: a if a <= 180 else a - 360
        m.grid([[(lambda p: (p[0], p[1], p[2] + (tilt(n(a)) if z > 172 else 0)))(pt(n(a), z)) for a in A] for z in sk], [[uv(isl, f(a), (HT - z - (tilt(n(a)) if z > 172 else 0))/(HT - HB)) for a in A] for z in sk], on("head"), (0, -1, 167), "+sk")
        k = lambda z: max(0, 1 - (z - 172)/9)
        m.grid([[(lambda p: (p[0], p[1], z + tilt(n(a))*k(z)))(ell(n(a), z, BAND)) for a in A] for z in bn], [[uv(isl, f(a), (HT - z - tilt(n(a))*k(z))/(HT - HB)) for a in A] for z in bn], on("head"), (0, -1, 170), "+bn")
    if lod: return
    K = (0, 12.6, 169.6); tube(m, (K[0], 12.6, 171.6), (K[0], 13.6, 167.4), [(0, .1, .1), (.5, 2.2, 2.3), (1, .1, .1)], 4, "knot", "head")
    for m.s in (1, -1): m.grid([[(.2, 13.6, 170), (1.6, 13.8, 168.4)], [(2.0, 16.4, 164.4), (5.4, 15.4, 164)], [(5.2, 17.2, 157.2), (6.0, 17.0, 157.8)]], [[uv("tail", u, v) for u in (0, 1)] for v in (0, .5, 1)], on("head"), (2, 0, 164), None, False, lambda u, v: uv("tail", u, v))
    m.s = 1

# ---- ribcage, one closed shape
RT, RB = 146.0, 104.0
RIB = [(105.5, 5.5, -6, 5), (108.5, 11.4, -11, 7.6), (113.5, 14.4, -13.2, 9), (120, 15.8, -14.2, 10), (127, 15.7, -13.8, 10.4), (134, 13.8, -11.6, 10), (140, 10.4, -7.6, 8.8), (144, 5.4, -3.4, 7), (146, 2.6, -.6, 5)]
def rib(a, z, off=0):
    w, f, b = (ip(RIB, z, c) for c in (1, 2, 3)); q = math.radians(a); c = math.cos(q); yc = -1.5 if z < 138 else (f + b)/2; up = max(0, 1 - (z - 105.5)/9) * 7 * math.exp(-(a/34)**2) if abs(a) < 90 else 0; return ((w + off)*math.sin(q), yc - ((yc - f) if c > 0 else (b - yc))*c - off*c, z + up)
def ribs(m, lod):
    zs = [r[0] for r in RIB] if not lod else [106, 124, 146]
    for A, isl, a0 in (([-90, -62, -36, -13, 13, 36, 62, 90] if not lod else [-90, 0, 90], "ribf", -90), ([90, 122, 154, 206, 238, 270] if not lod else [90, 180, 270], "ribb", 90)):
        n = lambda a: a if a <= 180 else a - 360
        P = [[rib(n(a), z) for a in A] for z in zs]
        if lod: P[0] = [(x, y, 95) for x, y, _ in P[0]]; P[-1] = [(x, y, 157) for x, y, _ in P[-1]]       # reaches the skirt and the head
        m.grid(P, [[uv(isl, (a - a0)/180, (RT - p[2])/(RT - RB)) for a, p in zip(A, r)] for r in P], on("spine_04"), (0, -1.5, 125), "+rib")
    if not lod:
        D = [-180, -154, -122, -90, -62, -36, -13, 13, 36, 62, 90, 122, 154, 180]; m.grid([[rib(a, 105.5) for a in D], [(0, 0, 113)]*len(D)], [[uv("dark", .5, .5)]*len(D)]*2, on("spine_04"), (0, -1, 125))

# ---- hips, belt, skirt
SK = [(50, 23, -17.5, 14.5), (64, 22, -16.5, 13.8), (79, 18.8, -14.4, 12), (90, 15.6, -12.2, 9.8), (97, 14.4, -11.2, 8.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); yc = (f + b)/2; return ((w + off)*math.sin(q), yc - ((b - f)/2 + off)*math.cos(q), z)
HEM = [51, 57, 65, 60, 67, 60, 66, 59, 64]
def hips(m, lod):
    if lod:
        D = np.linspace(-180, 180, 6); m.grid([[sk(a, 97, .8) for a in D], [sk(a, 62) for a in D]], [[uv("skirt", .5 + a/360, v) for a in D] for v in (0, .8)], on("pelvis"), (0, -1.5, 80)); return
    D = np.linspace(-180, 180, 17); hem = [HEM[round(abs(a)/22.5)] for a in D]
    m.grid([[sk(a, z if z else h, 0 if z else (.8 if i % 2 else -.5)) for i, (a, h) in enumerate(zip(D, hem))] for z in (92, 79, 0)], [[uv("skirt", .5 + a/360, (92 - (z or h))/42) for a, h in zip(D, hem)] for z in (92, 79, 0)], on("pelvis"), lambda p: (0, -1.5, p[2]), None, False, lambda u, v: uv("skin", u, v))
    D = np.linspace(-180, 180, 13); m.grid([[sk(a, z, o) for a in D] for z, o in ((96.4, -.6), (96.4, 1.1), (90.4, 1.3))], [[uv("belt", .5 + a/360, v) for a in D] for v in (0, .06, 1)], on("pelvis"), lambda p: (0, -1.5, 85))
    D = np.linspace(-180, 180, 9); c = lambda a: 2.4*abs(math.sin(math.radians(a))) ** 1.5
    m.grid([[(lambda p: (p[0], p[1], p[2] + (c(a) if i else 0)))(sk(a, z, o)) for a in D] for i, (z, o) in enumerate(((93, -.9), (98.6, -.5), (98.4, -2.2), (94, -11)))], [[uv("pelvis", .5 + a/360, v) for a in D] for v in (.0, .45, .55, 1)], on("pelvis"), (0, -1.5, 92))
    for a in (-46, -74):       # two round bottles at the right hip
        x, y, _ = sk(a, 90, 4.6); tube(m, (x, y, 97), (x, y, 82.6), [(0, .05, .05), (.02, 1.5, 1.5), (.28, 1.3, 1.3), (.56, 4.1, 4.1), (.82, 3.9, 3.9), (1, .1, .1)], 6, "bottle", "pelvis")
    p, q = np.array(sk(58, 91, .8)), np.array(sk(84, 91, .8)); o = nrm(np.cross(q - p, (0, 0, 1))); o = o if o[0] > 0 else -o; o = o*4        # pouch at the left hip
    R = lambda k, z: tuple(np.array(k) + (0, 0, z)); X = (-.0, .16, .84, 1)
    m.grid([[R(p, z), R(p + o, z*.9), R(q + o, z*.9), R(q, z)] for z in (5.2, -5.2)], [[uv("pouch", u, v) for u in X] for v in (0, 1)], on("pelvis"), tuple((p + q)/2 + (0, 0, 0)))
    for z, v in ((5.2, 0), (-5.2, 1)): m.grid([[R(p, z), R(q, z)], [R(p + o, z*.9), R(q + o, z*.9)]], [[uv("pouch", u, v + (.12 if not v else -.05)*k) for u in (.1, .9)] for k in (0, 1)], on("pelvis"), tuple((p + q)/2 + o/2))

# ---- joints
SH, EL, WR = (18.1, 2.4, 140.7), (33.3, 1.8, 118.5), (45.4, -14.9, 102.4); HIP, KN, AN = (9.5, -2.4, 91.7), (11.7, -2.5, 49.3), (13.4, .9, 8.1)
UA = [(-.13, .1, .1), (.02, 3.7, 3.7), (.24, 2.2, 2.2), (.7, 2.0, 2.0), (.94, 3.3, 3.8), (1.08, .1, .1)]
FA = [(-.06, .1, .1), (.02, 2.9, 3.0), (.26, 2.3, 2.7), (.27, 4.2, 4.5), (.9, 3.0, 3.1), (1.02, 2.0, 2.2)]
TH = [(-.02, 3.4, 3.4), (.6, 2.6, 2.7), (.86, 3.0, 3.4), (.97, 4.6, 5.0), (1.05, .2, .2)]
SN = [(-.05, .3, .3), (.06, 4.6, 4.7), (.3, 2.9, 3.5), (.55, 2.7, 3.3), (.56, 3.4, 3.9), (.9, 3.1, 3.5), (1.03, 3.3, 3.3)]
FT = [(5.6, 1.8, 3.4), (3, 3.3, 7.0), (-3, 3.3, 8.6), (-11.5, 4.5, 4.6), (-19.5, 4.9, 2.2)]
def limbs(m, lod):
    pick = lambda T, ks: [T[k] for k in ks]
    for m.s in (1, -1):
        b = lambda n: n + "_l"
        if lod:
            for a, c, r, isl, w in (((12, 0, 143), EL, 3.0, "uarm", "upperarm"), (EL, WR, 3.4, "farm", "lowerarm"), (HIP, KN, 3.6, "thigh", "thigh"), (KN, AN, 3.6, "shin", "calf")): tube(m, a, c, [(0, r, r), (1.05, r, r)], 3, isl, b(w))
            m.grid([[(13 + k*4.5, -19, .4) for k in (-1, 1)], [(13 + k*2.5, 3, 9) for k in (-1, 1)]], [[uv("foot", u, v) for v in (.1, .9)] for u in (1, .1)], on("foot_l"), (13, 3, -9)); continue
        tube(m, (2.4, -3.4, 143.4), (16.8, 1.6, 142.6), [(0, .9, 1.0, .3), (.6, 1.1, 1.0, .5), (1, 1.6, 1.8, .7)], 4, "uarm", b("clavicle"))
        tube(m, SH, EL, UA, 5, "uarm", b("upperarm")); tube(m, EL, WR, FA, 5, "farm", b("lowerarm")); tube(m, HIP, KN, TH, 5, "thigh", b("thigh")); tube(m, KN, AN, SN, 5, "shin", b("calf"))
        X = [(-1, 0), (-.8, .62), (0, 1), (.8, .62), (1, 0), (-1, 0)]; V = [.02, .25, .5, .75, .98, .98]
        P = [[(13.4 - y*.1 + x*w, y, .3 + h*z) for x, z in X] for y, w, h in FT]; m.grid(P, [[uv("foot", (5.6 - y)/26, v) for v in V] for y, _, _ in FT], on("foot_l"), lambda p: (13.4 - p[1]*.1, p[1], 2.2))
        for r, d in ((P[0], 0), (P[-1], .97)): m.grid([r[:3], [r[4], r[3], r[2]]], [[uv("foot", d, v) for v in V[:3]], [uv("foot", d, v) for v in (V[4], V[3], V[2])]], on("foot_l"), (13.4, -7, 2))
    m.s = 1

# ---- bow in the left fist. BOW is where the old model hung it on the hand; GRIP_Y moves it forward (old model: -20, the hand was on the string)
GRIP_Y = 0.0; BOW = (45.4, -19.9 + GRIP_Y, 99.4); BH = 55.0
def bow_c(t): a = abs(t); y = 17*(min(a, .9)/.9) ** 1.7 - (4.5*((a - .9)/.1) if a > .9 else 0); return np.array([BOW[0], BOW[1] + y, BOW[2] + BH*t])
def bow(m, lod):
    T = [-1, -.9, -.7, -.45, -.2, .2, .45, .7, .9, 1] if not lod else [-1, -.5, .5, 1]; rad = lambda t: ip([(0, 1.75), (.22, 1.8), (.45, 1.5), (.9, 1.0), (1, .45)], abs(t)); n = 4 if not lod else 3; P, U = [], []
    for t in T:
        d = nrm(bow_c(min(t + .02, 1)) - bow_c(max(t - .02, -1))); f = np.cross(d, (1, 0, 0)); f = f if f[1] < 0 else -f; r = rad(t); D = np.linspace(-180, 180, n + 1); P.append([tuple(bow_c(t) + f*r*math.cos(math.radians(q)) + np.array([1, 0, 0])*r*1.15*math.sin(math.radians(q))) for q in D]); U.append([uv("bow", .5 + q/360, .5 - t/2) for q in D])
    m.grid(P, U, on("hand_l"), lambda p: tuple(bow_c((p[2] - BOW[2])/BH)))
    a, b = bow_c(-.9), bow_c(.9); w = .4
    for d in ((w, 0, 0), (0, w, 0))[:2 if not lod else 1]:
        d = np.array(d); m.grid([[tuple(b - d), tuple(b + d)], [tuple(a - d), tuple(a + d)]], [[uv("string", u, v) for u in (0, 1)] for v in (0, 1)], on("hand_l"), tuple((a + b)/2 + np.array([d[1], d[0], 0])*50), None, False, lambda u, v: uv("string", u, v))
    if lod: return
    for t in (.36, -.56): c = bow_c(t) + (2.9, 0, 0); tube(m, c + (0, 0, 2), c - (0, 0, 7.5), [(0, .9, .9), (.8, 1.25, 1.25), (1, .1, .1)], 4, "vial", "hand_l")
    # left fist round the grip, right hand open
    c = np.array([45.4, -19.7, 99.4]); tube(m, c + (0, 0, 4.6), c - (0, 0, 4.6), [(0, 1.6, 1.6, .02), (.08, 3.5, 3.2), (.92, 3.6, 3.1), (1, 1.6, 1.6, .98)], 6, "hand", "hand_l")
    tube(m, (45.2, -14.0, 103), (45.4, -18.6, 100.4), [(0, 2.2, 2.3, .3), (1, 3, 2.6, .4)], 5, "spine", "hand_l", (0, 0, 1))
    m.s = -1; d = np.array(WR); e = d + (.6, -5.2, -16.5); tube(m, d, e, [(-.02, 1.9, 1.8, .0), (.3, 3.9, 1.7, .3), (.55, 3.8, 1.5, .55), (.98, 2.4, 1.1, .98), (1, .1, .1, 1)], 6, "hand", "hand_l")
    tube(m, d + (-.6, -3.4, -3.4), d + (-2.4, -7.4, -9.4), [(0, 1.3, 1.2, .5), (1, .5, .5, .95)], 4, "spine", "hand_l"); m.s = 1

def back(m, lod):       # quiver with arrows, shoulder plate on the right
    a, b = np.array([5.5, 14.6, 108]), np.array([-9.5, 15.4, 146]); t = nrm(b - a)
    if lod: tube(m, b, a, [(0, 5.8, 6), (1, 4.4, 4.6)], 4, "quiver", "spine_04", (0, 1, 0)); return
    tube(m, b, a, [(.10, .1, .1, 0), (.0, 5.2, 5.4, .0), (0, 5.9, 6.2, .02), (.16, 5.9, 6.2), (.17, 5.2, 5.5), (.88, 4.5, 4.8), (1, 4.6, 4.9), (1.02, .1, .1, 1)], 6, "quiver", "spine_04", (0, 1, 0))
    s = nrm(np.cross(t, (0, 1, 0))); f = np.cross(t, s)
    for x, y, L, tw in ((-3.1, .8, 17, .5), (.2, -1.6, 21, 1.1), (3.1, 1.0, 18.5, .1)):
        p = b + s*x + f*y - t*3; q = b + s*x*1.5 + f*y*1.4 + t*L; d = nrm(q - p); tube(m, q, p, [(0, .5, .5), (1, .5, .5)], 3, "shaft", "spine_04", (0, 1, 0))
        for k in (0,):
            g = math.radians(k) + tw; h = nrm(np.cross(d, s)); w = nrm(np.cross(d, h))*math.cos(g) + h*math.sin(g); w = w*3.1; e = q - d*1.4; z = d*9.5
            m.grid([[tuple(e - w + d*.9), tuple(e - d*1.2), tuple(e + w + d*.9)], [tuple(e - z - w*.75 + d*2), tuple(e - z), tuple(e - z + w*.75 + d*2)]], [[uv("feather", u, v) for u in (0, .5, 1)] for v in (0, 1)], on("spine_04"), tuple(e + np.cross(w, d)*9), None, False, lambda u, v: uv("feather", u, v))
    m.s = -1; W = lambda p: {"upperarm_l": .5, "clavicle_l": .5}; C = np.array(SH) + (-1.4, 0, -1)
    for R, (p0, p1), n, v0, ex in ((8.2, (28, -24), 2, .0, -.3), (9.0, (118, 22), 4, 0, 0)):
        PH = np.linspace(p0, p1, n); TT = [-62, -30, 0, 30, 62]; P = []
        for i, ph in enumerate(PH):
            ph = math.radians(ph); k = i/(n - 1); P.append([tuple(C + np.array([R*math.cos(math.radians(q))**.6*math.cos(ph)*1.05, 10*math.sin(math.radians(q)), R*math.cos(math.radians(q))**.6*math.sin(ph) + (-1.8*k*(1 - abs(q)/62) if i == n - 1 else 0) - 7*(abs(q)/62)**2])) for q in TT])
        m.grid(P, [[uv("plate", .5 + q/124, i/(n - 1)) for q in TT] for i in range(n)], W, tuple(C), None, False, lambda u, v: uv("dark", u, v))
    m.s = 1

def spine(m, lod):
    if lod: return
    tube(m, (0, 1.2, 114), (0, .4, 94), [(0, 2.6, 2.6), (.33, 2.6, 2.7), (.36, 3.1, 3.5), (.66, 2.7, 2.8), (.7, 3.2, 3.6), (1, 3, 3)], 6, "spine", lambda p: {"pelvis": min(1, max(0, (106 - p[2])/8)), "spine_02": 1 - min(1, max(0, (106 - p[2])/8))})
    w = lambda p: (lambda k: {"spine_05": 1 - k, "head": k})(min(1, max(0, (p[2] - 147)/9))); tube(m, (0, 1.6, 160), (0, 2.6, 141), [(0, 2.8, 2.8), (.4, 2.7, 2.7), (.7, 2.9, 2.9), (1, 3.4, 3.6)], 6, "spine", w)

def archer(lod):
    m = Mesh()
    for f in (head, ribs, hips, limbs, bow, back, spine): f(m, lod); m.s = 1
    return m
PIECES = {"skeleton_archer": archer}
