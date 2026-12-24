"""Grade 5 Shogun set of the Rifle hero, "The Catfish Gunner": red lacquer helmet with catfish tail, gold brow piece, whiskers and spyglass;
black jacket with wave plate, bamboo tube, layered shoulder plates and brass kettle pack with umbrella; sash, scale skirt, tied trousers;
scale bracers; shin plates and split-toe socks on wooden sandals. Body, seams and hands: body.py, the face: headshape.py."""
import math
import numpy as np
import body as B, headshape as H
from kit import *

SIZE = dict(
    face=(480, 226), hair=(100, 50), nose=(120, 110), beard=(330, 266), moust=(170, 78), brow=(110, 36), braid=(60, 150), neck=(100, 40),
    helm=(310, 340), brim=(250, 50), guard=(400, 200), gin=(40, 40), gold=(60, 150), medal=(70, 70), wing=(80, 80), spy=(110, 110), lens=(70, 70),
    tfront=(400, 400), tback=(170, 300), sleeve=(150, 190), collar=(200, 36), chest=(340, 200), bamboo=(330, 46), shoulder=(210, 210),
    kettle=(290, 260), dial=(100, 100), pipe=(80, 60), umb=(170, 250), umbend=(80, 80),
    leg=(180, 260), pelvis=(40, 40), belt=(400, 90), knot=(90, 76), sasht=(60, 120), pouch=(110, 110), coil=(110, 130), skirt=(230, 250), tongue=(170, 220),
    fore=(170, 180), fist=(200, 126), palm=(90, 70), finger=(90, 60), bracer=(150, 190), cord=(150, 30),
    boot=(180, 250), shin=(140, 290), foot=(210, 110), wood=(240, 32), wtop=(80, 170), dark=(30, 30)
)

def pack(size, G=17, k=.80, seeds=(3, 5, 1, 7, 9, 11, 13)):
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
rad = math.radians

def plate(m, pt, isl, wf, ref, us, vs, hi, lo, far=False):
    P = lambda u, v: pt(u, v, hi(u, v))
    m.grid([[P(u, v) for u in us] for v in vs], [[m.U(isl, .5 + u/2, v) for u in us] for v in vs], wf, ref)
    if far: return
    loop = [(u, vs[0]) for u in us] + [(us[-1], v) for v in vs[1:]] + [(u, vs[-1]) for u in us[::-1][1:]] + [(us[0], v) for v in vs[::-1][1:]]
    q = [P(u, v) for u in us for v in vs]; c = np.mean(q, axis=0); r = np.array(ref(tuple(c)) if callable(ref) else ref); c = c + (r - c)*.35
    m.grid([[P(*q) for q in loop], [pt(u, v, lo) for u, v in loop]],
           [[m.U(isl, .5 + u*.5, v) for u, v in loop], [m.U(isl, .5 + u*.4875, .5 + (v - .5)*.975) for u, v in loop]], wf, tuple(c), flat=True)
def disc(m, c, d, r, h, n, isl, wf, up=(0, 0, 1), rim=.8):
    """A round flat knob: centre c, direction d, radius r, height h."""
    c, d = np.array(c, float), nrm(d); a = nrm(np.array(up, float) - d*np.dot(up, d)); b = np.cross(a, d); Q = [2*math.pi*i/n for i in range(n + 1)]
    R = lambda k, e: [tuple(c + d*e + a*r*k*math.cos(q) + b*r*k*math.sin(q)) for q in Q]; U = lambda k: [m.U(isl, .5 + .5*k*math.sin(q), .5 - .5*k*math.cos(q)) for q in Q]
    m.grid([R(1, 0), R(1, h*.7), R(rim, h), R(0, h*1.05)], [U(1), U(.96), U(rim), U(0)], wf, tuple(c - d*r))

