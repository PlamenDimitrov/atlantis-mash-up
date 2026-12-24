"""Ember armor set of the Mage, grade 3 (Cinder Forum).
Body, seams, cape, skirt, hand and circlet fit from ../g2/shape.py.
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

# Texture atlas islands (1024x1024)
SIZE = dict(
    tfront=(280, 320), tback=(260, 320),
    pplate=(220, 170), lamel=(180, 64), bronze=(56, 24),
    arm_l=(96, 150), arm_r=(96, 150),
    capeout=(220, 330), capein=(120, 180),
    skirt=(260, 310), under=(100, 80), panel=(120, 260),
    tasset=(170, 140), belt=(220, 56), buck=(140, 140), pelvis=(40, 32), leg=(140, 170),
    fore_l=(110, 130), fore_r=(110, 130), vambrace=(120, 210),
    fist_l=(120, 72), palm_l=(56, 36), finger_l=(44, 40),
    fist_r=(120, 72), palm_r=(56, 36), finger_r=(44, 40),
    boot=(170, 230), wing=(76, 96), foot=(180, 110),
    band=(260, 48), halo=(220, 130), gem=(64, 64), dark=(24, 24),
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
ISL["sash"] = (872, 956, 144, 44)       # shoulder strap, in the free place the packer leaves, so nothing else moves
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

# ---- Left Flame Pauldron (+X only, dramatic volcanic iron shoulder plates)
PD = [105, 82, 54, 27, 0, -27, -54, -82, -105]
W_P = lambda p: {"clavicle_l": .7, "upperarm_l": .3}
def pauldron(m, far):
    if far:
        D = [95, 0, -95]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in ((-5.5, 5.2), (8.5, 5.5))], [[uv("pplate", .5 - d/190, v) for d in D] for v in (0, 1)], W_P, lambda p: path(arm_s(p)))
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in ((8.2, 3.6), (17.0, 3.8))], [[uv("lamel", .5 - d/190, v) for d in D] for v in (0, 1)], lambda p: {"clavicle_l": .3, "upperarm_l": .7}, lambda p: path(arm_s(p)))
        return
    # Main sculpted volcanic flame pauldron with jagged upward/outward crest
    def pp(s, d, o):
        p = np.array(arm_pt(s, d, o))
        # Raise a sculpted flame-crest ridge near the top-inner shoulder (s around -5..-1, d near 0)
        crest = math.exp(-((s + 3.2)/3.8)**2) * math.exp(-(d/48.0)**2)
        p[2] += 4.2 * crest
        p[0] += 1.6 * crest
        # Flame flare along outer lower edge (s around 6..9)
        flare = sst(3.0, 8.8, s) * (1.0 - .5*(abs(d)/105)**2)
        p[0] += 1.8 * flare
        return tuple(p)
    rows = [(-5.4, .5), (-5.8, 4.4), (-3.6, 5.2), (0.0, 4.9), (4.2, 5.1), (8.6, 6.8), (8.2, .6)]
    m.grid([[pp(s, d, .5 if abs(d) == 105 else o) for d in PD] for s, o in rows],
           [[uv("pplate", .5 - d/210, (s + 6.0)/15.2) for d in PD] for s, o in rows],
           W_P, lambda p: path(arm_s(p)))
    # Two layered flame-edged lower lames below the main pauldron (slim near armpit!)
    for idx, (s0, k) in enumerate(((7.4, .5), (12.2, .85))):
        lrows = [(s0, 3.0), (s0 + 3.2, 3.1 - k*.2), (s0 + 5.2, 5.0 - k*.7), (s0 + 4.8, .4)]
        wf = lambda p, k=k: {"clavicle_l": 1 - k, "upperarm_l": k}
        D2 = [95, 70, 35, 0, -35, -70, -95]
        # Flame-pointed lower hem at d=0 and d=+-50
        def lp(s, d, o, s0=s0):
            ex = 1.6 * (1 - abs(d)/95) * sst(s0 + 2.0, s0 + 5.2, s)
            return arm_pt(s + ex, d, .4 if abs(d) == 95 else o)
        m.grid([[lp(s, d, o) for d in D2] for s, o in lrows],
               [[uv("lamel", .5 - d/190, (s - s0)/5.6) for d in D2] for s, o in lrows],
               wf, lambda p: path(arm_s(p)))

# ---- Tattered asymmetrical cape hanging from left shoulder + right-side tattered tail
def cape(m, far):
    # Main back-left tattered cape (anchored under left pauldron x in [1..16], sweeping down and wide)
    n = 2 if far else 10
    U = np.linspace(0, 1, n + 1) # 0 = inner-right edge, 1 = outer-left edge (+X)
    H = [54, 46, 56] if far else [64, 55, 62, 46, 54, 40, 52, 44, 58, 49, 60]
    T = [134, None] if far else [134, 126, 114, 98, 80, 64, None]
    def pt_l(u, z, i):
        q = max(0.0, (134 - z)/86)
        x0 = lerp(2.0, -5.0, q)
        x1 = lerp(16.0, 29.0, q**.9)
        x = lerp(x0, x1, u)
        y = lerp(9.6, 21.5, q) - 3.5*(u - .3)**2*(1 - .4*q) + (0 if far else 1.4*q*math.cos(i*math.pi/2))
        return (x, y, z)
    R = [[pt_l(u, H[i] if z is None else z, i) for i, u in enumerate(U)] for z in T]
    w_c = lambda p: (lambda k: {"spine_05": 1 - k, "spine_02": k})(.45*sst(125, 85, p[2]))
    m.grid(R, [[uv("capeout", u, (134 - p[2])/94) for u, p in zip(U, r)] for r in R], w_c, lambda p: (p[0], p[1] - 10, p[2]),
           back=lambda u, v: uv("capein", u, v))
    if far: return
    # Secondary tattered tail on right-back side (-X) as seen in reference front view
    n2 = 4
    U2 = np.linspace(0, 1, n2 + 1)
    H2 = [66, 56, 48, 58, 64]
    T2 = [125, 112, 96, 78, None]
    def pt_r(u, z, i):
        q = max(0.0, (125 - z)/77)
        x = lerp(lerp(-11.0, -14.5, u), lerp(-14.0, -27.5, u), q**.9)
        y = lerp(6.8, 15.5, q) - 2.0*u*(1 - .4*q)
        return (x, y, z)
    R2 = [[pt_r(u, H2[i] if z is None else z, i) for i, u in enumerate(U2)] for z in T2]
    m.grid(R2, [[uv("capeout", u*.55 + .45, (134 - p[2])/94) for u, p in zip(U2, r)] for r in R2], w_c, lambda p: (p[0], p[1] - 10, p[2]),
           back=lambda u, v: uv("capein", u, v))

# ---- crimson cloth over the right shoulder: from under the chest wrap to under its top edge at the back (torso angle, z)
SASH = [(4, 125.6), (-8, 128.8), (-21, 132.0), (-33, 134.6), (-48, 136.2), (-68, 137.0), (-90, 137.0), (-110, 136.3), (-126, 134.3), (-138, 131.4), (-147, 128.6), (-154, 126.0)]
def flat_torso(a, z, off=0):       # the straight faces of the far torso
    A = [-270, -180, -90, -30, 30, 90, 180]; Z = [100, 121, 133, 141.6]; i = min(max(int(np.searchsorted(A, a)) - 1, 0), 5); j = min(max(int(np.searchsorted(Z, z)) - 1, 0), 2)
    t, k = (a - A[i])/(A[i+1] - A[i]), (z - Z[j])/(Z[j+1] - Z[j]); p = [lerp(np.array(torso(A[i], h)), np.array(torso(A[i+1], h)), t) for h in (Z[j], Z[j+1])]; p = lerp(p[0], p[1], k); n = nrm(p - (0, 2, p[2] - 3)); return tuple(p + n*off)
def sash(m, far):
    skin = flat_torso if far else torso
    P = [SASH[i] for i in (0, 3, 6, 8, 11)] if far else SASH; HW = 2.3; top = .75; n = len(P)
    lift = lambda i: .35 if i in (0, n - 1) else top                             # both ends go under the wrap
    C_ = [np.array(skin(a, z, lift(i))) for i, (a, z) in enumerate(P)]; L = [0] + list(np.cumsum([np.linalg.norm(q - p) for p, q in zip(C_, C_[1:])]))
    def on(E, a, z, o):         # the place on the skin (plus o) nearest to E
        for st in ((4, 1.0), (1, .25)):
            a, z = min(((a + i*st[0], z + j*st[1]) for i in range(-5, 6) for j in range(-5, 6)), key=lambda t: np.linalg.norm(np.array(skin(t[0], t[1], o)) - E))
        return skin(a, z, o)
    rows = []
    for i, (a, z) in enumerate(P):
        t = nrm(C_[min(i + 1, n - 1)] - C_[max(i - 1, 0)]); N = nrm(np.cross(np.array(skin(a + 2, z)) - skin(a - 2, z), np.array(skin(a, z + .5)) - skin(a, z - .5)))
        b = nrm(np.cross(N, t)); b = b if i and b.dot(rows[-1][0]) > 0 or not i else -b; o = lift(i)
        rows.append((b, [on(C_[i] + b*HW*k, a, z, o if far or not k else .35 if abs(k) == 1 else o) for k in ((-1, 1) if far else (-1, -.8, 0, .8, 1))]))
    vs = (0, 1) if far else (0, .1, .5, .9, 1)
    m.grid([r for b, r in rows], [[uv("sash", l/L[-1], v) for v in vs] for l in L], w_tor, lambda p: (p[0]*.55, 2, p[2] - 6))

def armor(lod):
    m = Mesh(); far = lod == 2
    # Torso: bare skin + wrapped crimson cloth over bust (slight thickness on wrap zone z=110..129)
    def wrap_off(a, z):
        # Smooth +0.55cm thickness where the crimson wrap sits (z in 110..128)
        return .55 * sst(109.5, 111.5, z) * (1 - sst(127.0, 130.0, z))
    if far:
        zs = [100, 121, 133, 141.6]
        FA = [-90, -30, 30, 90]; BA = [90, 180, 270]
    else:
        zs = [100, 105, 109.5, 111.5, 115, 119, 123, 127, 130.5, 134, 136.8, 139.2, 141.6]
        FA = [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90]
        BA = [90, 112, 135, 158, 180, 202, 225, 248, 270]
    m.grid([[torso(a, z, wrap_off(a, z)) for a in FA] for z in zs],
           [[tuv(a, z) for a in FA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+tf")
    m.grid([[torso(a, z, wrap_off(a, z)) for a in BA] for z in zs],
           [[buv_t(a, z) for a in BA] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+tb")
    sash(m, far)
    cape(m, far)
    # Left arm (+X) with pauldron
    m.s = 1
    D = np.linspace(-180, 180, 4 if far else 9)
    R = [(8, .1), (28.5, 0)] if far else [(-5, .1), (0, .1), (8, .1), (16, .1), (24.5, 0), (28.5, 0)]
    m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm_l", .5 + d/360, (s + 5)/35) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p)), "arm_l")
    pauldron(m, far)
    # Right arm (-X): bare upper arm with crimson bicep wrap band, NO pauldron
    m.s = -1
    R_r = [(8, .1), (28.5, 0)] if far else [(-5, .1), (0, .1), (8.5, .1), (9.5, .35), (14.0, .35), (15.0, .1), (24.5, 0), (28.5, 0)]
    m.grid([[arm_pt(s, d, o) for d in D] for s, o in R_r], [[uv("arm_r", .5 + d/360, (s + 5)/35) for d in D] for s, o in R_r], w_arm, lambda p: path(arm_s(p)), "arm_r")
    m.s = 1
    return m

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

# Long crimson skirt open at front, closed at back, pointed outer-front corners, lava hem
HEMS = [20, 29, 25, 31, 28, 30, 27, 29, 26, 24]
SKT, SKH = 97, 78
def skirt(m, far):
    H = [21, 30, 25] if far else HEMS
    V = [0, 1] if far else [0, .28, .58, .82, 1]
    n = len(H) - 1; R = []
    for v in V:
        R.append([(lerp(lerp(36, 70, v**1.08), 180, i/n),
                   H[i] if v == 1 else lerp(101 if far else SKT, 28, v),
                   .2 + (0 if far else 1.1*v*math.cos(i*math.pi/2 + .5)*(i < n - 1))) for i in range(n + 1)])
    sheet(m, "skirt", R, lambda u, q: (u, (SKT - q[1])/SKH), "under")

# Layered iron hip tassets (2 overlapping pointed plates per hip)
def tassets(m, far):
    if far:
        sheet(m, "tasset", [[(a, 96, 1.5) for a in (34, 90, 146)], [(a, 75, 2.8) for a in (34, 90, 146)]],
              lambda u, q: (u, (96 - q[1])/22), None)
        return
    # Upper tasset plate
    A = [32, 55, 80, 105, 130, 152]
    ZU = [90, 84, 80, 81, 86, 92]
    sheet(m, "tasset", [[(a, 96.5, 1.4) for a in A], [(a, lerp(96.5, z, .5), 2.2) for a, z in zip(A, ZU)],
                        [(a, z, 2.7) for a, z in zip(A, ZU)]], lambda u, q: (u, (96.5 - q[1])/24), "under")
    # Lower tasset plate slightly further out & lower
    ZL = [82, 74, 68, 70, 76, 84]
    sheet(m, "tasset", [[(a, lerp(96.5, z, .55), 1.8) for a, z in zip(A, ZU)],
                        [(a, lerp(z1, z2, .5), 2.5) for a, z1, z2 in zip(A, ZU, ZL)],
                        [(a, z, 3.2) for a, z in zip(A, ZL)]], lambda u, q: (u, (96.5 - q[1])/30), "under")

def hexbuck(m, c, ax, r, h, wf):
    """Hexagonal black-iron & bronze buckle."""
    ax = nrm(ax); u = nrm(np.cross([0, 0, 1.], ax)); v = np.cross(ax, u); c = np.array(c)
    D = [(math.sin(2*math.pi*i/6), math.cos(2*math.pi*i/6)) for i in range(7)]
    P = lambda k, z: [tuple(c + ax*z + (u*x + v*y)*k) for x, y in D]
    U = lambda k: [uv("buck", .5 + .48*x*k, .5 - .48*y*k) for x, y in D]
    m.grid([P(r, 0), P(r*.94, h)], [[uv("bronze", .5, .8)]*7]*2, wf, tuple(c), flat=True)
    m.grid([P(r*.94, h), P(0, h*1.3)], [U(1), U(0)], wf, tuple(c - ax*4), flat=True)

def ring(m, isl, rows, A, wf):
    m.grid([[sk(a, z(a), o) for a in A] for z, o, v in rows],
           [[uv(isl, (abs(a) if a <= 180 else 360 - a)/180, v) for a in A] for z, o, v in rows],
           wf, lambda p: (0, 0, rows[0][0](0) - 2))

def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        sheet(m, "panel", [[(a, 98, .5) for a in (-26, 26)], [(a, 46, 1.0) for a in (-16, 16)]],
              lambda u, q: (u, (98 - q[1])/54), None)
        for m.s in (1, -1): skirt(m, True); tassets(m, True); leg(m, [88, 46], 3)
        m.s = 1
        y = sk(0, 97.4, 2.2)[1] - .8
        m.grid([[(x*5.2, y, 97.4 + z*5.2) for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 1))], [(0, y - .6, 97.4)]*5],
               [[uv("buck", .5 + .45*x, .5 - .45*z) for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 1))], [uv("buck", .5, .5)]*5], PEL, (0, 0, 97.4))
        return m
    A = np.linspace(-180, 180, 13); zs = [103, 97, 90, 83]
    m.grid([[torso(a, z, -.05) for a in A] for z in zs] + [[(0, 1, 80)]*len(A)],
           [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]],
           lambda p: w_tor(p) if p[2] > 93 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    # Front crimson loincloth tabard strip
    PF = [50, 44, 47, 38, 47, 44, 50]
    n = len(PF) - 1
    sheet(m, "panel", [[((2*i/n - 1)*lerp(27, 15, v), PF[i] if v == 1 else lerp(96, 52, v), .6 + .5*v) for i in range(n + 1)] for v in (0, .33, .67, 1)],
          lambda u, q: (u, (96 - q[1])/60), "under")
    for m.s in (1, -1):
        skirt(m, False)
        tassets(m, False)
        leg(m, [92, 84, 75, 66, 58, 52, 46], 10)
    m.s = 1
    A = np.linspace(-180, 180, 17); up = lambda a: 1.4*(1 - math.cos(math.radians(a)))/2
    ring(m, "belt", [(lambda a: 101.8 + up(a), .2, 0), (lambda a: 101.5 + up(a), 1.7, .06),
                     (lambda a: 95.4, 2.3, .94), (lambda a: 95.2, .8, 1)], A, PEL)
    hexbuck(m, (0, sk(0, 97.4, 2.1)[1] + .3, 97.4), (0, -1, .04), 5.4, 1.8, PEL)
    hexbuck(m, (0, sk(180, 98.2, 2.0)[1] - .3, 98.2), (0, 1, .04), 4.6, 1.4, PEL)
    return m

# ---- gloves: ASYMMETRIC! Left (+X) = iron volcanic vambrace & gauntlet; Right (-X) = crimson arm wraps & bare hand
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

def fist(m, far, sfx):
    A = np.linspace(0, 360, 5 if far else 9)
    H = [-3.6, 3.6] if far else [-3.9, -3.2, -1.9, -1.6, 0, .3, 1.9, 2.2, 3.4, 3.9]
    pts, uvs = [], []
    for h in H:
        k = .8 if abs(h) > 3.6 and not far else .93 if h in (-1.6, .3, 2.2) else 1
        pts.append([tuple(G + DD*h + (-PS*2.75*math.cos(math.radians(a)) + FP*3.0*math.sin(math.radians(a)))*k) for a in A])
        uvs.append([uv("fist_" + sfx, a/360, (h + 4)/8) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]
    m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [WR - FF*1, WR + FF*1.6, G - FP*1.6 - PS*.4], [(2.35, 2.3), (2.7, 2.0), (3.6, 2.1)], 8, "palm_" + sfx, HAND, cap=False)
    tube(m, [G + DD*2.6 - FP*2.2 + PS*.8, G + DD*3.6 - FP*.2 + PS*2.6, G + DD*2.8 + FP*2.0 + PS*3.0], [(1.1, 1.1), (1.0, 1.0), (.75, .75)], 6, "finger_" + sfx, HAND)

def vambrace(m):
    """Pointed black iron vambrace plate on left outer forearm."""
    U = [-1, -.9, -.45, 0, .45, .9, 1]; V = (0, .15, .4, .75, 1)
    S0 = lambda u: 25.5 - 4.0*(1 - abs(u)); S1 = lambda u: 44.5 + 1.4*(1 - abs(u))
    P = [[arm_pt(lerp(S0(u), S1(u), v), u*(84 if v > .05 else 68),
                 .15 if abs(u) == 1 else lerp(1.6, .95, sst(0, .4, v)) + .7*sst(.75, 1, v) + .35*(1 - abs(u))) for u in U] for v in V]
    m.grid(P, [[uv("vambrace", .5 + u/2, (lerp(S0(u), S1(u), v) - 21.5)/24.5) for u in U] for v in V], w_arm, lambda p: path(arm_s(p)))
    for r, S, k, q in ((P[0], S0, 68, 6), (P[-1], S1, 84, -6)):
        m.grid([r, [arm_pt(S(u), u*k, .08) for u in U]], [[uv("bronze", .5, .9)]*7]*2, w_arm, lambda p, q=q: path(arm_s(p) + q))

F0, F1 = 23.5, 45.5
def gloves(lod):
    m = Mesh(); far = lod == 2
    # Left (+X): iron vambrace & gauntlet
    m.s = 1
    arm(m, [25, 45.5] if far else [23.5, 27, 34, 40, 45.5], 3 if far else 8, "fore_l", F0, F1, .2, grp="fore_l")
    if not far: vambrace(m)
    fist(m, far, "l")
    # Right (-X): crimson arm wraps & bare hand
    m.s = -1
    arm(m, [25, 45.5] if far else [23.5, 27, 34, 40, 45.5], 3 if far else 8, "fore_r", F0, F1, .12, grp="fore_r")
    fist(m, far, "r")
    m.s = 1; return m

# ---- boots: Roman gladiator sandals with crimson calf wraps & golden-bronze ankle wings
BZ0, BZ1 = 49.0, 7.0
FOOT = [(8.6, 12.3, 2.2, 5.5), (7.4, 12.3, 3.3, 9), (3.5, 12.4, 3.8, 11.8), (-.8, 12.7, 3.7, 9.6), (-5, 13.2, 3.9, 7.0),
        (-9, 13.8, 4.3, 5.4), (-13, 14.3, 4.0, 4.4), (-16, 14.6, 2.9, 3.3), (-17.4, 14.8, 1.4, 2.2)]
def ankle_wing(m):
    """Small sculpted golden-bronze flame wing on the outer ankle."""
    c = leg_c(10.5)
    # 3-row curved fin sticking outward (+X) and upward/back (+Y, +Z)
    P = [
        [(c[0] + 2.8, c[1] - 1.4, 8.2), (c[0] + 3.1, c[1] + 0.5, 8.0), (c[0] + 2.9, c[1] + 2.2, 8.8)],
        [(c[0] + 4.3, c[1] - 0.6, 11.8), (c[0] + 4.8, c[1] + 1.8, 12.6), (c[0] + 4.3, c[1] + 3.9, 12.4)],
        [(c[0] + 5.2, c[1] + 0.6, 15.8), (c[0] + 5.8, c[1] + 3.2, 17.5), (c[0] + 5.0, c[1] + 5.2, 16.0)],
    ]
    U = [[uv("wing", i/2, 1 - r/2) for i in range(3)] for r in range(3)]
    wf = lambda p: {"foot_l": .5, "calf_l": .5}
    m.grid(P, U, wf, (c[0], c[1], 11.0), flat=True, back=lambda u, v: uv("wing", u, 1 - v))

def boots(lod):
    m = Mesh(); far = lod == 2
    buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1))
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 10)
        R = [(48.5, .4), (8, .2)] if far else [(48.4, -.1), (48.5, .65), (44.0, .65), (43.8, .15), (35, .15), (26, .15), (17, .15), (8, .15)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[buv(d, z) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "b")
        if not far: ankle_wing(m)
        F = [FOOT[i] for i in (1, 3, 6, 8)] if far else [FOOT[i] for i in (0, 1, 2, 3, 4, 6, 7, 8)]
        Q = [0, 90, 270, 360] if far else [0, 38, 72, 90, 91, 269, 270, 288, 322, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1
            lo = 1.5 if -4.5 < y < 1 else 0; k = math.sin(min(r, math.pi/2))
            return (x + s*w*(k if q not in (91, 269) else 1.0), y, max(1.6, h*max(0, math.cos(r))**.75) if q not in (91, 269) else lo)
        w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
        fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.84)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in F]
        c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
    m.s = 1; return m

# ---- circlet + split volcanic crescent halo (exact fit outside ../head hair)
HEAD = lambda p: {"head": 1.0}
CIR = [(0, 13.15, 158.6, 162.8), (12, 13.2, 159.8, 162.4), (28, 13.6, 160.2, 162.5), (45, 13.1, 160.3, 162.4),
       (63, 12.2, 160.3, 162.3), (81, 11.7, 160.2, 162.2), (105, 11.85, 160.0, 162.0), (135, 12.2, 159.5, 161.4), (180, 12.25, 159.0, 160.8)]
def cir(a, z, o=0): r = ip(CIR, abs(a)) + o; q = math.radians(a); return (r*math.sin(q), 1.95 - r*math.cos(q), z)

def helm(lod):
    m = Mesh(); far = lod == 2
    T = [CIR[i] for i in (0, 2, 4, 8)] if far else CIR
    A = [-r[0] for r in T[:0:-1]] + [r[0] for r in T]
    lo, hi = (lambda a: ip(CIR, abs(a), 2)), (lambda a: ip(CIR, abs(a), 3))
    u = lambda a: abs(a)/180; ref = lambda p: (0, 1.95, p[2])
    m.grid([[cir(a, hi(a), .3) for a in A], [cir(a, lo(a), .3) for a in A]], [[uv("band", u(a), v) for a in A] for v in (.05, .95)], HEAD, ref, back=None if far else DARK)
    # Split volcanic crescent halo behind crown (both sides mirrored)
    # Curve center at (0, 4.8, 166.0), radius ~15.5..19.5 cm, sweeping from theta=-22 deg (lower side) to +74 deg (top split tip)
    ang = [-18, 22, 72] if far else [-20, -4, 8, 20, 34, 48, 62, 74, 80]
    for m.s in (1, -1):
        # Crescent arc with outward spikes at theta=-4 and theta=34
        C = []
        for th in ang:
            q = math.radians(th)
            r_in = 15.0 + .6*math.sin(q)
            r_out = 18.2 + (4.2 if th == -4 else 3.4 if th == 34 else 0.0) - (1.8 if th == 78 else 0.0)
            y0 = 4.6 + 1.4*math.sin(q)
            C.append((th, q, r_in, r_out, y0))
        # Front & back chamfered cross-section (4-point diamond profile along arc)
        pts, uvs = [], []
        for idx, (th, q, ri, ro, y0) in enumerate(C):
            t = idx / (len(C) - 1)
            rm = (ri + ro) * .5
            d_y = .5 if far else (1.3 if idx not in (0, len(C)-1) else .4)
            p_in = (ri*math.cos(q), y0, 166.0 + ri*math.sin(q))
            p_f = (rm*math.cos(q), y0 - d_y, 166.0 + rm*math.sin(q))
            p_out = (ro*math.cos(q), y0, 166.0 + ro*math.sin(q))
            p_b = (rm*math.cos(q), y0 + d_y, 166.0 + rm*math.sin(q))
            pts.append([p_in, p_f, p_out, p_b, p_in])
            uvs.append([uv("halo", t, v) for v in (0, .35, 1, .35, 0)])
        m.grid(pts, uvs, HEAD, lambda p: (0, 4.6, 166.0), flat=True)
        # Small bronze strut connecting circlet side (angle 84) to halo arc
        if not far:
            p0 = np.array(cir(84, 161.2, .1)); p1 = np.array((15.4, 4.6, 164.8))
            S = [[tuple(lerp(p0, p1, v) + np.array([0, .45*math.cos(k), .45*math.sin(k)])) for k in np.linspace(0, 2*math.pi, 5)] for v in (0, 1)]
            m.grid(S, [[uv("bronze", .5, .5)]*5]*2, HEAD, lambda p: tuple((p0 + p1)/2), flat=True)
    m.s = 1
    # Small orange ember stone at the forehead V-point
    if not far:
        G_ = lambda x, z, d: (x, -11.4 - d, z)
        O = [(1.1*math.sin(k), 160.2 + 1.4*math.cos(k)) for k in np.linspace(0, 2*math.pi, 7)]
        U = lambda x, z: uv("gem", .5 + x/2.6, .5 - (z - 160.2)/3.2)
        m.grid([[G_(x, z, .3) for x, z in O], [G_(0, 160.2, 1.0)]*len(O)], [[U(x, z) for x, z in O], [U(0, 160.2)]*len(O)], HEAD, (0, 0, 160.2), flat=True)
    return m

PIECES = {"helm_g3": helm, "armor_g3": armor, "pants_g3": pants, "gloves_g3": gloves, "boots_g3": boots}
