"""Paints mage_g6.png and mage_g6_glow.png for the Deep Water set, grade 6 (Port Mercy). Painting tools from ../g5/paint.py."""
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
NB, ND, NDD, NL, NH = hx("#36496f"), hx("#273553"), hx("#1a2439"), hx("#4d6592"), hx("#7189b8")   # navy silk
CO, CD, CDD, CL = hx("#dc6c6e"), hx("#b34654"), hx("#7c2d3e"), hx("#f29a94")             # coral
FO, FW, FD = hx("#fadedb"), hx("#fff6f2"), hx("#eaa9ab")                                 # foam on cloth
GO, GD, GDD, GL, GW = hx("#d3a044"), hx("#9a6c28"), hx("#5f3f18"), hx("#f1cd74"), hx("#fff0bd")   # polished old gold
SH, SR_, SD, SL = hx("#f3dcc6"), hx("#dda198"), hx("#a9675f"), hx("#fff6ea")             # shell
RP, RPD, RPDD, RPL = hx("#b58c56"), hx("#80592f"), hx("#4d351b"), hx("#dfbd85")          # rope
WB, WD, WDD, WL, WF, WW = hx("#35699b"), hx("#224c76"), hx("#173453"), hx("#5fa3cd"), hx("#c4e8f4"), hx("#f4fdff")   # sea waves
TE, TEL, TED = hx("#4fd6c6"), hx("#c8fff4"), hx("#1c7f82")
TR, TD, TL = hx("#2c3449"), hx("#1e2435"), hx("#434e6c")                                 # leggings
LE, LED, LEL = hx("#6b4630"), hx("#3f281b"), hx("#93674a")                               # leather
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
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(ND, np.uint8)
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
def cloth(c, x0, x1, y0, y1, n, seed, a=.75):        # broad soft folds down the cloth
    r = random.Random(seed); q = (x1 - x0)/n
    for i in range(n):
        x = x0 + (i + .5)*q + r.uniform(-.12, .12)*q; d = r.uniform(-.15, .15)*q
        c.fill([(x - q*.08, y0), (x + q*.10, y0), (x + d + q*.26, y1), (x + d - q*.20, y1)], NL, q*.10, a); c.fill([(x + q*.38, y0), (x + q*.50, y0), (x + d + q*.60, y1), (x + d + q*.38, y1)], ND, q*.10, a)
