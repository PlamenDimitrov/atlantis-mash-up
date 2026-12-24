"""The pointed hood. Fitted outside the measured hair (near and LOD2): the hull of all hair above the shoulders, moved out, then every triangle is pushed
until rays from inside find at least GAPMIN of air. Its collar lies on the poncho of drape.py. x > 0 is her left, both sides are the same."""
import math
import numpy as np
import shape as S
import drape
HEAD = lambda p: {"head": 1.0}
C0 = np.array([0, 2.5, 152.0]); AIR, GAPMIN = .9, 1.0
def w_hood(p):
    z = p[2]; K = [(136.8, "spine_05"), (140.0, "neck_01"), (143.5, "neck_02"), (148.5, "head")]
    if z <= K[0][0]: return {"spine_05": 1.0}
    for (a, i), (b, j) in zip(K, K[1:]):
        if z < b: t = (z - a)/(b - a); return {i: 1 - t, j: t}
    return {"head": 1.0}
def rays(T, O, D):       # farthest hit of each ray with the triangles, 0 where there is none
    A, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; out = []
    for d in D:
        p = np.cross(d, e2); det = (e1*p).sum(1); det = np.where(abs(det) < 1e-9, np.nan, det); s = O - A; u = (s*p).sum(1)/det; q = np.cross(s, e1); v = (q*d).sum(1)/det; t = (e2*q).sum(1)/det
        with np.errstate(invalid="ignore"): t = t[(u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 0)]
        out.append(t.max() if len(t) else 0)
    return np.array(out)
# middle line of the fur border, from over the forehead down past the braid
EDGE = [(0, 0, -11.0, 168.2), (.13, 4.6, -10.8, 166.9), (.28, 8.8, -10.0, 163.2), (.43, 11.3, -8.2, 158.4), (.6, 12.7, -6.2, 152.4), (.8, 13.5, -4.0, 145.6), (1, 13.6, -1.8, 139.8)]
edge = lambda t: np.array([S.smooth(EDGE, t, k) for k in (1, 2, 3)])
BACK = [(0, 20, 160), (.13, 18, 155.5), (.35, 18, 152), (1, 18, 139.2)]          # directions of the seam at the back
TIP = np.array([0, 23.5, 157.8])
class Hood:
    def __init__(H, lod):
        far = H.far = lod == 2; T = drape.hair(lod)[0]; H.T = np.concatenate([T, T[:, ::-1]*(-1, 1, 1)]); p = drape.cloud(H.T, 4); p = p[p[:, 2] > 136.5]; i = np.arange(3000) + .5; f = np.arccos(1 - 2*i/3000); g = np.pi*(1 + 5**.5)*i; H.n = np.stack([np.cos(g)*np.sin(f), np.sin(g)*np.sin(f), np.cos(f)], 1); H.h = np.concatenate([(k @ p.T).max(1) for k in np.array_split(H.n, 30)]) + AIR
        H.rt = [0, .28, .62, 1] if far else [0, .13, .28, .43, .6, .8, 1]; H.ct = [0, .45, 1] if far else [0, .13, .3, .5, .7, .86, 1]; n = len(H.rt); c = len(H.ct); G = np.zeros((n, c, 3))
        for r, t in enumerate(H.rt):
            e = edge(t); b = np.array([0, S.smooth(BACK, t, 1), S.smooth(BACK, t, 2)]); da, db = S.nrm(e - C0), S.nrm(b - C0); om = math.acos(np.clip(da @ db, -1, 1)); az0 = math.atan2(e[0], -(e[1] - C0[1]))
            for k, u in enumerate(H.ct):
                if r == 0: th0 = math.atan2(-(e[1] - C0[1]), e[2] - C0[2]); th = S.lerp(th0, -math.radians(66), u); d = np.array([0, -math.sin(th), math.cos(th)]); G[r, k] = C0 + d*H.cast(C0, d) + (0, 0, 2.2*math.sin(math.pi*min(u*1.2, 1))**.6); continue
                d = da*math.sin((1 - u)*om)/math.sin(om) + db*math.sin(u*om)/math.sin(om); d[0] += .5*max(0, math.sin(math.pi*u))**.7*(1 - S.sst(.15, .6, t)); d = S.nrm(d); a = S.lerp(az0, math.pi, u); q = np.array([math.sin(a), -math.cos(a), 0]); O = np.array([0, C0[1], S.lerp(e[2], b[2], u)])
                p = S.lerp(C0 + d*H.cast(C0, d), O + q*H.cast(O, q), S.sst(.15, .55, t)); d = S.nrm(p - C0); G[r, k] = C0 + d*H.cast(C0, d)
                if k == c - 1: G[r, k, 0] = 0
        G[:, 0] = [edge(t) for t in H.rt]; G[0, 0, 2] += .5; G[0, -1] = TIP; G[0, -2] = G[0, -2] if far else (0, 15.5, 164.4); H.G = G; H.fit()
    def cast(H, O, d): k = H.n @ d; o = k > .05; return ((H.h[o] - H.n[o] @ O)/k[o]).min()
    def fit(H):
        G = H.G; n, c, _ = G.shape; k = 5; W = [(i/k, j/k, 1 - (i + j)/k) for i in range(k + 1) for j in range(k + 1 - i)]
        for it in range(14):
            L = []; add = np.zeros((n, c))
            for r in range(n - 1):
                for i in range(c - 1):
                    for t in (((r, i), (r, i+1), (r+1, i+1)), ((r, i), (r+1, i+1), (r+1, i))):
                        for w in W: L.append((t, w, sum(G[a]*x for a, x in zip(t, w))))
            q = np.array([l[2] for l in L]) - C0; R = np.linalg.norm(q, axis=1); g = R - rays(H.T, C0, q/R[:, None]); ok = g < R - .01
            for (t, w, _), x in zip(L, g):
                if x < GAPMIN:
                    for a, y in zip(t, w): add[a] = max(add[a], (GAPMIN + .05 - x)*min(1, y*1.6))
            if it == 13 or add.max() < .02: break
            for a in np.ndindex(n, c):
                if a[1] == 0: add[a] = min(add[a], .3)
                d = G[a] - C0; G[a] += d/np.linalg.norm(d)*add[a]
        print("HOOD lod%d: air over the hair cm: min %.2f median %.2f max %.2f (%d passes)" % (2 if H.far else 0, g[ok].min(), np.median(g[ok]), g[ok].max(), it))
