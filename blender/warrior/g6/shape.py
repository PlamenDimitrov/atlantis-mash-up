"""Warrior's grade 6 Deep Water set (sunken ships, lighthouse harbour), from the pictures in maps/7 port mercy/set/warrior (method and seams from ../g4, ../g5).
body.py is a copy of the g0 shape file: same body, seams, arms, legs, fists.
Centimetres on the game's skeleton, front is -Y. Left is +X, right is -X."""
import importlib.util, math, os
import numpy as np
import body as B
from body import Mesh, ip, lerp, sst, smooth, nrm, TOR, torso, w_tor, arm_pt, arm_s, w_arm, path, frame, sk, w_skirt, leg_pt, leg_c, w_leg, FOOT

ISL = B.ISL; ISL.clear()
ISL.update(
    tfront=(8, 8, 396, 396), tback=(420, 8, 130, 396), cape=(566, 8, 300, 396), cannon=(882, 8, 134, 120), port=(882, 144, 64, 64), bore=(962, 144, 54, 64), ball=(882, 224, 59, 59), bell=(957, 224, 59, 80),
    coral=(882, 299, 59, 105), capein=(957, 320, 59, 34), dark=(957, 370, 59, 34),
    helm=(8, 420, 240, 226), guardR=(264, 420, 180, 226), guardL=(460, 420, 180, 226), knee=(656, 420, 110, 100), brass=(656, 536, 110, 110), plank=(782, 420, 234, 226),
    arm=(8, 662, 170, 174), leg=(8, 852, 170, 164), shin=(194, 662, 240, 174), foot=(194, 852, 240, 164), fist=(450, 662, 240, 174), fore=(450, 852, 240, 164), finger=(706, 662, 54, 80), ropeend=(706, 758, 54, 258),
    belt=(776, 662, 240, 84), cloth=(776, 762, 240, 132), skfar=(776, 910, 240, 106),
)
uv = B.uv
CIN = lambda u, v: uv("capein", u, v)
RIN = lambda u, v: uv("dark", u, v)

def tub(m, C, R, n, isl, w, up=(0, 1, 0), v0=0, v1=1, cap=True, u0=0, u1=1):
    """Tube along points C, half sizes R. u = .5 is the side away from up."""
    C = [np.array(c, float) for c in C]; A = np.linspace(0, 360, n + 1); P, U = [], []; k = len(C) - 1; R = [r if isinstance(r, tuple) else (r, r) for r in R]
    for i, c in enumerate(C):
        t = nrm(C[min(i+1, k)] - C[max(i-1, 0)]); a = np.array(up, float); a = nrm(a - t*a.dot(t)); b = np.cross(t, a)
        P.append([tuple(c + a*R[i][0]*math.cos(math.radians(d)) + b*R[i][1]*math.sin(math.radians(d))) for d in A]); U.append([uv(isl, lerp(u0, u1, d/360), lerp(v0, v1, i/k)) for d in A])
    if cap: P.append([tuple(C[-1] + nrm(C[-1] - C[-2])*min(R[-1])*.6)]*(n + 1)); U.append(U[-1])
    m.grid(P, U, w, lambda p: min(C, key=lambda c: np.linalg.norm(c - np.array(p))))
def coral(m, o, X, Y, Z, k, w, T, n=5):
    """Branches T: lists of (x, y, z, radius) in the frame X Y Z at o, k is the scale."""
    o, X, Y, Z = (np.array(q, float) for q in (o, X, Y, Z))
    for b in T: tub(m, [o + (X*x + Y*y + Z*z)*k for x, y, z, r in b], [r*k for *_, r in b], n, "coral", w, up=Y, v0=1 - min(1, b[0][2]/14 + .02), v1=0)

# ---- armor: ship's planks with brass bands and portholes, iron shoulders with coral and cannon balls, torn sailcloth
NL = lambda a: ip([(0, 162.8), (18, 163.6), (36, 165.8), (60, 168), (90, 169), (180, 169.4)], min(abs(a), 360 - abs(a)))
def ARCH(a): a = min(abs(a), 90); return 140.5 - 10*(abs(math.sin(math.radians(a)))**.84)**2       # lower rim of the chest plate
OFF = lambda a, z: lerp(1.1, .1, sst(85, 125, min(abs(a), 360 - abs(a))))
CH = lambda a, z: OFF(a, z) + 1.3*sst(125, 70, min(abs(a), 360 - abs(a)))
def shell2(m, zs, FA, BA, off, grp):
    v = lambda z: (B.ZT - z)/(B.ZT - B.ZB)
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, v(z))), (BA, lambda a, z: uv("tback", (180 - a)/90, v(z))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, v(z)))):
        R = [[(a, z(a) if callable(z) else z) for a in A] for z in zs]
        m.grid([[torso(a, z, off[i](a, z)) for a, z in r] for i, r in enumerate(R)], [[f(a, z) for a, z in r] for r in R], w_tor, lambda p: (0, 0, min(p[2], 160)), grp)
