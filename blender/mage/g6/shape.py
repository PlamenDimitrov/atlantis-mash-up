"""Deep Water armor set of the Mage, grade 6 (Port Mercy), "The Tide Caller".
Body, seams, skirt cone, cape guide surface, hand and band fit from ../g5/shape.py.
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
    tfront=(300, 320), tback=(180, 200), arm=(80, 100), cap=(170, 80), cape=(500, 230), capein=(200, 90), collar=(300, 90), collarb=(170, 60),
    shell=(270, 270), shbk=(40, 30), shoul=(200, 150), pearl=(60, 60),
    skirt=(400, 400), panel=(150, 290), under=(110, 110), belt=(330, 130), pelvis=(20, 20), leg=(110, 160), rope=(44, 180), swag=(260, 30), glass=(120, 150),
    fore=(130, 170), fist=(150, 70), palm=(40, 30), finger=(44, 40), compass=(110, 110), pearls=(220, 50),
    boot=(140, 110), bcuff=(170, 110), foot=(210, 120), bshell=(80, 80),
    band=(300, 28), moon=(260, 260), moonb=(150, 150), moone=(120, 20), wave=(120, 270), dark=(16, 16),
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

# ---- cape: guide surface of the g4 cape, column by column from the middle of the back over the shoulder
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
def tn(a, z, o):
    p, q, r = (np.array(torso(*k, .45)) for k in ((a, z), (a + 1, z), (a, z + .4))); return tuple(p + nrm(np.cross(q - p, r - p))*o)
def dome(m, c, n, up, r, h, isl, wf, K=8, f=(.95, .75)):        # low round cap: base sunk, bulge, middle
    c, n = np.array(c, float), nrm(n); up = nrm(np.array(up, float) - n*np.dot(up, n)); s = np.cross(up, n); P = lambda q, z, k: tuple(c + n*z + (up*math.cos(2*math.pi*k/K) + s*math.sin(2*math.pi*k/K))*q)
    R = ((r, -.4, .97), (r*f[1], h*.72, f[1]*.92), (0, h, 0)); m.grid([[P(q, z, k) for k in range(K + 1)] for q, z, _ in R], [[uv(isl, .5 + .5*t*math.sin(2*math.pi*k/K), .5 - .5*t*math.cos(2*math.pi*k/K)) for k in range(K + 1)] for *_, t in R], wf, tuple(c - n*r*2))

# ---- short cape: hangs over her right arm, on the left it ends under the shell
UA, UB, NC = -.86, .46, 16
def cape(m, far):
    W, R, U = {}, [], []; n = 6 if far else NC; EDGE_ = (0, .035, .012, -.03)
    for t in ((0, 1) if far else (0, .3, .62, .86, 1)):
        r, q = [], []
        for i in range(n + 1):
            us = lerp(UA, UB, i/n); a = .05; h = lerp(.80, .93, sst(.05, .62, abs(us))) + (0 if far else EDGE_[i % 4]); v = lerp(a, h, t)
            p = cape_pt(us, v, .45 + (0 if far else .5*t*math.sin(i*math.pi/2 + .8))); W[p] = cape_w(us, v, p[2]); r.append(p); q.append(uv("cape", i/n, t))
        R.append(r); U.append(q)
    m.grid(R, U, lambda p: W[p], lambda p: (p[0]*.6, 1.5, p[2] - 4), back=lambda u, v: uv("capein", u, v))

# ---- nautilus on her left shoulder: a low spiral dome that looks out, up and a little forward
CRW = lambda p: {"clavicle_l": .55, "upperarm_l": .45}
SG_, SR = 1.9, 10.4        # growth in one turn, radius at the lip
def srad(th): return SR*SG_**(th/(2*math.pi) - 1)        # th 0 .. 2 pi from the small end to the lip
SC, SN = np.array((22.2, -1.4, 136.9)), nrm((.66, -.40, .64)); SU = nrm(np.array((0, 0, 1.)) - SN*SN[2]); SF = np.cross(SN, SU)        # SU up to the neck, SF to the front
S0_ = math.radians(70)        # the lip lies behind and above
def sdir(th): q = th - S0_; return SU*math.cos(q) + SF*math.sin(q)
def suv(r, th): q = th - S0_; return uv("shell", .5 + r/22*math.sin(q), .5 - r/22*math.cos(q))
def shell(m, far):
    K = 8 if far else 18; T = [2*math.pi*i/K for i in range(K + 1)]; rows = ((1, 0), (0, 3.6)) if far else ((1, -1.6), (1, .3), (.90, 2.2), (.68, 3.5), (.53, 3.1), (.30, 4.5), (0, 5.0))
    P = lambda f, h, t: tuple(SC + sdir(t)*srad(t)*f + SN*h)
    m.grid([[P(f, h, t) for t in T] for f, h in rows], [[suv(srad(t)*f*(.97 if h > 0 or far else .90), t) for t in T] for f, h in rows], CRW, tuple(SC - SN*4), back=None)
    if far: return
    m.grid([[P(1, -1.6, t) for t in T], [tuple(SC - SN*1.6)]*(K + 1)], [[uv("shbk", i/K, 0) for i in range(K + 1)], [uv("shbk", .5, 1)]*(K + 1)], CRW, tuple(SC + SN*4))
    a, b = [[P(f, h, t) for f, h in rows] for t in (0, 2*math.pi)]; m.grid([a, b], [[uv("shbk", j/6, .2) for j in range(7)], [uv("shbk", j/6, .9) for j in range(7)]], CRW, tuple(SC + sdir(2*math.pi - .5)*6))

def armor(lod):
    m = Mesh(); far = lod == 2; wool = lambda z: .45*(1 - sst(136.5, 138.5, z))
    if far: zs, FA, BA = [100, 121, 133, 141.6], [-90, -30, 30, 90], [90, 180, 270]
    else: zs, FA, BA = [99, 105, 110, 114.5, 118.5, 122.5, 126.5, 130.5, 134, 136.8, 139.2, 141.6], [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90], [90, 118, 150, 180, 210, 242, 270]
    m.grid([[torso(a, z, wool(z)) for a in FA] for z in zs], [[tuv(a, z) for a in FA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
    m.grid([[torso(a, z, wool(z)) for a in BA] for z in zs], [[buv_t(a, z) for a in BA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
    cape(m, far); shell(m, far)
    # scallop collar round the back of the neck, inside the hair
    A = [40, 110, 250, 320] if far else [36, 48, 62, 76, 92, 110, 130, 155, 180, 205, 230, 250, 268, 284, 298, 312, 324]; e = lambda a: min(a, 360 - a); X = [36, 62, 110, 180]
    top = lambda i, a: (float(np.interp(e(a), X, (8.6, 8.9, 8.6, 7.8))), float(np.interp(e(a), X, (142.6, 145.6, 145.6, 145.2))) + (0 if far else .35 if i % 2 else -.35)); C_ = []
    for f in ((0, 1) if far else (0, .5, 1)): C_.append([(lambda r, z: (r*math.sin(math.radians(a)), 1.7 - r*math.cos(math.radians(a)), z))(lerp(5.3, top(i, a)[0], f), lerp(138.2, top(i, a)[1], f)) for i, a in enumerate(A)])
    m.grid(C_, [[uv("collarb", (a - 36)/288, 1 - v) for a in A] for v in np.linspace(0, 1, len(C_))], lambda p: {"neck_01": .5, "spine_05": .5}, lambda p: (0, 1.7, p[2]), back=lambda u, v: uv("collar", u, 1 - v))
    if not far: dome(m, tn(0, 136.4, .2), (0, -1, .15), (0, 0, 1), 1.75, 1.5, "pearl", w_tor)
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 4 if far else 9); R = [(8, .1), (28.5, 0)] if far else [(-5, .1), (0, .1), (8, .1), (16, .1), (24.5, 0), (28.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s + 5)/35) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p)), "arm")
        k = lambda d: max(0, math.cos(math.radians(d)))        # sleeve with a gold edge, flares on the outer side only
        D = np.linspace(-180, 180, 4 if far else 11); R = [(-4, .6, 0), (12.5, 1.5, 1)] if far else [(-5.5, .55, 0), (1, .8, .4), (6.5, .9, .7), (11.0, 1.1, .97), (10.7, .3, 1)]
        m.grid([[arm_pt(s + (1.8*k(d) if s > 8 else 0), d, .25 + (o - .25)*(.45 + .55*k(d)) + (.6*k(d) if s > 8 and o > .5 else 0)) for d in D] for s, o, v in R], [[uv("cap", .5 + d/360, v) for d in D] for s, o, v in R], w_arm, lambda p: path(arm_s(p)), "cap")
    # right shoulder: one pointed plate of stiff navy cloth, its tip stands out
    m.s = -1; D = [-85, 0, 85] if far else [-92, -62, -30, 0, 30, 62, 92]; R = ((-3, 1), (9.5, 3)) if far else ((-5.0, 1.0), (0, 1.8), (5, 2.5), (9.0, 3.1)); k = lambda d: max(0, 1 - abs(d)/80)
    m.grid([[arm_pt(s + (4.0*k(d) - 1.0)*t, d, o + 1.9*k(d)**1.5*t**2 - .5*(abs(d) > 80)) for d in D] for t, (s, o) in zip(np.linspace(0, 1, len(R)), R)], [[uv("shoul", (d + 92)/184, t) for d in D] for t in np.linspace(0, 1, len(R))], lambda p: (lambda w: {"clavicle_l": .55*w.get("upperarm_l", 0) + w.get("clavicle_l", 0), "upperarm_l": .45*w.get("upperarm_l", 0) + w.get("lowerarm_l", 0)})(w_arm(p)), lambda p: path(arm_s(p)), back=lambda u, v: uv("capein", .3 + .3*u, .2 + .3*v))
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

def sky(x, z, o):        # front of the skirt cone at x
    w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); return (f + b)/2 - ((b - f)/2 + o)*math.sqrt(max(0, 1 - (x/(w + o))**2))
def ring(m, isl, rows, A, wf):
    m.grid([[sk(a, z, o) for a in A] for z, o, v in rows], [[uv(isl, (abs(a) if a <= 180 else 360 - a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, rows[0][0] - 2))
def w_sash(p): return w_tor(p) if p[2] > 93 else PEL(p)
def skirt(m, far):        # long layer: open in front, split at the back, broad soft folds, corners hang lower
    N = 3 if far else 14; R = []
    for v in ([0, 1] if far else [0, .25, .5, .76, 1]):
        r = []
        for i in range(N + 1):
            u = i/N; h = ip([(0, 14.6), (.22, 19.5), (.5, 21.5), (.78, 19.5), (1, 15.2)], u); w = 0 if far else 1.0*math.sin(u*math.pi*7)*min(v*1.3, 1)
            r.append((lerp(lerp(34, 62, v), lerp(180, 175, max(0, v - .4)/.6), u), lerp(97, h, v), .5 + w))
        R.append((v, r))
    sheet(m, "skirt", [r for v, r in R], lambda u, q, R=R: (u, next(v for v, r in R if q in r)), "under")
def w_sash(p): return w_tor(p) if p[2] > 93 else PEL(p)
GA = 43        # hourglass: angle on her left hip
def hourglass(m, far):
    c = lambda z: np.array(sk(GA, z, 3.5)); ax = nrm(c(96) - c(86)); X = nrm(np.cross(ax, (0, -1, 0))); Y = np.cross(ax, X); o = c(91)
    Q = [(4.6, 2.3, .02), (0, .9, .5), (-4.6, 2.3, .98)] if far else [(4.7, 2.35, 0), (3.6, 2.35, .11), (3.5, 1.8, .13), (1.9, 1.85, .30), (0, .85, .5), (-1.9, 1.85, .70), (-3.5, 1.8, .87), (-3.6, 2.35, .89), (-4.7, 2.35, 1)]; K = 3 if far else 8
    loft(m, [[o + ax*h + (X*math.cos(2*math.pi*i/K) + Y*math.sin(2*math.pi*i/K))*r for i in range(K)] for h, r, v in Q], "glass", w_skirt, vs=[v for *_, v in Q], flat=False, cap=(0, 0) if far else (1, 1))
    if not far: loft(m, [dia(p, X*.6, Y*.6) for p in (np.array(sk(GA - 2, 100.2, 2.6)), o + ax*4.4)], "rope", w_skirt, vs=[.02, .25], flat=False, cap=(0, 0))
PF = [52, 48.7, 45.3, 42, 45.3, 48.7, 52]        # pointed end of the front strip
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        sheet(m, "panel", [[(a, 98, .8) for a in (-24, 0, 24)], [(-15, 52, 1.2), (0, 42, 1.2), (15, 52, 1.2)]], lambda u, q: (u, (98 - q[1])/56), None)
        ring(m, "belt", [(107.8, .6, .05), (93.5, 3.0, 1)], [-150, -90, -30, 30, 90, 150, 210], w_sash); hourglass(m, True)
        for m.s in (1, -1): skirt(m, True); leg(m, [88, 45], 3)
        m.s = 1; return m
    A = np.linspace(-180, 180, 13); zs = [103, 97, 90, 83]
    m.grid([[torso(a, z, -.05) for a in A] for z in zs] + [[(0, 1, 80)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 93 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    n = len(PF) - 1; sheet(m, "panel", [[((2*i/n - 1)*lerp(25, 15.5, v), PF[i] if v == 1 else lerp(97, lerp(PF[i], 54, .6), v/.67*.8), .9 + .8*v + .25*math.cos(i*math.pi)*v) for i in range(n + 1)] for v in (0, .33, .67, 1)], lambda u, q: (u, (98 - q[1])/56), "under")
    for m.s in (1, -1): skirt(m, False); leg(m, [92, 84, 75, 66, 58, 52, 45], 9)
    m.s = 1; A = np.linspace(-180, 180, 21)
    # waistband, two turns of thick rope, navy yoke with a gold edge
    ring(m, "belt", [(106.6, -1.3, 0), (107.8, .2, .05), (105.0, .8, .22), (104.6, 1.9, .27), (103.0, 2.6, .38), (101.6, 2.0, .47), (100.0, 3.0, .58), (98.4, 2.3, .68), (98.0, 1.5, .71), (93.6, 2.3, 1)], A, w_sash)
    F = lambda x, z, o=4.0: np.array((x, sky(x, z, o), z)); X, Y, Z = np.eye(3)
    for e in (-1, 1):        # sailor's knot: two thick turns that cross, two short ends
        T = [((-4.4*e, 103.6), 2.9, .9), ((-2.2*e, 103.5), 4.4, 1.35), ((0, 101.5), 5.0 + .5*e, 1.5), ((2.2*e, 99.3), 4.6, 1.35), ((4.4*e, 99.6), 3.0, .9)]; u = nrm((.5*e, 0, 1))
        loft(m, [[F(*q, o) + (u*math.cos(t) + Y*math.sin(t))*r for t in np.linspace(0, 2*math.pi, 7)[:-1]] for q, o, r in T], "rope", w_sash, vs=[.02, .1, .2, .3, .4], flat=False)
        x = 1.7*e; d = 3.0*(e > 0); q = [(100.0, 1.0, 4.2, 0), (95, 1.0, 4.4, .22), (87 + d, 1.0, 3.4, .55), (85.6 + d, 1.45, 3.4, .60), (84.2 + d, 1.0, 3.4, .66), (79.6 + d, 1.7, 3.3, 1)]
        loft(m, [[F(x + e*1.0*min(i, 3)/3, z, o) + (X*math.cos(t) + Y*math.sin(t))*r for t in np.linspace(0, 2*math.pi, 6)[:-1]] for i, (z, r, o, v) in enumerate(q)], "rope", w_skirt, vs=[v for *_, v in q], flat=False, cap=(0, 1))
    for m.s in (1, -1):        # loose rope round the hip, crossing at the back
        T = [(12, 99.6, 3.4), (30, 95.0, 3.3), (52, 90.0, 2.0), (76, 86.6, 1.7), (102, 87.0, 1.7), (128, 91.0, 2.0), (154, 96.6, 3.3), (182, 102.0, 3.9 if m.s > 0 else 3.3)]
        loft(m, [dia(sk(a, z, o), nrm(np.array(sk(a, z, o + 1)) - sk(a, z, o))*1.0, Z*1.0) for a, z, o in T], "swag", w_skirt, flat=False)
    m.s = 1; hourglass(m, False); return m

# ---- gloves: navy, fingerless; brass compass left, pearl ridge right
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
def compass(m, c, n, t, wf):
    s = np.cross(t, n); s = nrm(s); K = 11; f = lambda r, h, k: tuple(c + n*h + (t*math.cos(2*math.pi*k/(K - 1)) + s*math.sin(2*math.pi*k/(K - 1)))*r)
    m.grid([[f(r, h, k) for k in range(K)] for r, h in ((2.75, -1.3), (2.75, .75), (2.25, 1.05), (0, .95))], [[uv("compass", .5 - .5*q*math.sin(2*math.pi*k/(K - 1)), .5 - .5*q*math.cos(2*math.pi*k/(K - 1))) for k in range(K)] for q in (.90, .99, .8, 0)], wf, tuple(c - n*3))
def gloves(lod):
    m = Mesh(); far = lod == 2; LOW = lambda p: {"lowerarm_l": 1.0}
    for m.s in (1, -1):
        rows = [(25.3, 1.2), (45.5, .8)] if far else [(26.6, .1), (25.6, .95), (28.5, .6), (33, .55), (38, .5), (41.6, .5), (42.6, .85), (44.6, .85), (45.5, .3)]
        n = 3 if far else 9; D = np.linspace(-180, 180, n + 1)
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in rows], [[uv("fore", .5 + d/360, (s - F0)/(F1 - F0)) for d in D] for s, o in rows], w_arm, lambda p: path(arm_s(p)), "arm")
        if not far:
            t, o, b = frame(40.6); n_ = o*math.cos(.2) - b*math.sin(.2); c = np.array(arm_pt(40.6, -11, .3))
            if m.s > 0: compass(m, c, n_, t, LOW)
            else:
                D = np.linspace(-180, 180, 11); m.grid([[arm_pt(s, d, o_) for d in D] for s, o_ in ((38.4, .4), (39.2, 1.15), (41.8, 1.15), (42.6, .4))], [[uv("pearls", .5 + d/360, v) for d in D] for v in (0, .2, .8, 1)], w_arm, lambda p: path(arm_s(p)))
        fist(m, far)
    m.s = 1; return m

# ---- boots: one closed leg in dark leggings, navy ankle boot over it, coral sole, gold scallop shell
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
        c = np.array(leg_pt(84, 14.2, 1.9)); n = nrm((1, -.12, 0)); a = np.array((.12, 1, 0)); Z = np.array((0, 0, 1.)); SH_ = [(0, 3.1), (28, 2.95), (56, 3.0), (84, 2.7), (112, 2.3), (152, 1.35), (180, 2.1), (208, 1.35), (248, 2.3), (276, 2.7), (304, 3.0), (332, 2.95), (360, 3.1)]
        B = lambda q, h, f: tuple(c + n*h + (a*math.sin(math.radians(q[0])) + Z*math.cos(math.radians(q[0])))*q[1]*f); U = lambda q, f: uv("bshell", .5 + .155*q[1]*f*math.sin(math.radians(q[0])), .5 - .155*q[1]*f*math.cos(math.radians(q[0])))
        m.grid([[B(q, -.9, 1) for q in SH_], [B(q, .45, 1) for q in SH_], [B((0, .5), 1.3, 1)]*len(SH_)], [[U(q, 1) for q in SH_], [U(q, 1) for q in SH_], [U((0, .5), 1)]*len(SH_)], w_leg, tuple(c - n*2))
    m.s = 1; return m

# ---- crown: gold band on the hair of ../head (fit measured there), waves and moon grow from it

HEAD = lambda p: {"head": 1.0}
CIR = [(0, 13.15), (12, 13.2), (28, 13.6), (45, 13.1), (63, 12.2), (81, 11.7), (105, 11.85), (135, 12.2), (180, 12.25)]
def cir(a, z, o=0): r = ip(CIR, abs(a)) + o; q = math.radians(a); return (r*math.sin(q), 1.95 - r*math.cos(q), z)
EDGE = [(0, 159.2, 161.2), (14, 160.4, 162.2), (28, 160.6, 162.5), (45, 160.5, 162.3), (63, 160.4, 162.2), (81, 160.2, 162.0), (105, 160.0, 161.9), (135, 159.6, 161.4), (180, 158.4, 160.3)]        # angle, lower and upper edge
MC, MU, MN = np.array((0, 12.6, 175.9)), np.array((0, .4226, .9063)), np.array((0, -.9063, .4226))        # moon: middle, up, front; leans back 25 degrees
WBIG = [((.3, 14.6, 159.6), 1.0, .9), ((7.4, 13.4, 159.9), 1.7, 1.2), ((12.0, 9.2, 161.4), 2.4, 1.6), ((14.4, 9.0, 166.0), 2.9, 1.7), ((15.8, 10.8, 172.0), 3.1, 1.6), ((14.8, 12.8, 178.2), 2.9, 1.5), ((11.8, 14.2, 183.0), 2.4, 1.3), ((8.0, 14.0, 184.6), 1.8, 1.1), ((5.8, 12.6, 181.8), .8, .75)]
WSML = [((.3, 14.8, 159.4), 1.0, .9), ((7.4, 13.4, 159.9), 1.6, 1.2), ((12.0, 9.2, 161.2), 2.2, 1.6), ((14.2, 8.8, 165.2), 2.5, 1.6), ((14.9, 10.0, 169.8), 2.5, 1.5), ((13.7, 11.0, 174.2), 2.2, 1.3), ((10.8, 11.0, 176.8), 1.7, 1.1), ((8.2, 9.9, 175.4), .8, .75)]
def crest(m, Q, far):        # solid curling wave; u 0 on the outer edge
    if far: Q = [Q[2], Q[4], Q[-2]]
    C_ = [np.array(q[0], float) for q in Q]; S_ = []
    for i, (c, w, d) in enumerate(Q):
        c = np.array(c, float); t = nrm(C_[min(i + 1, len(Q) - 1)] - C_[max(i - 1, 0)]); k = sst(161, 168, c[2]); f = nrm(-nrm((c[0], c[1] - 2, 0))*(1 - k) + MN*k); f = nrm(f - t*f.dot(t)); o = np.cross(t, f)
        S_.append([c + o*w*a + f*d*b for a, b in (((1.1, 0), (-1, .9), (-1, -.9)) if far else ((1, 0), (.35, 1), (-.55, .8), (-1, 0), (-.55, -.8), (.35, -1)))])
    loft(m, S_, "wave", HEAD, vs=[.3, .65, 1] if far else None, flat=False, cap=(0, 0 if far else 1))
def helm(lod):
    m = Mesh(); far = lod == 2; T = [EDGE[i] for i in (0, 4, 8)] if far else EDGE; g = 1.2 if far else 0
    A = [-r[0] for r in T[:0:-1]] + [r[0] for r in T]; lo, hi = (lambda a: ip(EDGE, abs(a), 1)), (lambda a: ip(EDGE, abs(a), 2))
    m.grid([[cir(a, hi(a), .3 + g) for a in A], [cir(a, lo(a), .3 + g) for a in A]], [[uv("band", abs(a)/180, v) for a in A] for v in (.03, .97)], HEAD, lambda p: (0, 1.95, p[2]), back=None if far else DARK)
    K = 8 if far else 22; X = np.array((1., 0, 0)); an = [2*math.pi*(i + .5)/K for i in range(K + 1)]; P = lambda r, h, a: tuple(MC + MN*h + (X*math.sin(a) + MU*math.cos(a))*r); U = lambda i, f, a, s: uv(i, .5 + s*.49*f*math.sin(a), .5 - .49*f*math.cos(a))
    hs = (1.3, -1.3)
    if far:
        for isl, h, s in (("moon", .4, 1), ("moonb", -.4, -1)): m.grid([[P(12.3, h, a) for a in an], [tuple(MC + MN*h*3)]*(K + 1)], [[U(isl, 1, a, s) for a in an], [uv(isl, .5, .5)]*(K + 1)], HEAD, tuple(MC - MN*h*20))
    else:
        for isl, h, s in (("moon", 1.0, 1), ("moonb", -1.0, -1)): m.grid([[P(12.0, h, a) for a in an], [tuple(MC + MN*h*1.6)]*(K + 1)], [[U(isl, 1, a, s) for a in an], [uv(isl, .5, .5)]*(K + 1)], HEAD, tuple(MC - MN*h*20))
        m.grid([[P(12.0, h, a) for a in an] for h in (1.0, -1.0)], [[uv("moone", i/K, v) for i in range(K + 1)] for v in (0, 1)], HEAD, tuple(MC))
    for m.s, Q in ((-1, WBIG), (1, WSML)): crest(m, Q, far)
    m.s = 1
    if not far: dome(m, (0, -11.5, 160.3), (0, -1, .08), (0, 0, 1), 1.7, 1.5, "pearl", HEAD, K=8)
    return m

PIECES = {"helm_g6": helm, "armor_g6": armor, "pants_g6": pants, "gloves_g6": gloves, "boots_g6": boots}
