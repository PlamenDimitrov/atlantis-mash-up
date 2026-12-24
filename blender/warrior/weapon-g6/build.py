"""Shark Cutlass (sword), grade 6 Deep Water (7 Port Mercy). blender -b --factory-startup --python build.py   (armature, grip and sheet from ../weapon-g5)
Local axes in cm: a across the blade (+E1 is the cutting edge and the hand bow, away from the fore arm, as in ../weapon-g5), b thickness, t along the blade."""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(blade=(8, 8, 496, 150), shark=(8, 174, 120, 240), grip=(144, 174, 110, 240), tooth=(270, 174, 60, 110), brass=(270, 300, 60, 114), collar=(346, 174, 80, 110), pommel=(346, 300, 80, 114), coral=(442, 174, 50, 110))
BX = (20.0, -17.6, 127.0, 14.8)              # blade island: t from, a from, t to, a to
SB = (0, -19, 18, 24)                        # shark island: a from, t from, a to, t to
STEEL = [(21, 6.6, 4.6, -3.8), (26, 7.0, 4.8, -3.9), (28.6, 10.4, 5.0, -4.0), (37, 9.6, 4.6, -4.1), (49, 8.9, 3.9, -4.1), (62.5, 10.6, 4.6, -4.0), (77, 12.2, 5.6, -3.6), (91.4, 11.7, 4.8, -5.4), (102, 7.8, .8, -8.6), (114, -.4, -6.4, -11.6)]       # t, edge, steel ends, back
TIP = (125.7, -15.4)
BACK = lambda t: float(np.interp(t, [s[0] for s in STEEL] + [TIP[0]], [s[3] for s in STEEL] + [TIP[1]]))
TEETH = [(31.5 + 9.3*i, 7.6 + .28*i, 5.4 + .62*i) for i in range(8)]       # foot on the back, height of the foot, length
BOW = [(7.0, 21.6, 2.0, 15.0, 4.6), (12.0, 19.4, 4.6, 14.6, 5.2), (15.2, 14.6, 8.6, 12.0, 4.6), (16.4, 8.0, 11.2, 7.0, 3.2), (15.8, .4, 12.0, .2, 2.0), (13.0, -8.0, 9.8, -6.6, 1.5), (8.4, -14.2, 6.4, -11.8, 1.3), (2.0, -18.0, 1.6, -15.2, 1.2)]       # outside a t, inside a t, half thickness
# ---------- painting (method of ../shield-g5) ----------
def hx(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
S, PAD = 4, 8
class Canvas:
    def __init__(c, w, h, bg):
        from PIL import Image
        c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
    def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in P]
    def mask(c, P):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=255); return m
    def put_mask(c, m, col, blur, glow):
        from PIL import Image, ImageFilter
        m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
        if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
    def fill(c, P, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, hx(col), blur, glow)
    def line(c, P, w, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BS)
    def clip(c, other, P):        # lay another canvas of the same size on this one, inside P only
        m = c.mask(P); c.im.paste(other.im, (0, 0), m); c.gl.paste(other.gl, (0, 0), m)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))
