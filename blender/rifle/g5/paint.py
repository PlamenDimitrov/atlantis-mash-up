"""Paints rifle_g5.png and rifle_g5_glow.png for the Shogun set: bright red lacquer, black cloth and scales with grey edges, gold and brass,
bamboo and paper, a weak warm glow in the spyglass lens and the kettle dial."""
import os, math, random
import numpy as np
from canvas import *
from shape import *
import headpaint
HERE = os.path.dirname(os.path.abspath(__file__)); SKIN, SKS, SKL = headpaint.SKIN, headpaint.SKS, headpaint.SKL
INK = hx("#1c1210")
R_, RD, RDD, RL, RLL = hx("#cb3328"), hx("#94201c"), hx("#561110"), hx("#ec6048"), hx("#ffc2a6")       # red lacquer
CR, CRD, CRL = hx("#bd3029"), hx("#7f1c1a"), hx("#de5a48")                                            # red cloth and cord
K_, KD, KDD, KL, KLL = hx("#4d4a47"), hx("#343130"), hx("#201d1c"), hx("#75706a"), hx("#a8a29a")      # black cloth and scales
G_, GD_, GDD, GL_, GLL = hx("#dca63a"), hx("#9a6a22"), hx("#5a3a12"), hx("#fbd878"), hx("#fff6cf")    # gold
BR, BRD, BRL = hx("#cc9838"), hx("#835620"), hx("#f7d57c")                                            # brass
BA, BAD, BAL = hx("#c9a45e"), hx("#8a6530"), hx("#ecd498")                                            # bamboo
PA, PAD_, PAL = hx("#e2cfa4"), hx("#a88f65"), hx("#f8edd0")                                           # paper
RO, ROD, ROL = hx("#c0a067"), hx("#7a5c34"), hx("#e8d09a")                                            # hemp cord
WO, WD, WL = hx("#b07a45"), hx("#724a26"), hx("#d8a56c")                                              # wood
LE, LD, LL = hx("#8d5330"), hx("#5a3119"), hx("#b87a4c")                                              # leather
RP, KP = (RDD, R_, RL, RLL), (KDD, K_, KL, KLL)

def folds(c, y0, y1, xs, w, dark, lite, al=.8):
    for i, x in enumerate(xs):
        q = [(x, y0), (x + w*(.5 if i % 2 else -.5), (y0 + y1)/2), (x - w*.2, y1)]; c.line(q, w, dark, w*.3, al, True, 2); c.line([(a + w*.85, b) for a, b in q], w*.6, lite, w*.28, al*.85, True, 2)
def crease(c, Q, w=.8, dark=KD, lite=KL):
    s = c.up()
    for q in Q: c.line(q, w, dark, .2, .85, True, 2); c.line([(x, z - s*w*1.1) for x, z in q], w*.6, lite, .2, .8, True, 2)
def cloth(c, Q, w=2.6):
    """Broad soft folds: a light grey ridge with a dark valley on its lower side."""
    s = c.up()
    for q in Q:
        c.line([(x + w*.3, z - s*w*.62) for x, z in q], w*.8, KD, w*.2, .95, True, 2); c.line(q, w, KL, w*.22, .95, True, 2); c.line([(x - w*.06, z + s*w*.12) for x, z in q], w*.3, KLL, w*.12, .6, True, 2)
def scales(c, P, x0, x1, y0, y1, sx, sy, pal, inner=.84):
    """Fish scales inside the outline P, tips from y0 (top) to y1 (bottom); every row lies over the one below."""
    c.mask(P); s = 1 if y1 > y0 else -1; n = int(abs(y1 - y0)/sy) + 2; e, b, l, h = pal; T = np.linspace(0, math.pi, 9)
    for j in range(n, -2, -1):
        y = y0 + s*sy*j
        for i in range(int((x1 - x0)/sx) + 2):
            x = x0 + sx*(i + .5*(j % 2)); A = lambda k: [(x + sx*.5*k*math.cos(t), y + s*sy*(.45 + 1.15*k*math.sin(t)**.8)) for t in T]
            top = [(x - sx*.5, y - s*sy*.2), (x + sx*.5, y - s*sy*.2)]; c.fill(A(1.04) + top, e); c.fill(A(inner) + top, b); c.line([(p, q - s*sy*.16) for p, q in A(inner*.86)[1:-1]], sy*.13, l, 0, .95); c.line([(p, q - s*sy*.2) for p, q in A(inner*.82)[4:7]], sy*.12, h, 0, .8)
    c.clip = None
def gold(c, P, w, curve=False, col=G_, lite=GL_, dark=GD_):
    c.line(P, w*1.45, INK, 0, 1, curve); c.line(P, w, col, 0, 1, curve); s = c.up(); c.line([(p[0] + .12*w, p[1] - s*.26*w) for p in P], w*.3, dark, 0, .9, curve); c.line([(p[0] - .08*w, p[1] + s*.16*w) for p in P], w*.3, lite, 0, 1, curve)
