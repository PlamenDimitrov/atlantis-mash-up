"""Warrior's grade 5 Shogun set (6 Hinokawa, "The Crab General"), from the pictures in maps/6 Hinokawa/set/warrior (method and seams from ../g4).
body.py is a copy of the g0 shape file: same body, seams, arms, legs, fists.
Centimetres on the game's skeleton, front is -Y. Left is +X, right is -X."""
import math
import numpy as np
import body as B
from body import Mesh, ip, lerp, sst, smooth, nrm, TOR, torso, w_tor, arm_pt, arm_s, w_arm, path, frame, sk, w_skirt, leg_pt, leg_c, w_leg, FOOT

ISL = B.ISL; ISL.clear()
ISL.update(
    tfront=(8, 8, 396, 396), tback=(420, 8, 130, 396), cape=(566, 8, 300, 396), clawp=(882, 8, 134, 200), platL=(882, 224, 62, 180), horn=(960, 224, 56, 82), claw=(960, 322, 56, 82),
    dome=(8, 420, 200, 110), neckg=(8, 546, 200, 100), sode=(224, 420, 220, 226), tasC=(460, 420, 120, 226), tasS=(596, 420, 140, 226), shinp=(752, 420, 110, 226), knee=(878, 420, 138, 100),
    fuki=(878, 536, 61, 60), knot=(955, 536, 61, 60), capein=(878, 612, 61, 34), dark=(955, 612, 61, 34),
    arm=(8, 662, 170, 174), leg=(8, 852, 170, 164), shin=(194, 662, 240, 174), foot=(194, 852, 240, 164), fist=(450, 662, 240, 174), fore=(450, 852, 240, 164), finger=(706, 662, 54, 80), ropeend=(706, 758, 54, 258),
    rope=(776, 662, 240, 40), sash=(776, 718, 240, 50), cloth=(776, 784, 240, 110), skfar=(776, 910, 240, 106),
)
uv = B.uv
CIN = lambda u, v: uv("capein", u, v)
RIN = lambda u, v: uv("dark", u, v)       # dark red inside of plates

def tub(m, C, R, n, isl, w, up=(0, 1, 0), v0=0, v1=1, cap=True):
    """Horn or rope along points C, half sizes R = (along up, across). u = .5 is the side away from up."""
    C = [np.array(c, float) for c in C]; A = np.linspace(0, 360, n + 1); P, U = [], []; k = len(C) - 1
    for i, c in enumerate(C):
        t = nrm(C[min(i+1, k)] - C[max(i-1, 0)]); a = np.array(up, float); a = nrm(a - t*a.dot(t)); b = np.cross(t, a)
        P.append([tuple(c + a*R[i][0]*math.cos(math.radians(d)) + b*R[i][1]*math.sin(math.radians(d))) for d in A]); U.append([uv(isl, d/360, lerp(v0, v1, i/k)) for d in A])
    if cap: P.append([tuple(C[-1] + nrm(C[-1] - C[-2])*min(R[-1])*.6)]*(n + 1)); U.append(U[-1])
    m.grid(P, U, w, lambda p: min(C, key=lambda c: np.linalg.norm(c - np.array(p))))

# ---- armor: crab shell cuirass with an angry face, gold collar, three-plate shoulders, short split cape
NL = lambda a: ip([(0, 162.8), (18, 163.6), (36, 165.8), (60, 168), (90, 169), (180, 169.4)], min(abs(a), 360 - abs(a)))
BROW = [(0, 150.6), (3, 151.4), (7, 151.6), (12, 153.6), (17, 155.4), (22, 156.6)]
def rel(a, z):       # low relief of the face: heavy brows, deep eyes, broad nose, cheek and lip plates
    if not -90 < a < 90: return 0
    x = smooth(TOR, z)*abs(math.sin(math.radians(a)))**.84/1.1; g = lambda c, w: math.exp(-((x - c)/w)**2); e = lambda c, w: math.exp(-((z - c)/w)**2)
    r = 1.2*e(142, 10) + 1.1*e(ip(BROW, x), 2.0)*sst(.5, 4, x)*sst(26, 19, x) - .8*g(11.5, 5)*e(148.8, 1.8) + 2.2*g(0, 4)*e(145, 3.4) + 1.2*g(14, 6)*e(143.6, 2.8) + 1.5*g(7, 5)*e(136.5, 3.4) - .8*sst(20, 12, x)*e(131.2, 1.5) + .9*g(4, 8)*e(126.5, 2.6)
    return r*sst(114, 120, z)*sst(75, 55, abs(a))
