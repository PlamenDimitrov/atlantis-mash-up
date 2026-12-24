"""Paints warrior_g4.png and warrior_g4_glow.png (Frost set, grade 4, 5 Revnsfjord). Painting tools from ../g3."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *; from body import ZT, ZB

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#93593f")

# Frost palette: ship planks, worn iron, grey and cream fur, pale wood, tan rope, a little ice blue
LINE = hx("#1c1613")
WO, WOD, WOL, WOS = hx("#74523a"), hx("#432c1e"), hx("#9a7552"), hx("#c39d72")
IR, IRD, IRL, IRS, IRX = hx("#5d646d"), hx("#363b42"), hx("#838c96"), hx("#aab4bd"), hx("#dfe6ea")
FU, FUD, FUL, FUX = hx("#9a948c"), hx("#5c5650"), hx("#c2bbaf"), hx("#ece5d6")
PW, PWD, PWL, PWX = hx("#c09c68"), hx("#7d5c36"), hx("#dcc08c"), hx("#f4e3b8")
RO, ROD, ROL = hx("#b08c56"), hx("#62472a"), hx("#dfc08a")
LE, LED, LEL, LES = hx("#5e3f2b"), hx("#33211a"), hx("#7d583d"), hx("#a57c58")
TR, TRD, TRL = hx("#453d37"), hx("#28231f"), hx("#62574e")
SA, SAD, SAL, SG, SGD = hx("#d6cdb8"), hx("#a1967f"), hx("#efe8d6"), hx("#6d6c6b"), hx("#565452")
ICE, ICEL = hx("#5cc8f2"), hx("#dcf8ff")

S, PAD = 3, 8
GLOW = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(IR, np.uint8)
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
def rune(c, x, y, h, w):        # one small ice blue rune, glowing
    for P in ([(x, y - h), (x, y + h)], [(x, y - h*.7), (x + w, y - h*.05), (x, y + h*.35)]):
        c.line(P, h*.62, LINE, h*.1, .8); c.line(P, h*.34, ICE); c.line(P, h*.14, ICEL); GLOW.append((c, P, h*.3))
FB, FD, FM, FT = hx("#81766b"), hx("#40372f"), hx("#a09485"), hx("#d3c8b5")       # fur: warm grey, gaps, light tuft, tips
def fur(c, y0, y1, ln, wd, seed):
    """Long pointed tufts that run down over a dark warm ground, uneven and overlapping, each lighter towards its tip. ln, wd in texture pixels."""
    r = random.Random(seed); W, H = c.im.size; Y0, Y1 = sorted((c.px((0, y0))[1], c.px((0, y1))[1])); ln, wd = min(ln*S, (Y1 - Y0)*.9), wd*S; T = [0, .12, .3, .5, .7, .86, 1]; Q = [.35, .8, 1, .92, .66, .34, 0]
    lay = Image.new("RGB", (W, H), lerpc(FB, FD, .6)); msk = Image.new("L", (W, H)); gm = ImageDraw.Draw(msk); L = []
    x = -wd
    while x < W + wd:       # groups of tufts with a dark gap between them
        gw = wd*r.uniform(2.2, 3.6)
        for row in range(max(1, round((Y1 - Y0)/(ln*.55)))):
            for _ in range(4): l = ln*r.uniform(.7, 1.3); L.append((min(Y1 + .04*ln, Y1 - row*ln*.55 + r.uniform(-.28, .2)*ln), x + gw*r.uniform(.06, .86), wd*r.uniform(.6, 1.25), l, r.uniform(-.12, .12)))
        x += gw
    L.sort(key=lambda t: -t[0] + r.uniform(-.2, .2)*ln)
    for ye, x, w, l, k in L:        # lowest first, the upper ones fall over them
        t0 = lerp(-.25, .75, r.random()**1.3); body = lerpc(FB, FM, t0) if t0 > 0 else lerpc(FB, FD, -t0); X = lambda t: x + k*l*t*t; Y = lambda t: ye - l + l*t; low = max(0, min(1, (ye - Y0)/(Y1 - Y0)))
        m = Image.new("L", (W, H)); sh = lambda f, u=0, dx=0: [(X(t) - w*q*f/2 + dx, Y(t)) for t, q in zip(T, Q) if t >= u] + [(X(t) + w*q*f/2 + dx, Y(t)) for t, q in list(zip(T, Q))[::-1] if t >= u]
        bx = (int(x - 1.5*w - abs(k)*l) - 9, int(ye - l) - 9, int(x + 1.5*w + abs(k)*l) + 9, int(ye) + 9); bw, bh = bx[2] - bx[0], bx[3] - bx[1]; sub = lambda P: [(p[0] - bx[0], p[1] - bx[1]) for p in P]
        def lay_on(P, col, bl, top=.0, al=1.):       # soft at the root, clear at the tip
            m = Image.new("L", (bw, bh)); ImageDraw.Draw(m).polygon(sub(P), fill=255); f = np.asarray(m.filter(ImageFilter.GaussianBlur(bl*S)), float)*np.clip(((np.arange(bh) + bx[1] - (ye - l))/l - top)/.4, 0, 1)[:, None]*al; lay.paste(Image.new("RGB", (bw, bh), col), bx[:2], Image.fromarray(f.astype(np.uint8)))
        lay_on(sh(1.12, 0, w*.14), lerpc(FB, FD, .85), .9, 0, .5); lay_on(sh(1), body, .35); lay_on(sh(.62, .3, -w*.08), lerpc(body, FT, .45 + .5*low), .6, .42, .9)
    t = np.clip((np.arange(H) - Y0)/(Y1 - Y0), 0, 1)[:, None, None]; A_ = np.asarray(lay, float); A_ = A_ + (np.array(FD) - A_)*.62*np.clip(1 - t/.38, 0, 1)**1.3; lay = Image.fromarray(np.clip(A_, 0, 255).astype(np.uint8))
    gm.rectangle((0, Y0, W, Y1 - .25*ln), fill=255); x = -wd
    while x < W + wd: l = ln*r.uniform(.5, .8); gm.polygon([(x - wd*.6, Y1 - l), (x + wd*.6, Y1 - l), (x, Y1)], fill=255); x += wd*.5
    c.im.paste(lay, (0, 0), msk.filter(ImageFilter.GaussianBlur(.4*S)))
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
def knotwork(c, x0, x1, y, h, w, col, lt, n):       # two strands woven over each other, along x
    xs = np.linspace(x0, x1, n*12 + 1); f = lambda s: [(x, y + s*h*math.sin((x - x0)/(x1 - x0)*n*math.pi)) for x in xs]
    for s in (1, -1): c.line(f(s), w*1.8, LINE); c.line(f(s), w, col); c.line(up(c, f(s), w*.22), w*.3, lt)
    a = f(1)
    for i in range(0, n + 1, 2): P = a[max(0, i*12 - 4):i*12 + 5]; c.line(P, w*1.8, LINE); c.line(P, w, col); c.line(up(c, P, w*.22), w*.3, lt)
def scratch(c, n, ln, seed, x0=None, x1=None, y0=None, y1=None):
    r = random.Random(seed); b = c.b
    x0, x1 = (b[0] if x0 is None else x0), (b[2] if x1 is None else x1)
    y0, y1 = (b[1] if y0 is None else y0), (b[3] if y1 is None else y1)
    a = abs(c.ky/c.kx)
    for _ in range(n):
        x, y, q, l = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(-.9, .9), ln*r.uniform(.4, 1)
        c.line([(x, y), (x + a*l*math.sin(q), y + l*math.cos(q))], 1.1*S/c.k, r.choice((IRS, IRD, IRS)), 0, .55)

def torso_paint():
    X = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x))))
    T = lambda P: [(X(*p), p[1]) for p in P]
    c = C("tfront", (-45, ZT, 45, ZB), WO)
    planks(c, [(lambda z, k=k: k + .10*k*math.sin((z - 103)/60*math.pi)) for k in (-49, -39, -30, -21, -12, -2.5, 2.5, 12, 21, 30, 39, 49)], 175, 100, 3, .1)
    for M in (idt, mir):       # broad chest planes over the planks
        c.fill(M(T([(5, 160), (13, 163), (25, 159), (26, 150), (15, 144), (5, 146)])), WOS, 2.6, .38); c.fill(M(T([(0, 144), (13, 139.4), (24, 142), (30, 151), (31, 143), (24, 136), (12, 134), (0, 138)])), LINE, 1.2, .5); c.fill(M([(46, 170), (46, 100), (37, 100), (40, 135), (42, 160)]), LINE, 2.5, .5)
    c.facets(8.5, .07, 3); scratch(c, 26, 3, 1)
    # leather straps with teeth, the long one from his left collar to his right hip
    def strap_(P, w):
        c.line(up(c, P, -1.2), w*1.2, LINE, .8, .6); c.line(P, w*1.25, LINE); c.line(P, w, LE); c.line(up(c, P, w*.26), w*.26, LES, .1, .9); c.line(up(c, P, -w*.3), w*.24, LED, .1, .9)
    strap_([(4, 128), (22, 123), (46, 118)], 5); strap_([(-46, 117), (-16, 128), (8, 140.5), (27, 153)], 6)
    for x, z, q in ((-25, 126.5, .15), (-18.5, 129.6, .2), (25, 124, -.2)):
        f = lambda P: [(x + a*math.cos(q) - b*math.sin(q), z + b*math.cos(q) + a*math.sin(q)) for a, b in P]
        O = [(-1.9, 4.6), (-.6, 5.4), (0, 4.6), (1, 5.4), (2, 4.2), (1.6, 0), (.4, -6.6), (-1.5, 0)]; c.fill([(p[0] + (p[0] - x)*.35, p[1] + (p[1] - z)*.13) for p in f(O)], LINE); c.fill(f(O), hx("#d9c69c")); c.fill(f([(-1.4, 4.4), (-.2, 4), (0, -4), (-1.1, 0)]), FUX, .1); c.line(f([(-2.6, .6), (2.6, .6)]), 1.7, LINE); c.line(f([(-2.4, .6), (2.4, .6)]), 1.1, LEL)
    # iron: neck band, strip down the middle, buckle
    c.fill([(-3.4, 100), (3.4, 100), (3.4, 160), (-3.4, 160)], LINE); c.rect(-2.7, 175, 2.7, 100, IR); c.rect(-2.3, 175, -.7, 100, IRS, .15, .95); c.rect(-2.5, 175, -2, 100, IRX, 0, .8); c.rect(1.3, 175, 2.7, 100, IRD, .2, .9)
    c.fill([(-11, 164), (11, 164), (3, 153), (-3, 153)], LINE); c.fill([(-9.6, 163.6), (9.6, 163.6), (2.4, 154), (-2.4, 154)], IRL)
    studs(c, (0,), 157.5, 1.1); [studs(c, (0,), z, 1.0) for z in (147, 122, 113, 105.5)]
    B_ = [(10.5, 146.5), (17.5, 150.6), (20.5, 145), (13.5, 141), (10.5, 146.5)]; c.line(B_, 2.5, LINE); c.line(B_, 1.6, IRL); c.line(up(c, B_, .3), .5, IRX); c.line([(14, 144), (19, 148)], .9, IRX)
    c.rect(-46, 105.5, 46, 100, LINE, 1.5, .5)
    V = [(a/2, NL(a)) for a in range(-92, 93, 4)]
    c.fill(V + [(46, 180), (-46, 180)], SKIN); c.fill([(x, z + .2) for x, z in V] + [(46, 170.6), (22, 170), (8, 165.4), (0, 164.6), (-8, 165.4), (-22, 170), (-46, 170.6)], SKS, .9, .9)
    c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 165), (-1.5, 165)], SKL, .8, .5)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 165)], .7, SKD, .4, .7)
    iron(c, [(x, z - 1.4) for x, z in V], 2.6); c.put()
    c = C("tback", (0, ZT, 45, ZB), WO); planks(c, [(lambda z, k=k: k) for k in (-4, 4.5, 13.5, 22, 30, 38, 47)], 175, 100, 5, .05)
    c.fill([(2, 160), (18, 164), (28, 156), (22, 142), (5, 138)], WOS, 2.4, .3); c.rect(36, 175, 46, 100, LINE, 2.5, .5); c.facets(8.5, .07, 5)
    P = [(0, 128), (24, 122), (46, 117.5)]; c.line(P, 6.2, LINE); c.line(P, 5, LE); c.line(up(c, P, 1.3), 1.2, LES); c.rect(-1, 105.5, 46, 100, LINE, 1.5, .5)
    V = [((180 - a)/2, NL(a)) for a in range(90, 183, 6)]
    c.rect(-1, 180, 46, 169.2, SKIN); c.rect(-1, 171.5, 46, 169.2, SKS, .8, .8); c.rect(-1, 176, 46, 172, SKS, 1.2, .6); iron(c, [(x, z - 1.4) for x, z in V], 2.6); c.put()

def sail():
    c = C("cape", (-44, 0, 44, 122), SA); n = 9; e = lambda i, y: (-44 + 88*i/n)*(1 + .0*y)
    for i in range(1, n, 2): c.fill([(e(i, 0), -4), (e(i + 1, 0), -4), (e(i + 1, 1) + .5, 40), (e(i + 1, 1), 126), (e(i, 1), 126), (e(i, 1) - .5, 40)], SG, .15)
    W = 88/10
    for i in range(-5, 6):
        x = i*W
        if (i + 5) % 2: c.fill([(x - .6, 10), (x + .8, 10), (x + 2.6, 122), (x - 2.6, 122)], SAL, 1.0, .28)
        else: c.fill([(x - .5, 6), (x + .5, 6), (x + 1.9, 124), (x - 1.9, 124)], hx("#5e574b"), 1.0, .32)
    for k in range(3):        # slack cloth between the lashings
        for x0 in (-29, 0, 29): q = [(x0 + u*(13 - k), 3 + k*5 + 5.5*(1 - u*u)) for u in np.linspace(-1, 1, 13)]; c.line(q, 1.6, hx("#6d6658"), .5, .55 - .12*k); c.line(up(c, q, -1.5), 1.1, SAL, .5, .6 - .12*k)
    c.rect(-46, -4, 46, 3, hx("#5e574b"), 1.4, .6); r = random.Random(4)
    for _ in range(26): c.ell(r.uniform(-44, 44), 122 - abs(r.gauss(0, 24)), r.uniform(1.5, 6), r.uniform(2, 7), hx("#8c7a5e"), 2.2, r.uniform(.12, .3))
    c.rect(-46, 108, 46, 128, hx("#7f7058"), 6, .55); c.facets(10, .05, 13)
    for _ in range(26): x = r.uniform(-43, 43); y = r.uniform(84, 116); c.line([(x, 124), (x + r.uniform(-.8, .8), y)], .45, hx("#5f5444"), 0, .6)
    for x, y, h in ((19, 73, 6.4), (-31, 88, 4.6)):        # two holes, painted
        O = [(x, y - h), (x + h*.55, y - h*.2), (x + h*.3, y + h*.8), (x - h*.3, y + h), (x - h*.55, y + h*.1)]; c.line(O + O[:1], 1.5, SAL); c.fill(O, hx("#2a2320")); c.line(O[2:] + O[:1], .6, hx("#5f5444"))
    c.put()
    c = C("capein", (0, 0, 40, 122), hx("#8b8270")); [c.rect(x, -5, x + 3.6, 128, hx("#6c675e"), .1) for x in range(3, 40, 7)]; [c.rect(x, -5, x + 1.6, 128, hx("#575044"), 1, .7) for x in range(1, 40, 8)]; c.rect(-3, -5, 43, 20, hx("#3f392f"), 8, .6); c.rect(-3, 100, 43, 130, hx("#5f543f"), 8, .5); c.put()
    c = C("rail", (0, 0, 100, 16), WO); [c.rect(-9, y, 109, y + 2.6, WOL) for y in (1, 7, 12)]; [c.rect(-9, y, 109, y + .9, WOD) for y in (4.6, 10.6, 15)]
    for x in (4, 20, 23, 50, 77, 80, 96): c.rect(x - 2, -9, x + 2, 25, LINE); [c.rect(x + o, -9, x + o + 1.2, 25, RO if o < 0 else ROL) for o in (-1.5, .2)]
    [c.rect(a, -9, b, 25, WOL) for a, b in ((-9, .5), (99.5, 109))]; c.put()

def shoulders():
    for isl, L_ in (("guardR", False), ("guardL", True)):
        c = C(isl, (-60, 0, 60, 118), WO); r = random.Random(17 + L_)
        for y0, y1, n in ((-6, 75, 9), (76, 125, 7)):
            bs = np.linspace(-66, 66, n + 1); planks(c, [(lambda y, b=b: b*(1 + .0*y)) for b in bs], y0, y1, 40 + n + L_, .2); H = y1 - y0
            c.rect(-30, y0 + H*.3, 30, y0 + H*.66, WOS, 7, .42); c.rect(-70, y0 - 3, 70, y0 + H*.2, LINE, 4, .5); [c.fill([(s*70, y0), (s*46, y0), (s*50, y1), (s*70, y1)], LINE, 5, .5) for s in (-1, 1)]
        c.facets(12, .06, 8); scratch(c, 16, 7, 3 + L_)
        if L_:
            for a, b in ((-54, 2), (27, 56)): knotwork(c, a, b, 45, 9, 3.0, PWL, PWX, 4 if a < 0 else 2)
            c.ell(14, 46, 8, 19, LINE); c.ell(14, 46, 7, 17, IRL); c.ell(14, 46, 3.6, 9, IRD); c.ell(13.6, 44, 2.8, 6.5, IRX)
        else:
            for x, y in ((-24, 26), (8, 50)): c.fill([(x, y), (x + 1.6, y + 8), (x + 5, y + 3)], LINE); c.line([(x - .6, y), (x + 1, y + 8)], .8, WOS)
        for y, w in ((69, 9.5), (111.5, 9.5)): iron(c, [(-70, y), (70, y)], w)
        iron(c, [(-70, 4.5), (70, 4.5)], 9); [iron(c, [(s*58, 0), (s*58, 74)], 5) for s in (-1, 1)]
        studs(c, (-44, -22, 0, 22, 44), 69, 1.9); studs(c, (-40, -14, 14, 40), 111.5, 1.9); studs(c, (-45, -15, 15, 45), 4.8, 1.8)
        rune(c, 34 if not L_ else 40, 36 if not L_ else 24, 6.5, 6); c.put()
    for isl, wood in (("shieldI", 0), ("shieldW", 1), ("boss", 0)):
        c = C(isl, (-1, -1, 1, 1), IRD); c.ell(0, 0, 1.4, 1.4, IR); c.ell(0, -.1, .97, .9, IRL, .05); c.line([(.93*math.cos(t), -.93*math.sin(t)) for t in np.linspace(.2, 2.9, 20)], .09, IRX)
        c.ell(0, 0, .8, .8, LINE); c.ell(0, 0, .74, .74, PW if wood else IR)
        if wood:
            [c.line([(0, 0), (.74*math.cos(t), .74*math.sin(t))], .06, PWD) for t in np.arange(0, 6.3, math.pi/4)]; c.fill([(0, 0), (-.6, -.4), (-.2, -.7), (.3, -.66)], PWL, .1, .7)
        else: c.fill([(0, 0), (-.72, -.1), (-.4, -.6), (.1, -.72)], IRS, .12, .9); c.fill([(0, 0), (.72, .1), (.4, .6), (-.1, .72)], IRD, .12, .6)
        [studs(c, (.87*math.cos(t),), .87*math.sin(t), .07) for t in np.arange(.4, 6.6, math.pi/3)]
        c.ell(0, 0, .42, .42, LINE); c.ell(0, 0, .36, .36, IRL); c.ell(.05, .08, .26, .24, IR, .06); c.ell(-.1, -.12, .15, .12, IRX, .04); c.put()

def head_paint():
    c = C("helm", (0, 206.6, 180, 163), IR); c.k = abs(c.ky)
    c.fill([(20, 204), (120, 204), (112, 194), (30, 194)], IRL, 2, .95); c.fill([(36, 202.6), (86, 202.6), (78, 197), (44, 197)], IRS, 1.4, .9); c.fill([(48, 201.6), (72, 201.6), (68, 199), (52, 199)], IRX, .8, .8); c.fill([(120, 202), (165, 202), (160, 193), (124, 193)], IRS, 1.6, .7)
    c.facets(6.5, .1, 21); scratch(c, 34, 3, 7, 0, 180, 206, 189)
    for a in (88,): c.rect(a - 9, 207, a + 9, 188, LINE); c.rect(a - 7.6, 207, a + 7.6, 188, IRL); c.rect(a - 7.6, 207, a - 4, 188, IRX, .1, .9); c.rect(a + 3, 207, a + 7.6, 188, IR, .1); studs(c, (a,), 197.5, .75, 3)
    for a in (0, 180): c.rect(a - 18, 208, a + 18, 188, LINE, .3, .9); c.rect(a - 13, 208, a + 13, 188, PWD)
    c.rect(-1, 194.2, 181, 187.4, LINE); c.rect(-1, 193.6, 181, 188, IR); c.rect(-1, 193.4, 181, 191.2, IRL, .2, .95); c.rect(-1, 193.6, 181, 193, IRX); c.rect(-1, 188.8, 181, 188, IRD, .1)
    lo = lambda a: 188.6 - 2.0*max(0, 1 - a/27); Q = np.linspace(0, 80, 21); c.line([(a, lo(a) + .3) for a in Q], .7, IRX); studs(c, (14, 34, 54, 74, 104, 124, 144, 163), 191.2, .75, 3.4)
    c.rect(86, 187.6, 181, 163, IR); c.rect(86, 186.4, 181, 179, IRL, 1.4, .9); c.rect(108, 185.6, 160, 181, IRS, 1.2, .8); c.rect(86, 176.4, 181, 172.6, IRD, 1, .7); c.line([(86, 187.5), (181, 187.5)], .6, LINE); iron(c, [(86, 171.8), (181, 171.8)], 1.7)
    cu = lambda y, z: (180*(.06 + .42*(y + 14.5)/14.5), z); c.fill([(-1, 187.4), (86, 187.4), (86, 160), (-1, 160)], IR)
    c.fill([cu(-14, 178), cu(-4, 183), cu(-3, 175), cu(-12, 168)], IRL, 1.0, .95); c.fill([cu(-12.4, 177), cu(-7, 180), cu(-7, 175), cu(-12, 171)], IRS, .9, .85); c.facets(5, .08, 25); scratch(c, 14, 3, 8, 6, 84, 186, 165)
    E = [(-13.4, 189.5), (-11.6, 183), (-14.8, 178.4), (-14.4, 171), (-13.0, 164.0), (-8.4, 164.0), (-3, 171), (-.6, 178.4), (0, 183), (-.5, 189.5)]; q = (-7.6, 177); iron(c, [cu(q[0] + (y - q[0])*.93, q[1] + (z - q[1])*.955) for y, z in E], 1.2); c.put()

    c = C("dhead", (0, 0, 19, 11), PW); c.rect(-1, -1, 20, 2.6, PWL, .5, .9); c.rect(-1, -1, 20, .8, PWX, .4, .8); c.fill([(-1, 5.4), (20, 5.2), (20, 8), (-1, 8)], PWD, .6, .45)
    r = random.Random(3)
    for i in range(7):        # carved scales behind the eye
        for j in range(4): x, y = i*1.5 - .8 + .7*(j % 2), .8 + j*1.7; c.line([(x + 1.3, y - .8), (x, y), (x + 1.3, y + .8)], .22, PWD, 0, .85 if x < 5 else 0)
    c.fill([(4.6, 2.4), (8, 1.7), (11.4, 3.2), (11, 5.4), (7.4, 5.9), (5, 4.6)], hx("#4a321c"), .25); c.line([(4.2, 2.6), (8, 1.4), (12.2, 3.2)], .75, PWX); c.line([(4.2, 3.1), (8, 1.95), (12, 3.6)], .3, LINE)       # brow and socket
    c.ell(8.3, 3.9, 1.75, 1.15, ICE); c.ell(8.3, 3.8, 1.1, .75, ICEL, .1); c.line([(8.7, 3.0), (8.6, 4.8)], .36, hx("#0d3350")); GLOW.append((c, [(8.3 + 1.7*math.cos(t), 3.9 + 1.1*math.sin(t)) for t in np.linspace(0, 6.28, 16)], 0))
    c.line([(12, 5.4), (15, 4.4), (18.8, 4.8)], .4, PWD); c.line([(12, 5), (15, 4), (18.8, 4.3)], .35, PWX); c.ell(17.2, 2.9, .85, .5, LINE, .05); c.line([(16, 2.4), (17.4, 1.9), (18.6, 2.6)], .35, PWX)
    c.rect(4.5, 7.6, 20, 12, hx("#4a1f18")); c.rect(-1, 8, 5, 12, PWD); c.line([(3.5, 7.5), (12, 7.0), (20, 7.2)], .6, PWD); c.line([(3.5, 7.1), (12, 6.6), (20, 6.8)], .3, PWX)
    for i in range(7): x = 7.4 + i*1.7; c.fill([(x, 7.5), (x + 1.2, 7.5), (x + .6, 9.5)], FUX)
    c.put()
    c = C("dneck", (0, 0, 11, 11), PW); c.rect(-1, -1, 4, 12, PWL, .4, .9)
    for i in range(9): y = i*1.4 - .6; c.line([(-3.4, y - 1.2), (0, y + .5), (3.6, y - 1.2)], .3, PWD); c.line([(-3.4, y - .85), (0, y + .85), (3.6, y - .85)], .2, PWX)
    c.line([(3.9, -1), (3.9, 12)], .4, PWD)
    for i in range(10):
        for j in range(4): x, y = 5 + j*1.7, i*1.4 - .6 + .7*(j % 2); c.line([(x - .75, y - .7), (x, y + .3), (x + .75, y - .7)], .26, PWD); c.line([(x - .75, y - .4), (x, y + .6), (x + .75, y - .4)], .15, PWX, 0, .7)
    c.rect(-1, 9.6, 12, 12, PWD, .8, .6); c.put()
    c = C("djaw", (0, 0, 11, 7.4), PW); c.rect(-1, -1, 12, 2.5, hx("#5e231b")); c.rect(1, .3, 8.6, 1.9, hx("#a04b3a"), .3); c.rect(-1, 2.6, 12, 3.6, PWX); c.rect(-1, 6, 12, 8.4, PWD, .3)
    for i in range(6): x = 2.2 + i*1.5; c.fill([(x, 2.9), (x + 1.1, 2.9), (x + .55, 1.1)], FUX)
    c.put()
    c = C("ridge", (0, 0, 19, 7.4), PW); grad(c, [(0, PWX), (.35, PWL), (.75, PW), (1, PWD)]); [c.line([(x, 8.2), (x + .5, 3.2)], .25, PWD, 0, .8) for x in np.arange(-.5, 20, .95)]; c.put()

def main():
    torso_paint(); sail(); shoulders(); head_paint()
    c = C("furs", (0, 0, 60, 106), FU); fur(c, 58, 125, 34, 8, 3); fur(c, -9, 68, 40, 9, 2); c.put()

    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)       # bare upper arm, same paint as the other grades
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9); c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85); c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85); c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85); c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7)
    c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8); c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5); c.rect(-181, -3, 181, 6.5, SKD, 2, .55); c.facets(5.5, .055, 11); c.put()

    for isl in ("waist", "waistb"):        # fur, leather, two ropes, fur fringe
        c = C(isl, (-39, 0, 39, 21), LE); c.k = abs(c.ky); fur(c, -3, 6.9, 17, 8, 5)
        c.rect(-42, 6.6, 42, 17.9, LINE); c.rect(-42, 7.0, 42, 17.6, LE); c.rect(-42, 7.0, 42, 7.8, LES)
        rope(c, [(-44, 9.7), (44, 9.7)], 4.0); rope(c, [(-44, 14.5), (44, 14.5)], 4.0); fur(c, 17.2, 25.6, 16, 7, 6); c.rect(-42, 16.8, 42, 17.5, LINE, .3, .7)
        if isl == "waist":      # flat anchor for the far view, under the real one
            A_ = [(-9, 15), (-7, 19), (0, 21), (7, 19), (9, 15)]
            for w, k in ((3.2, LINE), (2.0, IRL)): c.line([(0, 6), (0, 21)], w, k); c.line([(-5, 11), (5, 11)], w, k); c.line(A_, w, k)
        c.put()
    c = C("knot", (0, 0, 44, 88), RO); rope(c, [(-9, 10), (52, 78)], 26); rope(c, [(52, 14), (-9, 74)], 26); rope(c, [(22, -9), (22, 97)], 17); c.put()
    c = C("rope", (0, 0, 40, 110), RO); rope(c, [(20, -9), (20, 119)], 50); c.put()
    c = C("bone", (0, 0, 40, 88), hx("#dccba2")); c.rect(-9, -9, 14, 97, FUX, 4, .8); c.rect(28, -9, 49, 97, hx("#a48c60"), 5, .8); c.rect(-9, -9, 49, 14, hx("#4f7f98")); c.line([(-9, 0), (49, 10)], 4, hx("#8fc0d4")); c.rect(-9, 14, 49, 17, LINE); c.line([(20, 74), (20, 97)], 3, hx("#8a7248")); c.put()
    c = C("iron", (0, 0, 44, 110), IR); c.rect(-9, -9, 21, 119, IRS); c.rect(-9, -9, 5, 119, IRX, 1.5, .9); c.rect(23, -9, 53, 119, IR); c.rect(37, -9, 53, 119, IRD, 2, .9); c.rect(19, -9, 24, 119, IRX, .6); c.facets(12, .1, 4); c.put()

    c = C("cloth", (-45, 0, 45, 42), FB); fur(c, -3, 47, 48, 13, 9)       # grey fur skirt; the straps are painted under the real ones for the far view
    c.rect(-48, -4, 48, 5, LINE, 2, .6)
    for a, h, t in ((0, 12, 61), (33, 8.6, 70), (-33, 8.6, 70), (56, 8.6, 71.5), (-56, 8.6, 71.5), (79, 8.6, 71), (-79, 8.6, 71)):
        x, w, y = a/2, h/2*1.0, 100 - t; O = [(x - w, -4), (x + w, -4), (x + w, y - 4), (x, y), (x - w, y - 4)]; c.fill([(x + (p[0] - x)*1.25, p[1] + 2.2) for p in O], LINE, 1.0, .85); c.fill(O, LE); c.fill([(x - w*.6, -4), (x, -4), (x, y - 4), (x - w*.6, y - 5)], LEL, .3); studs(c, (x,), y - 5, .8)
    c.put()
    for isl, W, K in (("strapC", 40, 1), ("strap", 40, 0)):
        c = C(isl, (0, 0, W, 106), LED); c.line([(3, -9), (3, 92), (20, 104), (37, 92), (37, -9)], 5, LES); c.fill([(6, -9), (34, -9), (34, 90), (20, 100), (6, 90)], LE); c.rect(8, -9, 19, 88, LEL, 2, .8); c.line([(6, -9), (6, 90), (20, 100), (34, 90), (34, -9)], 1.4, LINE); c.facets(12, .08, 4)
        if K:
            xs = np.linspace(8, 82, 61)
            for s in (1, -1): P = [(20 + s*8*math.sin((y - 8)/74*4*math.pi), y) for y in xs]; c.line(P, 6.4, LINE); c.line(P, 3.8, LES)
            for i in (0, 2, 4): P = [(20 + 8*math.sin((y - 8)/74*4*math.pi), y) for y in xs[max(0, i*15 - 4):i*15 + 5]]; c.line(P, 6.4, LINE); c.line(P, 3.8, LES)
            studs(c, (20,), 91, 4.6)
        else: [studs(c, (20,), y, 5.4) for y in (18, 50, 82)]
        c.put()
    C("dark", (0, 0, 1, 1), hx("#2b211b")).put(); C("clothin", (0, 0, 1, 1), hx("#4a443e")).put()

    c = C("leg", (-180, 98, 180, 36), TR); c.k = abs(c.ky); grad(c, [(0, TRD), (.35, TR), (.8, TRL), (1, TRD)]); r = random.Random(12)
    [c.fill([(s*190, 101), (s*110, 101), (s*124, 32), (s*190, 32)], TRD, 3, .7) for s in (-1, 1)]
    for _ in range(24): x, z, l, d = r.uniform(-170, 170), r.uniform(47, 82), r.uniform(28, 60), r.uniform(-5, 5); q = [(x - l, z + d), (x, z - 1.4), (x + l, z - d*.6)]; c.line(q, 1.3, TRD, .5, .8); c.line(up(c, q, 1.3), .8, TRL, .35, .7)
    c.facets(6.5, .05, 17); c.rect(-200, 46.5, 200, 32, LINE); c.rect(-200, 45.8, 200, 32, LE); c.rect(-200, 45, 200, 42.8, LEL, .5, .8); c.put()

    c = C("shin", (-180, 53, 180, 10), FU); c.k = abs(c.ky)       # fur leg with the pale board and crossed straps
    fur(c, 40, 5.5, 36, 12, 21); c.rect(-200, 39, 200, 34.6, FD, 1.0, .85); fur(c, 55, 36.2, 38, 12, 22)
    top = lambda d: 52.6 - 4.6*(abs(d)/47)**1.3; Q = np.linspace(-47, 47, 21); O = [(d, top(d)) for d in Q] + [(47, 14.4), (-47, 14.4)]
    c.fill([(d*1.14, z + (1 if z > 30 else -1)) for d, z in O], LINE, .2, .9); c.fill([(-47, 56), (47, 56), (47, 14.4), (-47, 14.4)], PW)
    for a, b, k in ((-47, -28, PW), (-28, -9, PWL), (-9, 10, PWX), (10, 29, PWL), (29, 47, PW)): c.rect(a, 56, b, 14.4, k, .15, .85); c.line([(b, 56), (b, 14.4)], .45, PWD)
    for _ in range(30): x = r.uniform(-45, 45); z = r.uniform(18, 50); c.line([(x, z), (x + r.uniform(-2, 2), z - r.uniform(3, 9))], .28, r.choice((PWD, PWD, PWX)), 0, .75)
    for x in (-37, 37): c.ell(x, 41.5, 6, 1.3, PWD); c.ell(x, 41.5, 3.4, .7, PWL)
    [c.rect(s*47, 56, s*41, 14.4, PWD, .3, .8) for s in (-1, 1)]; c.line([(-47, 15.2), (47, 15.2)], .9, PWD); c.line([(d, top(d) - .7) for d in Q], .7, PWX)
    for a, b in ((36.5, 29.5), (28.5, 21.5)):       # crossed straps all round
        for s in (1, -1):
            P = [(d, (a + b)/2 + s*(a - b)/2*math.cos(math.radians(d*2 - 90))) for d in range(-200, 201, 8)]; c.line(up(c, P, -.9), 3.6, FD, .7, .8); c.line(P, 2.4, LINE, .1, .9); c.line(P, 1.75, LE); c.line(up(c, P, .45), .55, LES)
    P = [(-200, 19), (200, 19)]; c.line(P, 2.7, LINE, .15, .9); c.line(P, 1.75, LE); c.line(up(c, P, .45), .55, LES); c.put()

    c = C("fore", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky); [c.rect(s*200, 29, s*125, 36, SKS, 1, .7) for s in (-1, 1)]; c.line([(-200, 35), (200, 35)], 1.0, SKD, .4, .8)
    c.rect(-200, 35.2, 200, 66, LE); c.rect(-70, 38, 70, 52, LEL, 1.5, .8); c.rect(-200, 56.6, 200, 57.8, FUL)
    q = lambda s, a=.7, p=0: [(d, s + a*math.sin(math.radians(d + p))) for d in range(-208, 209, 8)]
    rope(c, q(43.8, 2.6, 90), 2.2); rope(c, q(48.8, -2.4, 90), 2.2)
    for s in (41.4, 46.2, 51.0): rope(c, q(s), 2.5)
    c.rect(-200, 35.0, 200, 39.2, LINE); c.rect(-200, 35.4, 200, 38.8, IR); c.rect(-200, 35.5, 200, 36.8, IRS, .15); c.rect(-200, 35.3, 200, 35.8, IRX); c.rect(-200, 38, 200, 38.8, IRD, .15); studs(c, range(-150, 151, 60), 37.3, .5, 9)
    c.rect(-200, 52.6, 200, 56.6, LINE); c.rect(-200, 53, 200, 56.2, IR); c.rect(-200, 53.1, 200, 54.3, IRS, .15); c.rect(-200, 53, 200, 53.4, IRX); c.rect(-200, 55.4, 200, 56.2, IRD, .15); studs(c, range(-150, 151, 60), 54.7, .5, 9)
    c.rect(-200, 57.6, 200, 66, LE); c.line([(-200, 57.6), (200, 57.6)], .6, LINE); c.put()

    G1, G2, G3 = LE, LEL, LED        # fingerless leather gloves
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky); c.rect(150, -7, 215, 7, SKS, .8, .5); c.facets(2.6, .05, 29); c.rect(-20, -7, 132, 7, G1); c.rect(18, -7, 65, 7, G2, .8, .9); c.rect(228, -7, 380, 7, G1); c.rect(255, -7, 330, 7, G3, .8, .75); c.rect(224, -7, 236, 7, LINE, .12, .9)
    for x in ((-20, 42), (318, 380)): c.rect(x[0], -4.4, x[1], 4.4, LINE); c.rect(x[0], -4.0, x[1], 4.0, G2); c.rect(x[0], -3.6, x[1], -1, LES, .5, .8); [c.line([(x[0], y), (x[1], y)], .14, FUL, 0, .7) for y in (-3.5, 3.5)]
    for y in (-2.7, .15, 2.9): c.line([(48, y), (232, y)], .36, hx("#5f3424"), .04, .95); c.line([(48, y), (132, y)], .45, LINE, .04)
    c.rect(126, -7, 133, 7, LINE); c.rect(121, -7, 126, 7, LES, .05, .9)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(146, y, 11, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7)
    c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.0, 7, 6.3, SKS, .15, .9); c.ell(1.6, 7, 1, .9, SKL, .15, .9); c.rect(-1, -1, 7, 4.8, G1); c.rect(1, 0, 2.6, 4.2, G2, .4, .9); c.rect(-1, 4.4, 7, 4.9, LINE); c.put()

    c = C("foot", (0, 0, 36, 10), LE); c.k = abs(c.ky); c.rect(-2, -1, 38, 3.6, LEL, 1, .8); c.rect(-2, 5, 38, 8.2, LED, 1, .8); c.facets(4, .07, 37)
    c.fill([(11, -1), (17.6, -1), (16.4, 5.4), (10.6, 5.4)], LINE); c.fill([(11.6, -1), (17, -1), (15.9, 4.9), (11.2, 4.9)], IRL); c.rect(12, -1, 13.6, 4.4, IRX, .3, .7); c.line([(16.7, -1), (15.6, 4.8)], .5, IRD)
    c.fill([(22.6, -1), (38, -1), (38, 8.2), (24.6, 8.2), (23.6, 4)], LINE); c.fill([(23.3, -1), (38, -1), (38, 7.7), (25.2, 7.7), (24.2, 4)], IR); c.fill([(24, -1), (34, -1), (33, 3), (25, 3.4)], IRS, .5); c.fill([(24.6, -1), (30, -1), (29, 1.3), (25, 1.4)], IRX, .5, .8); c.line([(23.6, -1), (24.6, 4), (25.6, 7.7)], .5, IRX); c.rect(26, 5.6, 38, 7.7, IRD, .5, .8); studs(c, (27, 31), 5.6, .45)
    c.rect(-2, 8.0, 38, 12, LINE); c.rect(-2, 8.3, 38, 9.2, LEL); c.rect(-2, 9.2, 38, 12, LED); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g4.png"))
    g = Image.new("L", (1024*S, 1024*S)); d = ImageDraw.Draw(g)
    for c, P, w in GLOW:
        x, y, *_ = ISL[c.isl]; q = [((x - PAD)*S + p[0], (y - PAD)*S + p[1]) for p in map(c.px, P)]
        if w: d.line(q, fill=255, width=max(1, round(w*c.k)), joint="curve")
        else: d.polygon(q, fill=255)
    g.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)).convert("RGB").save(os.path.join(HERE, "warrior_g4_glow.png")); print("PAINTED")

if __name__ == "__main__": main()
