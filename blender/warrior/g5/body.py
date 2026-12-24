"""Warrior's body and grade 0 leather, traced from warrior-leater.jpg (adapted from the Mage's g0). Centimetres on the game's skeleton, front is -Y.
Everything on one side is built for his left (+X) and mirrored with Mesh.s = -1."""
import importlib.util, math, os
import numpy as np
_s = importlib.util.spec_from_file_location("headshape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); _h = importlib.util.module_from_spec(_s); _s.loader.exec_module(_h)
Mesh, ip, lerp, sst, smooth = _h.Mesh, _h.ip, _h.lerp, _h.sst, _h.smooth
def nrm(v): v = np.array(v, float); return v/np.linalg.norm(v)
ISL = dict(tfront=(8, 8, 440, 400), tback=(464, 8, 200, 400), flap=(680, 8, 336, 150), arm=(680, 174, 336, 234), cloth=(8, 424, 440, 200), panelB=(464, 424, 150, 200), panelA=(630, 424, 200, 200), strap=(846, 424, 60, 200), clothin=(922, 424, 94, 60), dark=(922, 500, 94, 124),
           waist=(8, 640, 440, 88), waistb=(8, 744, 440, 64), leg=(464, 640, 220, 170), shin=(700, 640, 316, 170), fore=(8, 826, 300, 180), fist=(324, 826, 300, 180), foot=(640, 826, 250, 180), finger=(906, 826, 110, 80), palm=(906, 922, 110, 84))
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/1024, 1 - (y + min(max(v, 0), 1)*h)/1024)
DARK = lambda u, v: uv("dark", u, v); CIN = lambda u, v: uv("clothin", u, v)

# ---- torso: z, half width, front y, back y
TOR = [(103, 23, -18.8, 16.8), (115, 23.2, -19, 16.8), (123, 24.2, -20, 17.4), (131, 26.6, -21.6, 19), (139, 29, -22.8, 20.4), (146, 31, -23.2, 21.4), (154, 32, -20.6, 21.8), (160.5, 31, -15.6, 20.2), (165.5, 27, -11.4, 17.6), (169, 18.5, -8.4, 15), (171.2, 11.6, -6.4, 12.4), (174.5, 9.9, -5.7, 11)]
def torso(a, z, off=0):
    w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; x = (w + off)*math.copysign(abs(s)**.84, s); y = yc - ((yc - f) if c > 0 else (b - yc))*math.copysign(abs(c)**.8, c) - off*c
    if c > 0: y -= sum(2.2*math.exp(-((x - k*12.5)/8)**2 - ((z - 148.5)/(4 if z < 148.5 else 7))**2) for k in (-1, 1)) - 1.0*math.exp(-(x/3)**2)*sst(138, 146, z)*sst(166, 158, z)
    else: y += sum(1.6*math.exp(-((x - k*15)/8)**2 - ((z - 155)/9)**2) for k in (-1, 1)) - 1.2*math.exp(-(x/4)**2)*sst(118, 135, z)*sst(168, 160, z)
    return (x, y, z)
SP = [("pelvis", 109.7), ("spine_01", 113.5), ("spine_02", 120.4), ("spine_03", 127.8), ("spine_04", 137), ("spine_05", 154), ("spine_05", 166), ("neck_01", 170), ("neck_02", 174.5)]
def w_tor(p):
    z = p[2]; d = {"neck_02": 1.0}
    if z <= SP[0][1]: return {"pelvis": 1.0}
    for (a, za), (b, zb) in zip(SP, SP[1:]):
        if z <= zb: t = (z - za)/(zb - za); d = {a: 1.0} if a == b else {a: 1 - t, b: t}; break
    c = .5*sst(18, 32, abs(p[0]))*sst(150, 164, z)
    if c > .01: d = {k: w*(1 - c) for k, w in d.items()}; d["clavicle_l" if p[0] > 0 else "clavicle_r"] = c
    return d