OFF = lambda a, z: lerp(1.3, .2, sst(85, 125, min(abs(a), 360 - abs(a)))) + rel(a, z)
def shell2(m, zs, FA, BA, off, grp):
    v = lambda z: (B.ZT - z)/(B.ZT - B.ZB)
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, v(z))), (BA, lambda a, z: uv("tback", (180 - a)/90, v(z))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, v(z)))):
        R = [[(a, z(a) if callable(z) else z) for a in A] for z in zs]
        m.grid([[torso(a, z, off[i](a, z)) for a, z in r] for i, r in enumerate(R)], [[f(a, z) for a, z in r] for r in R], w_tor, lambda p: (0, 0, min(p[2], 160)), grp)

CX = [(0, 18.5), (.1, 22.5), (.3, 27), (.6, 31.5), (1, 36)]; CTOP, CBOT, SPLIT = 167.6, 87.0, .54
CY = [(80, 29), (88, 28.6), (100, 27.8), (108, 27), (118, 25.2), (130, 23.8), (146, 23), (154, 22.6), (168, 16)]
CC = [(80, 10), (105, 9), (130, 7.5), (150, 9), (168, 9)]
gap = lambda t: 4.2*max(0, (t - SPLIT)/(1 - SPLIT))
LIFT = {False: 2.0, True: 4.0}       # above the back plate, so that the shoulder blades do not poke through between two points
def cape(m, far):
    T = [0, .5, 1] if far else [0, .08, .16, .26, .4, SPLIT, .7, .85, 1]; n = 2 if far else 5
    def w(p):
        z = p[2]; k = .5*sst(108, 60, z); l = sst(-18, 18, p[0]); q = sst(112, 146, z)
        return {"spine_05": q*(1 - k), "spine_02": (1 - q)*(1 - k), "thigh_l": k*l, "thigh_r": k*(1 - l)}
    for s in (1, -1):
        P, U = [], []
        for t in T:
            r, q = [], []; xm = ip(CX, t)
            for i in range(n + 1):
                x = lerp(gap(t), xm, i/n); a = x/xm; z = lerp(CTOP, CBOT + 1.6*math.sin(a*5), t); y = ip(CY, z) - ip(CC, z)*a**1.7; wd = smooth(TOR, max(z, 103))
                if x < wd and z > 103: y = max(y, torso(180 - math.degrees(math.asin(min(1, (x/wd)**(1/.84)))), z)[1] + (LIFT[far]))
                r.append((s*x, y + (0 if far else 1.7*(i % 2)*sst(.08, .6, t)), z)); q.append(uv("cape", .5 - s*a/2, t))
            P.append(r); U.append(q)
        m.grid(P, U, w, lambda p: (p[0]*.55, p[1] - 18, p[2]), "+cape", back=CIN)