def disc(m, c, n, r, isl, w, prof, k=10):       # prof: (radius, height) from the rim inwards
    c, n = np.array(c, float), nrm(n); up = nrm(np.array((0, 0, 1.)) - n*n[2]); x = np.cross(up, n); A = [2*math.pi*(i + .5)/k for i in range(k + 1)]
    m.grid([[tuple(c + (x*math.sin(a) + up*math.cos(a))*r*q + n*h) for a in A] for q, h in prof], [[uv(isl, .5 + math.sin(a)*min(q, 1)/2, .5 - math.cos(a)*min(q, 1)/2) for a in A] for q, h in prof], w, tuple(c - n*4))
PORT = [(s*k, z) for s, k, z in ((0, 0, 151.4), (1, 15.2, 151.2), (-1, 15.2, 151.2))]
def ang(x, z): return math.degrees(math.asin(math.copysign((abs(x)/smooth(TOR, z))**(1/.84), x)))

CX = [(0, 16), (.06, 19.5), (.16, 24.5), (.3, 28.5), (.6, 35), (1, 41.5)]; CTOP, CBOT, CLOW = 167.8, 56.0, 46.0; CW = lambda z: ip(CX, (CTOP - z)/(CTOP - CBOT))
HEM = [-2, 10, -6, 8, -8, 5, -9, 9, -5, 11, -3]        # big torn points
CY = [(36, 33.5), (60, 31.8), (80, 30.2), (100, 28.6), (115, 27.4), (130, 25.2), (146, 23.4), (156, 22.4), (168, 16)]
CC = [(44, 13), (80, 10.5), (115, 8), (140, 8), (168, 9)]
def cape(m, far):
    n = 4 if far else 10; T = [CTOP, 118, None] if far else [CTOP, 160, 151, 139, 121, 98, 74, None]; P = []; V = lambda z: (CTOP - z)/(CTOP - CLOW); lift = 3.4 if far else 1.9
    for t in T:
        r = []
        for i in range(n + 1):
            u = 2*i/n - 1; a = abs(u); h = HEM[i] if not far else (-7 if i % 2 == 0 else 6)
            z = CBOT + h if t is None else t; x = u*CW(z); y = ip(CY, z) - ip(CC, z)*a**1.7; wd = smooth(TOR, max(z, 103))
            if abs(x) < wd and z > 103: y = max(y, torso(180 - math.degrees(math.asin(min(1, (abs(x)/wd)**(1/.84)))), z)[1] + lift)
            r.append((x, y + (0 if far else 2.2*(i % 2)*sst(155, 105, z)), z))
        P.append(r)
    def w(p):
        z = p[2]; k = .55*sst(108, 52, z); l = sst(-18, 18, p[0]); q = sst(112, 146, z)
        return {"spine_05": q*(1 - k), "spine_02": (1 - q)*(1 - k), "thigh_l": k*l, "thigh_r": k*(1 - l)}
    m.grid(P, [[uv("cape", i/n, V(q[2])) for i, q in enumerate(r)] for r in P], w, lambda p: (p[0]*.55, p[1] - 18, p[2]), back=CIN)

CORAL = [[(0, 0, -2.0, 2.6), (.3, 0, 4.0, 2.1), (-.2, .3, 8.6, 1.7), (.6, 0, 14.6, 1.0)], [(0, 0, 4.4, 1.5), (3.6, .5, 8.0, 1.4), (4.2, .8, 12.4, .9)], [(0, .2, 3, 1.5), (-4.0, 0, 6.4, 1.4), (-5.4, -.4, 11.2, .9)],
         [(4.6, 0, -2.2, 1.9), (6.4, -.4, 3.2, 1.4), (9.2, 0, 6.8, .9)], [(-4.4, 0, -2.2, 1.8), (-7.0, .6, 2.4, 1.3), (-10, .2, 5.0, .9)]]
