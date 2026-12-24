"""Warrior's grade 2 Styx set, traced from the pictures in maps/3 under-labyrinth/set/warrior (method and seams from ../g1). body.py is a copy of the g0 shape file: same body, seams, arms, legs, fists.
Centimetres on the game's skeleton, front is -Y. One side is built for his left (+X) and mirrored with Mesh.s = -1."""
import importlib.util, math, os
import numpy as np
import body as B
from body import Mesh, ip, lerp, sst, smooth, nrm, TOR, torso, w_tor, arm_pt, arm_s, w_arm, path, frame, sk, w_skirt, leg, leg_pt, leg_c, w_leg, FOOT
ISL = B.ISL; ISL.clear()
ISL.update(tfront=(8, 8, 400, 400), tback=(424, 8, 180, 400), cape=(620, 8, 280, 400), capein=(916, 8, 100, 120), horn=(916, 144, 100, 110), roll=(916, 270, 100, 138),
           helm=(8, 424, 260, 200), crest=(284, 424, 200, 200), guard=(500, 424, 260, 200), bull=(776, 424, 240, 110), arm=(776, 550, 240, 74),
           cloth=(8, 640, 300, 110), waist=(8, 766, 300, 60), waistb=(8, 842, 300, 44), strap=(324, 640, 60, 190), leg=(400, 640, 180, 190), shin=(596, 640, 250, 190), knee=(862, 640, 154, 110), dark=(862, 766, 30, 64), clothin=(908, 766, 30, 64), collar=(954, 766, 62, 64),
           fist=(8, 902, 300, 114), fore=(324, 846, 260, 170), foot=(600, 846, 220, 170), gear=(836, 846, 82, 82), buckle=(934, 846, 82, 82), finger=(836, 944, 82, 72), brooch=(934, 944, 82, 72))
uv = B.uv
CIN = lambda u, v: uv("capein", u, v)
def horn(m, P, R, n, w, up=(0, 1, 0), base=0):       # bent horn: points, radii (the last point is the tip)
    P = [np.array(p, float) for p in P]; A = [2*math.pi*i/n for i in range(n + 1)]; k = len(P) - 1; pts = []
    for i, p in enumerate(P):
        t = nrm(P[min(i + 1, k)] - P[max(i - 1, 0)]); a = nrm(np.array(up, float) - t*np.dot(up, t)); b = np.cross(t, a); pts.append([tuple(p + (a*math.cos(q) + b*math.sin(q))*(R[i] if i < k else 0)) for q in A])
    m.grid(pts, [[uv("horn", j/n, lerp(base, 1, i/k)) for j in range(n + 1)] for i in range(k + 1)], w, lambda p: min((P[i] + (P[i+1] - P[i])*t for i in range(k) for t in (0, .5, 1)), key=lambda q: np.linalg.norm(q - np.array(p))))
def disc(m, c, n, r, h, isl, w, k=10):       # round plate that stands off the body by h
    c, n = np.array(c, float), nrm(n); up = nrm(np.array((0, 0, 1.)) - n*n[2]); x = np.cross(up, n); A = [2*math.pi*(i + .5)/k for i in range(k + 1)]; f = lambda q, d: [tuple(c + (x*math.sin(a) + up*math.cos(a))*r*q + n*d) for a in A]; U = lambda q: [uv(isl, .5 + math.sin(a)*q/2, .5 - math.cos(a)*q/2) for a in A]
    m.grid([f(1.03, -1.5), f(1, h), f(0, h*1.25)], [U(1), U(.97), U(0)], w, tuple(c - n*4))

# ---- breastplate, cape, shoulder plates
NL = lambda a: ip([(0, 162.5), (18, 163.4), (36, 165.8), (60, 168), (90, 169), (180, 169.4)], min(abs(a), 360 - abs(a)))       # neck line of the plate
OFF = lambda a: lerp(1.0, 0, sst(85, 125, min(abs(a), 360 - abs(a))))
def shell2(m, zs, FA, BA, off=None, grp="+t"):       # zs: numbers or functions of the angle
    v = lambda z: (B.ZT - z)/(B.ZT - B.ZB)
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, v(z))), (BA, lambda a, z: uv("tback", (180 - a)/90, v(z))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, v(z)))):
        R = [[(a, z(a) if callable(z) else z) for a in A] for z in zs]; m.grid([[torso(a, z, off[i](a) if off else 0) for a, z in r] for i, r in enumerate(R)], [[f(a, z) for a, z in r] for r in R], w_tor, lambda p: (0, 0, min(p[2], 160)), grp)
