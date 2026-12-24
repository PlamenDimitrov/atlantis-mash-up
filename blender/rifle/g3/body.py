"""Leather clothes (grade 0) of the Rifle hero: linen shirt with rolled sleeves, stitched leather vest, bullet belt, belt with pouches,
trousers, laced boots, fingerless gloves. Left side (+X) is built, the right side mirrored with Mesh.s = -1. Fits rifle_male_*_g0_hq.fbx."""
import math
import numpy as np
from kit import *
ISL = dict(tfront=(8, 8, 440, 440), tback=(464, 8, 200, 440), leg=(680, 8, 200, 330), pelvis=(896, 8, 120, 130), sleeve=(896, 154, 120, 150), collar=(896, 320, 120, 44), boot=(680, 354, 160, 250), foot=(856, 380, 160, 110), cuff=(856, 506, 160, 98),
           fore=(8, 464, 180, 190), fist=(204, 464, 200, 130), palm=(420, 464, 110, 90), finger=(546, 464, 110, 60), strap=(204, 610, 440, 48), bullet=(546, 540, 50, 54), belt=(204, 674, 440, 44), splate=(8, 670, 170, 120), buckle=(660, 620, 110, 100),
           pouch=(204, 734, 130, 130), roll=(350, 734, 130, 90), rollend=(496, 734, 80, 80), flask=(592, 734, 100, 150), dark=(712, 736, 40, 40), tail=(8, 806, 180, 150))
Mesh.ISL = ISL
# ---- torso: z, half width, front y, back y
TOR = [(80, 15.0, -9.3, 10), (88, 16.4, -10.4, 10.6), (93, 16.0, -10.8, 10.6), (98, 15.4, -10.9, 10.2), (104, 15.6, -11.2, 10.0), (110, 16.6, -11.8, 10.6), (116, 17.9, -12.3, 11.4), (122, 18.6, -12.2, 11.8), (127, 18.3, -11.2, 11.6),
       (131, 17.0, -9.7, 10.8), (134.5, 14.4, -7.9, 9.8), (137.5, 10.4, -6.2, 8.8), (140, 7.0, -4.6, 7.9), (142, 6.0, -4.3, 7.5), (145, 5.8, -4.4, 7.2)]
def torso(a, z, off=0):
    w, f, b = (smooth(TOR, z, c) for c in (1, 2, 3)); q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; x = (w + off)*sp(s, .88); y = yc - ((yc - f) if c > 0 else (b - yc))*sp(c, .85) - off*c
    if c > 0: y -= .9*c**.4*sum(math.exp(-((x - k*7.5)/5.5)**2 - ((z - 121)/5)**2) for k in (-1, 1))
    return (x, y, z)
SP = [("pelvis", 92), ("spine_01", 96), ("spine_02", 101), ("spine_03", 108), ("spine_04", 117), ("spine_05", 127), ("spine_05", 135.5), ("neck_01", 139), ("neck_02", 143)]
def w_tor(p):
    z = p[2]
    if z <= SP[0][1]: return {"pelvis": 1.0}
    for (a, za), (b, zb) in zip(SP, SP[1:]):
        if z <= zb: t = (z - za)/(zb - za); return {a: 1.0} if a == b else {a: 1 - t, b: t}
    return {"neck_02": 1.0}
ZT, ZB = 145, 92
def tuv(m, a, z): return m.U("tfront", .5 + a/180, (ZT - z)/(ZT - ZB))
def shell(m, zs, off, FA, BA):
    for A, f in ((FA, lambda a, z: tuv(m, a, z)), (BA, lambda a, z: m.U("tback", (180 - a)/90, (ZT - z)/(ZT - ZB))), ([360 - a for a in BA], lambda a, z: m.U("tback", (a - 180)/90, (ZT - z)/(ZT - ZB)))):
        m.grid([[torso(a, z, off) for a in A] for z in zs], [[f(a, z) for a in A] for z in zs], w_tor, lambda p: (0, 0, p[2]), "+t")
