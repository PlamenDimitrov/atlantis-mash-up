"""Warrior's grade 3 Ember set (4 Cinder Forum), traced from the pictures in maps/4 Cinder Forum/set/warrior (method and seams from ../g2).
body.py is a copy of the g0 shape file: same body, seams, arms, legs, fists.
Centimetres on the game's skeleton, front is -Y. Left is +X, right is -X."""
import importlib.util, math, os
import numpy as np
import body as B
from body import Mesh, ip, lerp, sst, smooth, nrm, TOR, torso, w_tor, arm_pt, arm_s, w_arm, path, frame, sk, w_skirt, leg, leg_pt, leg_c, w_leg, FOOT

ISL = B.ISL; ISL.clear()
ISL.update(
    tfront=(8, 8, 396, 396), tback=(420, 8, 184, 396), cape=(620, 8, 280, 396), capein=(916, 8, 100, 120),
    shawl=(916, 144, 100, 120), galerus=(916, 280, 100, 124),
    helm=(8, 420, 260, 200), crest=(284, 420, 220, 200), guard=(520, 420, 240, 200), arm=(776, 420, 240, 88),
    tassetC=(776, 524, 112, 96), tassetS=(904, 524, 112, 96),
    cloth=(8, 636, 290, 110), waist=(8, 762, 290, 56), waistb=(8, 834, 290, 46),
    leg=(314, 636, 180, 190), shin=(510, 636, 260, 190), buckle=(786, 636, 110, 100), brooch=(912, 636, 104, 100),
    dark=(786, 752, 60, 74), clothin=(862, 752, 60, 74), finger=(938, 752, 78, 74),
    fist=(8, 896, 280, 120), foreL=(304, 842, 230, 174), foreR=(550, 842, 230, 174), foot=(796, 842, 220, 174),
)
uv = B.uv
CIN = lambda u, v: uv("capein", u, v)

def disc(m, c, n, r, h, isl, w, k=10):
    c, n = np.array(c, float), nrm(n); up = nrm(np.array((0, 0, 1.)) - n*n[2]); x = np.cross(up, n)
    A = [2*math.pi*(i + .5)/k for i in range(k + 1)]
    f = lambda q, d: [tuple(c + (x*math.sin(a) + up*math.cos(a))*r*q + n*d) for a in A]
    U = lambda q: [uv(isl, .5 + math.sin(a)*q/2, .5 - math.cos(a)*q/2) for a in A]
    m.grid([f(1.03, -1.4), f(1, h), f(0, h*1.25)], [U(1), U(.97), U(0)], w, tuple(c - n*4))

# ---- breastplate, crimson cape & shawl, asymmetric gladiator shoulders
NL = lambda a: ip([(0, 162.8), (18, 163.6), (36, 165.8), (60, 168), (90, 169), (180, 169.4)], min(abs(a), 360 - abs(a)))
OFF = lambda a: lerp(1.1, 0, sst(85, 125, min(abs(a), 360 - abs(a))))

def shell2(m, zs, FA, BA, off=None, grp="+t"):
    v = lambda z: (B.ZT - z)/(B.ZT - B.ZB)
    for A, f in ((FA, lambda a, z: uv("tfront", .5 + a/180, v(z))), (BA, lambda a, z: uv("tback", (180 - a)/90, v(z))), ([360 - a for a in BA], lambda a, z: uv("tback", (a - 180)/90, v(z)))):
        R = [[(a, z(a) if callable(z) else z) for a in A] for z in zs]
        m.grid([[torso(a, z, off[i](a) if off else 0) for a, z in r] for i, r in enumerate(R)], [[f(a, z) for a, z in r] for r in R], w_tor, lambda p: (0, 0, min(p[2], 160)), grp)

