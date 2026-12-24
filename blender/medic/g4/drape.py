"""The poncho falls over the real shapes under it: body, upper arms and the measured hair of ../head/shape.py. Front braids stay outside it."""
import importlib.util, math, os
import numpy as np
import shape as S
_c = {}
def hair(lod):
    """triangles (n, 3, 3) in cm: hair without the front braids, front braids, whole head"""
    if lod not in _c:
        sp = importlib.util.spec_from_file_location("medic_head_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); h = importlib.util.module_from_spec(sp); sp.loader.exec_module(h)
        flip = lambda r: [(-a, b, c, d) for a, b, c, d in r]; T = lambda m: np.array([h.cm(p) for p in m.v])[np.array(m.f)]
        a, b = h.Mesh(), h.Mesh(); h.mantle(a, lod)
        if lod == 2:
            for p, i in ((h.SWOOP_R, 0), (h.SWOOP_L, 1)): h.lock(a, [p[1], p[3], p[6], p[10]], f"lock{i}", 3, .75, 3)
            for p in (h.FBRAID, flip(h.FBRAID)): h.lock(b, [p[0], p[4], p[8]], "braid", 3, .8, 3)
        else:
            h.lock(a, h.SWOOP_R, "lock0", 15, .40); h.lock(a, h.SWOOP_L, "lock1", 15, .40); h.lock(a, h.BBRAID, "braid", 21, .8, 6, zig=.78)
            for p in (h.SBRAID, flip(h.SBRAID)): h.lock(a, p, "braid", 13, .7, 6, zig=.95, v=(0, .6))
            for (x, t, s, w), i in zip(h.BACKS, range(4)): h.lock(a, h.back_lock(x, t, s, w), f"lock{i}", 9, .30, 6, s < 0)
            for p in (h.FBRAID, flip(h.FBRAID)): h.lock(b, p, "braid", 21, .8, 6, zig=.78)
        _c[lod] = T(a), T(b), T(h.head(lod))
    return _c[lod]
def cloud(T, k=6):
    w = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)])/k; return np.einsum("wv,tvc->twc", w, T).reshape(-1, 3)
