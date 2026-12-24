"""Paints medic_g4.png and medic_g4_glow.png (1024x1024) for the Medic Frost set. Canvas class from ../g3/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#b06f4e")
LB, LBD, LBL, LBS = hx("#835638"), hx("#54341f"), hx("#a57349"), hx("#c69666")          # warm brown leather
FU, FUD, FUL, FUX = hx("#e2dac6"), hx("#a99c84"), hx("#f8f3e6"), hx("#7d705c")          # cream fur
WO, WOD, WOL, WOX = hx("#8d8780"), hx("#625d58"), hx("#aca69e"), hx("#4a4643")          # grey wool
FE, FED, FEL, FES = hx("#59616a"), hx("#2f353b"), hx("#87919b"), hx("#bcc7d0")          # dark iron
DL, DLD, DLL = hx("#5b3a27"), hx("#38231a"), hx("#80563b")                              # dark leather: belt, straps, gloves
TR, TRD, TRL = hx("#4b4641"), hx("#312d2a"), hx("#645d56")                              # trousers
FT, FTD, FTL, FTX = hx("#a08d75"), hx("#74634f"), hx("#c2b096"), hx("#59493a")          # felt
HO, HOD, HOL = hx("#dcc89c"), hx("#9a7f55"), hx("#f6ebca")                              # horn
ICE, ICED, ICEL, ICEW = hx("#7cc4e2"), hx("#3d82a8"), hx("#b9e8f7"), hx("#f0fcff")      # ice blue
LINE = hx("#241a14")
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

GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(LB, np.uint8)
circ = lambda x, y, r, ry=None, n=40: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
def glow(c, P, v, w=0): GEMS.append((c, P, v, w))
def tuft(c, x, y, l, w, lean, col, al=1): c.fill([(x - w, y), (x - w*.5 + lean*.4, y + l*.55), (x + lean, y + l), (x + w*.7 + lean*.4, y + l*.5), (x + w, y)], col, 0, al)
def stitch(c, P, col=LBD, w=.28, step=1.3):
    q = cat(P, 200) if len(P) > 2 else np.array([np.array(P[0]) + (np.array(P[1]) - P[0])*t for t in np.linspace(0, 1, 200)]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    for d in np.arange(0, s[-1] - step*.6, step): c.line([(np.interp(d + e, s, q[:, 0]), np.interp(d + e, s, q[:, 1])) for e in (0, step*.6)], w, col)
RUNES = [[[(0, -1), (0, 1)], [(0, -1), (.6, -.45)], [(0, -.35), (.6, .2)]], [[(-.45, 1), (-.45, -1), (.45, 1), (.45, -1)]], [[(0, 1), (0, -1)], [(-.6, -.35), (0, -1), (.6, -.35)]], [[(-.45, 1), (-.45, -1), (.45, -.35), (.45, 1)]], [[(.45, -1), (-.35, -.3), (.35, .3), (-.45, 1)]]]
def rune(c, k, x, y, r, w, col, g=None):
    for P in RUNES[k % 5]:
        q = [(x + a*r, y + b*r) for a, b in P]; c.line(q, w, col)
        if g: glow(c, q, g, w)
def soft(c, n, seed, col, l, w, al=.3):        # soft brush marks, downwards
    r = random.Random(seed); b = c.b
    for _ in range(n): x, y = r.uniform(b[0], b[2]), r.uniform(b[1], b[3]); c.line([(x, y), (x + r.uniform(-.25, .25)*l, y + l*r.uniform(.5, 1)*(1 if c.ky > 0 else -1))], w*r.uniform(.5, 1.2), col, w*.35, al)
def knit(c, x0, x1, y0, y1, step):
    for x in np.arange(x0, x1, step): c.rect(x - step*.14, y0, x + step*.14, y1, WOD, step*.07, .75); c.rect(x + step*.3, y0, x + step*.55, y1, WOL, step*.09, .6)

def main():
    # ---- wool top: x = degrees/90*20, y = z
    for isl, x0 in (("tfront", -20), ("tback", 0)):
        c = C(isl, (x0, Z1, 20, Z0), WO); c.rect(-21, 140, 21, 116, WOD, 2, .6)
        for z in range(97, 137, 2): c.line([(-21, z), (-8, z + .5), (8, z - .3), (21, z + .3)], .35, WOD, .15, .5, True)
        c.ell(0, 106, 9, 5, WOL, 2.5, .7); c.rect(15, 140, 21, 94, WOD, 2, .7)
        if x0: c.rect(-21, 140, -15, 94, WOD, 2, .7)
        for x in (-11, 11): c.line([(x, 118), (x*.92, 95)], .3, WOX); c.line([(x + .5, 118), (x*.92 + .5, 95)], .25, WOL, .05, .7)
        c.rect(-21, 101.6, 21, 90, FUD, .1); r = random.Random(4)
        for _ in range(150): tuft(c, r.uniform(-21, 21), r.uniform(100, 102), r.uniform(1.4, 2.6), .45, r.uniform(-.4, .4), r.choice((FU, FUL, FUD)))
        # standing wool collar, open in front with skin in the notch
        c.rect(-21, 140, 21, 137.2, SKIN); c.rect(-21, 137.3, 21, 136.9, WOX); c.rect(-21, 136.9, 21, 136.2, WOL)
        if x0: c.fill([(-5, 140), (0, 130.5), (5, 140)], WOX); c.fill([(-4.3, 140), (0, 131.6), (4.3, 140)], SKIN); c.ell(0, 134.6, 1, 1, SKD, .5, .5)
        c.put()
    c = C("arm", (-13, A0, 13, A1), WO); c.rect(-14, -11, -8, 31, WOD, 2, .8); c.rect(8, -11, 14, 31, WOD, 2, .8); c.rect(-14, -11, 14, 12, WOD, 2, .7); c.ell(-1, 18, 3.2, 5, WOL, 1.5, .8)
    for y in (13, 16.5, 20, 22.5, 24.5): c.line([(-13, y - .8), (-4, y + .5), (5, y - .4), (13, y + .8)], .45, WOD, .15, .8, True)
    c.put()

    # ---- poncho, half: x 0 front .. 45 back, y 0 collar .. 25 hem
    c = C("poncho", (0, 0, 45, 25), LB); c.rect(-1, 17, 46, 26, LBD, 3, .55); c.rect(-1, 2, 46, 9, LBL, 2.5, .75); c.ell(22, 7, 7, 4.5, LBS, 2.5, .65); c.ell(42, 9, 5, 5, LBL, 2.5, .6)
    for x, d in ((4, 1), (10, 2), (16, 1), (28, -1), (33, 1.5), (39, -1)):
        c.fill([(x, 5), (x + d + 1.5, 26), (x + d - 1.2, 26)], LBD, .7, .7); c.fill([(x + 2, 6), (x + d + 3.6, 26), (x + d + 2.3, 26)], LBS, .7, .45)
    soft(c, 60, 2, LBD, 4, .35); soft(c, 50, 3, LBS, 4, .35)
    cord = [(9, 3.0), (13, 4.8), (22, 4.2), (33, 8.2), (45.5, 12.5)]
    c.line([(x, y + .35) for x, y in cord], .75, LBD, .15, .8, True); c.line(cord, .5, LBS, 0, 1, True); q = cat(cord, 14)
    for x, y in q[1:-1]: c.line([(x - .2, y - .9), (x + .2, y + .9)], .4, LBD); c.line([(x - .3, y - .8), (x + .1, y + .8)], .2, LBS)
    stitch(c, [(0, 21.6), (45, 21.6)]); r = random.Random(7); c.rect(-1, -1, 46, 1.4, FU)
    for _ in range(170): tuft(c, r.uniform(-1, 46), r.uniform(-1, .9), r.uniform(1, 1.9), .4, r.uniform(-.5, .5), r.choice((FU, FUL, FUD, FUL)))
    c.put()

    # ---- fur borders: y 0 lies on leather (furb) or wool (furg), 10 is tucked under the edge
    for isl, base, dk, seed in (("furb", LB, LBD, 5), ("furg", WO, WOD, 6)):
        c = C(isl, (0, 0, 66, 10), FU); c.k = abs(c.ky); r = random.Random(seed); c.rect(-2, -2, 68, 1.9, base); c.rect(-2, .9, 68, 2.4, dk, .35, .8)
        for x in np.arange(-1, 67, 1.25): tuft(c, x + r.uniform(-.3, .3), 3.6, -r.uniform(2.0, 3.4), .95, r.uniform(-.6, .6), FUD); tuft(c, x + .5, 3.8, -r.uniform(1.6, 2.7), .8, r.uniform(-.5, .5), FU)
        c.rect(-2, 7.6, 68, 12, FUD, 1.1, .9)
        for _ in range(330): x, y = r.uniform(-1, 67), r.uniform(2.4, 8.6); tuft(c, x, y, r.uniform(1.6, 3), .42, r.uniform(-.9, .3), r.choice((FUL, FUL, FU, FUD)) if y < 6.5 else r.choice((FU, FUD, FUD)), .9)
        for x in np.arange(-1, 67, 2.1): tuft(c, x + r.uniform(-.6, .6), r.uniform(5, 6.4), 3.3, .5, r.uniform(-.8, 0), FUX, .55); tuft(c, x + .8, 4.6, 3.0, .6, r.uniform(-.8, 0), FUL)
        c.put()

    # ---- round iron brooch with the ice blue rune cross
    c = C("brooch", (-4.6, -4.6, 4.6, 4.6), FED); c.ell(0, 0, 4.4, 4.4, LINE); c.ell(0, 0, 4.2, 4.2, FE); c.ell(-.4, -.5, 3.9, 3.8, FEL, .3); c.ell(.2, .3, 3.75, 3.7, FE, .3)
    for k in range(12): a = k*math.pi/6 + .26; c.ell(3.85*math.cos(a), 3.85*math.sin(a), .2, .2, FES)
    c.ell(0, 0, 3.4, 3.4, LINE); c.ell(0, 0, 3.2, 3.2, FED); c.ell(0, .5, 2.8, 2.5, FE, .5, .8)
    for k in range(4):
        q = k*math.pi/2; R = lambda P: [(x*math.cos(q) - y*math.sin(q), x*math.sin(q) + y*math.cos(q)) for x, y in P]
        arm_ = [(-.5, -.5), (-.42, -2.2), (-.85, -3.1), (.85, -3.1), (.42, -2.2), (.5, -.5), (0, 0)]; c.line(R(arm_[:-1]), .35, LINE); c.fill(R(arm_), ICE); c.line(R([(0, -.3), (0, -2.9)]), .34, ICEW, .08); glow(c, R(arm_), 235)
        x, y = R([(1.55, -1.55)])[0]; rune(c, k, x, y, .62, .2, ICEL, 150)
    c.fill([(0, -.95), (.95, 0), (0, .95), (-.95, 0)], ICEL); c.ell(0, 0, .45, .45, ICEW, .1); glow(c, [(0, -.95), (.95, 0), (0, .95), (-.95, 0)], 255); c.put()
    c = C("iron", (0, 0, 12.8, 2), FE); c.rect(-1, -1, 14, .3, FES, .1); c.rect(-1, 1.6, 14, 3, FED, .1)
    for x in (1, 11.8): c.ell(x, 1, .4, .4, FED); c.ell(x - .08, .9, .25, .25, FES)
    c.put()

    # ---- hood, half: x 0 at the fur .. 30 seam at the back, y 0 top .. 27 neck. Light on top
    c = C("hood", (0, 0, 30, 27), LB); c.rect(-1, 15, 31, 28, LBD, 5, .6); c.rect(-1, -1, 31, 5.5, LBS, 2.6, .85); c.ell(12, 9, 8, 4, LBL, 2.6, .8); c.rect(-1, -1, 1.6, 28, LBD, .9, .6)
    for P in ([(29, 5), (20, 9), (12, 17), (7, 25)], [(30, 10), (24, 14), (19, 21), (17, 28)], [(4, 8), (6, 16), (5, 24)], [(30, 17), (27, 21), (26, 28)]):
        c.line(P, 1.5, LBD, .6, .65, True); c.line([(x - 1.5, y - .4) for x, y in P], .9, LBS, .5, .5, True)
    c.rect(29.4, 2, 31, 28, LBD, .15); c.rect(-1, -1, 31, .35, LBD, .15, .85); stitch(c, [(28.6, 3), (28.6, 27)], LBD, .22); stitch(c, [(1, 1.0), (29, 1.0)], LBD, .22)
    soft(c, 50, 8, LBD, 4, .3, .25); soft(c, 50, 9, LBS, 4, .3, .25); c.put()
    c = C("collar", (0, 0, 40, 6), LB); c.k = abs(c.ky); c.rect(-1, -1, 41, 1.3, LBD, .7, .8); c.rect(-1, 2.4, 41, 4.2, LBL, .7, .8); c.rect(-1, 5.5, 41, 7, LBD, .08); stitch(c, [(0, 4.7), (40, 4.7)], LBD, .22); c.put()
    C("dark", (0, 0, 1, 1), hx("#38251a")).put(); C("under", (0, 0, 1, 1), hx("#403a35")).put()

    # ---- five rune tablets on a cord
    c = C("tabs", (-6.6, 161.0, 6.6, 157.1), hx("#23242a")); c.k = abs(c.ky)
    for i, x in enumerate((-5.3, -2.65, 0, 2.65, 5.3)):
        c.rect(x - 1.02, 160.4, x + 1.02, 156.8, ICED); c.rect(x - .8, 160.1, x + .8, 157.4, ICE); c.rect(x - .8, 160.1, x - .5, 157.4, ICEL, .08); c.rect(x - .8, 160.1, x + .8, 159.7, ICEL, .08)
        rune(c, i, x + .05, 158.75, .85, .3, hx("#1f5676")); rune(c, i, x, 158.8, .85, .2, ICEW); glow(c, [(x - .8, 160.1), (x + .8, 160.1), (x + .8, 157.4), (x - .8, 157.4)], 120); rune_g = [[(x + a*.85, 158.8 + b*.85) for a, b in P] for P in RUNES[i]]; [glow(c, q, 255, .25) for q in rune_g]
    c.rect(-7, 162, 7, 160.3, DLD); c.rect(-7, 160.95, 7, 160.55, LBS)
    for x in np.arange(-6.6, 6.7, .6): c.line([(x, 161.2), (x + .25, 160.2)], .12, DLD)
    c.put()

    # ---- trousers, skirt of woven bands
    C("pelvis", (0, 103, 20, 80), TRD).put()
    c = C("leg", (-20, 92, 20, 46), TR); c.rect(-21, 93, -11.5, 45, TRD, 2.4, .85); c.rect(12.5, 93, 21, 45, TRD, 2.4, .85); c.rect(-21, 94, 21, 66, TRD, 2, .7); c.ell(-1, 57, 5.5, 6, TRL, 2.2, .9)
    for x, y, d in ((-6, 62, 1), (5, 58, -1), (-4, 54, 1), (6, 51, -1), (-7, 49, 1)): c.line([(x - 4, y + d), (x, y), (x + 4, y + d*.6)], .8, TRD, .3, .8, True); c.line([(x - 4, y + d - .9), (x, y - .9), (x + 4, y + d*.6 - .9)], .45, TRL, .25, .7, True)
    c.put()
    c = C("skirt", (0, 0, 68, 39), WO); w, h = c.im.size; X, Y = np.meshgrid((np.arange(w) - PAD*S)/c.kx, (np.arange(h) - PAD*S)/c.ky); X = 68 - X; W = 4.6
    p, q = (X + Y)/2**.5/W, (X - Y)/2**.5/W; i, j = np.floor(p), np.floor(q); fp, fq = p - i, q - j; top = (i + j) % 2 == 0; across = np.where(top, fq, fp); along = np.where(top, fp, fq)      # which band is on top
    e = np.minimum(across, 1 - across); en = np.minimum(along, 1 - along); val = .62 + .38*np.clip(en/.3, 0, 1) - .10*top; val += .13*np.exp(-((across - .22)/.09)**2); rib = .035*np.sin(along*2*np.pi*9 + 2.4*abs(across - .5)*6); val = np.where(e < .055, .27, val + rib)
    ramp = [(.2, WOX), (.55, WOD), (.82, WO), (1.05, WOL)]; im = np.stack([np.interp(val, [r[0] for r in ramp], [r[1][k] for r in ramp]) for k in range(3)], 2); c.im = Image.fromarray(im.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)); c.rect(-1, -1, 69, 6, WOX, 2.5, .7); c.rect(-1, 33, 69, 41, WOX, 2, .4); c.put()
    c = C("belt", (0, 0, 60, 4.6), DL); c.k = abs(c.ky); c.rect(-1, -1, 61, .35, DLD); c.rect(-1, 4.2, 61, 6, DLD); c.rect(-1, .5, 61, 1.5, DLL, .25); c.rect(-1, 3.2, 61, 4.2, DLD, .4, .7)
    for x in (9, 13, 17): c.ell(x, 2.3, .55, .45, LINE)
    for x in (22, 40): c.rect(x - 1.2, -1, x + 1.2, 6, DLD); c.rect(x - .8, -1, x + .8, 6, DLL)
    stitch(c, [(0, .75), (60, .75)], LBS, .13, 1.6); c.put()

    # ---- bottle, horn, pouch with buckle, herbs
    c = C("bottle", (-9, 0, 9, 12), ICE); c.rect(-10, 4.4, 10, 7.0, ICEL); c.rect(-10, 7.0, 10, 13, ICE); c.rect(-10, 10, 10, 13, ICED, .8, .85); c.rect(-10, 4, -5.5, 13, ICED, 1, .7); c.rect(5.5, 4, 10, 13, ICED, 1, .7); c.line([(-10, 7.0), (10, 7.0)], .4, ICEW)
    c.line([(-2.6, 5.4), (-3.2, 8), (-2.8, 10)], .8, ICEW, .1, 1, True); c.ell(2.2, 9.2, .5, .35, ICEW); c.ell(1.2, 8.1, .35, .25, ICEW); glow(c, [(-9.5, 4.4), (9.5, 4.4), (9.5, 11), (-9.5, 11)], 150)
    c.rect(-10, 2.4, 10, 4.4, ICED); c.rect(-3, 2.4, 0, 4.4, ICEL, .3); c.rect(-10, 1.7, 10, 2.5, ICEL); c.rect(-10, 2.9, 10, 3.6, DLD); c.rect(-10, -1, 10, 1.7, LBS); c.rect(-10, 1.2, 10, 1.75, LBD, .15); c.rect(-10, -1, 10, .4, hx("#ddb486"), .2); c.put()
    c = C("horn", (0, 0, 360, 20), HO); c.k = abs(c.ky); r = random.Random(3)
    c.rect(120, -1, 240, 21, HOD, 1, .85); c.rect(-5, -1, 60, 21, HOL, 1, .85); c.rect(320, -1, 366, 21, HOL, 1, .85)
    for _ in range(26): x = r.uniform(0, 360); c.line([(x, 5), (x + r.uniform(-10, 10), 15)], .2, HOD, .1, .5)
    c.rect(-5, -1, 366, 5.2, FE); c.rect(-5, .8, 366, 1.7, FES, .2); c.rect(110, -1, 250, 5.2, FED, .8, .7)
    for x in range(15, 360, 45): rune(c, x//45, x, 3.2, 1.0, .25, FED) if False else c.line([(x, 2.3), (x + 14, 4.3), (x + 28, 2.3)], .3, FED)
    for y in (0, 5.2, 15.2): c.rect(-5, y - .45, 366, y + .45, LBD); c.rect(-5, y - .3, 366, y + .05, LBS)
    c.rect(-5, 15.6, 366, 21, FE); c.rect(-5, 15.6, 80, 21, FEL, .5); c.put()
    c = C("mouth", (-3, -3, 3, 3), LBS); c.ell(0, 0, 2.7, 2.7, LBD); c.ell(-.1, -.1, 2.5, 2.5, LBS); c.ell(0, 0, 2.05, 2.05, LINE); c.ell(0, .6, 1.5, 1.2, hx("#4a3423"), .5); c.put()
    c = C("pouch", (0, 0, 10, 10), DL); c.rect(-1, -1, 11, 1, DLL, .4); c.rect(-1, 3.4, 11, 4.95, DLD, .5, .8); c.fill([(-1, -1), (11, -1), (11, 1.8), (5, 3.0), (-1, 1.8)], DLD); c.fill([(-1, -1), (11, -1), (11, 1.5), (5, 2.7), (-1, 1.5)], LB); c.rect(-1, .3, 11, 1.0, LBL, .3, .8); c.ell(5, 2.2, .45, .35, FES)
    c.rect(-1, 5, 11, 11, DL); c.rect(.2, 5.3, 9.8, 9.7, FED); c.rect(.5, 5.5, 9.5, 9.5, FEL); c.rect(1.7, 6.4, 8.3, 8.6, DLD); c.rect(-.5, 7.2, 8.6, 7.8, FES); c.put()
    G1, G2, G3, G4 = hx("#7d7a3a"), hx("#4d4a22"), hx("#a9a251"), hx("#c9b765"); c = C("herb", (0, 0, 8, 19), G2); r = random.Random(12)
    for x in np.arange(0, 8.2, .55): c.line([(4 + (x - 4)*.8, -1), (x, 5)], .22, r.choice((G1, G3, G4)))
    for y in np.arange(4.6, 19, .75):
        for x in np.arange(-.3, 8.6, 1.15): x += r.uniform(-.35, .35); c.fill([(x, y), (x + .5, y + 1.0), (x + (x - 4)*.12, y + 2.5), (x - .5, y + 1.0)], r.choice((G1, G3, G1, G4)), .04); c.line([(x, y + .3), (x + (x - 4)*.1, y + 2.0)], .1, G2)
    c.rect(-1, 4.0, 9, 5.5, DLD); c.rect(-1, 4.2, 9, 4.6, LBS); c.rect(-1, 4.85, 9, 5.2, LBL); c.put()

    # ---- arm warmers, fingerless gloves, wrist stones
    c = C("fore", (-11, F0, 11, F1), WO); knit(c, -12, 12, F0 - 1, F1 + 1, 1.1); c.rect(-12, F0, -8, F1 + 1, WOD, 1.6, .7); c.rect(8, F0, 12, F1 + 1, WOD, 1.6, .7); c.rect(-12, 40.6, 12, 41.4, WOD, .3, .8)
    for P in ([(-12, 34), (0, 36.5), (12, 34)], [(-12, 39.5), (0, 36.5), (12, 39.5)], [(-12, 42.4), (12, 42.4)]): c.line(P, .95, LINE, .05, .8); c.line(P, .65, DLL); c.line([(x, y - .15) for x, y in P], .22, LBS)
    c.rect(-12, 46.3, 12, 49, DL); c.rect(-12, 46.1, 12, 46.5, DLD); c.put()
    c = C("fist", (0, -4.2, 360, 4.2), DL); c.k = abs(c.ky); c.rect(10, -5, 110, 5, DLL, .8, .8); c.rect(185, -5, 285, 5, SKIN); c.rect(190, -5, 225, 5, SKL, .5, .8); c.rect(250, -5, 285, 5, SKS, .5, .8)
    for y in (-1.85, .15, 2.15): c.rect(110, y - .14, 186, y + .14, DLD, .05); c.rect(185, y - .14, 285, y + .14, SKD, .05, .9)
    c.rect(181, -5, 188, 5, DLD); c.rect(176, -5, 181, 5, LBL, .05, .8)
    for y in (-2.8, -.8, 1.2, 3.1): c.ell(105, y, 9, .55, LBL, .25, .8)
    c.put()
    c = C("palm", (0, 0, 20, 8), DL); c.rect(-1, -1, 21, 1.4, DLD, .4); c.ell(14, 4.5, 4.5, 2.2, DLL, .8, .8); c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.ell(2, 6, 1.6, 1.6, SKL, .5, .8); c.rect(-1, -1, 7, 3.9, DL); c.rect(-1, 3.6, 7, 4.1, DLD); c.put()
    c = C("stone", (-1, -1, 1, 1), ICED); c.ell(0, 0, .86, .9, ICE); c.ell(-.15, -.15, .6, .65, ICEL, .12); rune(c, 0, -.1, .02, .5, .2, hx("#2b6a8c")); rune(c, 0, -.13, 0, .5, .11, ICEW); glow(c, circ(0, 0, .85, .9), 130); c.put()

    # ---- felt boots
    c = C("boot", (0, BZ0, 17, BZ1), FT); c.rect(12, 58, 18, 10, FTD, 2, .7); c.rect(2, 46, 7, 14, FTL, 1.5, .85); c.rect(-1, 58, 18, 40, FTD, 1.2, .9); soft(c, 60, 4, FTD, 3, .3, .3); soft(c, 40, 5, FTL, 3, .3, .35)
    for z in (18, 26, 34):
        for a, b in ((-2.5, 3.5), (3.5, -2.5)):
            P = [(-1, z + a), (18, z + b)]; c.line([(x, y - .5) for x, y in P], 1.7, FTX, .3, .6); c.line(P, 1.4, DLD); c.line(P, 1.05, DL); c.line([(x, y + .22) for x, y in P], .3, LBL)
    c.put()
    c = C("cuff", (0, 0, 24, 10), FT); c.rect(-1, -1, 25, 2, FTL, .6); c.rect(-1, 8.2, 25, 11, FTD, .5, .9); c.rect(18, -1, 25, 11, FTD, 2, .4); c.rect(-1, 2.5, 25, 2.75, FTX, .04, .8); c.rect(-1, 8.0, 25, 8.25, FTX, .04, .8)
    n = 193; xs = np.linspace(-1, 25, n); st = [np.array([(x, 5.35 + 1.75*math.sin(x*math.pi/4 + k*2*math.pi/3)) for x in xs]) for k in range(3)]     # three plaited strands
    seg = [(s, i) for i in range(0, n - 1, 8) for s in range(3)]
    for s, i in sorted(seg, key=lambda q: (math.cos(st[q[0]][min(q[1] + 4, n - 1)][0]*math.pi/4 + q[0]*2*math.pi/3) > 0)): P = [tuple(p) for p in st[s][i:i+10]]; c.line(P, 1.05, FTX); c.line(P, .68, FTL)
    c.line([(-1, 9.5), (25, 9.5)], .25, FTX, .05, .7); c.put()
    c = C("foot", (0, 0, 28.5, 9), FT); c.rect(-1, -1, 30, 2.6, FTL, 1.1, .9); c.rect(-1, 4.8, 30, 7.4, FTD, 1, .8); c.ell(20.5, 2, 4, 1.4, hx("#d6c6ac"), .8, .9)
    for P in ([(9, -1), (11, 3), (10, 7)], [(13, -1), (14.5, 3), (14, 6)]): c.line(P, .45, FTD, .2, .8, True)
    c.fill([(20.5, 7.6), (24, 5.6), (30, 2.5), (30, 10), (20.5, 10)], DLL, .2); c.rect(-1, 7.4, 30, 10, DLD); c.line([(-1, 7.4), (30, 7.4)], .3, LBL); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g4.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "medic_g4_glow.png"))
    print("PAINTED")

if __name__ == "__main__": main()
