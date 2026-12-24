"""Warrior's grade 4 Frost set (5 Revnsfjord), traced from the pictures in maps/5 Revnsfjord/set/warrior (method and seams from ../g3).
body.py is a copy of the g0 shape file: same body, seams, arms, legs, fists.
Centimetres on the game's skeleton, front is -Y. Left is +X, right is -X."""
import importlib.util, math, os
import numpy as np
import body as B
from body import Mesh, ip, lerp, sst, smooth, nrm, TOR, torso, w_tor, arm_pt, arm_s, w_arm, path, frame, sk, w_skirt, leg_pt, leg_c, w_leg, FOOT

ISL = B.ISL; ISL.clear()
ISL.update(
    tfront=(8, 8, 396, 396), tback=(420, 8, 184, 396), cape=(620, 8, 280, 396), capein=(916, 8, 100, 58), rail=(916, 82, 100, 16),
    dark=(916, 114, 44, 60), clothin=(976, 114, 40, 60), iron=(916, 190, 44, 110), rope=(976, 190, 40, 110), knot=(916, 316, 44, 88), bone=(976, 316, 40, 88),
    helm=(8, 420, 240, 200), dhead=(264, 420, 190, 110), dneck=(470, 420, 110, 110), djaw=(264, 546, 110, 74), ridge=(390, 546, 190, 74), guardR=(596, 420, 202, 200), guardL=(814, 420, 202, 200),
    cloth=(8, 636, 290, 120), waist=(8, 772, 290, 60), waistb=(8, 848, 290, 46), leg=(314, 636, 170, 190), shin=(500, 636, 250, 174), foot=(766, 636, 250, 174),
    strapC=(8, 910, 40, 106), strap=(64, 910, 40, 106), furs=(120, 910, 60, 106), shieldI=(196, 910, 45, 45), shieldW=(257, 910, 41, 45), boss=(196, 971, 45, 45),
    arm=(314, 842, 170, 174), fist=(500, 826, 240, 190), fore=(756, 826, 190, 190), finger=(962, 826, 54, 80),
)
uv = B.uv
CIN = lambda u, v: uv("capein", u, v)

# ---- kept from g3
def disc(m, c, n, r, h, isl, w, k=10):
    c, n = np.array(c, float), nrm(n); up = nrm(np.array((0, 0, 1.)) - n*n[2]); x = np.cross(up, n)
    A = [2*math.pi*(i + .5)/k for i in range(k + 1)]
    f = lambda q, d: [tuple(c + (x*math.sin(a) + up*math.cos(a))*r*q + n*d) for a in A]
    U = lambda q: [uv(isl, .5 + math.sin(a)*q/2, .5 - math.cos(a)*q/2) for a in A]
    m.grid([f(1.03, -1.4), f(1, h), f(0, h*1.25)], [U(1), U(.97), U(0)], w, tuple(c - n*4))
NL = lambda a: ip([(0, 162.8), (18, 163.6), (36, 165.8), (60, 168), (90, 169), (180, 169.4)], min(abs(a), 360 - abs(a)))
OFF = lambda a: lerp(1.1, 0, sst(85, 125, min(abs(a), 360 - abs(a))))
def shell2(m, zs, FA, BA, off=None, grp="+t"):
    v = lambda z: (B.ZT - z)/(B.ZT - B.ZB)
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, v(z))), (BA, lambda a, z: uv("tback", (180 - a)/90, v(z))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, v(z)))):
        R = [[(a, z(a) if callable(z) else z) for a in A] for z in zs]
        m.grid([[torso(a, z, off[i](a) if off else 0) for a, z in r] for i, r in enumerate(R)], [[f(a, z) for a, z in r] for r in R], w_tor, lambda p: (0, 0, min(p[2], 160)), grp)