Y0 = 1.5; AZ = np.arange(0, 181, 3.); ZZ = np.arange(108, 142, .5); GAP = .75
ztop = lambda a: S.smooth([(0, 131.8), (30, 133.6), (62, 135.4), (80, 137.4), (98, 138.2), (135, 136.4), (180, 135.6)], a)
zhem = lambda a: S.smooth([(0, 111.8), (12, 112.2), (35, 114.5), (62, 119.5), (90, 124.3), (118, 119.5), (150, 114.0), (180, 112.0)], a)
xopen = lambda z: 1.35*S.sst(124.5, 121, z) + 2.1*S.sst(121, 111.5, z)
class Poncho:
    def __init__(P, lod):
        P.far = lod == 2; mir = lambda q: np.concatenate([q, q*(-1, 1, 1)])
        body = np.array([S.torso(a, z, .3) for a in range(0, 360, 5) for z in np.arange(106, 138.3, .5)]); arms = mir(np.array([S.arm_pt(s, d, .3) for s in np.arange(-10, 14.6, .5) for d in range(0, 360, 15)]))
        hr = mir(cloud(hair(lod)[0], 5)); hr = hr[(hr[:, 1] > 1) & (hr[:, 2] < 150)]; Q = np.concatenate([body, arms, hr]); P.obst = Q; br = mir(cloud(hair(lod)[1], 5)); P.br = br
        th = np.radians(np.arange(0, 360, 2)); n = np.stack([np.sin(th), -np.cos(th)], 1); dirs = np.stack([np.sin(np.radians(AZ)), -np.cos(np.radians(AZ))], 1); nd = n @ dirs.T
        pol = lambda q: (np.degrees(np.arctan2(q[:, 0], -(q[:, 1] - Y0))), np.hypot(q[:, 0], q[:, 1] - Y0)); qa, qr = pol(np.concatenate([body, arms])); qz = np.concatenate([body, arms])[:, 2]; ba, brr = pol(br); R = np.zeros((len(ZZ), len(AZ)))
        for i, z in enumerate(ZZ):
            q = Q[Q[:, 2] >= z - .1][:, :2] - (0, Y0)
            if len(q) < 3: R[i] = np.nan; continue
            h = (q @ n.T).max(0) + GAP
            with np.errstate(divide="ignore", invalid="ignore"): r = np.where(nd > .05, h[:, None]/nd, 1e9).min(0)
            for j, a in enumerate(AZ):          # under a front braid the cloth stays between body and braid
                k = (abs(ba - a) < 4) & (abs(br[:, 2] - z) < 1.2)
                if a < 75 and k.any(): lo = qr[(abs(qa - a) < 4) & (abs(qz - z) < 1)]; r[j] = min(r[j], max(brr[k].min() - .35, (lo.max() if len(lo) else 0) + .3))
            R[i] = r
        for i in range(len(ZZ)):
            if np.isnan(R[i, 0]): R[i] = R[i-1]
        P.R = R
    def r(P, a, z):
        a = min(max(abs(a), 0), 180); f = [np.interp(a, AZ, P.R[i]) for i in (max(min(int((z - ZZ[0])/.5), len(ZZ) - 2), 0),)*1]; i = max(min(int((z - ZZ[0])/.5), len(ZZ) - 2), 0); t = min(max((z - ZZ[i])/.5, 0), 1); return S.lerp(f[0], np.interp(a, AZ, P.R[i+1]), t) + 3.0*S.sst(105, 155, a)*max(0, ztop(a) - z)/26 + .7*math.exp(-((a - 90)/22)**2)      # the back flares a little; more air over the arms
    def at(P, a, z, off=0): r = P.r(a, z) + off; q = math.radians(a); return (r*math.sin(q), Y0 - r*math.cos(q), z)
    def front(P, x, z):
        a = 0
        for _ in range(12): a = math.degrees(math.atan2(x, max(P.r(a, z)*math.cos(math.radians(a)), .1)))
        return P.at(a, z)
    def prof(P, a):
        if not hasattr(P, "pc"): P.pc = {}
        if a not in P.pc:
            z = np.linspace(ztop(a), zhem(a), 60); r = np.array([P.r(a, x) for x in z]); r = np.convolve(np.pad(r, 2, "edge"), np.ones(5)/5, "valid"); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(z), np.diff(r)))]); P.pc[a] = z, r, s
        return P.pc[a]
    def pt(P, a, t=None, cm=None, off=0):
        """point on the cloth: t 0 collar .. 1 hem along its length, or cm from the collar; off along the normal"""
        z, r, s = P.prof(a); x = cm if t is None else t*s[-1]; q = math.radians(a); e = [(np.interp(y, s, r), np.interp(y, s, z)) for y in (x, max(x - 1, 0), min(x + 1, s[-1]))]; d = np.array(e[2]) - e[1]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); rr, zz = np.array(e[0]) + n*off
        return np.array([rr*math.sin(q), Y0 - rr*math.cos(q), zz]), np.array([d[0]*math.sin(q), -d[0]*math.cos(q), d[1]]), np.array([n[0]*math.sin(q), -n[0]*math.cos(q), n[1]])
    def w(P, p):
        x = p[0]; k = S.sst(8, 20, x); w = {b: v*(1 - k) for b, v in S.w_tor((0, 0, min(p[2], 131.4))).items()}
        for b, v in S.w_arm(p).items(): w[b] = w.get(b, 0) + v*k
        for b in ("lowerarm_l", "hand_l"):
            if b in w: w["upperarm_l"] = w.get("upperarm_l", 0) + w.pop(b)
        w = dict(sorted(w.items(), key=lambda i: -i[1])[:4]); return w
    def build(P, m):
        far = P.far; A = [0, 34, 74, 90, 106, 140, 180] if far else [0, 11, 22, 34, 46, 58, 70, 80, 90, 101, 113, 126, 140, 154, 167, 180]; T = [0, .4, 1] if far else [0, .12, .25, .4, .58, .79, 1]; mid = lambda p: (p[0]*.3, Y0, 112)
        def g(a, t, off=0):
            p = P.pt(a, t, off=off)[0]
            if a == 0 and not far: p = np.array(P.front(xopen(p[2]), p[2])) + (0, off and .4, 0)
            return tuple(p)
        lay = [[g(a, t) for a in A] for t in T]
        m.grid(lay, [[S.uv("poncho", a/180, .06 + .94*t) for a in A] for t in T], P.w, mid, "+pon")
        if far:
            Q = [P.pt(a, 1) for a in A]; S.fur(m, [q[0] for q in Q], [q[1] for q in Q], [q[2] for q in Q], "furb", P.w, inn=1.6, out=1.9, far=True, tile=1); return
        lip = [tuple(np.array(P.pt(a, 0)[0]) - np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])*1.0 - (0, 0, 1.2)) for a in A]; m.grid([lip, lay[0]], [[S.uv("poncho", a/180, v) for a in A] for v in (0, .06)], P.w, mid, "+pon")
        m.grid([[g(a, t, -.35) for a in A] for t in (.5, 1)], [[S.uv("dark", .5, .5)]*len(A)]*2, P.w, lambda p: tuple((np.array(p) - (0, Y0, 0))*(3, 3, 1)))        # inside, seen under the arms
        L = []; fz = [121.5, 119.2, 116.6, 114.0]
        for z in fz: L.append((P.front(xopen(z), z), (-1, 0, 0), (0, -1, 0)))
        B = [0] + [x for a, b in zip(A[:-1], A[1:]) for x in ((a + b)/2, b)][1:]
        for a in B:
            p, d, n = P.pt(a, 1)
            if a == 0: p = P.front(xopen(p[2]), p[2]); d = S.nrm((-1, 0, -1)); n = (0, -1, 0)
            L.append((p, d, n))
        S.fur(m, *zip(*L), "furb", P.w, inn=2.6, hi=1.35, out=1.8, zig=.55, grp="+pf")
