"""Grade 4 Frost set of the Rifle hero, Viking whale hunter: iron dome with fur band, bone snow goggles, walrus tusks and red leather
neck flap; leather coat with big fur collar, harpoon rope and wooden back pack with fur roll and lamp; belt with pouch, seal-skin bag and
skirt; fur gauntlets with bone plates; fur boots with claws. Body, seams and hands: body.py, the face: headshape.py."""
import math
import numpy as np
import body as B, headshape as H
from kit import *

SIZE = dict(
    face=(480, 226), hair=(150, 70), nose=(120, 110), beard=(330, 266), beardback=(70, 50), moust=(170, 78), brow=(110, 36), braid=(60, 150), neck=(190, 60),
    helm=(260, 130), crest=(190, 36), band=(330, 90), goggle=(300, 100), drape=(270, 160), tusk=(80, 170),
    tfront=(420, 420), tback=(170, 320), sleeve=(150, 190), fcollar=(460, 140), rope=(330, 50), shoulder=(200, 160),
    crate=(200, 220), plank=(130, 130), roll=(220, 170), rollend=(100, 100), lamp=(110, 140),
    leg=(180, 260), pelvis=(50, 50), belt=(420, 42), buckle=(90, 78), pouch=(120, 120), tongue=(180, 220), skirt=(230, 210), skirtf=(230, 210), bag=(140, 140),
    fore=(170, 180), fist=(200, 126), palm=(90, 70), finger=(90, 60), bracer=(150, 180),
    boot=(190, 250), cuff=(200, 110), foot=(210, 130), dark=(30, 30)
)

def pack(size, G=17, k=.75, seeds=(3, 5, 1)):
    import random
    while True:
        for sd in seeds:
            r = random.Random(sd)
            j = {n: r.uniform(.6, 1.4) if sd else 1 for n in size}
            R = sorted(((n, round(w*k), round(h*k)) for n, (w, h) in size.items()), key=lambda r: (-r[2]*j[r[0]], -r[1], r[0]))
            sky = np.full(1024, 8); out = {}
            for n, w, h in R:
                y, x = min((sky[x:x + w + G].max(), x) for x in range(8, 1016 - w + 1, 3))
                if y + h > 1016: break
                out[n] = (int(x), int(y), w, h); sky[x:x + w + G] = y + h + G
            else:
                print("PACK scale %.2f seed %d" % (k, sd))
                return out
        k -= .01

ISL = Mesh.ISL = pack(SIZE)
HEAD = lambda p: {"head": 1.0}

def plate(m, pt, isl, wf, ref, us, vs, hi, lo, far=False):
    P = lambda u, v: pt(u, v, hi(u, v))
    m.grid([[P(u, v) for u in us] for v in vs], [[m.U(isl, .5 + u/2, v) for u in us] for v in vs], wf, ref)
    if far: return
    loop = [(u, vs[0]) for u in us] + [(us[-1], v) for v in vs[1:]] + [(u, vs[-1]) for u in us[::-1][1:]] + [(us[0], v) for v in vs[::-1][1:]]
    q = [P(u, v) for u in us for v in vs]; c = np.mean(q, axis=0); r = np.array(ref(tuple(c)) if callable(ref) else ref); c = c + (r - c)*.35
    m.grid([[P(*q) for q in loop], [pt(u, v, lo) for u, v in loop]],
           [[m.U(isl, .5 + u*.5, v) for u, v in loop], [m.U(isl, .5 + u*.4875, .5 + (v - .5)*.975) for u, v in loop]], wf, tuple(c), flat=True)