RW = lambda p: {"clavicle_l": .8, "upperarm_l": .2}
def pauldron(m, side, far):
    m.s = side; k, g = .97, .7; s0 = -5.0; isl = "guardL" if side > 0 else "guardR"; up = lambda a: 1.4*max(0, math.cos(math.radians(a)))
    c = np.array(arm_pt(1.2, 2, 5.2 + g)); n = nrm(c - path(1.2)); f = np.array((0, -1., 0)); f = nrm(f - n*f.dot(n)); x = np.cross(f, n); x = x if x[0] > 0 else -x       # n up from the plate, f to the front, x outwards
    if far:
        A = [-100, -36, 36, 100]; m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((s0, 2.8 + g), (5*k, 5.0 + g), (17*k, 4.4 + g))], [[uv(isl, .5 + a/200, v) for a in A] for v in (.04, .5, 1)], lambda p: {"clavicle_l": .6, "upperarm_l": .4}, lambda p: path(arm_s(p)))
        if side < 0:
            X = nrm(x*.8 + f*.6); Y = np.cross(n, X); Q = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, 0)); top = (13.5, 5.5, 10.5, 6.5, 13.5)       # one closed coral with two prongs, its root deep in the plate
            m.grid([[tuple(c - n*13)]*5, [tuple(c + X*a*7.2 + Y*b*3.0 + n*h) for (a, b), h in zip(Q, top)], [tuple(c + n*5)]*5], [[uv("coral", u, v) for u in (.1, .3, .5, .7, .9)] for v in (.9, .1, .5)], RW, lambda p: tuple(c + X*float((np.array(p) - c).dot(X))*.5 - n*2))
        else:
            H = [(7.8*math.cos(q), 7.8*math.sin(q)) for q in np.linspace(0, 2*math.pi, 5)]; m.grid([[tuple(c + f*a + x*b - n*4) for a, b in H], [tuple(c + n*11)]*5], [[uv("ball", u, .75) for u in (0, .3, .6, .9, 1)], [uv("ball", .45, .3)]*5], RW, tuple(c + n*3))
        m.s = 1; return
    for i, (a0, a1, H, o0, o1, cl) in enumerate(((s0, 5.0*k, 104, 3.4, 5.0, .8), (3.4*k, 11.2*k, 96, 3.4, 5.3, .55), (9.6*k, 17.2*k, 88, 3.2, 5.0, .32))):
        A = [-H, -H + 6, -58, -28, 0, 28, 58, H - 6, H]; W = lambda p, cl=cl: {"clavicle_l": cl, "upperarm_l": 1 - cl}; tk = lambda a, H=H: -2.2 if abs(a) == H else 0; U = lambda v, i=i, H=H: [uv(isl, .5 + a/(2*H), (i + v)/3) for a in A]
        rows = [(a0, o0 + g, .03), (lerp(a0, a1, .55), lerp(o0, o1, .75) + g, .55), (a1, o1 + g, .97), (a1 - .2, o1 + g - 1.6, .99)]
        if i == 0: rows = [(a0 + .2, 1.0, .0), (a0 - .3, 4.6 + g, .02), (a0 + 1.4, 3.9 + g, .16)] + rows[1:]       # raised rim at the neck
        m.grid([[arm_pt(s, a, max(.5, o + up(a) + tk(a))) for a in A] for s, o, _ in rows], [U(v) for *_, v in rows], W, lambda p: path(arm_s(p)))
    if side < 0:       # one fan along the shoulder's diagonal and one across it, so it reads from every side
        u = nrm(n + np.array((0, 0, .9))); X = nrm(x*.85 + f*.55); X = nrm(X - u*X.dot(u)); coral(m, c, X, np.cross(u, X), u, 1.0, RW, CORAL[:1] + CORAL[3:]); X = np.cross(u, X); coral(m, c, X, np.cross(u, X), u, 1.0, RW, CORAL[1:3])
    else:
        r = 4.35; Q = [c + (f*math.sin(q) + x*math.cos(q))*r*1.16 + n*(r - 2.5) + x*1.2 for q in np.radians((180, 60, -60))]; Q.append(sum(Q)/3 + n*r*1.5)
        for q in Q:
            L = np.linspace(0, 2*math.pi, 9); rows = [[tuple(q + (n*math.cos(t) + (f*math.sin(l) + x*math.cos(l))*math.sin(t))*r) for l in L] for t in np.radians((0, 44, 88, 128))]
            pu = lambda p: (lambda d: uv("ball", .5 + .48*(d[0]*.8 - d[1]*.35), .5 - .48*d[2]))((np.array(p) - q)/r); m.grid(rows, [[pu(p) for p in R] for R in rows], RW, tuple(q))
    m.s = 1

