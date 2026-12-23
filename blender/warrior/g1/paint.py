"""Paints warrior_g1.png and its glow. Canvas code and all bare skin from g0/paint.py."""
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
GOLD, GD, GL, GDD, GLL = hx("#b98f49"), hx("#80592a"), hx("#e3bf74"), hx("#553718"), hx("#fbe9b4"); TE, TED, TEL = hx("#3f6f72"), hx("#23474e"), hx("#6fa5a2"); SEA, SEAD, SEAL, FOAM = hx("#2f6f92"), hx("#1c4663"), hx("#4fa3b5"), hx("#dff5f0"); GLOW = []
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(GOLD, np.uint8)
def grad(c, st):       # vertical colour run: (share of the height, colour)
    H = c.im.size[1]; y = np.linspace(0, 1, H); a = np.stack([np.interp(y, [s[0] for s in st], [s[1][k] for s in st]) for k in range(3)], 1); c.im = Image.fromarray(np.repeat(a[:, None], c.im.size[0], 1).astype(np.uint8))
def up(c, P, d): return [(x, y - d*(1 if c.ky > 0 else -1)) for x, y in P]
def gold(c, P, w): c.line(P, w*1.35 + .3, LINE, .08, .85); c.line(P, w, GOLD); c.line(up(c, P, -w*.3), w*.35, GD, .05, .9); c.line(up(c, P, w*.22), w*.3, GL, .05, .95)
def closed(P): return list(P) + [P[0], P[1]]
def enamel(c, P, w=.9): c.fill(P, TED); q = [sum(p[k] for p in P)/len(P) for k in (0, 1)]; c.fill([(q[0] + (x - q[0])*.86, q[1] + (y - q[1])*.86) for x, y in P], TE, .7); c.fill([(q[0] + (x - q[0])*.55, q[1] + (y - q[1])*.55) for x, y in up(c, P, 1)], TEL, 1.3, .55); gold(c, closed(P), w)
def curl(c, x, y, r, sx=1, w=.5, col=None):       # one breaking wave: foot, back, crest rolling in
    a = abs(c.ky/c.kx); d = 1 if c.ky > 0 else -1; T = [(-1.7, .95), (-1.35, .8), (-1.12, .35)] + [(-(1 - t*.056)*math.cos(t*.42), -(1 - t*.056)*math.sin(t*.42)) for t in range(14)]; P = [(x + sx*r*p*a, y + d*r*q) for p, q in T]
    c.line(P, w, col, .03, .95) if col else gold(c, P, w)
def stone(c, x, y, rx, ry):       # painted aqua gem with a gold setting
    f = lambda k: [(x, y - ry*k), (x + rx*k, y), (x, y + ry*k), (x - rx*k, y)]; c.fill(f(1.25), LINE); c.fill(f(1.12), GOLD); q = f(.8); c.fill(q, hx("#3cc3dc")); c.fill([q[0], (x, y), q[3]], hx("#d6fbff")); c.fill([q[2], (x, y), q[1]], hx("#1a82ac")); GLOW.append((c, q))
def studs(c, xs, y, r, kx=1):
    for x in xs: c.ell(x, y, r*1.35*kx, r*1.35, LINE, .05, .9); c.ell(x, y, r*kx, r, GOLD); c.ell(x - r*.25*kx, y - r*.3*(1 if c.ky > 0 else -1), r*.5*kx, r*.45, GLL, .05)
