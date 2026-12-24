"""Styx armor set of the Mage, grade 2 (game/inspiring images/maps/3 under-labyrinth/set/mage). Body, seams, cape and skirt method from ../g1/shape.py, circlet fit from ../head/shape.py.
Centimetres on the game's skeleton, front is -Y. Everything on one side is built for her left (+X) and mirrored with Mesh.s = -1."""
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
# texture islands: wanted size in pixels; pack() places them in the 1024 atlas
SIZE = dict(tfront=(330, 360), tback=(165, 360), window=(170, 170), pplate=(240, 160), lamel=(190, 60), blade=(60, 110), hub=(84, 84), bronze=(60, 26), collar=(160, 44), arm=(100, 170), capeout=(190, 360), capein=(130, 200), panel=(130, 270), bstrip=(130, 230), over=(290, 200),
            skirt=(260, 300), under=(120, 90), belt=(230, 60), chain=(250, 34), buck=(190, 190), pelvis=(40, 32), leg=(140, 170), fore=(120, 90), plate=(120, 210), snake=(44, 220), fist=(130, 80), palm=(60, 40), finger=(50, 44), boot=(170, 230), knee=(130, 140), foot=(180, 110),
            band=(300, 60), spike=(70, 130), gem=(90, 110), gear=(100, 100), pend=(30, 60), dark=(24, 24))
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
Z1, Z0 = 142.0, 99.0
def tuv(a, z): return uv("tfront", .5 + a/180, (Z1 - z)/(Z1 - Z0))
def cuir(a, z, off=0):        # one smooth breastplate over the bust
    q = math.radians(a); w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; x = (w + off)*math.copysign(abs(s)**.92, s); y = yc - ((yc - f) if c > 0 else (b - yc))*math.copysign(abs(c)**.85, c) - off*c
    if c > 0: y -= 4.3*math.exp(-(max(abs(x) - 5, 0)/4.0)**2 - ((z - 122)/(4.4 if z < 122 else 5.2))**2)*c**.3
    return (x, y, z)
def cshell(m, rows, FA, BA, grp):        # rows: z, offset, how far the point in front hangs down
    zz = lambda r, a: r[0] - r[2]*max(0, 1 - min(a, 360 - a if a > 180 else abs(a))/42)
    for A, f in ((FA, tuv), (BA, lambda a, z: uv("tback", (180 - a)/90, (Z1 - z)/(Z1 - Z0))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, (Z1 - z)/(Z1 - Z0)))):
        m.grid([[cuir(a, zz(r, abs(a) if a <= 180 else a), r[1]) for a in A] for r in rows], [[f(a, zz(r, abs(a) if a <= 180 else a)) for a in A] for r in rows], w_tor, lambda p: (0, 0, p[2]), grp)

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

def gearring(m, c, ax, teeth, r, r0, h, isl, wf, inner=()):        # one solid ring with its teeth; inner: rows of radius, height towards the middle
    ax = nrm(ax); u = nrm(np.cross([0, 0, 1.], ax)); v = np.cross(ax, u); c = np.array(c); O = []
    for i in range(teeth): O += [(2*math.pi*(i + d)/teeth, k) for d, k in ((-.30, r0), (-.19, r), (.19, r), (.30, r0))]
    O.append((O[0][0] + 2*math.pi, r0)); P = lambda t, k, z: tuple(c + ax*z + (u*math.sin(t) + v*math.cos(t))*k); U = lambda t, k: uv(isl, .5 + .5*math.sin(t)*k/r, .5 - .5*math.cos(t)*k/r)
    m.grid([[P(t, k, 0) for t, k in O], [P(t, k, h) for t, k in O]], [[uv("bronze", .5, .85)]*len(O), [uv("bronze", .5, .5)]*len(O)], wf, tuple(c), flat=True)
    m.grid([[P(t, k, h) for t, k in O]] + [[P(t, q, z) for t, k in O] for q, z in inner], [[U(t, k) for t, k in O]] + [[U(t, q) for t, k in O] for q, z in inner], wf, tuple(c - ax*5))