# ---- cap: iron dome with ridge, fur band, bone goggles, tusks, red leather flap
HS = [(165, 13.0, -11.7, 15.7), (169.5, 12.9, -11.5, 15.4), (172.6, 11.9, -10.3, 14.2), (175.4, 9.7, -8.0, 11.7), (177.5, 6.3, -4.6, 7.9), (178.6, 3.0, -1.4, 4.4)]
def dome(a, z, o=0): w, f, b = (smooth(HS, z, k) for k in (1, 2, 3)); return H.sec(a, w + o, f - o, b + o) + (z,)
def low(a): return ip([(0, 164.9), (40, 164.6), (75, 162.6), (110, 161.6), (180, 160.8)], abs(a))
def high(a): return ip([(0, 170.6), (60, 170.2), (110, 169.4), (180, 168.8)], abs(a))
def bpt(a, o, z): return H.sec(a, 13 + o, -11.6 - o, 15.5 + o) + (z,)
def cr(t, r): q = math.radians(t); return (1.7 - r*math.cos(q), 164.6 + r*math.sin(q))

def cap(m, far):
    up = lambda p: (0, 1.5, min(p[2], 167)); n = 6 if far else 20; A = [360*i/n for i in range(n + 1)]; S = lambda a: a if a <= 180 else a - 360; u = lambda a: abs(S(a))/180
    if far:
        m.grid([[bpt(a, 2.4, low(S(a)) - .4) for a in A], [bpt(a, 2.6, high(S(a))) for a in A]], [[m.U("band", u(a), v) for a in A] for v in (.85, .15)], HEAD, up)
        m.grid([[bpt(a, 2.6, high(S(a))) for a in A], [dome(a, 175, .5) for a in A], [(0, 1.5, 179.4)]*7], [[m.U("helm", u(a), v) for a in A] for v in (.95, .4, 0)], HEAD, up)
    else:
        Z = [168, 171, 173.8, 176.2, 178.2]
        m.grid([[dome(a, z) for a in A] for z in Z] + [[(0, 1.5, 179.0)]*len(A)], [[m.U("helm", u(a), v) for a in A] for v in (1, .78, .55, .34, .14, 0)], HEAD, up)
        j = lambda i: (-1)**i
        R = [(-1.0, lambda a, i: low(a) + 1.6, 1), (1.8, lambda a, i: low(a) - .3 + .55*j(i), .9), (3.2, lambda a, i: lerp(low(a), high(a), .42), .52), (2.7, lambda a, i: high(a) - .5 + .5*j(i), .12), (-.4, lambda a, i: high(a) + .1, 0)]
        m.grid([[bpt(a, o + (.25*j(i) if 1 < o < 3 else 0), f(S(a), i)) for i, a in enumerate(A)] for o, f, v in R], [[m.U("band", u(a), v) for a in A] for o, f, v in R], HEAD, lambda p: (0, 1.5, lerp(low(0), 168, .5)))
        T = list(np.linspace(30, 158, 7)); P = [(1.9, 0, 0), (1.5, 1.1, .3), (-1.5, 1.1, .7), (-1.9, 0, 1)]
        def rp(t, X, h):          # the ridge follows the dome from brow to neck
            y, z = cr(t, 40); lo, hi = 0, 1
            for _ in range(24):
                k = (lo + hi)/2; yy, zz = lerp(1.7, y, k), lerp(164.6, z, k)
                inside = zz < 179 and (smooth(HS, zz, 2) if zz < 178.6 else -.2) < yy < (smooth(HS, zz, 3) if zz < 178.6 else 3.2)
                lo, hi = (k, hi) if inside else (lo, k)
            q = math.radians(t); return (X, lerp(1.7, y, lo) - h*math.cos(q), lerp(164.6, z, lo) + h*math.sin(q))
        for a, b in zip(P, P[1:]): m.grid([[rp(t, X, h - .15) for t in T] for X, h, _ in (a, b)], [[m.U("crest", i/6, k) for i in range(7)] for _, _, k in (a, b)], HEAD, (0, 1.7, 164))
    # bone snow goggles on the forehead
    def gp(u, v, o): z = lerp(172.2 - 1.0*u*u, 165.3 + 1.7*max(0, 1 - abs(u)/.24) + 1.0*u**4, v); return bpt(47*u, o, z)
    plate(m, gp, "goggle", HEAD, lambda p: (0, -4, 168.5), [-1, 0, 1] if far else [-1, -.8, -.5, -.24, 0, .24, .5, .8, 1], [0, 1] if far else [0, .5, 1], lambda u, v: 4.5 - .5*abs(u) - (1.9*(1 - v) if far else .5*(abs(v - .5) > .4)), -.8, far)
    for m.s in (1, -1):
        if far: m.loft([(14.6, -3.0, 162), (15.8, -8.5, 151), (13.6, -17.2, 142.4)], [(2.3, 2.3), (2.2, 2.2), (0, 0)], 3, "tusk", HEAD, up=(1, 0, 0), vs=(.1, .5, 1), cap=(0, 0)); continue
        P = cat([(13.9, -2.4, 162.6), (14.9, -4.9, 156.8), (15.5, -8.8, 150.6), (15.2, -13.0, 145.8), (13.5, -17.4, 142.2)], 7)
        m.loft([P[0], P[1], P[1] + (P[2] - P[1])*.12] + list(P[2:]), [(2.5, 2.5), (2.75, 2.75), (2.2, 2.2), (2.15, 2.15), (1.9, 1.9), (1.55, 1.55), (1.05, 1.05), (0, 0)], 6, "tusk", HEAD, up=(1, 0, 0), vs=(0, .17, .19, .34, .5, .67, .84, 1), cap=(1, 0))
    m.s = 1; drape(m, far)

