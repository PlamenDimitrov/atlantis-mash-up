"""Paints mage_g3.png and mage_g3_glow.png for the Ember Set (Grade 3, Cinder Forum)."""
import math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))

SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light"))
SKD = hx("#b06f4e")

# Ember Set Palette (Charcoal iron, dark bronze/gold, deep crimson cloth, lava orange glow)
IR, IRD, IRL, IRS = hx("#322e2f"), hx("#191718"), hx("#564f51"), hx("#82797c")  # charcoal black iron
BR, BRD, BRL, BRS = hx("#9f7545"), hx("#583b1e"), hx("#d4a86e"), hx("#f7d89e")  # dark golden bronze
CR, CRD, CRL, CRS = hx("#7d2125"), hx("#491014"), hx("#a83338"), hx("#c94c4c")  # deep crimson cloth
CH, CHD, CHL = hx("#282425"), hx("#161314"), hx("#463f41")                      # charred cloth & dark leggings
LAVA_D, LAVA_M, LAVA_L, LAVA_W = hx("#d9380a"), hx("#ff6a14"), hx("#ffc038"), hx("#fff2ad")
LINE = hx("#141010")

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
    def bronze(c, P, w, curve=False):
        c.line(P, w + .35, LINE, 0, .9, curve); c.line(P, w, BR, 0, 1, curve)
        up = .15*w*np.sign(c.ky); Q = [(p[0] - .05*w, p[1] - abs(up)*(1 if c.ky > 0 else -1)) for p in P]
        c.line(Q, w*.38, BRL, 0, .95, curve)
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))

GEMS = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(IR, np.uint8)
circ = lambda x, y, r, ry=None, n=36: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
SG = lambda c: 1 if c.ky > 0 else -1

def glow_poly(c, P, v=255): GEMS.append((c, P, v, 0))
def lava(c, P, w, curve=False):
    c.line(P, w*2.4, LAVA_D, w*.35, .85, curve)
    c.line(P, w*1.2, LAVA_M, w*.15, 1.0, curve)
    c.line(P, w*.55, LAVA_L, 0, 1.0, curve)
    c.line(P, w*.25, LAVA_W, 0, .9, curve)
    GEMS.append((c, P, 255, w*1.3))

def iron_shine(c, x, y, rx, ry):
    c.ell(x, y, rx, ry, IRL, min(rx, ry)*.35, .9)
    c.ell(x - rx*.15, y - SG(c)*ry*.3, rx*.55, ry*.38, IRS, min(rx, ry)*.25, .75)

def folds_cr(c, xs, y0, y1, w, seed):
    r = random.Random(seed); D = y1 - y0
    for x in xs:
        q = r.uniform(-1, 1)*w*.35
        c.fill([(x - w*.15, y0), (x + w*.15, y0), (x + q + w*.36, y1), (x + q - w*.32, y1)], CRD, w*.12, .75)
        c.fill([(x + w*.40, y0 + D*.1), (x + w*.52, y0 + D*.1), (x + q + w*.66, y1), (x + q + w*.40, y1)], CRL, w*.1, .85)

def char_hem(c, y0, y1, seed, n=18):
    r = random.Random(seed); b = c.b
    c.rect(b[0]-1, y0, b[2]+1, y1+1, CH, abs(y1 - y0)*.28, .92)
    c.rect(b[0]-1, lerp(y0, y1, .5), b[2]+1, y1+1, CHD, abs(y1 - y0)*.18, .9)
    for i in range(n):
        x = r.uniform(b[0], b[2]); y = r.uniform(y0 - 4, y1 - 2)
        c.ell(x, y, r.uniform(1.0, 2.8), r.uniform(1.5, 4.5), CHD, .6, .7)

def ember_stone(c, x, y, r, ry=None):
    ry = ry or r; s = SG(c)
    c.ell(x, y, r*1.2, ry*1.2, LINE)
    c.ell(x, y, r, ry, LAVA_D)
    c.ell(x, y + s*ry*.1, r*.8, ry*.78, LAVA_M, r*.12)
    c.ell(x, y + s*ry*.15, r*.5, ry*.48, LAVA_L, r*.15)
    c.ell(x - r*.25, y - s*ry*.3, r*.24, ry*.2, LAVA_W, r*.05, .95)
    glow_poly(c, circ(x, y, r, ry), 255)

