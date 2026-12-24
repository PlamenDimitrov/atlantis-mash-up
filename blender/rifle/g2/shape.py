"""Grade 2 Styx set of the Rifle hero: head with brimmed helmet, gear crest and goggles in one model, cuirass with bolt strap and box pack,
split skirt with belts, forearm guards and gloves, knee caps, greaves and boots. Body, seams and hands: body.py, the face: headshape.py (copies from g1)."""
import math
import numpy as np
import body as B, headshape as H
from kit import *
SIZE = dict(face=(480, 226), hair=(150, 70), nose=(120, 110), beard=(330, 266), beardback=(70, 50), moust=(170, 78), brow=(110, 36), braid=(60, 150), neck=(190, 60), helm=(330, 250), crest=(200, 40), tooth=(50, 44), cheek=(90, 110), rim=(110, 44), glass=(100, 100),
            tfront=(420, 420), tback=(180, 330), sleeve=(130, 160), collar=(110, 36), paul=(260, 220), lame=(170, 90), strap=(420, 40), bolt=(56, 190), pack=(230, 340), packside=(100, 240), gear=(110, 110),
            leg=(180, 260), pelvis=(60, 60), belt=(420, 42), buckle=(90, 78), pouch=(130, 130), tabard=(150, 240), skirt=(300, 200), skback=(300, 200),
            fore=(150, 160), fist=(180, 116), palm=(90, 70), finger=(90, 50), bracer=(170, 200), boot=(170, 250), foot=(190, 120), greave=(170, 230), knee=(130, 130), dark=(30, 30))
def pack(size, G=17, k=.75, seeds=(3,)):       # skyline packing, largest scale that fits 1024; the seed shuffles the order a little
    import random
    while True:
        for sd in seeds:
            r = random.Random(sd); j = {n: r.uniform(.6, 1.4) if sd else 1 for n in size}; R = sorted(((n, round(w*k), round(h*k)) for n, (w, h) in size.items()), key=lambda r: (-r[2]*j[r[0]], -r[1], r[0])); sky = np.full(1024, 8); out = {}
            for n, w, h in R:
                y, x = min((sky[x:x + w + G].max(), x) for x in range(8, 1016 - w + 1, 3))
                if y + h > 1016: break
                out[n] = (int(x), int(y), w, h); sky[x:x + w + G] = y + h + G
            else: print("PACK scale %.2f seed %d" % (k, sd)); return out
        k -= .01
ISL = Mesh.ISL = pack(SIZE); HEAD = lambda p: {"head": 1.0}
def plate(m, pt, isl, wf, ref, us, vs, hi, lo, far=False):       # a raised metal plate: smooth face and a hard edge going down to the body
    P = lambda u, v: pt(u, v, hi(u, v)); m.grid([[P(u, v) for u in us] for v in vs], [[m.U(isl, .5 + u/2, v) for u in us] for v in vs], wf, ref)
    if far: return
    loop = [(u, vs[0]) for u in us] + [(us[-1], v) for v in vs[1:]] + [(u, vs[-1]) for u in us[::-1][1:]] + [(us[0], v) for v in vs[::-1][1:]]
    q = [P(u, v) for u in us for v in vs]; c = np.mean(q, axis=0); r = np.array(ref(tuple(c)) if callable(ref) else ref); c = c + (r - c)*.35
    m.grid([[P(*q) for q in loop], [pt(u, v, lo) for u, v in loop]], [[m.U(isl, .5 + u*.5, v) for u, v in loop], [m.U(isl, .5 + u*.4875, .5 + (v - .5)*.975) for u, v in loop]], wf, tuple(c), flat=True)