# ---- helmet: red dome with brim, stepped neck guard, catfish tail, gold brow piece, whiskers, side plates, spyglass
HS = [(163, 13.1, -11.8, 15.8), (165, 13.0, -11.7, 15.7), (169.5, 12.9, -11.5, 15.4), (172.6, 11.9, -10.3, 14.2), (175.4, 9.7, -8.0, 11.7), (177.5, 6.3, -4.6, 7.9), (178.6, 3.0, -1.4, 4.4)]
def dome(a, z, o=0): w, f, b = (smooth(HS, z, k) for k in (1, 2, 3)); return H.sec(a, w + o, f - o, b + o) + (z,)
def rim(a): return ip([(0, 166.4), (58, 166.0), (74, 164.6), (180, 164.6)], abs(a))
GA = 66            # front edge of the neck guard, degrees from the face
GR = [(166.0, -2.2, 0), (159.2, .5, .25), (159.7, -.7, .255), (152.9, 2.3, .5), (153.4, 1.1, .505), (146.6, 4.3, .75), (147.1, 3.1, .755), (140.4, 6.5, 1)]       # z, offset, v
def gpt(a, z, o, v): k = min(1, abs(180 - a)/(180 - GA)); return H.sec(a, 13.1 + o, -11.8 - .5*o, 15.7 + .85*o) + (z + 2.6*v*k**1.6,)
DK = [("spine_05", 135.5), ("neck_01", 141.0), ("neck_02", 146.0), ("head", 151.0)]
def w_guard(p):
    z = p[2]
    if z >= DK[-1][1]: return {"head": 1.0}
    for (a, za), (b, zb) in zip(DK, DK[1:]):
        if z <= zb: t = max(0, (z - za)/(zb - za)); return {a: 1 - t, b: t}
def guard(m, far):
    A = list(np.linspace(GA, 360 - GA, 5 if far else 12)); rows = [GR[0], GR[-1]] if far else GR; U = lambda a: .015 + .97*(a - GA)/(360 - 2*GA)
    m.grid([[gpt(a, z, o, v) for a in A] for z, o, v in rows], [[m.U("guard", U(a), v) for a in A] for z, o, v in rows], w_guard, lambda p: (0, 1.5, p[2]))
    for a, i in ((GA, GA - 2), (360 - GA, 362 - GA)):       # the front edges close to the cheek
        s = 1 if a < 180 else -1; m.grid([[gpt(a, z, o, v), H.sec(i, 10.4, -9.0, 9) + (gpt(a, z, o, v)[2],)] for z, o, v in rows], [[m.U("gin", 0, v), m.U("gin", 1, v)] for z, o, v in rows], w_guard, (s*13, 12, 153), flat=True)
    z, o, v = GR[-1]; m.grid([[gpt(a, z, o, v) for a in A], [H.sec(a, 7.0, -4, 8.6) + (142.4,) for a in A]], [[m.U("gin", U(a), w) for a in A] for w in (.6, 1)], w_guard, (0, 1.5, 152))        # underside, down into the collar
# rings from the rim to the tips of the tail: front point y, z, back point y, z, half width
HR = [(-11.7, 166.4, 15.7, 164.6, 13.1), (-11.3, 169.8, 15.9, 169.0, 12.9), (-9.2, 173.6, 15.5, 172.8, 12.0), (-5.6, 177.2, 14.6, 176.0, 10.4), (-1.0, 180.6, 14.0, 178.4, 8.7), (3.9, 183.8, 14.9, 180.6, 7.3),
      (9.0, 187.0, 17.6, 183.2, 6.9), (14.2, 190.0, 21.0, 186.5, 8.6), (19.4, 192.8, 24.2, 190.0, 12.0), (25.6, 195.4, 26.6, 193.6, 16.2)]
HV = [0] + list(np.cumsum([(math.hypot(a[0] - b[0], a[1] - b[1]) + math.hypot(a[2] - b[2], a[3] - b[3]))/2 for a, b in zip(HR, HR[1:])])); HL = HV[-1]
_R = [(i,) + h for i, h in enumerate(HR)]
def hpt(a, j, far=False):
    if j == 0: return dome(a, rim(a if a <= 180 else a - 360), .2 + .3*far)
    q = rad(a); u = sp(math.sin(q), .84); l = j - ip([(5, 0), (7, .4), (8, 1.0), (9, 1.9)], j)*(1 - abs(u))**1.1; k = 0 if far and j == 9 else sp(math.cos(q), .8)*ip([(6, 1), (7, .85), (8, .58), (9, .24)], j)
    fy, fz, by, bz = (smooth(_R, l, c) for c in (1, 2, 3, 4)); return (u*smooth(_R, j, 5), (fy + by)/2 + (fy - by)/2*k, (fz + bz)/2 + (fz - bz)/2*k)