def lathe2(m, c, up, front, rows, n, isl, wf):        # rows: height, radius, v; the middle of the island looks to "front"
    c, up = np.array(c, float), nrm(up); a = np.array(front, float); a = nrm(a - up*a.dot(up)); b = np.cross(up, a); A = np.linspace(-180, 180, n + 1)
    m.grid([[tuple(c + up*h + (a*math.cos(math.radians(d)) + b*math.sin(math.radians(d)))*r) for d in A] for h, r, v in rows], [[uv(isl, .5 + d/360, v) for d in A] for h, r, v in rows], wf, lambda p: tuple(c + up*np.dot(np.array(p) - c, up)*.99))
PD = [100, 82, 54, 27, 0, -27, -54, -82, -100]        # round the arm: front .. back
W_P = lambda p: {"clavicle_l": .7, "upperarm_l": .3}
def wrap(m, isl, rows, D, wf, s0, s1, lip=.5):        # plate over the arm. rows: place along the arm, distance from the arm, how far round (1 = all); the ends go down to the sleeve
    e = max(abs(d) for d in D); O = lambda d, o: lip if abs(d) == e else o
    m.grid([[arm_pt(s, d*k, O(d, o)) for d in D] for s, o, k in rows], [[uv(isl, .5 - d/2/e, (s - s0)/(s1 - s0)) for d in D] for s, o, k in rows], wf, lambda p: path(arm_s(p)))
LAM = [("lamel", 7.2, .5), ("lamel", 11.4, .85)]        # two smaller plates below, further down they follow the arm more
def pauldron(m, far):
    if far:
        D = [95, 0, -95]; wrap(m, "pplate", [(-5.2, 4.0, .75), (9.0, 4.9, 1)], [95, 45, -45, -95], W_P, -6, 9.2); wrap(m, "lamel", [(9, 3, 1), (16.8, 3.4, 1)], D, lambda p: {"clavicle_l": .3, "upperarm_l": .7}, 9, 17)
    else:
        wrap(m, "pplate", [(-5.0, .4, .7), (-5.6, 3.9, .7), (-4.5, 3.1, .8), (-1, 3.9, .92), (3, 4.2, 1), (6.6, 4.1, 1), (8.8, 6.1, 1), (8.4, .4, 1)], PD, W_P, -6, 9.2)
        for isl, s, k in LAM: wrap(m, isl, [(s, 2.9, 1), (s + 3.8, 2.8 - k*.3, 1), (s + 5.6, 4.7 - k*.6, 1), (s + 5.2, .4, 1)], PD, lambda p, k=k: {"clavicle_l": 1 - k, "upperarm_l": k}, s, s + 5.8)
    # upright blade between neck and shoulder
    b, t = np.array([12.6, -1.2, 134.0]), np.array([14.6, -1.6, 147.5]); L = [(0, 4.2, 1.5), (1, 0, 0)] if far else [(0, 4.0, 1.5), (.33, 3.9, 1.6), (.66, 2.4, 1.1), (1, 0, 0)]; P = []
    for v, h, k in L: c = b + (t - b)*v + np.array([-1.3*math.sin(math.pi*v), 0, 0]); P.append([tuple(c + np.array(q)) for q in ((0, -h, 0), (k, 0, 0), (0, h, 0), (-k, 0, 0), (0, -h, 0))])
    m.grid(P, [[uv("blade", u, 1 - v) for u in (0, .5, 1, .5, 0)] for v, h, k in L], lambda p: {"clavicle_l": .6, "spine_05": .4}, lambda p: tuple(b + (t - b)*(p[2] - 134)/13.5))
def hub(m, c, ax, r, h, isl, wf, n=8):        # raised round plate with a painted gear
    ax = nrm(ax); u = nrm(np.cross([0, 0, 1.], ax)); v = np.cross(ax, u); c = np.array(c); D = [(math.sin(2*math.pi*(i + .5)/n), math.cos(2*math.pi*(i + .5)/n)) for i in range(n + 1)]; P = lambda k, z: [tuple(c + ax*z + (u*x + v*y)*k) for x, y in D]; U = lambda k: [uv(isl, .5 + .5*x*k, .5 - .5*y*k) for x, y in D]
    m.grid([P(r, 0), P(r, h)], [[uv("bronze", .5, .8)]*len(D)]*2, wf, tuple(c)); m.grid([P(r, h), P(0, h*1.35)], [U(1), U(0)], wf, tuple(c - ax*4))
