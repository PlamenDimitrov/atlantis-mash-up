"""Headpiece: black cloth band, fan of five golden hairpins with red blossoms, fox mask at the back. The band and the mask are fitted on the
measured hair: the head of ../head/shape.py is hit with rays. Band code from ../g3/mask.py."""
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
WT = np.array([4. if abs(a) < 75 else 1. if abs(a) < 130 else .25 for a in AF])        # the front matters most, the back lies under the mask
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


# ---- fan: its plane leans back 20 degrees; x to her left, h up in the plane, d forwards
TILT = math.radians(20); FO = np.array([0, 5.2, 159.6]); FU, FN = np.array([0, math.sin(TILT), math.cos(TILT)]), np.array([0, -math.cos(TILT), math.sin(TILT)])
fan = lambda x, h, d: tuple(FO + np.array([x, 0, 0]) + FU*h + FN*d)
RAYS = (0, 31, -31, 61, -61); RB = 16.6; BA, BH = 11.7, 12.3        # blossom distance, half width and height of the base
def bar(m, at, rows, isl="ray"):          # flat box: rows of (along, half width, half thickness, v)
    P = [[at(l, a*w, b*t) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))] for l, w, t, v in rows]; C = np.array([at(r[0], 0, 0) for r in rows]); m.grid(P, [[S.uv(isl, u, v) for u in (.04, .96, .96, .04, .04)] for *_, v in rows], HEAD, lambda p: tuple(C[np.argmin(np.linalg.norm(C - np.array(p), axis=1))]), flat=True)
def fans(m, far):
    buv = lambda t, k: S.uv("base", .5 + .5*k*math.sin(t), 1 - k*math.cos(t)); T = np.radians(np.linspace(-90, 90, 4 if far else 7)); e = lambda t, k, d: fan(BA*k*math.sin(t), BH*k*math.cos(t), d)
    for d in (.6, -.6): m.grid([[e(t, .5, d) for t in T], [e(t, 1, d) for t in T]], [[buv(t, k) for t in T] for k in (.5, .98)], HEAD, e(0, .7, -d*20), flat=True) if not far else m.grid([[e(0, .3, d)]*len(T), [e(t, 1, d) for t in T]], [[buv(t, k) for t in T] for k in (.3, .98)], HEAD, e(0, .7, -d*20), flat=True)
    if not far: m.grid([[e(t, 1, d) for t in T] for d in (.6, -.6)], [[buv(t, .97) for t in T]]*2, HEAD, e(0, .3, 0))
    for a in RAYS:
        q = math.radians(a); at = lambda l, c, d: fan(l*math.sin(q) + c*math.cos(q), l*math.cos(q) - c*math.sin(q), d); bu = lambda r, w: S.uv("blossom", .5 + r*math.sin(w)/6.2, .5 - r*math.cos(w)/6.2)
        if far:
            for d in (1, -1):
                bk = at(RB, 0, -d*9); m.grid([[at(5, 0, d*.2)]*2, [at(RB - 1, c, d*.2) for c in (-1.7, 1.7)]], [[S.uv("ray", u, v) for u in (.1, .9)] for v in (1, .4)], HEAD, bk); W = [math.radians(w) for w in (0, 90, 180, 270)]; P = [at(RB + 3.1*math.cos(w), 3.1*math.sin(w), d*.4) for w in W]; m.grid([[P[0], P[1]], [P[3], P[2]]], [[bu(2.5, W[0]), bu(2.5, W[1])], [bu(2.5, W[3]), bu(2.5, W[2])]], HEAD, bk)
            continue
        bar(m, at, [(8.6, 1.3, .5, 1), (RB - 1.4, 1.5, .28, .36)]); bar(m, at, [(RB + 1.7, 1.15, .4, .3), (RB + 4.8, .02, .02, 0)])
        L = [(math.radians(72*k + g), r) for k in range(5) for g, r in ((-22, 2.7), (22, 2.7), (36, 1.85))]; L.append((L[0][0] + 2*math.pi, L[0][1]))
        for d in (1, -1): m.grid([[at(RB, 0, d*1.25)]*len(L), [at(RB + r*math.cos(w), r*math.sin(w), 0) for w, r in L]], [[bu(0, 0)]*len(L), [bu(r, w) for w, r in L]], HEAD, at(RB, 0, -d*9))
    if far: return
    for s in (1, -1):          # horizontal pins with one tassel each
        bar(m, lambda l, c, d: fan(s*l, .9 + c, d), [(9.6, .75, .45, .9), (17.4, .85, .45, .4), (19.0, .02, .02, 0)]); c = np.array(fan(s*16.2, 0, 0)); S.lathe2(m, c - (0, 0, 9.0), (0, 0, 1.), (0, -1, 0), [(0, .0, 1), (.1, 1.0, .98), (4.9, .65, .42), (9.0, .2, 0)], 3, "tassel", HEAD)