BR, BD, BL, BS, LN = "#a27a33", "#54391a", "#c79f4e", "#fbe6a8", "#16110f"        # old brass as on the g6 armor
IR, IRD, IRL, IRS, IRX = "#444b54", "#22262c", "#646d78", "#8d98a5", "#d3dce4"
GL, GLD, GLL, GLX = "#3fd6c0", "#0f6f6c", "#8ff5e2", "#eafff8"
RO, ROD, ROL = "#b08c56", "#5b4126", "#dfc08a"
CO, COD, COL, COX = "#d8505a", "#8e2a38", "#ee7b7c", "#ffc2b8"
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(IR)); GL_ = Image.new("L", (512, 512))
    w, h = ISL["blade"][2:]; c = Canvas(w, h, IR); g = lambda P: [((t - BX[0])/(BX[2] - BX[0])*w, (a - BX[1])/(BX[3] - BX[1])*h) for t, a in P]
    E, M, K = ([(s[0], s[k]) for s in STEEL] + [TIP] for k in (1, 2, 3)); mid = lambda f: [(t, lerp(k, m, f)) for (t, m), (_, k) in zip(M, K)]; x0 = [(10, M[0][1])]
    # dark steel with a light band and a groove
    c.line(g(mid(.2)), 7, IRD, 3, .9); c.line(g(mid(.62)), 15, IRL, 4, .95); c.line(g(mid(.70)), 5, IRS, 1.6, .9); c.line(g(mid(.72)[2:7]), 1.8, IRX, .6, .95); c.line(g(mid(.36)), 2.6, IRD, .3); c.line(g([(t, a + .5) for t, a in mid(.36)]), 1.1, IRS, .2, .9); c.line(g([(t, a + .3) for t, a in K]), 2.6, IRS, .4, .9)
    for t, f in ((44, .5), (71, .62), (97, .5)): a = float(np.interp(t, [q[0] for q in M], [q[1] for q in M])); P = [(t, a), (t - 2.6, a - 2.0), (t - 2.2, a - 3.6), (t - 5, a - 5.0)]; c.line(g(P), 1.5, "#14181c", .1); c.line(g([(x + .5, y + .2) for x, y in P]), .7, IRX, .1, .7)
    # teal edge that glows
    c.fill(g(x0 + M + [(140, -15), (140, 20), (10, 20)]), GL, 0, 1, 150); c.line(g([(t, a + .7) for t, a in M]), 6, GLD, 1.6, .85, 90); c.line(g([(t, a - 1.6) for t, a in E]), 8, GLL, 2, .95, 215); c.line(g([(t, a - .3) for t, a in E]), 3.4, GLX, .6, 1, 255)
    for t in (36, 58, 83, 99): m_ = float(np.interp(t, [q[0] for q in M], [q[1] for q in M])); e_ = float(np.interp(t, [q[0] for q in E], [q[1] for q in E])); c.fill(g([(t, m_ + .6), (t + 6, m_ + .6), (t + 2.6, e_), (t - 2.4, e_)]), GLL, 1.3, .6, 200)
    for t in (52, 88): e_ = float(np.interp(t, [q[0] for q in E], [q[1] for q in E])); c.fill(g([(t - 1.6, e_ + 1), (t + 1.6, e_ + 1), (t - .4, e_ - 2.2)]), GLD, .2, 1, 40)
    c.line(g(x0 + M), 3, LN, .15, 1, 0); c.line(g([(t, a - .55) for t, a in M]), 1.3, IRX, .2, .9, 0); c.put(A, GL_, ISL["blade"])
    # shark's head from the side: the upper jaw is the guard, the lower one the hand bow
    w, h = ISL["shark"][2:]; c = Canvas(w, h, BR); g = lambda P: [((a - SB[0])/(SB[2] - SB[0])*w, (SB[3] - t)/(SB[3] - SB[1])*h) for a, t in P]
    O, I = [(b[0], b[1]) for b in BOW], [(b[2], b[3]) for b in BOW]; md = lambda f: [(lerp(p[0], q[0], f), lerp(p[1], q[1], f)) for p, q in zip(O, I)]
    c.line(g(md(.3)), 18, BL, 4, .95); c.line(g(md(.2)), 6, BS, 1.6, .95); c.line(g(md(.85)), 12, BD, 3, .85); c.line(g(O), 3, "#fff6d0", .8, .8)
    for s, q in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5)):       # teeth along the inside of the jaw
        for f in (.2, .7): p, u = (tuple(lerp(I[s][k], I[q][k], f) for k in (0, 1)), tuple(lerp(O[s][k], O[q][k], f) for k in (0, 1))); d = (u[0] - p[0], u[1] - p[1]); n = math.hypot(*d); d = (d[0]/n, d[1]/n); r = (-d[1], d[0]); T_ = [(p[0] + d[0]*2.5 + r[0]*1.0, p[1] + d[1]*2.5 + r[1]*1.0), (p[0] + d[0]*2.5 - r[0]*1.0, p[1] + d[1]*2.5 - r[1]*1.0), (p[0] - .4*d[0], p[1] - .4*d[1])]; c.line(g(T_ + T_[:1]), 3, LN); c.fill(g(T_), "#f3e8cc")
    c.line(g([(9.4, 20.6), (12.6, 16.6), (12.4, 13.2)]), 2.4, LN, .3); c.line(g([(10.2, 20.6), (13.4, 16.6), (13.2, 13.2)]), 1.4, BS, .3); x, y = g([(9.0, 16.6)])[0]; c.ell(x, y, 11, 8, LN); c.ell(x, y + 1, 7.5, 5, "#2a1c10"); c.ell(x - 2, y - 1, 3, 2.4, BS, .3); c.line(g([(6.6, 18.4), (9.4, 19), (11.4, 17.4)]), 3.4, BL, .3); c.line(g([(6.6, 17.8), (9.4, 18.3), (11.2, 16.8)]), 1.8, LN, .2)
    for k in range(3): c.line(g([(3.6 + 1.0*k, 18.6), (3.0 + 1.0*k, 15.6)]), 2, LN, .3)
    c.put(A, GL_, ISL["shark"])
    w, h = ISL["grip"][2:]; c = Canvas(w, h, ROD); n = 11; st = h/n       # rope wound round the grip, meets itself at the sides
    for i in range(-3, n + 2):
        f = lambda P: [(x*w, (i + y)*st) for x, y in P]; c.fill(f([(-.1, -.05), (1.1, 1.95), (1.1, 2.80), (-.1, .80)]), RO, .3); c.line(f([(-.1, .2), (1.1, 2.2)]), 5.5, ROL, 1.3, .95)
        for k in range(9): x = k/8; c.line(f([(x - .035, x*2/1.2 + .10), (x + .035, x*2/1.2 + .86)]), 1.6, ROD, .2, .85)
        c.line(f([(-.1, -.12), (1.1, 1.88)]), 3.4, LN, .3)
    c.put(A, GL_, ISL["grip"])
    w, h = ISL["tooth"][2:]; c = Canvas(w, h, "#e9dcbc"); c.rect(-8, -8, w*.42, h*.8, "#fffaea", 5); c.rect(w*.72, -8, w + 8, h + 8, "#bda983", 6, .9); c.rect(-8, h*.74, w + 8, h + 8, "#8d7650", 7, .95); [c.line([(x, h), (x + 3, h*.6)], 1.4, "#8d7650", .3, .8) for x in (10, 24, 38, 50)]; c.put(A, GL_, ISL["tooth"])
    w, h = ISL["brass"][2:]; c = Canvas(w, h, BR); c.rect(w*.1, -8, w*.5, h + 8, BL, 5); c.rect(w*.2, -8, w*.36, h + 8, BS, 2.5, .95); c.rect(w*.75, -8, w + 8, h + 8, BD, 6, .8); c.put(A, GL_, ISL["brass"])
    for k in ("collar", "pommel"):
        w, h = ISL[k][2:]; c = Canvas(w, h, BR); c.rect(-8, h*.12, w + 8, h*.5, BL, 6); c.rect(-8, h*.2, w + 8, h*.34, BS, 3, .95); c.rect(-8, h*.72, w + 8, h + 8, BD, 7, .9)
        for y in (h*.1, h*.64): c.line([(-8, y), (w + 8, y)], 3, LN, .2); c.line([(-8, y + 3), (w + 8, y + 3)], 1.6, BS, .2)
        if k == "collar": [c.rivet(x, h*.42, 4) for x in (10, 30, 50, 70)]
        c.put(A, GL_, ISL[k])
    w, h = ISL["coral"][2:]; c = Canvas(w, h, CO); c.rect(-8, -8, w + 8, h*.25, COX, 7, .9); c.rect(w*.3, -8, w*.6, h, COL, 5, .8); c.rect(-8, h*.75, w + 8, h + 8, COD, 8, .9); [c.ell((k*17) % 46 + 2, 14 + k*8, 1.8, 2, COX) for k in range(11)]; c.put(A, GL_, ISL["coral"])
    A.save(os.path.join(HERE, "warrior_weapon-g6.png")); GL_.convert("RGB").save(os.path.join(HERE, "warrior_weapon-g6_glow.png")); print("PAINTED")