def crown(m, far):
    A = [0, 48, 90, 180, 270, 312, 360] if far else [22.5*i for i in range(17)]; J = [0, 3, 6, 9] if far else range(10); U = lambda a: a/180 if a <= 180 else 2 - a/180
    def ref(p): y, z = min((((h[0] + h[2])/2, (h[1] + h[3])/2) for h in HR), key=lambda q: math.hypot(q[0] - p[1], q[1] - p[2])); return (p[0]*.6, y, z - 1)
    m.grid([[hpt(a, j, far) for a in A] for j in J], [[m.U("helm", U(a), 1 - HV[j]/HL) for a in A] for j in J], HEAD, ref)
    if not far: B_ = [270, 292.5, 315, 337.5, 0, 22.5, 45, 67.5, 90]; m.grid([[hpt(a, 9) for a in B_], [hpt(180 - a, 9) for a in B_]], [[m.U("helm", .1, v) for a in B_] for v in (.01, 0)], HEAD, lambda p: (p[0]*.8, p[1] - 10, p[2] - 9))
def helmet(m, far):
    A = [-66, 0, 66] if far else [-66, -52, -36, -18, 0, 18, 36, 52, 66]; e = lambda a: 1.2 + 2.2*math.cos(rad(a))
    R = [(lambda a: dome(a, 168.0, .1), 0), (lambda a: H.sec(a, 13 + e(a), -11.7 - e(a), 15.7) + (165.0,), .82)] + ([] if far else [(lambda a: H.sec(a, 12.9 + e(a), -11.6 - e(a), 15.7) + (164.4,), .97), (lambda a: H.sec(a, 11, -9.8, 14) + (165.4,), 1)])
    m.grid([[f(a) for a in A] for f, v in R], [[m.U("brim", .5 + a/132, v) for a in A] for f, v in R], HEAD, (0, 0, 166.4))
    guard(m, far); crown(m, far)
    for m.s in (1, -1):
        if far: m.loft([dome(30, 167.4, .6), (18.2, -4, 162.6), (19.8, 9, 165.6)], [(0, 0), (1.05, 1.05), (0, 0)], 3, "gold", HEAD, vs=(.1, .5, .9), cap=(0, 0)); continue
        W = cat([dome(20, 168.9, .5), (9.6, -12.9, 167.9), (14.6, -10.2, 165.4), (18.4, -4.6, 162.6), (20.2, 1.8, 161.8), (20.1, 7.4, 164.0), (18.6, 10.6, 167.2)], 8)
        m.loft(list(W) + [W[-1] + (W[-1] - W[-2])*.12], [(r, r) for r in (1.05, 1.0, .95, .9, .85, .8, .75, .66, 0)], 5, "gold", HEAD, cap=(0, 0))
        m.loft([dome(8, 169.4, .3), dome(28, 171.6, .5), dome(45, 175.2, .6), (8.4, -1.6, 180.2), (10.2, 2.4, 185.4)], [(.8, 1.25), (.8, 1.35), (.75, 1.3), (.65, 1.15), (.3, .35)], 4, "gold", HEAD, up=(.15, -1, .3), flat=True)
        d = np.array(dome(68, 167.6, 0)); r = nrm((.90, .30, .30)); f = nrm((.32, -.94, 0)); f = nrm(f - r*f.dot(r)); q = np.cross(f, r); q = q if q[2] > 0 else -q; c = d + r*1.9
        m.box(c, r*2.7, f*1.1, q*2.7, "wing", HEAD, .88); m.grid([[tuple(c - r*2.7 + q*k*2.7), tuple(c + r*2.7 + q*k*2.7)] for k in (1, -1)], [[m.U("wing", x, y) for x in (0, 1)] for y in (0, 1)], HEAD, tuple(c + f*3))
    m.s = 1
    if not far: disc(m, dome(0, 169.6, -.5), (0, -1, .12), 2.3, 2.0, 8, "medal", HEAD, rim=.72)
    a, b = np.array([10.4, -4.4, 175.4]), np.array([11.2, -14.6, 176.4]); d = nrm(b - a)
    if far: m.loft([a, b], [(2.0, 2.0), (2.5, 2.5)], 3, "spy", HEAD, cap=(0, 0)); return
    K = [(0, 1.6), (.36, 1.6), (.37, 2.0), (.72, 2.0), (.73, 2.55), (1, 2.55), (1.0, 2.0)]; m.loft([a + (b - a)*t + d*(.001*i) for i, (t, _) in enumerate(K)], [(r, r) for _, r in K], 8, "spy", HEAD, vs=[t*.94 if i < 6 else 1 for i, (t, _) in enumerate(K)], cap=(1, 0), flat=False)
    Q = [2*math.pi*i/8 for i in range(9)]; x = nrm(np.cross(d, (0, 0, 1))); y = np.cross(x, d); c = b + d*.01; m.grid([[tuple(c + x*2.05*k*math.cos(q) + y*2.05*k*math.sin(q)) for q in Q] for k in (1, 0)], [[m.U("lens", .5 + .5*k*math.cos(q), .5 - .5*k*math.sin(q)) for q in Q] for k in (1, 0)], HEAD, tuple(a))
    m.loft([dome(52, 171.5, -.4), a + (b - a)*.3], [(.7, .9), (.6, .8)], 4, "gold", HEAD, up=(0, 1, 0), cap=(0, 0))          # hinge arm