# ---- neck flap: from inside the fur band, from ear to ear round the back, down into the fur collar.
# rows: z at the front edge, z at the back, half width, depth to the back, depth to the front, v in the texture
DR = [(165.0, 164.0, 13.1, 14.4, 12.0, 0), (158.5, 157.5, 13.5, 14.9, 12.2, .25), (152.5, 151.0, 13.8, 14.8, 12.2, .5), (147.0, 146.0, 13.6, 13.7, 11.8, .71), (142.6, 141.4, 13.0, 13.0, 11.0, .87), (138.9, 137.4, 12.3, 12.5, 10.4, 1)]
DA0 = 69        # front edge, degrees from the face
def dpt(a, r, off=0):
    zf, zb, w, b, f, v = DR[r]; q = math.radians(a); k = min(1, abs(180 - a)/(180 - DA0)); z = lerp(zb, zf, k**1.6)
    o = off + .25*v**2*math.cos(math.radians((a - 180)*9)); return ((w + o)*math.sin(q), 1.5 - ((f if math.cos(q) > 0 else b) + o)*math.cos(q), z)
DK = [("spine_05", 136.5), ("neck_01", 141.5), ("neck_02", 146.0), ("head", 151.0)]
def w_drape(p):
    z = p[2]
    if z >= DK[-1][1]: return {"head": 1.0}
    for (a, za), (b, zb) in zip(DK, DK[1:]):
        if z <= zb: t = max(0, (z - za)/(zb - za)); return {a: 1 - t, b: t}
def drape(m, far):
    A = list(np.linspace(DA0, 360 - DA0, 6 if far else 12)); O = [0]*len(A); rows = (0, 5) if far else range(6)
    if not far: A = [DA0 - 1] + A + [361 - DA0]; O = [-2.2] + O + [-2.2]            # the edge turns in to the cheek, so no gap shows
    U = lambda a: .02 + .96*(a - DA0)/(360 - 2*DA0)
    m.grid([[dpt(a, r, o + (.5 if far else 0)) for a, o in zip(A, O)] for r in rows], [[m.U("drape", U(a), DR[r][5]) for a in A] for r in rows], w_drape, lambda p: (0, 1.5, p[2]))

