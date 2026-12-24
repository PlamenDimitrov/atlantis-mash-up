"""Ember Set headpiece: crimson cloth band tied round the hair, and the wide smiling theatre mask of polished gold tilted over her right temple (-X).
The band and the ribbons are fitted on the measured hair: the head of ../head/shape.py (same vertices as medic_female_head_hq.fbx) is hit with rays."""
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
def hit(lod, O, D):
    """distance from each origin to the first triangle of the head (nan: nothing there)"""
    T = hair(lod); O, D = np.atleast_2d(np.array(O, float)), np.array(D, float); D = np.broadcast_to(D, O.shape); A, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; out = []
    for o, d in zip(O, D):
        p = np.cross(d, e2); det = (e1*p).sum(1); det = np.where(abs(det) < 1e-9, np.nan, det); s = o - A; u = (s*p).sum(1)/det; q = np.cross(s, e1); v = (q*d).sum(1)/det; t = (e2*q).sum(1)/det
        with np.errstate(invalid="ignore"): t = t[(u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 0)]
        out.append(t.min() if len(t) else np.nan)
    return np.array(out)

# ---- band: height falls to the back, just above the braid; radii are measured from the axis x = 0, y = YC
YC, Z0, SL, HH, GAP = 1.0, 160.8, .22, 1.1, .22        # half height of the band, smallest gap to the hair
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
                a, b = r(3*t), r(3*(s - t)); g = r1*r2*np.sin(a + b)/(r1*np.sin(a) + r2*np.sin(b)) - L[(I + t) % N][:, None, None]; c += np.where(g < -1e-6, INF, g*g + .15*g)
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
def chord(a, ca, w):        # 1/r on the straight pieces between the columns
    ca2 = np.append(ca, ca[0] + 360); w2 = np.append(w, w[0]); i = np.clip(np.searchsorted(ca2, a, "right") - 1, 0, len(ca) - 1); r = np.radians; k = np.sin(r(ca2[i+1] - ca2[i])); return w2[i]*np.sin(r(ca2[i+1] - a))/k + w2[i+1]*np.sin(r(a - ca2[i]))/k
