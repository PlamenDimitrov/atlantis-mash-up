"""Paints warrior_g6.png and warrior_g6_glow.png (Deep Water set, grade 6). Painting tools from ../g4 and ../g5."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *; from body import ZT, ZB

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#93593f")

# Deep Water palette: weathered planks, old brass, black iron, dark teal and navy cloth, tan rope, coral, teal light
LINE = hx("#16110f")
WO, WOD, WOL, WOS = hx("#7a4c30"), hx("#452818"), hx("#a06a44"), hx("#c99264")
GO_, GOD, GOL, GOX = hx("#a27a33"), hx("#54391a"), hx("#c79f4e"), hx("#fbe6a8")
IR, IRD, IRL, IRS, IRX = hx("#3f434a"), hx("#1f2227"), hx("#5d636c"), hx("#868e99"), hx("#ccd4dc")
NV, NVD, NVL, NVS = hx("#2b3648"), hx("#171e2a"), hx("#3e4d64"), hx("#62758f")
TE, TED, TEL, TES = hx("#285a64"), hx("#15343c"), hx("#38737d"), hx("#5b9aa0")
RO, ROD, ROL = hx("#b08c56"), hx("#5b4126"), hx("#dfc08a")
LE, LED, LEL, LES = hx("#573828"), hx("#2f1d15"), hx("#77503a"), hx("#a5765a")
CO, COD, COL, COX = hx("#d8505a"), hx("#8e2a38"), hx("#ee7b7c"), hx("#ffc2b8")
GL, GLD, GLL, GLX = hx("#3fd6c0"), hx("#0f6f6c"), hx("#8ff5e2"), hx("#eafff8")
FAD = hx("#a8484c")

S, PAD = 3, 8
GLOW = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(WO, np.uint8)
idt = lambda P: P; mir = lambda P: [(-x, z) for x, z in P]

class C:
    def __init__(c, isl, box, bg):
        c.isl, c.b = isl, box; x, y, w, h = ISL[isl]; c.w, c.h = w, h
        c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg)
        c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def paste(c, m, col, blur): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def fill(c, P, col, blur=0, al=1): m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=round(255*al)); c.paste(m, col, blur)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1): m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).line([c.px(p) for p in P], fill=round(255*al), width=max(1, round(w*c.k)), joint="curve"); c.paste(m, col, blur)
    def facets(c, cell, amp, seed):
        r = random.Random(seed); W, H = c.im.size; q = cell*c.k; nx, ny = int(W/q) + 3, int(H/q) + 3
        P = [[((i - 1 + r.uniform(-.36, .36) + .5*(j % 2))*q, (j - 1 + r.uniform(-.36, .36))*q) for i in range(nx)] for j in range(ny)]
        m = Image.new("L", (W, H), 128); d = ImageDraw.Draw(m)
        for j in range(ny - 1):
            for i in range(nx - 1):
                a, b, e, f = P[j][i], P[j][i+1], P[j+1][i+1], P[j+1][i]
                for t in ((a, b, e), (a, e, f)) if r.random() < .5 else ((a, b, f), (b, e, f)): d.polygon(t, fill=round(128 + 127*r.uniform(-1, 1)))
        a = (np.asarray(m.filter(ImageFilter.GaussianBlur(1.5)), float) - 127.5)/127.5
        c.im = Image.fromarray(np.clip(np.asarray(c.im, float)*(1 + amp*a[..., None]), 0, 255).astype(np.uint8))
    def put(c): x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))

def grad(c, st):
    H = c.im.size[1]; y = np.linspace(0, 1, H)
    a = np.stack([np.interp(y, [s[0] for s in st], [s[1][k] for s in st]) for k in range(3)], 1)
    c.im = Image.fromarray(np.repeat(a[:, None], c.im.size[0], 1).astype(np.uint8))
def up(c, P, d): return [(x, y - d*(1 if c.ky > 0 else -1)) for x, y in P]
def iron(c, P, w):
    c.line(P, w*1.36, LINE, .05, .92); c.line(P, w, IR); c.line(up(c, P, -w*.3), w*.34, IRD, .05, .9); c.line(up(c, P, w*.27), w*.36, IRS, .05, .95); c.line(up(c, P, w*.38), w*.13, IRX, 0, .9)
def studs(c, xs, y, r, kx=1):
    for x in xs: c.ell(x, y, r*1.4*kx, r*1.4, LINE, .05, .9); c.ell(x, y, r*kx, r, IRL); c.ell(x - r*.25*kx, y - r*.3*(1 if c.ky > 0 else -1), r*.5*kx, r*.45, IRX, .05)
def lerpc(a, b, t): return tuple(round(a[k] + (b[k] - a[k])*t) for k in range(3))
def rope(c, P, w, seed=0):      # P in units, w in units of c.k: twisted strands
    Q = np.array([c.px(p) for p in P], float); W = w*c.k; seg = np.hypot(*np.diff(Q, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)]); g = ImageDraw.Draw(c.im); at = lambda s: np.array([np.interp(s, cum, Q[:, k]) for k in (0, 1)])
    T = [tuple(q) for q in Q]; g.line(T, fill=LINE, width=round(W*1.25), joint="curve"); g.line(T, fill=ROD, width=round(W), joint="curve"); st = W*.62; s = -st
    while s < cum[-1] + st:
        a = at(min(max(s, 0), cum[-1])); b = at(min(max(s + 2, 0), cum[-1])); t = b - a; t = t/(np.linalg.norm(t) or 1)
        if s < 0 or s > cum[-1]: a = a + t*(s if s < 0 else s - cum[-1])
        n = np.array((-t[1], t[0])); n = n if n[1] < 0 or (abs(n[1]) < .01 and n[0] < 0) else -n; f = lambda u, v: tuple(a + t*u*W + n*v*W)
        g.polygon([f(-.42, -.46), f(-.02, -.48), f(.44, .3), f(.38, .48), f(.02, .46), f(-.36, -.2)], fill=RO); g.polygon([f(-.02, 0), f(.2, -.02), f(.42, .34), f(.34, .46), f(.12, .42)], fill=ROL); s += st
def planks(c, B, y0, y1, seed, tone=0, shade=True):
    """B: boundaries, each a function y -> x. Every plank has its own tint, a light upper-left edge, grain and a dark seam."""
    r = random.Random(seed); Y = np.linspace(y0, y1, 14); lo = 1.1*S/c.k
    for A_, B_ in zip(B, B[1:]):
        t = r.uniform(-.35, .45) + tone; col = lerpc(WO, WOL, t) if t > 0 else lerpc(WO, WOD, -t); e = lambda k: [(lerp(A_(y), B_(y), k), y) for y in Y]
        c.fill(e(0) + e(1)[::-1], col); c.fill(e(.16) + e(.5)[::-1], WOL, .5, .75); c.fill(e(.72) + e(1)[::-1], WOD, .6, .55)
        for _ in range(4):
            k = r.uniform(.15, .9); a, b = sorted((r.uniform(0, 1), r.uniform(0, 1))); i, j = int(a*13), int(b*13) + 1; P = e(k)[i:j+1]
            if len(P) > 1: c.line(P, lo, r.choice((WOD, WOD, WOS)), 0, .75)
        c.line(e(.09), lo*1.5, WOS, 0, .85)
        if r.random() < .6: q = r.randint(3, 10); x, y = e(.55)[q]; w = abs(B_(y) - A_(y)); c.ell(x, y, w*.16, w*.26*abs(c.kx/c.ky), WOD, .05, .9); c.ell(x, y, w*.08, w*.13*abs(c.kx/c.ky), WOL)
    for b in B: c.line([(b(y), y) for y in Y], lo*2.2, LINE)
def trim(c, P, w):      # polished gold edge; upright edges get the light on their left
    a, b = np.array(c.px(P[0])), np.array(c.px(P[-1])); vert = abs(b[1] - a[1]) > 1.6*abs(b[0] - a[0])
    sh = (lambda d: [(x - d*c.k/abs(c.kx), y) for x, y in P]) if vert else (lambda d: up(c, P, d*c.k/abs(c.ky)))
    c.line(P, w*1.45, LINE); c.line(P, w, GO_); c.line(sh(-w*.3), w*.36, GOD, .05, .85); c.line(sh(w*.2), w*.4, GOL, 0, 1); c.line(sh(w*.3), w*.17, GOX, 0, .95)
def trimv(c, x, y0, y1, w): trim(c, [(x, y0), (x, y1)], w)
def rivet(c, x, y, r, kx=1, metal=0):
    b, l = (GO_, GOX) if not metal else (IRL, IRX); u = 1 if c.ky > 0 else -1
    c.ell(x, y, r*1.45*kx, r*1.45, LINE, .02, .95); c.ell(x, y, r*kx, r, b); c.ell(x - r*.25*kx, y - r*.3*u, r*.55*kx, r*.5, l, .02)
def barnacle(c, x, y, r, kx=1):
    c.ell(x, y, r*1.3*kx, r*1.3, LINE, .05, .85); c.ell(x, y, r*1.05*kx, r*1.05, hx("#a89a80")); c.ell(x, y, r*.8*kx, r*.8, hx("#e6dcc4")); c.ell(x, y, r*.42*kx, r*.42, hx("#3a2f28"))
    for q in range(6): a = q*math.pi/3; c.line([(x + r*.5*kx*math.cos(a), y + r*.5*math.sin(a)), (x + r*kx*math.cos(a), y + r*math.sin(a))], r*.14, hx("#8a7b62"))
def folds(c, seed, n, cols, wd=.05):       # broad soft folds
    r = random.Random(seed); x0, y0, x1, y1 = c.b; W, H = x1 - x0, y1 - y0
    for i in range(n): x = x0 + W*(i + r.uniform(.2, .8))/n; c.fill([(x, y0 - H*.05), (x + W*wd*.6, y0 - H*.05), (x + W*wd*r.uniform(1.0, 1.7), y1 + H*.05), (x - W*wd*.6, y1 + H*.05)], cols[i % len(cols)], W*.012, .75)
def polished(c, x0, y0, x1, y1, hl=(.22,), base=None):       # brass sheet: dark foot, light band, clear slanted shine
    X = lambda t: lerp(x0, x1, t); Y = lambda t: lerp(y0, y1, t); h = abs(y1 - y0); q = abs(c.ky)/c.k
    c.rect(x0, y0, x1, y1, GO_); c.rect(x0, Y(.12), x1, Y(.5), GOL, .1*h*q, .8); c.rect(x0, Y(.8), x1, y1, GOD, .1*h*q, .7)
    for t in hl: c.fill([(X(t), Y(.1)), (X(t + .16), Y(.1)), (X(t + .10), Y(.66)), (X(t - .05), Y(.66))], GOX, .03*h*q, .85)
def ironsheet(c, x0, y0, x1, y1, hl=(.24, .62)):
    X = lambda t: lerp(x0, x1, t); Y = lambda t: lerp(y0, y1, t); h = abs(y1 - y0)
    c.rect(x0, y0, x1, y1, IR); c.rect(x0, Y(.3), x1, Y(.62), IRL, .1*h, .9); c.rect(x0, y0, x1, Y(.18), IRD, .07*h, .9); c.rect(x0, Y(.82), x1, y1, IRD, .06*h, .7)
    for t in hl: c.fill([(X(t), Y(.26)), (X(t + .15), Y(.26)), (X(t + .10), Y(.72)), (X(t - .04), Y(.72))], IRS, .04*h, .9); c.fill([(X(t + .035), Y(.3)), (X(t + .1), Y(.3)), (X(t + .085), Y(.5)), (X(t + .025), Y(.5))], IRX, .02*h, .9)
def port(c, x, y, rx, ry, glow=True):       # brass porthole with a closed teal glass
    u = 1 if c.ky > 0 else -1; e = lambda k, dx=0, dy=0: [(x + rx*(dx + k*math.cos(t)), y + u*ry*(dy + k*math.sin(t))) for t in np.linspace(0, 2*math.pi, 48)]; w = lambda k: k*(rx*abs(c.kx) + ry*abs(c.ky))/2/c.k
    c.fill(e(1.06), LINE); c.fill(e(.97), GOD); c.fill(e(.93, -.02, -.03), GO_); c.line(e(.86)[24:47], w(.09), GOL, w(.03)); c.line(e(.90)[26:42], w(.05), GOX, w(.02)); c.fill(e(.70), LINE); c.fill(e(.66), GLD); c.fill(e(.60), GL, w(.03)); c.fill(e(.42, .04, .08), GLL, w(.09))
    c.line(e(.46)[27:37], w(.13), GLX, w(.02)); c.fill(e(.07, .26, .28), GLX, w(.02))
    for q in range(8): a = (q + .5)*math.pi/4; X, Y = x + rx*.83*math.cos(a), y + ry*.83*math.sin(a); c.ell(X, Y, rx*.085, ry*.085, LINE); c.ell(X, Y - u*ry*.01, rx*.055, ry*.055, GOX)
    if glow: GLOW.append((c, e(.64), 0, 215))
def link(c, x, y, rx, ry, w, cols, edge=False, vert=False):       # one chain link, seen flat or on edge
    b, d, l, s = cols; q = abs(c.ky)/abs(c.kx); u = 1 if c.ky > 0 else -1
    if edge: P = [(x - rx, y), (x + rx, y)] if not vert else [(x, y - ry), (x, y + ry)]; c.line(P, w*2.0, LINE); c.line(P, w*1.35, b); c.line(up(c, P, w*.3) if not vert else [(a - w*.3*q, z) for a, z in P], w*.45, s); return
    P = [(x + rx*math.copysign(abs(math.cos(t))**.8, math.cos(t)), y + ry*math.copysign(abs(math.sin(t))**.8, math.sin(t))) for t in np.linspace(0, 2*math.pi, 33)]
    c.line(P + P[1:3], w*1.7, LINE); c.line(P + P[1:3], w, b); c.line(up(c, P, w*.22) + [], w*.4, l); T = sorted(P, key=lambda p: -p[1]*-u)[:1]; c.line(up(c, [p for p in P[17:32]] if u > 0 else [p for p in P[1:16]], w*.25), w*.3, s)

XF = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x))))
def skin_neck(c, back=False):
    if back: c.rect(-1, 180, 46, 171.4, SKIN); c.rect(-1, 176, 46, 172, SKS, 1.2, .6); return
    c.rect(-46, 180, 46, 171.2, SKIN); c.fill([(-13, 172), (13, 172), (9, 166.6), (0, 162), (-9, 166.6)], SKIN); c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 165), (-1.5, 165)], SKL, .8, .5)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 165)], .7, SKD, .4, .7)
def torso_paint():
    T = lambda P: [(XF(*p), p[1]) for p in P]
    c = C("tfront", (-45, ZT, 45, ZB), NV); folds(c, 4, 9, (NVL, NVD, NVL, NVD), .04)
    c.rect(-46, 120, 46, 100, NVD, 3, .7)
    al = [(a/2, ARCH(a)) for a in range(-92, 93, 4)]
    # belly plate: planks in a brass frame with a second arched band
    BX_ = 21.0; full = c.im.copy(); planks(c, [(lambda z, k=k: k) for k in (-24, -15.4, -9.2, -3.1, 3.1, 9.2, 15.4, 24)], 142, 114, 9, .1); m = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(m).polygon([c.px(p) for p in ((-BX_, 142), (BX_, 142), (BX_ - 1.6, 117.4), (0, 115.4), (-BX_ + 1.6, 117.4))], fill=255); im = c.im; c.im = full; c.im.paste(im, (0, 0), m)
    c.fill(al + [(46, 126), (-46, 126)], LINE, 1.2, .55); c.fill([(-BX_, 124.5), (BX_, 124.5), (BX_, 116), (-BX_, 116)], WOD, 1.5, .35)
    b2 = [(x, 131.6 - 7.4*(x/BX_)**2) for x in np.linspace(-BX_, BX_, 25)]; trim(c, b2, 2.7); trim(c, [(x, 116.9 - 1.2*(1 - (x/BX_)**2)) for x in np.linspace(-BX_, BX_, 25)], 2.8)
    for s in (-1, 1): trim(c, [(s*BX_, 136), (s*(BX_ - 1.2), 116)], 1.9); [rivet(c, s*x, 131.6 - 7.4*(x/BX_)**2, .55) for x in (0, 9.5, 18)]
    # chest plate: planks that swell with the chest
    keep = c.im.copy(); planks(c, [(lambda z, k=k: k*(1 + .10*math.sin((z - 128)/42*math.pi))) for k in (-41, -33.5, -26.4, -19.2, -11.8, -4, 4, 11.8, 19.2, 26.4, 33.5, 41)], 172, 128, 3, .18)
    for M in (idt, mir):
        c.fill(M(T([(2, 161), (13, 163.4), (25, 159), (27, 150), (15, 145), (2, 147)])), WOS, 2.6, .42); c.fill(M([(0, 143), (16, 141), (30, 137), (44, 133), (44, 128), (0, 136)]), LINE, 1.6, .5)
    c.facets(8.5, .06, 3); m = Image.new("L", c.im.size, 0); side = [(40.5, 130), (39.2, 142), (36.5, 153), (31.5, 162), (27, 169)]
    ImageDraw.Draw(m).polygon([c.px(p) for p in al + side + [(0, 172)] + [(-x, z) for x, z in side[::-1]]], fill=255); im = c.im; c.im = keep; c.im.paste(im, (0, 0), m)
    trim(c, [(x, z + 1.5) for x, z in al], 3.4)
    for M in (idt, mir): trim(c, M(side), 2.2); [rivet(c, *q, .62) for q in M([(10, ARCH(20) + 1.6), (21, ARCH(42) + 1.6), (32, ARCH(64) + 1.6), (39.6, 137.5), (35.3, 156)])]
    for x, z in PORT: port(c, XF(x, z), z, 3.9 if abs(x) < 1 else 4.1, 5.2)
    skin_neck(c); V = [(a/2, NL(a)) for a in range(-92, 93, 4)]; c.fill([(-46, 169)] + [(-20, 172), (-11, 171.2), (-5, 165), (0, 162)] + [(5, 165), (11, 171.2), (20, 172), (46, 169), (46, 160), (0, 160), (-46, 160)], NV) if False else None
    for M in (idt, mir): c.fill(M([(46, 171.2), (13, 171.2), (4.5, 163.2), (30, 165), (46, 167)]), NV); c.line(M([(13, 171.2), (4.5, 163.2)]), .8, NVS)
    trim(c, [(x, z - 1.5) for x, z in V], 3.4)
    for s in (-1, 1): c.fill([(s*x, z) for x, z in ((21, 168), (26.5, 168.4), (27, 160.6), (24, 158.6), (21.4, 160))], LINE); c.fill([(s*x, z) for x, z in ((21.6, 167.6), (25.9, 168), (26.3, 161), (24, 159.4), (22, 160.4))], GO_); c.fill([(s*x, z) for x, z in ((22.2, 167), (24.4, 167), (24, 162), (22.4, 162))], GOL, .3); rivet(c, s*24.1, 162.4, .95)
    c.put()
    c = C("tback", (0, ZT, 45, ZB), NV); folds(c, 6, 5, (NVL, NVD), .05); c.rect(-1, 120, 46, 100, NVD, 3, .7); planks(c, [(lambda z, k=k: k) for k in (-4, 5, 14, 23, 32, 40, 48)], 133, 117, 5, .1)
    trim(c, [(-2, 131.8), (47, 131.8)], 3.2); trim(c, [(-2, 117), (47, 117)], 2.8); skin_neck(c, True); trim(c, [(-2, 167.9), (47, 167.5)], 3.2); c.put()

def cape_paint():       # seen from behind; points in cm on the cloth
    c = C("cape", (-44, CTOP, 44, CLOW), TE); g = lambda P: [(44*x/CW(z), z) for x, z in P]; W = 88/10
    c.rect(-46, 170, 46, 150, TED, 5, .55)
    for i in range(-5, 6):        # broad folds, light on the ridges of the mesh
        x = i*W
        if (i + 5) % 2: c.fill([(x - 1.2, 160), (x + 1.2, 160), (x + 3.4, 40), (x - 3.4, 40)], TEL, 1.1, .85); c.fill([(x - 1.6, 150), (x - .6, 150), (x - 1.0, 44), (x - 2.6, 44)], TES, .7, .45)
        else: c.fill([(x - .8, 164), (x + .8, 164), (x + 2.6, 40), (x - 2.6, 40)], TED, 1.1, .8)
    for k in range(3): q = [(u*(13 + 2*k), 160 - 5*k - 5.5*(1 - u*u)) for u in np.linspace(-1, 1, 15)]; c.line(g(q), 1.7, TED, .5, .8); c.line(up(c, g(q), 1.6), 1.1, TES, .4, .6)
    # the big faded anchor
    ring = [(4.4*math.sin(t), 122 + 4.4*math.cos(t)) for t in np.linspace(0, 2*math.pi, 25)]; arm = [(18.6*math.sin(t), 98 - 19.5*math.cos(t)) for t in np.linspace(-1.22, 1.22, 25)]
    def anchor(col, d, bl, al):
        c.line(g(ring), 2.3 + d, col, bl, al); c.line(g([(0, 118), (0, 80)]), 4.4 + d, col, bl, al); c.line(g([(-11.5, 110.5), (11.5, 110.5)]), 3.6 + d, col, bl, al)
        for s in (-1, 1): c.line(g([(s*11.5, 113), (s*11.5, 108)]), 2.0 + d, col, bl, al); c.fill(g([(s*(x), z) for x, z in ((21.8 + d*.4, 101.5 + d*.5), (11.8 - d*.4, 93.4), (15.6, 91), (21.6 + d*.4, 86.4 - d*.4))]), col, bl, al)
        c.line(g(arm), 4.6 + d, col, bl, al); c.fill(g([(-5.6, 81), (5.6, 81), (0, 72.6 - d*.5)]), col, bl, al)
    anchor(TED, 1.8, .5, .75); anchor(FAD, 0, .05, .95)
    r = random.Random(5)
    for i in range(-5, 6):       # the folds go over the paint
        x = i*W; c.fill([(x - 1, 130), (x + 1, 130), (x + 2.6, 60), (x - 2.6, 60)], TED if (i + 5) % 2 == 0 else COL, 1.1, .32 if (i + 5) % 2 == 0 else .16)
    for P in ([(-14, 96), (-9, 91), (-11, 87)], [(1, 108), (3, 101), (-1, 95)], [(12, 99), (16, 92)]): c.line(g(P), .7, TE)
    c.rect(-46, 66, 46, 40, TED, 5, .6)
    H = [(-44 + 88*i/10, CBOT + h) for i, h in enumerate(HEM)]; c.line([(x, z + .8) for x, z in H], 2.0, TES, .15, .95); c.line(H, .8, hx("#9cc6c4"), .1, .8)
    for s in (-1, 1): c.line([(s*43.4, 164), (s*43.4, 44)], 1.3, TES, .2, .8)
    for x, z, h in ((-29, 104, 6.0), (31, 98, 5.2), (22, 73, 4.6)):        # holes, painted
        O = [(x, z + h), (x + h*.55, z + h*.2), (x + h*.35, z - h*.8), (x - h*.3, z - h), (x - h*.55, z)]; c.line(O + O[:1], 1.5, TES); c.fill(O, hx("#0d1519"))
    for s in (1, -1):
        P = [(s*lerp(-20, 31, t), lerp(159, 127.5, t) - 5*math.sin(t*math.pi)) for t in np.linspace(-.12, 1.12, 26)]; c.line(up(c, g(P), -1.6), 5.4, TED, .8, .8); rope(c, g(P), 4.0)
    c.put()
    c = C("capein", (0, 0, 59, 34), TED); [c.rect(x, -5, x + 4, 44, TE, 1.5, .7) for x in range(3, 60, 12)]; c.put()

def shoulders():
    for isl, L_ in (("guardR", 0), ("guardL", 1)):
        c = C(isl, (0, 0, 180, 226), IR); h = 226/3
        for i in range(3):
            y0, y1 = i*h, (i + 1)*h; ironsheet(c, -9, y0, 189, y1 - 8, ((.2, .66), (.3, .7), (.16, .58))[i] if L_ else ((.12, .72), (.24, .6), (.4, .74))[i])
            for x, y, a in ((40, 30, .4), (126, 44, -.5), (150, 26, .7)): X = x + 8*i*(1 if L_ else -1); c.line([(X, y0 + y), (X + 9, y0 + y + 9*a)], 1.1, IRD); c.line([(X, y0 + y + 1.4), (X + 9, y0 + y + 9*a + 1.4)], .7, IRS, 0, .8)
            if i == 0: trim(c, [(-9, 6.5), (189, 6.5)], 13)
            trim(c, [(-9, y1 - 6.5), (189, y1 - 6.5)], 11.5 if i < 2 else 13)
            for x in (5, 175): trim(c, [(x, y0 + (12 if i == 0 else 0)), (x, y1)], 7)
            for x in (28, 90, 152): rivet(c, x, y1 - 6.8, 2.7)
        if not L_:       # coral crust under the branches, barnacles
            r = random.Random(3); B_ = [(90 + 30*math.cos(t)*(1 + .28*math.sin(5*t)), 45 + 17*math.sin(t)*(1 + .3*math.cos(4*t))) for t in np.linspace(0, 2*math.pi, 40)]; c.line(B_, 3, LINE); c.fill(B_, COD); c.fill([(90 + (x - 90)*.86, 43 + (y - 45)*.8) for x, y in B_], CO, 1.5)
            for _ in range(16): c.ell(90 + r.uniform(-22, 22), 44 + r.uniform(-10, 9), 1.7, 1.5, COX, .2, .8)
            barnacle(c, 134, 50, 5.5); barnacle(c, 145, 41, 3.8); barnacle(c, 48, 52, 4.5); barnacle(c, 120, 118, 4.5)
        else: c.ell(90, 47, 44, 17, IRD, 5, .8); barnacle(c, 146, 122, 4.8); barnacle(c, 40, 196, 4.2)
        c.put()
    c = C("ball", (0, 0, 59, 59), IR); c.ell(29, 29, 34, 34, IRD); c.ell(26, 24, 23, 21, IR, 6); c.ell(23, 19, 14, 12, IRL, 4); c.ell(21, 15.5, 7.5, 6, IRS, 2); c.ell(20, 14, 3.6, 2.8, hx("#f2f6fa"), .8); c.line([(12, 47), (28, 53), (45, 47)], 2, IRL, 1.5, .8); c.put()
    c = C("coral", (0, 0, 59, 105), CO); grad(c, [(0, COX), (.16, COL), (.45, CO), (.8, CO), (1, COD)]); c.rect(-9, -9, 6, 120, COD, 5, .45); c.rect(22, -9, 32, 95, COL, 4, .7); r = random.Random(2)
    for _ in range(26): c.ell(r.uniform(2, 57), r.uniform(12, 98), 1.5, 1.7, COX, .2, .75)
    c.put()
    c = C("port", (-1, -1, 1, 1), GOD); port(c, 0, 0, .97, .97); c.put()

def head_paint():
    c = C("helm", (0, 206.6, 180, 163), GO_); c.k = abs(c.ky); K = 3.4
    c.fill([(10, 205), (170, 205), (160, 194), (20, 194)], GOL, 2.2, .85); c.fill([(84, 203), (122, 203), (116, 196), (88, 196)], GOX, 1.3, .8); c.fill([(150, 203), (172, 203), (168, 197), (152, 197)], GOX, 1.4, .55); c.rect(-1, 193, 181, 188, GOD, 1.4, .55)
    c.facets(7, .06, 21)
    c.rect(86, 189, 181, 163, GO_); c.rect(86, 186.4, 181, 179, GOL, 1.6, .9); c.fill([(112, 186), (140, 186), (134, 177.6), (114, 177.6)], GOX, .9, .85); c.rect(86, 176, 181, 172.6, GOD, 1, .75); c.line([(80, 189), (181, 189)], .7, LINE); c.line([(80, 188.3), (181, 188.3)], .5, GOX); trim(c, [(86, 171.8), (181, 171.8)], 2.0)
    cu = lambda y, z: (180*(.06 + .42*(y + 14.5)/14.5), z); c.fill([(-1, 187.2), (86, 187.2), (86, 160), (-1, 160)], GO_)
    c.fill([cu(-14, 180), cu(-3, 184), cu(-3, 174), cu(-12, 168)], GOL, 1.0, .95); c.fill([cu(-12.2, 180), cu(-7.4, 182.6), cu(-8.4, 173), cu(-12, 171)], GOX, .8, .85)
    Eg = [(-13.4, 189.5), (-11.6, 183), (-14.8, 178.4), (-14.4, 171), (-13.0, 164.0), (-8.4, 164.0), (-3, 171), (-.6, 178.4), (0, 183), (-.5, 189.5)]; q = (-7.6, 177); trim(c, [cu(q[0] + (y - q[0])*.91, q[1] + (z - q[1])*.945) for y, z in Eg], 1.3)
    for y, z, r_ in ((-6.2, 179.5, 1.25), (-9.6, 175, 1.0), (-5.4, 173.4, .8)): barnacle(c, *cu(y, z), r_, 4.0)
    # peaked brow band
    lo = lambda a: 188.6 - 2.0*max(0, 1 - a/27); hi = lambda a: 193.2 + 4.6*max(0, 1 - a/54); Q = np.linspace(-6, 80, 30); L = [(a, lo(abs(a))) for a in Q]; H = [(a, hi(abs(a))) for a in Q]
    c.fill([(a, z + .6) for a, z in H] + L[::-1], LINE); c.fill(H + L[::-1], GO_); c.fill([(a, z - .5) for a, z in H] + [(a, lerp(z, hi(abs(a)), .45)) for a, z in L[::-1]], GOL, .4, .9); c.fill([(3, 196), (14, 194.6), (12, 190), (3, 189.6)], GOX, .5, .8); c.fill([(40, 193), (52, 192.4), (50, 190), (40, 190)], GOX, .4, .7)
    trim(c, [(a, z - .5) for a, z in H], 1.0); trim(c, [(a, z + .7) for a, z in L], 1.3); c.fill([(10, 191.6), (20, 192.6), (18, 190.4)], LINE, .1); rivet(c, 72, 190.8, 1.0, K)
    for a, z, r_ in ((66, 199, 1.35), (80, 195.4, .95), (118, 193.6, 1.1), (140, 199.5, 1.4), (150, 183, 1.2), (104, 180, .9)): barnacle(c, a, z, r_, K)
    c.put()
    c = C("cannon", (0, 0, 134, 120), IR); c.rect(-9, -9, 52, 130, IRL, 9, .95); c.rect(12, -9, 34, 130, IRS, 5, .95); c.rect(18, -9, 25, 130, IRX, 2, .9); c.rect(84, -9, 150, 130, IRD, 12, .95); c.rect(122, -9, 150, 130, IR, 5, .8); y = lambda t: 120*(t + 19.6)/40.2
    for t, w in ((-13.2, 5), (-3, 5.5), (6, 5.5), (15.4, 5)): c.rect(-9, y(t) - w, 143, y(t) + w, LINE, .4, .95); c.rect(-9, y(t) - w + 1.6, 143, y(t) + w - 1.6, IR); c.rect(-9, y(t) - w + 1.6, 60, y(t) - w + 4, IRS, .4); c.rect(8, y(t) - w + 1.6, 34, y(t) + w - 2, IRX, 1.4, .8); c.rect(84, y(t) - w, 143, y(t) + w, IRD, 6, .7)
    c.rect(-9, y(17.4), 143, y(20.6), IRL); c.rect(4, y(17.4), 36, y(20.6), IRX, 2); c.rect(90, y(17.4), 143, y(20.6), IR, 4); c.line([(-9, y(17.3)), (143, y(17.3))], 1.6, LINE); c.put()
    c = C("bore", (-1, -1, 1, 1), GLD); c.k = 27*S; c.ell(0, 0, .97, .97, GL, .06); c.ell(0, .04, .7, .7, GLL, .12); c.ell(-.05, -.02, .4, .4, GLX, .12); c.line([(.72*math.cos(t), .72*math.sin(t)) for t in np.linspace(3.5, 4.9, 12)], .14, GLX, .02); GLOW.append((c, [(1.3*math.cos(t), 1.3*math.sin(t)) for t in np.linspace(0, 6.28, 24)], 0, 235)); c.put()
    c = C("brass", (0, 0, 110, 110), GO_); polished(c, -9, -9, 119, 119, (.2, .62)); trim(c, [(-9, 103), (119, 103)], 9); [trim(c, [(x, -9), (x, 104)], 7) for x in (4, 106)]; c.ell(54, 48, 17, 17, LINE); c.ell(54, 48, 14.6, 14.6, GO_); c.ell(50, 43, 8, 7, GOX, 2); rivet(c, 20, 86, 4.5); rivet(c, 90, 86, 4.5); c.put()
    c = C("bell", (0, 0, 59, 80), GO_); c.rect(16, -9, 44, 90, GOD, 7, .8); c.rect(-9, -9, 8, 90, GOL, 4, .9); c.rect(46, -9, 57, 90, GOX, 2.5, .95); c.rect(-9, -9, 2, 90, GOL, 2, .9)
    for y_ in (13, 45, 68): c.line([(-9, y_), (68, y_)], 2.2, GOD, .2); c.line([(-9, y_ + 2.4), (68, y_ + 2.4)], 1.6, GOX, .2, .8)
    c.rect(-9, 76.6, 68, 95, LINE); c.put()

def woodplank(c, x0, x1, y0, y1, seed, tone=0):
    r = random.Random(seed); k = (x1 - x0); col = lerpc(WO, WOL if tone > 0 else WOD, abs(tone)); X = lambda t: x0 + k*t
    c.rect(x0, y0, x1, y1, col); c.rect(X(.12), y0, X(.5), y1, WOL, .1*k, .8); c.rect(X(.74), y0, x1, y1, WOD, .08*k, .75); c.rect(X(.04), y0, X(.11), y1, WOS, .015*k, .9)
    for _ in range(6): a, u = r.uniform(.15, .9), r.uniform(0, .7); P = [(X(a + .02*math.sin(3*t)), lerp(y0, y1, u + .3*t)) for t in np.linspace(0, 1, 6)]; c.line(P, .032*k, r.choice((WOD, WOD, WOS)), 0, .8)
    c.line([(x0, y0), (x0, y1)], .06*k, LINE); c.line([(x1, y0), (x1, y1)], .06*k, LINE)

def main():
    torso_paint(); cape_paint(); shoulders(); head_paint()
    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)       # bare upper arm, same paint as the other grades; ragged blue sleeve under the plates
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9); c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85); c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85); c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85); c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7)
    c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8); c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5); c.facets(5.5, .055, 11)
    J = [(-190 + 380*i/18, 18.6 + (1.7 if i % 2 else -1.0)) for i in range(19)]; c.fill([(x, z + 1.6) for x, z in J] + [(190, -4), (-190, -4)], SKD, .9, .7); c.fill(J + [(190, -4), (-190, -4)], NV); [c.fill([(x, -3), (x + 14, -3), (x + 18, 17), (x - 3, 17)], NVL, .8, .8) for x in range(-170, 170, 62)]; c.line(J, .8, NVS, .1); c.put()

    c = C("belt", (-39, 0, 39, 21), LE); c.k = abs(c.ky); c.rect(-42, -2, 42, 3, NV); c.line([(-42, 2.6), (42, 2.6)], .6, LINE); c.rect(-42, 3, 42, 6.5, LEL, .8, .9); c.rect(-42, 3.0, 42, 3.6, LES, .1); c.rect(-42, 15, 42, 19.6, LEL, .8, .8); c.rect(-42, 7, 42, 14.8, LED, .8, .95); c.line([(-42, 19.4), (42, 19.4)], .5, LES); c.rect(-42, 19.9, 42, 23, LINE)
    for x in np.arange(-39, 40, 6.5): link(c, x + 3.25, 10.9, 1.9, 0, 1.35, (IR, IRD, IRL, IRX), True)
    for x in np.arange(-39, 40, 6.5): link(c, x, 10.9, 2.7, 1.95, 1.35, (IRL, IRD, IRS, IRX))
    c.put()
    c = C("cloth", (-45, 100, 45, 48), NV); c.k = 2.7*S; c.rect(-46, 101, 46, 90, NVD, 2, .8); folds(c, 8, 13, (NVL, NVD, NVL), .035); folds(c, 9, 6, (NVS,), .012); c.rect(-46, 60, 46, 46, NVL, 3, .6); r = random.Random(4)
    for _ in range(18): x, z = r.uniform(-44, 44), r.uniform(50, 66); c.line([(x, z), (x + r.uniform(-1, 1), z - 7)], .5, NVS, .1, .8)
    H = [(-45 + 5.625*i, hem(i + 8, -90 + 11.25*i)) for i in range(17)]; c.line([(x, z + .9) for x, z in H], 1.9, NVS, .15, .95); c.line([(x, z + .3) for x, z in H], .7, hx("#93a6bd"), .1, .9)
    c.put()
    c = C("skfar", (-45, 99, 45, 54), NV); c.k = 2.5*S; folds(c, 8, 9, (NVL, NVD), .035); c.rect(-46, 60, 46, 50, NVL, 2, .8)
    for j, (a, k) in enumerate(PLK[:4] + PLK[7:11]): woodplank(c, a/2 - 5.5, a/2 + 5.5, 100, 72, j, .2 if k % 2 else -.15); c.line([(a/2 - 5.5, 73), (a/2, 70.5), (a/2 + 5.5, 73)], .9, LINE); rivet(c, a/2 - 2.6, 76, .7, 1, 1); rivet(c, a/2 + 2.6, 76, .7, 1, 1)
    for s in (-1, 1): c.line([(s*4.8, 101), (s*4.8, 78)], 2.4, LINE); c.line([(s*4.8, 101), (s*4.8, 78)], 1.7, RO)
    c.fill([(-1, 101), (1, 101), (2.4, 92), (3.4, 88), (-3.4, 88), (-2.4, 92)], LINE, .3); c.fill([(-.7, 101), (.7, 101), (1.9, 92), (2.9, 88.6), (-2.9, 88.6), (-1.9, 92)], GOL); c.line([(-.6, 98), (-1.0, 90)], .7, GOX); c.put()
    c = C("plank", (0, 0, 234, 226), WO)
    for i, tn in enumerate((.15, -.2, .3, 0, -.1)):
        x0, x1 = i*46.8 + .4, (i + 1)*46.8 - .4; woodplank(c, x0, x1, -9, 240, 20 + i, tn); m = (x0 + x1)/2; c.rect(x0, -9, x1, 22, LINE, 9, .7)
        P = [(x0 + 1, 183), (x0 + 13, 209), (x1 - 13, 209), (x1 - 1, 183)]; c.fill(P + [(x1, 240), (x0, 240)], WOD, .5); c.line(P, 3, LINE, .2); c.line(up(c, P, 3), 1.6, WOS, .2); [rivet(c, m + s*11, 186, 4.3, 1, 1) for s in (-1, 1)]
    barnacle(c, 2.5*46.8 - 6, 120, 6); barnacle(c, 2.5*46.8 + 6, 134, 4.4); c.line([(3.4*46.8, 60), (3.5*46.8, 84), (3.42*46.8, 108)], 2.2, LINE, .3); c.put()
    c = C("knee", (0, 0, 110, 100), GO_); polished(c, -9, -9, 119, 109, (.2,)); c.fill([(55, 14), (96, 26), (92, 74), (55, 88)], GOD, 5, .55); c.line([(55, 10), (55, 90)], 2.4, GOX, .6)
    for P in ([(-9, 5), (119, 5)], [(-9, 95), (119, 95)], [(12, 0), (12, 100)], [(98, 0), (98, 100)]): trim(c, P, 9)
    [rivet(c, x, y, 3.8) for x in (26, 84) for y in (22, 78)]; c.put()
    c = C("ropeend", (0, 0, 54, 258), RO); rope(c, [(27, -30), (27, 190)], 62); [c.rect(a, -9, b, 190, ROD, 5, .6) for a, b in ((-9, 5), (49, 63))]; c.rect(-9, 184, 63, 210, LINE); c.rect(-9, 187, 63, 207, RO); [c.line([(-9, y), (63, y + 2)], 1.4, ROD) for y in (191, 196, 201)]; c.rect(-9, 210, 63, 270, RO); r = random.Random(2)
    for i in range(17): x = -4 + i*3.8; c.line([(27 + (x - 27)*.7, 208), (x, 270)], 1.8, ROD if i % 2 else ROL, .3, .9)
    c.rect(-9, 208, 63, 216, ROD, 2, .8); c.put()
    C("dark", (0, 0, 1, 1), hx("#2a1d14")).put()

    c = C("leg", (-180, 98, 180, 36), NV); c.k = abs(c.ky); [c.fill([(s*190, 101), (s*110, 101), (s*124, 32), (s*190, 32)], NVD, 3, .7) for s in (-1, 1)]; r = random.Random(12)
    c.fill([(-60, 74), (40, 74), (50, 52), (-60, 52)], NVL, 3, .9); c.rect(-200, 100, 200, 65, NVD, 3, .85)
    for x, z, d in ((-120, 78, 9), (-60, 72, -10), (0, 80, 8), (55, 70, 10), (115, 76, -9), (165, 66, 8), (-160, 62, -8), (-85, 57, 7), (-15, 60, -9), (80, 56, -7)): q = [(x - 34, z + d), (x - 6, z + .15*d), (x + 34, z - .5*d)]; c.fill([q[0], (x, z + 1.6), q[2], (x, z - 2.4)], NVD, 1.0, .95); c.fill([(p + 2, y + 2.6) for p, y in (q[0], (x, z + 1.4), q[2], (x, z - .8))], NVS, 1.0, .7)
    c.facets(6.5, .05, 17); c.rect(-200, 50.4, 200, 32, LINE); c.rect(-200, 49.8, 200, 32, LE); [c.rect(x, 49.8, x + 7, 32, LED, .2) for x in range(-180, 180, 18)]; c.put()

    c = C("shin", (-180, 50, 180, 10), LE); c.k = abs(c.ky); c.rect(-200, 46, 200, 24, LEL, 3, .8); c.rect(-200, 22, 200, 8, LED, 2.5, .8); c.facets(6, .09, 9)
    for x in (-126, 108): c.fill([(x, 42), (x + 20, 42), (x + 16, 26), (x + 2, 26)], LES, 1.4, .6)
    c.rect(-200, 55, 200, 45.4, LINE); c.rect(-200, 55, 200, 45.9, LEL); c.line([(-200, 47.8), (200, 47.8)], .6, LES)
    c.fill([(-70, 50), (70, 50), (70, 13), (-70, 13)], LINE, .2); c.fill([(-66, 50), (66, 50), (66, 13.8), (-66, 13.8)], GO_); c.fill([(-50, 45), (0, 45), (0, 17), (-48, 17)], GOL, 1.2, .95); c.fill([(-42, 44), (-22, 44), (-24, 25), (-38, 25)], GOX, .8, .85); c.fill([(34, 43), (46, 43), (44, 28), (36, 28)], GOL, .7, .9); c.fill([(2, 48), (26, 48), (26, 14), (2, 14)], GOD, 1.5, .35); c.rect(-66, 19, 66, 14, GOD, 1.5, .6)
    for x in (-22, 22): c.line([(x, 50), (x, 14)], .7, LINE); c.line([(x + 3, 50), (x + 3, 14)], .4, GOX)
    trim(c, [(-66, 15.2), (66, 15.2)], 2.0); [trim(c, [(s*60.5, 50), (s*60.5, 14)], 1.7) for s in (-1, 1)]
    for s in (1, -1): P = [(d, 32.6 + s*3.4*math.cos(math.radians(d*2 - 90))) for d in range(-212, 213, 8)]; c.line(up(c, P, -1.0), 3.0, LINE, .6, .6); rope(c, P, 2.2)
    P = [(d, 21.4 + .7*math.sin(math.radians(d))) for d in range(-212, 213, 8)]; c.line(up(c, P, -1.0), 3.0, LINE, .6, .6); rope(c, P, 2.2); c.rect(-200, 13.0, -70, 12, LED); c.put()

    c = C("fore", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky); [c.rect(s*200, 29, s*125, 36, SKS, 1, .7) for s in (-1, 1)]; c.line([(-200, 35), (200, 35)], 1.0, SKD, .4, .8)
    c.rect(-200, 35.2, 200, 66, LE); c.rect(-70, 37, 70, 57, LEL, 1.5, .85); c.facets(4, .08, 6); c.rect(-200, 35.1, 200, 36.6, LINE); c.rect(-200, 35.3, 200, 36.3, LES)
    q = lambda s, a=.7, p=0: [(d, s + a*math.sin(math.radians(d + p))) for d in range(-208, 209, 8)]
    for s, a, p in ((44.6, 2.4, 90), (41.0, .7, 0), (46.4, .7, 0), (51.4, .7, 0)): c.line(up(c, q(s, a, p), .7), 2.9, LED, .5, .8); rope(c, q(s, a, p), 2.3)
    c.rect(-200, 55.0, 200, 57.4, LINE); c.rect(-200, 55.4, 200, 57, LEL); c.rect(-200, 55.4, 200, 55.9, LES); c.put()

    G1, G2, G3 = LE, LEL, LED        # fingerless leather gloves with a painted chain over the knuckles
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky); c.rect(150, -7, 215, 7, SKS, .8, .5); c.facets(2.6, .05, 29); c.rect(-20, -7, 132, 7, G1); c.rect(8, -7, 65, 7, G2, .8, .9); c.rect(228, -7, 380, 7, G1); c.rect(255, -7, 330, 7, G3, .8, .75); c.rect(224, -7, 236, 7, LINE, .12, .9)
    for y in (-2.7, .15, 2.9): c.line([(92, y), (232, y)], .36, hx("#5f3424"), .04, .95); c.line([(82, y), (132, y)], .45, LINE, .04)
    c.rect(126, -7, 133, 7, LINE); c.rect(121, -7, 126, 7, LES, .05, .9)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(146, y, 11, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7)
    c.rect(40, -7, 74, 7, LED, .3, .7)
    for y in np.arange(-5.6, 6, 2.8): link(c, 57, y + 1.4, 0, .55, .6, (GO_, GOD, GOL, GOX), True, True)
    for y in np.arange(-5.6, 6, 2.8): link(c, 57, y, 10.5, .85, .5, (GOL, GOD, GOX, GOX))
    c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.0, 7, 6.3, SKS, .15, .9); c.ell(1.6, 7, 1, .9, SKL, .15, .9); c.rect(-1, -1, 7, 4.8, G1); c.rect(1, 0, 2.6, 4.2, G2, .4, .9); c.rect(-1, 4.4, 7, 4.9, LINE); c.put()

    c = C("foot", (0, 0, 36, 10), LE); c.k = abs(c.ky); c.rect(-2, -1, 38, 3.6, LEL, 1, .8); c.rect(-2, 5, 38, 8.2, LED, 1, .8); c.facets(4, .07, 37)
    c.fill([(13, -1), (19.6, -1), (18.4, 6.6), (12.4, 6.6)], LINE); c.fill([(13.5, -1), (19.1, -1), (17.9, 6.1), (12.9, 6.1)], GO_); c.fill([(14, -1), (17, -1), (16.2, 5), (13.6, 5)], GOL, .2); c.rect(14.4, -1, 15.6, 3.4, GOX, .3, .9); rivet(c, 15.4, 5, .5)
    P = [(22.4, -1), (23.0, 3), (24.8, 8.2)]; c.fill(P + [(38, 8.2), (38, -1)], LINE); c.fill([(23.0, -1), (23.6, 3), (25.4, 7.8), (38, 7.8), (38, -1)], GO_); c.fill([(24, -1), (35, -1), (34, 4), (25.2, 4)], GOL, .6); c.fill([(25.4, -1), (31, -1), (30, 2.2), (26, 2.2)], GOX, .5, .95); c.rect(25, 6, 38, 7.8, GOD, .5, .85); trim(c, [(23.5, -1), (24.1, 3), (25.8, 7.8)], .7)
    c.rect(-2, 8.0, 38, 12, LINE); c.rect(-2, 8.3, 38, 9.2, LES); c.rect(-2, 9.2, 38, 12, LED); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g6.png"))
    g = Image.new("L", (1024*S, 1024*S)); d = ImageDraw.Draw(g)
    for c, P, w, lv in GLOW: x, y, *_ = ISL[c.isl]; d.polygon([((x - PAD)*S + p[0], (y - PAD)*S + p[1]) for p in map(c.px, P)], fill=lv)
    g.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)).convert("RGB").save(os.path.join(HERE, "warrior_g6_glow.png")); print("PAINTED")

if __name__ == "__main__": main()