# ---- arm: along the bones; angle 0 is the outer side, +90 the front
CL, SH, EL, WR = np.array([11, .8, 131.4]), np.array([22.0, 0, 131.0]), np.array([35.4, -.5, 112.0]), np.array([43.9, -12.2, 101.1]); L0, L1, L2 = np.linalg.norm(SH - CL), np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
def path(s):
    f = lambda q: SH + (SH - CL)*q/L0 if q < 0 else SH + (EL - SH)*q/L1 if q < L1 else EL + (WR - EL)*(q - L1)/L2
    return sum(f(s + d) for d in (-3, -1.5, 0, 1.5, 3))/5
ARM = [(-9, 5.0), (-3, 6.0), (2, 6.4), (7, 6.2), (13, 5.4), (18, 4.6), (23, 4.3), (27, 4.6), (31, 4.5), (36, 3.8), (41.4, 3.2)]
def frame(s): t = nrm(path(s + .8) - path(s - .8)); o = np.array([.9, 0, .45]); o = nrm(o - t*o.dot(t)); b = np.cross(t, o); return t, o, b if b[1] < 0 else -b
def arm_pt(s, deg, off=0): t, o, b = frame(s); q = math.radians(deg); r = smooth(ARM, s) + off; return tuple(path(s) + o*r*math.cos(q) + b*r*math.sin(q))
_q = np.linspace(-9, 43, 105); _P = np.array([path(x) for x in _q])
def arm_s(p): return _q[np.argmin(np.linalg.norm(_P - np.array(p), axis=1))]
def w_arm(p):
    s = arm_s(p)
    if s < 6: t = sst(-6, 5, s); return {"clavicle_l": 1 - t, "upperarm_l": t}
    if s < 34: t = sst(L1 - 4, L1 + 4, s); return {"upperarm_l": 1 - t, "lowerarm_l": t}
    t = sst(39, 43, s); return {"lowerarm_l": 1 - t, "hand_l": t}
def arm(m, rows, n, isl, s0, s1, grp):      # rows: (s, offset)
    D = np.linspace(-180, 180, n + 1); m.grid([[arm_pt(s, d, o) for d in D] for s, o in rows], [[m.U(isl, .5 + d/360, (s - s0)/(s1 - s0)) for d in D] for s, o in rows], w_arm, lambda p: path(arm_s(p)), grp)
def splate(m, far):       # the vest's shoulder: a stitched leather flap over the sleeve
    U = [-1, 0, 1] if far else np.linspace(-1, 1, 7); V = [0, .5, 1] if far else [0, .35, .7, 1]; pts = []
    for v in V: pts.append([arm_pt(lerp(-8.5, 3.4 - 1.8*u*u, v), u*lerp(80, 84, v), lerp(1.3, 1.1, v) + .5*sst(.6, 1, v) + 1.6*far) for u in U])
    m.grid(pts, [[m.U("splate", .5 + u/2, v) for u in U] for v in V], lambda p: {"clavicle_l": .75, "upperarm_l": .25}, (15, 1, 120), back=None if far else lambda u, v: m.U("dark", u, v))
# ---- bullet belt: from his left shoulder to his right hip and round the back
def strap_pt(a, d, off):
    z = 118.0
    for _ in range(30): x = torso(a, z)[0]; z = .5*z + .5*(116.6 + 1.12*x + d*1.45 + (3 if math.cos(math.radians(a)) < 0 else 0)*abs(math.cos(math.radians(a))))
    return torso(a, z, off)
