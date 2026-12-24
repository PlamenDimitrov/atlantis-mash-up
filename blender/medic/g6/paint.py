"""Paints medic_g6.png and medic_g6_glow.png (1024x1024) for the Medic Deep Water set. Canvas class from ../g5/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#b06f4e")
WH, WHD, WHL, WHX = hx("#e8e0d0"), hx("#b9ab9a"), hx("#fbf7ee"), hx("#87796b")          # cream cloth, warm grey shadows
BK, BKD, BKL, BKS, BKX = hx("#283858"), hx("#18233c"), hx("#3e5580"), hx("#7f96bb"), hx("#0f1728")          # navy cloth
CO, COD, COL, COX = hx("#dc5a52"), hx("#a63a3c"), hx("#f59084"), hx("#6e2328")          # coral red
GO, GOD, GOL, GOX, GOW = hx("#c4923c"), hx("#83591f"), hx("#edcb78"), hx("#4b3013"), hx("#fff2c4")      # old brass
RP, RPD, RPL, RPX = hx("#b8925c"), hx("#805f38"), hx("#dfc08e"), hx("#503a20")          # rope
BR, BRD, BRL = hx("#74492b"), hx("#452917"), hx("#a3764b")                              # brown leather
TE, TED, TEL, TEW = hx("#34cfb5"), hx("#148a88"), hx("#93f7de"), hx("#eafffa")          # glowing teal
GG, GGD, GGL = hx("#6d909f"), hx("#3d5967"), hx("#c0d8de")                              # dull porthole glass
LINE = hx("#0e1424")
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
def fold(c, P, w, d, l, x, dx=1, al=.9):        # one soft fold: shadow, light beside it, thin crease
    c.line([(a - dx*w*.9, b) for a, b in P], w*1.1, l, w*.35, al*.9, True); c.line(P, w*1.3, d, w*.35, al, True); c.line(P, w*.22, x, w*.08, al*.75, True)
def metal(c, x0, y0, x1, y1):       # polished metal, light from above
    h = y1 - y0; c.rect(x0, y0, x1, y1, GO); c.rect(x0, y0, x1, y0 + h*.3, GOL, abs(h)*.07); c.rect(x0, y0 + h*.68, x1, y1, GOD, abs(h)*.1, .85)
def rivet(c, x, y, r): c.ell(x + r*.15, y + r*.2, r*1.35, r*1.35, GOX, r*.2); c.ell(x, y, r, r, GO); c.ell(x - r*.2, y - r*.25, r*.5, r*.5, GOW, r*.1)
def twist(c, w, h, col, d, l, x, n):       # rope lying along the island
    c.rect(-1, -1, w + 1, h + 1, col); p = w/n
    for i in range(-2, n + 2):
        a = i*p; q = lambda o: [(a + o, h*1.05), (a + o + p*.35, h*.6), (a + o + p*.75, h*.35), (a + o + p*1.1, -h*.05)]; c.line(q(p*.5), p*.42, l, p*.12, .95, True); c.line(q(p*.88), p*.3, d, p*.1, .95, True); c.line(q(p), p*.15, x, p*.03, 1, True)
    c.rect(-1, h*.8, w + 1, h + 1, d, h*.12, .55)
def ang(x, z, back=False):        # canvas x of a point of the blouse
    if back:
        lo, hi = 90, 180
        for _ in range(30): a = (lo + hi)/2; lo, hi = (a, hi) if torso(a, z, loose(z))[0] > x else (lo, a)
        return (180 - a)/90*20
    lo, hi = 0, 90
    for _ in range(30): a = (lo + hi)/2; lo, hi = (a, hi) if torso(a, z, loose(z))[0] < x else (lo, a)
    return a/90*20

def main():
    # ---- blouse: x = degrees/90*20, y = z
    for isl, x0 in (("tfront", -20), ("tback", 0)):
        c = C(isl, (x0, Z1, 20, Z0), BK); f = x0 < 0; c.rect(-21, 108, 21, 95, BKD, 1.6, .7); c.rect(15.5, 140, 21, 94, BKD, 2, .7)
        if f: c.rect(-21, 140, -15.5, 94, BKD, 2, .7)
        for P, s in (([(-17, 121), (-13, 114), (-11, 106)], 1), ([(17, 121), (13, 114), (11, 106)], -1), ([(-7, 108.5), (-6, 105), (-6.4, 100)], 1), ([(7, 108.5), (6, 105), (6.4, 100)], -1), ([(1, 108), (.4, 104), (.8, 100)], 1), ([(-18, 131), (-15, 126), (-14, 121)], 1), ([(18, 131), (15, 126), (14, 121)], -1)): fold(c, P, .9, BKD, BKL, BKX, s)
        c.rect(-21, 109.4, 21, 108.7, BKL, .4, .8)
        if f:
            O = [(ang(x, z), z) for x, z in ((0.01, 120.9), (4.2, 124.0), (8.4, 127.8), (11.0, 131.0))] + [(20, 134), (20, 141)]; I = [(0, 123.6), (ang(2.2, 127.2), 127.2), (ang(4.5, 131.4), 131.4), (11, 135), (12, 141)]; M_ = lambda P: P + [(-x, z) for x, z in P[::-1]]
            c.fill(M_(O), WH); Q = lambda k: [(x - k*.62, z + k*.78) for x, z in O[:4]] + [(20, 134 + k)]
            for s in (1, -1):
                for k in (.9, 2.0): c.line([(s*x, z) for x, z in Q(k)], .55, CO)
            c.fill(M_([(x - .3, z + .5) for x, z in I]), BKX, .2)
            U_ = M_(I); c.clip = c._m([c.px(p) for p in U_], 0, 1); c.fill(U_, BK)       # striped undershirt and skin in the neck
            for z in (123.6, 125.5, 127.4, 129.3): c.line([(-12, z + .5), (0, z - .25), (12, z + .5)], .95, WHL, 0, 1, True)
            c.line([(-12, 130.9), (0, 130.2), (12, 130.9)], .5, BKX, .1); c.fill([(-20, 131.3), (0, 130.5), (20, 131.3), (20, 141), (-20, 141)], SKIN)
            c.ell(0, 131.6, 1.5, 1.6, SKS, .8, .6); c.ell(0, 135.2, 1.1, .9, SKS, .5, .7); c.line([(1.2, 135.2), (5.5, 136.2)], .5, SKL, .2, .8); c.line([(-1.2, 135.2), (-5.5, 136.2)], .5, SKL, .2, .8); c.line([(1.6, 133.9), (6, 134.9)], .35, SKS, .2, .7); c.line([(-1.6, 133.9), (-6, 134.9)], .35, SKS, .2, .7); c.rect(-20, 138.6, 20, 137.5, SKS, .5, .4); c.clip = None
            # chest plate for LOD2, near it lies under the real plate
            T = [(u*pang(ptop(u))/4.5*.96, ptop(u) - .5) for u in np.linspace(-1, 1, 15)] + [(u*pang(pbot(u))/4.5*.96, pbot(u) + .5) for u in np.linspace(1, -1, 15)]
            c.fill(T, GO); c.fill(T[:15] + [(x*.98, z - 3.4) for x, z in T[:15]][::-1], GOL, .7, .9); c.fill([(x*.98, z + 3.2) for x, z in T[15:]] + T[15:][::-1], GOD, .8, .85); c.line(T + [T[0]], .4, GOX); [c.line([(s*4.6, 120.6), (-s*3.6, 110.6)], .8, GOX) or c.line([(s*4.6, 120.8), (-s*3.6, 110.8)], .45, GOL) for s in (1, -1)]
        else:
            E_ = [(0, 117.6), (ang(12.6, 118.6, True), 118.6), (ang(12.9, 126, True), 126), (20, 131.5), (20, 141), (0, 141)]; c.fill(E_, WH); c.rect(-1, 128, 7, 117, WHD, 1.4, .5); x1 = lambda z, k: ang(12.8 - k, z, True)
            for k in (1.3, 2.9): c.line([(-1, 117.9 + k), (x1(118.8 + k, k), 118.5 + k), (x1(126, k), 126), (18.5, 131.8 + k)], .75, CO)
            c.rect(-1, 141, 21, 137.2, WHD, .5, .8)
        c.put()
    # ---- sailor collar: x 0 front tip .. 36 middle of the back along the edge, y 0 neck .. 9 edge
    c = C("collar", (0, 0, 36, 9), WH); c.rect(-1, -1, 37, 1.1, WHD, .5, .9); c.ell(16.5, 3.4, 3.4, 1.4, WHL, .8); c.ell(29, 3.3, 4.6, 1.4, WHL, .9); c.ell(8, 3.8, 2.6, 1, WHL, .7)
    for P in ([(20, 1), (22, 3), (24.2, 5)], [(12, 1), (11, 3), (9.8, 5)], [(33, 1), (33.6, 3), (34, 5)]): c.line(P, .8, WHD, .35, .8, True)
    for y in (6.0, 7.3): c.rect(-1, y, 37, y + .72, CO); c.rect(-1, y + .52, 37, y + .74, COD, .05, .7)
    c.rect(-1, 8.45, 37, 8.62, WHL, .05); c.rect(-1, 8.66, 37, 10, WHX, .05); c.put()
    c = C("sleeve", (-13, -8, 13, 16), BK); c.rect(-14, -9, -8, 17, BKD, 2, .8); c.rect(8, -9, 14, 17, BKD, 2, .8); c.rect(-14, 11.6, 14, 17, BKD, 1, .85); c.ell(-3, 0, 3, 3, BKL, 1.6, .8)
    for P, s in (([(-12, 6), (-8, 9), (-5, 12.4)], 1), ([(12, 6), (8, 9), (5, 12.4)], -1), ([(-10, -2), (-7.5, 2), (-7, 7)], 1), ([(10, -2), (7.8, 2), (7, 7)], -1)): fold(c, P, .85, BKD, BKL, BKX, s)
    c.rect(-14, -9, 14, -5.4, WHD, .2); c.rect(-14, -9, 14, -6, WH, .2); c.put()        # white: collar in LOD2
    c = C("cuff", (0, 0, 32, 5.6), BK); c.k = abs(c.ky); c.rect(-1, 3.9, 33, 7, BKD, .7, .9); c.rect(-1, .3, 33, 1.9, BKL, .6, .9); c.rect(-1, -1, 6, 7, BKD, 1.6, .5); c.rect(26, -1, 33, 7, BKD, 1.6, .5)
    for x in (4, 10, 21, 27): c.line([(x, .6), (x + .8, 2.6), (x + .2, 5)], .42, BKD, .12, .9, True)
    c.rect(-1, .1, 33, .42, BKS, .03); c.rect(-1, 5.1, 33, 5.35, BKS, .03, .7); c.rect(14.3, -1, 17.7, 4.0, BKX, .1); c.rect(14.6, -1, 17.4, 3.8, BKL); c.rect(14.6, 3.5, 17.4, 3.8, BKS); rivet(c, 16, 2.6, .72); c.put()
    c = C("askin", (-13, 12, 13, 30), SKIN); c.rect(-14, 11, -8, 31, SKS, 2, .75); c.rect(8, 11, 14, 31, SKS, 2, .75); c.rect(-14, 11, 14, 20.5, SKS, 1.4, .8); c.ell(-1, 24, 3.5, 4, SKL, 1.4, .8); c.put()
    c = C("strap", (0, 0, 16, 2.6), BR); c.k = abs(c.ky); c.rect(-1, -1, 17, .3, BRL); c.rect(-1, 1.9, 17, 3, BRD, .2); c.rect(-1, .32, 17, .5, BRD, .03, .6); c.put()
    c = C("port", (-4.2, -4.2, 4.2, 4.2), GO); c.ell(0, 0, 4.2, 4.2, GOD); c.ell(-.1, -.15, 4.05, 4.0, GO); c.ell(-.8, -1.0, 3.2, 3.0, GOL, .5, .9); c.ell(0, 0, 3.15, 3.15, GO, .1)
    for i in range(8): rivet(c, 3.55*math.cos(i*math.pi/4 + .39), 3.55*math.sin(i*math.pi/4 + .39), .36)
    c.ell(0, 0, 3.0, 3.0, GOX); c.ell(.1, .12, 2.72, 2.72, GGD); c.ell(.2, .35, 2.3, 2.2, GG, .4); c.ell(.7, 1.0, 1.3, 1.0, hx("#8fb0ba"), .5, .8); c.line([(-2.0, .2), (-1.5, -1.2), (-.3, -1.95)], .5, GGL, .08, 1, True); c.ell(-1.75, .95, .22, .25, GGL, .05); c.put()
    # ---- chest plate: polished brass, two crossed oars as a low relief
    c = C("plate", (-12, 0, 12, 16), GO); c.rect(-13, -1, 13, 5.4, GOL, 2.0, .85); c.rect(-13, 10.5, 13, 17, GOD, 1.8, .9)
    for s in (1, -1): c.ell(s*6.0, 4.4, 3.4, 1.9, GOW, 1.1, .9); c.rect(s*10, -1, s*13, 17, GOD, 1.1, .7)
    c.rect(-.45, -1, .45, 17, GOL, .35, .7); c.line([(-7.5, 12.4), (-3, 13.6), (3, 13.6), (7.5, 12.4)], .7, GOL, .4, .7, True)
    for s in (1, -1):
        a = np.array([s*4.9, 2.6]); b = np.array([-s*3.9, 13.2]); t = (b - a)/np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); L = np.linalg.norm(b - a); q = lambda l, w: tuple(a + t*l + n*w); bl = [q(0, -.9), q(0, .9), q(3.6, 1.25), q(4.8, .42), q(L - .9, .42), q(L - .9, .8), q(L, .8), q(L, -.8), q(L - .9, -.8), q(L - .9, -.42), q(4.8, -.42), q(3.6, -1.25)]
        c.fill([(x + .28, y + .38) for x, y in bl], GOX, .22, .9); c.line(bl + bl[:1], .42, GOX); c.fill(bl, GO); c.fill([(x*1 , y) for x, y in (q(.2, -.6*s), q(.2, .1), q(3.5, .1), q(3.5, -.9*s))], GOL, .15); c.line([q(4.6, -.12*s), q(L - .3, -.12*s)], .34, GOL, .04); c.line([q(.25, 0), q(4.2, 0)], .16, GOD)
    for s in (1, -1): rivet(c, s*10.3, 2.4, .5); rivet(c, s*10.2, 13.0, .5)
    c.line([(-11.9, .35), (11.9, .35)], .9, GOL); c.line([(-11.9, .2), (11.9, .2)], .3, GOW); c.line([(-11, 1.05), (11, 1.05)], .24, GOX, .03); [c.line([(s*11.75, 0), (s*11.75, 16)], .6, GOL) or c.line([(s*11.2, 1), (s*11.2, 15)], .22, GOX, .03) for s in (1, -1)]; c.line([(-11.2, 15.0), (11.2, 15.0)], .24, GOX, .03); c.line([(-12, 15.6), (12, 15.6)], .7, GO); c.put()
    # ---- medicine chest
    def panel(c, x0, y0, x1, y1): c.rect(x0, y0, x1, y1, GO); c.rect(x0, y0, x1, y0 + (y1 - y0)*.38, GOL, .7, .75); c.rect(x0, y1 - (y1 - y0)*.35, x1, y1, GOD, .8, .85)
    def rim(c, w, h, k): c.line([(0, 0), (w, 0), (w, h), (0, h), (0, 0)], k*2, GOL); c.line([(k*1.3, k*1.3), (w - k*1.3, k*1.3), (w - k*1.3, h - k*1.3), (k*1.3, h - k*1.3), (k*1.3, k*1.3)], .26, GOX)
    c = C("box", (0, 0, 22.4, 14.3), GO); panel(c, -1, -1, 24, 5.4); panel(c, -1, 5.4, 24, 16); rim(c, 22.4, 14.3, .7); c.rect(-1, 5.0, 24, 5.9, GOX); c.rect(-1, 5.1, 24, 5.5, GOL)
    for x in (3.6, 8.2, 14.2, 18.8): rivet(c, x, 1.6, .33); rivet(c, x, 12.8, .33)
    c.rect(9.3, 3.7, 13.1, 6.2, GOX); c.rect(9.5, 3.9, 12.9, 6.0, GO); c.rect(9.5, 3.9, 12.9, 4.4, GOW); X = lambda k, e: [(11.2 - k, 5.6), (11.2 + k, 5.6), (11.2 + k, 8.9 - k), (11.2 + 3.1 + e, 8.9 - k), (11.2 + 3.1 + e, 8.9 + k), (11.2 + k, 8.9 + k), (11.2 + k, 12.0 + e), (11.2 - k, 12.0 + e), (11.2 - k, 8.9 + k), (11.2 - 3.1 - e, 8.9 + k), (11.2 - 3.1 - e, 8.9 - k), (11.2 - k, 8.9 - k)]
    c.fill([(x + .25, y + .4) for x, y in X(1.35, .35)], GOX, .25, .9); c.fill(X(1.35, .3), GOX); c.fill(X(1.1, .05), GOL); c.fill([(x + .12, y + .2) for x, y in X(.8, -.25)], GO, .1); c.ell(11.2, 8.9, .5, .5, GOX); c.ell(11.1, 8.8, .32, .32, GOW); c.put()
    c = C("boxs", (0, 0, 8.7, 14.3), GO); panel(c, -1, -1, 10, 5.4); panel(c, -1, 5.4, 10, 16); rim(c, 8.7, 14.3, .6); c.rect(-1, 5.0, 10, 5.9, GOX); c.rect(-1, 5.1, 10, 5.5, GOL); c.put()
    c = C("gold", (0, 0, 10, 10), GOL); c.fill([(-1, -1), (11, -1), (-1, 11)], GOW, 1.5, .7); c.rect(-1, 8.2, 11, 11, GOD, .7, .9); c.rect(8.4, -1, 11, 11, GOD, .6, .8); c.ell(4.6, 4.6, 1.3, 1.3, GOX, .1); c.ell(4.3, 4.3, .9, .9, GOW); c.put()
    c = C("pad", (0, 0, 10, 10), BRD); c.rect(-1, -1, 11, 1, BR); c.put()
    c = C("cord", (0, 0, 24, 4), RP); c.k = abs(c.ky); twist(c, 24, 4, RP, RPD, RPL, RPX, 9); c.put()
    c = C("nrope", (0, 0, 24, 4), BK); c.k = abs(c.ky); twist(c, 24, 4, BK, BKD, BKS, BKX, 9); c.put()

    # ---- headpiece: cloth band and lifebuoy
    c = C("band", (0, 0, 72, 3.2), BK); c.k = abs(c.ky); c.rect(-1, -1, 73, .22, BKS); c.rect(-1, .22, 73, .8, BKL, .25, .9)
    for i, y in enumerate((1.12, 2.02)): Q = [(x, y + .16*math.sin(x/72*4*math.pi + i*1.7)) for x in np.linspace(-1, 73, 40)]; c.line([(x, z - .2) for x, z in Q], .42, BKD, .2, .95); c.line(Q, .17, BKS, .04); c.line([(x, z + .3) for x, z in Q], .42, BKL, .22, .95)
    c.rect(-1, 2.62, 73, 2.95, BKD, .2, .8); c.rect(-1, 2.98, 73, 5, BKS, .04, .8); c.put()
    c = C("ring", (0, 0, 75, 16), WH); c.k = abs(c.ky)
    def tubeshade(x0, x1, d, l, dk): c.rect(x0, 5.4, x1, 10.6, d, 1.5, .95); c.rect(x0, 1.4, x1, 3.4, l, .8, .95); c.rect(x0, 12.6, x1, 14.6, l, .8, .8); c.rect(x0, 9.6, x1, 11.4, dk, 1.2, .45)
    tubeshade(-1, 76, WHD, WHL, WHX); c.rect(29, -1, 46, 17, WHD, 5, .45)
    for i in range(4):
        x = 75*(i*2 + 1)/8; c.rect(x - 4.9, -1, x + 4.9, 17, WHX, .25, .7); c.rect(x - 4.5, -1, x + 4.5, 17, CO); c.clip = c._m([c.px(p) for p in ((x - 4.5, -1), (x + 4.5, -1), (x + 4.5, 17), (x - 4.5, 17))], 0, 1); tubeshade(x - 4.5, x + 4.5, COD, COL, COX); c.clip = None; [c.rect(x + s*4.5 - .16, -1, x + s*4.5 + .16, 17, COX) for s in (1, -1)]
        for s in (0, 1): c.rect(x - 1.1, -1 if not s else 15.2, x + 1.1, .8 if not s else 17, COD, .1)
    c.put()

    # ---- trousers, skirt, belt
    C("under", (0, 0, 1, 1), hx("#1c2a4a")).put(); C("dark", (0, 0, 1, 1), hx("#141b2e")).put()
    c = C("pelvis", (0, 103, 20, 79), WH); c.rect(13, 104, 21, 78, WHD, 2.5, .9); c.rect(-1, 104, 21, 97, WHD, 1, .8); c.rect(-1, 86, 9, 78, WHD, 2, .9); c.line([(.0, 104), (.0, 78)], .5, WHX, .1, .9); c.line([(1.0, 97), (1.0, 88), (.2, 84.5)], .22, WHD, .05, 1, True)
    for P in ([(1.0, 85.5), (4, 87.6), (8, 88.2)], [(1.2, 83.6), (4, 84.4), (8, 84)], [(6, 97), (5.2, 93), (3.6, 90)]): fold(c, P, .6, WHD, WHL, WHX, 0, .8)
    c.ell(5.5, 91, 1.6, 2.6, WHL, .9, .8); c.put()
    c = C("leg", (-20, 92, 20, 46), WH); c.rect(-21, 93, -10.5, 45, WHD, 3, .85); c.rect(13, 93, 21, 45, WHD, 3, .85); c.rect(-21, 94, 21, 80, WHD, 3, .45); c.ell(1, 73, 4.6, 6, WHL, 2, .95); c.ell(0, 61.5, 6, 2.6, WHL, 1.2, .95); c.rect(-21, 56.8, 21, 45, WHD, 1.3, .85)
    for P, s in (([(-13, 84), (-7, 78), (-4, 71)], 1), ([(12, 82), (7, 77), (5, 71)], -1), ([(-15, 70), (-10, 65.5), (-3, 63.8)], 0), ([(15, 71), (10, 66.5), (4, 65)], 0), ([(-10, 60.5), (-4, 58.6), (4, 58.4)], 0), ([(18, 62), (12, 59.4), (7, 59)], 0), ([(-19, 62), (-15, 59.6), (-12, 59.2)], 0), ([(17, 88), (15.5, 80), (16.5, 72)], 1)): fold(c, P, .95, WHD, WHL, WHX, s, .8)
    for x in np.arange(-18, 20, 3.6): c.line([(x, 58.2), (x*1.01 + .3, 55.6), (x, 53)], .5, WHX, .15, .6, True)
    c.rect(-21, 53.1, 21, 52.6, WHX, .1); c.rect(-21, 52.6, 21, 45, WHD); c.rect(-21, 52.2, 21, 50.8, WH, .4); c.put()
    c = C("skirt", (0, 0, 55, 32), BK); c.rect(-1, -1, 56, 5.5, BKD, 1.8, .9); c.rect(-1, 23, 56, 33, BKD, 3, .35)
    for x in (4, 20, 26, 42, 48): c.fill([(x, 3), (x + 1.8, 33), (x - 1.8, 33)], BKL, .9, .75)
    for x in (14.3, 33.0): c.fill([(x - .5, 1), (x + .5, 1), (x + 3.2, 33), (x - 3.2, 33)], BKD, .8, .9); c.fill([(x - .2, 1), (x + .2, 1), (x + .7, 33), (x - .7, 33)], BKX, .1); [c.line([(x + s*.5, 2), (x + s*2.0, 33)], .3, BKS, .08, .85) for s in (1, -1)]
    for x in (8, 23.5, 45): fold(c, [(x, 5), (x + .6, 16), (x + .2, 26)], .8, BKD, BKL, BKX, 1, .6)
    c.rect(-1, 29.6, 56, 30.1, hx("#c9b27a")); c.rect(-1, 31.2, 56, 33, BKS); c.rect(-1, -1, .6, 33, BKS); c.rect(1.5, 3, 1.95, 30.0, hx("#c9b27a")); c.put()
    c = C("sash", (0, 0, 44, 10.8), BK); c.rect(-1, .3, 45, 2.2, BKL, .7, .9); c.rect(-1, 7.4, 45, 12, BKD, 1, .85); c.rect(-1, 5.8, 45, 7.0, BKX, .5, .7)
    for y in (7.9, 9.3): c.line([(-1, y), (12, y + .4), (27, y - .2), (45, y + .3)], .38, BKD, .1, 1, True); c.line([(-1, y - .45), (12, y - .05), (27, y - .65), (45, y - .15)], .3, BKL, .1, .9, True)
    c.rect(-1, -1, 45, .4, BKS); c.rect(-1, 3.0, 45, 6.0, RPX); [c.line([(x, 5.8), (x + 1.4, 3.2)], .95, RP, .05) or c.line([(x + .1, 5.0), (x + 1.0, 3.5)], .35, RPL, .05) for x in np.arange(-1, 46, 1.5)]; c.put()        # the rope is seen in LOD2, near it lies under the real one
    c = C("rope", (0, 0, 44, 4), RP); c.k = abs(c.ky); twist(c, 44, 4, RP, RPD, RPL, RPX, 16); c.put()
    def bottle(c, w, scroll):       # x -9..9 round the ball, y 0 cork .. 10 bottom
        c.rect(-10, -1, 10, 1.1, BRL); c.rect(-10, -1, 10, .35, hx("#c99a66"), .1); c.rect(-10, .9, 10, 1.3, BRD, .1); c.rect(-10, 1.3, 10, 2.4, GGL); c.rect(-10, 1.35, 10, 2.0, RP); c.rect(-10, 1.85, 10, 2.05, RPX); c.rect(-10, 2.1, 10, 11, TE); c.rect(-10, 2.1, 10, 4.5, hx("#7fdccd"), .3); c.rect(-10, 4.45, 10, 4.85, TEW, .05); c.rect(-10, 8.2, 10, 11, TED, .9, .9); c.rect(-10, 4.9, -5, 11, TED, 1, .5); c.rect(5, 4.9, 10, 11, TED, 1, .5); c.ell(.6, 7.0, 3.6, 1.7, TEL, .8)
        glow(c, [(-10, 2.4), (10, 2.4), (10, 11), (-10, 11)], 150)
        if scroll:
            for s in (0, 1): R_ = lambda P: [((x*.80 - y*.60)*1.0 + .3, (x*.60 + y*.80)*.92 + 6.1) for x, y in P]
            B_ = R_([(-2.9, -1.0), (2.9, -1.0), (2.9, 1.0), (-2.9, 1.0)]); c.fill([(x + .2, y + .3) for x, y in B_], TED, .2, .9); c.line(B_ + B_[:1], .4, hx("#7d6b3a")); c.fill(B_, hx("#efe6bd")); c.fill(R_([(-2.9, .3), (2.9, .3), (2.9, 1.0), (-2.9, 1.0)]), hx("#cdbf8a"), .1); [c.line(R_([(s*2.9, -1.1), (s*2.9, 1.1)]), .55, hx("#fff9dc")) for s in (1, -1)]; c.line(R_([(0, -1.05), (0, 1.05)]), .6, CO); glow(c, B_, 40)
        c.line([(-2.5, 3.8), (-3.4, 5.6), (-2.8, 7.6)], .6, TEW, .08, 1, True); [c.ell(x, y, .3, .28, TEW) for x, y in ((2.8, 5.6), (3.3, 7.0), (-5.6, 6.4), (6.6, 6.8))]; c.put()
    bottle(C("flask", (-9, 0, 9, 10), TE), 0, True); bottle(C("vial", (-9, 0, 9, 10), TE), 0, False)
    c = C("fringe", (0, 0, 5, 5), RP); [c.line([(x, -1), (x + .1, 6)], .28, RPD) or c.line([(x + .42, -1), (x + .5, 6)], .26, RPL) for x in np.arange(0, 5, .85)]; c.rect(-1, -1, 6, .8, RPX, .2, .8); c.put()

    # ---- gloves: bandages
    def wraps(c, x0, x1, ys, a, w=1):
        for i, y in enumerate(ys): k = a*(-1)**i; P = [(x0, y + k), ((x0 + x1)/2, y - k*.4), (x1, y + k)]; c.line([(x, z + .5*w) for x, z in P], .8*w, WHD, .25*w, .95, True); c.line([(x, z - .42*w) for x, z in P], .6*w, WHL, .2*w, 1, True); c.line(P, .2*w, WHX, .03, 1, True)
    c = C("fore", (-11, F0, 11, F1), WH); c.rect(-12, F0, -7, F1 + 1, WHD, 1.8, .8); c.rect(7, F0, 12, F1 + 1, WHD, 1.8, .8); wraps(c, -12, 12, (27.4, 30.4, 33.4, 36.4, 39.4, 42.4, 45.4), .75); c.rect(-12, F0 - 1, 12, F0 + .5, WHX); c.put()
    c = C("coil", (-6, 0, 6, 19), RP); c.rect(-7, -1, 7, 20, RPD)
    for w in (4.9, 3.3, 1.7):
        for s in (1, -1): P = [(s*.1, 1.0 + (5 - w)*.75), (s*w*.8, 1.7 + (5 - w)*.75), (s*w, 5.2), (s*w*.72, 9.5), (s*w, 13.8), (s*w*.8, 17.3 - (5 - w)*.75), (s*.1, 18.0 - (5 - w)*.75)]; c.line(P, 1.75, RPX, .05, 1, True); c.line(P, 1.35, RP, .05, 1, True); q = cat(P, 26); [c.line([(q[i][0] - .5, q[i][1] + .45), (q[i][0] + .5, q[i][1] - .45)], .3, RPL, .05) for i in range(0, 25)]
    c.ell(0, 4.6, .7, 2.2, RPX, .1); c.ell(0, 14.4, .7, 2.2, RPX, .1)
    for y in (7.4, 8.8, 10.2, 11.6): c.line([(-6, y + .3), (0, y - .1), (6, y + .3)], 1.5, RPX, 0, 1, True); c.line([(-6, y + .3), (0, y - .1), (6, y + .3)], 1.15, RP, 0, 1, True); [c.line([(x, y + .5), (x + .7, y - .4)], .32, RPL, .04) for x in np.arange(-5.6, 6, 1.0)]
    c.put()
    c = C("fist", (0, -4.2, 360, 4.2), WH); c.k = abs(c.ky); c.rect(290, -5, 361, 5, WHD, .6, .7); c.rect(-1, -5, 20, 5, WHD, .6, .7)
    for x in (30, 58, 86, 114, 142): c.line([(x, -5), (x + 12, 0), (x - 4, 5)], .5, WHD, .15, .9, True); c.line([(x, -5), (x + 12, 0), (x - 4, 5)], .14, WHX, .02, .9, True); c.line([(x + 8, -5), (x + 20, 0), (x + 4, 5)], .4, WHL, .12, .9, True)
    c.rect(185, -5, 285, 5, SKIN); c.rect(190, -5, 225, 5, SKL, .5, .8); c.rect(250, -5, 285, 5, SKS, .5, .8)
    for y in (-1.85, .15, 2.15): c.rect(118, y - .12, 186, y + .12, WHX, .05); c.rect(185, y - .14, 285, y + .14, SKD, .05, .9)
    c.rect(181, -5, 187, 5, WHX); c.rect(172, -5, 181, 5, WHL, .05, .9); c.put()
    c = C("palm", (0, 0, 20, 8), WH); c.rect(-1, -1, 21, 1.4, WHD, .4); [c.line([(-1, y + .5), (10, y), (21, y + .6)], .22, WHX, .03) or c.line([(-1, y + 1), (10, y + .5), (21, y + 1.1)], .5, WHL, .2, .8) for y in (2.2, 4.4, 6.4)]; c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.ell(2, 6, 1.6, 1.6, SKL, .5, .8); c.rect(-1, -1, 7, 3.9, WH); c.rect(-1, 1.7, 7, 1.95, WHX); c.rect(-1, 3.6, 7, 4.1, WHX); c.put()

    # ---- boots
    c = C("boot", (0, BZ0, 17, BZ1), BK); c.rect(11.5, 53, 18, 9, BKD, 2.4, .85); c.rect(2.0, 38, 5.6, 21, BKL, 1.3, .95); c.rect(3.0, 36, 4.0, 24, BKS, .5, .6); c.rect(-1, 40.5, 18, 37.4, BKD, .8, .95)
    for P in ([(-3, 20.6), (1.5, 20.8), (5, 21.8), (8, 23.6)], [(-3, 16.6), (2.5, 16.8), (6, 18.2)], [(20, 23), (15.5, 22.8), (12, 21.8), (9.6, 20)]): c.line([(x, y + .9) for x, y in P], 1.0, BKL, .4, .8, True); c.line(P, 1.0, BKD, .4, .85, True); c.line(P, .2, BKX, .08, .7, True)
    c.line([(8.6, 41), (8.8, 28), (8.6, 12)], .3, BKX, .06, .9, True); c.line([(9.1, 41), (9.3, 28), (9.1, 12)], .22, BKS, .06, .7, True); c.rect(-1, 53, 18, 42.0, BKL); c.rect(-1, 46, 18, 41.4, BK, 1, .9); c.rect(-1, 41.4, 18, 40.6, BKX); c.rect(-1, 42.0, 18, 41.5, BKS); c.put()
    c = C("bcuff", (0, 0, 40, 11.8), BK); c.rect(-1, .4, 41, 3.4, BKL, 1, .95); c.rect(-1, 7.8, 41, 13, BKD, 1.4, .7); c.rect(17, -1, 23, 13, BKD, 2, .5)
    for x in (5.5, 15, 26, 34): fold(c, [(x, 2.2), (x + .7, 6), (x + .2, 9.4)], .7, BKD, BKL, BKX, 1, .55)
    c.rect(-1, -1, 41, .6, BKS); c.rect(-1, 10.8, 41, 11.2, BKS, .05); c.rect(-1, 11.2, 41, 13, BKX); [c.line([(x, 9.9), (x + .7, 9.9)], .16, BKS) for x in np.arange(0, 40, 1.3)]
    st = lambda r: [(10 + r*(1 if i % 2 == 0 else .42)*math.sin(i*math.pi/5), 5.9 - r*(1 if i % 2 == 0 else .42)*math.cos(i*math.pi/5)) for i in range(10)]; c.fill([(x + .15, y + .3) for x, y in st(2.9)], BKX, .15, .9); c.fill(st(2.8), COX); c.fill(st(2.45), CO); c.fill([st(2.45)[i] for i in (9, 0, 1)] + [(10, 5.9)], COL, .15); c.put()
    c = C("foot", (0, 0, 26, 9), BK); c.rect(-1, -1, 28, 2.2, BKL, 1, .9); c.rect(-1, 4.6, 28, 7.2, BKD, 1, .85); c.ell(20.5, 1.7, 3, 1.3, BKS, .6, .85); c.line([(15.4, -.5), (16.4, 3), (15.6, 7.2)], .3, BKX, .06, 1, True); c.line([(15.9, -.5), (16.9, 3), (16.1, 7.2)], .24, BKS, .06, .8, True); c.line([(6.2, .5), (4.4, 3.4), (4.2, 7.2)], .3, BKX, .06, 1, True); c.line([(5.8, .5), (4.0, 3.4), (3.8, 7.2)], .22, BKS, .06, .7, True); c.rect(-1, 7.15, 28, 10, BRD); c.rect(-1, 7.15, 28, 7.5, BRL, .04); c.rect(9.4, 8.3, 12.4, 10, LINE, .2, .7); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g6.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "medic_g6_glow.png"))
    print("PAINTED")

if __name__ == "__main__": main()
