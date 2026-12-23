"""Paints mage_g1.png and mage_g1_glow.png. Each island is drawn in its own centimetre space; canvas code from ../head/paint.py."""
import colorsys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); 
def hx(s):          # the cloth was drawn blue and violet; the Water set is teal: every blue becomes teal, violet a deeper one
    c = tuple(int(s[i:i+2], 16) for i in (1, 3, 5)); r, g, b = c
    if b <= max(r, g): return c
    _, sat, v = colorsys.rgb_to_hsv(*(k/255 for k in c)); deep = r > g and sat > .4
    return tuple(round(k*255) for k in colorsys.hsv_to_rgb(.495 if deep else .485, min(sat*(1.05 if deep else 1), 1), v*(.62 if deep else .9)))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip()); SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#c98268")
VEST, VESTD, VESTL = hx("#2f5096"), hx("#1f3468"), hx("#4a78c0"); DK, DKD, DKL = hx("#2b4584"), hx("#1c2c5a"), hx("#4468a8"); BOOT, BOOTD, BOOTL = hx("#76482f"), hx("#50301f"), hx("#9b6746"); CAPE, CAPED, CAPEL = hx("#3767ac"), hx("#234178"), hx("#5b95d0")
BR, BRD, BRL = hx("#6b4129"), hx("#47291a"), hx("#91603f"); VIO, VIOD, VIOL = hx("#4a3a9e"), hx("#33276f"), hx("#6a57c4"); LEGS, LEGD, LEGL = hx("#2b2c3b"), hx("#1c1c28"), hx("#474a60")
GOLD, GD, GL = hx("#c4953f"), hx("#7f5420"), hx("#f0cd78"); PLUM = hx("#3f3590"); LINE = hx("#241720"); S = 3; PAD = 8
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
        if gem: q = D(.62); c.fill(q, hx("#4fa6ee")); s = 1 if c.ky < 0 else -1; c.fill([q[0], (x, y), q[3]], hx("#d4f2ff")); c.fill([q[2], (x, y), q[1]], hx("#2a6cc4")); GEMS.append((c, D(.62)))
    def scroll(c, x, y, r, sx=1, sy=1, w=.5): c.gold([(x + sx*r*(1 - t/16)*math.cos(t*.42), y + sy*r*(1 - t/16)*math.sin(t*.42)) for t in range(14)], w, True, True)
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(VEST, np.uint8)
def skirt_edge(c, P, w=1.1): c.gold(P, w)
def main():
    # chest: x in degrees/90*20 round the body, y = height in cm
    t = lambda x, z: (math.degrees(math.asin(max(-1, min(1, (abs(x)/smooth(TOR, z)))) ** (1/.92)))/90*20*(1 if x >= 0 else -1), z); T = lambda P: [t(*p) for p in P]; mir = lambda P: [(-x, z) for x, z in P]
    c = C("tfront", (-20, 141.6, 20, 100), VEST)
    for s in (-1, 1): c.rect(s*21, 143, s*12.5, 98, VESTD, 1.8, .85)
    c.rect(-6, 114, 6, 101, VESTL, 2.6, .5); c.rect(-21, 106, 21, 99, VESTD, 1.6, .7)
    for s in (-1, 1):
        q = t(s*6.2, 122.5); c.ell(q[0], 117.4, 6.8, 2.2, VESTD, .9, .95); c.ell(q[0], 123.4, 5.4, 4.0, VESTL, 1.7, .95); c.ell(q[0] - 1.2, 125.0, 2.3, 1.1, hx("#7fadea"), .8, .85)
        c.line(T([(s*10.2, 127.5), (s*10.6, 122), (s*9.0, 117.8), (s*7.6, 114.5)]), .22, LINE, 0, .85, True); c.gold(T([(s*7.7, 116.6), (s*6.6, 111), (s*6.4, 106), (s*7.0, 100)]), .4, True)
        c.gold(T([(s*11.6, 107.6), (s*9.2, 107.0), (s*6.8, 104.2), (s*4.6, 101)]), 1.2, True); c.fill([(s*21, 108), t(s*11.5, 108), t(s*9.2, 106.4), t(s*4.6, 100), (s*21, 98)], BR, .1)
        c.gold(T([(s*11.6, 107.6), (s*9.2, 107.0), (s*6.8, 104.2), (s*4.6, 101)]), 1.2, True); c.gold([t(s*11.4, 107.6), (s*21, 107.8)], 1.2)
    c.ell(0, 119.5, 1.7, 5, VESTD, .8, .8)
    top = [(-12.9, 126.2), (-10, 129.3), (-7.0, 131.6), (-3.5, 133.2), (0, 134.4), (3.5, 133.2), (7.0, 131.6), (10, 129.3), (12.9, 126.2)]; low = [(9.4, 129.2), (6.6, 128.4), (3.4, 126.4), (0, 123.6), (-3.4, 126.4), (-6.6, 128.4), (-9.4, 129.2)]
    c.fill([(-21, 125)] + T(top) + [(21, 125), (21, 143), (-21, 143)], DK); c.fill(T([(-13, 134), (-4, 136), (4, 136), (13, 134), (9, 131.8), (0, 135), (-9, 131.8)]), DKL, 1.0, .8)
    win = T(top[1:-1]) + T(low); c.fill(win, SKIN); c.fill(T([(-10, 130.2), (-6, 132.5), (0, 134.6), (6, 132.5), (10, 130.2), (5, 130.4), (0, 131.6), (-5, 130.4)]), SKS, .7, .8)
    for s in (-1, 1): c.ell(s*4.4, 128.2, 2.3, 1.2, SKL, .8, .9); c.line(T([(s*.25, 123.8), (s*.5, 126), (s*1.5, 128)]), .7, SKD, .3, .85, True, True)
    c.fill([(-6.5, 143), (6.5, 143), (2.6, 140.4), (0, 136.6), (-2.6, 140.4)], SKIN, .3)
    for s in (-1, 1): c.gold([(s*7.5, 143), (s*3.0, 140.2), (0, 136.2)], .75)
    # gold filigree down the front
    for s in (-1, 1):
        for P, w in (([(s*5.6, 127.6), (s*7.2, 126.6), (s*8.4, 125), (s*7.6, 124.2)], .7), ([(s*1.4, 124.0), (s*2.6, 122.4), (s*3.8, 122.6), (s*3.7, 124), (s*2.9, 124)], .7), ([(0, 118.2), (s*1.0, 119.6), (s*1.7, 121.2)], .6), ([(0, 116.0), (s*1.5, 117.4), (s*2.8, 117.6)], .6), ([(0, 114.4), (s*1.6, 114.8), (s*2.1, 116.0), (s*1.4, 116.3)], .55)): c.gold(T(P), w, True, True)
    c.fill([(-1.0, 124), (1.0, 124), (.55, 119), (1.2, 116.4), (0, 111.4), (-1.2, 116.4), (-.55, 119)], LINE); c.fill([(-.75, 124), (.75, 124), (.35, 119), (.95, 116.4), (0, 112.2), (-.95, 116.4), (-.35, 119)], GOLD); c.fill([(-.5, 124), (0, 124), (0, 113), (-.6, 116.4), (-.1, 119)], GL)
    c.gold(T(top), .95, True); c.gold(T(low), 1.25, True); c.dia(0, 134.7, 2.3, 2.5); c.put()
    c = C("tback", (0, 141.6, 20, 100), VEST); c.rect(12, 143, 21, 99, VESTD, 2, .8); c.fill([(1, 134), (7, 133), (9, 122), (6, 108), (1, 106)], VESTL, 2.0, .55); c.line([(5.2, 100), (4.6, 112), (6.5, 126), (6, 134)], .24, LINE, 0, .8, True); c.line([(-.1, 136), (-.1, 100)], .3, VESTD, 0, .9); c.rect(-1, 143, 21, 134.5, DK, .3)
    c.fill([(7, 100), (10, 105.6), (14, 107.6), (21, 107.8), (21, 98)], BR, .1); c.gold([(7, 100), (10, 105.6), (14, 107.6), (21, 107.8)], 1.2, True); c.put()
    # cape: x 0 middle..30 edge, y 0..75 down
    for isl, base, dark, lite in (("capeout", CAPE, CAPED, CAPEL), ("capein", hx("#2a4d7c"), hx("#1b3358"), hx("#3e6c9c"))):
        c = C(isl, (0, 0, 30, 75), base)
        for x in (4, 12.5, 21): c.fill([(x, 0), (x + 1.5, 0), (x + 4.4, 77), (x - 1.6, 77)], dark, 1.3, .85)
        for x in (8.5, 17, 25): c.fill([(x, 8), (x + .8, 8), (x + 2.4, 77), (x - .8, 77)], lite, 1.0, .8)
        c.rect(-1, -2, 31, 7, dark, 3, .9); c.gold([(29.3, -2), (29.3, 74.4), (-1, 74.4)], 1.0)
        if isl == "capeout": c.scroll(24, 66, 3.6, 1, 1, .7); c.gold([(27, 58), (22, 62), (20.4, 68), (24, 71)], .6, True, True)
        c.put()
    # shoulder guard: x -10 front..10 back, y 0 inner edge..17 rim
    c = C("guard", (-10, 0, 10, 17), VEST); c.rect(-11, 9, 11, 18, VESTD, 2.5, .8); c.ell(0, 6.5, 6.5, 2.8, VESTL, 1.6, .9); c.ell(0, 5.4, 3.6, .9, hx("#8fbcf0"), .7, .8); c.line([(0, 2), (0, 16)], .25, LINE, .1, .5)
    c.gold([(-11, .9), (11, .9)], 1.9); c.gold([(-9.3, -1), (-9.3, 16), (9.3, 16), (9.3, -1)], 1.5)
    for s in (-1, 1): c.scroll(s*5.4, 11.4, 2.3, s, 1, .6); c.scroll(s*6.0, 5.0, 1.7, s, -1, .5); c.gold([(s*3.2, 14.4), (s*1.6, 12), (s*2.6, 10)], .5, True, True)
    c.put()
    # upper arm: x -13..13 round (0 outside), y along; and the whole forearm for BODY
    c = C("arm", (-13, 0, 13, 35), SKIN); c.rect(-14, -1, -8.5, 36, SKS, 1.6, .9); c.rect(8.5, -1, 14, 36, SKS, 1.6, .9); c.rect(-3, 8, 1.5, 30, SKL, 1.5, .7); c.rect(-14, -1, 14, 7, SKS, 2.5, .8); c.rect(-14, 17.4, 14, 21.6, SKS, .5, .8); c.rect(-14, 17.2, 14, 20.8, BR); c.rect(-14, 17.7, 14, 18.7, BRL, .3, .9)
    for y in (17.3, 20.7): c.rect(-14, y - .15, 14, y + .15, LINE)
    c.rect(-99, -20, 99, 5.5, DK); c.put()
    # front/back panel: x -8..8, y 0..32 (tip); the hem runs along the island's bottom
    def cloth(isl, W, Hh, base, dark, lite, foot, sc=True):
        c = C(isl, (-W, 0, W, Hh), base); c.rect(-W-1, -1, W+1, Hh*.2, dark, Hh*.07, .9); c.fill([(-W*.62, 0), (-W*.45, 0), (-W*.12, Hh*.75), (-W*.3, Hh*.75)], dark, .9, .7); c.fill([(W*.62, 0), (W*.45, 0), (W*.12, Hh*.75), (W*.3, Hh*.75)], dark, .9, .7); c.fill([(-W*.25, Hh*.12), (W*.25, Hh*.12), (W*.08, Hh*.7), (-W*.08, Hh*.7)], lite, 1.4, .75); c.rect(-W*.8, Hh*.55, W*.8, Hh*.85, lite, 2.2, .35)
        c.gold([(-W + .55, -1), (-W + .55, Hh - .55), (W - .55, Hh - .55), (W - .55, -1)], 1.15); return c
    c = C("panel", (-8, 0, 8, 53), VEST); c.rect(-9, 30, 9, 55, VIO, 6, 1); c.fill([(-6, 0), (6, 0), (1, 26), (-1, 26)], VESTD, 1.2, .55); c.fill([(-1.8, 9), (1.8, 9), (1.2, 44), (-1.2, 44)], CAPEL, 1.2, .45); c.rect(-9, -1, 9, 5, VESTD, 1.6, .9)
    for s in (-1, 1): c.line([(s*5.2, -1), (s*4.9, 18), (s*3.9, 33)], .26, GOLD, 0, .9, True); c.gold([(s*6.6, 29), (s*5.0, 33), (s*6.3, 38), (s*5.0, 42.5)], .5, True, True); c.scroll(s*4.6, 43.6, 2.1, s, 1, .6); c.gold([(s*6.4, 46), (s*3.4, 49), (s*1.3, 50.4)], .45, True)
    c.gold([(-1.7, 51), (0, 43.6), (1.7, 51)], .55); c.gold([(-7.4, -1), (-7.4, 52.3), (7.4, 52.3), (7.4, -1)], 1.2); c.put()
    # skirt half: x 0 open front edge .. 45 back middle, y 0..66 hem
    c = C("skirt", (0, 0, 45, 66), VEST); c.rect(-1, 34, 46, 68, VIO, 8, .95); c.rect(27, 14, 46, 60, hx("#3a68b4"), 5, .75)
    for x in (9, 19, 29): c.fill([(x, 6), (x + 1, 6), (x + 3.6, 68), (x - 1.6, 68)], VIOD, 1.4, .6)
    for x in (4.5, 14, 24, 36): c.fill([(x, 12), (x + .8, 12), (x + 2.6, 68), (x - 1, 68)], VIOL if x < 30 else CAPEL, 1.3, .55)
    c.rect(-1, -1, 46, 14, VESTD, 5, .9); c.line([(31, 0), (28.5, 66)], .3, LINE, .05, .7)
    c.gold([(6, 65), (3.2, 58), (5.4, 51), (2, 43)], .8, True, True); c.gold([(1.5, 63), (6, 57), (10, 60), (17, 60.6), (27, 62), (36, 61)], .7, True, True); c.scroll(10.5, 56, 2.8, -1, 1, .7); c.scroll(37.6, 57.5, 3.4, -1, 1, .8); c.gold([(43, 44), (40.4, 48), (42, 53), (38, 60)], .7, True, True)
    c.gold([(45, 36), (44.2, 39), (44.2, 64.9)], 1.4); c.gold([(.8, -1), (.8, 64.9), (46, 64.9)], 1.6); c.put()
    c = C("short", (-16, 0, 16, 19), hx("#7a4a2d")); c.rect(-17, -1, 17, 7, BRD, 1.6, .85); c.ell(0, 11, 8, 3.4, hx("#a06c44"), 2, .8); c.gold([(-15.3, -1), (-15.3, 18.2), (15.3, 18.2), (15.3, -1)], 1.5)
    for s in (-1, 1): c.scroll(s*11.6, 13, 2.2, s, 1, .7); c.gold([(s*14, 9), (s*12.5, 7.4), (s*9.8, 9.6)], .6, True, True)
    c.put()
    # belt: half way round, holes and stitches
    c = C("belt", (0, 0, 48, 4.4), BR); c.rect(-1, .5, 49, 1.7, BRL, .4, .9); c.rect(-1, 3.2, 49, 5, BRD, .4, .9)
    for y in (.25, 4.15): c.rect(-1, y - .13, 49, y + .13, LINE)
    for y in (.8, 3.6): [c.line([(x, y), (x + .5, y)], .12, hx("#b98a5e"), 0, .8) for x in np.arange(0, 48, 1)]
    for x in (13.5, 17, 20.5, 24): c.ell(x, 2.2, .75, .75, GD); c.ell(x - .1, 2.1, .5, .5, GOLD); c.ell(x, 2.2, .22, .22, LINE)
    c.gold([(6, -.5), (8.6, 2.2), (6, 5)], .7); c.gold([(10.2, .5), (10.2, 3.9), (12, 3.9), (12, .5), (10.2, .5)], .4); c.put()
    # buckle
    c = C("gem", (-4.8, -4.8, 4.8, 4.8), GOLD); c.fill([(-5.6, 0), (0, -5.6), (0, 0)], GL); c.fill([(5.6, 0), (0, 5.6), (0, 0)], GD); O = [(0, -2.95), (2.5, 0), (0, 2.95), (-2.5, 0)]; c.fill([(x*1.12, y*1.1) for x, y in O], LINE); c.fill(O, hx("#46b4f0")); c.fill([O[0], (0, 0), O[3]], hx("#a8ebff")); c.fill([O[0], (0, 0), O[1]], hx("#74d2fa")); c.fill([O[2], (0, 0), O[1]], hx("#1f7ad0")); c.ell(-.3, -.6, .7, .9, hx("#f2fdff"), .3, .95); GEMS.append((c, O)); c.put()
    # pelvis (front..back, 23 cm down) and legs: dark shorts to z 75.5, then skin
    c = C("pelvis", (0, 103, 20, 80), LEGD); c.rect(-1, 105, 21, 99.5, SKIN, .2); c.rect(-2, 100.6, 21, 99, SKD, .4, .6); c.put()
    c = C("leg", (-20, 92, 20, 47), LEGS); c.rect(-21, 93, -12, 45, LEGD, 2.4, .9); c.rect(12, 93, 21, 45, LEGD, 2.4, .9); c.rect(-4, 82, 2, 56, LEGL, 2.0, .9); c.ell(0, 51.5, 3.6, 2.4, LEGL, 1.0, .95); c.rect(-21, 94, 21, 82, LEGD, 3, .9)
    B = [(x, 68.5 + 4.6*math.sin(x/20*math.pi)) for x in range(-21, 22, 3)]; c.line(B, 2.5, LINE, 0, 1, True); c.line(B, 2.1, BR, 0, 1, True); c.line([(x, z + .4) for x, z in B], .7, BRL, .2, .9, True); c.put()
    # bracer plate: x -5..5, y 0..19; the top edge of the mesh is already pointed
    c = C("plate", (-5, 0, 5, 19), VEST); c.rect(-6, 12, 6, 20, VESTD, 2, .7); c.fill([(-1.6, 3), (.6, 3), (.2, 15), (-1.2, 15)], VESTL, .7, .95); c.line([(1.8, 2), (1.8, 18)], .18, LINE, 0, .5); c.fill([(-4, 1), (4, 1), (0, 6.4)], PLUM); c.gold([(-4.3, 1.4), (0, 6.6), (4.3, 1.4)], .6); c.gold([(-4.45, -1), (-4.45, 18.3), (4.45, 18.3), (4.45, -1)], 1.0); c.gold([(-6, .55), (6, .55)], 1.0); c.scroll(-1.2, 3, .8, 1, 1, .3); c.put()
    c = C("fore", (-11, 0, 11, 22), DK); c.rect(-12, -1, -7, 23, DKD, 1.4, .8); c.rect(7, -1, 12, 23, DKD, 1.4, .8); c.rect(-3, 4, 2, 21, DKL, 1.2, .7); c.rect(-12, -1, 12, 2.4, SKIN, .15); c.rect(-12, 2.2, 12, 2.6, LINE)
    for y in (6.6, 17.6): c.rect(-12, y, 12, y + 2.6, hx("#6e4331")); c.rect(-12, y + .3, 12, y + 1.0, hx("#8f5c43"), .2, .9); c.rect(-12, y - .12, 12, y + .12, LINE); c.rect(-12, y + 2.5, 12, y + 2.75, LINE)
    c.put()
    # fist: x 0..360 from the back of the hand over the knuckles, y -4..4 along the staff
    c = C("fist", (0, -4, 360, 4), DK); K = c.k; c.k = abs(c.ky); c.rect(20, -5, 80, 5, DKL, .8, .7); c.rect(118, -5, 262, 5, SKIN, .1); c.rect(112, -5, 119, 5, LINE, .08, .9); c.rect(215, -5, 262, 5, SKS, .5, .9); c.rect(262, -5, 266, 5, LINE, .08, .8)
    for y in (-1.75, .15, 2.05): c.rect(75, y - .1, 262, y + .1, hx("#6d3a2b"), .05, .9)
    for y in (-2.9, -.8, 1.1, 3): c.ell(165, y, 26, .45, SKL, .25, .9)
    c.put()
    c = C("palm", (0, 0, 20, 8), DK); c.rect(-1, -1, 21, 1.2, DKD, .5, .8); c.ell(15, 5, 4, 2.4, DKL, .9, .8); c.ell(5, 5, 4, 2, DKD, .9, .6); c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.6, 7, 9, SKL, .8, .7); c.rect(-1, -1, 7, 3.2, DK); c.rect(-1, 3.1, 7, 3.4, LINE); c.rect(-1, 3.4, 7, 4.2, SKS, .3, .8); c.put()
    # boot: half round (0 front..17 back), z 65..12
    c = C("boot", (0, 65, 17, 12), BOOT); c.rect(12, 66, 18, 11, BOOTD, 2.0, .8); c.rect(1.5, 60, 4.5, 14, BOOTL, 1.2, .6); c.ell(1, 52.5, 2.8, 3.2, BOOTL, 1.0, .95); c.ell(1.5, 27, 2.2, 6, BOOTL, 1.4, .6); c.ell(14, 47, 4, 1.0, BOOTD, .7, .9); c.ell(2, 47.2, 5, 1.2, BOOTD, .8, .8); c.rect(-1, 36.5, 18, 32, BOOTD, 1.2, .9); E = [(d/180*17, btop(d)) for d in range(0, 181, 6)]; E[0] = (-1, E[0][1]); E.append((18, 60.2))
    c.line([(x, z - 3.4) for x, z in E], .28, LINE, 0, .8); c.line([(x, z - 4.3) for x, z in E], .28, LINE, 0, .8); c.gold([(3.4, 62.8), (-.2, 57.4)], .8); c.gold([(x, z - .6) for x, z in E], 1.0); c.line([(8.7, 55), (9, 45)], .2, LINE, 0, .7); c.line([(8.6, 27), (8.4, 15)], .2, LINE, 0, .8); c.line([(-.1, 28), (-.1, 17)], .3, BOOTD, 0, .8)
    c.gold([(4.6, 35.5), (-.3, 28.6)], .7); c.gold([(3.0, 35.5), (-.3, 31)], .5); c.rect(6, 31.6, 18, 28.8, BR); c.rect(6, 31.2, 18, 30.4, BRL, .2, .9); [c.rect(6, z + .1, 18, z - .1, LINE) for z in (31.6, 28.8)]; c.gold([(7, 32), (7, 28.4), (9.4, 28.4), (9.4, 32), (7, 32)], .5); c.gold([(-1, 16.6), (1.5, 15.6), (5, 13.9), (18, 13.9)], .85); c.put()
    c = C("cuff", (0, 0, 20, 9), hx("#74492f")); c.rect(-1, -1, 21, 2, BOOTL, .8, .9); c.rect(-1, 5, 21, 10, BOOTD, 1.4, .7); c.rect(13, -1, 21, 10, BOOTD, 2, .5); c.gold([(.5, -1), (.5, 7.9), (21, 7.9)], .8); c.gold([(2.2, 5.2), (3.4, 5.2), (3.4, 6.4), (2.2, 6.4), (2.2, 5.2)], .25); c.put()
    # shoe: x heel..toe 26 cm, y from the top down to the sole
    c = C("foot", (0, 0, 26, 9), BOOT); c.rect(-1, -1, 27, 2.4, BOOTL, 1.1, .85); c.rect(-1, 5, 27, 8, BOOTD, 1.0, .85); c.rect(-1, 7.4, 27, 10, hx("#35211a")); c.rect(-1, 7.25, 27, 7.5, LINE); c.line([(18.2, -1), (17.6, 4), (16.4, 7.4)], .22, LINE, 0, .85, True); c.line([(5, 7.2), (6, 3), (5, -1)], .2, LINE, 0, .7, True)
    c.fill([(8.6, -1), (11.4, -1), (10.2, 7.2), (7.4, 7.2)], BR); c.line([(8.6, -1), (7.4, 7.2)], .2, LINE); c.line([(11.4, -1), (10.2, 7.2)], .2, LINE); c.gold([(7.6, 3.4), (10.8, 3.4), (10.5, 5.6), (7.3, 5.6), (7.6, 3.4)], .45); c.ell(22, 1.6, 2.4, 1.0, hx("#a87a5f"), .7, .8); c.put()
    c = C("collar", (0, 0, 16, 6), DK); c.rect(-1, 3.5, 17, 7, DKD, 1, .8); c.rect(-1, 1, 17, 2.2, DKL, .5, .8); c.gold([(.5, 7), (.5, .5), (17, .5)], .85); c.put()
    C("dark", (0, 0, 1, 1), hx("#20264e")).put(); C("skin", (0, 0, 1, 1), SKIN).put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "mage_g1.png")); g = Image.new("L", (1024, 1024))
    for c, P in GEMS: x, y, *_ = ISL[c.isl]; ImageDraw.Draw(g).polygon([(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)], fill=255)
    g.convert("RGB").save(os.path.join(HERE, "mage_g1_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