def skin(m, far):
    A = [-72, -30, 30, 72] if far else [-80, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 80]
    Z = [167, 158, 149.5] if far else [166.8, 164.6, 162.8, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + H.arc(a)/H.SMAX/2, (H.Z0 - z)/(H.Z0 - H.Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
def head(lod):       # the back of the head and the ears lie under the neck guard
    m = Mesh(); far = lod == 2; skin(m, far); H.nose(m, far); H.beard(m, far); helmet(m, far)
    if not far: H.neck(m)
    for m.s in (1, -1):
        H.moustache(m, far)
        if not far: H.brow(m); H.braid(m)
    m.s = 1; return m

# ---- armor: jacket, wave plate, bamboo tube, shoulder plates, kettle pack
def cuirass(m):
    Z = [(93, .5), (98, .6), (103, .6), (108, .7), (114, .85), (120, .95), (125, .95), (129, .85), (132.5, .75), (135.5, .6), (138, .45), (141, .4), (145, .4)]
    for A, f in (([-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], lambda a, z: B.tuv(m, a, z)),
                 ([90, 112, 134, 157, 180], lambda a, z: m.U("tback", (180 - a)/90, (B.ZT - z)/(B.ZT - B.ZB))),
                 ([270, 248, 226, 203, 180], lambda a, z: m.U("tback", (a - 180)/90, (B.ZT - z)/(B.ZT - B.ZB)))):
        m.grid([[B.torso(a, z, o) for a in A] for z, o in Z], [[f(a, z) for a in A] for z, o in Z], B.w_tor, lambda p: (0, 0, p[2]), "+t")
def chest_z(u): return 126.8 + 4.6*abs(u)**1.6, 117.2 - 5.2*abs(u)**1.3       # upper and lower edge of the wave plate
CA = 60
def chest(m): plate(m, lambda u, v, o: B.torso(CA*u, lerp(*chest_z(u), v), o), "chest", B.w_tor, lambda p: (0, 0, p[2]), [-1, -.75, -.5, -.25, 0, .25, .5, .75, 1], [0, .5, 1], lambda u, v: 2.3 - .5*abs(u)**3, .6)
def bamboo(m):       # from his right shoulder to his left hip
    m.s = -1; A = np.linspace(-90, 58, 13)
    m.grid([[B.strap_pt(a, d, o) for a in A] for d, o in ((2.2, .5), (1.75, 2.9), (0, 3.9), (-1.75, 2.9), (-2.2, .5))], [[m.U("bamboo", i/12, v) for i in range(13)] for v in (0, .2, .5, .8, 1)], B.w_tor, lambda p: (0, 0, p[2])); m.s = 1
def collar(m):
    A = np.linspace(20, 340, 11); R = [(138.4, 9.0, 8.4), (141.6, 8.3, 7.9), (144.2, 8.5, 8.1)]; h = lambda a, z: z - 2.0*max(0, math.cos(rad(a)))
    m.grid([[(w*math.sin(rad(a)), 1.9 - d*math.cos(rad(a)), h(a, z)) for a in A] for z, w, d in R[::-1]], [[m.U("collar", (180 - abs(180 - a))/180, v) for a in A] for v in (0, .5, 1)], lambda p: {"neck_01": .5, "spine_05": .5}, (0, 1.9, 141), back=lambda u, v: m.U("collar", .9, v))
LAP = [(70, 140.0), (54, 137.6), (38, 134.4), (21, 130.4), (6, 126.6), (-6, 123.6)]       # middle line of a collar band: angle, height
def lapels(m):          # two folded cloth bands crossing at the chest, his left one on top; painted on the jacket front
    for s, h in ((-1, 0), (1, .35)):
        P = [np.array((a/90*26, z)) for a, z in LAP]; rows = [[], [], []]
        for i, p in enumerate(P):
            d = nrm(P[min(i + 1, 5)] - P[max(i - 1, 0)]); n = np.array([-d[1], d[0]])
            for q, k in zip(rows, (-2.2, -1.5, 2.2)): e = p + n*k; q.append((s*e[0]/26*90, e[1]))
        m.grid([[B.torso(a, z, o) for a, z in q] for q, o in zip(rows, (.5, 1.75 + h, .7))], [[B.tuv(m, a, z) for a, z in q] for q in rows], B.w_tor, lambda p: (0, 0, p[2]))
def shoulder(m, far):       # four lames; the right one is low and slim, so the rifle stock has room
    L = m.s > 0; s0, s1, o0, st = (-3.6, 14.2, 1.7, 1.15) if L else (-.5, 12.6, .95, .7); ref = lambda p: B.path(B.arm_s(p)); w = lambda p: B.w_arm(p)
    if far: plate(m, lambda u, v, o: B.arm_pt(lerp(s0, s1, v), 74*u, o), "shoulder", w, ref, [-1, 0, 1], [0, 1], lambda u, v: o0 + .7 + .8*v, 0, True); return
    rows = []
    for i in range(4): rows += [(i/4 + .008*(i > 0), o0 + .12*i), ((i + 1)/4, o0 + .12*i + st)]
    if L: rows = [(0, o0 + 1.3), (.06, o0 + .2)] + rows[1:]
    plate(m, lambda u, v, o: B.arm_pt(lerp(s0, s1 - 1.2*u*u, v), u*lerp(70, 78, v), o + .35*abs(u)*(1 + L)), "shoulder", w, ref, [-1, -.6, -.2, .2, .6, 1], [v for v, _ in rows], lambda u, v: ip(rows, v), .3)
KC, KR = (0, 14.2, 116.4), 10.3
def pack_(m, far):
    w = lambda p: {"spine_04": .45, "spine_05": .55}; x0, y0, z0 = KC
    R = [(1, 0), (.55, 0), (-.55, 0), (-1, 0)] if far else [(.97, 0), (.82, 0), (.5, 0), (.14, 0), (.13, .55), (-.10, .55), (-.11, 0), (-.5, 0), (-.82, 0), (-1, 0)]; Q = [-110, -37, 37, 110] if far else np.linspace(-112, 112, 11)
    m.grid([[((KR*1.03*math.sqrt(1 - h*h) + e)*math.sin(rad(q)), y0 + (KR*.97*math.sqrt(1 - h*h) + e)*math.cos(rad(q)), z0 + KR*h) for q in Q] for h, e in R], [[m.U("kettle", .5 + q/224, (1 - h)/2) for q in Q] for h, e in R], w, KC)
    n = nrm((0, .93, .37)); c = np.array([0, y0 + KR*.97*.927 - .5, z0 + KR*.375])
    if far: m.grid([[tuple(c + n*2.4 + np.array([x*3.2, -.37*z*3.2, .93*z*3.2])) for x in (1, -1)] for z in (1, -1)], [[m.U("dial", .12 + .76*u, .12 + .76*v) for u in (0, 1)] for v in (0, 1)], w, KC)
    else: disc(m, c, n, 3.5, 1.3, 10, "dial", w)
    uy, uz, L, r = 16.6, 132.4, 13.6, 3.9
    if far:
        m.loft([(-L, uy, uz), (L, uy, uz)], [(r + .5, r + .3)]*2, 4, "umb", w, cap=(0, 0))
        for s in (-1, 1): m.grid([[(s*L, uy, uz + r + .5), (s*L, uy + r, uz)], [(s*L, uy - r, uz), (s*L, uy, uz - r - .5)]], [[m.U("umbend", .5, 0), m.U("umbend", 1, .5)], [m.U("umbend", 0, .5), m.U("umbend", .5, 1)]], w, (0, uy, uz))
    else:
        K = [(-L, 3.5), (-12.3, 4.0), (-6.6, 3.9), (-5.2, 3.45), (0, 4.0), (5.2, 3.45), (6.6, 3.9), (12.3, 4.0), (L, 3.5)]
        m.loft([(x, uy, uz) for x, _ in K], [(q, q) for _, q in K], 9, "umb", w, vs=[(x + L)/(2*L) for x, _ in K], cap=(0, 0)); Q = [rad(40*i) for i in range(10)]
        for s, e in ((-1, 4.0), (1, 2.6)):
            m.grid([[(s*(L - .5*(1 - k)), uy + 3.5*k*math.sin(q), uz + 3.5*k*math.cos(q)) for q in Q] for k in (1, 0)], [[m.U("umbend", .5 + k*.5*math.sin(q), .5 - k*.5*math.cos(q)) for q in Q] for k in (1, 0)], w, (0, uy, uz))
            m.loft([(s*(L - .8), uy, uz), (s*(L + e), uy, uz)], [(.95, .95)]*2, 5, "wood", w)
        LP = [(125.8, 4.6), (127.2, 4.4), (127.9, 1.5), (129.2, .0)]; Q = [rad(45*i) for i in range(9)]
        m.grid([[(a*math.sin(q), y0 + a*math.cos(q), z) for q in Q] for z, a in LP], [[m.U("pipe", i/8, v) for i in range(9)] for v in (.6, .3, .2, .1)], w, (0, y0, 125))
    for s in (1, -1):
        a, b = np.array([s*5.4, 18.6, 121.4]), np.array([s*10.2, 21.6, 127.6]); d = nrm(b - a)
        if far: m.loft([a, b], [(1.9, 1.9), (2.3, 2.3)], 3, "pipe", w, up=(0, 1, 0), vs=(0, .8), cap=(0, 0))
        else: m.loft([a, b - d*1.3, b - d*1.2, b, b + d*.02], [(1.75, 1.75), (1.75, 1.75), (2.2, 2.2), (2.2, 2.2), (1.5, 1.5)], 7, "pipe", w, up=(0, 1, 0), vs=(0, .5, .55, .75, .9), cap=(0, 1))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [90.5, 122, 134.5, 143], .9, [-90, -30, 30, 90], [90, 180])
    else: cuirass(m); chest(m); bamboo(m); collar(m); lapels(m)
    pack_(m, far)
    for m.s in (1, -1):
        shoulder(m, far)
        if far: B.arm(m, [(-9, .6), (15, 1.3), (29, .7)], 4, "sleeve", -9, 28, "arm")
        else: B.arm(m, [(-7, -2.6), (-2, -.9), (4, .3), (10, .7), (14.4, 1.6), (17.4, 1.3), (18.7, .1), (20.3, .1), (23, .55), (26.4, 1.15), (28, .2)], 10, "sleeve", -9, 28, "arm")
    m.s = 1; return m

# ---- pants: tied trousers, sash with knot, scale skirt, pouch, coiled cord
def w_skirt(p): k = .62*sst(93, 71, p[2]); t = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*t, "thigh_r": k*(1 - t)}
def panel(m, A, top, hem, uv, ex, V, far=False, bk="skirt"):
    f = lambda a: 5.4*abs(math.sin(rad(a))) + 2.6
    m.grid([[B.torso(a, lerp(top, hem(a), v), 1.1 + ex + v*f(a) - (.9 if v > .785 and bk == "skirt" else 0)) for a in A] for v in V], [[uv(a, v) for a in A] for v in V], w_skirt, lambda p: (0, 0, p[2]), back=None if far else lambda u, v: m.U("dark", u, v))