def foam(c, x0, x1, y, h, seed, curls=True):       # y: the hem, h: height of the wave above it (units, y down)
    r = random.Random(seed); p = h*1.15; a = abs(c.ky/c.kx); n = int((x1 - x0)/(p*a)) + 2
    for k, (col, lite, dy) in enumerate(((SEAD, SEAL, h*1.0), (hx("#3a8fa6"), hx("#9bd8d6"), h*.62), (hx("#5fb6bd"), FOAM, h*.25))):
        P = []
        for i in range(-1, n + 1): x = x0 + (i + .5*(k % 2))*p*a; P += [(x + p*a*q, y - dy - h*.34*(1 - abs(2*q - 1))**1.5*(1 if (i + k) % 2 else .7)) for q in (0, .2, .4, .5, .6, .8)]
        c.fill(P + [(x1 + 9, y + h), (x0 - 9, y + h)], col, .12, .92); c.line(P, h*.07, lite, .05, .9)
        if curls and k < 2:
            for i in range(0, n, 2): curl(c, x0 + (i + .5*(k % 2) + .62)*p*a, y - dy + h*.02, h*.2, 1, h*.05, FOAM)
    for i in range(int(n*26)): q = r.random(); s = h*r.uniform(.025, .085)*(1 - .5*q); c.ell(r.uniform(x0, x1), y + h*.12 - h*.62*q*q, s*a, s, FOAM if r.random() < .75 else hx("#a8dedb"), .04, .95)
    for i in range(n*3): s = h*r.uniform(.02, .045); c.ell(r.uniform(x0, x1), y - h*r.uniform(1, 1.7), s*a, s, hx("#bfe8e6"), .04, .8)
def torso_paint():
    X = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x)))); T = lambda P: [(X(*p), p[1]) for p in P]; mir = lambda P: [(-x, z) for x, z in P]; idt = lambda P: P
    c = C("tfront", (-45, ZT, 45, ZB), GOLD); c.rect(-46, 140, 46, 100, GD, 6, .35)
    for M in (idt, mir):
        c.fill(M([(46, 175), (46, 100), (35, 100), (38, 135), (41, 160)]), GD, 2.5, .9)
        c.fill(M(T([(2, 160), (13, 163), (24, 159), (25, 148), (14, 142), (3, 145)])), GL, 2, .75); c.fill(M(T([(5, 158), (14, 160), (19, 155), (10, 151)])), GLL, 1.6, .7)       # chest plate
        c.fill(M(T([(0, 145), (3, 142.4), (13, 139.2), (24, 142), (29, 150), (30, 143), (24, 137), (12, 134.6), (0, 138)])), GDD, .8, .8)
        for z, h in ((131, 5.6), (123.5, 5.4), (116, 5.0)):       # belly: three rows of plates with enamel between
            c.fill(M(T([(0, z + 4.6), (11.8, z + 4.4), (11.2, z - 4), (0, z - 4.2)])), TED, .25); P = T([(1.0, z + h*.62), (7.6, z + h*.7), (10.4, z + 1), (9.4, z - h*.5), (2, z - h*.6), (1.0, z - 1)]); c.fill(M(P), GD); c.fill(M([(x*.96 + .15, y + .35) for x, y in P]), GOLD, .15); c.fill(M(T([(1.8, z + h*.5), (7.2, z + h*.56), (9, z + 1), (4, z - .4)])), GL, .5, .9); c.fill(M(T([(2.4, z + h*.42), (6.4, z + h*.46), (5.6, z + 1.3)])), GLL, .4, .7)
    c.facets(8.5, .15, 3)
    for M, s in ((idt, 1), (mir, -1)):
        enamel(c, M(T([(14, 133), (21, 135.5), (25, 139), (24.4, 128), (22.6, 114.5), (15, 114.5), (13.4, 122)])), 1.0); curl(c, s*X(19, 124), 124.6, 3.0, s, .75); curl(c, s*X(18.6, 118), 118.2, 1.7, -s, .6); curl(c, s*X(20.4, 131), 131.2, 1.8, s, .6)
        P = T([(0, 141.4), (3, 141), (13, 137.6), (24, 140.6), (29.5, 148)]); gold(c, M(P), 1.2)       # ridge under the chest
        curl(c, s*X(15, 151), 150.6, 2.2, s, .55)
        c.line(M(T([(24, 163), (26.5, 154), (28, 147)])), .5, GDD, .1, .8)
        # palmette in the middle of the chest
        for (x, z, k) in ((8.6, 156.6, 1.1), (6.8, 152.4, .9)): c.fill(M([(0, 146), (x*.5, z - 4.6), (x, z), (x*.42, z - 1.6)]), LINE, .1, .9); c.fill(M([(0, 147), (x*.5, z - 4.0), (x*.93, z - .4), (x*.42, z - 2.0)]), GL); c.fill(M([(0, 147), (x*.5, z - 4.0), (x*.93, z - .4), (x*.5, z - 3.2)]), GD, .1, .8)
    c.fill([(0, 158.4), (2.5, 152), (0, 140.8), (-2.5, 152)], LINE); c.fill([(0, 157.6), (1.9, 152), (0, 142), (-1.9, 152)], GOLD); c.fill([(0, 157.6), (0, 142), (-1.9, 152)], GLL); c.rect(-46, 114.6, 46, 100, GDD, 1.2, .8); gold(c, [(-46, 113.6), (46, 113.6)], 1.3)
    V = [(a/2, NL(a)) for a in range(-92, 93, 4)]; c.fill(V + [(46, 180), (-46, 180)], SKIN); c.fill([(x, z + .2) for x, z in V] + [(46, 170.6), (22, 170), (8, 165.4), (0, 164.6), (-8, 165.4), (-22, 170), (-46, 170.6)], SKS, .9, .9); c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 165), (-1.5, 165)], SKL, .8, .5)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 165)], .7, SKD, .4, .7)
    b = [(x, z - 2.4) for x, z in V]; c.line(b, 3.4, TE); c.line(up(c, b, -.8), .8, TED, .2, .8); gold(c, [(x, z - 4.4) for x, z in V], .9); gold(c, [(x, z - .7) for x, z in V], 1.5); c.put()
    c = C("tback", (0, ZT, 45, ZB), GOLD); c.fill([(2, 160), (18, 164), (28, 156), (22, 142), (5, 138)], GL, 2, .7); c.fill([(5, 138), (22, 142), (30, 150), (34, 138), (20, 132), (4, 131)], GD, 1.6, .8); c.rect(33, 175, 46, 100, GD, 2.5, .9); c.rect(-1, 113, 46, 100, GD, 2.5, .8); c.facets(8.5, .15, 5); gold(c, [(0, 170), (0, 103)], 1.2); gold(c, [(0, 139), (12, 137), (24, 141), (45, 148)], 1.1); V = [((180 - a)/2, NL(a)) for a in range(90, 183, 6)]; c.rect(-1, 180, 46, 169.2, SKIN); c.rect(-1, 171.5, 46, 169.2, SKS, .8, .8); c.rect(-1, 176, 46, 172, SKS, 1.2, .6); gold(c, [(x, z - .7) for x, z in V], 1.5); gold(c, [(-1, 113.6), (46, 113.6)], 1.3); c.put()
