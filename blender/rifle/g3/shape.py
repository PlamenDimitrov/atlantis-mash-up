"""Grade 3 Ember set of the Rifle hero: black iron welder-forge helmet with glowing orange visor and crimson neck drape,
crimson tunic with diagonal black iron chest plate, big 2-tier right pauldron and round bronze stove backpack with glowing grate & chimney,
split leather apron & crimson coat-tail with tongs, pouch and glowing ember flasks, iron-plated crimson gauntlets, and iron-plated boots with glowing ember soles.
Body, seams and hands: body.py, the face: headshape.py."""
import math
import numpy as np
import body as B, headshape as H
from kit import *

SIZE = dict(
    face=(480, 226), hair=(150, 70), nose=(120, 110), beard=(330, 266), beardback=(70, 50), moust=(170, 78), brow=(110, 36), braid=(60, 150), neck=(190, 60),
    helm=(320, 240), crest=(190, 44), visor=(220, 110), glass=(180, 60), drape=(220, 140),
    tfront=(420, 420), tback=(180, 330), sleeve=(140, 170), collar=(110, 36), chest=(220, 170),
    paul=(260, 220), lame=(180, 96), strap=(360, 40),
    stove=(300, 220), grate=(150, 120), pipe=(120, 140),
    leg=(180, 260), pelvis=(60, 60), belt=(420, 42), buckle=(90, 78), pouch=(120, 120),
    apron=(220, 240), skback=(280, 240), tongs=(70, 190), flask=(110, 140),
    fore=(150, 160), fist=(180, 116), palm=(90, 70), finger=(90, 50), bracer=(170, 200),
    boot=(170, 250), cuff=(170, 96), foot=(200, 130), greave=(170, 230), dark=(30, 30)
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

# ---- helmet: black iron dome with central ridge, raised orange-slit welder visor, crimson neck drape
HS = [(150, 13.8, -12.6, 16.5), (154, 13.8, -12.6, 16.4), (159, 13.8, -12.5, 16.2), (165.5, 13.6, -12.0, 16.0),
      (169.5, 13.2, -11.4, 15.6), (173.0, 11.8, -10.0, 14.1), (175.8, 9.1, -7.4, 11.2), (177.6, 5.4, -3.7, 7.0), (178.4, .1, 1.2, 1.4)]
_h = [0]
for p, q in zip(HS[::-1], HS[::-1][1:]): _h.append(_h[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
HL = _h[-1]
hy = lambda z: float(np.interp(z, [r[0] for r in HS], _h[::-1]))
def low(a): return ip([(0, 165.4), (15, 165.0), (42, 164.6), (56, 163.2), (62, 157.0), (70, 154.5), (90, 153.8), (125, 153.2), (155, 152.6), (180, 152.4)], abs(a))
def flare(a, z):
    b = abs(a)
    return ip([(0, 1.6), (42, 1.5), (56, 1.1), (64, 2.2), (85, 3.2), (125, 3.8), (180, 4.3)], b) * (1 - min(1, max(0, z - low(a)) / ip([(0, 2.4), (56, 2.6), (68, 6.5), (180, 7.5)], b)))**1.5
def hpt(a, z): w, f, b = (smooth(HS, z, k) for k in (1, 2, 3)); o = flare(a, z); return H.sec(a, w + o, f - o, b + o) + (z,)
def cr(t, r): q = math.radians(t); return (1.5 - r*math.cos(q), 164.4 + r*math.sin(q))

def helm(m, far):
    h = [0, 56, 70, 120, 180] if far else [0, 14, 30, 44, 56, 62, 70, 88, 110, 136, 160, 180]
    A = [-a for a in h[:0:-1]] + h; u = lambda a: abs(a)/180
    rows = [low, lambda a: 170] if far else [low] + [lambda a, k=k: lerp(low(a), 168.5, k) for k in (.25, .6)] + [lambda a, z=z: z for z in (168.5, 172.0, 175.0, 177.2)]
    m.grid([[hpt(a, f(a)) for a in A] for f in rows] + [[(0, 1.3, 178.4)]*len(A)],
           [[m.U("helm", u(a), hy(f(a))/HL) for a in A] for f in rows] + [[m.U("helm", u(a), 0) for a in A]], HEAD, lambda p: (0, 1, min(p[2], 168)))
    if not far:
        m.grid([[hpt(a, low(a)) for a in A], [H.head_pt(a, low(a) + (2.4 if abs(a) > 60 else .8), -1.0) for a in A]],
               [[m.U("dark", .5, .5)]*len(A)]*2, HEAD, lambda p: (0, 1, p[2] + 12), flat=True)
    # central iron ridge running over the crown from visor to back brim
    T = [48, 95, 142, 176] if far else list(np.linspace(48, 176, 9)); n = len(T); v = lambda i: i/(n - 1)
    if far:
        m.grid([[(X, *cr(t, r)) for t in T] for X, r in ((1.6, 13.0), (0, 16.5), (-1.6, 13.0))],
               [[m.U("crest", v(i), k) for i in range(n)] for k in (.1, .5, .9)], HEAD, (0, 1.5, 164.4), flat=True)
    else:
        P = [(2.0, 12.6, 0), (1.3, 15.6, .35), (-1.3, 15.6, .65), (-2.0, 12.6, 1)]
        for a, b in zip(P, P[1:]):
            m.grid([[(X, *cr(t, r)) for t in T] for X, r, _ in (a, b)],
                   [[m.U("crest", v(i), k) for i in range(n)] for _, _, k in (a, b)], HEAD, (0, 1.5, 164.4), flat=True)
        for t in (48, 176):
            m.grid([[(X, *cr(t, r)) for X in (1.6, -1.6)] for r in (12.6, 15.6)],
                   [[m.U("crest", .04, k) for k in (.3, .7)] for _ in (0, 1)], HEAD, (0, *cr(t + (8 if t < 90 else -8), 14)), flat=True)
    # raised welder/forge visor pitched forward on the brow with a wide glowing orange glass slit
    V_A = [-38, 0, 38] if far else [-42, -28, -14, 0, 14, 28, 42]
    def vpt(a, r_out, z):
        q = math.radians(a)
        x = (12.8 + r_out) * math.sin(q)
        y = -3.4 - (10.2 + r_out * 1.1) * math.cos(q)
        return (x, y, z)
    VPROF = [(-0.8, 173.4), (4.2, 174.4), (5.8, 168.6), (0.6, 165.4)] if far else [
        (-0.8, 173.2), (2.8, 174.6), (4.8, 174.0), (5.8, 170.6), (5.6, 168.0), (3.8, 166.8), (0.4, 165.6)
    ]
    v_vs = np.linspace(0, 1, len(VPROF))
    m.grid([[vpt(a, r, z) for a in V_A] for r, z in VPROF],
           [[m.U("visor", .5 + a/84, v) for a in V_A] for v in v_vs], HEAD, (0, -6, 168), flat=True)
    if not far:
        for s in (-1, 1):
            a = s * 42
            c_in = vpt(a, -0.8, 169.5)
            ring = [vpt(a, r, z) for r, z in VPROF]
            m.grid([ring, [c_in]*len(ring)], [[m.U("visor", .08 if s < 0 else .92, v) for v in v_vs], [m.U("visor", .5, .5)]*len(ring)], HEAD, (0, -6, 169.5), flat=True)
    G_A = [-30, 0, 30] if far else [-34, -18, 0, 18, 34]
    G_R = [(5.3, 172.9), (6.1, 170.7)]
    m.grid([[vpt(a, r, z) for a in G_A] for r, z in G_R],
           [[m.U("glass", .5 + a/68, v) for a in G_A] for v in (0, 1)], HEAD, (0, -6, 169), flat=True)
    drape(m, far)

# ---- neck cloth: hangs from inside the helmet rim, from ear to ear round the back, down over the collar.
# rows: z at the front edge, z at the back, half width, depth to the back, depth to the front, v in the texture
DR = [(157.2, 156.0, 13.3, 13.9, 12.0, 0), (152.0, 151.0, 13.7, 14.4, 12.0, .28), (147.0, 146.2, 13.3, 13.3, 11.6, .55), (142.6, 141.8, 12.3, 12.3, 10.8, .79), (138.9, 137.6, 12.1, 12.5, 10.4, 1)]
DA0 = 73        # front edge, degrees from the face
def dpt(a, r, off=0):
    zf, zb, w, b, f, v = DR[r]; q = math.radians(a); k = abs(180 - a)/(180 - DA0); z = lerp(zb, zf, k**1.6)
    o = off + .32*v**2*math.cos(math.radians((a - 180)*9))                      # soft folds, wider at the hem
    return ((w + o)*math.sin(q), 1.5 - ((f if math.cos(q) > 0 else b) + o)*math.cos(q), z)
DK = [("spine_05", 136.5), ("neck_01", 141.5), ("neck_02", 146.0), ("head", 151.0)]
def w_drape(p):
    z = p[2]
    if z >= DK[-1][1]: return {"head": 1.0}
    for (a, za), (b, zb) in zip(DK, DK[1:]):
        if z <= zb: t = max(0, (z - za)/(zb - za)); return {a: 1 - t, b: t}
def drape(m, far):
    A = np.linspace(DA0, 360 - DA0, 6 if far else 11); rows = (0, 4) if far else range(5); U = lambda a: (a - DA0)/(360 - 2*DA0)
    m.grid([[dpt(a, r, .2 if far else 0) for a in A] for r in rows], [[m.U("drape", U(a), DR[r][5]) for a in A] for r in rows], w_drape, lambda p: (0, 1.5, p[2]),
           back=None if far else lambda u, v: m.U("drape", u, .02 + v*.12))

def skin(m, far):
    A = [-76, -40, 0, 40, 76] if far else [-92, -74, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 74, 92]
    Z = [167, 158, 149.5] if far else [166.8, 164.6, 162.8, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + H.arc(a)/H.SMAX/2, (H.Z0 - z)/(H.Z0 - H.Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
    A = [80, 180, 280] if far else [76, 100, 120, 140, 160, 180, 200, 220, 240, 260, 284]
    Z = [155, 148] if far else [159, 149.2, 146.6]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z] + [[(0, 3, 146.2)]*len(A)],
           [[m.U("hair", abs(180 - a)/90, (167 - z)/21) for a in A] for z in Z] + [[m.U("hair", .5, 1)]*len(A)], HEAD, lambda p: (0, 1, max(p[2], 151)), "+h")

def head(lod):
    m = Mesh(); far = lod == 2; skin(m, far); H.nose(m, far); H.beard(m, far); helm(m, far)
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

# ---- armor: crimson tunic, diagonal black iron chest plate, big 2-tier right pauldron, round bronze stove backpack
def cuirass(m):
    Z = [(93, .5), (97, .55), (102, .6), (108, .7), (114, .85), (120, .95), (125, .95), (129, .85), (132.5, .75), (135.5, .6), (138, .45), (141, .4), (145, .4)]
    for A, f in (([-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], lambda a, z: B.tuv(m, a, z)),
                 ([90, 112, 134, 157, 180], lambda a, z: m.U("tback", (180 - a)/90, (B.ZT - z)/(B.ZT - B.ZB))),
                 ([270, 248, 226, 203, 180], lambda a, z: m.U("tback", (a - 180)/90, (B.ZT - z)/(B.ZT - B.ZB)))):
        m.grid([[B.torso(a, z, o) for a in A] for z, o in Z], [[f(a, z) for a in A] for z, o in Z], B.w_tor, lambda p: (0, 0, p[2]), "+t")
    # diagonal black iron chest plate across the upper chest (from hero's right lower chest up to left shoulder)
    def cpt(u, v, o):
        a = lerp(-56, 48, .5 + u/2)
        z_top = lerp(118.5, 133.5, .5 + u/2) - 2.2*(1 - u*u)
        z_bot = lerp(107.5, 117.5, .5 + u/2) - 3.6*(1 - u*u)
        z = lerp(z_top, z_bot, v)
        return B.torso(a, z, o)
    plate(m, cpt, "chest", B.w_tor, lambda p: (0, 0, p[2]), [-1, -.5, 0, .5, 1], [0, .5, 1], lambda u, v: 2.3 + .4*(1 - abs(u)), .7)

def stove_pack(m, far):
    """Round copper-bronze furnace/stove backpack with glowing 4-slit furnace grate and curved iron chimney pipe."""
    w = lambda p: {"spine_04": .45, "spine_05": .55}
    cx, cy, cz = 0.0, 18.2, 118.0
    if far:
        # Rough LOD2 stove: simple 4-sided drum + glowing back face + chimney stub (~24 tris total)
        m.box((0, 11.5, 118.0), (11.2, 0, 0), (0, 15.2, 0), (0, 0, 11.2), "grate", w, taper=.82, inset=.12)
        m.loft([(-5.4, 19.2, 126.0), (-9.4, 25.4, 141.2)], [(2.0, 2.0), (2.2, 2.2)], 3, "pipe", w, up=(1, 0, 0), cap=(0, 0), flat=True)
        return
    N = 12
    A = [math.radians(360*i/N) for i in range(N + 1)]
    PROF = [
        (-12.2, 3.8, 3.2, 2.6), (-10.2, 8.2, 6.4, 4.8), (-6.0, 11.4, 8.4, 6.0), (0.0, 12.2, 9.2, 6.4),
        (6.0, 11.4, 8.6, 6.0), (10.4, 8.0, 6.2, 4.6), (12.2, 4.6, 4.0, 3.2)
    ]
    def spt(a, r_x, r_b, r_f, dz):
        s, c = math.sin(a), math.cos(a)
        return (cx + r_x * s, cy + (r_b if c >= 0 else r_f) * c, cz + dz)
    rows = [[(cx, cy, cz + PROF[0][0])]*(N + 1)] + [[spt(a, rx, rb, rf, dz) for a in A] for dz, rx, rb, rf in PROF] + [[(cx, cy, cz + PROF[-1][0])]*(N + 1)]
    vs = [1.0] + [1 - (dz - PROF[0][0])/(PROF[-1][0] - PROF[0][0]) for dz, *_ in PROF] + [0.0]
    m.grid(rows, [[m.U("stove", i/N, v) for i in range(N + 1)] for v in vs], w, (cx, cy, cz))
    CH_A = [math.radians(360*i/8) for i in range(9)]
    CH_R = [(129.6, 4.0), (133.2, 4.2), (133.4, 4.7), (134.8, 4.7), (134.8, 3.4)]
    m.grid([[(cx + r*math.sin(a), cy + r*math.cos(a), z) for a in CH_A] for z, r in CH_R] + [[(cx, cy, 134.6)]*len(CH_A)],
           [[m.U("pipe", i/(len(CH_A) - 1), .55 + .4*j/len(CH_R)) for i in range(len(CH_A))] for j in range(len(CH_R) + 1)], w, (cx, cy, 131), flat=True)
    g_x = 5.8; g_z0, g_z1 = 113.2, 121.6; g_y0, g_y1 = 25.0, 28.0
    m.box((0, g_y0, (g_z0 + g_z1)/2), (g_x, 0, 0), (0, g_y1 - g_y0, 0), (0, 0, (g_z1 - g_z0)/2), "grate", w, taper=.92, inset=.10)
    P_PATH = [(-5.4, 19.2, 125.5), (-7.2, 20.6, 131.5), (-8.2, 22.8, 137.0), (-9.8, 25.8, 141.5)]
    P_RAD = [(2.1, 2.1), (1.9, 1.9), (1.9, 1.9), (2.4, 2.4)]
    m.loft(P_PATH, P_RAD, 6, "pipe", w, up=(1, 0, 0), cap=(0, 1), flat=True)

def pauldron_right(m, far):
    """Bold 2-tier layered charcoal black iron pauldron on hero's right shoulder (m.s = -1)."""
    m.s = -1
    fr = lambda u: 1.0 if u <= 0 else .82
    pt = lambda u, v, o: B.arm_pt(lerp(-9.8, 9.6 - 1.8*u*u, v), u*lerp(82, 96, v)*fr(u), o)
    hi = lambda u, v: ip([(0, 5.6), (.18, 4.4), (.45, 5.8), (.72, 5.6), (1, 5.0)], v) * (1 - .45*abs(u)**2.2)
    ref = lambda p: B.path(min(max(B.arm_s(p), -7), 7))
    plate(m, pt, "paul", lambda p: {"clavicle_l": .72, "upperarm_l": .28}, ref,
          [-1, 0, 1] if far else [-1, -.65, -.3, 0, .3, .65, 1],
          [0, .5, 1] if far else [0, .2, .48, .76, 1],
          (lambda u, v: hi(u, v) + 1.0) if far else hi, .2, far)
    if not far:
        plate(m, lambda u, v, o: B.arm_pt(lerp(7.6, 16.4 - 1.6*u*u, v), u*82*fr(u), o), "lame",
              lambda p: {"upperarm_l": 1.0}, lambda p: B.path(B.arm_s(p)),
              [-1, -.5, 0, .5, 1], [0, .5, 1], lambda u, v: 2.6 + 1.4*v - .45*abs(u), .3)
    m.s = 1

def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [90.5, 108, 122, 134.5, 143], .9, [-90, -30, 30, 90], [90, 180])
    else: cuirass(m); B.collar(m)
    stove_pack(m, far)
    for m.s in (1, -1):
        if far: B.arm(m, [(-4, 0), (15, .4), (29, -.3)], 4, "sleeve", -9, 28, "arm")
        else: B.arm(m, [(-6, .1), (2, .35), (9, .45), (15, .5), (20, .35), (24, .3), (28, .25)], 10, "sleeve", -9, 28, "arm")
    m.s = 1
    pauldron_right(m, far)
    return m

# ---- pants: dark charcoal trousers, wide belt + buckle, split leather front apron, split crimson back skirt, tongs, pouch, 2 glowing ember flasks
def w_skirt(p): k = .62*sst(93, 71, p[2]); t = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*t, "thigh_r": k*(1 - t)}

def panel(m, A, hem, isl, ex, V, far=False):
    n = len(A) - 1; pts = []
    for v in V:
        pts.append([B.torso(a, lerp(95, hem(i/n), v), 1.1 + ex + v*(5.8*abs(math.sin(math.radians(a))) + 2.6) + (0 if far else .4*v*(-1)**i)) for i, a in enumerate(A)])
    m.grid(pts, [[m.U(isl, i/n, v) for i in range(n + 1)] for v in V], w_skirt, lambda p: (0, 0, p[2]),
           back=None if far else lambda u, v: m.U(isl, u, v*.3))

def pants(lod):
    m = Mesh(); far = lod == 2
    A = [-180, -90, -30, 30, 90, 180] if far else np.linspace(-180, 180, 13)
    zs = [97, 82] if far else [100, 97, 92, 86, 82]
    m.grid([[B.torso(a, z, -.2 if far else 0) for a in A] for z in zs] + ([] if far else [[(0, .5, 79)]*len(A)]),
           [[m.U("pelvis", abs(a)/180, (100 - z)/21) for a in A] for z in zs] + ([] if far else [[m.U("pelvis", abs(a)/180, 1) for a in A]]),
           B.w_pel, lambda p: (0, .5, 92), "+p")
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13)
        Z = [90, 66, 42] if far else [92, 87, 82, 76, 69, 62, 55, 50, 46, 42]
        m.grid([[B.leg_pt(d, z, 0) for d in D] for z in Z], [[m.U("leg", .5 + d/360, (92 - z)/50) for d in D] for z in Z], B.w_leg, lambda p: B.leg_c(p[2]), "leg")
    m.s = 1
    # front split brown leather apron (2 panels) + back split crimson coat-tail skirt (2 panels)
    V = [0, 1] if far else [0, .4, .75, 1]
    panel(m, [-58, -32, -4] if far else [-60, -46, -32, -18, -4], lambda u: 68.5 + 1.5*u, "apron", .6, V, far)
    panel(m, [4, 32, 58] if far else [4, 18, 32, 46, 60], lambda u: 70.0 - 1.5*u, "apron", .6, V, far)
    panel(m, [66, 120, 176] if far else [64, 88, 114, 144, 176], lambda u: 70.5, "skback", 1.2 if far else .2, V, far)
    panel(m, [184, 240, 294] if far else [184, 216, 246, 272, 296], lambda u: 70.5, "skback", 1.2 if far else .2, V, far)
    if far: return m
    # wide brown leather belt + chunky bronze buckle
    A = np.linspace(-180, 180, 21)
    m.grid([[B.torso(a, z, o) for a in A] for z, o in ((99.6, .3), (99.5, 2.1), (94.0, 2.3), (93.9, .3))],
           [[m.U("belt", abs(a)/180, v) for a in A] for v in (0, .05, .95, 1)], B.w_pel, lambda p: (0, 0, p[2]))
    wf = lambda p: {"pelvis": 1.0}
    m.box((0, B.torso(0, 96.7, 2.0)[1], 96.7), (4.1, 0, 0), (0, -1.2, 0), (0, 0, 3.5), "buckle", wf)
    # brown leather pouch on hero's outer right hip
    c, t, o = B.on_belt(-78, 89.2, 3.0)
    m.box(c, t*4.2, o*3.8, (0, 0, 5.0), "pouch", w_skirt, .9)
    # hanging iron forge tongs on hero's front-right hip
    ct, tt, ot = B.on_belt(-34, 86.0, 3.5)
    m.box(ct, tt*2.6, ot*1.3, (0, 0, 9.2), "tongs", w_skirt, .92)
    # two round glowing ember flasks on hero's left hip
    for ang, zc, sc in ((46, 86.2, 1.0), (66, 87.8, .88)):
        cf, tf, of = B.on_belt(ang, zc, 2.6)
        cf = cf + of * (2.8 * sc)
        FL = [(6.2, .1), (6.0, 1.1), (4.2, 1.0), (3.8, 1.5), (1.8, 3.2), (-1.4, 3.3), (-3.8, 2.2), (-4.4, .1)]
        Q = [math.radians(60*i) for i in range(7)]
        m.grid([[tuple(cf + tf*(r*sc)*math.cos(q) + of*(r*sc)*math.sin(q) + np.array([0, 0, dz*sc])) for q in Q] for dz, r in FL],
               [[m.U("flask", i/6, (6.2 - dz)/10.6) for i in range(7)] for dz, r in FL], w_skirt, lambda p: (cf[0], cf[1], min(max(p[2], zc - 3), zc + 5)))
    return m