# Ragged crimson cape hanging to calf level, flaring out to sides so it frames the silhouette in front view
HEM = [-10, 4, -7, 6, -4, 8, 5, 8, -4, 6, -7, 4, -10]
CY = [(36, 33.5), (60, 31.5), (80, 30.0), (100, 28.4), (115, 26.6), (130, 25), (146, 23.4), (154, 22.8), (160, 21.4), (168, 17)]
CC = [(44, 14), (80, 12), (115, 10), (146, 10), (163, 12), (168, 13)]

def cape(m, far):
    n = 2 if far else 12; T = [0, .45, 1] if far else [0, .08, .18, .35, .58, .82, 1]; P = []
    for t in T:
        r = []
        for i in range(n + 1):
            u = 2*i/n - 1; a = abs(u)
            z_bot = lerp(62, 46, a**.8) + (HEM[i] if not far else -2)
            z = lerp(168.0 - .8*a, z_bot, t)
            x = u*ip([(0, 20), (.08, 24), (.18, 30), (.38, 37), (.7, 44), (1, 50)], t)
            y = ip(CY, max(z, 36)) - ip(CC, max(z, 44))*(a**1.6)
            w = smooth(TOR, max(z, 103))
            if abs(x) < w and z > 103:
                y = max(y, torso(180 - math.degrees(math.asin(min(1, (abs(x)/w)**(1/.84)))), z)[1] + 1.2)
            r.append((x, y + (0 if far else 2.6*(i % 2)*sst(.1, .6, t)*(1 - .4*a)), z))
        P.append(r)
    def w(p):
        z = p[2]; k = .55*sst(108, 52, z); l = sst(-18, 18, p[0])
        d = {"spine_05": sst(112, 152, z)*(1 - k), "spine_02": (1 - sst(112, 152, z))*(1 - k), "thigh_l": k*l, "thigh_r": k*(1 - l)}
        c = .5*sst(12, 24, abs(p[0]))*sst(150, 165, z)
        if c > .01: d = {"spine_05": 1 - c, "clavicle_l" if p[0] > 0 else "clavicle_r": c}
        return d
    m.grid(P, [[uv("cape", i/n, t) for i in range(n + 1)] for t in T], w, lambda p: (p[0]*.55, p[1] - 18, p[2]), back=CIN)

def shawl(m):
    """Draped crimson neck scarf / cowl on front collar & upper back."""
    K = [(-175, 168.2, 4.4), (-145, 168.5, 4.8), (-110, 169.4, 5.4), (-78, 168.5, 5.6), (-45, 165.4, 4.8), (-15, 163.8, 4.0), (15, 163.8, 4.0), (45, 165.4, 4.8), (78, 168.5, 5.6), (110, 169.4, 5.4), (145, 168.5, 4.8), (175, 168.2, 4.4)]
    S = [(-1, -.1), (-.5, .65), (.2, .75), (1, -.15)]
    m.grid([[torso(a, z + b*h*.68, o*h*.65) for b, o in S] for a, z, h in K], [[uv("shawl", j/3, i/11) for j in range(4)] for i in range(12)], w_tor, lambda p: (p[0]*.5, p[1]*.5, p[2] - 3))
    # Big bronze clasp medallion on left collarbone (+X), smaller clasp on right (-X)
    pL = np.array(torso(36, 158.6, 1.8)); disc(m, pL, (.35, -.92, .15), 5.6, 1.4, "brooch", w_tor, 10)
    pR = np.array(torso(-44, 162.8, 1.4)); disc(m, pR, (-.42, -.88, .2), 3.4, 1.1, "brooch", w_tor, 8)

