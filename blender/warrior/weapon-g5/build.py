"""Shogun Tide Blade (sword), grade 5 (6 Hinokawa). blender -b --factory-startup --python build.py   (armature, grip and sheet from ../weapon-g4)
Outlines are traced from the picture (its points): x along the sword, y across it. The cutting edge (large y) lies on +E1: away from the fore arm."""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
def T(x): return 19.5 + (x - 368)*.185       # cm along the blade
def H(y): return (y - 388)*.17               # cm across, + is the cutting edge
ISL = dict(blade=(8, 8, 496, 150), crab=(8, 174, 240, 200), grip=(264, 174, 110, 200), tassel=(390, 174, 50, 200), gold=(456, 174, 48, 90), collar=(456, 280, 48, 94))
BX = (380, 283, 947, 441)                    # the part of the picture on the blade island
CB = (-13.5, 12.5, 13.5, 35)                 # crab island: across, along (cm)
STEEL = [(382, 404, 399, 366), (450, 408, 402, 366), (462, 436, 414, 366), (560, 440, 418, 366), (680, 439, 417, 362), (760, 432, 407, 350), (820, 415, 384, 335), (870, 389, 352, 313), (912, 346, 314, 299)]       # x, edge, red begins, back
TIP = (942, 288)
WAVE = [(382, 393), (560, 394), (680, 391), (745, 382), (795, 360), (860, 322), (858, 314), (832, 324), (815, 326), (816, 310), (800, 299), (778, 302), (760, 316), (742, 330), (722, 334), (718, 322), (736, 318), (730, 298), (706, 284), (676, 285), (652, 302), (636, 328), (618, 344), (596, 354), (556, 357), (548, 350), (556, 341), (544, 329), (522, 325), (502, 337), (488, 353), (382, 355)]
WAVE2 = [(382, 393), (680, 391), (795, 360), (860, 320), (800, 299), (745, 330), (706, 284), (650, 304), (600, 354), (382, 355)]
SHELL = [(-3.4, 14.0), (3.4, 14.0), (6.6, 16.6), (7.4, 20.4), (5.2, 24.6), (2.0, 26.2), (-2.0, 26.2), (-5.2, 24.6), (-7.4, 20.4), (-6.6, 16.6)]
CLAWS = [(4.6, 21.6), (8.6, 20.6), (12.2, 23.2), (13.0, 27.4), (11.8, 31.4), (8.6, 34.0), (8.6, 31.0), (9.4, 28.6), (7.4, 30.6), (6.6, 27.6), (8.4, 25.4), (7.6, 24.4), (4.6, 25.2)]
LEGS = [[(5.8, 17.2), (9.6, 18.6), (12.9, 15.8), (12.4, 14.6), (9.8, 16.0), (6.4, 14.6)], [(6.4, 20.6), (10.0, 21.6), (13.0, 19.6), (12.6, 18.2), (9.8, 19.0), (6.6, 17.8)]]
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
BR, BD, BL, BS, LN = "#c2923a", "#6e4717", "#e8c25f", "#fff0b4", "#170d0e"
RE, RD, RX, RL, RS = "#c52f26", "#8a1c1d", "#4a0f13", "#e2523d", "#f59079"
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(RE)); GL = Image.new("L", (512, 512))
    def soft(P, closed=False):
        for _ in range(2): Q = list(zip(P, P[1:] + P[:1])) if closed else list(zip(P, P[1:])); N = [p for a, b in Q for p in ((a[0]*.75 + b[0]*.25, a[1]*.75 + b[1]*.25), (a[0]*.25 + b[0]*.75, a[1]*.25 + b[1]*.75))]; P = N if closed else [P[0]] + N[1:-1] + [P[-1]]
        return P
    w, h = ISL["blade"][2:]; c = Canvas(w, h, RE); g = lambda P: [((x - BX[0])/(BX[2] - BX[0])*w, (y - BX[1])/(BX[3] - BX[1])*h) for x, y in P]
    E, M, K = ([(s[0], s[k]) for s in STEEL] + [TIP] for k in (1, 2, 3)); far = [(960, 270), (960, 460), (360, 460)]
    # red lacquer middle
    c.line(g([(x, y - 8) for x, y in M]), 8, RL, 2.2, .9); c.line(g([(x, y - 10) for x, y in M[2:6]]), 2.4, RS, .8, .9); c.line(g([(x, y - 11) for x, y in M[3:5]]), 1, "#ffe3d6", .3, .9); c.line(g([(x + 4, y + 9) for x, y in M]), 0.1, RE)
    c.line(g([(830, 340), (880, 312), (925, 292)]), 6, RL, 1.8, .8); c.line(g([(846, 336), (884, 314), (915, 299)]), 1.6, RS, .5, .9); c.line(g([(360, 398), (560, 398), (680, 396), (748, 387), (800, 365), (864, 326)]), 5, RD, 1.4, .9)
    # polished edge
    c.fill(g(M + [(960, 288), (960, 460), (360, 460), (360, 399)]), "#aeb6bf"); c.line(g([(x, y - 6) for x, y in E]), 5, "#d6dce2", 1.2); c.line(g([(x, y - 1) for x, y in E]), 3.2, "#ffffff", .5); c.line(g(soft([(x, y + 6 + 2.5*(i % 2)) for i, (x, y) in enumerate((px_, float(np.interp(px_, [m[0] for m in M], [m[1] for m in M]))) for px_ in range(470, 935, 22))])), 1.2, "#f4f7f9", .3, .9)
    for x in (520, 610, 725, 835): y = float(np.interp(x, [m[0] for m in M], [m[1] for m in M])); c.fill(g([(x, y), (x + 34, y), (x + 14, y + 40), (x - 18, y + 40)]), "#ffffff", 1.2, .55)
    c.line(g(M), 2.6, LN, .1); c.line(g([(x, y + 3) for x, y in M]), 1, "#6f7780", .3, .8); c.line(g([(456, 408), (464, 438)]), 1.4, "#7b838c")
    # raised golden waves: polished like the shield's rim, bright faces, dark only in the grooves
    c.fill(g([(360, 340), (360, 393)] + WAVE[1:6] + [(860, 270), (360, 270)]), "#dcab42")
    c.line(g([(360, 386), (560, 386), (680, 383), (742, 374), (792, 352), (856, 316)]), 6, BR, 2, .9); c.line(g([(360, 371), (470, 371), (600, 372), (690, 366), (752, 350), (806, 334)]), 6, BL, 2.4, .95)
    crests = [([(612, 366), (640, 346), (656, 312), (680, 292), (706, 291), (724, 304), (728, 314), (712, 312), (698, 318), (690, 338), (668, 364)], 1), ([(742, 344), (762, 322), (780, 307), (799, 304), (810, 314), (796, 318), (782, 334), (764, 352)], 1), ([(486, 362), (504, 342), (523, 330), (542, 334), (549, 343), (534, 344), (522, 358), (506, 370)], 1)]
    for P, _ in crests: P = g(soft(P, True)); c.fill(P, BL, .6); X, Y = (sum(q[k] for q in P)/len(P) for k in (0, 1)); c.fill([(X + (x - X)*.62, Y + (y - Y)*.62 - 1.5) for x, y in P], BS, 2.2, .85)
    CURL = [[(596, 380), (650, 374), (684, 354), (696, 328), (712, 318), (726, 320), (724, 330), (714, 328)], [(716, 377), (758, 358), (778, 338), (794, 323), (808, 322), (808, 331), (799, 330)], [(470, 380), (508, 374), (526, 358), (536, 349), (548, 350), (545, 357), (538, 355)], [(806, 344), (828, 332), (852, 318)]]       # one clear groove a wave, it ends in a curl
    for P in CURL: P = g(soft(P)); c.line([(x + .4, y + 1.6) for x, y in P], 4.5, "#a8742a", 1.2, .8); c.line(P, 2, "#6b4212", .15); c.line([(x - .7, y - 1.9) for x, y in P], 1.5, BS, .15)
    for x, y in ((582, 366), (440, 366)):
        X, Y = g([(x, y)])[0]
        for k in range(5): c.ell(X + 3.4*cos(k*1.2566), Y + 3.4*sin(k*1.2566), 2.9, 2.9, "#8a5a20", .2)
        for k in range(5): c.ell(X + 3.4*cos(k*1.2566), Y + 3.4*sin(k*1.2566) - .3, 2.1, 2.1, BS)
        c.ell(X, Y, 1.2, 1.2, BR)
    rim = WAVE[6:]; into = g([(x, y + 4.5) for x, y in rim])       # crisp light line inside the outline
    c.line(into, 2.6, BS, .2); c.line(into, 1.0, "#fffbe6", .1, 1, 22)
    c.line(g([(360, 394)] + WAVE[1:6]), 2.6, LN, .1); c.line(g([(x, y - 4) for x, y in [(360, 394)] + WAVE[1:6]]), 1.4, BL, .2); c.line(g(WAVE[6:]), 1.8, "#6b4212", .15); c.put(A, GL, ISL["blade"])
    # crab, seen from above; the texture is the same for both sides
    w, h = ISL["crab"][2:]; c = Canvas(w, h, RD); g = lambda P: [((x - CB[0])/(CB[2] - CB[0])*w, (CB[3] - y)/(CB[3] - CB[1])*h) for x, y in P]
    for s in (1, -1):
        m = lambda P: g([(s*x, y) for x, y in P])
        for L in LEGS: c.fill(m(L), RE); c.line(m(L[:3]), 5, RL, 1.2, .9); c.line(m([(x, y - .35) for x, y in L[:3]]), 1.3, RS, .4); c.line(m([((L[1][0] + L[4][0])/2 - .6, L[1][1] + .4), ((L[1][0] + L[4][0])/2 + .1, L[4][1] - .4)]), 1.8, RX); c.line(m(L + L[:1]), 2.4, LN)
        c.fill(m(CLAWS), RE); c.fill(m([(8.4, 21.4), (11.6, 23.6), (12.3, 27.2), (11.2, 30), (10.2, 27.4), (9.4, 24)]), RL, 2.5); c.line(m([(9.4, 21.8), (11.8, 24), (12.4, 27)]), 2, RS, .6); c.fill(m([(12.9, 28.4), (12, 32), (8.4, 34.6), (8.4, 30.8), (9.6, 29.2)]), BL, .2); c.line(m([(12.4, 29), (11.4, 31.4), (9.2, 33.4)]), 1.8, BS, .4); c.fill(m([(6.4, 28.2), (8.6, 28), (7.4, 31.2)]), BL, .2); c.line(m([(9.6, 29.2), (13, 28.4)]), 2, LN); c.line(m([(5, 25.4), (7.4, 23.4), (8.0, 20.4)]), 2, RX); c.line(m(CLAWS + CLAWS[:1]), 2.4, LN)
    c.fill(g(SHELL), RE); c.fill(g([(-5, 24.4), (0, 25.8), (5, 24.4), (6.4, 20.4), (0, 19)] + [(-6.4, 20.4)]), RL, 5, .9); c.fill(g([(-6, 17), (6, 17), (3.4, 14), (-3.4, 14)]), RD, 4, .8)
    X = [(0, 23.6), (3.3, 21.8), (3.3, 18.6), (0, 16.8), (-3.3, 18.6), (-3.3, 21.8)]
    for P in [X + X[:1]] + [[a, b] for a, b in zip(X, [(0, 26.4), (6.4, 23), (6.9, 17.4), (0, 13.8), (-6.9, 17.4), (-6.4, 23)])]: c.line([(x, y + 1.6) for x, y in g(P)], 1.4, RS, .3, .7); c.line(g(P), 2, RX, .1)
    c.fill(g([(-2.2, 22.4), (.4, 23), (0, 20.8), (-2.4, 20.2)]), RS, 1.4, .9); c.fill(g([(-1.8, 22.2), (-.4, 22.6), (-.6, 21.4), (-1.9, 21.1)]), "#ffe3d6", .5, .9); c.line(g(SHELL + SHELL[:1]), 2.8, LN)
    for s in (1, -1): x, y = g([(s*1.9, 24.9)])[0]; c.ell(x, y, 5, 5, LN); c.ell(x, y, 3.4, 3.4, BL); c.ell(x - 1, y - 1.2, 1.4, 1.4, "#ffffff")
    c.put(A, GL, ISL["crab"])
    # grip: black cord crossed over red, red diamonds stay free
    w, h = ISL["grip"][2:]; c = Canvas(w, h, RE); nu, nv = 4, 6; du, dv = w/nu, h/nv
    for i in range(-1, nu + 1):
        for j in range(-1, nv + 1): x, y = (i + .5)*du, (j + .5)*dv; c.fill([(x - 6, y), (x, y - 7), (x + 6, y), (x, y + 3)], RL, .8)
    for s in (1, -1):
        for i in range(-nv - 2, nu + nv + 3):
            P = [((i + s*t)*du, t*dv) for t in (-2, nv + 2)]; c.line(P, 13, LN); c.line(P, 10.5, "#2a2829"); c.line([(x - s*1.2, y - 2.6) for x, y in P], 1.8, "#686366", .4)
    for i in range(nu + 1):
        for j in range(nv + 1): x, y = i*du, j*dv; c.fill([(x - 7, y), (x, y - 6), (x + 7, y), (x, y + 6)], "#2a2829", .3); c.line([(x - 6, y + 4.4), (x + 6, y - 4.4)], 1.6, "#686366", .3)
    c.put(A, GL, ISL["grip"])
    w, h = ISL["gold"][2:]; c = Canvas(w, h, "#dcab42"); c.rect(-8, -8, w + 8, h*.2, BL, 3); c.rect(-8, h*.22, w + 8, h*.40, BS, 2.5, .95); c.rect(-8, h*.5, w + 8, h*.72, BL, 4, .7); c.rect(-8, h*.84, w + 8, h + 8, "#a8742a", 5, .85); c.put(A, GL, ISL["gold"])
    w, h = ISL["collar"][2:]; c = Canvas(w, h, BR); c.rect(-8, h*.3, w + 8, h*.6, BL, 5); c.rect(-8, h*.38, w + 8, h*.48, BS, 2, .9); c.rect(-8, h*.8, w + 8, h + 8, BD, 4)
    for y in (h*.14, h*.76): c.line([(-8, y), (w + 8, y)], 3, LN, .2); c.line([(-8, y + 3), (w + 8, y + 3)], 1.6, BS, .2)
    c.put(A, GL, ISL["collar"])
    w, h = ISL["tassel"][2:]; c = Canvas(w, h, RE); c.rect(-8, -8, w + 8, h*.26, RD); [c.line([(-8, y), (w + 8, y + 9)], 3, RL, .5) for y in range(-10, 56, 11)]; c.rect(-8, h*.26, w + 8, h*.42, BR); c.rect(-8, h*.29, w + 8, h*.34, BS, 1); c.line([(-8, h*.26), (w + 8, h*.26)], 2, LN); c.line([(-8, h*.42), (w + 8, h*.42)], 2, LN)
    for i in range(9): x = i*w/8; c.line([(x, h*.44), (x, h + 8)], 2, RD if i % 2 else RL, .4)
    c.rect(-8, h*.43, w + 8, h*.5, RX, 3, .7); c.put(A, GL, ISL["tassel"])
    A.save(os.path.join(HERE, "warrior_weapon-g5.png")); GL.convert("RGB").save(os.path.join(HERE, "warrior_weapon-g5_glow.png")); print("PAINTED")