LO = [(42, 0), (49.4, 0), (51, .5), (53.4, 1.9), (57, 2.6), (63, 2.8), (69, 2.4), (76, 1.3), (83, .2), (92, 0)]       # how loose the trousers are
def pants(lod):
    m = Mesh(); far = lod == 2
    if far: A = [-180, -90, -30, 30, 90, 180]; m.grid([[B.torso(a, z, o) for a in A] for z, o in ((101.5, 1.9), (91.8, 3.7))], [[m.U("belt", abs(a)/180, v) for a in A] for v in (.05, .95)], B.w_pel, lambda p: (0, 0, p[2]))
    else:
        A = np.linspace(-180, 180, 13); zs = [100, 97, 92, 86, 82]
        m.grid([[B.torso(a, z, 0) for a in A] for z in zs] + [[(0, .5, 79)]*len(A)], [[m.U("pelvis", abs(a)/180, (100 - z)/21) for a in A] for z in zs] + [[m.U("pelvis", abs(a)/180, 1) for a in A]], B.w_pel, lambda p: (0, .5, 92), "+p")
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [90, 58, 42] if far else [92, 83, 76, 69, 62, 56.5, 53, 50.7, 49, 42]
        m.grid([[B.leg_pt(d, z, ip(LO, z)) for d in D] for z in Z], [[m.U("leg", .5 + d/360, (92 - z)/50) for d in D] for z in Z], B.w_leg, lambda p: B.leg_c(p[2]), "leg")
    m.s = 1; V = [0, 1] if far else [0, .4, .78, .79, 1]; U = lambda a: (90 - abs(abs(a) - 90) - 5)/85          # 0 at the split, 1 at the hip
    for s in (1, -1):
        for back in (0, 1): panel(m, [s*(180*back + (1 - 2*back)*x) for x in ((5, 45, 90) if far else (5, 20, 37, 55, 73, 90))], 95, lambda a: 69.5, lambda a, v: m.U("skirt", U(a), v), .3, V, far)
    for c in (0, 180): panel(m, [c - 20, c + 20] if far else [c - 21, c - 10.5, c, c + 10.5, c + 21], 95, lambda a: 74.5 - 1.2*(1 - (abs(a - c)/21)**2), lambda a, v: m.U("tongue", .5 + (a - c)/42, v), 1.1, [0, 1] if far else [0, .5, 1], far, "t")
    if far: return m
    A = np.linspace(-180, 180, 19); W = [(102.4, .5, 0), (102.0, 1.7, .05), (98.4, 2.1, .4), (95.0, 2.4, .72), (92.0, 3.1, .97), (91.8, .8, 1)]
    m.grid([[B.torso(a, z, o) for a in A] for z, o, v in W], [[m.U("belt", abs(a)/180, v) for a in A] for z, o, v in W], B.w_pel, lambda p: (0, 0, p[2]))
    m.box((0, B.torso(0, 96.6, 1.8)[1], 96.6), (3.5, 0, 0), (0, -1.9, 0), (0, 0, 3.1), "knot", lambda p: {"pelvis": 1.0}, .8)
    for a0, a1, s in ((-3, -17, -1), (3, 17, 1)):       # short ends of the sash, lying on the skirt
        E = lambda v, x: B.torso(lerp(a0, a1, v) + x*lerp(5, 8, v), lerp(95.5, 82.5, v) - 1.4*x*s*v, 3.6 + 2.0*v)
        m.grid([[E(v, x) for x in (-1, 1)] for v in (0, .5, 1)], [[m.U("sasht", .5 + x*.5, v) for x in (-1, 1)] for v in (0, .5, 1)], w_skirt, lambda p: (0, 0, p[2]), back=lambda u, v: m.U("sasht", u, v))
    c, t, o = B.on_belt(-72, 88.8, 2.9); m.box(c, t*3.9, o*3.6, (0, 0, 4.8), "pouch", w_skirt, .88)
    c, t, o = B.on_belt(66, 87.4, 3.0); o = nrm(o + np.array([0, 0, .12])); q = nrm(np.array([0, 0, 1]) - o*o[2]); Q = [2*math.pi*i/10 for i in range(11)]          # coiled cord, one low solid shape
    R = [(1, -.6), (1, 1.5), (.78, 2.4), (.45, 2.3), (0, 1.2)]; m.grid([[tuple(c + o*h + t*4.1*k*math.sin(x) + q*5.4*k*math.cos(x)) for x in Q] for k, h in R], [[m.U("coil", .5 + .5*k*u*math.sin(x), .5 - .5*k*u*math.cos(x)) for x in Q] for (k, h), u in zip(R, (1, .95, .9, 1, 1))], w_skirt, tuple(c - o*3))
    return m