def main():
    # ---- Front Torso (x = -20..20, y = 142..99): bare skin neck/shoulders/midriff + draped crimson wrap over bust + diagonal right-shoulder strap
    c = C("tfront", (-20, Z1, 20, Z0), SKIN)
    # Soft skin shading
    for s in (-1, 1): c.rect(s*21, 143, s*14, 98, SKS, 2.2, .7)
    c.ell(0, 134, 6.5, 2.8, SKL, 1.4, .65)
    c.ell(0, 105, 5.0, 2.8, SKL, 1.2, .6)
    c.ell(0, 102, 1.2, 1.0, SKS, .5, .6) # navel hint
    # Wrapped crimson priestess top across bust (z = 110..129)
    c.rect(-21, 128.5, 21, 110.2, CR)
    c.rect(-21, 112.5, 21, 109.5, CRD, .8, .85) # shadow under bust
    c.rect(-21, 128.8, 21, 126.5, CRD, .6, .5)
    for s in (-1, 1): c.rect(s*21, 129, s*14, 110, CRD, 2.0, .65)
    # Draped criss-cross cloth folds across chest
    for y0, y1 in ((127, 117), (124, 114), (120, 111.5)):
        c.line([(-19, y0), (0, lerp(y0, y1, .45)), (19, y1)], 1.0, CRD, .35, .75, True)
        c.line([(-19, y0 + 1.1), (0, lerp(y0, y1, .45) + 1.2), (19, y1 + 1.1)], 1.2, CRL, .4, .8, True)
    c.ell(-6.0, 122.0, 4.2, 3.0, CRL, 1.2, .75); c.ell(6.0, 122.0, 4.2, 3.0, CRL, 1.2, .75)
    c.line([(-21, 128.6), (0, 125.5), (21, 129.0)], .4, LINE, 0, .9, True)
    c.line([(-21, 110.4), (0, 110.8), (21, 110.4)], .4, LINE, 0, .9, True)
    # Thin crimson wrap band across lower midriff (just above belt)
    c.line([(-21, 108.5), (0, 107.2), (21, 109.2)], 1.6, CR, .1, 1, True)
    c.line([(-21, 109.3), (0, 108.0), (21, 110.0)], .3, LINE, 0, .8, True)
    c.line([(-21, 107.7), (0, 106.4), (21, 108.4)], .3, LINE, 0, .8, True)
    c.put()

    # ---- Back Torso (x = 90..270 -> left +X is 90, spine is 180, right -X is 270)
    c = C("tback", (90, Z1, 270, Z0), SKIN)
    c.rect(88, 143, 118, 98, SKS, 6, .6); c.rect(242, 143, 272, 98, SKS, 6, .6)
    c.ell(180, 130, 26, 5, SKL, 3, .6)
    c.line([(180, 134), (180, 102)], 2.2, SKS, 1.5, .5) # spine shadow
    # Crimson wrap band across back (z = 110..128)
    c.rect(88, 128.0, 272, 110.2, CR)
    c.rect(88, 113.0, 272, 110.0, CRD, 1.2, .75)
    for y in (124, 119, 114):
        c.line([(88, y), (180, y - 1.2), (272, y + .6)], 1.0, CRD, .4, .7, True)
        c.line([(88, y + 1.2), (180, y), (272, y + 1.8)], 1.0, CRL, .4, .75, True)
    c.line([(88, 128.0), (272, 128.0)], .5, LINE); c.line([(88, 110.2), (272, 110.2)], .5, LINE)
    c.put()

    # ---- Cloth strap over the right shoulder (own mesh): x along it, y across
    c = C("sash", (0, 0, 44, 5), CR)
    c.rect(-1, 3.4, 45, 6, CRD, .6, .75); c.rect(-1, .5, 45, 1.7, CRL, .4, .85)
    c.line([(-1, 2.5), (12, 2.1), (24, 2.7), (45, 2.2)], .4, CRD, .15, .8, True); c.line([(-1, 3.1), (14, 2.8), (28, 3.3), (45, 2.8)], .35, CRL, .15, .7, True)
    c.line([(-1, .12), (45, .12)], .35, LINE); c.line([(-1, 4.88), (45, 4.88)], .35, LINE)
    c.rect(-1, -1, 1.5, 6, CRD, .8, .7); c.rect(42.5, -1, 45, 6, CRD, .8, .7)
    c.put()

    # ---- Left Flame Pauldron (charcoal black iron, bronze flame edges, glowing orange lava cracks)
    c = C("pplate", (-14, -6, 14, 9.2), IR)
    c.rect(-15, -7, 15, -2.5, IRD, 1.0, .6)
    iron_shine(c, 0, .4, 10.0, 3.8); iron_shine(c, -8.5, 1.8, 3.2, 2.5); iron_shine(c, 8.5, 1.8, 3.2, 2.5)
    c.rect(-15, 5.5, 15, 8.8, IRD, 1.0, .7)
    # Sculpted flame ridges & glowing lava cracks
    lava(c, [(-9.5, 3.8), (-4.0, 1.2), (0, 2.5), (4.5, .8), (9.5, 3.6)], .55, True)
    lava(c, [(-2.5, -2.0), (0, 2.5), (2.2, 6.2)], .42, True)
    lava(c, [(-6.5, -1.5), (-4.0, 1.2)], .35, True); lava(c, [(6.8, -1.4), (4.5, .8)], .35, True)
    # Bronze rim & flame border
    c.bronze([(-15, -4.6), (-5, -5.2), (0, -4.2), (5, -5.2), (15, -4.6)], 1.2, True)
    c.bronze([(-15, 7.8), (-7, 7.2), (0, 8.4), (7, 7.2), (15, 7.8)], 1.6, True)
    c.bronze([(-13.2, -4.5), (-13.2, 8.0)], 1.0); c.bronze([(13.2, -4.5), (13.2, 8.0)], 1.0)
    c.put()

    c = C("lamel", (-14, 0, 14, 5.8), IR)
    c.rect(-15, -1, 15, 1.8, IRD, .6, .9); iron_shine(c, 0, 2.8, 9.5, 1.1)
    lava(c, [(-8.5, 2.8), (-3.0, 2.2), (0, 3.0), (3.0, 2.2), (8.5, 2.8)], .38, True)
    c.bronze([(-15, 4.9), (0, 5.2), (15, 4.9)], 1.2, True)
    c.bronze([(-13.2, -1), (-13.2, 5.6)], .9); c.bronze([(13.2, -1), (13.2, 5.6)], .9)
    c.put()

    c = C("bronze", (0, 0, 10, 4), BR); c.rect(-1, .8, 11, 2.0, BRS, .3, .8); c.rect(-1, 3.0, 11, 5, BRD, .4, .8); c.put()

    # ---- Upper Arms: Left (+X) bare skin; Right (-X) bare skin with crimson bicep wrap band
    for isl, has_band in (("arm_l", False), ("arm_r", True)):
        c = C(isl, (-13, -5, 13, 30), SKIN)
        c.rect(-14, -6, -8.5, 31, SKS, 1.8, .85); c.rect(8.5, -6, 14, 31, SKS, 1.8, .85)
        c.rect(-3, 5, 2.0, 28, SKL, 1.6, .65)
        if has_band:
            c.rect(-14, 9.2, 14, 14.2, CR)
            c.rect(-14, 9.2, -8, 14.2, CRD, 1.4, .7); c.rect(8, 9.2, 14, 14.2, CRD, 1.4, .7)
            c.line([(-14, 11.7), (14, 11.7)], .45, CRD, .1, .85)
            c.line([(-14, 9.2), (14, 9.2)], .35, LINE); c.line([(-14, 14.2), (14, 14.2)], .35, LINE)
        c.put()

    # ---- Tattered Crimson-to-Charcoal Cape with glowing ember hem
    c = C("capeout", (0, 0, 32, 94), CR)
    folds_cr(c, (4, 11, 19, 26), 0, 94, 7.5, 11)
    c.rect(-1, -2, 33, 12, CRD, 4, .8)
    char_hem(c, 56, 95, 12, 22)
    lava(c, [(1, 80), (9, 76), (17, 81), (25, 77), (31, 82)], .65, True)
    c.put()

    c = C("capein", (0, 0, 16, 40), CRD)
    c.rect(-1, 22, 17, 41, CHD, 6, .9)
    c.put()

    # ---- Skirt (deep crimson with charred charcoal hem & bright orange lava glow line!)
    c = C("skirt", (0, 0, 46, 78), CR)
    folds_cr(c, range(5, 46, 8), 0, 78, 8, 21)
    c.rect(-1, -1, 47, 16, CRD, 5, .8)
    char_hem(c, 55, 79, 22, 26)
    # Glowing molten lava line running along the charred skirt hem!
    lava(c, [(0.8, 63), (8, 67), (16, 61), (25, 66), (34, 61), (45.5, 64)], .95, True)
    c.line([(0.6, 0), (0.6, 78)], .8, CHD); c.line([(1.2, 0), (1.2, 62)], .4, BR, .05, .85)
    c.put()

    c = C("under", (0, 0, 10, 10), hx("#331416"))
    c.rect(-1, 6, 11, 11, CHD, 2.0, .85); c.put()

    # ---- Front Loincloth Panel
    c = C("panel", (-8, 0, 8, 60), CR)
    folds_cr(c, (-4.5, 0, 4.5), 0, 60, 4.5, 31)
    c.rect(-9, -1, 9, 8, CRD, 2.4, .8)
    char_hem(c, 40, 61, 32, 10)
    c.bronze([(-7.6, -1), (-7.6, 50)], .7); c.bronze([(7.6, -1), (7.6, 50)], .7)
    c.put()

    # ---- Hip Tassets (layered charcoal black iron plates with golden bronze borders)
    c = C("tasset", (0, 0, 30, 26), IR)
    iron_shine(c, 15, 11, 11, 6.5)
    c.rect(-1, -1, 31, 4, IRD, 1.5, .8); c.rect(-1, 20, 31, 27, IRD, 1.5, .8)
    # Horizontal plate division line + lava seam
    c.line([(-1, 12.5), (15, 14.5), (31, 12.5)], .6, LINE, 0, .9, True)
    c.bronze([(-1, 11.8), (15, 13.8), (31, 11.8)], 1.0, True)
    c.bronze([(-1, 23.5), (15, 25.0), (31, 23.5)], 1.4, True)
    c.bronze([(1.0, 0), (1.0, 25)], 1.0); c.bronze([(29.0, 0), (29.0, 25)], 1.0)
    lava(c, [(6, 6.5), (15, 8.2), (24, 6.5)], .42, True)
    c.put()

    # ---- Belt & Hexagonal Iron-Bronze Buckle
    c = C("belt", (0, 0, 52, 7), IR)
    c.k = abs(c.ky)
    c.rect(-1, .8, 53, 2.6, IRL, .5, .85); c.rect(-1, 5.0, 53, 8, IRD, .5, .9)
    c.bronze([(-1, .5), (53, .5)], .8); c.bronze([(-1, 6.5), (53, 6.5)], .8)
    for x in range(4, 52, 6): c.line([(x, .8), (x, 6.2)], .4, LINE); c.line([(x + .4, 1.2), (x + .4, 5.8)], .25, BR)
    c.put()

    c = C("buck", (-5.5, -5.5, 5.5, 5.5), BR)
    H_out = [(5.2*math.sin(2*math.pi*i/6), -5.2*math.cos(2*math.pi*i/6)) for i in range(6)]
    H_in = [(3.8*math.sin(2*math.pi*i/6), -3.8*math.cos(2*math.pi*i/6)) for i in range(6)]
    c.fill(H_out, BR); c.line(H_out + H_out[:1], .5, BRS); c.fill(H_in, LINE); c.fill([(x*.9, y*.9) for x, y in H_in], IR)
    iron_shine(c, -0.8, -1.0, 2.2, 2.0)
    # Subtle ember crack inside buckle
    lava(c, [(0, -2.5), (-0.4, 0), (0.3, 2.4)], .35)
    c.put()

    c = C("pelvis", (0, 103, 20, 80), CHD); c.put()

    # ---- Legs: Dark charcoal thigh-high leggings with bare skin above the top slit (z > 76 on front)
    c = C("leg", (-20, 92, 20, 46), CH)
    c.rect(-21, 93, -11.5, 45, CHD, 2.4, .85); c.rect(12, 93, 21, 45, CHD, 2.4, .85)
    c.rect(-3.5, 78, 2.0, 50, CHL, 1.8, .75)
    # Bare upper thigh skin above the dark stocking top (z = 78..93)
    c.rect(-21, 93, 21, 77.5, SKIN)
    c.rect(-21, 93, -11.5, 77.5, SKS, 2.0, .8); c.rect(11.5, 93, 21, 77.5, SKS, 2.0, .8)
    c.line([(-21, 77.5), (0, 79.5), (21, 77.5)], .6, LINE, 0, .95, True)
    c.put()

    # ---- Gloves: Left (fore_l, vambrace, fist_l, palm_l, finger_l) = Black iron & lava cracks
    c = C("fore_l", (-11, F0, 11, F1), CH)
    c.rect(-12, F0 - 1, -7, F1 + 1, CHD, 1.4, .8); c.rect(7, F0 - 1, 12, F1 + 1, CHD, 1.4, .8)
    for y in (29, 36, 42): c.line([(-12, y), (12, y)], .8, IRD); c.line([(-12, y - .4), (12, y - .4)], .3, BR)
    c.put()

    c = C("vambrace", (-5, 21.5, 5, 46.0), IR)
    iron_shine(c, -.4, 33, 2.8, 6.5)
    E = [(-4.4, 25.5), (0, 22.0), (4.4, 25.5)]; Q = [(-4.4, 44.0), (0, 45.4), (4.4, 44.0)]
    c.bronze(E + Q[::-1] + [E[0], E[1]], 1.0)
    lava(c, [(0, 24.5), (-0.8, 30.0), (0.6, 35.5), (-0.4, 41.5)], .52, True)
    lava(c, [(-0.8, 30.0), (-2.8, 32.5)], .32); lava(c, [(0.6, 35.5), (2.8, 37.5)], .32)
    c.put()

    c = C("fist_l", (0, -4, 360, 4), IR)
    c.k = abs(c.ky)
    c.rect(10, -5, 110, 5, IRL, .8, .85); c.rect(180, -5, 290, 5, IRD, .8, .85)
    for y in (-1.75, .15, 2.05): c.rect(0, y - .12, 360, y + .12, LINE, .05, .9)
    c.rect(82, -5, 96, 5, BR); c.rect(86, -5, 92, 5, BRL, .1)
    lava(c, [(45, -3), (52, 0), (44, 3)], .35)
    c.put()
    c = C("palm_l", (0, 0, 20, 8), CH); c.rect(-1, -1, 21, 1.5, CHD, .5, .8); c.put()
    c = C("finger_l", (0, 0, 6, 8), IR); c.rect(-1, 5.0, 7, 9, IRL, .6, .8); c.line([(-1, 3.5), (7, 3.5)], .4, BR); c.put()

    # ---- Gloves: Right (fore_r, fist_r, palm_r, finger_r) = Bare skin + criss-cross crimson cloth wraps!
    c = C("fore_r", (-11, F0, 11, F1), SKIN)
    c.rect(-12, F0 - 1, -7, F1 + 1, SKS, 1.5, .85); c.rect(7, F0 - 1, 12, F1 + 1, SKS, 1.5, .85)
    # Criss-cross crimson straps from s=26 to 44
    for y in (27.5, 33.0, 38.5):
        c.line([(-12, y), (12, y + 4.5)], 1.6, LINE); c.line([(-12, y), (12, y + 4.5)], 1.2, CR); c.line([(-12, y - .2), (12, y + 4.3)], .4, CRL)
        c.line([(12, y), (-12, y + 4.5)], 1.6, LINE); c.line([(12, y), (-12, y + 4.5)], 1.2, CR); c.line([(12, y - .2), (-12, y + 4.3)], .4, CRL)
    c.rect(-12, 43.2, 12, 45.2, CR); c.line([(-12, 43.2), (12, 43.2)], .35, LINE)
    c.put()

    c = C("fist_r", (0, -4, 360, 4), SKIN)
    c.k = abs(c.ky)
    c.rect(210, -5, 280, 5, SKS, .6, .85)
    for y in (-1.75, .15, 2.05): c.rect(60, y - .1, 270, y + .1, SKD, .05, .9)
    for y in (-2.9, -.8, 1.1, 3): c.ell(165, y, 26, .45, SKL, .25, .85)
    c.put()
    c = C("palm_r", (0, 0, 20, 8), SKIN); c.rect(-1, -1, 21, 1.5, SKS, .5, .7); c.put()
    c = C("finger_r", (0, 0, 6, 8), SKIN); c.rect(-1, 6.2, 7, 9, SKL, .6, .7); c.put()

    # ---- Boots: Bare calf skin with crimson top cuff + criss-cross crimson gladiator straps + dark ankle collar
    c = C("boot", (0, BZ0, 17, BZ1), SKIN)
    c.rect(12.5, 50, 18, 6, SKS, 1.8, .85); c.rect(1.0, 44, 4.5, 14, SKL, 1.2, .65)
    # Top crimson band below knee (hides leggings seam cleanly!)
    c.rect(-1, 49.5, 18, 43.8, CR); c.rect(12, 49.5, 18, 43.8, CRD, 1.4, .75)
    c.line([(-1, 48.8), (18, 48.8)], .45, LINE); c.line([(-1, 44.0), (18, 44.0)], .45, LINE)
    c.line([(-1, 46.4), (18, 46.4)], .5, CRL, .15, .75)
    # Criss-cross crimson straps down the calf
    for y in (41, 31, 21):
        c.line([(-1, y), (18, y - 9)], 2.2, LINE); c.line([(-1, y), (18, y - 9)], 1.65, CR); c.line([(-1, y + .3), (18, y - 8.7)], .45, CRL)
        c.line([(18, y), (-1, y - 9)], 2.2, LINE); c.line([(18, y), (-1, y - 9)], 1.65, CR); c.line([(18, y + .3), (-1, y - 8.7)], .45, CRL)
    # Dark charcoal ankle cuff at bottom
    c.rect(-1, 13.5, 18, 6, CH); c.line([(-1, 13.5), (18, 13.5)], .45, BR)
    c.put()

    # ---- Golden-Bronze Ankle Flame Wings
    c = C("wing", (0, 0, 10, 12), BR)
    c.rect(-1, -1, 11, 5, BRL, 1.5, .9); c.rect(-1, 8, 11, 13, BRD, 1.5, .85)
    c.line([(2, 11), (4, 5), (2, 1)], .6, BRS); c.line([(6, 11), (8, 6), (6, 2)], .6, BRS)
    c.line([(0, 11), (0, 0), (10, 0), (10, 11)], .6, LINE)
    c.put()

    # ---- Foot: Gladiator Sandal (bare skin foot with dark sole, dark heel counter, black foot straps)
    c = C("foot", (0, 0, 26, 9), SKIN)
    c.rect(-1, 4.5, 27, 7.2, SKS, 1.0, .75)
    # Dark heel counter (back of foot x = 0..7)
    c.rect(-1, -1, 7.5, 7.5, CH); c.line([(7.5, -1), (7.5, 7.5)], .45, LINE)
    # Gladiator sandal straps across top of foot
    for x in (11.5, 16.5, 21.0):
        c.line([(x, -1), (x + 1.2, 7.5)], 1.5, LINE); c.line([(x, -1), (x + 1.2, 7.5)], 1.0, CH); c.line([(x - .2, -1), (x + 1.0, 7.5)], .3, CHL)
    # Central strap along instep
    c.line([(7.0, 0), (21.5, 0)], 1.5, LINE); c.line([(7.0, 0), (21.5, 0)], 1.0, CH)
    # Dark sandal sole
    c.rect(-1, 7.1, 27, 10, CHD); c.line([(-1, 7.1), (27, 7.1)], .4, BR)
    c.put()

    # ---- Circlet Band (charcoal iron + golden bronze edges)
    c = C("band", (0, 0, 180, 7), IR)
    c.k = abs(c.ky)
    c.rect(-1, 1.5, 181, 3.5, IRL, .5, .9); c.rect(-1, -1, 181, 1.2, BR); c.rect(-1, 5.8, 181, 8, BR)
    c.line([(-1, .4), (181, .4)], .35, BRS); c.line([(-1, 6.4), (181, 6.4)], .35, BRS)
    c.put()

    # ---- Split Volcanic Crescent Halo (black iron + bronze outer rim + glowing molten orange inner arc & tips!)
    c = C("halo", (0, 0, 40, 14), IR)
    iron_shine(c, 20, 6.5, 16, 3.2)
    c.bronze([(-1, 12.2), (41, 12.2)], 2.2)
    c.bronze([(-1, 1.0), (41, 1.0)], 1.0)
    # Glowing orange lava along the inner edge & blazing tips
    lava(c, [(3, 2.2), (14, 3.0), (26, 2.4), (36, 3.8)], 1.3, True)
    lava(c, [(33, 2.0), (39, 6.5)], 1.5, True)
    c.put()

    c = C("gem", (-2, -2, 2, 2), BR); ember_stone(c, 0, 0, 1.35); c.put()
    C("dark", (0, 0, 1, 1), hx("#1d191a")).put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "mage_g3.png"))
    g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P, v, w in GEMS:
        x, y, *_ = ISL[c.isl]; q = [(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)]
        if w: d.line(q, fill=v, width=max(2, round(w*c.k/S)))
        else: d.polygon(q, fill=v)
    g.convert("RGB").save(os.path.join(HERE, "mage_g3_glow.png"))
    print("PAINTED G3")

if __name__ == "__main__": main()