# ---- fox mask, in its own plane: x sideways, y up, h outwards (to the back)
W, H2 = 6.0, 7.7; ELM, CZ = math.radians(14), 155.4
OUT = [(-1, .55), (-.8, .80), (-.45, .97), (-.1, 1), (.2, .92), (.45, .78), (.72, .55), (1, .2)]
relief = lambda u, v: 2.3*math.exp(-(u/.42)**2 - ((v - .42)/.27)**2) - .5*math.exp(-((abs(u) - .5)/.2)**2 - ((v - .02)/.2)**2)
dome = lambda x, y: -x*x/20 - y*y/40
muv = lambda x, y: S.uv("fmask", .5 + x/12.8, (12.9 - y)/21.2)
def fox(m, far, extra):
    lod = 2 if far else 0; n, r, u = np.array([0, math.cos(ELM), math.sin(ELM)]), np.array([-1., 0, 0]), np.array([0, -math.sin(ELM), math.cos(ELM)]); c = np.array([0, 0, CZ]); hx = lambda v: W*S.smooth(OUT, v)
    P = [(a*hx(v), -H2*v) for a in np.linspace(-1, 1, 9) for v in np.linspace(-1, 1, 11)]; d = 60 - hit(lod, np.array([c + r*x + u*y + n*60 for x, y in P]), -n, extra); need = d - np.array([dome(*p) for p in P]); k = np.nanmax(need) + .3; print("MASK lod%d: rim to the hair cm: min %.1f median %.1f max %.1f | chin z %.1f" % (lod, .3, np.nanmedian(k - need), np.nanmax(k - need), CZ - H2*math.cos(ELM)))
    at = lambda x, y, h: tuple(c + r*x + u*y + n*(k + h)); US = [-1, 0, 1] if far else [-1, -.48, 0, .48, 1]; VS = [-1, .35, 1] if far else [-1, -.5, .02, .42, .7, 1]
    XY = [[(a*hx(v), -H2*v) for a in US] for v in VS]; HT = [[dome(*p) + relief(a, v)*(abs(a) < 1) for a, p in zip(US, row)] for v, row in zip(VS, XY)]
    if far: XY[2] = [XY[2][1]]*3; HT[2] = [HT[2][1]]*3
    m.grid([[at(*p, h) for p, h in zip(*t)] for t in zip(XY, HT)], [[muv(*p) for p in t] for t in XY], HEAD, tuple(c + n*(k - 9)))
    for s in (1, -1):       # ears
        A, B, T = (s*1.5, 7.3), (s*4.6, 5.6), (s*4.7, 12.4); f = lambda p, h=0: at(*p, dome(*p) + h); Q = ((s*3.0, 6.4), -1.6)
        if far: m.grid([[f(T, .8)]*2, [f(A), f(B)]], [[muv(*T)]*2, [muv(*A), muv(*B)]], HEAD, tuple(c + n*(k - 9))); continue
        E = [f(A), f(B), f(*Q), f(A)]; m.grid([[f(T, .8)]*4, E], [[muv(*T)]*4, [muv(*A), muv(*B), muv(s*4.6, 9), muv(*A)]], HEAD, tuple(np.mean(E[:3], 0)), flat=True)
    if far: return
    I, J = len(VS), len(US); loop = [(0, j) for j in range(J)] + [(i, J - 1) for i in range(1, I)] + [(I - 1, j) for j in range(J - 2, -1, -1)] + [(i, 0) for i in range(I - 2, -1, -1)]
    e = [(*XY[i][j], HT[i][j]) for i, j in loop]; hr = np.nan_to_num(60 - hit(0, np.array([c + r*x*.97 + u*y*.97 + n*60 for x, y, h in e]), -n, extra), nan=-99) - k - .3
    m.grid([[at(*p) for p in e], [at(x*.97, y*.97, min(h - .5, max(h - 4.0, q))) for (x, y, h), q in zip(e, hr)]], [[muv(x*.985, y*.985) for x, y, h in e], [muv(x*.93, y*.93) for x, y, h in e]], HEAD, lambda p: tuple(c + n*(np.array(p) - c).dot(n)))
def helm(lod):
    m = S.Mesh(); far = lod == 2; ca, R, z = band(lod, 8 if far else 18); a = np.append(ca, 180.); q = np.radians(a); z = np.append(z, z[0]); T, B = (np.append(r, r[0]) for r in R)
    ring = lambda r, dz: [(x*math.sin(w), YC - x*math.cos(w), h + dz) for x, w, h in zip(r, q, z)]; rows = [(ring(T, HH), .08), (ring(B, -HH), .95)]
    if not far: rows = [(ring(T - 1.6, HH - .1), 0)] + rows
    m.grid([r for r, _ in rows], [[S.uv("band", (w + 180)/360, v) for w in a] for _, v in rows], HEAD, lambda p: (0, YC, 159), "+band"); extra = np.array(m.v)[np.array(m.f)]
    fans(m, far); fox(m, far, extra); return m