def skin(m, far):
    A = [-76, -40, 0, 40, 76] if far else [-92, -74, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 74, 92]
    Z = [167, 158, 149.5] if far else [166.8, 164.6, 162.8, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + H.arc(a)/H.SMAX/2, (H.Z0 - z)/(H.Z0 - H.Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
    if not far: return          # the back of the head lies under the leather flap
    A = [80, 180, 280] if far else [76, 100, 120, 140, 160, 180, 200, 220, 240, 260, 284]
    Z = [155, 148] if far else [159, 149.2, 146.6]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z] + [[(0, 3, 146.2)]*len(A)],
           [[m.U("hair", abs(180 - a)/90, (167 - z)/21) for a in A] for z in Z] + [[m.U("hair", .5, 1)]*len(A)], HEAD, lambda p: (0, 1, max(p[2], 151)), "+h")

def head(lod):
    m = Mesh(); far = lod == 2; skin(m, far); H.nose(m, far); H.beard(m, far); cap(m, far)
    if not far: H.neck(m)
    else: m.grid([[(5.8*math.sin(math.radians(a)), 2 - 5.8*math.cos(math.radians(a)), z) for a in (0, 90, 180, 270, 360)] for z in (150, 139)],
                 [[m.U("neck", a/360, v) for a in (0, 90, 180, 270, 360)] for v in (.1, .9)],
                 lambda p: HEAD(p) if p[2] > 145 else {"neck_01": 1.0}, lambda p: (0, 2, p[2]))
    for m.s in (1, -1):
        H.moustache(m, far)
        if not far:
            H.brow(m); H.braid(m); q = H.beard_pt(115, 147)
            P = [[H.head_pt(115, 151, .3), H.head_pt(115, 149, -.2), H.beard_pt(115, 147.8), q],
                 [H.head_pt(128, 152, -.6), H.head_pt(128, 150, -.6), H.head_pt(128, 148.6, -.6), (q[0]*.8, 2 + (q[1] - 2)*.8, 151.0)]]
            m.grid(P, [[m.U("beardback", i/3, j*.3) for i in range(4)] for j in (0, 1)], HEAD, (6, -10, 149))
    m.s = 1; return m

# ---- armor: coat, fur collar, rope, shoulder pieces, back pack
def cuirass(m):
    Z = [(93, .5), (97, .6), (100, 1.0), (104, 1.0), (108, .7), (114, .85), (120, .95), (125, .95), (129, .85), (132.5, .75), (135.5, .6), (138, .45), (141, .4), (145, .4)]
    for A, f in (([-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], lambda a, z: B.tuv(m, a, z)),
                 ([90, 112, 134, 157, 180], lambda a, z: m.U("tback", (180 - a)/90, (B.ZT - z)/(B.ZT - B.ZB))),
                 ([270, 248, 226, 203, 180], lambda a, z: m.U("tback", (a - 180)/90, (B.ZT - z)/(B.ZT - B.ZB)))):
        m.grid([[B.torso(a, z, o) for a in A] for z, o in Z], [[f(a, z) for a in A] for z, o in Z], B.w_tor, lambda p: (0, 0, p[2]), "+t")
# fur collar, by angle from the front: (radius, z) of the inner foot, inner edge, crest, outer edge, foot on the coat; round (0, 1.5)
FC = [(0, 6.0, 132, 10.0, 133.4, 13.4, 131.2, 15.6, 126.0, 12.6, 123.5), (18, 6.0, 133, 10.4, 134.6, 13.9, 132.6, 16.4, 127.2, 13.0, 124.6), (35, 6.2, 135, 11.4, 137.2, 15.0, 135.6, 18.0, 129.8, 14.2, 126.8),
      (50, 6.4, 136.5, 12.8, 139.6, 16.6, 138.4, 20.0, 132.8, 16.0, 129.6), (66, 6.6, 137.2, 13.8, 141.2, 17.8, 140.6, 21.8, 135.6, 18.0, 132.0), (90, 6.8, 137.6, 14.4, 142.4, 18.4, 142.0, 23.2, 137.8, 20.5, 134.0),
      (120, 7.0, 137.8, 14.6, 143.2, 18.2, 143.2, 22.4, 137.6, 18.0, 133.0), (150, 7.4, 137.8, 14.4, 143.9, 17.4, 144.1, 19.8, 138.0, 14.5, 133.0), (180, 7.6, 137.8, 14.2, 144.2, 16.6, 144.5, 18.2, 138.4, 11.5, 133.0)]
