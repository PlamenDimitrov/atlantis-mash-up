"""The Mage's two staffs, traced from warrior/image_e7b1cf01.jpg. Built standing up: x sideways, y depth (front is -y), z along the staff
with 0 in the middle of the grip, foot at -60, tip at +75; place() puts them in the right hand. Mesh class from ../g0/shape.py."""
import math
import numpy as np
def lerp(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
ISL = dict(branch=(8, 8, 100, 240), wood=(124, 8, 100, 496), shaft=(240, 8, 100, 496), horn=(356, 8, 148, 120), gold=(356, 144, 148, 40), cry=(356, 200, 148, 148), vio=(356, 364, 60, 60), knob=(8, 264, 100, 80))
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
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


G, D = np.array([-41.98, -18.95, 97.7]), nrm((.3924, -.5409, .7439)); E2 = nrm(np.array([0, 1, 0]) - D*D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1*p[0] + E2*p[1] + D*p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}
def catmull(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)
def tube(m, pts, rings, n, isl, flat=False, v0=0, v1=1):       # pts: x, y, z, radius
    q = catmull(pts, rings); up = np.array([0, -1, 0]); rows, uvs = [], []
    for i, c in enumerate(q):
        t = nrm(q[min(i+1, rings-1)][:3] - q[max(i-1, 0)][:3]); a = nrm(up - t*up.dot(t)); b = np.cross(t, a); rows.append([tuple(c[:3] + (a*math.cos(2*math.pi*k/n) + b*math.sin(2*math.pi*k/n))*max(c[3], .02)) for k in range(n + 1)]); uvs.append([uv(isl, k/n, lerp(v0, v1, i/(rings-1))) for k in range(n + 1)])
    m.grid(rows, uvs, HAND, lambda p: min(q, key=lambda c: np.linalg.norm(c[:3] - np.array(p)))[:3], flat=flat)
def lathe(m, rows, n, vf, isl, flat=False):       # rows: z, radius
    A = [2*math.pi*k/n - math.pi for k in range(n + 1)]; m.grid([[(r*math.sin(a), -r*math.cos(a), z) for a in A] for z, r in rows], [[uv(isl, .5 + (k/n - .5), vf(z)) for k in range(n + 1)] for z, r in rows], HAND, lambda p: (0, 0, p[2]), flat=flat)
def ring(m, c, axis, r, h, n=8, w=.5):         # gold band round the point c
    c, t = np.array(c, float), nrm(axis); a = nrm(np.cross(t, (0, .9, .3))); b = np.cross(t, a); P = lambda s, q: [tuple(c + t*s + (a*math.cos(2*math.pi*k/n) + b*math.sin(2*math.pi*k/n))*q) for k in range(n + 1)]
    m.grid([P(-h, r - w), P(-h*.8, r), P(h*.8, r), P(h, r - w)], [[uv("gold", k/n, v) for k in range(n + 1)] for v in (0, .1, .9, 1)], HAND, tuple(c))
def crystal(m, base, tip, r, wide=.6, n=6, isl="cry", low=.62, turn=0.0):       # facets: base ring, widest ring, point
    base, tip = np.array(base, float), np.array(tip, float); t = nrm(tip - base); a = nrm(np.array([0, -1, 0]) + t*t[1]); b = np.cross(t, a); L = np.linalg.norm(tip - base); P = lambda s, q: [base + t*L*s + (a*math.cos(2*math.pi*(k + turn)/n) + b*math.sin(2*math.pi*(k + turn)/n))*q for k in range(n)]; lo, hi, B = P(0, r*low), P(wide, r), base - t*0; mid = base + t*L*.5
    U = lambda k, s, v: uv(isl, (k % 6 + .06 + .88*s)/6, v)
    for k in range(n):
        j = (k + 1) % n; n0 = len(m.f); I = [m.vert(tuple(p), {"hand_r": 1.0}, f"c{len(m.f)}") for p in (lo[k], lo[j], hi[j], hi[k], tip)]; m.tri(I[:3], [U(k, 0, 1), U(k, 1, 1), U(k, 1, 1 - wide)], True); m.tri([I[0], I[2], I[3]], [U(k, 0, 1), U(k, 1, 1 - wide), U(k, 0, 1 - wide)], True); m.tri([I[3], I[2], I[4]], [U(k, 0, 1 - wide), U(k, 1, 1 - wide), U(k, .5, 0)], True)
        for i in range(n0, len(m.f)):
            A, B2, C = (np.array(m.v[x]) for x in m.f[i])
            if np.cross(B2 - A, C - A).dot((A + B2 + C)/3 - mid) < 0: m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

w0 = lambda X, Y, d=0, r=17.5: ((X - 230)*.058, d, 43 + (640 - Y)*.058, r*.058)
def weapon_g0(lod):
    m = Mesh(); far = lod == 2; n = 3 if far else 5
    A = [w0(223, 109, 0, 15), w0(292, 150, .3), w0(309, 215, 1.0), w0(290, 285, 1.0), w0(232, 352, -1.0), w0(178, 408, .9), w0(168, 455, .5), w0(190, 515, .1, 19), w0(222, 610, 0, 17)]; B = [w0(230, 262, 0, 16), w0(192, 236, -.6), w0(143, 247, -.9), w0(119, 300, -.2), w0(143, 358, .2), w0(192, 410, -.9), w0(222, 460, -.6, 19), w0(228, 545, -.3, 23)]
    MA = [(-x, -y if 1 < i < 5 else y, z, r) for i, (x, y, z, r) in enumerate(A)]; MB = [(-x, y if i < 5 else y, z, r) for i, (x, y, z, r) in enumerate(B)]
    MA[5] = (MA[5][0], .9, *MA[5][2:]); A[2] = (A[2][0], -1.0, *A[2][2:]); MA[2] = (MA[2][0], 1.0, *MA[2][2:]); B[2] = (B[2][0], -.9, *B[2][2:]); MB[2] = (MB[2][0], .9, *MB[2][2:])
    for P in (A, MA): tube(m, P, 6 if far else 15, n, "branch")
    for P in (B, MB): tube(m, P, 5 if far else 13, n, "branch")
    V = lambda z: (52 - z)/112
    lathe(m, [(49, 1.9), (42, 1.75), (-54, 1.6), (-60, .3)] if far else [(50, 1.2), (48, 2.0), (45, 1.95), (43, 1.8), (42.8, 2.3), (42, 2.5), (41.2, 2.3), (41, 1.75), (8.2, 1.62), (8, 1.85), (-8, 1.85), (-8.2, 1.62), (-51, 1.7), (-51.2, 2.2), (-52, 2.4), (-52.8, 2.2), (-53, 1.8), (-55.5, 2.35), (-60, .1)], 4 if far else 8, V, "wood"); return place(m)
w1 = lambda X, Y, d=0, r=0: ((X - 622)*.0625, d, 75 - (Y - 83)*.0625, r*.0625)
def weapon_g1(lod):
    m = Mesh(); far = lod == 2; c = lambda b, t, r, **k: crystal(m, w1(*b)[:3], w1(*t)[:3], r*.0625, **k)
    c((622, 420, 0), (625, 83, 0), 64, wide=.58, n=4 if far else 6); c((655, 410, .3), (728, 203, .2), 34, n=3 if far else 6, wide=.62); c((585, 410, .3), (520, 233, .2), 30, n=3 if far else 6, wide=.62)
    if not far: c((640, 400, -2.6), (650, 272, -4.2), 27, n=6, wide=.55, turn=.5); c((590, 400, -2.4), (548, 318, -4.2), 21, n=5, wide=.55); c((620, 410, 2.4), (660, 215, 4.6), 32, n=6); c((600, 410, 2.4), (560, 250, 4.2), 28, n=5)
    H1 = [w1(556, 526, -2.6, 1), w1(537, 470, -3.0, 16), w1(556, 415, -3.3, 26), w1(620, 392, -3.4, 33), w1(695, 382, -2.4, 36), w1(752, 342, -.6, 35), w1(772, 285, .2, 25), w1(806, 236, .4, 1)]
    H2 = [w1(640, 470, 2.4, 14), w1(585, 425, 3.4, 26), w1(530, 398, 1.6, 27), w1(497, 355, .2, 24), w1(486, 310, 0, 17), w1(484, 268, 0, 2)]; H3 = [w1(600, 470, 2.0, 12), w1(650, 420, 4.4, 26), w1(620, 360, 5.6, 22), w1(600, 300, 6.4, 1)]
    for P, k in ((H1, 10), (H2, 8)) + (() if far else ((H3, 5),)): tube(m, P, 5 if far else k, 3 if far else 6, "horn")
    V = lambda z: (55 - z)/108
    if far: lathe(m, [(54, 2.2), (45, 2.6), (43, 1.7), (-50, 1.7), (-51, 2.8)], 4, V, "shaft"); crystal(m, (0, 0, -50.5), (0, 0, -60), 2.9, .3, 4); return place(m)
    lathe(m, [(56, .5), (54, 3.0), (50.4, 2.7), (46.2, 2.9), (45.2, 2.5), (45, 1.75), (8.2, 1.62), (8, 1.9), (-8, 1.9), (-8.2, 1.62), (-46.8, 1.7), (-48, 3.3), (-49.4, 3.7), (-50.8, 2.6), (-51.4, .5)], 7, V, "shaft")
    ring(m, (0, 0, 51), (0, 0, 1), 3.35, .85, 8); ring(m, (0, 0, -46.2), (0, 0, 1), 2.4, .9, 6); ring(m, (0, 0, -51), (0, 0, 1), 3.1, .6); ring(m, w1(738, 358, -1.1)[:3], (.7, .25, .72), 2.75, .7, 7); ring(m, w1(514, 380, .9)[:3], (.62, .3, -.7), 2.1, .6, 7)
    crystal(m, (0, 0, -50.8), (0, 0, -60), 2.9, .32, 6, low=.8)
    for X, Y, s in ((478, 336, -1), (788, 352, 1)): q = np.array(w1(X, Y, 0)[:3]); [crystal(m, q, q + np.array([s*k, 0, .3*k])*(1), 1.15, .02, 4, "vio", 1) for k in (2.9, -1.2)]
    x, _, z, _ = w1(716, 420); y = -1.8; tube(m, [(x, y, z + 1.6, .16), (x, y, z - 4.2, .16)], 2, 4, "gold"); ring(m, (x, y, z - 4.6), (0, 0, 1), .8, .45, 5, .4); crystal(m, (x, y, z - 4.7), (x, y, z - 9.6), 1.5, .42, 5, low=.4); return place(m)
PIECES = {"weapon_g0": weapon_g0, "weapon_g1": weapon_g1}