def tabs(m, far):
    T = drape.hair(2 if far else 0)[2]; tu = lambda x, z: S.uv("tabs", .5 + x/13.2, (161.0 - z)/3.9); O = lambda x, z: 60 - rays(T, np.array([x, -60., z]), [np.array([0, 1., 0])])[0]
    def y(x, zs):       # front of forehead and hair: nearest hit from the front
        b = []
        for a in (x - .5, x, x + .5):
            for z in zs:
                o = np.array([a, 5., z]); t = rays(T, o, [np.array([0, -1., 0])])[0]; b.append(5 - t)
        return min(b) - .3
    zs = (157.4, 158.5, 159.7, 160.9)
    if far:
        X = (-6.6, 0, 6.6); m.grid([[(x, y(x, zs) - .2, z) for x in X] for z in (161.0, 157.1)], [[tu(x, z) for x in X] for z in (161.0, 157.1)], HEAD, (0, 5, 159)); return
    X = np.linspace(-6.6, 6.6, 13); Y = np.array([y(x, zs) for x in X]); Y = np.minimum(Y, np.convolve(np.pad(Y, 1, "edge"), (.25, .5, .25), "valid")); f = lambda x: float(np.interp(x, X, Y))
    K = [-9.8, -6.6, -4, -1.35, 1.35, 4, 6.6, 9.8]; yc = lambda x: f(x) - .28 if abs(x) < 7 else edge(.38)[1] + .8
    m.grid([[(x, yc(x), z + (.3 if abs(x) > 7 else 0)) for x in K] for z in (161.0, 160.2)], [[tu(max(-6.6, min(6.6, x)), z) for x in K] for z in (161.0, 160.2)], HEAD, (0, 5, 160))
    for x in (-5.3, -2.65, 0, 2.65, 5.3):
        a, b, z0, z1 = x - 1.0, x + 1.0, 160.5, 157.2; F = lambda k, z, d: (k, f(k) - d, z)
        m.grid([[F(a, z0, -.3), F(a + .1, z0, .3), F(b - .1, z0, .3), F(b, z0, -.3)], [F(a, z1, -.3), F(a + .1, z1, .3), F(b - .1, z1, .3), F(b, z1, -.3)]], [[tu(k, z) for k in (a, a + .1, b - .1, b)] for z in (z0, z1 + .1)], HEAD, (x, 5, 159))
        m.grid([[F(a + .1, z1, .3), F(b - .1, z1, .3)], [F(a, z1, -.3), F(b, z1, -.3)]], [[tu(k, z1 + .1) for k in (a, b)]]*2, HEAD, (x, f(x), 162))
