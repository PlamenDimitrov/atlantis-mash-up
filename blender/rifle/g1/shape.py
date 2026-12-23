"""Grade 1 Water set of the Rifle hero: head with helmet, crest and goggles in one model, cuirass with cartridge strap and water tank,
split skirt with belt, bracers and gloves, greaves and boots. Body, seams and hands come from body.py (copy of g0/shape.py), the face from headshape.py."""
import math
import numpy as np
import body as B, headshape as H
from kit import *
SIZE = dict(face=(480, 226), hair=(150, 70), nose=(120, 110), beard=(330, 266), beardback=(70, 50), moust=(170, 78), brow=(110, 36), braid=(60, 150), neck=(190, 60), helm=(330, 300), crest=(200, 44), rim=(110, 44), glass=(100, 100),
            tfront=(420, 420), tback=(180, 330), sleeve=(130, 160), collar=(110, 36), paul=(260, 210), lame=(170, 84), strap=(420, 44), cart=(70, 130), tank=(340, 246), tanktop=(120, 56), valve=(60, 40),
            leg=(180, 260), pelvis=(60, 60), belt=(420, 42), buckle=(96, 82), pouch=(116, 116), flask=(90, 136), tabard=(130, 240), skirt=(300, 200), skback=(260, 200),
            fore=(150, 160), fist=(180, 116), palm=(90, 70), finger=(90, 50), bracer=(130, 180), boot=(170, 250), foot=(190, 120), greave=(170, 260), dark=(30, 30))
def pack(size, G=17):       # skyline packing, largest scale that fits 1024
    k = 1.0
    while True:
        R = sorted(((n, round(w*k), round(h*k)) for n, (w, h) in size.items()), key=lambda r: (-r[2], -r[1], r[0])); sky = np.full(1024, 8); out = {}
        for n, w, h in R:
            tops = [(sky[x:x + w + G].max(), x) for x in range(8, 1016 - w + 1, 3)]; y, x = min(tops)
            if y + h > 1016: break
            out[n] = (int(x), int(y), w, h); sky[x:x + w + G] = y + h + G
        else: print("PACK scale %.3f" % k); return out
        k -= .01
ISL = Mesh.ISL = pack(SIZE); HEAD = lambda p: {"head": 1.0}
def plate(m, pt, isl, wf, ref, us, vs, hi, lo, far=False):       # a raised metal plate: smooth face and a hard edge going down to the body
    P = lambda u, v: pt(u, v, hi(u, v)); m.grid([[P(u, v) for u in us] for v in vs], [[m.U(isl, .5 + u/2, v) for u in us] for v in vs], wf, ref)
    if far: return
    loop = [(u, vs[0]) for u in us] + [(us[-1], v) for v in vs[1:]] + [(u, vs[-1]) for u in us[::-1][1:]] + [(us[0], v) for v in vs[::-1][1:]]
    q = [P(u, v) for u in us for v in vs]; c = np.mean(q, axis=0); r = np.array(ref(tuple(c)) if callable(ref) else ref); c = c + (r - c)*.35
    m.grid([[P(*q) for q in loop], [pt(u, v, lo) for u, v in loop]], [[m.U(isl, .5 + u*.5, v) for u, v in loop], [m.U(isl, .5 + u*.4875, .5 + (v - .5)*.975) for u, v in loop]], wf, tuple(c), flat=True)