HEM = [2, -9, 5, -6, 8, -10, 3, -4, 9, -7, 4, -9, 3]       # torn hem: long on his right, short on his left
CY = [(36, 34), (60, 32), (80, 30.4), (100, 28.6), (115, 26.6), (130, 25), (146, 23.6), (154, 23), (160, 21.4), (168, 17)]; CC = [(44, 6), (100, 5), (130, 6), (154, 8), (163, 11), (168, 12.5)]
def cape(m, far):
    n = 2 if far else 12; T = [0, .45, 1] if far else [0, .06, .14, .28, .46, .72, 1]; P = []
    for t in T:
        r = []
        for i in range(n + 1):
            u = 2*i/n - 1; a = abs(u); z = lerp(167.6 - .6*a, lerp(43, 76, sst(-1, 1, u)) + (HEM[i] if not far else -2), t); x = u*ip([(0, 18.5), (.06, 21.5), (.14, 26.5), (.3, 31), (.6, 38), (1, 45)], t); y = ip(CY, z) - ip(CC, z)*a*a; w = smooth(TOR, max(z, 103))
            if abs(x) < w and z > 103: y = max(y, torso(180 - math.degrees(math.asin((abs(x)/w)**(1/.84))), z)[1] + 1.0)
            r.append((x, y + (0 if far else 2.8*(i % 2)*sst(.1, .6, t)*(1 - .5*a)), z))
        P.append(r)
    def w(p):
        z = p[2]; k = .55*sst(108, 52, z); l = sst(-18, 18, p[0]); d = {"spine_05": sst(112, 152, z)*(1 - k), "spine_02": (1 - sst(112, 152, z))*(1 - k), "thigh_l": k*l, "thigh_r": k*(1 - l)}; c = .5*sst(12, 24, abs(p[0]))*sst(150, 165, z)
        if c > .01: d = {"spine_05": 1 - c, "clavicle_l" if p[0] > 0 else "clavicle_r": c}
        return d
    m.grid(P, [[uv("cape", i/n, t) for i in range(n + 1)] for t in T], w, lambda p: (p[0]*.6, p[1] - 15, p[2]), back=CIN)
def roll(m):       # gathered cloth from the back over his right shoulder to the brooch on the chest
    K = [(-215, 166.5, 4.2), (-185, 167.2, 4.6), (-155, 167.5, 5), (-125, 169, 6), (-95, 170, 7), (-74, 169, 7.4), (-56, 165.4, 6.4), (-42, 160.6, 3.6)]; S = [(-1, -.2), (-.7, .55), (.1, .8), (.75, .5), (1, -.2)]
    m.grid([[torso(a, z + b*h*.85, o*h) for b, o in S] for a, z, h in K], [[uv("roll", j/4, i/7) for j in range(5)] for i in range(8)], w_tor, lambda p: (p[0]*.55, p[1]*.55, p[2] - 3))
    p = np.array(torso(-41, 159.4, 1.2)); disc(m, p, (-.45, -.88, .2), 4.0, 1.0, "brooch", w_tor, 8)
LAME = [(-12.5, 6, 1.6, 5.4, 122, .8, 0, .45), (2.5, 12, 3.2, 5.4, 112, .68, .5, .72), (8.5, 17.6, 2.6, 5.0, 104, .55, .77, 1)]       # from, to, offsets, half angle, share of the clavicle, texture rows
def plates(m, far):
    up = lambda a: 1.8*max(0, math.cos(math.radians(a)))
    if far: A = [-115, -55, 0, 55, 115]; m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((-11, 1.4), (4, 4.6), (15, 3.6))], [[uv("guard", .5 + a/244, v) for a in A] for v in (0, .44, 1)], lambda p: {"clavicle_l": .7, "upperarm_l": .3}, lambda p: path(arm_s(p))); return
    for k, (s0, s1, o0, o1, H, cl, v0, v1) in enumerate(LAME):
        A = np.linspace(-H, H, 9); W = lambda p, cl=cl: {"clavicle_l": cl, "upperarm_l": 1 - cl}; rim = lambda a: s1 - 4.0*(abs(a)/H)**2.4 + (1.3 if abs(a) < 1 else 0); C = lambda p: path(min(arm_s(p), 14)); U = lambda v: [uv("guard", .5 + a/244, lerp(v0, v1, v)) for a in A]
        rows = [(s0, o0, 0), (lerp(s0, s1, .38), o0 + 2.0, .4), (lerp(s0, s1, .72), o1 - .3, .74), (None, o1, 1)] if k == 0 else [(s0, o0, 0), (None, o1, 1)]
        m.grid([[arm_pt(rim(a) - (s1 - s) if s is not None and s > s0 else rim(a) if s is None else s, a, o + up(a)) for a in A] for s, o, _ in rows], [U(v) for *_, v in rows], W, C)
        m.grid([[arm_pt(rim(a), a, o1 + up(a)) for a in A], [arm_pt(rim(a) - .3, a, o1 + up(a) - 1.7) for a in A]], [U(1), U(.93)], W, lambda p: (lambda q: tuple(q - 6*nrm(path(12) - path(4))))(np.array(p)))       # thickness of the rim
