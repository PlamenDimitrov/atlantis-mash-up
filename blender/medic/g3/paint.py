"""Paints medic_g3.png and medic_g3_glow.png (1024x1024) for the Medic Ember Set (Grade 3)."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#b06f4e")

# Ember Set palette sampled from the 4 Cinder Forum medic reference images
IRON, IRD, IRL, IRS = hx("#38383d"), hx("#1b1b1f"), hx("#5c5d64"), hx("#8d9098")         # charcoal black iron
BR, BRD, BRL, BRS = hx("#b07f47"), hx("#644221"), hx("#dfa96b"), hx("#fae0aa")           # warm bronze / antique gold
CR, CRD, CRL, CRS = hx("#89292f"), hx("#4e1419"), hx("#b23a42"), hx("#d35860")           # deep crimson tunic & skirt
CRM, CRMD, CRML, CRMS = hx("#dcd2be"), hx("#998c77"), hx("#f2ead8"), hx("#ffffff")       # cream sash & bandage wraps
LE, LED, LEL, LES = hx("#7c5337"), hx("#492d1c"), hx("#a67450"), hx("#c89872")           # medium brown leather (boots, belt)
PT, PTD, PTL = hx("#393330"), hx("#201c1a"), hx("#58504b")                               # dark charcoal-brown trousers
POT, POTD, POTL, POTS = hx("#9d6643"), hx("#5a351f"), hx("#ca8d61"), hx("#ecc096")       # clay/bronze potion bottles
GLW, GLWO, GLWY = hx("#ff7a1a"), hx("#e24a0d"), hx("#ffe48a")                            # fiery orange ember glow
LINE = hx("#181210")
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
    def bronze(c, P, w, curve=False):
        c.line(P, w + .35, LINE, 0, .9, curve); c.line(P, w, BR, 0, 1, curve)
        up = .15*w*np.sign(c.ky)
        c.line([(p[0] - .05*w, p[1] - abs(up)*(1 if c.ky > 0 else -1)) for p in P], w*.36, BRL, 0, .95, curve)
    def put(c):
        x, y, w, h = ISL[c.isl]
        A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))

GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(CR, np.uint8)
circ = lambda x, y, r, ry=None, n=40: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
SG = lambda c: 1 if c.ky > 0 else -1
def glow(c, P, v, w=0): GEMS.append((c, P, v, w))
def rivet(c, x, y, r=.42):
    c.ell(x, y, r*1.35, r*1.35, LINE); c.ell(x, y, r, r, BR); c.ell(x - r*.25, y - r*.3*SG(c), r*.48, r*.45, BRS)
def buckle(c, x, y, w, h, t=.42):
    c.bronze([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (x - w, y - h), (x, y - h)], t)
    c.line([(x - w, y), (x + w*.5, y)], t*.65, BRL)
def scratch(c, n, ln, seed):
    r = random.Random(seed); b = c.b
    for _ in range(n):
        x, y, q, l = r.uniform(b[0], b[2]), r.uniform(b[1], b[3]), r.uniform(-.9, .9), ln*r.uniform(.4, 1)
        c.line([(x, y), (x + l*math.sin(q), y + l*math.cos(q))], 1.0*S/c.k, r.choice((IRS, IRD)), 0, .45)

def main():
    # ---- tfront: x = degrees/90*20, y = z (Z1 top .. Z0 bottom)
    c = C("tfront", (-20, Z1, 20, Z0), CR)
    # bare neck & shoulders skin
    c.rect(-21, 140, 21, 134.8, SKIN)
    c.fill([(-7.2, 135.2), (0, 126.8), (7.2, 135.2), (7.2, 140), (-7.2, 140)], SKIN)
    c.ell(0, 134.8, 1.0, 1.2, SKD, .6, .55)
    # deep crimson V-neck tunic & wrapped waist folds
    c.rect(-21, 135, -14.5, 95, CRD, 2.2, .75); c.rect(14.5, 135, 21, 95, CRD, 2.2, .75)
    c.ell(-6.2, 121.5, 4.8, 4.6, CRL, 1.8, .75); c.ell(6.2, 121.5, 4.8, 4.6, CRL, 1.8, .75)
    # subtle V-neck dark crimson border + bronze inner piping
    c.line([(-7.4, 135.0), (0, 126.4), (7.4, 135.0)], 1.2, CRD, .15, .95)
    c.line([(-7.0, 135.2), (0, 126.9), (7.0, 135.2)], .45, BR, .05, .85)
    # diagonal wrap folds across chest and waist
    for z0, z1 in ((124, 114), (118, 108), (111, 103), (105, 101), (101, 98)):
        c.line([(-18, z0), (0, (z0 + z1)/2 - .6), (18, z1)], .9, CRD, .35, .8, True)
        c.line([(-18, z0 + 1.0), (0, (z0 + z1)/2 + .4), (18, z1 + 1.0)], .6, CRL, .3, .65, True)
    # cream diagonal sash painted under the 3D strip for zero seam gap
    c.line([(-20, 104), (0, 117), (18, 130.5)], 4.8, LINE, .1, .8)
    c.line([(-20, 104), (0, 117), (18, 130.5)], 4.3, CRM, .05, 1)
    c.line([(-20, 105.0), (0, 118.0), (18, 131.5)], 1.2, CRML, .3, .8)
    c.line([(-20, 102.8), (0, 115.8), (18, 129.3)], 1.0, CRMD, .3, .7)
    # soft shadow under waist
    c.rect(-21, 99.5, 21, 95.0, CRD, 1.2, .85)
    c.put()

    # ---- tback (mirrored: 0 = spine, 20 = side)
    c = C("tback", (0, Z1, 20, Z0), CR)
    c.rect(-1, 140, 21, 135.2, SKIN)
    c.fill([(-1, 135.6), (8.2, 135.4), (8.2, 140), (-1, 140)], SKIN)
    c.line([(-1, 135.0), (8.4, 135.2)], .8, CRD, .15, .9)
    c.line([(-1, 135.4), (8.2, 135.6)], .4, BR, .05, .85)
    c.rect(14.5, 135, 21, 95, CRD, 2.2, .75)
    c.ell(7.5, 124, 5.0, 5.5, CRL, 2.0, .65)
    for z in (119, 113, 106, 101):
        c.line([(-1, z), (10, z + .5), (21, z - .4)], .8, CRD, .35, .75, True)
        c.line([(-1, z + 1.0), (10, z + 1.5), (21, z + .6)], .55, CRL, .3, .6, True)
    c.rect(-1, 99.5, 21, 95.0, CRD, 1.2, .85)
    c.put()

    # ---- 3D diagonal sash strip
    c = C("sash", (0, 0, 100, 10), CRM)
    c.rect(-1, -1, 101, 1.2, LINE); c.rect(-1, 8.8, 101, 11, LINE)
    c.rect(-1, 1.5, 101, 3.8, CRML, .6, .9); c.rect(-1, 6.2, 101, 8.6, CRMD, .6, .85)
    for y in (3.2, 5.4, 7.2): c.line([(-1, y), (50, y + .3), (101, y - .2)], .35, CRMD, .2, .55, True)
    c.put()

    # ---- glowing orange-gold sunburst chest brooch
    c = C("brooch", (-3, -3, 3, 3), BR)
    c.ell(0, 0, 2.8, 2.8, LINE); c.ell(0, 0, 2.45, 2.45, BR)
    for i in range(8):
        a = i*math.pi/4
        c.line([(0, 0), (2.4*math.cos(a), 2.4*math.sin(a))], .45, BRS, .05)
    c.ell(0, 0, 1.45, 1.45, LINE); c.ell(0, 0, 1.25, 1.25, GLWO); c.ell(0, 0, .95, .95, GLW, .15); c.ell(-.2, -.2, .45, .45, GLWY, .1)
    glow(c, circ(0, 0, 1.25), 255)
    c.put()

    # ---- left-shoulder layered charcoal iron pauldron with bronze edges & Greek-key band
    c = C("pplate", (-14, -6, 14, 9.2), IRON)
    c.rect(-15, -7, 15, -2.2, IRD, 1.2, .6); c.ell(0, 1.5, 8.8, 4.2, IRL, 2.0, .9); c.ell(-1.5, .4, 4.5, 2.2, IRS, 1.2, .75)
    c.rect(-15, -7, -10.8, 10, IRD, 1.5, .75); c.rect(10.8, -7, 15, 10, IRD, 1.5, .75)
    scratch(c, 14, 2.0, 11)
    # bronze upper collar & bold lower rim
    c.bronze([(-15, -4.6), (15, -4.6)], 1.3)
    c.bronze([(-15, 7.6), (15, 7.6)], 1.8)
    c.bronze([(-13.2, -5), (-13.2, 8.8)], .85); c.bronze([(13.2, -5), (13.2, 8.8)], .85)
    # embossed Greek-key / arena fret pattern along lower band
    c.rect(-12.5, 4.2, 12.5, 6.4, IRD, .1, .9)
    for x in np.arange(-11.4, 11.2, 2.6):
        c.line([(x, 6.0), (x, 4.6), (x + 1.8, 4.6), (x + 1.8, 5.7), (x + .8, 5.7), (x + .8, 5.1)], .26, BR)
    # subtle glowing ember crack across the iron dome
    crack = [(-6.5, .5), (-3.2, 1.8), (0.4, 1.2), (4.0, 2.4), (6.8, 1.6)]
    c.line(crack, .55, LINE, .1); c.line(crack, .28, GLWO, .05); c.line(crack, .12, GLWY, .02)
    glow(c, crack, 220, .35)
    [rivet(c, x, -2.5, .36) for x in (-8, -3, 3, 8)]
    c.put()

    c = C("lamel", (-14, 7.2, 14, 15.0), IRON)
    c.rect(-15, 7, 15, 10.2, IRD, .9, .85); c.ell(0, 11.8, 8.5, 1.4, IRS, .8, .8)
    c.bronze([(-15, 13.8), (15, 13.8)], 1.6); c.bronze([(-13.2, 7), (-13.2, 14.8)], .8); c.bronze([(13.2, 7), (13.2, 14.8)], .8)
    [rivet(c, x, 11.6, .34) for x in (-9, 0, 9)]
    c.put()

    # ---- upper arm: bare skin (matching skin.txt)
    c = C("arm", (-13, A0, 13, A1), SKIN)
    c.rect(-14, -12, -8.5, 32, SKS, 1.8, .85); c.rect(8.5, -12, 14, 32, SKS, 1.8, .85)
    c.rect(-3.2, 4, 1.8, 26, SKL, 1.8, .7)
    c.put()

    # ---- asymmetric crimson wrap skirt (front & back) with gold/bronze border trim
    for isl, seed in (("skirtf", 3), ("skirtb", 7)):
        c = C(isl, (0, 0, 36, 32), CR)
        r = random.Random(seed)
        c.rect(-1, -1, 37, 5.0, CRD, 1.8, .85)
        for x in np.arange(3, 35, 4.8):
            q = r.uniform(-1, 1)*1.4
            c.fill([(x - .6, 0), (x + .6, 0), (x + q + 1.4, 33), (x + q - 1.2, 33)], CRD, .6, .75)
            c.fill([(x + 1.6, 3), (x + 2.4, 3), (x + q + 2.8, 33), (x + q + 1.6, 33)], CRL, .5, .85)
        # bronze/gold trim border on bottom and sides
        c.bronze([(-1, 30.2), (37, 30.2)], 1.7)
        c.bronze([(1.2, -1), (1.2, 32)], 1.2)
        c.bronze([(34.8, -1), (34.8, 32)], 1.2)
        c.put()
    c = C("under", (0, 0, 10, 10), CRD); c.rect(-1, 7, 11, 11, BR); c.put()

    # ---- leather belt + bronze hip rings
    c = C("belt", (0, 0, 100, 4.6), LE); c.k = abs(c.ky)
    c.rect(-1, -1, 101, .45, LINE); c.rect(-1, 4.15, 101, 5, LINE)
    c.rect(-1, .6, 101, 1.8, LEL, .3, .95); c.rect(-1, 3.2, 101, 4.2, LED, .4, .9)
    for x in range(8, 98, 12):
        c.rect(x - 1.6, -1, x + 1.6, 5.5, LINE); c.rect(x - 1.2, -1, x + 1.2, 5.5, LED); c.rect(x - .5, .4, x + .5, 4.0, LEL)
    for x in range(14, 96, 12): rivet(c, x, 2.3, .55)
    c.put()

    c = C("ring", (-2.2, -2.2, 2.2, 2.2), BR)
    c.ell(0, 0, 2.1, 2.1, LINE); c.ell(0, 0, 1.85, 1.85, BR); c.ell(-.2, -.3, 1.5, 1.4, BRL, .3)
    c.ell(0, 0, 1.05, 1.05, LINE); c.ell(0, 0, .85, .85, CRD)
    c.put()

    # ---- pelvis & dark charcoal-brown trousers
    C("pelvis", (0, 103, 20, 80), PTD).put()
    c = C("leg", (-20, 92, 20, 46), PT)
    c.rect(-21, 93, -11.5, 45, PTD, 2.4, .85); c.rect(12.5, 93, 21, 45, PTD, 2.4, .85)
    c.rect(-21, 94, 21, 72, PTD, 2.0, .7); c.ell(-1, 61, 5.5, 7, PTL, 2.2, .85)
    for x, y, d in ((-6, 64, 1), (5, 60, -1), (-4, 56, 1), (6, 53, -1), (-7, 50, 1)):
        c.line([(x - 4, y + d), (x, y), (x + 4, y + d*.6)], .8, PTD, .3, .8, True)
        c.line([(x - 4, y + d - .9), (x, y - .9), (x + 4, y + d*.6 - .9)], .45, PTL, .25, .6, True)
    c.line([(9.5, 94), (9.5, 45)], .35, PTD); c.put()

    # ---- clay/bronze potion bottles with glowing orange corks/stoppers
    c = C("bottle", (-10, 0, 10, 12.2), POT)
    c.rect(-11, 2.6, -6.5, 13, POTD, 1.5, .85); c.rect(6.5, 2.6, 11, 13, POTD, 1.5, .85)
    c.ell(-1.0, 7.6, 4.5, 2.6, POTL, 1.4, .9); c.ell(-2.2, 6.6, 2.0, 1.2, POTS, .8, .85)
    c.rect(-11, 10.6, 11, 13, POTD, .6, .85)
    # flared lip & neck
    c.rect(-11, 1.8, 11, 2.8, LINE); c.rect(-11, 2.0, 11, 2.6, POTL)
    # glowing orange stopper/cork at top (y = 0..1.9)
    c.rect(-11, -1, 11, 1.9, GLWO); c.rect(-6, -1, 5, 1.7, GLW, .6); c.rect(-3, -1, 2, 1.2, GLWY, .4)
    glow(c, [(-11, -1), (11, -1), (11, 1.9), (-11, 1.9)], 240)
    # dark leather harness band around bottle belly
    c.rect(-11, 6.4, 11, 8.2, LINE); c.rect(-11, 6.6, 11, 8.0, LE); c.rect(-11, 6.7, 11, 7.2, LES, .15, .8)
    c.put()

    # ---- forearm bandage wraps & leather wrist strap
    c = C("fore", (-11, F0, 11, F1), CRM)
    c.rect(-12, F0, -7, F1 + 1, CRMD, 1.6, .85); c.rect(7, F0, 12, F1 + 1, CRMD, 1.6, .85)
    c.rect(-12, F0 - 1, 12, F0 + 2.8, SKIN)        # bare skin at top seam matching armor arm!
    c.line([(-12, F0 + 2.8), (12, F0 + 2.8)], .45, LINE)
    # crisp overlapping bandage wrap strips
    for y in np.arange(28.5, 48.0, 2.6):
        c.line([(-12, y), (0, y + .6), (12, y - .4)], .45, LINE, .05, .85)
        c.line([(-12, y + .5), (0, y + 1.1), (12, y + .1)], .7, CRMD, .25, .65)
        c.line([(-12, y - .8), (0, y - .2), (12, y - 1.2)], .6, CRML, .2, .75)
    c.put()

    c = C("wrist", (-11, 0, 11, 4), LE)
    c.rect(-12, -1, 12, .5, LINE); c.rect(-12, 3.5, 12, 5, LINE)
    c.rect(-12, .6, 12, 1.7, LEL, .25, .9); c.rect(-12, 2.6, 12, 3.5, LED, .25, .9)
    buckle(c, 0, 2.0, 1.6, 1.2, .45)
    c.ell(0, 2.0, .65, .65, GLW, .1); glow(c, circ(0, 2.0, .65), 220)
    c.put()

    # ---- closed fist: cream bandage wrap across palm/knuckles, bare skin fingers
    c = C("fist", (0, -4.2, 360, 4.2), SKIN); c.k = abs(c.ky)
    c.rect(10, -5, 110, 5, SKL, .8, .7); c.rect(255, -5, 361, 5, SKS, .8, .8)
    # bandage strip over back of hand (u ~ 20..120)
    c.rect(15, -4.5, 118, 4.5, CRM); c.rect(15, -4.5, 118, 4.5, CRML, .5, .5)
    for y in (-1.85, .15, 2.15): c.rect(115, y - .14, 275, y + .14, SKD, .05, .85)
    for y in (-2.0, .2, 2.2): c.line([(15, y), (118, y + .3)], .28, CRMD, .05, .8)
    c.line([(118, -4.5), (118, 4.5)], .35, LINE); c.put()

    c = C("palm", (0, 0, 20, 8), CRM)
    c.rect(-1, -1, 21, 1.2, CRMD, .5, .8); c.ell(14, 4.5, 4.5, 2.2, CRML, .8, .8)
    for y in (2.5, 5.2): c.line([(-1, y), (21, y + .5)], .35, CRMD, .08, .8)
    c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.ell(2, 5, 1.6, 2.6, SKL, .6, .8); c.line([(-1, 3.4), (7, 3.4)], .25, SKS); c.put()

    # ---- brown leather boot with crisscrossed cream bandage wraps up the shin
    c = C("boot", (0, BZ0, 17, BZ1), LE)
    c.rect(12, 58, 18, 10, LED, 2.0, .8); c.rect(2, 56, 7.5, 14, LEL, 1.5, .85)
    c.rect(-1, 58, 18, 47.0, LED, 1.0, .85)        # shadow under folded cuff
    # crisscrossed cream linen wraps (z = 16..46)
    for z in (20, 27.5, 35, 42.5):
        c.line([(-1, z - 2.5), (18, z + 3.5)], 3.0, LINE, .08, .85)
        c.line([(-1, z - 2.5), (18, z + 3.5)], 2.4, CRM, .05, 1)
        c.line([(-1, z - 2.0), (18, z + 4.0)], .7, CRML, .15, .85)
        c.line([(-1, z + 3.5), (18, z - 2.5)], 3.0, LINE, .08, .85)
        c.line([(-1, z + 3.5), (18, z - 2.5)], 2.4, CRM, .05, 1)
        c.line([(-1, z + 4.0), (18, z - 2.0)], .7, CRML, .15, .85)
    # ankle dark leather/iron strap
    c.rect(-1, 16.5, 18, 13.2, LINE); c.rect(-1, 16.2, 18, 13.5, IRON); c.rect(-1, 15.6, 18, 14.8, IRL, .15, .8)
    c.put()

    c = C("cuff", (0, 0, 18, 10), LE)
    c.rect(-1, -1, 19, 2.2, LEL, .8, .9); c.rect(-1, 6.8, 19, 11, LED, 1.0, .85)
    c.rect(12, -1, 19, 11, LED, 1.8, .75); c.line([(-1, 1.0), (19, 1.0)], .45, LES, .15, .8)
    c.line([(-1, 9.2), (19, 9.2)], .4, LINE); c.put()

    c = C("foot", (0, 0, 26, 9), LE)
    c.rect(-1, -1, 27, 2.6, LEL, 1.1, .9); c.rect(-1, 4.8, 27, 7.2, LED, 1.0, .85)
    c.ell(21.4, 1.9, 3.2, 1.3, LES, .7, .95)
    # dark iron/leather instep strap across top of foot
    c.fill([(9.5, -1), (14.5, -1), (15.5, 7.2), (10.5, 7.2)], LINE)
    c.fill([(10.0, -1), (14.0, -1), (15.0, 7.2), (11.0, 7.2)], IRON)
    c.fill([(10.4, -1), (12.2, -1), (13.0, 5.5), (11.2, 5.5)], IRL, .3, .85)
    c.rect(-1, 7.2, 27, 10, hx("#2d1e17")); c.line([(-1, 7.2), (27, 7.2)], .35, LES)
    c.put()

    # ---- headpiece: golden-bronze Roman comedy theater mask + crimson headband & ribbons
    M = mask_mod; c = C("mask", (-M.W, -M.H2, M.W, M.H2), BR); w, h = c.im.size
    # the gold is shaded from the same relief as the mesh (light from above left), finer than the triangles
    X = (np.arange(w)/S - PAD)/c.w*2*M.W - M.W; Y = M.H2 - (np.arange(h)/S - PAD)/c.h*2*M.H2; Hh = np.zeros((h, w)); edge = np.zeros((h, w))
    for i, y in enumerate(Y):
        v = np.full(w, -y/M.H2); u = X/M.W
        for _ in range(4): hw = np.interp(v, [o[0] for o in M.OUT], [o[1] for o in M.OUT])*M.W; u = np.clip(X/hw, -1.15, 1.15); v = np.array([(M.rise(a, max(-1, min(b, 1))) - y)/M.H2 for a, b in zip(u, v)])
        Hh[i] = [M.relief(a, min(max(b, -1.1), 1.1)) for a, b in zip(u, v)]; edge[i] = np.maximum(abs(u), abs(v))
    rm = np.clip((edge - .87)/.05, 0, 1); Hh = Hh*1.25 + .4*rm; gy, gx = np.gradient(Hh, (Y[0] - Y[1]), (X[1] - X[0])); N = np.stack([-gx - X[None]*-.05, gy + Y[:, None]*.05, np.ones_like(gx)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); L = nrm((-.42, .62, .66)); sh = N @ L
    ramp = [(-.2, "#4f2f14"), (.25, "#7d5224"), (.5, "#b07a34"), (.68, "#d29c4c"), (.84, "#efc274"), (.96, "#fff0b8")]; im = np.stack([np.interp(sh, [r[0] for r in ramp], [hx(r[1])[k] for r in ramp]) for k in range(3)], 2)
    c.im = Image.fromarray(im.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)); HOLE = hx("#2a1310")
    P = lambda u, v: (lambda q: (q[0], -q[1]))(M.plane(u, v))
    for s in (-1, 1):
        eye = [P(s*a, v) for a, v in ((.2, -.13), (.27, -.225), (.42, -.285), (.58, -.25), (.71, -.14), (.58, -.175), (.44, -.195), (.3, -.165))]; c.line(eye + eye[:1], .5, hx("#6b431c"), .12, .9); c.fill(eye, HOLE); c.line(eye[4:] + eye[:1], .2, hx("#fff0b8"), .04, .95)
        c.line([P(s*.12, -.33), P(s*.3, -.46), P(s*.55, -.49), P(s*.8, -.36)], .3, hx("#6b431c"), .1, .85, True); c.line([P(s*.12, -.36), P(s*.3, -.49), P(s*.55, -.52), P(s*.8, -.39)], .2, hx("#fff0b8"), .06, .8, True)
        c.line([P(s*.2, .16), P(s*.42, .28), P(s*.68, .33)], .22, hx("#7d5224"), .12, .8, True)         # smile lines
        c.line([P(0, -.5), P(s*.18, -.68), P(s*.5, -.74), P(s*.72, -.62)], .2, hx("#7d5224"), .06, .75, True)     # scrolls on the brow
        c.ell(*P(s*.1, .185), .3, .2, hx("#6b431c"), .12, .8)
    up = [(-.72, .33), (-.45, .42), (0, .455), (.45, .42), (.72, .33)]; lo = [(.62, .52), (.36, .655), (0, .70), (-.36, .655), (-.62, .52)]; mouth = [P(*q) for q in up + lo]
    c.line(mouth + mouth[:1], .75, hx("#efc274"), .12, .9); c.line([P(*q) for q in up], .22, hx("#6b431c"), .05, .9, True); c.fill(mouth, HOLE); c.fill([P(*q) for q in ((-.4, .6), (0, .56), (.4, .6), (0, .685))], hx("#5c2618"), .3, .9); c.line([P(*q) for q in lo], .2, hx("#fff0b8"), .05, .95, True)
    for r_, w_, col in ((.985, .5, "#8a5a28"), (.955, .5, "#efc274"), (.89, .16, "#5f3a18")):
        E = [P(-r_, v) for v in np.linspace(-r_, r_, 16)] + [P(u, r_) for u in np.linspace(-r_, r_, 9)] + [P(r_, v) for v in np.linspace(r_, -r_, 16)] + [P(u, -r_) for u in np.linspace(r_, -r_, 9)]; c.line(E, w_, hx(col), .06, .9)
    c.put()

    c = C("mback", (-6.2, -8.6, 6.2, 8.6), hx("#8a6233")); c.ell(0, 1.5, 5.6, 7, hx("#5b3b1e"), 1.6, .9); c.ell(0, 2, 3, 4.4, hx("#3f2814"), 1.4, .7)
    for x in (-4.6, -2.4, 0, 2.4, 4.6): c.line([(x, -9), (x*.55, 0), (x*.4, 9)], .22, hx("#a87b45"), .15, .55, True)
    c.put()
    c = C("band", (0, 0, 40, 4), CR); c.k = c.ky
    c.rect(-1, -1, 41, .3, CRD); c.rect(-1, 3.7, 41, 5, CRD); c.rect(-1, .45, 41, 1.5, CRL, .3, .9); c.rect(-1, 2.6, 41, 3.6, CRD, .35, .85)
    for x in range(-2, 40, 5): c.line([(x, 1.0), (x + 3, 1.9), (x + 7, 2.3)], .16, CRD, .06, .8, True); c.line([(x + 1, 2.9), (x + 4, 2.2), (x + 8, 1.3)], .14, CRS, .08, .6, True)
    c.put()
    c = C("ribbon", (0, 0, 4, 14), CR)
    c.rect(-1, -1, .5, 15, CRD, .2, .9); c.rect(3.5, -1, 5, 15, CRD, .2, .9); c.rect(1.0, -1, 2.5, 15, CRL, .4, .8); c.line([(2.8, -1), (2.2, 7), (2.9, 15)], .25, CRD, .1, .8, True)
    c.put()
    C("dark", (0, 0, 1, 1), hx("#241b19")).put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g3.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "medic_g3_glow.png"))
    print("PAINTED")

if __name__ == "__main__": main()