# ---- helmet: z, half width, front, back
HS = [(149, 14.5, -12.9, 17.6), (153, 14.1, -12.9, 16.7), (158, 13.8, -12.6, 16.1), (165, 13.4, -11.9, 15.9), (169, 13.0, -11.3, 15.4), (172.5, 11.6, -9.9, 13.9), (175.2, 8.9, -7.3, 11.0), (177, 5.2, -3.6, 6.8), (177.8, .1, 1.2, 1.4)]
_h = [0]
for p, q in zip(HS[::-1], HS[::-1][1:]): _h.append(_h[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
HL = _h[-1]; hy = lambda z: float(np.interp(z, [r[0] for r in HS], _h[::-1]))       # cm down from the crown
def hpt(a, z): w, f, b = (smooth(HS, z, k) for k in (1, 2, 3)); return H.sec(a, w, f, b) + (z,)
def low(a): return ip([(0, 163.7), (9, 165.0), (41, 165.3), (57, 164.6), (63, 155), (67, 152), (80, 150.4), (98, 151), (122, 152), (150, 150), (180, 149.4)], abs(a))
def helm(m, far):
    h = [0, 57, 64, 115, 180] if far else [0, 9, 24, 41, 57, 63, 80, 98, 122, 150, 180]; A = [-a for a in h[:0:-1]] + h; u = lambda a: abs(a)/180
    rows = [lambda a: low(a), lambda a: 169] if far else [lambda a: low(a), lambda a: lerp(low(a), 167.4, .5)] + [lambda a, z=z: z for z in (167.4, 171, 174.3, 176.6)]
    m.grid([[hpt(a, f(a)) for a in A] for f in rows] + [[(0, 1.3, 177.8)]*len(A)], [[m.U("helm", u(a), hy(f(a))/HL) for a in A] for f in rows] + [[m.U("helm", u(a), 0) for a in A]], HEAD, lambda p: (0, 1, min(p[2], 168)))
    if not far: m.grid([[hpt(a, low(a)) for a in A], [H.head_pt(a, low(a) + (2.4 if abs(a) > 60 else .8), -1.0) for a in A]], [[m.U("helm", u(a), hy(low(a))/HL - .01) for a in A], [m.U("dark", .5, .5)]*len(A)], HEAD, lambda p: (0, 1, p[2] + 12), flat=True)
    lo = [(-8.4, 172.6), (-4, 175.6), (1.5, 176.9), (7, 175.8), (11.5, 172.8), (15.2, 168)]; hi = [(-10.8, 176.4), (-5, 180), (1.8, 181), (8.4, 179.6), (13.9, 175.8), (17.4, 169.4)]
    if far: lo, hi = [[r[i] for i in (0, 2, 5)] for r in (lo, hi)]
    n = len(lo); R = [lo, hi, hi, lo]; X = [1.1, .9, -.9, -1.1]
    if far: X = [1, 0, -1]; R = [lo, hi, lo]; m.grid([[(X[k], *R[k][i]) for i in range(n)] for k in range(3)], [[m.U("crest", i/(n-1), (1, .3, 1)[k]) for i in range(n)] for k in range(3)], HEAD, (0, 2, 168), flat=True)
    else:
        for k in range(3): v = [(1, .36), (.3, 0), (.36, 1)][k]; m.grid([[(X[k + j], *R[k + j][i]) for i in range(n)] for j in (0, 1)], [[m.U("crest", i/(n-1), v[j]) for i in range(n)] for j in (0, 1)], HEAD, (0, 2, 166), flat=True)
        for i, q in ((0, 6), (n - 1, -6)): m.grid([[(1.1, *lo[i]), (.9, *hi[i])], [(-1.1, *lo[i]), (-.9, *hi[i])]], [[m.U("crest", .02, .28), m.U("crest", .1, .28)], [m.U("crest", .02, .05), m.U("crest", .1, .05)]], HEAD, (0, lo[i][0] + q, 173), flat=True)
    for m.s in (1, -1):
        d = nrm((.15, -1, .12)); r = -nrm(np.cross((0, 0, 1), d)); k = np.cross(r, d); k = k if k[2] > 0 else -k; c = np.array([4.75, -10.2, 170.7]); N = 4 if far else 8; Q = [math.radians(360*i/N + 180/N) for i in range(N + 1)]
        P = lambda q, h: [tuple(c + d*h + r*q*math.cos(t) + k*q*math.sin(t)) for t in Q]; W = lambda v: [m.U("rim", i/N, v) for i in range(N + 1)]; g = lambda q: [m.U("glass", .5 + .5*q*math.cos(t), .5 - .5*q*math.sin(t)) for t in Q]
        if far: p = P(4.4, 1.8); t = g(1.1); m.grid([[p[0], p[1]], [p[3], p[2]]], [[t[0], t[1]], [t[3], t[2]]], HEAD, tuple(c - d*4)); continue
        m.grid([P(3.8, -2.8), P(4.0, 2.0)], [W(1), W(.42)], HEAD, tuple(c), flat=True); m.grid([P(4.0, 2.0), P(2.95, 2.35)], [W(.38), W(0)], HEAD, tuple(c - d*4), flat=True); m.grid([P(2.95, 2.35), P(0, 2.9)], [g(1), g(0)], HEAD, tuple(c - d*4))
    m.s = 1
def skin(m, far):       # only what the helmet leaves open: the face, and the hair below the neck guard
    A = [-76, -40, 0, 40, 76] if far else [-92, -74, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 74, 92]; Z = [167, 158, 149.5] if far else [166.8, 164.6, 162.8, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + H.arc(a)/H.SMAX/2, (H.Z0 - z)/(H.Z0 - H.Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
    A = [80, 180, 280] if far else [76, 100, 120, 140, 160, 180, 200, 220, 240, 260, 284]; Z = [153, 148] if far else [157, 149.2, 146.6]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z] + [[(0, 3, 146.2)]*len(A)], [[m.U("hair", abs(180 - a)/90, (167 - z)/21) for a in A] for z in Z] + [[m.U("hair", .5, 1)]*len(A)], HEAD, lambda p: (0, 1, max(p[2], 151)), "+h")
def head(lod):
    m = Mesh(); far = lod == 2; skin(m, far); H.nose(m, far); H.beard(m, far); helm(m, far)
    if not far: H.neck(m)
    for m.s in (1, -1):
        H.moustache(m, far)
        if not far:
            H.brow(m); H.braid(m); q = H.beard_pt(115, 147); P = [[H.head_pt(115, 151, .3), H.head_pt(115, 149, -.2), H.beard_pt(115, 147.8), q], [H.head_pt(128, 152, -.6), H.head_pt(128, 150, -.6), H.head_pt(128, 148.6, -.6), (q[0]*.8, 2 + (q[1] - 2)*.8, 151.0)]]       # closes the gap behind the beard
            m.grid(P, [[m.U("beardback", i/3, j*.3) for i in range(4)] for j in (0, 1)], HEAD, (6, -10, 149))
    m.s = 1; return m
# ---- armor
def lz(a): return 103.2 + 3.6*sst(4, 62, abs(a))
def cuirass(m):
    Z = [(93, .4), (97, .4), (101, .4), (None, .45), (None, 1.55), (112, 1.5), (117, 1.6), (121, 1.6), (125, 1.5), (128.5, 1.3), (131.5, 1.0), (134.5, .8), (137, .6), (139, .4), (141, .4), (145, .4)]
    for A, f in (([-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], lambda a, z: B.tuv(m, a, z)), ([90, 112, 134, 157, 180], lambda a, z: m.U("tback", (180 - a)/90, (B.ZT - z)/(B.ZT - B.ZB))), ([270, 248, 226, 203, 180], lambda a, z: m.U("tback", (a - 180)/90, (B.ZT - z)/(B.ZT - B.ZB)))):
        z_ = lambda a, z, o: z if z else lz(a if a < 180 else 360 - a) + (.15 if o > 1 else 0); m.grid([[B.torso(a, z_(a, z, o), o) for a in A] for z, o in Z], [[f(a, z_(a, z, o)) for a in A] for z, o in Z], B.w_tor, lambda p: (0, 0, p[2]), "+t")
def spt(a, d, off): z = B.strap_pt(a, d, 0)[2]; return B.torso(a, z, off + 1.2*sst(102.5, 106.5, z))
def strap(m):
    A = [-180, -150, -120, -100] + list(range(-84, 85, 14)) + [100, 120, 150, 180]; m.grid([[spt(a, d, o) for a in A] for d, o in ((2.3, -.3), (2.2, .7), (-2.2, .7), (-2.3, -.3))], [[m.U("strap", (a + 180)/360, v) for a in A] for v in (0, .06, .94, 1)], B.w_tor, lambda p: (0, 0, p[2]))
    for a in (-35, -19, -4, 11):         # glass cartridges with glowing water
        P = lambda da, d: np.array(spt(a + da, d, .7)); c = P(0, 0); t = nrm(P(3, 0) - P(-3, 0)); u = P(0, 1.8) - P(0, -1.8); u = nrm(u - t*u.dot(t)); u = u if u[2] > 0 else -u; o = np.cross(t, u); o = o if o[1] < 0 else -o
        Q = [-100, -50, 0, 50, 100]; m.grid([[tuple(c + u*h + t*r*math.sin(math.radians(q)) + o*(r*1.1*math.cos(math.radians(q)) + .35)) for q in Q] for h, r in ((-4.5, .1), (-4.4, 1.8), (4.4, 1.8), (4.5, .1))], [[m.U("cart", .5 + q/200, v) for q in Q] for v in (.99, .97, .03, .01)], B.w_tor, tuple(c - o*2))
def tank(m, far):
    w = lambda p: {"spine_04": .5, "spine_05": .5}; X = [(-10.5, 11.2), (-10.5, 17.6), (-8.4, 19.8), (8.4, 19.8), (10.5, 17.6), (10.5, 11.2)]; X = [X[0], (-10, 19.4), (10, 19.4), X[5]] if far else X
    S = [0] + list(np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(X, X[1:])])); z0, z1 = 103.6, 129.8; m.grid([[(x, y, z) for x, y in X] for z in (z1, z0)], [[m.U("tank", s/S[-1], v) for s in S] for v in (0, 1)], w, (0, 13, 117), flat=True)
    for z in (z1,) if far else (z1, z0): T = lambda x, y: m.U("tanktop", .5 + x/21, (y - 11.2)/8.6); n = len(X)//2; m.grid([[(*X[i], z) for i in range(n)], [(*X[-1 - i], z) for i in range(n)]], [[T(*X[i]) for i in range(n)], [T(*X[-1 - i]) for i in range(n)]], w, (0, 13, 117), flat=True)
    if far: return
    for x, r, h in ((-5.4, 2.0, 2.6), (5.4, 1.5, 3.8)):
        ring = lambda k, z: [(x + r*k*math.cos(t), 15.6 + r*k*math.sin(t), z) for t in (math.radians(60*i) for i in range(7))]; m.grid([ring(.8, z1), ring(1, z1 + h), ring(0, z1 + h + .3)], [[m.U("valve", i/6, v) for i in range(7)] for v in (1, .35, 0)], w, (x, 15.6, z1 + .5), flat=True)