def main():
    torso_paint()
    # cape: x -44..44, y 0 shoulders .. 122 torn hem; folds follow the twelve columns of the mesh
    c = C("cape", (-44, 0, 44, 122), SEA); grad(c, [(0, hx("#24557a")), (.35, hx("#2d6d8f")), (.7, hx("#348897")), (1, hx("#419d9f"))]); w = 88/12
    for i in range(-6, 7):
        x = i*w; odd = i % 2
        if odd: c.fill([(x - .6, 14), (x + .6, 14), (x + 2.2, 124), (x - 2.6, 124)], SEAL, 1.0, .75); c.fill([(x - .3, 34), (x + .2, 34), (x + .3, 118), (x - 1.0, 118)], hx("#86c9cd"), .5, .5)
        else: c.fill([(x - .8, 10), (x + .8, 10), (x + 2.4, 124), (x - 2.2, 124)], SEAD, 1.0, .8)
    for k in range(3): y = 5 + k*7.5; q = [(x, y + 11*(1 - (x/(24 + 3*k))**2) - 6) for x in np.linspace(-24 - 3*k, 24 + 3*k, 25)]; c.line(q, 1.7, SEAD, .7, .6 - .15*k); c.line(up(c, q, 1.7), 1.0, SEAL, .7, .45 - .12*k)       # drapes below the neck
    c.facets(11, .085, 13); foam(c, -44, 44, 119, 19, 5)
    for s in (-1, 1): gold(c, [(s*43.1, -2), (s*43.1, 124)], 1.3); curl(c, s*33, 82, 4.6, -s, 1.0); curl(c, s*38, 72, 2.8, -s, .8)
    gold(c, [(-46, 1.3), (46, 1.3)], 1.6); c.put(); c = C("capein", (0, 0, 40, 122), SEAD); grad(c, [(0, hx("#173a52")), (1, hx("#28606f"))]); [c.rect(x, 5, x + 2.6, 124, hx("#122f44"), 1.2, .8) for x in (3, 13, 23, 33)]; c.rect(-1, 115, 41, 124, hx("#8cc8c8"), 1.6, .8); c.put()
    # shoulder plates: x cm round the shoulder, y 0..45 dome, 50..72 second, 77..100 third
    c = C("guard", (-60, 0, 60, 100), GOLD)
    for y0, y1 in ((-2, 47), (49, 74), (76, 102)): c.rect(-61, y0, 61, y0 + (y1 - y0)*.3, GDD if y0 > 0 else GD, 3, .85); c.rect(-34, y0 + (y1 - y0)*.35, 30, y0 + (y1 - y0)*.75, GL, 4, .85); c.rect(-20, y0 + (y1 - y0)*.42, 8, y0 + (y1 - y0)*.62, GLL, 3, .8); [c.rect(s*61, y0, s*44, y1, GD, 4, .9) for s in (-1, 1)]
    c.facets(13, .15, 8); enamel(c, [(-40, 12), (-18, 8), (0, 6.5), (18, 8), (40, 12), (36, 32), (0, 36), (-36, 32)], 2.0)
    for s in (-1, 1): curl(c, s*13, 22, 8, -s, 1.7); curl(c, s*29, 21, 5, -s, 1.4)
    for y, y1 in ((42.6, 45), (69.5, 72.4), (97, 100)): gold(c, [(-61, y), (61, y)], 3.6)
    studs(c, (-50, -32, 32, 50), 62, 1.9); studs(c, (-50, -32, 32, 50), 88, 1.9); c.line([(0, 52), (0, 66)], .8, GD, .2); c.line([(0, 79), (0, 93)], .8, GD, .2); c.put()
    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9); c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85); c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)      # deltoid
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85); c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85); c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7); c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8); c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5)
    c.rect(-181, -3, 181, 6.5, SKD, 2, .55); c.facets(5.5, .055, 11); c.put()
    # boar: x 0 under the chin .. 1 brow line, y 0 neck .. 1 snout
    c = C("boar", (0, 0, 15, 9.4), GOLD); c.rect(-1, -1, 5, 11, GD, 1.4, .95); c.rect(10.5, -1, 16, 7, GL, 1.1, .85); c.facets(2.4, .16, 41); [c.fill([(x, 0), (x + 1.3, 0), (x + .4, 2.3)], GDD, .08, .8) for x in (2, 4.6, 7.2, 9.8, 12.4)]; c.rect(-1, -1, 16, .5, GDD, .4, .8)
    c.fill([(8.4, 3.2), (13, 4.4), (12.4, 5.2), (8.4, 4.8)], LINE, .08); c.fill([(9.2, 3.8), (12, 4.6), (10.4, 4.9), (9.2, 4.6)], hx("#6fe6f2")); GLOW.append((c, [(9.2, 3.8), (12, 4.6), (10.4, 4.9), (9.2, 4.6)])); c.line([(8, 2.7), (13.4, 3.9)], .45, GLL, .06); c.line([(3.4, 4.4), (4.4, 9)], .35, LINE, .05); [c.line([(9, y), (15, y - .3)], .18, GDD, .05, .8) for y in (6.0, 6.8, 7.5)]; c.rect(-1, 8.6, 16, 11, GDD); c.ell(8.6, 9.1, 1.0, .35, LINE); c.put()
    c = C("rim", (0, 0, 9, 7.4), GOLD); c.rect(-1, -1, 7, 2, GL, .8, .9); c.rect(-1, 5.4, 7, 9, GD, .8, .9); c.rect(6.9, -1, 10, 9, hx("#e9dfc0")); c.rect(6.9, 5, 10, 9, hx("#a58c5e"), .6); c.put()
    # cut gem
    c = C("gem", (-1, -1, 1, 1), GOLD); c.fill([(-1.4, 0), (0, -1.4), (0, 0)], GLL); c.fill([(1.4, 0), (0, -1.4), (0, 0)], GL); c.fill([(1.4, 0), (0, 1.4), (0, 0)], GD); O = [(0, -.66), (.66, 0), (0, .66), (-.66, 0)]; c.fill([(x*1.14, y*1.14) for x, y in O], LINE); c.fill(O, hx("#41c8de")); c.fill([O[0], (0, 0), O[3]], hx("#c9f8ff")); c.fill([O[0], (0, 0), O[1]], hx("#7fe4f2")); c.fill([O[2], (0, 0), O[1]], hx("#1a82ac")); c.ell(-.12, -.18, .12, .15, hx("#ffffff"), .04, .95); GLOW.append((c, O)); c.put()
    # helmet: x 0 front .. 180 back, y down from 206.6 to 170
    c = C("helm", (0, 206.6, 180, 170), GOLD); c.k = abs(c.ky); c.fill([(20, 204), (120, 204), (110, 197), (30, 197)], GL, 2, .9); c.fill([(40, 202), (80, 202), (75, 198.6), (45, 198.6)], GLL, 1.2, .8); c.rect(150, 207, 181, 189, GD, 3, .7); c.rect(-1, 189.6, 181, 184, GD, 2, .7); c.facets(6.5, .15, 21); c.rect(-1, 207, 9, 196, GDD, 1, .7); c.rect(172, 207, 181, 183, GDD, 1, .7)
    enamel(c, [(86, 194.6), (166, 194.6), (158, 201), (128, 203), (98, 201)], .6); curl(c, 116, 198.2, 2.0, 1, .5); curl(c, 142, 198.2, 2.0, 1, .5); gold(c, [(-1, 189.4), (181, 189.4)], .9)
    c.fill([(0, 187), (80, 187.6), (80, 192.4), (40, 192.6), (0, 196.4)], GOLD); c.fill([(0, 192), (80, 190.4), (80, 192.4), (40, 192.6), (0, 196)], GL, .3, .9); c.fill([(24, 189.6), (76, 189.4), (76, 191.2), (38, 191.4), (24, 192.2)], TE, .1); gold(c, [(0, 187.9), (80, 188.5)], .6); gold(c, [(0, 195.4), (40, 191.9), (80, 191.9)], .6); [curl(c, x, 190.4, .62, 1, .26) for x in (36, 48, 60)]
    c.fill([(92, 188.6), (181, 188.6), (181, 170), (92, 170)], GOLD); c.rect(92, 186, 181, 181, GL, 1.4, .7); c.rect(92, 179, 181, 175.6, GD, 1, .85); c.rect(170, 189, 181, 170, GD, 1.5, .7); gold(c, [(92, 188.9), (181, 188.9)], .8); gold(c, [(92, 176.4), (181, 176.4)], .7); gold(c, [(92, 171), (181, 171)], 1.4); c.line([(94.6, 189), (94.6, 170)], .7, GL)
    cu = lambda y, z: (180*(.06 + .42*(y + 14.5)/14.5), z); c.fill([(8, 187.2), (90, 187.2), (90, 160), (8, 160)], GOLD); c.fill([cu(-14, 180), cu(-2, 182), cu(-3, 175), cu(-13, 173)], GL, 1.3, .8); E = [(-13.2, 189.5), (-9.4, 183), (-14.2, 177.5), (-13.6, 170.5), (-11.6, 170.4), (-3, 170.8), (-.6, 177.5), (0, 183), (-.5, 189.5)]; q = [(sum(e[0] for e in E)/9, 179)][0]; gold(c, [cu(q[0] + (y - q[0])*.88, q[1] + (z - q[1])*.95) for y, z in E], .9); P = [cu(q[0] + (y - q[0])*.5, q[1] + (z - q[1])*.55 - .8) for y, z in E]; enamel(c, P, .45); curl(c, *cu(-7.2, 177.6), 1.7, -1, .42); c.put()
    # crest: x along the arc, y 0 outer rim .. 1 shell
    c = C("crest", (0, 0, 40, 20), SEA); grad(c, [(0, hx("#58b3bd")), (.3, hx("#2f7f9d")), (.8, SEAD), (1, SEAD)]); r = random.Random(4)
    for i in range(14): x = i*3.0; c.fill([(x, 18), (x + .8, 18), (x + 1.3, -1), (x + .1, -1)], SEAD, .1, .85); c.fill([(x + 1.4, 17), (x + 2.2, 17), (x + 2.6, 1), (x + 1.6, 1)], SEAL, .15, .7); c.fill([(x + .9, -1), (x + 3.2, -1), (x + 2.6, 1.8 + r.random()), (x + 2, 4 + 2*r.random()), (x + 1.3, 1.8)], FOAM, .12, .9)
    c.rect(-1, 16, 41, 21, GOLD); gold(c, [(-1, 16.6), (41, 16.6)], .9); gold(c, [(-1, 19.4), (41, 19.4)], .8); c.put()
    # cloth skirt with foam at the hem
    c = C("cloth", (-40, 0, 40, 42), SEA); grad(c, [(0, hx("#1d4a68")), (.5, hx("#2b6f8c")), (1, hx("#3f9a9f"))]); r = random.Random(9)
    for x in np.arange(-40, 41, 5.0): c.fill([(x, 5), (x + .8, 5), (x + 1.8, 43), (x - 1, 43)], SEAD, .6, .85); c.fill([(x + 2.4, 16), (x + 3, 16), (x + 3.8, 43), (x + 2, 43)], SEAL, .6, .8)
    c.facets(6, .08, 13); foam(c, -40, 40, 41, 8.5, 7); c.put()
    # one leather strap 5 x 33 with gold studs; the short upper row uses its lower half
    c = C("strap", (-3, 0, 3, 34), LE); c.rect(-1.6, 2, .6, 33, LEL, .7, .8); c.rect(-4, -1, 4, 6, LED, 1.5, .9); c.facets(3.4, .13, 4); c.line([(0, 0), (0, 31)], .25, LED, .05, .9); [c.line([(s*2.8, -1), (s*2.8, 35)], .55, LINE) for s in (-1, 1)]; [c.line([(s*2.3, -1), (s*2.3, 35)], .3, LEL, .04, .9) for s in (-1, 1)]
    for y in (9, 14.4, 21.6, 27): q = [(-1.15, y), (0, y - 1.25), (1.15, y), (0, y + 1.25)]; c.fill([(x*1.4, y + (z - y)*1.4) for x, z in q], LINE, .05, .9); c.fill(q, GOLD); c.fill([q[0], q[1], (0, y)], GLL); c.fill([q[2], q[3], (0, y)], GD)
    gold(c, [(-3.4, 30.6), (0, 33.0), (3.4, 30.6)], .9); c.put()
    C("dark", (0, 0, 1, 1), hx("#2e2016")).put(); C("clothin", (0, 0, 1, 1), hx("#173a4c")).put()
    # waist: y below z 118: sash, belt 8..18
    for isl in ("waist", "waistb"):
        c = C(isl, (-39, 0, 39, 21), TE); c.k = abs(c.ky); c.rect(-40, -1, 40, 3.8, SEAL, .7, .7); c.rect(-40, 5.4, 40, 8, SEAD, .6, .95); gold(c, [(-40, 2.9), (40, 2.9)], .9); c.rect(-40, 7.8, 40, 21, LINE); c.rect(-40, 8.2, 40, 17.8, LE); c.rect(-40, 9.6, 40, 11.6, LEL, .6, .85); c.rect(-40, 14.6, 40, 17, LED, .6, .9); c.facets(4.5, .1, 6); gold(c, [(-40, 8.7), (40, 8.7)], 1.1); gold(c, [(-40, 17.3), (40, 17.3)], 1.1); studs(c, [x for x in range(-36, 37, 6) if abs(x) > 8 or isl == "waistb"], 13, 1.15, c.ky/c.kx)
        if isl == "waist": c.ell(0, 13, 7.6, 6.8, LINE); c.ell(0, 13, 7.3, 6.5, GOLD); c.fill([(-7.3, 12), (-5, 8), (0, 6.5), (5, 8), (2, 13)], GL, .5, .8); c.ell(0, 13, 5.8, 5.1, LINE); c.ell(0, 13, 5.5, 4.8, TE); c.ell(-1, 11.4, 3.5, 2, TEL, .8, .7); [curl(c, s*3.8, 13, 1.0, -s, .35) for s in (-1, 1)]
        c.put()
    c = C("leg", (-180, 98, 180, 36), SKIN); c.k = abs(c.ky); [c.fill([(s*181, 99), (s*100, 99), (s*118, 35), (s*181, 35)], SKS, 3, .9) for s in (-1, 1)]; c.fill([(-20, 84), (30, 84), (34, 68), (10, 65), (-16, 70)], SKL, 2, .8); c.fill([(-34, 63), (34, 63), (28, 53), (-28, 53)], SKL, 1.2, .9); c.fill([(-48, 68), (-34, 66), (-30, 52), (0, 49.5), (30, 52), (34, 66), (52, 68), (44, 48), (0, 45.5), (-42, 48)], SKS, 1.0, .9); c.fill([(-26, 65.6), (26, 65.6), (12, 63.8), (-12, 63.8)], SKS, .6, .8); c.rect(-181, 100, 181, 73, SKD, 5, .8); c.rect(-181, 49, 181, 45, SKD, 1.2, .7); c.facets(6.5, .06, 17); c.put()
    # greave: x degrees, 0 front, y = height; open at the back with straps
    c = C("shin", (-180, 49, 180, 12), GOLD); c.k = abs(c.ky); c.fill([(-44, 46), (0, 46), (0, 16), (-30, 16)], GL, 1.6, .8); c.fill([(-22, 43), (-3, 45), (-3, 22), (-14, 20)], GLL, 1.3, .6); c.fill([(2, 46), (30, 44), (24, 15), (2, 15)], GD, 1.6, .45); [c.rect(s*120, 50, s*78, 11, GD, 1.6, .8) for s in (-1, 1)]; c.facets(6, .14, 19)
    for s in (-1, 1): enamel(c, [(s*34, 41.5), (s*84, 40), (s*82, 19.5), (s*30, 18.5)], .8); curl(c, s*58, 35, 2.5, s, .6); curl(c, s*58, 27.6, 2.0, s, .55); curl(c, s*56, 21.8, 1.4, s, .45)
    c.line([(0, 50), (0, 12)], .5, GLL, .15, .9); gold(c, [(-14, 30.5), (0, 27), (14, 30.5)], .7); gold(c, [(-10, 26.5), (0, 23.4), (10, 26.5)], .6)
    for s in (-1, 1): c.rect(s*181, 50, s*106, 11, LINE); c.rect(s*181, 50, s*108, 11, LED); c.rect(s*181, 50, s*150, 11, LE, 1.5, .8); gold(c, [(s*106, 50), (s*106, 11)], 1.1)
    for z in (38, 29, 20): [(c.rect(s*181, z + 2, s*100, z - 2, LINE), c.rect(s*181, z + 1.6, s*101, z - 1.6, ST), c.rect(s*181, z + 1.4, s*101, z + .3, STL, .2, .9), studs(c, (s*106,), z, .9, abs(c.ky/c.kx))) for s in (-1, 1)]
    gold(c, [(-181, 43.4), (-60, 43.6), (0, 46.6), (60, 43.6), (181, 43.4)], 1.7); c.rect(-181, 13, 181, 11, GD); gold(c, [(-181, 15.2), (-40, 15), (0, 12.9), (40, 15), (181, 15.2)], 1.5); c.put()
    c = C("knee", (-10, 0, 10, 14), GOLD); c.ell(-1, 5, 6, 4, GL, 1.2, .9); c.ell(-2, 4.4, 2.6, 2, GLL, .8, .8); c.rect(-11, 10, 11, 15, GD, 1.4, .85); c.facets(4, .15, 43); gold(c, [(9*math.cos(t/16*math.pi), 7 + 6.2*math.sin(t/16*math.pi)) for t in range(34)], .9); c.fill([(-4.4, 7), (0, 3.2), (4.4, 7), (0, 11)], TED); c.fill([(-3.6, 7), (0, 4), (3.6, 7), (0, 10.2)], TE); gold(c, closed([(-4.4, 7), (0, 3.2), (4.4, 7), (0, 11)]), .5); curl(c, .2, 7.2, 1.4, 1, .38); c.put()
    # fore arm: skin 31..36, bracer 34..58, skin; strapped on the inside
    c = C("fore", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky); c.rect(-181, 58, 181, 60.4, SKD, .6, .8); [c.rect(s*181, 30, s*125, 36, SKS, 1, .7) for s in (-1, 1)]; top = [(d, 35.9 - 2.7*math.exp(-(d/50)**2)) for d in range(-184, 185, 8)]; c.line(up(c, top, .8), 1.4, SKD, .5, .8); Q = top + [(184, 57.9), (-184, 57.9)]; c.fill(Q, GOLD); c.fill([(-60, 38), (0, 36), (0, 55), (-40, 55)], GL, 1.4, .8); c.fill([(-34, 40), (-6, 38), (-6, 52), (-22, 52)], GLL, 1.1, .6); [c.fill([(s*120, 36), (s*78, 36), (s*78, 58), (s*120, 58)], GD, 1.4, .8) for s in (-1, 1)]; c.facets(5, .14, 23)
    for s in (-1, 1): enamel(c, [(s*20, 40.4), (s*88, 41.4), (s*86, 53.4), (s*20, 53.4)], .7); curl(c, s*66, 47.2, 2.4, -s, .55); curl(c, s*34, 47.6, 1.7, -s, .45)
    c.line([(0, 34), (0, 57)], .5, GLL, .12, .9)
    for s in (-1, 1): c.fill([(s*184, 36.4), (s*118, 36.4), (s*118, 57.6), (s*184, 57.6)], LINE); c.fill([(s*184, 36.6), (s*121, 36.6), (s*121, 57.4), (s*184, 57.4)], LE); [(c.rect(s*184, y, s*114, y + 3, LINE), c.rect(s*184, y + .3, s*115, y + 2.7, ST), c.rect(s*184, y + .5, s*115, y + 1.2, STL, .1, .9), studs(c, (s*117,), y + 1.5, .7, abs(c.ky/c.kx))) for y in (40, 50)]
    gold(c, up(c, top, -1.0), 1.7); gold(c, [(-184, 56.6), (184, 56.6)], 1.7); c.put()
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky); c.rect(-9, -6, 60, 6, SKS, .6, .35); c.rect(28, -6, 62, 6, SKL, .7, .8); c.rect(150, -6, 215, 6, SKS, .8, .7); c.rect(255, -6, 370, 6, SKS, .8, .6); c.facets(2.6, .05, 29); c.rect(228, -6, 240, 6, SKD, .12, .9); c.line([(64, -6), (64, 6)], .3, SKD, .15, .7); c.line([(128, -6), (128, 6)], .25, SKD, .1, .8)
    for y in (-2.7, .15, 2.9): c.line([(50, y), (232, y)], .32, hx("#6f3d2a"), .04, .95)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(82, y, 14, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7)
    c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 5.2, 7, 5.6, SKS, .15, .9); c.rect(-1, -1, 7, 1.5, SKS, .6, .7); c.ell(1.6, 7, 1, .9, SKL, .15, .9); c.put()
    c = C("foot", (0, 0, 36, 10), SKIN); c.rect(-1, 5.5, 37, 8.6, SKS, .9, .85); c.rect(20, -1, 37, 3, SKL, 1, .7); c.rect(-1, -1, 14, 9, SKS, 1.5, .5); c.facets(4, .05, 37)
    for y, x0 in ((1.6, 30.5), (3.8, 30.6), (5.6, 30.0), (7.0, 29.4)): c.line([(x0, y), (37, y)], .3, SKD, .05, .95); c.ell(34.6, y - .9, .8, .5, hx("#f3d6b4"), .1, .9)
    for P in ([(24.5, -1), (25.5, 4), (28.5, 9)], [(17.5, -1), (21, 4), (22, 9)], [(10, -1), (12.5, 4), (19, 9)], [(-1, 4), (8, 3.4), (13, 5)], [(6, 9), (9, 4), (11, -1)]): c.line(P, 3.1, LINE, .1, .85); c.line(P, 2.4, ST); c.line([(x - .5, y) for x, y in P], .6, STL, .1, .9)
    c.rect(-1, 8.15, 37, 12, LINE); c.rect(-1, 8.35, 37, 8.95, GOLD); c.rect(-1, 8.35, 37, 8.55, GL); c.rect(-1, 9.0, 37, 12, STD); c.rect(-1, 9.1, 37, 9.4, ST, .05, .9); c.put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g1.png")); g = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(g)
    for c, P in GLOW: x, y, *_ = ISL[c.isl]; d.polygon([(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)], fill=255)
    g.filter(ImageFilter.GaussianBlur(.8)).convert("RGB").save(os.path.join(HERE, "warrior_g1_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
