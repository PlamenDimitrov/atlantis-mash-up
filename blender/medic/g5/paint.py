"""Paints medic_g5.png and medic_g5_glow.png (1024x1024) for the Medic Shogun set. Canvas class from ../g4/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#b06f4e")
WH, WHD, WHL, WHX = hx("#ece3d5"), hx("#c4b4a3"), hx("#fbf6ec"), hx("#96877a")          # warm white cloth
RD, RDD, RDL, RDX = hx("#c4302a"), hx("#8d1c1e"), hx("#e5594a"), hx("#5e1216")          # red lacquer and cloth
BK, BKD, BKL, BKS = hx("#322d2b"), hx("#1c1918"), hx("#4d4642"), hx("#756b64")          # black cloth and lacquer
GO, GOD, GOL, GOX, GOW = hx("#d6a03c"), hx("#91601f"), hx("#f3cf73"), hx("#573611"), hx("#fff1b8")      # gold
BR, BRD, BRL = hx("#7a5130"), hx("#4a2e1a"), hx("#a87a4c")                              # brown leather
TE, TED, TEL, TEW = hx("#f2a91f"), hx("#c06f12"), hx("#ffd65a"), hx("#fff6cf")          # tea in the bottles
PG = hx("#dfc48f")                                                                    # pale gold thread
LINE = hx("#1a1413")
S = 3; PAD = 8

def cat(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i
        a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)

class C:
    def __init__(c, isl, box, bg):
        c.isl, c.b, c.clip = isl, box, None
        x, y, w, h = ISL[isl]; c.w, c.h = w, h
        c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg)
        c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S
        c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def _m(c, q, blur, al):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(q, fill=round(255*al))
        return c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def cut(c, m): return ImageChops.multiply(m, c.clip) if c.clip else m
    def fill(c, P, col, blur=0, al=1): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c._m([c.px(p) for p in P], blur, al))
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1):
        c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1, curve=False):
        q = [c.px(p) for p in P]; q = cat(q, 10*len(q)) if curve else np.array(q, float)
        m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); W = w*c.k
        d.line([tuple(p) for p in q], fill=round(255*al), width=max(1, round(W)), joint="curve")
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1)))))
    def put(c):
        x, y, w, h = ISL[c.isl]
        A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))

GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(BK, np.uint8)
circ = lambda x, y, r, ry=None, n=40: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
def glow(c, P, v, w=0): GEMS.append((c, P, v, w))
def lines(c, n, seed, col, l, w, al=.3):        # soft brush marks, downwards
    r = random.Random(seed); b = c.b
    for _ in range(n): x, y = r.uniform(b[0], b[2]), r.uniform(b[1], b[3]); c.line([(x, y), (x + r.uniform(-.2, .2)*l, y + l*r.uniform(.5, 1)*(1 if c.ky > 0 else -1))], w*r.uniform(.5, 1.2), col, w*.35, al)
def waves(c, x0, x1, y0, y1, r, col, w, al=1):       # rows of round waves
    up = -1 if c.ky > 0 else 1; k = 0; y = y0
    while (y - y1)*(y0 - y1) >= -1e-6:
        for x in np.arange(x0 - r*(k % 2), x1 + 2*r, 2*r):
            for q in (1, .66, .33): c.line([(x + r*q*math.cos(t*math.pi/10), y + up*r*q*math.sin(t*math.pi/10)) for t in range(11)], w, col, 0, al)
        k += 1; y += up*r*.9
def flower(c, x, y, r, col, mid, rot=0, ky=1):
    for k in range(5):
        a = rot + k*2*math.pi/5; f = lambda p, q: (x + r*(p*math.cos(a) - q*math.sin(a)), y + ky*r*(p*math.sin(a) + q*math.cos(a)))
        c.fill([f(.12, 0), (f(.5, .34)), f(.85, .36), f(1, .16), f(.86, 0), f(1, -.16), f(.85, -.36), f(.5, -.34)], col)
    c.ell(x, y, r*.17, r*.17*abs(ky), mid)
def flame(c, x, y, h, s, w):       # one tongue of fire: broad at the hem (w each side), sweeping into a pointed, curved tip
    t = np.linspace(0, 1, 40); X = x + s*h*(-.20*np.sin(np.pi*np.minimum(t*1.15, 1)) + .52*t**2 - .10*np.clip((t - .72)/.28, 0, 1)**2); Y = y - h*(t - .05*np.sin(np.pi*t)); W = w*(1 - t)**.85*(1 + .25*np.sin(np.pi*t)); T = np.stack([np.gradient(X), np.gradient(Y)], 1); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); P = np.stack([X, Y], 1)
    side = lambda k, e=40, o=0: [tuple(p + n*(q*k) + (o, 0)) for p, n, q in zip(P[:e], N[:e], W[:e])]; body = lambda k, o=0, e=40: side(k, e, o) + side(-k, e, o)[::-1]
    c.fill(body(1.0, .32), RDX, .12, .7); c.fill(body(1.0), GO); c.fill(side(1.0) + side(.55)[::-1], GOL, .05); c.fill(side(-1.0) + side(-.62)[::-1], GOD, .08, .8)
    for k, e in ((.28, 27), (-.22, 21)): c.line(side(k, e), .24, RDD, .03, .95)
def gold(c, x0, y0, x1, y1):       # polished metal, light from above
    s = 1 if c.ky > 0 else -1; h = (y1 - y0); c.rect(x0, y0, x1, y1, GO); c.rect(x0, y0, x1, y0 + h*.28, GOL, abs(h)*.08); c.rect(x0, y0 + h*.72, x1, y1, GOD, abs(h)*.1, .85)

def main():
    # ---- jacket: x = degrees/90*20, y = z
    for isl, x0 in (("tfront", -20), ("tback", 0)):
        c = C(isl, (x0, Z1, 20, Z0), WH); f = x0 < 0; c.rect(-21, 109, 21, 95, WHD, 2, .75); c.rect(15, 140, 21, 94, WHD, 2, .8); c.rect(-21, 107.2, 21, 95, WHX, .8, .35)
        if f:
            c.rect(-21, 140, -15, 94, WHD, 2, .8)
            for s in (-1, 1): c.ell(s*6.2, 123.5, 4.2, 3.6, WHL, 1.6, .95); c.ell(s*6.2, 115.8, 5, 1.8, WHD, 1.2, .95); c.ell(0, 119, 1.9, 5, WHD, 1.2, .8)
        for P in ([(-17, 121), (-11, 115), (-7, 107)], [(17, 121), (12, 114), (8, 107)], [(-14, 113), (-11, 108), (-10, 104)], [(14, 113), (11.5, 108), (11, 104)], [(3, 114), (4, 109), (3.5, 104)], [(-19, 130), (-14, 126), (-12, 121)], [(19, 130), (14, 126), (12, 121)]):
            c.line(P, .8, WHD, .25, .9, True); c.line([(x + .8, y + .3) for x, y in P], .55, WHL, .25, .9, True); c.line(P, .22, WHX, .08, .7, True)
        if f:
            k = 20/90; L = [(a*k, z) for a, z in NECK if a <= 100]; M = [(-x, z) for x, z in L]; IL = [(x - 1.1, z + 1.2) for x, z in L[:5]]
            c.fill([(-17, 141), (17, 141), (17, 136.6), (10, 134.2), (6.2, 129.5), (2.6, 124.5), (0, 122), (-2.6, 124.5), (-6.2, 129.5), (-10, 134.2), (-17, 136.6)], WHD)     # white under-collar
            c.fill([(-17, 141), (17, 141), (17, 138.4), (9, 136), (4.6, 131.2), (0, 126.6), (-4.6, 131.2), (-9, 136), (-17, 138.4)], WHX); c.fill([(-17, 141), (17, 141), (17, 138.7), (9, 136.4), (4.2, 131.4), (0, 127.2), (-4.2, 131.4), (-9, 136.4), (-17, 138.7)], SKIN)
            c.ell(0, 129.6, 1.6, 2.6, SKS, .9, .7); c.ell(0, 135.2, 1.1, .9, SKS, .5, .7); c.line([(1.2, 135.4), (5.5, 136.2)], .5, SKL, .2, .8); c.line([(-1.2, 135.4), (-5.5, 136.2)], .5, SKL, .2, .8); c.rect(-20, 138.4, 20, 137.5, SKS, .5, .4)
            for Q in (M[:7], L): c.line(Q, 5.0, WHX, .4, .55, True); c.line(Q, 4.0, RDD, 0, 1, True); c.line(Q, 3.4, RD, .1, 1, True); c.line(Q, .8, RDL, .4, .7, True)
        else: c.rect(-1, 140, 21, 135.4, RD); c.rect(-1, 135.8, 21, 135.3, RDD); c.rect(-1, 134.8, 21, 130, WHD, 1.4, .6); c.line([(.3, 135), (.3, 96)], .25, WHX, .05, .7)
        c.put()
    c = C("neck", (0, 0, 60, 4.4), RD); c.k = abs(c.ky); c.rect(-1, 2.9, 61, 5, RDD, .7, .7); c.rect(-1, .4, 61, 1.6, RDL, .5, .6); waves(c, 0, 60, 3.5, 1.6, 1.9, PG, .11, .6); c.rect(-1, -1, 61, .32, RDD); c.rect(-1, 4.0, 61, 5, RDX); c.rect(-1, .38, 61, .52, PG, 0, .8); c.rect(-1, 3.84, 61, 3.96, PG, 0, .8); c.put()
    c = C("sleeve", (-13, -8, 13, 16), WH); c.rect(-14, -9, -7.5, 17, WHD, 2, .9); c.rect(7.5, -9, 14, 17, WHD, 2, .9); c.rect(-14, 11.5, 14, 17, WHD, 1.4, .8); c.ell(-.5, 3, 4.6, 5, WHL, 1.6, .95); c.rect(-14, 14.2, 14, 17, WHX, .8, .6)
    for P in ([(-12, 6), (-7, 9), (-3, 14)], [(12, 6), (7, 9), (3.5, 14)], [(-10, -1), (-7, 3), (-6, 8)], [(10, -1), (7.5, 3), (6, 8)]): c.line(P, .9, WHD, .25, .95, True); c.line(P, .25, WHX, .08, .7, True); c.line([(x*.86, y - .4) for x, y in P], .6, WHL, .25, .9, True)
    for x in (-4.6, 0, 4.6):
        for q in (2.3, 1.55, .8): c.line([(x + q*math.cos(t*math.pi/10), 13.2 - q*1.15*math.sin(t*math.pi/10)) for t in range(11)], .26, PG)
    c.put()
    c = C("cuff", (0, 0, 32, 4.4), RD); c.k = abs(c.ky); c.rect(-1, 3, 33, 5, RDD, .7, .8); c.rect(-1, .3, 33, 1.5, RDL, .4, .6); c.rect(-1, -1, 7, 5, RDD, 2, .5); c.rect(25, -1, 33, 5, RDD, 2, .5); waves(c, 0, 32, 3.6, 1.6, 2.1, PG, .12, .65); c.rect(-1, -1, 33, .3, RDX); c.rect(-1, 4.05, 33, 5, RDX); c.put()
    c = C("askin", (-13, 12, 13, 30), SKIN); c.rect(-14, 11, -8, 31, SKS, 2, .75); c.rect(8, 11, 14, 31, SKS, 2, .75); c.rect(-14, 11, 14, 20.5, SKS, 1.4, .8); c.ell(-1, 24, 3.5, 4, SKL, 1.4, .8); c.put()
    c = C("lacq", (0, 0, 20, 9.6), RD); c.rect(-1, -1, 21, 10, RD); c.rect(-1, 5.4, 21, 10, RDD, 1.4, .8); c.fill([(4, 1.4), (15, 1.4), (13.8, 4.0), (5.2, 4.0)], RDL, .6, .95); c.fill([(5.4, 1.9), (10.5, 1.9), (10.1, 2.8), (5.9, 2.8)], hx("#ffb5a4"), .3, .85); c.rect(-1, -1, 21, .5, RDX); c.rect(-1, .5, 21, .85, RDL); c.rect(-1, 8.4, 21, 11, RDX); c.rect(-1, 8.0, 21, 8.55, GO); c.rect(-1, 8.0, 21, 8.2, GOL)
    for s in (0, 1): X = lambda v: v if s == 0 else 20 - v; c.rect(X(-1), -1, X(1.0), 11, RDX); c.rect(X(1.0), .6, X(1.4), 8.4, RDL, .05, .8); [c.ell(X(3.4), y, .62, .62, LINE) or c.ell(X(3.3), y - .12, .3, .3, BKS) for y in (2.2, 6.4)]
    c.put()
    c = C("cord", (0, 0, 6.3, 48), BK)
    for y in np.arange(-3, 50, 2.2):
        for o in (0, 3.15): c.line([(o - .3, y), (o + 1.57, y + 1.5), (o + 3.45, y)], .55, LINE, .08); c.line([(o + .1, y + 1.0), (o + 1.57, y + 2.2), (o + 3.05, y + 1.0)], .55, BKS, .15, .9)
    c.put()
    # ---- gold cross knot, its tassels, the cabinet
    c = C("knot", (-3.8, -3.8, 3.8, 3.8), GO); c.rect(-4, -4, 4, -1, GOL, 1.4, .6); c.rect(-4, 1.6, 4, 4, GOD, 1.2, .7)
    for k in range(4):
        q = k*math.pi/2; R = lambda P: [(x*math.cos(q) - y*math.sin(q), x*math.sin(q) + y*math.cos(q)) for x, y in P]; c.line(R([(-.62, -.9), (-1.0, -2.5), (0, -3.2), (1.0, -2.5), (.62, -.9)]), .3, GOL, .03, 1, True); c.line(R([(-.35, -.9), (-.5, -2.2), (0, -2.6), (.5, -2.2), (.35, -.9)]), .34, GOX, .04, 1, True); c.line(R([(-1.0, -1.0), (-1.45, -2.4)]), .2, GOD, .03)
    c.ell(0, 0, 1.15, 1.15, GOX); c.ell(0, 0, .95, .95, GO); c.ell(-.15, -.2, .55, .5, GOW, .15); glow(c, circ(0, 0, 3.7), 34); c.put()
    c = C("gtas", (0, 0, 4, 6.7), GO); c.rect(-1, -1, 5, .9, GOL); c.rect(-1, .9, 5, 2.1, GOD); c.rect(-1, 1.2, 5, 1.6, GOL); [c.line([(x, 2.2), (x, 7)], .22, GOD) or c.line([(x + .3, 2.2), (x + .3, 7)], .2, GOL) for x in np.arange(.1, 4, .7)]; c.put()
    def wood(c, x0, x1, y0, y1, seed, vert=False):
        c.rect(x0, y0, x1, y1, BK); r = random.Random(seed)
        for _ in range(14):
            if vert: x = r.uniform(x0, x1); c.line([(x, y0), (x, y1)], .16, r.choice((BKD, BKL)), .05, .55)
            else: y = r.uniform(y0, y1); c.line([(x0, y), (x1, y)], .16, r.choice((BKD, BKL)), .05, .55)
    def corner(c, x, y, sx, sy, l=3.3): c.fill([(x - sx, y - sy), (x + sx*(l + .25), y - sy), (x + sx*(l + .25), y + sy*1.3), (x + sx*1.3, y + sy*1.3), (x + sx*1.3, y + sy*(l + .25)), (x - sx, y + sy*(l + .25))], GOX); c.fill([(x - sx, y - sy), (x + sx*l, y - sy), (x + sx*l, y + sy*1.05), (x + sx*1.05, y + sy*1.05), (x + sx*1.05, y + sy*l), (x - sx, y + sy*l)], GO)
    c = C("cab", (0, 0, 23, 25.6), BK); wood(c, -1, 24, -1, 27, 1); c.rect(-1, -1, 24, .45, BKS); c.rect(1.0, 1.0, 22, 24.6, LINE)
    for i in range(2):
        for j in range(3):
            x0, y0 = 1.5 + i*10.15, 1.5 + j*7.6; x1, y1 = x0 + 9.75, y0 + 7.2; wood(c, x0, x1, y0, y1, 5 + i + 2*j); c.rect(x0, y0, x1, y0 + 2.2, BKL, .8, .6); c.rect(x0, y1 - 1.6, x1, y1, BKD, .7, .8); c.rect(x0, y0, x1, y0 + .3, BKS); c.rect(x0, y0, x0 + .25, y1, BKL); c.rect(x1 - .25, y0, x1, y1, BKD)
            mx, my = (x0 + x1)/2, y0 + 2.5; c.ell(mx + .15, my + 1.6, 1.75, 1.8, BKD, .3, .9); Q = circ(mx, my + 1.4, 1.35, 1.45); Q = Q + Q[:2]; c.line(Q, .62, GOX); c.line(Q, .42, GO); c.line([(mx - .9, my + 2.4), (mx, my + 2.85), (mx + .9, my + 2.4)], .28, GOL, 0, 1, True); c.rect(mx - .85, my - .9, mx + .85, my + .75, GOX); c.rect(mx - .65, my - .7, mx + .65, my + .55, GO); c.rect(mx - .65, my - .7, mx + .65, my - .25, GOL)
    c.put()
    c = C("cabs", (0, 0, 8.8, 25.6), BK); wood(c, -1, 10, -1, 27, 3, True); c.rect(-1, -1, 10, .5, BKS); c.rect(-1, 23, 10, 27, BKD, 1.5, .8); c.line([(1, 1), (7.8, 1), (7.8, 24.6), (1, 24.6), (1, 1)], .22, BKD); c.line([(1.25, 1.25), (7.6, 1.25)], .18, BKL); corner(c, 0, 0, 1, 1, 2.6); corner(c, 0, 25.6, 1, -1, 2.6); c.put()
    c = C("gold", (0, 0, 10, 10), GO); c.fill([(-1, -1), (11, -1), (-1, 11)], GOL, 1.2, .8); c.rect(-1, 8.5, 11, 11, GOD, .8, .8); c.rect(8.8, -1, 11, 11, GOD, .6, .7); c.ell(4, 4, .9, .9, GOX); c.ell(3.8, 3.8, .6, .6, GOW); c.put()

    # ---- headpiece: band, gold, blossoms, tassel, fox mask
    c = C("band", (0, 0, 72, 3.2), BK); c.k = abs(c.ky); c.rect(-1, -1, 73, .22, hx("#a39a94")); c.rect(-1, .22, 73, .75, BKS, .25, .8)        # folded silk: three broad smooth folds
    for i, y in enumerate((1.12, 2.02)): Q = [(x, y + .16*math.sin(x/72*4*math.pi + i*1.7)) for x in np.linspace(-1, 73, 40)]; c.line([(x, z - .2) for x, z in Q], .42, BKD, .2, .95); c.line(Q, .17, hx("#958c86"), .04); c.line([(x, z + .3) for x, z in Q], .42, BKL, .22, .95)
    c.rect(-1, 2.62, 73, 2.95, BKD, .2, .8); c.rect(-1, 2.98, 73, 5, hx("#8a817b"), .04); c.put()
    c = C("pad", (0, 0, 10, 10), BK); c.ell(5, 5, 4.6, 4.6, BKL, 1.6, .8)
    for k in (-6, -3, 0, 3, 6): [(c.line([(5 + k - 7, 5 - sg*7), (5 + k + 7, 5 + sg*7)], .34, LINE, .1), c.line([(5 + k - 7 + .28, 5 - sg*7 - .1), (5 + k + 7 + .28, 5 + sg*7 - .1)], .16, BKS, .08, .8)) for sg in (1, -1)]
    c.put()
    c = C("ray", (0, 0, 3, 12.5), GO); c.rect(-1, -1, .9, 14, GOD, .15, .9); c.rect(1.0, -1, 2.0, 14, GOL, .2); c.rect(1.3, -1, 1.65, 14, GOW, .1, .9); c.rect(2.55, -1, 4, 14, GOD, .15, .9); c.rect(-1, 11, 4, 14, GOD, .9, .8); [c.rect(-1, y, 4, y + .22, GOX, .04, .8) for y in (5.4, 10.6)]; c.put()
    c = C("blossom", (-3.1, -3.1, 3.1, 3.1), RDD)
    for k in range(5):
        a = -math.pi/2 + k*2*math.pi/5; f = lambda p, q: (p*math.cos(a) - q*math.sin(a), p*math.sin(a) + q*math.cos(a)); c.ell(*f(1.75, 0), 1.16, 1.16, RD, .08); c.ell(*f(2.05, 0), .85, .85, RDL, .35, .9); c.ell(*f(2.35, .1), .4, .4, hx("#ff9684"), .25, .8); c.ell(*f(.9, 0), .5, .5, RDD, .3, .8)
        for t in (-.32, 0, .32): c.line([(0, 0), (1.25*math.cos(a + t), 1.25*math.sin(a + t))], .09, GOL); c.ell(1.25*math.cos(a + t), 1.25*math.sin(a + t), .13, .13, GOW)
        b = a + math.pi/5; c.line([(.75*math.cos(b), .75*math.sin(b)), (3.3*math.cos(b), 3.3*math.sin(b))], .2, RDX, .04)
    c.ell(0, 0, .62, .62, GOX); c.ell(0, 0, .5, .5, GO); c.ell(-.1, -.12, .25, .25, GOW, .05); c.put()
    c = C("base", (-1, 0, 1, 1), GO); c.k = c.w/2*S; E = lambda r: [(r*math.sin(t*math.pi/40 - math.pi/2), 1 - r*math.cos(t*math.pi/40 - math.pi/2)) for t in range(41)]
    c.fill(E(1.2) + [(1.2, 1.2), (-1.2, 1.2)], GOD); c.fill(E(.985), GOL); c.fill(E(.93), GOX); c.fill(E(.905), GO); c.line(E(.78), .11, GOL, .03, .55)
    for i in range(12):
        t = (i + .5)/12*math.pi - math.pi/2; x, y = .67*math.sin(t), 1 - .67*math.cos(t)
        for q in (.105, .066, .03): c.line([(x + q*math.sin(t + g*math.pi/10 - math.pi/2), y - q*2*math.cos(t + g*math.pi/10 - math.pi/2)) for g in range(11)], .011, GOX, .002, .9)
    c.fill(E(.60), GOX); c.fill(E(.58), GO); c.fill(E(.5), GOD, .05, .8); c.put()
    c = C("tassel", (0, 0, 4, 9), RD); c.rect(-1, -1, 5, 3.6, RD); c.rect(-1, 3.4, 5, 4.6, GO); c.rect(-1, 3.4, 5, 3.8, GOL); c.rect(-1, 4.4, 5, 4.7, GOX)
    for x in np.arange(0, 4.2, .5): c.line([(x, 4.8), (x, 9.5)], .17, RDD); c.line([(x + .24, 4.8), (x + .24, 9.5)], .15, RDL)
    c.rect(-1, 4.7, 5, 5.4, RDD, .3, .7); c.put()
    c = C("fmask", (-6.4, 12.9, 6.4, -8.3), WH); c.rect(-7, 13, 7, 5, WHL, 2, .8); c.ell(0, 3, 3.4, 3.4, WHL, 1.2); c.rect(-7, -5.6, 7, -9, WHD, 1.2, .9); c.ell(0, -5.4, 2.6, .9, WHD, .7, .9)
    for s in (-1, 1):
        M = lambda P: [(s*x, y) for x, y in P]
        c.fill(M([(5.0, 5), (7, 5), (7, -9), (2.2, -9), (4.6, -3)]), WHD, .8, .85); c.ell(s*3.2, -1.6, 1.4, 1.0, WHL, .6); c.fill(M([(1.4, .8), (2.1, -2.8), (.9, -4.2), (1.0, 0)]), WHD, .5, .8)
        c.fill(M([(1.4, 7.0), (4.8, 5.4), (4.9, 13)]), WHL); c.fill(M([(2.4, 7.2), (4.2, 6.3), (4.55, 10.9)]), RDD); c.fill(M([(2.7, 7.2), (3.95, 6.6), (4.3, 9.6)]), RD, .1); c.line(M([(1.2, 6.9), (4.8, 5.2)]), .3, WHX, .15, .7)
        eye = [(1.25, -.35), (2.0, .75), (3.2, 1.35), (4.7, 1.9), (4.1, .55), (3.0, -.15), (2.0, -.45)]; c.fill(M([(.85, -.7), (1.8, 1.15), (3.2, 1.9), (5.6, 2.7), (4.5, .3), (3.1, -.6), (1.9, -.85)]), RDD); c.fill(M(eye), LINE); c.line(M([(2.0, .85), (3.2, 1.45), (4.7, 2.0)]), .16, GOL)
        c.line(M([(1.4, 2.5), (2.5, 3.5), (4.2, 4.0)]), .5, RD, .04, 1, True)
        for P in ([(5.6, -.4), (4.6, -1.0), (3.5, -1.0)], [(5.3, -1.8), (4.4, -2.2), (3.3, -2.0)], [(4.8, -3.2), (4.0, -3.3), (3.0, -3.0)]): c.fill(M([P[0], (P[1][0], P[1][1] + .28), P[2], (P[1][0], P[1][1] - .28)]), RD); c.line(M(P), .32, RD, .03, 1, True)
        c.line(M([(0, -4.5), (.9, -4.9), (1.9, -4.4), (2.4, -3.9)]), .26, RDD, .03, 1, True)
    c.fill([(0, 5.6), (.5, 4.2), (0, 2.4), (-.5, 4.2)], RD); [c.fill([(s*1.0, 5.2), (s*1.35, 4.2), (s*.95, 3.1), (s*.75, 4.2)], RD) for s in (-1, 1)]
    c.fill([(-.8, -2.9), (.8, -2.9), (.35, -3.7), (0, -3.95), (-.35, -3.7)], LINE); c.line([(-.4, -3.05), (.35, -3.05)], .16, BKS); c.line([(0, -3.9), (0, -4.5)], .2, RDD); c.put()

    # ---- trousers, skirts, sash
    C("pelvis", (0, 103, 20, 80), BKD).put(); C("under", (0, 0, 1, 1), hx("#a2917f")).put(); C("dark", (0, 0, 1, 1), hx("#1f1a19")).put(); C("brown", (0, 0, 1, 1), BR).put()
    c = C("leg", (-20, 92, 20, 46), BK); c.rect(-21, 93, -11.5, 45, BKD, 2.4, .85); c.rect(12.5, 93, 21, 45, BKD, 2.4, .85); c.rect(-21, 94, 21, 66, BKD, 2, .8); c.ell(-1, 60, 6, 4, BKL, 1.8, .95)
    for x in (-15, -9, -3, 3, 9, 15): c.line([(x*.95, 65), (x*1.05, 58), (x, 52.4)], .9, BKD, .3, .9, True); c.line([(x*.95 + 1.6, 63), (x*1.05 + 1.5, 58), (x + .9, 53)], .6, BKS, .3, .6, True)
    c.rect(-21, 53.2, 21, 52.2, BKD, .4); c.rect(-21, 52.4, 21, 50.4, RDD); c.rect(-21, 52.1, 21, 51.2, RD, .1); c.rect(-21, 50.4, 21, 45, BKD); c.put()
    c = C("skirt", (0, 0, 55, 33), RD); c.rect(-1, -1, 56, 6, RDD, 2.2, .85); c.rect(-1, 26, 56, 34, RDD, 3, .55)
    for x, d in ((7, 1.5), (18, 1), (29, 2), (41, -1), (50, 1)): c.fill([(x, 2), (x + d + 2.2, 34), (x + d - 1.2, 34)], RDD, .8, .65); c.fill([(x + 3, 3), (x + d + 5.4, 34), (x + d + 3.4, 34)], RDL, .9, .55)
    for x in np.arange(-3, 60, 6.4):
        for q in (3.4, 2.6, 1.8, 1.0): c.line([(x + q*math.cos(t*math.pi/14), 32.4 - q*math.sin(t*math.pi/14)) for t in range(15)], .26, GO)
    for x, h, s, w in ((21, 9, 1, 2.0), (50, 13, -1, 2.4), (4, 13, 1, 2.3), (33, 13, 1, 2.6), (15, 11, 1, 2.2), (40.5, 18, 1, 3.2), (9, 19, 1, 3.0), (27, 16, 1, 3.0), (35.5, 9, -1, 1.9), (13, 8, -1, 1.8), (0, 7, 1, 2.0), (54, 12, 1, 2.6)): flame(c, x, 33.4, h, s, w)
    for x in np.arange(-2, 58, 6.2):       # round waves in front of the fire
        for q, col in ((2.9, RDD), (2.6, GO), (2.1, RD), (1.75, GO), (1.25, RD), (.9, GO)): c.ell(x, 33.0, q, q, col)
    for x, y, r in ((6, 11.5, 1.9), (21.5, 19.5, 1.9), (17, 9, 1.5), (27.5, 12, 1.8), (37.5, 14.5, 2.1), (33, 6.5, 1.4), (45.5, 7.5, 1.6), (50.5, 15, 2.0)): flower(c, x + .15, y + .2, r, GOX, GOX, x); flower(c, x, y, r, GOL, GOD, x)
    c.rect(-1, 32.2, 56, 34, GOD); c.rect(-1, 32.2, 56, 32.5, GOL); c.rect(-1, -1, .45, 34, GO); c.put()
    c = C("white", (0, 0, 55, 32), WH); c.rect(-1, -1, 56, 24, WHD, 2, .8); c.rect(-1, 27.4, 56, 29.2, WHX, .8, .6); c.rect(-1, 30.2, 56, 33, WHL, .5); c.k = abs(c.ky)
    for x in np.arange(0, 56, 3.2): c.line([(x, 31.4), (x + 1.2, 29.9), (x + 2.6, 30.5), (x + 1.9, 31.2)], .3, PG, .02, 1, True)
    c.rect(-1, 31.6, 56, 33, WHD); c.rect(-1, -1, 1.2, 33, WHL, .3); c.put()
    c = C("sash", (0, 0, 44, 10.4), BK); c.rect(-1, .4, 45, 2.2, BKL, .7, .8); c.rect(-1, 7.2, 45, 11, BKD, 1, .85)
    for y in (2.6, 4.2, 6.6, 8.2): c.line([(-1, y), (12, y + .5), (27, y - .3), (45, y + .4)], .38, BKD, .1, 1, True); c.line([(-1, y - .45), (12, y + .05), (27, y - .75), (45, y - .05)], .24, BKS, .1, .75, True)
    c.rect(-1, 3.1, 45, 6.3, RDX); [c.rect(-1, y, 45, y + 1.25, RD) or c.rect(-1, y + .15, 45, y + .5, RDL, .1) for y in (3.3, 4.8)]        # seen in LOD2, near it lies under the real cord
    c.rect(-1, -1, 45, .35, BKS); c.put()
    c = C("rope", (0, 0, 44, 4), RDD); c.k = abs(c.ky)
    for o in (0, 2):
        for x in np.arange(-2, 46, 1.5): c.line([(x, o + 1.85), (x + 1.4, o + .15)], .85, RD, .08); c.line([(x + .1, o + 1.4), (x + 1.1, o + .35)], .3, RDL, .08)
        c.rect(-1, o - .12, 45, o + .12, RDX)
    c.put()
    c = C("bow", (0, 0, 8, 8), BK); c.ell(4.5, 3.2, 2.6, 1.6, BKL, .8); c.line([(0, 4), (3.5, 3.4), (7, 4.2)], .3, BKD, .08, 1, True); c.line([(0, 3.4), (3.5, 2.6), (6.6, 3.0)], .22, BKS, .08, 1, True); c.line([(.4, 5.2), (3.5, 5.4), (6, 6.0)], .3, BKD, .1, 1, True); c.rect(-1, -1, 9, .35, BKS, .05); c.rect(-1, 7.5, 9, 9, BKD, .1); c.put()
    c = C("tail", (0, 0, 4, 19), BK); c.rect(-1, -1, 5, 4, BKD, 1.4, .9); c.rect(1.2, 2, 1.9, 13, BKS, .3, .7); c.rect(2.6, 2, 3.0, 13, BKD, .2); waves(c, 0, 4, 18.0, 14.6, 1.0, GO, .17); c.rect(-1, 13.0, 5, 13.3, GOL); c.rect(-1, 18.1, 5, 20, GO); c.rect(-1, -1, .22, 20, BKS); c.rect(3.78, -1, 5, 20, BKD); c.put()
    c = C("pot", (0, 0, 28, 10), GO); c.rect(-1, -1, 29, 3.4, GO); c.rect(-1, 6.4, 29, 11, GOD, 1.2, .95); c.rect(-1, 3.2, 29, 4.8, GOL, .7, .9); c.rect(-1, 8.6, 29, 11, GOX, .6, .7)
    for x in (4, 7, 11, 18, 25): c.ell(x, 4.3, 1.1, .6, GOW, .35, .9)
    c.rect(-1, 2.3, 29, 2.9, GOX, .08); c.rect(-1, 6.0, 29, 6.25, GOX, .08, .8); c.rect(-1, 6.25, 29, 6.45, GOL, .05, .8); c.rect(-1, .9, 29, 1.6, GOD, .3); c.put()
    c = C("bottle", (-9, 0, 9, 10), TE); c.rect(-10, -1, 10, 2.2, BRL); c.rect(-10, -1, 10, .5, hx("#c99a66"), .2); c.rect(-10, 1.7, 10, 2.3, BRD, .1); c.rect(-10, 2.3, 10, 5.3, hx("#ead9b0")); c.rect(-10, 3.2, 10, 3.9, BR); c.rect(-10, 3.8, 10, 4.0, BRD); c.rect(-10, 5.3, 10, 5.75, TEW); c.rect(-10, 8, 10, 11, TED, .9, .9); c.rect(-10, 5.7, -5.5, 11, TED, .9, .6); c.rect(5.5, 5.7, 10, 11, TED, .9, .6); c.ell(0, 7.3, 3.6, 1.2, TEL, .7); c.line([(-2.2, 5.0), (-2.9, 6.4), (-2.4, 7.8)], .7, TEW, .1, 1, True); [c.ell(x, y, .32, .25, TEW) for x, y in ((1.6, 7.0), (2.4, 7.9), (.6, 8.3), (-6, 7), (6.4, 7.4))]
    glow(c, [(-9.6, 5.5), (9.6, 5.5), (9.6, 9.6), (-9.6, 9.6)], 125); c.put()

    # ---- gloves
    c = C("fore", (-11, F0, 11, F1), BK); c.ell(0, 34, 3.6, 6.5, BKL, 1.6, .95); c.rect(-12, F0, -7.5, F1 + 1, BKD, 1.8, .8); c.rect(7.5, F0, 12, F1 + 1, BKD, 1.8, .8); c.rect(-12, F0 - 1, 12, F0 + .7, BKS); c.rect(-12, F0 + .7, 12, F0 + 1.1, LINE)
    for P in ([(-12, 31), (0, 29), (12, 31)], [(-12, 38), (0, 36.6), (12, 38)]): c.line(P, .5, BKD, .1, 1, True); c.line([(x, y - .5) for x, y in P], .3, BKS, .12, .7, True)
    c.rect(-12, 44.6, 12, 45.1, LINE, .08); c.rect(-12, 45.1, 12, 45.4, BKS, .08, .8); c.put()
    c = C("needle", (0, 0, 8.6, 11.5), BR); c.rect(-1, -1, .8, 13, BRD); c.rect(7.8, -1, 10, 13, BRD); c.rect(-1, -1, 10, 1.0, BRL); c.rect(-1, 10.6, 10, 13, BRD)
    for i, x in enumerate((1.6, 2.95, 4.3, 5.65, 7.0)): c.rect(x - .56, 1.0, x + .56, 10.6, BRD, .1); c.rect(x - .25, 1.5, x + .3, 10.3, GOX); c.rect(x - .22, 1.5, x + .2, 10.1, GO); c.rect(x - .16, 1.6, x + .02, 10.0, GOW, .03); c.ell(x, 1.5, .5, .5, GOX); c.ell(x, 1.45, .42, .42, GOL)
    for y in (3.6, 7.8): c.rect(-1, y - .15, 10, y + 1.25, LINE); c.rect(-1, y, 10, y + 1.05, BR); c.rect(-1, y, 10, y + .3, BRL)
    c.put()
    c = C("wrap", (0, 0, 18, 5.2), WH); c.k = abs(c.ky); c.rect(-1, 3.9, 19, 6, WHD, .5); [c.line([(-1, y + a), (9, y - a), (19, y + a)], .22, WHX, .05, .9, True) or c.line([(-1, y + a + .45), (9, y - a + .45), (19, y + a + .45)], .35, WHL, .15) for y, a in ((1.5, .3), (2.8, -.35), (4.0, .3))]; c.put()
    c = C("fist", (0, -4.2, 360, 4.2), BK); c.k = abs(c.ky); c.rect(10, -5, 110, 5, BKL, .8, .9); c.rect(185, -5, 285, 5, SKIN); c.rect(190, -5, 225, 5, SKL, .5, .8); c.rect(250, -5, 285, 5, SKS, .5, .8)
    for y in (-1.85, .15, 2.15): c.rect(110, y - .14, 186, y + .14, LINE, .05); c.rect(185, y - .14, 285, y + .14, SKD, .05, .9)
    c.rect(181, -5, 188, 5, LINE); c.rect(176, -5, 181, 5, BKS, .05, .8); [c.ell(105, y, 9, .55, BKS, .25, .8) for y in (-2.8, -.8, 1.2, 3.1)]; c.put()
    c = C("palm", (0, 0, 20, 8), BK); c.rect(-1, -1, 21, 1.4, BKD, .4); c.ell(14, 4.5, 4.5, 2.2, BKL, .8, .8); c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.ell(2, 6, 1.6, 1.6, SKL, .5, .8); c.rect(-1, -1, 7, 3.9, BK); c.rect(-1, 3.6, 7, 4.1, LINE); c.put()

    # ---- socks and sandals. sock: x 0 front .. 17 back, y = z
    c = C("sock", (0, BZ0, 17, BZ1), WH); c.rect(11, 53, 18, 9, WHD, 2.4, .85); c.rect(1.5, 44, 6.5, 14, WHL, 1.5, .9); c.rect(-1, 47, 18, 44.6, WHX, .5, .8); c.rect(-1, 53, 18, 47, WHL); c.rect(-1, 47.4, 18, 46.6, WHX, .1); c.line([(16.8, 46), (16.8, 9)], .3, WHX, .08, .7); c.rect(-1, 13, 18, 9, WHD, 1.2, .7)
    def cord(P): c.line([(x, y - .45) for x, y in P], 1.25, WHX, .25, .7); c.line(P, 1.1, RDX); c.line(P, .85, RD); c.line([(x, y + .18) for x, y in P], .26, RDL)
    for z in (39.4, 31.4, 23.4): cord([(-1, z - 4.0), (18, z + 4.0)]); cord([(-1, z + 4.0), (18, z - 4.0)])
    [cord([(-1, z), (18, z)]) for z in (44.2, 18.0, 16.6, 15.2)]; c.put()
    c = C("foot", (0, 0, 26.3, 9), WH); c.rect(-1, -1, 28, 2.4, WHL, 1.1, .9); c.rect(-1, 5.0, 28, 7.4, WHD, 1, .85); c.rect(-1, -1, 5, 8, WHD, 1.6, .5); c.line([(17.5, 1.6), (22, 1.5), (28, 1.5)], .3, WHX, .06, .9); c.line([(12, .4), (15, 2.5), (15.5, 6)], .5, WHD, .25, .8, True)
    P = [(20.6, -.4), (18.4, 1.8), (15.0, 4.6), (12.2, 7.6)]; c.line([(x - .3, y + .4) for x, y in P], 1.7, WHX, .3, .7, True); c.line(P, 1.45, RDX, 0, 1, True); c.line(P, 1.15, RD, 0, 1, True); c.line([(x + .2, y - .2) for x, y in P], .32, RDL, .05, 1, True); c.rect(-1, 7.4, 28, 10, BKD); c.line([(-1, 7.45), (28, 7.45)], .3, BKS); c.put()
    c = C("sole", (0, 0, 60, 3), BK); c.k = abs(c.ky); c.rect(-1, -1, 61, .8, BKS); c.rect(-1, .85, 61, 1.05, BKS); c.rect(-1, 2.1, 61, 4, BKD, .3); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g5.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "medic_g5_glow.png"))
    print("PAINTED")

if __name__ == "__main__": main()
