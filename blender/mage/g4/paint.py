"""Paints mage_g4.png and mage_g4_glow.png for the Frost set, grade 4 (Revnsfjord)."""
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
FUR = [hx(x) for x in ("#76869c", "#a0afc1", "#c6d1dc", "#e1e7ec", "#f4f6f6")]           # white fur, soft grey-blue shadows
FURI = [hx(x) for x in ("#4b586b", "#5f6d81", "#748296", "#8b98aa", "#a2aebc")]          # its inside
WO, WD, WDD, WL = hx("#dbd1bd"), hx("#b3a58e"), hx("#877865"), hx("#ece5d6")              # cream wool
CL, CD, CDD, CLL = hx("#a6adb8"), hx("#848e9c"), hx("#626d7c"), hx("#c2c8d1")            # pale grey cloth
IC, ID, IDD, IL, IW = hx("#8fcbe8"), hx("#5b9cc4"), hx("#3b739b"), hx("#c3e9f8"), hx("#f0fbff")
SI, SD, SDD, SL, SW = hx("#8b96a2"), hx("#59636f"), hx("#38414c"), hx("#c0c9d1"), hx("#eef3f6")      # silver
LE, LD, LDD, LL = hx("#5f4333"), hx("#3d2a20"), hx("#271a14"), hx("#83604b")             # dark brown leather
TR, TD, TL = hx("#49342a"), hx("#2f211b"), hx("#62483b")                                 # leggings
BO, BOD, BOE, BOL = hx("#dccfae"), hx("#a8966f"), hx("#5e4e39"), hx("#f4ebd2")           # skull
INK, WARM = hx("#3b4658"), hx("#57483a")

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
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(FUR[2], np.uint8)
circ = lambda x, y, r, ry=None, n=36: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
SG = lambda c: 1 if c.ky > 0 else -1
def glow_poly(c, P, v): GEMS.append((c, P, v, 0))
def glow_line(c, P, v, w): GEMS.append((c, P, v, w))

def zz(x0, x1, y, amp, step, seed=1):        # jagged line from x0 to x1; the points go to y + amp
    r = random.Random(seed); n = max(2, round((x1 - x0)/step)); out = []
    for i in range(n): x = x0 + (x1 - x0)*i/n; out += [(x, y), (x + step*r.uniform(.35, .65), y + amp*r.uniform(.6, 1.15))]
    return out + [(x1, y)]
def fur(c, P=None, w=2.4, l=6, seed=1, pal=FUR, tone=None, big=.14, up=1):
    """Long soft tufts that all run the same way, down the island (up=-1: up). tone(x, y): 0 dark .. 1 light, x and y 0..1 of the island."""
    r = random.Random(seed); W, H = c.im.size; ss = 1; lay = Image.new("RGB", (W, H), pal[2]); D = ImageDraw.Draw(lay)
    sw, sl = w*abs(c.kx), l*abs(c.ky); st = sl*.36; rows = int(H/st) + 4; tone = tone or (lambda x, y: .7)
    for j in range(rows, -3, -1):        # the upper tufts lie over the lower ones
        X = [i for i in range(-1, int(W/(sw*.62)) + 2)]; r.shuffle(X)
        for i in X:
            x = (i + .5*(j % 2) + r.uniform(-.3, .3))*sw*.62; y = j*st + r.uniform(-.35, .35)*st; b = r.random() < big; L, ww = sl*r.uniform(.85, 1.3)*(1.35 if b else 1), sw*r.uniform(.75, 1.15)*(1.35 if b else 1); q = .22*sw*math.sin(x/sw*.5 + seed) + r.uniform(-.1, .1)*sw
            t = tone(min(max(x/W, 0), 1), min(max((y + L*.5)/H, 0), 1)) + r.uniform(-.05, .05) + (r.choice((-.17, .15)) if b else 0); t = min(max(t, 0), 1)*3.999; col = mix(pal[int(t)], pal[int(t) + 1], t - int(t))
            def T(k, o, e): return [(x + o - ww*.30*k, y), (x + o - ww*.5*k + q*.3, y + L*.35), (x + o - ww*.3*k + q*.7, y + L*.7), (x + o*.4 + q, y + L*e), (x + o + ww*.3*k + q*.7, y + L*.7), (x + o + ww*.5*k + q*.3, y + L*.35), (x + o + ww*.30*k, y)]
            D.polygon(T(1.12, ww*.10, 1.05), fill=mix(col, pal[max(int(t) - 1, 0)], .38)); D.polygon(T(1, 0, 1), fill=col); D.polygon(T(.38, -ww*.14, .82), fill=mix(col, pal[4], .24))
    lay = lay.filter(ImageFilter.GaussianBlur(2.6))
    if up < 0: lay = lay.transpose(Image.FLIP_TOP_BOTTOM)
    if P is None: c.im.paste(lay, (0, 0)); return
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=255); c.im.paste(lay, (0, 0), m.filter(ImageFilter.GaussianBlur(1.2)))
def furedge(c, x0, x1, y, yend, amp, step, seed, **kw):        # fur over cloth: soft shadow on the cloth, jagged upper edge
    E = zz(x0, x1, y, -amp, step, seed); c.line([(a, b - amp*.15) for a, b in E], amp*.7, CDD, amp*.35, .55); fur(c, E + [(x1, yend), (x0, yend)], seed=seed, **kw); c.line(E, .3, FUR[0], .1, .7)