HEMC = [27, 36, 31, 41, 36, 46, 39, 47, 37, 43, 32, 38, 28]        # torn lower edge of the cape
CY = [(28, 31.5), (35, 30.4), (50, 28), (69, 24.6), (90, 20), (102, 17), (112, 14.7), (122, 12.6), (130, 11.0), (134.5, 9.6)]
def cape(m, far):
    n = 4 if far else 12; U = np.linspace(-1, 1, n + 1); H = [27, 41, 38, 41, 28] if far else HEMC; T = [134, 100, None] if far else [134, 129, 121, 109, 92, 72, 52, None]
    def pt(u, z, i):
        a = abs(u); q = (134 - z)/106; W = lerp(12.6, 31.5, max(q, 0)**.85); top = 1 - q; y = ip(CY, z) - 3.4*a*a*(1 - .5*q) + (0 if far else 1.8*q*math.cos(i*math.pi/2 + .6)); return (u*W, y, z - (2.6*(1 - a*a) if z == 134 else 0))
    R = [[pt(u, H[i] if z is None else z, i) for i, u in enumerate(U)] for z in T]; w = lambda p: (lambda k: {"spine_05": 1 - k, "spine_02": k})(.45*sst(125, 85, p[2])); zs = [38 if z is None else z for z in T]
    m.grid(R, [[uv("capeout", abs(u), (134 - p[2])/107) for u, p in zip(U, r)] for r in R], w, lambda p: (p[0], p[1] - 10, p[2]), back=lambda u, v: uv("capein", abs(2*u - 1), (134 - np.interp(v, np.linspace(0, 1, len(zs)), zs))/96))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: cshell(m, [(100, .4, 0), (121, 1.2, 0), (132, 1.0, 0), (141.6, 0, 0)], [-90, -30, 30, 90], [90, 180], "+t")
    else:
        cshell(m, [(100, .4, 0), (103.5, .3, 0), (107.5, .1, 0), (111.6, .1, 3.4), (111.5, 1.4, 3.4), (114.6, 1.3, 1), (118, 1.2, 0), (121.5, 1.2, 0), (125, 1.2, 0), (128.4, 1.2, 0), (131.4, 1.3, 0), (134.2, 1.4, 0), (136.4, 1.2, 0), (137.4, .3, 0), (139.4, 0, 0), (141.6, 0, 0)],
               [-90, -70, -52, -35, -18, 0, 18, 35, 52, 70, 90], [90, 115, 148, 180], "+v")
        A = np.linspace(20, 340, 11); R = [(137.4, 6.2, 6.0), (141.2, 5.6, 5.7), (144.6, 6.0, 6.2)]; m.grid([[(w*math.sin(math.radians(a)), 1.6 - d*math.cos(math.radians(a)), z - .8*math.cos(math.radians(a))*(z > 142)) for a in A] for z, w, d in R[::-1]], [[uv("collar", (180 - abs(180 - a) - 20)/160, v) for a in A] for v in (0, .5, 1)], lambda p: {"neck_01": .6, "spine_05": .4}, (0, 1.6, 141), back=DARK)
        gearring(m, (0, cuir(0, 120.4, 1.2)[1] + 2.6, 120.4), (0, -1, .03), 8, 5.7, 4.75, 3.7, "window", lambda p: w_tor((0, 0, 120)), [(3.5, 4.1), (0, 4.5)])
    if far: y = cuir(0, 120.4, 1.2)[1]; D = [(math.sin(x), math.cos(x)) for x in np.linspace(0, 2*math.pi, 7)]; m.grid([[(5.2*x, y - .8, 120.4 + 5.2*z) for x, z in D], [(0, y - 1.7, 120.4)]*7], [[uv("window", .5 + .44*x, .5 - .44*z) for x, z in D], [uv("window", .5, .5)]*7], lambda p: w_tor((0, 0, 120)), (0, 0, 120))
    cape(m, far)
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 4 if far else 9); R = [(10, .3), (28.5, 0)] if far else [(-5, .3), (0, .3), (7, .3), (15, .3), (19.4, .45), (19.41, 0), (24.8, 0), (28.5, 0)]
        m.grid([[arm_pt(s, d, o) for d in D] for s, o in R], [[uv("arm", .5 + d/360, (s + 5)/35) for d in D] for s, o in R], w_arm, lambda p: path(arm_s(p)), "arm"); pauldron(m, far)
        if not far:
            for a, k in ((50, -1), (131, 1)): p = np.array(cuir(a, 129.2, 1.0)); hub(m, p, (.45, k, .12), 2.7, 1.5, "hub", lambda p: {"spine_05": .7, "clavicle_l": .3})
    m.v = [(x, y, 137.5 + (z - 137.5)*.5) if z > 137.5 and abs(x) < 8.5 and abs(y) < 9 else (x, y, z) for x, y, z in m.v]      # a low collar as in ../g1: the neck shows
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
SK = [(16, 26.8, -14.0, 20.0), (35, 25.4, -14.0, 18.6), (50, 23.6, -13.7, 16.8), (66, 21.4, -13.0, 14.8), (80, 19.2, -11.9, 13.2), (90, 17.4, -10.8, 12.1), (96, 16.3, -10.2, 11.2), (102, 13.2, -9.8, 8.5), (106, 11.6, -9.7, 6.8)]
def sk(a, z, off=0): w, f, b = (ip(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*s, yc - ((b - f)/2 + off)*c, z)
def w_skirt(p):
    k = .62*sst(95, 70, p[2]); l = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
PEL = lambda p: {"pelvis": 1.0}
def sheet(m, isl, R, f, back=None): m.grid([[sk(*q) for q in r] for r in R], [[uv(isl, *f(i/(len(r) - 1), q)) for i, q in enumerate(r)] for r in R], w_skirt, lambda p: (0, 0, p[2]), back=(lambda u, v: uv(back, u, v)) if back else None)       # R: rows of (angle, z, offset)
HEMS = [22, 30, 26, 34, 29, 35, 30, 37, 33, 27]; SKT, SKH = 97, 76
def skirt(m, far):        # one half: from the open front edge round to the slit at the back
    H = [22, 32, 28] if far else HEMS; V = [0, 1] if far else [0, .3, .6, .84, 1]; n = len(H) - 1; R = []
    for v in V: R.append([(lerp(lerp(38, 72, v**1.1), 180 - 9*sst(.55, 1, v), i/n), H[i] if v == 1 else lerp(102 if far else SKT, 30, v), .2 + (0 if far else 1.0*v*math.cos(i*math.pi/2 + .5)*(i < n - 1))) for i in range(n + 1)])
    sheet(m, "skirt", R, lambda u, q: (u, (SKT - q[1])/SKH), "under")
OVA = [20, 34, 52, 72, 92, 112, 132, 148, 160]; OVZ = [90, 79, 68, 60.5, 55, 59, 66, 76, 86]        # the short skirt on top: its lower edge sweeps round her side
def over(m, far):
    k = [0, 4, 8] if far else range(9); sheet(m, "over", [[(lerp(lerp(24, 154, (OVA[i] - 20)/140), OVA[i], v), lerp(102 if far else 98, OVZ[i], v), 1.5 + .9*v) for i in k] for v in ([0, 1] if far else [0, .5, 1])], lambda u, q: ((q[0] - 20)/140, (98 - q[1])/45), None if far else "under")
PF, PB = [50, 42, 47, 36, 46, 41, 51], [60, 57, 51, 46, 51, 57, 60]
def strip(m, isl, mid, h0, h1, H, off, V, Hh, back):
    n = len(H) - 1; sheet(m, isl, [[(mid + (2*i/n - 1)*lerp(h0, h1, v), H[i] if v == 1 else lerp(98 if n > 2 else 102, 52, v), off + .5*v) for i in range(n + 1)] for v in V], lambda u, q: (u, (98 - q[1])/Hh), back)
def ring(m, isl, rows, A, wf): m.grid([[sk(a, z(a), o) for a in A] for z, o, v in rows], [[uv(isl, (abs(a) if a <= 180 else 360 - a)/180, v) for a in A] for z, o, v in rows], wf, lambda p: (0, 0, rows[0][0](0) - 2))
def pants(lod):
    m = Mesh(); far = lod == 2
    if far:
        strip(m, "panel", 0, 34, 18, [50, 38, 50], .4, [0, 1], 64, None)
        for m.s in (1, -1): skirt(m, True); over(m, True); leg(m, [88, 66, 47], 3)
        m.s = 1; y = sk(0, 97.4)[1] - 2.8; m.grid([[(x*5.6, y, 97.4 + z*5.6) for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 1))], [(0, y - .6, 97.4)]*5], [[uv("buck", .5 + .45*x, .5 - .45*z) for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 1))], [uv("buck", .5, .5)]*5], PEL, (0, 0, 97.4)); return m
    A = np.linspace(-180, 180, 13); zs = [103, 97, 90, 83]; m.grid([[torso(a, z, -.05) for a in A] for z in zs] + [[(0, 1, 80)]*len(A)], [[uv("pelvis", abs(a)/180, (103 - z)/23) for a in A] for z in zs + [80]], lambda p: w_tor(p) if p[2] > 93 else {"pelvis": 1.0}, lambda p: (0, 1, 92), "+p")
    strip(m, "panel", 0, 31, 17, PF, .5, [0, .25, .5, .75, .9, 1], 64, "under"); strip(m, "bstrip", 180, 34, 19, PB, 1.4, [0, .33, .66, 1], 54, None)
    for m.s in (1, -1):
        skirt(m, False); over(m, False); leg(m, [92, 84, 75, 66, 58, 52, 46], 10)
        for i in (0, 1, 2):        # bronze blades on the hem
            c = np.array(sk(lerp(72, 171, i/9), HEMS[i], .2 + math.cos(i*math.pi/2 + .5))); W = w_skirt((m.s*c[0], c[1], c[2])); W = {(b[:-2] + ("_r" if b.endswith("_l") else "_l") if m.s < 0 and b[-2:] in ("_l", "_r") else b): x for b, x in W.items()}
            lathe2(m, c, (0, 0, 1), (c[0], c[1], 0), [(1.6, .25, 0), (-2.0, 1.15, .4), (-6.6, 0, 1)], 3, "pend", lambda p, W=W: W)
    m.s = 1; A = np.linspace(-180, 180, 17); up = lambda a: 1.4*(1 - math.cos(math.radians(a)))/2
    ring(m, "belt", [(lambda a: 102.0 + up(a), .2, 0), (lambda a: 101.8 + up(a), 1.7, .04), (lambda a: 95.6, 2.5, .96), (lambda a: 95.4, .8, 1)], A, PEL)
    A = [8, 24, 44, 66, 90, 114, 136, 156, 172]; z = lambda a: ip([(8, 92.5), (24, 88.6), (44, 85.8), (66, 84.6), (90, 84.4), (114, 84.8), (136, 86), (156, 88.6), (172, 92.5)], a)
    for m.s in (1, -1): ring(m, "chain", [(lambda a: z(a) + 1.5, 1.6, 0), (z, 3.3, .5), (lambda a: z(a) - 1.5, 1.8, 1)], A, w_skirt)
    m.s = 1; y = sk(0, 97.4, 2.2)[1] + .5; gearring(m, (0, y, 97.4), (0, -1, .04), 10, 6.4, 5.3, 2.0, "buck", PEL, [(3.95, 2.5), (0, 2.9)]); hub(m, sk(180, 98, 2.0), (0, 1, .04), 4.3, 1.4, "gear", PEL); return m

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
    A = np.linspace(0, 360, 5 if far else 9); H = [-3.6, 3.6] if far else [-3.9, -3.2, -1.9, -1.6, 0, .3, 1.9, 2.2, 3.4, 3.9]; pts, uvs = [], []
    for h in H:
        k = .8 if abs(h) > 3.6 and not far else .93 if h in (-1.6, .3, 2.2) else 1; pts.append([tuple(G + DD*h + (-PS*2.75*math.cos(math.radians(a)) + FP*3.0*math.sin(math.radians(a)))*k) for a in A]); uvs.append([uv("fist", a/360, (h + 4)/8) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]; m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [WR - FF*1, WR + FF*1.6, G - FP*1.6 - PS*.4], [(2.35, 2.3), (2.7, 2.0), (3.6, 2.1)], 8, "palm", HAND, cap=False)
    tube(m, [G + DD*2.6 - FP*2.2 + PS*.8, G + DD*3.6 - FP*.2 + PS*2.6, G + DD*2.8 + FP*2.0 + PS*3.0], [(1.1, 1.1), (1.0, 1.0), (.75, .75)], 6, "finger", HAND)