def lerp(a, b, t): return a + (b - a)*t

if "--paint" in sys.argv: paint(); sys.exit()

import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.geometry import tessellate_polygon

def uv(key, u, v): x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def buv(a, t): return uv("blade", (t - BX[0])/(BX[2] - BX[0]), (a - BX[1])/(BX[3] - BX[1]))
def suv(a, t): return uv("shark", (a - SB[0])/(SB[2] - SB[0]), (SB[3] - t)/(SB[3] - SB[1]))
def skin(F, rings, closed=False, flat=True):       # rings of (point, uv); triangles between them
    for r0, r1 in zip(rings, rings[1:]):
        n = len(r0)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for t in ((r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])): F.append(([p for p, _ in t], [u for _, u in t], flat))
def close(F, ring, p, u, flat=True):
    n = len(ring)
    for i in range(n): t = (ring[i], ring[(i + 1) % n], (p, u)); F.append(([q for q, _ in t], [v for _, v in t], flat))
def blade(lod):
    R = []
    for t, e, m, k in [STEEL[i] for i in ((0, 4, 7, 9) if lod else range(len(STEEL)))]:
        P = lambda a, b: ((a, b, t), buv(a, t)); R.append([P(e, 0), P(m, 1.4), P(k, 0), P(m, -1.4)] if lod else [P(e, 0), P(m, 1.4), P(k, 1.15), P(k, -1.15), P(m, -1.4)])
    F = []; skin(F, R, True); close(F, R[-1], (TIP[1], 0, TIP[0]), buv(TIP[1], TIP[0]))
    if not lod: close(F, R[0], (1, 0, STEEL[0][0]), buv(1, STEEL[0][0]))
    return F
