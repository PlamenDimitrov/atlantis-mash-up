"""Warrior's grade 1 Water set, traced from warrior-grade1-set.jpg. body.py is a copy of the g0 shape file: same body, seams, arms, legs, fists.
Centimetres on the game's skeleton, front is -Y. One side is built for his left (+X) and mirrored with Mesh.s = -1."""
import importlib.util, math, os
import numpy as np
import body as B
from body import Mesh, ip, lerp, sst, smooth, nrm, TOR, torso, w_tor, arm_pt, arm_s, w_arm, path, frame, sk, w_skirt, leg, leg_pt, leg_c, w_leg, FOOT
ISL = B.ISL; ISL.clear()
ISL.update(tfront=(8, 8, 400, 400), tback=(424, 8, 180, 400), cape=(620, 8, 396, 400), helm=(8, 424, 260, 200), crest=(284, 424, 200, 200), guard=(500, 424, 260, 200), arm=(776, 424, 240, 90), boar=(776, 530, 150, 94), gem=(942, 530, 74, 74),
           cloth=(8, 640, 300, 110), waist=(8, 766, 300, 60), waistb=(8, 842, 300, 44), strap=(324, 640, 60, 190), leg=(400, 640, 180, 190), shin=(596, 640, 250, 190), knee=(862, 640, 154, 110), dark=(862, 766, 60, 64), clothin=(938, 766, 78, 64),
           fist=(8, 902, 300, 114), fore=(324, 846, 260, 170), foot=(600, 846, 220, 170), finger=(836, 846, 90, 80), rim=(836, 942, 90, 74), capein=(942, 846, 74, 170))
uv = B.uv
RIM = lambda u, v: uv("rim", .1 + .55*u, v); CIN = lambda u, v: uv("capein", u, v)
def gem(m, c, n, up, rx, rz, h, w):       # gold setting with a cut stone
    c, n = np.array(c, float), nrm(n); up = nrm(np.array(up, float) - n*np.dot(up, n)); r = np.cross(up, n); O = [(0, 1), (1, 0), (0, -1), (-1, 0), (0, 1)]; f = lambda k, d: [tuple(c + r*x*rx*k + up*z*rz*k + n*d) for x, z in O]; U = lambda k: [uv("gem", .5 + x*k/2, .5 - z*k/2) for x, z in O]
    m.grid([f(1, -.8), f(.86, h*.6), f(.62, h*.55), f(0, h*1.5)], [U(1), U(.86), U(.64), U(0)], w, tuple(c - n*3), flat=True)
def cone(m, c, a, b, tip, w, n=3, u0=.1, u1=.6):
    c, a, b = (np.array(x, float) for x in (c, a, b)); A = [2*math.pi*i/n for i in range(n + 1)]; m.grid([[tuple(c + a*math.cos(q) + b*math.sin(q)) for q in A], [tuple(tip)]*(n + 1)], [[uv("rim", lerp(u0, u1, i/n), v) for i in range(n + 1)] for v in (.9, .1)], w, tuple(c*.9 + np.array(tip)*.1), flat=True)

# ---- breastplate, cape, shoulder plates
NL = lambda a: ip([(0, 162.5), (18, 163.4), (36, 165.8), (60, 168), (90, 169), (180, 169.4)], min(abs(a), 360 - abs(a)))       # neck line of the plate
OFF = lambda a: lerp(1.0, 0, sst(85, 125, min(abs(a), 360 - abs(a))))
def shell2(m, zs, FA, BA, off=None, grp="+t"):       # zs: numbers or functions of the angle
    v = lambda z: (B.ZT - z)/(B.ZT - B.ZB)
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, v(z))), (BA, lambda a, z: uv("tback", (180 - a)/90, v(z))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, v(z)))):
        R = [[(a, z(a) if callable(z) else z) for a in A] for z in zs]; m.grid([[torso(a, z, off[i](a) if off else 0) for a, z in r] for i, r in enumerate(R)], [[f(a, z) for a, z in r] for r in R], w_tor, lambda p: (0, 0, min(p[2], 160)), grp)