def plate(m):       # bronze plate, pointed towards the elbow
    U = [-1, -.95, -.5, 0, .5, .95, 1]; V = (0, .12, .35, .7, 1); S0 = lambda u: 26.2 - 3.6*(1 - abs(u)); S1 = lambda u: 44.4 + 1.6*(1 - abs(u))
    P = [[arm_pt(lerp(S0(u), S1(u), v), u*(78 if v > .05 else 64), .1 if abs(u) == 1 else lerp(1.7, .9, sst(0, .4, v)) + .8*sst(.75, 1, v) + .3*(1 - abs(u))) for u in U] for v in V]; m.grid(P, [[uv("plate", .5 + u/2, (lerp(S0(u), S1(u), v) - 22.4)/23.8) for u in U] for v in V], w_arm, lambda p: path(arm_s(p)))
    for r, S, k, q in ((P[0], S0, 64, 6), (P[-1], S1, 78, -6)): m.grid([r, [arm_pt(S(u), u*k, .05) for u in U]], [[uv("bronze", .5, .92)]*7]*2, w_arm, lambda p, q=q: path(arm_s(p) + q))
SN = [(45.6, -100, .35), (44.6, -40, .6), (43.0, 20, .8), (41.2, 80, .9), (39.2, 140, .95), (37.0, 200, .95), (34.9, 262, .95), (33.0, 312, .95), (31.2, 350, .95), (29.4, 372, .9), (27.9, 384, .95), (26.0, 394, 1.2), (24.2, 401, .6)]
def snake(m):        # tail at the wrist, once round the arm, the head lies on the plate below the elbow
    C = []
    for s, d, r in SN: q = abs((d + 180) % 360 - 180); on = sst(86, 70, q); C.append(np.array(arm_pt(s, d, lerp(.35, 1.45, on) + r*.55 + (.15 if s < 27 else 0))))
    pts, uvs = [], []
    for i, (s, d, r) in enumerate(SN): t = nrm(C[min(i+1, len(C)-1)] - C[max(i-1, 0)]); o = nrm(C[i] - path(s)); o = nrm(o - t*o.dot(t)); b = np.cross(t, o); w = r*(1.45 if s == 26.0 else 1.15 if s in (27.9, 24.2) else 1); h = min(r, .85); pts.append([tuple(C[i] + o*h*y + b*w*x) for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 1))]); uvs.append([uv("snake", u, 1 - i/(len(SN) - 1)) for u in (.5, 1, .5, 0, .5)])
    pts.append([tuple(C[-1] + nrm(C[-1] - C[-2])*.5)]*5); uvs.append([uv("snake", u, 0) for u in (.5, 1, .5, 0, .5)]); m.grid(pts, uvs, w_arm, lambda p: tuple(min(C, key=lambda q: np.linalg.norm(q - np.array(p)))))