def pauldrons(m, far):       # his right one leaves the front free for the rifle's stock
    fr = lambda u, k: 1 if u <= 0 else k if m.s < 0 else 1.3
    pt = lambda u, v, o: B.arm_pt(lerp(-9.3, 8.6 - 1.8*u*u, v), u*lerp(80, 94, v)*fr(u, .58), o); hi = lambda u, v: ip([(0, 3.3), (.16, 2.0), (.5, 2.7), (.82, 2.4), (1, 3.3)], v)*(1 - .45*abs(u)**2.5)
    ref = lambda p: B.path(min(max(B.arm_s(p), -7), 7)); plate(m, pt, "paul", lambda p: {"clavicle_l": .75, "upperarm_l": .25}, ref, [-1, 0, 1] if far else [-1, -.7, -.35, 0, .35, .7, 1], [0, .5, 1] if far else [0, .16, .5, .82, 1], (lambda u, v: hi(u, v) + 1) if far else hi, .2, far)
    if not far: plate(m, lambda u, v, o: B.arm_pt(lerp(7, 14.4 - 1.6*u*u, v), u*76*fr(u, .62), o), "lame", lambda p: {"upperarm_l": 1.0}, lambda p: B.path(B.arm_s(p)), [-1, -.5, 0, .5, 1], [0, 1], lambda u, v: 1.2 + .9*v, .3)
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [90.5, 108, 122, 134.5, 143], 1.0, [-90, -30, 30, 90], [90, 180])
    else: cuirass(m); strap(m); B.collar(m)
    tank(m, far)
    for m.s in (1, -1):
        if far: B.arm(m, [(-4, 0), (10, .3), (19, .4), (29, -.3)], 4, "sleeve", -9, 28, "arm")
        else: B.arm(m, [(-6, .1), (2, .3), (9, .4), (14.6, .6), (15, 1.3), (18.2, 1.2), (18.4, .1), (21, 0), (23.2, 0), (25.5, 0), (28, 0)], 10, "sleeve", -9, 28, "arm")
        pauldrons(m, far)
    m.s = 1; return m