def w_fur(p): z = p[2]; k = .55*sst(13, 22, abs(p[0])); n = .3*sst(139, 144, z)*(1 - k); return {"clavicle_l" if p[0] > 0 else "clavicle_r": k, "neck_01": n, "spine_05": 1 - k - n}
def fcollar(m, far):
    n = 8 if far else 28; A = [-180 + 360*i/n for i in range(n + 1)]; J = (1, 2, 3) if far else (0, 1, 2, 3, 4); V = (0, .24, .46, .92, 1)
    def P(i, a, j):
        r, z = smooth(FC, abs(a), 1 + 2*j), smooth(FC, abs(a), 2 + 2*j); q = math.radians(a)
        if j == 3 and not far: r += .55*(-1)**i; z += .75*(-1)**i
        if far: r += (-3, .3, .6)[j - 1]; z -= (2.5, 0, 1)[j - 1]
        return (r*math.sin(q), 1.5 - r*math.cos(q), z)
    def ref(p): q = nrm((p[0], p[1] - 1.5, 0)); return (q[0]*13, 1.5 + q[1]*13, p[2] - 5 if math.hypot(p[0], p[1] - 1.5) > 13 else p[2] - 4)
    m.grid([[P(i, a, j) for i, a in enumerate(A)] for j in J], [[m.U("fcollar", .5 + a/360, V[j]) for a in A] for j in J], w_fur, ref)
def rope(m):        # from his right shoulder to his left hip: a low painted ridge
    m.s = -1; A = np.linspace(-90, 58, 14)
    m.grid([[B.strap_pt(a, d, o) for a in A] for d, o in ((2.5, .5), (1.6, 1.9), (-1.6, 1.9), (-2.5, .5))], [[m.U("rope", i/13, v) for i in range(14)] for v in (0, .2, .8, 1)], B.w_tor, lambda p: (0, 0, p[2])); m.s = 1