HEM = [3, -6, 2, -7, 0, -9, 2, -5, 1, -8, 1, -6, 4]
CY = [(44, 32), (60, 31), (80, 30), (100, 28.2), (115, 26.2), (130, 24.6), (146, 23.2), (154, 22.8), (160, 21.2), (168, 17)]; CC = [(44, 6), (100, 5), (130, 6), (154, 8), (163, 11), (168, 12.5)]
def cape(m, far):
    n = 2 if far else 12; T = [0, .45, 1] if far else [0, .06, .14, .28, .46, .72, 1]; P = []
    for t in T:
        r = []
        for i in range(n + 1):
            u = 2*i/n - 1; a = abs(u); z = lerp(167.6 - .6*a, 49 + (HEM[i]*1.0 if not far else -3) + 3*a, t); x = u*ip([(0, 18.5), (.06, 21.5), (.14, 26.5), (.3, 31), (.6, 37), (1, 43)], t); y = ip(CY, z) - ip(CC, z)*a*a; w = smooth(TOR, max(z, 103))
            if abs(x) < w and z > 103: y = max(y, torso(180 - math.degrees(math.asin((abs(x)/w)**(1/.84))), z)[1] + 1.0)
            r.append((x, y + (0 if far else 2.4*(i % 2)*sst(.1, .6, t)*(1 - .5*a)), z))
        P.append(r)
    def w(p):
        z = p[2]; k = .55*sst(108, 52, z); l = sst(-18, 18, p[0]); d = {"spine_05": sst(112, 152, z)*(1 - k), "spine_02": (1 - sst(112, 152, z))*(1 - k), "thigh_l": k*l, "thigh_r": k*(1 - l)}; c = .5*sst(12, 24, abs(p[0]))*sst(150, 165, z)
        if c > .01: d = {"spine_05": 1 - c, "clavicle_l" if p[0] > 0 else "clavicle_r": c}
        return d
    m.grid(P, [[uv("cape", i/n, t) for i in range(n + 1)] for t in T], w, lambda p: (p[0]*.6, p[1] - 15, p[2]), back=CIN)
LAME = [(-12.5, 5.5, 1.4, 4.4, 122, .8, 0, .45), (2.5, 11, 3.0, 4.2, 112, .68, .5, .72), (8, 16, 2.4, 3.9, 104, .55, .77, 1)]       # from, to, offsets, half angle, share of the clavicle, texture rows
def plates(m, far):
    up = lambda a: 1.8*max(0, math.cos(math.radians(a)))
    if far: A = [-115, -55, 0, 55, 115]; m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((-11, 1.4), (4, 4.6), (15, 3.6))], [[uv("guard", .5 + a/244, v) for a in A] for v in (0, .44, 1)], lambda p: {"clavicle_l": .7, "upperarm_l": .3}, lambda p: path(arm_s(p))); return
    for k, (s0, s1, o0, o1, H, cl, v0, v1) in enumerate(LAME):
        A = np.linspace(-H, H, 9); W = lambda p, cl=cl: {"clavicle_l": cl, "upperarm_l": 1 - cl}; rim = lambda a: s1 - 4.0*(abs(a)/H)**2.4 + (1.3 if abs(a) < 1 else 0); C = lambda p: path(min(arm_s(p), 14)); U = lambda v: [uv("guard", .5 + a/244, lerp(v0, v1, v)) for a in A]
        rows = [(s0, o0, 0), (lerp(s0, s1, .38), o0 + 2.0, .4), (lerp(s0, s1, .72), o1 - .3, .74), (None, o1, 1)] if k == 0 else [(s0, o0, 0), (None, o1, 1)]
        m.grid([[arm_pt(rim(a) - (s1 - s) if s is not None and s > s0 else rim(a) if s is None else s, a, o + up(a)) for a in A] for s, o, _ in rows], [U(v) for *_, v in rows], W, C)
        m.grid([[arm_pt(rim(a), a, o1 + up(a)) for a in A], [arm_pt(rim(a) - .3, a, o1 + up(a) - 1.7) for a in A]], [U(1), U(.93)], W, lambda p: (lambda q: tuple(q - 6*nrm(path(12) - path(4))))(np.array(p)))       # thickness of the rim