# Right shoulder (-X): heavy domed black iron pauldron with 2 curved bronze-trimmed tiers
R_LAME = [(-13.5, 6.5, 1.8, 6.2, 126, .82, 0, .55), (3.0, 13.5, 3.6, 5.8, 114, .68, .58, 1.0)]
def right_pauldron(m, far):
    m.s = -1
    up = lambda a: 2.2*max(0, math.cos(math.radians(a)))
    if far:
        A = [-118, -55, 0, 55, 118]
        m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((-12, 1.6), (4, 5.4), (14, 4.2))], [[uv("guard", .5 + a/244, v) for a in A] for v in (0, .5, 1)], lambda p: {"clavicle_l": .75, "upperarm_l": .25}, lambda p: path(arm_s(p)))
        m.s = 1; return
    for k, (s0, s1, o0, o1, H, cl, v0, v1) in enumerate(R_LAME):
        A = np.linspace(-H, H, 9); W = lambda p, cl=cl: {"clavicle_l": cl, "upperarm_l": 1 - cl}
        rim = lambda a: s1 - 3.6*(abs(a)/H)**2.2 + (1.2 if abs(a) < 1 else 0)
        C = lambda p: path(min(arm_s(p), 14)); U = lambda v: [uv("guard", .5 + a/244, lerp(v0, v1, v)) for a in A]
        rows = [(s0, o0, 0), (lerp(s0, s1, .42), o0 + 2.4, .44), (lerp(s0, s1, .75), o1 - .2, .76), (None, o1, 1)] if k == 0 else [(s0, o0, 0), (None, o1, 1)]
        m.grid([[arm_pt(rim(a) - (s1 - s) if s is not None and s > s0 else rim(a) if s is None else s, a, o + up(a)) for a in A] for s, o, _ in rows], [U(v) for *_, v in rows], W, C)
        m.grid([[arm_pt(rim(a), a, o1 + up(a)) for a in A], [arm_pt(rim(a) - .3, a, o1 + up(a) - 1.9) for a in A]], [U(1), U(.92)], W, lambda p: tuple(np.array(p) - 6*nrm(path(12) - path(4))))
    m.s = 1

# Left shoulder (+X): MASSIVE stepped arena-tier gladiator galerus!
def left_galerus(m, far):
    m.s = 1
    W = lambda p: {"clavicle_l": .82, "upperarm_l": .18}
    up = lambda a: 1.8*max(0, math.cos(math.radians(a)))
    # Base shoulder cup underneath
    if far:
        A = [-115, -55, 0, 55, 115]
        m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((-12, 2.5), (2, 8.5), (14, 5.2))], [[uv("galerus", .5 + a/240, v) for a in A] for v in (0, .5, 1)], W, lambda p: path(arm_s(p)))
        return
    # Lower curved plate hugging upper arm
    A = np.linspace(-114, 114, 9); U = lambda v: [uv("guard", .5 + a/244, lerp(.58, 1.0, v)) for a in A]
    m.grid([[arm_pt(s, a, o + up(a)) for a in A] for s, o in ((2.5, 3.8), (13.8, 5.6))], [U(0), U(1)], W, lambda p: path(min(arm_s(p), 14)), back=B.DARK)       # seen from below too
    m.grid([[arm_pt(13.8, a, 5.6 + up(a)) for a in A], [arm_pt(13.5, a, 3.8 + up(a)) for a in A]], [U(1), U(.92)], W, lambda p: tuple(np.array(p) - 6*nrm(path(12) - path(4))))

    # Arena seats: ONE closed stair profile (tall inner fin, then five rows down to the arm), swept front to back and fanned out from
    # a pivot inside the shoulder; both ends run back to that pivot, so there is no air between the rows or under them.
    ST = [(23.4, 27.6, 189.0, 188.4), (28.0, 32.8, 183.6, 182.7), (33.2, 38.0, 179.8, 178.8), (38.4, 43.0, 176.6, 175.6), (43.4, 48.0, 173.6, 172.4), (48.4, 53.0, 170.4, 169.0)]
    PV = (32.0, 160.0); n = len(ST); P = []
    for k, (xi, xo, zi, zo) in enumerate(ST): P += [(xi, zi, k/n), (xo, zo, (k + .4)/n)]
    P += [(54.0, 164.2, 1), (47.0, 160.0, 1)]
    def fan(p, t):
        q = 1 - .25*t*t; return (PV[0] + (p[0] - PV[0])*q, t*lerp(11.2, 13.8, sst(24, 44, p[0])), PV[1] + (p[1] - PV[1])*q)
    T = [-1, -.68, -.34, 0, .34, .68, 1]; IN = [(23.4, 189.0, .9/n), (24.6, 164.5, .45/n)]; RC = (33, 0, 163)
    m.grid([[fan(p, t) for t in T] for p in P], [[uv("galerus", (t + 1)/2, p[2]) for t in T] for p in P], W, RC, flat=True)
    m.grid([[fan(p, t) for t in T] for p in IN], [[uv("galerus", (t + 1)/2, p[2]) for t in T] for p in IN], W, RC, flat=True)
    for t in (-1, 1):
        E = [(24.6, 164.5, 0)] + P
        m.grid([[fan(p, t) for p in E], [(PV[0], 12.3*t, PV[1] - 1)]*len(E)], [[uv("galerus", u, p[2]) for p in E] for u in (.02, .5)], W, RC, flat=True)