if "--paint" in sys.argv: paint(); sys.exit()

import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.geometry import tessellate_polygon

def uv(key, u, v): x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def buv(x, y): return uv("blade", (x - BX[0])/(BX[2] - BX[0]), (y - BX[1])/(BX[3] - BX[1]))
def cuv(a, t): return uv("crab", (a - CB[0])/(CB[2] - CB[0]), (CB[3] - t)/(CB[3] - CB[1]))
def skin(F, rings, closed=False, flat=True):       # rings of (point, uv); triangles between them
    for r0, r1 in zip(rings, rings[1:]):
        n = len(r0)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for t in ((r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])): F.append(([p for p, _ in t], [u for _, u in t], flat))
def slab(poly, b, pos, tex, wall, taper=None):       # a closed flat piece: outline, half thickness
    F = []; n = len(poly); th = taper or (lambda p: b)
    for t in tessellate_polygon([[V((*p, 0)) for p in poly]]):
        for s in (1, -1): F.append(([pos(poly[i], s*th(poly[i])) for i in t], [tex(*poly[i]) for i in t], True))
    ring = [[(pos(p, s*th(p)), wall(i/n, v, p)) for i, p in enumerate(poly)] for s, v in ((1, .05), (-1, .6))]; skin(F, ring, True); return F