def bull(m, far):        # looks outward and forward from his left shoulder
    c = np.array((36., -8, 177.4)); f = nrm((.66, -.71, -.25)); r = nrm(np.cross(f, (0, 0, 1))); u = np.cross(r, f); K = 1.17; W = lambda p: {"clavicle_l": .8, "upperarm_l": .2}; q = lambda d, x, z: tuple(c + (f*d + r*x + u*z)*K); bu = lambda d, a: uv("bull", (d + 9)/28.8, a/180)
    if far: m.grid([[q(-5, x, z) for x, z in ((0, 9), (8, 0), (0, -8), (-8, 0), (0, 9))], [q(18, x, z) for x, z in ((0, 1), (3, -3), (0, -7), (-3, -3), (0, 1))]], [[bu(d, a) for a in (0, 90, 180, 90, 0)] for d in (-6, 19)], W, tuple(c))
    else:
        R = [(-13.4, .01, .01, -4), (-12.6, 5.4, 6.2, -3.4), (-9, 8.4, 9.4, 0), (-3, 8.8, 9.6, .4), (3.4, 8.0, 8.4, .6), (8, 5.6, 6.2, -1.0), (13.5, 4.5, 4.9, -2.6), (17.6, 5.1, 4.5, -3.2), (19.6, 3.4, 2.9, -3.4), (19.8, .01, .01, -3.4)]; A = [0, 45, 90, 135, 180, 225, 270, 315, 360]
        m.grid([[q(d, h*math.sin(math.radians(a)), dz + k*math.cos(math.radians(a))) for a in A] for d, h, k, dz in R], [[bu(d, a if a <= 180 else 360 - a) for a in A] for d, *_ in R], W, lambda p: tuple(c + f*np.dot(np.array(p) - c, f)))
    for s in (-1, 1):
        if far: horn(m, [q(1, s*7, 5), q(4, s*13, 24)], [3.2], 3, W); continue
        horn(m, [q(0, s*4.6, 5.6), q(-.4, s*10, 8.2), q(.6, s*13.6, 13.4), q(3, s*13, 20), q(6.4, s*9.4, 26)], [3.0, 2.8, 2.2, 1.3], 5, W, tuple(f))
        e = [q(-3.6, s*7.6, 4.6), q(-1, s*8.0, 1.6), q(-3.6, s*7.6, 1.0)]; tip = q(-5.6, s*15.6, .8); m.grid([e + e[:1], [tip]*4], [[bu(d, 70) for d in (-6, -3, -5, -6)], [bu(-7, 80)]*4], W, q(-4, s*9, 2.4))