def teeth(lod):       # thick at the foot, bent towards the tip of the blade, sunk into the back
    out = []
    for t, h, l in TEETH:
        F = []; a0, a1 = BACK(t) + .6, BACK(t + h) + .6; s = (a1 - a0)/h; am, tm = (a0 + a1)/2, t + h/2; tip = ((am - l - .6, 0, t + h*1.02 + .8), uv("tooth", .4, 0))
        q = lambda k, d, up_, b, v: [((am + s*(-h/2*k) - d, 0, tm - h/2*k + up_), uv("tooth", .9, v)), ((am - d, b, tm + up_), uv("tooth", .45, v)), ((am + s*(h/2*k) - d, 0, tm + h/2*k + up_), uv("tooth", .05, v)), ((am - d, -b, tm + up_), uv("tooth", .45, v))]
        r0 = q(1, 0, 0, 1.35, 1)
        if lod: r0 = [r0[0], ((am, 1.4, tm + h*.3), r0[1][1]), ((am, -1.4, tm + h*.3), r0[1][1])]; close(F, r0, *tip); close(F, r0, *r0[0]); out.append(F); continue
        r1 = q(.62, 1.3 + l*.42, h*.10, 1.25, .5); skin(F, [r0, r1], True, False); close(F, r1, *tip, False); close(F, r0, (am, 0, tm), uv("tooth", .5, 1)); out.append(F)
    return out
def bow(lod):       # the shark: broad head at the guard, narrow lower jaw round the hand to the pommel
    R = []
    for oa, ot, ia, it, b in [BOW[i] for i in ((0, 2, 5, 7) if lod else range(len(BOW)))]:
        P = lambda f, d: ((lerp(oa, ia, f), d, lerp(ot, it, f)), suv(lerp(oa, ia, f), lerp(ot, it, f))); R.append([P(0, 0), P(.75, b*.85), P(.75, -b*.85)] if lod else [P(0, b*.35), P(.45, b), P(1, b*.6), P(1, -b*.6), P(.45, -b), P(0, -b*.35)])
    F = []; skin(F, R, True, False)
    if not lod:
        for r in (R[0], R[-1]): c = tuple(np.mean([p for p, _ in r], 0)); close(F, r, c, suv(c[0], c[2]))
    return F
