"""Paints rifle_g6.png and rifle_g6_glow.png for the Deep Water set: navy sailor cloth, faded red stripes, old polished brass, brown and dark
leather, rope; teal glow in the hat's lantern room, the back lamp and the two bottles."""
import os, math, random
import numpy as np
from canvas import *
from shape import *
import headpaint
HERE = os.path.dirname(os.path.abspath(__file__)); SKIN, SKS, SKL = headpaint.SKIN, headpaint.SKS, headpaint.SKL
INK = hx("#17161c")
N_, ND, NDD, NL, NLL = hx("#425470"), hx("#2c3a53"), hx("#1b2437"), hx("#637a99"), hx("#9aafc6")       # navy cloth
R_, RD, RL = hx("#b94d4c"), hx("#7d2f34"), hx("#dd8076")                                             # faded red
G_, GD_, GDD, GL_, GLL = hx("#bf8d3c"), hx("#7e5523"), hx("#472d13"), hx("#efc668"), hx("#fff3c8")    # old brass
LE, LD, LDD, LL = hx("#84502f"), hx("#54301b"), hx("#331b10"), hx("#b57c4e")                          # brown leather
K_, KD, KDD, KL, KLL = hx("#56535a"), hx("#3a383f"), hx("#242329"), hx("#7f7b82"), hx("#aeaab0")      # dark grey leather
BO, BD, BDD, BL, BLL = hx("#5f4536"), hx("#3f2c22"), hx("#271a14"), hx("#8a6a54"), hx("#b5947a")      # sea boots
RO, ROD, ROL = hx("#b8945c"), hx("#6e4f2b"), hx("#e6cb94")                                            # rope
T_, TD, TL, TLL = hx("#2ecfbb"), hx("#0f827c"), hx("#93f7e6"), hx("#f0fffb")                          # teal light
SH, SHD, SHL = hx("#a59c90"), hx("#5c534b"), hx("#dcd5c9")                                            # barnacles

def cloth(c, Q, w=2.6, pal=(ND, NL, NLL)):
    """Broad soft folds: a light ridge with a dark valley on its lower side."""
    s = c.up(); d, l, ll = pal
    for q in Q: c.line([(x + w*.3, z - s*w*.62) for x, z in q], w*1.0, d, w*.36, .8, True, 2); c.line(q, w*1.25, l, w*.42, .8, True, 2); c.line([(x - w*.06, z + s*w*.12) for x, z in q], w*.4, ll, w*.25, .3, True, 2)
def brass(c, P, w, curve=False):
    c.line(P, w*1.4, INK, 0, 1, curve); c.line(P, w, G_, 0, 1, curve); s = c.up(); c.line([(p[0] + .12*w, p[1] - s*.26*w) for p in P], w*.3, GD_, 0, .9, curve); c.line([(p[0] - .08*w, p[1] + s*.16*w) for p in P], w*.32, GL_, 0, 1, curve); c.line([(p[0] - .1*w, p[1] + s*.2*w) for p in P], w*.12, GLL, 0, .9, curve)
def cord(c, P, w, step=None):
    """A twisted rope along P."""
    q = np.array(P, float); q = cat(q, 40) if len(q) > 2 else q; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); at = lambda s: np.array([np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])]); c.line(q, w*1.25, INK); c.line(q, w, RO)
    for s in np.arange(0, L[-1], step or w*.8):
        a, b = at(s), at(min(s + .1, L[-1]) if s < L[-1] - .1 else s); d = b - a
        if np.linalg.norm(d) < 1e-6: continue
        d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); c.line([a - n*w*.44 - d*w*.25, a + n*w*.44 + d*w*.25], w*.17, ROD); c.line([a + d*w*.3 - n*w*.22, a + d*w*.45 + n*w*.25], w*.24, ROL, 0, .9)
def riv(c, x, y, r): c.ell(x, y, r*1.35, r*1.35, INK); c.ell(x, y, r, r, G_); c.ell(x - r*.25, y + c.up()*r*.3, r*.45, r*.45, GLL)
def metal(c, x0, x1, bands):
    """Polished metal: bands (y from, y to, colour, blur, alpha) across the island."""
    for a, b, col, bl, al in bands: c.rect(x0, a, x1, b, col, bl, al)
def barn(c, x, y, r): c.ell(x, y, r*1.25, r*1.25, INK, 0, .9); c.ell(x, y, r, r, SH); c.ell(x - r*.2, y + c.up()*r*.25, r*.6, r*.55, SHL, r*.12); c.ell(x, y, r*.38, r*.38, SHD)
def button(c, x, y, r=1.0): c.ell(x + .15, y - c.up()*.3, r*1.35, r*1.35, NDD, .15, .9); riv(c, x, y, r)
def anchor(c, x, y, k, col, w):
    s = c.up(); c.line([(x, y + s*2.2*k), (x, y - s*2.6*k)], w, col); c.line([(x - 1.2*k, y + s*1.2*k), (x + 1.2*k, y + s*1.2*k)], w, col); c.line([(x + 2.0*k*math.cos(t), y - s*(.9*k + 1.8*k*math.sin(t))) for t in np.linspace(0, math.pi, 13)], w, col)
    c.line([(x + .7*k*math.cos(t), y + s*(2.7*k + .7*k*math.sin(t))) for t in np.linspace(0, 6.3, 13)], w*.8, col)