def strap(m):
    A = [-180, -160, -140, -120, -104] + list(range(-90, 91, 10)) + [104, 120, 140, 160, 180]; m.grid([[strap_pt(a, d, o) for a in A] for d, o in ((2.3, -.3), (2.2, .75), (-2.2, .75), (-2.3, -.3))], [[m.U("strap", (a + 180)/360, v) for a in A] for v in (0, .06, .94, 1)], w_tor, lambda p: (0, 0, p[2]))
    for a in (-34, -20, -7, 6, 19):         # cartridges in loops, lying on the strap
        P = lambda da, d: np.array(strap_pt(a + da, d, .7)); c = P(0, 0); t = nrm(P(3, 0) - P(-3, 0)); u = P(0, 1.8) - P(0, -1.8); u = nrm(u - t*u.dot(t)); u = u if u[2] > 0 else -u; o = np.cross(t, u); o = o if o[1] < 0 else -o
        pr = [(-2.8, .1), (-2.7, 1.2), (1.6, 1.35), (3.3, .1)]; Q = [-90, -30, 30, 90]; m.grid([[tuple(c + u*h + t*r*1.15*math.sin(math.radians(q)) + o*(r*1.2*math.cos(math.radians(q)) - .5)) for q in Q] for h, r in pr], [[m.U("bullet", .5 + q/180, (3.3 - h)/6.1) for q in Q] for h, r in pr], w_tor, tuple(c - o*2))
def collar(m):
    A = np.linspace(20, 340, 11); R = [(139.2, 7.6, 6.9), (142.0, 7.0, 6.6), (143.6, 7.7, 7.2)]; h = lambda a, z: z - 1.6*max(0, math.cos(math.radians(a)))
    m.grid([[(w*math.sin(math.radians(a)), 1.9 - d*math.cos(math.radians(a)), h(a, z)) for a in A] for z, w, d in R[::-1]], [[m.U("collar", (180 - abs(180 - a))/180, v) for a in A] for v in (0, .5, 1)], lambda p: {"neck_01": .5, "spine_05": .5}, (0, 1.9, 141), back=lambda u, v: m.U("collar", .9, v))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: shell(m, [90.5, 108, 122, 134.5, 143], .4, [-90, -30, 30, 90], [90, 180])
    else: shell(m, [93, 97, 102, 107, 112, 117, 121, 125, 128.5, 131.5, 134.5, 137, 139, 141, 145], .4, [-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], [90, 112, 134, 157, 180]); strap(m); collar(m)
    for m.s in (1, -1):
        if far: arm(m, [(-4, 0), (10, .3), (19, .4), (29, -.3)], 4, "sleeve", -9, 28, "arm")
        else: arm(m, [(-8, 0), (-3, .2), (2, .3), (7, .3), (11, .4), (14.5, .7), (15, 1.35), (16.6, 1.6), (18.2, 1.3), (18.4, .1), (21, 0), (23.2, 0), (25.5, 0), (28, 0)], 10, "sleeve", -9, 28, "arm")
        splate(m, far)
    m.s = 1; return m
# ---- legs: z, centre x, centre y, radius
LEG = [(3, 16, 3.4, 4.4), (8, 15.9, 3.2, 4.4), (14, 15.6, 2.9, 4.5), (22, 15.2, 2.2, 5.0), (30, 14.9, 1.4, 5.7), (38, 14.6, .6, 6.0), (46, 14.3, -.1, 5.8), (54, 13.9, -.1, 6.3), (62, 13.4, 0, 6.9), (70, 12.7, 0, 7.5), (78, 11.7, .1, 8.0), (86, 10.0, .2, 8.4), (92, 8.6, .2, 8.2)]
def leg_c(z): return (smooth(LEG, z, 1), smooth(LEG, z, 2), z)
def leg_pt(deg, z, off=0): r = smooth(LEG, z, 3) + off; q = math.radians(deg); c = leg_c(z); return (c[0] + r*math.sin(q), c[1] - r*math.cos(q)*1.04, z)
def w_leg(p):
    z = p[2]
    if z > 80: t = sst(93, 81, z); return {"pelvis": 1 - t, "thigh_l": t}
    if z > 38: t = sst(51.5, 40.5, z); return {"thigh_l": 1 - t, "calf_l": t}
    t = sst(12.5, 6.5, z); return {"calf_l": 1 - t, "foot_l": t}
