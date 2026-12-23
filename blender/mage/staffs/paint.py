"""Paints mage_staffs.png and mage_staffs_glow.png. Canvas code from ../g0/paint.py."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import ISL
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5)); S, PAD = 4, 8
WOOD, WOODD, WOODL = hx("#8f5a35"), hx("#63391f"), hx("#b98154"); WR, WRD, WRL = hx("#74452a"), hx("#4c2a18"), hx("#9a6540"); LINE = hx("#331b10"); GOLD, GD, GL = hx("#d19a34"), hx("#8a5717"), hx("#ffe08a")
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
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
GEMS = []; A = np.zeros((528, 528, 3), np.uint8) + np.array(WOOD, np.uint8)

def grain(c, W, H, y0, y1, n, seed):
    r = random.Random(seed)
    for k in range(n): x = r.uniform(0, W); y = r.uniform(y0, y1); L = (y1 - y0)*r.uniform(.12, .3); q = [(x, y), (x + r.uniform(-.5, .5), y + L*.5), (x + r.uniform(-.4, .4), min(y + L, y1))]; c.line(q, r.uniform(.25, .7), r.choice([WOODD, WOODL, WOODL, WOODD]), .06, .75, True, True)
def wrap(c, y0, y1, base, dark, lite, W=10):
    c.rect(-1, y0, W + 1, y1, base); n = max(2, round((y1 - y0)/2.7)); h = (y1 - y0)/n
    for k in range(n + 1): y = y0 + k*h; c.fill([(-1, y - .2), (W + 1, y - 1.3), (W + 1, y - .5), (-1, y + .6)], lite, .15, .9); c.line([(-1, y), (W + 1, y - 1.1)], .28, LINE, 0, .95); c.fill([(-1, y - .9), (W + 1, y - 2.0), (W + 1, y - 1.2), (-1, y - .1)], dark, .2, .7)
    c.rect(-1, y0 - 1.5, W + 1, y0, c.keep); c.rect(-1, y1, W + 1, y1 + 1, c.keep); c.rect(-1, y0 - .15, W + 1, y0 + .15, LINE); c.rect(-1, y1 - .15, W + 1, y1 + .15, LINE)
def main():
    # round things: x 0..10 with the front at 0/10 (branch) or 5 (shafts)
    c = C("branch", (0, 0, 6.5, 40), WOOD); c.rect(2, -1, 4.5, 41, WOODD, .7, .9); c.rect(-1, -1, .9, 41, WOODL, .4, .45); c.rect(5.7, -1, 7, 41, WOODL, .4, .45); grain(c, 6.5, 40, 0, 40, 46, 2); c.put()
    c = C("wood", (0, 0, 10, 112), WOOD); c.keep = WOOD; c.rect(-1, -1, 2, 113, WOODD, .8, .9); c.rect(8, -1, 11, 113, WOODD, .8, .9); c.rect(3.4, -1, 5.6, 113, WOODL, .7, .85); grain(c, 10, 112, 0, 112, 120, 4)
    for y in (10, 104): c.rect(-1, y - .9, 11, y + .9, WOODL); c.rect(-1, y + .2, 11, y + .9, WOODD, .2, .8); c.rect(-1, y - 1.1, 11, y - .85, LINE); c.rect(-1, y + .85, 11, y + 1.1, LINE)
    wrap(c, 44, 60, WR, WRD, WRL); c.put()
    P, PD, PL = hx("#583a80"), hx("#372356"), hx("#8059b0"); B, BD, BL = hx("#3d312f"), hx("#241c1e"), hx("#5c4b45"); N, ND, NL = hx("#34303e"), hx("#1f1c28"), hx("#575268")
    c = C("shaft", (0, 0, 10, 108), B); c.keep = B; c.rect(-1, -1, 11, 30, P); c.rect(3.3, 0, 5.4, 30, PL, .5, .95); c.rect(-1, 0, 1.8, 30, PD, .7, .95); c.rect(8.2, 0, 11, 30, PD, .7, .95); c.rect(3.3, 63, 5.2, 104, BL, .6, .9); c.rect(-1, 30, 1.8, 104, BD, .7, .9); c.rect(8.2, 30, 11, 104, BD, .7, .9); c.rect(-1, -1, 11, 3.4, PD); wrap(c, 4.5, 10.2, hx("#3b3040"), hx("#231c2a"), hx("#5d5064")); c.rect(-1, 10.4, 11, 12, PD, .3, .8)
    for y in (68, 78, 88): c.line([(-1, y), (5, y + 5), (11, y)], .3, BD, 0, .9); c.line([(-1, y + 5), (5, y), (11, y + 5)], .3, BD, 0, .8)
    c.rect(-1, 29.6, 11, 30.4, LINE); wrap(c, 30.5, 36, hx("#a87850"), hx("#75492c"), hx("#d2a377")); wrap(c, 47, 63, hx("#a87850"), hx("#75492c"), hx("#d2a377")); c.rect(-1, 101.8, 11, 109, N); c.rect(-1, 102, 11, 103.4, NL, .3, .9); c.rect(-1, 105, 11, 109, ND, .4, .9); [c.line([(x, 101), (x + .6, 106)], .25, ND) for x in (1, 3.5, 6, 8.5)]; c.put()
    c = C("horn", (0, 0, 14, 11), N); c.rect(4, -1, 10, 12, ND, 1.2, .9); c.rect(-1, -1, 1.6, 12, NL, .7, .95); c.rect(12.4, -1, 15, 12, NL, .7, .95); r = random.Random(3)
    for k in range(9): y = .6 + k*1.2; c.line([(-1, y), (3, y + .5), (7, y + .1), (11, y + .6), (15, y)], .16, hx("#15131c"), 0, .9, True); c.line([(-1, y + .22), (3, y + .72)], .12, hx("#76708c"), 0, .8)
    c.put()
    c = C("gold", (0, 0, 14, 4), GOLD); c.rect(-1, -1, 15, 1.2, GL, .2, .95); c.rect(-1, 2.8, 15, 5, GD, .3, .95); [c.rect(x, -1, x + .8, 5, hx("#fff3c0"), .3, .8) for x in (1.2, 6, 10.4)]; c.rect(-1, 1.3, 15, 1.5, GD, .05, .5); c.put()
    # crystal: six facet columns, y 0 tip .. 10 base
    c = C("cry", (0, 0, 12, 10), hx("#1f86e6")); F = [("#52c8fb", "#1d86ea", "#b4f3ff"), ("#2f8df0", "#1a55cf", "#56b4ff"), ("#1c58d2", "#2a35b4", "#3d86ee"), ("#2ba6f2", "#1b62d8", "#7adcff"), ("#2468dc", "#3a34b8", "#4d9cf4"), ("#2f97f0", "#1a58d2", "#7ed8ff")]
    for k, (a, b, l) in enumerate(F): x = 2*k; c.rect(x, -1, x + 2, 11, hx(a)); c.rect(x + .1, 4.6, x + 1.9, 11, hx(b), .6, .9); c.fill([(x + .2, 9.6), (x + .5, 3.9), (x + .95, 3.9), (x + .6, 9.6)], hx(l), .06, .85); c.fill([(x + 1.0, .4), (x + .3, 3.4), (x + .8, 3.4)], hx(l), .05, .9); c.rect(x - .05, 3.96, x + 2.05, 4.1, hx("#dcfbff"), .04, .8); c.rect(x - .06, -1, x + .06, 11, hx("#c4f4ff"), .03, .7)
    c.rect(-1, 9, 13, 11, hx("#8fdcff"), .7, .5); c.put()
    c = C("vio", (0, 0, 6, 6), hx("#7b3fd0")); [c.rect(k, -1, k + 1, 7, hx(q)) for k, q in enumerate(("#a86af0", "#6a30c0", "#4e2098", "#8d4ee0", "#5b28ae", "#b482f6"))]; c.put()
    Image.fromarray(A[:512, :512]).save(os.path.join(HERE, "mage_staffs.png")); g = Image.new("RGB", (512, 512)); x, y, w, h = ISL["cry"]; ImageDraw.Draw(g).rectangle((x - 7, y - 7, x + w + 6, y + h + 6), fill=(255, 255, 255)); g.save(os.path.join(HERE, "mage_staffs_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