# ---- gloves: black fingerless gloves, scale plate on the forearm, cord round the left wrist
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: B.far_hand(m); continue
        B.arm(m, [(24.8, .08), (28, .4), (32.5, .5), (37, .5), (41.3, .65), (41.5, -1.6)], 10, "fore", 24.8, 41.4, "f"); B.fist(m, far)
        plate(m, lambda u, v, o: B.arm_pt(lerp(26.4 - 1.0*(1 - u*u), 37.4, v), u*ip([(0, 70), (1, 74)], v), o), "bracer", lambda p: {"lowerarm_l": 1.0}, lambda p: B.path(B.arm_s(p)),
              [-1, -.5, 0, .5, 1], [0, .5, 1], lambda u, v: ip([(0, 2.4), (.5, 1.7), (1, 1.6)], v), .3)
    m.s = 1
    if not far: D = np.linspace(-180, 180, 11); m.grid([[B.arm_pt(s, d, o) for d in D] for s, o in ((37.6, .3), (37.8, 1.5), (40.2, 1.5), (40.4, .3))], [[m.U("cord", .5 + d/360, v) for d in D] for v in (0, .1, .9, 1)], B.w_arm, lambda p: B.path(B.arm_s(p)))
    return m

# ---- boots: black shaft, scale shin plate, split-toe sock sitting in a wooden sandal; the sole stays at height 0
SA = [(-3.8, 11.3), (3.4, 11.3), (4.9, 9.4), (7.2, -13.6), (5.4, -17.1), (-2.0, -17.1), (-4.6, -14.2), (-5.4, 9.4)]       # outline of the sandal round x = 16.2
def boots(lod):
    m = Mesh(); far = lod == 2; w = lambda p: {"foot_l": 1 - sst(-5.5, -11, p[1])*.9, "ball_l": sst(-5.5, -11, p[1])*.9}
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [(48, 1.4), (5.5, 1.0)] if far else [(46.6, -.1), (48.0, .9), (44, 1.0), (36, .9), (28, .7), (20, .8), (14, 1.0), (10.5, .6), (6, -.4)]
        m.grid([[B.leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (48 - z)/41.5) for d in D] for z, o in Z], B.w_leg, lambda p: B.leg_c(p[2]), "b")
        if not far: plate(m, lambda u, v, o: B.leg_pt(u*ip([(0, 38), (.12, 56), (.5, 60), (1, 56)], v), lerp(50.4 - 2.2*u*u, 13.6 + .8*u*u, v), o), "shin", B.w_leg, lambda p: B.leg_c(p[2]),
                          [-1, -.5, 0, .5, 1], [0, .12, .4, .72, 1], lambda u, v: ip([(0, 2.6), (.12, 2.5), (.4, 2.1), (.72, 1.8), (1, 2.3)], v) + .4*(1 - abs(u)), .4)
        F = [B.FOOT[i] for i in (0, 2, 8)] if far else [(y*.96, x, k - .35, h) for y, x, k, h in B.FOOT]; Q = [0, 90, 270, 360] if far else [0, 24, 55, 90, 270, 305, 336, 360]
        def fp(f, q):
            y, x, k, h = f; r = rad(min(q, 360 - q)); s = 1 if q <= 180 else -1; h += .4 - (1.5*sst(-11, -15, y) if q in (0, 360) and not far else 0); return (x + s*k*math.sin(r), y, 2.2 + (h - 2.2)*max(0, math.cos(r))**.7)
        fv = lambda q: min(q, 360 - q)/90; c0 = lambda f: [(f[1], f[0], 2.0)]*len(Q)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[m.U("foot", (11 - f[0])/27.6, fv(q)) for q in Q] for f in F]
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (16.6, p[1]*.8, 2.0))
        O = [(4.6, 11.3), (6.9, -17.1), (-4.4, -17.1), (-5.0, 11.3)] if far else SA; O = O + O[:1]; L = np.concatenate([[0], np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(O, O[1:])])]); P = lambda k, z: [(16.2 + 1 + (x - 1)*k, (y + 3)*k - 3, z) for x, y in O]; T = lambda k: [m.U("wtop", .5 + (x - 1)*k/13, .5 - (y + 3)*k/28.6) for x, y in O]
        m.grid([P(1, 3.0), P(1, 0)], [[m.U("wood", l/L[-1], v) for l in L] for v in (0, 1)], w, (17, -3, 1.5), flat=True)
        for z in ((3.0,) if far else (3.0, 0)): m.grid([P(1, z), P(0, z)], [T(1), T(0)], w, (17, -3, 1.5), flat=True)
    m.s = 1; return m

PIECES = {"head_g5": head, "armor_g5": armor, "pants_g5": pants, "gloves_g5": gloves, "boots_g5": boots}
LIMIT = {"head_g5": (2400, 150), "armor_g5": (2000, 115), "pants_g5": (1700, 65), "gloves_g5": (950, 45), "boots_g5": (1000, 65)}
