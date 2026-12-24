"""Paints warrior_g5.png and warrior_g5_glow.png (Shogun set, grade 5, 6 Hinokawa). Painting tools from ../g4."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *; from body import ZT, ZB

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#93593f")

# Shogun palette: clear red lacquer, polished gold, black cloth and cord, cream rope
LINE = hx("#170d0e")
R, RD, RX, RL, RS, RW = hx("#c52f26"), hx("#8a1c1d"), hx("#4a0f13"), hx("#e2523d"), hx("#f59079"), hx("#ffe3d6")
GO, GOD, GOL, GOX = hx("#c2923a"), hx("#6e4717"), hx("#e8c25f"), hx("#fff0b4")
BK, BKD, BKL, BKS = hx("#2a2829"), hx("#171516"), hx("#434042"), hx("#686366")
CR, CRD, CRL, CRX = hx("#d6c7a6"), hx("#7d6a4d"), hx("#eee2c6"), hx("#fffaea")
BR, BRL = hx("#4a3024"), hx("#7a5640")

S, PAD = 3, 8
GLOW = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(RD, np.uint8)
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

def lac(c, x0, y0, x1, y1, hl=(.3,), edge=True):
    """One lacquer plate: dark under the plate above, light band, warm bottom, clear slanted highlights."""
    X = lambda t: lerp(x0, x1, t); Y = lambda t: lerp(y0, y1, t); h = abs(y1 - y0); lw = 1.2*S/c.k; c.rect(x0, y0, x1, y1, R)
    c.rect(x0, y0, x1, Y(.2), RD, .07*h, .95); c.rect(X(.04), Y(.3), X(.96), Y(.62), RL, .09*h, .75); c.rect(x0, Y(.84), x1, y1, RD, .06*h, .7)
    for s in (0, 1): c.fill([(X(s), y0), (X(s + (.1 if not s else -.1)), y0), (X(s + (.1 if not s else -.1)), y1), (X(s), y1)], RD, .08*h, .6)
    for t in hl: c.fill([(X(t), Y(.24)), (X(t + .13), Y(.24)), (X(t + .09), Y(.72)), (X(t - .04), Y(.72))], RS, .035*h, .8); c.fill([(X(t + .03), Y(.27)), (X(t + .1), Y(.27)), (X(t + .085), Y(.45)), (X(t + .02), Y(.45))], RW, .02*h, .85)
    if edge: c.line([(x0, Y(.95)), (x1, Y(.95))], lw*1.3, RS, 0, .8); c.line([(x0, y1), (x1, y1)], lw*2, LINE)
def trim(c, P, w):      # polished gold edge; upright edges get the light on their left
    a, b = np.array(c.px(P[0])), np.array(c.px(P[-1])); vert = abs(b[1] - a[1]) > 1.6*abs(b[0] - a[0])
    sh = (lambda d: [(x - d*c.k/abs(c.kx), y) for x, y in P]) if vert else (lambda d: up(c, P, d*c.k/abs(c.ky)))
    c.line(P, w*1.45, LINE); c.line(P, w, GO); c.line(sh(-w*.3), w*.36, GOD, .05, .85); c.line(sh(w*.2), w*.4, GOL, 0, 1); c.line(sh(w*.3), w*.17, GOX, 0, .95)
def cord(c, x, y0, y1, w):       # black lacing over a plate edge
    c.line([(x, y0), (x, y1)], w*1.7, RX, .05, .75); c.line([(x, y0), (x, y1)], w, BKD); q = lerp(y0, y1, .2), lerp(y0, y1, .7); c.line([(x - w*.15*c.k/abs(c.kx), q[0]), (x - w*.15*c.k/abs(c.kx), q[1])], w*.32, BKS)
def waves(c, x0, x1, y, r, col, w, n=3, rows=1, sq=1.0):       # overlapping half circles, sq: height of a unit in x units
    for j in range(rows):
        for i in range(int((x1 - x0)/(2*r)) + 2):
            cx = x0 + (2*i + (j % 2))*r
            for k in range(n): q = r*(1 - k/n); c.line([(cx + q*math.cos(t), y + (j*r*.55 - q*math.sin(t))*sq) for t in np.linspace(0, math.pi, 13)], w, col)
def twist(c, x0, x1, y0, y1, n, per=False):      # n strands along x, periodic when n fits
    H = y1 - y0; st = (x1 - x0)/n; c.rect(x0 - 99, y0, x1 + 99, y1, CRD); Y = lambda t: y0 + H*t
    for i in range(-3, n + 4):
        x = x0 + i*st; f = lambda u, v: (x + u*st, Y(v)); c.fill([f(.02, 1.02), f(.5, .66), f(.95, .2), f(1.1, -.02), f(1.86, -.02), f(1.62, .3), f(1.2, .72), f(.78, 1.02)], CR)
        c.fill([f(.55, .72), f(1.0, .24), f(1.36, .14), f(1.42, .3), f(1.05, .68), f(.8, .8)], CRL, .7); c.fill([f(.86, .5), f(1.12, .24), f(1.28, .24), f(1.02, .56)], CRX, .5, .9); c.line([f(.02, 1.02), f(.5, .66), f(.95, .2), f(1.1, -.02)], 1.5, hx("#5a4a35"))
    c.rect(x0 - 99, Y(.82), x1 + 99, Y(1.02), CRD, H*.05, .55); c.rect(x0 - 99, Y(-.02), x1 + 99, Y(.1), CRD, H*.05, .5)
def cloth(c, seed, n=9):       # soft light folds on black
    r = random.Random(seed); x0, y0, x1, y1 = c.b; W, H = x1 - x0, y1 - y0
    for _ in range(n): x = x0 + W*r.random(); c.fill([(x, y0 - H*.05), (x + W*.03, y0 - H*.05), (x + W*r.uniform(.03, .08), y1 + H*.05), (x - W*.02, y1 + H*.05)], r.choice((BKL, BKL, BKD)), W*.02, .75)

def torso_paint():
    X = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x))))
    T = lambda P: [(X(*p), p[1]) for p in P]
    c = C("tfront", (-45, ZT, 45, ZB), R); c.rect(-46, 172, 46, 150, RL, 5, .55); c.rect(-46, 128, 46, 100, RD, 5, .75)
    # the face, traced from the picture (picture points, middle of the chest at x 437): red on red, light and dark planes, thin dark grooves
    f = lambda P: T([((x - 437)/12.3, 161 - (y - 145)/14) for x, y in P])
    def shell(M, P, lt=.8, dk=.8):        # one shell plate: warm base, dark lower part, light upper part
        cx, cy = (sum(q[k] for q in P)/len(P) for k in (0, 1)); h = max(q[1] for q in P) - min(q[1] for q in P); sc = lambda k, d: [(cx + (x - cx)*k, cy + (y - cy)*k + d*h) for x, y in P]
        c.fill(M(f(P)), RD, .2, dk); c.fill(M(f(sc(.9, -.09))), R, .5); c.fill(M(f(sc(.62, -.13))), RL, .9, lt)
    def groove(P, w=.55, lt=.7): c.line(up(c, P, -w*.95), w*.8, RS, .15, lt); c.line(P, w, RX, .06)
    for M in (idt, mir):
        m = lambda P: M(f(P))
        c.fill(M([(46, 170), (46, 100), (35, 100), (38, 135), (37, 160)]), RD, 2, .85)
        c.fill(m([(445, 160), (540, 150), (600, 175), (560, 225), (500, 235), (450, 280)]), RL, 1.4, .9); c.fill(m([(450, 165), (520, 160), (510, 215), (455, 240)]), RS, 1.0, .6)       # forehead
        shell(M, [(700, 300), (735, 215), (850, 260), (880, 400), (745, 440), (655, 445), (715, 390)], .55); shell(M, [(640, 480), (720, 498), (690, 565), (612, 628), (566, 596)], .8); shell(M, [(720, 498), (860, 420), (880, 600), (690, 600)], .35); shell(M, [(614, 630), (690, 600), (700, 700), (570, 700)], .5)
        shell(M, [(437, 550), (500, 562), (560, 598), (616, 632), (570, 696), (510, 680), (437, 664)], .9); shell(M, [(437, 666), (510, 682), (568, 698), (520, 770), (437, 790)], .5)
        shell(M, [(437, 440), (490, 412), (560, 422), (640, 470), (626, 530), (566, 590), (500, 560), (437, 546)], 1); c.fill(m([(450, 452), (500, 436), (548, 442), (520, 478), (455, 486)]), RS, .5, .8)       # lip plates
        # eye: a deep dark slit under the brow with a thin amber gleam
        c.fill(m([(505, 330), (540, 318), (590, 275), (690, 245), (705, 290), (655, 345), (590, 366), (530, 364)]), RD, .6); c.fill(m([(520, 340), (560, 312), (605, 280), (682, 258), (686, 286), (645, 326), (590, 346), (545, 350)]), RX, .15); c.fill(m([(540, 338), (600, 300), (668, 272), (664, 292), (632, 320), (585, 338)]), hx("#6d1417"), .3)
        E = m([(548, 337), (590, 316), (640, 292), (670, 276), (654, 302), (612, 326), (574, 339)]); c.fill(E, hx("#d98a2a"), .08); c.line(m([(576, 332), (612, 316), (648, 295)]), .28, hx("#ffcf6a"), .05); GLOW.append((c, E, 0))
        # cheek plate below it
        K = [(520, 368), (560, 372), (620, 362), (672, 334), (706, 292), (740, 335), (712, 395), (652, 446), (560, 422), (524, 402)]; c.fill(m(K), R, .1); c.fill(m([(524, 398), (560, 416), (652, 444), (712, 395), (735, 350), (690, 385), (640, 412), (570, 402)]), RD, .7, .9); c.fill(m([(530, 374), (570, 380), (640, 366), (700, 322), (708, 350), (655, 394), (580, 396), (534, 390)]), RL, .5); c.line(m([(530, 374), (570, 379), (628, 369), (678, 340), (704, 304)]), .7, RS, .2); c.line(m([(590, 377), (630, 369), (668, 346)]), .4, RW, .15, .9)
        # brow ridge
        W = [(474, 300), (472, 268), (490, 243), (520, 236), (555, 246), (640, 208), (738, 178), (742, 214), (715, 250), (650, 262), (596, 284), (552, 326), (512, 332), (486, 322)]
        c.fill(up(c, m([(486, 322), (512, 334), (552, 328), (596, 286), (650, 264), (715, 252)]), -.8), RX, .5, .8); c.fill(m(W), R, .1); c.fill(m([(484, 318), (512, 330), (552, 324), (596, 282), (650, 260), (715, 248), (738, 216), (650, 240), (590, 260), (540, 300), (505, 306)]), RD, .5, .9)
        c.fill(m([(484, 262), (505, 247), (540, 252), (640, 216), (728, 190), (722, 208), (640, 236), (580, 258), (538, 290), (500, 296), (484, 284)]), RL, .35); c.fill(m([(492, 264), (510, 254), (540, 262), (520, 282), (498, 284)]), RS, .3); c.fill(m([(572, 250), (640, 222), (712, 198), (640, 230)]), RW, .2, .95); c.line(m(W[1:7]), .4, RX, .12, .8); c.line(m(W[7:] + W[:2]), .6, LINE, .05)
        # broad nose
        c.fill(m([(437, 300), (462, 318), (492, 336), (518, 366), (516, 398), (494, 410), (437, 440)]), RD, .1); c.fill(m([(437, 308), (460, 322), (486, 342), (490, 366), (470, 384), (437, 396)]), RL, .3); c.fill(m([(437, 318), (452, 326), (460, 350), (437, 372)]), RS, .3); c.fill(m([(496, 364), (512, 372), (510, 392), (496, 396)]), RL, .25); c.fill(m([(474, 400), (490, 390), (490, 408)]), LINE, .12)
        groove(m([(462, 316), (492, 334), (520, 364), (518, 400), (492, 412), (437, 442)]), .55, .4)
        groove(m([(526, 404), (560, 424), (652, 448), (716, 396), (742, 336)])); groove(m([(560, 424), (640, 470), (627, 530)]), .55); groove(m([(566, 440), (584, 462), (550, 498)]), .4, .5)
        groove(m([(640, 482), (722, 498), (870, 420)])); groove(m([(720, 498), (692, 562), (616, 632), (570, 698), (524, 768)])); groove(m([(692, 562), (690, 610), (716, 720)]), .45); groove(m([(437, 664), (510, 680), (570, 698), (700, 690)])); groove(m([(566, 600), (616, 632)])); groove(m([(740, 336), (800, 352), (850, 344)]), .45)
        c.line(m([(437, 548), (470, 558), (512, 560), (548, 568), (584, 562), (626, 540), (664, 536), (694, 548)]), 1.5, RX, .12); c.line(m([(437, 548), (470, 558), (512, 560), (548, 568), (584, 562), (626, 540), (660, 537)]), .75, LINE)       # the clenched mouth follows the plates
        groove(m([(560, 152), (584, 178), (574, 204), (530, 234)]), .4, .5)
        c.fill(M([(27, 168), (32, 160.6), (46, 157), (46, 180), (27, 180)]), BK); c.fill(M([(30, 168), (34, 162), (38, 161), (36, 169)]), BKL, .6)       # black cloth of the cape over the shoulder
        trim(c, M([(26.4, 169), (31.6, 160), (37, 151), (39.6, 142), (43, 134), (47, 131)]), 1.5)
        for z in (127, 120): P = M([(36.6, z), (43.6, z + .2)]); c.line(P, 2.5, RX, .1, .9); c.line(P, 1.7, BK); c.line(up(c, P, .3), .5, BKS); [c.ell(x*M([(1, 0)])[0][0], z, .9, .9, GO) for x in (36.4, 43.8)]
        q = M([(22.6, 159.6), (24.6, 166)]); [(c.ell(x, z, 2.1, 1.75, LINE), c.ell(x, z, 1.75, 1.4, GO), c.ell(x, z + .25, 1.4, .95, GOL), c.ell(x, z, .9, .7, RX)) for x, z in q[:1]]; c.line(q, 1.9, LINE); c.line(q, 1.2, BRL)
    c.line([(0, 162), (0, 151)], .5, RX, .08); c.line([(0, 139.6), (0, 100)], .5, RX, .08); c.line([(.7, 161), (.7, 151.4)], .4, RS, .1, .8); c.line([(.7, 139), (.7, 133)], .4, RS, .1, .8)
    V = [(a/2, NL(a)) for a in range(-92, 93, 4)]
    c.fill(V + [(46, 180), (-46, 180)], SKIN); c.fill([(x, z + .2) for x, z in V] + [(46, 170.6), (22, 170), (8, 165.4), (0, 164.6), (-8, 165.4), (-22, 170), (-46, 170.6)], SKS, .9, .9)
    c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 165), (-1.5, 165)], SKL, .8, .5)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 165)], .7, SKD, .4, .7)
    trim(c, [(x, z - 1.5) for x, z in V], 3.0); c.put()
    c = C("tback", (0, ZT, 45, ZB), R); c.rect(-1, 128, 46, 100, RD, 5, .8); c.rect(-1, 152, 46, 132, RL, 3, .7); c.rect(37, 175, 46, 100, RD, 2, .8)
    for z in (146, 131, 117): dk = [(-1, z), (22, z - 2), (46, z)]; c.line(up(c, dk, -.8), .8, RS, .1, .7); c.line(dk, .9, RX)
    c.rect(-1, 180, 46, 157, BK); c.line([(-1, 157), (46, 157)], 1, GO); c.rect(-1, 180, 46, 169.2, SKIN); c.rect(-1, 171.5, 46, 169.2, SKS, .8, .8); c.rect(-1, 176, 46, 172, SKS, 1.2, .6); trim(c, [(-2, 167.9), (47, 167.5)], 3.0); c.put()

def cape_paint():       # drawn as seen from behind
    c = C("cape", (-36, 0, 36, 81), BK); cloth(c, 5, 16); c.rect(-37, -2, 37, 9, BKD, 2, .7)
    for k, x0 in enumerate((-14, 14)): [c.line([(x0 + u*(15 - 2*j), 5 + 4*j + 7*(1 - u*u)) for u in np.linspace(-1, 1, 13)], 1.0, BKS, .5, .55) for j in range(3)]
    GX, GM = hx("#d9ab4a"), hx("#a87a2c")
    def q(P): return [(36*(x - 1478)/(420 + (y - 100)*.206), 81*(y + 204)/1004) for x, y in P]       # traced from the picture, its points
    def soft(P, closed=False):       # round the corners, twice
        for _ in range(2): Q = list(zip(P, P[1:] + P[:1])) if closed else list(zip(P, P[1:])); N = [p for a, b in Q for p in ((a[0]*.78 + b[0]*.22, a[1]*.78 + b[1]*.22), (a[0]*.22 + b[0]*.78, a[1]*.22 + b[1]*.78))]; P = N if closed else [P[0]] + N[1:-1] + [P[-1]]
        return P
    big = [(930, 384), (1030, 375), (1100, 350), (1118, 300), (1140, 265), (1200, 235), (1230, 190), (1290, 145), (1350, 103), (1420, 105), (1450, 120), (1520, 100), (1570, 110), (1592, 140), (1585, 160), (1625, 165), (1645, 205), (1680, 215), (1700, 260), (1698, 302), (1680, 336), (1658, 324), (1678, 305), (1672, 280), (1645, 262), (1620, 262),
           (1618, 290), (1600, 306), (1578, 292), (1598, 285), (1592, 262), (1570, 245), (1562, 262), (1535, 272), (1512, 262), (1535, 250), (1525, 225), (1500, 205), (1505, 180), (1475, 175), (1465, 190), (1483, 205), (1478, 234), (1453, 238), (1465, 215), (1450, 195), (1425, 190), (1434, 215), (1425, 242), (1404, 250), (1412, 228), (1395, 210), (1350, 212), (1310, 235), (1285, 265), (1300, 295),
           (1340, 310), (1370, 340), (1395, 355), (1400, 390), (1385, 414), (1368, 400), (1380, 380), (1360, 365), (1345, 370), (1348, 385), (1333, 394), (1325, 365), (1290, 348), (1262, 370), (1250, 392), (1275, 410), (1292, 440), (1285, 467), (1264, 474), (1272, 450), (1250, 432), (1235, 440), (1235, 457), (1216, 460), (1215, 435), (1180, 425), (1150, 450), (1158, 480), (1174, 520), (1168, 557), (1146, 562), (1155, 535), (1135, 520), (1112, 535), (1108, 552), (1092, 540), (1110, 505), (1080, 500), (1050, 508), (1000, 540), (920, 560)]
    small = [(2010, 535), (1945, 530), (1900, 520), (1870, 500), (1830, 515), (1810, 505), (1815, 480), (1840, 468), (1800, 462), (1775, 470), (1782, 502), (1762, 490), (1755, 465), (1725, 470), (1727, 497), (1703, 497), (1708, 470), (1690, 480), (1690, 515), (1672, 527), (1658, 510), (1672, 495), (1655, 485), (1625, 500), (1628, 527), (1603, 527), (1603, 490), (1650, 465), (1670, 440), (1715, 425), (1730, 407), (1800, 405), (1840, 435), (1875, 440), (1905, 480), (1945, 495), (2010, 500)]
    for P, w in (([(1545, 262), (1470, 275), (1420, 320), (1395, 362)], 1.1), ([(1345, 226), (1322, 256), (1310, 290)], .7), ([(1372, 232), (1345, 262), (1332, 300)], .7), ([(1402, 246), (1372, 280), (1358, 322)], .7), ([(1460, 246), (1400, 280), (1372, 335)], .8), ([(1318, 378), (1310, 440), (1330, 520), (1410, 592)], .8), ([(1345, 392), (1338, 460), (1365, 540), (1440, 600)], .8), ([(1378, 414), (1380, 470), (1425, 545)], .8),
                 ([(1245, 474), (1260, 560), (1310, 625), (1440, 676)], .8), ([(1205, 460), (1203, 510), (1218, 566)], .7), ([(930, 640), (1000, 628), (1060, 622), (1130, 660), (1220, 756)], .9), ([(930, 676), (1050, 657), (1110, 690), (1165, 760)], .9), ([(930, 715), (1030, 698), (1085, 745)], .8),
                 ([(1735, 494), (1765, 530), (1740, 590), (1650, 622), (1520, 580)], .8), ([(1712, 598), (1650, 648), (1520, 630)], .8), ([(1756, 498), (1780, 540), (1764, 590)], .7), ([(1862, 508), (1868, 545), (1850, 580)], .7), ([(2020, 622), (1965, 625), (1870, 640), (1780, 720), (1740, 770)], .9), ([(2020, 664), (1965, 664), (1890, 685), (1830, 760)], .9), ([(1290, 412), (1285, 440)], .7)): c.line(q(soft(P)), w, GX)
    for P in ([(1262, 480), (1292, 480), (1322, 560), (1440, 626), (1440, 650), (1330, 612), (1280, 552)], [(930, 606), (1080, 573), (1130, 590), (1185, 563), (1207, 590), (1215, 620), (1290, 670), (1440, 706), (1440, 736), (1300, 704), (1228, 652), (1222, 690), (1290, 752), (1250, 762), (1198, 700), (1150, 640), (1080, 600), (930, 626)], [(1808, 512), (1830, 520), (1815, 590), (1720, 674), (1520, 722), (1520, 694), (1690, 650), (1790, 585)], [(2020, 566), (1860, 588), (1760, 668), (1560, 748), (1560, 768), (1640, 766), (1775, 690), (1870, 612), (2020, 596)]): c.fill(q(soft(P, True)), GX)
    for P in (soft(big, True), soft(small, True)): c.fill(q([(x + 3, y + 7) for x, y in P]), GM, .1); c.fill(q(P), GX)
    c.fill(q([(1130, 330), (1160, 285), (1220, 245), (1260, 190), (1350, 125), (1430, 122), (1400, 160), (1300, 200), (1250, 270), (1200, 300)]), GOL, .8, .9); c.fill(q([(1000, 420), (1100, 380), (1180, 330), (1270, 310), (1180, 390), (1060, 460)]), GOL, 1.0, .7); c.fill(q([(1690, 440), (1740, 415), (1800, 415), (1830, 440), (1760, 450)]), GOL, .6, .9)
    c.line(q([(1235, 192), (1292, 150), (1352, 110), (1420, 112), (1450, 127), (1520, 107), (1566, 116)]), .5, GOX, .1, .9)
    for P in ([(1180, 318), (1212, 292), (1250, 292), (1296, 306), (1340, 326)], [(1060, 420), (1130, 378), (1200, 380), (1235, 398)], [(1062, 494), (1110, 474), (1152, 484)], [(1360, 204), (1402, 168), (1446, 188)], [(1440, 172), (1486, 152), (1520, 178), (1552, 230)], [(1530, 142), (1558, 168), (1590, 166), (1612, 196), (1640, 210)], [(1560, 196), (1590, 220), (1606, 256)], [(1700, 452), (1740, 440), (1768, 462)], [(1800, 450), (1840, 446), (1880, 474)]): c.line(q(soft(P)), .62, BKD, .03)
    for x, y, r in ((1649, 118, .95), (1692, 176, .65), (1604, 340, .6), (1646, 404, .85), (1740, 235, .7)): c.ell(*q([(x, y)])[0], r, r, GOL)
    c.rect(-37, 74, 37, 84, BKD, 4, .35); y0 = 81*SPLIT; g = lambda y: 36*gap(y/81)/36
    c.fill([(-g(82), 83), (0, y0), (g(82), 83)], BKD)
    for s in (-1, 1): trim(c, [(s*34.9, 6), (s*34.9, 83)], 1.9); trim(c, [(s*(g(y) + 1.0), y) for y in (y0 + .5, 60, 70, 83)], 1.7)
    trim(c, [(-38, 79.6), (38, 79.6)], 2.3); c.put()

def plates():
    c = C("sode", (0, 0, 220, 226), R); h = 226/3
    for i in range(3):
        y0, y1 = i*h, (i + 1)*h; lac(c, -9, y0, 229, y1 - 9, (.2, .47, .72))
        if i == 2: waves(c, 14, 206, y1 - 11, 13, GOL, 1.7, 3)
        trim(c, [(-9, y1 - 6), (229, y1 - 6)], 11)
        for s in (4, 216): trim(c, [(s, y0), (s, y1)], 6)
    for i in (1, 2):
        for x in (38, 86, 134, 182): cord(c, x, i*h - 19, i*h + 15, 9)
    for x in (38, 86, 134, 182): cord(c, x, 4, 20, 9)
    c.put()
    for isl, W, n in (("tasC", 120, (20, 100)), ("tasS", 140, (20, 120))):
        c = C(isl, (0, 0, W, 226), R); h = 226/4
        for i in range(4):
            y0, y1 = i*h, (i + 1)*h; lac(c, -9, y0, W + 9, y1 - 5, (.26, .6)); trim(c, [(-9, y1 - 3), (W + 9, y1 - 3)], 6 if i < 3 else 8)
            if i == 3: waves(c, 8, W - 8, y1 - 8, 12, GOL, 1.7, 3)
        for s in (2, W - 2): trim(c, [(s, -9), (s, 235)], 6)
        for i in range(4): [cord(c, x, max(2, i*h - 14), i*h + 13, 8) for x in n]
        c.put()
    c = C("skfar", (0, 100, 90, 60), BK); c.k = 2.4*S       # the same groups, flat, for the far model
    for a0, a1, zb in ((27, 63, 70), (-9, 27, 70), (63, 99, 70)):
        zt = 99
        for i in range(4): h = (zt - zb)/4; lac(c, a0 + 2, zt - i*h, a1 - 2, zt - (i + 1)*h + .4, (.4,)); c.line([(a0 + 2, zt - (i + 1)*h + .3), (a1 - 2, zt - (i + 1)*h + .3)], 1.0, GOL)
        for s in (a0 + 2.2, a1 - 2.2): c.line([(s, zt), (s, zb)], 1.1, GO)
    c.rect(-9, 62, 99, 58, GO); c.rect(-9, 61.8, 99, 61, GOX)
    for x in (39, 51): c.line([(x, 101), (x, 80)], 3.2, LINE); c.line([(x, 101), (x, 72)], 2.4, CRL); c.line([(x, 79), (x, 78)], 2.8, GO)
    c.put()

    c = C("clawp", (0, 0, 134, 200), R); c.rect(-9, -9, 143, 40, RD, 9, .7); c.fill([(20, 14), (70, 6), (112, 20), (108, 88), (62, 104), (22, 84)], RL, 9, .95); c.fill([(44, 16), (70, 12), (66, 78), (46, 70)], RS, 5, .85); c.fill([(52, 20), (64, 18), (61, 50), (52, 46)], RW, 2, .9)
    c.rect(-9, 104, 143, 130, RD, 7, .85); c.line([(-9, 4), (40, 1), (143, 4)], 4, GOL); [c.line([(x, -9), (x, 128)], 6, RX, 2, .8) for x in (0, 134)]
    P = [(-9, 118), (40, 121), (70, 116), (143, 120)]; c.line(P, 9, LINE); c.line(P, 5.5, GO); c.line(up(c, P, 1.4), 1.8, GOX)
    for x, y in ((28, 34), (100, 40), (98, 82), (30, 88)): c.ell(x, y, 5, 5, RX); c.ell(x, y, 3.6, 3.6, GO); c.ell(x - 1, y - 1, 1.6, 1.6, GOX)
    c.rect(-9, 126, 143, 210, R); c.rect(-9, 126, 143, 136, RD, 3); [c.rect(a, 126, b, 210, RD, 7, .9) for a, b in ((-9, 22), (112, 143))]; c.rect(42, 130, 92, 210, RL, 7, .95); c.rect(58, 134, 74, 196, RS, 3, .95); c.rect(62, 138, 69, 172, RW, 1.5, .95); c.put()
    c = C("platL", (0, 0, 62, 180), R)
    for i in range(3): lac(c, -9, i*60, 71, i*60 + 57, (.32,)); [trim(c, [(-9, y), (71, y)], 4.5) for y in (i*60 + 3.5, i*60 + 56.5)]; [trim(c, [(x, i*60 + 2), (x, i*60 + 58)], 4) for x in (3, 59)]; c.rect(-9, i*60 + 21, 71, i*60 + 38, LINE, .5, .95); c.rect(-9, i*60 + 23, 71, i*60 + 36, BK); c.rect(-9, i*60 + 25, 71, i*60 + 28, BKS); [c.rect(x - 4, i*60 + 18, x + 4, i*60 + 41, BKD) for x in (18, 44)]
    c.put()
    c = C("horn", (0, 0, 56, 82), R); [c.rect(a, -9, b, 91, RD, 4, .9) for a, b in ((-9, 8), (48, 65))]; c.rect(18, -9, 36, 91, RL, 3); c.rect(22, -9, 30, 80, RS, 1.6); c.rect(24, 10, 28, 70, RW, .8); c.rect(-9, -9, 65, 12, RX, 4, .85); c.put()
    c = C("claw", (0, 0, 56, 82), GO); [c.rect(a, -9, b, 91, GOD, 5, .9) for a, b in ((-9, 7), (49, 65))]; c.rect(15, -9, 38, 91, hx("#d9ab4a"), 4); c.rect(20, -9, 30, 91, GOL, 2, .95); c.rect(23, -9, 27, 91, GOX, 1.2, .8); c.rect(36, -9, 41, 91, GOD, 2, .5)
    for y in (68, 47): c.line([(-9, y), (28, y + 3), (65, y)], 3, GOD, .5); c.line([(-9, y - 3), (28, y), (65, y - 3)], 1.6, GOX, .3)
    c.put()

def head_paint():
    c = C("dome", (0, 0, 200, 110), R); c.rect(-9, -9, 209, 26, RL, 9, .8); c.rect(-9, 76, 209, 120, RD, 9, .85)
    for x0, x1, k in ((8, 34, 1), (48, 72, .8), (112, 134, .6), (164, 186, .8)): c.fill([(x0 + 4, 14), (x1 - 6, 14), (x1, 62), (x0, 62)], RS, 5, .8*k); c.fill([(x0 + 9, 22), (x0 + 18, 22), (x0 + 19, 46), (x0 + 8, 46)], RW, 2, .9*k)
    for x in (0, 40, 80, 120, 160, 200): c.line([(x + 1.5, -9), (x + 1.5, 119)], 2, RS); c.line([(x, -9), (x, 119)], 2.6, RX)
    c.rect(-9, -9, 209, 7, GO); c.rect(-9, -9, 209, 2, GOX, 1, .8); c.line([(-9, 8), (209, 8)], 1.6, LINE); trim(c, [(-9, 100), (209, 100)], 7); studs = [c.ell(x, 88, 2.6, 2.6, GOL) for x in range(20, 200, 40)]; c.put()
    c = C("neckg", (0, 0, 200, 100), R); h = 100/3
    for i in range(3): lac(c, -9, i*h, 209, (i + 1)*h - (0 if i < 2 else 6), (.12, .42, .74)); trim(c, [(-9, (i + 1)*h - 2.6), (209, (i + 1)*h - 2.6)], 3 if i < 2 else 6)
    for i in (1, 2): [cord(c, x, i*h - 10, i*h + 8, 6) for x in (26, 62, 98, 134, 170)]
    trim(c, [(3, -9), (3, 109)], 5); c.put()
    c = C("fuki", (0, 0, 61, 60), R); lac(c, -9, -5, 70, 60, (.4,), False); trim(c, [(-9, 4), (70, 4)], 6); trim(c, [(-9, 56), (70, 56)], 6); [trim(c, [(x, 1), (x, 59)], 5) for x in (3, 58)]; c.ell(30, 31, 6, 6, LINE); c.ell(30, 31, 4.6, 4.6, GO); c.ell(29, 30, 2.4, 2.4, GOX); c.put()

def main():
    torso_paint(); cape_paint(); plates(); head_paint()
    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)       # bare upper arm, same paint as the other grades
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9); c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85); c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85); c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85); c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7)
    c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8); c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5); c.rect(-181, -3, 181, 6.5, SKD, 2, .55); c.facets(5.5, .055, 11)
    c.rect(-190, 18.6, 190, 22.8, SKD, .5, .8); c.rect(-190, 19, 190, 22, LINE); c.rect(-190, 19.3, 190, 21.7, BK); c.rect(-190, 19.6, 190, 20.4, BKS, .1); c.put()

    c = C("rope", (0, 0, 240, 40), CR); twist(c, 0, 240, 0, 40, 10); c.put()
    c = C("sash", (0, 0, 240, 50), BK)
    for y, k in ((6, BKL), (13, BKD), (40, BKL), (46, BKD), (3, BKS)): c.line([(-9, y), (60, y + 2), (130, y - 1.5), (249, y + 1)], 2.2, k, .8)
    twist(c, 0, 240, 17, 35, 20); c.line([(-9, 16.5), (249, 16.5)], 1.6, LINE); c.line([(-9, 35.5), (249, 35.5)], 1.6, LINE); c.put()
    c = C("knot", (0, 0, 61, 60), CRD)
    for P in ([(4, 14), (57, 44)], [(4, 30), (54, 58)], [(12, 2), (60, 28)]): c.line(P, 13, hx("#5a4a35")); c.line(P, 10.5, CR); c.line(up(c, P, 2), 5, CRL, .8); c.line(up(c, P, 2.6), 1.8, CRX, .5)
    for P in ([(26, -6), (38, 20), (34, 44), (22, 66)], [(40, -6), (50, 22), (46, 46), (36, 66)]): c.line(P, 13.5, hx("#5a4a35")); c.line(P, 10.5, CR); c.line([(x - 1.6, y) for x, y in P], 4.6, CRL, .8); c.line([(x - 2, y) for x, y in P], 1.8, CRX, .5)
    c.put()
    c = C("ropeend", (0, 0, 54, 258), CR); c.rect(-9, -9, 63, 192, CRD)
    for i in range(-2, 9):
        y = i*24; f = lambda P: [(x, y + q) for x, q in P]; c.fill(f([(-9, 2), (16, 12), (40, 28), (63, 40), (63, 58), (40, 47), (16, 30), (-9, 20)]), CR); c.fill(f([(6, 12), (24, 19), (42, 32), (42, 41), (22, 28), (6, 20)]), CRL, 1.4); c.fill(f([(14, 17), (28, 24), (28, 29), (14, 22)]), CRX, .8); c.line(f([(-9, 2), (16, 12), (40, 28), (63, 40)]), 2.2, hx("#5a4a35"))
    for x, y0 in ((-2, 1), (56, 1)): c.rect(x - 7, -9, x + 7, 192, CRD, 4, .7)
    c.rect(-9, 184, 63, 210, LINE); c.rect(-9, 187, 63, 207, GO); c.rect(-9, 189, 63, 194, GOX, 1); c.rect(-9, 201, 63, 207, GOD, 1); c.rect(-9, 210, 63, 270, CRL); r = random.Random(2)
    for i in range(17): x = -4 + i*3.8; c.line([(27 + (x - 27)*.7, 208), (x, 270)], 1.6, CRD if i % 2 else CRX, .3, .85)
    c.rect(-9, 208, 63, 216, CRD, 2, .8); c.put()

    c = C("cloth", (-45, 100, 45, 60), BK); c.k = 2.7*S; cloth(c, 8, 14); waves(c, -46, 46, 62.6, 4.2, GO, .5, 3, 2, -1.0); c.rect(-46, 100, 46, 92, BKD, 1.5, .7)
    for s in (-1, 1): trim(c, [(s*10.6, 101), (s*10.6, 59)], 1.4)
    trim(c, [(-46, 61.2), (46, 61.2)], 1.7); c.rect(-9.4, 101, 9.4, 59, BKD); c.put()
    C("dark", (0, 0, 1, 1), hx("#4d1215")).put(); c = C("capein", (0, 0, 60, 34), hx("#242122")); [c.rect(x, -5, x + 3, 40, BKL, 1, .6) for x in range(4, 60, 11)]; c.put()

    c = C("leg", (-180, 98, 180, 36), BK); c.k = abs(c.ky); grad(c, [(0, BKD), (.35, BK), (.62, BKL), (.76, BK), (1, BKD)]); r = random.Random(12)
    [c.fill([(s*190, 101), (s*110, 101), (s*124, 32), (s*190, 32)], BKD, 3, .7) for s in (-1, 1)]
    for i in range(20): x, z, l, d = r.uniform(-175, 175), r.uniform(56, 82), r.uniform(18, 42), r.uniform(3, 9)*r.choice((1, -1)); q = [(x - l, z + d), (x, z - 1.2), (x + l, z - d)]; c.line(q, 1.5, BKD, .4, .9); c.line(up(c, q, 1.4), .9, BKS, .3, .7)
    c.facets(6.5, .06, 17); c.rect(-200, 53, 200, 32, LINE); [c.rect(-200, z, 200, z - 1.5, k, .1) for z, k in ((52.4, BKL), (50.4, BK), (48.4, BKL), (46, BK))]; c.put()

    def tiers(c, w, sx):       # the three V plates, d in degrees
        Q = np.linspace(-w, w, 25); V = lambda z: [(d, VZ(z, d)) for d in Q]; T = [[(d, 50) for d in Q], V(35.5), V(25), V(14.6)]
        for i, (a, b) in enumerate(zip(T, T[1:])):
            c.fill(a + b[::-1], R); c.fill([(x*.86, z - 2.6) for x, z in a] + [(x*.86, z + 3.6) for x, z in b[::-1]], RL, 1.0, .9); c.fill([(x, z + 2) for x, z in b] + b[::-1], RD, .6, .85); c.fill([(x, z + 1) for x, z in a] + [(x, z - 1.6) for x, z in a[::-1]], RD, .5, .9)
            z = a[12][1]; e = b[12][1]; c.fill([(-w*.42, z - 1.6), (-w*.1, z - 3), (-w*.1, e + 4), (-w*.36, e + 5.4)], RS, .5, .85); c.fill([(-w*.36, z - 2.2), (-w*.22, z - 2.8), (-w*.22, z - 6.4), (-w*.33, z - 6)], RW, .25, .9); c.line([(0, z - 1), (0, e + .6)], .5, RX); c.line([(sx, z - 2), (sx, e + 1.2)], .5, RS)
            trim(c, up(c, b, .55), .95)
        for s in (-1, 1): trim(c, [(s*(w - 2.5), 50), (s*(w - 2.5), 13)], .8)
    c = C("shinp", (-64, 47, 64, 11), R); c.k = abs(c.ky)*.9; tiers(c, 64, 2.4); c.put()
    c = C("shin", (-180, 50, 180, 10), R); c.k = abs(c.ky); c.rect(-200, 47, 200, 22, RL, 3, .6); c.rect(-200, 24, 200, 12, RD, 2.5, .7)
    for x in (-138, 118): c.fill([(x, 43), (x + 24, 43), (x + 20, 30), (x + 4, 30)], RS, 1.0, .85); c.fill([(x + 6, 42), (x + 14, 42), (x + 13, 36), (x + 7, 36)], RW, .4, .9)
    for x in (-180, 180): c.rect(x - 10, 50, x + 10, 10, RD, 1, .6); c.line([(x, 50), (x, 10)], .7, RX)
    for x in (-84, 84): c.line([(x, 50), (x, 12)], 1.0, RX)
    tiers(c, 64, 3); c.rect(-200, 21.6, -66, 17.4, LINE); c.rect(66, 21.6, 200, 17.4, LINE); [c.rect(a, 21, b, 18, BK) or c.rect(a, 20.7, b, 19.8, BKS) for a, b in ((-200, -66), (66, 200))]
    c.rect(-200, 55, 200, 46.4, LINE); c.rect(-200, 55, 200, 47, BK); c.rect(-200, 49, 200, 48.2, BKS, .2); c.rect(-200, 14, 200, 12.4, RX); c.rect(-200, 12.6, 200, 5, BKD); c.put()
    c = C("knee", (0, 0, 138, 100), R); lac(c, 0, 0, 138, 100, (.28,), False); c.ell(69, 52, 34, 28, RL, 8, .8); c.fill([(36, 24), (56, 18), (52, 48), (36, 52)], RS, 4, .9); c.fill([(41, 26), (51, 23), (49, 38), (41, 40)], RW, 1.5, .95); c.ell(69, 57, 15, 14, RX, 2, .8)
    trim(c, [(-9, 4), (147, 4)], 8); trim(c, [(-9, 95), (147, 95)], 8); [trim(c, [(x, 0), (x, 100)], 7) for x in (5, 133)]; c.put()

    c = C("fore", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky); [c.rect(s*200, 29, s*125, 36, SKS, 1, .7) for s in (-1, 1)]; c.line([(-200, 35), (200, 35)], 1.0, SKD, .4, .8)
    c.rect(-200, 35.2, 200, 66, BK); c.rect(-70, 38, 70, 56, BKL, 1.5, .8); r = random.Random(6)
    for _ in range(16): x, z, l = r.uniform(-180, 180), r.uniform(39, 60), r.uniform(20, 50); c.line([(x - l, z + 1), (x, z), (x + l, z - 1.2)], .45, r.choice((BKD, BKS)), .2, .7)
    c.rect(-200, 35.1, 200, 36.4, LINE); c.rect(-200, 35.4, 200, 36.2, BKS)
    for s in (41, 51.4): c.rect(-200, s - .2, 200, s + 2.4, LINE); c.rect(-200, s, 200, s + 2.1, BR); c.rect(-200, s + .2, 200, s + .8, BRL, .1)
    c.rect(-200, 56.4, 200, 57.8, BKS, .1); c.line([(-200, 57.9), (200, 57.9)], .5, LINE); c.put()

    G1, G2, G3 = BK, BKL, BKD        # fingerless gloves
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky); c.rect(150, -7, 215, 7, SKS, .8, .5); c.facets(2.6, .05, 29); c.rect(-20, -7, 132, 7, G1); c.rect(18, -7, 65, 7, G2, .8, .9); c.rect(228, -7, 380, 7, G1); c.rect(255, -7, 330, 7, G3, .8, .75); c.rect(224, -7, 236, 7, LINE, .12, .9)
    for x in ((-20, 42), (318, 380)): c.rect(x[0], -4.4, x[1], 4.4, LINE); c.rect(x[0], -4.0, x[1], 4.0, G2); c.rect(x[0], -3.6, x[1], -1, BKS, .5, .8)
    for y in (-2.7, .15, 2.9): c.line([(48, y), (232, y)], .36, hx("#5f3424"), .04, .95); c.line([(48, y), (132, y)], .45, LINE, .04)
    c.rect(126, -7, 133, 7, LINE); c.rect(121, -7, 126, 7, BKS, .05, .9)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(146, y, 11, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7)
    c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.0, 7, 6.3, SKS, .15, .9); c.ell(1.6, 7, 1, .9, SKL, .15, .9); c.rect(-1, -1, 7, 4.8, G1); c.rect(1, 0, 2.6, 4.2, G2, .4, .9); c.rect(-1, 4.4, 7, 4.9, LINE); c.put()

    c = C("foot", (0, 0, 36, 10), BK); c.k = abs(c.ky); c.rect(-2, -1, 38, 3.2, BKL, 1, .9); c.rect(14, -1, 36, 1.8, BKS, .7, .7); c.rect(-2, 5.4, 38, 8.2, BKD, 1, .9); c.facets(4, .07, 37)
    c.line([(25.4, -1), (38, -1)], 2.6, LINE, .1); c.line([(25.4, .6), (38, .6)], .35, BKS)       # split toe
    for P in ([(25.6, -.6), (21, 2.2), (15, 5.2), (10, 8.4)], [(10, 8.4), (5, 4.4), (-1, 3.4)], [(11, 7.6), (12.6, 3), (13, -1)]): c.line(up(c, P, -.35), 1.5, LINE, .15, .8); c.line(P, 1.05, R); c.line(up(c, P, .25), .35, RS)
    c.rect(-2, 8.0, 38, 12, LINE); c.rect(-2, 8.3, 38, 9.2, BRL); c.rect(-2, 9.2, 38, 12, BR); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g5.png"))
    g = Image.new("L", (1024*S, 1024*S)); d = ImageDraw.Draw(g)
    for c, P, w in GLOW:        # only the two eyes of the chest, very weak
        x, y, *_ = ISL[c.isl]; d.polygon([((x - PAD)*S + p[0], (y - PAD)*S + p[1]) for p in map(c.px, P)], fill=80)
    g.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)).convert("RGB").save(os.path.join(HERE, "warrior_g5_glow.png")); print("PAINTED")

if __name__ == "__main__": main()
