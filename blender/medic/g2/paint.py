"""Paints medic_g2.png and medic_g2_glow.png. Each island is drawn in its own centimetre space; canvas code from ../g1/paint.py, bronze and cloth colours from ../../warrior/g2/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip()); SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#b06f4e")
PL, PLD, PLL, PLS, PLX = hx("#51473e"), hx("#2b2521"), hx("#7c6e60"), hx("#ab9b87"), hx("#d3c4ab")        # dark bronze plates
LE, LED, LEL, LES = hx("#573a2b"), hx("#33211a"), hx("#7d5640"), hx("#a17a5c")        # dark brown leather
CG, CGD, CGL, CGS = hx("#4d4e4b"), hx("#2b2c2b"), hx("#6f716b"), hx("#92938a"); RUST = hx("#664a3b"); MZ, MZD = hx("#86dcb0"), hx("#1f3d33")        # torn cloth, maze
GOLD, GD, GL, GLL = hx("#bd8450"), hx("#744627"), hx("#ecb77e"), hx("#ffe3b8"); LINE = hx("#15100d"); GR, GRD, GRM, GRL = hx("#7fe8b0"), hx("#2f8f68"), hx("#53c791"), hx("#b6f7d2"); S = 3; PAD = 8
def cat(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)
class C:
    def __init__(c, isl, box, bg):          # box: left, top, right, bottom in the island's own units (top may be larger than bottom)
        c.isl, c.b, c.clip = isl, box, None; x, y, w, h = ISL[isl]; c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg); c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def _m(c, q, blur, al):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(q, fill=round(255*al)); return c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def cut(c, m): return ImageChops.multiply(m, c.clip) if c.clip else m
    def only(c, P): c.clip = None; c.clip = c._m([c.px(p) for p in P], 0, 1) if P else None
    def raw(c, q, col, blur=0, al=1): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c._m(q, blur, al))
    def fill(c, P, col, blur=0, al=1): c.raw([c.px(p) for p in P], col, blur, al)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1, curve=False, taper=False):
        q = [c.px(p) for p in P]; q = cat(q, 12*len(q)) if curve else np.array(q, float); m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); n = len(q); W = w*c.k
        if taper:
            for i in range(n - 1): a = max(1, W*(1 - .8*i/n)); d.line([tuple(q[i]), tuple(q[i+1])], fill=round(255*al), width=round(a)); d.ellipse((q[i][0]-a/2, q[i][1]-a/2, q[i][0]+a/2, q[i][1]+a/2), fill=round(255*al))
        else: d.line([tuple(p) for p in q], fill=round(255*al), width=max(1, round(W)), joint="curve")
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1)))))
    def gold(c, P, w, curve=False, taper=False):       # a gold trim: dark edge, gold, light on top
        c.line(P, w + .35, LINE, 0, .9, curve, taper); c.line(P, w, GOLD, 0, 1, curve, taper); up = .16*w*np.sign(c.ky); Q = [(p[0] - .06*w, p[1] - abs(up)*(1 if c.ky > 0 else -1)) for p in P]; c.line(Q, w*.36, GL, 0, .95, curve, taper)
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(PL, np.uint8)
circ = lambda x, y, r, ry=None, n=48: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
closed = lambda P: list(P) + list(P[:2]); SG = lambda c: 1 if c.ky > 0 else -1
def glow(c, P, v): GEMS.append((c, P, v, 0))
def glowline(c, P, w): P = [tuple(p) for p in cat(P, 30)]; c.line(P, w*2.4, MZD, w*.3, .85); c.line(P, w, GR); c.line(P, w*.4, GRL); GEMS.append((c, P, 255, w))
def rivet(c, x, y, r=.45): c.ell(x, y, r*1.35, r*1.35, LINE); c.ell(x, y, r, r, GOLD); c.ell(x - r*.25, y - r*.3*SG(c), r*.5, r*.45, GLL)
def buckle(c, x, y, w, h, t=.45): c.gold([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (x - w, y - h), (x, y - h)], t); c.line([(x - w, y), (x + w*.5, y)], t*.7, GL)
def cog(c, x, y, r, n=8, hole=.45, spokes=0, al=PLD):        # painted gear
    def out(k): return [(x + r*k*q*math.sin(2*math.pi*(i + d)/n), y + r*k*q*math.cos(2*math.pi*(i + d)/n)) for i in range(n) for d, q in ((-.3, .8), (-.19, 1), (.19, 1), (.3, .8))]
    s = SG(c); c.fill([(a, b + s*r*.1) for a, b in out(1.14)], LINE, r*.03, .95); c.fill(out(1), GD); c.fill([(a - r*.03, b - s*r*.06) for a, b in out(.95)], GOLD); c.line(circ(x, y, r*.68)[24:47], r*.1, GL, r*.03, .95); c.line(circ(x, y, r*.7)[2:22] if s > 0 else circ(x, y, r*.7)[26:46], r*.08, GD, r*.03, .7)
    c.ell(x, y, r*hole*1.14, r*hole*1.14, LINE); c.ell(x, y, r*hole, r*hole, al)
    for i in range(spokes): t = 2*math.pi*i/spokes; c.line([(x, y), (x + r*hole*math.sin(t), y + r*hole*math.cos(t))], r*.12, GOLD)
    q = .2 if spokes else hole*.5; c.ell(x, y, r*q*1.25, r*q*1.25, LINE); c.ell(x, y, r*q, r*q, GOLD); c.ell(x - r*q*.25, y - s*r*q*.3, r*q*.5, r*q*.45, GLL)
def scratch(c, n, ln, seed):
    r = random.Random(seed); b = c.b
    for i in range(n): x, y, q, l = r.uniform(b[0], b[2]), r.uniform(b[1], b[3]), r.uniform(-.9, .9), ln*r.uniform(.4, 1); c.line([(x, y), (x + l*math.sin(q), y + l*math.cos(q))], 1.0*S/c.k, r.choice((PLS, PLD, PLS)), 0, .5)
def folds(c, xs, y0, y1, w, seed):        # hanging folds: dark valleys, light ridges
    r = random.Random(seed); D = y1 - y0
    for x in xs: q = r.uniform(-1, 1)*w*.4; c.fill([(x - w*.12, y0), (x + w*.12, y0), (x + q + w*.34, y1), (x + q - w*.3, y1)], CGD, w*.1, .75); c.fill([(x + w*.42, y0 + D*.1), (x + w*.52, y0 + D*.1), (x + q + w*.68, y1), (x + q + w*.42, y1)], CGL, w*.08, .9); c.fill([(x + w*.46, y0 + D*.3), (x + w*.5, y0 + D*.3), (x + q + w*.6, y1), (x + q + w*.5, y1)], CGS, w*.05, .6)
def meander(c, P, w):        # greek key in a band of width w; the band lies on the left of the way P (y down)
    P = [np.array(p, float) for p in P]; N = []
    for a, b in zip(P, P[1:]): t = nrm(b - a); N.append((t, np.array([t[1], -t[0]])))
    def off(d):
        O = [P[0] + N[0][1]*d]
        for i in range(1, len(P) - 1): n = nrm(N[i-1][1] + N[i][1]); O.append(P[i] + n*d/n.dot(N[i][1]))
        return O + [P[-1] + N[-1][1]*d]
    c.fill(off(-.1) + off(w + .1)[::-1], MZD, .05, .95)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        t, n = N[i]; L = np.linalg.norm(b - a); k0 = w*.75 if i else 0; k1 = w*.75 if i < len(P) - 2 else 0
        if L < w*2: k0 = k1 = 0
        m = max(1, round((L - k0 - k1)/(w*.92))); q = (L - k0 - k1)/m
        for j in range(m): Q = [(0, .22), (0, .8), (.74, .8), (.74, .36), (.36, .36), (.36, .58)]; c.line([tuple(a + t*(k0 + (j + x + .08)*q) + n*w*y) for x, y in Q], w*.115, MZ)
        c.line([tuple(a + t*0 + n*w*.22), tuple(b + n*w*.22)], w*.1, MZ)
    c.line(off(w*.02), w*.13, MZ); c.line(off(w*1.0), w*.13, MZ)
def plate(c, x, y, rx, ry): c.ell(x, y, rx, ry, PLL, min(rx, ry)*.35, .95); c.ell(x - rx*.15, y - SG(c)*ry*.3, rx*.6, ry*.42, PLS, min(rx, ry)*.25, .85); c.ell(x - rx*.25, y - SG(c)*ry*.45, rx*.28, ry*.16, PLX, min(rx, ry)*.1, .7)
def grain(c, xs, y0, y1, col=LES, w=.25): [c.line([(x, y0), (x + .3, y1)], w, col, .06, .5) for x in xs]
def main():
    t = lambda x, z: (math.degrees(math.asin(max(-1, min(1, (abs(x)/smooth(TOR, z)))) ** (1/.92)))/90*20*(1 if x >= 0 else -1), z)
    hang = lambda z, k: [(x, z - k*max(0, 1 - abs(x)/20*90/42)) for x in np.linspace(-21, 21, 43)]
    # ---- front: x = degrees/90*20 round the body, y = height in cm
    c = C("tfront", (-20, Z1, 20, Z0), CG); c.rect(-21, 140, 21, 137, SKIN); c.rect(-5.6, 140, 5.6, 134.6, SKIN); c.ell(0, 134.9, .8, 1.0, SKD, .5, .6)
    c.fill([(-5.7, 134.8), (0, 132.6), (5.7, 134.8), (21, 134.8), (21, 128), (-21, 128), (-21, 134.8)], CG, .1); c.rect(-21, 132.4, 21, 131, CGD, .5, .8); c.gold([(-6, 135), (0, 132.4), (6, 135)], .6)
    low = hang(107.35, 2.6); c.fill([(-21, 131.5), (21, 131.5)] + low[::-1], PL)
    for s in (-1, 1):
        c.rect(s*21, 132, s*14, 100, PLD, 1.8, .75); plate(c, s*9.4, 123.5, 4.4, 5.0); c.ell(s*8.5, 111.5, 4.5, 1.8, PLL, 1.0, .75); c.line([(s*13.6, 130), (s*14.2, 121), (s*12.4, 112)], .28, LINE, .04, .9, True); c.line([(s*13.9, 130), (s*14.5, 121), (s*12.7, 112)], .2, PLS, .04, .7, True)
        for w, k in ((3.3, LINE), (2.8, LE), (1.0, LEL)): c.line([(s*9.8, 133), (s*10.4, 127.4)], w, k)        # straps over the plate with a round knob
        buckle(c, s*10.0, 131.0, 1.2, .9, .4); c.ell(s*10.6, 126.8, 1.9, 1.9, LINE); c.ell(s*10.6, 126.8, 1.6, 1.6, GOLD); c.ell(s*10.6, 126.8, .95, .95, GD); c.ell(s*10.3, 127.2, .6, .6, GLL, .1); c.gold([(s*17.6, 130.6), (s*16.4, 122), (s*17.8, 113), (s*19.6, 108.5)], .8, True)
    c.gold([(-21, 130.7), (-8, 130.7), (0, 128.6), (8, 130.7), (21, 130.7)], 1.0); c.gold([(x, z + .7) for x, z in low], 1.2); scratch(c, 16, 2.4, 3); c.ell(0, 119.2, 8.0, 7.7, PLD, .8, .65)
    c.fill([(x, z - .2) for x, z in low] + [(21, 95), (-21, 95)], LE); c.fill([(x, z) for x, z in low] + [(x, z - 1.8) for x, z in low[::-1]], LED, .5, .95)
    V = [(-9.5, 104.6), (-7.5, 102.6), (0, 99.0), (7.5, 102.6), (9.5, 104.6)]; c.fill([(-9.5, 107)] + V + [(9.5, 107)], PL); c.fill([(-6, 105.4), (6, 105.4), (4, 102.8), (0, 101), (-4, 102.8)], PLL, .6, .9); c.rect(-9, 107, 9, 104.9, PLD, .6, .7); c.gold(V, .85); [rivet(c, x, 103.9, .42) for x in (-6.2, 6.2)]
    for x in (-14.5, 14.5): c.gold([(x, 107), (x*.97, 95)], .55)
    for x in (-18, -11.5, 11.5, 18): c.rect(x - .9, 105, x + .9, 95, LEL, .6, .8)
    c.put()
    # ---- back, mirrored: 0 = spine
    c = C("tback", (0, Z1, 20, Z0), CG); c.rect(-1, 140, 21, 137, SKIN); c.rect(-1, 132.4, 21, 131, CGD, .5, .8); c.rect(-1, 131.5, 21, 107.3, PL); c.rect(16, 132, 21, 100, PLD, 1.8, .7); plate(c, 11, 124, 4.6, 5.2); c.ell(11, 111.6, 4.5, 1.8, PLL, 1, .8); c.line([(14.6, 130), (14.2, 118), (12.6, 110)], .3, LINE, .05, .9, True)
    for w, k in ((3.3, LINE), (2.8, LE), (1.0, LEL)): c.line([(10.2, 133), (10.6, 127.4)], w, k)
    c.ell(10.8, 126.8, 1.9, 1.9, LINE); c.ell(10.8, 126.8, 1.6, 1.6, GOLD); c.ell(10.5, 127.2, .7, .7, GLL, .1); c.gold([(-1, 130.7), (21, 130.7)], 1.0); c.gold([(-1, 108.8), (6, 108.3), (21, 108.0)], 1.2)
    for w, k in ((2.3, LINE), (1.8, GD), (1.3, GOLD), (.45, GLL)): c.line([(9, 113), (13, 110.6), (21, 110.8)], w, k, 0, 1, True)
    c.rect(8, 114.2, 10, 111.8, LINE); c.rect(8.2, 114, 9.8, 112, GL); scratch(c, 8, 2.4, 5); cog(c, 0, 119.6, 6.6, 10, .55, 8)
    c.rect(-1, 107.1, 21, 95, LE); c.rect(-1, 107.1, 21, 105, LED, .6, .95); [c.line([(-1, y), (12, y + .8), (21, y - .3)], .45, LED if i % 2 else LEL, .2, .8, True) for i, y in enumerate((104.4, 103.2, 101.2, 100.2, 98.4, 97.4))]; c.put()
    # ---- chest gear with the glowing cross
    c = C("window", (-7.1, -7.1, 7.1, 7.1), GOLD); c.ell(-1.4, -2.2, 6.6, 5.6, GL, 1.4, .8); c.ell(1.2, 5.4, 5, 2.2, GD, 1.0, .7); c.line(closed(circ(0, 0, 5.85)), .25, GD); c.line(closed(circ(0, 0, 5.0)), .7, GD); c.line(circ(0, 0, 5.15)[24:47], .3, GLL)
    [rivet(c, 5.45*math.cos(a), 5.45*math.sin(a), .26) for a in np.arange(10)*math.pi/5 + math.pi/10]; c.ell(0, 0, 4.72, 4.72, LINE); c.ell(0, 0, 4.5, 4.5, GRD); c.ell(0, 0, 4.0, 4.0, GRM, .4); c.ell(0, 0, 3.4, 3.4, GR, .8)
    X = lambda a, b: [(-a, -b), (-a, -a), (-b, -a), (-b, a), (-a, a), (-a, b), (a, b), (a, a), (b, a), (b, -a), (a, -a), (a, -b)]; c.fill(X(1.25, 3.55), GRD); c.fill(X(1.0, 3.3), GRL); c.ell(0, 0, 1.4, 1.4, (255, 255, 255), .5, .4); glow(c, circ(0, 0, 4.5), 130); glow(c, X(1.0, 3.3), 255); c.put()
    # ---- shoulder plates: x round the arm (front left), y down the arm
    c = C("pplate", (-14, -6, 14, 10.6), PL); c.rect(-15, -7, 15, -1.5, PLD, 1.2, .55); plate(c, 0, 2.6, 8.4, 4.6); c.rect(-15, -7, -11, 11, PLD, 1.5, .7); c.rect(11, -7, 15, 11, PLD, 1.5, .7); c.rect(-15, 6.2, 15, 9, PLD, 1, .55); scratch(c, 12, 2.2, 7)
    c.rect(-15, -7, 15, -4.6, GOLD); c.rect(-15, -5.9, 15, -5.1, GLL, .15, .9); c.line([(-15, -4.5), (15, -4.5)], .35, LINE); c.gold([(-15, 9.1), (-9, 9.1), (0, 9.6), (9, 9.1), (15, 9.1)], 2.0); c.line([(-15, 9.0), (15, 9.0)], .35, GLL, .05, .8); c.gold([(-13.1, -5), (-13.1, 10)], .9); c.gold([(13.1, -5), (13.1, 10)], .9)
    cog(c, 0, 2.0, 3.3, 10, .5); cog(c, -9.4, 4.6, 2.1, 8, .5); cog(c, 9.4, 4.6, 2.1, 8, .5); [rivet(c, x, 7.0, .36) for x in (-6, -2.2, 2.2, 6)]; c.put()
    c = C("lamel", (-14, 8.5, 14, 14.6), PL); c.rect(-15, 8, 15, 11, PLD, .8, .8); c.ell(0, 11.9, 8, 1.1, PLS, .7, .85); c.gold([(-15, 13.7), (15, 13.7)], 1.5); c.gold([(-13.2, 8), (-13.2, 14)], .8); c.gold([(13.2, 8), (13.2, 14)], .8); c.put()
    c = C("pipe", (0, 0, 20, 4), GOLD); c.rect(-1, -1, 21, .7, GD, .4, .8); c.rect(-1, .9, 21, 2.0, GLL, .3, .85); c.rect(-1, 2.8, 21, 5, GD, .5, .9); [(c.rect(x - .5, -1, x + .5, 5, GD, .05, .8), c.rect(x - .25, .6, x + .25, 2.4, GLL, .1)) for x in (1.2, 7, 13, 18.6)]; c.put()
    c = C("collar", (0, 0, 46, 6), CG); c.rect(-1, 0, 47, 2.6, CGL, .6, .8); c.rect(-1, 3.8, 47, 7, CGD, .6, .85); c.gold([(47, .5), (.5, .5), (.5, 5.6)], .8); c.gold([(45.5, 0), (45.5, 6)], .8); c.rect(-1, -2, 47, .1, GOLD); c.put()
    # ---- upper arm: sleeve of dark cloth with a leather strap, then skin as in grade 0 and 1
    c = C("arm", (-13, A0, 13, A1), SKIN); c.rect(-14, 2, -8.5, 41, SKS, 1.8, .85); c.rect(8.5, 2, 14, 41, SKS, 1.8, .85); c.rect(-3, 19, 1.5, 28, SKL, 1.6, .7); c.rect(-14, 17, 14, 18.8, SKD, .5, .7); c.rect(-14, -12, 14, 17.5, CG); c.rect(-14, -12, -7, 17.5, CGD, 1.8, .7); c.rect(7, -12, 14, 17.5, CGD, 1.8, .7); [c.line([(x, 0), (x + 1.5, 12)], .9, CGL, .4, .8) for x in (-7, -1, 5)]
    c.rect(-14, 12.8, 14, 16.7, LINE); c.rect(-14, 13.1, 14, 16.4, LE); c.rect(-14, 13.5, 14, 14.5, LES, .3, .7); buckle(c, 0, 14.8, 1.9, 1.5, .55); c.line([(-14, 17.3), (14, 17.3)], .4, CGS); c.put()
    c = C("vial", (0, 0, 8, 8.3), GRM); c.rect(-1, -1, 9, 2.0, GOLD); c.rect(-1, .5, 9, 1.0, GLL, .1); c.rect(-1, 1.5, 9, 1.95, GD, .1); c.rect(-1, 6.6, 9, 9, GOLD); c.rect(-1, 6.9, 9, 7.4, GLL, .1); c.rect(-1, 1.95, 9, 2.15, LINE); c.rect(-1, 6.5, 9, 6.65, LINE); c.rect(-1, 2.2, 1.4, 6.5, GRM, .4, .9); c.rect(6.6, 2.2, 9, 6.5, GRM, .4, .9); c.rect(3.0, 2.3, 5.8, 6.4, GR, .5); c.rect(2.8, 2.4, 3.2, 6, (255, 255, 255), .05, .9); glow(c, [(-1, 2.2), (9, 2.2), (9, 6.5), (-1, 6.5)], 230); c.put()
    # ---- skirt
    W = 37; H = 29.5; hm = lambda x: 98 - hem(x/W); c = C("side", (0, 0, W, H), CG); folds(c, range(3, 36, 5), 0, 30, 5, 2); c.rect(-1, -1, W+1, 5, CGD, 1.5, .85)
    M = 4.1; X = np.linspace(.5, W - .5, 13); hemline = [(x, hm(x) - .5) for x in X]; c.line([(x, hm(x) + .1) for x in X], .8, CGS); inn = [(x, hm(x) - .8) for x in np.linspace(.8, W - .8, 7)]
    meander(c, [(.8, -1)] + inn + [(W - .8, -1)], M - .9); q = M + .5; c.gold([(q, -1), (q, hm(q) - M - .3)] + [(x, hm(x) - M - .3) for x in np.linspace(q, W - q, 7)] + [(W - q, -1)], .75); cog(c, q + 3.0, hm(q + 3) - M - 3.4, 1.9, 8, .45); cog(c, W - q - 3.0, hm(W - q - 3) - M - 3.4, 1.9, 8, .45); c.put()
    def torn(isl, W, H, top, hems, seed):
        c = C(isl, (0, 0, W, H), CG); n = len(hems); folds(c, np.arange(-1, W, W/4), 0, H, W/4, seed); c.rect(-1, -1, W+1, 3.5, CGD, 1.2, .85); r = random.Random(seed); E = [(W*i/(n-1), top - h) for i, h in enumerate(hems)]; mn = min(y for x, y in E)
        c.rect(-1, mn - 1.0, W+1, H+1, RUST, 3.0, .75)
        for i in range(9): x, y = r.uniform(0, W), r.uniform(mn - 9, H); c.line([(x, y), (x + r.uniform(-.6, .6), y + r.uniform(2, 5))], r.uniform(.3, .8), RUST if i % 2 else hx("#86705c"), .3, .7)
        for i in range(5): x, y, s = r.uniform(W*.12, W*.88), r.uniform(mn - 8, mn), r.uniform(.45, .8); P = [(x - s*.6, y), (x, y - s*1.6), (x + s*.7, y - s*.2), (x + s*.2, y + s*1.5)]; c.fill(P, LINE); c.line([P[0], P[3], P[2]], .2, CGS)
        c.line(E, .7, CGS, .05, .9); c.put()
    torn("tornf", 13, 38, 98, TF, 4); torn("tornb", 20, 38, 98, TB, 8); torn("under", 38, 17.5, 79, TU, 6)
    c = C("belt", (0, 0, 100, 4.6), LE); c.k = abs(c.ky); c.rect(-1, .7, 101, 1.8, LEL, .3, .95); c.rect(-1, 3.4, 101, 5, LED, .4, .9); c.rect(-1, -1, 101, .45, GOLD); c.rect(-1, 4.15, 101, 5, GOLD)        # the straps to the bottles use the right end
    for x in (4, 13, 21, 29, 37, 63, 71, 79, 87, 96): c.rect(x - 1.0, 1.8, x + 1.0, 2.8, LINE); c.rect(x - .7, 1.95, x + .7, 2.65, GL)
    for x in (17, 33, 67, 83): c.rect(x - 1.8, -1, x + 1.8, 6, LINE); c.rect(x - 1.4, -1, x + 1.4, 6, CG); c.rect(x - .9, -1, x, 6, CGL)
    c.put()
    c = C("sash", (-50, 0, 50, 4), CG); c.rect(-51, -1, 51, 1.1, CGL, .3, .9); c.rect(-51, 2.4, 51, 5, CGD, .5, .9); c.rect(-51, -1, 51, .25, CGS); c.put()
    c = C("gear", (-4.7, -4.7, 4.7, 4.7), GOLD); c.ell(-1, -1.6, 4.2, 3.6, GL, 1.0, .85); c.ell(1, 3.6, 3.4, 1.4, GD, .7, .7); c.line(closed(circ(0, 0, 2.75)), .6, LINE); c.line(closed(circ(0, 0, 2.6)), .3, GD); c.ell(0, 0, 1.9, 1.9, LINE); c.ell(0, 0, 1.6, 1.6, GOLD); c.line(circ(0, 0, 1.4)[24:47], .3, GLL); c.ell(0, 0, .8, .8, LINE); c.ell(-.05, -.08, .6, .6, GL); c.put()
    c = C("hub", (-3, -3, 3, 3), GD); cog(c, 0, 0, 2.85, 8, .42); c.put()
    c = C("pelvis", (0, 103, 20, 80), CGD); c.put()
    c = C("leg", (-20, 92, 20, 47), CG); c.rect(-21, 93, -11.5, 45, CGD, 2.4, .85); c.rect(12.5, 93, 21, 45, CGD, 2.4, .85); c.rect(-21, 94, 21, 72, CGD, 2, .75); c.ell(-1, 61, 5, 6, CGL, 2, .85)
    for x, y, d in ((-6, 63, 1), (5, 60, -1), (-4, 57, 1), (6, 54.5, -1), (-8, 52, 1), (3, 50.5, -1), (13, 58, 1), (-14, 57, -1)): c.line([(x - 4, y + d), (x, y), (x + 4, y + d*.6)], .8, CGD, .3, .8, True); c.line([(x - 4, y + d - .9), (x, y - .9), (x + 4, y + d*.6 - .9)], .5, CGS, .25, .6, True)
    c.line([(9.5, 94), (9.5, 45)], .35, CGD); c.rect(-21, 66.2, 21, 63.0, LINE); c.rect(-21, 65.9, 21, 63.3, LE); c.rect(-21, 65.6, 21, 64.9, LEL, .2); buckle(c, 0, 64.6, 1.5, 1.2, .45); c.put()
    # ---- bottle: x round it (middle looks out), y down
    c = C("bottle", (-10, 0, 10, 15), GR); c.rect(-11, 3.0, 11, 5.0, GRL, .5, .8); c.rect(-11, 5.4, 11, 5.9, (255, 255, 255), .1, .75); c.rect(-11, 6, 11, 16, GRM, 1.4, .75); c.rect(-11, 5, -7.4, 16, GRD, 1.4, .7); c.rect(7.4, 5, 11, 16, GRD, 1.4, .7); c.ell(1.2, 11, 3.4, 3, GR, 1, .9); c.fill([(-3.3, 5.2), (-2.2, 4.9), (-2.2, 9), (-3.2, 9.4)], (255, 255, 255), .12, .95)
    c.rect(-11, -1, 11, 2.5, hx("#7a5236")); c.rect(-3, -1, 1.5, 2.5, hx("#a87a55"), .8, .9); c.rect(-11, 2.4, 11, 2.65, LINE); c.rect(-11, 2.65, 11, 3.3, GRL); c.rect(-11, 3.3, 11, 3.5, GRD)
    c.rect(-11, 8.3, 11, 11.1, LINE); c.rect(-11, 8.6, 11, 10.8, LE); c.rect(-11, 8.8, 11, 9.5, LES, .2, .8); c.rect(-.9, 10.6, .9, 16, LINE); c.rect(-.6, 10.6, .6, 16, LE); cog(c, 0, 9.7, 2.3, 8, .5, 0, GR); c.rect(-11, 14.4, 11, 16, GRD, .3, .8)
    glow(c, [(-11, 2.7), (11, 2.7), (11, 8.2), (-11, 8.2)], 215); glow(c, [(-11, 11.2), (11, 11.2), (11, 14.6), (-11, 14.6)], 190); glow(c, circ(0, 9.7, 2.4), 0); glow(c, [(-.9, 10), (.9, 10), (.9, 15), (-.9, 15)], 0); c.put()
    # ---- bracer plate, forearm, glove
    H = 20; c = C("plate", (-5, 0, 5, H), PL); plate(c, -.6, 9, 2.8, 5.5); c.rect(-6, 15, 6, 21, PLD, 1.5, .7); scratch(c, 6, 2, 9); g = 1.05; c.gold([(-5 + g*.5, -1), (-5 + g*.5, H - g*.7), (5 - g*.5, H - g*.7), (5 - g*.5, -1)], g); c.gold([(-6, g*.5), (6, g*.5)], g*1.2)
    c.line([(0, 8), (0, 15)], 1.5, LINE); c.line([(0, 8), (0, 14.7)], .95, GOLD); c.line([(-.15, 9), (-.15, 14.4)], .3, GLL); cog(c, 0, 6.6, 2.7, 8, .5); [rivet(c, s*3.2, y, .42) for s in (-1, 1) for y in (2.6, 12, 17.4)]; c.put()
    c = C("fore", (-11, F0, 11, F1), LE); c.rect(-12, F0, -7, F1 + 1, LED, 1.4, .8); c.rect(7, F0, 12, F1 + 1, LED, 1.4, .8); c.rect(-12, F0 - 1, 12, F0 + 2.4, CG); c.rect(-12, F0 - 1, 12, F0 + .5, CGS); c.rect(-12, F0 + 2.2, 12, F0 + 2.8, LINE); c.rect(-3.6, F0 + 2, 3.6, F1 + 1, PL, .1); c.rect(-1.5, 29, 1.2, 44, PLS, .8, .8); c.gold([(-3.8, F0 + 2), (-3.8, 49)], .7); c.gold([(3.8, F0 + 2), (3.8, 49)], .7)
    for y in (31, 40): c.rect(-12, y - .15, 12, y + 2.6, LINE); c.rect(-12, y + .1, 12, y + 2.35, LEL); c.rect(-12, y + .3, 12, y + 1.0, LES, .2, .9); buckle(c, -8.4, y + 1.2, 1.1, 1.0, .35); buckle(c, 8.4, y + 1.2, 1.1, 1.0, .35)
    c.put()
    c = C("glass", (-6, 0, 6, 13), GRM); c.rect(-7, 2.4, -3.6, 11, GRD, .9, .8); c.rect(3.6, 2.4, 7, 11, GRD, .9, .8); c.rect(-1.6, 2.8, 2.2, 10.4, GR, .7); c.rect(-2.4, 2.8, -1.8, 9.6, (255, 255, 255), .1, .9); c.rect(-7, 5.0, 7, 5.35, (255, 255, 255), .08, .7)
    for y0, y1 in ((-1, 2.65), (10.35, 14)): c.rect(-7, y0, 7, y1, LINE); c.rect(-7, y0, 7, y1 - .2 if y0 < 0 else y1, GOLD); c.rect(-7, max(y0, 0) + .5, 7, max(y0, 0) + 1.1, GLL, .12); c.rect(-7, max(y0, 0) + 1.7, 7, max(y0, 0) + 2.2, GD, .12)
    c.rect(-7, 10.3, 7, 10.5, LINE); glow(c, [(-7, 2.7), (7, 2.7), (7, 10.3), (-7, 10.3)], 235); c.put()
    c = C("fist", (0, -4.2, 360, 4.2), LE); c.k = abs(c.ky); c.rect(10, -5, 110, 5, LEL, .8, .75); c.rect(255, -5, 361, 5, LED, .8, .8)
    for y in (-1.85, .15, 2.15): c.rect(60, y - .13, 275, y + .13, LINE, .05, .85)
    for y in (-3.0, -.85, 1.15, 3.1): c.ell(92, y, 22, .55, LES, .2, .95); c.ell(178, y, 24, .5, LEL, .2, .95)
    c.rect(134, -5, 137, 5, LED, .1, .8); c.put()
    c = C("palm", (0, 0, 20, 8), LE); c.rect(-1, -1, 21, 1.2, LED, .5, .8); c.ell(15, 5, 4, 2.4, LEL, .9, .8); c.put()
    c = C("finger", (0, 0, 6, 8), LE); c.ell(2, 5, 1.6, 2.6, LES, .6, .8); c.line([(-1, 3.4), (7, 3.4)], .25, LED); c.put()
    c = C("hand", (-3, 0, 3, 4), PL); c.ell(-.3, 1.7, 1.9, .9, PLS, .5, .9); c.gold([(-2.7, .3), (-2.7, 3.7), (2.7, 3.7), (2.7, .3), (-2.7, .3), (0, .3)], .5); [rivet(c, x, y, .2) for x in (-2, 2) for y in (1.0, 3.0)]; c.put()
    # ---- boot: half round (0 front..17 back), z down
    c = C("boot", (0, BZ0, 17, BZ1), LE); c.rect(12, 60, 18, 10, LED, 2.0, .75); c.rect(7.4, 34, 9.6, 14, LEL, .9, .9); c.rect(13.4, 32, 14.4, 16, LEL, .5, .7); c.rect(-1, 60, 18, 44.6, CG); c.rect(12, 60, 18, 44.6, CGD, 1.6, .7); [c.line([(5, y), (9, y - 1), (13, y + .4)], .7, CGS, .3, .6, True) for y in (56, 47.2)]; c.rect(-1, 45.6, 18, 44.2, LINE, .3, .9); c.gold([(-1, 44), (18, 44)], .7)
    c.rect(-1, 53.2, 18, 49.0, LINE); c.rect(-1, 52.9, 18, 49.3, LE); c.rect(-1, 52.4, 18, 51.2, LES, .2, .8); cog(c, 8.7, 51.1, 2.7, 8, .45); c.rect(-1, 57.4, 3.6, 44.8, PL); c.rect(-1, 56, 1.8, 48, PLS, .8, .8); c.rect(-1, 43.6, 3.6, 13, PL); c.rect(-1, 43, .9, 14, PLS, .6, .8); c.gold([(3.8, 60), (3.8, 13)], .8); c.gold([(-1, 45), (4, 45)], .9)
    P = [(8.6, 35), (8.8, 31), (7.2, 27), (6.3, 23), (7.0, 18.6)]; glowline(c, P, .75); c.rect(8.0, 36.4, 9.4, 34.2, GD); c.rect(8.0, 36.2, 8.7, 34.4, GL); c.rect(6.3, 19.6, 7.8, 17.4, GD); c.rect(6.4, 19.4, 7.0, 17.6, GL); c.rect(-1, 15.4, 18, 13.4, LINE); c.rect(-1, 15.2, 18, 13.6, GOLD); c.rect(-1, 15, 18, 14.5, GLL, .1, .8); c.put()
    c = C("kcap", (-6, 0, 6, 14), PL); plate(c, -.3, 6.2, 3.6, 4.4); c.rect(-7, 10, 7, 15, PLD, 1.4, .8); O = [(-3.1, .55), (3.1, .55), (5.4, 3.9), (5.4, 10.3), (3.2, 13.45), (-3.2, 13.45), (-5.4, 10.3), (-5.4, 3.9)]; O_ = [(-3.6, -.6), (3.6, -.6), (6.6, 3.7), (6.6, 10.6), (3.8, 14.6), (-3.8, 14.6), (-6.6, 10.6), (-6.6, 3.7)]; c.line(closed(O_), 1.8, GOLD); c.gold(closed(O), 1.15); [rivet(c, x, y, .4) for x, y in ((-3.6, 4.2), (3.6, 4.2), (-3.6, 10.2), (3.6, 10.2))]; scratch(c, 5, 2, 2); c.put()
    c = C("band", (0, 0, 16, 6.5), LE); c.rect(-1, 2.9, 17, 3.7, LINE); [(c.rect(-1, y, 17, y + 1.0, LES, .2, .85), c.rect(-1, y + 2.0, 17, y + 2.5, LED, .2, .9)) for y in (.4, 3.9)]; c.gold([(-1, .2), (17, .2)], .4); c.gold([(-1, 6.3), (17, 6.3)], .4); [buckle(c, 11.5, y, .9, .9, .35) for y in (1.6, 5.0)]; c.put()
    H = 32; c = C("shin", (-6, 0, 6, H), PL); c.fill([(-3, 9), (0, 10), (0, 30), (-2.2, 30)], PLS, .9, .9); c.fill([(0, 10), (3, 9), (2.2, 30), (0, 30)], PLL, .7, .8); c.rect(-7, 27, 7, 33, PLD, 1.5, .6); c.line([(0, 9), (0, 33)], .22, PLX, .04, .9); g = 1.1; c.gold([(-6 + g*.5, -1), (-6 + g*.5, H - g*.7), (6 - g*.5, H - g*.7), (6 - g*.5, -1)], g)
    B = [(-7, -1), (7, -1), (7, 5.2), (3.4, 5.6), (0, 9.2), (-3.4, 5.6), (-7, 5.2)]; c.fill([(x, y + .5) for x, y in B], LINE, .1); c.fill(B, GOLD); c.fill([(-7, -1), (0, 2.6), (0, 8.6), (-3.2, 5.2), (-7, 4.8)], GL, .5, .75); c.fill([(0, 2.6), (7, -1), (7, 4.8), (3.2, 5.2), (0, 8.6)], GD, .5, .35); c.line([(-7, .2), (0, 2.8), (7, .2)], .4, GLL); [rivet(c, x, y, .42) for x in (-4.2, 4.2) for y in (3.4, 12)]
    for s in (-1, 1): glowline(c, [(s*3.9, 14), (s*3.8, 17), (s*2.5, 20), (s*2.7, 24), (s*3.3, 28.5)], .6)
    scratch(c, 7, 2.2, 12); c.put()
    c = C("foot", (0, 0, 26, 9), LE); c.rect(-1, -1, 27, 2.4, LEL, 1.1, .85); c.rect(-1, 4.8, 27, 7.4, LED, 1.0, .85); c.ell(21.6, 1.8, 3.0, 1.3, LES, .7, .95); c.line([(17.8, -1), (17.2, 3), (16.4, 7)], .3, LINE); c.line([(18.2, -1), (17.6, 3), (16.8, 7)], .2, LES, .05, .8); c.rect(-1, 7.2, 27, 10, hx("#2f2019")); c.line([(-1, 7.2), (27, 7.2)], .35, LES)
    B = [(8.2, -1), (15.4, -1), (15.0, 3.8), (13.4, 5.4), (9.0, 5.0)]; c.fill(B, PL); c.ell(11.8, 1.2, 2.4, 1.3, PLS, .6, .95); c.gold([(8.2, -1), (9.0, 5.0), (13.4, 5.4), (15.0, 3.8), (15.4, -1)], .75); rivet(c, 13.2, 3.4, .4); cog(c, 4.6, 2.2, 1.9, 8, .45); c.put()
    # ---- hat: x half round (0 = front), y down
    c = C("crown", (0, 0, 36, 10), CG); c.rect(-1, -1, 37, 2.4, CGL, .8, .9); c.ell(6, 4, 4, 2.2, CGL, 1.2, .9); c.ell(17, 3.6, 5, 2.0, CGS, 1.4, .6); c.ell(29, 3.8, 5, 2.0, CGL, 1.2, .9); c.rect(-1, 5.6, 37, 7.2, CGD, .5, .7); c.line([(-1, .5), (37, .5)], .3, CGD); c.line([(-1, .85), (37, .85)], .2, CGS)
    for x in (13, 19): c.ell(x, 3.6, .95, .95, LINE); c.ell(x, 3.6, .75, .75, GOLD); c.ell(x, 3.6, .35, .35, LINE)
    c.fill([(-1, .7), (1.0, .7), (1.0, 1.7), (2.4, 1.7), (2.4, 3.5), (1.0, 3.5), (1.0, 4.9), (-1, 4.9)], LINE); c.fill([(-1, .95), (.75, .95), (.75, 1.95), (2.15, 1.95), (2.15, 3.25), (.75, 3.25), (.75, 4.65), (-1, 4.65)], GOLD); c.rect(-1, 2.0, 2.1, 2.4, GLL, .05); c.rect(-1, 1.0, .7, 1.35, GLL, .05)
    c.rect(-1, 6.6, 37, 9.9, LINE); c.rect(-1, 6.85, 37, 9.65, LE); c.rect(-1, 6.85, 37, 7.25, GOLD); c.rect(-1, 9.25, 37, 9.65, GOLD)
    for x in np.arange(12.5, 36, 2.0): c.line([(x + a, y) for a, y in ((-.1, 8.9), (-.1, 7.7), (1.35, 7.7), (1.35, 8.5), (.6, 8.5), (.6, 8.1))], .24, GL)
    buckle(c, 9.8, 8.2, 1.1, 1.3, .45); c.rect(-1, 9.75, 37, 11, CGD); c.put()
    c = C("cap", (-10, -10, 10, 10), CG); c.ell(0, 0, 8.6, 8.6, CGL, 1.8, .9); c.ell(-1.6, 2.2, 4.8, 4.2, CGS, 1.8, .9); c.line(closed(circ(0, 0, 9.1)), .3, CGD); c.line(closed(circ(0, 0, 8.7)), .22, CGS); c.line([(-3.4, -3.6), (0, -4.4), (3.6, -3.4)], .5, CGD, .3, .7, True); c.line([(4.8, 1), (4.4, 4), (2, 6)], .5, CGD, .3, .6, True); c.put()
    c = C("brim", (0, 0, 46, 7), CG); c.rect(-1, -1, 47, 1.3, CGD, .5, .9); c.rect(-1, 3.0, 47, 5.6, CGL, .8, .95); [c.ell(x, 4.2, 5, 1.0, CGS, .8, .8) for x in (4, 19, 36)]; c.line([(-1, 5.7), (47, 5.7)], .22, CGD); c.rect(-1, 6.3, 47, 8, LEL); c.rect(-1, 6.55, 47, 8, GL, .08); c.put()
    c = C("bunder", (0, 0, 10, 6), hx("#2e2f2f")); c.rect(-1, -1, 11, .7, LEL); c.rect(-1, 4, 11, 7, hx("#1b1b1c"), 1); c.put()
    c = C("gog", (0, 0, 10, 4), GOLD); c.rect(-1, .4, 11, 1.4, GLL, .2, .9); c.rect(-1, 2.6, 11, 5, GD, .3, .9); c.line([(-1, 2.1), (11, 2.1)], .25, LINE); c.put()
    c = C("lens", (-3, -3, 3, 3), GOLD); c.ell(-.5, -.9, 2.5, 2.1, GLL, .4, .8); c.ell(0, 0, 2.15, 2.15, LINE); c.ell(0, 0, 1.95, 1.95, hx("#2c7558")); c.ell(-.2, .5, 1.5, 1.2, hx("#58b98d"), .35); c.fill([(-1.5, .2), (-.3, -1.6), (.35, -1.6), (-1.2, .9)], GRL, .08, .85); glow(c, circ(0, 0, 1.95), 80); c.put()
    C("dark", (0, 0, 1, 1), hx("#26211e")).put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g2.png")); g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "medic_g2_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
