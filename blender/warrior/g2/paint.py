"""Paints warrior_g2.png and its glow. Canvas code and all bare skin from g0/paint.py, method from g1/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *; from body import ZT, ZB
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip()); SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#93593f")
LE, LED, LEL = hx("#7d4f36"), hx("#573422"), hx("#9d6d4f"); ST, STD, STL = hx("#5f3a27"), hx("#40261a"), hx("#7f553b"); CL, CLD, CLL = hx("#847055"), hx("#5c4c3a"), hx("#a3906f"); THREAD, LINE = hx("#c9b08a"), hx("#2b1810"); GOLD, GD, GL = hx("#b98f3e"), hx("#7a5722"), hx("#e8c873"); IRON, IL = hx("#77787c"), hx("#b9bcc0")
S, PAD = 3, 8
class C:
    def __init__(c, isl, box, bg):
        c.isl, c.b = isl, box; x, y, w, h = ISL[isl]; c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg); c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def paste(c, m, col, blur): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def fill(c, P, col, blur=0, al=1): m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=round(255*al)); c.paste(m, col, blur)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1): m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).line([c.px(p) for p in P], fill=round(255*al), width=max(1, round(w*c.k)), joint="curve"); c.paste(m, col, blur)
    def facets(c, cell, amp, seed):       # big chiselled planes: jittered triangles, each a little lighter or darker
        r = random.Random(seed); W, H = c.im.size; q = cell*c.k; nx, ny = int(W/q) + 3, int(H/q) + 3; P = [[((i - 1 + r.uniform(-.36, .36) + .5*(j % 2))*q, (j - 1 + r.uniform(-.36, .36))*q) for i in range(nx)] for j in range(ny)]; m = Image.new("L", (W, H), 128); d = ImageDraw.Draw(m)
        for j in range(ny - 1):
            for i in range(nx - 1):
                a, b, e, f = P[j][i], P[j][i+1], P[j+1][i+1], P[j+1][i]
                for t in ((a, b, e), (a, e, f)) if r.random() < .5 else ((a, b, f), (b, e, f)): d.polygon(t, fill=round(128 + 127*r.uniform(-1, 1)))
        a = (np.asarray(m.filter(ImageFilter.GaussianBlur(1.5)), float) - 127.5)/127.5; c.im = Image.fromarray(np.clip(np.asarray(c.im, float)*(1 + amp*a[..., None]), 0, 255).astype(np.uint8))
    def seam(c, P, w=.35): c.line([(x + .3*np.sign(c.kx), y + .3*np.sign(c.ky)) for x, y in P], w, LEL, 0, .7); c.line(P, w, LINE, 0, .95)
    def stitch(c, x, y, dx, dy, w=.7): c.line([(x - dx, y - dy), (x + dx, y + dy)], w*1.9, LINE, .1, .8); c.line([(x - dx, y - dy), (x + dx, y + dy)], w, THREAD)
    def buckle(c, x, y, w, h, t, a=IRON, l=IL): R = [(x-w, y-h), (x+w, y-h), (x+w, y+h), (x-w, y+h), (x-w, y-h), (x+w, y-h)]; c.line(R, t*1.8, LINE); c.line(R, t, a); c.line([(x-w, y-h), (x+w, y-h)], t*.45, l); c.line([(x-w, y+h), (x-w, y-h)], t*.45, l); c.line([(x-w*1.05, y), (x+w*.5, y)], t*.9, l)
    def put(c): x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
# polished bronze for every edge, dark bronze plates with light tones, dark leather, grey cloth, ghost green
GOLD, GD, GL, GDD, GLL = hx("#b98050"), hx("#744627"), hx("#e8b27c"), hx("#3f2616"), hx("#ffe0b4"); LINE = hx("#15100d"); PL, PLD, PLL, PLS, PLX = hx("#4b423b"), hx("#292320"), hx("#75695d"), hx("#a59683"), hx("#cfc0a8")
LE, LED, LEL, LES = hx("#5a3d2d"), hx("#35231a"), hx("#7f5a43"), hx("#a17a5c"); ST, STD, STL = hx("#4c3325"), hx("#2c1d15"), hx("#7a563f"); GR, GRD, GRL = hx("#7fe8b0"), hx("#173a2e"), hx("#d8ffe6"); CG, CGD, CGL, CGS = hx("#55534f"), hx("#302f2e"), hx("#7b7871"), hx("#9a968c")
GLOW = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(PL, np.uint8); idt = lambda P: P; mir = lambda P: [(-x, z) for x, z in P]
def grad(c, st):       # vertical colour run: (share of the height, colour)
    H = c.im.size[1]; y = np.linspace(0, 1, H); a = np.stack([np.interp(y, [s[0] for s in st], [s[1][k] for s in st]) for k in range(3)], 1); c.im = Image.fromarray(np.repeat(a[:, None], c.im.size[0], 1).astype(np.uint8))
def up(c, P, d): return [(x, y - d*(1 if c.ky > 0 else -1)) for x, y in P]
def gold(c, P, w): c.line(P, w*1.35 + .3*min(1, 8/c.k*3), LINE, .05, .9); c.line(P, w, GOLD); c.line(up(c, P, -w*.3), w*.35, GD, .05, .9); c.line(up(c, P, w*.2), w*.36, GL, .05, .95)
def closed(P): return list(P) + [P[0], P[1]]
def studs(c, xs, y, r, kx=1):
    for x in xs: c.ell(x, y, r*1.35*kx, r*1.35, LINE, .05, .9); c.ell(x, y, r*kx, r, GOLD); c.ell(x - r*.25*kx, y - r*.3*(1 if c.ky > 0 else -1), r*.5*kx, r*.45, GLL, .05)
def glow(c, P, w): c.line(P, w*2.6, GRD, w*.5, .8); c.line(P, w, GR); c.line(P, w*.45, GRL, 0, .9); GLOW.append((c, P, w))
def scratch(c, n, ln, seed, x0=None, x1=None, y0=None, y1=None):       # fine light scratches on the old plates
    r = random.Random(seed); b = c.b; x0, x1, y0, y1 = b[0] if x0 is None else x0, b[2] if x1 is None else x1, b[1] if y0 is None else y0, b[3] if y1 is None else y1; a = abs(c.ky/c.kx)
    for i in range(n): x, y, q, l = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(-.9, .9), ln*r.uniform(.4, 1); c.line([(x, y), (x + a*l*math.sin(q), y + l*math.cos(q))], 1.1*S/c.k, r.choice((PLS, PLD, PLS)), 0, .55)
def cloth_(c, xs, y0, y1, w, k, seed):       # hanging folds: dark valleys, light ridges
    r = random.Random(seed)
    for x in xs: q = r.uniform(-1, 1)*w*.5; c.fill([(x - w*.12, y0), (x + w*.12, y0), (x + q + w*.34, y1), (x + q - w*.3, y1)], CGD, w*.1*k, .8); c.fill([(x + w*.42, y0 + (y1 - y0)*.12), (x + w*.52, y0 + (y1 - y0)*.12), (x + q + w*.66, y1), (x + q + w*.42, y1)], CGL, w*.08*k, .85); c.fill([(x + w*.46, y0 + (y1 - y0)*.35), (x + w*.5, y0 + (y1 - y0)*.35), (x + q + w*.58, y1), (x + q + w*.5, y1)], CGS, w*.05*k, .5)
def torn(c, x0, x1, y, h, seed):       # frayed hem and holes
    r = random.Random(seed); a = abs(c.ky/c.kx); x = x0
    c.rect(x0, y - h*.9, x1, y + h, CGD, h*.5, .45)
    while x < x1:
        w = h*r.uniform(.25, .6)*a; t = h*r.uniform(.3, 1.1); c.fill([(x, y + h), (x + w*.5, y - t), (x + w, y + h)], hx("#1d1c1c"), .05, .85); c.line([(x + w*.5, y - t), (x + w*1.05, y + h)], h*.06, CGS, .04, .8); x += w*r.uniform(1.6, 3.4)
    for i in range(int((x1 - x0)/(h*a)*.8)): x, q, s = r.uniform(x0, x1), y - h*r.uniform(1.2, 3.0), h*r.uniform(.1, .22); c.fill([(x - s*a*.6, q), (x, q - s*2.2), (x + s*a*.7, q - s*.2), (x + s*a*.2, q + s*1.6)], hx("#1a1919"), .03, .95); c.line([(x - s*a*.6, q), (x + s*a*.2, q + s*1.6), (x + s*a*.7, q - s*.2)], h*.05, CGS, .03, .7)
def cog(c, x, y, r, n, col, kx=1, hole=None):
    P = []; 
    for i in range(n):
        for d, k in ((-.30, .8), (-.2, 1), (.2, 1), (.30, .8)): t = 2*math.pi*(i + d)/n; P.append((x + r*k*math.sin(t)*kx, y + r*k*math.cos(t)))
    c.fill([(x + (p - x)*1.12, y + (q - y)*1.12) for p, q in P], LINE); c.fill(P, GD); c.fill(up(c, P, r*.05), col); c.ell(x - r*.2*kx, y - r*.3*np.sign(c.ky), r*.5*kx, r*.35, GL, r*.2, .9)
    if hole: c.ell(x, y, r*hole*1.15*kx, r*hole*1.15, LINE); c.ell(x, y, r*hole*kx, r*hole, PLD)
def torso_paint():
    X = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x)))); T = lambda P: [(X(*p), p[1]) for p in P]
    c = C("tfront", (-45, ZT, 45, ZB), PL); c.rect(-46, 140, 46, 100, PLD, 6, .3)
    for M in (idt, mir):
        c.fill(M([(46, 175), (46, 100), (36, 100), (39, 135), (42, 160)]), PLD, 2.5, .85)
        c.fill(M(T([(5, 160), (13, 163), (25, 159), (26, 149), (15, 142.5), (5, 144.5)])), PLL, 2, .95); c.fill(M(T([(9, 158.6), (16, 161), (22, 156), (13, 152)])), PLS, 1.6, .85); c.fill(M(T([(12, 158.6), (16, 160), (19, 157), (14, 155.4)])), PLX, 1.0, .6)       # chest
        c.fill(M(T([(0, 145), (3, 142.4), (13, 139.2), (24, 142), (29, 150), (30, 143), (24, 136), (12, 133.4), (0, 137)])), PLD, .8, .95)
        for z, h in ((131, 5.6), (123.5, 5.4), (116, 5.0)):       # belly muscles in the metal
            P = T([(.9, z + h*.62), (7.6, z + h*.7), (10.6, z + 1), (9.4, z - h*.5), (2, z - h*.6), (.9, z - 1)]); c.fill(M(P), PLD, .9); c.fill(M([(x*.94 + .2, y + .5) for x, y in P]), PLL, .6); c.fill(M(T([(2.2, z + h*.5), (7, z + h*.54), (7.6, z + 1.4), (3, z + .6)])), PLS, .6, .9)
        for z in (136, 129, 122): c.fill(M(T([(14, z), (21, z + 3), (24, z - 1), (16, z - 4)])), PLL, .9, .8); c.line(M(T([(13.4, z - 4.6), (18, z - 3.6), (24.5, z - 1)])), .8, PLD, .3, .9)
    c.facets(8.5, .10, 3); scratch(c, 60, 4, 1)
    for M in (idt, mir): c.line(M(T([(24, 163), (26.5, 154), (28, 147)])), .6, LINE, .1, .8); gold(c, M(T([(0, 142.4), (3.4, 140.4), (13, 137.2), (24, 140.6), (30.4, 149)])), 1.7)
    c.line([(0, 140), (0, 114)], .6, LINE, .15, .8); c.line([(.5, 139), (.5, 114)], .3, PLS, .1, .6); cog(c, 11.2, 157.6, 3.4, 8, GOLD, abs(c.ky/c.kx), .4); c.ell(0, 152.2, 8.4, 7.8, PLD, .8, .8); kx = .55*abs(c.ky/c.kx); cog(c, 0, 152.4, 5.6, 8, GOLD, kx); c.ell(0, 152.4, 3.4*kx, 3.4, LINE); c.ell(0, 152.4, 3*kx, 3, GR); c.ell(0, 152.6, 1.6*kx, 1.6, GRL, .3); GLOW.append((c, [(3*kx*math.sin(t/8*math.pi), 152.4 + 3*math.cos(t/8*math.pi)) for t in range(16)], 0))
    c.rect(-46, 114.6, 46, 100, PLD, 1.2, .8); gold(c, [(-46, 114.4), (46, 114.4)], 1.5)
    V = [(a/2, NL(a)) for a in range(-92, 93, 4)]; c.fill(V + [(46, 180), (-46, 180)], SKIN); c.fill([(x, z + .2) for x, z in V] + [(46, 170.6), (22, 170), (8, 165.4), (0, 164.6), (-8, 165.4), (-22, 170), (-46, 170.6)], SKS, .9, .9); c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 165), (-1.5, 165)], SKL, .8, .5)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 165)], .7, SKD, .4, .7)
    c.line([(x, z - 2.6) for x, z in V], 2.4, PLD, .3); gold(c, [(x, z - 1.0) for x, z in V], 2.1); c.put()
    c = C("tback", (0, ZT, 45, ZB), PL); c.fill([(2, 160), (18, 164), (28, 156), (22, 142), (5, 138)], PLL, 2, .9); c.fill([(6, 158), (16, 161), (20, 154), (8, 148)], PLS, 1.6, .7); c.fill([(5, 138), (22, 142), (30, 150), (34, 138), (20, 132), (4, 131)], PLD, 1.6, .85); c.fill([(3, 130), (14, 132), (16, 118), (3, 118)], PLL, 1.6, .8); c.rect(33, 175, 46, 100, PLD, 2.5, .85); c.rect(-1, 114, 46, 100, PLD, 2.5, .8); c.facets(8.5, .10, 5); scratch(c, 30, 4, 2); c.line([(0, 170), (0, 103)], 1.2, LINE, .3, .9); c.line([(1.0, 168), (1.0, 115)], .5, PLS, .2, .7); gold(c, [(0, 139), (12, 137), (24, 141), (45, 149)], 1.4)
    for z in (128, 119.5): c.rect(39, z + 1.6, 46, z - 1.6, LINE); c.rect(39.5, z + 1.2, 46, z - 1.2, LE); studs(c, (41,), z, .6)
    V = [((180 - a)/2, NL(a)) for a in range(90, 183, 6)]; c.rect(-1, 180, 46, 169.2, SKIN); c.rect(-1, 171.5, 46, 169.2, SKS, .8, .8); c.rect(-1, 176, 46, 172, SKS, 1.2, .6); gold(c, [(x, z - 1.0) for x, z in V], 2.1); gold(c, [(-1, 114.4), (46, 114.4)], 1.5); c.put()
def key(x, y, w, h, sx=1, sy=1): return [(x + sx*w*p, y + sy*h*q) for p, q in ((-1, 1), (-1, -1), (1, -1), (1, .55), (-.25, .55), (-.25, -.3), (.42, -.3))]       # one Greek key
def main():
    torso_paint()
    # cape: x -44..44, y 0 shoulders .. 122 torn hem; folds follow the twelve columns of the mesh
    c = C("cape", (-44, 0, 44, 122), CG); grad(c, [(0, hx("#4a4845")), (.4, hx("#5b5955")), (1, hx("#6b6862"))]); w = 88/12
    for i in range(-6, 7):
        x = i*w
        if i % 2: c.fill([(x - .8, 12), (x + .8, 12), (x + 2.4, 124), (x - 2.8, 124)], CGL, 1.0, .9); c.fill([(x - .3, 30), (x + .3, 30), (x + .6, 118), (x - 1.3, 118)], hx("#b0aca1"), .5, .65)
        else: c.fill([(x - .9, 8), (x + .9, 8), (x + 2.6, 124), (x - 2.4, 124)], CGD, 1.0, .9)
    for k in range(4): y = 6 + k*9; q = [(x, y + 15*(1 - (x/(26 + 4*k))**2) - 6 - x*.12) for x in np.linspace(-26 - 4*k, 26 + 4*k, 25)]; c.line(q, 2.2, CGD, .8, .85 - .12*k); c.line(up(c, q, 2.2), 1.4, CGS, .7, .7 - .12*k)       # drapes below the neck
    c.facets(11, .07, 13); torn(c, -44, 44, 120, 9, 5); c.put()
    c = C("capein", (0, 0, 40, 122), CGD); grad(c, [(0, hx("#232222")), (1, hx("#3d3b39"))]); [c.rect(x, 5, x + 2.6, 124, hx("#1d1c1c"), 1.2, .8) for x in (3, 13, 23, 33)]; [c.rect(x, 25, x + 1.6, 124, hx("#54524e"), 1.0, .8) for x in (8, 18, 28, 38)]; c.put()
    c = C("roll", (0, 0, 10, 40), CG)
    for i, x in enumerate((1.2, 3.4, 5.4, 7.6, 9.4)): c.line([(x, -1), (x + .5*(-1)**i, 14), (x - .4, 28), (5 + (x - 5)*.6, 41)], 1.0, CGD, .3, .9); c.line([(x + .95, -1), (x + .95 + .5*(-1)**i, 14), (x + .5, 28), (5.5 + (x - 5)*.6, 41)], .55, CGS, .2, .85)
    c.put()
    # shoulder plates: x cm round the shoulder, y 0..45 dome, 50..72 second, 77..100 third
    c = C("guard", (-60, 0, 60, 100), PL)
    for y0, y1 in ((-2, 47), (49, 74), (76, 102)): c.rect(-61, y0, 61, y0 + (y1 - y0)*.3, LINE if y0 > 0 else PLD, 3, .85); c.rect(-38, y0 + (y1 - y0)*.3, 34, y0 + (y1 - y0)*.78, PLL, 4, .95); c.rect(-26, y0 + (y1 - y0)*.38, 14, y0 + (y1 - y0)*.62, PLS, 3, .9); c.rect(-16, y0 + (y1 - y0)*.42, 0, y0 + (y1 - y0)*.54, PLX, 2, .8); [c.rect(s*61, y0, s*46, y1, PLD, 4, .85) for s in (-1, 1)]
    c.facets(13, .10, 8); scratch(c, 40, 9, 3)
    for y in (41.6, 68.8, 96.4): gold(c, [(-61, y), (61, y)], 6.2)
    gold(c, [(-61, 3), (61, 3)], 3); [gold(c, [(s*57.5, 0), (s*57.5, 41)], 3.4) for s in (-1, 1)]; studs(c, (-48, 48), 32, 2.2); studs(c, (-44, 44), 59, 2.0); studs(c, (-42, 42), 86, 2.0); c.put()
    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9); c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85); c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)      # deltoid
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85); c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85); c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7); c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8); c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5)
    c.rect(-181, -3, 181, 6.5, SKD, 2, .55); c.facets(5.5, .055, 11); c.put()
    # bull: x along the head from the neck (-9) to the nose (19.8), y degrees from the top line (0) to the chin (180)
    c = C("bull", (-9, 0, 19.8, 180), PL); c.k = abs(c.kx); c.rect(-10, 110, 21, 181, PLD, 1.4, .9); c.rect(-10, -5, 21, 34, PLL, 1.0, .9); c.fill([(5, -5), (18, -5), (18, 26), (6, 30)], PLS, .8, .85); c.fill([(-6, 78), (1, 70), (4, 100), (-1, 126), (-6, 112)], PLL, .8, .95); c.fill([(-4, 84), (0, 80), (1, 98), (-3, 104)], PLS, .7, .8); c.fill([(8, 60), (14, 62), (14, 96), (7, 100)], PLL, .8, .8); c.rect(-6, -5, 14, 20, PLS, .8, .85)
    c.facets(3.2, .12, 41); gold(c, [(-7.6, -5), (-7.6, 185)], 1.5); c.line([(-9, 60), (-5, 50), (-2, 66)], .5, PLD, .3, .8); c.line([(4.6, 104), (3.6, 126), (1, 146)], .4, LINE, .15, .85); c.line([(6.4, 40), (8.4, 70), (12, 84)], .4, PLD, .2, .9)
    c.fill([(1.0, 44), (4.4, 40), (7.6, 58), (5.6, 72), (2, 70)], LINE, .12); P = [(2.4, 54), (4.8, 51), (6.6, 61), (4.4, 66)]; c.fill(P, GR); c.fill([(3.4, 56), (5, 54), (5.8, 60), (4.4, 62)], GRL, .1); GLOW.append((c, P, 0)); c.line([(.4, 42), (4.4, 36), (8, 54)], .6, PLX, .1, .95)
    c.fill([(14.6, 30), (21, 30), (21, 100), (16, 92)], PLD, .3, .8); c.fill([(15.8, 24), (18.6, 24), (18.6, 44), (16, 44)], PLS, .3, .8); c.ell(17.7, 62, .85, 13, LINE, .08); c.line([(16.5, 48), (18.6, 46), (19.2, 62)], .3, PLX, .06, .9); c.line([(7, 122), (12, 116), (19.8, 112)], .5, LINE, .1); c.line([(8, 114), (13, 108), (19.8, 104)], .3, PLS, .1, .8); c.put()
    c = C("horn", (0, 0, 10, 20), GOLD); grad(c, [(0, hx("#5e4227")), (.2, hx("#9a7443")), (.6, hx("#d9b27a")), (1, hx("#fff0cf"))]); [c.rect(x, -1, x + 1.6, 21, hx("#6a4a2b"), .7, .6) for x in (4.6,)]; [c.rect(x, 2, x + 1.0, 21, hx("#ffe9bd"), .5, .6) for x in (1.6, 8)]; [c.line([(-1, y), (11, y + .4)], .22, hx("#4a3320"), .08, .7) for y in (2.6, 4, 5.6, 7.4)]; gold(c, [(-1, .7), (11, .7)], 1.3); c.put()
    c = C("collar", (0, 0, 20, 8), PL); c.rect(-1, -1, 21, 2.4, PLD, .8, .9); c.rect(2, 2.6, 18, 5.6, PLL, .8, .9); c.facets(3, .1, 6); gold(c, [(-1, 7.2), (21, 7.2)], 1.5); c.put()
    # window in the gear: bronze cog, ghost light behind glass
    c = C("gear", (-1, -1, 1, 1), PLD); cog(c, 0, 0, .97, 10, GOLD); c.ell(0, 0, .66, .66, LINE); c.ell(0, 0, .61, .61, GOLD); c.ell(-.1, -.12, .52, .5, GL, .05); c.ell(0, 0, .53, .53, LINE); c.ell(0, 0, .49, .49, hx("#4fbf8c")); c.ell(0, 0, .38, .38, GR, .06); c.ell(-.03, -.04, .2, .22, GRL, .06)
    for i in range(6): t = i*math.pi/3; c.line([(.16*math.sin(t), .16*math.cos(t)), (.47*math.sin(t), .47*math.cos(t))], .05, hx("#2f8a66"), .01, .85)
    c.ell(-.2, -.26, .14, .08, hx("#ffffff"), .03, .9); GLOW.append((c, [(.49*math.sin(t/12*math.pi), .49*math.cos(t/12*math.pi)) for t in range(24)], 0)); c.put()
    c = C("brooch", (-1, -1, 1, 1), GD); c.ell(0, 0, 1.02, 1.02, LINE); c.ell(0, 0, .95, .95, GOLD); c.ell(-.15, -.2, .7, .6, GL, .15); c.ell(0, 0, .7, .7, GDD); c.ell(0, 0, .64, .64, GOLD); [c.line([(.22*math.sin(t*.785), .22*math.cos(t*.785)), (.62*math.sin(t*.785), .62*math.cos(t*.785))], .09, GDD, .01, .9) for t in range(8)]; c.ell(0, 0, .28, .28, GDD); c.ell(0, 0, .22, .22, GL); c.ell(-.05, -.07, .1, .1, GLL, .02); c.put()
    # buckle: glowing maze in a bronze ring
    c = C("buckle", (-1, -1, 1, 1), GD); c.ell(0, 0, 1.04, 1.04, GOLD); c.ell(-.2, -.3, .8, .7, GL, .12, .9); c.ell(0, 0, .85, .85, LINE); c.ell(0, 0, .81, .81, hx("#1f4035")); c.ell(-.1, -.2, .5, .4, hx("#34705a"), .2, .9)
    arc = lambda r, a, b: [(r*math.sin(math.radians(t)), -r*math.cos(math.radians(t))) for t in np.linspace(a, b, 24)]
    for r, G_ in ((.68, ((20, 160), (200, 340))), (.47, ((-62, 62), (100, 260))), (.27, ((40, 320),))): [glow(c, arc(r, a, b), .075) for a, b in G_]
    for a, r0, r1 in ((20, .47, .68), (160, .47, .68), (200, .47, .68), (340, .47, .68), (90, .27, .47), (270, .27, .47)): t = math.radians(a); glow(c, [(r0*math.sin(t), -r0*math.cos(t)), (r1*math.sin(t), -r1*math.cos(t))], .07)
    c.ell(0, 0, .1, .1, GRL); GLOW.append((c, arc(.1, 0, 360), 0)); c.put()
    # helmet: x 0 front .. 180 back, y down from 206.6 to 163
    c = C("helm", (0, 206.6, 180, 163), PL); c.k = abs(c.ky); c.fill([(20, 204), (120, 204), (112, 194), (30, 194)], PLL, 2, .95); c.fill([(36, 202.6), (86, 202.6), (78, 197), (44, 197)], PLS, 1.4, .95); c.fill([(48, 201.6), (72, 201.6), (68, 199), (52, 199)], PLX, .8, .85); c.fill([(120, 202), (165, 202), (160, 193), (124, 193)], PLL, 1.6, .8); c.rect(-1, 190.4, 181, 187, PLD, 1.4, .8); c.facets(6.5, .10, 21); scratch(c, 40, 3, 7, 0, 180, 206, 189)
    gold(c, [(-1, 204.6), (14, 203.4), (14, 196)], .9); gold(c, [(181, 204.6), (166, 203.4), (168, 188), (181, 187)], .9)
    pk = lambda a: 192.0 + 6.4*max(0, 1 - a/50); lo = lambda a: 188.4 - max(0, 1 - a/25); Q = np.linspace(0, 80, 21); c.fill([(a, pk(a)) for a in Q] + [(a, lo(a)) for a in Q[::-1]], PL); c.fill([(4, 196), (40, 192), (70, 191.2), (70, 189.8), (4, 191)], PLL, .4, .95); c.fill([(6, 195), (30, 192.4), (30, 191.4), (6, 192.4)], PLS, .3, .9); c.line([(0, 198), (0, 187)], 1.2, PLX, .2, .9); gold(c, [(a, pk(a) - .5) for a in Q], 1.0); gold(c, [(a, lo(a) + .5) for a in Q], 1.0)
    c.rect(92, 188.6, 181, 163, PL); c.rect(92, 187, 181, 179, PLL, 1.6, .9); c.rect(110, 185.6, 160, 181, PLS, 1.4, .8); c.rect(92, 176.4, 181, 172.6, PLD, 1, .8); gold(c, [(92, 188.6), (181, 188.6)], .9); gold(c, [(92, 171.6), (181, 171.6)], 1.7); gold(c, [(94.6, 189), (94.6, 170)], .9)
    cu = lambda y, z: (180*(.06 + .42*(y + 14.5)/14.5), z); c.fill([(-1, 187.0), (90, 187.0), (90, 160), (-1, 160)], PL); c.fill([cu(-14, 178), cu(-4, 183), cu(-3, 175), cu(-12, 168)], PLL, 1.2, .95); c.fill([cu(-12.4, 177), cu(-7, 180), cu(-7, 175), cu(-12, 171)], PLS, 1.0, .9); c.facets(5, .08, 25); scratch(c, 16, 3, 8, 6, 84, 186, 165)
    E = [(-13.4, 189.5), (-11.4, 183), (-15.0, 178.6), (-14.8, 171), (-13.4, 163.5), (-8.4, 163.5), (-3, 171), (-.6, 178.6), (0, 183), (-.5, 189.5)]; q = (-7.6, 177); gold(c, [cu(q[0] + (y - q[0])*.93, q[1] + (z - q[1])*.955) for y, z in E], 1.25); c.put()
    # crest: x along the arc, y 0 outer edge .. 1 shell: stiff dark hair in a bronze holder
    c = C("crest", (0, 0, 40, 20), hx("#6d5340")); grad(c, [(0, hx("#c09a72")), (.3, hx("#8f6d50")), (.75, hx("#54402f")), (1, hx("#36281e"))]); r = random.Random(4)
    for i in range(46): x = i*.9 + r.uniform(-.2, .2); c.line([(x, 17), (x + r.uniform(-.3, .3), -1)], r.uniform(.15, .4), r.choice((hx("#33251b"), hx("#33251b"), hx("#d8b488"), hx("#a98561"))), .04, .75)
    for i in range(1, 10): x = i*40/9; c.fill([(x - .55, -1), (x + .55, -1), (x, 9 + 3*r.random())], hx("#1d1510"), .08, .95)
    c.rect(-1, 16, 41, 21, PLD); gold(c, [(-1, 16.7), (41, 16.7)], 1.5); gold(c, [(-1, 19.5), (41, 19.5)], .9); c.put()
    # torn grey cloth under the straps
    c = C("cloth", (-40, 0, 40, 42), CG); grad(c, [(0, hx("#2c2b2a")), (.5, hx("#474542")), (1, hx("#6d6a64"))]); cloth_(c, np.arange(-40, 41, 5.0), 6, 43, 5, 1, 9); c.facets(6, .07, 13); torn(c, -40, 40, 41, 4.6, 7); c.put()
    # one leather strap 5 x 34 with a bronze diamond at the tip
    c = C("strap", (-3, 0, 3, 34), LE); grad(c, [(0, LED), (.25, LE), (.8, hx("#6b4935")), (1, LEL)]); c.rect(-1.7, 5, .4, 33, LEL, .6, .85); c.rect(-1.2, 12, -.4, 31, LES, .4, .7); c.facets(3.4, .10, 4); r = random.Random(3); [c.line([(x, y), (x + .3, y + 3)], .1, LED, .02, .7) for x, y in ((r.uniform(-1.8, 1.8), r.uniform(4, 28)) for _ in range(16))]; [c.line([(s*2.8, -1), (s*2.8, 35)], .6, LINE) for s in (-1, 1)]; [c.line([(s*2.2, -1), (s*2.2, 31)], .3, LES, .04, .95) for s in (-1, 1)]
    q = [(-1.35, 27.6), (0, 25.4), (1.35, 27.6), (0, 29.8)]; c.fill([(x*1.4, 27.6 + (z - 27.6)*1.4) for x, z in q], LINE, .05, .9); c.fill(q, GOLD); c.fill([q[0], q[1], (0, 27.6)], GLL); c.fill([q[1], q[2], (0, 27.6)], GL); c.fill([q[2], q[3], (0, 27.6)], GD); gold(c, [(-3.4, 30.8), (0, 33.2), (3.4, 30.8)], .8); c.put()
    C("dark", (0, 0, 1, 1), hx("#221c18")).put(); C("clothin", (0, 0, 1, 1), hx("#262524")).put()
    # waist: y below z 118: leather edge, belt 8..18
    for isl in ("waist", "waistb"):
        c = C(isl, (-39, 0, 39, 21), LED); kx = c.ky/c.kx; c.k = abs(c.ky); c.rect(-40, 3.4, 40, 7, LE, .5, .9); gold(c, [(-40, 3.3), (40, 3.3)], 1.1); c.rect(-40, 7.4, 40, 21, LINE); c.rect(-40, 7.8, 40, 18.2, LE); c.rect(-40, 9.6, 40, 12, LES, .8, .8); c.rect(-40, 14.6, 40, 17, LED, .6, .9); c.facets(4.5, .1, 6); gold(c, [(-40, 8.4), (40, 8.4)], 1.2); gold(c, [(-40, 17.5), (40, 17.5)], 1.2)
        if isl == "waistb": studs(c, range(-36, 37, 8), 13, 1.1, kx)
        else:
            studs(c, [s*x for s in (-1, 1) for x in (24, 31, 37)], 13, 1.1, kx)
            for s in (-1, 1): c.rect(s*16.5 - 3.2, 9.8, s*16.5 + 3.2, 16.2, LINE); c.rect(s*16.5 - 2.7, 10.3, s*16.5 + 2.7, 15.7, GOLD); c.line(key(s*16.5, 13, 1.7, 1.7, s), .5, GDD); c.line([(s*16.5 - 2.7, 10.5), (s*16.5 + 2.7, 10.5)], .4, GLL)
            c.ell(0, 13, 9, 7.4, LINE); c.ell(0, 13, 8, 6.4, GOLD); c.ell(0, 13, 6.2, 5, GRD); c.line([(4.4*math.cos(t/8*math.pi), 13 + 3.5*math.sin(t/8*math.pi)) for t in range(17)], 1.0, GR)
        c.put()
    # trousers: dark grey cloth, folds round the knee, brown cuff
    c = C("leg", (-180, 98, 180, 36), hx("#454440")); c.k = abs(c.ky); grad(c, [(0, hx("#262524")), (.35, hx("#474642")), (.8, hx("#54524d")), (1, hx("#403f3b"))]); r = random.Random(12); [c.fill([(s*181, 99), (s*110, 99), (s*124, 35), (s*181, 35)], CGD, 3, .8) for s in (-1, 1)]
    for i in range(26): x, z, l, d = r.uniform(-170, 170), r.uniform(47, 82), r.uniform(28, 60), r.uniform(-5, 5); q = [(x - l, z + d), (x, z - 1.4), (x + l, z - d*.6)]; c.line(q, 1.3, CGD, .5, .8); c.line(up(c, q, 1.3), .8, hx("#87847b"), .35, .75)
    c.line([(90, 98), (92, 46)], .4, CGD, .1, .9); c.line([(-90, 98), (-92, 46)], .4, CGD, .1, .9); c.facets(6.5, .06, 17); c.rect(-181, 45, 181, 35, LINE); c.rect(-181, 44.4, 181, 35, LE); c.rect(-181, 43.4, 181, 41, LEL, .6, .8); c.put()
    # greave: x degrees, 0 front, y = height; open at the back with straps
    c = C("shin", (-180, 49, 180, 12), PL); c.k = abs(c.ky); [c.rect(s*120, 50, s*78, 11, PLD, 1.6, .85) for s in (-1, 1)]; c.fill([(-52, 46), (-4, 46), (-4, 16), (-36, 16)], PLL, 1.4, .95); c.fill([(-34, 43), (-6, 45), (-6, 20), (-20, 19)], PLS, 1.2, .95); c.fill([(-22, 41), (-10, 42), (-10, 28), (-16, 27)], PLX, .9, .7); c.fill([(14, 44), (52, 42), (40, 20), (12, 18)], PLL, 1.4, .8); c.facets(6, .09, 19); scratch(c, 30, 4, 9, -95, 95, 46, 16)
    for s in (-1, 1): q = [(s*98, 43), (s*66, 39), (s*50, 30), (s*42, 18)]; c.line(q, .7, LINE, .15, .9); c.line([(x - s*5, z) for x, z in q], .4, PLS, .15, .85)
    c.line([(3, 50), (3, 12)], .8, LINE, .2, .7); c.line([(0, 50), (0, 12)], .7, PLX, .12, .95)
    for s in (-1, 1): c.rect(s*181, 50, s*106, 11, LINE); c.rect(s*181, 50, s*108, 11, hx("#4a4239")); c.rect(s*175, 50, s*140, 11, PLL, 1.5, .8); gold(c, [(s*103, 50), (s*103, 11)], 1.7)
    for z in (40, 20): c.rect(100, z + 2.1, 181, z - 2.1, LINE); c.rect(-181, z + 2.1, -100, z - 2.1, LINE); [(c.rect(s*181, z + 1.7, s*101, z - 1.7, LE), c.rect(s*181, z + 1.4, s*101, z + .4, LES, .2, .9)) for s in (-1, 1)]; [(c.rect(s*150 - 11, z + 2.4, s*150 + 11, z - 2.4, LINE), c.rect(s*150 - 9, z + 2, s*150 + 9, z - 2, GOLD), c.rect(s*150 - 4, z + 1, s*150 + 4, z - 1, LED)) for s in (1,)]
    for s in (-1, 1): [(c.line([(s*104, a), (s*180, (a + b)/2), (s*256, b)], 3.4, LINE), c.line([(s*104, a), (s*180, (a + b)/2), (s*256, b)], 2.6, LE), c.line([(s*104, a + .5), (s*180, (a + b)/2 + .5), (s*256, b + .5)], .7, LES, .1, .9)) for a, b in ((35, 25), (25, 35))]
    gold(c, [(-181, 43.4), (-60, 43.6), (0, 46.6), (60, 43.6), (181, 43.4)], 1.9); c.rect(-181, 13, 181, 11, GD); gold(c, [(-181, 15.4), (-40, 15.2), (0, 13.1), (40, 15.2), (181, 15.4)], 2.0); c.put()
    # knee plate with the bull
    c = C("knee", (-10, 0, 10, 14), PL); c.ell(0, 5, 8, 5, PLL, 1.2, .9); c.ell(-3, 3.4, 3.4, 1.8, PLS, .8, .9); c.rect(-11, 11, 11, 15, PLD, 1.2, .8); c.facets(4, .09, 43); gold(c, [(9.0*math.cos(t/16*math.pi), 7 + 6.2*math.sin(t/16*math.pi)) for t in range(34)], 1.3); kx = .85
    N = lambda P: [(x*.86, 8 + (y - 7)*.82) for x, y in P]; F = [(0, 3.9), (2.0, 4.2), (4.0, 5.2), (2.2, 6.2), (1.5, 9.2), (1.2, 11.4), (0, 11.9)]; F = F + [(-x, y) for x, y in F[::-1]]; F = N(F); c.fill([(x*1.16, 7.8 + (y - 7.8)*1.1) for x, y in F], LINE, .06); c.fill(F, hx("#8d7a66")); c.fill(N([(-1.4, 4.4), (.2, 4.4), (.2, 10.4), (-.9, 10.4)]), PLX, .2, .9); c.fill(N([(.7, 4.6), (3.4, 5.2), (1.4, 6.4), (1.1, 11.4)]), PL, .3, .7)
    for s in (-1, 1): q = N([(s*1.7, 4.4), (s*4.0, 4.1), (s*5.2, 3.0), (s*4.9, 1.8)]); c.line(q, 1.25, LINE); c.line(q, .8, GOLD); c.line(up(c, q, .15), .3, GLL); c.ell(s*1.08, 7.43, .5, .3, LINE); c.ell(s*.6, 11.28, .3, .3, LINE)
    c.put()
    # fore arm: skin 31..35, guard 33..58, wrist in leather; strapped on the inside
    c = C("fore", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky); kx = abs(c.ky/c.kx); [c.rect(s*181, 30, s*125, 36, SKS, 1, .7) for s in (-1, 1)]; top = [(d, 35.6 - 3.5*math.exp(-(d/50)**2)) for d in range(-184, 185, 8)]; c.line(up(c, top, .6), 1.2, SKD, .5, .8); Q = top + [(184, 63), (-184, 63)]; c.fill(Q, PL); c.fill([(-104, 38), (0, 34), (104, 38), (100, 57), (-100, 57)], hx("#33302b")); c.fill([(-16, 34), (-2, 33), (-2, 56), (-14, 56)], PLS, .8, .9); c.fill([(2, 33), (14, 34), (14, 56), (2, 56)], PLD, .8, .6); c.facets(5, .09, 23)
    for s in (-1, 1): c.fill([(s*18, 37.6), (s*92, 39.2), (s*88, 54.8), (s*18, 54.8)], LINE, .2); c.fill([(s*20, 38.2), (s*90, 39.8), (s*86, 54.2), (s*20, 54.2)], hx("#22382f")); c.fill([(s*24, 39), (s*80, 41), (s*60, 45), (s*24, 46)], hx("#3a5a4b"), .8, .8); [glow(c, key(s*55, y, 22, 2.5, s, -1), .72) for y in (43.3, 50.4)]
    c.line([(0, 32), (0, 57)], .6, PLX, .12, .95)
    for s in (-1, 1):
        c.fill([(s*184, 36), (s*112, 36), (s*112, 57.6), (s*184, 57.6)], LINE); c.fill([(s*184, 36.3), (s*115, 36.3), (s*115, 57.4), (s*184, 57.4)], LED); gold(c, [(s*110, 35.6), (s*110, 57)], 1.3)
        for y in (39.4, 44.2, 49, 53.8): c.line([(s*113, y - 1.2), (s*184, y + 1.2)], 2.9, LINE); c.line([(s*113, y - 1.2), (s*184, y + 1.2)], 2.2, LE); c.line([(s*113, y - 1.7), (s*184, y + .7)], .6, LES, .1, .9)
    c.rect(-181, 57.6, 181, 63, LE); c.rect(-181, 58, 181, 59.4, LED, .3, .9); c.rect(-60, 58.8, 60, 63, LINE); c.rect(-54, 59.4, 54, 63, PLL); c.rect(-30, 60, 10, 63, PLS, .4, .8); gold(c, [(-55, 63), (-55, 59.4), (55, 59.4), (55, 63)], .7); gold(c, up(c, top, -1.1), 2.1); gold(c, [(-184, 56.5), (184, 56.5)], 2.0); c.put()
    # fist: x 0 back of the hand, 90 knuckles, 180 palm; fingerless leather glove, bare finger tips
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky); c.rect(150, -6, 215, 6, SKS, .8, .5); c.facets(2.6, .05, 29); c.rect(-9, -6, 124, 6, LE); c.rect(20, -6, 60, 6, LEL, .8, .9); c.rect(232, -6, 370, 6, LE); c.rect(255, -6, 330, 6, LED, .8, .7); c.rect(228, -6, 240, 6, LINE, .12, .9)
    for x in ((-10, 34), (326, 370)): c.rect(x[0], -4.6, x[1], 4.6, LINE); c.rect(x[0], -4.1, x[1], 4.1, PLL); c.rect(x[0], -2.6, x[1], .6, PLS, .5, .85); [gold(c, [(x[0], y), (x[1], y)], .5) for y in (-3.9, 3.9)]
    gold(c, [(33, -4.2), (33, 4.2)], .7); gold(c, [(327, -4.2), (327, 4.2)], .7)
    for y in (-2.7, .15, 2.9): c.line([(50, y), (232, y)], .36, hx("#5f3424"), .04, .95); c.line([(50, y), (124, y)], .4, LINE, .04)
    c.rect(119, -6, 125, 6, LINE); c.rect(114, -6, 119, 6, LES, .05, .9); c.line([(160, -6), (160, 6)], .22, SKD, .1, .8)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(140, y, 11, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7); q = [(56, y), (72, y - .85), (88, y), (72, y + .85)]; c.fill([(72 + (a - 72)*1.35, y + (b - y)*1.35) for a, b in q], LINE); c.fill(q, GOLD); c.fill([q[0], q[1], (72, y)], GLL); c.fill([q[2], q[3], (72, y)], GD)
    c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.0, 7, 6.3, SKS, .15, .9); c.ell(1.6, 7, 1, .9, SKL, .15, .9); c.rect(-1, -1, 7, 4.6, LE); c.rect(1, 0, 2.6, 4, LEL, .4, .9); c.rect(-1, 4.0, 7, 4.4, LES, .05); c.rect(-1, 4.5, 7, 4.8, LINE); c.put()
    c = C("foot", (0, 0, 36, 10), SKIN); c.rect(-1, 5.5, 37, 8.6, SKS, .9, .85); c.rect(20, -1, 37, 3, SKL, 1, .7); c.rect(-1, -1, 14, 9, SKS, 1.5, .5); c.facets(4, .05, 37)
    for y, x0 in ((1.6, 30.5), (3.8, 30.6), (5.6, 30.0), (7.0, 29.4)): c.line([(x0, y), (37, y)], .3, SKD, .05, .95); c.ell(34.6, y - .9, .8, .5, hx("#f3d6b4"), .1, .9)
    c.fill([(10, -1), (19, -1), (17, 3.6), (10, 4.2)], LINE, .05); c.fill([(10, -1), (18.4, -1), (16.5, 3.2), (10, 3.7)], PLL); c.fill([(12, -1), (16, -1), (15, 1.6), (12, 2)], PLS, .3)       # small plate on the instep
    for P in ([(25, -1), (26, 4), (28.5, 9)], [(19.5, -1), (21, 4), (22, 9)], [(12, 3), (13.5, 5), (18, 9)], [(-1, 4), (8, 3.4), (13, 5)], [(5, 9), (8, 5), (10, 2)]): c.line(P, 3.3, LINE, .1, .85); c.line(P, 2.6, LE); c.line([(x - .6, y) for x, y in P], .7, LES, .1, .9)
    c.rect(-1, 8.15, 37, 12, LINE); c.rect(-1, 8.35, 37, 9.1, LEL); c.rect(-1, 8.35, 37, 8.6, LES); c.rect(-1, 9.2, 37, 12, LED); c.put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g2.png")); g = Image.new("L", (1024*S, 1024*S)); d = ImageDraw.Draw(g)
    for c, P, w in GLOW:
        x, y, *_ = ISL[c.isl]; q = [((x - PAD)*S + p[0], (y - PAD)*S + p[1]) for p in map(c.px, P)]
        if w: d.line(q, fill=255, width=max(1, round(w*c.k)), joint="curve")
        else: d.polygon(q, fill=255)
    g.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)).convert("RGB").save(os.path.join(HERE, "warrior_g2_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