def collar(m, far):      # upright plate between the bull and his neck
    if far: return
    A = np.linspace(-104, 104, 9); W = lambda p: {"clavicle_l": .8, "upperarm_l": .2}; h = lambda a: 1.6 + 5.6*math.cos(math.radians(a*.8))**.7
    m.grid([[arm_pt(-6.6 - 1.6*v, a, 1.0 + h(a)*v) for a in A] for v in (0, .55, 1)], [[uv("collar", i/8, v) for i in range(9)] for v in (0, .55, 1)], W, lambda p: tuple(np.array(p) + (6, 0, 0)), back=lambda u, v: uv("collar", u, v))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [104, 133, 160, 174], [-90, -30, 30, 90], [90, 180])
    else:
        FA = [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90]; BA = [90, 112, 134, 157, 180]; shell2(m, [104, 113, 122, 131, 138, 143, 148, 153, 158, lambda a: lerp(158, NL(a), .55), NL], FA, BA, [OFF]*11)
        shell2(m, [NL, lambda a: NL(a) + .3], FA, BA, [OFF, lambda a: -.3], "+l"); shell2(m, [lambda a: NL(a) - 2.5, NL, lambda a: 171.2, 174.5], FA, BA, None, "+n")
    cape(m, far)
    if not far: roll(m); t = np.array(torso(0, 152.4)); disc(m, t - (0, 1.9, 0), (0, -1, .1), 6.6, .9, "gear", w_tor, 12)
    for m.s in (1, -1): B.arm(m, [2, 36] if far else [3, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36); plates(m, far)
    m.s = 1; bull(m, far); collar(m, far); return m

# ---- helmet: fits round hair and head of ../head
HL = [(170.5, 17.4, -16, 25.2), (176, 16.4, -16.6, 22.2), (183, 16, -16.8, 21.4), (189, 16, -16.8, 21.2), (194.5, 15.9, -16.4, 20.8), (199.5, 14.2, -14.8, 18.2), (203.6, 10, -10.6, 13.2), (206, 4.6, -4.4, 8)]
def hp(a, z, off=0): w, f, b = (ip(HL, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); return ((w + off)*math.copysign(abs(s)**.9, s), 2 - ((2 - f if c > 0 else b - 2) + off)*math.copysign(abs(c)**.86, c), z)
HW = lambda p: {"head": 1.0}
hu = lambda a, z: uv("helm", abs(a)/180, (206.6 - z)/43.6); HC = lambda p: (0, 3, min(p[2], 192))
CB = [(-9, 201.6), (-5, 203.8), (0, 205.0), (5, 204.6), (10, 203), (14.5, 200.2), (18, 195.6), (20.2, 190), (20.8, 185), (20.6, 180)]; CO = [(-15.5, 220.5), (-8, 223), (.5, 223), (9, 221), (17.5, 216.4), (24.6, 210), (30, 202), (33.6, 193), (36.4, 183.6), (39, 173)]
GUARD = [(189.5, -13.4, 11.8, -.5, 16), (183, -11.4, 12.4, 0, 15.8), (178.6, -15.0, 8.8, -.6, 15.5), (171, -14.8, 8.4, -3, 15.2), (163.5, -13.4, 8.6, -8.4, 13.4)]
_h = importlib.util.spec_from_file_location("warrior_head_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); HEAD = importlib.util.module_from_spec(_h); _h.loader.exec_module(HEAD)
def skin_at(z, y, deep=.5):        # his cheek at this height and depth, a little under the skin
    P = 45 + (202.7 - z)/HEAD.K; p = min((HEAD.cm(HEAD.face_pt(u, P)) for u in np.linspace(.3, 1, 60)), key=lambda q: abs(q[1] - y)); return (p[0] - deep, p[1] + deep, z)
def lining(m, far):                # leather padding from the edge of the helmet to his skin, so there is no hole round the face
    half = []
    for z in ((168, 187) if far else (166.5, 171.5, 177.5, 183, 187)):
        k = [g[::-1] for g in zip(*[[c for c in g] for g in GUARD])]; y, x = float(np.interp(z, k[0], k[1])), float(np.interp(z, k[0], k[2])); half.append(((x - .25, y + .5, z), skin_at(z, y + 2.6)))
    if far:
        for s in (1, -1): m.grid([[(s*p[0], p[1], p[2]) for p in e] for e in half], [[uv("strap", u, v) for u in (.2, .45)] for v in (.04, .2)], HW, lambda p: (p[0], p[1] + 10, p[2]))
        return
    for a in (30, 15, 0):
        o = hp(a, 188.6, -.5); P = 45 + (202.7 - 186.9)/HEAD.K; i = HEAD.cm(HEAD.face_pt(a/52, P)); half.append((o, (i[0]*.97, i[1] + .5, 186.9)))
    flip = lambda e: tuple((-p[0], p[1], p[2]) for p in e); E = half + [flip(e) for e in half[-2::-1]]
    rows = [[e[0] for e in E], [(lerp(e[0][0], e[1][0], .45), min(e[0][1], e[1][1]) - .1 + .25*abs(e[0][1] - e[1][1]), lerp(e[0][2], e[1][2], .45) - (.3 if e[0][2] > 188 else 0)) for e in E], [e[1] for e in E]]
    n = len(E) - 1; m.grid(rows, [[uv("strap", .12 + .34*j/(len(rows) - 1), .04 + .17*abs(2*i/n - 1)) for i in range(n + 1)] for j in range(len(rows))], HW, lambda p: (p[0], p[1] + 10, p[2]))
def helm(lod):
    m = Mesh(); far = lod == 2; A = np.linspace(-180, 180, 7 if far else 17); zs = [189, 199.5] if far else [189, 194.5, 199.5, 203.6]; O = (1.3 if far else 0)
    m.grid([[hp(a, z, O) for a in A] for z in zs] + [[(0, 2, 206.6)]*len(A)], [[hu(a, z) for a in A] for z in zs] + [[hu(a, 206.6) for a in A]], HW, HC, "+h")
    K = [0, 4, 9] if far else range(10); jag = lambda k, y, z: (y, z) if far or k % 2 == 0 else (lerp(y, CB[k][0], .13), lerp(z, CB[k][1], .13))
    for s in (1, -1): m.grid([[(s*(1.2 if far else 3.0 if e else 1.6), *(jag(k, *L[k]) if e else L[k])) for k in K] for e, L in ((1, CO), (0, CB))], [[uv("crest", k/9, v) for k in K] for v in (0, 1)], HW, lambda p, s=s: (p[0] - s*5, p[1], p[2]))
    if not far:
        E = [(1.6, *CB[0], 0, .97)] + [(3.0, *jag(k, *CO[k]), k/9, .02) for k in range(10)] + [(1.6, *CB[9], 1, .97)]; m.grid([[(s*x, y, z) for x, y, z, *_ in E] for s in (-1, 1)], [[uv("crest", u, w) for *_, u, w in E] for v in (0, 1)], HW, (0, 6, 196))
    for m.s in (1, -1):
        D = [94, 137, 180] if far else [94, 115, 137, 158, 180]; zz = [189, 171] if far else [189, 183, 176, 170.5]
        m.grid([[hp(a, z, O + (1.2 if z < 172 else 0)) for a in D] for z in zz], [[hu(a, z) for a in D] for z in zz], HW, HC, "+h")
        Q = GUARD; Q = [Q[0], Q[3]] if far else Q       # cheek guard: z, front y, x, rear y, x
        cu = lambda y, z: uv("helm", .06 + .42*(y + 14.5)/14.5, (206.6 - z)/43.6); G = [[(xf, yf, z), (lerp(xf, xr, .72), lerp(yf, yr, .45), z), (xr, yr, z)] if not far else [(xf, yf, z), (xr, yr, z)] for z, yf, xf, yr, xr in Q]
        m.grid(G, [[cu(p[1], p[2]) for p in r] for r in G], HW, lambda p: (0, -4, p[2]), back=None if far else B.DARK)
        if far: horn(m, [(15, 1, 197), (27, -1, 217)], [3.4], 3, HW, base=.2)
        else: horn(m, [(13.6, 0, 196.4), (20.6, -.6, 197.4), (26.4, -1.4, 202.6), (27.6, -2.2, 210.4), (23.6, -3, 219.5)], [3.7, 3.2, 2.5, 1.4], 5, HW)
    m.s = 1
    if far: return m
    lining(m, far); F = np.linspace(-78, 78, 9); lo = lambda a: 188.4 - 1.0*max(0, 1 - abs(a)/25); hi = lambda a: 192.0 + 6.4*max(0, 1 - abs(a)/50)       # brow plate with a peak
    m.grid([[hp(a, z(a), o) for a in F] for z, o in ((lo, -.6), (lo, 1.5), (hi, 1.1), (hi, -.2))], [[hu(a, z(a)) for a in F] for z in (lo, lo, hi, hi)], HW, HC)
    y = hp(0, 188, 1.5)[1]; m.grid([[(-1.9, y + .5, 188.2), (0, y - .5, 188.2), (1.9, y + .5, 188.2)], [(-1.5, y + .3, 184), (0, y - .9, 183.8), (1.5, y + .3, 184)], [(0, y - .3, 180.6)]*3], [[uv("collar", .5, v) for v in (.98, .5, .98)], [uv("collar", .5, v) for v in (.98, .5, .98)], [uv("collar", .5, .98)]*3], HW, (0, -5, 185)); return m

# ---- belt, leather straps, cloth skirt, legs
HJ = [0, -4.2, 1.6, -2.4, 2.2, -5, .8, -3]
def skring(m, A, rows, isl, islb, w=w_skirt, back=None):       # rows: z, offset, v; split at the sides
    n = len(A) - 1; q = n//4; f = lambda z, i: z(i % n) if callable(z) else z
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        I = range(i0, i1 + 1); U = lambda i: .5 + A[i]/180 if not sd else .5 + (math.copysign(180, A[i]) - A[i])/180
        m.grid([[sk(A[i], f(z, i), o) for i in I] for z, o, v in rows], [[uv(islb if sd else isl, U(i), v) for i in I] for z, o, v in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)
def strap(m, a, h, top, mid, tip, off, fl, v0=0, n=2):       # one strap with a pointed end
    z = [[top]*3, [mid]*3, [tip + 2.4, tip, tip + 2.4]] if n == 2 else [[top]*3, [tip + 2.4, tip, tip + 2.4]]; k = len(z) - 1
    m.grid([[sk(a + h*(j - 1), z[r][j], off + fl*r/k + (.5 if j == 1 else 0)) for j in range(3)] for r in range(k + 1)], [[uv("strap", j/2, lerp(v0, 1, (top - z[r][j])/(top - tip))) for j in range(3)] for r in range(k + 1)], w_skirt, lambda p: (0, 0, p[2]))
def trouser(m, zs, n):       # cloth leg on the body's leg, a little wider above the knee, down to the same seam under the boots
    D = np.linspace(-180, 180, n + 1); o = lambda z, i: (ip([(38, 0), (47, .3), (52, .9), (60, .5), (69, 1.3), (82, .8), (96, 0)], z) + (.55 if (i % n + int(z)) % 2 and 50 < z < 80 else 0)) if n > 4 else 0
    m.grid([[leg_pt(d, z, o(z, i)) for i, d in enumerate(D)] for z in zs], [[uv("leg", .5 + d/360, (98 - z)/62) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]))
def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21
    if far:
        A = np.linspace(-180, 180, 9); skring(m, A, [(115, 1.2, vw(115)), (99, 2.4, vw(99))], "waist", "waistb"); skring(m, A, [(76, 1.2, .4), (lambda i: 57 + 3*(i % 2), .8, 1)], "cloth", "cloth")
        for i in range(8): m.grid([[sk(a, z, o) for a in (i*45 - 45, i*45)] for z, o in ((99, 2.2), (66, 2.8))], [[uv("strap", x, v) for x in (0, 1)] for v in (0, .9)], w_skirt, lambda p: (0, 0, p[2]))
        for m.s in (1, -1): trouser(m, [80, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 33); E = np.linspace(-180, 180, 25); point = lambda a: 9*max(0, 1 - abs(a)/34) + 8*max(0, 1 - (180 - abs(a))/30); dip = lambda a: 2.4*max(0, 1 - abs(a)/30)
    for i0 in (0,): skring(m, E, [(113.6, -1.4, .16), (115.6, 1.9, vw(115.6)), (113.8, 2.6, vw(113.8)), (109.8, 1.6, vw(109.8))], "waist", "waistb")
    skring(m, E, [(110.6, 1.2, vw(110.6)), (110.4, 2.8, vw(110.4)), (100, 3.4, vw(100)), (99.6, .8, vw(99.6))], "waist", "waistb")
    skring(m, A, [(100, 0, 0), (80, .2, .45), (lambda i: 64 + HJ[i % 8] - point(A[i % 32]), 1.1, 1)], "cloth", "cloth", back=lambda u, v: uv("clothin", u, v))
    for i in range(16): a = i*22.5 - 180; strap(m, a, 9.8, 101, 84, 68.5 - .7*point(a) + (i*7 % 3)*1.2, 1.7 + .5*(i % 2), 2.2)
    for s in (1, -1):       # loose strap that hangs in a bow on each hip
        q = np.linspace(-1, 1, 9); m.grid([[sk(s*(88 + 56*k), 86.5 + 14*abs(k)**2.2 + d, o) for k in q] for d, o in ((1.7, 4.4), (-1.7, 4.9))], [[uv("strap", v, .22 + .4*i/8) for i in range(9)] for v in (0, 1)], w_skirt, lambda p: (0, 0, p[2]))
    c = sk(0, 105.6)[1] - 3.2; W = lambda p: {"pelvis": 1.0}; disc(m, (0, c, 105.4), (0, -1, 0), 8.2, 1.3, "buckle", W, 14)
    for m.s in (1, -1): trouser(m, [96, 82, 75, 69, 64, 60, 56, 52, 47, 38], 12)
    m.s = 1; return m

# ---- hands and slim bracers
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 13)
    for m.s in (1, -1):
        B.wrist(m, far)
        if not far:
            B.arm(m, [31, 38.5], 12, "fore", 31, 62, lambda s: .15); O = [(37.4, .2), (35.6, 2.6), (38.2, 2.2), (47, 1.5), (55.8, 1.1), (57.6, 2.0), (57.7, -.8)]; js = lambda s, d: s - 3.4*math.exp(-(d/50)**2)*(s < 38)
            m.grid([[arm_pt(js(s, d), d, o + .5*(abs(d) < 1)) for d in D] for s, o in O], [[uv("fore", .5 + d/360, (js(s, d) - 31)/31) for d in D] for s, o in O], w_arm, lambda p: path(arm_s(p)))
        B.fist(m, far)
    m.s = 1; return m

# ---- greaves with knee caps, sandals
def boots(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 5 if far else 13); U = lambda d, z: uv("shin", .5 + d/360, (49 - z)/37); fr = lambda d: math.exp(-(d/40)**2)
    for m.s in (1, -1):
        rows = [(47, 2.4), (39, 2.6), (28, 1.8), (13, 1.6)] if far else [(43, .1), (45, 2.0), (43.2, 2.4), (37, 2.3), (28, 1.9), (18.5, 1.6), (14.4, 2.6), (15.6, .1)]; zz = lambda d, z: z + (3.4*fr(d) if z > 42.9 and not far else -2.4*fr(d) if z == 14.4 else 0)
        m.grid([[leg_pt(d, zz(d, z), o + (.9*(abs(d) < 1) if o > 1 else 0)) for d in D] for z, o in rows], [[U(d, zz(d, z)) for d in D] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        if not far:
            K = [-68, -36, 0, 36, 68]; R = [(44.6, 1.6), (48.5, 3.6), (55, 4.6), (61.5, 3.7), (66.4, 1.5)]; m.grid([[leg_pt(d*(1 - .3*(j in (0, 4))), z + (1.2*(j == 4) - 1.2*(j == 0))*(d == 0), o*(1 if abs(d) < 60 else .12) + .8*(d == 0)*(0 < j < 4)) for d in K] for j, (z, o) in enumerate(R)], [[uv("knee", .5 + d/136*(1 - .3*(j in (0, 4))), (67.8 - z)/24.6) for d in K] for j, (z, o) in enumerate(R)], lambda p: {"thigh_l": .4, "calf_l": .6}, lambda p: leg_c(p[2]))
        F = [FOOT[i] for i in (1, 3, 8)] if far else FOOT; Q = [-90, 0, 90] if far else [-90.2, -90.1, -90, -58, -24, 24, 58, 90, 90.1, 90.2]
        def fp(f, q):
            y, x, w, h = f; a = abs(q); s = 1 if q > 0 else -1
            if far: return (x + s*w*(q != 0)*1.1, y*1.08, 0 if q else h)
            if a > 90: return (x + s*(w + 1.0), y*1.05, 2.3 if a < 90.15 else 0)
            r = math.radians(a); return (x + s*w*math.sin(r)**.9, y, 2.3 + (h - 2.3)*(1 if a < 30 else max(0, math.cos(r))**.7))
        fw = lambda p: {"foot_l": 1 - sst(-6, -11.5, p[1])*.9, "ball_l": sst(-6, -11.5, p[1])*.9}; fv = lambda q: 1 if abs(q) > 90.15 else .88 if abs(q) > 90 else abs(q)/90*(.82 if not far else 1)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (14.7 - y)/36, fv(q)) for q in Q] for y, *_ in F]
        if not far: rows = [[(18.6, 14.7, 0 if abs(q) > 90.15 else 2.3) for q in Q]] + rows + [[(20.6, -21.6, 0 if abs(q) > 90.15 else 2.3) for q in Q]]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, fw, lambda p: (19, p[1]*.8, 1.5))
    m.s = 1; return m
PIECES = {"helm_g2": (helm, 540, 50), "armor_g2": (armor, 2000, 115), "pants_g2": (pants, 1700, 65), "gloves_g2": (gloves, 950, 45), "boots_g2": (boots, 1000, 65)}
