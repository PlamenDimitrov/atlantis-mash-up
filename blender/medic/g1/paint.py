"""Paints medic_g1.png and medic_g1_glow.png. Each island is drawn in its own centimetre space; canvas code from ../head/paint.py."""
import math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "../head/skin.txt")) if l.strip()); SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#b06f4e")
EN, END, ENL, ENH = hx("#3f6f72"), hx("#284a50"), hx("#6fa8a4"), hx("#a9d6cd")        # teal enamel
LE, LED, LEL = hx("#5a392c"), hx("#3a241c"), hx("#805441")        # dark leather
CL, CLM, CLB, CLL = hx("#37787c"), hx("#2f73a0"), hx("#2660a6"), hx("#79cfe4")        # cloth from teal to blue
GOLD, GD, GL = hx("#b98a4a"), hx("#7a5024"), hx("#f0cf8c"); LINE = hx("#24180f"); GEM, GEML, GEMD = hx("#4fdfe4"), hx("#dcfffb"), hx("#1c8fa8"); COR = LE; S = 3; PAD = 8
def cat(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)
class C:
    def __init__(c, isl, box, bg):          # box: left, top, right, bottom in the island's own units (top may be larger than bottom)
        c.isl, c.b, c.clip = isl, box, None; x, y, w, h = ISL[isl]; c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg); c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def _m(c, q, blur, al):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(q, fill=round(255*al)); return c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))))
    def cut(c, m): return ImageChops.multiply(m, c.clip) if c.clip else m
    def only(c, P): c.clip = None; c.clip = c._m([c.px(p) for p in P], 0, 1) if P else None
    def raw(c, q, col, blur=0, al=1): c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c._m(q, blur, al))
    def fill(c, P, col, blur=0, al=1): c.raw([c.px(p) for p in P], col, blur, al)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1, curve=False, taper=False):
        q = [c.px(p) for p in P]; q = cat(q, 12*len(q)) if curve else np.array(q, float); m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); n = len(q); W = w*c.k
        if taper:
            for i in range(n - 1): a = max(1, W*(1 - .8*i/n)); d.line([tuple(q[i]), tuple(q[i+1])], fill=round(255*al), width=round(a)); d.ellipse((q[i][0]-a/2, q[i][1]-a/2, q[i][0]+a/2, q[i][1]+a/2), fill=round(255*al))
        else: d.line([tuple(p) for p in q], fill=round(255*al), width=max(1, round(W)), joint="curve")
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), c.cut(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1)))))
    def gold(c, P, w, curve=False, taper=False):       # a gold trim: dark edge, gold, light on top
        c.line(P, w + .35, LINE, 0, .9, curve, taper); c.line(P, w, GOLD, 0, 1, curve, taper); up = .16*w*np.sign(c.ky); Q = [(p[0] - .06*w, p[1] - abs(up)*(1 if c.ky > 0 else -1)) for p in P]; c.line(Q, w*.36, GL, 0, .95, curve, taper)
    def dia(c, x, y, rx, ry, gem=True):
        D = lambda k: [(x, y + ry*k), (x + rx*k, y), (x, y - ry*k), (x - rx*k, y)]; c.fill(D(1.15), LINE); c.fill(D(1), GOLD); c.fill([(x, y + ry), (x, y + ry*.6), (x - rx*.6, y), (x - rx, y)], GL)
        if gem: q = D(.62); c.fill(q, GEM); s = 1 if c.ky < 0 else -1; c.fill([q[0], (x, y), q[3]], GEML); c.fill([q[2], (x, y), q[1]], GEMD); GEMS.append((c, D(.62), 255))
    def scroll(c, x, y, r, sx=1, sy=1, w=.5): c.gold([(x + sx*r*(1 - t/16)*math.cos(t*.42), y + sy*r*(1 - t/16)*math.sin(t*.42)) for t in range(14)], w, True, True)
    def put(c):
        x, y, w, h = ISL[c.isl]; A[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
GEMS = []; A = np.zeros((1040, 1040, 3), np.uint8) + np.array(COR, np.uint8)

def rivet(c, x, y, r=.55): c.ell(x, y, r*1.25, r*1.25, LINE); c.ell(x, y, r, r, GOLD); c.ell(x - r*.25, y - r*.3*np.sign(c.ky), r*.45, r*.45, GL)
def buckle(c, x, y, w, h, t=.6): c.gold([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (x - w, y - h), (x + w*.4, y - h)], t); c.line([(x - w, y), (x + w*.5, y)], t*.7, GL)
circ = lambda x, y, r, ry=None, n=48: [(x + r*math.cos(2*math.pi*i/n), y + (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
# ---- aquarium, all with y downwards in centimetres
def fish(c, x, y, k, d, body, fin):        # d = 1 swims to the right
    g = lambda P: [(x + d*a*k, y + b*k) for a, b in P]; c.fill(g([(-.62, 0), (-1.42, -.72), (-1.2, 0), (-1.42, .72)]), LINE); c.fill(circ(x, y, 1.03*k, .68*k), LINE); c.fill(g([(-.7, 0), (-1.27, -.52), (-1.08, 0), (-1.27, .52)]), hx(fin)); c.fill(g([(-.35, -.45), (.1, -.98), (.42, -.45)]), hx(fin)); c.fill(circ(x, y, .9*k, .55*k), hx(body)); c.fill(circ(x + d*.05*k, y + .26*k, .6*k, .2*k), hx("#fff0c4"), .05, .9)
    c.fill(g([(-.1, -.52), (.12, -.54), (.1, .5), (-.12, .5)]), hx(fin), 0, .9); c.fill(circ(x + d*.5*k, y - .12*k, .17*k), hx("#0e1c26")); c.fill(circ(x + d*.55*k, y - .18*k, .06*k), (255, 255, 255))
def bubble(c, x, y, r): c.fill(circ(x, y, r), hx("#d6fbff"), 0, .9); c.fill(circ(x, y, r*.66), hx("#56bfdc")); c.fill(circ(x - r*.3, y - r*.3, r*.26), (255, 255, 255))
def weed(c, x, y, h):
    for i in (-1, 0, 1):
        P = [(x + i*h*.14 + h*.09*math.sin(t*.9 + i), y - h*(1 - .25*abs(i))*t/7) for t in range(8)]; c.line(P, h*.11 + .12, hx("#1c4f38"), 0, 1, True); c.line(P, h*.10, hx("#5fbf74"), 0, 1, True)
def coral(c, x, y, h):
    B = [[(0, 0), (-.03, -.45), (.07, -1)], [(-.03, -.3), (-.3, -.6), (-.37, -.93)], [(-.2, -.5), (-.5, -.63)], [(0, -.43), (.3, -.7), (.4, -1)], [(.2, -.6), (.5, -.67)]]
    for w, k in ((.19, "#5a1f30"), (.13, "#ec6f86"), (.04, "#ffc2c0")): [c.line([(x + a*h, y + b*h) for a, b in q], w*h, hx(k)) for q in B]
def water(c, x, y, w, h, line, sand=.16):        # half width and half height; line = water line, sand = its height, both as part of h
    X = np.linspace(-w*1.1, w*1.1, 40); L = y - h + 2*h*line; wv = lambda q: L + h*.035*math.sin(q/w*7) + h*.02*math.sin(q/w*13 + 1); c.rect(x - w*1.2, y - h*1.2, x + w*1.2, y + h*1.2, hx("#b4eedb")); c.rect(x - w*1.2, y - h*1.2, x + w*1.2, y - h*.88, hx("#7cc4ae"), h*.08, .8); B = y + h*1.2
    for t, col in ((0, "#74dbe6"), (.18, "#4fbfdc"), (.42, "#35a0cc"), (.7, "#2784b6")): c.fill([(x + q, wv(q) + (B - L)*t) for q in X] + [(x + w*1.2, B), (x - w*1.2, B)], hx(col), h*.09*(t > 0))
    for q in (-.5, .1, .62): c.fill([(x + w*q - w*.06, L), (x + w*q + w*.06, L), (x + w*q + w*.2, B), (x + w*q - w*.16, B)], hx("#a4f1f6"), w*.05, .28)
    S_ = lambda k: [(x + q, y + h - h*sand*k - h*.05*math.sin(q/w*4)) for q in X] + [(x + w*1.2, B), (x - w*1.2, B)]; c.fill(S_(1), hx("#dcc08a"), .05); c.fill(S_(.45), hx("#b08f58"), h*.05)
    c.line([(x + q, wv(q) + h*.07) for q in X], h*.035, hx("#b8f6f5"), 0, .8); c.line([(x + q, wv(q)) for q in X], h*.065, hx("#f4fffd"))
def glass(c, x, y, w, h): c.fill([(x - w*.72, y - h*.5), (x - w*.42, y - h*.8), (x - w*.62, y + h*.2), (x - w*.84, y + h*.1)], (255, 255, 255), .1, .5); c.fill([(x - w*.3, y - h*.84), (x - w*.18, y - h*.88), (x - w*.44, y + h*.1), (x - w*.53, y + h*.13)], (255, 255, 255), .08, .4)
def ringf(c, x, y, r, w, n=8):        # brass frame round a window, with rivets
    P = circ(x, y, r); P = P + P[:2]; c.line(P, w + .5, LINE); c.line(P, w, GOLD); c.line([(a, b) for a, b in circ(x - w*.12, y - w*.16, r + w*.12)], w*.34, GL, .04, .95); c.line(circ(x, y, r - w*.34)[:26], w*.2, GD, .04, .8)
    for i in range(n): a = 2*math.pi*(i + .5)/n; rivet(c, x + r*math.cos(a), y + r*math.sin(a), w*.24)
def waves(c, y, W, a=.8, n=3, w=.55, col=CLL, al=1):        # rolling waves with curls
    p = 2*W/n
    for i in range(-1, n + 1):
        x = -W + p*i; c.line([(x, y), (x + p*.3, y - a*.5), (x + p*.55, y - a*1.7), (x + p*.82, y - a*1.9), (x + p*.93, y - a*1.2), (x + p*.8, y - a*.75), (x + p*.7, y - a*1.05)], w, col, 0, al, True); c.line([(x + p*.62, y - a*.5), (x + p*.8, y - a*.05), (x + p, y)], w, col, 0, al, True)
def main():
    t = lambda x, z: (math.degrees(math.asin(max(-1, min(1, (abs(x)/smooth(TOR, z)))) ** (1/.92)))/90*20*(1 if x >= 0 else -1), z); T = lambda P: [t(*p) for p in P]; mir = lambda P: [(-x, z) for x, z in P]
    hang = lambda z, k: [(x, z - k*max(0, 1 - abs(x)/20*90/42)) for x in np.linspace(-21, 21, 43)]
    # ---- front: x = degrees/90*20 round the body, y = height in cm
    c = C("tfront", (-20, Z1, 20, Z0), LE); c.rect(-21, 140, 21, 137, SKIN); c.rect(-5.6, 140, 5.6, 134.6, SKIN); c.ell(0, 134.9, .8, 1.0, SKD, .5, .6)
    c.fill([(-5.7, 134.8), (0, 133.4), (5.7, 134.8), (21, 134.8), (21, 128), (-21, 128), (-21, 134.8)], LE, .1); c.rect(-21, 132.6, 21, 131.2, LED, .5, .8); c.line([(-5.7, 134.2), (0, 132.8), (5.7, 134.2)], .5, LEL, .15, .9)
    top = [(-21, 131.5), (21, 131.5)]; low = hang(107.35, 2.6); c.fill(top + low[::-1], EN)
    for s in (-1, 1):
        c.rect(s*21, 132, s*13.5, 100, END, 1.8, .8); q = t(s*6, 121)[0]; c.ell(q, 126.4, 4.6, 2.6, ENL, 1.2, .95); c.ell(q - .8, 127.6, 2.4, .9, ENH, .5, .85); c.ell(q, 113, 5, 2.4, END, 1.5, .7); c.line(T([(s*9.6, 130), (s*10.2, 121), (s*8.4, 112), (s*7.4, 107)]), .3, END, .05, .9, True); c.line(T([(s*9.9, 130), (s*10.5, 121), (s*8.7, 112), (s*7.7, 107)]), .22, ENL, .05, .8, True)
        rivet(c, t(s*12, 128.8)[0], 128.6, .5)
    c.gold([(-21, 130.7), (21, 130.7)], 1.2); c.gold([(x, z + .8) for x, z in low], 1.3)
    for x in (-15, -8, 8, 15): rivet(c, x, 108.15, .36)
    c.ell(0, 119, 8, 7.4, END, 1.0, .7)
    c.fill([(x, z - .3) for x, z in low] + [(21, 95), (-21, 95)], LE); c.fill([(x, z - .2) for x, z in low] + [(x, z - 2.2) for x, z in low[::-1]], LED, .6, .95)        # leather under the plate
    for x in (-13, -6.5, 0, 6.5, 13): c.line([(x, 107), (x*.94, 95)], .3, LED, .05, .9); c.line([(x + .45, 105), (x*.94 + .45, 95)], .25, LEL, .08, .8)
    c.put()
    # ---- back, mirrored: 0 = spine
    c = C("tback", (0, Z1, 20, Z0), LE); c.rect(-1, 140, 21, 137, SKIN); c.rect(-1, 132.6, 21, 131.2, LED, .5, .8); c.rect(-1, 131.5, 21, 107.3, EN); c.rect(15, 132, 21, 100, END, 1.8, .7); c.ell(8, 126, 4.6, 3, ENL, 1.4, .9); c.rect(-1, 118, 9, 100, END, 1.6, .8); c.line([(12.4, 130), (12, 118), (10.6, 107)], .3, END, .05, .9, True)
    c.gold([(-1, 130.7), (21, 130.7)], 1.2); c.gold([(-1, 108.15), (21, 108.15)], 1.3)
    for k, w in ((LINE, 2.9), (LE, 2.4), (LEL, .7)): c.line([(11, 131), (8.2, 122), (7.4, 114)], w, k); c.line([(21, 114.7), (11, 114)], w, k)
    c.rect(-1, 107.1, 21, 95, LE); c.rect(-1, 107.1, 21, 105, LED, .6, .95)
    for x in (4, 10, 16): c.line([(x, 107), (x, 95)], .3, LED, .05, .9); c.line([(x + .45, 105), (x + .45, 95)], .25, LEL, .08, .8)
    c.put()
    # ---- round window on the breastplate
    c = C("window", (-5.9, -5.9, 5.9, 5.9), GOLD); c.only(circ(0, 0, 4.6)); water(c, 0, 0, 4.4, 4.4, .24, .26); weed(c, -2.6, 3.4, 3.4); coral(c, 2.5, 3.5, 2.7); fish(c, -.7, -.3, 1.45, 1, "#f2953c", "#fff0d8"); fish(c, 1.9, -1.1, .72, -1, "#46c2b0", "#e8b04a")
    for x, y, r in ((1.0, .9, .3), (1.4, 1.9, .2), (.9, -.1, .2), (-2.9, -.9, .24)): bubble(c, x, y, r)
    glass(c, 0, 0, 4.4, 4.4); GEMS.append((c, circ(0, 0, 4.4), 70)); c.only(None); ringf(c, 0, 0, 5.15, 1.25, 8); c.put()
    # ---- shoulder plate: middle = top of the dome, y down = down the arm
    c = C("pauld", (-10, -10, 10, 10), EN); c.ell(0, -1.8, 7, 5.6, ENL, 1.8, .75); c.ell(-2.6, -5.8, 3.0, 1.0, ENH, .6, .8); c.fill([(-11, 5), (-6, 6.4), (0, 7), (6, 6.4), (11, 5), (11, 11), (-11, 11)], END, 1.2, .8)
    for a in (45, 135, 225, 315): q = math.radians(a); c.line([(4.4*math.cos(q), .4 + 4.4*math.sin(q)), (8.4*math.cos(q), 8.4*math.sin(q))], .26, END, 0, .9); c.line([(4.4*math.cos(q) + .25, .4 + 4.4*math.sin(q)), (8.4*math.cos(q) + .25, 8.4*math.sin(q))], .18, ENL, 0, .8)
    c.only(circ(0, .4, 3.7)); water(c, 0, .4, 3.5, 3.5, .26, .24); weed(c, 2.1, 3.2, 2.3); fish(c, -.2, .7, 1.25, -1, "#f2953c", "#fff0d8"); bubble(c, -1.9, 1.9, .28); bubble(c, 1.6, -.2, .24); bubble(c, 1.1, -.8, .17); glass(c, 0, .4, 3.5, 3.5); GEMS.append((c, circ(0, .4, 3.5), 70)); c.only(None); ringf(c, 0, .4, 4.1, 1.0, 6)
    q = lambda r: (circ(0, 0, r, n=12)*2)[:14]; c.line(q(9.3), 2.5, LINE); c.line(q(9.4), 2.1, GOLD); c.line(q(8.9), .5, GL, .05, .9); c.line(q(9.95), .5, GD, .05, .9)        # twelve corners, like the mesh
    for i in range(12): a = 2*math.pi*(i + .5)/12; rivet(c, 9.2*math.cos(a), 9.2*math.sin(a), .34)
    c.put()
    # ---- the tank on her back
    c = C("tankf", (-8.4, 0, 8.4, 12.6), GOLD); c.only([(-7.2, 1.9), (7.2, 1.9), (7.2, 10.9), (-7.2, 10.9)]); water(c, 0, 6.4, 7.2, 4.6, .22, .24); weed(c, -5.4, 10.4, 5.2); weed(c, 2.0, 10.6, 3.0); coral(c, 5.0, 10.3, 3.8); coral(c, -2.4, 10.7, 2.0); fish(c, -1.6, 5.6, 1.6, 1, "#f2953c", "#fff0d8"); fish(c, 3.2, 7.4, 1.0, -1, "#46c2b0", "#e8b04a"); fish(c, 5.0, 4.9, .7, -1, "#f2b13c", "#e0703a")
    for x, y, r in ((.9, 8.0, .3), (1.2, 6.8, .22), (.9, 4.6, .3), (-4.2, 6.2, .24), (2.6, 5.2, .2)): bubble(c, x, y, r)
    glass(c, 0, 6.4, 7.0, 4.4); GEMS.append((c, [(-7, 2), (7, 2), (7, 10.8), (-7, 10.8)], 70)); c.only(None); c.gold([(-7.5, -1), (-7.5, 14)], 1.4); c.gold([(7.5, -1), (7.5, 14)], 1.4); c.put()
    c = C("tanks", (0, 0, 5.5, 12.6), GOLD); water(c, 2.75, 6.4, 2.6, 4.6, .22, .24); weed(c, 2.4, 10.6, 4.0); bubble(c, 3.6, 5.6, .3); bubble(c, 3.2, 7.4, .22); GEMS.append((c, [(.6, 2), (4.6, 2), (4.6, 10.8), (.6, 10.8)], 70)); c.gold([(5.0, -1), (5.0, 14)], 1.4); c.gold([(.3, -1), (.3, 14)], 1.0); c.put()
    c = C("brass", (0, 0, 18, 6), GOLD); c.rect(-1, .7, 19, 2.2, GL, .4, .95); c.rect(-1, 4.2, 19, 7, GD, .6, .85)
    for x in (1.5, 6.5, 11.5, 16.5): c.ell(x, 3, .8, .95, LINE); c.ell(x, 3, .58, .7, GL)
    c.put()
    c = C("collar", (0, 0, 46, 6), EN); c.rect(-1, 0, 47, 2.6, ENL, .6, .8); c.rect(-1, 3.8, 47, 7, END, .6, .85); c.gold([(47, .5), (.5, .5), (.5, 5.6), (47, 5.6)], .85); c.gold([(45.5, 0), (45.5, 6)], .85); c.rect(-1, -2, 47, .1, GOLD); c.put()
    # ---- upper arm: x round (0 outside), y along. Sleeve of dark leather, then skin as in grade 0
    c = C("arm", (-13, A0, 13, A1), SKIN); c.rect(-14, 2, -8.5, 41, SKS, 1.8, .85); c.rect(8.5, 2, 14, 41, SKS, 1.8, .85); c.rect(-3, 19, 1.5, 28, SKL, 1.6, .7); c.rect(-14, 17, 14, 18.8, SKD, .5, .7); c.rect(-14, -12, 14, 17.5, LE); c.rect(-14, -12, -7, 17.5, LED, 1.8, .7); c.rect(7, -12, 14, 17.5, LED, 1.8, .7); c.rect(-3, -2, 2, 12, LEL, 1.6, .75)
    c.rect(-14, 12.8, 14, 17.7, LINE); c.rect(-14, 13.1, 14, 17.4, EN); c.rect(-14, 14.2, 14, 15.2, ENL, .3, .8); c.gold([(-14, 13.6), (14, 13.6)], .7); c.gold([(-14, 17.0), (14, 17.0)], .7); c.put()
    # ---- skirt: teal at the belt, blue at the hem, waves along the gold edge
    def cloth(isl, W, Hh, low=None):
        c = C(isl, (-W, 0, W, Hh), CL); L_ = low or Hh; c.rect(-W-1, Hh*.38, W+1, Hh*2, CLM, Hh*.14); c.rect(-W-1, Hh*.72, W+1, Hh*2, CLB, Hh*.12); c.rect(-W-1, -2, W+1, Hh*.13, hx("#234a50"), Hh*.05, .9)
        for k in (-.62, .5): c.fill([(W*k, 0), (W*k + W*.16, 0), (W*k*1.1 + W*.2, Hh), (W*k*1.1 - W*.1, Hh)], hx("#1f4a72"), W*.07, .6)
        c.fill([(-W*.14, Hh*.08), (W*.1, Hh*.08), (W*.16, Hh*.85), (-W*.2, Hh*.85)], hx("#5fb0bd"), W*.1, .6); return c
    def edge(c, W, Hh, g, low=None): c.gold([(-W + g*.5, -1), (-W + g*.5, (low or Hh) - g*.5)] + [(0, Hh - g*.62)]*bool(low) + [(W - g*.5, (low or Hh) - g*.5), (W - g*.5, -1)], g)
    for isl in ("panelf", "panelb"):
        c = cloth(isl, 8, 33.5, 26); c.fill([(-9, 25), (0, 31.5), (9, 25), (9, 36), (-9, 36)], hx("#1d4c8c"), .8, .8); waves(c, 22.4, 8, 1.5, 3, .75); waves(c, 25.6, 8, 1.3, 3, .5, hx("#b8f0f6"), .8); [c.fill(circ(x, y, r), CLL, 0, .9) for x, y, r in ((-3, 16.6, .45), (2.6, 15.2, .6), (3.6, 17.2, .35), (-1.4, 14, .32))]; edge(c, 8, 33.5, 1.35, 26); c.put()
    c = cloth("side", 17, 30); waves(c, 23.6, 17, 1.8, 5, .8); waves(c, 27.0, 17, 1.4, 5, .5, hx("#b8f0f6"), .8); edge(c, 17, 30, 1.5); c.put()
    c = C("teal", (-55, 0, 55, 22), hx("#1f4659"))
    for k in range(-9, 10): x = k*6; c.fill([(x - .6, 0), (x + .6, 0), (x + 2.4, 23), (x - 1.6, 23)], CLM, .8, .9)
    c.rect(-56, 20.4, 56, 23, CLL, .3, .8); c.put()
    c = C("sash", (-50, 0, 50, 4), EN); c.rect(-51, -1, 51, 1.1, ENL, .3, .9); c.rect(-51, 2.6, 51, 5, END, .5, .9); c.gold([(-51, .3), (51, .3)], .6); c.put()
    c = C("belt", (-50, 0, 50, 4.2), LE); c.rect(-51, .5, 51, 1.6, LEL, .3, .9); c.rect(-51, 3.0, 51, 5, LED, .4, .9); c.line([(-51, .3), (51, .3)], .4, GOLD); c.line([(-51, 3.9), (51, 3.9)], .4, GOLD); [rivet(c, x, 2.1, .42) for x in range(-46, 50, 7)]; c.put()
    c = C("buckle", (-4.6, -3.8, 4.6, 3.8), GOLD); c.rect(-5, -4, 5, -2.4, GL, .5, .9); c.rect(-5, 2.4, 5, 4, GD, .5, .8); c.line([(-4, -3.2), (4, -3.2), (4, 3.2), (-4, 3.2), (-4, -3.2)], .3, LINE); [rivet(c, x*3.2, y*2.5, .4) for x in (-1, 1) for y in (-1, 1)]
    c.fill(circ(0, 0, 2.75), LINE); c.fill(circ(0, 0, 2.45), GEMD); c.fill(circ(0, .3, 2.0), GEM, .2); c.fill(circ(-.5, -.6, 1.0), GEML, .25); GEMS.append((c, circ(0, 0, 2.45), 255)); c.put()
    c = C("pelvis", (0, 103, 20, 80), LED); c.rect(-1, 104, 21, 98, LE, .6, .8); c.put()
    c = C("leg", (-20, 92, 20, 47), LE); c.rect(-21, 93, -11.5, 45, LED, 2.4, .85); c.rect(12.5, 93, 21, 45, LED, 2.4, .85); c.rect(-4, 73, 2.5, 50, LEL, 2.2, .85); c.rect(-21, 94, 21, 73, LED, 2, .8); [c.line([(x, 94), (x, 45)], .35, LED, .05, .9) for x in (-9, 9)]; c.put()
    # ---- pouch and vials
    c = C("pouch", (-5, 0, 5, 12), LE); c.rect(-6, 7, 6, 13, LED, 1.4, .85); q = [(-6, -1), (6, -1), (6, 4.8), (4.3, 6.0), (0, 6.8), (-4.3, 6.0), (-6, 4.8)]; c.fill([(x, y + .4) for x, y in q], LINE); c.fill(q, EN); c.rect(-4.4, .6, 4.4, 2.4, ENL, .6, .9); c.gold([(-5.4, 4.6), (-4.1, 5.6), (0, 6.4), (4.1, 5.6), (5.4, 4.6)], .6); c.dia(0, 6.2, 1.2, 1.6); c.line([(-4.6, 0), (-4.6, 11.6), (4.6, 11.6), (4.6, 0)], .2, LINE, 0, .8); c.put()
    c = C("pside", (0, 0, 5, 12), LED); c.rect(-1, -1, 6, 4.6, EN, .1); c.rect(-1, 4.6, 6, 4.9, LINE); c.rect(-1, -1, 6, 1, ENL, .5, .7); c.put()
    c = C("vial", (0, 0, 1, 10), GOLD); c.k = abs(c.ky); w = lambda y0, y1, k, b=0, al=1: c.rect(-.2, y0, 1.2, y1, k, b, al); w(-1, 1.9, hx("#a8753f")); w(.3, .9, hx("#d8aa72"), .15); w(1.9, 3.0, hx("#dff8f8")); w(3.0, 3.6, hx("#a9e2e8")); w(3.6, 11, hx("#46bfe2")); w(3.6, 4.1, hx("#f0fffd"), .05); w(6.4, 9, hx("#2585bd"), .7, .9); w(6.9, 8.0, LINE); w(7.05, 7.85, GOLD); w(7.1, 7.35, GL, .05); w(9.1, 11, GOLD); w(1.8, 1.98, LINE); w(9.0, 9.15, LINE); c.k = c.kx
    for x in (.12, .62): c.rect(x, 3.2, x + .09, 6.7, (255, 255, 255), .012, .8)
    GEMS.append((c, [(-.1, 3.7), (1.1, 3.7), (1.1, 6.8), (-.1, 6.8)], 130)); c.put()
    # ---- bracer plate and forearm
    def enamel(isl, W, H, top, dia, g=1.1):
        c = C(isl, (-W, 0, W, H), EN); c.rect(-W-1, H*.6, W+1, H+1, END, H*.1, .75); c.fill([(-W*.5, H*.3), (0, H*.34), (0, H*.95), (-W*.36, H*.95)], ENL, W*.12, .85); c.fill([(0, H*.34), (W*.5, H*.3), (W*.36, H*.95), (0, H*.95)], END, W*.1, .55); c.line([(0, H*.34), (0, H)], .2, ENH, .04, .7); c.gold([(-W + g*.5, -1), (-W + g*.5, H - g*.7), (W - g*.5, H - g*.7), (W - g*.5, -1)], g); c.gold([(-W-1, g*.5), (W+1, g*.5)], g*1.15); c.dia(0, *dia); return c
    c = enamel("plate", 5, 20, 0, (5.0, 2.3, 3.4), 1.05); [rivet(c, s*3.0, y, .45) for s in (-1, 1) for y in (9.4, 16)]; c.put()
    c = C("fore", (-11, F0, 11, F1), LE); c.rect(-12, F0, -7, F1 + 1, LED, 1.4, .8); c.rect(7, F0, 12, F1 + 1, LED, 1.4, .8); c.rect(-12, F0 - 1, 12, F0 + 2.6, SKIN, .1); c.gold([(-12, F0 + 2.9), (12, F0 + 2.9)], .8)
    for y in (32, 39): c.rect(-12, y - .15, 12, y + 2.6, LINE); c.rect(-12, y + .1, 12, y + 2.35, EN); c.rect(-12, y + .3, 12, y + 1.0, ENL, .2, .9); rivet(c, -9.5, y + 1.2, .5); rivet(c, 9.5, y + 1.2, .5)
    c.rect(-12, 46, 12, 49, LEL, .4, .6); c.put()
    c = C("fist", (0, -4.2, 360, 4.2), LE); c.k = abs(c.ky); c.rect(20, -5, 80, 5, LEL, .8, .7); c.rect(128, -5, 262, 5, SKIN, .1); c.rect(122, -5, 129, 5, GOLD, .08, .9); c.rect(215, -5, 262, 5, SKS, .5, .9); c.rect(262, -5, 266, 5, LINE, .08, .8)
    for y in (-1.85, .15, 2.15): c.rect(75, y - .11, 262, y + .11, hx("#6a3524"), .05, .9)
    for y in (-3.0, -.85, 1.15, 3.1): c.ell(170, y, 26, .45, SKL, .25, .9)
    c.put()
    c = C("palm", (0, 0, 20, 8), LE); c.rect(-1, -1, 21, 1.2, LED, .5, .8); c.ell(15, 5, 4, 2.4, LEL, .9, .8); c.put()
    c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 6.4, 7, 9, SKL, .8, .7); c.rect(-1, -1, 7, 3.2, LE); c.rect(-1, 3.1, 7, 3.6, GOLD); c.put()
    c = C("hand", (-3, 0, 3, 4), EN); c.rect(-4, .3, 4, 1.8, ENL, .5, .8); c.gold([(-2.7, -1), (-2.7, 3.7), (2.7, 3.7), (2.7, -1)], .55); c.put()
    # ---- boot: half round (0 front..17 back), z down
    c = C("boot", (0, BZ0, 17, BZ1), LE); c.rect(12, 60, 18, 10, LED, 2.0, .8); c.rect(1.5, 52, 4.5, 42, LEL, 1.2, .8); c.rect(6, 33, 8.6, 14, LEL, .9, .5)
    for z in (30, 17.5): c.rect(-1, z + 1.7, 18, z - 1.7, LINE); c.rect(-1, z + 1.45, 18, z - 1.45, hx("#6f4736")); c.rect(-1, z + 1.2, 18, z + .3, hx("#94654e"), .2, .85); buckle(c, 9.4, z, 1.5, 1.7, .5)
    c.put()
    for isl, hgt in (("cuff", 6.2), ("knee", 6.5)):
        c = C(isl, (0, 0, 16, hgt), EN if isl == "cuff" else hx("#6f4736")); a, b = (ENL, END) if isl == "cuff" else (hx("#94654e"), LED); c.rect(-1, .6, 17, 2.4, a, .5, .85); c.rect(-1, 3.8, 17, 8, b, 1.0, .8); c.rect(11, -1, 17, 8, b, 1.8, .5); c.gold([(-1, hgt - .5), (17, hgt - .5)], .75)
        if isl == "cuff": c.gold([(.5, -1), (.5, hgt)], .8); c.gold([(-1, .4), (17, .4)], .6)
        c.put()
    c = enamel("shin", 6, 30, 0, (5.6, 2.9, 4.2), 1.2); [rivet(c, s*3.7, y, .5) for s in (-1, 1) for y in (12, 24)]; c.put()
    # shoe: x heel..toe 26 cm, y from the top down to the sole; enamel toe cap
    c = C("foot", (0, 0, 26, 9), LE); c.rect(-1, -1, 27, 2.4, LEL, 1.1, .8); c.rect(-1, 4.8, 27, 7.4, LED, 1.0, .85); q = [(17.4, -1), (16.6, 3), (15.8, 7.2), (28, 7.2), (28, -1)]; c.fill(q, EN); c.ell(21.5, 1.8, 3.2, 1.1, ENL, .6, .95); c.ell(21, 1.1, 1.6, .4, ENH, .25, .8); c.rect(16.6, 5.4, 28, 7.4, END, .7, .8); c.gold([(17.4, -1), (16.6, 3), (15.8, 7.2)], .8); c.rect(-1, 7.2, 27, 10, hx("#2f1f19")); c.line([(-1, 7.2), (27, 7.2)], .4, GOLD)
    c.fill([(8.4, -1), (12.6, -1), (13.2, 7.0), (9.0, 7.0)], LINE); c.fill([(8.7, -1), (12.3, -1), (12.9, 7.0), (9.3, 7.0)], hx("#6f4736")); c.rect(8.6, -1, 13, 1.6, hx("#94654e"), .4, .7); rivet(c, 10.9, 4.2, .6); c.put()
    # ---- helm, islands of ../head/shape.py
    c = C("hstrap", (0, 0, 5, 14), EN); c.rect(1, -1, 2.6, 13, ENL, .4, .95); c.rect(3.2, -1, 6, 15, END, .5, .7); c.gold([(.95, -1), (.95, 15)], .4); c.gold([(4.05, -1), (4.05, 15)], .4); c.rect(-1, 12.2, 6, 15, LINE); c.rect(-1, 12.5, 6, 15, GOLD); c.rect(-1, 12.7, 6, 13.1, GL, .05); c.put()
    c = C("hyoke", (0, 0, 5, 9), GOLD); c.rect(.7, -1, 2.3, 10, GL, .3, .9); c.rect(3.5, -1, 6, 10, GD, .3, .8); rivet(c, 2.5, 1.5, .55); c.line([(-1, 3.3), (6, 3.3)], .25, LINE); c.put()
    c = C("hside", (0, 0, 10, 20), hx("#33251f")); c.rect(-1, 1.4, 11, 4.4, hx("#5a453b"), .7, .9); [c.line([(x, -1), (x, 8)], .16, hx("#1f1512"), .04, .8) for x in np.arange(0, 11, .9)]; c.rect(-1, 8.6, 11, 12.1, LINE); c.rect(-1, 8.9, 11, 11.8, GOLD); c.rect(-1, 9.2, 11, 10, GL, .12); c.rect(-1, 11.1, 11, 11.8, GD, .12); [rivet(c, x, 10.4, .35) for x in np.arange(.6, 10, 1.25)]
    c.rect(-1, 12.1, 11, 21, EN); c.rect(-1, 12.1, 11, 13.4, END, .4, .9); c.rect(2.6, 13.6, 7.4, 21, ENL, .7, .85); c.rect(-1, 12.1, 1.6, 21, END, .8, .7); c.rect(8.4, 12.1, 11, 21, END, .8, .7); c.put()
    c = C("hcup", (-5, -5, 5, 5), EN); c.ell(-.4, -1.8, 3.6, 2.2, ENL, .7, .95); c.ell(.2, 3.2, 3.6, 1.2, END, .7, .8); P = circ(0, 0, 4.4); c.line(P + P[:2], .9, LINE); c.line(P + P[:2], .65, GOLD); c.line(circ(-.08, -.12, 4.5)[24:47], .25, GL, .03); c.fill(circ(0, 0, 1.95), LINE); c.fill(circ(0, 0, 1.75), GOLD); c.fill(circ(0, 0, 1.25), LINE); c.fill(circ(0, 0, 1.1), GEMD); c.fill(circ(0, .12, .85), GEM, .08); c.fill(circ(-.25, -.3, .4), GEML, .08); GEMS.append((c, circ(0, 0, 1.1), 255)); c.put()
    c = C("hband", (0, 0, 38, 6), GOLD); c.rect(-1, -1, 39, 1.4, GL, .15); c.rect(-1, 1.8, 39, 2.8, GD, .2); c.rect(-1, 2.9, 39, 4.3, GL, .3, .85); c.rect(-1, 5.4, 39, 8, GD, .2, .9); [c.line([(-1, y), (39, y)], .25, LINE, .03) for y in (1.5, 4.7)]; c.put()
    c = C("hgem", (-4.2, -4.2, 4.2, 4.2), GEM); D = [(0, -6), (6, 0), (0, 6), (-6, 0)]; [c.fill([(0, 0), D[a], D[b]], hx(k)) for k, a, b in (("#c9fff8", 0, 3), ("#7bf0ee", 0, 1), ("#2fb4cc", 3, 2), ("#1c8fb0", 1, 2))]; c.fill([(-.4, -3), (-2, -.8), (-.6, -1)], (255, 255, 255), .1, .95); GEMS.append((c, [(-5, -5), (5, -5), (5, 5), (-5, 5)], 255)); c.put()
    c = C("hleaf", (0, 0, 11, 6), GOLD); c.rect(-1, .6, 12, 2.4, GL, .2, .9); c.rect(-1, 4.2, 12, 7, GD, .3, .9); c.line([(0, 3), (5, 3.3), (11, 3)], .22, LINE); c.put()
    C("hdark", (0, 0, 1, 1), GD).put(); C("dark", (0, 0, 1, 1), hx("#1f3b47")).put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "medic_g1.png")); g = Image.new("L", (1024, 1024))
    for c, P, v in GEMS: x, y, *_ = ISL[c.isl]; ImageDraw.Draw(g).polygon([(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in map(c.px, P)], fill=v)
    g.convert("RGB").save(os.path.join(HERE, "medic_g1_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