def collar(m):       # stand-up collar of the dark blue shirt, open in front
    A = [22, 45, 80, 115, 150, 180, 210, 245, 280, 315, 338]; o = lambda a: 1.6 if 60 < a < 300 else .9
    pt = lambda a, z, q: torso(a if a <= 180 else a - 360, z, q)
    m.grid([[pt(a, NL(a) - .8, 0) for a in A], [pt(a, 170.6 if 30 < a < 330 else 167.8, o(a)) for a in A], [pt(a, 170.0 if 30 < a < 330 else 167.4, -.2) for a in A]], [[uv("cloth", i/10, v) for i in range(11)] for v in (.42, .30, .22)], w_tor, lambda p: (0, 3, p[2] - 3))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [104, 133, 160, 174], [-90, -30, 30, 90], [90, 180])
    else:
        FA = [10, 24, 40, 57, 73, 90]; FA = [-a for a in FA[::-1]] + FA; BA = [90, 112, 134, 157, 180]
        shell2(m, [104, 113, 121, lambda a: ARCH(a) - .5, lambda a: ARCH(a) + .3, lambda a: lerp(ARCH(a), 148, .5), 148, 154, lambda a: lerp(154, NL(a), .5), NL], FA, BA, [OFF]*4 + [CH]*6, "+t")
        shell2(m, [lambda a: NL(a) - 2.7, lambda a: NL(a) - 1.4, lambda a: NL(a) - .1, NL], FA, BA, [lambda a, z: 1.2 + CH(a, z)*.6, lambda a, z: 3.0, lambda a, z: 2.2, lambda a, z: -.5], "+c")
        shell2(m, [lambda a: NL(a) - 1.5, lambda a: 171.2, 174.5], FA, BA, [lambda a, z: 0]*3, "+n"); collar(m)
        for x, z in PORT: p = torso(ang(x, z), z, 2.9 if x == 0 else 2.6); disc(m, p, (x*.026, -1, .06), 5.9, "port", w_tor, [(1, -4.2), (.98, 1.0), (.68, 1.5), (0, 2.6)])
    cape(m, far)
    for m.s in (1, -1): B.arm(m, [2, 36] if far else [4, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36)
    for s in (1, -1): pauldron(m, s, far)
    m.s = 1; return m

# ---- helm: old brass with cheek plates and a peaked brow, a short ship's cannon on a brass cradle along the middle
HL = [(170.5, 18.0, -16.2, 26.2), (176, 16.8, -16.6, 22.8), (183, 16.0, -16.8, 21.4), (189, 16.0, -16.8, 21.2), (194.5, 15.9, -16.4, 20.8), (199.5, 14.2, -14.8, 18.2), (203.6, 10, -10.6, 13.2), (206, 4.6, -4.4, 8)]
def hp(a, z, off=0):
    w, f, b = (ip(HL, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q)
    return ((w + off)*math.copysign(abs(s)**.9, s), 2 - ((2 - f if c > 0 else b - 2) + off)*math.copysign(abs(c)**.86, c), z)
HW = lambda p: {"head": 1.0}
hu = lambda a, z: uv("helm", abs(a)/180, (206.6 - z)/43.6); HC = lambda p: (0, 3, min(p[2], 192))
GUARD = [(189.5, -13.4, 11.8, -.5, 16.0), (183, -11.6, 12.4, 0, 15.8), (178.4, -14.8, 9.0, -.6, 15.5), (171, -14.4, 8.6, -3.0, 15.2), (164.0, -13.0, 8.8, -8.4, 13.4)]
_h = importlib.util.spec_from_file_location("warrior_head_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); HEAD = importlib.util.module_from_spec(_h); _h.loader.exec_module(HEAD)
def skin_at(z, y, deep=.5):
    P = 45 + (202.7 - z)/HEAD.K; p = min((HEAD.cm(HEAD.face_pt(u, P)) for u in np.linspace(.3, 1, 60)), key=lambda q: abs(q[1] - y)); return (p[0] - deep, p[1] + deep, z)
def lining(m):
    half = []; k = [g[::-1] for g in zip(*GUARD)]
    for z in (167, 174, 181, 187): y, x = float(np.interp(z, k[0], k[1])), float(np.interp(z, k[0], k[2])); half.append(((x - .25, y + .5, z), skin_at(z, y + 2.6)))
    for a in (26, 0): o = hp(a, 188.6, -.5); i = HEAD.cm(HEAD.face_pt(a/52, 45 + (202.7 - 186.9)/HEAD.K)); half.append((o, (i[0]*.97, i[1] + .5, 186.9)))
    flip = lambda e: tuple((-p[0], p[1], p[2]) for p in e); E = half + [flip(e) for e in half[-2::-1]]; n = len(E) - 1
    m.grid([[e[0] for e in E], [e[1] for e in E]], [[uv("dark", .2 + .6*j, .1 + .8*i/n) for i in range(n + 1)] for j in range(2)], HW, lambda p: (p[0], p[1] + 10, p[2]))
GO, GD = np.array((0, 1.0, 206.2)), nrm((0, -math.cos(math.radians(11)), math.sin(math.radians(11))))       # cannon: middle and direction
GUN = [(-19.6, 0), (-19.2, 1.9), (-17.2, 1.9), (-16.4, 1.2), (-15.6, 3.8), (-13.2, 5.9), (0, 5.3), (15.6, 4.3), (17.4, 6.0), (20.6, 6.0), (20.6, 4.2), (19.2, 4.0)]       # along, radius; about 40 cm
def gun(m, far):
    G = [(-16, 0), (-14, 7.4), (4, 7.6), (20, 6.2)] if far else GUN; n = 4 if far else 8; A = [2*math.pi*(i + .5*far)/n for i in range(n + 1)]; Z = np.cross(np.array((1., 0, 0)), GD); Z = Z if Z[2] > 0 else -Z
    P = lambda t, r: [tuple(GO + GD*t + np.array((1., 0, 0))*r*math.sin(a) + Z*r*math.cos(a)) for a in A]; V = lambda t: (t + 19.6)/40.2
    m.grid([P(t, r) for t, r in G[1 if far else 0:]], [[uv("cannon", 2*abs((a/(2*math.pi) + .5) % 1 - .5), V(t)) for a in A] for t, r in G[1 if far else 0:]], HW, lambda p: tuple(GO + GD*min(18.6, max(-18.4, (np.array(p) - GO).dot(GD)))) if (np.array(p) - GO).dot(GD) < 19 else tuple(GO + GD*(19.6 if np.linalg.norm(np.cross(np.array(p) - GO, GD)) < 5.0 else 18)))
    t, r = (20.2, 5.0) if far else (19.2, 4.05); bu = lambda a, q: uv("bore", .5 + .5*q*math.sin(a), .5 - .5*q*math.cos(a))
    if far: m.grid([P(20, 6.2)[0:2], P(20, 6.2)[2:4][::-1]], [[bu(a, 1.2) for a in A[0:2]], [bu(a, 1.2) for a in A[2:4][::-1]]], HW, tuple(GO))
    else: m.grid([P(t, r), P(t, 0)], [[bu(a, 1) for a in A], [bu(a, 0) for a in A]], HW, tuple(GO))
def helm(lod):
    m = Mesh(); far = lod == 2; A = np.linspace(-180, 180, 7 if far else 13); zs = [189, 199.5] if far else [189, 195.5, 201.5]; O = 1.3 if far else .2
    m.grid([[hp(a, z, O) for a in A] for z in zs] + [[(0, 2, 206.6)]*len(A)], [[hu(a, z) for a in A] for z in zs] + [[hu(a, 206.6) for a in A]], HW, HC, "+h"); gun(m, far)
    for m.s in (1, -1):
        D = [94, 180] if far else [94, 122, 152, 180]; zz = [189, 171] if far else [189, 181, 174, 170.5]
        m.grid([[hp(a, z, O + (2.6 if z < 172 else .9 if z < 176 else 0)) for a in D] for z in zz], [[hu(a, z) for a in D] for z in zz], HW, HC, "+h")
        Q = [GUARD[0], GUARD[3]] if far else [GUARD[0], GUARD[2], GUARD[3], GUARD[4]]; cu = lambda y, z: uv("helm", .06 + .42*(y + 14.5)/14.5, (206.6 - z)/43.6); G = [[(xf, yf, z), (xr, yr, z)] for z, yf, xf, yr, xr in Q]
        m.grid(G, [[cu(p[1], p[2]) for p in r] for r in G], HW, lambda p: (0, -4, p[2]), back=None if far else RIN)
    m.s = 1
    if far: return m
    lining(m); F = [-78, -52, -26, 0, 26, 52, 78]; lo = lambda a: 188.6 - 2.0*max(0, 1 - abs(a)/27); hi = lambda a: 193.2 + 4.6*max(0, 1 - abs(a)/54)
    m.grid([[hp(a, lo(a), -.4) for a in F], [hp(a, lo(a) + .2, 2.2 + 1.0*(a == 0)) for a in F], [hp(a, hi(a), 1.0 + .8*(a == 0)) for a in F], [hp(a, hi(a) + .4, -.6) for a in F]], [[hu(a, z(a)) for a in F] for z in (lo, lo, hi, hi)], HW, HC)
    for m.s in (1, -1):       # cradle: brass plates that hold the barrel
        E = [(-9.5, 198.5, 9.4), (-7.0, 206.2, 6.6), (7.0, 203.4, 7.0), (11.0, 198.0, 10.4)]; m.grid([[(E[0][2], E[0][0], E[0][1]), (E[3][2], E[3][0], E[3][1])], [(E[1][2], E[1][0], E[1][1]), (E[2][2], E[2][0], E[2][1])], [(3, -6.5, 207.1), (3, 6.5, 204.3)]], [[uv("brass", u, v) for u in (.05, .95)] for v in (.95, .3, .02)], HW, lambda p: (-6, 0, p[2] - 4))
        for a, b in ((0, 1), (3, 2)): m.grid([[(E[a][2], E[a][0], E[a][1]), (0, E[a][0]*1.0, E[a][1] + 2)], [(E[b][2], E[b][0], E[b][1]), (0, E[b][0], E[b][1])]], [[uv("brass", u, v) for u in (.1, .6)] for v in (.95, .3)], HW, (0, 0, 203))
    m.s = 1; coral(m, GO - GD*11.4 + np.array((0, 0, 4.6)), (1, 0, 0), (0, 1, 0), (0, .15, 1), .62, HW, [[(0, 0, 0, 2.0), (.4, 0, 5, 1.6), (0, 0, 11, 1.2)], [(0, 0, 3, 1.4), (5.2, 0, 8, 1.1)]], 4)
    return m

# ---- pants: iron chain round a leather belt, ship's bell, broad planks over torn dark blue cloth, loose trousers
def skring(m, A, rows, isl, w=w_skirt, back=None):       # split at the sides so the islands do not smear
    n = len(A) - 1; q = n//4; f = lambda z, i: z(i % n, A[i]) if callable(z) else z
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        I = range(i0, i1 + 1); U = lambda i: .5 + A[i]/180 if not sd else .5 + (math.copysign(180, A[i] or 1) - A[i])/180
        m.grid([[sk(A[i], f(z, i), o + .9*(i % 2)*wv) for i in I] for z, o, wv, v in rows], [[uv(isl, U(i), v(f(z, i)) if callable(v) else v) for i in I] for z, o, wv, v in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)
def trouser(m, zs, n):
    D = np.linspace(-180, 180, n + 1); o = lambda z, i: ip([(38, 0), (47, .3), (50, 1.0), (54, 3.0), (60, 4.0), (70, 3.4), (82, 1.4), (96, 0)], z) + (.7 if n > 4 and (i % n + int(z)) % 2 and 52 < z < 80 else 0)
    m.grid([[leg_pt(d, z, o(z, i)) for i, d in enumerate(D)] for z in zs], [[uv("leg", .5 + d/360, (98 - z)/62) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]))
def ysk(x, z, off): a = next((q for q in np.arange(0, 60, 1.) if sk(q, z)[0] >= abs(x)), 0); return sk(a, z, off)[1]
JG = [0, 5.0, -2.5, 4.0, -1.5, 6.0, .5, 4.5, -3.5, 5.0, 1, 6.0, -2, 3.5]
hem = lambda i, a: 62.5 + JG[8 - abs(i % 16 - 8)]*.9 - 9.5*max(0, 1 - min(abs(a), 180 - abs(a))/22)
PLK = [(s*a, k) for s in (1, -1) for a, k in ((29.5, 0), (52, 1), (74.5, 2), (97, 3), (119.5, 4), (142, 1), (166, 3))]
def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21; vc = lambda z: (100 - z)/52
    if far:
        A = np.linspace(-180, 180, 9); skring(m, A, [(115, 2.4, 0, vw), (99, 3.8, 0, vw)], "belt"); skring(m, A, [(99, 2.6, 0, lambda z: (99 - z)/45), (lambda i, a: 60 + 5*(i % 2) - 3, 3.2, 0, lambda z: (99 - z)/45)], "skfar")
        for m.s in (1, -1): trouser(m, [80, 58, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 25); E = np.linspace(-180, 180, 33)
    skring(m, A, [(112.5, -1.4, 0, .02), (115.6, 1.8, 0, vw), (110.6, 2.5, 0, vw), (102.6, 2.8, 0, vw), (98.4, 3.4, 0, vw), (98.2, 1.4, 0, .99)], "belt")
    skring(m, A, [(110.0, 2.4, 0, vw), (108.9, 4.6, 0, vw), (105.1, 4.7, 0, vw), (104.0, 2.6, 0, vw)], "belt")       # the chain
    skring(m, E, [(100, .2, 0, vc), (80, .7, 1, vc), (hem, 2.2, 1, vc)], "cloth", back=CIN)
    for a, k in PLK:
        h = 11.4; X = [0, .05, .3, .7, .95, 1]; rows = [(99.6, 99.6, 2.5, .02), (86, 86, 3.2, .45), (75.6, 71.6, 4.2, .94)]
        m.grid([[sk(a - h + 2*h*x, z0 if x in (0, .05, .95, 1) else z1, o - (1.9 if x in (0, 1) else 0)) for x in X] for z0, z1, o, v in rows], [[uv("plank", (k + .03 + .94*x)/5, v - (.13 if v > .9 and x in (0, .05, .95, 1) else 0)) for x in X] for *_, v in rows], w_skirt, lambda p: (0, 0, p[2]))
    y0 = ysk(0, 96, 2.6); K = np.linspace(0, 2*math.pi, 9)       # bell, close to the cloth
    BL = [(104.6, 1.0, 0), (102.4, 1.3, .1), (102.2, 2.3, .16), (100.4, 3.1, .28), (95.0, 3.6, .6), (91.4, 5.0, .86), (90.2, 5.2, .95), (90.4, 0, 1)]
    m.grid([[(r*math.sin(q), y0 - .8 - .72*r*math.cos(q), z) for q in K] for z, r, _ in BL], [[uv("bell", i/8, v) for i in range(9)] for *_, v in BL], w_skirt, lambda p: (0, y0 - .8, min(max(p[2], 93), 103)))
    for s in (1, -1):       # two rope ends
        L = 80 if s > 0 else 77; P = [(7.6, 104, 4.8, 1.5), (8.4, 96, 4.4, 1.6), (8.9, 88, 4.4, 1.6), (9.2, L + .6, 4.6, 1.6), (9.2, L, 4.6, 2.2), (9.3, L - 2.4, 4.6, 2.2), (9.6, L - 7, 4.8, 2.5)]; V = (0, .3, .55, .72, .74, .80, 1); H = [math.radians(q) for q in (-105, -55, 0, 55, 105)]
        m.grid([[(s*x + r*math.sin(q), ysk(x, z, o) - r*math.cos(q)*.8, z) for q in H] for x, z, o, r in P], [[uv("ropeend", j/4, v) for j in range(5)] for v in V], w_skirt, lambda p: (p[0]*.98, -12, p[2]))
    for m.s in (1, -1): trouser(m, [96, 82, 74, 67, 61, 56, 51.5, 47, 38], 12)
    m.s = 1; return m

# ---- gloves: fingerless leather, fore arms wound with rope; the left one flat for the shield
def wrist_isl(m, far, isl):
    D = np.linspace(-180, 180, 5 if far else 13); hand = set()
    def end(d, c, a, b):
        t, o, q = frame(60); v = o*math.cos(math.radians(d)) + q*math.sin(math.radians(d)); x, y = v.dot(B.DD), v.dot(B.PS); h = math.hypot(x, y)
        p = tuple(float(k) for k in c + B.DD*a*x/h + B.PS*b*y/h); hand.add(tuple(round(k, 3) for k in p)); return p
    rows = [[arm_pt(36, d, 1.6) for d in D]] if far else [[arm_pt(s, d) for d in D] for s in (55.5, 60)] + [[end(d, B.G - B.FP*3.4 + B.DD*.3, 5.6, 4.4) for d in D]]
    rows.append([end(d, B.G - B.FP*1.0, 5.2, 4.1) for d in D]); vs = (.16, 1) if far else (.79, .94, .98, 1)
    m.grid(rows, [[uv(isl, .5 + d/360, v) for d in D] for v in vs], lambda p: {"hand_l": 1.0} if tuple(round(float(k), 3) for k in p) in hand else w_arm(p), lambda p: min((path(arm_s(p)), B.G - B.FP*2), key=lambda c: np.linalg.norm(np.array(c) - np.array(p))))
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 11)
    for m.s in (1, -1):
        wrist_isl(m, far, "fore"); f = m.s > 0
        if not far:
            O = [(37.4, .2, 0), (35.4, 1.7, 0), (38.6, 1.7, 0), (41.0, 1.8 if f else 2.6, 1), (43.6, 1.6 if f else 1.4, 1), (46.4, 1.7 if f else 2.5, 1), (49.0, 1.5 if f else 1.3, 1), (51.4, 1.6 if f else 2.3, 1), (56.0, 1.6, 0), (56.2, -.6, 0)]
            B.arm(m, [31, 38.5], 12, "fore", 31, 62, lambda s: .15); q = lambda s, d, k: s + .7*k*math.sin(math.radians(d))
            m.grid([[arm_pt(q(s, d, k), d, o) for d in D] for s, o, k in O], [[uv("fore", .5 + d/360, (q(s, d, k) - 31)/31) for d in D] for s, o, k in O], w_arm, lambda p: path(arm_s(p)))
        B.fist(m, far)
    m.s = 1; return m

# ---- boots: one closed leather leg into the shoe, brass shin and knee plates, brass toe caps, coral at his outer right ankle
def boots(lod):
    m = Mesh(); far = lod == 2; n = 4 if far else 12; D = np.linspace(-180, 180, n + 1); U = lambda d, z: uv("shin", .5 + d/360, (50 - max(z, 10.6))/40); W = lambda p: {"calf_l": 1.0}
    for m.s in (1, -1):
        rows = [(49.5, 2.6), (38, 2.8), (15, 2.0), (3, -1.0)] if far else [(45, .1), (48.6, 1.7), (49, 2.6), (45.2, 2.6), (39, 2.1), (30, 1.5), (20, 1.5), (13.5, 2.1), (11.4, 1.2), (6, -.2)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in rows], [[U(d, z) for d in D] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        if not far:
            C = [-66, -60, -34, 0, 34, 60, 66]; k = lambda d: -2.0 if abs(d) == 66 else .9 if d == 0 else .3 if abs(d) == 34 else 0
            m.grid([[leg_pt(d, z, o + k(d)) for d in C] for z, o in ((46.5, 3.0), (30, 2.7), (14.6, 3.2), (14.2, 1.0))], [[U(d, z) for d in C] for z in (46.5, 30, 14.6, 14.2)], W, lambda p: leg_c(p[2]))
            C = [-52, -46, -24, 0, 24, 46, 52]; K = [(58.4, 6.4, 4.4), (53.0, 1.4, 5.6), (47.5, 0, 5.4), (42.4, -3.0, 4.5)]; kz = lambda z, q, d: z - q*(abs(d)/52)**1.4
            m.grid([[leg_pt(d, kz(z, q, d), o - (2.0 if abs(d) == 52 else 0) + (.8 if d == 0 else 0)) for d in C] for z, q, o in K], [[uv("knee", .5 + d/104, j/3) for d in C] for j in range(4)], W, lambda p: leg_c(p[2]), back=RIN)
        F = [FOOT[i] for i in (1, 3, 8)] if far else [(y, x, w*1.08, h*1.06) for y, x, w, h in FOOT if y != 12.4]; Q = [-90, 0, 90] if far else [-90.2, -90.1, -90, -58, -24, 24, 58, 90, 90.1, 90.2]
        def fp(f, q):
            y, x, w, h = f; a = abs(q); s = 1 if q > 0 else -1
            if far: return (x + s*w*(q != 0)*1.1, y*1.08, 0 if q else h)
            if a > 90: return (x + s*(w + 1.0), y*1.05, 2.5 if a < 90.15 else 0)
            r = math.radians(a); return (x + s*w*math.sin(r)**.9, y, 2.5 + (h + (1.0 if y < -9 else 0) - 2.5)*(1 if a < 30 else max(0, math.cos(r))**.7))
        fw = lambda p: {"foot_l": 1 - sst(-6, -11.5, p[1])*.9, "ball_l": sst(-6, -11.5, p[1])*.9}; fv = lambda q: 1 if abs(q) > 90.15 else .88 if abs(q) > 90 else abs(q)/90*(.82 if not far else 1)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (14.7 - y)/36, fv(q)) for q in Q] for y, *_ in F]
        if not far: rows = [[(18.6, 14.7, 0 if abs(q) > 90.15 else 2.5) for q in Q]] + rows + [[(20.6, -21.6, 0 if abs(q) > 90.15 else 2.5) for q in Q]]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, fw, lambda p: (19, p[1]*.8, 1.5))
    if not far: m.s = -1; coral(m, leg_pt(100, 15.6, 1.2), (.1, 1, 0), (0, 0, 1), (.62, .1, .78), .72, W, [[(0, 0, -1, 2.0), (0, 0, 5, 1.6), (1, 0, 12.5, 1.1)], [(0, 0, 3, 1.5), (5.2, 0, 8, 1.1)], [(0, 0, 2, 1.5), (-5.4, 0, 7, 1.1)]], 4)
    m.s = 1; return m

PIECES = {"helm_g6": (helm, 400, 50), "armor_g6": (armor, 2000, 115), "pants_g6": (pants, 1700, 65), "gloves_g6": (gloves, 950, 45), "boots_g6": (boots, 1000, 65)}
if __name__ == "__main__":
    for k, (f, a, b) in PIECES.items(): print(k, len(f(0).f), "/", a, "|", len(f(2).f), "/", b)