def band(lod, n):
    if ("b", lod) in _c: return _c["b", lod]
    zc = np.full(len(AF), Z0)
    for _ in range(3): zc = Z0 - SL*(YC - np.minimum(around(lod, AF, zc), 12.5)*np.cos(np.radians(AF)))
    zc = sum(np.roll(zc, k) for k in range(-3, 4))/7; DZ = np.array([1, .5, 0, -.5, -1])*HH; H = np.array([np.max([around(lod, AF + o, zc + d) for o in (-1.5, -1, -.5, 0, .5, 1, 1.5)], 0) for d in DZ]); mid = np.maximum(0, np.max([H[1] - (.75*H[0] + .25*H[4]), H[2] - (H[0] + H[4])/2, H[3] - (.25*H[0] + .75*H[4])], 0))
    ca, R = fit([H[0] + mid + GAP, H[4] + mid + GAP], n, lod == 2); zc = zc[np.searchsorted(AF, ca)]
    F = np.arange(-180, 180, .5); C = [1/chord(F, ca, 1/r) for r in R]; zf = np.interp(F, np.append(ca, 180), np.append(zc, zc[0])); G = np.array([C[0]*(1 + d)/2 + C[1]*(1 - d)/2 - around(lod, F, zf + d*HH) for d in np.linspace(-1, 1, 9)])*10      # measured again on a finer net
    print("BAND lod%d: %d columns, gap to the hair mm: min %.1f  median %.1f  90%% %.1f  max %.1f at %d deg | front y %.1f, back y %.1f" % (lod, len(ca), G.min(), np.median(G), np.percentile(G, 90), G.max(), F[G.max(0).argmax()], YC - C[0][len(F)//2], YC + C[0][0]))
    _c["b", lod] = ca, R, zc; return _c["b", lod]

# ---- mask, in its own plane: x to her left, y up, h outwards; cm
W, H2, TH = 6.2, 8.6, .85
OUT = [(-1, .86), (-.75, .93), (-.45, .98), (-.1, 1), (.15, .985), (.42, .87), (.68, .66), (.88, .45), (1, .27)]
AZ, EL, ROLL, CX, CZ = -52, 18, 13, -5.8, 161.9
def outline(v): return W*S.smooth(OUT, v)
def rise(u, v): return (-1.5*(1 - np.abs(u)**1.6)*v*v if v < 0 else 1.0*u*u*v**4)
def plane(u, v): return u*outline(v), -H2*v + rise(u, v)
def relief(u, v):
    a = np.abs(u); G = lambda x, s: np.exp(-(x/s)**2)
    nose = 1.9*G(u, .15)*(G(v - .12, .38) if v < .12 else G(v - .12, .1))
    return .65*G(a - .48, .3)*G(v + .42, .1) - .75*G(a - .46, .2)*G(v + .2, .1) + nose + 1.1*G(a - .56, .26)*G(v - .17, .18) - .45*G(u, .5)*G(v - .5, .1) + .75*G(u, .32)*G(v - .86, .13)
def dome(x, y): return -x*x/24 - y*y/34
def frame():
    a, e, t = (math.radians(x) for x in (AZ, EL, ROLL)); n = np.array([math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)]); r = S.nrm(np.cross(n, (0, 0, 1.))); r = r if r[0] > 0 else -r; u = np.cross(r, n); u = u if u[2] > 0 else -u; return n, r*math.cos(t) - u*math.sin(t), u*math.cos(t) + r*math.sin(t)
def seat(lod):              # put the shell as close as the hair lets it, with room for the band behind it
    n, r, u = frame(); c = np.array([CX, 0, CZ]); P = [(plane(a, v)) for a in np.linspace(-1, 1, 11) for v in np.linspace(-1, 1, 13)]
    q = np.array([c + r*x + u*y for x, y in P]); d = 60 - hit(lod, q + n*60, -n); need = d - np.array([dome(x, y) for x, y in P]); k = np.nanmax(need) + .95; print("MASK lod%d: back to the hair cm: min %.1f median %.1f" % (lod, .95 - TH, np.nanmedian(k - need - TH))); return c + n*k
def helm(lod):
    m = S.Mesh(); far = lod == 2; ca, R, z = band(lod, 11 if far else 22); a = np.append(ca, 180.); q = np.radians(a); z = np.append(z, z[0]); T, B = (np.append(r, r[0]) for r in R)
    ring = lambda r, dz: [(x*math.sin(w), YC - x*math.cos(w), h + dz) for x, w, h in zip(r, q, z)]
    rows = [(ring(T, HH), .1), (ring(B, -HH), .9)] if far else [(ring(T - 1.6, HH - .1), 0), (ring(T, HH), .1), (ring(B, -HH), .9), (ring(B - 1.4, -HH + .15), 1)]
    m.grid([r for r, _ in rows], [[S.uv("band", (w + 180)/360, v) for w in a] for _, v in rows], HEAD, lambda p: (0, YC, 159), "+band")
    if not far:             # knot and two ribbons, lying on the hair and the braid
        yb = lambda x, y: 60 - hit(0, [(i, 60, k) for i in x for k in y], (0, -1, 0)); zk = z[0]; top = YC + max(T[0], B[0])
        S.disc(m, (0, top, zk), (0, 1, -.12), [(1.9, -.5), (1.7, .75), (0, 1.35)], 7, "band", 1.9, HEAD)
        for s in (-1, 1):
            V = np.linspace(0, 1, 5); cx = [s*(.7 + 3.0*v**.9) for v in V]; cz = [zk - .6 - 10.5*v for v in V]; w = [S.lerp(.75, 1.35, v) for v in V]
            y = [[np.nanmax(yb(np.linspace(x + e*b - .5, x + e*b + .5, 3), np.linspace(h - 1.5, h + 1.5, 5))) + .3 for e in (-1, 1)] for x, h, b in zip(cx, cz, w)]; y[0] = [max(k, top + .2) for k in y[0]]
            pts = [[(x + e*b, y[i][j], h - (.9*e*s if i == 4 else 0)) for j, e in enumerate((-1, 1))] for i, (x, h, b) in enumerate(zip(cx, cz, w))]
            m.grid(pts, [[S.uv("ribbon", k, v) for k in (0, 1)] for v in V], HEAD, lambda p: (p[0], p[1] - 9, p[2]), back=lambda k, v: S.uv("ribbon", k, v))
    n, r, u = frame(); c = seat(lod); at = lambda x, y, h: tuple(c + r*x + u*y + n*h); muv = lambda x, y, k=1, i="mask": S.uv(i, .5 + .5*k*x/W, .5 - .5*k*y/H2)
    US = [-1, 0, 1] if far else [-1, -.84, -.5, -.2, 0, .2, .5, .84, 1]; VS = [-1, -.1, .5, 1] if far else [-1, -.72, -.42, -.2, .14, .42, .68, 1]
    XY = [[plane(a, v) for a in US] for v in VS]; HT = [[dome(*p) + (.5 if far else relief(a, v) + .3*(max(abs(a), abs(v)) > .95)) for a, p in zip(US, r_)] for v, r_ in zip(VS, XY)]
    m.grid([[at(*p, h) for p, h in zip(*t)] for t in zip(XY, HT)], [[muv(*p) for p in t] for t in XY], HEAD, tuple(c - n*9), "#mask")
    I, J = len(VS), len(US); loop = [(0, j) for j in range(J)] + [(i, J - 1) for i in range(1, I)] + [(I - 1, j) for j in range(J - 2, -1, -1)] + [(i, 0) for i in range(I - 2, -1, -1)]
    e = [(*XY[i][j], HT[i][j]) for i, j in loop]; b = e; o = np.array([at(x, y, 60) for x, y, h in e]); hr = np.nan_to_num(60 - hit(lod, o, -n), nan=-99) - .15
    if not far: b = [(x, y, min(dome(x, y) - TH, max(dome(x, y) - 2.8, d))) for (x, y, h), d in zip(e, hr)]        # the side walls run down to the hair where it is near
    if far: loop = [k for k, p in enumerate(loop) if p[1] != 1 or p[0] == 0]; b = [b[k] for k in loop]
    else: m.grid([[at(*p) for p in e], [at(*p) for p in b]], [[muv(x, y, .99) for x, y, h in e], [muv(x, y, .93) for x, y, h in e]], HEAD, lambda p: tuple(c + n*(np.array(p) - c).dot(n)))
    m.grid([[at(*p) for p in b], [at(0, 0, -TH - (0 if far else 1.6))]*len(b)], [[muv(x, y, 1, "mback") for x, y, h in b], [muv(0, 0, 1, "mback")]*len(b)], HEAD, tuple(c + n*30))
    return m