def folds(c, xs, y0, y1, w, seed, D, L_):
    r = random.Random(seed); H = y1 - y0
    for x in xs:
        q = r.uniform(-1, 1)*w*.3; c.fill([(x - w*.12, y0), (x + w*.12, y0), (x + q + w*.32, y1), (x + q - w*.28, y1)], D, w*.13, .6); c.fill([(x + w*.40, y0 + H*.08), (x + w*.5, y0 + H*.08), (x + q + w*.66, y1), (x + q + w*.40, y1)], L_, w*.11, .7)
def frost(c, xs, y, h, seed, w=.4):        # ice blue shading with a few long shards and cracks rising from the edge at y
    r = random.Random(seed)
    for x in xs:
        k = h*r.uniform(.6, 1.1); c.fill([(x - 2.0, y), (x + r.uniform(-.8, .8), y - k), (x + 2.0, y)], mix(CLL, IC, .65), .7, .7)
        P = [(x, y)]
        for i in range(4): P.append((P[-1][0] + r.uniform(-1, 1)*1.3, P[-1][1] - k*.24))
        c.line(P, w*.75, IL, .05, .85, False, True); c.line([P[2], (P[2][0] + r.choice((-1, 1))*1.8, P[2][1] - k*.2)], w*.7, IL, .05, .9, False, True)
def silver(c, P, w, curve=False):
    c.line(P, w + .35, SDD, 0, .9, curve); c.line(P, w, SI, 0, 1, curve); s = SG(c); c.line([(x - .08*w, y - s*.16*w) for x, y in P], w*.36, SW, 0, .9, curve)
def braid(c, x0, x1, y, h, n):        # plaited silver rope: two rows of slanted strands
    c.rect(x0, y - h*.56, x1, y + h*.56, SD); d = (x1 - x0)/n
    for i in range(-1, n + 1):
        for s in (-1, 1):
            x = x0 + d*(i + (.5 if s > 0 else 0)); P = [(x, y + s*h*.5), (x + d*.62, y + s*h*.46), (x + d*1.05, y - s*h*.02), (x + d*.5, y + s*h*.02)]
            c.fill(P, mix(SI, SL, .35) if s < 0 else SI); c.line([(x + d*.25, y + s*h*.36), (x + d*.72, y + s*h*.1)], h*.13, SL if s > 0 else SW, .05, .9)

r_ = lambda a: .25 + .5*((a*7) % 10)/10

