"""Shogun armor set of the Mage, grade 5 (Hinokawa), "The Gate Spirit".
Body, seams, skirt cone, cape guide surface, hand and band fit from ../g4/shape.py.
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
    tfront=(300, 320), tback=(190, 210), lapel=(60, 280), lapelu=(56, 150), arm=(80, 100), cap=(170, 80),
    cape=(500, 200), capein=(110, 60), wing=(64, 130), neckp=(44, 120), body=(80, 80), pad=(120, 100), gcord=(220, 20),
    skirt=(330, 330), over=(300, 180), panel=(130, 270), under=(110, 110), belt=(330, 110), pelvis=(24, 24), leg=(110, 160),
    bow=(170, 120), bowin=(60, 60), knot=(70, 50), tail=(100, 190), rope=(28, 110),
    fore=(130, 170), fist=(150, 70), palm=(40, 30), finger=(44, 40), bell=(70, 64),
    boot=(150, 130), bcuff=(170, 110), foot=(210, 120), bloss=(76, 76),
    band=(300, 28), chev=(50, 30), post=(80, 150), btop=(240, 70), bred=(240, 60), blow=(240, 56), lantern=(100, 84), hcord=(28, 170), dark=(16, 16),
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

def loft(m, secs, isl, wf, vs=None, flat=True, cap=(1, 1), dy=0):
    """Closed tube through the point rings in secs, each cap a fan to the middle of its ring."""
    secs = [[np.array(p, float) for p in s] for s in secs]; n = len(secs[0]); cen = [sum(s)/n for s in secs]
    d = [0] + list(np.cumsum([np.linalg.norm(b - a) for a, b in zip(cen, cen[1:])])); vs = vs or [x/d[-1] for x in d]
    P = [[tuple(p) for p in s + s[:1]] for s in secs]; U = [[uv(isl, i/n, v) for i in range(n + 1)] for v in vs]
    if cap[0]: P = [[tuple(cen[0])]*(n + 1)] + P; U = [U[0]] + U
    if cap[1]: P.append([tuple(cen[-1])]*(n + 1)); U.append(U[-1])
    def ref(p):
        p = np.array(p); q = [a + (b - a)*min(max((p - a).dot(b - a)/max((b - a).dot(b - a), 1e-6), 0), 1) for a, b in zip(cen, cen[1:])]; return min(q, key=lambda x: np.linalg.norm(x - p))
    m.grid(P, U, wf, ref, flat=flat)
def box(c, a, b): c, a, b = (np.array(x, float) for x in (c, a, b)); return [c + a + b, c - a + b, c - a - b, c + a - b]
def dia(c, a, b): c, a, b = (np.array(x, float) for x in (c, a, b)); return [c + a, c + b, c - a, c - b]

# ---- paper cape: guide surface of the g4 cape, column by column from the middle of the back over the shoulder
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
def cape_pt(us, v, o):
    u = abs(us); p = np.array(cpt(u, v)); n = nrm(p - (p[0]*.6, 1.5, p[2] - 4))
    if u == 0: p[0] = 0; n[0] = 0
    p = p + n*o; return (p[0]*(1 if us >= 0 else -1), p[1], p[2])
def cape_w(us, v, z):
    w = cw(abs(us), v, z)
    return w if us >= 0 else {(k[:-2] + "_r" if k.endswith("_l") else k): x for k, x in w.items()}
UM, NC = .56, 9
def cv0(u): return lerp(.34, .29, abs(u)/UM)
def cape(m, far):
    W, R, U = {}, [], []
    for t in ((0, 1) if far else (0, .3, .62, 1)):
        r, q = [], []
        for i in range(7 if far else NC):
            for e in ((0,) if far else (0, 1)):        # left edge high, right edge low: folded steps in one cloth
                x = i + (0 if far and i == 0 else e if e == 0 else .97) + (.03 if not far and e == 0 and i else 0)
                if e and i == NC - 1: x = NC
                if far: x = i*NC/6
                us = lerp(-UM, UM, x/NC); a = cv0(us); h = lerp(.90, .97, (abs(us)/UM)**1.3) + (.03 if i % 2 == 0 else -.045) + (.012 if e else -.012)*(not far)
                v = lerp(a, h, t); p = cape_pt(us, v, .5 + (0 if far else (.25 if e else .35 + .75*t))); W[p] = cape_w(us, v, p[2]); r.append(p); q.append(uv("cape", x/NC, t))
        R.append(r); U.append(q)
    m.grid(R, U, lambda p: W[p], lambda p: (p[0]*.6, 1.5, p[2] - 4), back=lambda u, v: uv("capein", u, v))
    if far: return
    S_ = []; V_ = {}
    for i in range(13):
        us = lerp(-UM - .03, UM + .03, i/12); v = cv0(us) - .01; c = np.array(cape_pt(us, v, 1.0)); n = nrm(c - (c[0]*.6, 1.5, c[2] - 4)); d = np.array((0, 0, 1.)); d = nrm(d - n*d.dot(n)); r = dia(c, n*.6, d*.6); S_.append(r)
        for p in r: V_[tuple(p)] = cape_w(us, v, c[2])
        V_[tuple(sum(r)/4)] = cape_w(us, v, c[2])
    loft(m, S_, "gcord", lambda p: V_.get(tuple(p)) or V_[min(V_, key=lambda k: np.linalg.norm(np.array(k) - p))], flat=False)

# ---- crossed lapels: strips lying on the chest, inner and outer edge as angle and height
def tn(a, z, o):
    p, q, r = (np.array(torso(*k, .45)) for k in ((a, z), (a + 1, z), (a, z + .4))); return tuple(p + nrm(np.cross(q - p, r - p))*o)
LI = [(180, 140.4), (120, 140.3), (75, 139.4), (50, 137.6), (28, 133), (10, 127.6), (-10, 121), (-32, 113.5), (-53, 108.0)]
LO = [(180, 138.2), (115, 137.8), (85, 136.4), (60, 134.4), (42, 129), (24, 122.5), (5, 115.5), (-14, 109), (-34, 102.6)]
def lapels(m):
    for isl, s, I, O, o in (("lapelu", -1, LI[:6] + [(-6, 122.5)], LO[:6] + [(14, 118.5)], (1.0, 1.4, .6)), ("lapel", 1, LI, LO, (1.5, 2.1, .9))):
        J = lambda Q: [Q[0]] + [q for a, b in zip(Q, Q[1:]) for q in (((a[0] + b[0])/2, (a[1] + b[1])/2), b)]; I, O = J(I), J(O)
        n = len(I) - 1; P = [[tn(s*lerp(a, c, t), lerp(b, d, t), k*(1 if d > 108 or s < 0 else .45)) for t, k in zip((0, .45, 1), o)] for (a, b), (c, d) in zip(I, O)]
        m.grid(P, [[uv(isl, t, i/n) for t in (0, .45, 1)] for i in range(n + 1)], w_tor, lambda p: (0, 0, p[2] - 3))

# ---- the paper crane on her left shoulder
CRW = lambda p: {"clavicle_l": .6, "upperarm_l": .4}
def crane(m, far):
    c = np.array((23.2, -.4, 136.8)); K = 1.25; X, Y, Z = np.eye(3)*K; u = nrm((-.45, 0, 1))*K; r = nrm((1, 0, .45))*K
    if not far:
        S_ = [-3.5, 3.5, 8.8]; D = [-84, -44, 0, 44, 84]
        m.grid([[arm_pt(s + (0 if s < 8 else 2.6*(1 - abs(d)/84) - 1.0), d, 2.1 - .8*abs(d)/84 + (.5 if s > 8 else 0)) for d in D] for s in S_], [[uv("pad", .5 + d/168, v) for d in D] for v in (0, .55, 1)], CRW, lambda p: path(arm_s(p)), flat=True, back=lambda u, v: uv("pad", .3 + .4*u, .3 + .2*v))
        loft(m, [dia(c + Y*y + Z*dz, r*a, u*b) for y, a, b, dz in ((-4.2, 2.2, 1.0, 0), (0, 5.2, 3.0, 0), (4.2, 2.2, 1.0, 0))], "body", CRW)
    for s in (-1, 1):        # wings to the front and the back
        W = [(1.0, 4.2, 1.7, .4), (6.4, 3.3, 1.1, 2.6), (12.6, .7, .55, 3.4)]
        if far: W = [W[0], W[2]]
        loft(m, [dia(c + Y*s*y + Z*dz + X*.05*y, r*a, u*b) for y, a, b, dz in W], "wing", CRW, cap=(0, not far))
    N = [((2.6, 0, .4), 1.5, 1.7), ((6.6, -.6, 7.4), .85, 1.0), ((7.6, -.7, 8.6), .8, .9), ((10.4, -.9, 6.4), .3, .35)]; N = [(np.array(p)*K, a, b) for p, a, b in N]; d = nrm((1, 0, -.55))*K
    loft(m, [dia(c + p, d*a, Y*b) for p, a, b in (N if not far else [N[0], N[2]])], "neckp", CRW, vs=None if not far else [0, .8], cap=(0, not far))
    T = [((-2.0, 0, 1.0), 1.7, 1.7), ((-2.3, -.4, 8.2), .5, .5)]; T = [(np.array(p)*K, a, b) for p, a, b in T]
    loft(m, [dia(c + p, X*a, Y*b) for p, a, b in T], "neckp", CRW, vs=[0, .55], cap=(0, not far))

def armor(lod):
    m = Mesh(); far = lod == 2; wool = lambda z: .45*(1 - sst(136.5, 138.5, z))
    if far: zs, FA, BA = [100, 121, 133, 141.6], [-90, -30, 30, 90], [90, 180, 270]
    else: zs, FA, BA = [99, 105, 110, 114.5, 118.5, 122.5, 126.5, 130.5, 134, 136.8, 139.2, 141.6], [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90], [90, 118, 150, 180, 210, 242, 270]
    m.grid([[torso(a, z, wool(z)) for a in FA] for z in zs], [[tuv(a, z) for a in FA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
    m.grid([[torso(a, z, wool(z)) for a in BA] for z in zs], [[buv_t(a, z) for a in BA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
    cape(m, far)
    if not far: lapels(m)
    crane(m, far)
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 4 if far else 9); R = [(8, .1), (28.5, 0)] if far else [(-5, .1), (0, .1), (8, .1), (16, .1), (24.5, 0), (28.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s + 5)/35) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p)), "arm")
        k = lambda d: max(0, math.cos(math.radians(d)))        # cap sleeve: flares on the outer side only, slim in the armpit
        D = np.linspace(-180, 180, 4 if far else 11); R = [(-4, .6, 0), (9.5, 1.6, 1)] if far else [(-5.5, .55, 0), (1, .8, .45), (7.4, 1.0, .97), (7.0, .3, 1)]
        m.grid([[arm_pt(s + (2.2*k(d) if s > 5 else 0), d, .25 + (o - .25)*(.45 + .55*k(d)) + (.7*k(d) if s > 5 and o > .5 else 0)) for d in D] for s, o, v in R], [[uv("cap", .5 + d/360, v) for d in D] for s, o, v in R], w_arm, lambda p: path(arm_s(p)), "cap")
    m.s = 1; return m

# ---- legs, skirt, sash, bow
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

SK = [(16, 30.5, -15.0, 22.0), (35, 27.0, -14.4, 19.4), (50, 24.2, -13.8, 17.0), (66, 21.4, -13.0, 14.8),
      (80, 19.2, -11.9, 13.2), (90, 17.4, -10.8, 12.1), (96, 16.3, -10.2, 11.2), (102, 13.2, -9.8, 8.5), (106, 11.6, -9.7, 6.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*s, yc - ((b - f)/2 + off)*c, z)
def w_skirt(p):
    k = .62*sst(95, 70, p[2]); l = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
PEL = lambda p: {"pelvis": 1.0}
def sheet(m, isl, R, f, back=None):
    m.grid([[sk(*q) for q in r] for r in R], [[uv(isl, *f(i/(len(r) - 1), q)) for i, q in enumerate(r)] for r in R],
           w_skirt, lambda p: (0, 0, p[2]), back=(lambda u, v: uv(back, u, v)) if back else None)

def skirt(m, far):        # long layer, folded like a fan: open in front, a short slit at the back
    N = 3 if far else 12; R = []
    for v in ([0, 1] if far else [0, .42, .76, 1]):
        r = []
        for i in range(N + 1):
            u = i/N; h = ip([(0, 15.5), (.3, 21.5), (.7, 21), (1, 16.5)], u) + (0 if far else (1.5 if i % 2 else -.6)*(0 < i < N)); w = 0 if far else (1.5 if i % 2 else -.5)*min(v*1.4, 1)
            r.append((lerp(lerp(36, 62, v), lerp(180, 175.5, max(0, v - .42)/.58), u), lerp(97, h, v), .3 + w))
        R.append((v, r))
    sheet(m, "skirt", [r for v, r in R], lambda u, q, R=R: (u, next(v for v, r in R if q in r)), None if far else "under")
OA = [14, 34, 52, 70, 86, 104, 124, 146, 170]; OZ = [90, 80, 71.5, 65.5, 62, 65, 71, 77.5, 83]        # hip layer, lowest at her side
def over(m, far):
    K = [0, 4, 8] if far else range(9); R = []
    for v in ([0, 1] if far else [0, .5, .94, 1]):
        z = lambda i: lerp(97.5, OZ[i], v) if v < 1 or far else OZ[i] + .3; o = lambda i: 1.5 + 2.1*min(1, max(0, 94 - z(i))/14)*(v < 1 or far) + .5*(v == 1 and not far)
        R.append((v, [(lerp(lerp(6, 176, i/8), OA[i], v), z(i), o(i)) for i in K]))
    sheet(m, "over", [r for v, r in R], lambda u, q, R=R: (u, next(v for v, r in R if q in r)), None if far else "under")
def sky(x, z, o):        # front of the skirt cone at x
    w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); return (f + b)/2 - ((b - f)/2 + o)*math.sqrt(max(0, 1 - (x/(w + o))**2))
def ring(m, isl, rows, A, wf):
    m.grid([[sk(a, z, o) for a in A] for z, o, v in rows], [[uv(isl, (abs(a) if a <= 180 else 360 - a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, rows[0][0] - 2))
def w_sash(p): return w_tor(p) if p[2] > 93 else PEL(p)
def bow(m, far):
    def rg(x, y, z, hd, hh, n=8): return [(x*(1 + .012*hh*math.sin(q)), y + hd*math.copysign(abs(math.cos(q))**.85, math.cos(q)), z + hh*math.copysign(abs(math.sin(q))**.8, math.sin(q))) for q in (2*math.pi*(i + .5)/n for i in range(n))]
    for m.s in (1, -1):
        T = [(98, 173, 4.5, 0, 0), (85, 166, 8, 0, 0), (72, 158, 10.5, 0, 0), (59, 151, 12.5, 4.5, -3.5)]        # tails: height, angle, half width, outer and inner end
        if far:
            loft(m, [[(1.5, 15.5, 102), (1.5, 17.5, 99.5), (1.5, 15.5, 97)], [(18.5, 12.5, 106.5), (18.5, 17.5, 98), (18.5, 11, 90)]], "bow", PEL, cap=(0, 0)); m.grid([[(18.4, 12.5, 106.5)]*2, [(18.4, 11, 90), (18.4, 17.5, 98)]], [[uv("bowin", .5, 0)]*2, [uv("bowin", 0, 1), uv("bowin", 1, 1)]], PEL, (0, 14, 98))
            m.grid([[sk(a - w, z + p, 5), sk(a + w, z + q, 5)] for z, a, w, p, q in (T[0], T[3])], [[uv("tail", 0, v), uv("tail", .5, v)] for v in (0, 1)], w_skirt, lambda p: (0, 0, p[2])); continue
        L = [(1.4, 15.6, 99.6, 2.0, 2.4), (6, 16.2, 99.6, 4.0, 4.4), (12.5, 15.8, 98.8, 5.8, 8.2), (19.6, 13.4, 97.6, 5.2, 10.2)]
        loft(m, [rg(*q) for q in L], "bow", PEL, flat=False, cap=(0, 0))
        E_ = rg(*L[-1]); I = [(x - .9, 13.5 + (y - 13.4)*.72, 97.6 + (z - 97.6)*.8) for x, y, z in E_]; mid = (12.5, 14.6, 99); n = len(E_)
        m.grid([E_ + E_[:1], I + I[:1], [mid]*(n + 1)], [[uv("bowin", .5 + .5*f*math.cos(2*math.pi*(i + .5)/n), .5 - .5*f*math.sin(2*math.pi*(i + .5)/n)) for i in range(n + 1)] for f in (1, .76, 0)], PEL, (5, 14, 98.4))
        loft(m, [[sk(a - w, z + p, 4.3), sk(a, z + (p + q)/2, 5.6), sk(a + w, z + q, 4.3), sk(a, z + (p + q)/2, 3.9)] for z, a, w, p, q in T], "tail", w_skirt)
    m.s = 1
    if not far: loft(m, [rg(*q, n=6) for q in ((-3.0, 16.4, 99.7, 2.0, 2.6), (-1.7, 17.0, 99.7, 3.4, 3.7), (1.7, 17.0, 99.7, 3.4, 3.7), (3.0, 16.4, 99.7, 2.0, 2.6))], "knot", PEL, flat=False)
PF = [35, 37, 39, 41, 43, 45, 47]        # slanted end of the front strip
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        sheet(m, "panel", [[(a, 98, .8) for a in (-24, 24)], [(-15, 35, 1.2), (15, 47, 1.2)]], lambda u, q: (u, (98 - q[1])/63), None)
        ring(m, "belt", [(107.8, .6, .1), (93.5, 3.6, 1)], [-150, -90, -30, 30, 90, 150, 210], w_sash)
        for m.s in (1, -1): skirt(m, True); over(m, True); leg(m, [88, 45], 3)
        m.s = 1; bow(m, True); m.s = 1; return m
    A = np.linspace(-180, 180, 13); zs = [103, 97, 90, 83]
    m.grid([[torso(a, z, -.05) for a in A] for z in zs] + [[(0, 1, 80)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 93 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    n = len(PF) - 1; sheet(m, "panel", [[((2*i/n - 1)*lerp(25, 15.5, v), PF[i] if v == 1 else lerp(97, lerp(PF[i], 54, .6), v/.67*.8), .6 + .8*v + (.35 if i % 2 else -.15)*v) for i in range(n + 1)] for v in (0, .33, .67, 1)], lambda u, q: (u, (98 - q[1])/63), "under")
    for m.s in (1, -1): skirt(m, False); over(m, False); leg(m, [92, 84, 75, 66, 58, 52, 45], 9)
    m.s = 1; A = np.linspace(-180, 180, 21)
    ring(m, "belt", [(106.6, -1.3, 0), (107.8, .2, .06), (104.4, 1.0, .30), (100.6, 1.9, .55), (96.6, 2.5, .82), (93.4, 2.6, 1)], A, w_sash)
    # red cord: knot, two loops, two short hanging ends with a gold bead and a tassel
    F = lambda x, z, o=4.0: np.array((x, sky(x, z, o), z)); k = F(3.6, 100.4, 2.6); X, Y, Z = np.eye(3)
    loft(m, [dia(k + X*x, Y*h, Z*h) for x, h in ((-1.3, .8), (0, 1.3), (1.3, .8))], "rope", w_sash, vs=[.02, .1, .18])
    for e in (-1, 1):
        loft(m, [dia(k + (0, .2, -.3), X*.5, Y*.5), dia(F(3.6 + e*3.0, 97.4, 3.6), nrm((1, 0, e*.9))*1.25, Y*.6), dia(F(3.6 + e*1.6, 94.4, 3.9), nrm((1, 0, e*.4))*.5, Y*.5)], "rope", w_sash, vs=[.02, .25, .45], cap=(0, 1))
        x = 3.6 + e*1.3; q = [(99.6, .5, 3.4, 0), (92, .5, 4.6, .3), (85.6 + e, .5, 4.6, .55), (84.4 + e, 1.05, 4.7, .6), (83.2 + e, .65, 4.6, .67), (77.4 + e, 1.2, 4.6, 1)]
        loft(m, [dia(F(x + e*.5*i/5, z, o), X*r, Y*r) for i, (z, r, o, v) in enumerate(q)], "rope", w_skirt, vs=[v for *_, v in q], cap=(0, 1))
    bow(m, False); m.s = 1; return m

# ---- gloves: black silk, crossed red cords, gold bell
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
        rows = [(25.3, 1.2), (45.5, .8)] if far else [(26.6, .1), (25.6, .95), (28.5, .6), (33, .55), (38, .5), (41.6, .5), (42.6, .85), (44.6, .85), (45.5, .3)]
        n = 3 if far else 9; D = np.linspace(-180, 180, n + 1)
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in rows], [[uv("fore", .5 + d/360, (s - F0)/(F1 - F0)) for d in D] for s, o in rows], w_arm, lambda p: path(arm_s(p)), "arm")
        if not far:
            t, o, b = frame(43); n_ = o*math.cos(.2) - b*math.sin(.2); c = np.array(arm_pt(43.4, -11, 1.9)); s = np.cross(t, n_)
            loft(m, [[c + t*h + (n_*math.cos(q) + s*math.sin(q))*r for q in np.linspace(0, 2*math.pi, 9)[:-1]] for h, r in ((-1.35, .75), (-.55, 1.5), (.55, 1.5), (1.35, .75))], "bell", LOW, vs=[.08, .32, .68, .92], flat=False)
        fist(m, far)
    m.s = 1; return m

# ---- boots: one closed leg in dark leggings, black ankle boot over it, red lacquer sole, gold blossom
BZ0, BZ1 = 46.0, 5.0
FOOT = [(8.6, 12.3, 2.9, 5.5), (7.4, 12.3, 3.6, 9), (3.5, 12.4, 3.9, 11.8), (-.8, 12.7, 3.8, 9.6), (-5, 13.2, 3.9, 7.2), (-9, 13.8, 4.1, 5.8), (-13, 14.3, 3.9, 5.0), (-16, 14.6, 3.1, 4.4), (-17.8, 14.8, 1.7, 3.2)]
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1))
    def w(p):        # the top of the foot moves with the shin inside it
        t = sst(12.5, 6.5, p[2]); b = sst(-6.5, -11.5, p[1])*.9; return {"calf_l": (1 - t)*(p[1] > -4), "foot_l": (t if p[1] > -4 else 1)*(1 - b), "ball_l": b}
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 10); R = [(46, .5), (4, .5)] if far else [(46, .45), (38, .5), (30, .5), (21, .45), (13, .3), (5, .2)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[buv(d, z) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "b")
        D = np.linspace(-180, 180, 5 if far else 11); vee = lambda d, v: 3.0*max(0, 1 - abs(d)/40)*(v < .2)
        C_ = [(21.5, 1.9, 0), (7, 1.2, 1)] if far else [(20.4, .4, 0), (21.6, 1.7, .03), (15.8, 1.1, .42), (14.8, 1.75, .5), (13.4, 1.75, .6), (12.4, 1.1, .68), (6.5, 1.0, 1)]
        m.grid([[leg_pt(d, z - vee(d, v), o) for d in D] for z, o, v in C_], [[uv("bcuff", abs(d)/180, v) for d in D] for z, o, v in C_], w_leg, lambda p: leg_c(p[2]), "c")
        F = [FOOT[i] for i in (1, 3, 7)] if far else FOOT
        Q = [0, 90, 270, 360] if far else [0, 38, 72, 90, 90.5, 91, 269, 269.5, 270, 288, 322, 360]
        LIP = {90.5: (.5, .8), 269.5: (.5, .8), 91: (.5, 1), 269: (.5, 1)}
        def fp(f, q):
            y, x, fw, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; lo = 1.3 if -4.5 < y < 1 and not far else 0; k = math.sin(min(r, math.pi/2)) if q not in LIP else 1
            return (x + s*(fw + LIP.get(q, (0,))[0])*k, y, lo if q in (91, 269) or (far and q in (90, 270)) else 2.4 if q in LIP or q in (90, 270) else max(2.4, h*max(0, math.cos(r))**.75))
        fv = lambda q: 1 if far and q in (90, 270) else LIP[q][1] if q in LIP else min(q, 360 - q)/90*.76; rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (8.6 - f[0])/26.4, fv(q)) for q in Q] for f in F]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.0))
        if far: continue
        c = np.array(leg_pt(84, 14.2, 1.9)); n = nrm((1, -.12, 0)); a = np.array((.12, 1, 0)); Z = np.array((0, 0, 1.)); B = lambda r, k, h: tuple(c + n*h + (a*math.sin(math.radians(36*k)) + Z*math.cos(math.radians(36*k)))*r*(1 if k % 2 == 0 else .58))
        m.grid([[B(3.1, k, -.7) for k in range(11)], [B(3.1, k, .5) for k in range(11)], [tuple(c + n*1.1)]*11], [[uv("bloss", .5 + .48*f*math.sin(math.radians(36*k))*(1 if k % 2 == 0 else .58), .5 - .48*f*math.cos(math.radians(36*k))*(1 if k % 2 == 0 else .58)) for k in range(11)] for f in (1, 1, 0)], w_leg, tuple(c - n*2), flat=True)
    m.s = 1; return m

# ---- crown: gold band on the hair of ../head (fit measured there), the red gate stands on it and on the hair

HEAD = lambda p: {"head": 1.0}
CIR = [(0, 13.15), (12, 13.2), (28, 13.6), (45, 13.1), (63, 12.2), (81, 11.7), (105, 11.85), (135, 12.2), (180, 12.25)]
def cir(a, z, o=0): r = ip(CIR, abs(a)) + o; q = math.radians(a); return (r*math.sin(q), 1.95 - r*math.cos(q), z)
EDGE = [(0, 159.2, 161.2), (14, 160.4, 162.2), (28, 160.6, 162.5), (45, 160.5, 162.3), (63, 160.4, 162.2), (81, 160.2, 162.0), (105, 160.0, 161.9), (135, 159.6, 161.4), (180, 158.4, 160.3)]        # angle, lower and upper edge
def helm(lod):
    m = Mesh(); far = lod == 2; T = [EDGE[i] for i in (0, 4, 8)] if far else EDGE; X, Y, Z = np.eye(3); g = 1.2 if far else 0
    A = [-r[0] for r in T[:0:-1]] + [r[0] for r in T]; lo, hi = (lambda a: ip(EDGE, abs(a), 1)), (lambda a: ip(EDGE, abs(a), 2))
    m.grid([[cir(a, hi(a), .3 + g) for a in A], [cir(a, lo(a), .3 + g) for a in A]], [[uv("band", abs(a)/180, v) for a in A] for v in (.03, .97)], HEAD, lambda p: (0, 1.95, p[2]), back=None if far else DARK)
    zz = lambda x: 185.6 + 2.5*(abs(x)/12.5)**2.2; py = .8; LY = -5.4
    if far:
        tr = lambda c, a, b: [np.array(c) + a, np.array(c) - a*.5 + b, np.array(c) - a*.5 - b]
        for m.s in (1, -1): loft(m, [tr((x, py, z), X*1.7, Y*1.5) for x, z in ((11, 161), (9.4, 186.5))], "post", HEAD, cap=(0, 0))
        m.s = 1
        loft(m, [[(x, py - 1.5, 180), (x, py, 178.4), (x, py + 1.5, 180)] for x in (-12, 12)], "blow", HEAD, cap=(0, 0))
        loft(m, [[(x, py - 2.4, zz(x) + 2.6), (x*.95, py, zz(x) - 1.2), (x, py + 2.4, zz(x) + 2.6)] for x in (-12.6, 0, 12.6)], "btop", HEAD, cap=(0, 0))
        loft(m, [dia((0, LY + 1.4, 176), X*4.6, Y*4.6), [(0, LY + 2.6, 180.6)]*4], "lantern", HEAD, vs=[.5, .8], cap=(0, 0)); loft(m, [dia((0, LY + 1.4, 176), X*4.6, Y*4.6), [(0, LY + 1.4, 171.6)]*4], "lantern", HEAD, vs=[.5, .8], cap=(0, 0)); return m
    y = -11.75; m.grid([[(-3.4, y + .9, 164.0), (0, y, 160.9), (3.4, y + .9, 164.0)], [(-2.6, y + .2, 162.2), (0, y - .7, 159.7), (2.6, y + .2, 162.2)], [(-1.7, y + .5, 160.9), (0, y, 158.4), (1.7, y + .5, 160.9)]], [[uv("chev", u, v) for u in (0, .5, 1)] for v in (0, .5, 1)], HEAD, (0, 0, 161), flat=True)
    for m.s in (1, -1):
        loft(m, [box((x, py, z), X*h, Y*h) for x, z, h in ((11.0, 160.0, 1.75), (10.15, 168.2, 1.55), (10.1, 168.3, 1.2), (9.2, 186.5, 1.1))], "post", HEAD, vs=[0, .3, .31, 1], cap=(0, 0))
        q = [((11.7, 2.3, 179.6), .65, 0), ((12.9, 3.8, 162), .65, .5), ((13.5, 3.7, 154.8), .65, .7), ((13.7, 3.7, 153.4), 1.15, .75), ((13.8, 3.7, 151.8), .8, .8), ((14.3, 3.7, 145.6), 1.35, 1)]
        loft(m, [dia(c, X*r, Y*r) for c, r, v in q], "hcord", HEAD, vs=[v for *_, v in q], flat=False, cap=(0, 1))
    m.s = 1
    loft(m, [box((x, py, 179.8), Y*1.35, Z*1.2) for x in (-12.4, 12.4)], "blow", HEAD)
    loft(m, [box((0, py, z), X*1.1, Y*1.0) for z in (180.6, 185.6)], "post", HEAD, vs=[.5, .8], cap=(0, 0))
    loft(m, [box((x, py, zz(x)), Y*1.6, Z*1.0 + X*.05*x) for x in (-11.4, -6, 0, 6, 11.4)], "bred", HEAD)
    loft(m, [box((x, py, zz(x) + 2.0), Y*2.15, Z*1.1 + X*.035*x) for x in (-12.6, -6.5, 0, 6.5, 12.6)], "btop", HEAD)
    loft(m, [box((0, y, 180.45), X*.7, Z*.65) for y in (-.3, -6.3)], "blow", HEAD, vs=[.3, .5], cap=(0, 1))
    loft(m, [[(r*math.sin(a), LY - r*math.cos(a), 176.0 + z) for a in np.linspace(0, 2*math.pi, 8)[:-1]] for z, r in ((4.25, 1.3), (3.2, 3.3), (1.25, 4.45), (-1.25, 4.45), (-3.2, 3.3), (-4.2, 1.3))], "lantern", HEAD, vs=[.08, .22, .4, .6, .8, .95], flat=False, cap=(0, 0))
    return m

PIECES = {"helm_g5": helm, "armor_g5": armor, "pants_g5": pants, "gloves_g5": gloves, "boots_g5": boots}