F0, F1 = 23.5, 45.5
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        arm(m, [25, 45.5] if far else [23.5, 27, 34, 40, 45.5], 3 if far else 8, "fore", F0, F1, .2)
        if not far: plate(m); snake(m)
        fist(m, far)
    m.s = 1; return m

# ---- boots
BZ0, BZ1 = 49.0, 7.0
FOOT = [(8.6, 12.3, 2.2, 5.5), (7.4, 12.3, 3.3, 9), (3.5, 12.4, 3.8, 11.8), (-.8, 12.7, 3.7, 9.6), (-5, 13.2, 3.9, 7.0), (-9, 13.8, 4.3, 5.4), (-13, 14.3, 4.0, 4.4), (-16, 14.6, 2.9, 3.3), (-17.4, 14.8, 1.4, 2.2)]
def boots(lod):
    m = Mesh(); far = lod == 2; buv = lambda d, z: uv("boot", abs(d)/180, (BZ0 - z)/(BZ0 - BZ1)); CALF = lambda p: {"calf_l": 1.0}
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 11); R = [(48.5, .9), (8, .5)] if far else [(48.3, -.3), (48.6, 1.3), (43.4, 1.3), (43.2, .6), (35, .6), (26, .6), (17, .6), (8, .3)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in R], [[buv(d, z) for d in D] for z, o in R], w_leg, lambda p: leg_c(p[2]), "b")
        if not far:
            U = [-1, -.5, 0, .5, 1]; ZT = lambda u: 55.5 - 7.5*abs(u); ZB = lambda u: 38.0 + 6.4*abs(u); G = [[leg_pt(u*66, lerp(ZT(u), ZB(u), v), .5 if abs(u) == 1 else 1.4 + 1.3*(1 - abs(u)) + .5*math.sin(math.pi*v)) for u in U] for v in (0, .35, .7, 1)]        # knee point: one bronze diamond on the shin bone
            m.grid(G, [[uv("knee", .5 + u/2, (56 - lerp(ZT(u), ZB(u), v))/19) for u in U] for v in (0, .35, .7, 1)], CALF, lambda p: leg_c(46))
            for r, z, q in ((G[0], ZT, 44), (G[-1], ZB, 56)): m.grid([r, [leg_pt(u*66, z(u), .3) for u in U]], [[uv("bronze", .5, .92)]*5]*2, CALF, lambda p, q=q: leg_c(q))
            c = leg_c(10.5); gearring(m, (c[0] + 3.4, c[1] - .4, 10.3), (1, 0, .05), 8, 3.4, 2.7, 1.4, "gear", lambda p: {"foot_l": .6, "calf_l": .4}, [(0, 1.7)]); hub(m, (c[0] + 4.8, c[1] - .4, 10.3), (-1, 0, -.05), 2.8, 1.3, "bronze", lambda p: {"foot_l": .6, "calf_l": .4})
        F = [FOOT[i] for i in (1, 3, 6, 8)] if far else [FOOT[i] for i in (0, 1, 2, 3, 4, 6, 7, 8)]; Q = [0, 90, 270, 360] if far else [0, 38, 72, 90, 91, 269, 270, 288, 322, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1; lo = 1.6 if -4.5 < y < 1 else 0; k = math.sin(min(r, math.pi/2)); return (x + s*w*(k if q not in (91, 269) else 1.0), y, max(1.7, h*max(0, math.cos(r))**.75) if q not in (91, 269) else lo)
        w = lambda p: {"foot_l": 1 - sst(-6.5, -11.5, p[1])*.9, "ball_l": sst(-6.5, -11.5, p[1])*.9}; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.84); rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (8.6 - f[0])/26, fv(q)) for q in Q] for f in F]; c0 = lambda f: [(f[1], f[0], 1.5)]*len(Q)
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (13, p[1]*.8, 2.5))
    m.s = 1; return m