BP = lambda p, b: (H(p[1]), b, T(p[0]))
def blade(lod):
    R = []
    for x, e, m, k in [STEEL[i] for i in ((0, 2, 4, 6) if lod else range(len(STEEL)))]:
        P = lambda y, b: (BP((x, y), b), buv(x, y)); R.append([P(e, 0), P(m, 1.3), P(k, 0), P(m, -1.3)] if lod else [P(e, 0), P(m, 1.25), P(k, 1.1), P(k, -1.1), P(m, -1.25)])
    F = []; skin(F, R, True); tip = (BP(TIP, 0), buv(*TIP)); n = len(R[0])
    for r, q in ((R[-1], tip), (R[0], (BP((384, 385), 0), buv(384, 385)))):
        if lod and q is not tip: continue       # hidden in the crab
        for i in range(n): t = (r[i], r[(i + 1) % n], q); F.append(([p for p, _ in t], [u for _, u in t], True))
    return F
def waves(lod): return slab(WAVE2 if lod else WAVE, 2.0, BP, buv, lambda u, v, p: uv("gold", .5, v + .1))
CP = lambda p, b: (p[0], b, p[1])
def crab(lod):
    red = lambda u, v, p: cuv(p[0]*.93, 20 + (p[1] - 20)*.93)
    if lod: return [slab([(-3.4, 14), (3.4, 14), (13, 17), (13, 28), (8.6, 34), (5, 25), (-5, 25), (-8.6, 34), (-13, 28), (-13, 17)], 2.6, CP, cuv, red)]
    F = []; q = lambda k, b: [(((x*k), b, 20 + (t - 20)*k), cuv(x*k, 20 + (t - 20)*k)) for x, t in SHELL]
    skin(F, [q(0, 4.3), q(.55, 4.0), q(1, 2.4), q(1, -2.4), q(.55, -4.0), q(0, -4.3)], True, False); parts = [F]
    for s in (1, -1): parts += [slab([(s*x, t) for x, t in CLAWS], 1.7, CP, cuv, red)] + [slab([(s*x, t) for x, t in L], 1.2, CP, cuv, red, lambda p: 1.5 if abs(p[0]) < 8 else 1.1 if abs(p[0]) < 11 else .8) for L in LEGS]
    return parts