def w_pel(p): return w_tor(p) if p[2] > 93 else {"pelvis": 1.0}
def tail(m, a0, a1, zl, zr, far, isl="tail"):     # a shirt tail under the belt, zl/zr: lower corners
    U = np.linspace(0, 1, 2 if far else 5); V = [0, 1] if far else [0, .5, 1]; pts = []
    for v in V: pts.append([torso(lerp(a0, a1, u), lerp(94, lerp(zl, zr, u) + (0 if far else (1.2 if i % 2 else 0)), v), .6 + 2.6*v) for i, u in enumerate(U)])
    k = lambda p: .55*sst(92, 80, p[2]); m.grid(pts, [[m.U(isl, u, v) for u in U] for v in V], lambda p: {"pelvis": 1 - k(p), "thigh_l" if p[0] > 0 else "thigh_r": k(p)}, lambda p: (0, 0, p[2]), back=lambda u, v: m.U(isl, u*.4, .1))
def on_belt(a, z, off):       # a place on the belt: centre, right, out
    c = np.array(torso(a, z, off)); e = np.array(torso(a + 4, z, off)); t = nrm(e - c); return c, t, np.array([t[1], -t[0], 0])
def pants(lod):
    m = Mesh(); far = lod == 2; A = [-180, -90, -30, 30, 90, 180] if far else np.linspace(-180, 180, 17); zs = [97, 82] if far else [100, 97, 93, 88, 83]
    m.grid([[torso(a, z, -.2 if far else 0) for a in A] for z in zs] + ([] if far else [[(0, .5, 79)]*len(A)]), [[m.U("pelvis", abs(a)/180, (100 - z)/21) for a in A] for z in zs] + ([] if far else [[m.U("pelvis", abs(a)/180, 1) for a in A]]), w_pel, lambda p: (0, .5, 92), "+p")
    for m.s in (1, -1): D = np.linspace(-180, 180, 5 if far else 13); Z = [94, 86, 66, 42] if far else [92, 87, 82, 76, 69, 62, 55, 50, 46, 42]; m.grid([[leg_pt(d, z, -4 if z == 94 else 0) for d in D] for z in Z], [[m.U("leg", .5 + d/360, (92 - z)/50) for d in D] for z in Z], w_leg, lambda p: leg_c(p[2]), "leg")
    m.s = 1
    if far: tail(m, -45, -2, 82, 84, True); return m
    A = np.linspace(-180, 180, 21); m.grid([[torso(a, z, o) for a in A] for z, o in ((99.0, .3), (98.9, 1.5), (94.2, 1.6), (94.1, .3))], [[m.U("belt", abs(a)/180, v) for a in A] for v in (0, .05, .95, 1)], w_pel, lambda p: (0, 0, p[2]))
    tail(m, -52, -3, 86, 80.5, False); tail(m, 3, 52, 81.5, 86, False); tail(m, 140, 220, 84, 84, False); P = {"pelvis": 1.0}; wf = lambda p: P
    m.box((0, torso(0, 96.5, 1.2)[1], 96.5), (3.7, 0, 0), (0, -1.0, 0), (0, 0, 3.1), "buckle", wf)
    for a, z, w, h, d in ((38, 93.6, 3.5, 4.2, 2.9), (-112, 93.8, 3.2, 3.8, 2.6)): c, t, o = on_belt(a, z, 1.2); m.box(c, t*w, o*d, (0, 0, h), "pouch", wf, .9)
    def roll(a, z, L, r):       # rolled bandage or blanket hanging on the belt
        c, t, o = on_belt(a, z, 1.2); c = c + o*r*.8; Q = [math.radians(45*i) for i in range(9)]; ring = lambda k, x: [tuple(c + t*x + np.array([0, 0, 1])*r*k*math.cos(q) + o*r*k*math.sin(q)) for q in Q]
        m.grid([ring(1, -L), ring(1, L)], [[m.U("roll", i/8, v) for i in range(9)] for v in (0, 1)], wf, tuple(c))
        for s in (-1, 1): m.grid([ring(1, s*L), ring(0, s*(L + .2))], [[m.U("rollend", .5 + k*math.cos(q), .5 + k*math.sin(q)) for q in Q] for k in (.5, 0)], wf, tuple(c))
    roll(-52, 93.4, 3.9, 2.7); roll(122, 94.4, 3.6, 2.5)
    c, t, o = on_belt(80, 92, 1.0); c = c + o*2.2; F = [(98.6, .1), (98.5, 1.0), (96.6, 1.0), (96.4, 1.3), (94.6, 2.5), (90.0, 2.6), (88.2, 1.9), (88.1, .1)]
    m.grid([[tuple(c + t*r*math.cos(q) + o*r*math.sin(q) + np.array([0, 0, z - 92])) for q in (math.radians(60*i) for i in range(7))] for z, r in F], [[m.U("flask", i/6, (98.6 - z)/10.5) for i in range(7)] for z, r in F], wf, lambda p: (c[0], c[1], min(max(p[2], 89), 97)))
    return m