def boar(m, far):
    c = np.array(arm_pt(-1.5, 62, 6.5)); f = nrm((.22, -.9, -.36)); r = nrm(np.cross(f, (0, 0, 1))); u = np.cross(r, f); W = lambda p: {"clavicle_l": .8, "upperarm_l": .2}; q = lambda d, x, z: tuple(c + (f*d + r*x + u*z)*1.15)
    if far: m.grid([[q(-3, x, z) for x, z in ((0, 8), (6, 0), (0, -6), (-6, 0), (0, 8))], [q(12, 0, -2)]*5], [[uv("boar", x, v) for x in (1, .5, 0, .5, 1)] for v in (.2, 1)], W, tuple(c)); return
    R = [(-6, 5.0, 5.6, 0), (-1, 6.8, 6.8, .6), (3.6, 5.6, 5.8, 0), (7, 3.5, 3.8, -1.2), (12, 2.9, 2.6, -2.0), (12.6, .01, .01, -2.0)]; A = [0, 45, 90, 135, 180, 225, 270, 315, 360]
    m.grid([[q(d, h*math.sin(math.radians(a)), dz + k*math.cos(math.radians(a))) for a in A] for d, h, k, dz in R], [[uv("boar", abs(a/180 - 1), v) for a in A] for v in (0, .28, .52, .7, .94, 1)], W, lambda p: tuple(c + f*np.dot(np.array(p) - c, f)), flat=True)
    for s in (-1, 1):
        cone(m, q(-1.5, s*4.6, 5), r*2.2, f*1.5 + u*.8, q(-3.5, s*8.2, 14), W, 4)
        cone(m, q(9.5, s*2.9, -3), f*1.1, r*.9, q(11, s*5.4, 1.8), W, 3, .85, .95)
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [104, 131, 154, 166, 174], [-90, -30, 30, 90], [90, 180])
    else:
        FA = [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90]; BA = [90, 112, 134, 157, 180]; shell2(m, [104, 113, 122, 131, 138, 143, 148, 153, 158, lambda a: lerp(158, NL(a), .55), NL], FA, BA, [OFF]*11)
        shell2(m, [NL, lambda a: NL(a) + .3], FA, BA, [OFF, lambda a: -.3], "+l"); shell2(m, [lambda a: NL(a) - 2.5, NL, lambda a: 171.2, 174.5], FA, BA, None, "+n")
    cape(m, far)
    for m.s in (1, -1): B.arm(m, [2, 36] if far else [3, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36); plates(m, far)
    m.s = 1; boar(m, far); return m

# ---- helmet: fits round hair and head of ../head
HL = [(170.5, 17.4, -16, 25.2), (176, 16.4, -16.6, 22.2), (183, 16, -16.8, 21.4), (189, 16, -16.8, 21.2), (194.5, 15.9, -16.4, 20.8), (199.5, 14.2, -14.8, 18.2), (203.6, 10, -10.6, 13.2), (206, 4.6, -4.4, 8)]
def hp(a, z, off=0): w, f, b = (ip(HL, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); return ((w + off)*math.copysign(abs(s)**.9, s), 2 - ((2 - f if c > 0 else b - 2) + off)*math.copysign(abs(c)**.86, c), z)
HW = lambda p: {"head": 1.0}
hu = lambda a, z: uv("helm", abs(a)/180, (206.6 - z)/36.6); HC = lambda p: (0, 3, min(p[2], 192))
CB = [(-11.4, 199.6), (-6, 203.4), (2, 205.4), (9, 203.6), (15, 199.8), (19, 194.5), (20.4, 188), (20.4, 182)]; CO = [(-16, 208), (-8, 213.6), (2, 216), (12, 214.6), (21, 209.6), (27.4, 202), (30.6, 193), (31.6, 183.4)]
GUARD = [(189.5, -13.2, 12.2, -.5, 16), (183, -10.4, 13, 0, 15.8), (177.5, -13.6, 11.2, -.6, 15.5), (170.5, -13.2, 11, -3, 15.2), (165.5, -11.6, 11.8, -7.6, 14.2)]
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
    m = Mesh(); far = lod == 2; A = np.linspace(-180, 180, 7 if far else 17); zs = [189, 197, 203.6] if far else [189, 194.5, 199.5, 203.6]; O = (1.3 if far else 0)
    m.grid([[hp(a, z, O) for a in A] for z in zs] + [[(0, 2, 206.6)]*len(A)], [[hu(a, z) for a in A] for z in zs] + [[hu(a, 206.6) for a in A]], HW, HC, "+h")
    K = range(0, 8, 3) if far else range(8); K = [0, 3, 7] if far else K
    for s in ((1, -1)): m.grid([[(s*(1.0 if far else 1.7 if e else 1.5), y, z) for y, z in (L[k] for k in K)] for e, L in ((1, CO), (0, CB))], [[uv("crest", k/7, v) for k in K] for v in (0, 1)], HW, (0, 3, 194) if 0 else lambda p, s=s: (p[0] - s*5, p[1], p[2]))
    if not far:
        E = [CO[k] for k in range(8)] + [CB[7]]; E = [CB[0]] + E; m.grid([[(x, y, z) for y, z in E] for x in (-1.7, 1.7)], [[uv("crest", min(max((k - 1)/7, 0), 1), .02 if 0 < k < 9 else .6) for k in range(10)] for v in (0, 1)], HW, (0, 4, 194))
    for m.s in (1, -1):
        D = [94, 137, 180] if far else [94, 115, 137, 158, 180]; zz = [189, 171] if far else [189, 183, 176, 170.5]
        m.grid([[hp(a, z, O) for a in D] for z in zz], [[hu(a, z) for a in D] for z in zz], HW, HC, "+h")
        Q = GUARD; Q = [Q[0], Q[3]] if far else Q       # cheek guard: z, front y, x, rear y, x
        cu = lambda y, z: uv("helm", .06 + .42*(y + 14.5)/14.5, (206.6 - z)/36.6); G = [[(xf, yf, z), (lerp(xf, xr, .72), lerp(yf, yr, .45), z), (xr, yr, z)] if not far else [(xf, yf, z), (xr, yr, z)] for z, yf, xf, yr, xr in Q]
        m.grid(G, [[cu(p[1], p[2]) for p in r] for r in G], HW, lambda p: (0, -4, p[2]), back=None if far else B.DARK)
    m.s = 1; lining(m, far)
    if far: return m
    F = np.linspace(-78, 78, 9); lo = lambda a: 188.2 - .9*max(0, 1 - abs(a)/25); hi = lambda a: 192.2 + 3.6*max(0, 1 - abs(a)/40)       # brow band
    m.grid([[hp(a, z(a), o) for a in F] for z, o in ((lo, -.6), (lo, 1.3), (hi, 1.1), (hi, -.2))], [[hu(a, z(a)) for a in F] for z in (lo, lo, hi, hi)], HW, HC)
    gem(m, (0, -17.6, 192.4), (0, -1, .08), (0, 0, 1), 2.7, 4.2, 1.5, HW); return m

# ---- belt, leather straps, cloth skirt, legs
HJ = [0, -2.2, .6, -1.4, .2, -2.8, .8, -1.8]
def skring(m, A, rows, isl, islb, w=w_skirt, back=None):       # rows: z, offset, v; split at the sides
    n = len(A) - 1; q = n//4; f = lambda z, i: z(i % n) if callable(z) else z
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        I = range(i0, i1 + 1); U = lambda i: .5 + A[i]/180 if not sd else .5 + (math.copysign(180, A[i]) - A[i])/180
        m.grid([[sk(A[i], f(z, i), o) for i in I] for z, o, v in rows], [[uv(islb if sd else isl, U(i), v) for i in I] for z, o, v in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)
def strap(m, a, h, top, mid, tip, off, fl, v0=0, n=2):       # one strap with a pointed end
    z = [[top]*3, [mid]*3, [tip + 2.4, tip, tip + 2.4]] if n == 2 else [[top]*3, [tip + 2.4, tip, tip + 2.4]]; k = len(z) - 1
    m.grid([[sk(a + h*(j - 1), z[r][j], off + fl*r/k + (.5 if j == 1 else 0)) for j in range(3)] for r in range(k + 1)], [[uv("strap", j/2, lerp(v0, 1, (top - z[r][j])/(top - tip))) for j in range(3)] for r in range(k + 1)], w_skirt, lambda p: (0, 0, p[2]))
def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21
    if far:
        A = np.linspace(-180, 180, 9); skring(m, A, [(115, 1.2, vw(115)), (99, 2.4, vw(99))], "waist", "waistb"); skring(m, A, [(76, 1.2, .5), (lambda i: 57 + 3*(i % 2), .8, 1)], "cloth", "cloth")
        for i in range(8): m.grid([[sk(a, z, o) for a in (i*45 - 45, i*45)] for z, o in ((99, 2.2), (72, 2.4))], [[uv("strap", x, v) for x in (0, 1)] for v in (0, .9)], w_skirt, lambda p: (0, 0, p[2]))
        for m.s in (1, -1): leg(m, [80, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 33); E = np.linspace(-180, 180, 25)
    skring(m, E, [(113.6, -1.4, .16), (115.4, 1.7, vw(115.4)), (109.8, 1.3, vw(109.8))], "waist", "waistb"); skring(m, E, [(z, o, vw(z)) for z, o in ((110.2, .8), (110, 2.6), (100, 3.0), (99.8, .8))], "waist", "waistb")
    skring(m, A, [(100, 0, 0), (80, .2, .5), (lambda i: 60 + HJ[i % 8], .9, 1)], "cloth", "cloth", back=lambda u, v: uv("clothin", u, v))
    for i in range(16): strap(m, i*22.5, 9.4, 101, 84, 67.5 + (i*7 % 3)*.8, 1.5, 1.5); strap(m, i*22.5 + 11.25, 9.6, 101, 0, 86.5, 2.7, 1.1, .5, 1)
    c = (0, sk(0, 105)[1] - 3.0, 105); O = [(math.sin(math.radians(d)), math.cos(math.radians(d))) for d in range(0, 361, 45)]; W = lambda p: {"pelvis": 1.0}; ov = lambda k, d: [(x*7.2*k, c[1] - d, 105 + z*6.4*k) for x, z in O]
    m.grid([ov(1, -.6), ov(1, 1.1), ov(.8, 1.7), ov(0, 1.7)], [[uv("waist", .5 + x*k*7.2/78, (13 - z*k*6.4)/21) for x, z in O] for k in (1, 1, .8, 0)], W, (0, -10, 105)); gem(m, (0, c[1] - 1.7, 105), (0, -1, 0), (0, 0, 1), 3.4, 4.8, 1.4, W)
    for m.s in (1, -1): leg(m, [96, 82, 72, 65, 61, 57, 53, 47, 38], 12)
    m.s = 1; return m

# ---- hands and slim bracers
def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 13)
    for m.s in (1, -1):
        B.wrist(m, far)
        if not far:
            B.arm(m, [31, 38.5], 12, "fore", 31, 62, lambda s: .15); O = [(37.4, .2), (36, 2.0), (38.4, 1.5), (47, 1.2), (55.8, 1.0), (57.6, 1.8), (57.7, -.8)]; js = lambda s, d: s - 2.6*math.exp(-(d/50)**2)*(s < 38)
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
            K = [-68, -36, 0, 36, 68]; R = [(45.5, .8), (48.5, 3.0), (54.5, 4.0), (60, 2.9), (63, .3)]; m.grid([[leg_pt(d*(1 - .3*(j in (0, 4))), z + (1.2*(j == 4) - 1.2*(j == 0))*(d == 0), o*(1 if abs(d) < 60 else .12) + .8*(d == 0)*(0 < j < 4)) for d in K] for j, (z, o) in enumerate(R)], [[uv("knee", .5 + d/136*(1 - .3*(j in (0, 4))), (64.2 - z)/20) for d in K] for j, (z, o) in enumerate(R)], lambda p: {"thigh_l": .4, "calf_l": .6}, lambda p: leg_c(p[2]))
            c = leg_pt(0, 37.5, 2.9); gem(m, c, (0, -1, 0), (0, 0, 1), 2.3, 3.6, 1.1, lambda p: {"calf_l": 1.0})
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
PIECES = {"helm_g1": (helm, 400, 54), "armor_g1": (armor, 2000, 115), "pants_g1": (pants, 1700, 65), "gloves_g1": (gloves, 950, 45), "boots_g1": (boots, 1000, 65)}