# ---- circlet: outside the hair of ../head (its largest radius round the axis x 0, y 1.95 at these heights, measured there), so it neither sinks in nor floats
HEAD = lambda p: {"head": 1.0}
#      angle, radius, lower edge, upper edge
CIR = [(0, 13.15, 157.3, 164.6), (12, 13.2, 158.9, 163.4), (28, 13.6, 160.0, 163.3), (45, 13.1, 160.2, 163.0), (63, 12.2, 160.2, 162.9), (81, 11.7, 160.1, 162.8), (105, 11.85, 159.9, 162.3), (135, 12.2, 159.4, 161.7), (180, 12.25, 158.7, 160.8)]
def cir(a, z, o=0): r = ip(CIR, abs(a)) + o; q = math.radians(a); return (r*math.sin(q), 1.95 - r*math.cos(q), z)
SPK = [(0, 163.4, 180.0, 2.1, 0, .6), (33, 162.4, 173.6, 1.75, 2.2, .2), (-33, 162.4, 173.6, 1.75, 2.2, .2), (62, 162.0, 169.4, 1.5, 3.4, .1), (-62, 162.0, 169.4, 1.5, 3.4, .1)]        # angle, foot, tip, half width, lean outwards
def helm(lod):
    m = Mesh(); far = lod == 2; T = [CIR[i] for i in (0, 2, 4, 8)] if far else CIR
    A = [-r[0] for r in T[:0:-1]] + [r[0] for r in T]; lo, hi = (lambda a: ip(CIR, abs(a), 2)), (lambda a: ip(CIR, abs(a), 3)); u = lambda a: abs(a)/180; ref = lambda p: (0, 1.95, p[2])
    if far: m.grid([[cir(a, hi(a)) for a in A], [cir(a, lo(a)) for a in A]], [[uv("band", u(a), v) for a in A] for v in (0, 1)], HEAD, ref)
    else:
        m.grid([[cir(a, hi(a), .35) for a in A], [cir(a, lo(a), .35) for a in A]], [[uv("band", u(a), v) for a in A] for v in (.02, .98)], HEAD, ref)
        for z, k in ((hi, -5), (lo, 5)): m.grid([[cir(a, z(a), .35) for a in A], [cir(a, z(a), -.75) for a in A]], [[uv("bronze", .5, .35)]*len(A)]*2, HEAD, lambda p, k=k: (p[0], p[1], p[2] + k))
    for a, z0, z1, w, lean, tl in SPK:
        q = math.radians(a); o, t = np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0]); b = np.array(cir(a, z0, .1)); e = b + o*lean + np.array([0, 0, z1 - z0]); L = [(0, w, .8), (1, 0, 0)] if far else [(0, w*.95, .75), (.2, w*.7, .8), (.3, w*1.15, .95), (1, 0, 0)]
        P = [[tuple(b + (e - b)*v + t*x*k + o*y*d) for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1), (-1, 0))] for v, k, d in L]; m.grid(P, [[uv("spike", x, 1 - v) for x in (0, .5, 1, .5, 0)] for v, k, d in L], HEAD, lambda p: tuple(b + (e - b)*(p[2] - z0)/(z1 - z0)))
    G = lambda x, z, d: (x, -11.2 - .35 - d, z); O = [(1.55*math.sin(k), 161.0 + 2.1*math.cos(k)) for k in np.linspace(0, 2*math.pi, 5 if far else 9)]; U = lambda x, z: uv("gem", .5 + x/4.2, .5 - (z - 161)/5.4)       # the stone
    if not far: m.grid([[G(x*1.32, 161 + (z - 161)*1.27, 0) for x, z in O], [G(x, z, .85) for x, z in O]], [[U(x*1.32, 161 + (z - 161)*1.27) for x, z in O], [U(x, z) for x, z in O]], HEAD, (0, 0, 161))
    m.grid([[G(x, z, .85 if not far else .2) for x, z in O], [G(0, 161, 1.5)]*len(O)], [[U(x, z) for x, z in O], [U(0, 161)]*len(O)], HEAD, (0, 0, 161))
    if not far:
        for m.s in (1, -1): p = cir(84, 161.4, .2); gearring(m, p, (1, -.1, 0), 6, 2.7, 2.1, 1.1, "gear", HEAD, [(0, 1.4)])
    m.s = 1; return m
PIECES = {"helm_g2": helm, "armor_g2": armor, "pants_g2": pants, "gloves_g2": gloves, "boots_g2": boots}