def cord(c, P, w, col=CR, dark=CRD, lite=CRL, step=None):
    """A twisted cord along P."""
    q = np.array(P, float); q = cat(q, 40) if len(q) > 2 else q; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); at = lambda s: np.array([np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])]); c.line(q, w*1.4, INK); c.line(q, w, col)
    for s in np.arange(0, L[-1], step or w*.75):
        a, b = at(s), at(min(s + .1, L[-1]) if s < L[-1] - .1 else s); d = b - a
        if np.linalg.norm(d) < 1e-6: continue
        d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); c.line([a - n*w*.42 - d*w*.2, a + n*w*.42 + d*w*.2], w*.16, dark); c.line([a + d*w*.3 - n*w*.2, a + d*w*.4 + n*w*.25], w*.2, lite, 0, .85)
def riv(c, x, y, r): c.ell(x, y, r*1.35, r*1.35, INK); c.ell(x, y, r, r, G_); c.ell(x - r*.25, y + c.up()*r*.3, r*.45, r*.45, GLL)
def lame(c, x0, x1, ya, yb, seed=0, laces=9, first=False):
    """One lacquered lame from ya (top, in the shadow of the one above) to yb with a light edge and black lacing."""
    h = yb - ya; c.rect(x0, ya, x1, yb, R_); c.rect(x0, ya, x1, ya + h*.26, RD, h*.08, .95); c.rect(x0, ya + h*.34, x1, ya + h*.6, RL, h*.1, .85); c.rect(x0, yb - h*.2, x1, yb, RD, h*.08, .7); c.rect(x0, yb - h*.13, x1, yb - h*.05, RL, .02, .9); c.rect(x0, yb - h*.05, x1, yb + h*.03, INK)
    W = x1 - x0
    for i in range(laces):
        x = x0 + W*(i + .5)/laces
        for d in (-1, 1): X = x + d*W*.011; c.rect(X - W*.0085, ya + h*.12, X + W*.0085, ya + h*.62, INK); c.rect(X - W*.004, ya + h*.18, X + W*.002, ya + h*.52, KLL, 0, .8)