def pauldron(m, side, far):       # his left is bigger, with a gold flange and a horn
    m.s = side; big = side > 0; k = 1 if big else .84; g = 1.0 if big else 0; s0 = -5.4 if big else -3.6; up = lambda a: 1.4*max(0, math.cos(math.radians(a)))
    if far:
        A = [-100, -50, 0, 50, 100]; m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((s0, 2.6 + g), (5*k, 5.0 + g), (17*k, 4.4 + g))], [[uv("sode", .5 + a/200, v) for a in A] for v in (.04, .5, 1)], lambda p: {"clavicle_l": .6, "upperarm_l": .4}, lambda p: path(arm_s(p)))
        if big: c = np.array(arm_pt(-1, 5, 3.6)); m.grid([[tuple(c + np.array(d)) for d in ((-2, -2, 0), (2, -2, 0), (0, 2, 0), (-2, -2, 0))], [tuple(c + np.array((2, 0, 10)))]*4], [[uv("horn", u, 0) for u in (.2, .5, .8, .2)], [uv("horn", .5, 1)]*4], lambda p: {"clavicle_l": .8, "upperarm_l": .2}, tuple(c + np.array((0, 0, 3))))
        m.s = 1; return
    for i, (a0, a1, H, o0, o1, cl) in enumerate(((s0, 4.4*k, 104, 2.8, 5.0, .8), (3.0*k, 10.8*k, 96, 3.4, 5.4, .55), (9.4*k, 17.6*k, 88, 3.4, 5.8, .32))):
        A = [-H, -H + 6, -58, -28, 0, 28, 58, H - 6, H]; W = lambda p, cl=cl: {"clavicle_l": cl, "upperarm_l": 1 - cl}; tk = lambda a, H=H: -2.2 if abs(a) == H else 0; U = lambda v, i=i, H=H: [uv("sode", .5 + a/(2*H), (i + v)/3) for a in A]
        rows = [(a0, o0 + g, .03), (lerp(a0, a1, .55), lerp(o0, o1, .75) + g, .55), (a1, o1 + g, .97), (a1 - .2, o1 + g - 1.6, .99)]
        m.grid([[arm_pt(s, a, max(.5, o + up(a) + tk(a))) for a in A] for s, o, _ in rows], [U(v) for *_, v in rows], W, lambda p: path(arm_s(p)))
    if big:
        W = lambda p: {"clavicle_l": .8, "upperarm_l": .2}; A = [-62, -36, -12, 12, 36, 62]; h = lambda a: 7.4 - 2.6*(abs(a)/62)**2
        m.grid([[arm_pt(s0 + .2, a, 2.2 + g) for a in A], [arm_pt(s0 - .3, a, h(a) + g) for a in A]], [[uv("claw", .15 + .7*i/5, v) for i in range(6)] for v in (.9, .1)], W, lambda p: tuple(np.array(path(-12))), back=lambda u, v: uv("claw", .1 + .5*u, .9 - .8*v))
        c = np.array(arm_pt(-.4, 12, 4.4 + g)); n = nrm(c - path(-.4)); n = nrm(n + np.array((.25, 0, 0))); f = np.array((-.45, 0, 1.))
        tub(m, [c - n*1.2, c + n*2.4, c + n*5.2 + f*1.2, c + n*7.4 + f*3.6], [(2.3, 2.3), (1.9, 1.9), (1.3, 1.3), (.5, .5)], 6, "horn", W)
    m.s = 1