def tub(C, R, n, key, v0, v1, flat=False):
    C = [np.array(c, float) for c in C]; k = len(C) - 1; rows = []
    for i, c in enumerate(C):
        d = C[min(i + 1, k)] - C[max(i - 1, 0)]; d /= np.linalg.norm(d); y = np.array((0, 1., 0)); x = np.cross(y, d); x /= np.linalg.norm(x); y = np.cross(d, x)
        rows.append([(tuple(c + (x*cos(2*pi*j/n) + y*sin(2*pi*j/n))*R[i]), uv(key, j/n, lerp(v0, v1, i/k))) for j in range(n + 1)])
    F = []; skin(F, rows, False, flat); e = C[-1] + (C[-1] - C[-2])/np.linalg.norm(C[-1] - C[-2])*R[-1]*.6
    for i in range(n): F.append(([rows[-1][i][0], rows[-1][i + 1][0], tuple(e)], [rows[-1][i][1], rows[-1][i + 1][1], uv(key, .5, v1)], flat))
    return F
def lathe(rows, n, key, flat=False, at=(0, 0), flatb=1):       # rows: t, radius, v
    F = []; skin(F, [[((at[0]*1.0 + (dx if len(q) else 0) + r*cos(2*pi*i/n), r*flatb*sin(2*pi*i/n), t), uv(key, i/n, v)) for i in range(n + 1)] for t, r, v, *q in rows for dx in (q[0] if q else 0,)], False, flat); return F
def sword(lod):
    if lod: return [blade(2)] + teeth(2) + [bow(2), lathe([(-13, 2.7, 1), (15, 2.7, 0)], 4, "grip"), lathe([(-21.6, 0, 1), (-16.8, 4.6, .5), (-11.4, 2.75, .1)], 4, "pommel", True), lathe([(14.4, 2.7, 1), (21, 7.0, .5, 1.2), (25, 6.4, .05, 1.2)], 4, "collar", True, flatb=.6)]
    return [blade(0)] + teeth(0) + [bow(0), lathe([(-12.6, 2.6, 1), (-7, 2.75, .8), (0, 2.7, .5), (7, 2.75, .25), (15, 2.6, 0)], 8, "grip"),
            lathe([(13.6, 2.4, 1), (14.2, 3.4, .95), (17.0, 6.0, .66, 1.0), (23.6, 7.0, .1, 1.4), (24.8, 6.4, .02, 1.4), (24.8, 0, 0, 1.4)], 10, "collar", True, flatb=.62),
            lathe([(-21.6, 0, 1), (-20.8, 2.2, .85), (-18.6, 4.0, .6), (-15.6, 4.1, .35), (-13.2, 3.1, .1), (-12.2, 2.2, 0)], 8, "pommel"),
            tub([(-3, 0, 19), (-8.4, 0, 18.2), (-12.4, 0, 19.6), (-13.4, 0, 23.0), (-11.2, 0, 24.4)], [2.3, 1.7, 1.35, 1.3, 1.5], 6, "brass", 1, 0),
            tub([(-2.2, 0, -17.6), (-4.4, .2, -19.6), (-5.2, 0, -23.6)], [1.5, 1.2, .8], 5, "coral", .9, 0), tub([(-3.6, 0, -18.8), (-6.0, .8, -19.4), (-7.6, 1.0, -21.0)], [1.1, 1.0, .75], 5, "coral", .7, 0)]

D = V((-.32507751, -.93322258, .15303667)).normalized()
E1 = V((-.74987772, .15577142, -.64297641)); E1 = (E1 - D*E1.dot(D)).normalized()
E2 = D.cross(E1).normalized()
REF = os.path.normpath(os.path.join(HERE, "../weapon-water/warrior_male_weapon_g1_hq.fbx"))
LIMIT = {0: 900, 2: 120}