def armor(lod):
    m = Mesh(); far = lod == 2
    if far:
        B.shell(m, [104, 133, 160, 174], [-90, -30, 30, 90], [90, 180])
    else:
        FA = [-90, -70, -50, -32, -16, 0, 16, 32, 50, 70, 90]; BA = [90, 112, 134, 157, 180]
        shell2(m, [104, 113, 122, 131, 138, 143, 148, 153, 158, lambda a: lerp(158, NL(a), .55), NL], FA, BA, [OFF]*11)
        shell2(m, [NL, lambda a: NL(a) + .3], FA, BA, [OFF, lambda a: -.3], "+l")
        shell2(m, [lambda a: NL(a) - 2.5, NL, lambda a: 171.2, 174.5], FA, BA, None, "+n")
    cape(m, far)
    if not far: shawl(m)
    for m.s in (1, -1):
        B.arm(m, [2, 36] if far else [3, 10, 15, 20, 25, 30, 33, 36], 4 if far else 12, "arm", -2, 36)
    m.s = 1
    right_pauldron(m, far)
    left_galerus(m, far)
    return m

# ---- helmet: open-face Roman gladiator helm with wide brim flare + high arched glowing furnace crest (<= 400 tris!)
HL = [(170.5, 18.0, -16.2, 26.2), (176, 16.8, -16.6, 22.8), (183, 16.0, -16.8, 21.4), (189, 16.0, -16.8, 21.2), (194.5, 15.9, -16.4, 20.8), (199.5, 14.2, -14.8, 18.2), (203.6, 10, -10.6, 13.2), (206, 4.6, -4.4, 8)]
def hp(a, z, off=0):
    w, f, b = (ip(HL, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q)
    return ((w + off)*math.copysign(abs(s)**.9, s), 2 - ((2 - f if c > 0 else b - 2) + off)*math.copysign(abs(c)**.86, c), z)
HW = lambda p: {"head": 1.0}
hu = lambda a, z: uv("helm", abs(a)/180, (206.6 - z)/43.6); HC = lambda p: (0, 3, min(p[2], 192))

# Bold arched gladiator crest (taller and more dramatic than G2, sweeps further forward and back)
CB = [(-12, 200.0), (-7, 203.4), (-1, 205.2), (6, 204.8), (13, 202.2), (18.5, 196.8), (21.2, 189.5), (21.6, 181.5)]
CO = [(-20.0, 216.5), (-11.5, 224.2), (-1.5, 227.5), (9.5, 226.4), (20.5, 221.2), (29.5, 212.0), (35.2, 199.5), (37.5, 184.5)]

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

def helm(lod):
    m = Mesh(); far = lod == 2
    A = np.linspace(-180, 180, 7 if far else 13); zs = [189, 199.5] if far else [189, 195.5, 201.5]
    O = (1.3 if far else 0)
    m.grid([[hp(a, z, O) for a in A] for z in zs] + [[(0, 2, 206.6)]*len(A)], [[hu(a, z) for a in A] for z in zs] + [[hu(a, 206.6) for a in A]], HW, HC, "+h")
    # High arched gladiator crest
    K = [0, 3, 7] if far else range(8)
    for s in (1, -1):
        m.grid([[(s*(1.4 if far else 2.6 if e else 1.7), *L[k]) for k in K] for e, L in ((1, CO), (0, CB))], [[uv("crest", k/7, v) for k in K] for v in (0, 1)], HW, lambda p, s=s: (p[0] - s*5, p[1], p[2]))
    if not far:
        E = [(1.7, *CB[0], 0, .97)] + [(2.6, *CO[k], k/7, .02) for k in range(8)] + [(1.7, *CB[7], 1, .97)]
        m.grid([[(s*x, y, z) for x, y, z, *_ in E] for s in (-1, 1)], [[uv("crest", u, w) for *_, u, w in E] for v in (0, 1)], HW, (0, 6, 196))
    for m.s in (1, -1):
        # Back & flared gladiator brim
        D = [94, 137, 180] if far else [94, 122, 152, 180]; zz = [189, 171] if far else [189, 181, 174, 170.5]
        m.grid([[hp(a, z, O + (2.6 if z < 172 else .8 if z < 176 else 0)) for a in D] for z in zz], [[hu(a, z) for a in D] for z in zz], HW, HC, "+h")
        # Cheek guards
        Q = [GUARD[0], GUARD[3]] if far else [GUARD[0], GUARD[2], GUARD[3], GUARD[4]]
        cu = lambda y, z: uv("helm", .06 + .42*(y + 14.5)/14.5, (206.6 - z)/43.6)
        G = [[(xf, yf, z), (xr, yr, z)] for z, yf, xf, yr, xr in Q]
        m.grid(G, [[cu(p[1], p[2]) for p in r] for r in G], HW, lambda p: (0, -4, p[2]), back=None if far else B.DARK)
    m.s = 1
    if far: return m
    lining(m, far)
    # Peaked gladiator brow rim
    F = np.linspace(-78, 78, 7); lo = lambda a: 188.4 - 1.2*max(0, 1 - abs(a)/28); hi = lambda a: 192.4 + 5.8*max(0, 1 - abs(a)/50)
    m.grid([[hp(a, z(a), o) for a in F] for z, o in ((lo, -.4), (lo, 1.8), (hi, 1.1))], [[hu(a, z(a)) for a in F] for z in (lo, lo, hi)], HW, HC)
    return m

# ---- pants: champion's belt with arena-gate buckle, tiered iron tassets over crimson skirt, dark trousers
HJ = [0, -3.5, 1.5, -2.5, 2.0, -4.0, 1.0, -2.5]
def skring(m, A, rows, isl, islb, w=w_skirt, back=None):
    n = len(A) - 1; q = n//4; f = lambda z, i: z(i % n) if callable(z) else z
    for i0, i1, sd in ((q, 3*q, 0), (0, q, 1), (3*q, n, 1)):
        I = range(i0, i1 + 1); U = lambda i: .5 + A[i]/180 if not sd else .5 + (math.copysign(180, A[i]) - A[i])/180
        m.grid([[sk(A[i], f(z, i), o) for i in I] for z, o, v in rows], [[uv(islb if sd else isl, U(i), v) for i in I] for z, o, v in rows], w, lambda p: (0, 0, p[2]), "+r", back=back)

def tasset_chevron(m, a_center, half_w, top, bot, off, fl):
    """3-tiered pointed V-chevron iron armor panel (front center & back center)."""
    A = [a_center - half_w, a_center, a_center + half_w]
    zs = [top, lerp(top, bot, .36), lerp(top, bot, .70), bot]
    pts, uvs = [], []
    for r, z in enumerate(zs):
        t = r/3; v_drop = 4.2*sst(0, 1, t)
        pts.append([sk(a, z - (v_drop if j == 1 else 0), off + fl*t + (.7 if j == 1 else 0)) for j, a in enumerate(A)])
        uvs.append([uv("tassetC", j/2, t) for j in range(3)])
    m.grid(pts, uvs, w_skirt, lambda p: (0, 0, p[2]), back=B.DARK)

def tasset_side(m, a0, a1, top, bot, off, fl):
    """3-tiered rectangular iron armor side panel."""
    A = [a0, (a0 + a1)/2, a1]; zs = [top, lerp(top, bot, .35), lerp(top, bot, .70), bot]
    pts = [[sk(a, z, off + fl*(r/3)) for a in A] for r, z in enumerate(zs)]
    uvs = [[uv("tassetS", j/2, r/3) for j in range(3)] for r in range(4)]
    m.grid(pts, uvs, w_skirt, lambda p: (0, 0, p[2]), back=B.DARK)

def arena_buckle(m):
    """Large sculpted bronze arena-gate champion's belt buckle at front center."""
    c_y = sk(0, 106.5)[1] - 3.0; W = lambda p: {"pelvis": 1.0}
    # Arched buckle contour (flat bottom, curved Colosseum-arch top)
    O = [(-8.6, -5.8), (8.6, -5.8), (8.6, 2.2), (6.0, 5.4), (0.0, 7.2), (-6.0, 5.4), (-8.6, 2.2), (-8.6, -5.8)]
    def bp(x, z, d): return (x, c_y - d + .035*x*x, 106.5 + z)
    U = lambda x, z: uv("buckle", .5 + x/18.0, .5 - z/14.5)
    m.grid([[bp(x, z, -1.2) for x, z in O], [bp(x, z, 1.5) for x, z in O], [bp(0, 0, 1.9) for _ in O]], [[U(x, z) for x, z in O]]*2 + [[U(0, 0)]*len(O)], W, (0, 0, 106.5), flat=True)

def trouser(m, zs, n):
    D = np.linspace(-180, 180, n + 1)
    o = lambda z, i: (ip([(38, 0), (47, .4), (53, 1.1), (60, .6), (69, 1.4), (82, .9), (96, 0)], z) + (.5 if (i % n + int(z)) % 2 and 50 < z < 80 else 0)) if n > 4 else 0
    m.grid([[leg_pt(d, z, o(z, i)) for i, d in enumerate(D)] for z in zs], [[uv("leg", .5 + d/360, (98 - z)/62) for d in D] for z in zs], w_leg, lambda p: leg_c(p[2]))

def pants(lod):
    m = Mesh(); far = lod == 2; vw = lambda z: (118 - z)/21
    if far:
        A = np.linspace(-180, 180, 9)
        skring(m, A, [(115, 1.4, vw(115)), (99, 2.6, vw(99))], "waist", "waistb")
        skring(m, A, [(99, 2.4, 0), (67, 3.6, 1)], "tassetS", "tassetS")
        skring(m, A, [(74, 1.4, .4), (lambda i: 56 + 3*(i % 2), 1.0, 1)], "cloth", "cloth")
        for m.s in (1, -1): trouser(m, [80, 38], 4)
        m.s = 1; return m
    A = np.linspace(-180, 180, 29); E = np.linspace(-180, 180, 25)
    point = lambda a: 10*max(0, 1 - abs(a)/30) + 6*max(0, 1 - (180 - abs(a))/34)
    # Wide champion's belt
    skring(m, E, [(113.8, -1.4, .16), (115.8, 2.0, vw(115.8)), (113.8, 2.8, vw(113.8)), (109.8, 2.0, vw(109.8))], "waist", "waistb")
    skring(m, E, [(110.4, 1.4, vw(110.4)), (110.2, 3.0, vw(110.2)), (99.6, 3.4, vw(99.6)), (99.2, .8, vw(99.2))], "waist", "waistb")
    # Crimson cloth under-skirt
    skring(m, A, [(100, 0, 0), (79, .4, .48), (lambda i: 63 + HJ[i % 8] - point(A[i % 28]), 1.6, 1)], "cloth", "cloth", back=lambda u, v: uv("clothin", u, v))
    # Tiered black iron tasset armor panels (front center, back center, and 4 side panels)
    tasset_chevron(m, 0, 24, 100.5, 65.0, 2.6, 2.8)
    tasset_chevron(m, 180, 26, 100.5, 67.5, 2.4, 2.6)
    for s in (1, -1):
        tasset_side(m, s*26, s*76, 100.5, 69.5, 2.2, 2.4)
        tasset_side(m, s*82, s*148, 100.5, 70.5, 2.1, 2.3)
    arena_buckle(m)
    for m.s in (1, -1): trouser(m, [96, 82, 74, 67, 62, 57, 52, 47, 38], 12)
    m.s = 1; return m

# ---- gloves: asymmetric forearms! Left (+X): angled iron vambrace with orange X; Right (-X): leather bracer with bronze chains
def wrist_isl(m, far, isl):
    D = np.linspace(-180, 180, 5 if far else 13); hand = set()
    def end(d, c, a, b):
        t, o, q = frame(60); v = o*math.cos(math.radians(d)) + q*math.sin(math.radians(d))
        x, y = v.dot(B.DD), v.dot(B.PS); h = math.hypot(x, y)
        p = tuple(float(k) for k in c + B.DD*a*x/h + B.PS*b*y/h); hand.add(tuple(round(k, 3) for k in p)); return p
    rows = [[arm_pt(36, d, .8) for d in D]] if far else [[arm_pt(s, d) for d in D] for s in (55.5, 60)] + [[end(d, B.G - B.FP*3.4 + B.DD*.3, 5.6, 4.4) for d in D]]
    rows.append([end(d, B.G - B.FP*1.0, 5.2, 4.1) for d in D]); vs = (.16, 1) if far else (.79, .94, .98, 1)
    m.grid(rows, [[uv(isl, .5 + d/360, v) for d in D] for v in vs], lambda p: {"hand_l": 1.0} if tuple(round(float(k), 3) for k in p) in hand else w_arm(p), lambda p: min((path(arm_s(p)), B.G - B.FP*2), key=lambda c: np.linalg.norm(np.array(c) - np.array(p))))

def gloves(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 13)
    for side, isl in ((1, "foreL"), (-1, "foreR")):
        m.s = side
        wrist_isl(m, far, isl)
        if not far:
            B.arm(m, [31, 38.5], 12, isl, 31, 62, lambda s: .15)
            if side == 1:
                # Left (+X): sleek angled iron vambrace with outer elbow peak
                O = [(37.4, .2), (35.2, 2.7), (38.4, 2.2), (47, 1.6), (55.8, 1.2), (57.6, 2.0), (57.7, -.8)]
                js = lambda s, d: s - 4.2*math.exp(-(d/48)**2)*(s < 38)
                m.grid([[arm_pt(js(s, d), d, o + .6*(abs(d) < 1)) for d in D] for s, o in O], [[uv(isl, .5 + d/360, (js(s, d) - 31)/31) for d in D] for s, o in O], w_arm, lambda p: path(arm_s(p)))
            else:
                # Right (-X): leather bracer with raised bronze chain bands wrapping around the forearm
                O = [(37.0, .2), (36.2, 1.9), (40.5, 2.4), (44.0, 1.6), (48.0, 2.4), (51.5, 1.5), (55.2, 2.2), (57.6, 1.4), (57.7, -.8)]
                m.grid([[arm_pt(s, d, o) for d in D] for s, o in O], [[uv(isl, .5 + d/360, (s - 31)/31) for d in D] for s, o in O], w_arm, lambda p: path(arm_s(p)))
        B.fist(m, far)
    m.s = 1; return m

# ---- boots: tall fluted black iron Roman greaves with thick bronze top collar & dark armored boots
def boots(lod):
    m = Mesh(); far = lod == 2; D = np.linspace(-180, 180, 5 if far else 15); U = lambda d, z: uv("shin", .5 + d/360, (51 - z)/39)
    for m.s in (1, -1):
        if far:
            rows = [(49, 2.6), (38, 2.4), (15, 1.6), (3, -1.0)]       # the last ring stands inside the foot
            m.grid([[leg_pt(d, z, o) for d in D] for z, o in rows], [[U(d, z) for d in D] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        else:
            # Thick bronze collar rim at z=46..50.5, fluted black iron shin z=14..46
            rows = [
                (47.5, .1),   # inner top lip
                (50.5, 3.0),  # bronze collar top
                (46.2, 3.1),  # bronze collar bottom
                (45.2, 2.2),  # step into fluted iron
                (37.0, 2.2),
                (28.0, 1.9),
                (19.0, 1.7),
                (14.6, 2.4),  # ankle cuff
                (13.7, 1.0),  # under the cuff the shin goes on as an ankle ...
                (11.2, .5),
                (8.6, .2),
                (6.0, -.2),   # ... and ends inside the foot
            ]
            V = lambda z: z if z > 14 else lerp(12.6, 14.4, (z - 6)/7.7)       # ankle: plain iron of the cuff strip
            # Subtle vertical flutes on the front/side shin section
            flute = lambda d, z: (.45*math.cos(math.radians(d*6)) if 16 < z < 45.5 and abs(d) < 105 else 0)
            m.grid([[leg_pt(d, z + (1.2*math.exp(-(d/45)**2) if z > 46 else 0), o + flute(d, z)) for d in D] for z, o in rows], [[U(d, V(z)) for d in D] for z, o in rows], w_leg, lambda p: leg_c(p[2]))
        F = [FOOT[i] for i in (1, 3, 8)] if far else FOOT; Q = [-90, 0, 90] if far else [-90.2, -90.1, -90, -58, -24, 24, 58, 90, 90.1, 90.2]
        def fp(f, q):
            y, x, w, h = f; a = abs(q); s = 1 if q > 0 else -1
            if far: return (x + s*w*(q != 0)*1.1, y*1.08, 0 if q else h)
            if a > 90: return (x + s*(w + 1.0), y*1.05, 2.5 if a < 90.15 else 0)
            r = math.radians(a); return (x + s*w*math.sin(r)**.9, y, 2.5 + (h - 2.5)*(1 if a < 30 else max(0, math.cos(r))**.7))
        fw = lambda p: {"foot_l": 1 - sst(-6, -11.5, p[1])*.9, "ball_l": sst(-6, -11.5, p[1])*.9}
        fv = lambda q: 1 if abs(q) > 90.15 else .88 if abs(q) > 90 else abs(q)/90*(.82 if not far else 1)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[uv("foot", (14.7 - y)/36, fv(q)) for q in Q] for y, *_ in F]
        if not far:
            rows = [[(18.6, 14.7, 0 if abs(q) > 90.15 else 2.5) for q in Q]] + rows + [[(20.6, -21.6, 0 if abs(q) > 90.15 else 2.5) for q in Q]]
            uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, fw, lambda p: (19, p[1]*.8, 1.5))
    m.s = 1; return m

PIECES = {
    "helm_g3": (helm, 400, 50),
    "armor_g3": (armor, 2000, 115),
    "pants_g3": (pants, 1700, 65),
    "gloves_g3": (gloves, 950, 45),
    "boots_g3": (boots, 1000, 65),
}