# ---- skirt and trousers
def w_skirt(p): k = .62*sst(93, 73, p[2]); t = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*t, "thigh_r": k*(1 - t)}
def panel(m, A, hem, isl, ex, V, far=False):
    n = len(A) - 1; pts = []
    for v in V: pts.append([B.torso(a, lerp(95, hem(i/n), v), 1.0 + ex + v*(5.6*abs(math.sin(math.radians(a))) + 2.2) + (0 if far else .45*v*(-1)**i)) for i, a in enumerate(A)])
    m.grid(pts, [[m.U(isl, i/n, v) for i in range(n + 1)] for v in V], w_skirt, lambda p: (0, 0, p[2]), back=None if far else lambda u, v: m.U(isl, u, v*.3))
def pants(lod):
    m = Mesh(); far = lod == 2; A = [-180, -90, -30, 30, 90, 180] if far else np.linspace(-180, 180, 13); zs = [97, 82] if far else [100, 97, 92, 86, 82]
    m.grid([[B.torso(a, z, -.2 if far else 0) for a in A] for z in zs] + ([] if far else [[(0, .5, 79)]*len(A)]), [[m.U("pelvis", abs(a)/180, (100 - z)/21) for a in A] for z in zs] + ([] if far else [[m.U("pelvis", abs(a)/180, 1) for a in A]]), B.w_pel, lambda p: (0, .5, 92), "+p")
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [90, 66, 42] if far else [92, 87, 82, 76, 69, 62, 55, 50, 46, 42]; m.grid([[B.leg_pt(d, z, 0) for d in D] for z in Z], [[m.U("leg", .5 + d/360, (92 - z)/50) for d in D] for z in Z], B.w_leg, lambda p: B.leg_c(p[2]), "leg")
        panel(m, [18, 60, 102] if far else [17, 34, 51, 68, 85, 102], lambda u: 74 - 3.0*math.sin(u*math.pi), "skirt", 0, [0, 1] if far else [0, .4, .72, 1], far)
    m.s = 1; panel(m, [100, 180, 260] if far else np.linspace(100, 260, 9), lambda u: 73.6, "skback", .2, [0, 1] if far else [0, .4, .72, 1], far); panel(m, [-21, 21] if far else [-21, -10, 0, 10, 21], lambda u: 71.5 - 6*(1 - abs(2*u - 1)) - (3 if far else 0), "tabard", .9, [0, 1] if far else [0, .5, 1], far)
    if far: return m
    A = np.linspace(-180, 180, 21); m.grid([[B.torso(a, z, o) for a in A] for z, o in ((99.4, .3), (99.3, 2.0), (94.2, 2.2), (94.1, .3))], [[m.U("belt", abs(a)/180, v) for a in A] for v in (0, .05, .95, 1)], B.w_pel, lambda p: (0, 0, p[2])); wf = lambda p: {"pelvis": 1.0}
    m.box((0, B.torso(0, 96.7, 1.9)[1], 96.7), (3.9, 0, 0), (0, -1.1, 0), (0, 0, 3.4), "buckle", wf)
    for a, z, w, h, d in ((46, 93.4, 3.5, 4.2, 3.4), (-46, 93.4, 3.5, 4.2, 3.4), (-104, 93.6, 3.1, 3.8, 3.8)): c, t, o = B.on_belt(a, z, 1.8); m.box(c, t*w, o*d, (0, 0, h), "pouch", wf, .9)
    c, t, o = B.on_belt(96, 92, 2.0); c = c + o*2.4; F = [(98.6, .1), (98.5, 1.0), (96.4, 1.1), (94.6, 2.4), (89.0, 2.5), (87.6, 1.7), (87.5, .1)]
    m.grid([[tuple(c + t*r*math.cos(q) + o*r*math.sin(q) + np.array([0, 0, z - 92])) for q in (math.radians(60*i) for i in range(7))] for z, r in F], [[m.U("flask", i/6, (98.6 - z)/11.1) for i in range(7)] for z, r in F], wf, lambda p: (c[0], c[1], min(max(p[2], 89), 97)))
    return m
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: B.far_hand(m); continue
        B.arm(m, [(24.8, .08), (28.4, .1), (28.6, .55), (33, .5), (38, .5), (41.3, .65), (41.5, -1.6)], 10, "fore", 24.8, 41.4, "f"); B.fist(m, far)
        plate(m, lambda u, v, o: B.arm_pt(lerp(27.6 - 2.0*(1 - abs(u)), 40.6 + .8*(1 - abs(u)), v), u*ip([(0, 58), (.25, 80), (1, 66)], v), o), "bracer", lambda p: {"lowerarm_l": 1.0}, lambda p: B.path(B.arm_s(p)), [-1, 0, 1], [0, .25, .72, 1], lambda u, v: ip([(0, 2.0), (.25, 1.4), (.72, 1.1), (1, 1.7)], v) + .3*(1 - abs(u)), .4)
    m.s = 1; return m