def make(parts, name, arm, mat, G):
    bm = bmesh.new(); lay = bm.loops.layers.uv.new("UVMap")
    for part in parts:
        verts = {}; faces = []
        for pts, uvs, flat in part:
            vs = []
            for p in pts:
                key = tuple(round(c, 3) for c in p)
                if key not in verts: verts[key] = bm.verts.new(G + E1*p[0] + E2*p[1] + D*p[2])
                vs.append(verts[key])
            if len(set(vs)) < 3 or bm.faces.get(vs): continue
            f = bm.faces.new(vs); f.smooth = not flat; faces.append(f)
            for l, q in zip(f.loops, uvs): l[lay].uv = q
        bmesh.ops.recalc_face_normals(bm, faces=faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.vertex_groups.new(name="hand_r").add(range(len(me.vertices)), 1.0, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ref = next(o for o in bpy.data.objects if o.type == "MESH"); q = [v.co.dot(D) for v in ref.data.vertices]; m = ref.matrix_local.to_scale()[0]
    print("REFERENCE length %.1f" % ((max(q) - min(q))*m))
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    assert "hand_r" in arm.data.bones
    G = arm.data.bones["hand_r"].head_local.copy() + E1*4.7 + V((.57620137, -.32377596, -.75044061))*4.7
    print("HAND", tuple(arm.data.bones["hand_r"].head_local), "GRIP", tuple(G))
    mat = bpy.data.materials.new("M_warrior_weapon_g6"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g6.png")); e.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g6_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75
    obs = []
    for lod in (0, 2):
        ob = make(sword(lod), "warrior_male_weapon_g6_hq" + ("_lod2" if lod else ""), arm, mat, G); obs.append(ob)
        me = ob.data; me.calc_loop_triangles(); n = len(me.loop_triangles); W = [[g.weight for g in v.groups] for v in me.vertices]
        L = [(v.co - G).dot(D) for v in me.vertices]
        print("CHECK", ob.name, n, "/", LIMIT[lod], "ok" if n <= LIMIT[lod] else "TOO MANY", "| weights", "ok" if all(w == [1.0] for w in W) else "BAD",
              "| length %.1f (t %.1f .. %.1f)" % (max(L) - min(L), min(L), max(L)))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g6.blend"), compress=True); print("SAVED")
    sheet(obs, G)

def sheet(obs, G):
    s = bpy.context.scene; obs[1].hide_viewport = False
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    H = 1100; p = os.path.join(HERE, "sheet.png")
    def shot(wd, show, turn, h=H, size=162, at=50.7, down=False, hand=False):
        for i, o in enumerate(obs): o.hide_render = i != show
        for o in glove: o.hide_render = not hand
        r = Quaternion(D, math.radians(turn)) @ E1
        R = Matrix((r, r.cross(D)*-1, D) if down else (r, D, r.cross(D))).transposed()
        cam.matrix_world = Matrix.Translation(G + D*at + R.col[2]*1000) @ R.to_4x4(); cam.data.ortho_scale = size
        k = (R @ V((-.45, .75, .6))).normalized(); sun.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = wd, h; s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im)
        al = a[..., 3:]; return np.concatenate([a[..., :3]*al + np.array([35, 44, 63])/255*(1 - al), np.ones_like(al)], 2)
    gl_fbx, gl_tex = (os.path.join(HERE, "../g6", f) for f in ("warrior_male_gloves_g6_hq.fbx", "warrior_g6.png"))
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=gl_fbx)
    new = [o for o in bpy.data.objects if o not in before]; glove = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type == "ARMATURE": o.scale = (1, 1, 1)
    gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(gl_tex); gm.node_tree.links.new(tx.outputs[0], gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
    front = shot(520, 0, 0, 400, 62, 0, True); hand = [shot(520, 0, t, 700, 66, 6, hand=True) for t in (0, 180)]
    out = [shot(410, 0, 0), shot(150, 0, 90), shot(410, 0, 180), shot(340, 0, -40), np.concatenate([hand[0], front], 0),
           np.concatenate([hand[1], shot(520, 0, 90, 400, 62, 6, hand=True)], 0), shot(410, 1, 0)]
    S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], H); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")

main()