def ropeline(c, P, w, curve=True):        # twisted rope along a line
    q = cat(P, 14*len(P)) if curve else np.array([(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for a, b in zip(P, P[1:]) for t in np.linspace(0, 1, 40)]); s = SG(c)
    c.line(q, w*1.35, NDD, .05, .8); c.line(q, w, RP); c.line([(x, y - s*w*.2) for x, y in q], w*.35, RPL, .06, .85)
    k = np.array([c.px(p) for p in q]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]/c.k
    for u in np.arange(0, d[-1], w*.85):
        i = min(int(np.searchsorted(d, u)), len(q) - 2); t = nrm(k[i+1] - k[i] + 1e-6); n = np.array((-t[1], t[0])); a, b = k[i] - n*w*c.k*.5 - t*w*c.k*.3, k[i] + n*w*c.k*.5 + t*w*c.k*.3; iv = lambda p: ((p[0] - PAD*S)/c.kx + c.b[0], (p[1] - PAD*S)/c.ky + c.b[1]); c.line([iv(a), iv(b)], w*.2, RPDD, 0, .85)
def sea(c, x, y, L, H, f=1):        # one big breaking wave in coral with a white crest
    T = lambda P, n=8: [(x + f*L*a, y - H*b) for a, b in cat(P, n*len(P))]
    B = [(0, 0), (.20, .10), (.40, .32), (.55, .64), (.73, .92), (.97, 1.0), (1.17, .88), (1.23, .68), (1.14, .56), (1.02, .64), (.92, .58), (.87, .40), (.93, .20), (1.10, .07), (1.40, 0)]
    c.line(T(B), .9, CDD, .05, .9); c.fill(T(B) + [(x + f*L*1.4, y + 9), (x, y + 9)], CO)
    for P, k, w in (([(.22, .02), (.44, .22), (.62, .52), (.78, .76), (.94, .84)], CD, .9), ([(.42, .02), (.60, .22), (.72, .46), (.82, .64)], CL, .8), ([(.62, .02), (.72, .16), (.79, .36)], CD, .8), ([(.02, -.03), (.26, .10), (.46, .34), (.60, .62)], CL, .7)): c.line(T(P), w, k, .06, 1, False, True)
    F = [(.42, .36), (.52, .66), (.68, .94), (.92, 1.10), (1.17, 1.04), (1.33, .82), (1.30, .58), (1.15, .46), (1.05, .56), (1.12, .68), (1.07, .80), (.94, .82), (.80, .78), (.66, .62)]
    c.line(T(F + F[:1]), .8, CDD, .05, .75); c.fill(T(F), FO); c.line(T([(.56, .72), (.72, .96), (.93, 1.04), (1.14, .98), (1.25, .80)]), H*.055, FW, .1, 1); c.line(T([(.66, .66), (.80, .82), (.98, .88)]), H*.04, FD, .1, .9)
def anchor(c, x, y, s, r=0):
    kx = c.ky/c.kx*SG(c); q = math.radians(r); T = lambda P: [(x + s*(a*math.cos(q) - b*math.sin(q))*kx, y + s*(a*math.sin(q) + b*math.cos(q))) for a, b in P]; w = s*.17
    A_ = [T([(0, -.72), (0, .95)]), T([(-.42, -.42), (.42, -.42)]), T([(math.sin(t)*.8, .15 + .8*math.cos(t)) for t in np.linspace(-1.35, 1.35, 14)]), T([(.16*math.cos(t), -.88 + .16*math.sin(t)) for t in np.linspace(0, 6.3, 14)])]
    F_ = [T([(e*.98, .42), (e*.92, -.06), (e*.56, .26)]) for e in (-1, 1)]
    for P in A_: c.line(P, w*1.9, NDD, .1, .6)
    for P in A_: c.line(P, w, GO)
    for P in F_: c.fill(P, GO)
    c.line(T([(-.05, -.68), (-.05, .85)]), w*.35, GL, .02, .95)
def bub(c, x, y, r): k = c.ky/c.kx*SG(c); c.ell(x, y, r*k, r, NH, .05, .75); c.ell(x, y, r*.66*k, r*.66, NL, .05, .9); c.ell(x - r*.3*k, y - r*.3, r*.25*k, r*.25, FW)
def foam(c, n, y0, H, y1, W):        # foam line right across: curls that lean one way
    q = W/n; B = [(0, .0), (.22, .10), (.42, .42), (.56, .80), (.78, 1.0), (.98, .86), (1.0, .62), (.88, .56), (.80, .66), (.72, .50), (.78, .22), (1.0, .0)]; P = []
    for i in range(-1, n + 1): P += [((i + a)*q, y0 - H*b*(1 if i % 2 else .72)) for a, b in cat(B, 60)[:-1]]
    c.line(P, 1.0, CDD, .1, .8); c.fill([(x, y + 1.0) for x, y in P] + [(W + 9, y1 + 2), (-9, y1 + 2)], FD); c.fill(P + [(W + 9, y1 + 2), (-9, y1 + 2)], FO, .1); c.fill([(x + .5, y + H*.55) for x, y in P] + [(W + 9, y1 + 2), (-9, y1 + 2)], FD, .5, .8); c.line([(x, y + .5) for x, y in P], .55, FW, .1, .95)

def main():
    # ---- fitted top; x is the angle / 4.5, on the back the angle itself
    c = C("tfront", (-20, Z1, 20, Z0), NB)
    for s in (-1, 1):
        c.rect(s*21, 143, s*15.5, 98, ND, 2.4, .9); c.ell(s*8.0, 124.6, 4.6, 4.0, NL, 1.6, .95); c.ell(s*7.6, 126.2, 2.2, 1.5, NH, .9, .75); c.ell(s*7.5, 118.0, 5.4, 1.5, ND, 1.0, .9); c.line([(s*2.6, 114), (s*3.4, 107), (s*3.0, 99)], 1.8, NL, .8, .7, True); c.line([(s*13.5, 118), (s*11.8, 109), (s*13.0, 100)], 1.6, NL, .8, .6, True)
    c.line([(0, 126), (0, 117)], 2.0, ND, .9, .85); c.line([(0, 116), (0, 100)], .3, NDD, .05, .8)
    H = [(-20, 131.0), (-15.5, 131.6), (-10, 131.4), (-5.5, 129.6), (-2.2, 126.6), (0, 124.4), (2.2, 126.6), (5.5, 129.6), (10, 131.4), (15.5, 131.6), (20, 131.0)]        # heart-shaped edge, plain silk yoke above it
    c.fill(H + [(21, 143), (-21, 143)], ND); c.ell(-8, 135.0, 5, 1.6, NB, 1.0, .9); c.ell(8, 135.0, 5, 1.6, NB, 1.0, .9); c.line([(x, y - .9) for x, y in H], 1.2, NDD, .5, .7); gold(c, H, .85)
    for s in (-1, 1): gold(c, [(s*9.6, 131.3), (s*9.4, 124), (s*7.4, 115), (s*6.4, 108), (s*7.2, 98)], .62, True)
    c.fill([(0, 126.2), (1.5, 123.6), (0, 119.4), (-1.5, 123.6)], GDD); c.fill([(0, 125.4), (1.0, 123.6), (0, 120.6), (-1.0, 123.6)], GO); c.line([(-.3, 124.6), (-.3, 121.8)], .4, GW, .05)
    c.rect(-21, 143, 21, 138.6, NB, .4); c.line([(-21, 138.3), (21, 138.3)], .5, NDD, .15, .9); c.rect(-21, 143, 21, 141.0, GO); c.rect(-21, 141.9, 21, 141.45, GW, .08); c.line([(-21, 140.9), (21, 140.9)], .25, GDD)
    for s in (-1, 1): gold(c, [(s*2.6, 141.2), (0, 137.4)], .55)
    c.put()
    c = C("tback", (90, Z1, 270, Z0), NB); c.k = abs(c.ky); c.ell(145, 124, 14, 8, NL, 3, .7); c.ell(215, 124, 14, 8, NL, 3, .7); c.rect(88, 143, 104, 98, ND, 3, .8); c.rect(256, 143, 272, 98, ND, 3, .8); c.line([(180, 139), (180, 98)], 1.6, ND, .8, .9); c.line([(180, 139), (180, 98)], .3, NDD, .04, .9); gold(c, [(135, 139), (142, 120), (150, 108), (146, 98)], .6, True); gold(c, [(225, 139), (218, 120), (210, 108), (214, 98)], .6, True); c.rect(88, 143, 272, 141, GO); c.line([(88, 141.5), (272, 141.5)], .3, GW); c.line([(88, 140.9), (272, 140.9)], .25, GDD); c.put()
    c = C("arm", (-13, -5, 13, 30), SKIN); c.rect(-14, -6, -8.5, 31, SKS, 1.8, .85); c.rect(8.5, -6, 14, 31, SKS, 1.8, .85); c.rect(-3, 16, 2, 28, SKL, 1.6, .65); c.rect(-14, -6, 14, 17.5, SKS, 1.4, .8); c.rect(-14, -6, 14, 5, ND); c.put()
    c = C("cap", (-13, 0, 13, 16), NB); c.ell(-1, 7, 4.5, 4.5, NL, 1.5, .95)
    for x in (-8, 4.5, 9): c.line([(x*.8, 0), (x, 13)], 1.2, ND, .45, .85); c.line([(x*.8 + 1.2, 1), (x + 1.3, 12.5)], .6, NH, .25, .65)
    goldfill(c, -14, 13.4, 14, 16.6); c.line([(-14, 13.3), (14, 13.3)], .35, GDD); c.put()

    # ---- cape
    c = C("cape", (0, 0, 56, 24), NB); cloth(c, 0, 56, 3, 24, 8, 21, .95); c.rect(-1, -1, 57, 2.5, ND, 1.2, .8)
    Y_ = [(-1, 4.6), (12, 5.0), (34.5, 9.6), (50, 5.0), (57, 4.6)]; c.fill(Y_ + [(57, -2), (-1, -2)], ND); c.ell(24, 3, 9, 1.8, NB, .9, .9); c.line([(x, y + .6) for x, y in Y_], .9, NDD, .3, .7); gold(c, Y_, .75)
    foam(c, 7, 20.6, 5.2, 25, 56)
    for x, y, r in ((5, 13.4, .75), (7.2, 11.6, .45), (20.6, 13.2, .7), (29, 14.6, .5), (37.5, 13.0, .75), (45.6, 12.6, .5), (52.5, 13.2, .7)): bub(c, x, y, r)
    c.put()
    c = C("capein", (0, 0, 56, 24), CO); [c.line([(x, 2), (x + d, 25)], 2.6, k, 1.0, .85) for x, d, k in ((5, -1, CD), (12, 1, CL), (19, 0, CD), (27, -1, CL), (34, 1, CD), (42, 0, CL), (50, 1, CD))]; c.rect(-1, -1, 57, 6, CDD, 2.5, .6); foam(c, 7, 23.4, 3, 25, 56); c.put()
    # ---- collar: 8 scallops of coral, gold rim; v 0 at the rim
    n = 8; c = C("collar", (0, 0, 32, 9), CO)
    for i in range(n):
        x = (i + .5)*32/n; c.fill([(x - 1.2, -1), (x + 1.0, -1), (x + .4, 10), (x - .4, 10)], CL, .35, .95); c.fill([(x - .7, 0), (x + .1, 0), (x, 6), (x - .2, 6)], FO, .25, .8)
        for e in (-1, 1): c.line([(x + e*2, -1), (x + e*2, 10)], .7, CD, .25, .9)
    for i in range(1, n): c.line([(i*32/n, -1), (i*32/n, 10)], .28, CDD, .04, .95)
    c.rect(-1, 6.5, 33, 10, CD, 1.2, .8); goldfill(c, -1, -.6, 33, 1.15); c.line([(-1, 1.2), (33, 1.2)], .25, GDD); gold(c, [(.4, -1), (.4, 10)], .8); gold(c, [(31.6, -1), (31.6, 10)], .8); c.put()
    c = C("collarb", (0, 0, 32, 9), NB); [c.line([(x, 1), (x, 9)], 1.4, k, .5, .85) for x, k in ((4, NL), (8, ND), (13, NL), (19, ND), (24, NL), (28, ND))]; goldfill(c, -1, -.6, 33, 1.2); c.line([(-1, 1.3), (33, 1.3)], .25, GDD); gold(c, [(.5, -1), (.5, 10)], .9); gold(c, [(31.5, -1), (31.5, 10)], .9); c.put()

    # ---- nautilus: cream chambers, rose shade on the inner side, gold ribs
    c = C("shell", (-11, -11, 11, 11), SH); T = lambda r, t: (r*math.sin(t - S0_), -r*math.cos(t - S0_)); R_ = lambda t: SR*SG_**(t/(2*math.pi) - 1)
    t1 = 2*math.pi; ts = lambda a, b, k: np.linspace(a, b, k)
    c.fill([T(11.5, t) for t in ts(0, t1, 60)], SD); c.fill([T(R_(t), t) for t in ts(-t1*5, t1, 500)][-101:] , SH)
    for turn in range(4):        # from the outer whorl inwards
        a, b = t1*(1 - turn) - t1, t1*(1 - turn); f = SG_**-1; Q = ts(a, b, 80)
        c.fill([T(R_(t), t) for t in Q] + [T(.02, b)], SH); band = lambda lo, hi, col, bl, al: c.fill([T(R_(t)*lo, t) for t in Q] + [T(R_(t)*hi, t) for t in Q[::-1]], col, bl*SG_**-turn, al)
        band(f, .70, SR_, .45, .95); band(.76, .88, SL, .30, .95); band(.95, 1.0, SR_, .2, .8)
        if turn < 3:
            m = (17, 13, 9)[turn]
            for i in range(m):
                t = lerp(a, b, (i + .4)/m); P = [T(R_(t + d)*lerp(f, 1, s), t + d) for s, d in ((0, .16), (.35, .02), (.7, -.03), (1, .06))]; w = .42*SG_**(-turn*.7)
                c.line([(x + .22*w/.4, y + .25*w/.4) for x, y in P], w*1.5, SR_, .12, .9, True); c.line(P, w, SD, .03, .95, True); c.line([(x - .1, y - .14) for x, y in P], w*.45, GL, .03, .9, True)
        c.line([T(R_(t), t) for t in Q], .62*SG_**(-turn*.6), SD, .03, 1); c.line([T(R_(t)*.985, t) for t in Q], .24*SG_**(-turn*.6), GL, .02, .95)
    c.line([T(r, 0) for r in (SR/SG_, SR)], 1.0, GO); c.put()
    c = C("shbk", (0, 0, 6, 1), SR_); c.rect(-1, .5, 7, 2, SD, .2, .9); c.put()
    c = C("shoul", (-10, 0, 10, 13), NB); c.ell(-2, 5, 4.5, 4, NL, 1.5, .95); c.ell(-2.6, 4, 1.8, 2.2, NH, .8, .6); c.rect(5, -1, 11, 14, ND, 1.4, .85); c.rect(-1, 8, 3, 13, ND, 1.4, .5); c.line([(0, -1), (0, 14)], .25, NDD, .04, .7); goldfill(c, -11, 11.2, 11, 13.6); c.line([(-11, 11.1), (11, 11.1)], .3, GDD); gold(c, [(-9.3, -1), (-9.3, 14)], 1.2); gold(c, [(9.3, -1), (9.3, 14)], 1.2); gold(c, [(-10, .6), (10, .6)], .9)
    for x in (-6.8, 6.8): c.ell(x, 9.0, .75, .75, GDD); c.ell(x, 8.9, .55, .55, GO); c.ell(x - .15, 8.7, .22, .22, GW)
    c.put()
    c = C("pearl", (-1, -1, 1, 1), GD); c.ell(0, 0, 1, 1, GO); c.ell(0, 0, .84, .84, CDD, .03); c.ell(0, 0, .77, .77, CO, .03); c.ell(-.06, -.08, .60, .60, CL, .12); c.ell(-.14, -.18, .36, .34, FO, .12); c.ell(-.22, -.28, .15, .13, FW, .02); c.put()

    # ---- long skirt: x 0 front edge .. 46 back, y 0 .. 78
    c = C("skirt", (0, 0, 46, 78), NB); cloth(c, 0, 46, 6, 80, 7, 31, .95); c.rect(-1, -1, 47, 9, NDD, 5, .7)
    ropeline(c, [(1.5, 41), (7, 50), (14, 53.5), (19.5, 50.5), (17.5, 46.5), (14.6, 50), (20, 56), (27, 54.5), (33, 48), (39, 45.5), (47, 44)], 1.25)
    sea(c, 2, 72, 11.5, 20); sea(c, 31, 72, 11, 20); sea(c, 17, 72, 10, 13.5); c.rect(-1, 70.5, 47, 75, CO, .8); c.line([(-1, 71.6), (9, 70.4), (20, 71.8), (32, 70.4), (47, 71.8)], .8, CL, .15, .9, True)
    anchor(c, 7.5, 41.5, 4.6, -8); anchor(c, 38, 38.0, 4.6, 8)
    for x, y, r in ((24, 47, .9), (26, 43.5, .6), (4.4, 57, .7)): bub(c, x, y, r)
    goldfill(c, -1, 74.6, 47, 79); c.line([(-1, 74.4), (47, 74.4)], .4, GDD); gold(c, [(.75, -1), (.75, 79)], 1.4); gold(c, [(45.6, 33), (45.6, 79)], .7); c.put()
    c = C("panel", (-8, 0, 8, 56), NB); cloth(c, -8, 8, 4, 56, 3, 41, .9); c.rect(-9, -1, 9, 13, NDD, 4, .7); ropeline(c, [(-7, 26), (-3.6, 29), (-1.6, 27), (-3.4, 25), (-4, 29.5), (1, 34), (3.4, 40)], .95); anchor(c, 2.9, 27.0, 3.5, 10)
    c.fill([(-9, 46), (9, 46), (9, 57), (-9, 57)], CO, .3); sea(c, -8.4, 47.5, 9.6, 12.5); c.line([(-7, 49.5), (-2, 51), (3, 49.4), (8, 48)], .7, CL, .15, .9, True); c.line([(-4, 52), (0, 52.8), (5, 50.8)], .6, CD, .15, .9, True); bub(c, 5.2, 38.4, .55)
    E_ = lambda d: [(-9, 45 - d), (0, 56.2 - d), (9, 45 - d)]; c.fill(E_(3.4) + [(9, 60), (-9, 60)], GO); c.line(E_(2.3), .9, GW, .3, .85); c.line(E_(.5), 1.0, GD, .3, .9); c.line(E_(3.5), .35, GDD); [gold(c, [(s*7.3, -1), (s*7.3, 47)], .95) for s in (-1, 1)]; c.put()
    c = C("under", (0, 0, 10, 10), CO); [c.fill([(x - .3, 1), (x + .3, 1), (x + .7, 11), (x - .7, 11)], k, .35, .85) for x, k in ((.8, CD), (2.3, CL), (3.9, CD), (5.4, CL), (7.0, CD), (8.6, CL))]; c.rect(-1, -1, 11, 3.2, CDD, 1.6, .85); c.rect(-1, 9.55, 11, 11, GD, .05, .95); c.put()

    # ---- waistband, two rope turns, yoke; x 0 front .. 45 back
    c = C("belt", (0, 0, 45, 15), NB); c.rect(-1, -1, 46, .55, GDD); c.rect(-1, .5, 46, 1.35, GO); c.rect(-1, .7, 46, .95, GW, .05); c.rect(-1, 1.4, 46, 3.6, NB); c.rect(-1, 3.0, 46, 4.0, NDD, .4, .9)
    def turn(y0, y1):
        h = y1 - y0; c.rect(-1, y0, 46, y1, RP); c.rect(-1, y0 + h*.18, 46, y0 + h*.42, RPL, h*.1, .95); c.rect(-1, y1 - h*.25, 46, y1, RPD, h*.12, .95)
        for x in np.arange(-2, 46, 1.5): c.line([(x, y1), (x + .5, y0 + h*.6), (x + 1.3, y0 + h*.35), (x + 1.7, y0)], .26, RPDD, .03, .95, True)
        c.line([(-1, y0), (46, y0)], .25, RPDD); c.line([(-1, y1), (46, y1)], .3, RPDD)
    turn(3.9, 7.0); turn(7.0, 10.3); c.rect(-1, 10.4, 46, 12.0, NDD, .5, .9); c.rect(-1, 13.55, 46, 16, GO); c.rect(-1, 13.8, 46, 14.2, GW, .08); c.rect(-1, 14.6, 46, 16, GD, .1); c.line([(-1, 13.5), (46, 13.5)], .25, GDD); c.put()
    c = C("swag", (0, 0, 40, 4), RP); c.rect(-1, 2.1, 41, 5, RPD, .4, .9); c.rect(-1, .2, 41, 1.4, RPL, .25, .8); [c.line([(x, 5), (x + .7, 2.6), (x + 1.5, -1)], .3, RPDD, .04, .95) for x in np.arange(-2, 41, 1.45)]; c.put()
    c = C("rope", (0, 0, 5, 26), RP); c.rect(.4, -1, 1.8, 27, RPL, .4, .9); c.rect(3.2, -1, 6, 27, RPD, .5, .85); [c.line([(-1, y + 2), (2.5, y + 1), (6, y - .8)], .32, RPDD, .04, .95) for y in np.arange(-2, 14, 1.35)]; c.rect(-1, 14.1, 6, 17.3, LED); c.rect(-1, 14.7, 6, 16.6, LE); c.rect(-1, 15, 6, 15.5, LEL, .1); c.rect(-1, 17.3, 6, 27, RPL); [c.line([(x, 17.4), (x, 27)], .34, k, .04, .95) for x, k in ((.3, RPD), (1.2, RP), (2.1, RPDD), (3.0, RP), (3.8, RPD), (4.7, RPDD))]; c.put()
    c = C("glass", (0, 0, 16, 10), hx("#16414f")); goldfill(c, -1, -.5, 17, 1.2); goldfill(c, -1, 8.8, 17, 10.6); c.line([(-1, 1.25), (17, 1.25)], .22, GDD); c.line([(-1, 8.75), (17, 8.75)], .22, GDD)
    G1, G2 = [(-1, 2.5), (17, 2.5), (17, 5.4), (-1, 5.4)], [(-1, 6.3), (17, 6.3), (17, 8.6), (-1, 8.6)]; c.rect(-1, 1.4, 17, 2.4, hx("#a9d5dc")); c.rect(-1, 2.5, 17, 6.2, TE); c.rect(-1, 5.3, 17, 6.3, TEL, .1); c.fill(G2, TE); c.line([(-1, 2.5), (17, 2.5)], .3, TEL); c.line([(-1, 6.6), (17, 6.6)], .3, TEL, .06)
    for x in (2, 6, 10, 14): c.rect(x - .4, 1.6, x + .5, 8.5, TEL, .25, .8); c.rect(x + 1.5, 1.4, x + 2.5, 8.6, TED, .3, .65)
    glow_poly(c, [(-1, 2.5), (17, 2.5), (17, 8.6), (-1, 8.6)], 225); c.put()
    C("pelvis", (0, 0, 1, 1), TD).put()
    c = C("leg", (-20, 92, 20, 45), TR); c.rect(-21, 93, -11, 44, TD, 2.6, .85); c.rect(11, 93, 21, 44, TD, 2.6, .85); c.rect(-3.5, 60, 2, 44, TL, 1.8, .9); c.rect(-3.5, 88, 2, 68, TL, 2, .8); c.ell(0, 52, 4, 2.6, TL, 1.4, .8); gold(c, [(-21, 67), (-6, 66.4), (0, 61.5), (6, 66.4), (21, 67)], .95); c.put()

    # ---- gloves
    c = C("fore", (-11, F0, 11, F1), NB); c.rect(-12, 24, -6.6, 47, ND, 1.5, .9); c.rect(6.6, 24, 12, 47, ND, 1.5, .9); c.rect(-3, 28, 1.6, 40, NL, 1.1, .95); c.rect(-1.6, 29, .2, 37, NH, .7, .5); c.rect(-12, 24, 12, 26.4, GO); c.rect(-12, 25.2, 12, 25.7, GW, .1); c.line([(-12, 26.5), (12, 26.5)], .28, GDD); gold(c, [(-4.6, 26.4), (0, 32.4), (4.6, 26.4)], .62)
    for P in ([(-12, 36.2), (-6, 38.4), (0, 38.2), (6, 36.4), (12, 38.4)], [(-12, 38.8), (-6, 36.6), (0, 38.2), (6, 38.8), (12, 36.4)]): c.line(P, 1.1, NDD, .1, .8, True); c.line(P, .8, LE, 0, 1, True); c.line([(x, y - .18) for x, y in P], .22, LEL, .03, .9, True)
    c.rect(-12, 39.6, 12, 42.0, LED); c.rect(-12, 39.9, 12, 41.7, LE); c.rect(-12, 40.2, 12, 40.6, LEL, .1); c.put()
    c = C("fist", (0, -4, 360, 4), NB); c.k = abs(c.ky); c.rect(20, -5, 75, 5, NL, .7, .85); c.rect(290, -5, 361, 5, ND, .6, .8); c.rect(98, -5, 282, 5, SKIN); c.rect(205, -5, 282, 5, SKS, .5, .8)
    for y in (-2.9, -.8, 1.1, 3): c.ell(165, y, 26, .45, SKL, .25, .85)
    for y in (-1.75, .15, 2.05): c.rect(70, y - .1, 98, y + .1, NDD, .05, .8); c.rect(98, y - .1, 282, y + .1, SKD, .05, .9)
    c.rect(94, -5, 101, 5, NDD); c.put()
    c = C("palm", (0, 0, 20, 8), NB); c.rect(-1, -1, 21, 1.6, ND, .6, .8); c.put()
    c = C("finger", (0, 0, 6, 8), NB); c.rect(-1, 4, 7, 9, SKIN); c.rect(-1, 6.4, 7, 9, SKL, .6, .7); c.rect(-1, 3.6, 7, 4.2, NDD); c.put()
    c = C("compass", (-1, -1, 1, 1), GD); c.ell(0, 0, .99, .99, GO); c.ell(0, 0, .90, .90, GL, .03); c.ell(0, 0, .82, .82, GDD); c.ell(0, 0, .76, .76, hx("#bfe3dc")); c.ell(-.12, -.18, .5, .42, hx("#e9fbf4"), .15, .9)
    for i in range(8): a = i*math.pi/4; c.line([(.56*math.sin(a), -.56*math.cos(a)), (.70*math.sin(a), -.70*math.cos(a))], .07, GDD)
    c.fill([(.38, -.44), (.11, .09), (-.11, -.09)], CD); c.fill([(-.38, .44), (.11, .09), (-.11, -.09)], NDD); c.ell(0, 0, .09, .09, GO); c.put()
    c = C("pearls", (0, 0, 22, 4), LE); c.rect(-1, -1, 23, .8, LED, .2); c.rect(-1, 3.2, 23, 5, LED, .2)
    for y, o in ((1.2, 0), (2.8, .7)):
        for x in np.arange(-1.4, 23, 1.4): x += o; c.ell(x, y, .74, .82, CDD); c.ell(x, y, .64, .72, CL); c.ell(x - .08, y - .12, .42, .46, FO, .08); c.ell(x - .16, y - .24, .16, .18, FW)
    c.put()

    # ---- boots
    c = C("boot", (0, BZ0, 17, BZ1), TR); c.rect(11, 47, 18, 4, TD, 2.5, .8); c.rect(-1, 47, 3, 24, TL, 1.4, .9); c.rect(-1, 25, 18, 4, TD, 2, .8); c.put()
    c = C("bcuff", (0, 0, 17, 15), NB); c.rect(3, 1, 7, 6, NL, 1.1, .95); c.rect(6, 10, 12, 14, NL, 1.3, .9); c.rect(13, -1, 18, 16, ND, 1.6, .85); goldfill(c, -1, -.6, 18, 1.25); c.line([(-1, 1.3), (18, 1.3)], .24, GDD); c.fill([(-1, 1.2), (1.6, 1.2), (.1, 6.0), (-1, 6.0)], NDD); gold(c, [(1.7, .8), (.2, 6.2)], .6)
    c.rect(-1, 6.6, 18, 9.8, NDD); c.rect(-1, 6.95, 18, 9.4, ND); c.rect(-1, 7.2, 18, 7.9, NH, .2, .8); c.put()
    c = C("foot", (0, 0, 26.4, 10), NB); c.rect(3, 1.5, 12, 5, NL, 1.5, .85); c.rect(-1, 5.6, 27.4, 7.6, ND, .8, .9); c.line([(6.5, 7.6), (7.5, 4), (11, 1.5)], .3, NDD, .06, .8, True); c.line([(15.4, 7.6), (15.0, 4), (15.8, -1)], .3, NDD, .06, .8, True); c.ell(16.8, 2, 1.8, 2, NL, .8, .8)
    Q = [(19.2, 8), (20.4, 5.2), (19.6, 2.8), (18.4, -.5)]; c.line(Q, .8, NDD, .15, .9); c.fill(Q + [(28, -1), (28, 8)], GO); c.fill([(21.2, .6), (25, .8), (25, 2.6), (21.8, 2.8)], GW, .5, .95); c.fill([(20.8, 5.6), (28, 5.2), (28, 8), (20, 8)], GD, .6, .9); c.line([(x + .35, y) for x, y in Q], .3, GL, .04)
    c.rect(-1, 7.6, 27.4, 11, CO); c.rect(-1, 7.75, 27.4, 8.25, CL, .1, .95); c.rect(-1, 9.3, 27.4, 11, CD, .3, .9); c.line([(-1, 7.55), (27.4, 7.55)], .25, NDD); c.put()
    c = C("bshell", (-1, -1, 1, 1), GD); o = (0, .55); A7 = [math.radians(a) for a in (-112, -84, -56, -28, 0, 28, 56, 84, 112)]; c.ell(0, 0, 1.2, 1.2, GO); c.rect(-1, .5, 1, 1, GD, .2, .8)
    for a in A7: c.fill([o, (o[0] + 1.6*math.sin(a - .13), o[1] - 1.6*math.cos(a - .13)), (o[0] + 1.6*math.sin(a + .08), o[1] - 1.6*math.cos(a + .08))], GW, .05, .85)
    for a in A7[:-1]: a += math.radians(14); c.line([o, (o[0] + 1.6*math.sin(a), o[1] - 1.6*math.cos(a))], .07, GDD, .02, .95)
    c.ell(0, .62, .22, .16, GL, .03); c.put()

    # ---- crown: band, moon, waves
    c = C("band", (0, 0, 180, 3), GO); c.k = abs(c.ky); c.rect(-1, .5, 181, 1.4, GW, .2, .9); c.rect(-1, 2.0, 181, 4, GD, .25, .9); c.line([(-1, .1), (181, .1)], .22, GD); c.line([(-1, 2.9), (181, 2.9)], .22, GDD); c.put()
    MO, MS, MSD, ML = hx("#f3e5d2"), hx("#dcc0b6"), hx("#c5a09c"), hx("#fffaf0")
    def moonp(isl, seed, edge):
        c = C(isl, (-1, -1, 1, 1), MO); r = random.Random(seed); c.ell(.22, .30, .55, .5, ML, .22, .95); c.ell(-.2, .1, .5, .55, ML, .25, .6)
        def patch(x, y, s, k, al):
            q = [r.uniform(.72, 1.25) for _ in range(9)]; P = [(x + s*a*math.cos(2*math.pi*i/9), y + s*.8*a*math.sin(2*math.pi*i/9)) for i, a in enumerate(q)]; c.fill(cat(P + P[:1], 60), k, .035, al)
        for x, y, s in ((-.38, -.40, .27), (.05, -.52, .22), (.42, -.22, .20), (-.55, .12, .17), (-.05, -.18, .15), (.50, .28, .11), (-.22, .52, .14)): patch(x, y, s, MS, .9); patch(x + .03, y + .03, s*.55, MSD, .45)
        for x, y, s in ((.18, .28, .085), (-.12, .22, .06), (.30, .58, .075), (.62, .02, .055), (-.62, -.12, .06), (.22, -.74, .06)): c.ell(x, y, s, s, MSD, .015, .8); c.ell(x + s*.2, y + s*.25, s*.72, s*.72, ML, .015, .95)
        for q, k, al, w in ((.97, edge, 1, .09), (.90, FO, .7, .05)): c.line([(q*math.cos(t), q*math.sin(t)) for t in np.linspace(0, 6.3, 60)], w, k, .015, al)
        glow_poly(c, [(1.1*math.cos(t), 1.1*math.sin(t)) for t in np.linspace(0, 6.3, 40)], 46); c.put()
    moonp("moon", 3, hx("#cf9d97")); moonp("moonb", 8, hx("#cf9d97"))
    c = C("moone", (0, 0, 20, 2), hx("#e6c8ba")); c.rect(-1, 1.1, 21, 3, hx("#cf9d97"), .3); c.put()
    # wave: x 0 / 6 outer edge, 3 inner edge; y 0 at the back of the band .. 10 curled tip
    c = C("wave", (0, 0, 6, 10), WB)
    for e in (0, 1):
        X = lambda x: 6 - x if e else x
        c.rect(X(2.3), -1, X(3.05), 11, WDD, .22, .9)
        for x, k, w in ((.9, WL, .20), (1.35, WD, .22), (1.8, WL, .16), (2.2, WD, .2)): c.line([(X(x + .18*math.sin(y*.9)), y) for y in np.linspace(-1, 9.4, 20)], w, k, .05, .95)
        F = [(.18, -1), (.22, 1.5), (.40, 3.2), (.45, 4.6), (.95, 5.2), (.70, 5.9), (1.05, 6.6), (1.65, 7.0), (1.30, 7.6), (1.8, 8.1), (2.6, 8.4), (2.3, 8.9), (3.1, 9.2)]
        P = [(X(x), y) for x, y in cat(F, 80)]; c.line(P, .30, WDD, .05, .7); c.fill(P + [(X(3.1), 11), (X(-1), 11), (X(-1), -1)], WF); c.line([(X(X(x) - .16 if not e else 6 - X(x) - .16), y) for x, y in P] if False else [(x + (.16 if e else -.16), y) for x, y in P], .16, hx("#8cc5e0"), .05, .9); c.rect(X(-.2), 3.4, X(.3), 10.2, WW, .12, .95)
    c.put()
    C("dark", (0, 0, 1, 1), hx("#6b4a28")).put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "mage_g6.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g = g.filter(ImageFilter.GaussianBlur(1.2)); g.convert("RGB").save(os.path.join(HERE, "mage_g6_glow.png"))
    print("PAINTED G6")

if __name__ == "__main__": main()
