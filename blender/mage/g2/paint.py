"""Paints mage_g2.png and mage_g2_glow.png. Each island is drawn in its own centimetre space; canvas code and colours from ../../medic/g2/paint.py."""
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
def edge(c, P, w=1.0): c.gold(P, w); c.line(P, w*.22, GLL, w*.05, .8)        # wide bright bronze edge
def spiral(c, x, y, r, sx, sy, w): glowline(c, [(x + sx*a*r, y + sy*b*r) for a, b in ((-1, 1), (-1, -1), (1, -1), (1, .7), (-.2, .7), (-.2, -.2))], w)
def glowline(c, P, w): c.line(P, w*2.2, MZD, w*.25, .9); c.line(P, w, GR); c.line(P, w*.4, GRL); GEMS.append((c, P, 255, w))        # straight corners, as in the maze
def stone(c, x, y, r, ry=None):
    ry = ry or r; s = SG(c); c.ell(x, y, r*1.16, ry*1.16, LINE); c.ell(x, y, r, ry, GRD); c.ell(x, y + s*ry*.15, r*.82, ry*.8, GRM, r*.12); c.ell(x, y + s*ry*.25, r*.55, ry*.5, GRL, r*.2); c.ell(x - r*.3, y - s*ry*.42, r*.26, ry*.2, (255, 255, 255), r*.05, .95); glow(c, circ(x, y, r, ry), 235)