# ---- helmet: z, half width, front, back; a flared brim is added on top
HS = [(149, 13.6, -12.5, 16.3), (153, 13.6, -12.5, 16.2), (158, 13.6, -12.4, 16.0), (165, 13.4, -11.9, 15.8), (169, 13.0, -11.3, 15.4), (172.5, 11.6, -9.9, 13.9), (175.2, 8.9, -7.3, 11.0), (177, 5.2, -3.6, 6.8), (177.8, .1, 1.2, 1.4)]
_h = [0]
for p, q in zip(HS[::-1], HS[::-1][1:]): _h.append(_h[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
HL = _h[-1]; hy = lambda z: float(np.interp(z, [r[0] for r in HS], _h[::-1]))       # cm down from the crown
def low(a): return ip([(0, 165.6), (10, 165.2), (40, 165.0), (54, 164.0), (60, 157.5), (66, 154.6), (80, 153.6), (98, 153.3), (122, 152.7), (150, 152.2), (180, 152)], abs(a))
def flare(a, z): b = abs(a); return ip([(0, 1.7), (40, 1.5), (54, 1.0), (60, 1.2), (66, 2.2), (80, 3.1), (122, 3.5), (180, 4.0)], b)*(1 - min(1, max(0, z - low(a))/ip([(0, 2.4), (54, 2.6), (66, 7), (180, 8)], b)))**1.5
def hpt(a, z): w, f, b = (smooth(HS, z, k) for k in (1, 2, 3)); o = flare(a, z); return H.sec(a, w + o, f - o, b + o) + (z,)
def cr(t, r): q = math.radians(t); return (1.7 - r*math.cos(q), 164 + r*math.sin(q))       # a place on the crest wheel: 0 front, 90 top
def helm(m, far):
    h = [0, 54, 66, 115, 180] if far else [0, 10, 25, 40, 54, 60, 66, 80, 98, 122, 150, 180]; A = [-a for a in h[:0:-1]] + h; u = lambda a: abs(a)/180
    rows = [low, lambda a: 169] if far else [low] + [lambda a, k=k: lerp(low(a), 168, k) for k in (.2, .55)] + [lambda a, z=z: z for z in (168, 171.4, 174.5, 176.7)]
    m.grid([[hpt(a, f(a)) for a in A] for f in rows] + [[(0, 1.3, 177.8)]*len(A)], [[m.U("helm", u(a), hy(f(a))/HL) for a in A] for f in rows] + [[m.U("helm", u(a), 0) for a in A]], HEAD, lambda p: (0, 1, min(p[2], 168)))
    if not far: m.grid([[hpt(a, low(a)) for a in A], [H.head_pt(a, low(a) + (2.4 if abs(a) > 60 else .8), -1.0) for a in A]], [[m.U("dark", .5, .5)]*len(A)]*2, HEAD, lambda p: (0, 1, p[2] + 12), flat=True)
    # crest: a bronze band over the dome with the teeth of a gear
    T = [38, 85, 132, 178] if far else list(np.linspace(38, 178, 13)); n = len(T); v = lambda i: i/(n - 1)
    if far: m.grid([[(X, *cr(t, r)) for t in T] for X, r in ((1.3, 12), (0, 18), (-1.3, 12))], [[m.U("crest", v(i), k) for i in range(n)] for k in (.1, .5, .9)], HEAD, (0, 1.7, 164), flat=True)
    else:
        P = [(2.1, 12.2, 0), (2.0, 15.2, .28), (-2.0, 15.2, .72), (-2.1, 12.2, 1)]
        for a, b in zip(P, P[1:]): m.grid([[(X, *cr(t, r)) for t in T] for X, r, _ in (a, b)], [[m.U("crest", v(i), k) for i in range(n)] for _, _, k in (a, b)], HEAD, (0, 1.7, 164), flat=True)
        for t in (38, 178): m.grid([[(X, *cr(t, r)) for X in (2, -2)] for r in (12.2, 15.2)], [[m.U("crest", .02, k) for k in (.3, .7)] for r in (0, 1)], HEAD, (0, *cr(t + (8 if t < 90 else -8), 14)), flat=True)
        for t in np.linspace(44, 172, 9):
            B0 = [(x, *cr(t + d, 14.9)) for x, d in ((1.35, -6.2), (1.35, 6.2), (-1.35, 6.2), (-1.35, -6.2), (1.35, -6.2))]; B1 = [(x, *cr(t + d, 18.5)) for x, d in ((1.2, -4.3), (1.2, 4.3), (-1.2, 4.3), (-1.2, -4.3), (1.2, -4.3))]
            m.grid([B0, B1], [[m.U("tooth", i % 2, k) for i in range(5)] for k in (1, .4)], HEAD, (0, *cr(t, 16)), flat=True); m.grid([[B1[0], B1[1]], [B1[3], B1[2]]], [[m.U("tooth", 0, 0), m.U("tooth", 1, 0)], [m.U("tooth", 0, .36), m.U("tooth", 1, .36)]], HEAD, (0, *cr(t, 14)), flat=True)
    for m.s in (1, -1):
        d = nrm((.15, -1, .12)); r = -nrm(np.cross((0, 0, 1), d)); k = np.cross(r, d); k = k if k[2] > 0 else -k; c = np.array([5.0, -10.6, 170.9]); N = 4 if far else 10; Q = [math.radians(360*i/N + 180/N) for i in range(N + 1)]
        P = lambda q, h: [tuple(c + d*h + r*q*math.cos(t) + k*q*math.sin(t)) for t in Q]; W = lambda v: [m.U("rim", i/N, v) for i in range(N + 1)]; g = lambda q: [m.U("glass", .5 + .5*q*math.cos(t), .5 - .5*q*math.sin(t)) for t in Q]
        if far: p = P(4.8, 2.2); t = g(1.1); m.grid([[p[0], p[1]], [p[3], p[2]]], [[t[0], t[1]], [t[3], t[2]]], HEAD, tuple(c - d*4)); continue
        m.grid([P(3.9, -3.4), P(4.4, 2.4)], [W(1), W(.42)], HEAD, tuple(c), flat=True); m.grid([P(4.4, 2.4), P(3.3, 2.9)], [W(.38), W(0)], HEAD, tuple(c - d*4), flat=True); m.grid([P(3.3, 2.9), P(0, 3.4)], [g(1), g(0)], HEAD, tuple(c - d*4))
        def ck(u, v, o): a = 73 + u*ip([(0, 13), (.45, 11), (1, 5)], v); z = lerp(157, 144.6 + 1.2*abs(u), v); w, f, b, yc = (smooth(H.B, z, j) for j in (1, 2, 3, 4)); return H.sec(a, w + o, f - o, b + o, yc) + (z,)
        plate(m, ck, "cheek", HEAD, (0, 0, 151), [-1, 0, 1], [0, .45, 1], lambda u, v: 1.5 - .3*abs(u), -.4)
    m.s = 1
def skin(m, far):       # only what the helmet leaves open: the face, and the hair below the neck guard
    A = [-76, -40, 0, 40, 76] if far else [-92, -74, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 74, 92]; Z = [167, 158, 149.5] if far else [166.8, 164.6, 162.8, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + H.arc(a)/H.SMAX/2, (H.Z0 - z)/(H.Z0 - H.Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
    A = [80, 180, 280] if far else [76, 100, 120, 140, 160, 180, 200, 220, 240, 260, 284]; Z = [155, 148] if far else [159, 149.2, 146.6]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z] + [[(0, 3, 146.2)]*len(A)], [[m.U("hair", abs(180 - a)/90, (167 - z)/21) for a in A] for z in Z] + [[m.U("hair", .5, 1)]*len(A)], HEAD, lambda p: (0, 1, max(p[2], 151)), "+h")
def head(lod):
    m = Mesh(); far = lod == 2; skin(m, far); H.nose(m, far); H.beard(m, far); helm(m, far)
    if not far: H.neck(m)
    else: m.grid([[(5.8*math.sin(math.radians(a)), 2 - 5.8*math.cos(math.radians(a)), z) for a in (0, 90, 180, 270, 360)] for z in (150, 139)], [[m.U("neck", a/360, v) for a in (0, 90, 180, 270, 360)] for v in (.1, .9)], lambda p: HEAD(p) if p[2] > 145 else {"neck_01": 1.0}, lambda p: (0, 2, p[2]))
    for m.s in (1, -1):
        H.moustache(m, far)
        if not far:
            H.brow(m); H.braid(m); q = H.beard_pt(115, 147); P = [[H.head_pt(115, 151, .3), H.head_pt(115, 149, -.2), H.beard_pt(115, 147.8), q], [H.head_pt(128, 152, -.6), H.head_pt(128, 150, -.6), H.head_pt(128, 148.6, -.6), (q[0]*.8, 2 + (q[1] - 2)*.8, 151.0)]]       # closes the gap behind the beard
            m.grid(P, [[m.U("beardback", i/3, j*.3) for i in range(4)] for j in (0, 1)], HEAD, (6, -10, 149))
    m.s = 1; return m
# ---- armor
def lz(a): return 101.4 + 5.4*sst(2, 62, abs(a))
def cuirass(m):
    Z = [(93, .4), (97, .4), (101, .4), (None, .45), (None, 1.55), (112, 1.5), (117, 1.6), (121, 1.6), (125, 1.5), (128.5, 1.3), (131.5, 1.0), (134.5, .8), (137, .6), (139, .4), (141, .4), (145, .4)]
    for A, f in (([-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], lambda a, z: B.tuv(m, a, z)), ([90, 112, 134, 157, 180], lambda a, z: m.U("tback", (180 - a)/90, (B.ZT - z)/(B.ZT - B.ZB))), ([270, 248, 226, 203, 180], lambda a, z: m.U("tback", (a - 180)/90, (B.ZT - z)/(B.ZT - B.ZB)))):
        z_ = lambda a, z, o: z if z else lz(a if a < 180 else 360 - a) + (.15 if o > 1 else 0); m.grid([[B.torso(a, z_(a, z, o), o) for a in A] for z, o in Z], [[f(a, z_(a, z, o)) for a in A] for z, o in Z], B.w_tor, lambda p: (0, 0, p[2]), "+t")
def spt(a, d, off): z = B.strap_pt(a, d, 0)[2]; x, y, z = B.torso(a, z, off + 1.2*sst(102.5, 106.5, z)); return (-x, y, z)       # from his right shoulder to his left hip
BOLT = [(-6.6, .1), (-4.3, 1.15), (-4.1, .5), (3.0, .5), (3.3, 1.25), (6.2, 1.35), (6.6, .5)]
def strap(m):
    A = [-180, -150, -120, -100] + list(range(-84, 85, 14)) + [100, 120, 150, 180]; m.grid([[spt(a, d, o) for a in A] for d, o in ((2.3, -.3), (2.2, .7), (-2.2, .7), (-2.3, -.3))], [[m.U("strap", (a + 180)/360, v) for a in A] for v in (0, .06, .94, 1)], B.w_tor, lambda p: (0, 0, p[2]))
    for a0 in (-3, 9, 21, 33):         # crossbow bolts, almost flat on the strap; the tips glow
        z0 = spt(-a0, 0, 0)[2] + 1.6; q = math.radians(24); s, c = math.sin(q), math.cos(q)
        m.grid([[B.torso(a0 + 4.1*(h*s + w*k*c), z0 + h*c - w*k*s, .95 + 1.2*sst(100, 104, z0 + h*c) + (.8 if k == 0 else 0)) for k in (-1, 0, 1)] for h, w in BOLT], [[m.U("bolt", .5 + k*w/2.8, (6.6 - h)/13.2) for k in (-1, 0, 1)] for h, w in BOLT], B.w_tor, lambda p: (0, 0, p[2]))
def pack_(m, far):       # box pack: flap with a window on top, a gear below
    w = lambda p: {"spine_04": .5, "spine_05": .5}; R = [(10.8, 131.6, 0), (18, 131.6, 6.5), (21, 119.5, 18.8), (19.3, 103, 37.3)] if far else [(10.8, 131.6, 0), (17.3, 132, 6.5), (21.2, 120.5, 18.7), (19.8, 120.5, 19.9), (19.3, 103, 37.3)]; L = 37.3
    X = [-10.8, 10.8] if far else [-10.8, -9.2, 9.2, 10.8]; pt = lambda x, y, z: (x, y - (1.5 if abs(x) > 10 and y > 15 and not far else 0), z - (.9 if abs(x) > 10 and z > 125 and not far else 0))
    m.grid([[pt(x, y, z) for x in X] for y, z, _ in R], [[m.U("pack", .5 + x/21.6, l/L) for x in X] for y, z, l in R], w, (0, 13, 115), flat=True); S = lambda y, z: m.U("packside", (y - 10.8)/10.4, (131.6 - z)/28.6)
    for x in (10.8, -10.8):
        for a, b in ([(1, 2), (2, 3)] if far else [(1, 2), (3, 4)]):
            q = [pt(x, *R[i][:2]) for i in (a, b)]; m.grid([[(x, 10.8, p[2]), p] for p in q], [[S(10.8, p[2]), S(p[1], p[2])] for p in q], w, (0, 13, 115), flat=True)
    if far: return
    m.grid([[pt(x, 19.3, 103) for x in X], [(x, 10.8, 103) for x in X]], [[m.U("dark", .5, .5)]*4]*2, w, (0, 13, 115), flat=True); G = gear_pts(8, 5.9)
    f = lambda k, y: [(x*k, y, 111 + z*k) for x, z in G]; m.grid([f(1, 19.0), f(1, 21.0)], [[m.U("rim", i/len(G), v) for i in range(len(G))] for v in (1, .5)], w, (0, 20, 111), flat=True); m.grid([f(1, 21.0), [(0, 21.3, 111)]*len(G)], [[m.U("gear", .5 + x/12.4, .5 - z/12.4) for x, z in G], [m.U("gear", .5, .5)]*len(G)], w, (0, 15, 111), flat=True)
def gear_pts(n, r, k=.76):       # closed outline of a gear wheel
    P = [(r*q*math.sin(2*math.pi*(i + d)/n), r*q*math.cos(2*math.pi*(i + d)/n)) for i in range(n) for d, q in ((-.29, k), (-.17, 1), (.17, 1), (.29, k))]; return P + P[:1]
def pauldrons(m, far):       # big round shells; his right one leaves the front free for the rifle's stock
    fr = lambda u, k: 1 if u <= 0 else k if m.s < 0 else 1.3
    pt = lambda u, v, o: B.arm_pt(lerp(-9.3, 9.0 - 2.0*u*u, v), u*lerp(80, 94, v)*fr(u, .58), o); hi = lambda u, v: ip([(0, 5.2), (.12, 3.6), (.34, 5.0), (.6, 5.3), (.84, 4.2), (1, 4.9)], v)*(1 - .5*abs(u)**2.5)
    ref = lambda p: B.path(min(max(B.arm_s(p), -7), 7)); plate(m, pt, "paul", lambda p: {"clavicle_l": .75, "upperarm_l": .25}, ref, [-1, 0, 1] if far else [-1, -.7, -.35, 0, .35, .7, 1], [0, .5, 1] if far else [0, .12, .34, .6, .84, 1], (lambda u, v: hi(u, v) + 1) if far else hi, .2, far)
    if not far: plate(m, lambda u, v, o: B.arm_pt(lerp(7, 15.4 - 1.8*u*u, v), u*78*fr(u, .62), o), "lame", lambda p: {"upperarm_l": 1.0}, lambda p: B.path(B.arm_s(p)), [-1, -.5, 0, .5, 1], [0, 1], lambda u, v: 2.2 + 1.3*v - .5*abs(u), .3)
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [90.5, 108, 122, 134.5, 143], 1.0, [-90, -30, 30, 90], [90, 180])
    else: cuirass(m); strap(m); B.collar(m)
    pack_(m, far)
    for m.s in (1, -1):
        if far: B.arm(m, [(-4, 0), (15, .4), (29, -.3)], 4, "sleeve", -9, 28, "arm")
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
    m.s = 1; panel(m, [100, 180, 260] if far else np.linspace(100, 260, 9), lambda u: 73.6, "skback", 2.2 if far else .2, [0, 1] if far else [0, .4, .72, 1], far); panel(m, [-21, 21] if far else [-21, -10, 0, 10, 21], lambda u: 70 - 1.6*(1 - abs(2*u - 1)), "tabard", .9, [0, 1] if far else [0, .5, 1], far)
    if far: return m
    A = np.linspace(-180, 180, 21); m.grid([[B.torso(a, z, o) for a in A] for z, o in ((99.4, .3), (99.3, 2.0), (94.2, 2.2), (94.1, .3))], [[m.U("belt", abs(a)/180, v) for a in A] for v in (0, .05, .95, 1)], B.w_pel, lambda p: (0, 0, p[2])); wf = lambda p: {"pelvis": 1.0}
    m.box((0, B.torso(0, 96.7, 1.9)[1], 96.7), (3.9, 0, 0), (0, -1.1, 0), (0, 0, 3.4), "buckle", wf)
    def hang(a, d, o): z = 93.6 - 5.6*math.cos(math.radians((a + 66)*.95)) + d; return B.torso(a, z, 2.6 + o + max(0, 95 - z)/21.5*(5.6*abs(math.sin(math.radians(a))) + 2.2))       # second belt, sagging to his right hip
    A = np.linspace(-150, 34, 12); m.grid([[hang(a, d, o) for a in A] for d, o in ((1.7, -1.6), (1.6, .2), (-1.6, .2), (-1.7, -1.6))], [[m.U("strap", .02 + .5*i/11, v) for i in range(12)] for v in (0, .06, .94, 1)], w_skirt, lambda p: (0, 0, p[2]))
    c, t, o = B.on_belt(-70, 89.4, 3.2); m.box(c, t*4.4, o*4.0, (0, 0, 5.2), "pouch", w_skirt, .9)
    return m
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: B.far_hand(m); continue
        B.arm(m, [(24.8, .08), (28.4, .1), (28.6, .55), (33, .5), (38, .5), (41.3, .65), (41.5, -1.6)], 10, "fore", 24.8, 41.4, "f"); B.fist(m, far)
        plate(m, lambda u, v, o: B.arm_pt(lerp(27.6 - 2.0*(1 - abs(u)), 40.6 + .8*(1 - abs(u)), v), u*ip([(0, 66), (.25, 86), (1, 74)], v), o), "bracer", lambda p: {"lowerarm_l": 1.0}, lambda p: B.path(B.arm_s(p)), [-1, 0, 1], [0, .25, .72, 1], lambda u, v: ip([(0, 2.6), (.25, 1.8), (.72, 1.4), (1, 2.0)], v) + .3*(1 - abs(u)), .4)
    m.s = 1; return m
def boots(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 11); Z = [(48, .4), (7, .8)] if far else [(46.5, -.3), (48.2, 1.3), (46, 1.7), (43.6, .8), (34, .7), (24, .7), (14, .6), (10, 0), (6.5, -.5)]
        m.grid([[B.leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (49 - z)/42) for d in D] for z, o in Z], B.w_leg, lambda p: B.leg_c(p[2]), "b")
        plate(m, lambda u, v, o: B.leg_pt(u*ip([(0, 62), (.2, 70), (.6, 52), (1, 68)], v), lerp(44.6 + 2.6*abs(u), 13.6 + 1.6*abs(u), v), o), "greave", lambda p: {"calf_l": 1.0}, lambda p: B.leg_c(min(p[2], 48)), [-1, 0, 1] if far else [-1, -.5, 0, .5, 1], [0, 1] if far else [0, .2, .6, 1], lambda u, v: ip([(0, 2.6), (.2, 2.4), (.6, 1.6), (1, 2.5)], v) + .7*(1 - abs(u)) - .4*abs(u), .4, far)
        kn = lambda q, k, o: B.leg_pt(math.degrees(k*6.0*math.sin(q)/7.6), 49.6 + k*6.6*math.cos(q), o); wk = lambda p: {"thigh_l": .5, "calf_l": .5}; n = 4 if far else 12; Q = [2*math.pi*i/n for i in range(n + 1)]; K = [(1, 2.6), (0, 5.4)] if far else [(1, 3.0), (.66, 4.7), (0, 5.6)]       # round knee cap
        m.grid([[kn(q, k, o) for q in Q] for k, o in K], [[m.U("knee", .5 + .5*k*math.sin(q), .5 - .5*k*math.cos(q)) for q in Q] for k, o in K], wk, lambda p: B.leg_c(49.6))
        if not far: m.grid([[kn(q, k, o) for q in Q] for k, o in ((1, 3.0), (.97, .6))], [[m.U("rim", i/n, v) for i in range(n + 1)] for v in (.5, 1)], wk, tuple(np.array(B.leg_c(49.6)) + (0, -7, 0)), flat=True)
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
PIECES = {"head_g2": head, "armor_g2": armor, "pants_g2": pants, "gloves_g2": gloves, "boots_g2": boots}; LIMIT = {"head_g2": (3800, 180), "armor_g2": (2000, 115), "pants_g2": (1700, 65), "gloves_g2": (950, 45), "boots_g2": (1000, 65)}
