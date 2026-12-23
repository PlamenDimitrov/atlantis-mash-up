"""Paints medic_g0.png and medic_g0_glow.png. Each island is drawn in its own centimetre space; canvas code from ../head/paint.py."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip()); SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#a86a49")
COR, CORD, CORL = hx("#6f4a39"), hx("#4a2f24"), hx("#95694f"); DK, DKD, DKL = hx("#4b3027"), hx("#33201a"), hx("#6d4a3b"); BOOT, BOOTD, BOOTL = hx("#6b4430"), hx("#472c20"), hx("#91624a"); BR, BRD, BRL = hx("#7d4f3a"), hx("#54332a"), hx("#a57256")
TEAL, TEALD, TEALL = hx("#8c6345"), hx("#5c3d2a"), hx("#b48a66"); GOLD, GD, GL = hx("#b98947"), hx("#77501f"), hx("#e8c27c"); LINE = hx("#25140f"); GEM, GEML, GEMD = hx("#a8804f"), hx("#dcb57c"), hx("#6b4a28"); S = 3; PAD = 8
def cat(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)
class C:
    def __init__(c, isl, box, bg):          # box: left, top, right, bottom in the island's own units (top may be larger than bottom)
        c.isl, c.b = isl, box; x, y, w, h = ISL[isl]; c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg); c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def _m(c, q, blur, al):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(q, fill=round(255*al)); return m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1)))
    def raw(c, q, col, blur=0, al=1): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c._m(q, blur, al))
    def fill(c, P, col, blur=0, al=1): c.raw([c.px(p) for p in P], col, blur, al)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1, curve=False, taper=False):
        q = [c.px(p) for p in P]; q = cat(q, 12*len(q)) if curve else np.array(q, float); m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); n = len(q); W = w*c.k
        if taper:
            for i in range(n - 1): a = max(1, W*(1 - .8*i/n)); d.line([tuple(q[i]), tuple(q[i+1])], fill=round(255*al), width=round(a)); d.ellipse((q[i][0]-a/2, q[i][1]-a/2, q[i][0]+a/2, q[i][1]+a/2), fill=round(255*al))
        else: d.line([tuple(p) for p in q], fill=round(255*al), width=max(1, round(W)), joint="curve")
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def gold(c, P, w, curve=False, taper=False):       # a gold trim: dark edge, gold, light on top
        c.line(P, w + .35, LINE, 0, .9, curve, taper); c.line(P, w, GOLD, 0, 1, curve, taper); up = .16*w*np.sign(c.ky); Q = [(p[0] - .06*w, p[1] - abs(up)*(1 if c.ky > 0 else -1)) for p in P]; c.line(Q, w*.36, GL, 0, .95, curve, taper)
    def dia(c, x, y, rx, ry, gem=True):
        D = lambda k: [(x, y + ry*k), (x + rx*k, y), (x, y - ry*k), (x - rx*k, y)]; c.fill(D(1.15), LINE); c.fill(D(1), GOLD); c.fill([(x, y + ry), (x, y + ry*.6), (x - rx*.6, y), (x - rx, y)], GL)
        if gem: q = D(.62); c.fill(q, GEM); s = 1 if c.ky < 0 else -1; c.fill([q[0], (x, y), q[3]], GEML); c.fill([q[2], (x, y), q[1]], GEMD); GEMS.append((c, D(.62)))
    def scroll(c, x, y, r, sx=1, sy=1, w=.5): c.gold([(x + sx*r*(1 - t/16)*math.cos(t*.42), y + sy*r*(1 - t/16)*math.sin(t*.42)) for t in range(14)], w, True, True)
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(COR, np.uint8)

def rivet(c, x, y, r=.55): c.ell(x, y, r*1.25, r*1.25, LINE); c.ell(x, y, r, r, GOLD); c.ell(x - r*.25, y - r*.3*np.sign(c.ky), r*.45, r*.45, GL)
def cross(c, x, y, r, w, fill, edge, lite):       # medic's cross
    P = lambda r, w: [(x - w, y - r), (x + w, y - r), (x + w, y - w), (x + r, y - w), (x + r, y + w), (x + w, y + w), (x + w, y + r), (x - w, y + r), (x - w, y + w), (x - r, y + w), (x - r, y - w), (x - w, y - w)]
    c.fill(P(r + .85, w + .85), LINE); c.fill(P(r + .6, w + .6), edge); c.fill(P(r + .1, w + .1), LINE); c.fill(P(r, w), fill); return P(r, w)
def buckle(c, x, y, w, h, t=.6): c.gold([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (x - w, y - h), (x + w*.4, y - h)], t); c.line([(x - w, y), (x + w*.5, y)], t*.7, GL)
def main():
    t = lambda x, z: (math.degrees(math.asin(max(-1, min(1, (abs(x)/smooth(TOR, z)))) ** (1/.92)))/90*20*(1 if x >= 0 else -1), z); T = lambda P: [t(*p) for p in P]; mir = lambda P: [(-x, z) for x, z in P]
    # ---- front: x = degrees/90*20 round the body, y = height in cm
    c = C("tfront", (-20, Z1, 20, Z0), SKIN)
    for s in (-1, 1):
        c.rect(s*21, 126.5, s*16.5, 118, SKS, 1.8, .45); c.line(T([(s*1.4, 134.6), (s*5, 134.4), (s*9.5, 135.4)]), .8, SKS, .5, .75, True); c.line(T([(s*2, 135.6), (s*6, 135.5), (s*9, 136.4)]), .7, SKL, .5, .7, True); c.ell(t(s*5.5, 126.5)[0], 126.8, 3.4, 2.4, SKL, 1.5, .85); c.ell(t(s*12, 131)[0], 131, 2.4, 2.4, SKL, 1.6, .5)
    c.ell(0, 135.2, .7, .9, SKD, .5, .6); c.line([(0, 121), (0, 124.5), (0, 127.8)], 1.1, SKD, .45, .9, True, True); c.ell(0, 122.5, 2.4, 2.6, SKS, .9, .7)
    # shoulder straps with buckles
    for s in (-1, 1):
        L_ = [(s*7.6, 125.5), (s*8.2, 131), (s*7.6, 139)]; R_ = [(s*10.8, 139), (s*11.6, 131), (s*11.0, 125.5)]; q = T(L_ + R_); c.fill(q, SKD, .6, .7); c.fill(q, LINE); m_ = T([(s*8.0, 125.5), (s*8.6, 131), (s*8.0, 139), (s*10.4, 139), (s*11.2, 131), (s*10.6, 125.5)]); c.fill(m_, COR); c.line(T([(s*9.2, 126), (s*9.8, 131), (s*9.2, 139)]), .9, CORL, .35, .8); x = t(s*9.8, 130.5)[0]; c.gold([(x - 1.75, 129), (x - 1.75, 132), (x + 1.75, 132), (x + 1.75, 129), (x - 1.75, 129)], .6)
    top = [(15.2, 123.8), (12.6, 126.2), (9.8, 127.4), (6.6, 126.8), (3.2, 124.4), (0, 120.6)]; top = top + mir(top[::-1])[1:]
    c.fill([(21, 123.8)] + T(top) + [(-21, 123.8), (-21, 95), (21, 95)], COR)
    for s in (-1, 1):
        c.rect(s*21, 125, s*14, 95, CORD, 1.8, .85); q = t(s*6.4, 121); c.ell(q[0], 116.4, 6.4, 1.9, CORD, .8, .95); c.ell(q[0], 121.8, 5.2, 3.4, CORL, 1.6, .9); c.ell(q[0] - 1.3, 123.6, 2.4, 1.1, hx("#c0937a"), .8, .85); c.line(T([(s*7.4, 126.6), (s*7.9, 121), (s*7.0, 116)]), .2, LINE, 0, .7, True)
        cup = [(0.6, 118.6), (2.6, 116.2), (6, 115.0), (9.6, 115.8), (12.4, 118.2), (13.6, 122)]; c.gold(T([(s*x, z) for x, z in cup]), .75, True)
        # side panels with straps, light seams
        c.line(T([(s*8.6, 114.5), (s*7.0, 107), (s*7.6, 97)]), .75, GD, .1, .95, True); c.line(T([(s*8.6, 114.5), (s*7.0, 107), (s*7.6, 97)]), .4, hx("#a8764a"), .1, .95, True); c.line(T([(s*4.4, 112.5), (s*3.4, 106)]), .2, LINE, 0, .5, True)
        for z in (111, 106.5, 102): c.rect(s*13.4, z + 1.3, s*21, z - 1.3, LINE); c.rect(s*13.6, z + 1.1, s*21, z - 1.1, BR); c.rect(s*13.6, z + 1.0, s*21, z + .3, BRL, .2, .85); rivet(c, s*14.4, z, .4)
        # gold scrolls round the cross
        c.scroll(s*5.4, 112.6, 1.4, -s, 1, .5); c.gold([(s*6.4, 111.4), (s*5.2, 109.6), (s*6.6, 107.6), (s*5.6, 105.4)], .5, True, True); c.scroll(s*4.2, 101.4, 1.5, s, -1, .5); c.gold([(s*1.0, 98), (s*2.6, 100), (s*3.2, 103.2), (s*5.6, 104.8)], .55, True, True); c.gold([(s*3.0, 98.4), (s*5, 100), (s*7.4, 99.2)], .45, True, True)
    c.rect(-21, 99.5, 21, 95, CORD, 1.0, .7); c.gold(T(top), 1.0, True)
    for s in (-1, 1): c.scroll(s*2.9, 121.8, 1.35, s, 1, .5)
    c.gold([(0, 103.4), (0, 96)], .5); c.dia(0, 117.4, 1.5, 2.3); GEMS.append((c, cross(c, 0, 108.7, 3.1, 1.15, GEM, GOLD, GL))); c.fill([(-1.0, 111.7), (1.0, 111.7), (1.0, 109.8), (-3.0, 109.8), (-3.0, 109), (-1, 108.6)], GEML, .35, .75); c.put()
    # ---- back, mirrored: 0 = spine
    c = C("tback", (0, Z1, 20, Z0), SKIN); c.rect(-1, 134, .6, 118, SKS, .5, .9); c.ell(7.5, 128.5, 3.4, 3.6, SKL, 1.7, .7); c.line([(4.2, 131), (5.2, 126), (9, 122.6)], .8, SKS, .6, .8, True); c.rect(17.5, 126.5, 21, 118, SKS, 1.6, .45)
    for w, k in ((3.4, LINE), (2.9, COR), (.9, CORL)): c.line([(11.5, 139), (6, 132.5), (0, 126.6), (9, 117)], w, k)
    B = [(-1, 116.8), (3.0, 116.8), (4.2, 119.4), (12, 120.6), (21, 123.8)]; c.fill(B + [(21, 95), (-1, 95)], COR); c.rect(13, 124, 21, 95, CORD, 1.8, .7); c.rect(5, 117, 9, 98, CORL, 1.6, .65)
    c.rect(-1, 116.8, 2.6, 95, SKS); c.rect(-1, 117, 2.6, 114.5, SKD, .7, .7); c.gold([(2.9, 118), (2.9, 95)], .35)
    for k in range(5):
        z = 115 - 3.9*k
        for a, b in (((3.6, z), (-.6, z - 2.4)), ((3.6, z - 3.9), (-.6, z - 1.5))): c.line([a, b], .8, LINE); c.line([a, b], .5, BR)
        rivet(c, 3.9, z, .5)
    c.line([(9.8, 119.6), (9.0, 108), (9.6, 96)], .7, GD, .1); c.line([(9.8, 119.6), (9.0, 108), (9.6, 96)], .35, hx("#a8764a"), .1)
    for z in (111, 106.5, 102): c.rect(12.6, z + 1.3, 21, z - 1.3, LINE); c.rect(12.8, z + 1.1, 21, z - 1.1, BR); c.rect(12.8, z + 1.0, 21, z + .3, BRL, .2, .85); rivet(c, 13.6, z, .4)
    c.gold(B[1:], .95); c.rect(-1, 98.5, 21, 95, CORD, .8, .6); c.put()
    # ---- upper arm: x round (0 outside), y along
    c = C("arm", (-13, A0, 13, A1), SKIN); c.rect(-14, 2, -8.5, 41, SKS, 1.8, .85); c.rect(8.5, 2, 14, 41, SKS, 1.8, .85); c.ell(-.5, 4, 5, 5, SKL, 2.2, .8); c.rect(-3, 17, 1.5, 28, SKL, 1.6, .7); c.line([(-7, 7), (-3, 10.4), (3, 10.4), (7, 7)], .8, SKS, .7, .6, True); c.rect(-14, 16, 14, 17.8, SKD, .5, .7)
    c.rect(-14, 11.0, 14, 16.4, COR); c.rect(-14, 11.6, 14, 12.6, CORL, .3, .9); c.rect(-14, 14.2, 14, 14.9, CORL, .3, .8)
    for y in (11.2, 13.65, 16.25): c.rect(-14, y - .16, 14, y + .16, LINE)
    c.fill([(-2.6, 13.75), (0, 11.2), (2.6, 13.75), (0, 16.3)], LINE); c.gold([(-1.9, 13.75), (0, 11.8), (1.9, 13.75), (0, 15.7), (-1.9, 13.75)], .6); c.fill([(-.8, 13.75), (0, 12.9), (.8, 13.75), (0, 14.6)], GL); c.put()
    # ---- cloths
    def cloth(isl, W, Hh, base, dark, lite, g=1.3, low=None):
        c = C(isl, (-W, 0, W, Hh), base); c.rect(-W-1, -1, W+1, Hh*.18, dark, Hh*.06, .9); c.fill([(-W*.62, 0), (-W*.45, 0), (-W*.12, Hh*.75), (-W*.3, Hh*.75)], dark, .9, .7); c.fill([(W*.62, 0), (W*.45, 0), (W*.12, Hh*.75), (W*.3, Hh*.75)], dark, .9, .7); c.fill([(-W*.25, Hh*.12), (W*.25, Hh*.12), (W*.08, Hh*.7), (-W*.08, Hh*.7)], lite, 1.4, .75); c.rect(-W*.8, Hh*.55, W*.8, Hh*.85, lite, 2.2, .3)
        c.gold([(-W + g*.5, -1), (-W + g*.5, (low or Hh) - g*.5)] + [(0, Hh - g*.62)]*bool(low) + [(W - g*.5, (low or Hh) - g*.5), (W - g*.5, -1)], g); return c
    for isl in ("panelf", "panelb"):
        c = cloth(isl, 8, 33.5, TEAL, TEALD, TEALL, 1.35, 26)
        for s in (-1, 1): c.scroll(s*4.7, 24.4, 1.6, s, 1, .5); c.gold([(s*5.9, 12.5), (s*5.4, 16), (s*5.9, 19), (s*5.4, 21.6)], .45, True, True); c.gold([(s*.7, 30.4), (s*1.8, 28.6), (s*3.4, 27.8)], .4, True, True)
        if isl == "panelf": cross(c, 0, 20.6, 3.1, 1.1, GOLD, GOLD, GL); c.fill([(-1.0, 17.6), (1.0, 17.6), (1.0, 18.6), (-1.0, 19)], GL, .2, .9); c.fill([(-3, 19.6), (3, 19.6), (3, 20.2), (-3, 20.2)], GL, .2, .9)
        c.put()
    c = cloth("side", 17, 30, BR, BRD, BRL, 1.5)
    for s in (-1, 1): rivet(c, s*13.4, 22, .7); rivet(c, s*13.6, 11, .6); c.scroll(s*9.5, 25, 1.9, s, 1, .5)
    c.put()
    c = C("teal", (-55, 0, 55, 22), TEALD)
    for k in range(-9, 10): x = k*6; c.fill([(x - .6, 0), (x + .6, 0), (x + 2.4, 23), (x - 1.6, 23)], TEAL, .8, .95); c.fill([(x + .4, 6), (x + .9, 6), (x + 2.0, 23), (x + .4, 23)], TEALL, .6, .6)
    c.rect(-56, 19.4, 56, 23, TEAL, .2, .9); c.rect(-56, 19.2, 56, 19.5, hx("#3a241b")); c.rect(-56, 21.2, 56, 23, TEALL, .3, .7); c.put()
    c = C("sash", (-50, 0, 50, 4), TEAL); c.rect(-51, -1, 51, .9, TEALL, .3, .9); c.rect(-51, 2.6, 51, 5, TEALD, .6, .9); [c.line([(x, .4), (x + 6, 2.4), (x + 13, 3.2)], .25, TEALD, .05, .8, True) for x in range(-50, 50, 9)]; c.put()
    c = C("belt", (-50, 0, 50, 4.2), BR); c.rect(-51, .5, 51, 1.5, BRL, .3, .9); c.rect(-51, 3.0, 51, 5, BRD, .4, .9)
    for y in (.22, 3.98): c.rect(-51, y - .13, 51, y + .13, LINE)
    for y in (.75, 3.45): [c.line([(x, y), (x + .6, y)], .13, hx("#c89a74"), 0, .7) for x in np.arange(-50, 50, 1.2)]
    c.line([(12.5, 0), (15.4, 2.1), (12.5, 4.2)], .35, LINE); [c.ell(x, 2.1, .3, .3, LINE) for x in (7.5, 9.6, 11.7)]; c.rect(17, -1, 19.4, 5, BRD); c.rect(17.3, -1, 18.2, 5, BRL, .1, .8); c.put()
    c = C("buckle", (-4.6, -3.8, 4.6, 3.8), BR); c.rect(-5, -4, 5, -1.4, BRD, .4, .7); c.gold([(-3.7, -2.95), (3.7, -2.95), (3.7, 2.95), (-3.7, 2.95), (-3.7, -2.95), (0, -2.95)], 1.5); c.line([(-3.7, 0), (1.2, 0)], 1.2, LINE); c.line([(-3.7, 0), (1.0, 0)], .85, GL); c.put()
    c = C("pelvis", (0, 103, 20, 80), TEALD); c.rect(-1, 104, 21, 98, TEAL, .6, .8); c.put()
    c = C("leg", (-20, 92, 20, 47), SKIN); c.rect(-21, 93, -11.5, 45, SKS, 2.4, .85); c.rect(12.5, 93, 21, 45, SKS, 2.4, .85); c.rect(-4, 73, 2.5, 58, SKL, 2.2, .85); c.rect(-21, 80, 21, 71, SKD, 1.8, .75); c.rect(-21, 94, 21, 79, TEALD); c.ell(0, 51, 3, 2.4, SKL, 1, .6); c.put()
    # ---- pouch, vials, flask
    c = C("pouch", (-5, 0, 5, 12), BR); c.rect(-6, 7, 6, 13, BRD, 1.4, .85); c.fill([(-6, -1), (6, -1), (6, 5), (4.4, 6.2), (0, 7), (-4.4, 6.2), (-6, 5)], LINE); c.fill([(-6, -1), (6, -1), (6, 4.6), (4.2, 5.8), (0, 6.6), (-4.2, 5.8), (-6, 4.6)], BR); c.rect(-4.4, .5, 4.4, 2.2, BRL, .7, .9); c.line([(-4.6, 0), (-4.6, 11.6), (4.6, 11.6), (4.6, 0)], .2, LINE, 0, .8); c.line([(-5, 4.0), (-4, 5.2), (0, 6.0), (4, 5.2), (5, 4.0)], .13, hx("#c89a74"), 0, .7)
    c.rect(-.9, 5.4, .9, 9.2, LINE); c.rect(-.65, 5.4, .65, 9.0, BRL); c.rect(-1.4, 4.6, 1.4, 7.2, LINE); c.rect(-1.15, 4.85, 1.15, 6.95, hx("#a9a49c")); c.rect(-.8, 5.1, .4, 5.8, hx("#e6e2da"), .15); c.put()
    c = C("pside", (0, 0, 5, 12), BRD); c.rect(-1, -1, 6, 4.6, BR, .1); c.rect(-1, 4.6, 6, 4.9, LINE); c.rect(1.8, -1, 2.2, 13, BRL, .3, .6); c.rect(-1, -1, 6, 1, BRL, .5, .7); c.put()
    def shine(c, y0, y1, n=2):
        for k in range(n): c.rect((k + .22)/n, y0, (k + .34)/n, y1, (255, 255, 255), .012, .75)
    c = C("vial", (0, 0, 1, 19), GOLD); c.k = abs(c.ky); w = lambda y0, y1, k, b=0, al=1: c.rect(-.2, y0, 1.2, y1, k, b, al)
    WA, WL, WD = hx("#a5612c"), hx("#d99a5a"), hx("#6e3a1a"); w(-1, 3.3, GOLD); w(.7, 1.4, GL, .15); w(1.7, 2.3, GD, .1); w(3.2, 4.4, WL); w(4.3, 9.0, COR); w(4.6, 5.6, CORL, .3, .9); w(8.0, 9.0, CORD, .3); w(9, 14.6, WA); w(9, 10.2, WL, .4); w(13, 14.6, WD, .5, .8); w(14.6, 17.2, GOLD); w(15, 15.6, GL, .15); w(17.2, 20, hx("#c9d2d6"))
    for y in (3.25, 4.4, 9.0, 14.6): w(y - .13, y + .13, LINE)
    c.k = c.kx; shine(c, 9.2, 14.4); shine(c, 3.4, 4.2); GEMS.append((c, [(-.1, 9.2), (1.1, 9.2), (1.1, 14.5), (-.1, 14.5)])); c.put()
    c = C("flask", (0, 0, 1, 10), hx("#e6d8c0")); c.k = abs(c.ky); w = lambda y0, y1, k, b=0, al=1: c.rect(-.2, y0, 1.2, y1, k, b, al); w(-1, 1.7, hx("#b98a55")); w(.3, .7, hx("#dcb584"), .1); w(1.7, 2.3, hx("#f3e9d8")); w(2.3, 3.6, hx("#c9b08c")); w(3.6, 5.0, hx("#bfa07a"), .3); w(5.0, 8.8, WA); w(5.0, 5.4, WL, .1); w(7.6, 9.4, WD, .5, .9); w(9.2, 11, hx("#8a5a34")); w(1.6, 1.78, LINE); w(3.5, 3.9, hx("#8a5a34")); c.k = c.kx; shine(c, 4, 8.4, 1); GEMS.append((c, [(-.1, 5.1), (1.1, 5.1), (1.1, 8.6), (-.1, 8.6)])); c.put()
    # ---- bracer plate and forearm
    c = C("plate", (-5, 0, 5, 20), BR); c.rect(-6, 13, 6, 21, BRD, 2, .7); c.fill([(-1.8, 7), (0, 7), (0, 19), (-1.2, 19)], BRL, .6, .95); c.fill([(0, 7), (1.8, 7), (1.2, 19), (0, 19)], BRD, .5, .6); c.gold([(-4.4, -1), (-4.4, 19.2), (4.4, 19.2), (4.4, -1)], 1.05); c.gold([(-6, .7), (6, .7)], 1.2); c.dia(0, 4.7, 1.9, 3.0)
    for s in (-1, 1): rivet(c, s*3.0, 7.6, .5); rivet(c, s*2.9, 16, .5)
    c.put()
    c = C("fore", (-11, F0, 11, F1), DK); c.rect(-12, F0, -7, F1 + 1, DKD, 1.4, .8); c.rect(7, F0, 12, F1 + 1, DKD, 1.4, .8); c.rect(-12, F0 - 1, 12, F0 + 2.6, SKIN, .1); c.rect(-12, F0 + 2.4, 12, F0 + 2.8, LINE); c.rect(-12, F0 + 2.8, 12, F0 + 3.8, DKL, .3, .8)
    for y in (31, 36, 41): c.rect(-12, y - .15, 12, y + 2.6, LINE); c.rect(-12, y + .1, 12, y + 2.35, COR); c.rect(-12, y + .3, 12, y + 1.0, CORL, .2, .9)
    c.rect(-12, 46, 12, 49, DKL, .4, .6); c.put()
    # ---- fist: x 0..360 from the back of the hand over the knuckles, y along the grip
    c = C("fist", (0, -4.2, 360, 4.2), DK); c.k = abs(c.ky); c.rect(20, -5, 80, 5, DKL, .8, .7); c.rect(128, -5, 262, 5, SKIN, .1); c.rect(122, -5, 129, 5, LINE, .08, .9); c.rect(215, -5, 262, 5, SKS, .5, .9); c.rect(262, -5, 266, 5, LINE, .08, .8)
    for y in (-1.85, .15, 2.15): c.rect(75, y - .11, 262, y + .11, hx("#5a2c1e"), .05, .9)
    for y in (-3.0, -.85, 1.15, 3.1): c.ell(170, y, 26, .45, SKL, .25, .9)
    c.put()
    c = C("palm", (0, 0, 20, 8), DK); c.rect(-1, -1, 21, 1.2, DKD, .5, .8); c.ell(15, 5, 4, 2.4, DKL, .9, .8); c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.4, 7, 9, SKL, .8, .7); c.rect(-1, -1, 7, 3.2, DK); c.rect(-1, 3.1, 7, 3.5, LINE); c.put()
    c = C("hand", (-3, 0, 3, 4), BR); c.rect(-4, 0, 4, 1.4, BRL, .5, .7); c.gold([(-2.7, -1), (-2.7, 3.7), (2.7, 3.7), (2.7, -1)], .5); c.put()
    # ---- boot: half round (0 front..17 back), z down
    c = C("boot", (0, BZ0, 17, BZ1), BOOT); c.rect(12, 60, 18, 10, BOOTD, 2.0, .8); c.rect(1.5, 52, 4.5, 42, BOOTL, 1.2, .8)
    for z in (50, 46.4, 43): c.line([(-1, z), (4, z - 1.2), (9, z - .4)], .7, BOOTD, .4, .8, True); c.line([(-1, z - 1.1), (4, z - 2.3), (8, z - 1.7)], .6, BOOTL, .4, .8, True)
    c.rect(8.8, 34, 9.2, 13, BOOTD, .1, .9); c.rect(6, 33, 8.6, 14, BOOTL, .9, .5)
    for z in (30, 17.5):
        c.rect(-1, z + 1.7, 18, z - 1.7, LINE); c.rect(-1, z + 1.45, 18, z - 1.45, BR); c.rect(-1, z + 1.2, 18, z + .3, BRL, .2, .85); c.rect(13, z + 1.4, 18, z - 1.4, BRD, .8, .6); buckle(c, 8.4, z, 1.5, 1.7, .5)
    E = [(d/180*17, btop(d) - .45) for d in range(0, 181, 4)]; c.line(E, .8, BOOTL); c.put()
    for isl, hgt in (("cuff", 6.2), ("knee", 6.5)):
        c = C(isl, (0, 0, 16, hgt), BR); c.rect(-1, -1, 17, 1.6, BRL, .5, .9); c.rect(-1, 3.8, 17, 8, BRD, 1.0, .8); c.rect(11, -1, 17, 8, BRD, 1.8, .6); c.rect(-1, hgt - .5, 17, hgt - .2, LINE, 0, .8)
        if isl == "cuff": c.line([(.55, .5), (.55, hgt - 1.0), (17, hgt - 1.0)], .5, hx("#a8764a")); c.line([(3.6, .4), (3.3, 5.4)], .2, LINE, 0, .7); rivet(c, 2.2, 3.8, .35)
        c.put()
    # shin guard
    c = C("shin", (-6, 0, 6, 28), BR); c.rect(-7, 18, 7, 29, BRD, 3, .6); c.fill([(-3.4, 8), (0, 9), (0, 27), (-2.6, 27)], BRL, .7, .75); c.fill([(0, 9), (3.4, 8), (2.6, 27), (0, 27)], BRD, .6, .6); c.gold([(-5.3, -1), (-5.3, 27.1), (5.3, 27.1), (5.3, -1)], 1.15); c.gold([(-7, .9), (7, .9)], 1.5); c.dia(0, 5.8, 2.2, 3.5)
    for s in (-1, 1): rivet(c, s*3.6, 8.4, .55); rivet(c, s*3.4, 22, .5)
    c.put()
    # shoe: x heel..toe 26 cm, y from the top down to the sole
    c = C("foot", (0, 0, 26, 9), BOOT); c.rect(-1, -1, 27, 2.4, BOOTL, 1.1, .8); c.rect(-1, 4.8, 27, 7.4, BOOTD, 1.0, .85); c.rect(-1, 7.2, 27, 10, hx("#2f1f19")); c.rect(-1, 7.05, 27, 7.35, LINE); c.rect(-1, 7.9, 27, 8.2, hx("#5a4034"), .1, .8); c.line([(19.2, -1), (18.6, 4), (17.6, 7.1)], .22, LINE, 0, .85, True); c.line([(5.4, 7.1), (6.4, 3), (5, -1)], .2, LINE, 0, .7, True)
    c.fill([(10.2, -1), (16.2, -1), (17.4, 2.8), (14.6, 5.0), (10.6, 3.2)], LINE); c.fill([(10.5, -1), (15.9, -1), (16.9, 2.7), (14.5, 4.6), (10.9, 3.0)], BR); c.gold([(16.0, -1), (16.8, 2.7), (14.5, 4.5), (11.0, 2.9), (10.7, -1)], .5); c.ell(22, 1.8, 2.4, 1.0, hx("#ad7d62"), .7, .8); c.put()
    C("dark", (0, 0, 1, 1), hx("#3a241b")).put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g0.png")); g = Image.new("L", (1024, 1024))
    for c, P in []: x, y, *_ = ISL[c.isl]; ImageDraw.Draw(g).polygon([(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)], fill=255)
    g.convert("RGB").save(os.path.join(HERE, "medic_g0_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
