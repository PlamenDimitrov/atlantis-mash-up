"""Headpiece: dark blue cloth band and, behind the top of the head, a leaning lifebuoy ring with a rope along its outside. The band is
fitted on the measured hair: the head of ../head/shape.py is hit with rays. Band code from ../g5/helm.py."""
import importlib.util, math, os
import numpy as np
import shape as S

HEAD = lambda p: {"head": 1.0}
_c = {}
def hair(lod):
    if lod not in _c:
        sp = importlib.util.spec_from_file_location("medic_head_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); h = importlib.util.module_from_spec(sp); sp.loader.exec_module(h)
        m = h.head(lod); v = np.array([h.cm(p) for p in m.v]); _c[lod] = v[np.array(m.f)]
    return _c[lod]
def hit(lod, O, D, extra=None):
    """distance from each origin to the first triangle of the head (nan: nothing there)"""
    T = hair(lod) if extra is None else np.concatenate([hair(lod), extra]); O, D = np.atleast_2d(np.array(O, float)), np.array(D, float); D = np.broadcast_to(D, O.shape); A, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; out = []
    for o, d in zip(O, D):
        p = np.cross(d, e2); det = (e1*p).sum(1); det = np.where(abs(det) < 1e-9, np.nan, det); s = o - A; u = (s*p).sum(1)/det; q = np.cross(s, e1); v = (q*d).sum(1)/det; t = (e2*q).sum(1)/det
        with np.errstate(invalid="ignore"): t = t[(u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 0)]
        out.append(t.min() if len(t) else np.nan)
    return np.array(out)

# ---- band: height falls to the back, just above the braid; radii are measured from the axis x = 0, y = YC
YC, Z0, SL, HH, GAP = 1.0, 160.5, .09, 1.35, .14        # half height of the band, smallest gap to the hair
AF = np.arange(-180, 180, 3.)
def around(lod, a, z):
    q = np.radians(a); d = np.stack([np.sin(q), -np.cos(q), 0*q], 1); h = 40 - hit(lod, np.array([0, YC, 0]) + d*40 + np.stack([0*q, 0*q, z], 1), -d); ok = np.nan_to_num(h) > 7.5  # not through a slit between two locks
    return np.interp(a, a[ok], h[ok])
def fit(lims, n, far):
    """n columns and two radii each: the pieces between them stay outside both limits with the least gap (dynamic programming over 3 degree steps)"""
    N = len(AF); K = np.arange(0, 2.5, .35) if far else np.arange(0, .85, .12); nk = len(K); SP = 20 if far else 13; I = np.arange(N); r = np.radians; INF = 1e9; cost = np.full((N, SP + 1, nk*nk, nk*nk), INF, np.float32)
    for s in range(2, SP + 1):
        tot = np.zeros((N, nk*nk, nk*nk), np.float32)
        for q, L in enumerate(lims):
            r1 = (L[:, None] + K)[:, :, None]; r2 = (L[(I + s) % N][:, None] + K)[:, None, :]; c = np.zeros((N, nk, nk))
            for t in range(1, s + 1):
                a, b = r(3*t), r(3*(s - t)); g = r1*r2*np.sin(a + b)/(r1*np.sin(a) + r2*np.sin(b)) - L[(I + t) % N][:, None, None]; c += np.where(g < -1e-6, INF, (g*g + .15*g)*WT[(I + t) % N][:, None, None])
            tot += np.broadcast_to(c[:, :, None, :, None] if not q else c[:, None, :, None, :], (N, nk, nk, nk, nk)).reshape(N, nk*nk, nk*nk)
        cost[:, s] = tot
    best = (INF, None)
    for k0 in range(nk*nk):         # the band closes at the back: same radii at -180 and 180
        if max(k0 // nk, k0 % nk) > 2: continue
        F = np.full((N + 1, nk*nk), INF); F[0, k0] = 0; back = []
        for _ in range(n):
            G = np.full((N + 1, nk*nk), INF); B = np.zeros((N + 1, nk*nk, 2), int)
            for s in range(2, SP + 1):
                c = F[:N - s + 1, :, None] + cost[:N - s + 1, s]; m = c.min(1); arg = c.argmin(1); sl = slice(s, N + 1); up = m < G[sl]; G[sl][up] = m[up]; B[sl][up] = np.stack([np.full(arg.shape, s), arg], 2)[up]
            back.append(B); F = G
        if F[N, k0] < best[0]:
            e, k, out = N, k0, []
            for B in reversed(back): s, k = B[e, k]; e -= s; out.append((e, k))
            best = (F[N, k0], out[::-1])
    e = np.array([o[0] for o in best[1]]); k = np.array([o[1] for o in best[1]]); return AF[e], [lims[0][e] + K[k//nk], lims[1][e] + K[k%nk]]
WT = np.array([4. if abs(a) < 75 else 1. for a in AF])        # the front matters most
def chord(a, ca, w):        # 1/r on the straight pieces between the columns
    ca2 = np.append(ca, ca[0] + 360); w2 = np.append(w, w[0]); i = np.clip(np.searchsorted(ca2, a, "right") - 1, 0, len(ca) - 1); r = np.radians; k = np.sin(r(ca2[i+1] - ca2[i])); return w2[i]*np.sin(r(ca2[i+1] - a))/k + w2[i+1]*np.sin(r(a - ca2[i]))/k
def band(lod, n):         # far away it cuts 4 mm into the edges of the locks, so that it does not stand off like a brim
    if ("b", lod) in _c: return _c["b", lod]
    zc = np.full(len(AF), Z0)
    for _ in range(3): zc = Z0 - SL*(YC - np.minimum(around(lod, AF, zc), 12.5)*np.cos(np.radians(AF)))
    zc = sum(np.roll(zc, k) for k in range(-3, 4))/7; DZ = np.array([1, .5, 0, -.5, -1])*HH; H = np.array([np.max([around(lod, AF + o, zc + d) for o in (-1.5, -1, -.5, 0, .5, 1, 1.5)], 0) for d in DZ]); mid = np.maximum(0, np.max([H[1] - (.75*H[0] + .25*H[4]), H[2] - (H[0] + H[4])/2, H[3] - (.25*H[0] + .75*H[4])], 0))
    g_ = -.4 if lod == 2 else GAP; ca, R = fit([H[0] + mid + g_, H[4] + mid + g_], n, lod == 2); zc = zc[np.searchsorted(AF, ca)]
    F = np.arange(-180, 180, .5); C = [1/chord(F, ca, 1/r) for r in R]; zf = np.interp(F, np.append(ca, 180), np.append(zc, zc[0])); G = np.array([C[0]*(1 + d)/2 + C[1]*(1 - d)/2 - around(lod, F, zf + d*HH) for d in np.linspace(-1, 1, 9)])*10      # measured again on a finer net
    print("BAND lod%d: %d columns, gap to the hair mm: min %.1f  median %.1f  90%% %.1f  max %.1f at %d deg | front y %.1f, back y %.1f" % (lod, len(ca), G.min(), np.median(G), np.percentile(G, 90), G.max(), F[G.max(0).argmax()], YC - C[0][len(F)//2], YC + C[0][0]))
    _c["b", lod] = ca, R, zc; return _c["b", lod]

# ---- lifebuoy: its plane leans back 25 degrees; x to her left, h up in the plane, d forwards. The lowest part lies in the hair
LEAN = math.radians(25); FU, FN = np.array([0, math.sin(LEAN), math.cos(LEAN)]), np.array([0, -math.cos(LEAN), math.sin(LEAN)]); RM, RT = 11.9, 2.5
def low(lod):        # hair surface at the back where the ring rests
    z = 155.5; return np.array([0, 60 - np.nanmin([hit(lod, [x, 60, z + d], [0, -1, 0])[0] for x in (-3, -1.5, 0, 1.5, 3) for d in (-1.5, 0, 1.5)]), z])
def buoy(m, far):
    c = low(0) + (0, RT - 1.1, 0) + FU*RM; print("RING centre", c.round(1), "top z %.1f back y %.1f" % (c[2] + (RM + RT)*FU[2], c[1] + (RM + RT)*FU[1] + 1)); n, k = (7, 3) if far else (18, 6); r = RT*(1.22 if far else 1)
    at = lambda q, R, d: tuple(c + (np.array([math.sin(q), 0, 0]) + FU*math.cos(q))*R + FN*d); T = [2*math.pi*(i + (0 if not far else .5))/n for i in range(n + 1)]; P = [2*math.pi*j/k + (math.pi if far else 0) for j in range(k + 1)]        # p 0: outer edge, 90: front
    core = lambda p: at(math.atan2(p[0] - c[0], (np.array(p) - c).dot(FU)), RM, 0)
    m.grid([[at(q, RM + r*math.cos(p), r*math.sin(p)) for q in T] for p in P], [[S.uv("ring", q/2/math.pi if q <= 2*math.pi else 1, (p % (2*math.pi))/2/math.pi if not (j == k and not far) else 1) for q in T] for j, p in enumerate(P)], HEAD, core) if not far else m.grid([[at(q, RM + r*math.cos(p), r*math.sin(p)) for q in T] for p in P], [[S.uv("ring", q/2/math.pi - .5/n, (j/3 + .5) % 1 if j < 3 else .5) for q in T] for j, p in enumerate(P)], HEAD, core)
    if far: return
    # rope: four loops between the coral bands, sunk into the ring under them
    for i in range(4):
        a0 = math.pi/4 + i*math.pi/2; Q = np.linspace(a0 - .04, a0 + math.pi/2 + .04, 6); H = (.1, .95, 1.25, 1.25, .95, .1); C_ = [at(q, RM + RT + h - .25, 0) for q, h in zip(Q, H)]; S.rtube(m, C_, [.85]*6, 4, "cord", HEAD, FN, 1, False)
def helm(lod):
    m = S.Mesh(); far = lod == 2; ca, R, z = band(lod, 8 if far else 18); a = np.append(ca, 180.); q = np.radians(a); z = np.append(z, z[0]); T, B = (np.append(r, r[0]) for r in R)
    ring = lambda r, dz: [(x*math.sin(w), YC - x*math.cos(w), h + dz) for x, w, h in zip(r, q, z)]; rows = [(ring(T, HH), .08), (ring(B, -HH), .95)]
    if not far: rows = [(ring(T - 1.6, HH - .1), 0)] + rows
    m.grid([r for r, _ in rows], [[S.uv("band", (w + 180)/360, v) for w in a] for _, v in rows], HEAD, lambda p: (0, YC, 159), "+band")
    buoy(m, far)
    if not far:        # two cloth ties from the band to the ring, their ends inside both
        c = low(0) + (0, RT - 1.1, 0) + FU*RM
        for s in (1, -1):
            w = 142; r = np.interp(w, a, (T + B)/2); h = np.interp(w, a, z); p0 = np.array([s*(r - .8)*math.sin(math.radians(w)), YC - (r - .8)*math.cos(math.radians(w)), h]); g = math.radians(122); p1 = c + np.array([s*math.sin(g)*(RM - .6), 0, 0]) + FU*math.cos(g)*(RM - .6) + FN*.8; S.rtube(m, [p0, (p0 + p1)/2 + (0, 0, .3), p1], [(1.3, .75), (1.0, .7), (1.15, .75)], 5, "nrope", HEAD, (0, 0, 1), 1, False)
    return m