def main():
    # ---- cream wool top; x is the angle / 4.5
    c = C("tfront", (-20, Z1, 20, Z0), WO)
    for s in (-1, 1): c.rect(s*21, 143, s*14.5, 98, WD, 2.4, .7)
    c.ell(0, 113.4, 13, 2.6, WD, 1.8, .8); c.ell(0, 126, 12, 2.4, WL, 1.8, .85); c.ell(-9, 123.5, 4.6, 3.4, WL, 1.5, .9); c.ell(9, 123.5, 4.6, 3.4, WL, 1.5, .9); c.ell(0, 121, 1.6, 4, WD, 1.2, .5); c.ell(0, 107, 6, 4, WL, 2, .6)
    for s in (-1, 1):        # seams from the bust to the waist, small folds at the waist
        c.line([(s*12.2, 130), (s*11.2, 120), (s*8.6, 111), (s*9.4, 98)], .55, WD, .15, .9, True); c.line([(s*12.0, 130), (s*10.9, 120), (s*8.3, 111), (s*9.1, 98)], .18, WDD, 0, .9, True)
        for y in (110, 106.5, 103.5): c.line([(s*20, y + 1.2), (s*14.5, y), (s*11, y + .5)], .5, WD, .2, .75, True); c.line([(s*20, y + .4), (s*14.5, y - .8)], .4, WL, .15, .8)
    for a in range(6):       # shadow under the snowflake
        q = math.radians(60*a); c.line([((9.4*k*math.sin(q) + .2)*1.0, FZ + 9.8*k*math.cos(q) - 1.0) for k in (0, 1)], 2.8, WD, .7, .8)
    c.rect(-21, 143, 21, 139.0, SKIN); c.rect(-21, 139.6, 21, 138.6, WDD, .3, .6)
    c.put()
    c = C("tback", (90, Z1, 270, Z0), WO); c.k = abs(c.ky)
    c.rect(88, 143, 116, 98, WD, 3, .6); c.rect(244, 143, 272, 98, WD, 3, .6); c.rect(88, 143, 272, 116, WD, 3, .7)
    for x in (135, 225): c.line([(x, 135), (x + (4 if x < 180 else -4), 110), (x, 98)], .35, WDD, .1, .8, True)
    c.line([(180, 138), (180, 98)], .3, WDD, .1, .6); c.rect(88, 143, 272, 139.0, SKIN); c.put()
    c = C("collar", (0, 0, 24, 4), WO); c.rect(-1, 2.4, 25, 5, WD, .5, .8); c.rect(-1, .5, 25, 1.4, WL, .25, .9); c.line([(-1, .45), (25, .45)], .2, WDD, 0, .8); c.line([(1.3, -1), (1.3, 5)], .2, WDD, 0, .8); c.line([(-1, 3.6), (25, 3.6)], .3, WDD, .1, .7); c.put()

    # ---- snowflake arm: silver rim, ice inside; from the middle (0) to the tip (9.4)
    c = C("flake", (-2.1, 0, 2.1, 9.4), ID); c.rect(-2.2, -1, 0, 10, IC); c.rect(0, -1, 2.2, 10, mix(IC, ID, .55)); O = [(.95, -.5), (1.0, 3.0), (.85, 5.6), (2.0, 6.1), (.12, 9.4)]
    for s in (-1, 1): c.line([(s*x, y) for x, y in O], .62, SL if s < 0 else SI); c.line([(s*x*1.03, y) for x, y in O], .16, SD)
    c.line([(0, -.5), (0, 8.6)], .5, IL, .08); c.line([(0, 0), (0, 8.0)], .2, IW, 0); c.line([(0, 6.4), (-1.0, 6.5)], .25, IW, .05, .8); c.line([(0, 6.4), (1.0, 6.5)], .25, IW, .05, .8)
    c.rect(-2.2, -1, 2.2, .9, IL, .4, .8); glow_line(c, [(0, 0), (0, 8.4)], 130, .5); glow_poly(c, [(-1, 0), (1, 0), (.7, 1), (-.7, 1)], 110)
    c.put()

    # ---- cape: three rows of fur; x 0 middle of the back .. 40 front edge, a point every 5, the rows below lie in the shadow of the row above
    for isl, h, sh, sd, vy in (("capeA", 15, 0, 3, .58), ("capeB", 16, .36, 5, .64), ("capeC", 20, .42, 7, .67)):
        c = C(isl, (0, 0, 40, h), FUR[2]); T = lambda x, y, sh=sh: (.72 if not sh else ip([(0, .12), (sh, .3), (sh + .2, .68), (1, .74)], y)) + .07*math.cos(x*40/5*2*math.pi)*(y > .5) - .22*max(0, y - .86)/.14
        fur(c, w=1.9, l=h*.5, seed=sd, tone=T, big=.12)
        for i in range(9):       # the big pointed locks
            x = 5*i
            for s in (-1, 1): c.line([(x + s*2.5, h*vy), (x + s*.1, h)], 1.3, FUR[1], .5, .8)
            c.line([(x + 2.5, h*(vy - .24)), (x + 2.5, h*vy)], .8, FUR[1], .35, .7)
            c.fill([(x - .2, h*(vy - .3)), (x - 1.0, h*vy), (x - .1, h*.95), (x + .5, h*vy)], FUR[4], .45, .6)
        c.put()
    c = C("capein", (0, 0, 40, 20), FURI[1]); fur(c, w=3.2, l=7, seed=9, pal=FURI, tone=lambda x, y: .25 + .45*y); c.put()

    c = C("arm", (-13, -5, 13, 30), SKIN); c.rect(-14, -6, -8.5, 31, SKS, 1.8, .85); c.rect(8.5, -6, 14, 31, SKS, 1.8, .85); c.rect(-3, 5, 2, 28, SKL, 1.6, .65); c.rect(-14, -6, 14, 9, SKS, 2, .6); c.rect(-14, -6, 14, 0, WO); c.put()

    # ---- long skirt: x 0 front edge .. 46 back, y 0 .. 77 with the fur from 65.5 down
    c = C("skirt", (0, 0, 46, 77), CL); folds(c, range(4, 46, 7), 0, 66, 7.5, 21, CD, CLL); c.rect(-1, 56, 47, 68, mix(CL, IC, .6), 5, .75)
    c.fill([(-1, -1), (-1, 22), (12, 36), (26, 42), (47, 53), (47, -1)], CDD, 3, .75); frost(c, (3, 10, 17, 25, 32, 40), 64, 15, 4, .45); c.rect(-1, -1, 1.3, 64, mix(CLL, IL, .4), .1, .95); c.line([(1.5, -1), (1.5, 64)], .3, CDD, 0, .8)
    furedge(c, -1, 47, 65.5, 79, 2.0, 2.6, 5, w=1.5, l=8, tone=lambda x, y: ip([(.8, .5), (.88, .74), (.95, .74), (1, .4)], y)); c.put()
    c = C("over", (0, 0, 46, 60), mix(CL, CLL, .35)); folds(c, range(5, 46, 8), 0, 51, 8, 31, CD, CLL); c.rect(-1, 43, 47, 53, mix(CL, IC, .55), 4, .7); c.fill([(-1, -1), (-1, 14), (47, 33), (47, -1)], CDD, 3, .7); frost(c, (6, 14, 22, 31, 41), 50, 13, 6, .42)
    furedge(c, -1, 47, 51, 62, 1.7, 2.5, 8, w=1.5, l=7, tone=lambda x, y: ip([(.8, .5), (.88, .76), (.95, .76), (1, .4)], y)); c.put()
    # ---- ice sheets on the hips: x is (angle - 30)/150*46, y 0..1 of the length * 26
    c = C("plate", (0, 0, 46, 26), mix(CD, ID, .2)); X = lambda a: (a - 30)/150*46
    for a, b in zip(PA, PA[1:]): c.fill([(X(a), -1), (X(a), 27), (X(b), 27), (X(b), -1)], mix(CD, mix(CL, ID, .4), r_(a)), .8, .8)
    c.rect(-1, -1, 47, 7, CDD, 2.5, .8); c.rect(-1, 20, 47, 27, mix(CL, IC, .7), 4, .6)
    for a in PA[1:-1]: c.line([(X(a), 3), (X(a), 27)], .8, CDD, .4, .55); c.line([(X(a) + .7, 6), (X(a) + .7, 24)], .5, IL, .2, .6)
    frost(c, (4, 11, 20, 27, 35, 43), 23.4, 9, 12, .4); silver(c, [(-1, 24.6), (47, 24.6)], 1.5); silver(c, [(.5, -1), (.5, 27)], 1.1); c.put()
    c = C("panel", (-8, 0, 8, 58), mix(CL, CLL, .5)); folds(c, (-4.4, 0, 4.4), 0, 58, 4.4, 41, CD, hx("#d2d8df")); c.rect(-9, -1, 9, 12, CDD, 3, .75); c.rect(-9, 42, 9, 59, mix(CLL, IC, .7), 6, .75); frost(c, (-5, -1.6, 2, 5.2), 56, 17, 15, .32); c.rect(-9, 53, 9, 59, IL, 2.0, .7)
    for s in (-1, 1): c.line([(s*7.3, -1), (s*7.3, 59)], .7, mix(CLL, IL, .5), .05); c.line([(s*6.8, -1), (s*6.8, 59)], .2, CDD, 0, .85)
    c.put()
    c = C("under", (0, 0, 10, 10), CDD); folds(c, (2, 5, 8), 0, 10, 2.6, 51, hx("#465163"), CD); c.rect(-1, 8.8, 11, 11, FUR[1], .3, .9); c.put()

    # ---- belt: fur, plaited rope over it; x 0 front .. 45 back
    c = C("belt", (0, 0, 45, 9.6), FUR[2]); fur(c, w=1.4, l=5.5, seed=61, tone=lambda x, y: ip([(0, .8), (.3, .72), (.62, .25), (.75, .72), (1, .5)], y)); c.rect(-1, 5.6, 46, 6.8, FUR[0], .4, .7); braid(c, -1, 46, 4.3, 2.5, 24); c.put()
    c = C("rope", (0, 0, 45, 4), SDD); braid(c, -1, 46, 2, 3.7, 20); c.put()
    c = C("skull", (-4.2, 102, 4.2, 86.6), BO); c.ell(0, 99, 2.2, 2.0, BOL, .8, .9); c.line([(0, 98), (0, 89)], 1.3, BOL, .4, .9)
    for s in (-1, 1):
        c.fill([(s*4.4, 95), (s*2.4, 93), (s*1.7, 86), (s*4.4, 86)], BOD, .5, .8); c.ell(s*2.55, 96.6, 1.25, 1.35, BOE, .12); c.ell(s*2.6, 96.4, .85, .95, hx("#2a221b"), .12); c.line([(s*1.2, 98.2), (s*2.8, 98.5), (s*3.8, 97.4)], .4, BOL, .08, .95, True); c.fill([(s*.2, 91.6), (s*1.0, 90.4), (s*.75, 88.4), (s*.15, 88.6)], hx("#3a2f25"), .08); c.line([(s*.2, 101), (s*.35, 99.2), (s*.1, 97.6)], .12, BOE, 0, .7)
    c.line([(-1.4, 87.7), (1.4, 87.7)], .3, BOE, .1, .8); c.put()
    c = C("bone", (0, 0, 4, 6), BO); c.rect(2, -1, 5, 7, BOD, .5, .8); c.rect(-1, 4, 5, 7, BOL, .8, .8); c.put()
    C("pelvis", (0, 0, 1, 1), TD).put()
    c = C("leg", (-20, 92, 20, 45), TR); c.rect(-21, 93, -11, 44, TD, 2.6, .85); c.rect(11, 93, 21, 44, TD, 2.6, .85); c.rect(-3.5, 86, 2, 50, TL, 2, .75); c.ell(0, 52, 4, 2.6, TL, 1.4, .8)
    for y in (57, 48): c.line([(-8, y + 1.5), (0, y), (8, y + 1.5)], .6, TD, .3, .8, True)
    c.put()

    # ---- gloves
    c = C("fore", (-11, F0, 11, F1), WO); c.rect(-12, 24, -6.6, 47, WD, 1.5, .8); c.rect(6.6, 24, 12, 47, WD, 1.5, .8); c.rect(-3, 30, 1.6, 44, WL, 1.2, .85)
    c.line([(4.2, 30), (4.2, 46)], .22, WDD, 0, .9); [c.line([(3.6, y), (4.8, y + .4)], .2, WDD, 0, .85) for y in np.arange(31.6, 44, 1.2)]
    for y in (42.6, 44.2): c.line([(-11, y), (-3, y + .6), (4, y - .2), (11, y + .3)], .45, WD, .15, .85, True)
    c.rect(-12, 28, 12, 30.0, WD, .5, .8); c.rect(-12, 29.2, 12, 31.4, LDD); c.rect(-12, 29.5, 12, 31.1, LE); c.rect(-12, 29.6, 12, 30.1, LL, .08); c.put()
    c = C("cuff", (0, 0, 24, 5.4), FUR[3]); fur(c, w=1.3, l=4, seed=71, up=-1, tone=lambda x, y: ip([(0, .3), (.2, .7), (.7, .78), (1, .5)], y)); c.put()
    c = C("fist", (0, -4, 360, 4), WO); c.k = abs(c.ky); c.rect(20, -5, 75, 5, WL, .7, .8); c.rect(290, -5, 361, 5, WD, .6, .7); c.rect(98, -5, 282, 5, SKIN); c.rect(205, -5, 282, 5, SKS, .5, .8)
    for y in (-2.9, -.8, 1.1, 3): c.ell(165, y, 26, .45, SKL, .25, .85)
    for y in (-1.75, .15, 2.05): c.rect(70, y - .1, 98, y + .1, WDD, .05, .8); c.rect(98, y - .1, 282, y + .1, SKD, .05, .9)
    c.rect(94, -5, 104, 5, SD); c.rect(96, -5, 101, 5, SL); c.put()
    c = C("palm", (0, 0, 20, 8), WO); c.rect(-1, -1, 21, 1.6, WD, .6, .8); c.put()
    c = C("finger", (0, 0, 6, 8), WO); c.rect(-1, 4, 7, 9, SKIN); c.rect(-1, 6.4, 7, 9, SKL, .6, .7); c.rect(-1, 3.6, 7, 4.3, SD); c.rect(-1, 3.75, 7, 4.05, SL); c.put()
    c = C("spike", (0, 0, 4, 9), IC); c.rect(-1, -1, 1, 10, IL); c.rect(1, -1, 2, 10, IC); c.rect(2, -1, 3, 10, ID); c.rect(-1, -1, 5, 2.4, IL, .8, .8); c.line([(1, 0), (1, 6)], .22, IW); c.line([(2, 0), (2, 6)], .16, IW, 0, .7); c.rect(-1, 6.3, 5, 10, SI); c.rect(-1, 6.3, 1, 10, SL); c.line([(-1, 6.2), (5, 6.2)], .4, SDD); c.line([(-1, 6.6), (5, 6.6)], .25, SW); c.put()

    # ---- boots
    c = C("boot", (0, BZ0, 17, BZ1), mix(FUR[2], WO, .35)); P5 = [mix(a, WO, .30) for a in FUR]; fur(c, w=1.5, l=9, seed=81, pal=P5, tone=lambda x, y: .66 - .3*x - .25*(y < .16)); c.rect(-1, 47, 18, 38.5, INK, 1.5, .4)
    def strap(P): c.line([(x, y - .5) for x, y in P], 2.5, INK, .4, .55); c.line(P, 2.0, LDD); c.line(P, 1.55, LE); c.line([(x, y + .4) for x, y in P], .4, LL, .08)
    for y in (39, 29.5, 20): strap([(-1, y), (18, y - 9)]); strap([(18, y), (-1, y - 9)])
    furedge(c, -1, 18, 12.4, 4, -1.6, 2.2, 83, w=1.8, l=3.6, pal=P5, tone=lambda x, y: .75); c.put()
    c = C("bcuff", (0, 0, 17, 10), FUR[3]); fur(c, w=1.5, l=7, seed=85, tone=lambda x, y: ip([(0, .35), (.12, .7), (.5, .78), (.8, .62), (1, .3)], y)); c.put()
    c = C("foot", (0, 0, 26, 9), WO); fur(c, w=2.2, l=3.4, seed=87, pal=[mix(a, WO, .45) for a in FUR], tone=lambda x, y: .75 - .4*y); c.rect(-1, 5, 27, 7.4, WD, .9, .7)
    c.rect(8.6, -1, 13.6, 7.6, SDD); c.rect(9.0, -1, 13.2, 7.6, SI); c.rect(9.3, -1, 10.6, 7.6, SW, .15, .9); c.rect(12.1, -1, 13.2, 7.6, SD, .2, .9); c.line([(11.1, 1.8), (11.1, 7.6)], .3, SDD)
    c.rect(18.6, -1, 27, 7.4, SD); c.rect(18.6, -1, 27, 3.4, SL, 1.2, .9); c.rect(-1, 7.2, 27, 10, LD); c.line([(-1, 7.2), (27, 7.2)], .35, LDD); c.line([(-1, 7.7), (27, 7.7)], .2, LL, 0, .8); c.put()
    c = C("hoof", (0, 0, 10, 9), SI); c.rect(-1, 5.6, 11, 10, SD, 1.0, .8); c.rect(-1, -1, 1.6, 10, SDD, .6, .8); c.rect(8.4, -1, 11, 10, SD, .6, .8); c.ell(5, 3.2, 1.6, 2.2, SW, .6, .95); c.ell(4.6, 5.6, .6, 1.4, IL, .4, .6); c.rect(-1, -1, 11, .7, SDD, .15, .9); c.put()

    # ---- band, antlers, rune
    c = C("band", (0, 0, 180, 3), SI); c.k = abs(c.ky); c.rect(-1, .5, 181, 1.4, SW, .2, .9); c.rect(-1, 2.0, 181, 4, SD, .25, .9); c.line([(-1, .1), (181, .1)], .22, SD); c.line([(-1, 2.9), (181, 2.9)], .22, SDD)
    for a in (30, 106): c.fill([(a - 5, 1.5), (a, .4), (a + 5, 1.5), (a, 2.6)], SDD); c.fill([(a - 3.4, 1.5), (a, .75), (a + 3.4, 1.5), (a, 2.25)], IC)
    c.put()
    c = C("antler", (0, 0, 6, 36), IC); r = random.Random(5)
    for x, k in ((0, IC), (1, IL), (2, mix(IC, IL, .5)), (3, IC), (4, mix(IC, ID, .5)), (5, mix(IC, ID, .25))): c.rect(x, -1, x + 1, 37, k, .06)
    c.rect(-1, -1, 7, 7, ID, 2.5, .8); c.rect(-1, 24, 7, 37, IL, 5, .8); c.rect(-1, 33, 7, 37, IW, 1.2, .8)
    for i in range(9): x, y = r.uniform(.5, 5.5), r.uniform(4, 30); c.line([(x, y), (x + r.uniform(-.5, .5), y + 2), (x + r.uniform(-.7, .7), y + 4.4)], .16, IW, .02, .85, False, True)
    c.rect(-1, -1, 7, .9, SD); GEMS.append((c, [(-1, 28), (7, 28), (7, 37), (-1, 37)], 60, 0)); GEMS.append((c, [(-1, 32), (7, 32), (7, 37), (-1, 37)], 120, 0)); c.put()
    c = C("gem", (-1, -1, 1, 1), SI); c.fill([(0, -1), (1, 0), (0, 1), (-1, 0)], SI); c.rect(-1.1, -1.1, 0, 1.1, SL, .05, .8); Q = [(0, -.78), (.62, 0), (0, .78), (-.62, 0)]; c.line(Q + Q[:1], .12, SDD); c.fill(Q, ID); c.fill([(0, -.7), (0, .7), (-.55, 0)], IC)
    for P in ([(0, -.5), (0, .5)], [(0, -.3), (.26, -.05), (0, .18)], [(0, .05), (-.24, .28)]): c.line(P, .1, IW); glow_line(c, P, 170, .12)
    glow_poly(c, Q, 90); c.put()
    c = C("drop", (-1, -1, 1, 1), ID); c.rect(-1.1, -1.1, 0, 1.1, IL); c.rect(0, -1.1, 1.1, 0, IC); c.rect(-1.1, -1.1, 1.1, -.8, SI); glow_poly(c, [(0, -.7), (.7, 0), (0, .8), (-.7, 0)], 90); c.put()
    C("silver", (0, 0, 1, 1), SI).put(); C("dark", (0, 0, 1, 1), hx("#4a5563")).put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "mage_g4.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "mage_g4_glow.png"))
    print("PAINTED G4")

if __name__ == "__main__": main()
