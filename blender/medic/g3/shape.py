"""Grade 3 Ember set of the Medic (Cinder Forum). Body, seams and mesh code from ../g2/shape.py; headpiece in mask.py.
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
    tfront=(340, 360), tback=(170, 360), sash=(220, 48), brooch=(76, 76),
    pplate=(240, 175), lamel=(200, 64), arm=(130, 190),
    pelvis=(40, 32), leg=(120, 145), skirtf=(260, 250), skirtb=(260, 250), under=(120, 90),
    belt=(260, 52), ring=(60, 60), bottle=(150, 175),
    fore=(150, 120), wrist=(140, 48), fist=(130, 76), palm=(70, 50), finger=(50, 36),
    boot=(180, 235), cuff=(180, 74), foot=(190, 110),
    mask=(175, 220), mback=(68, 86), band=(230, 48), ribbon=(68, 136), dark=(24, 24)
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

# ---- pauldron: LEFT shoulder only (m.s = 1), 3 overlapping curved iron plates with bronze edges
PD = [102, 82, 54, 26, 0, -26, -54, -82, -102]
W_P = lambda p: {"clavicle_l": .72, "upperarm_l": .28}
W_L1 = lambda p: {"clavicle_l": .40, "upperarm_l": .60}
W_L2 = lambda p: {"clavicle_l": .18, "upperarm_l": .82}
def wrap(m, isl, rows, D, wf, s0, s1, lip=.45):
    e = max(abs(d) for d in D); O = lambda d, o: lip if abs(d) == e else o
    m.grid([[arm_pt(s, d*k, O(d, o)) for d in D] for s, o, k in rows], [[uv(isl, .5 - d/2/e, (s - s0)/(s1 - s0)) for d in D] for s, o, k in rows], wf, lambda p: path(arm_s(p)), flat=False)
def pauldron(m, far):
    if far:
        D = [95, 40, -40, -95]; wrap(m, "pplate", [(-5.0, 4.2, .78), (8.6, 4.8, 1)], D, W_P, -5.5, 9.2); wrap(m, "lamel", [(8.2, 3.3, 1), (14.4, 3.6, 1)], D, W_L1, 8.0, 14.8); return
    wrap(m, "pplate", [(-5.4, .4, .74), (-5.8, 4.6, .76), (-4.0, 3.8, .82), (-.5, 4.0, .92), (3.0, 4.1, 1), (6.4, 4.2, 1), (8.6, 4.9, 1), (8.9, .4, 1)], PD, W_P, -5.8, 9.0)
    wrap(m, "lamel", [(7.4, 2.7, 1), (10.6, 3.1, 1), (11.7, 3.9, 1), (11.5, .4, 1)], PD, W_L1, 7.2, 11.8)
    wrap(m, "lamel", [(10.6, 2.5, 1), (13.8, 2.9, 1), (14.9, 3.6, 1), (14.7, .4, 1)], PD, W_L2, 10.4, 15.0)

def diag_sash(m, far):
    """Cream diagonal cloth sash from left shoulder (+X) across front to right hip (-X) and around back."""
    if far: return
    # path around torso: angle a (deg), center z
    P = [(-90, 103.5), (-68, 106.2), (-44, 109.6), (-20, 113.4), (4, 117.6), (28, 122.2), (52, 127.0), (74, 130.6), (92, 132.2),
         (118, 129.8), (146, 124.2), (176, 117.6), (206, 111.4), (236, 106.2), (270, 103.5)]
    n = len(P) - 1; rows = []
    for dz, o in ((2.5, .15), (2.2, .75), (-2.2, .75), (-2.5, .15)):
        rows.append([torso(a, min(max(z + dz, 96.5), 134.8), o) for a, z in P])
    m.grid(rows, [[uv("sash", i/n, v) for i in range(n + 1)] for v in (0, .12, .88, 1)], w_tor, lambda p: (0, 0, p[2]))
    # glowing orange-gold sunburst brooch on left upper chest where sash meets pauldron
    c = np.array(torso(34, 124.8, .9))
    disc(m, c, nrm((.38, -.92, .12)), [(2.5, -.3), (2.5, .8), (1.8, 1.3), (0, 1.45)], 8, "brooch", 2.5, lambda p: w_tor((0, 0, 125)))

def armor(lod):
    m = Mesh(); far = lod == 2
    if far:
        shell(m, [96.5, 107, 120, 131, 138.2], .3, [-90, -30, 30, 90], [90, 180], "+t")
    else:
        shell(m, [96.0, 99.5, 103.5, 108.0, 112.5, 117.0, 121.0, 125.0, 129.0, 132.2, 134.8, 136.6, 138.2], .25,
              [-90, -68, -48, -31, -15, 0, 15, 31, 48, 68, 90], [90, 118, 148, 180], "+b")
        diag_sash(m, far)
    # arms: left (+X) gets pauldron + crimson sleeve under it; right (-X) is bare skin
    for m.s in (1, -1):
        n = 3 if far else 8; D = np.linspace(-180, 180, n + 1)
        R = [(-6, .2), (10, .2), (29.5, 0)] if far else [(-8, .2), (-1, .2), (6, .2), (13, .15), (19, 0), (24.5, 0), (29.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s - A0)/(A1 - A0)) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p) - .5), "arm")
    m.s = 1; pauldron(m, far)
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

def skirt_panel(m, isl, a0, a1, hems, top, off, nv, out=.6, back=True):
    n = len(hems); T = np.linspace(0, 1, nv + 1)
    pts = [[sk(lerp(a0, a1, i/(n-1)), lerp(top, hems[i], v), off + out*v) for i in range(n)] for v in T]
    m.grid(pts, [[uv(isl, i/(n-1), v) for i in range(n)] for v in T], w_skirt, lambda p: (0, 0, p[2]), back=(lambda u, v: uv("under", u, v)) if back else None)

def ring_band(m, isl, rows, n, wf, grp=None):
    A = np.linspace(-180, 180, n + 1); m.grid([[sk(a, z(a), o) for a in A] for z, o, v in rows], [[uv(isl, .5 + a/360, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, sum(r[0](0) for r in rows)/len(rows)), grp)

def bottle(m, a, z, far):
    q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); c = np.array(sk(a, 88, 3.4)); c[2] = z
    W = w_skirt((m.s*c[0], c[1], 90)); up = nrm(np.array([0, 0, 1.]) + o*.09)
    wf = lambda p: {k if m.s > 0 else k[:-2] + ("_r" if k.endswith("_l") else "_l") if k[-2:] in ("_l", "_r") else k: v for k, v in W.items()}
    rows = [(0, 3.6, .95), (12.2, 1.5, .05)] if far else [
        (0, 0, 1), (.3, 2.8, .96), (2.4, 3.7, .78), (5.2, 3.7, .55), (7.6, 2.3, .35),
        (9.0, 1.35, .24), (10.2, 1.65, .16), (10.4, 1.25, .14), (12.0, 1.2, .03), (12.2, 0, 0)]
    lathe2(m, c, up, o, rows, 3 if far else 7, "bottle", wf)

BOT = [(40, 83.0), (76, 84.5)]        # two round flasks on each hip (4 total)
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        skirt_panel(m, "skirtf", -92, 92, [76, 77, 73, 68, 64.5], 100, .4, 1, .6, back=False)
        skirt_panel(m, "skirtb", 92, 268, [64.5, 67, 71, 74, 76], 100, .4, 1, .6, back=False)
        for m.s in (1, -1): leg(m, [88, 66, 46], 3); bottle(m, 55, 83.5, True)
        m.s = 1; return m
    zs = [102, 96, 89, 82]; A = np.linspace(-180, 180, 13)
    m.grid([[torso(a, z, -.15) for a in A] for z in zs] + [[(0, 1, 79.5)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 92 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    # Asymmetric crimson wrap skirt: right hip flap + overlapping main front drape + back drape
    skirt_panel(m, "skirtf", -96, -24, [75.0, 76.2, 77.6, 78.8], 98.5, .4, 3, .6)
    skirt_panel(m, "skirtf", -28, 96, [76.5, 74.2, 72.0, 69.8, 67.4, 65.2, 64.5], 98.5, .85, 3, .7)
    skirt_panel(m, "skirtb", 96, 264, [64.5, 65.6, 67.5, 69.8, 72.2, 74.4, 75.5], 98.5, .55, 3, .7)
    for m.s in (1, -1):
        leg(m, [88, 80, 72, 64, 57, 51, 46], 10, .15)
        for a, z in BOT: bottle(m, a, z, False)
    m.s = 1
    # Double-strap leather belt + bronze hip rings
    ring_band(m, "belt", [(lambda a: 101.2, .3, 0), (lambda a: 101.1, 1.5, .08), (lambda a: 97.0, 1.7, .92), (lambda a: 96.9, .3, 1)], 18, PEL)
    dip = lambda a: -3.2*math.exp(-((a - 25)/45)**2) - 2.4*math.exp(-((a + 150)/45)**2)
    ring_band(m, "belt", [(lambda a: 97.6 + dip(a), .4, 0), (lambda a: 97.5 + dip(a), 1.85, .1), (lambda a: 94.6 + dip(a), 1.9, .9), (lambda a: 94.5 + dip(a), .4, 1)], 18, w_skirt)
    # Bronze ring at front-right slit (-26 deg) and back-right (205 deg)
    for a, z in ((-26, 97.2), (205, 97.2)):
        q = math.radians(a); ax = (math.sin(q), -math.cos(q), .05); c = sk(a, z, 1.9)
        disc(m, c, ax, [(2.1, -.2), (2.1, .6), (1.3, .7), (0, .3)], 8, "ring", 2.1, PEL)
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
        arm(m, [27, 52.5] if far else [25, 29, 34, 40, 44.5, 47.5], 3 if far else 10, "fore", F0, F1, .22)
        if not far:
            # raised brown leather wrist strap with bronze buckle/gem clasp
            D = np.linspace(-180, 180, 11)
            m.grid([[arm_pt(s, d, o) for d in D] for s, o in ((42.0, .2), (42.3, .95), (45.2, .95), (45.5, .2))],
                   [[uv("wrist", .5 + d/360, v) for d in D] for v in (0, .1, .9, 1)], w_arm, lambda p: path(43.8))
        fist(m, far)
    m.s = 1; return m

# ---- boots: medium-brown leather boots with flared folded cuffs and crisscrossed bandage wraps
FOOT = [(8.6, 12.3, 2.9, 5.5), (7.6, 12.3, 3.9, 9), (3.5, 12.4, 4.4, 11.8), (-.8, 12.8, 4.3, 10.2), (-6, 13.5, 4.7, 7.4), (-12, 14.2, 4.8, 5.7), (-15.8, 14.5, 3.8, 4.2), (-17.2, 14.6, 2.3, 2.6)]
BZ0, BZ1 = 56.0, 12.0
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1))
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5) if far else np.linspace(-180, 180, 13)
        zs = [56.5, 34, 7] if far else [56.0, 48.0, 40.0, 28.0, 13.0]
        rows = [[leg_pt(d, z, .65) for d in D] for z in zs]; uvs = [[buv(d, z) for d in D] for z in zs]
        if not far: rows = [[leg_pt(d, 55.6, -.2) for d in D]] + rows + [[leg_pt(d, 7, .2) for d in D]]; uvs = [uvs[0]] + uvs + [[buv(d, 13.5) for d in D]]
        m.grid(rows, uvs, w_leg, lambda p: leg_c(p[2]), "b")
        # Flared folded-over leather top cuff (z = 47..57.8)
        if not far:
            crows = [
                (57.2, .3, 0),
                (57.8, 2.1, .12),
                (54.2, 2.2, .45),
                (47.8, 1.75, .92),
                (47.2, .55, 1.0)
            ]
            m.grid([[leg_pt(d, z + (.8*math.cos(math.radians(d)) if z > 52 else 0), o) for d in D] for z, o, _ in crows],
                   [[uv("cuff", abs(d)/180, v) for d in D] for _, _, v in crows], w_leg, lambda p: leg_c(52.0))
        if far:
            B = [(8.6, 12.3, 3.9, 3.0, 9.0), (-5.0, 13.4, 4.8, 3.6, 7.4), (-16.6, 14.5, 3.9, 2.9, 3.6)]; w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
            R = [[(x - a, y, 0), (x - b, y, h), (x + b, y, h), (x + a, y, 0)] for y, x, a, b, h in B]; ref = lambda p: (13.4, p[1]*.9, 2.5); m.grid(R, [[uv("foot", (8.6 - q[0])/26, v) for v in (1, .2, .2, 1)] for q in B], w, ref, "s")
            for r, u in ((R[0], .02), (R[2], .96)): m.grid([[r[0], r[1]], [r[3], r[2]]], [[uv("foot", u, 1), uv("foot", u, .3)]]*2, w, (13.4, -4, 2.5), "s")
            continue
        Q = [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; k = math.sin(min(r, math.pi/2)); sole = q in (91, 269); return (x + s*w*(1.06 if sole else k), y, 0 if sole else max(1.9, h*max(0, math.cos(r))**.62))
        w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}
        rows = [[fp(f, q) for q in Q] for f in FOOT]; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.8); uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in FOOT]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        rows = [c0(FOOT[0])] + rows + [c0(FOOT[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
    m.s = 1; return m

import mask as mask_mod
helm = lambda lod: mask_mod.helm(lod)
PIECES = {"helm_g3": helm, "armor_g3": armor, "pants_g3": pants, "gloves_g3": gloves, "boots_g3": boots}