def pack_(m, far):
    w = lambda p: {"spine_04": .45, "spine_05": .55}; X, Y0, Y1, Z0, Z1 = 9.4, 9.5, 20.0, 107.0, 128.8; c = (0, 15, 118)
    m.grid([[(X, Y1, z), (-X, Y1, z)] for z in (Z1, Z0)], [[m.U("crate", u, v) for u in (0, 1)] for v in (0, 1)], w, c, flat=True)
    for s in (1, -1): m.grid([[(s*X, Y0, z), (s*X, Y1, z)] for z in (Z1, Z0)], [[m.U("plank", u, v) for u in (0, 1)] for v in (0, 1)], w, c, flat=True)
    m.grid([[(X, Y0, Z0), (-X, Y0, Z0)], [(X, Y1, Z0), (-X, Y1, Z0)]], [[m.U("plank", u, v) for u in (0, 1)] for v in (0, .5)], w, c, flat=True)
    if not far: m.grid([[(X, Y0, Z1), (-X, Y0, Z1)], [(X, Y1, Z1), (-X, Y1, Z1)]], [[m.U("plank", u, v) for u in (0, 1)] for v in (0, .5)], w, c, flat=True)
    cy, cz, r, L = 20.0, 132.9, 5.1, 14.2          # rolled fur
    if far:
        m.loft([(-L, cy, cz), (L, cy, cz)], [(r + .5, r + .3)]*2, 4, "roll", w, cap=(0, 0))
        for s in (-1, 1): m.grid([[(s*L, cy, cz + r + .5), (s*L, cy + r, cz)], [(s*L, cy - r, cz), (s*L, cy, cz - r - .5)]], [[m.U("rollend", .5, 0), m.U("rollend", 1, .5)], [m.U("rollend", 0, .5), m.U("rollend", .5, 1)]], w, (0, cy, cz))
        m.grid([[(-2.2, Y1 + 1.5, z), (-7.8, Y1 + 1.5, z)] for z in (121, 109)], [[m.U("lamp", .0, v), m.U("lamp", .5, v)] for v in (0, 1)], w, c); return
    K = [(-L, 4.6), (-13.2, 5.3), (-8.2, 5.2), (-7.5, 4.6), (-5.7, 4.6), (-5, 5.2), (0, 5.4), (5, 5.2), (5.7, 4.6), (7.5, 4.6), (8.2, 5.2), (13.2, 5.3), (L, 4.6)]
    m.loft([(x, cy, cz) for x, _ in K], [(q, q) for _, q in K], 10, "roll", w, vs=[(x + L)/(2*L) for x, _ in K], cap=(0, 0))
    for s in (-1, 1):
        Q = [math.radians(36*i) for i in range(11)]
        m.grid([[(s*(L + d), cy + 4.6*k*math.sin(q), cz + 4.6*k*math.cos(q)) for q in Q] for k, d in ((1, 0), (0, .5))], [[m.U("rollend", .5 + k*.5*math.sin(q), .5 - k*.5*math.cos(q)) for q in Q] for k in (1, 0)], w, (0, cy, cz))
        m.box((s*X, 15, 113.5), (0, 3.6*s, 0), (s*2.6, 0, 0), (0, 0, 4.4), "pouch", w, .9)
    LP = [(121.6, .3), (121.2, 1.2), (119.6, 1.5), (119.3, 2.7), (117.6, 2.5), (114.4, 3.1), (111.2, 2.5), (111.0, 3.1), (109.3, 3.2), (109.2, .1)]; Q = [math.radians(45*i) for i in range(9)]; lc = (-5.0, 22.7)
    m.grid([[(lc[0] + r_*math.sin(q), lc[1] + r_*math.cos(q), z) for q in Q] for z, r_ in LP], [[m.U("lamp", i/8, (121.6 - z)/12.4) for i in range(9)] for z, _ in LP], w, lambda p: (lc[0], lc[1], min(max(p[2], 110.5), 120)))

def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [90.5, 112, 134.5], .9, [-90, -30, 30, 90], [90, 180])
    else: cuirass(m); rope(m)
    fcollar(m, far); pack_(m, far)
    for m.s in (1, -1):
        if far: B.arm(m, [(-4, 1.2), (15, .8), (29, .9)], 4, "sleeve", -9, 28, "arm"); continue
        B.arm(m, [(-6, .1), (2, .35), (9, .45), (15, .5), (20, .35), (23, .4), (23.8, 1.3), (26.6, 1.5), (28, .5)], 10, "sleeve", -9, 28, "arm")
        # leather shoulder piece with fur at both ends; low, so the rifle stock has room
        plate(m, lambda u, v, o: B.arm_pt(lerp(-2.5, 12.2 - 1.8*u*u, v), u*lerp(80, 88, v), o), "shoulder", B.w_arm, lambda p: B.path(B.arm_s(p)),
              [-1, -.66, -.33, 0, .33, .66, 1], [0, .4, .75, 1], lambda u, v: ip([(0, 1.8), (.4, 1.9), (.75, 1.8), (1, 2.5)], v) - .3*abs(u), .4)
    m.s = 1; return m