# ---- gloves: crimson gauntlets with iron forearm plates and iron knuckle guards
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: B.far_hand(m); continue
        B.arm(m, [(24.8, .08), (27.5, .4), (27.8, 1.25), (30.5, .85), (35.0, .65), (38.5, .6), (41.3, .65), (41.5, -1.6)], 10, "fore", 24.8, 41.4, "f")
        B.fist(m, far)
        plate(m, lambda u, v, o: B.arm_pt(lerp(28.0 - 1.6*(1 - abs(u)), 40.8 + .6*(1 - abs(u)), v), u*ip([(0, 68), (.3, 86), (1, 74)], v), o),
              "bracer", lambda p: {"lowerarm_l": 1.0}, lambda p: B.path(B.arm_s(p)),
              [-1, 0, 1], [0, .3, .72, 1], lambda u, v: ip([(0, 2.5), (.3, 1.9), (.72, 1.5), (1, 2.0)], v) + .35*(1 - abs(u)), .4)
    m.s = 1; return m

# ---- boots: black leather boots with folded brown leather top cuff, iron shin plate, and glowing orange lava sole rim
def boots(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 11)
        Z = [(48, .5), (7, .8)] if far else [(46.5, .4), (42, .8), (34, .7), (24, .7), (14, .6), (10, 0), (6.5, -.5)]
        m.grid([[B.leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (48 - z)/41.5) for d in D] for z, o in Z], B.w_leg, lambda p: B.leg_c(p[2]), "b")
        # folded dark brown leather top cuff
        if not far:
            C2 = np.linspace(-180, 180, 13)
            fl = [(46.4, -.1, 0), (48.4, 1.6, .08), (47.8, 2.3, .2), (43.5, 2.4, .65), (40.2, 2.6, 1.0), (40.4, .6, 1.0)]
            m.grid([[B.leg_pt(d, z, o) for d in C2] for z, o, _ in fl],
                   [[m.U("cuff", .5 + d/360, v) for d in C2] for _, _, v in fl], B.w_leg, lambda p: B.leg_c(min(p[2], 46)))
        # charcoal black iron shin plate
        plate(m, lambda u, v, o: B.leg_pt(u*ip([(0, 62), (.25, 68), (.65, 54), (1, 66)], v), lerp(42.0 + 1.8*abs(u), 13.6 + 1.4*abs(u), v), o),
              "greave", lambda p: {"calf_l": 1.0}, lambda p: B.leg_c(min(p[2], 44)),
              [-1, 0, 1] if far else [-1, -.5, 0, .5, 1], [0, 1] if far else [0, .25, .65, 1],
              lambda u, v: ip([(0, 2.4), (.25, 2.3), (.65, 1.7), (1, 2.4)], v) + .75*(1 - abs(u)) - .35*abs(u), .4, far)
        # armored boot foot with thick ember-rimmed sole
        F = [B.FOOT[i] for i in (0, 2, 8)] if far else [(y, x, w + (.5 if y < -7 else .15), h + (.7 if y < -7 else .2)) for y, x, w, h in B.FOOT]
        Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, w, h = f; r = math.radians(min(q, 360 - q)); s = 1 if q <= 180 else -1
            if q in (91, 269): return (x + s*(w + .6), y*1.04, 0)
            return (x + s*w*math.sin(r), y, 2.2 + (h - 2.2)*max(0, math.cos(r))**.7 if not far else h*max(0, math.cos(r))**.7)
        w = lambda p: {"foot_l": 1 - sst(-5.5, -11, p[1])*.9, "ball_l": sst(-5.5, -11, p[1])*.9}
        fv = lambda q: {91: 1, 269: 1}.get(q, min(q, 360 - q)/90*.80)
        c0 = lambda f: [(f[1], f[0], 1.4)]*len(Q)
        rows = [[fp(f, q) for q in Q] for f in F]
        uvs = [[m.U("foot", (11 - f[0])/27.6, fv(q)) for q in Q] for f in F]
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (16.6, p[1]*.8, 2.5))
    m.s = 1; return m

PIECES = {"head_g3": head, "armor_g3": armor, "pants_g3": pants, "gloves_g3": gloves, "boots_g3": boots}
LIMIT = {"head_g3": (2400, 150), "armor_g3": (2000, 115), "pants_g3": (1700, 65), "gloves_g3": (950, 45), "boots_g3": (1000, 65)}