def main():
    start(ISL, KD); headpaint.main()
    # ---- helmet
    c = C("helm", (0, 0, 40, HL), R_); V_ = lambda j: HL - np.interp(j, range(10), HV); c.rect(-1, V_(1.4), 41, V_(-1), RD, 2.4, .85); c.rect(-1, V_(.35), 41, V_(-1), RDD, 1.0, .75); c.rect(-1, V_(6), 41, V_(3.6), RD, 3, .35); c.rect(-1, -1, 41, V_(8), RL, 2, .5)
    for x in (9, 27): c.ell(x, V_(2.1), 6, 3.8, RL, 1.5, .95); c.ell(x - .6, V_(2.35), 2.9, 1.7, RLL, .8, .95)
    for x in (4.2, 8.4, 12.4, 16.2, 23.8, 27.6, 31.6, 35.8):          # soft ridges run from the bowl into the fin
        Q = [(x, V_(j)) for j in (.7, 2.5, 4.5, 6.5, 9.3)]; c.line(Q, .6, RD, .14, .85); c.line([(a + .75, b) for a, b in Q], .5, RL, .14, .85); Q = Q[2:]; c.line(Q, .55, RDD, .08, .7); c.line([(a + .6, b) for a, b in Q], .35, RLL, .1, .55)
    for x in (2.2, 6.4, 10.5, 14.4, 25.6, 29.6, 33.6, 37.8): c.line([(x, V_(6.3)), (x, V_(9.3))], .4, RD, .06, .9)
    for x, k in ((.3, 1), (39.7, -1)): c.line([(x, V_(0)), (x, V_(7.2))], .8, RLL, .2, .75); c.line([(x + k*.9, V_(0)), (x + k*.9, V_(9))], .5, RDD, .12, .65)
    c.ell(20, V_(7.6), .9, 7, RD, .4, .7); c.rect(-1, -1, 41, .7, RL, .15, .9); c.put()
    c = C("brim", (-16, 0, 16, 6), R_); c.rect(-17, -1, 17, 1.6, RD, .6, .9); c.ell(0, 2.8, 8, .8, RLL, .5, .9); c.rect(-17, 5.1, 17, 7, RDD); gold(c, [(-17, 4.45), (17, 4.45)], .95); c.put()
    c = C("guard", (0, 0, 60, 26), R_)
    for i in range(4): lame(c, -1, 61, i*6.5, (i + 1)*6.5, i, 15)
    for x in (14, 46): c.rect(x - 4, 0, x + 4, 26, RL, 2.5, .28)
    gold(c, [(-1, 25.1), (61, 25.1)], 1.0); [gold(c, [(x, -1), (x, 27)], 1.0) for x in (.8, 59.2)]; c.put()
    c = C("gin", (0, 0, 10, 10), hx("#6b1614")); c.rect(3, -1, 11, 11, RDD, 1.5, .9); c.put()
    c = C("gold", (0, 0, 10, 24), G_); c.rect(3, -1, 7.2, 25, GD_, .8, .95); c.rect(4.3, -1, 6, 25, GDD, .7, .5); c.rect(8.2, -1, 9.4, 25, GLL, .35, .95); c.rect(.6, -1, 1.6, 25, GL_, .35, .95); c.put()
    c = C("medal", (-5, -5, 5, 5), GD_); c.ell(0, 0, 4.9, 4.9, G_); c.ell(0, 0, 3.7, 3.7, INK); c.ell(0, 0, 3.4, 3.4, G_); c.ell(0, .6, 2.8, 2.4, GD_, .5, .8); c.ell(-.7, -1, 1.7, 1.4, GLL, .4, .95); c.put()
    c = C("wing", (-5, -5, 5, 5), R_); c.ell(-1, -1.2, 2.6, 2, RL, .7, .95); c.ell(-1.4, -1.6, 1, .7, RLL, .3, .9); c.rect(-4, 2, 4, 4, RD, .6, .8); gold(c, [(-4.2, -4.2), (4.2, -4.2), (4.2, 4.2), (-4.2, 4.2), (-4.2, -4.2)], 1.1); c.fill([(0, -1.5), (1.5, 0), (0, 1.5), (-1.5, 0)], INK); c.fill([(0, -1.2), (1.2, 0), (0, 1.2), (-1.2, 0)], GL_); c.put()
    c = C("spy", (0, 0, 14, 12), BR); c.rect(4, -1, 10, 13, BRD, 1.2, .8); c.rect(11.4, -1, 13, 13, GLL, .5, .9); c.rect(.6, -1, 2, 13, BRL, .5, .9)
    for y in (4.1, 8.2): c.rect(-1, y - .25, 15, y + .25, INK); c.rect(-1, y + .3, 15, y + .8, BRL, .05, .9)
    c.rect(-1, 10.9, 15, 11.3, INK); c.put()
    c = C("lens", (-5, -5, 5, 5), hx("#b06a18")); c.ell(0, 0, 4.4, 4.4, hx("#e8a532"), .4); c.ell(.3, .5, 3.1, 3.0, hx("#ffd873"), .7); c.ell(-1.3, -1.4, 1.3, .9, hx("#fffbe6"), .25); c.glow([(2.6*math.cos(t/8*math.pi), 2.6*math.sin(t/8*math.pi)) for t in range(16)]); c.put()

    # ---- jacket front, back
    ZT_, ZB_ = B.ZT, B.ZB
    c = C("tfront", (-26, ZT_, 26, ZB_), K_); [c.rect(s*27, 146, s*20.5, 90, KD, 1.6, .85) for s in (-1, 1)]; c.rect(-27, 100, 27, 90, KD, 1.6, .7)
    cloth(c, [[(-21, 117), (-16, 109), (-12, 96)], [(-23, 107), (-19, 101), (-15, 94)], [(21, 117), (17, 108), (12, 101)], [(23, 106), (18, 100), (11, 97)], [(14, 113), (8, 108), (0, 106)], [(12, 104), (6, 101), (-2, 100)]], 2.3); cloth(c, [[(-24, 128), (-21, 122), (-20, 114)], [(24, 128), (21, 122), (20, 114)], [(-20, 137), (-17, 133), (-16, 129)], [(20, 137), (17, 133), (16, 129)]], 2.0)
    F = [(.5, 122), (-3.5, 113), (-6.8, 103), (-8.5, 91)]; c.line([(x - 1.3, z - .3) for x, z in F], 2.6, KDD, .7, .9, True); c.line([(x + 1.9, z) for x, z in F], 3.9, KL, .12, 1, True); c.line([(x + 2.3, z) for x, z in F], 2.5, K_, .25, 1, True); c.line([(x + .15, z) for x, z in F], .5, KLL, .05, 1, True); c.line([(x + 4.1, z) for x, z in F], .45, KDD, .08, .9, True)
    LP_ = [np.array((a/90*26, z)) for a, z in LAP]
    for s_ in (-1, 1):          # the two collar bands, light along the folded edge
        G = lambda k: [(s_*(p + (np.array([-d[1], d[0]])*k))[0], (p + (np.array([-d[1], d[0]])*k))[1]) for p, d in ((p, (LP_[min(i + 1, 5)] - LP_[max(i - 1, 0)])/np.linalg.norm(LP_[min(i + 1, 5)] - LP_[max(i - 1, 0)])) for i, p in enumerate(LP_))]
        c.line(G(0), 5.6, KDD, .3, 1); c.line(G(0), 4.5, KL); c.line(G(.5), 2.4, K_, .5, .9); c.line(G(-1.75), .7, KLL, .08); c.line(G(1.9), .6, KLL, .08, .8)
    a2x = lambda a: a/90*26; U = np.linspace(-1, 1, 17); PL = [(a2x(CA*u), chest_z(u)[0]) for u in U] + [(a2x(CA*u), chest_z(u)[1]) for u in U[::-1]]; c.fill([(x, z - 1.2) for x, z in PL], KDD, .8, .8); c.fill(PL, R_); c.ell(-8, 124, 5, 2.4, RL, 1, .9); c.ell(8, 124, 5, 2.4, RL, 1, .9); gold(c, PL + PL[:1], 1.1)          # also under the plate: this is what LOD2 shows
    BT = [(a, B.strap_pt(a, 0, 0)[2]) for a in np.linspace(-90, 58, 13)]; BT = [(-a2x(a), z) for a, z in BT]; c.line([(x, z - .8) for x, z in BT], 4.6, INK, .5, .8); c.line(BT, 4.0, BA); c.line([(x, z + .9) for x, z in BT], 1.0, BAL, .2)
    for s in (-1, 1): c.line([(s*19.5, 136), (s*17.2, 129.6)], 3.6, INK); c.line([(s*19.5, 136), (s*17.2, 129.6)], 2.9, R_); c.line([(s*19.2, 136), (s*16.9, 129.8)], .7, RL, .1)
    c.rect(-27, 146, 27, 143, SKIN); c.put()
    c = C("tback", (0, ZT_, 26, ZB_), K_); c.rect(20.5, 146, 27, 90, KD, 1.6, .85); c.rect(-1, 101, 27, 90, KD, 1.6, .7); c.ell(0, 116, 11, 12, KDD, 2.5, .7); cloth(c, [[(24, 128), (20, 121), (17.5, 112)], [(25, 116), (20, 107), (14, 101)], [(21, 137), (15, 133), (6, 132)], [(24, 104), (17, 99), (9, 97)], [(16, 128), (11, 128.5), (4, 127)]], 2.4)
    for w, col in ((3.4, INK), (2.7, LE)): c.line([(13, 136), (14, 122), (19, 113), (27, 109.5)], w, col, 0, 1, True)
    c.line([(12.4, 136), (13.4, 122), (18.4, 113.4), (27, 110)], .6, LL, 0, 1, True)
    Q = [(4.6, 109), (6.6, 103.5), (9.4, 101.6), (10.6, 104)]; c.line(Q, 3.4, INK, 0, 1, True); c.line(Q, 2.7, BR, 0, 1, True); c.line([(x - .4, z + .5) for x, z in Q], .8, BRL, .1, 1, True); c.rect(-1, 146, 27, 143, SKIN); c.put()
    c = C("sleeve", (-19, -9, 19, 28), K_); c.rect(-20, -10, 20, 5, KD, 2, .7); [c.rect(s*13.5, -10, s*20, 29, KD, 2, .7) for s in (-1, 1)]; cloth(c, [[(-12, 6), (-7, 11), (-5, 17)], [(-3, 9), (0, 13), (1, 18)], [(12, 6), (8, 11), (6, 17)], [(-16, 9), (-13, 13), (-11, 18)], [(16, 10), (14, 14), (12, 18)]], 1.9); cloth(c, [[(-14, 23), (-7, 22), (1, 24)], [(3, 22.4), (9, 23), (15, 25)]], 1.5); folds(c, 15, 18.4, range(-18, 19, 4), .7, KD, KL)
    for y in (18.9, 20.2): cord(c, [(-20, y), (20, y)], 1.3)
    c.rect(-20, 26.0, 20, 26.5, KL, .1); c.rect(-20, 26.6, 20, 29, KDD); c.put()
    c = C("collar", (0, 0, 26, 6), KL); c.rect(-1, 1.4, 27, 7, K_, .2); c.rect(-1, 4.4, 27, 7, KD, .5); c.rect(-1, .2, 27, .8, KLL, .1, .9); c.put()
    # ---- wave plate: x along the chest, y 0 at the upper edge
    c = C("chest", (-17, 0, 17, 14), R_); c.rect(-18, -1, 18, 4, RL, 1.4, .8); c.rect(-18, 10.5, 18, 15, RD, 1.4, .9); [c.ell(s*9 - .6, 3.4, 3.6, 1.2, RLL, .6, .9) for s in (-1, 1)]
    for s in (-1, 1):
        for x, y, r in ((s*9.2, 6.6, 2.6), (s*4.0, 8.2, 1.9), (s*13.2, 9.2, 1.8)):
            W = [(x + s*r*(1 - t/9.5)*math.cos(t), y - r*(1 - t/9.5)*math.sin(t)) for t in np.linspace(-.4, 6.6, 30)]; W = [(x + s*r*2.0, y + r*1.25), (x + s*r*1.35, y + r*.8)] + W; c.line([(a, b + .22) for a, b in W], .62, RD, .05, 1, True); c.line(W, .34, RL, .02, 1, True)
        for y in (10.2, 11.4): c.line([(s*2, y + .3), (s*6, y - .4), (s*10, y + .4), (s*15.5, y - .1)], .5, RD, .06, .9, True)
    gold(c, [(-16.4, .65), (16.4, .65), (16.4, 13.35), (-16.4, 13.35), (-16.4, .65)], 1.25); [riv(c, x, y, .5) for x in (-14.6, 14.6) for y in (2.4, 11.6)]; c.put()
    c = C("bamboo", (0, 0, 46, 7), BA); c.rect(-1, 5, 47, 8, BAD, .6, .95); c.rect(-1, 1.6, 47, 2.9, BAL, .4, .95); c.rect(-1, -1, 47, .7, BAD, .3, .8); r = random.Random(3)
    for i in range(26): x, y = r.uniform(0, 44), r.uniform(1, 6); c.line([(x, y), (x + r.uniform(2, 5), y)], .16, r.choice((BAD, BAL)), 0, .7)
    for x in (4, 10.5, 17, 23.5, 30, 36.5, 43): c.rect(x - .55, -1, x + .55, 8, BAD, .1); c.rect(x - .2, -1, x + .2, 8, INK, .05, .85); c.rect(x + .5, -1, x + 1.0, 8, BAL, .1, .95)
    c.put()
    c = C("shoulder", (-11, 0, 11, 20), R_)
    for i in range(4): lame(c, -12, 12, i*5, (i + 1)*5, i, 7)
    c.rect(-4, 0, 3, 20, RL, 2, .28); gold(c, [(-10.3, .8), (10.3, .8), (10.3, 19.2), (-10.3, 19.2), (-10.3, .8)], 1.4); c.fill([(-3, 18.8), (0, 16.6), (3, 18.8)], INK); c.fill([(-2.4, 18.8), (0, 17.1), (2.4, 18.8)], GL_); c.put()

    # ---- back pack
    c = C("kettle", (-20, 0, 20, 21), BR); c.rect(-21, 14, 21, 22, BRD, 2.4, .85); c.rect(-21, 18, 21, 22, GDD, 1.4, .8); c.ell(-6, 4.6, 6, 2.8, BRL, 1.5, .95); c.ell(-7.4, 4, 2.8, 1.2, GLL, .6, .95); c.ell(11, 13.8, 4.5, 1.4, BRL, 1, .6); [c.rect(s*15, -1, s*21, 22, BRD, 2, .75) for s in (-1, 1)]
    c.rect(-21, 8.6, 21, 11.9, INK, .1); c.rect(-21, 9.0, 21, 11.5, G_); c.rect(-21, 9.2, 21, 9.8, GL_, .1); c.rect(-21, 10.9, 21, 11.5, GD_, .1); [riv(c, x, 10.3, .5) for x in range(-18, 19, 4)]
    [(c.line([(x, 12), (x, 21)], .3, GDD, .05), c.line([(x + .4, 12), (x + .4, 20)], .22, BRL, .05, .8)) for x in (-9, 9)]; c.put()
    c = C("dial", (-5, -5, 5, 5), GD_); c.ell(0, 0, 4.95, 4.95, G_); c.ell(-.4, -.6, 4.3, 4.2, GL_, .2, .8); c.ell(0, 0, 3.9, 3.9, INK); c.ell(0, 0, 3.6, 3.6, hx("#f3d58c")); c.ell(0, 0, 2.7, 2.7, hx("#fff0c0"), .8); c.glow([(3.3*math.cos(t/10*math.pi), 3.3*math.sin(t/10*math.pi)) for t in range(20)])
    for i in range(9): t = math.radians(-210 + 30*i); c.line([(2.5*math.cos(t), 2.5*math.sin(t)), (3.2*math.cos(t), 3.2*math.sin(t))], .32, INK)
    c.line([(-.8, .9), (1.9, -2.0)], .5, CRD); c.ell(0, 0, .65, .65, INK); c.put()
    c = C("pipe", (0, 0, 14, 8), BR); c.rect(4, -1, 10, 9, BRD, 1.2, .8); c.rect(11.6, -1, 13.2, 9, GLL, .5, .9); c.rect(-1, 4.0, 15, 4.3, INK); c.rect(-1, 4.5, 15, 5.8, BRL, .3, .8); c.rect(-1, 6.4, 15, 9, KDD); c.put()
    c = C("umb", (0, 0, 25, 28), PA)
    for i in range(12): x = i*25/12; c.rect(x - .2, -1, x + .35, 29, PAD_, .12, .95); c.rect(x + .7, -1, x + 1.2, 29, PAL, .15, .95)
    c.rect(9, -1, 17, 29, PAD_, 2, .4); r = random.Random(5); [c.rect(-1, y, 26, y + 1.0, PAD_, .3, .7) for y in (0, 27)]
    for y in (8.3, 19.7): cord(c, [(-1, y - .9), (26, y - .9)], 1.2); cord(c, [(-1, y + .6), (26, y + .6)], 1.2)
    c.put()
    c = C("umbend", (-5, -5, 5, 5), PAD_); S_ = [(t*.33*math.cos(t), t*.33*math.sin(t)) for t in np.linspace(.6, 14.2, 90)]; c.line(S_, 1.2, PA); c.line(S_, .4, PAL); c.ell(0, 0, 1.3, 1.3, INK); c.put()

    # ---- trousers, sash, skirt
    C("pelvis", (0, 0, 1, 1), KD).put()
    c = C("leg", (-24, 92, 24, 42), K_); c.rect(-25, 93, 25, 72, KD, 2.4, .8); [c.rect(s*15, 93, s*25, 41, KD, 3, .7) for s in (-1, 1)]; c.ell(0, 61, 7, 5, KL, 2.5, .6)
    cloth(c, [[(-9, 78), (-10, 67), (-6, 56)], [(1, 76), (3, 66), (1, 56)], [(12, 77), (11, 66), (8, 56)], [(-20, 74), (-18, 64), (-14, 55)], [(21, 74), (19, 64), (16, 55)]], 2.4); cloth(c, [[(-12, 60), (-5, 56.6), (2, 57)], [(14, 60), (8, 56.8), (4, 56.6)]], 1.8); folds(c, 56.5, 51.4, range(-22, 23, 4), .95, KD, KL)
    for y in (50.9, 49.2): cord(c, [(-25, y), (25, y)], 1.4)
    c.rect(-25, 48.2, 25, 41, KD, .4, .8); c.put()
    c = C("belt", (0, 0, 46, 10.6), CR); c.rect(-1, -1, 47, 1.2, CRL, .5, .8); c.rect(-1, 8.8, 47, 12, CRD, .6, .9)
    for i, (y0, y1, y2) in enumerate(((3.0, 3.8, 2.6), (6.6, 5.8, 6.9))): P = [(-1, y0), (14, y1), (30, y2), (47, y0)]; c.line(P, .5, RDD, .06, 1, True); c.line([(x, y + .6) for x, y in P], .5, CRL, .12, 1, True)
    for a, b, d in (((0, 1.6), (10, 2.0), (20, 1.4)), ((4, 4.8), (13, 5.0), (24, 4.4)), ((26, 1.4), (34, 1.8), (43, 1.5)), ((0, 8.2), (9, 7.6), (20, 8.4)), ((27, 5.0), (35, 4.6), (44, 5.2)), ((25, 8.6), (35, 8.0), (45, 8.4))): c.line([a, b, d], .55, CRD, .12, .9, True, 2); c.line([(x, y + .6) for x, y in (a, b, d)], .4, CRL, .12, .9, True, 2)
    c.put()
    c = C("knot", (-4, -3.4, 4, 3.4), CR); c.ell(-.6, -1.2, 2.6, 1.4, CRL, .7, .9); c.rect(-5, 2, 5, 4, CRD, .6, .8)
    for q in ([(-2.4, -3.2), (-1.0, 0), (-1.6, 3.2)], [(2.4, -3.2), (1.0, 0), (1.6, 3.2)], [(-3.8, -.6), (-2.4, .2), (-1.4, .2)], [(3.8, -.6), (2.4, .2), (1.4, .2)]): c.line(q, .4, RDD, .06, 1, True); c.line([(x - .45, y) for x, y in q], .3, CRL, .08, .9, True)
    c.put()
    c = C("sasht", (-3, 0, 3, 14), CR); c.rect(-4, -1, 4, 3, CRD, 1, .9); [(c.line([(x*.5, 0), (x, 7), (x*1.1, 13.6)], .45, CRD, .1, 1, True), c.line([(x*.5 + .5, 0), (x + .5, 7), (x*1.1 + .5, 13.6)], .4, CRL, .1, 1, True)) for x in (-1.5, .7)]; c.rect(-4, 13.2, 4, 15, RDD, .1, .8); [c.rect(s*2.8, -1, s*4, 15, CRL, .05, .9) for s in (-1, 1)]; c.put()
    c = C("skirt", (0, 0, 21, 25.5), KDD); P = [(-1, -1), (22, -1), (22, 19.4), (-1, 19.4)]; scales(c, P, -1, 22, -.5, 19, 3.5, 2.7, KP); c.rect(-1, -1, 22, 6, KDD, 2, .5)
    for y in (7.4, 13.0):
        c.rect(-1, y - .12, 22, y + .18, INK); c.rect(-1, y + .2, 22, y + .5, KLL, .05, .8)
        for x in (5, 10.5, 16): c.line([(x, y - 1.1), (x, y + 1.3)], 1.0, INK); c.line([(x, y - 1.0), (x, y + 1.2)], .65, CR); c.line([(x - .15, y - .8), (x - .15, y + .4)], .25, CRL)
    gold(c, [(1.0, -1), (1.0, 18.7), (22, 18.7)], 1.4); riv(c, 2.6, 17.2, .55); P = [(-1, 19.9), (22, 19.9), (22, 26), (-1, 26)]; scales(c, P, -1, 22, 19.6, 25, 2.1, 1.7, RP); c.rect(-1, 19.7, 22, 21, INK, .5, .7); gold(c, [(.5, 20), (.5, 24.9), (22, 24.9)], .9, col=BR, dark=BRD, lite=BRL); c.put()
    c = C("tongue", (-8, 0, 8, 21), K_); scales(c, [(-9, -1), (9, -1), (9, 22), (-9, 22)], -8.75, 9, -.5, 21, 3.5, 2.7, KP); c.rect(-9, -1, 9, 4, KDD, 2, .5)
    for y in (7.4, 13.0):
        c.rect(-9, y - .12, 9, y + .18, INK); c.rect(-9, y + .2, 9, y + .5, KLL, .05, .8)
        for x in (-4.6, 4.6): c.line([(x, y - 1.1), (x, y + 1.3)], 1.0, INK); c.line([(x, y - 1.0), (x, y + 1.2)], .65, CR); c.line([(x - .15, y - .8), (x - .15, y + .4)], .25, CRL)
    gold(c, [(-7.2, -1), (-7.2, 20.1), (7.2, 20.1), (7.2, -1)], 1.4); [riv(c, x, 18.4, .55) for x in (-5.6, 5.6)]; c.put()
    c = C("pouch", (-3.5, 4.2, 3.5, -4.2), LE); c.leather(-3.5, 4, 3.5, -4, LD, LL, 4, 22, .4); c.rect(-4, -2.4, 4, -5, LD, .7, .8); F = [(-3.4, 4.4), (3.4, 4.4), (3.3, .8), (0, -1.0), (-3.3, .8)]
    c.fill([(x, z - .4) for x, z in F], INK, .2, .9); c.fill(F, LL); c.fill([(-3.2, 4), (3.2, 4), (3, 2.0), (-3, 2.0)], hx("#d09765"), .5, .8); c.line(F[1:] + F[:1], .25, LD); riv(c, 0, -.2, .6); c.put()
    c = C("coil", (-5, -5, 5, 5), ROD)
    for k in (4.55, 3.6, 2.65, 1.7): cord(c, [(k*math.cos(t), k*math.sin(t)) for t in np.linspace(0, 2*math.pi, 25)], .72, RO, ROD, ROL, .6)
    c.ell(0, 0, 1.2, 1.2, KDD, .1); c.rect(-1.3, -5.2, 1.3, -1.2, INK); [cord(c, [(-1.1, y), (1.1, y)], .65, RO, ROD, ROL, .5) for y in (-4.6, -3.7, -2.8, -1.9)]; c.put()

    # ---- gloves
    c = C("fore", (-14, 24.8, 14, 41.4), K_); crease(c, [[(-13, 32), (-10, 31), (-7, 32)], [(13, 31), (10, 30), (7, 31.4)], [(-13, 36), (-10, 35), (-7, 36)]], .7); P = [(-5.8, 25.8), (5.8, 25.8), (5.8, 37.4), (-5.8, 37.4)]; c.fill(P, R_); scales(c, P, -7, 7, 25.4, 37, 2.6, 2.0, RP); gold(c, P + P[:1], 1.0)
    for s in (28.4, 29.6): [cord(c, [(k*5.9, s), (k*15, s)], .95) for k in (-1, 1)]
    c.rect(-15, 40.2, 15, 42, KD); c.put()
    c = C("bracer", (-6.5, 0, 6.5, 12), R_); scales(c, [(-7, -1), (7, -1), (7, 13), (-7, 13)], -7.0, 7, -.6, 12, 2.8, 2.1, RP); c.ell(-1.6, 4, 2.4, 3.6, RL, 1.4, .35); gold(c, [(-5.85, .65), (5.85, .65), (5.85, 11.35), (-5.85, 11.35), (-5.85, .65)], 1.15); c.put()
    c = C("cord", (0, 0, 26, 3.4), RO); [cord(c, [(-1, y), (27, y)], 1.0, RO, ROD, ROL, .8) for y in (.6, 1.7, 2.8)]; c.put()
    c = C("fist", (0, -4.8, 360, 4.8), K_); c.k = abs(c.ky); c.rect(290, -6, 361, 6, KD, .5, .85); c.rect(168, -6, 296, 6, SKIN); c.rect(230, -6, 296, 6, SKS, .5, .75)
    for y in (-3.4, -1.05, 1.25, 3.5): c.ell(196, y, 24, .55, SKL, .25, .9); c.ell(143, y, 17, .6, KL, .3, .9); c.rect(166, y - 1.1, 171, y + 1.1, INK); c.rect(160, y - 1.05, 166, y + 1.05, KL)
    [c.rect(112, y - .13, 294, y + .13, KDD, .05) for y in (-2.25, .15, 2.35)]
    c.rect(10, -4.4, 106, 4.4, INK); c.rect(15, -4.1, 101, 4.1, G_); c.rect(15, 3.2, 101, 3.9, GL_, .1); c.rect(15, -4.1, 101, -3.7, GD_, .1); c.rect(25, -3.4, 91, 3.4, INK); scales(c, [(27, -3.2), (89, -3.2), (89, 3.2), (27, 3.2)], 20, 95, 3.6, -3.4, 26, 1.7, RP); c.put()
    c = C("palm", (0, 0, 24, 9), K_); c.rect(-1, -1, 25, 1.4, KD, .5, .9); c.ell(18, 5, 5, 3, KL, 1.1, .8); c.put()
    c = C("finger", (0, 0, 8, 10), K_); c.ell(4, 3, 3, 1.6, KL, .6, .8); c.rect(-1, 5.2, 9, 11, SKIN); c.rect(-1, 6.5, 9, 8, SKL, .6, .7); c.rect(-1, 4.7, 9, 5.3, INK); c.put()

    # ---- boots
    c = C("boot", (-17, 48, 17, 6.5), K_); [c.rect(s*13.5, 49, s*18, 6, KD, 1.8, .7) for s in (-1, 1)]; c.rect(-18, 12, 18, 6, KD, 1.5, .7); crease(c, [[(-15, 34), (-12, 31), (-8, 31.6)], [(15, 30), (12, 27), (8, 28)], [(-15, 24), (-12, 21.6), (-8, 22)], [(15, 14), (12, 12), (8, 12.6)], [(-14, 13), (-10, 11), (-6, 11.6)]], 1.0)
    P = [(-3.5, 49), (3.5, 49), (5.6, 44), (5.6, 14), (-5.6, 14), (-5.6, 44)]; c.fill(P, R_); scales(c, P, -7, 7, 48, 14, 3.2, 3.2, RP); gold(c, P + P[:1], 1.0)
    for y in (43.2, 41.7, 18.4, 16.9): [cord(c, [(k*5, y), (k*18, y)], 1.2) for k in (-1, 1)]
    c.rect(-18, 49, 18, 47.4, KL, .15); c.put()
    c = C("shin", (-6, 0, 6, 37), R_); scales(c, [(-7, -1), (7, -1), (7, 38), (-7, 38)], -7.0, 7, -.8, 37, 2.8, 2.7, RP); c.ell(-1.2, 4.6, 2.6, 2, RL, 1.2, .5); c.ell(-1.4, 17, 1.6, 7, RL, 1.4, .35)
    gold(c, [(-5.3, .8), (5.3, .8), (5.3, 36.2), (-5.3, 36.2), (-5.3, .8)], 1.15)
    for y in (7.4, 31.2):
        for d in (0, 1.4): cord(c, [(-7, y + d), (7, y + d)], 1.15)
        c.ell(0, y + .7, 1.5, 1.4, INK); c.ell(0, y + .7, 1.15, 1.05, CR); c.ell(-.3, y + .3, .5, .4, CRL); [(c.line([(0, y + 1.4), (s*1.9, y + 3.9)], 1.2, INK), c.line([(0, y + 1.4), (s*1.8, y + 3.7)], .8, CR)) for s in (-1, 1)]
    c.put()
    c = C("foot", (0, 0, 27.6, 10), K_); c.rect(-1, -1, 28, 2.0, KL, 1, .8); c.rect(-1, 6.5, 28, 11, KD, 1, .8); c.ell(23, 3.4, 3, 1.6, KLL, .9, .7); crease(c, [[(8, 7), (10, 4), (10.5, 1)], [(12, 7.5), (13.6, 5), (14, 2)]], .7)
    c.line([(20.2, .1), (28, .1)], 1.1, INK); c.line([(20.6, .9), (28, .9)], .4, KLL, .1, .8)          # the split between the toes
    T = [(20.6, -.2), (18, 3.6), (13.6, 10.4)]; c.line(T, 2.1, INK, 0, 1, True); c.line(T, 1.6, LE, 0, 1, True); c.line([(x - .35, y - .3) for x, y in T], .45, LL, 0, 1, True); c.rect(-1, 9.3, 28, 11, INK, .2, .8); c.put()
    c = C("wood", (0, 0, 78, 3), WO); c.rect(-1, -1, 79, .45, WL, .05); c.rect(-1, 1.45, 79, 4, WD, .1); c.rect(-1, 1.35, 79, 1.6, INK)
    for a, b in ((13, 19), (25, 27), (58, 62), (69, 73)): c.rect(a, 1.6, b, 4, INK)          # the gaps between the two teeth, painted
    c.put()
    c = C("wtop", (0, 0, 13, 28), WO); r = random.Random(9)
    for i in range(16): x = r.uniform(0, 13); c.line([(x, -1), (x + r.uniform(-.6, .6), 14), (x, 29)], r.uniform(.2, .5), r.choice((WD, WL)), .05, .7, True)
    c.put(); C("dark", (0, 0, 1, 1), KDD).put(); finish(os.path.join(HERE, "rifle_g5"))
if __name__ == "__main__": main()
