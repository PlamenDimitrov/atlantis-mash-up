"""Paints warrior_g3.png and warrior_g3_glow.png (Ember Set, grade 3, 4 Cinder Forum)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *; from body import ZT, ZB

HERE = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip())
SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#93593f")

# Ember Set palette (charcoal black iron, dark antique bronze, deep crimson cloth, dark leather, orange lava glow)
LINE = hx("#121214")
IR, IRD, IRL, IRS, IRX = hx("#34363a"), hx("#1d1e21"), hx("#4e5258"), hx("#747a84"), hx("#a2aab5")
BR, BRD, BRL, BRX, BRDD = hx("#9a6d42"), hx("#5c3d22"), hx("#c99862"), hx("#f2cd94"), hx("#342011")
CR, CRD, CRL, CRS = hx("#7d2224"), hx("#491214"), hx("#a63436"), hx("#c84e4a")
LE, LED, LEL, LES = hx("#4d3527"), hx("#2c1d15"), hx("#6e4f3b"), hx("#8e6950")
TR, TRD, TRL = hx("#3a322d"), hx("#221d1a"), hx("#564c45")
LAVA_OUT, LAVA_MID, LAVA_HI, LAVA_HALO = hx("#e84e10"), hx("#ff9922"), hx("#fff2a8"), hx("#541708")

S, PAD = 3, 8
GLOW = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(IR, np.uint8)
idt = lambda P: P; mir = lambda P: [(-x, z) for x, z in P]

class C:
    def __init__(c, isl, box, bg):
        c.isl, c.b = isl, box; x, y, w, h = ISL[isl]; c.w, c.h = w, h
        c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg)
        c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def paste(c, m, col, blur): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def fill(c, P, col, blur=0, al=1): m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=round(255*al)); c.paste(m, col, blur)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1): m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).line([c.px(p) for p in P], fill=round(255*al), width=max(1, round(w*c.k)), joint="curve"); c.paste(m, col, blur)
    def facets(c, cell, amp, seed):
        r = random.Random(seed); W, H = c.im.size; q = cell*c.k; nx, ny = int(W/q) + 3, int(H/q) + 3
        P = [[((i - 1 + r.uniform(-.36, .36) + .5*(j % 2))*q, (j - 1 + r.uniform(-.36, .36))*q) for i in range(nx)] for j in range(ny)]
        m = Image.new("L", (W, H), 128); d = ImageDraw.Draw(m)
        for j in range(ny - 1):
            for i in range(nx - 1):
                a, b, e, f = P[j][i], P[j][i+1], P[j+1][i+1], P[j+1][i]
                for t in ((a, b, e), (a, e, f)) if r.random() < .5 else ((a, b, f), (b, e, f)): d.polygon(t, fill=round(128 + 127*r.uniform(-1, 1)))
        a = (np.asarray(m.filter(ImageFilter.GaussianBlur(1.5)), float) - 127.5)/127.5
        c.im = Image.fromarray(np.clip(np.asarray(c.im, float)*(1 + amp*a[..., None]), 0, 255).astype(np.uint8))
    def put(c): x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))

def grad(c, st):
    H = c.im.size[1]; y = np.linspace(0, 1, H)
    a = np.stack([np.interp(y, [s[0] for s in st], [s[1][k] for s in st]) for k in range(3)], 1)
    c.im = Image.fromarray(np.repeat(a[:, None], c.im.size[0], 1).astype(np.uint8))
def up(c, P, d): return [(x, y - d*(1 if c.ky > 0 else -1)) for x, y in P]
def bronze(c, P, w):
    c.line(P, w*1.38 + .25*min(1, 8/c.k*3), LINE, .05, .92)
    c.line(P, w, BR); c.line(up(c, P, -w*.3), w*.35, BRD, .05, .9); c.line(up(c, P, w*.22), w*.36, BRL, .05, .95)
def studs(c, xs, y, r, kx=1):
    for x in xs:
        c.ell(x, y, r*1.35*kx, r*1.35, LINE, .05, .9); c.ell(x, y, r*kx, r, BR)
        c.ell(x - r*.25*kx, y - r*.3*(1 if c.ky > 0 else -1), r*.48*kx, r*.45, BRX, .05)
def lava_crack(c, P, w):
    c.line(P, w*3.2, LAVA_HALO, w*.8, .85)
    c.line(P, w*1.7, LAVA_OUT, w*.25, .95)
    c.line(P, w*1.0, LAVA_MID, .05, 1.0)
    c.line(P, w*.45, LAVA_HI, 0, .95)
    GLOW.append((c, P, w*1.15))
def scratch(c, n, ln, seed, x0=None, x1=None, y0=None, y1=None):
    r = random.Random(seed); b = c.b
    x0, x1 = (b[0] if x0 is None else x0), (b[2] if x1 is None else x1)
    y0, y1 = (b[1] if y0 is None else y0), (b[3] if y1 is None else y1)
    a = abs(c.ky/c.kx)
    for _ in range(n):
        x, y, q, l = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(-.9, .9), ln*r.uniform(.4, 1)
        c.line([(x, y), (x + a*l*math.sin(q), y + l*math.cos(q))], 1.1*S/c.k, r.choice((IRS, IRD, IRS)), 0, .55)
def burnt_hem(c, x0, x1, y, h, seed):
    r = random.Random(seed); a = abs(c.ky/c.kx); x = x0
    c.rect(x0, y - h*1.1, x1, y + h, hx("#1c0a0a"), h*.65, .7)
    while x < x1:
        w = h*r.uniform(.28, .65)*a; t = h*r.uniform(.35, 1.15)
        c.fill([(x, y + h), (x + w*.5, y - t), (x + w, y + h)], hx("#160808"), .06, .92)
        c.line([(x + w*.5, y - t), (x + w*1.02, y + h)], h*.06, CRS, .04, .65)
        x += w*r.uniform(1.5, 3.0)

def torso_paint():
    X = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x))))
    T = lambda P: [(X(*p), p[1]) for p in P]
    c = C("tfront", (-45, ZT, 45, ZB), IR); c.rect(-46, 140, 46, 100, IRD, 6, .35)
    for M in (idt, mir):
        c.fill(M([(46, 175), (46, 100), (36, 100), (39, 135), (42, 160)]), IRD, 2.5, .85)
        # Muscle breastplate planes
        c.fill(M(T([(5, 160), (13, 163), (25, 159), (26, 149), (15, 142.5), (5, 144.5)])), IRL, 2, .95)
        c.fill(M(T([(9, 158.6), (16, 161), (22, 156), (13, 152)])), IRS, 1.6, .85)
        c.fill(M(T([(12, 158.6), (16, 160), (19, 157), (14, 155.4)])), IRX, 1.0, .55)
        c.fill(M(T([(0, 145), (3, 142.4), (13, 139.2), (24, 142), (29, 150), (30, 143), (24, 136), (12, 133.4), (0, 137)])), IRD, .8, .95)
        for z, h in ((131, 5.6), (123.5, 5.4), (116, 5.0)):
            P = T([(.9, z + h*.62), (7.6, z + h*.7), (10.6, z + 1), (9.4, z - h*.5), (2, z - h*.6), (.9, z - 1)])
            c.fill(M(P), IRD, .9); c.fill(M([(x*.94 + .2, y + .5) for x, y in P]), IRL, .6)
            c.fill(M(T([(2.2, z + h*.5), (7, z + h*.54), (7.6, z + 1.4), (3, z + .6)])), IRS, .6, .85)
        for z in (136, 129, 122):
            c.fill(M(T([(14, z), (21, z + 3), (24, z - 1), (16, z - 4)])), IRL, .9, .75)
            c.line(M(T([(13.4, z - 4.6), (18, z - 3.6), (24.5, z - 1)])), .8, IRD, .3, .9)
    c.facets(8.5, .11, 3); scratch(c, 70, 4, 1)
    # Subtle dark panel seams
    for M in (idt, mir): c.line(M(T([(0, 142.4), (3.4, 140.4), (13, 137.2), (24, 140.6), (30.4, 149)])), 1.1, LINE, .1, .85)
    c.line([(0, 140), (0, 114)], .7, LINE, .15, .85)
    # Glowing orange lava cracks across the charcoal iron breastplate (matching Reference Images 1 & 2!)
    lava_crack(c, T([(-22, 155), (-14, 151), (-8, 152.5), (-3, 148.5)]), 1.15)
    lava_crack(c, T([(-14, 151), (-11, 145)]), .65)
    lava_crack(c, T([(-4, 125), (3, 131), (10, 136), (16, 142), (21, 144)]), 1.45)
    lava_crack(c, T([(3, 131), (11, 128), (16, 125)]), .8)
    lava_crack(c, T([(10, 136), (7, 143)]), .7)
    # Diagonal brown leather baldric strap from left collarbone (+X) down to right hip (-X)
    B_STR = [(-44, 122), (-16, 131), (8, 143), (26, 155)]
    c.line(B_STR, 6.2, LINE, .15, .95); c.line(B_STR, 4.8, LE); c.line(up(c, B_STR, 1.3), 1.4, LES, .1, .85); c.line(up(c, B_STR, -1.5), 1.2, LED, .1, .85)
    # Bronze buckle on strap around (-14, 132)
    c.fill([(-18, 134), (-11, 137), (-8, 130), (-15, 127)], LINE); c.fill([(-17, 133.5), (-11.5, 136), (-9, 130.5), (-14.5, 128)], BR)
    for px, pz in ((-32, 126), (0, 139), (14, 147)): studs(c, (px,), pz, 1.0)
    # Lower waist border
    c.rect(-46, 114.6, 46, 100, IRD, 1.2, .85); bronze(c, [(-46, 114.4), (46, 114.4)], 1.4)
    # Neck skin (exact same seam as g0/g2)
    V = [(a/2, NL(a)) for a in range(-92, 93, 4)]
    c.fill(V + [(46, 180), (-46, 180)], SKIN)
    c.fill([(x, z + .2) for x, z in V] + [(46, 170.6), (22, 170), (8, 165.4), (0, 164.6), (-8, 165.4), (-22, 170), (-46, 170.6)], SKS, .9, .9)
    c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 165), (-1.5, 165)], SKL, .8, .5)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 165)], .7, SKD, .4, .7)
    c.line([(x, z - 2.4) for x, z in V], 2.2, IRD, .3); bronze(c, [(x, z - 1.0) for x, z in V], 1.9); c.put()

    # Back of cuirass
    c = C("tback", (0, ZT, 45, ZB), IR)
    c.fill([(2, 160), (18, 164), (28, 156), (22, 142), (5, 138)], IRL, 2, .9)
    c.fill([(6, 158), (16, 161), (20, 154), (8, 148)], IRS, 1.6, .65)
    c.fill([(5, 138), (22, 142), (30, 150), (34, 138), (20, 132), (4, 131)], IRD, 1.6, .85)
    c.fill([(3, 130), (14, 132), (16, 118), (3, 118)], IRL, 1.6, .75)
    c.rect(33, 175, 46, 100, IRD, 2.5, .85); c.rect(-1, 114, 46, 100, IRD, 2.5, .85)
    c.facets(8.5, .11, 5); scratch(c, 35, 4, 2)
    c.line([(0, 170), (0, 103)], 1.2, LINE, .3, .9); c.line([(1.0, 168), (1.0, 115)], .5, IRS, .2, .65)
    # Leather strap across back
    c.line([(0, 142), (24, 130), (45, 122)], 5.6, LINE); c.line([(0, 142), (24, 130), (45, 122)], 4.4, LE); c.line([(0, 143.2), (24, 131.2), (45, 123.2)], 1.2, LES)
    studs(c, (12, 30), 134, 1.0)
    V = [((180 - a)/2, NL(a)) for a in range(90, 183, 6)]
    c.rect(-1, 180, 46, 169.2, SKIN); c.rect(-1, 171.5, 46, 169.2, SKS, .8, .8); c.rect(-1, 176, 46, 172, SKS, 1.2, .6)
    bronze(c, [(x, z - 1.0) for x, z in V], 1.9); bronze(c, [(-1, 114.4), (46, 114.4)], 1.4); c.put()

def main():
    torso_paint()

    # Crimson ragged cape with burnt, charred lower hem
    c = C("cape", (-44, 0, 44, 122), CR)
    grad(c, [(0, hx("#631a1c")), (.35, CR), (.75, hx("#6c1c1e")), (1, hx("#2e0d0e"))])
    w = 88/12
    for i in range(-6, 7):
        x = i*w
        if i % 2:
            c.fill([(x - .8, 12), (x + .8, 12), (x + 2.4, 120), (x - 2.8, 120)], CRL, 1.0, .9)
            c.fill([(x - .3, 28), (x + .3, 28), (x + .6, 112), (x - 1.3, 112)], CRS, .5, .6)
        else:
            c.fill([(x - .9, 8), (x + .9, 8), (x + 2.6, 122), (x - 2.4, 122)], CRD, 1.0, .92)
    for k in range(4):
        y = 6 + k*9; q = [(x, y + 14*(1 - (x/(26 + 4*k))**2) - 5) for x in np.linspace(-26 - 4*k, 26 + 4*k, 25)]
        c.line(q, 2.2, CRD, .8, .85 - .12*k); c.line(up(c, q, 2.2), 1.4, CRS, .7, .65 - .1*k)
    c.facets(11, .07, 13); burnt_hem(c, -44, 44, 119, 10, 5); c.put()

    c = C("capein", (0, 0, 40, 122), CRD); grad(c, [(0, hx("#2d0b0d")), (1, hx("#4e1417"))])
    [c.rect(x, 5, x + 2.6, 124, hx("#1e0708"), 1.2, .8) for x in (3, 13, 23, 33)]
    [c.rect(x, 25, x + 1.6, 124, hx("#6b1d20"), 1.0, .75) for x in (8, 18, 28, 38)]; c.put()

    # Crimson draped neck shawl
    c = C("shawl", (0, 0, 10, 40), CR)
    for i, x in enumerate((1.2, 3.4, 5.4, 7.6, 9.2)):
        c.line([(x, -1), (x + .45*(-1)**i, 14), (x - .35, 28), (5 + (x - 5)*.6, 41)], 1.0, CRD, .3, .9)
        c.line([(x + .9, -1), (x + .9 + .45*(-1)**i, 14), (x + .5, 28), (5.5 + (x - 5)*.6, 41)], .55, CRS, .2, .8)
    c.put()

    # Right domed pauldron (2 bronze-trimmed charcoal iron tiers)
    c = C("guard", (-60, 0, 60, 100), IR)
    for y0, y1 in ((-2, 56), (57, 102)):
        c.rect(-61, y0, 61, y0 + (y1 - y0)*.28, LINE if y0 > 0 else IRD, 3, .85)
        c.rect(-38, y0 + (y1 - y0)*.28, 34, y0 + (y1 - y0)*.78, IRL, 4, .95)
        c.rect(-26, y0 + (y1 - y0)*.36, 14, y0 + (y1 - y0)*.62, IRS, 3, .9)
        c.rect(-16, y0 + (y1 - y0)*.42, 0, y0 + (y1 - y0)*.54, IRX, 2, .75)
        [c.rect(s*61, y0, s*46, y1, IRD, 4, .85) for s in (-1, 1)]
    c.facets(13, .11, 8); scratch(c, 45, 9, 3)
    for y in (51.0, 95.5): bronze(c, [(-61, y), (61, y)], 6.4)
    bronze(c, [(-61, 3.5), (61, 3.5)], 3.8)
    [bronze(c, [(s*57.5, 0), (s*57.5, 51)], 3.6) for s in (-1, 1)]
    studs(c, (-46, 0, 46), 36, 2.3); studs(c, (-42, 42), 78, 2.1); c.put()

    # Left stepped arena seats: a fin and five rows of grey stone, each a light tread (40 %) and a darker riser with block joints
    ST, STD, STL, STX = hx("#5c5e63"), hx("#37383c"), hx("#7d8086"), hx("#a3a6ab")
    c = C("galerus", (0, 0, 40, 100), ST); H = 100/6; r = random.Random(31)
    for k in range(6):
        y = k*H; yl = y + .4*H
        c.rect(-1, y, 41, yl, STL); c.rect(-1, yl, 41, y + H, ST); c.rect(-1, y + H*.72, 41, y + H, STD, 1.6, .8)
        for x in range(4 + 3*(k % 2), 40, 7): c.line([(x, y), (x + r.uniform(-.3, .3), y + H)], .55, STD, .1, .9)
        c.line([(-1, yl), (41, yl)], 1.5, STX, .2, .9); c.line([(-1, y + .3), (41, y + .3)], 1.5, LINE, .2, .9)
    c.facets(6, .11, 14); scratch(c, 24, 4, 4); c.put()

    # Bare muscular upper arm (same skin paint as g0/g2)
    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9)
    c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85)
    c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85)
    c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85)
    c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7)
    c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8)
    c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5)
    c.rect(-181, -3, 181, 6.5, SKD, 2, .55); c.facets(5.5, .055, 11); c.put()

    # Bronze shoulder medallion clasp
    c = C("brooch", (-1, -1, 1, 1), BRD)
    c.ell(0, 0, 1.02, 1.02, LINE); c.ell(0, 0, .94, .94, BR); c.ell(-.16, -.22, .72, .62, BRL, .15)
    c.ell(0, 0, .70, .70, LINE); c.ell(0, 0, .62, .62, IR); c.ell(-.1, -.12, .45, .42, IRL, .1)
    c.ell(0, 0, .38, .38, BRD); c.ell(0, 0, .30, .30, BR); c.ell(-.06, -.08, .15, .14, BRX, .03); c.put()

    # Gladiator helmet (charcoal black iron + subtle bronze rim trim)
    c = C("helm", (0, 206.6, 180, 163), IR); c.k = abs(c.ky)
    c.fill([(20, 204), (120, 204), (112, 194), (30, 194)], IRL, 2, .95)
    c.fill([(36, 202.6), (86, 202.6), (78, 197), (44, 197)], IRS, 1.4, .95)
    c.fill([(48, 201.6), (72, 201.6), (68, 199), (52, 199)], IRX, .8, .8)
    c.fill([(120, 202), (165, 202), (160, 193), (124, 193)], IRL, 1.6, .8)
    c.rect(-1, 190.4, 181, 187, IRD, 1.4, .8); c.facets(6.5, .11, 21); scratch(c, 40, 3, 7, 0, 180, 206, 189)
    # Brow plate with peak
    pk = lambda a: 192.4 + 5.8*max(0, 1 - a/50); lo = lambda a: 188.4 - 1.2*max(0, 1 - a/28); Q = np.linspace(0, 80, 21)
    c.fill([(a, pk(a)) for a in Q] + [(a, lo(a)) for a in Q[::-1]], IR)
    c.fill([(4, 196), (40, 192), (70, 191.2), (70, 189.8), (4, 191)], IRL, .4, .95)
    c.line([(0, 198), (0, 187)], 1.2, IRX, .2, .85)
    bronze(c, [(a, pk(a) - .4) for a in Q], .95); bronze(c, [(a, lo(a) + .4) for a in Q], .95)
    # Back & flared brim
    c.rect(92, 188.6, 181, 163, IR); c.rect(92, 187, 181, 179, IRL, 1.6, .9)
    c.rect(110, 185.6, 160, 181, IRS, 1.4, .75); c.rect(92, 176.4, 181, 172.6, IRD, 1, .85)
    bronze(c, [(92, 188.6), (181, 188.6)], .85); bronze(c, [(92, 171.8), (181, 171.8)], 1.6)
    # Cheek guards
    cu = lambda y, z: (180*(.06 + .42*(y + 14.5)/14.5), z)
    c.fill([(-1, 187.0), (90, 187.0), (90, 160), (-1, 160)], IR)
    c.fill([cu(-14, 178), cu(-4, 183), cu(-3, 175), cu(-12, 168)], IRL, 1.2, .95)
    c.fill([cu(-12.4, 177), cu(-7, 180), cu(-7, 175), cu(-12, 171)], IRS, 1.0, .85)
    c.facets(5, .09, 25); scratch(c, 16, 3, 8, 6, 84, 186, 165)
    E = [(-13.4, 189.5), (-11.6, 183), (-14.8, 178.4), (-14.4, 171), (-13.0, 164.0), (-8.4, 164.0), (-3, 171), (-.6, 178.4), (0, 183), (-.5, 189.5)]
    q = (-7.6, 177); bronze(c, [cu(q[0] + (y - q[0])*.93, q[1] + (z - q[1])*.955) for y, z in E], 1.15); c.put()

    # High arched Roman furnace crest: dark iron arch with 5 glowing orange arched slots (matching Reference Images 1 & 2!)
    c = C("crest", (0, 0, 44, 20), IR)
    c.rect(-1, 0, 45, 5.2, IRL, .6, .95); c.rect(-1, 0, 45, 2.2, IRS, .4, .9)
    c.rect(-1, 15.8, 45, 21, IRD); bronze(c, [(-1, 16.4), (45, 16.4)], 1.5); bronze(c, [(-1, 19.4), (45, 19.4)], .9)
    c.line([(-1, 4.8), (45, 4.8)], 1.2, LINE)
    # 5 glowing arched furnace windows along the crest
    for i in range(5):
        xc = 5.2 + i*8.4
        W_win = [(xc - 2.6, 15.2), (xc - 2.6, 8.6), (xc - 1.6, 6.4), (xc, 5.8), (xc + 1.6, 6.4), (xc + 2.6, 8.6), (xc + 2.6, 15.2)]
        c.fill([(xc + (x - xc)*1.18, 10.5 + (y - 10.5)*1.12) for x, y in W_win], LINE, .1)
        c.fill(W_win, LAVA_OUT, .15)
        W_in = [(xc + (x - xc)*.75, 10.8 + (y - 10.8)*.78) for x, y in W_win]
        c.fill(W_in, LAVA_MID, .25)
        W_hi = [(xc + (x - xc)*.42, 11.4 + (y - 11.4)*.52) for x, y in W_win]
        c.fill(W_hi, LAVA_HI, .2)
        GLOW.append((c, W_in, 0))
    c.facets(4, .09, 18); c.put()

    # Champion's belt buckle: sculpted bronze Colosseum / Arena Gate with portcullis bars!
    c = C("buckle", (-10, -8, 10, 8), BRD)
    O_out = [(-9.2, 7.0), (9.2, 7.0), (9.2, -2.5), (6.4, -6.0), (0, -7.6), (-6.4, -6.0), (-9.2, -2.5)]
    c.fill([(x*1.06, y*1.06) for x, y in O_out], LINE); c.fill(O_out, BR)
    c.fill([(x*.9, y*.9) for x, y in O_out], BRL, .5, .85)
    c.line(O_out + O_out[:1], .9, LINE); c.line([(x*.92, y*.92) for x, y in O_out + O_out[:1]], .5, BRX, .1, .8)
    # Recessed arena arch gate in center
    G_in = [(-4.2, 6.2), (4.2, 6.2), (4.2, -1.2), (2.8, -3.6), (0, -4.6), (-2.8, -3.6), (-4.2, -1.2)]
    c.fill([(x*1.12, y*1.06) for x, y in G_in], LINE); c.fill(G_in, BRDD)
    # Portcullis bars + tiny Colosseum arches above
    for bx in (-2.4, -.8, .8, 2.4): c.line([(bx, -4.2), (bx, 6.0)], .65, BR)
    for by in (.2, 2.8, 5.2): c.line([(-4.0, by), (4.0, by)], .65, BRL)
    for ax in (-6.6, 6.6): c.rect(ax - 1.1, -1.2, ax + 1.1, 4.8, BRDD); c.rect(ax - .7, -.8, ax + .7, 4.4, BRD)
    studs(c, (-7.4, 7.4), 5.6, .75); c.put()

    # Belt bands
    for isl in ("waist", "waistb"):
        c = C(isl, (-39, 0, 39, 21), LED); kx = c.ky/c.kx; c.k = abs(c.ky)
        c.rect(-40, 3.4, 40, 7.4, LE, .5, .9); bronze(c, [(-40, 3.2), (40, 3.2)], 1.2)
        c.rect(-40, 7.4, 40, 21, LINE); c.rect(-40, 7.8, 40, 18.2, LE)
        c.rect(-40, 9.4, 40, 12.2, LEL, .8, .85); c.rect(-40, 14.6, 40, 17.2, LED, .6, .9)
        c.facets(4.5, .1, 6); bronze(c, [(-40, 8.2), (40, 8.2)], 1.3); bronze(c, [(-40, 17.6), (40, 17.6)], 1.3)
        if isl == "waistb":
            studs(c, range(-36, 37, 8), 13, 1.1, kx)
        else:
            studs(c, [s*x for s in (-1, 1) for x in (16, 24, 32, 38)], 13, 1.15, kx)
        c.put()

    # Tiered black iron tassets (center V-chevron & side rectangular bands)
    for isl, is_v in (("tassetC", True), ("tassetS", False)):
        c = C(isl, (-10, 0, 10, 36), IR)
        for k in range(3):
            y0, y1 = k*12, (k + 1)*12
            c.rect(-11, y0, 11, y0 + 2.6, IRD, .8, .9)
            c.rect(-8, y0 + 2.6, 8, y0 + 8.6, IRL, 1.2, .95)
            c.rect(-5, y0 + 3.4, 4, y0 + 6.4, IRS, .9, .85)
            c.rect(-11, y0 + 9.2, 11, y1, IRD, .7, .9)
            if is_v:
                bronze(c, [(-10, y1 - 2.4), (0, y1 - .5), (10, y1 - 2.4)], 1.5)
                c.line([(-10, y0 + .6), (0, y0 + 2.2), (10, y0 + .6)], .9, LINE)
                studs(c, (-7.2, 0, 7.2), y0 + 5.8, .75)
            else:
                bronze(c, [(-10, y1 - 1.4), (10, y1 - 1.4)], 1.5)
                c.line([(-10, y0 + .6), (10, y0 + .6)], .9, LINE)
                studs(c, (-7.2, 7.2), y0 + 6.0, .75)
        bronze(c, [(-9.2, 0), (-9.2, 36)], 1.3); bronze(c, [(9.2, 0), (9.2, 36)], 1.3)
        c.facets(4.5, .10, 15 if is_v else 16); scratch(c, 16, 4, 11); c.put()

    # Crimson under-skirt cloth
    c = C("cloth", (-40, 0, 40, 42), CR); grad(c, [(0, CRD), (.45, CR), (1, CRL)])
    r = random.Random(9)
    for x in np.arange(-40, 41, 5.5):
        q = r.uniform(-1, 1)*2.2
        c.fill([(x - .6, 4), (x + .6, 4), (x + q + 1.8, 43), (x + q - 1.6, 43)], CRD, .8, .85)
        c.fill([(x + 2.2, 8), (x + 2.8, 8), (x + q + 3.4, 43), (x + q + 2.2, 43)], CRS, .6, .75)
    c.facets(6, .07, 13); bronze(c, [(-41, 39.5), (41, 39.5)], 1.2); c.put()

    C("dark", (0, 0, 1, 1), hx("#1a191b")).put()
    C("clothin", (0, 0, 1, 1), hx("#3a0e10")).put()

    # Dark charcoal-brown trousers with bronze-brown cuff
    c = C("leg", (-180, 98, 180, 36), TR); c.k = abs(c.ky)
    grad(c, [(0, TRD), (.35, TR), (.8, TRL), (1, TRD)])
    r = random.Random(12)
    [c.fill([(s*181, 99), (s*110, 99), (s*124, 35), (s*181, 35)], TRD, 3, .8) for s in (-1, 1)]
    for _ in range(24):
        x, z, l, d = r.uniform(-170, 170), r.uniform(47, 82), r.uniform(28, 60), r.uniform(-5, 5)
        q = [(x - l, z + d), (x, z - 1.4), (x + l, z - d*.6)]
        c.line(q, 1.3, TRD, .5, .8); c.line(up(c, q, 1.3), .8, TRL, .35, .7)
    c.facets(6.5, .06, 17)
    c.rect(-181, 44.5, 181, 35, LINE); c.rect(-181, 43.8, 181, 35, LE); c.rect(-181, 42.8, 181, 40.5, LEL, .6, .8); c.put()

    # Tall fluted black iron Roman greaves with thick bronze top collar (matching Reference Images 1 & 3!)
    c = C("shin", (-180, 51, 180, 12), IR); c.k = abs(c.ky)
    [c.rect(s*130, 52, s*82, 11, IRD, 1.6, .85) for s in (-1, 1)]
    # Vertical flutes down the shin!
    for d in range(-105, 106, 30):
        c.rect(d - 11, 46, d + 11, 16, IRD, .7, .85)
        c.rect(d - 7, 45.5, d + 5, 16.5, IRL, .6, .95)
        c.rect(d - 4, 45, d + 1, 17, IRS, .4, .85)
        c.line([(d - 12, 46), (d - 12, 16)], .5, LINE, .1, .85)
        c.line([(d - 2, 45), (d - 2, 17)], .35, IRX, .1, .55)
    # Back calf plate (smooth dark iron with strap seam)
    for s in (-1, 1):
        c.rect(s*181, 46, s*114, 15, IRD); c.rect(s*176, 45, s*130, 16, IR, 1.2, .85)
        c.line([(s*114, 46), (s*114, 15)], .8, LINE)
    c.facets(6, .08, 19); scratch(c, 26, 4, 9, -110, 110, 45, 16)
    # Thick sculpted bronze top collar (z = 46..51)
    c.rect(-181, 52, 181, 45.6, LINE); c.rect(-181, 51.2, 181, 46.2, BR)
    c.rect(-181, 50.4, 181, 48.4, BRL, .5, .9); c.rect(-181, 49.8, 181, 49.0, BRX, .3, .7)
    c.rect(-181, 47.4, 181, 46.2, BRD, .4, .9)
    # Ankle cuff
    c.rect(-181, 16.2, 181, 11, LINE); c.rect(-181, 15.6, 181, 12.2, IR); bronze(c, [(-181, 15.6), (181, 15.6)], 1.2); c.put()

    # Left forearm (+X): sleek black iron vambrace with bronze rims and glowing orange X crack!
    c = C("foreL", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky)
    [c.rect(s*181, 30, s*125, 36, SKS, 1, .7) for s in (-1, 1)]
    top = [(d, 35.4 - 4.0*math.exp(-(d/48)**2)) for d in range(-184, 185, 8)]
    c.line(up(c, top, .6), 1.2, SKD, .5, .8)
    c.fill(top + [(184, 63), (-184, 63)], IR)
    c.fill([(-95, 36), (0, 33), (95, 36), (90, 56), (-90, 56)], IRL, 1.4, .95)
    c.fill([(-35, 35), (15, 34), (10, 55), (-30, 55)], IRS, 1.0, .8)
    for s in (-1, 1): c.rect(s*184, 35, s*105, 58, IRD, 1.2, .85)
    c.facets(5, .10, 23); scratch(c, 22, 3.5, 14, -100, 100, 35, 56)
    # Glowing orange X crack on the outer face (d around 0)!
    lava_crack(c, [(-28, 39.5), (0, 45.5), (26, 52.5)], 1.35)
    lava_crack(c, [(26, 39.5), (0, 45.5), (-24, 52.5)], 1.25)
    # Inner leather straps on palm-side
    for s in (-1, 1):
        c.rect(s*184, 36, s*116, 57.6, LED)
        for y in (41, 47, 53):
            c.line([(s*115, y), (s*184, y)], 2.6, LINE); c.line([(s*115, y), (s*184, y)], 2.0, LE); c.line([(s*115, y - .5), (s*184, y - .5)], .5, LES)
    c.rect(-181, 57.4, 181, 63, LED); c.rect(-181, 58.2, 181, 63, LE)
    bronze(c, up(c, top, -1.1), 2.0); bronze(c, [(-184, 56.6), (184, 56.6)], 1.8); c.put()

    # Right forearm (-X): dark leather bracer wrapped in spiraling bronze chains!
    c = C("foreR", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky)
    [c.rect(s*181, 30, s*125, 36, SKS, 1, .7) for s in (-1, 1)]
    c.rect(-184, 35.8, 184, 63, LINE); c.rect(-184, 36.4, 184, 63, LE)
    c.rect(-90, 37, 60, 58, LEL, 1.5, .85); c.rect(-184, 37, -110, 58, LED, 1.5, .85); c.rect(110, 37, 184, 58, LED, 1.5, .85)
    c.facets(4.5, .08, 26)
    # Spiraling bronze chains across the bracer (3 chunky diagonal wraps with individual chain links!)
    for y_base in (39.5, 45.8, 52.2):
        pts = [(d, y_base + 1.8*math.sin(math.radians(d*.5))) for d in range(-184, 185, 16)]
        c.line(pts, 3.6, LINE, .15, .95); c.line(pts, 2.5, BRD)
        for d in range(-172, 178, 24):
            yc = y_base + 1.8*math.sin(math.radians(d*.5))
            c.ell(d, yc, 9.5, 1.4, LINE); c.ell(d, yc, 7.6, 1.0, BR); c.ell(d - 1.5, yc - .35, 4.2, .45, BRX, .05)
            c.ell(d, yc, 3.4, .4, LED)
    c.rect(-181, 57.6, 181, 63, LED); c.rect(-181, 58.6, 181, 63, hx("#272424"))
    c.line([(-184, 36.2), (184, 36.2)], 1.4, LES, .1, .8); c.put()

    # Dark wrapped leather fingerless gloves (fist + thumb)
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky)
    c.rect(150, -6, 215, 6, SKS, .8, .5); c.facets(2.6, .05, 29)
    c.rect(-9, -6, 132, 6, hx("#2b2726")); c.rect(18, -6, 65, 6, hx("#423d3b"), .8, .9)
    c.rect(228, -6, 370, 6, hx("#2b2726")); c.rect(255, -6, 330, 6, hx("#1c1a1a"), .8, .75)
    c.rect(224, -6, 236, 6, LINE, .12, .9)
    # Dark iron knuckle plate on back of hand
    for x in ((-10, 42), (318, 370)):
        c.rect(x[0], -4.5, x[1], 4.5, LINE); c.rect(x[0], -4.0, x[1], 4.0, IR); c.rect(x[0], -2.5, x[1], .8, IRL, .5, .85)
        [bronze(c, [(x[0], y), (x[1], y)], .45) for y in (-3.8, 3.8)]
    for y in (-2.7, .15, 2.9):
        c.line([(48, y), (232, y)], .36, hx("#5f3424"), .04, .95); c.line([(48, y), (132, y)], .45, LINE, .04)
    c.rect(126, -6, 133, 6, LINE); c.rect(121, -6, 126, 6, hx("#57504d"), .05, .9)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(146, y, 11, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7)
    c.put()

    c = C("finger", (0, 0, 6, 8), SKIN)
    c.rect(-1, 6.0, 7, 6.3, SKS, .15, .9); c.ell(1.6, 7, 1, .9, SKL, .15, .9)
    c.rect(-1, -1, 7, 4.8, hx("#2b2726")); c.rect(1, 0, 2.6, 4.2, hx("#453f3d"), .4, .9)
    c.rect(-1, 4.4, 7, 4.9, LINE); c.put()

    # Heavy dark iron & leather armored boot foot (matching Reference Image 3!)
    c = C("foot", (0, 0, 36, 10), IR); c.k = abs(c.ky)
    c.rect(-1, -1, 37, 4.5, IRL, 1.2, .9); c.rect(16, 0, 32, 3.0, IRS, .9, .85)
    c.rect(-1, 4.5, 37, 8.2, IRD, 1.0, .9); c.facets(4, .08, 37)
    # Armored toe cap & ankle strap plates
    c.line([(24, -1), (26, 4), (27, 8.5)], 1.2, LINE); c.line([(23.2, -1), (25.2, 4), (26.2, 8.5)], .5, IRX, .1, .75)
    c.fill([(8, -1), (18, -1), (16.5, 5.2), (8, 5.8)], LINE); c.fill([(8.5, -1), (17.2, -1), (15.8, 4.6), (8.5, 5.2)], IRL)
    c.line([(10, 2), (16, 2)], .6, IRS, .2, .85)
    # Thick dark sole
    c.rect(-1, 8.0, 37, 12, LINE); c.rect(-1, 8.3, 37, 9.2, hx("#48464a")); c.rect(-1, 9.2, 37, 12, hx("#1c1b1d")); c.put()

    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g3.png"))
    g = Image.new("L", (1024*S, 1024*S)); d = ImageDraw.Draw(g)
    for c, P, w in GLOW:
        x, y, *_ = ISL[c.isl]; q = [((x - PAD)*S + p[0], (y - PAD)*S + p[1]) for p in map(c.px, P)]
        if w: d.line(q, fill=255, width=max(1, round(w*c.k)), joint="curve")
        else: d.polygon(q, fill=255)
    g.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)).convert("RGB").save(os.path.join(HERE, "warrior_g3_glow.png"))
    print("PAINTED")

if __name__ == "__main__":
    main()