def main():
    start(ISL, NDD); headpaint.main()
    # ---- hat. crown: x round (0 = front, 60 = front again), y down from the top
    c = C("crown", (0, 0, 60, 10), N_)
    for y0, y1, b, d, l in ((-1, 1.7, N_, ND, NL), (1.7, 7.0, R_, RD, RL), (7.0, 11, N_, ND, NL)):
        c.rect(-1, y0, 61, y1, b); c.rect(-1, max(y0, 0) + .25, 61, max(y0, 0) + 1.1, l, .25, .75); c.rect(-1, min(y1, 10) - .9, 61, min(y1, 10), d, .3, .85)
    for x in range(-2, 62, 5): c.line([(x, -1), (x + .5, 11)], 1.5, NDD, .5, .28); c.line([(x + 1.7, -1), (x + 2.1, 11)], 1.0, NLL, .4, .22)
    for y in (1.7, 7.0): c.rect(-1, y - .13, 61, y + .13, INK)
    for x0, x1 in ((-1, 15), (45, 61)): c.rect(x0, 3.3, x1, 5.1, INK, .1); c.rect(x0, 3.5, x1, 4.9, LE); c.rect(x0, 3.65, x1, 4.05, LL, .08)      # goggle strap, ends in a stud at the side
    [riv(c, x, 4.2, .6) for x in (14.6, 45.4)]; c.put()
    c = C("brim", (0, 0, 60, 12), N_); c.rect(-1, 8.5, 61, 13, NDD, 1.4, .85); c.rect(-1, 2.6, 61, 5.4, NL, .9, .85)
    for x in np.arange(2, 60, 7.4): cloth(c, [[(x, 9.5), (x + .6, 6.5), (x + .2, 3)]], 1.3)
    for x, y, a in ((9, 3.6, 2.2), (27, 4.2, 3), (44, 3.4, 2.4)): c.ell(x, y, a, .5, GD_, .25, .7)
    c.rect(-1, -1, 61, 2.3, INK, .1); c.rect(-1, -1, 61, 1.95, G_); c.rect(-1, 1.0, 61, 1.5, GL_, .1); c.rect(-1, 1.15, 61, 1.35, GLL, .06, .9); c.rect(-1, -1, 61, .5, GD_, .15); c.put()
    c = C("under", (0, 0, 10, 10), ND); c.rect(-1, -1, 11, 4, NDD, 1.2, .9); c.rect(-1, 8.6, 11, 11, G_, .2); c.put()
    c = C("rail", (0, 0, 60, 5), ND); c.rect(-1, 3.4, 61, 6, NDD, .6, .7)
    for i in range(16): x = 60*i/16 + 1.875; c.rect(x - .72, -1, x + .72, 6, INK); c.rect(x - .5, -1, x + .5, 6, G_); c.rect(x - .32, -1, x - .05, 6, GL_, .05)
    c.rect(-1, -1, 61, 1.65, INK); c.rect(-1, -1, 61, 1.4, G_); c.rect(-1, .1, 61, .75, GL_, .1); c.rect(-1, .25, 61, .5, GLL, .06, .9); c.rect(-1, 4.35, 61, 6, INK); c.rect(-1, 4.55, 61, 6, G_); c.put()
    c = C("deck", (0, 0, 48, 10), G_); c.rect(-1, -1, 49, 1.3, GD_, .3); c.rect(-1, 1.3, 49, 2.2, GL_, .2); c.rect(-1, 2.2, 49, 4.9, ND, .05)
    for i in range(16): x = 3*i + 1.5; c.rect(x - .75, 2.1, x + .75, 5, INK); c.rect(x - .52, 2.1, x + .52, 5, G_); c.rect(x - .35, 2.1, x - .02, 5, GL_, .05)
    c.rect(-1, 1.95, 49, 2.25, INK); c.rect(-1, 4.8, 49, 5.05, INK); c.rect(-1, 5.05, 49, 7.1, G_); c.rect(-1, 5.4, 49, 6.2, GLL, .2, .9); c.rect(-1, 7.1, 49, 11, GDD, .2); c.put()
    c = C("lantern", (0, 0, 32, 8), GD_); c.glow([(-2, 1.1), (34, 1.1), (34, 6.6), (-2, 6.6)])
    for i in range(8):
        x = 4*i; c.rect(x + .55, 1.1, x + 3.45, 6.6, T_); c.rect(x + .55, 5.2, x + 3.45, 6.6, TD, .5, .7); c.rect(x + .9, 1.6, x + 3.1, 4.6, TL, .45); c.ell(x + 1.9, 3.0, .7, 1.0, TLL, .25)
        for X in (x, x + 4): c.rect(X - .62, -1, X + .62, 9, INK); c.rect(X - .46, -1, X + .46, 9, G_); c.rect(X - .3, -1, X, 9, GL_, .05)
    c.rect(-1, -1, 33, 1.15, INK); c.rect(-1, -1, 33, .95, GD_); c.rect(-1, 6.5, 33, 9, INK); c.rect(-1, 6.75, 33, 9, G_); c.rect(-1, 7, 33, 7.4, GL_, .08); c.put()
    c = C("dome", (0, 0, 40, 10), G_); c.rect(-1, 1.8, 41, 4.6, GL_, .7, .8); c.rect(-1, 6.6, 41, 8.4, GD_, .7, .8)
    for x in range(0, 41, 5): c.line([(x, 2), (x, 8)], .55, GDD, .08); c.line([(x + .55, 2), (x + .55, 8)], .4, GLL, .1, .9); c.line([(x + 2.6, 2.4), (x + 2.6, 7.2)], 1.3, GLL, .4, .5)
    c.rect(-1, 7.9, 41, 8.15, INK); c.rect(-1, 8.15, 41, 9.4, G_); c.rect(-1, 8.35, 41, 8.75, GLL, .1, .95); c.rect(-1, 9.4, 41, 11, GDD); c.rect(-1, -1, 41, 1.0, GL_, .2); c.rect(-1, 1.6, 41, 2.0, GDD, .1); c.put()
    c = C("gog", (0, 0, 16, 10), G_); metal(c, -1, 17, ((6.2, 11, GD_, .5, .95), (2.2, 3.4, GL_, .3, .95), (2.5, 2.9, GLL, .12, .9), (-1, .8, GDD, .2, .9), (.9, 1.6, GLL, .2, .9)))
    for y in (5.1, 6.2): c.rect(-1, y - .15, 17, y + .15, INK)
    [riv(c, x, 4.0, .4) for x in (1, 5, 9, 13)]; c.put()
    c = C("lens", (-5, -5, 5, 5), hx("#2f7d84")); c.ell(0, 0, 4.7, 4.7, hx("#4fb0b3"), .4); c.ell(.5, 1.0, 3.4, 3.0, hx("#8fded8"), .8); c.line([(-3.0, .2), (-2.2, -2.0), (.2, -3.1)], 1.0, TLL, .15, .95, True, 2); c.ell(1.8, 2.2, .8, .5, TLL, .3, .8); c.put()

    # ---- coat front, back. x is the angle: 26 = 90 degrees
    ZT_, ZB_ = B.ZT, B.ZB; a2x = lambda a: a/90*26
    c = C("tfront", (-26, ZT_, 26, ZB_), N_); [c.rect(s*27, 146, s*21, 90, ND, 1.6, .85) for s in (-1, 1)]; c.rect(-27, 99, 27, 90, ND, 1.6, .75); c.ell(-9, 124, 6, 4.5, NL, 2, .7); c.ell(11, 124, 6, 4.5, NL, 2, .7)
    cloth(c, [[(-22, 118), (-18, 110), (-15.5, 98)], [(-24, 107), (-20, 101), (-17, 95)], [(22, 117), (18, 109), (15, 99)], [(24, 106), (19.5, 100), (15, 96)], [(8, 112), (5, 106), (4, 97)], [(-3, 116), (-5, 108), (-4.5, 98)]], 2.2); cloth(c, [[(-24, 129), (-21, 123), (-20, 115)], [(24, 129), (21, 123), (20, 115)], [(14, 113), (9, 109.5), (3, 109)]], 1.9)
    E_ = [(-5.5, 139), (-8.6, 133.5), (-10.4, 127), (-10.8, 116), (-10.2, 104), (-9.6, 91)]          # edge of the overlapping front, on his right
    c.line([(x - 1.1, z - .3) for x, z in E_], 2.4, NDD, .6, .95, True); brass(c, E_, .95, True); c.line([(x + 1.5, z) for x, z in E_], .3, NLL, .05, .7, True)
    for z in (127.5, 119.5, 111.5, 104): button(c, -6.6, z, 1.05); button(c, 7.2, z, 1.05)
    for x, z, a in ((-15, 131, 1.6), (17, 100, 1.4), (-18, 101, 1.2)): c.ell(x, z, a, .55, hx("#93805c"), .2, .75)
    RPx = [(a2x(a), z) for a, z in RP if -91 < a < 95]; c.line([(x, z - 1.4) for x, z in RPx], 6.4, NDD, .6, .85)
    for d in (1.6, 0, -1.6): cord(c, [(x + d*.5, z + d) for x, z in RPx], 1.7)
    for a in (-34, -20, -7, 6, 19): x = a2x(a); z = np.interp(x, *zip(*RPx)); c.line([(x + 1.1, z - 2.7), (x - 1.1, z + 2.7)], 2.5, INK); c.line([(x + 1.1, z - 2.6), (x - 1.1, z + 2.6)], 1.9, G_); c.line([(x + .5, z - 1.2), (x - .5, z + 1.2)], 2.1, LE); c.line([(x + .8, z - 2.6), (x - 1.4, z + 2.6)], .5, GLL, .05)       # what LOD2 shows
    c.rect(-27, 146, 27, 140.6, SKIN); c.rect(-27, 142, 27, 140, SKS, .5, .7); c.put()
    c = C("tback", (0, ZT_, 26, ZB_), N_); c.rect(21, 146, 27, 90, ND, 1.6, .85); c.rect(-1, 101, 27, 90, ND, 1.6, .8); c.ell(0, 118.5, 13, 13, NDD, 2.0, .8); cloth(c, [[(24, 129), (21, 121), (18.5, 112)], [(25, 115), (21, 107), (15, 101)], [(22, 136), (15, 134), (7, 133.4)], [(24, 104), (18, 99), (10, 97)]], 2.2)
    for Q in ([(19, 137), (13, 130), (8, 124)], [(8, 113), (14, 107.5), (27, 103.5)]): c.line(Q, 4.0, INK, 0, 1, True); c.line(Q, 3.3, LE, 0, 1, True); c.line([(x - .3, z + .9) for x, z in Q], .7, LL, .1, 1, True); c.line([(x + .2, z - 1.2) for x, z in Q], .6, LD, .1, 1, True)
    c.rect(-1, 146, 27, 142.5, SKIN); c.put()
    # sleeve: x round the arm (0 outside), y along it
    c = C("sleeve", (-19, -9, 19, 28), N_); c.rect(-20, -10, 20, 2, ND, 2, .5); [c.rect(s*14, -10, s*20, 15, ND, 2, .75) for s in (-1, 1)]; cloth(c, [[(-15, 1), (-10, 5), (-7, 10)], [(14, 0), (10, 5), (8, 10)], [(-6, 10), (-2, 12), (4, 12.4)], [(-17, 9), (-13, 11.5), (-9, 12)], [(17, 8), (12, 11.6), (8, 12)]], 1.8); c.ell(0, 1.5, 5, 3, NL, 1.6, .7)
    anchor(c, 0, 5.6, 1.35, INK, 1.25); anchor(c, 0, 5.6, 1.35, hx("#d1a75c"), .75); c.rect(-20, 12.4, 20, 14.1, NDD, .5, .9)
    c.rect(-20, 13.9, 20, 19.9, NL); c.rect(-20, 14.1, 20, 15.0, NLL, .25, .85); c.rect(-20, 17.6, 20, 20, N_, .7, .95); c.rect(-20, 16.3, 20, 16.6, ND, .08); c.rect(-20, 16.7, 20, 17.1, NLL, .1, .7)
    for x in (-14, -6, 3, 11, 17): c.line([(x, 14.6), (x + 1.4, 16), (x + 1.0, 19.4)], .8, ND, .2, .8, True, 2); c.line([(x + .9, 14.6), (x + 2.2, 16), (x + 1.8, 19.4)], .5, NLL, .15, .7, True, 2)
    c.rect(-20, 19.6, 20, 20.1, NDD, .1); c.rect(-20, 20.05, 20, 29, SKIN); c.rect(-20, 20, 20, 21.2, SKS, .4, .95); [c.rect(s*13, 20.1, s*20, 29, SKS, 1.8, .7) for s in (-1, 1)]; c.ell(-2, 24.4, 3.6, 1.6, SKL, .8, .7); c.put()
    # collar: y 0..5 outer side from the top edge down, 5.4..10 inner side
    c = C("collar", (0, 0, 66, 10), N_); c.rect(-1, 2.8, 67, 5.2, ND, .8, .9); c.rect(-1, 1.5, 67, 2.6, NL, .4, .8)
    for x in (9, 20, 33, 46, 57): c.line([(x, 1.4), (x + .8, 5.2)], .9, ND, .3, .7); c.line([(x + 1, 1.4), (x + 1.8, 5)], .7, NLL, .25, .5)
    c.rect(-1, 5.2, 67, 11, ND); c.rect(-1, 7.4, 67, 11, NDD, .8); c.rect(-1, 6.2, 67, 6.8, NL, .3, .6)
    c.rect(-1, -1, 67, 1.15, INK, .05); c.rect(-1, -1, 67, .95, G_); c.rect(-1, .2, 67, .55, GLL, .08, .9); c.rect(-1, 5.1, 67, 6.0, INK, .05); c.rect(-1, 5.25, 67, 5.85, G_); c.rect(-1, 5.4, 67, 5.6, GL_)
    for x in (0, 66): brass(c, [(x + (.5 if x == 0 else -.5), 0), (x + (.5 if x == 0 else -.5), 11)], .8)
    [button(c, x, 3.1, .9) for x in (4.2, 61.8)]; c.put()
    c = C("rope", (0, 0, 66, 6.6), ROD); [cord(c, [(-1, y), (67, y)], 2.0, 1.5) for y in (1.2, 3.3, 5.4)]; c.put()
    c = C("cart", (0, 0, 5, 8), G_); c.rect(3.5, -1, 6, 9, GD_, .3, .95); c.rect(-1, -1, .9, 9, GD_, .3, .9); c.rect(1.2, -1, 2.0, 9, GLL, .2, .95); c.rect(-1, -1, 6, .8, GL_, .2); c.rect(-1, 1.7, 6, 1.95, INK); c.rect(-1, 6.9, 6, 7.15, INK)
    c.rect(-1, 3.0, 6, 6.2, INK); c.rect(-1, 3.2, 6, 6.0, LE); c.rect(1, 3.3, 2.2, 5.9, LL, .3, .9); c.rect(3.8, 3.2, 6, 6, LD, .3, .9); c.put()
    # ---- lamp
    c = C("drum", (0, 0, 64, 11), G_); metal(c, -1, 65, ((-1, 2, GDD, 1, .9), (5.6, 7.4, GDD, .4, .9), (2.6, 4.2, GL_, .5, .7)))
    for x in np.arange(4, 64, 8): c.rect(x - 1.4, -1, x + .4, 6.4, GLL, .8, .55); c.rect(x + 2.2, -1, x + 4.6, 6.4, GD_, .9, .7)
    c.rect(-1, 6.5, 65, 6.8, INK); c.rect(-1, 7.4, 65, 12, G_); c.rect(-1, 8.0, 65, 8.8, GLL, .25, .95); c.rect(-1, 9.9, 65, 12, GD_, .3, .9); [riv(c, x, 9.4, .55) for x in np.arange(2, 64, 5.33)]; c.put()
    c = C("glass", (-10.6, -10.6, 10.6, 10.6), GD_); c.ell(0, 0, 10.6, 10.6, G_); c.ell(-.4, -.5, 9.9, 9.9, GL_, .25, .9); c.ell(.2, .3, 9.4, 9.4, G_, .4); c.ell(0, 0, 8.05, 8.05, INK); [riv(c, 9.0*math.cos(t), 9.0*math.sin(t), .62) for t in np.arange(.26, 6.4, math.pi/6)]
    c.ell(0, 0, 7.7, 7.7, TD); c.ell(0, 0, 7.0, 7.0, T_, .6); c.ell(-.3, -.4, 5.2, 5.2, TL, 1.2); c.ell(-.3, -.4, 2.4, 2.4, TLL, .8); c.line([(6.0*math.cos(t), 6.0*math.sin(t)) for t in np.linspace(3.4, 4.6, 12)], .8, TLL, .15, .95, False)
    c.glow([(7.6*math.cos(t/16*math.pi), 7.6*math.sin(t/16*math.pi)) for t in range(32)])
    for k in range(6):          # bars from the middle ring to the rim
        t = k*math.pi/3 + math.pi/6; p = [(3.0*math.cos(t), 3.0*math.sin(t)), (8.2*math.cos(t), 8.2*math.sin(t))]; c.line(p, 1.75, INK); c.line(p, 1.25, G_); c.line([(x - .15, y - .22) for x, y in p], .45, GLL, .05)
    R = [(3.0*math.cos(t), 3.0*math.sin(t)) for t in np.linspace(0, 2*math.pi, 40)]; c.line(R, 1.6, INK); c.line(R, 1.1, G_); c.line([(x - .12, y - .18) for x, y in R], .35, GLL, .05); c.put()
    c = C("tank", (0, 0, 26, 19.2), G_)
    for x, w, col, al in ((3, 2, GLL, .9), (6.5, 3, GL_, .6), (11, 3, GD_, .8), (16, 1.6, GLL, .85), (20, 4, GD_, .85), (25, 2, GL_, .7)): c.rect(x - w/2, -1, x + w/2, 21, col, .8, al)
    for y in (4.05, 5.5, 13.7, 15.15): c.rect(-1, y - .16, 27, y + .16, INK)
    for y in (4.75, 14.4): c.rect(-1, y - .55, 27, y + .55, GL_, .1, .6); [riv(c, x, y, .42) for x in range(1, 27, 3)]
    for a, b in ((-1, 1.4), (17.8, 21)): c.rect(-1, a, 27, b, GDD, .5, .8)
    c.put()
    c = C("brass", (0, 0, 10, 8), G_); metal(c, -1, 11, ((4.6, 9, GD_, .8, .95), (1.4, 3.0, GLL, .5, .95), (-1, .4, GD_, .3, .8))); c.rect(0, -1, 2.6, 9, SH); c.rect(-1, 5, 2.6, 9, SHD, .8); c.rect(-1, 2.6, 2.6, 4, SHL, .3); c.rect(-1, -1, 2.6, 2.2, SHD, .3); c.rect(2.6, -1, 3.1, 9, GD_); c.put()

    # ---- trousers, belt, tails
    c = C("pelvis", (0, 0, 7, 1), N_); [(c.rect(i + .25, -1, i + .75, 2, R_), c.rect(i + .3, -1, i + .4, 2, RL, .03, .5)) for i in range(-1, 8)]; c.rect(-1, -1, 8, 2, NDD, 0, .35); c.put()
    c = C("leg", (-24, 92, 24, 42), N_); n = 7; W = 48/n
    for i in range(-1, n + 1): x = -24 + W*(i + .5); c.rect(x - W*.25, 93, x + W*.25, 41, R_); [c.line([(x + s*W*.25, 93), (x + s*W*.25, 41)], .26, RD, .03, .9) for s in (-1, 1)]; c.line([(x - W*.12, 93), (x - W*.12, 41)], .8, RL, .3, .55); c.line([(x + W*.40, 93), (x + W*.40, 41)], .8, NL, .3, .6)
    c.rect(-25, 93, 25, 73, NDD, 2.4, .5); [c.rect(s*17, 93, s*25, 41, NDD, 2.6, .35) for s in (-1, 1)]
    for q in ([(-13, 67), (-6, 63), (2, 62.6)], [(13, 61), (7, 57.8), (0, 57.6)], [(-12, 57), (-5, 53.6), (3, 53.4)], [(18, 68), (15, 63), (9, 61)], [(-20, 62), (-17, 58), (-12, 57)], [(20, 57), (15, 54), (10, 53.4)]):
        c.line([(x, z - 1.5) for x, z in q], 2.4, NDD, .9, .55, True, 2); c.line(q, 2.0, hx("#e0b9b2"), .9, .26, True, 2)
    c.rect(-25, 51.4, 25, 41, NDD, .8, .6); c.put()
    c = C("belt", (0, 0, 46, 7), LE); c.rect(-1, -1, 47, .7, LDD, .1); c.rect(-1, .8, 47, 1.9, LL, .3, .95); c.rect(-1, 5.0, 47, 6.3, LD, .4, .9); c.rect(-1, 6.3, 47, 8, LDD, .1); [c.stitch([(-1, y), (47, y)], LL, .2, 1.0) for y in (1.4, 5.5)]
    for x in (13, 24, 34, 43): c.rect(x - 1.1, -1, x + 1.1, 8, INK); c.rect(x - .85, -1, x + .85, 8, N_); c.rect(x - .6, -1, x - .1, 8, NLL, .1, .8)
    [riv(c, x, 3.5, .5) for x in (7, 9.4, 18.5, 29)]; c.put()
    c = C("buckle", (-5, -4.4, 5, 4.4), G_); c.rect(-6, -5, 6, -2.6, GL_, .5); c.rect(-6, 3.2, 6, 5, GD_, .4); c.rect(3.6, -5, 6, 5, GD_, .4, .8); c.rect(-3.0, -2.4, 3.0, 2.4, INK); c.rect(-2.7, -2.1, 2.7, 2.1, LE); c.rect(-2.7, -2.1, 2.7, -.9, LD, .4); c.line([(-4.4, 0), (3.2, 0)], 1.35, INK); c.line([(-4.4, 0), (3.2, 0)], .95, GL_); c.line([(-4.2, -.2), (3, -.2)], .3, GLL); c.line([(-4.4, 3.4), (-4.4, -3.7), (4, -3.7)], .5, GLL, .08); c.put()
    # tails: x 0 front edge .. 48 back split, y 0 belt .. 28 hem
    c = C("tail", (0, 0, 48, 28), N_); c.rect(-1, -1, 49, 5, NDD, 1.8, .85); c.rect(-1, 20, 49, 29, ND, 3, .5); c.ell(22, 14, 10, 5, NL, 3, .4)
    cloth(c, [[(6, 5), (6.5, 13), (5, 24)], [(13, 4), (14.5, 13), (13.5, 24)], [(22, 5), (23, 14), (22, 25)], [(30, 4), (31, 13), (30.5, 24)], [(38, 5), (38.5, 14), (38, 24)], [(44, 4), (44.4, 9), (43.6, 20)]], 2.4)
    for x, y, a in ((10, 23, 2.0), (34, 23.2, 2.6), (20, 21.8, 1.2)): c.ell(x, y, a, .6, hx("#93805c"), .25, .75)
    c.line([(47.8, -1), (47.8, 11)], .5, NDD); brass(c, [(1.0, -1), (1.0, 26.7), (47.0, 26.7), (47.0, 11.4)], 1.5); c.put()
    c = C("pouch", (-3.8, 4.7, 3.8, -4.7), LE); c.leather(-3.8, 4.5, 3.8, -4.5, LD, LL, 4, 20, .35); c.rect(-5, -2.8, 5, -6, LD, .7, .8); F = [(-3.8, 5), (3.8, 5), (3.6, .9), (0, -1.2), (-3.6, .9)]; c.fill([(x, z - .5) for x, z in F], INK, .2, .9); c.fill(F, LL); c.fill([(-3.4, 4.4), (3.4, 4.4), (3, 2.2), (-3, 2.2)], hx("#d29c6c"), .5, .8); c.line(F[1:] + F[:1], .3, LD); riv(c, 0, -.2, .7); c.put()
    c = C("can", (0, 0, 20, 11.5), G_)
    for x, w, col, al in ((2, 2, GD_, .8), (5.4, 1.8, GLL, .95), (9, 3, GL_, .5), (12, 2.4, GD_, .8), (15.4, 1.2, GLL, .8), (18.5, 3, GD_, .9)): c.rect(x - w/2, -1, x + w/2, 13, col, .6, al)
    for y in (2.4, 4.5, 9.6): c.rect(-1, y - .15, 21, y + .15, INK); c.rect(-1, y + .2, 21, y + .6, GLL, .08, .9)
    c.put()
    c = C("horn", (0, 0, 16, 12), G_); c.rect(-1, 10, 17, 13, GLL, .5, .8); c.rect(-1, 1.6, 17, 2.4, GDD, .2); c.rect(-1, 5.0, 17, 5.5, GDD, .2); c.rect(-1, 5.6, 17, 6.2, GLL, .15)
    for x, w, col in ((2, 2, GLL), (6, 3, GD_), (10, 2, GLL), (14, 3, GD_)): c.rect(x - w/2, -1, x + w/2, 13, col, .6, .7)
    c.put(); c = C("bell", (-5, -5, 5, 5), GL_); c.ell(0, 0, 4.0, 4.0, GD_, .1); c.ell(0, 0, 3.3, 3.3, GDD, .5); c.ell(0, 0, 1.6, 1.6, INK, .5); c.put()
    c = C("bottle", (0, 0, 17, 12.6), T_); c.rect(-1, 5.6, 18, 13, TD, 1.0, .35); c.rect(-1, 7.2, 18, 11, TL, .8, .8); [c.rect(x, 5, x + 1.0, 12, TLL, .25, .95) for x in (3, 11.5)]; c.rect(-1, 5.9, 18, 6.3, TLL, .15, .8); c.glow([(-1, 5), (18, 5), (18, 12), (-1, 12)]); c.rect(-1, 12, 18, 14, TD, .2)
    c.rect(-1, -1, 18, 2.0, hx("#b98a5a")); c.rect(-1, 1.6, 18, 2.1, LDD, .1); c.rect(-1, 2.1, 18, 4.2, hx("#5fb7ae"), .1); c.rect(-1, 2.4, 18, 4.9, INK, .05); c.rect(-1, 2.6, 18, 4.6, LE); c.rect(-1, 2.8, 18, 3.3, LL, .1); c.put()

    # ---- gloves
    c = C("fore", (-14, 24.8, 14, 41.4), K_); [c.rect(s*10, 24, s*15, 42, KD, 2, .8) for s in (-1, 1)]; c.ell(-1, 32, 3, 5, KL, 1.4, .7); G2 = (KD, KL, KLL)
    cloth(c, [[(-11, 36), (-5, 38), (2, 37.4)], [(10, 34), (5, 36), (-1, 35.4)], [(-10, 31.6), (-6, 33.6), (-1, 33.6)], [(11, 39), (6, 40.2), (1, 39.8)]], 1.2, G2)
    Q = [(-15, 26.0), (-4.2, 26.0), (0, 29.2), (4.2, 26.0), (15, 26.0)]; c.fill(Q[1:4] + [(0, 24)], SKS); c.line(Q, 1.9, INK); c.line(Q, 1.5, G_); c.line([(x, y - .25) for x, y in Q], .5, GLL, .05); c.rect(-15, 24, -4.5, 25.6, G_); c.rect(4.5, 24, 15, 25.6, G_); c.put()
    c = C("cord", (0, 0, 30, 8.2), ROD); [cord(c, [(-1, y - .3), (31, y + .3)], 1.75, 1.35) for y in (.7, 2.4, 4.1, 5.8, 7.5)]; c.put()
    c = C("fist", (0, -4.8, 360, 4.8), K_); c.k = abs(c.ky); c.rect(290, -6, 361, 6, KD, .5, .85); c.rect(230, -6, 296, 6, KD, .8, .7)
    for y in (-3.4, -1.05, 1.25, 3.5): c.ell(196, y, 24, .55, KL, .25, .9); c.ell(143, y, 17, .6, KLL, .3, .7)
    [c.rect(112, y - .13, 294, y + .13, KDD, .05) for y in (-2.25, .15, 2.35)]; c.ell(58, 0, 34, 3.2, KL, .8, .7)
    for y in (-3.4, -1.05, 1.25, 3.5): c.ell(102, y, 13, .72, INK); c.ell(102, y, 10, .55, G_); c.ell(99, y + .15, 5, .25, GLL)
    for x, y, r in ((52, .9, 1.0), (72, -1.3, .75), (40, -1.9, .6)): c.ell(x, y, r*16, r*1.2, INK, 0, .9); c.ell(x, y, r*13, r, SH); c.ell(x - 2, y + .2, r*8, r*.55, SHL, .1); c.ell(x, y, r*4, r*.36, SHD)
    c.put()
    c = C("palm", (0, 0, 24, 9), K_); c.rect(-1, -1, 25, 1.4, KD, .5, .9); c.ell(18, 5, 5, 3, KL, 1.1, .8); c.put()
    c = C("finger", (0, 0, 8, 10), K_); c.ell(4, 3.4, 3, 2.4, KL, .8, .8); c.rect(-1, 5.6, 9, 5.95, KDD, .1); c.put()

    # ---- boots
    c = C("boot", (-17, 48, 17, 6.5), BO); [c.rect(s*13, 49, s*18, 6, BD, 1.8, .75) for s in (-1, 1)]; c.rect(-18, 13, 18, 6, BD, 1.5, .7); c.rect(-3, 36, 2, 20, BL, 1.4, .75); G2 = (BDD, BL, BLL)
    cloth(c, [[(-12, 31), (-6, 28), (1, 28.6)], [(12, 25.6), (6, 22.8), (-1, 23)], [(-12, 21), (-5, 18), (2, 18.4)], [(12, 17), (6, 14.6), (0, 14.6)], [(-14, 14.4), (-8, 12), (-2, 12.2)]], 1.6, G2)
    c.rect(-18, 49, 18, 39.6, BL); c.rect(-18, 49, 18, 46.6, BLL, .5); c.rect(-18, 41.6, 18, 39.4, BO, .7); c.rect(-18, 39.7, 18, 38.0, INK); c.rect(-18, 39.4, 18, 38.2, G_); c.rect(-18, 39.1, 18, 38.8, GLL); c.rect(-18, 38, 18, 36, BDD, .6, .9); c.put()
    c = C("cuff", (-20, 0, 20, 12), hx("#6f5241")); c.rect(-21, -1, 21, .8, BDD, .2); c.rect(-21, .9, 21, 2.6, BLL, .4, .95); c.rect(-21, 7.4, 21, 13, BO, 1.4, .9)
    cloth(c, [[(x, 2.6), (x + 1.2, 6), (x + .4, 10)] for x in (-17, -11, -5.4, 5, 11, 17)], 1.4, (BD, BL, BLL)); c.line([(0, 3), (0, 13)], .5, INK); c.rect(-21, 9.8, 21, 13, INK, .05); c.rect(-21, 10.05, 21, 11.7, G_); c.rect(-21, 10.35, 21, 10.8, GLL, .1, .95); c.rect(-21, 11.7, 21, 13, BDD); c.put()
    # foot: x from heel to toe, y 0 instep .. 8 above the sole, 8.4 .. 10 sole
    c = C("foot", (0, 0, 27.6, 10), BO); c.rect(-1, -1, 28, 2.4, BL, 1, .85); c.rect(-1, 5.8, 28, 8.4, BD, 1, .8); cloth(c, [[(7.5, 7), (10, 4), (11, .4)], [(12, 6.6), (14, 4), (14.6, .6)]], 1.2, G2)
    X = [(17.2, -1), (17.2, 3), (16.4, 6), (16.2, 8.2)]; c.line(X, 1.0, INK, .1); c.fill(X + [(29, 8.2), (29, -1)], G_); c.fill([(17.6, 5.2), (29, 5.2), (29, 8.2), (17, 8.2)], GD_, .8, .9); c.fill([(18, .4), (29, .4), (29, 2.8), (18, 2.8)], GL_, .7, .9); c.ell(22, 1.7, 2.6, .7, GLL, .3, .95); c.line([(x + .8, y) for x, y in X], .5, GLL, .08, .9)
    for x, y, r in ((21.4, 3.9, .85), (23.4, 4.6, .6), (20, 5.2, .55)): barn(c, x, y, r)
    c.rect(-1, 7.85, 28, 8.15, INK); c.rect(-1, 8.15, 28, 11, G_); c.rect(-1, 8.3, 28, 8.75, GLL, .12, .9); c.rect(-1, 9.3, 28, 11, GD_, .2, .9); c.rect(9.6, 8.1, 10.0, 11, INK); c.put()
    C("dark", (0, 0, 1, 1), NDD).put(); finish(os.path.join(HERE, "rifle_g6"))
    lantern_bars()
def lantern_bars():        # the glow of the lantern room only in the panes, that of the lamp not on its bars
    A = np.asarray(Image.open(os.path.join(HERE, "rifle_g6.png")).convert("RGB")).astype(int); g = np.asarray(Image.open(os.path.join(HERE, "rifle_g6_glow.png")).convert("L")); m = (A[..., 1] > A[..., 0] + 8) & (A[..., 2] > A[..., 0] + 4); Image.fromarray(np.where(m, g, 0).astype(np.uint8)).convert("RGB").save(os.path.join(HERE, "rifle_g6_glow.png"))
if __name__ == "__main__": main()