def lathe(rows, n, key, flat=False, at=(0, 0), flatb=1):       # rows: t, radius, v
    F = []; skin(F, [[((at[0]*1.0 + (dx if len(q) else 0) + r*cos(2*pi*i/n), r*flatb*sin(2*pi*i/n), t), uv(key, i/n, v)) for i in range(n + 1)] for t, r, v, *q in rows for dx in (q[0] if q else 0,)], False, flat); return F
def sword(lod):
    if lod: return [blade(2), waves(2)] + crab(2) + [lathe([(-13, 2.7, 1), (14.5, 2.7, 0)], 4, "grip"), lathe([(-19.6, 0, 1), (-16.4, 4.0, .5), (-11.2, 2.75, .1)], 4, "gold", True)]       # closes on the grip; no tassel far away
    return [blade(0), waves(0)] + crab(0) + [lathe([(-12.4, 2.6, 1), (-7, 2.75, .8), (0, 2.7, .5), (7, 2.75, .25), (12.6, 2.6, 0)], 8, "grip"),
            lathe([(11.0, 2.5, 1), (11.3, 3.3, .85), (14.6, 3.5, .1), (15.0, 2.4, 0)], 8, "collar", True), lathe([(-19.6, 0, 1), (-19.0, 2.0, .85), (-16.4, 3.7, .5), (-13.0, 3.3, .3), (-11.4, 3.3, .1), (-11.2, 2.4, 0)], 6, "gold", True),
            lathe([(-24.6, 0, 1, 4.9), (-24.6, 1.7, .98, 4.9), (-20.8, 1.05, .46, 4.6), (-20.4, 1.25, .40, 4.5), (-19.4, 1.2, .28, 4.3), (-19.0, .6, .24, 4.1), (-16.6, .55, .05, 3.1), (-16.0, .4, 0, 2.4)], 6, "tassel")]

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
    mat = bpy.data.materials.new("M_warrior_weapon_g5"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g5.png")); e.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g5_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75
    obs = []
    for lod in (0, 2):
        ob = make(sword(lod), "warrior_male_weapon_g5_hq" + ("_lod2" if lod else ""), arm, mat, G); obs.append(ob)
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g5.blend"), compress=True); print("SAVED")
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
    gl_fbx, gl_tex = (os.path.join(HERE, "../g5", f) for f in ("warrior_male_gloves_g5_hq.fbx", "warrior_g5.png"))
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