def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [104, 133, 160, 174], [-90, -30, 30, 90], [90, 180])
    else:
        FA = [5, 12, 20, 30, 42, 57, 73, 90]; FA = [-a for a in FA[::-1]] + [0] + FA; BA = [90, 118, 148, 180]; CA = [-90, -62, -40, -20, 0, 20, 40, 62, 90]
        shell2(m, [104, 112, 119, 125.5, 131, 135.5, 140, 143.6, 146.2, 149, 152, 155, lambda a: lerp(155, NL(a), .5), NL], FA, BA, [OFF]*14, "+t")
        shell2(m, [lambda a: NL(a) - 2.7, lambda a: NL(a) - 1.4, lambda a: NL(a) - .1, NL], CA, BA, [lambda a, z: 1.2, lambda a, z: 2.7, lambda a, z: 1.9, lambda a, z: -.5], "+c")
        shell2(m, [lambda a: NL(a) - 1.5, lambda a: 171.2, 174.5], CA, BA, [lambda a, z: 0]*3, "+n")
    cape(m, far)
    for m.s in (1, -1): B.arm(m, [2, 36] if far else [4, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36)
    for s in (1, -1): pauldron(m, s, far)
    m.s = 1; return m

# ---- helm: crab shell dome, stepped neck guard, turned-back plates, two gold claws
HL = [(170.5, 18.0, -16.2, 26.2), (176, 16.8, -16.6, 22.8), (183, 16.0, -16.8, 21.4), (189, 16.0, -16.8, 21.2), (194.5, 15.9, -16.4, 20.8), (199.5, 14.2, -14.8, 18.2), (203.6, 10, -10.6, 13.2), (206, 4.6, -4.4, 8)]
def hp(a, z, off=0):
    w, f, b = (ip(HL, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q)
    return ((w + off)*math.copysign(abs(s)**.9, s), 2 - ((2 - f if c > 0 else b - 2) + off)*math.copysign(abs(c)**.86, c), z)
HW = lambda p: {"head": 1.0}
hu = lambda a, z: uv("dome", abs(a)/180, (206.8 - z)/18.8); HC = lambda p: (0, 3, min(p[2], 192)); G0 = 66
CLAW = [((1.0, -18.0, 191.4), 1.8, 1.9), ((8.2, -17.6, 194.6), 1.9, 2.0), ((14.2, -15.6, 200.6), 1.7, 1.8), ((18.0, -13.6, 208.0), 2.6, 5.0), ((18.8, -11.8, 215.6), 2.1, 4.0), ((15.6, -10.2, 222.4), 1.4, 2.3), ((10.4, -9.0, 227.0), .62, .7)]
THUMB = [((14.8, -13.6, 207.4), 1.9, 2.8), ((10.2, -12.4, 212.2), 1.5, 2.3), ((10.6, -11.0, 218.6), .62, .7)]
def helm(lod):
    m = Mesh(); far = lod == 2; A = np.linspace(-180, 180, 7 if far else 13); zs = [189, 199.5] if far else [188.6, 195.5, 201.5]; O = 1.3 if far else .3
    m.grid([[hp(a, z, O) for a in A] for z in zs] + [[(0, 2, 206.8)]*len(A)], [[hu(a, z) for a in A] for z in zs] + [[hu(a, 206.8) for a in A]], HW, HC, "+h")
    gu = lambda a, v: uv("neckg", (a - G0)/(180 - G0) if a <= 180 else (360 - G0 - a)/(180 - G0), v)
    if far:
        D = [G0, 110, 180, 250, 360 - G0]; m.grid([[hp(a, 190, 1.0) for a in D], [hp(a, 175.6, 4.4) for a in D]], [[gu(a, v) for a in D] for v in (0, 1)], HW, HC)
        for m.s in (1, -1): tub(m, [CLAW[0][0], CLAW[3][0], CLAW[6][0]], [(2, 2.2), (2.6, 5), (.7, 1.2)], 3, "claw", HW, cap=False)
        m.s = 1; return m
    D = np.linspace(G0, 360 - G0, 11)
    for i, (z0, o0, z1, o1) in enumerate(((190.2, .9, 185.0, 3.0), (185.8, 1.7, 180.4, 4.2), (181.2, 2.9, 175.4, 5.2))): m.grid([[hp(a, z0, o0) for a in D], [hp(a, z1 + .8*math.cos(math.radians(a - 180))*-1 + .4, o1) for a in D]], [[gu(a, (i + v)/3) for a in D] for v in (.02, .98)], HW, HC)
    m.grid([[hp(a, 189, .4) for a in D], [hp(a, 175.6, 4.7) for a in D]], [[RIN(.1 + .8*i/10, v) for i in range(11)] for v in (.1, .9)], HW, HC, inward=True)
    F = np.linspace(-72, 72, 7); br = lambda a: 1.2 + 3.0*math.cos(math.radians(a*1.15)); lo = lambda a: 187.4 + .6*(1 - math.cos(math.radians(a)))
    m.grid([[hp(a, 190.4, .3) for a in F], [hp(a, lo(a), br(a)) for a in F], [hp(a, 188.2, -1.0) for a in F]], [[uv("fuki", .25 + .5*i/6, .2) for i in range(7)], [uv("fuki", .25 + .5*i/6, 1) for i in range(7)], [RIN(.5, .5)]*7], HW, HC)
    for m.s in (1, -1):
        Q = [[(hp(G0, z, 1.4)[0] + dx, hp(G0, z, 1.4)[1] + dy, z + dz) for dx, dy, dz in ((0, 0, 0), (3.6, -2.2, .4), (7.4, -.2, 1.2))] for z in (191.0, 182.8)]
        m.grid(Q, [[uv("fuki", u, v) for u in (0, .5, 1)] for v in (0, 1)], HW, lambda p: (p[0] + 1, 20, p[2]), back=lambda u, v: uv("fuki", u, v))
        for S, n, v0 in ((CLAW, 6, 1), (THUMB, 4, .5)): tub(m, [c for c, *_ in S], [r for _, *r in S], n, "claw", HW, v0=v0, v1=0)
    m.s = 1; K = [(math.sin(q), math.cos(q)) for q in np.linspace(0, 2*math.pi, 7)]
    m.grid([[(2.9*x, -17.4, 192 + 3.2*z) for x, z in K], [(0, -21.0, 192.2)]*7], [[uv("claw", .5 + .3*x, .5 - .4*z) for x, z in K], [uv("claw", .5, .4)]*7], HW, (0, -10, 192))
    return m

# ---- pants: black sash, temple rope, five plate groups on black cloth, loose trousers
def skring(m, A, rows, isl, islb, w=w_skirt, back=None):
    n = len(A) - 1; q = n//4; f = lambda z, i: z(A[i]) if callable(z) else z
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        I = range(i0, i1 + 1); U = lambda i: .5 + A[i]/180 if not sd else .5 + (math.copysign(180, A[i]) - A[i])/180
        m.grid([[sk(A[i], f(z, i), o) for i in I] for z, o, v in rows], [[uv(islb if sd else isl, U(i), v(f(z, i)) if callable(v) else v) for i in I] for z, o, v in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)
def trouser(m, zs, n):
    D = np.linspace(-180, 180, n + 1); o = lambda z, i: ip([(38, 0), (47, .3), (51, .9), (56, 2.4), (60.5, 3.8), (70, 3.2), (82, 1.2), (96, 0)], z) + (.6 if n > 4 and (i % n + int(z)) % 2 and 54 < z < 80 else 0)
    m.grid([[leg_pt(d, z, o(z, i)) for i, d in enumerate(D)] for z in zs], [[uv("leg", .5 + d/360, (98 - z)/62) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]))
def ysk(x, z, off):
    a = next((q for q in np.arange(0, 60, 1.) if sk(q, z)[0] >= abs(x)), 0); return sk(a, z, off)[1]
HEM = lambda a: 71 if abs(a) < 19 or abs(a) > 177 else 60.5 if abs(a) < 178 else 71       # cloth is cut open behind the front group and at the back
GR = [("tasC", -18, 18, 68.5)] + [("tasS", s*27, s*93, 71.5) for s in (1, -1)] + [("tasS", s*101, s*172, 71.5) for s in (1, -1)]
def tasset(m, isl, a0, a1, zb):
    X = [0, .03, .35, .65, .97, 1]; zt = 99.8; h = (zt - zb)/4
    for k in range(4):
        rows = [(zt - k*h + (.9 if k else 0), 2.0 + .5*k, .03), (zt - (k + 1)*h, 3.3 + .55*k, .98)]
        m.grid([[sk(lerp(a0, a1, x), z, o - (1.5 if x in (0, 1) else 0)) for x in X] for z, o, v in rows], [[uv(isl, x, (k + v)/4) for x in X] for *_, v in rows], w_skirt, lambda p: (0, 0, p[2]))
def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21; vs = lambda z: (100 - z)/40
    if far:
        A = np.linspace(-180, 180, 9); skring(m, A, [(115, 2.4, vw), (99, 3.6, vw)], "sash", "sash"); skring(m, A, [(99, 2.6, vs), (61, 3.4, vs)], "skfar", "skfar")
        for m.s in (1, -1): trouser(m, [80, 58, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 25)
    skring(m, A, [(112.5, -1.4, .1), (lambda a: 115.6 + .5*math.cos(math.radians(a*2)), 1.9, .06), (110, 2.4, vw), (103, 2.6, vw), (98.6, 2.9, vw)], "sash", "sash")
    R = [(109.7, 2.2), (109.0, 4.4), (107, 5.2), (105.0, 4.4), (104.3, 2.2)]       # the rope, one painted twist all round
    for q in range(4): Q = np.linspace(-180 + 90*q, -90 + 90*q, 7); m.grid([[sk(a, z, o) for a in Q] for z, o in R], [[uv("rope", i/6, j/4) for i in range(7)] for j in range(5)], w_skirt, lambda p: tuple(np.array(sk(math.degrees(math.atan2(p[0], -p[1])), 107, 1))), "+rope")
    E = [-180, -178, -176, -150, -120, -90, -65, -42, -20, -18, 0, 18, 20, 42, 65, 90, 120, 150, 176, 178, 180]
    skring(m, E, [(100, .2, vs), (82, .9, vs), (HEM, 1.9, vs)], "cloth", "cloth", back=CIN)
    for g in GR: tasset(m, *g)
    k = np.array((0, sk(0, 107, 4.2)[1], 106.6)); K = np.linspace(0, 2*math.pi, 9)       # knot
    m.grid([[tuple(k + np.array((5.8*r*math.sin(q), -d, 5.0*r*math.cos(q)))) for q in K] for r, d in ((1, -1.5), (.92, 2.2), (.5, 3.9), (0, 4.2))], [[uv("knot", .5 + .5*r*math.sin(q), .5 - .5*r*math.cos(q)) for q in K] for r in (1, .85, .45, 0)], w_skirt, tuple(k + np.array((0, 3, 0))))
    for s in (1, -1):
        P = [(1.8, 104, 5.6, 1.9), (4.6, 98.6, 5.5, 2.0), (6.3, 91, 5.8, 2.0), (7.2, 82.4, 6.4, 1.9), (7.3, 81.4, 6.5, 2.4), (7.4, 79.6, 6.5, 2.3), (7.4, 78.6, 6.5, 1.8), (7.8, 70.6, 6.9, 2.9)]; V = (0, .22, .46, .72, .735, .79, .80, 1); H = [math.radians(q) for q in (-105, -55, 0, 55, 105)]
        m.grid([[(s*x + r*math.sin(q), ysk(x, z, o) - r*math.cos(q)*.8, z) for q in H] for x, z, o, r in P], [[uv("ropeend", j/4, v) for j in range(5)] for v in V], w_skirt, lambda p: (p[0]*.98, -12, p[2]))
    for m.s in (1, -1): trouser(m, [96, 82, 74, 67, 61, 56, 51.5, 47, 38], 12)
    m.s = 1; return m

# ---- gloves: black, fingerless; claw plate on the right fore arm, three flat plates on the left one
def wrist_isl(m, far, isl):
    D = np.linspace(-180, 180, 5 if far else 13); hand = set()
    def end(d, c, a, b):
        t, o, q = frame(60); v = o*math.cos(math.radians(d)) + q*math.sin(math.radians(d)); x, y = v.dot(B.DD), v.dot(B.PS); h = math.hypot(x, y)
        p = tuple(float(k) for k in c + B.DD*a*x/h + B.PS*b*y/h); hand.add(tuple(round(k, 3) for k in p)); return p
    rows = [[arm_pt(36, d, 1.4) for d in D]] if far else [[arm_pt(s, d) for d in D] for s in (55.5, 60)] + [[end(d, B.G - B.FP*3.4 + B.DD*.3, 5.6, 4.4) for d in D]]
    rows.append([end(d, B.G - B.FP*1.0, 5.2, 4.1) for d in D]); vs = (.16, 1) if far else (.79, .94, .98, 1)
    m.grid(rows, [[uv(isl, .5 + d/360, v) for d in D] for v in vs], lambda p: {"hand_l": 1.0} if tuple(round(float(k), 3) for k in p) in hand else w_arm(p), lambda p: min((path(arm_s(p)), B.G - B.FP*2), key=lambda c: np.linalg.norm(np.array(c) - np.array(p))))
FW = lambda p: {"lowerarm_l": 1.0}
def claw_plate(m, far):       # lies on the outside of the fore arm; the hook ends before the knuckles
    if far: m.grid([[arm_pt(37, -15, 5), arm_pt(37, -15, 5)], [arm_pt(48, -62, 2.6), arm_pt(48, 48, 2.6)], [arm_pt(62, -12, 4), arm_pt(62, -12, 4)]], [[uv("clawp", .4, .02)]*2, [uv("clawp", .1, .35), uv("clawp", .9, .35)], [uv("clawp", .5, .62)]*2], FW, lambda p: path(arm_s(p))); return
    A = [-80, -72, -48, -20, 8, 36, 58, 66]; top = [44.5, 42.6, 39.0, 36.4, 38.4, 40.6, 42.4, 44]; bot = [50.5, 51.8, 53, 53.4, 53, 52, 51, 50]
    hump = lambda a: 1.6*math.cos(math.radians((a + 8)*1.1)); R = [(0, 3.0), (.2, 3.8), (.7, 3.3), (1, 3.6)]
    m.grid([[arm_pt(lerp(t, b, v), a, o + hump(a) - (2.2 if i in (0, 7) else 0)) for i, (a, t, b) in enumerate(zip(A, top, bot))] for v, o in R], [[uv("clawp", (a + 80)/146, .62*v) for a in A] for v, _ in R], FW, lambda p: path(arm_s(p)))
    Q = [arm_pt(s, a, o) for s, a, o in ((50.5, -18, 2.6), (56, -24, 3.6), (61.5, -18, 3.6), (66, 0, 3.0))]; n = nrm(np.array(Q[1]) - path(56))
    tub(m, Q, [(1.9, 5.6), (2.0, 5.0), (1.6, 3.2), (.6, .8)], 6, "clawp", FW, up=tuple(-n), v0=.66, v1=1)
    b = [np.array(arm_pt(s, a, 4.0)) for s, a in ((45.5, -70), (50, -70), (48, -48))]; c = sum(b)/3; o = nrm(c - path(47.8)); tip = tuple(c + o*3.0 - nrm(path(50) - path(45))*2.2)
    m.grid([[tuple(x) for x in b + b[:1]], [tip]*4], [[uv("clawp", u, .3) for u in (.05, .15, .25, .05)], [uv("clawp", .4, .1)]*4], FW, tuple(c + o*.5))
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 11); O = [(37.2, .2), (35.6, 1.5), (39.0, 1.7), (52, 1.2), (57.0, 1.3), (57.2, -.6)]
    for m.s in (1, -1):
        wrist_isl(m, far, "fore")
        if not far:
            B.arm(m, [31, 38.5], 12, "fore", 31, 62, lambda s: .15); m.grid([[arm_pt(s, d, o) for d in D] for s, o in O], [[uv("fore", .5 + d/360, (s - 31)/31) for d in D] for s, o in O], w_arm, lambda p: path(arm_s(p)))
        B.fist(m, far)
    m.s = -1; claw_plate(m, far); m.s = 1
    if far: m.grid([[arm_pt(a, d, 3.6) for d in (-32, 32)] for a in (37.5, 58)], [[uv("platL", u, v) for u in (0, 1)] for v in (0, 1)], FW, lambda p: path(arm_s(p)))
    if not far:
        A = [-50, -46, 0, 46, 50]
        for i, (a, b, o) in enumerate(((36.8, 44.6, 3.0), (45.0, 52.0, 2.7), (52.4, 58.6, 2.4))):
            rows = [(a, 1.0, .02), (a + .3, o, .04), (b - .3, o - .1, .96), (b, .9, .98)]; m.grid([[arm_pt(s, d, min(r, 1.2) if j in (0, 4) else r + .3*(j == 2)) for j, d in enumerate(A)] for s, r, _ in rows], [[uv("platL", .5 + d/100, (i + v)/3) for d in A] for *_, v in rows], FW, lambda p: path(arm_s(p)))
    m.s = 1; return m

# ---- boots: one closed leg into the foot, three shin plates, knee cap with a short spike, split-toe shoes
VZ = lambda z, d: z - 3.0*(1 - min(abs(d), 60)/60)
def boots(lod):
    m = Mesh(); far = lod == 2; n = 4 if far else 12; D = np.linspace(-180, 180, n + 1); U = lambda d, z: uv("shin", .5 + d/360, (50 - max(z, 10.6))/40); W = lambda p: {"calf_l": 1.0}
    for m.s in (1, -1):
        rows = [(49.5, 2.4), (38, 2.8), (15, 2.0), (3, -1.0)] if far else [(45, .1), (49, 1.7), (45.6, 1.9), (39, 1.9), (30, 1.4), (20, 1.3), (13.5, 1.9), (11.4, 1.2), (6, -.2)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in rows], [[U(d, z) for d in D] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        if not far:
            C = [-64, -40, 0, 40, 64]; T = [(46.5, 46.5, 2.6, 3.7), (35.5, 0, 0, 0), (25, 0, 0, 0), (14.2, 0, 0, 0)]; pu = lambda d, z: uv("shinp", .5 + d/128, (47 - z)/36)
            for z0, z1, o0, o1 in ((46.5, 35.5, 2.5, 3.6), (37.0, 25.0, 1.9, 3.1), (26.4, 14.2, 1.8, 3.4)):
                f = lambda d, z: z if z == 46.5 else VZ(z, d); k = lambda d: -1.5 if abs(d) == 64 else .5 if d == 0 else 0; m.grid([[leg_pt(d, f(d, z), o + k(d)) for d in C] for z, o in ((z0, o0), (z1, o1))], [[pu(d, f(d, z)) for d in C] for z in (z0, z1)], W, lambda p: leg_c(p[2]))
            C = [-52, -30, 0, 30, 52]; K = [(56.8, 5.2, 3.6), (52.5, 1.2, 4.9), (47.5, 0, 4.9), (42.6, -2.4, 4.2)]; kz = lambda z, q, d: z - q*(abs(d)/52)**1.6
            m.grid([[leg_pt(d, kz(z, q, d), o - (1.6 if abs(d) == 52 else 0) + (.6 if d == 0 else 0)) for d in C] for z, q, o in K], [[uv("knee", .5 + d/104, j/3) for d in C] for j in range(4)], W, lambda p: leg_c(p[2]), back=RIN)
            c = np.array(leg_pt(0, 49.6, 5.0)); tub(m, [c, c + np.array((0, -2.2, .3)), c + np.array((0, -3.7, 1.7))], [(1.6, 1.6), (1.1, 1.1), (.35, .35)], 5, "claw", W, up=(0, 0, -1), v0=.7, v1=0, cap=False)
        F = [FOOT[i] for i in (1, 3, 8)] if far else [(y, x, w*1.06, h*1.04) for y, x, w, h in FOOT if y != 12.4]; Q = [-90, 0, 90] if far else [-90.2, -90.1, -90, -58, -24, 0, 24, 58, 90, 90.1, 90.2]
        def fp(f, q):
            y, x, w, h = f; a = abs(q); s = 1 if q > 0 else -1
            if far: return (x + s*w*(q != 0)*1.1, y*1.08, 0 if q else h)
            if a > 90: return (x + s*(w + 1.0), y*1.05, 2.5 if a < 90.15 else 0)
            r = math.radians(a); return (x + s*w*math.sin(r)**.9, y, 2.5 + (h - 2.5)*(1 if a < 30 else max(0, math.cos(r))**.7) - (1.5 if a == 0 and y < -12 else 0))
        fw = lambda p: {"foot_l": 1 - sst(-6, -11.5, p[1])*.9, "ball_l": sst(-6, -11.5, p[1])*.9}; fv = lambda q: 1 if abs(q) > 90.15 else .88 if abs(q) > 90 else abs(q)/90*(.82 if not far else 1)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (14.7 - y)/36, fv(q)) for q in Q] for y, *_ in F]
        if not far: rows = [[(18.6, 14.7, 0 if abs(q) > 90.15 else 2.5) for q in Q]] + rows + [[(20.6, -21.6, 0 if abs(q) > 90.15 else 2.5) for q in Q]]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, fw, lambda p: (19, p[1]*.8, 1.5))
    m.s = 1; return m

PIECES = {"helm_g5": (helm, 400, 50), "armor_g5": (armor, 2000, 115), "pants_g5": (pants, 1700, 65), "gloves_g5": (gloves, 950, 45), "boots_g5": (boots, 1000, 65)}
if __name__ == "__main__":
    for k, (f, a, b) in PIECES.items(): print(k, len(f(0).f), "/", a, "|", len(f(2).f), "/", b)