ZT, ZB = 174.5, 103
def shell(m, zs, FA, BA):
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, (ZT - z)/(ZT - ZB))), (BA, lambda a, z: uv("tback", (180 - a)/90, (ZT - z)/(ZT - ZB))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, (ZT - z)/(ZT - ZB)))):
        m.grid([[torso(a, z) for a in A] for z in zs], [[f(a, z) for a in A] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")

# ---- arm along the bones; angle 0 is the outer / upper side, +90 the front
IN, SH, EL, WR = np.array([17., 1, 162.5]), np.array([31.4, 0, 163.6]), np.array([50.8, -.8, 139.0]), np.array([65.0, -20.4, 120.7]); L1, L2, L0 = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL), np.linalg.norm(SH - IN)
def path(s):
    f = lambda q: SH + (SH - IN)*q/L0 if q < 0 else SH + (EL - SH)*q/L1 if q < L1 else EL + (WR - EL)*(q - L1)/L2
    return sum(f(s + d) for d in (-3.6, -1.8, 0, 1.8, 3.6))/5
ARM = [(-14, 6.5), (-6, 7.6), (0, 9.2), (5, 11.0), (10, 11.3), (15, 10.6), (20, 10.3), (26, 9.4), (31, 8.4), (36, 8.7), (41, 8.8), (48, 7.6), (56, 5.8), (62, 5.0)]
def frame(s): t = nrm(path(s + .8) - path(s - .8)); o = np.array([.82, 0, .58]); o = nrm(o - t*o.dot(t)); b = np.cross(t, o); return t, o, b if b[1] < 0 else -b
def rad(s, deg):       # deltoid outside, biceps in front, triceps behind, big fore arm
    g = lambda c, w: math.exp(-(((deg - c + 180) % 360 - 180)/w)**2); e = lambda c, w: math.exp(-((s - c)/w)**2)
    return smooth(ARM, s) + 1.0*g(15, 60)*e(8, 6) - .8*g(0, 60)*e(17, 3.5) + 1.3*g(85, 45)*e(20, 6) + 1.2*g(-95, 50)*e(17, 7) + .9*g(20, 60)*e(38, 5)
def arm_pt(s, deg, off=0): t, o, b = frame(s); q = math.radians(deg); r = rad(s, deg) + off; return tuple(path(s) + o*r*math.cos(q) + b*r*math.sin(q))
_q = np.linspace(-14, 64, 157); _P = np.array([path(x) for x in _q])
def arm_s(p): return float(_q[np.argmin(np.linalg.norm(_P - np.array(p), axis=1))])
def w_arm(p):
    s = arm_s(p)
    if s < 8: t = sst(-6, 7, s); return {"clavicle_l": 1 - t, "upperarm_l": t}
    if s < 45: t = sst(L1 - 6, L1 + 6, s); return {"upperarm_l": 1 - t, "lowerarm_l": t}
    t = sst(59, 64, s); return {"lowerarm_l": 1 - t, "hand_l": t}
def arm(m, ss, n, isl, s0, s1, off=lambda s: 0, jag=None):
    D = np.linspace(-180, 180, n + 1); S = lambda s, i: s + (jag(i % n) if jag and s == ss[0] else 0)
    m.grid([[arm_pt(S(s, i), d, off(s)) for i, d in enumerate(D)] for s in ss], [[uv(isl, .5 + d/360, (S(s, i) - s0)/(s1 - s0)) for i, d in enumerate(D)] for s in ss], w_arm, lambda p: path(arm_s(p)), "arm" + isl + str(off(ss[-1])))
JAG = [0, 2.6, .6, 3.2, 1.2, 2.2, -.4, 3.0, .8, 2.4]
def flap(m, far):       # sleeve cap with a ragged rim
    A = [-125, -90, -45, 0, 45, 90, 125] if far else [-122, -96, -72, -50, -28, -8, 12, 34, 56, 78, 100, 122]; W = lambda p: (lambda d: {k: d.get(k, 0)*.6 + (.4 if k == "clavicle_l" else 0) for k in ("clavicle_l", "upperarm_l")})(w_arm(p)); rim = lambda i, a: 7.6 + (JAG[i % 10] - 1.2)*1.0 - 3.2*(abs(a)/122)**2
    if far: m.grid([[arm_pt(7.6 + 1.6*(-1)**i - 2.5*(abs(a)/125)**2 if s is None else s, a, o) for i, a in enumerate(A)] for s, o in ((-11, 1), (0, 2.2), (None, 2.8))], [[uv("flap", .5 + a/250, v) for a in A] for v in (0, .5, .98)], W, lambda p: path(arm_s(p))); return
    m.grid([[arm_pt(rim(i, a) if s is None else s, a, o + (.5*(i % 2) if s is None else 0)) for i, a in enumerate(A)] for s, o in ((-11, .8), (-4, 1.5), (2, 1.5), (None, 2.6), (3, .2))], [[uv("flap", .5 + a/244, v) for a in A] for v in (0, .3, .6, .99, .93)], W, lambda p: path(arm_s(p)))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: shell(m, [104, 131, 154, 166, 174], [-90, -30, 30, 90], [90, 180])
    else: shell(m, [104, 113, 122, 131, 138, 143, 148, 153, 158, 162.5, 166, 169, 171.2, 174.5], [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90], [90, 112, 134, 157, 180])
    for m.s in (1, -1):
        arm(m, [2, 36] if far else [0, 5, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36); flap(m, far)
        if not far: arm(m, [16.4, 16.401, 21.6, 21.601], 12, "arm", -2, 36, lambda s: .8 if s in (16.401, 21.6) else -.3)
    m.s = 1; return m

# ---- waist, skirt, legs
SK = [(46, 34, -20.6, 19.6), (64, 33, -22.4, 21.2), (78, 31, -23, 21.6), (92, 28.2, -22.4, 20.6), (100, 26.2, -21.6, 19.6), (106, 25.2, -20.8, 18.8), (119, 25.0, -20.6, 18.4)]
def sk(a, z, off=0): w, f, b = (smooth(SK, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; return ((w + off)*math.copysign(abs(s)**.92, s), yc - ((b - f)/2 + off)*math.copysign(abs(c)**.9, c), z)
def w_skirt(p):
    if p[2] > 104: return w_tor(p)
    k = .8*sst(101, 66, p[2]); l = sst(-15, 15, p[0]); return {"pelvis": 1 - k, "thigh_l": k*l, "thigh_r": k*(1 - l)}
CJ = [0, 5, -3, 4, -1, 6, 0, 4, -4, 5, 1, 6, -2, 3]
def hemz(a):        # a deep point in front and one behind
    a = (a + 180) % 360 - 180; return 60.5 - 12.5*max(0, 1 - abs(a)/24) - 9*max(0, 1 - (180 - abs(a))/22)
def half(isl, a): a = (a + 180) % 360 - 180; return .5 + a/180 if abs(a) <= 90 else .5 + (math.copysign(180, a) - a)/180
def ring(m, A, rows, w=w_skirt, back=None):       # rows: (z of (i, a), offset, v, front island, back island); split at the sides so the islands do not smear
    n = len(A) - 1; q = n//4
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        m.grid([[sk(A[i], z(i % n, A[i]), o + .7*(i % 2)*(o2)) for i in range(i0, i1 + 1)] for z, o, o2, v, F, B in rows], [[uv(B if sd else F, (.5 + A[i]/180) if not sd else (.5 + (math.copysign(180, A[i] or 1) - A[i])/180), v if not callable(v) else v(z(i % n, A[i]))) for i in range(i0, i1 + 1)] for z, o, o2, v, F, B in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)
def panel(m, isl, a0, a1, tips, off, back=None, top=101, flare=1.3):       # tips: hem heights from a0 to a1
    n = len(tips) - 1; pts, uvs = [], []; lo = min(tips)
    for v in (0, .5, 1): pts.append([sk(lerp(a0, a1, i/n) + (0 if v else 0), lerp(top, t, v), off + flare*v) for i, t in enumerate(tips)]); uvs.append([uv(isl, i/n, lerp(top, t, v)*-1/(top - lo) + top/(top - lo)) for i, t in enumerate(tips)])
    m.grid(pts, uvs, w_skirt, lambda p: (0, 0, p[2]), back=back)
KN = lambda: 0
LEGC = [(4, 18.5, 4.4), (10.7, 18.3, 4.0), (58, 16.3, -.1), (106.7, 13.7, 0)]
LEGR = [(4, 6.2), (10.7, 6.0), (17, 6.6), (24, 8.0), (33, 9.8), (41, 10.0), (48, 9.2), (55, 9.4), (60, 9.7), (67, 10.6), (78, 12.0), (88, 12.9), (98, 13.0)]
def leg_c(z): return (ip(LEGC, z, 1), ip(LEGC, z, 2), z)
def leg_pt(deg, z, off=0):
    g = lambda c, w: math.exp(-(((deg - c + 180) % 360 - 180)/w)**2); e = lambda c, w: math.exp(-((z - c)/w)**2); r = smooth(LEGR, z) + off + 1.3*g(0, 40)*e(58.5, 4) + 1.0*g(30, 40)*e(75, 8) + 1.7*g(180, 60)*e(39, 8) - .6*g(180, 50)*e(57, 5); q = math.radians(deg); c = leg_c(z); return (c[0] + r*math.sin(q), c[1] - r*math.cos(q), z)
def w_leg(p):
    z = p[2]
    if z > 82: t = sst(104, 88, z); return {"pelvis": 1 - t, "thigh_l": t}
    if z > 36: t = sst(65, 51, z); return {"thigh_l": 1 - t, "calf_l": t}
    t = sst(15, 8, z); return {"calf_l": 1 - t, "foot_l": t}
def leg(m, zs, n): D = np.linspace(-180, 180, n + 1); m.grid([[leg_pt(d, z) for d in D] for z in zs], [[uv("leg", .5 + d/360, (98 - z)/62) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]))
def buckle(m):
    f = lambda x, z, d: (x, sk(0, 105)[1] - 2.2 - d, 105 + z); O = [(-4.6, 5.8), (4.6, 5.8), (4.6, -5.8), (-4.6, -5.8), (-4.6, 5.8)]; U = lambda x, z: uv("waist", .5 + x/78, (118 - 105 - z)/21)
    m.grid([[f(x, z, -1) for x, z in O], [f(x, z, .9) for x, z in O], [f(0, z*0, .9) for x, z in O]], [[U(x, z) for x, z in O]]*2 + [[U(0, 0)]*5], lambda p: {"pelvis": 1.0}, (0, 0, 105), flat=True)
def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21; vc = lambda z: (100 - z)/52
    if far:
        A = np.linspace(-180, 180, 9); ring(m, A, [(lambda i, a: 115, 1.2, 0, vw, "waist", "waistb"), (lambda i, a: 99, 2.2, 0, vw, "waist", "waistb")]); ring(m, A, [(lambda i, a: 99, 2, 0, lambda z: 0, "panelA", "panelA"), (lambda i, a: 74 + 3*(-1)**i, 2, 0, lambda z: .84, "panelA", "panelA")]); ring(m, A, [(lambda i, a: 78, 1.2, 0, vc, "cloth", "cloth"), (lambda i, a: hemz(a) - 2 + 4*(-1)**i, .3, 0, vc, "cloth", "cloth")])
        for m.s in (1, -1): leg(m, [80, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 33)
    ring(m, A, [(lambda i, a: 113, -1.6, 0, .15, "waist", "waistb"), (lambda i, a: 115.6 + .5*CJ[(i*3) % 14]*.6, 1.5, 0, vw, "waist", "waistb"), (lambda i, a: 110, 1.3, 0, vw, "waist", "waistb")])
    B = np.linspace(-180, 180, 21); ring(m, B, [(lambda i, a, z=z: z, o, 0, vw, "waist", "waistb") for z, o in ((110.2, .8), (110, 2.4), (100, 2.8), (99.8, .8))])
    ring(m, A, [(lambda i, a: 101, 1.4, 0, vw, "waist", "waistb"), (lambda i, a: 97.2 + .32*CJ[(i*5) % 14], 3.4, 0, vw, "waist", "waistb")])
    ring(m, A, [(lambda i, a: 100, 0, 0, vc, "cloth", "cloth"), (lambda i, a: 80, -.3, 1, vc, "cloth", "cloth"), (lambda i, a: hemz(a) + CJ[i % 14], .2, 1.6, vc, "cloth", "cloth")], back=CIN)
    panel(m, "panelB", -23, 17, [77, 71, 74, 66.5, 73, 70, 76], 1.6); panel(m, "panelA", -97, -26, [75, 71, 74.5, 71, 75, 70, 73, 78], 1.4); panel(m, "panelA", 97, 24, [75, 71, 74.5, 71, 75, 70, 73, 78], 1.4)
    panel(m, "panelA", 100, 146, [75, 72, 76, 70, 74, 77], 1.4); panel(m, "panelA", 260, 214, [75, 72, 76, 70, 74, 77], 1.4); panel(m, "panelB", 149, 211, [76, 72, 75, 67, 74, 71, 76], 1.6)
    panel(m, "strap", 18, 26, [79, 75, 79], 3.2, top=104, flare=-.1); buckle(m)
    for m.s in (1, -1): leg(m, [96, 82, 72, 65, 61, 57, 53, 47, 38], 12)
    m.s = 1; return m

# ---- gloves: bare hands closed round a grip, fore arms with bracers (left; the right one is its mirror)
G = np.array([67.4, -25.5, 114.8]); DD = nrm((.32508, -.93322, .15304)); FF = nrm(WR - EL); FP = nrm(FF - DD*FF.dot(DD)); PS = np.cross(DD, FP); PS = PS if PS[0] < 0 else -PS       # blade direction, knuckles, palm side
HAND = lambda p: {"hand_l": 1.0}
def tube(m, c, r, n, isl, up=DD, cap=True):
    c = [np.array(x, float) for x in c]; A = np.linspace(0, 360, n + 1); pts, uvs = [], []; vs = np.linspace(0, 1, len(c))
    for i, p in enumerate(c): t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = nrm(up - t*np.dot(up, t)); b = np.cross(t, a); b = b if b.dot(PS) > 0 else -b; pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A]); uvs.append([uv(isl, d/360, vs[i]) for d in A])
    if cap: pts.append([tuple(c[-1] + nrm(c[-1] - c[-2])*min(r[-1])*.6)]*(n + 1)); uvs.append([uv(isl, d/360, 1) for d in A])
    m.grid(pts, uvs, HAND, lambda p: min(c, key=lambda q: np.linalg.norm(q - np.array(p))))
def fist(m, far):
    A = np.linspace(0, 360, 5 if far else 13); H = [-5.4, 5.4] if far else [-5.5, -4.6, -2.6, 0, 2.6, 4.8, 5.6]; sq = lambda x: math.copysign(abs(x)**.75, x); pts, uvs = [], []
    for h in H:
        k = 1 if far else .8 if abs(h) > 5 else 1; pts.append([tuple(G + DD*h + (-PS*4.3*sq(math.cos(math.radians(a))) + FP*4.7*sq(math.sin(math.radians(a))))*k) for a in A]); uvs.append([uv("fist", a/360, (h + 5.6)/11.2) for a in A])
    ends = [H[0]] if not far else []; pts = pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = uvs + [uvs[-1]]
    for h in ends: pts = [[tuple(G + DD*h)]*len(A)] + pts; uvs = [uvs[0]] + uvs
    m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    tube(m, [G + DD*2.8 - FP*3.6 + PS*1.4, G + DD*5.0 - FP*.8 + PS*4.0, G + DD*4.0 + FP*2.8 + PS*4.6], [(1.9, 1.8), (1.7, 1.6), (1.2, 1.2)], 6, "finger")
def wrist(m, far):       # one closed skin from the fore arm into the back of the fist
    D = np.linspace(-180, 180, 5 if far else 13); hand = set()
    def end(d, c, a, b): t, o, q = frame(60); v = o*math.cos(math.radians(d)) + q*math.sin(math.radians(d)); x, y = v.dot(DD), v.dot(PS); h = math.hypot(x, y); p = tuple(float(k) for k in c + DD*a*x/h + PS*b*y/h); hand.add(tuple(round(k, 3) for k in p)); return p
    rows = [[arm_pt(36, d, .8) for d in D]] if far else [[arm_pt(s, d) for d in D] for s in (55.5, 60)] + [[end(d, G - FP*3.4 + DD*.3, 5.6, 4.4) for d in D]]
    rows.append([end(d, G - FP*1.0, 5.2, 4.1) for d in D]); vs = (.16, 1) if far else (.79, .94, .98, 1)
    m.grid(rows, [[uv("fore", .5 + d/360, v) for d in D] for v in vs], lambda p: {"hand_l": 1.0} if tuple(round(float(k), 3) for k in p) in hand else w_arm(p), lambda p: min((path(arm_s(p)), G - FP*2), key=lambda c: np.linalg.norm(np.array(c) - np.array(p))))
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        wrist(m, far)
        if not far:
            arm(m, [31, 38.5], 12, "fore", 31, 62, lambda s: .15); O = {37.2: .2, 36: 2.6, 38.6: 1.5, 48: 1.2, 56.2: 1.1, 57.6: 1.9, 57.7: -.8}; D = np.linspace(-180, 180, 13); jg = lambda s, i: s + (1.8*(i % 2) - 1.4*abs(math.cos(math.radians(D[i]))) if s == 36 else 0)
            m.grid([[arm_pt(jg(s, i), d, o) for i, d in enumerate(D)] for s, o in O.items()], [[uv("fore", .5 + d/360, (jg(s, i) - 31)/31) for i, d in enumerate(D)] for s in O], w_arm, lambda p: path(arm_s(p)))
        fist(m, far)
    m.s = 1; return m

# ---- boots: cloth and straps round the shins, sandals
FOOT = [(14, 18.6, 3.6, 5), (12.4, 18.6, 5.4, 9.5), (8, 18.6, 6.3, 13.5), (2, 18.8, 6.4, 13.5), (-4, 19.3, 6.7, 10.2), (-9.5, 19.9, 7.5, 7.9), (-15, 20.4, 7.5, 6.3), (-18.8, 20.6, 5.8, 5.0), (-20.6, 20.6, 3.4, 3.8)]
def boots(lod):
    m = Mesh(); far = lod == 2; n = 4 if far else 14; D = np.linspace(-180, 180, n + 1); J = lambda i: 1.5*(i % n % 2); U = lambda d, z: uv("shin", .5 + d/360, (49 - z)/37)
    for m.s in (1, -1):
        rows = [(lambda i: 47, 2.3), (lambda i: 39, 2.5), (lambda i: 30, 1), (lambda i: 12, 1)] if far else [(lambda i: 44, .1), (lambda i: 46.8 + J(i), 2.3), (lambda i: 41.5, 2.2), (lambda i: 38.4 - J(i), 2.7), (lambda i: 38.2, 1.2), (lambda i: 32, 1.2), (lambda i: 25, 1.2), (lambda i: 19.5, 1.2), (lambda i: 16.8, 1.3), (lambda i: 13.2 + J(i), 2.3), (lambda i: 15, .1)]
        m.grid([[leg_pt(d, z(i), o) for i, d in enumerate(D)] for z, o in rows], [[U(d, z(i)) for i, d in enumerate(D)] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        F = [FOOT[i] for i in (1, 3, 8)] if far else FOOT; Q = [-90, 0, 90] if far else [-90.2, -90.1, -90, -62, -32, 0, 32, 62, 90, 90.1, 90.2]
        def fp(f, q):
            y, x, w, h = f; a = abs(q); s = 1 if q > 0 else -1
            if far: return (x + s*w*(q != 0)*1.1, y*1.08, 0 if q else h)
            if a > 90: return (x + s*(w + 1.0), y*1.05, 2.3 if a < 90.15 else 0)
            r = math.radians(a); return (x + s*w*math.sin(r)**.9, y, 2.3 + (h - 2.3)*max(0, math.cos(r))**.8)
        fw = lambda p: {"foot_l": 1 - sst(-6, -11.5, p[1])*.9, "ball_l": sst(-6, -11.5, p[1])*.9}; fv = lambda q: 1 if abs(q) > 90.15 else .88 if abs(q) > 90 else abs(q)/90*(.82 if not far else 1)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (14.7 - y*1.0)/36, fv(q)) for q in Q] for y, *_ in F]
        if not far: rows = [[(18.6, 14.7, 0 if abs(q) > 90.15 else 2.3) for q in Q]] + rows + [[(20.6, -21.6, 0 if abs(q) > 90.15 else 2.3) for q in Q]]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, fw, lambda p: (19, p[1]*.8, 1.5))
    m.s = 1; return m
PIECES = {"armor_g0": (armor, 2000, 115), "pants_g0": (pants, 1700, 65), "gloves_g0": (gloves, 950, 45), "boots_g0": (boots, 1000, 65)}