HL = [(170.5, 18.0, -16.2, 26.2), (176, 16.8, -16.6, 22.8), (183, 16.0, -16.8, 21.4), (189, 16.0, -16.8, 21.2), (194.5, 15.9, -16.4, 20.8), (199.5, 14.2, -14.8, 18.2), (203.6, 10, -10.6, 13.2), (206, 4.6, -4.4, 8)]
def hp(a, z, off=0):
    w, f, b = (ip(HL, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q)
    return ((w + off)*math.copysign(abs(s)**.9, s), 2 - ((2 - f if c > 0 else b - 2) + off)*math.copysign(abs(c)**.86, c), z)
HW = lambda p: {"head": 1.0}
hu = lambda a, z: uv("helm", abs(a)/180, (206.6 - z)/43.6); HC = lambda p: (0, 3, min(p[2], 192))
hu = lambda a, z: uv("helm", abs(a)/180, (206.6 - z)/43.6); HC = lambda p: (0, 3, min(p[2], 192))
GUARD = [(189.5, -13.4, 11.8, -.5, 16.0), (183, -11.6, 12.4, 0, 15.8), (178.4, -14.8, 9.0, -.6, 15.5), (171, -14.4, 8.6, -3.0, 15.2), (164.0, -13.0, 8.8, -8.4, 13.4)]
_h = importlib.util.spec_from_file_location("warrior_head_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); HEAD = importlib.util.module_from_spec(_h); _h.loader.exec_module(HEAD)
def skin_at(z, y, deep=.5):
    P = 45 + (202.7 - z)/HEAD.K; p = min((HEAD.cm(HEAD.face_pt(u, P)) for u in np.linspace(.3, 1, 60)), key=lambda q: abs(q[1] - y)); return (p[0] - deep, p[1] + deep, z)
def lining(m, far):
    half = []
    for z in ((168, 187) if far else (167, 174, 181, 187)):
        k = [g[::-1] for g in zip(*[[c for c in g] for g in GUARD])]
        y, x = float(np.interp(z, k[0], k[1])), float(np.interp(z, k[0], k[2]))
        half.append(((x - .25, y + .5, z), skin_at(z, y + 2.6)))
    if far:
        return
    for a in (26, 0):
        o = hp(a, 188.6, -.5); P = 45 + (202.7 - 186.9)/HEAD.K; i = HEAD.cm(HEAD.face_pt(a/52, P)); half.append((o, (i[0]*.97, i[1] + .5, 186.9)))
    flip = lambda e: tuple((-p[0], p[1], p[2]) for p in e); E = half + [flip(e) for e in half[-2::-1]]
    rows = [[e[0] for e in E], [e[1] for e in E]]
    n = len(E) - 1
    m.grid(rows, [[uv("dark", .2 + .6*j, .1 + .8*i/n) for i in range(n + 1)] for j in range(2)], HW, lambda p: (p[0], p[1] + 10, p[2]))
def skring(m, A, rows, isl, islb, w=w_skirt, back=None):
    n = len(A) - 1; q = n//4; f = lambda z, i: z(i % n) if callable(z) else z
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        I = range(i0, i1 + 1); U = lambda i: .5 + A[i]/180 if not sd else .5 + (math.copysign(180, A[i]) - A[i])/180
        m.grid([[sk(A[i], f(z, i), o) for i in I] for z, o, v in rows], [[uv(islb if sd else isl, U(i), v) for i in I] for z, o, v in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)
def trouser(m, zs, n):
    D = np.linspace(-180, 180, n + 1)
    o = lambda z, i: (ip([(38, 0), (47, .4), (53, 1.1), (60, .6), (69, 1.4), (82, .9), (96, 0)], z) + (.5 if (i % n + int(z)) % 2 and 50 < z < 80 else 0)) if n > 4 else 0
    m.grid([[leg_pt(d, z, o(z, i)) for i, d in enumerate(D)] for z in zs], [[uv("leg", .5 + d/360, (98 - z)/62) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]))
def wrist_isl(m, far, isl):
    D = np.linspace(-180, 180, 5 if far else 13); hand = set()
    def end(d, c, a, b):
        t, o, q = frame(60); v = o*math.cos(math.radians(d)) + q*math.sin(math.radians(d))
        x, y = v.dot(B.DD), v.dot(B.PS); h = math.hypot(x, y)
        p = tuple(float(k) for k in c + B.DD*a*x/h + B.PS*b*y/h); hand.add(tuple(round(k, 3) for k in p)); return p
    rows = [[arm_pt(36, d, .8) for d in D]] if far else [[arm_pt(s, d) for d in D] for s in (55.5, 60)] + [[end(d, B.G - B.FP*3.4 + B.DD*.3, 5.6, 4.4) for d in D]]
    rows.append([end(d, B.G - B.FP*1.0, 5.2, 4.1) for d in D]); vs = (.16, 1) if far else (.79, .94, .98, 1)
    m.grid(rows, [[uv(isl, .5 + d/360, v) for d in D] for v in vs], lambda p: {"hand_l": 1.0} if tuple(round(float(k), 3) for k in p) in hand else w_arm(p), lambda p: min((path(arm_s(p)), B.G - B.FP*2), key=lambda c: np.linalg.norm(np.array(c) - np.array(p))))

# ---- the Frost set -------------------------------------------------------------------------------------------------------------
def ringset(m, rows, us, isl, vs, w, ref): m.grid(rows, [[uv(isl, u, v) for u in us] for v in vs], w, ref)

# ---- armor: plank cuirass, fur collar, striped sail on a rail, plank shoulders
RAIL = (24.9, 152.4)
HEM = [-9, 9, -3, 12, -7, 10, -5, 13, -2, 8, -10]        # six big torn points
CY = [(36, 33.5), (60, 31.8), (80, 30.2), (100, 28.6), (115, 27.4), (130, 26.4), (152.4, 24.9)]
CC = [(44, 13), (80, 10.5), (115, 7), (140, 2), (150, 0)]
def cape(m, far):
    n = 4 if far else 10; T = [0, .45, 1] if far else [0, .1, .26, .46, .68, .84, 1]; P = []
    for t in T:
        r = []
        for i in range(n + 1):
            u = 2*i/n - 1; a = abs(u); h = HEM[i] if not far else (-7 if i % 2 == 0 else 6)
            z = lerp(RAIL[1], 54 + h, t); x = u*ip([(0, 26.5), (.1, 27), (.3, 30.5), (.6, 37), (1, 44)], t)
            y = ip(CY, z) - ip(CC, z)*a**1.7; wd = smooth(TOR, max(z, 103))
            if abs(x) < wd and z > 103: y = max(y, torso(180 - math.degrees(math.asin(min(1, (abs(x)/wd)**(1/.84)))), z)[1] + 1.0)
            r.append((x, y + (0 if far else 2.4*(i % 2)*sst(.04, .6, t)), z))
        P.append(r)
    def w(p):
        z = p[2]; k = .55*sst(108, 52, z); l = sst(-18, 18, p[0]); q = sst(112, 146, z)
        return {"spine_05": q*(1 - k), "spine_02": (1 - q)*(1 - k), "thigh_l": k*l, "thigh_r": k*(1 - l)}
    m.grid(P, [[uv("cape", i/n, t) for i in range(n + 1)] for t in T], w, lambda p: (p[0]*.55, p[1] - 18, p[2]), back=CIN)
    W = lambda p: {"spine_05": 1.0}; y, z = RAIL; L = 31.5
    if far: m.grid([[(-L, y + 1, z + 1.6), (L, y + 1, z + 1.6)], [(-L, y + 1, z - 1.4), (L, y + 1, z - 1.4)]], [[uv("rail", 0, .4), uv("rail", 1, .4)], [uv("rail", 0, .6), uv("rail", 1, .6)]], W, (0, 0, z)); return
    A = [math.radians(60*i) for i in range(7)]; R = lambda x, r: [(x, y + .5 + r*math.cos(a), z + .3 + r*math.sin(a)) for a in A]
    m.grid([R(-L, 0), R(-L, 1.7), R(L, 1.7), R(L, 0)], [[uv("rail", u, i/6) for i in range(7)] for u in (0, .02, .98, 1)], W, lambda p: (p[0]*.9, y + .5, z + .3))

def collar(m):       # grey fur round the neck, zigzag only at the outer edge
    n = 24; A = [360*i/n - 180 for i in range(n + 1)]; K = [(0, 162.6, 3.4), (45, 165.2, 4.4), (80, 168.6, 5.2), (130, 169.2, 5.0), (180, 168.4, 4.8)]
    zc = lambda a: ip(K, abs(a)); h = lambda a: ip(K, abs(a), 2); j = lambda i: (1.5 if i % 2 else -.5)
    m.grid([[torso(a, zc(a) + .75*h(a), -.2) for a in A], [torso(a, zc(a) + .5*h(a), 2.6) for a in A], [torso(a, zc(a) - .75*h(a) - j(i), 2.2 + .5*(i % 2)) for i, a in enumerate(A)]],
           [[uv("furs", 1 - abs(i % 6 - 3)/3, v) for i in range(n + 1)] for v in (0, .22, .55)], w_tor, lambda p: (p[0]*.55, p[1]*.55, p[2] - 4), "+c")

def pauldron(m, side, far):
    m.s = side; g = 1.3 if side > 0 else 0; isl = "guardL" if side > 0 else "guardR"; up = lambda a: 1.8*max(0, math.cos(math.radians(a)))
    if far:
        A = [-118, -55, 0, 55, 118]
        m.grid([[arm_pt(s, a, o + g + up(a)) for a in A] for s, o in ((-10, 2.4), (3, 7.0), (13.5, 4.4))], [[uv(isl, .5 + a/252, v) for a in A] for v in (0, .4, 1)], lambda p: {"clavicle_l": .78, "upperarm_l": .22}, lambda p: path(arm_s(p))); return
    for s1, H, cl, rows in ((8 + g, 126, .82, ((-10, 1.0, 0), (-9.7, 3.3, .02), (-7, 3.8, .1), (-2, 6.0 + g, .26), (3.4, 6.9 + g, .44), (None, 6.1 + g, .62))), (14.2 + g, 112, .68, ((4.5, 3.8 + g, .66), (None, 5.0 + g, 1)))):
        A = np.linspace(-H, H, 11 if cl > .7 else 9); W = lambda p, cl=cl: {"clavicle_l": cl, "upperarm_l": 1 - cl}; rim = lambda a: s1 - 3.4*(abs(a)/H)**2.2 + (1.0 if abs(a) < 1 else 0); o1 = rows[-1][1]; U = lambda v: [uv(isl, .5 + a/252, v) for a in A]
        m.grid([[arm_pt(rim(a) if s is None else min(s, rim(a) - .4), a, o + up(a)) for a in A] for s, o, _ in rows], [U(v) for *_, v in rows], W, lambda p: path(min(arm_s(p), 14)))
        m.grid([[arm_pt(rim(a), a, o1 + up(a)) for a in A], [arm_pt(rim(a) - .3, a, o1 + up(a) - 1.9) for a in A]], [U(rows[-1][2]), U(rows[-1][2] - .05)], W, lambda p: tuple(np.array(p) - 6*nrm(path(12) - path(4))))
    if side > 0:        # round iron shield boss, lying on the planks
        c = np.array(arm_pt(2.0, 30, 6.9 + up(30))); n = nrm(c - path(1.5)); W = lambda p: {"clavicle_l": .82, "upperarm_l": .18}; f = nrm(np.array((0, -1., 0)) + n*n[1]); x = np.cross(f, n); k = 10; Q = [2*math.pi*i/k for i in range(k + 1)]
        m.grid([[tuple(c + (x*math.sin(q) + f*math.cos(q))*r + n*d) for q in Q] for r, d in ((5.3, -3), (4.9, .7), (3.0, 1.3), (2.3, 2.5), (0, 3.1))], [[uv("boss", .5 + math.sin(q)*r/2, .5 - math.cos(q)*r/2) for q in Q] for r in (1, .95, .6, .45, 0)], W, tuple(c - n*5))
    m.s = 1

def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [104, 133, 160, 174], [-90, -30, 30, 90], [90, 180])
    else:
        FA = [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90]; BA = [90, 112, 134, 157, 180]
        shell2(m, [104, 113, 122, 131, 138, 143, 148, 153, 158, lambda a: lerp(158, NL(a), .55), NL], FA, BA, [OFF]*11)
        shell2(m, [NL, lambda a: NL(a) + .3], FA, BA, [OFF, lambda a: -.3], "+l")
        shell2(m, [lambda a: NL(a) - 2.5, NL, lambda a: 171.2, 174.5], FA, BA, None, "+n")
        collar(m)
        for a, r, isl in ((41, 5.2, "shieldW"), (-41, 4.6, "shieldI")): disc(m, torso(a, 154.6, 2.2), (.45*math.copysign(1, a), -.88, .16), r, 1.3, isl, w_tor, 10)
    cape(m, far)
    for m.s in (1, -1): B.arm(m, [2, 36] if far else [3, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36)
    for s in (1, -1): pauldron(m, s, far)
    m.s = 1; return m

# ---- helm: iron, open face, a wooden dragon's neck and head at the front and a ridge of spikes to the back
NECK = [(-14.6, 189.6, 3.6, 2.6), (-18.2, 197.5, 5.2, 4.4), (-17.6, 205.5, 5.2, 5.2), (-13.4, 212.2, 5.0, 5.2), (-10.6, 219, 5.0, 4.6)]       # y, z, half width, half depth
SKULL = [(-4.6, 219.5, 219.5, 0), (-5.6, 223.4, 215.2, 4.2), (-12.6, 227.2, 213.8, 7.4), (-19, 223.8, 215.0, 6.2), (-26, 220.2, 214.6, 4.8), (-31, 220.4, 214.2, 4.3), (-33, 217.4, 217, .3)]       # y, top, bottom, half width
JAWS = [(-10.5, 214.6, 210.0, 5.0), (-19, 210.8, 207.0, 4.1), (-28.5, 209.6, 206.4, 2.6)]
RIDGE = [(-8.5, 202.6, 1.5), (-5.0, 204.6, 5.8), (-1.5, 205.8, 1.2), (2.0, 206.2, 6.2), (5.6, 205.4, 1.2), (9.2, 203.8, 6.0), (12.4, 201.8, 1.2), (15.6, 199.2, 5.6), (18.4, 196.0, 1.2), (20.4, 192.6, 4.8), (21.0, 188.8, .8)]
def dragon(m, far):
    if far:
        U = [0, .5, 1, 0]
        m.grid([[(0, y - d, z), (w, y + d, z), (-w, y + d, z), (0, y - d, z)] for y, z, w, d in ((-15, 190, 5, 4), (-13, 216, 5, 5))], [[uv("dneck", u, v) for u in U] for v in (.05, .95)], HW, lambda p: (0, -13.5, p[2]))
        m.grid([[(-w, y, a), (w, y, a), (0, y, b), (-w, y, a)] for y, a, b, w in ((-5, 223, 213, 5), (-14, 226, 209, 7.2), (-32, 219, 208, 4))], [[uv("dhead", u, v) for v in (.2, .3, .7, .2)] for u in (.02, .34, .95)], HW, lambda p: (0, p[1], 217))
        for s in (1, -1): m.grid([[(s*2, -9, 224), (s*6.5, -9, 223)], [(s*6.5, -5, 235)]*2], [[uv("ridge", .1, .8), uv("ridge", .15, .8)], [uv("ridge", .12, .1)]*2], HW, (0, 20, 215))
        return
    C = [np.array((0, y, z)) for y, z, *_ in NECK]; rows = []
    for i, (y, z, w, d) in enumerate(NECK):
        t = nrm(C[min(i+1, 4)] - C[max(i-1, 0)]); f = np.array((0, t[2], -t[1])); f = f if f[1] < 0 else -f; rows.append([tuple(C[i] + f*d*math.cos(q) + np.array((w*math.sin(q), 0, 0))) for q in np.linspace(0, 2*math.pi, 7)])
    m.grid(rows, [[uv("dneck", u, 1 - j/4) for u in (0, .333, .667, 1, .667, .333, 0)] for j in range(5)], HW, lambda p: min(C, key=lambda c: abs(c[2] - p[2])))
    def ring(y, a, b, w): h = a - b; H = [(0, a), (.62*w, a - .1*h), (w, a - .5*h), (.72*w, b), (0, b + .06*h)]; return [(x, y, z) for x, z in H] + [(-x, y, z) for x, z in H[-2::-1]]
    V = (0, .25, .5, .75, 1, .75, .5, .25, 0); su = lambda y: max(0, -5.6 - y)/27.4
    m.grid([ring(*r) for r in SKULL], [[uv("dhead", su(r[0]), v) for v in V] for r in SKULL], HW, lambda p: (0, p[1]*.8 - 3, 218))
    J = [[(-w, y, a), (w, y, a), (.6*w, y, b), (-.6*w, y, b), (-w, y, a)] for y, a, b, w in JAWS] + [[(0, -30, 208.8)]*5]
    m.grid(J, [[uv("djaw", u, v) for v in (0, .4, .7, 1, .4)] for u in (0, .45, .92, 1)], HW, lambda p: (0, p[1]*.9 - 2, 209.5))
    for s in (1, -1):        # horns and fangs
        P = [((s*4.0, -11.4, 223.6), 2.1), ((s*7.0, -7.2, 229.6), 1.4), ((s*6.6, -4.6, 236.4), 0)]
        m.grid([[(c[0] + r*math.sin(q), c[1] - r*math.cos(q), c[2]) for q in (0, 2.094, 4.189, 6.283)] for c, r in P], [[uv("ridge", u, v) for u in (.1, .2, .3, .1)] for v in (.85, .5, .06)], HW, lambda p, s=s: (s*5.8, -8, p[2]))
        m.grid([[(s*3.9 + .9*math.sin(q), -28.4 - 1.1*math.cos(q), 215.2) for q in (0, 2.094, 4.189, 6.283)], [(s*3.7, -28.6, 211.2)]*4], [[uv("bone", .5, .5)]*4, [uv("bone", .5, .6)]*4], HW, (s*3.8, -28.4, 216))
    for (y, z), (y2, z2), T in (((-13.4, 204.5), (-10.0, 209.5), (-7.0, 206.6)), ((-9.4, 210.5), (-6.4, 215.4), (-2.6, 213.4)), ((-6.6, 216.4), (-6.2, 222.4), (-.4, 221.6))):
        m.grid([[(0, y, z), (0, y2, z2)], [(0, *T)]*2], [[uv("ridge", .4, .9), uv("ridge", .5, .9)], [uv("ridge", .45, .1)]*2], HW, (-9, y, z), back=lambda u, v: uv("ridge", .4 + .1*u, .9 - .8*v))
def ridge(m):
    n = len(RIDGE); top = []
    for y, z, h in RIDGE: d = nrm((0, y - 2, z - 188)); top.append((0, y + d[1]*h + .32*h, z + d[2]*h - .1*h*(y > 8)))
    m.grid([[(s*2.0, y, z - .8) for y, z, _ in RIDGE] if s else top for s in (1, 0, -1)], [[uv("ridge", i/(n - 1), v) for i in range(n)] for v in (1, .02, 1)], HW, lambda p: (0, 4, 190), flat=False)
def helm(lod):
    m = Mesh(); far = lod == 2; A = np.linspace(-180, 180, 7 if far else 13); zs = [189, 199.5] if far else [189, 195.5, 201.5]; O = 1.3 if far else 0
    m.grid([[hp(a, z, O) for a in A] for z in zs] + [[(0, 2, 206.6)]*len(A)], [[hu(a, z) for a in A] for z in zs] + [[hu(a, 206.6) for a in A]], HW, HC, "+h")
    dragon(m, far)
    for m.s in (1, -1):
        D = [94, 137, 180] if far else [94, 122, 152, 180]; zz = [189, 171] if far else [189, 181, 174, 170.5]
        m.grid([[hp(a, z, O + (2.2 if z < 172 else .8 if z < 176 else 0)) for a in D] for z in zz], [[hu(a, z) for a in D] for z in zz], HW, HC, "+h")
        Q = [GUARD[0], GUARD[3]] if far else [GUARD[0], GUARD[2], GUARD[3], GUARD[4]]; cu = lambda y, z: uv("helm", .06 + .42*(y + 14.5)/14.5, (206.6 - z)/43.6); G = [[(xf, yf, z), (xr, yr, z)] for z, yf, xf, yr, xr in Q]
        m.grid(G, [[cu(p[1], p[2]) for p in r] for r in G], HW, lambda p: (0, -4, p[2]), back=None if far else B.DARK)
    m.s = 1
    if far: return m
    ridge(m); lining(m, far)
    F = np.linspace(-78, 78, 7); lo = lambda a: 188.6 - 2.0*max(0, 1 - abs(a)/27); hi = lambda a: 193.6
    m.grid([[hp(a, z(a), o) for a in F] for z, o in ((lo, -.4), (lo, 1.8), (hi, 1.2))], [[hu(a, z(a)) for a in F] for z in (lo, lo, hi)], HW, HC)
    return m

# ---- pants: rope belt with an anchor, grey fur skirt under leather straps
HJ = [2.5, -4.5, 1.5, -3.5, 3, -5, 2, -4]
point = lambda a: 9*max(0, 1 - abs(a)/30) + 6*max(0, 1 - (180 - abs(a))/34)
STR = [(0, 12, 61)] + [(s*a, 8.6, z) for s in (1, -1) for a, z in ((33, 70), (56, 71.5), (79, 71), (101, 71), (124, 71.5), (147, 70))] + [(180, 12, 66)]
def strap(m, a, h, tip):
    isl = "strapC" if h > 10 else "strap"; rows = [(100, 100, 1.6), (lerp(100, tip, .5), lerp(100, tip, .5), 2.3), (tip + 4, tip, 3.0)]
    m.grid([[sk(a - h, z, o), sk(a, zm, o + .7), sk(a + h, z, o)] for z, zm, o in rows], [[uv(isl, j/2, v + (.0 if j != 1 or v < .9 else 1 - v)) for j in range(3)] for v in (0, .46, .88)], w_skirt, lambda p: (0, 0, p[2]))
def ay(x, z): return sk(0, z)[1] - ip([(88, 3.5), (100, 3.6), (103, 3.9), (110, 3.9), (114, 3.0)], z) + .011*x*x
def rib(m, P, isl, h, v0=0, v1=1, S=ay):       # low ridge along points (x, z, half width) that lies on the belt or the skirt
    n = len(P); L, M, R = [], [], []
    for i, (x, z, w) in enumerate(P): a, b = P[max(i-1, 0)], P[min(i+1, n-1)]; t = np.array((b[0] - a[0], b[1] - a[1]), float); t /= np.linalg.norm(t); q = (x - t[1]*w, z + t[0]*w); r = (x + t[1]*w, z - t[0]*w); L.append((q[0], S(*q) + .5, q[1])); M.append((x, S(x, z) - h*(w > 0), z)); R.append((r[0], S(*r) + .5, r[1]))
    m.grid([L, M, R], [[uv(isl, u, lerp(v0, v1, i/(n - 1))) for i in range(n)] for u in (0, .5, 1)], w_skirt, lambda p: (p[0], 0, p[2]))
def anchor(m):
    rib(m, [(0, 109, 1.3), (0, 90.4, 1.6)], "iron", 1.5); rib(m, [(-5, 105.6, 1.0), (0, 105.6, 1.3), (5, 105.6, 1.0)], "iron", 2.0)
    rib(m, [(-10.2, 101.6, 0), (-9.4, 97.6, 2.3), (-7.0, 93.8, 1.4), (-3.6, 91.2, 1.5), (0, 89.8, 2.0), (3.6, 91.2, 1.5), (7.0, 93.8, 1.4), (9.4, 97.6, 2.3), (10.2, 101.6, 0)], "iron", 1.5)
    rib(m, [(2.7*math.sin(q), 111 + 2.7*math.cos(q), .8) for q in np.linspace(math.pi, 3*math.pi, 9)], "iron", 1.1)
def skirt_y(x, z):
    a = 0
    for q in range(0, 60): 
        if abs(sk(q, z)[0]) >= abs(x): a = q; break
    return sk(a, z)[1] - 3.0
def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21
    if far:
        A = np.linspace(-180, 180, 9)
        skring(m, A, [(115, 1.8, vw(115)), (99, 3.4, vw(99))], "waist", "waistb"); skring(m, A, [(99, 2.4, 0), (76, 3.0, .56), (lambda i: 58 + 5*(i % 2), 2.0, 1)], "cloth", "cloth")
        for m.s in (1, -1): trouser(m, [80, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 29); E = np.linspace(-180, 180, 25)
    skring(m, A, [(112.5, -1.4, .02), (lambda i: 115.4 + 1.9*(i % 2), 2.0, 0), (110, 2.4, vw(110))], "waist", "waistb")                                   # fur over the belt
    skring(m, E, [(z, o, vw(z)) for z, o in ((110.9, 1.2), (110.7, 2.6), (108.4, 4.0), (106.0, 2.9), (103.6, 4.0), (101.2, 2.6), (100.6, .8))], "waist", "waistb")       # two thick ropes on leather
    skring(m, A, [(101.2, 2.2, vw(101)), (lambda i: 97.4 - 3.2*(i % 2), 4.0, 1)], "waist", "waistb")                                                          # fur fringe under it
    skring(m, A, [(100, 0, 0), (80, .5, .46), (lambda i: 62 + HJ[i % 8] - point(A[i % 28]), 1.6, 1)], "cloth", "cloth", back=lambda u, v: uv("clothin", u, v))
    for a, h, t in STR: strap(m, a, h, t)
    for s in (1, -1):
        rib(m, [(s*x, z, .95) for x, z in ((10.6, 101.5), (11.2, 92), (11.8, 82))], "rope", 1.2, S=skirt_y); rib(m, [(s*x, z, w) for x, z, w in ((11.8, 83, 1.2), (12.0, 79, 1.0), (12.1, 75, 1.1), (12.3, 71.5, 2.0), (12.4, 69.6, .9))], "bone", 1.2, S=skirt_y)
        p = np.array(sk(s*24, 106, 3.4)); disc(m, p, nrm((p[0]*.5, p[1], 0)), 3.5, 1.7, "knot", lambda p: {"pelvis": 1.0}, 8)
    anchor(m)
    for m.s in (1, -1): trouser(m, [96, 82, 74, 67, 62, 57, 52, 47, 38], 12)
    m.s = 1; return m

# ---- gloves: fingerless, rope wrapped fore arms between two iron cuffs (both arms share the paint)
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 11); O = [(37.4, .2, 0), (35.4, 2.8, 0), (38.8, 2.4, 0), (41.4, 3.0, 1), (43.8, 1.6, 1), (46.2, 2.8, 1), (48.8, 1.5, 1), (51.2, 2.4, 1), (56.0, 1.9, 0), (56.2, -.6, 0)]
    for m.s in (1, -1):
        wrist_isl(m, far, "fore")
        if not far:
            B.arm(m, [31, 38.5], 12, "fore", 31, 62, lambda s: .15); q = lambda s, d, k: s + .7*k*math.sin(math.radians(d))
            m.grid([[arm_pt(q(s, d, k), d, o) for d in D] for s, o, k in O], [[uv("fore", .5 + d/360, (q(s, d, k) - 31)/31) for d in D] for s, o, k in O], w_arm, lambda p: path(arm_s(p)))
        B.fist(m, far)
    m.s = 1; return m

# ---- boots: one closed leg of fur from the top to inside the foot, a board on the shin, iron toe caps
def boots(lod):
    m = Mesh(); far = lod == 2; n = 4 if far else 14; D = np.linspace(-180, 180, n + 1); Z = lambda i: i % n % 2; V = lambda z: (53 - z)/43; U = lambda d, z: uv("shin", .5 + d/360, V(max(z, 10.6)))
    for m.s in (1, -1):
        if far: rows = [(lambda i: 49, 3.0), (lambda i: 38, 2.6), (lambda i: 15, 2.0), (lambda i: 3, -1.0)]
        else: rows = [(lambda i: 45, .1), (lambda i: 47.6 + 1.6*Z(i), 3.3), (lambda i: 43, 3.4), (lambda i: 39.4 - 2.4*Z(i), 3.6), (lambda i: 39, 1.7), (lambda i: 28, 1.5), (lambda i: 17, 1.6), (lambda i: 12.4 - 2.0*Z(i), 2.9), (lambda i: 13, 1.0), (lambda i: 6, -.2)]
        m.grid([[leg_pt(d, z(i), o) for i, d in enumerate(D)] for z, o in rows], [[U(d, z(i)) for i, d in enumerate(D)] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        if not far:
            C = [(-47, .2), (-42, 1), (0, 1.8), (42, 1), (47, .2)]; T = [(lambda d: 52.4 - 4.6*(abs(d)/47)**1.3, 3.4), (lambda d: 40, 3.0), (lambda d: 28, 1.9), (lambda d: 14.6, 2.4)]
            W = lambda p: {"calf_l": 1.0}
            m.grid([[leg_pt(d, z(d), o + k) for d, k in C] for z, o in T], [[U(d, z(d)) for d, k in C] for z, o in T], W, lambda p: leg_c(p[2]), back=lambda u, v: uv("dark", u, v))
        F = [FOOT[i] for i in (1, 3, 8)] if far else [(y, x, w*1.06, h*1.04) for y, x, w, h in FOOT if y != 12.4]; Q = [-90, 0, 90] if far else [-90.2, -90.1, -90, -58, -24, 24, 58, 90, 90.1, 90.2]
        def fp(f, q):
            y, x, w, h = f; a = abs(q); s = 1 if q > 0 else -1
            if far: return (x + s*w*(q != 0)*1.1, y*1.08, 0 if q else h)
            if a > 90: return (x + s*(w + 1.0), y*1.05, 2.5 if a < 90.15 else 0)
            r = math.radians(a); return (x + s*w*math.sin(r)**.9, y, 2.5 + (h - 2.5)*(1 if a < 30 else max(0, math.cos(r))**.7))
        fw = lambda p: {"foot_l": 1 - sst(-6, -11.5, p[1])*.9, "ball_l": sst(-6, -11.5, p[1])*.9}; fv = lambda q: 1 if abs(q) > 90.15 else .88 if abs(q) > 90 else abs(q)/90*(.82 if not far else 1)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (14.7 - y)/36, fv(q)) for q in Q] for y, *_ in F]
        if not far: rows = [[(18.6, 14.7, 0 if abs(q) > 90.15 else 2.5) for q in Q]] + rows + [[(20.6, -21.6, 0 if abs(q) > 90.15 else 2.5) for q in Q]]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, fw, lambda p: (19, p[1]*.8, 1.5))
    m.s = 1; return m

PIECES = {"helm_g4": (helm, 400, 50), "armor_g4": (armor, 2000, 115), "pants_g4": (pants, 1700, 65), "gloves_g4": (gloves, 950, 45), "boots_g4": (boots, 1000, 65)}
if __name__ == "__main__":
    for k, (f, a, b) in PIECES.items(): print(k, len(f(0).f), "/", a, "|", len(f(2).f), "/", b)