# ---- gloves with hands: both fists are closed round a grip (his weapon grip, mirrored for the left hand)
G = np.array([46.5, -15.5, 94.6]); DD = nrm((-.67, -.59, .44)); FP = np.array([.61, -.78, -.12]); FP = nrm(FP - DD*FP.dot(DD)); PS = np.cross(DD, FP); PS = PS if PS[0] < 0 else -PS       # thumb side, forward, palm side
HAND = lambda p: {"hand_l": 1.0}; FF = nrm(WR - EL)
def far_hand(m):       # LOD2: a box round the grip and a sleeve of four sides that ends inside it
    Q = [(-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]; P = lambda h: [tuple(G + DD*h + PS*3.4*a + FP*4.0*b) for a, b in Q]; V = [0, .25, .5, .75, 1]; m.grid([P(-4.5), P(4.5)], [[m.U("fist", v, w) for v in V] for w in (.03, .97)], HAND, tuple(G))
    for h in (-4.5, 4.5): p = P(h); m.grid([[p[0], p[1]], [p[3], p[2]]], [[m.U("fist", .05, .4), m.U("fist", .2, .4)], [m.U("fist", .05, .6), m.U("fist", .2, .6)]], HAND, tuple(G))
    D = [-180, -90, 0, 90, 180]; k = (G - WR)*.85; m.grid([[arm_pt(24.6, d, .6) for d in D], [tuple(np.array(arm_pt(41.4, d, .3)) + k) for d in D]], [[m.U("fore", .5 + d/360, v) for d in D] for v in (0, 1)], lambda p: w_arm(p) if p[2] > 104 else HAND(p), lambda p: (path(27) if p[2] > 104 else WR + k))
def fist(m, far):
    A = np.linspace(0, 360, 5 if far else 11); H = [-4.4, 4.4] if far else [-4.7, -4.0, -2.4, -2.1, .0, .3, 2.2, 2.5, 4.0, 4.7]; pts, uvs = [], []
    for h in H:
        k = .82 if abs(h) > 4.5 and not far else .94 if h in (-2.1, .3, 2.5) else 1; t = (h + 4.7)/9.4; k *= lerp(.9, 1.02, t); pts.append([tuple(G + DD*h + (-PS*3.7*sp(math.cos(math.radians(a)), .85) + FP*4.4*sp(math.sin(math.radians(a)), .85))*k) for a in A]); uvs.append([m.U("fist", a/360, (h + 4.8)/9.6) for a in A])
    pts = [[tuple(G + DD*H[0])]*len(A)] + pts + [[tuple(G + DD*H[-1])]*len(A)]; uvs = [uvs[0]] + uvs + [uvs[-1]]; m.grid(pts, uvs, HAND, tuple(G))
    if far: return
    m.loft([WR - FF*1.5, WR + FF*1.8, G - FP*1.6 - PS*.7], [(3.2, 3.1), (3.7, 2.7), (4.3, 2.7)], 8, "palm", HAND, up=DD, cap=(0, 0))
    m.loft([G + DD*3.0 - FP*3.0 + PS*.8, G + DD*4.6 - FP*.6 + PS*3.0, G + DD*3.7 + FP*2.4 + PS*3.9, G + DD*3.3 + FP*4.0 + PS*3.6], [(1.5, 1.5), (1.45, 1.4), (1.15, 1.1), (.55, .55)], 6, "finger", HAND, up=DD, cap=(0, 1))
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: far_hand(m); continue
        arm(m, [(24.8, .6), (46, .5)] if far else [(24.8, .08), (27, .1), (29.5, .1), (32.4, .1), (32.5, .55), (35.5, .5), (38.4, .5), (41.3, .65), (41.5, -1.6)], 3 if far else 10, "fore", 24.8, 41.4, "f"); fist(m, far)
    m.s = 1; return m
# ---- boots: y, centre x, half width, height
FOOT = [(11.0, 16, 2.8, 6), (9.0, 16, 4.4, 10), (4.5, 16.1, 5.0, 13), (0, 16.4, 5.0, 11.4), (-4.5, 16.8, 5.3, 8.8), (-9, 17.2, 5.6, 7.4), (-12.8, 17.5, 5.3, 6.4), (-15.4, 17.7, 4.0, 5.0), (-16.6, 17.8, 2.2, 3.4)]
def cuff_low(d): return 38.6 - 2.6*max(0, 1 - abs(abs(d) - 28)/22) + (2.4*max(0, 1 - abs(d)/12))
def boots(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [(47, -.3), (44, 1.6), (7, .8)] if far else [(45.5, .5), (38, .7), (31, .7), (24, .7), (17, .7), (13.5, .6), (9.5, 0), (6.5, -.5)]
        m.grid([[leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (47 - z)/40) for d in D] for z, o in Z], w_leg, lambda p: leg_c(p[2]), "b")
        if not far:
            C2 = [-180, -150, -120, -90, -60, -30, -10, 0, 10, 30, 60, 90, 120, 150, 180]; fl = [(46.2, -.2, 0), (48.0, 1.3, .06), (47.6, 1.9, .16), (44, 2.0, .5), (0, 2.6, 1), (0, .6, 1)]
            m.grid([[leg_pt(d, z or cuff_low(d), o) for d in C2] for z, o, v in fl], [[m.U("cuff", .5 + d/360, v) for d in C2] for z, o, v in fl], w_leg, lambda p: leg_c(min(p[2], 45.5) if p[2] > 40 else 41))
        F = [FOOT[i] for i in (0, 2, 8)] if far else FOOT; Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1
            if q in (91, 269): return (x + s*(w + .5), y*1.03, 0)
            return (x + s*w*math.sin(r), y, 1.9 + (h - 1.9)*max(0, math.cos(r))**.7 if not far else h*max(0, math.cos(r))**.7)
        w = lambda p: {"foot_l": 1 - sst(-5.5, -11, p[1])*.9, "ball_l": sst(-5.5, -11, p[1])*.9}; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.82); c0 = lambda f: [(f[1], f[0], 1.2)]*len(Q)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[m.U("foot", (11 - f[0])/27.6, fv(q)) for q in Q] for f in F]
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (16.6, p[1]*.8, 2.5))
    m.s = 1; return m
PIECES = {"armor_g0": armor, "pants_g0": pants, "gloves_g0": gloves, "boots_g0": boots}; LIMIT = {"armor_g0": (2000, 115), "pants_g0": (1700, 65), "gloves_g0": (950, 45), "boots_g0": (1000, 65)}