def helm(lod):
    m = S.Mesh(); far = lod == 2; H = Hood(lod); G = H.G; n, c, _ = G.shape; PO = drape.Poncho(lod); az = lambda p: math.degrees(math.atan2(p[0], -(p[1] - drape.Y0))); huv = lambda k, r: S.uv("hood", H.ct[k], H.rt[r])
    # fur path: the rim, then under the braid along the neck of the poncho to the throat
    low = [PO.pt(a, cm=.3 if a > 45 else .6, off=.15 if a > 45 else .7) for a in ((0,) if far else (72, 58, 40, 20, 0))]; E = list(S.np.linspace(0, 1, 4 if far else 11)); P = [edge(t) for t in E] + [q[0] for q in low]; F, N = [], []
    for i, p in enumerate(P):
        t = S.nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) if i else np.array([1., 0, 0])
        if i == len(P) - 1: t = np.array([-1., 0, 0])
        if i < len(E): o = p - (0, 2.5, S.lerp(152, 143, S.sst(150, 140, p[2]))); o -= t*o.dot(t); o = S.nrm(o); f = np.cross(t, o); f = f if f[1] < 0 else -f; F.append(S.nrm(-o*.12 + f)); N.append(S.nrm(o + f*.12))
        else: q = low[i - len(E)]; N.append(q[2]); s = -np.cross(q[2], t); s = s if s[2] > 0 else -s; F.append(s)
    for m.s in (1, -1):
        m.grid(G, [[huv(k, r) for k in range(c)] for r in range(n)], w_hood, tuple(C0), "+hood")
        top = [G[-1, k] for k in range(c)][::-1] + [q[0] - q[2]*.4 for q in low]; bot = []
        for p in top:
            a = min(abs(az(p)), 180); b = PO.pt(a, cm=5.2 if a > 60 else 3.4 + .03*a, off=.55)[0]; bot.append(b)
        bot[0][0] = 0; k = len(top) - 1
        if not far or True:
            I = [0, 1, 2, 3] if far else range(k + 1); m.grid([[top[i] for i in I], [bot[i] for i in I]], [[S.uv("collar", i/k, v) for i in I] for v in (0, 1)], w_hood, (0, 2, 128), "+col")
        S.fur(m, P, F, N, "furb", w_hood, inn=1.6 if far else 2.2, hi=1.3, out=1.4, zig=.4, tuck=1.15, base=-.1 if far else -.45, tile=1 if far else 8, far=far, grp="+fur", ref=None if not far else (lambda p: (p[0]*.7, p[1] + 6, p[2]*.8 + 30)))
        if not far:
            r, q = [0, 2, 4, 6], [0, 1, 3, 6]; J = [[C0 + (G[i, j] - C0)*(1 if j == 0 else .975) for j in q] for i in r]; J[0][3] = np.array([0, 16.0, 160.5]); m.grid(J, [[S.uv("dark", .5, .5)]*4]*4, w_hood, lambda p: tuple(C0 + (np.array(p) - C0)*3), "+in")
    m.s = 1; tabs(m, far)
    if far: m.grid([[(x, 5, z) for x in (-12.5, 12.5)] for z in (156, 134)], [[S.uv("dark", .5, .5)]*2]*2, w_hood, (0, 40, 145))       # dark sheet behind the neck
    if not far:         # clearance of the front braids to fur and poncho
        B = PO.br; B = B[(B[:, 0] > 0) & (B[:, 2] < 140)]; Q = np.array([P[i]*(1 - t) + P[i+1]*t for i in range(10, len(P) - 1) for t in np.linspace(0, 1, 6)]); d = np.linalg.norm(B[:, None] - Q[None], axis=2).min(); g = [math.hypot(b[0], b[1] - drape.Y0) - PO.r(az(b), b[2]) for b in B if b[2] < ztop_(az(b))]; print("BRAIDS: to the middle of the neck fur %.2f cm, over the poncho min %.2f median %.2f" % (d, min(g), np.median(g)))
    return m
ztop_ = drape.ztop
