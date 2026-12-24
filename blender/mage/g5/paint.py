"""Paints mage_g5.png and mage_g5_glow.png for the Shogun set, grade 5 (Hinokawa). Painting tools from ../g4/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))

SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light"))
SKD = hx("#b06f4e")


mix = lambda a, b, t: tuple(round(x + (y - x)*t) for x, y in zip(a, b))
RE, RD, RDD, RL = hx("#cc2a2e"), hx("#96161f"), hx("#5e0f19"), hx("#e8504c")             # red silk and lacquer
BK, BD, BDD, BL, BH = hx("#3f3c43"), hx("#2c2a30"), hx("#1f1d22"), hx("#5c5963"), hx("#7d7a86")   # black silk
GO, GD, GDD, GL, GW = hx("#d8a03c"), hx("#a26f24"), hx("#6b4517"), hx("#f3cd6c"), hx("#fff0b8")   # polished gold
PA_, PD, PDD, PL = hx("#f1e9da"), hx("#d3c7b4"), hx("#a99b88"), hx("#fffaf0")            # warm white paper
TR, TD, TL = hx("#41332f"), hx("#2b2220"), hx("#5d4942")                                 # leggings
INKR = hx("#c4232a")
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
        c.isl, c.b, c.clip = isl, box, None; x, y, w, h = ISL[isl]; c.w, c.h = w, h
        c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg)
        c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def _m(c, q, blur, al):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(q, fill=round(255*al))
        return c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def cut(c, m): return ImageChops.multiply(m, c.clip) if c.clip else m
    def fill(c, P, col, blur=0, al=1): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c._m([c.px(p) for p in P], blur, al))
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1, curve=False, taper=False):
        q = [c.px(p) for p in P]; q = cat(q, 10*len(q)) if curve else np.array(q, float)
        m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); n = len(q); W = w*c.k
        if taper:
            for i in range(n - 1):
                a = max(1, W*(1 - .8*i/n)); d.line([tuple(q[i]), tuple(q[i+1])], fill=round(255*al), width=round(a))
                d.ellipse((q[i][0]-a/2, q[i][1]-a/2, q[i][0]+a/2, q[i][1]+a/2), fill=round(255*al))
        else:
            d.line([tuple(p) for p in q], fill=round(255*al), width=max(1, round(W)), joint="curve")
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1)))))
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))

GEMS = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(RD, np.uint8)
circ = lambda x, y, r, ry=None, n=36: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
SG = lambda c: 1 if c.ky > 0 else -1
def glow_poly(c, P, v): GEMS.append((c, P, v, 0))
def glow_line(c, P, v, w): GEMS.append((c, P, v, w))
def folds(c, xs, y0, y1, w, seed, D, L_):
    r = random.Random(seed); H = y1 - y0
    for x in xs:
        q = r.uniform(-1, 1)*w*.3; c.fill([(x - w*.12, y0), (x + w*.12, y0), (x + q + w*.32, y1), (x + q - w*.28, y1)], D, w*.13, .6); c.fill([(x + w*.40, y0 + H*.08), (x + w*.5, y0 + H*.08), (x + q + w*.66, y1), (x + q + w*.40, y1)], L_, w*.11, .7)
def gold(c, P, w, curve=False):
    c.line(P, w*1.3, GDD, 0, .9, curve); c.line(P, w, GO, 0, 1, curve); s = SG(c); c.line([(x - .08*w, y - s*.16*w) for x, y in P], w*.34, GL, 0, .95, curve)
def goldfill(c, x0, y0, x1, y1):        # polished gold with a bright band
    c.rect(x0, y0, x1, y1, GO); h = y1 - y0; c.rect(x0, y0 + h*.15, x1, y0 + h*.42, GW, abs(h)*.12, .75); c.rect(x0, y0 + h*.72, x1, y1, GD, abs(h)*.12, .85)
def wave(c, x, y, L, H, f=1, w=.62, slope=0):        # one clean wave: long rise, curled crest, face down into the next trough, one line inside
    k = lambda P, q: c.line([(x + f*L*a, y - H*b + slope*L*a*f) for a, b in P], q, GO, .02, 1, True)
    k([(0, 0), (.28, .08), (.52, .30), (.68, .64), (.86, .93), (1.05, .95), (1.17, .76), (1.10, .57), (.98, .58), (.96, .72)], w); k([(.88, .46), (.92, .26), (1.06, .10), (1.32, 0)], w*.85); k([(.26, -.03), (.50, .10), (.67, .32), (.78, .58)], w*.7)
def moon(c, x, y, r):
    q = np.radians(np.linspace(60, 300, 24)); O = [(x + r*math.cos(a), y + r*math.sin(a)) for a in q]; q2 = np.radians(np.linspace(300, 60, 24)); a0 = O[0]
    I = [(x + r*.5 + .87*r*math.cos(a)*.95 - .0, y + .87*r*math.sin(a)) for a in np.radians(np.linspace(270, 90, 24))]; c.fill(O + I, GO)
def bloom(c, x, y, r, col=GO, hi=GL, rot=0):
    for i in range(5):
        a = math.radians(72*i + rot); u, v = math.sin(a), -math.cos(a); E = [(x + r*(.58*u + .42*math.cos(t)*u - .34*math.sin(t)*v), y + r*(.58*v + .42*math.cos(t)*v + .34*math.sin(t)*u)) for t in np.linspace(0, 2*math.pi, 18)]; c.fill(E, col)
        c.line([(x + r*.2*u, y + r*.2*v), (x + r*.7*u, y + r*.7*v)], r*.12, hi, .02, .8)
    c.ell(x, y, r*.18, r*.18, hi)
def flat(c, P, w, seed=0):        # one flat brush stroke: even thickness, blunt ragged ends, a few dry hairs at the far end
    r = random.Random(seed); Q = np.array([c.px(p) for p in P]); L = np.linalg.norm(Q[-1] - Q[0]); W = w*c.k; closed = L < W*1.5; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-6; N = np.stack([-T[:, 1], T[:, 0]], 1); n = 7
    m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); E = lambda i, s: [tuple(Q[i] + N[i]*W*(k/(n - 1) - .5) + s*T[i]*W*r.uniform(0, .22)) for k in range(n)]
    d.polygon([tuple(p) for p in Q - N*W/2] + E(-1, 1) + [tuple(p) for p in (Q + N*W/2)[::-1]] + E(0, -1)[::-1], fill=255)
    for o in (-.24, .05, .30):
        l = W*r.uniform(.5, 1.1); p = Q[-1] + N[-1]*W*o; d.line([tuple(p - T[-1]*l), tuple(p + T[-1]*W*.4)], fill=40, width=max(2, round(W*.07)))
    c.im.paste(Image.new("RGB", c.im.size, INKR), (0, 0), c.cut(m.filter(ImageFilter.GaussianBlur(1.0))))
def seg(x0, y0, x1, y1): return [(lerp(x0, x1, t), lerp(y0, y1, t)) for t in np.linspace(0, 1, 8)]
CROSS = [((-1.5, 9.6, 1.0, 8.6), (-1.0, 13.6, 1.7, 14.3), (-1.7, 18.4, .9, 17.0)), ((-1.0, 12.4, 1.7, 11.5), (-1.7, 16.0, 1.2, 17.3)), ((-1.7, 8.4, 1.3, 9.5), (-.9, 14.8, 1.7, 13.4), (-1.3, 18.0, 1.5, 18.5)), ((-1.7, 13.2, .9, 12.2), (-1.1, 17.0, 1.7, 16.2))]        # short cross strokes, from the middle of the charm
def silk(c, x0, x1, y0, y1, n, seed, a=.8):        # soft folds across black silk
    r = random.Random(seed)
    for i in range(n):
        y = lerp(y0, y1, (i + .5)/n); q = (y1 - y0)/n; d = [r.uniform(-.35, .35)*q for _ in range(4)]; X = [lerp(x0, x1, t) for t in (0, .33, .67, 1)]
        c.line([(x, y + e) for x, e in zip(X, d)], abs(q)*.34, BL, abs(q)*.12, a, True); c.line([(x, y + e + q*.42) for x, e in zip(X, d)], abs(q)*.26, BD, abs(q)*.1, a, True)

def main():
    # ---- crossed top: black on her right, red on her left; x is the angle / 4.5, on the back the angle itself
    I = [(a/4.5, z) for a, z in LI]; O = [(a/4.5, z) for a, z in LO]; M = [((a + b)/2, (y + z)/2) for (a, y), (b, z) in zip(I, O)]
    c = C("tfront", (-20, Z1, 20, Z0), RE)
    c.rect(14, 143, 21, 98, RD, 2.6, .75); c.ell(8.5, 124, 5, 4, RL, 1.8, .8); c.ell(5, 109.5, 5, 2.4, RL, 1.6, .5)
    for P in ([(16, 131), (10, 121), (3, 111)], [(19.5, 122), (12.5, 114), (6, 107.5)], [(12.5, 134), (8.5, 126), (2.5, 116.5)]):        # clean paper folds beside the lapel
        c.fill([(x, y) for x, y in P] + [(x + 2.1, y - 1.0) for x, y in P[::-1]], RD, .5, .7); c.line(P, .28, RDD, .04, .9); c.line([(x - .35, y + .3) for x, y in P], .3, RL, .08, .9)
    B = [(-21, 143), (0, 143), (-1.5, 124)] + M[6:] + [(-9.8, 98), (-21, 98)]; c.fill(B, BK); c.clip = None
    c.ell(-9, 124, 4.6, 4, BL, 1.8, .85); c.rect(-21, 143, -16, 98, BD, 2.2, .8)
    for P in ([(-17, 132), (-12.5, 121), (-11.5, 108)], [(-19.5, 124), (-15.5, 115), (-13.5, 107)]): c.line(P, .8, BD, .25, .9, True); c.line([(x + .8, y) for x, y in P], .5, BL, .2, .8, True)
    c.fill([(-x, y) for x, y in I[2:6]] + [(4, 121), (0, 116)] + [(-x, y) for x, y in O[2:6]][::-1], RE); gold(c, [(-x, y) for x, y in O[2:6]] + [(-1.5, 117)], .6)
    c.line(M[5:], 5.2, RDD, 1.2, .5); gold(c, [(x + .5, y - .6) for x, y in I[4:]], .6)
    for s in (-1, 1): c.line([(s*x, y - .6) for x, y in O[2:6]], 1.4, BDD, .5, .55)
    V = [(75/4.5, 143), (75/4.5, 140.9), (50/4.5, 139.8), (28/4.5, 135.6), (9/4.5, 131), (0, 128.6)]; V = V + [(-x, y) for x, y in V[-2::-1]]        # white inner collar and the skin above it
    W = [(20, 143), (20, 139.4), (11, 137.2), (6.3, 132.6), (0, 124.8), (-6.3, 132.6), (-11, 137.2), (-20, 139.4), (-20, 143)]
    c.fill(W, PA_); c.line(W[1:-1], .7, PD, .25, .9); c.fill(V, SKIN); c.line(V[1:-1], 1.0, SKS, .4, .8); c.line(V[1:-1], .35, PDD, .05, .9); c.line([(x*1.12, y - .8) for x, y in V[1:-1]], .4, PL, .1, .9)
    c.ell(0, 134.5, 2.2, 1.6, SKL, .8, .6); c.rect(-21, 107.4, 21, 98, BK); silk(c, -21, 21, 107, 99, 3, 3); c.line([(-21, 107.5), (21, 107.5)], .5, BDD, .1, .9); c.put()
    c = C("tback", (90, Z1, 270, Z0), RE); c.k = abs(c.ky); c.rect(88, 120, 272, 98, RD, 3, .55); folds(c, (112, 140, 180, 215, 245), 124, 106, 12, 5, RD, RL)
    c.fill([(88, 143), (272, 143), (272, 124), (225, 120), (180, 118.5), (135, 120), (88, 124)], BK); c.line([(88, 124), (135, 120), (180, 118.5), (225, 120), (272, 124)], .5, BDD, .1, .9); c.line([(88, 134), (135, 129), (180, 127), (225, 129), (272, 134)], 1.6, BL, .7, .8, True); c.line([(180, 139), (180, 119)], .3, BDD, .05, .9)
    c.rect(88, 107.4, 272, 98, BK); silk(c, 88, 272, 107, 99, 3, 4); c.rect(88, 143, 272, 139.4, PA_); c.rect(88, 143, 272, 141, SKIN); c.line([(88, 141), (272, 141)], .3, PDD, .05, .9); c.put()
    c = C("lapel", (0, 0, 6, 26), RE); c.rect(2.6, -1, 7, 27, RD, .5, .6); c.rect(.9, -1, 2.5, 27, RL, .5, .5)
    c.fill([(-1, -1), (7, -1), (7, 18), (-1, 14)], BK); c.fill([(1, -1), (2.6, -1), (2.6, 15), (1, 14)], BL, .4, .8); c.fill([(2.8, -1), (7, -1), (7, 17), (2.8, 15.5)], BD, .3, .7); gold(c, [(.3, -1), (.3, 27)], .75); gold(c, [(5.7, -1), (5.7, 27)], .6); c.put()
    c = C("lapelu", (0, 0, 6, 16), RE); c.rect(2.7, -1, 7, 17, RD, .4, .7); c.rect(.9, -1, 2.5, 17, RL, .5, .6); gold(c, [(5.65, -1), (5.65, 17)], .7); c.line([(.2, -1), (.2, 17)], .3, RDD); c.put()

    c = C("arm", (-13, -5, 13, 30), SKIN); c.rect(-14, -6, -8.5, 31, SKS, 1.8, .85); c.rect(8.5, -6, 14, 31, SKS, 1.8, .85); c.rect(-3, 9, 2, 28, SKL, 1.6, .65); c.rect(-14, -6, 14, 13.5, SKS, 1.4, .8); c.rect(-14, -6, 14, 5, BD); c.put()
    c = C("cap", (-13, 0, 13, 12), BK); c.ell(-1, 5, 5, 3.5, BL, 1.5, .9)
    for x in (-8, -3.5, 3, 8): c.line([(x*.8, 0), (x, 9.5)], .7, BD, .25, .85); c.line([(x*.8 + .8, 1), (x + .8, 9)], .45, BH, .2, .6)
    c.rect(-14, 9.6, 14, 13, RE); c.rect(-14, 9.6, 14, 10.3, RL, .1, .8); c.line([(-14, 9.5), (14, 9.5)], .3, BDD); c.put()

    # ---- paper cape: nine charms, 6.2 wide; red strokes, dots, circles and flames, no writing
    c = C("cape", (0, 0, 56, 24), PA_); q = 56/9
    for i in range(9):
        x0, x1 = i*q, (i + 1)*q; m = (x0 + x1)/2 + .1; c.rect(x0, -1, x1, 25, PA_ if i % 2 else mix(PA_, PL, .5)); c.rect(x0 + .9, 2, x0 + 2.0, 24, PL, .5, .9); c.rect(x1 - 1.5, -1, x1, 25, PD, .5, .85)
        ring = i % 2; lean = (-.18, .15, .1, -.12)[i % 4]; flat(c, seg(m - lean, 10.4 if ring else 5.4, m + lean, 21.4), 1.0, i)
        for j, (a, y, b, z) in enumerate(CROSS[i % 4]): flat(c, seg(m + a, y, m + b, z), .85, 20 + i*5 + j)
        if ring: flat(c, [(m + 1.4*math.sin(t), 7.2 - 1.5*math.cos(t)) for t in np.linspace(math.pi + .95, 3*math.pi + .45, 40)], .7, 90 + i)
        c.line([(x0 + .62, 4.0), (x0 + .62, 22.8), (x1 - .8, 22.8), (x1 - .8, 4.0), (x0 + .62, 4.0)], .2, INKR, .03, .9)
    for i in range(1, 9): c.line([(i*q, -1), (i*q, 25)], .5, hx("#6d5d50"), .05, .95); c.line([(i*q - .5, -1), (i*q - .5, 25)], .5, PDD, .25, .8)
    c.rect(-1, -1, 57, 3.6, PDD, 1.4, .6)
    for i in range(9): x = (i + .5)*q; c.ell(x, 1.9, .55, .8, GDD); c.ell(x, 1.8, .4, .6, GO)
    c.rect(-1, 23.4, 57, 25, PDD, .2, .7); c.put()
    c = C("capein", (0, 0, 56, 24), mix(PD, PA_, .35)); [c.line([(i*q, -1), (i*q, 25)], .8, hx("#75675b"), .2, .9) for i in range(1, 9)]; c.rect(-1, -1, 57, 9, PDD, 3, .5); c.put()
    c = C("gcord", (0, 0, 60, 4), GO); c.rect(-1, 2, 61, 5, GD, .4, .8); [c.line([(x, -1), (x + 1.4, 5)], .4, GDD, .05, .85) for x in np.arange(-1, 61, 1.7)]; [c.line([(x + .8, 0), (x + 1.6, 3)], .35, GW, .1, .8) for x in np.arange(-1, 61, 1.7)]; c.put()

    # ---- crane: four planes round each part, gold on the sharp edges
    def planes(c, w, h, cs):
        for i, k in enumerate(cs): c.rect(i*w/4 - (i == 0), -1, (i + 1)*w/4 + (i == 3), h + 1, k)
    c = C("wing", (0, 0, 8, 14), PA_); planes(c, 8, 14, (PL, PA_, PD, mix(PD, PDD, .4)))
    for x in (0, 4, 8): gold(c, [(x, 2.5), (x, 15)], .75)
    for x, k in ((1, PD), (3, PDD), (2, PDD)): c.line([(2 if x == 2 else x, 0), (2 if x == 2 else (0 if x == 1 else 4), 12)], .16, k, .02, .9)
    goldfill(c, -1, 12.3, 9, 15); c.put()
    c = C("neckp", (0, 0, 6, 14), PA_); planes(c, 6, 14, (PL, PA_, PD, PL)); c.line([(1.5, -1), (1.5, 9)], .15, PDD, 0, .8); c.line([(4.5, -1), (4.5, 9)], .15, PDD, 0, .8); goldfill(c, -1, 10.2, 7, 15); c.line([(-1, 10.1), (7, 10.1)], .3, GDD); c.put()
    c = C("body", (0, 0, 8, 8), PA_); planes(c, 8, 8, (PL, PA_, PD, PDD)); [c.line([(x, -1), (x, 9)], .2, PDD, .02, .8) for x in (0, 2, 4, 6, 8)]; c.put()
    c = C("pad", (0, 0, 15, 13), PA_); c.rect(3.7, -1, 7.5, 14, PL); c.rect(11.3, -1, 16, 14, PD); c.rect(-1, -1, 3.6, 14, PD, .1, .6); [c.line([(x, -1), (x, 14)], .2, PDD, .02, .9) for x in (3.7, 7.5, 11.3)]
    c.line([(3.7, 7), (7.5, 1), (11.3, 7)], .2, PDD, .02, .8); goldfill(c, -1, 10.8, 16, 13.6); c.line([(-1, 10.7), (16, 10.7)], .3, GDD); gold(c, [(.5, -1), (.5, 14)], .8); gold(c, [(14.5, -1), (14.5, 14)], .8); c.put()

    # ---- long skirt: x 0 front edge .. 46 back, y 0 .. 78; twelve panels as in an opened fan
    c = C("skirt", (0, 0, 46, 78), RE); w = 46/12
    for i in range(12):
        x = i*w; c.rect(x, 4, x + w, 79, RL if i % 2 else RD, .5, .45 if i % 2 else .6); c.rect(x + .2, 30, x + 1.1, 79, RL if i % 2 else RD, .3, .6)
        if i: c.line([(x, 2), (x, 79)], .38, RDD, .05, .9)
    c.rect(-1, -1, 47, 34, RD, 6, .7); c.fill([(-1, -1), (-1, 14), (20, 42), (47, 20), (47, -1)], RDD, 3, .45)
    for y, w_ in ((71.9, .6), (70.0, .5)): c.line([(x, y + .55*math.sin(x*2*math.pi/14.2 + 1)) for x in np.arange(-1, 47.5, 1.5)], w_, GO, .02, 1, True)
    wave(c, 2.6, 68.4, 10.4, 13.5); wave(c, 16.6, 68.4, 9.6, 10.5); wave(c, 29.6, 68.4, 10.4, 13.5)
    bloom(c, 18.6, 57.5, 2.1, rot=10); bloom(c, 7.2, 52.5, 1.7, rot=30); bloom(c, 43.4, 62.4, 1.7); moon(c, 31.4, 55.5, 2.2)
    goldfill(c, -1, 73.6, 47, 79); c.line([(-1, 73.4), (47, 73.4)], .4, GDD); gold(c, [(.7, -1), (.7, 79)], 1.35); [c.line([(i*w, 73.6), (i*w, 79)], .3, GDD, .05, .8) for i in range(1, 12)]; c.put()
    c = C("over", (0, 0, 46, 30), RE); folds(c, (9, 17, 26, 35), 0, 24, 6, 31, RD, RL); c.rect(-1, -1, 47, 6, RD, 2, .7); c.line([(-1, 19), (47, 19)], .35, RDD, .05, .95); c.line([(-1, 19.7), (47, 19.7)], .4, RL, .12, .9)
    for i in range(6): wave(c, .6 + i*7.6, 25.6, 5.6, 4.6, 1, .42); (bloom if i % 2 else moon)(c, 4.0 + i*7.6 - 2.0, 21.9, .85)
    goldfill(c, -1, 27.1, 47, 31); c.line([(-1, 27)] + [(47, 27)], .3, GDD); c.put()
    c = C("panel", (-8, 0, 8, 63), RE); folds(c, (-4.6, 0, 4.6), 0, 63, 5, 41, RD, RL); c.rect(-9, -1, 9, 12, RD, 3, .8); wave(c, -6.2, 55.6, 8.0, 11, 1, .5, -.75); c.line([(-6.8, 57.6), (-3, 55.2), (1, 51.6), (6.8, 47.6)], .45, GO, .02, 1, True); moon(c, -3.6, 41, 1.8); bloom(c, 4.2, 35.5, 1.5)
    E_ = lambda d: [(-9, 63.75 - d), (9, 50.25 - d)]; c.fill(E_(4.2) + [(9, 64), (-9, 64)], GO); c.line(E_(3.0), 1.2, GW, .4, .75); c.line(E_(.6), 1.2, GD, .4, .85); c.line(E_(4.3), .35, GDD); [gold(c, [(s*7.3, -1), (s*7.3, 64)], .95) for s in (-1, 1)]; c.put()
    c = C("under", (0, 0, 10, 10), hx("#7a1722")); folds(c, (2, 5, 8), 0, 10, 2.6, 51, RDD, RD); c.rect(-1, 9.4, 11, 11, GD, .1, .9); c.put()

    # ---- sash; x 0 front .. 45 back
    c = C("belt", (0, 0, 45, 15), BK); silk(c, -1, 46, .8, 14.5, 5, 61); c.rect(-1, -1, 46, .8, BDD, .2, .9); c.line([(-1, 5.0), (46, 4.4)], .3, BDD, .05, .9); c.line([(-1, 10.6), (46, 11.2)], .3, BDD, .05, .9); c.rect(-1, 14.3, 46, 16, BDD, .3, .9)
    def rope(P): c.line([(x, y + .35) for x, y in P], 1.5, BDD, .3, .7); c.line(P, 1.15, RDD); c.line(P, .95, RE); c.line([(x, y - .25) for x, y in P], .3, RL, .05, .9)
    rope([(-1, 7.6), (12, 6.2), (30, 7.2), (46, 7.4)]); rope([(-1, 7.0), (12, 9.0), (30, 8.8), (46, 7.8)]); c.put()
    C("pelvis", (0, 0, 1, 1), TD).put()
    c = C("leg", (-20, 92, 20, 45), TR); c.rect(-21, 93, 21, 63, BD, .5, .85); c.rect(-21, 93, -11, 44, TD, 2.6, .85); c.rect(11, 93, 21, 44, TD, 2.6, .85); c.rect(-3.5, 60, 2, 44, TL, 2, .8); c.rect(-3.5, 88, 2, 68, BL, 2, .6); c.ell(0, 52, 4, 2.6, TL, 1.4, .8); gold(c, [(-21, 65), (-6, 64.4), (0, 60.5), (6, 64.4), (21, 65)], .9); c.put()
    # ---- bow: x once round the section, y from the knot to the open end
    c = C("bow", (0, 0, 40, 18), BK); r = random.Random(7)
    for i in range(13): x = i*3.3 + r.uniform(-.5, .5); c.fill([(x, -1), (x + .8, -1), (x + 1.9, 13), (x + .6, 14)], BD, .4, .9); c.fill([(x + 1.5, 1), (x + 2.1, 1), (x + 3.0, 15), (x + 2.0, 15)], BH if i % 2 else BL, .4, .75)
    c.rect(-1, -1, 41, 2.6, BDD, 1.1, .8); c.rect(-1, 16.2, 41, 19, BL, .5, .9); c.line([(-1, 17.6), (41, 17.6)], .5, BH, .1, .9); c.put()
    c = C("bowin", (-1, -1, 1, 1), BDD); c.ell(0, 0, 1.3, 1.3, BD); c.ell(0, .1, .62, .62, BDD, .15); c.put()
    c = C("knot", (0, 0, 20, 7), BK); [c.line([(x, -1), (x + .4, 8)], .8, k, .25, .85) for x, k in ((2, BD), (4, BL), (6.5, BH), (9, BD), (12, BL), (15, BD), (18, BL))]; c.rect(-1, -1, 21, .8, BDD, .3, .8); c.rect(-1, 6.2, 21, 8, BDD, .3, .8); c.put()
    c = C("tail", (0, 0, 20, 42), BK); c.rect(0, -1, 5, 43, BL, .4, .75); c.rect(5, -1, 10, 43, BD, .3, .5); c.line([(5, -1), (5, 43)], .4, BH, .1, .9); c.line([(2.6, -1), (2.2, 43)], .5, BK, .2, .9); c.line([(7.6, -1), (8, 43)], .5, BL, .2, .8); c.rect(-1, -1, 21, 7, BDD, 2.5, .8); goldfill(c, -1, 37.4, 21, 43); c.line([(-1, 37.2), (21, 37.2)], .45, GDD); c.put()
    c = C("rope", (0, 0, 4, 26), RE); [c.line([(-1, y), (5, y + 2)], .4, RDD, .06, .8) for y in np.arange(-2, 14, 1.4)]; c.rect(-1, 14.2, 5, 17.2, GO); c.rect(-1, 14.8, 5, 15.6, GW, .2, .8); c.rect(-1, 16.5, 5, 17.3, GD, .1, .9); [c.line([(x, 17.4), (x, 27)], .28, k, .05, .9) for x, k in ((.4, RD), (1.2, RL), (2, RDD), (2.8, RL), (3.5, RD))]; c.put()

    # ---- gloves
    c = C("fore", (-11, F0, 11, F1), BK); c.rect(-12, 24, -6.6, 47, BD, 1.5, .8); c.rect(6.6, 24, 12, 47, BD, 1.5, .8); c.rect(-3, 28, 1.6, 42, BL, 1.2, .9); c.rect(-12, 24, 12, 26.3, RE); c.line([(-12, 26.4), (12, 26.4)], .25, BDD)
    def cord(P): c.line([(x, y + .25) for x, y in P], 1.2, BDD, .2, .7); c.line(P, .95, RDD); c.line(P, .78, RE); c.line([(x, y - .2) for x, y in P], .24, RL, .04, .9)
    cord([(-12, 27.8), (12, 27.8)])
    for y in (28.2, 34.8):
        for x in (-11, 0): cord([(x, y), (x + 11, y + 6.6)]); cord([(x + 11, y), (x, y + 6.6)])
    for y in (42.4, 43.6, 44.8): cord([(-12, y), (12, y)])
    c.put()
    c = C("fist", (0, -4, 360, 4), BK); c.k = abs(c.ky); c.rect(20, -5, 75, 5, BL, .7, .8); c.rect(290, -5, 361, 5, BD, .6, .7); c.rect(98, -5, 282, 5, SKIN); c.rect(205, -5, 282, 5, SKS, .5, .8)
    for y in (-2.9, -.8, 1.1, 3): c.ell(165, y, 26, .45, SKL, .25, .85)
    for y in (-1.75, .15, 2.05): c.rect(70, y - .1, 98, y + .1, BDD, .05, .8); c.rect(98, y - .1, 282, y + .1, SKD, .05, .9)
    c.rect(94, -5, 102, 5, RD); c.rect(95.5, -5, 99, 5, RL); c.put()
    c = C("palm", (0, 0, 20, 8), BK); c.rect(-1, -1, 21, 1.6, BD, .6, .8); c.put()
    c = C("finger", (0, 0, 6, 8), BK); c.rect(-1, 4, 7, 9, SKIN); c.rect(-1, 6.4, 7, 9, SKL, .6, .7); c.rect(-1, 3.6, 7, 4.3, RD); c.rect(-1, 3.75, 7, 4.05, RL); c.put()
    c = C("bell", (0, 0, 10, 6), GO); c.rect(-1, -1, 11, 1.4, GD, .5, .7); c.rect(-1, 1.4, 11, 2.5, GW, .4, .85); c.rect(-1, 4.4, 11, 7, GD, .6, .9); c.line([(-1, 3.1), (11, 3.1)], .3, GDD); [(c.ell(x, 4.1, .45, .45, hx("#2e1c0c")), c.line([(x, 4.1), (x, 5.6)], .25, hx("#2e1c0c"))) for x in (0, 2.5, 5, 7.5, 10)]; c.put()

    # ---- boots
    c = C("boot", (0, BZ0, 17, BZ1), TR); c.rect(11, 47, 18, 4, TD, 2.5, .8); c.rect(-1, 47, 3, 24, TL, 1.4, .8); c.rect(-1, 25, 18, 4, TD, 2, .8); c.put()
    c = C("bcuff", (0, 0, 17, 15), BK); c.rect(2, 1, 6, 6, BL, 1.2, .9); c.rect(7, 9, 12, 14, BL, 1.5, .8); c.rect(13, -1, 18, 16, BD, 1.6, .8); c.rect(-1, -1, 18, .9, RE); c.rect(-1, -.2, 18, .3, RL, .1, .8); c.line([(-1, 1.0), (18, 1.0)], .22, BDD); c.line([(-.2, .5), (1.5, .8), (.5, 6.4)], .6, RDD); c.line([(-.2, .5), (1.5, .8), (.5, 6.4)], .4, RE)
    c.rect(-1, 6.6, 18, 9.8, RDD); c.rect(-1, 6.9, 18, 9.5, RE); c.rect(-1, 7.2, 18, 7.9, RL, .15, .9); [c.line([(x, 6.8), (x + 1, 9.6)], .22, RDD, .05, .8) for x in np.arange(-1, 18, 1.3)]; c.put()
    c = C("foot", (0, 0, 26.4, 10), BK); c.rect(3, 1.5, 12, 5, BL, 1.6, .8); c.rect(17, .5, 25, 3.4, BH, 1.4, .75); c.rect(-1, 5.6, 27.4, 7.6, BD, .8, .9); c.line([(6.5, 7.6), (7.5, 4), (11, 1.5)], .3, BDD, .06, .8, True)
    for k, w in ((RDD, 1.5), (RE, 1.1), (RL, .35)): c.line([(13.4, 7.4), (16, 4.6), (19.6, 1.3), (22, -.6)], w, k, .05, 1, True)
    c.rect(-1, 7.6, 27.4, 11, RE); c.rect(-1, 7.75, 27.4, 8.2, RL, .1, .95); c.rect(-1, 9.3, 27.4, 11, RD, .3, .9); c.line([(-1, 7.55), (27.4, 7.55)], .22, BDD); c.put()
    c = C("bloss", (-1, -1, 1, 1), GD); bloom(c, 0, 0, 1.0, GO, GW); [c.line([(0, 0), (.62*math.sin(math.radians(36 + 72*i)), -.62*math.cos(math.radians(36 + 72*i)))], .07, GDD, .02, .9) for i in range(5)]; c.ell(0, 0, .2, .2, GW); c.ell(0, .02, .1, .1, GD); c.put()

    # ---- crown
    c = C("band", (0, 0, 180, 3), GO); c.k = abs(c.ky); c.rect(-1, .5, 181, 1.4, GW, .2, .9); c.rect(-1, 2.0, 181, 4, GD, .25, .9); c.line([(-1, .1), (181, .1)], .22, GD); c.line([(-1, 2.9), (181, 2.9)], .22, GDD); c.put()
    c = C("chev", (0, 0, 6, 4), GO); c.rect(-1, -1, 7, 2, GL); c.rect(-1, 2, 7, 5, GD, .1, .8); c.line([(-1, 2), (7, 2)], .35, GW); c.put()
    c = C("post", (0, 0, 8, 26), RE)
    for i, k in enumerate((RL, RE, RD, RE)): c.rect(2*i - (i == 0), -1, 2*i + 2 + (i == 3), 27, k, .05, .8)
    c.rect(-1, 24, 9, 27, RDD, .8, .7); c.rect(-1, -1, 9, 7.9, BD); [c.rect(2*i, -1, 2*i + 2, 7.9, k, .05) for i, k in enumerate((BL, BK, BD, BK))]; c.rect(-1, 6.7, 9, 7.9, GO); c.rect(-1, 6.9, 9, 7.3, GW, .1, .8); c.rect(-1, 7.9, 9, 9, RDD, .4, .8); c.put()
    def beam(isl, cs, edge):        # four long sides: 0-1 back.. as the corners of box() run
        c = C(isl, (0, 0, 8, 26), cs[0]); [c.rect(2*i - (i == 0), -1, 2*i + 2 + (i == 3), 27, k, .03) for i, k in enumerate(cs)]; [c.line([(x, -1), (x, 27)], .22, edge, .04, .9) for x in (0, 2, 4, 6, 8)]; return c
    beam("btop", (BL, BK, BD, BK), BH).put(); beam("bred", (RE, RE, RD, RE), RL).put(); beam("blow", (RL, RE, RD, RE), RL).put()
    YE, YL, YD = hx("#ffd350"), hx("#fff3b0"), hx("#f0a52c")
    c = C("lantern", (0, 0, 14, 10), YE); c.rect(-1, 3, 15, 7, YL, 1.2, .9); [c.line([(x, 1.6), (x, 8.4)], .22, YD, .05, .8) for x in range(0, 15, 1)]; c.rect(-1, -1, 15, 1.2, GD); c.rect(-1, 8.6, 15, 11, GD); c.line([(-1, 1.4), (15, 1.4)], .3, GDD); c.line([(-1, 8.6), (15, 8.6)], .3, GDD); glow_poly(c, [(-1, 1.6), (15, 1.6), (15, 8.4), (-1, 8.4)], 255); c.put()
    c = C("hcord", (0, 0, 4, 36), BK); [c.line([(-1, y), (5, y + 2)], .45, BH, .08, .7) for y in np.arange(-2, 26, 1.8)]; c.rect(-1, 25.4, 5, 28.6, GO); c.rect(-1, 26, 5, 26.9, GW, .2, .8); c.rect(-1, 27.8, 5, 28.6, GD, .1, .9); [c.line([(x, 28.7), (x, 37)], .3, k, .06, .9) for x, k in ((.4, BD), (1.2, BL), (2, BDD), (2.8, BH), (3.5, BD))]; c.put()
    C("dark", (0, 0, 1, 1), hx("#6b4a28")).put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "mage_g5.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "mage_g5_glow.png"))
    print("PAINTED G5")

if __name__ == "__main__": main()