# ---- pants: trousers, belt with buckle, skirt in two halves, seal-skin tongue front and back, pouch, round bag
def w_skirt(p): k = .62*sst(93, 71, p[2]); t = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*t, "thigh_r": k*(1 - t)}
def panel(m, A, hem, uv, ex, V, far=False, zig=0):
    f = lambda a: 5.8*abs(math.sin(math.radians(a))) + 2.6
    m.grid([[B.torso(a, lerp(95, hem(a) + zig*(-1)**i, v), 1.1 + ex + v*f(a)) for i, a in enumerate(A)] for v in V], [[uv(a, v) for a in A] for v in V], w_skirt, lambda p: (0, 0, p[2]), back=None if far else lambda u, v: m.U("skirt", u, .55 + v*.1))

def pants(lod):
    m = Mesh(); far = lod == 2
    A = [-180, -90, -30, 30, 90, 180] if far else np.linspace(-180, 180, 13); zs = [97, 82] if far else [100, 97, 92, 86, 82]
    m.grid([[B.torso(a, z, -.2 if far else 0) for a in A] for z in zs] + ([] if far else [[(0, .5, 79)]*len(A)]),
           [[m.U("pelvis", abs(a)/180, (100 - z)/21) for a in A] for z in zs] + ([] if far else [[m.U("pelvis", abs(a)/180, 1) for a in A]]), B.w_pel, lambda p: (0, .5, 92), "+p")
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [90, 66, 42] if far else [92, 87, 82, 76, 69, 62, 55, 50, 46, 42]
        m.grid([[B.leg_pt(d, z, 0) for d in D] for z in Z], [[m.U("leg", .5 + d/360, (92 - z)/50) for d in D] for z in Z], B.w_leg, lambda p: B.leg_c(p[2]), "leg")
    m.s = 1; V = [0, 1] if far else [0, .35, .72, 1]; U = lambda a: (90 - abs(abs(a) - 90) - 5)/85          # 0 at the split, 1 at the hip
    for s in (1, -1):
        for back in (0, 1):
            A = [s*(180*back + (1 - 2*back)*x) for x in ((5, 45, 90) if far else (5, 20, 37, 55, 73, 90))]; isl = "skirtf" if s < 0 and not back else "skirt"
            panel(m, A, lambda a: 69.5 + 1.2*U(a), lambda a, v, isl=isl: m.U(isl, U(a), v), .3, V, far, 0 if far else .6)
    for c in (0, 180): panel(m, [c - 20, c + 20] if far else [c - 21, c - 11, c, c + 11, c + 21], lambda a: 80 if far else 72.5 + 8.0*(abs(a - c)/21)**1.1, lambda a, v: m.U("tongue", .5 + (a - c)/42, v), .9, V, far)
    if far: return m
    A = np.linspace(-180, 180, 21)
    m.grid([[B.torso(a, z, o) for a in A] for z, o in ((99.6, .3), (99.5, 2.3), (94.0, 2.5), (93.9, .3))], [[m.U("belt", abs(a)/180, v) for a in A] for v in (0, .05, .95, 1)], B.w_pel, lambda p: (0, 0, p[2]))
    m.box((0, B.torso(0, 96.7, 2.2)[1], 96.7), (4.1, 0, 0), (0, -1.2, 0), (0, 0, 3.5), "buckle", lambda p: {"pelvis": 1.0})
    c, t, o = B.on_belt(-76, 88.6, 3.2); m.box(c, t*4.2, o*3.9, (0, 0, 5.2), "pouch", w_skirt, .9)
    cf, tf, of = B.on_belt(66, 87.4, 2.4); cf = cf + of*3.6; Q = [math.radians(45*i) for i in range(9)]           # round seal-skin bag
    FL = [(7.6, .4), (8.0, 2.3), (6.0, 1.3), (5.2, 1.35), (3.0, 3.4), (-.4, 4.5), (-3.6, 3.9), (-5.6, 1.9), (-6.0, .1)]
    m.grid([[tuple(cf + tf*r*math.cos(q) + of*r*.9*math.sin(q) + np.array([0, 0, dz])) for q in Q] for dz, r in FL], [[m.U("bag", i/8, (8 - dz)/14) for i in range(9)] for dz, r in FL], w_skirt, lambda p: (cf[0], cf[1], min(max(p[2], 85), 93)))
    return m