def torn(c, seed, n, y0, y1):        # worn brown stains and small holes
    r = random.Random(seed); b = c.b
    for i in range(n): x, y = r.uniform(b[0], b[2]), r.uniform(y0, y1); c.fill([(x - r.uniform(.4, 1.2), y + r.uniform(3, 8)), (x, y - r.uniform(2, 5)), (x + r.uniform(.4, 1.2), y + r.uniform(3, 8))], hx("#6b5040") if i % 3 else hx("#836652"), .5, .7)
    for i in range(n//4): x, y, s = r.uniform(b[0] + 3, b[2] - 3), r.uniform(y0, y1), r.uniform(.5, .9); P = [(x - s*.5, y), (x, y - s*1.8), (x + s*.6, y - s*.2), (x + s*.2, y + s*1.6)]; c.fill(P, LINE); c.line([P[0], P[3], P[2]], .25, CGS)
def links(c, x0, x1, y, L, h):        # painted chain
    for i, x in enumerate(np.arange(x0, x1, L)):
        if i % 2: c.line([(x - L*.5, y), (x + L*.5, y)], h*.62, LINE); c.line([(x - L*.45, y), (x + L*.45, y)], h*.4, GOLD); c.line([(x - L*.4, y - h*.08), (x + L*.4, y - h*.08)], h*.14, GLL)
        else: P = closed(circ(x, y, L*.62, h*.42)); c.line(P, h*.36, LINE); c.line(P, h*.22, GOLD); c.line(circ(x, y, L*.62, h*.42)[26:46], h*.1, GLL)
CO, COD, COL = hx("#7a5236"), hx("#54361f"), hx("#a8764e")        # brown bronze of the collar plate
def main():
    t = lambda x, z: (math.degrees(math.asin(max(-1, min(1, (abs(x)/(smooth(TOR, z) + 1.2)))) ** (1/.92)))/90*20*(1 if x >= 0 else -1), z); T = lambda P: [t(*p) for p in P]
    hang = lambda z, k: [(x, z - k*max(0, 1 - abs(x)/20*90/42)) for x in np.linspace(-21, 21, 43)]
    # ---- front: x = degrees/90*20 round the body, y = height in cm
    c = C("tfront", (-20, Z1, 20, Z0), LE); low = hang(111.6, 3.4)
    c.rect(-21, 112, 21, 98, LE); c.rect(-21, 113, 21, 107.5, LED, 1.0, .8)
    for s in (-1, 1): c.rect(s*21, 112, s*13, 98, LED, 1.6, .6); c.ell(s*4.4, 104, 2.4, 4, LEL, 1.0, .9); c.ell(s*10.6, 105, 1.8, 3.6, LEL, .9, .85); c.gold([(s*8.2, 111), (s*7.2, 105), (s*7.8, 98)], .6, True); c.line([(s*13, 109), (s*11.4, 105.5), (s*13, 102), (s*11.8, 100)], .3, COL, .05, .9, True); c.line([(s*15.5, 109), (s*15, 98)], .35, LINE)
    V = [(-7.6, 108.5), (-4.4, 106.6), (0, 102.4), (4.4, 106.6), (7.6, 108.5)]; c.fill([(-7.6, 112)] + V + [(7.6, 112)], PL); c.fill([(-4, 107), (0, 108), (4, 107), (0, 103.6)], PLS, .6, .7); edge(c, V, .8); [glowline(c, [(s*3.4, 107.7), (s*2.2, 107.2), (s*2.5, 106), (s*3.6, 105.8)], .3) for s in (-1, 1)]
    c.fill(low + [(21, 143), (-21, 143)], PL)
    for s in (-1, 1): c.rect(s*21, 135, s*15, 108, PLD, 1.6, .7); plate(c, s*11.2, 121.8, 3.6, 5.0); c.ell(s*10, 113.8, 3.6, 1.3, PLL, .7, .85); c.line([(s*14.4, 131), (s*15.2, 122), (s*13.4, 114)], .3, LINE, .04, .9, True); c.line([(s*14.75, 131), (s*15.55, 122), (s*13.75, 114)], .2, PLS, .04, .8, True)
    c.ell(0, 119.6, 7.6, 7.4, PLD, 1.0, .5); scratch(c, 14, 2.4, 3); edge(c, [(x, z + .8) for x, z in low], 1.5); c.fill([(-1.5, 111.4), (0, 114.6), (1.5, 111.4), (0, 107.4)], LINE); c.fill([(-1.1, 111.4), (0, 114), (1.1, 111.4), (0, 108)], GOLD); c.fill([(-1.1, 111.4), (0, 114), (0, 108)], GLL)
    for s in (-1, 1):
        glowline(c, [(s*12.2, 126.9), (s*8.0, 125.2), (s*7.4, 119.6), (s*6.4, 116.4), (s*8.6, 113.6), (s*13.2, 114.4), (s*13.2, 116), (s*10.4, 115.6)], .62); spiral(c, s*10.6, 123.0, 1.45, s, 1, .5); glowline(c, [(s*4.2, 127.2), (s*6.0, 126.2), (s*6.0, 124.6)], .5)
    # collar plate: brown bronze with a painted maze
    G_ = [(-14.6, 135.6), (-12.6, 132.2), (-7.4, 129.6), (0, 126.2), (7.4, 129.6), (12.6, 132.2), (14.6, 135.6)]; c.fill([(x, z - .9) for x, z in G_] + [(14, 137), (-14, 137)], LINE, .35, .8); c.fill(G_ + [(15, 138.4), (-15, 138.4)], CO); c.ell(0, 133.4, 7, 2.0, COL, 1.0, .95)
    for s in (-1, 1): c.line([(s*3.2, 130.2), (s*1.2, 131.4), (s*1.2, 133.6), (s*3.4, 134.4), (s*3.4, 132.2), (s*2.2, 132.2)], .4, COD); c.line([(s*9.2, 132), (s*5.4, 131.2), (s*5.4, 134.4), (s*8.4, 134.8), (s*8.4, 133.2), (s*6.9, 133.0)], .4, COD); c.line([(s*12.4, 133.6), (s*10.4, 133.2), (s*10.4, 135.2), (s*12.6, 135.6)], .4, COD)
    edge(c, G_, 1.3); c.rect(-21, 136.1, 21, 143, CG); c.rect(-21, 137, 21, 135.6, LINE, .1); c.rect(-21, 136.8, 21, 135.9, GOLD); c.rect(-21, 136.7, 21, 136.35, GLL, .05); c.fill([(-5.2, 143), (5.2, 143), (2.2, 140.2), (0, 137.8), (-2.2, 140.2)], SKIN, .2); c.line([(-5.4, 143), (-2.4, 140.1), (0, 137.5), (2.4, 140.1), (5.4, 143)], .5, LINE); c.put()
    # ---- back, mirrored: 0 = spine
    c = C("tback", (0, Z1, 20, Z0), LE); c.rect(-1, 112, 21, 107.5, LED, 1, .8); c.ell(5, 104, 2.6, 4, LEL, 1, .8); c.ell(14, 104, 2.6, 4, LEL, 1, .8); c.gold([(9.6, 112), (9, 105), (9.6, 98)], .6, True); c.line([(0, 112), (0, 98)], .5, LED)
    c.rect(-1, 143, 21, 111.4, PL); plate(c, 9, 124, 4.6, 5.6); c.rect(17, 135, 21, 111, PLD, 1.4, .7); c.line([(4, 136), (4, 128), (6.5, 124), (6.5, 114)], .3, LINE, .04, .9); scratch(c, 8, 2.4, 5); edge(c, [(-1, 112.3), (21, 112.3)], 1.4); c.rect(-1, 143, 21, 136.8, CG); c.gold([(-1, 136.3), (21, 136.3)], .9); c.gold([(-1, 131), (6, 133), (12, 136)], .8, True); c.put()
    # ---- chest gear with the bright window
    c = C("window", (-5.7, -5.7, 5.7, 5.7), GOLD); c.ell(-1.2, -1.8, 5.3, 4.5, GL, 1.1, .85); c.ell(1, 4.4, 4, 1.8, GD, .8, .7); c.line(closed(circ(0, 0, 4.7)), .22, GD); c.line(closed(circ(0, 0, 3.95)), .5, GD); c.line(circ(0, 0, 4.1)[24:47], .28, GLL); [rivet(c, 4.4*math.cos(a), 4.4*math.sin(a), .22) for a in np.arange(8)*math.pi/4 + math.pi/8]
    c.ell(0, 0, 3.7, 3.7, LINE); c.ell(0, 0, 3.45, 3.45, GRM); c.ell(0, 0, 2.7, 2.7, GR, .5); [c.fill([(.3*math.cos(a + 1.57), .3*math.sin(a + 1.57)), (3.3*math.cos(a), 3.3*math.sin(a)), (.3*math.cos(a - 1.57), .3*math.sin(a - 1.57))], GRL, .05, .9) for a in np.arange(12)*math.pi/6]; c.ell(0, 0, 1.3, 1.3, (240, 255, 246), .4); glow(c, circ(0, 0, 3.5), 255); c.put()
    # ---- shoulder: x round the arm (front left), y down the arm
    c = C("pplate", (-14, -6, 14, 9.2), PL); c.rect(-15, -7, 15, -2, PLD, 1, .5); plate(c, 0, .6, 10.5, 3.6); plate(c, -9, 1.4, 3, 2.6); plate(c, 9, 1.4, 3, 2.6); c.rect(-15, 5, 15, 8, PLD, 1, .6); scratch(c, 12, 2, 7)
    c.rect(-15, -7, 15, -4.3, GOLD); c.rect(-15, -5.6, 15, -4.9, GLL, .12, .95); c.line([(-15, -4.2), (15, -4.2)], .35, LINE)
    x0, y0, R0, n = 0, 1.2, 3.9, 10; O = [(x0 + R0*k*1.12*math.sin(2*math.pi*(i + d)/n), y0 + R0*k*math.cos(2*math.pi*(i + d)/n)) for i in range(n) for d, k in ((-.3, .78), (-.2, 1), (.2, 1), (.3, .78))]; c.fill([(x0 + (a - x0)*1.08, y0 + (b - y0)*1.08) for a, b in O], MZD, .1); c.fill(O, GR); c.ell(x0, y0, 2.5, 2.25, PLD); glow(c, O, 255); glow(c, circ(x0, y0, 2.5, 2.25), 0); c.line(closed(circ(x0, y0, 1.75, 1.55)), .4, GR); GEMS.append((c, closed(circ(x0, y0, 1.75, 1.55)), 255, .4)); c.ell(x0, y0, .8, .75, GRL); glow(c, circ(x0, y0, .8, .75), 255)
    for s in (-1, 1): glowline(c, [(s*12, 5.4), (s*9.4, 5.4), (s*8.2, 3.6), (s*6.2, 3.6)], .36); rivet(c, s*11.2, -1.6, .45); rivet(c, s*6.4, -2.6, .4)
    edge(c, [(-15, 7.7), (-8, 7.6), (0, 8.1), (8, 7.6), (15, 7.7)], 2.1); edge(c, [(-13.2, -4), (-13.2, 8)], 1.0); edge(c, [(13.2, -4), (13.2, 8)], 1.0); c.put()
    c = C("lamel", (-14, 0, 14, 5.8), PL); c.rect(-15, -1, 15, 1.8, PLD, .6, .9); c.ell(0, 2.8, 10, 1.0, PLS, .5, .9); [stone(c, x, 2.7, .55) for x in (-7.5, 7.5)]; edge(c, [(-15, 4.8), (15, 4.8)], 1.6); edge(c, [(-13.2, -1), (-13.2, 5.6)], .9); edge(c, [(13.2, -1), (13.2, 5.6)], .9); c.put()
    c = C("blade", (0, 0, 8, 14), PL); c.rect(3.4, -1, 5.4, 15, PLS, .6, .9); c.rect(-1, -1, 9, 3.4, GL, 1.4, .9); edge(c, [(.7, -1), (.7, 15)], 1.4); edge(c, [(7.4, -1), (7.4, 15)], 1.2); edge(c, [(-1, 13), (9, 13)], 1.2); c.put()
    c = C("hub", (-3, -3, 3, 3), COD); cog(c, 0, 0, 2.9, 8, .56, 6); c.put(); c = C("gear", (-4, -4, 4, 4), COD); cog(c, 0, 0, 4.1, 8, .5); c.ell(0, 0, 1.1, 1.1, GOLD); c.ell(-.2, -.25, .55, .5, GLL); c.put()
    c = C("bronze", (0, 0, 10, 4), GOLD); c.rect(-1, .8, 11, 2.0, GLL, .3, .8); c.rect(-1, 3.0, 11, 5, GD, .4, .8); c.put()
    c = C("collar", (0, 0, 16, 6), CG); c.rect(-1, 1.4, 17, 2.8, CGL, .5, .9); c.rect(-1, 4.4, 17, 7, CGD, .6, .85); edge(c, [(.5, 7), (.5, .5), (17, .5)], .9); c.put()
    # ---- upper arm: dark sleeve, leather strap at its end, then skin as in grade 0 and 1
    c = C("arm", (-13, -5, 13, 30), SKIN); c.rect(-14, 10, -8.5, 31, SKS, 1.6, .9); c.rect(8.5, 10, 14, 31, SKS, 1.6, .9); c.rect(-3, 21, 1.5, 30, SKL, 1.5, .7); c.rect(-14, 19.2, 14, 21, SKD, .5, .6); c.rect(-14, -6, 14, 19.4, CG); c.rect(-14, -6, -7, 19.4, CGD, 1.6, .7); c.rect(7, -6, 14, 19.4, CGD, 1.6, .7); c.rect(-14, 16, 14, 19.3, LINE); c.rect(-14, 16.3, 14, 19.0, LE); c.rect(-14, 16.7, 14, 17.5, LES, .2, .8); buckle(c, 0, 17.6, 1.6, 1.0, .45); c.put()
    # ---- cape: x 0 middle .. 31 edge, y = cm below 134
    for isl, H in (("capeout", 107), ("capein", 96)):
        c = C(isl, (0, 0, 31, H), CG if isl == "capeout" else hx("#444b42")); D, Lt, Hi = (CGD, CGL, CGS) if isl == "capeout" else (hx("#292d28"), hx("#5b6759"), hx("#74897a"))
        for x in (3, 10.5, 18.5): c.fill([(x*.75, 0), (x*.75 + 1, 0), (x + 3.4, H), (x - 1, H)], D, 1.0, .85); c.fill([(x*.75 + 2.6, 6), (x*.75 + 3.2, 6), (x + 6.8, H), (x + 4.0, H)], Lt, .9, .9); c.fill([(x*.75 + 2.9, 30), (x*.75 + 3.1, 30), (x + 5.8, H), (x + 5.0, H)], Hi, .5, .7)
        c.rect(-1, -2, 32, 9, D, 4, .8)
        if isl == "capein": c.rect(-1, 50, 32, 97, hx("#5f7868"), 14, .55); c.line([(30.4, 0), (30.4, 97)], .9, MZ); c.put(); continue
        c.rect(-1, 78, 32, 110, RUST, 8, .7); torn(c, 5, 26, 62, 104)
        for y in (13, 20, 28): c.line([(-1, y), (5, y - 1.4), (11, y - 7)], 1.0, D, .5, .6, True)
        meander(c, [(-1, 84), (30.0, 88), (30.0, 22)], 4.4); c.line([(30.7, 0), (30.7, 108)], .7, CGS); c.put()
    # ---- skirt cloths: y = cm below the belt
    def strip(isl, W, H, tip, yb, seed):
        c = C(isl, (-W, 0, W, H), CG); folds(c, (-W*.55, -W*.1, W*.35), 0, H, W*.55, seed); c.rect(-W-1, -1, W+1, 7, CGD, 2.4, .85); c.rect(-W-1, yb, W+1, H+1, RUST, 5, .8); torn(c, seed, 12, yb - 8, H - 3); return c
    c = strip("panel", 8, 64, None, 44, 4); meander(c, [(-7.7 , -1), (-7.7, 47)], 2.7); meander(c, [(7.7, 47), (7.7, -1)], 2.7); c.put()
    c = strip("bstrip", 9, 54, None, 34, 7); meander(c, [(-8.7, -1), (-8.7, 36.5), (0, 47), (8.7, 36.5), (8.7, -1)], 3.0); c.put()
    c = C("over", (0, 0, 140, 45), LE); K = c.kx/c.ky; f = lambda x: 98 - float(np.interp(x + 20, OVA, OVZ))
    for i, x in enumerate(range(6, 140, 14)): c.k = c.ky; c.fill([(x, 0), (x + 3, 0), (x + 5, 44), (x - 3, 44)], LED, 1.0, .85); c.fill([(x + 6, 2), (x + 8, 2), (x + 11.5, 44), (x + 6, 44)], LEL, .9, .9); c.fill([(x + 7, 10), (x + 7.6, 10), (x + 9.6, 44), (x + 8, 44)], LES, .5, .5)
    c.rect(-2, -1, 142, 6, LED, 2, .8); c.b = tuple(b*K if i % 2 == 0 else b for i, b in enumerate(c.b)); c.kx /= K; X = np.linspace(0, 140, 15); E = [(x*K, f(x) - .5) for x in X]; c.fill([(x, y - 5) for x, y in E] + [(150*K, 60), (-10*K, 60)], CGD, 1.2, .5); meander(c, E, 3.7); c.line([(x, y + .4) for x, y in E], .7, CGS); c.put()
    c = C("skirt", (0, 0, 46, 76), CG); folds(c, range(5, 46, 8), 0, 78, 8, 2); c.rect(-1, -1, 47, 24, CGD, 6, .85); c.rect(-1, 56, 47, 78, RUST, 6, .75); torn(c, 9, 26, 44, 72); meander(c, [(.5, 20), (.5, 64), (47, 60.5)], 4.0); c.line([(.2, 0), (.2, 76)], .7, CGS); E = [(46*i/9, 97 - h - .2) for i, h in enumerate(HEMS)]; c.line(E, .7, hx("#8a7460"), .05, .9); c.put()
    c = C("under", (0, 0, 10, 10), hx("#33372f")); [c.fill([(x, -1), (x + .4, -1), (x + 1, 11), (x - .4, 11)], hx("#4a5247"), .3, .9) for x in (1, 3.4, 5.6, 8)]; c.rect(-1, 7, 11, 11, hx("#4e6054"), 1.6, .5); c.put()
    # ---- belt, chains, buckle
    c = C("belt", (0, 0, 52, 7), CG); c.k = abs(c.ky); c.rect(-1, .6, 53, 2.2, CGL, .5, .9); c.rect(-1, 5.2, 53, 8, CGD, .5, .9); c.rect(-1, -1, 53, .6, LEL); c.rect(-1, .5, 53, .75, LINE); c.rect(-1, 6.3, 53, 8, LEL); c.rect(-1, 6.15, 53, 6.35, LINE); links(c, 4, 53, 3.4, 2.1, 2.7); c.put()
    c = C("chain", (0, 0, 46, 3.6), LED); c.k = abs(c.ky); links(c, 0, 47, 1.8, 2.0, 3.0); c.put()
    c = C("buck", (-6.4, -6.4, 6.4, 6.4), GOLD); c.ell(-1.4, -2, 6, 5.2, GL, 1.2, .85); c.ell(1.2, 5, 4.4, 2, GD, .9, .7); c.line(closed(circ(0, 0, 5.25)), .25, GD); c.line(closed(circ(0, 0, 4.4)), .55, GD); c.line(circ(0, 0, 4.55)[24:47], .3, GLL); c.ell(0, 0, 4.15, 4.15, LINE); c.ell(0, 0, 3.9, 3.9, GRD); glow(c, circ(0, 0, 3.9), 110)
    EY = [(3.4*math.cos(a), 1.75*math.sin(a)*abs(math.sin(a))**.35) for a in np.linspace(0, 2*math.pi, 41)]; c.fill(EY, GRL); glow(c, EY, 255); c.ell(0, 0, 1.55, 1.55, GRD); glow(c, circ(0, 0, 1.55), 90); c.line(closed(circ(0, 0, 1.0)), .35, GRL); c.ell(0, 0, .4, .4, (255, 255, 255)); glow(c, circ(0, 0, .5), 255)
    for s in (-1, 1): P = [(3.1*math.sin(a), s*3.1*math.cos(a)) for a in np.linspace(-.8, .8, 12)]; c.line(P, .45, GR); GEMS.append((c, P, 255, .45))
    c.put(); c = C("pelvis", (0, 103, 20, 80), CGD); c.put()
    c = C("pend", (0, 0, 6, 8), GOLD); c.rect(-1, -1, 7, 2.2, GD); c.rect(1.4, 2.4, 3, 9, GLL, .3, .9); c.rect(-1, 2.1, 7, 2.5, LINE); c.put()
    # ---- legs: dark brown trousers, bronze pattern on the thigh
    c = C("leg", (-20, 92, 20, 47), hx("#46352c")); c.rect(-21, 93, -11.5, 45, LED, 2.4, .85); c.rect(12, 93, 21, 45, LED, 2.4, .85); c.rect(-21, 94, 21, 80, LED, 3, .8); c.rect(-3.5, 78, 2, 54, LEL, 1.8, .9); c.ell(-.5, 52, 4, 3, LES, 1.2, .7)
    for w, k in ((4.4, LINE), (3.8, LE), (.5, COL)): c.line([(-21, 62), (-6, 66), (6, 73), (21, 78)], w, k)
    for i in range(9): x = -17 + i*4.2; y = float(np.interp(x, [-21, -6, 6, 21], [62, 66, 73, 78])); c.line([(x - 1.2, y - 1), (x - 1.0, y + .9), (x + .8, y + 1.3), (x + .9, y - .2)], .4, COL)
    c.line(closed(circ(1, 61, 3, 3.2)), .4, COL); c.line(closed(circ(1, 61, 1.5, 1.6)), .35, COL); c.put()
    # ---- gloves
    c = C("fore", (-11, F0, 11, F1), LE); c.rect(-12, F0 - 1, -7, F1 + 1, LED, 1.4, .8); c.rect(7, F0 - 1, 12, F1 + 1, LED, 1.4, .8); c.rect(-12, F0 - 1, 12, F0 + 1.2, COL); c.rect(-12, F0 + 1.1, 12, F0 + 1.5, LINE)
    for y in (28, 35, 42): c.rect(-12, y, 12, y + 2.3, LINE); c.rect(-12, y + .2, 12, y + 2.1, LEL); c.rect(-12, y + .4, 12, y + 1.0, LES, .2, .9)
    c.put()
    c = C("plate", (-5, 22.4, 5, 46.2), PL); plate(c, -.4, 33, 2.8, 6); scratch(c, 6, 2, 9); E = [(-4.4, 25.9), (0, 23.1), (4.4, 25.9)]; Q = [(-4.4, 44.0), (0, 45.4), (4.4, 44.0)]; edge(c, E + Q[::-1] + [E[0], E[1]], 1.15); cog(c, 0, 38.2, 2.9, 8, .6); stone(c, 0, 38.2, 1.6); cog(c, 0, 27.4, 1.9, 8, .6); stone(c, 0, 27.4, 1.0); [glowline(c, [(s*2.6, 33.6), (s*2.6, 31.2), (s*1.2, 31.2)], .3) for s in (-1, 1)]; c.put()
    c = C("snake", (0, 0, 4, 40), GOLD); c.rect(-1, -1, .8, 41, GD, .3, .8); c.rect(3.2, -1, 5, 41, GD, .3, .8); c.rect(1.4, -1, 2.6, 41, GL, .4, .9)
    for i, y in enumerate(np.arange(8, 41, 2.2)): c.line([(0, y + .8), (1, y), (2, y + .8), (3, y), (4, y + .8)], .22, COD, 0, .85); c.ell(2, y + .1, .35, .4, GLL, .05, .9)
    c.ell(2, 2.6, 1.2, 2.2, GLL, .4, .7); c.line([(2, 0), (2, 5)], .25, GD)
    for x in (.7, 3.3): c.ell(x, 3.4, .62, 1.1, LINE); c.ell(x, 3.4, .45, .85, GRL); glow(c, circ(x, 3.4, .45, .85), 255)
    c.put()
    # fist: x 0..360 from the back of the hand over the knuckles, y -4..4 along the grip
    c = C("fist", (0, -4, 360, 4), LE); c.k = abs(c.ky); c.rect(10, -5, 90, 5, LEL, .8, .8); c.rect(118, -5, 262, 5, SKIN, .1); c.rect(112, -5, 119, 5, LINE, .08, .9); c.rect(215, -5, 262, 5, SKS, .5, .9); c.rect(262, -5, 266, 5, LINE, .08, .8)
    for y in (-1.75, .15, 2.05): c.rect(75, y - .1, 262, y + .1, hx("#6d3a2b"), .05, .9)
    for y in (-2.9, -.8, 1.1, 3): c.ell(165, y, 26, .45, SKL, .25, .9); c.ell(88, y, 16, .5, LES, .2, .9)
    c.put()
    c = C("palm", (0, 0, 20, 8), LE); c.rect(-1, -1, 21, 1.2, LED, .5, .8); c.ell(15, 5, 4, 2.4, LEL, .9, .8); c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.6, 7, 9, SKL, .8, .7); c.rect(-1, -1, 7, 3.2, LE); c.rect(-1, 3.1, 7, 3.4, LINE); c.rect(-1, 3.4, 7, 4.2, SKS, .3, .8); c.put()
    # ---- boot: half round (0 front..17 back), z down
    c = C("boot", (0, BZ0, 17, BZ1), PL); c.rect(12.5, 50, 18, 6, LED, 1.6, .8); c.rect(9, 50, 14, 6, LE, 1.2, .8); c.rect(.6, 36, 2.6, 13, PLS, .7, .9); c.rect(6.4, 34, 8, 14, PLL, .7, .9); c.line([(10.4, 43), (10.0, 14)], .35, GOLD); c.line([(10.7, 43), (10.3, 14)], .2, LINE); c.line([(-.1, 40), (-.1, 12)], .35, LINE)
    c.rect(-1, 50, 18, 43.4, LE); c.rect(-1, 48, 18, 46, LEL, .5, .9); edge(c, [(-1, 48.6), (18, 48.6)], .9); edge(c, [(-1, 43.8), (18, 43.8)], .9); [rivet(c, x, 46.2, .4) for x in (7.5, 11, 14.5)]
    glowline(c, [(6.8, 38.4), (4.2, 34.6), (4.2, 22), (5.6, 17.6)], .75); c.rect(-1, 14.2, 18, 11.6, LINE); c.rect(-1, 13.9, 18, 11.9, GOLD); c.rect(-1, 13.5, 18, 12.9, GLL, .1, .9); c.put()
    c = C("knee", (-6, 0, 6, 19), CO); c.fill([(0, 0), (0, 19), (-7, 12), (-7, 7)], COL, .4, .9); c.fill([(0, 0), (0, 19), (7, 12), (7, 7)], COD, .5, .45); c.line([(0, 1), (0, 18)], .4, GLL, .06, .95); TP = [(-5.5, 8.6), (0, 1.3), (5.5, 8.6)]; BT = [(5.5, 11.0), (0, 17.0), (-5.5, 11.0)]; edge(c, TP + BT + [TP[0], TP[1]], 1.2)
    for s in (-1, 1): c.line([(s*1.0, 7), (s*2.8, 8.6), (s*2.8, 11.2), (s*1.1, 12.4), (s*1.1, 9.8)], .4, LINE)
    c.put()
    c = C("foot", (0, 0, 26, 9), LE); c.rect(-1, -1, 27, 2.4, LEL, 1.1, .85); c.rect(-1, 4.8, 27, 7.4, LED, 1.0, .85); c.fill([(18.4, -1), (17.4, 3.4), (18.6, 7.3), (27, 7.3), (27, -1)], GOLD); c.ell(22, 1.6, 2.6, 1.3, GLL, .7, .95); c.rect(17, 5.2, 27, 7.4, GD, .8, .7); c.line([(18.4, -1), (17.4, 3.4), (18.6, 7.3)], .35, LINE); c.rect(-1, 7.2, 27, 10, hx("#2f2019")); c.line([(-1, 7.2), (27, 7.2)], .35, LES)
    B = [(8.4, -1), (15.0, -1), (14.6, 3.4), (12.6, 5.6), (8.4, 4.4)]; c.fill(B, PL); c.ell(11.8, 1.0, 2.4, 1.3, PLS, .6, .95); edge(c, [(8.4, -1), (8.4, 4.4), (12.6, 5.6), (14.6, 3.4), (15.0, -1)], .8); edge(c, [(11.8, -1), (11.4, 5)], .6); cog(c, 5.2, 2.0, 2.2, 8, .45); c.put()
    # ---- circlet: x half round (0 = brow), y down
    c = C("band", (0, 0, 180, 7), CO); c.k = abs(c.ky); c.rect(-1, 1.5, 181, 3.2, COL, .5, .95); c.rect(-1, 5, 181, 8, COD, .6, .9); c.rect(-1, -1, 181, .9, GOLD); c.rect(-1, .1, 181, .5, GLL, .08); c.rect(-1, .9, 181, 1.15, LINE); c.rect(-1, 6.0, 181, 8, GOLD); c.rect(-1, 6.2, 181, 6.55, GLL, .08); c.rect(-1, 5.75, 181, 6.0, LINE)
    for x in (20, 48, 62, 100, 125, 150): c.line([(x - 5, 4.8), (x, 2.2), (x + 5, 4.8)], .4, LINE)
    c.put()
    c = C("spike", (0, 0, 4, 14), GOLD); c.rect(-1, -1, 2, 15, GL, .3, .95); c.rect(2, -1, 5, 15, CO, .3, .85); c.line([(2, -1), (2, 15)], .35, GLL, .05); c.rect(-1, 11.4, 5, 15, COD, .8, .7); c.line([(0, 10.4), (2, 11.6), (4, 10.4)], .4, LINE); c.put()
    c = C("gem", (-2.1, -2.7, 2.1, 2.7), GOLD); c.ell(-.6, -1.4, 1.5, 1.6, GLL, .4, .8); c.ell(.8, 2, 1.2, .8, GD, .3, .8); stone(c, 0, 0, 1.5, 2.05); c.put()
    C("dark", (0, 0, 1, 1), hx("#231f1d")).put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "mage_g2.png")); g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "mage_g2_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