def boots(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 11); Z = [(48, .4), (7, .8)] if far else [(46.5, -.3), (48.2, 1.3), (46, 1.7), (43.6, .8), (34, .7), (24, .7), (14, .6), (10, 0), (6.5, -.5)]
        m.grid([[B.leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (49 - z)/42) for d in D] for z, o in Z], B.w_leg, lambda p: B.leg_c(p[2]), "b")
        plate(m, lambda u, v, o: B.leg_pt(u*ip([(0, 40), (.2, 68), (.6, 50), (1, 66)], v), lerp(48.6 + 3.2*(1 - abs(u)), 14.4 - .8*(1 - abs(u)), v), o), "greave", lambda p: {"calf_l": 1.0}, lambda p: B.leg_c(min(p[2], 48)), [-1, 0, 1] if far else [-1, -.5, 0, .5, 1], [0, 1] if far else [0, .2, .6, 1], lambda u, v: ip([(0, 2.5), (.2, 2.4), (.6, 1.6), (1, 2.3)], v) + .5*(1 - abs(u)) - .4*abs(u), .4, far)
        F = [B.FOOT[i] for i in (0, 2, 8)] if far else [(y, x, w + (.45 if y < -8 else 0), h + (.6 if y < -8 else 0)) for y, x, w, h in B.FOOT]; Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1
            if q in (91, 269): return (x + s*(w + .5), y*1.03, 0)
            return (x + s*w*math.sin(r), y, 1.9 + (h - 1.9)*max(0, math.cos(r))**.7 if not far else h*max(0, math.cos(r))**.7)
        w = lambda p: {"foot_l": 1 - sst(-5.5, -11, p[1])*.9, "ball_l": sst(-5.5, -11, p[1])*.9}; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.82); c0 = lambda f: [(f[1], f[0], 1.2)]*len(Q)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[m.U("foot", (11 - f[0])/27.6, fv(q)) for q in Q] for f in F]
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (16.6, p[1]*.8, 2.5))
    m.s = 1; return m
PIECES = {"head_g1": head, "armor_g1": armor, "pants_g1": pants, "gloves_g1": gloves, "boots_g1": boots}; LIMIT = {"head_g1": (2900, 150), "armor_g1": (2000, 115), "pants_g1": (1700, 65), "gloves_g1": (950, 45), "boots_g1": (1000, 65)}