# ---- gloves: fur cuff, bone plate with rune on the forearm, bone plate on the hand, bare fingertips
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: B.far_hand(m); continue
        B.arm(m, [(24.8, .08), (27.2, .9), (28.4, 2.0), (31.0, 2.1), (31.8, .7), (35.0, .6), (38.5, .55), (41.3, .65), (41.5, -1.6)], 10, "fore", 24.8, 41.4, "f"); B.fist(m, far)
        plate(m, lambda u, v, o: B.arm_pt(lerp(31.2, 40.6, v), u*ip([(0, 72), (1, 78)], v), o), "bracer", lambda p: {"lowerarm_l": 1.0}, lambda p: B.path(B.arm_s(p)),
              [-1, -.5, 0, .5, 1], [0, .5, 1], lambda u, v: ip([(0, 2.4), (.5, 1.7), (1, 1.9)], v), .4)
    m.s = 1; return m

# ---- boots: fur shaft, thick fur cuff, leather foot, four bone claws
def boots(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 11); Z = [(48, 1.4), (7, 1.2)] if far else [(46.5, .4), (40, .9), (33, 1.2), (28, .8), (22, 1.3), (15, 1.4), (11, .5), (6.5, -.5)]
        m.grid([[B.leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (48 - z)/41.5) for d in D] for z, o in Z], B.w_leg, lambda p: B.leg_c(p[2]), "b")
        if not far:
            C2 = np.linspace(-180, 180, 15); fl = [(46.4, -.1, 0), (48.6, 1.5, .1), (47.0, 2.9, .28), (42.0, 3.2, .62), (38.2, 2.8, .95), (38.8, .6, 1)]
            m.grid([[B.leg_pt(d, z + (.8*(-1)**i if v == .95 else 0), o) for i, d in enumerate(C2)] for z, o, v in fl], [[m.U("cuff", .5 + d/360, v) for d in C2] for _, _, v in fl], B.w_leg, lambda p: B.leg_c(min(p[2], 46)))
        F = [B.FOOT[i] for i in (0, 2, 8)] if far else [(y, x, w + (.5 if y < -7 else .15), h + (.7 if y < -7 else .2)) for y, x, w, h in B.FOOT]; Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1
            if q in (91, 269): return (x + s*(w + .5), y*1.03, 0)
            return (x + s*w*math.sin(r), y, 2.0 + (h - 2.0)*max(0, math.cos(r))**.7 if not far else h*max(0, math.cos(r))**.7)
        w = lambda p: {"foot_l": 1 - sst(-5.5, -11, p[1])*.9, "ball_l": sst(-5.5, -11, p[1])*.9}; fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.80); c0 = lambda f: [(f[1], f[0], 1.4)]*len(Q)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[m.U("foot", (11 - f[0])/27.6, fv(q)) for q in Q] for f in F]
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (16.6, p[1]*.8, 2.5))
        if far: continue
        for x, y, dx in ((13.3, -12.6, -.55), (16.0, -15.6, -.2), (19.2, -15.8, .2), (22.0, -12.8, .6)):
            d = nrm((dx, -1, 0)); P = [np.array([x, y, 3.0]) - d*.6, np.array([x, y, 2.9]) + d*1.7, np.array([x, y, .5]) + d*3.7]
            m.loft(P, [(1.25, 1.05), (1.05, .85), (0, 0)], 4, "tusk", w, vs=(.4, .7, 1), cap=(0, 0))
    m.s = 1; return m

PIECES = {"head_g4": head, "armor_g4": armor, "pants_g4": pants, "gloves_g4": gloves, "boots_g4": boots}
LIMIT = {"head_g4": (2400, 150), "armor_g4": (2000, 115), "pants_g4": (1700, 65), "gloves_g4": (950, 45), "boots_g4": (1000, 65)}
