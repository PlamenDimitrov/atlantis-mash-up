"""Paints skeleton_archer.png and skeleton_archer_glow.png. Each island is drawn in its own space, about centimetres; canvas code from ../g0/paint.py."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
BO, BS, BL, BD, GAP = hx("#d8c5a2"), hx("#a98f6e"), hx("#f1e6cb"), hx("#745b44"), hx("#2f231c"); COR = BO
BR, BRD, BRL = hx("#7d4b36"), hx("#4c2c21"), hx("#a86f52"); RIM, RIML = hx("#8d7664"), hx("#b8a08a"); GRN, GRD, GRL = hx("#4f8662"), hx("#2f5a42"), hx("#7bb08a"); TEAL, TEALD, TEALL = hx("#3f7a6e"), hx("#234a45"), hx("#62a192"); RUST = hx("#8a5638")
WOOD, WD, WL = hx("#85502f"), hx("#4f2d1b"), hx("#b57a4c"); GOLD, GD, GL = hx("#b98947"), hx("#77501f"), hx("#e8c27c"); LINE = hx("#25140f"); GEM, GEML, GEMD = hx("#48cfc6"), hx("#b6fff2"), hx("#1f8890"); WRAP, WRD, WRL = hx("#a08a74"), hx("#6d5a4a"), hx("#c4ae95")
ICE, ICEL, ICED = hx("#7fd4e0"), hx("#c8f6fa"), hx("#3f98ac"); POT, POTL = hx("#5fd465"), hx("#c0ff9c"); GLASS = hx("#8fd8ea"); S = 3; PAD = 8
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

def buckle(c, x, y, w, h, t=.6): c.gold([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (x - w, y - h), (x + w*.4, y - h)], t); c.line([(x - w, y), (x + w*.5, y)], t*.7, GL)
def glow(c, P, a=255): GEMS.append((c, P, a))
def oval(x, y, rx, ry): return [(x + rx*math.cos(t/14*math.pi), y + ry*math.sin(t/14*math.pi)) for t in range(28)]
def strap(c, P, w, stitch=True):
    c.line([(x + .3, y - .9) for x, y in P], w + .6, GAP, .4, .7); c.line(P, w + .5, LINE); c.line(P, w, BR); up = np.sign(c.ky); d = nrm(np.array(P[-1], float) - P[0]); n = np.array([-d[1], d[0]]); n = n if n[1]*up < 0 else -n; off = lambda k: [(x + n[0]*k, y + n[1]*k) for x, y in P]
    c.line(off(w*.3), w*.22, BRL, .15, .9); c.line(off(-w*.36), w*.24, BRD, .15, .9)
def vial(c, x, y, ang, L, w, liquid, cork=True):      # a glass tube, cork at the top; ang: way it hangs
    d = np.array([math.sin(ang), math.cos(ang)*np.sign(c.ky)]); p = lambda t: tuple(np.array([x, y]) + d*L*t); s = np.array([abs(d[1]), -d[0]*np.sign(d[1])])*w*.25; h = lambda t: tuple(np.array(p(t)) - s)
    c.line([p(-.04), p(1.03)], w + .5, LINE); c.line([p(.12), p(1)], w, GLASS); c.line([p(.48), p(.98)], w*.8, liquid); c.line([p(-.02), p(.12)], w*.9, hx("#9c6b45")); c.line([h(.2), h(.9)], w*.2, (255, 255, 255), .05, .85); a, b = np.array(p(.16)), np.array(p(1)); q = np.array([d[1], -d[0]])*w*.5; glow(c, [tuple(a - q), tuple(a + q), tuple(b + q), tuple(b - q)], 200)
def bone(isl, L, W=10, spot=()):       # a round bone: light in the middle (front), shade at the back
    c = C(isl, (-W, 0, W, L), BO); c.rect(-W-1, -1, -W*.5, L+1, BS, W*.14, .9); c.rect(W*.5, -1, W+1, L+1, BS, W*.14, .9); c.rect(-W*.24, -1, W*.12, L+1, BL, W*.12, .9)
    for y in spot: c.rect(-W-1, y - .7, W+1, y + .7, BD, .5, .75)
    return c
def wraps(c, y0, y1, n, W):
    h = (y1 - y0)/n; c.rect(-W-1, y0 - .3, W+1, y1 + .3, LINE)
    for i in range(n): y = y0 + i*h; c.rect(-W-1, y + .1, W+1, y + h - .1, WRAP); c.rect(-W-1, y + .2, W+1, y + h*.4, WRL, .15, .9); c.rect(-W-1, y + h*.75, W+1, y + h, WRD, .2, .9); c.line([(-W, y + h*.5), (0, y + h*.9), (W, y + h*.4)], .18, WRD, .05, .8)
    for s in (-1, 1): c.rect(s*W*.6, y0, s*(W+1), y1, WRD, W*.1, .6)
def band(c, y0, y1, dk=0):
    c.rect(-99, y0 - .25, 99, y1 + .25, LINE); c.rect(-99, y0, 99, y1, BR); c.rect(-99, y0 + .1*(y1-y0), 99, y0 + .4*(y1-y0), BRL, .12, .9); c.rect(-99, y0 + .75*(y1-y0), 99, y1, BRD, .12, .9)
def main():
    # ---- face: x = degrees/5.2 round the head, y = height
    c = C("face", (-90/5.2, HT, 90/5.2, HB), BO)
    for s in (-1, 1):
        c.rect(s*18, 172, s*11.5, 152, BS, 1.6, .9); c.ell(s*6.6, 164.6, 2.8, 1.1, BL, .5, 1); c.fill([(s*6.6, 162.8), (s*13, 164.2), (s*13.6, 158.5), (s*9.2, 156.6), (s*6.4, 159.6)], GAP, .35, .95); c.line([(s*13.8, 164), (s*14, 158), (s*10, 154.6)], 1.1, BO, .3, .9, True)
        c.ell(s*4.75, 168.7, 3.75, 2.95, BD, .35, .9); c.ell(s*4.75, 168.6, 3.35, 2.6, hx("#0e2a2c")); c.ell(s*4.75, 168.5, 2.5, 2.0, hx("#127a80"), .6, .95); c.ell(s*4.75, 168.4, 1.65, 1.45, GEM, .3); c.ell(s*4.75, 168.4, .85, .8, (240, 255, 252), .15); glow(c, oval(s*4.75, 168.4, 2.1, 1.75))
        c.line([(s*1.2, 171.2), (s*4.6, 171.9), (s*8.4, 170.6)], .9, BL, .25, .95, True); c.fill([(s*.15, 166.6), (s*1.0, 164.9), (s*1.45, 163.3), (s*.5, 163.5), (s*.15, 164.2)], GAP); c.line([(s*2, 166), (s*2.6, 163.4)], .6, BS, .25, .8)
    c.rect(-7, 155.4, 7, 152, BS, .8, .75); c.ell(0, 155.6, 3.2, .9, BL, .5, .8)
    m_ = [(-6.4, 161.5), (-3, 162.0), (3, 162.0), (6.4, 161.5), (6.6, 159.4), (4.6, 157.4), (0, 156.8), (-4.6, 157.4), (-6.6, 159.4)]; c.fill(m_, BD, .25); c.fill([(x*.96, 159.5 + (y - 159.5)*.9) for x, y in m_], hx("#e9dcc0")); c.line([(-6.4, 159.6), (-3, 159.25), (3, 159.25), (6.4, 159.6)], .32, GAP, .03, 1, True)
    for k in range(-4, 5): x = k*1.35 + .0; c.line([(x, 161.8 - abs(k)*.06), (x*.98, 157.1 + abs(k)*.16)], .2, GAP, .03, .9)
    X = np.linspace(-17.4, 17.4, 41); rim = lambda x: 172 + tilt(x*5.2)
    c.fill([(x, rim(x) - .9) for x in X] + [(19, 186), (-19, 186)], BD, .5, .8); c.fill([(x, rim(x) - .15) for x in X] + [(19, 186), (-19, 186)], GRN)
    c.rect(-19, 186, 19, 181.4, GRL, 1.6, .55)
    for s in (-1, 1): c.fill([(s*19, 187), (s*13, 187), (s*13, 173.4), (s*19, 172.6)], GRD, .9, .6); c.line([(s*17, 172.4), (s*9, 175), (s*3, 175.4)], .5, GRD, .2, .8, True); c.line([(s*17.4, 175), (s*10, 178), (s*4, 178.6)], .6, GRD, .3, .7, True); c.ell(s*7.4, 174.6, 1.6, .9, RUST, .7, .7)
    c.line([(x, rim(x) + .15) for x in X], .5, GRD, .05); c.line([(x, rim(x) + 1.0) for x in X], .7, GRL, .2, .8); P = lambda r, w: [(-w, r), (w, r), (w, w), (r, w), (r, -w), (w, -w), (w, -r), (-w, -r), (-w, -w), (-r, -w), (-r, w), (-w, w)]
    for r, w, k in ((2.65, 1.15, GRD), (2.4, .9, hx("#ead9b4"))): c.fill([(x*1.05, 177.3 + y) for x, y in P(r, w)], k)
    c.put()
    # ---- back of the head, mirrored: 0 = spine
    c = C("hback", (0, HT, 90/5.2, HB), BO); c.rect(-1, 166, 19, 152, BS, 1.6, .9); c.line([(0, 164), (8, 163), (14, 160)], .6, BD, .4, .7, True); X = np.linspace(-1, 18, 30); rim = lambda x: 172 + tilt(180 - max(x, 0)*5.2)
    c.fill([(x, rim(x) - .9) for x in X] + [(19, 186), (-2, 186)], BD, .5, .8); c.fill([(x, rim(x) - .15) for x in X] + [(19, 186), (-2, 186)], GRN); c.rect(-1, 186, 19, 180, GRL, 1.6, .5); c.fill([(13, 187), (19, 187), (19, 172.6), (13, 171.6)], GRD, .9, .6)
    for y in (170.4, 173, 176, 180): c.line([(0, 169.6), (6, y*.6 + 169.6*.4 + .5), (17.4, y)], .7, GRD, .25, .85, True); c.line([(0, 170.4), (6, y*.6 + 169.6*.4 + 1.3), (17.4, y + 1)], .5, GRL, .2, .8, True)
    c.line([(x, rim(x) + .1) for x in X], .5, GRD, .05); c.put()
    # ---- ribs: x = degrees/90*23.5 round the chest, y = height
    Z = (139.6, 134.9, 130.2, 125.5, 120.8, 116.1, 111.6)
    def rib_(c, P, w=2.7): c.line([(x, y - .35) for x, y in P], w + .7, BD, .15, 1, True); c.line(P, w, BO, .05, 1, True); c.line([(x, y + .5) for x, y in P], w*.36, BL, .2, .9, True); c.line([(x, y - .95) for x, y in P], w*.26, BS, .15, .9, True)
    c = C("ribf", (-23.5, RT, 23.5, RB), GAP)
    c.rect(-3, 125, 3, 103, BD, .3)
    for y in (122, 118, 114, 110, 106): c.rect(-2.6, y + 1.5, 2.6, y - 1.5, BS); c.rect(-2.3, y + 1.3, 2.3, y - .2, BO, .3)
    for s in (-1, 1):
        for i, z in enumerate(Z): rib_(c, [(s*24.5, z), (s*17, z - 2.0), (s*10, z - 2.0), (s*2.2, z + .6)] if i < 4 else [(s*24.5, z), (s*17, z - 2.2), (s*11, z - 1.6), (s*(2.6 + (i - 4)*2.4), z + 5.2 - (i - 4)*1.2)])
        rib_(c, [(s*1.6, 126), (s*5, 119.5), (s*11, 111.5), (s*17, 108.5)], 2.3); rib_(c, [(s*1.5, 142.6), (s*10, 144.4), (s*24, 143.2)], 2.5); c.rect(s*25, 147, s*20, 103, GAP, 2.2, .5)
    c.fill([(-3.4, 143.4), (3.4, 143.4), (2.6, 138), (2.0, 128), (0, 122.6), (-2.0, 128), (-2.6, 138)], BD); c.fill([(-2.9, 143), (2.9, 143), (2.1, 138), (1.5, 128.4), (0, 124), (-1.5, 128.4), (-2.1, 138)], BO); c.fill([(-2, 142.4), (1, 142.4), (.4, 130), (-1, 130)], BL, .4, .9)
    strap(c, [(-15.5, 147), (-8, 134.5), (4, 124.5), (24.5, 113.6)], 4.2); strap(c, [(15.5, 147), (8, 134.5), (-4, 124.5), (-24.5, 113.6)], 4.2)
    for x, y in ((14, 119.3), (-14.5, 119), (11.6, 140.6)): c.rect(x - .8, y + .7, x + .8, y - .7, LINE); c.rect(x - .6, y + .5, x + .6, y - .5, RIML)
    for x, y, k in ((4.4, 135.6, POT), (-.6, 131.2, POT), (-6.0, 127.2, hx("#46bfe6"))): vial(c, x - 1.6, y + 1.6, .62, 9.6, 2.5, k)
    c.line([(6.6, 133), (-6.0, 122.6)], 2.0, LINE); c.line([(6.6, 133), (-6.0, 122.6)], 1.5, BR); c.line([(6.4, 133.4), (-6.2, 123)], .4, BRL, .1, .9); c.put()
    # back: x from her left (-) to her right (+)
    c = C("ribb", (-23.5, RT, 23.5, RB), GAP)
    for s in (-1, 1):
        for z in Z: rib_(c, [(s*24.5, z), (s*16, z + 2.4), (s*8, z + 4.2), (s*1.5, z + 4.6)])
        q = [(s*5.5, 142), (s*15.5, 143.2), (s*17, 139), (s*11, 126), (s*8, 126.6)]; c.fill(q, BD, .25); c.fill([(x*.97 + s*.3, y*.96 + 137*.04) for x, y in q], BO); c.line([(s*6.8, 139.4), (s*15.6, 141.4)], 1.2, BL, .3, .95); c.fill([(s*8, 137), (s*13.4, 138), (s*10, 128)], BS, .8, .7); c.rect(s*25, 147, s*20, 103, GAP, 2.2, .5)
    for k in range(10): y = 144 - k*4.2; c.fill([(-3, y + 1.4), (3, y + 1.4), (2.2, y - 1.8), (0, y - 2.6), (-2.2, y - 1.8)], BD); c.fill([(-2.5, y + 1.2), (2.5, y + 1.2), (1.7, y - 1.4), (0, y - 2.0), (-1.7, y - 1.4)], BO); c.rect(-1.6, y + 1, 1.6, y + .1, BL, .2, .9)
    strap(c, [(-15.5, 147), (-6, 132), (8, 120), (24.5, 113.6)], 4.2); strap(c, [(15.5, 147), (4, 126), (-10, 117), (-24.5, 113.6)], 4.2); c.put()
    # ---- limbs
    c = bone("uarm", 27, 10, (3.4, 23.4)); c.rect(-3, 4, 3, 8, BS, 1, .5); wraps(c, 13.4, 17.4, 2, 10); c.put()
    c = bone("farm", 26, 10)
    for x in (-10, 0, 10): c.rect(x - 1.0, 1.5, x + 1.0, 9, GAP, .2)
    c.rect(-11, 5.6, 11, 9, BD, .8, .7); c.rect(-11, 6.7, 11, 24, TEAL); c.rect(-11, 6.7, 11, 7.5, TEALL, .1); c.rect(-11, 7.5, 11, 8.3, TEALD, .3, .8)
    for y in (10, 14.8, 20): band(c, y, y + 1.9)
    for s in (-1, 1): c.rect(s*7, 6.7, s*11, 24, TEALD, 1.2, .45)
    q = [(.6, 6.4), (8.4, 6.4), (7.4, 23.6), (1.6, 23.6)]; c.fill(q, LINE); c.fill([(1, 6.7), (8, 6.7), (7, 23.2), (2, 23.2)], RIM); c.fill([(1.8, 7.8), (7.2, 7.8), (6.3, 22.2), (2.7, 22.2)], LINE); c.fill([(2, 8), (7, 8), (6.1, 22), (2.9, 22)], BR); c.fill([(2.6, 8.4), (4.3, 8.4), (4.2, 21.4), (3.2, 21.4)], BRL, .4, .85); [c.ell(x, y, .4, .4, RIML) for x, y in ((3, 9.6), (6.1, 9.6), (4.6, 20.6))]; c.rect(-11, 23.6, 11, 27, BO); c.rect(-11, 23.6, 11, 24.6, BD, .3, .8); c.put()
    c = bone("thigh", 42.5, 10, (3, 35.6)); c.ell(0, 40.5, 3, 2.6, BL, .7, .9); c.rect(-11, -1, 11, 4, BD, 1, .7); c.line([(-3.4, 36.5), (0, 38), (3.4, 36.5)], .5, BD, .2, .8, True); c.put()
    c = bone("shin", 41.5, 10, (5.4,))
    for x in (3.2, -6.4, -10.2, 10.2): c.fill([(x - .3, 7.6), (x + .3, 7.6), (x + 1.0, 14), (x + .7, 24), (x - .7, 24), (x - 1.0, 14)], GAP, .15)
    c.ell(0, 2, 3, 2, BL, .6, .9); wraps(c, 23.2, 37, 5, 10); c.rect(-11, 38, 11, 43, BO, .3); c.put()
    c = C("foot", (0, 0, 26, 10), BO); c.rect(-1, -1, 27, 1.6, BS, .6, .9); c.rect(-1, 8.4, 27, 11, BS, .6, .9); c.rect(2, 4, 16, 6, BL, .8, .9); c.rect(-1, -1, 27, .4, GAP); c.rect(-1, 9.6, 27, 11, GAP)
    for y in (2.4, 4.2, 5.9, 7.6): c.line([(9, 5 + (y - 5)*.8), (18, y), (27, y)], .34, GAP, .05)
    for x in (17.4, 21.6): c.rect(x - .5, 0, x + .5, 10, BD, .3, .75); c.rect(x + .7, 0, x + 1.7, 10, BL, .3, .6)
    c.line([(6.4, 0), (7.4, 5), (6.4, 10)], .5, BD, .25, .8, True); c.put()
    # hand: x round (0 = the front of the open hand and the fist), y from the wrist to the finger tips
    c = C("hand", (-10, 0, 10, 10), BO); c.rect(-11, -1, 11, 1.4, BS, .5, .8)
    for y in (0,):
        for x in (-7.6, -5, -2.4, 0, 2.4, 5, 7.6): c.line([(x*.9, 1.8), (x, 10.5)], .55, GAP, .08, .95)
    for y in (4.2, 6.4, 8.4): c.rect(-11, y - .22, 11, y + .22, BD, .12, .85); c.rect(-11, y + .3, 11, y + .8, BL, .15, .7)
    c.put()
    c = C("spine", (-10, 0, 10, 10), BO)
    for k in range(6): y = k*1.67; c.rect(-11, y + 1.25, 11, y + 1.8, BD, .1); c.rect(-11, y + .2, 11, y + .6, BL, .12, .8); c.rect(-11, y + .95, 11, y + 1.3, BS, .12, .9)
    c.put()
    c = C("pelvis", (-180, 0, 180, 10), BO); c.rect(-190, 3.4, 190, 5, BL, .3, .9); c.rect(-190, -1, 190, 2, TEALD); c.rect(-190, 1.8, 190, 2.4, BD, .2); c.rect(-190, 6, 190, 11, BD, .8, .95); c.put()
    # ---- skirt, belt
    c = C("skirt", (-180, 0, 180, 42), TEAL); c.k = c.ky
    for k in range(-16, 17):
        a = k*11.25; c.fill([(a - 3, -1), (a + 1, -1), (a + 4, 43), (a - 3, 43)], TEALD if k % 2 else TEALL, 1.4, .75 if k % 2 else .5)
    c.rect(-190, -1, 190, 7, TEALD, 2.4, .9); D = np.linspace(-180, 180, 17); H = [92 - HEM[round(abs(a)/22.5)] for a in D]; c.k = c.ky
    c.line([(a, h - .6) for a, h in zip(D, H)], 5.5, RUST, 1.4, .6); c.line([(a, h) for a, h in zip(D, H)], 1.5, hx("#5b3a28"), .3, .9)
    for s in (-1, 1): c.fill([(s*27, 0), (s*30, 0), (s*29, 40), (s*25.5, 40)], TEALD, .5, .95)
    c.put()
    c = C("belt", (-50, 0, 50, 5), BR); band(c, .1, 4.9); [c.ell(x, 2.5, .35, .35, LINE) for x in (6.4, 8.6, 10.8, -7)]; c.fill([(-3.6, -.2), (3.6, -.2), (3.6, 5.2), (-3.6, 5.2)], LINE); c.rect(-3.4, .05, 3.4, 4.95, GOLD); c.rect(-3.4, .05, 3.4, .7, GL, .1); c.rect(-3.4, 4.4, 3.4, 4.95, GD, .1); c.rect(-2.3, 1.1, 2.3, 3.9, LINE); c.rect(-2.1, 1.3, 2.1, 3.7, BRD); c.rect(-3, 2.1, 1.8, 2.9, GL)
    for x in (31, 36.5): c.rect(x - 1.3, -1, x + 1.3, 6, LINE); c.rect(x - 1.0, -1, x + 1.0, 1.2, ICEL); c.rect(x - 1.0, 3, x + 1.0, 6, POT); c.rect(x - 1, 1.2, x + 1, 3, BR)
    c.put()
    c = C("skin", (0, 0, 1, 10), TEALD); c.rect(-1, -1, 2, 4, hx("#142e2b"), 1.5, .9); c.put()
    c = C("bottle", (-10, 0, 10, 14.4), GLASS); c.rect(-11, -1, 11, 2.8, hx("#9c6b45")); c.rect(-11, 1, 11, 1.6, hx("#c99566"), .1); c.rect(-11, 2.6, 11, 4.4, WRAP); c.rect(-11, 2.6, 11, 2.9, LINE); c.rect(-11, 4.2, 11, 4.5, LINE); c.rect(-11, 8.4, 11, 16, POT); c.rect(-11, 8.3, 11, 8.9, POTL, .1); c.rect(-11, 12, 11, 16, hx("#2f8f55"), 1, .85)
    for x in (-8, -2.6, 2.4, 7): c.ell(x, 10.6, .5, .4, POTL, .05); c.ell(x + 1.5, 9.8, .3, .25, POTL, .05)
    for x in (-7, -1.5, 5): c.line([(x, 5.4), (x - .8, 8), (x - .3, 11.4)], .8, (255, 255, 255), .15, .85, True)
    glow(c, [(-10, 5), (10, 5), (10, 14.4), (-10, 14.4)], 130); c.put()
    c = C("pouch", (-5, 0, 5, 10), BR); c.rect(-6, 6, 6, 11, BRD, 1.2, .8); c.fill([(-6, -1), (6, -1), (6, 4.4), (0, 5.8), (-6, 4.4)], LINE); c.fill([(-6, -1), (6, -1), (6, 4), (0, 5.4), (-6, 4)], BR); c.rect(-3.4, .6, 3.4, 2, BRL, .6, .9); c.rect(-.9, 4, .9, 7.2, LINE); c.rect(-.65, 4, .65, 7, BRL); c.ell(0, 5.8, .55, .55, GL); c.line([(-3.5, 0), (-3.5, 9.6), (3.5, 9.6), (3.5, 0)], .2, LINE); c.put()
    # ---- quiver: x round (0 = away from the back), y from the mouth down
    c = C("quiver", (-18, 0, 18, 41), BR); c.rect(-19, -1, -10, 42, BRD, 2, .8); c.rect(10, -1, 19, 42, BRD, 2, .8); c.fill([(-4, 7), (0, 7), (0, 36), (-4, 36)], BRL, 1.4, .8); c.fill([(3, 7), (6, 7), (6, 36), (3, 36)], BRD, 1.2, .6)
    for y0, y1 in ((.9, 6.8), (36, 42)): c.rect(-19, y0 - .4, 19, y1 + .4, LINE); c.rect(-19, y0, 19, y1, RIM); c.rect(-19, y0 + .3, 19, y0 + 1.6, RIML, .4, .9); c.rect(-19, y1 - 1.6, 19, y1, WRD, .5, .8)
    c.rect(-19, -1, 19, .5, GAP); band(c, 11.4, 14.4); c.fill([(-2.6, 8), (2.6, 8), (2.6, 20), (0, 22), (-2.6, 20)], LINE); c.fill([(-2.2, 8.2), (2.2, 8.2), (2.2, 19.7), (0, 21.4), (-2.2, 19.7)], BR); c.fill([(-1.6, 8.6), (.2, 8.6), (.2, 19), (-1.6, 19)], BRL, .4, .8); buckle(c, 0, 13, 3, 2.4, .8); c.put()
    c = C("plate", (-10, 0, 10, 15), BR); c.rect(-11, -1, 11, 3, BRD, 1.4, .7); c.fill([(-6, 3), (0, 3), (0, 11), (-6, 9)], BRL, 1, .85); c.fill([(4, 3), (8, 3), (8, 9), (4, 11)], BRD, 1, .5); E = [(-9.4, -1), (-9.4, 13.9), (0, 13.9), (9.4, 13.9), (9.4, -1)]; c.line(E, 3.0, LINE); c.line(E, 2.4, RIM); c.line([(x*.98, y - .4) for x, y in E], .8, RIML, .15, .95)
    for x, y in ((-6.6, 11), (6.6, 11), (-6.6, 3), (6.6, 3)): c.ell(x, y, .65, .65, LINE); c.ell(x, y, .45, .45, RIML)
    for P_ in ([(-3, 6), (0, 4.6)], [(3, 9.4), (4.6, 8)], [(-2, 9.6), (-.6, 10.2)]): c.line(P_, .4, RIML, .08, .9)
    c.put()
    # ---- arrows, bow
    c = C("feather", (-3.1, 0, 3.1, 10), ICE); c.rect(-4, 5, 4, 11, ICED, 1.6, .7)
    for s in (-1, 1):
        for k in range(9): c.line([(0, k*1.3 - .4), (s*3.4, k*1.3 - 1.8)], .16, ICED, .03, .8); c.line([(0, k*1.3 + .1), (s*3.4, k*1.3 - 1.3)], .3, ICEL, .08, .7)
    c.line([(0, -1), (0, 11)], .7, WD); c.line([(-.1, -1), (-.1, 11)], .25, WL); glow(c, [(-3.1, 0), (3.1, 0), (3.1, 10), (-3.1, 10)], 55); c.put()
    c = C("shaft", (-1, 0, 1, 10), WOOD); c.rect(-.4, -1, .2, 11, WL, .15, .8); c.rect(-2, -1, 2, .6, WD); c.put()
    c = C("string", (-1, 0, 1, 10), hx("#8ff0ff")); c.rect(-.45, -1, .45, 11, (235, 255, 255), .2); glow(c, [(-3, -1), (3, -1), (3, 11), (-3, 11)]); c.put()
    c = C("bow", (-5, 1, 5, -1), WOOD); c.k = c.kx; c.rect(-6, 1.1, -3.4, -1.1, WD, .5, .7); c.rect(3.4, 1.1, 6, -1.1, WD, .5, .7); c.rect(-1.2, 1.1, .4, -1.1, WL, .5, .9)
    for x in (-3, 1.4, 3): c.line([(x, 1), (x + .5, .5), (x - .3, 0), (x + .4, -.5), (x, -1)], .22, WD, .05, .7, True)
    def wr(t0, t1, n):
        h = (t1 - t0)/n; c.rect(-6, t0 - .006, 6, t1 + .006, LINE)
        for i in range(n): t = t0 + i*h; c.rect(-6, t + .004, 6, t + h - .004, GRN); c.rect(-6, t + h*.55, 6, t + h*.85, GRL, .1, .8); c.rect(-6, t + .004, 6, t + h*.25, GRD, .1, .8)
    wr(-.22, .22, 9); wr(.86, .93, 3); wr(-.93, -.86, 3)
    for t in (.24, -.24, .4, -.4): c.rect(-6, t - .021, 6, t + .021, LINE); c.rect(-6, t - .016, 6, t + .016, GOLD); c.rect(-6, t + .004, 6, t + .013, GL, .08)
    c.put()
    c = C("vial", (-4, 0, 4, 9.5), GLASS); c.rect(-5, -1, 5, 1.6, hx("#9c6b45")); c.rect(-5, 1.5, 5, 2.0, LINE); c.rect(-5, 5, 5, 11, POT); c.rect(-5, 4.8, 5, 5.3, POTL, .05); [c.rect(x, 2.4, x + .7, 8.6, (255, 255, 255), .15, .8) for x in (-3, 1)]; glow(c, [(-4, 2.1), (4, 2.1), (4, 9.5), (-4, 9.5)], 200); c.put()
    c = C("tail", (0, 0, 5, 14), GRN); c.rect(-1, -1, 1.2, 15, GRD, .5, .8); c.rect(2, -1, 3, 15, GRL, .5, .85); c.rect(-1, -1, 6, 2, GRD, .7, .9); c.rect(-1, 12.6, 6, 15, RUST, .7, .5); c.put()
    c = C("knot", (-1, 0, 1, 5), GRN); c.rect(-2, 1.4, 2, 2.4, GRL, .3, .8); c.rect(-2, 3.6, 2, 6, GRD, .4, .8); c.put()
    C("dark", (0, 0, 1, 1), hx("#2b1d16")).put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "skeleton_archer.png")); g = Image.new("L", (1024, 1024))
    for c, P, a in GEMS: x, y, *_ = ISL[c.isl]; ImageDraw.Draw(g).polygon([(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)], fill=a)
    g.convert("RGB").save(os.path.join(HERE, "skeleton_archer_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
