"""Paints rifle_g3.png and rifle_g3_glow.png for the Grade 3 Ember Set:
charcoal black iron, dark bronze/copper stove & trims, deep crimson cloth, worn brown leather, and bright orange lava glow."""
import os, math, random
import numpy as np
from canvas import *
from shape import *
import headpaint

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN, SKS, SKL = headpaint.SKIN, headpaint.SKS, headpaint.SKL

# Charcoal Black Iron
IR, ID, IDD, IL, ILL = hx("#3e4348"), hx("#262a2e"), hx("#15181b"), hx("#68717a"), hx("#9ea8b3")
INK = hx("#141212")
# Dark Bronze / Aged Copper (stove, buckles, trims)
BR, BD, BDD, BL, BLL = hx("#9a6a3f"), hx("#613f22"), hx("#3b2312"), hx("#c99660"), hx("#f2cc99")
# Deep Crimson Cloth
CR, CD, CDD, CL = hx("#7a2a26"), hx("#501917"), hx("#2f0d0c"), hx("#a6443d")
# Warm Brown Leather (apron, belt, straps, cuff, pouch)
LE, LD, LDD, LL = hx("#6e462c"), hx("#482c1a"), hx("#2a180e"), hx("#996a47")
STRAP, THR = hx("#5c3822"), hx("#c49d72")
# Dark Charcoal Trousers & Black Boot Leather
TR, TD, TL = hx("#383433"), hx("#221f1e"), hx("#57524f")
BK, BKD, BKL = hx("#2e2b2b"), hx("#191717"), hx("#4e4a49")
# Lava / Ember Orange Glow
EM1, EM2, EM3, EM4 = hx("#d9440e"), hx("#ff7817"), hx("#ffbc36"), hx("#fff2ad")

def iron(c, P, seed=1, end=True):
    """Charcoal black iron plate: cool specular top, deep shadow bottom, worn scratches."""
    X, Y = [p[0] for p in P], [p[1] for p in P]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y)
    w, h = x1 - x0, y1 - y0; u = c.up(); t, b = (y1, y0) if u > 0 else (y0, y1); a = min(w, h); r = random.Random(seed)
    c.fill(P, IR); c.mask(P)
    c.fill([(x0 - w, t + u*h*.2), (x1 + w, t + u*h*.2), (x1 + w, t - u*h*.24), (x0 - w, t - u*h*.24)], IL, a*.1, .85)
    c.fill([(x0 - w, b - u*h*.2), (x1 + w, b - u*h*.2), (x1 + w, b + u*h*.26), (x0 - w, b + u*h*.26)], ID, a*.1, .9)
    c.ell(x0 + w*.40, t - u*h*.30, w*.24, h*.13, ILL, a*.07, .65)
    for i in range(6):
        x, y = x0 + w*r.random(), y0 + h*r.random(); s = a*r.uniform(.015, .04)
        c.ell(x, y, s*1.8, s, IL if i % 2 else ID, s*.2, .55)
    for i in range(5):
        x, y = x0 + w*r.random(), y0 + h*r.random()
        c.line([(x, y), (x + a*.11, y + u*a*.14)], a*.013, ILL, 0, .65, False)
    if end: c.clip = None

def bronze(c, P, w, curve=False):
    c.line(P, w*1.35, INK, 0, .9, curve)
    c.line(P, w, BR, 0, 1, curve)
    s = c.up()
    c.line([(p[0] - .08*w, p[1] + s*.16*w) for p in P], w*.36, BL, 0, .95, curve)

def irivet(c, x, y, r):
    c.ell(x, y, r*1.35, r*1.35, INK); c.ell(x, y, r, r, IL); c.ell(x - r*.25, y + c.up()*r*.3, r*.45, r*.45, ILL)

def brivet(c, x, y, r):
    c.ell(x, y, r*1.35, r*1.35, INK); c.ell(x, y, r, r, BR); c.ell(x - r*.25, y + c.up()*r*.3, r*.45, r*.45, BLL)

def buckle(c, x, y, w, h, t=.5):
    bronze(c, [(x - w/2, y - h/2), (x + w/2, y - h/2), (x + w/2, y + h/2), (x - w/2, y + h/2), (x - w/2, y - h/2)], t)
    bronze(c, [(x, y), (x + w/2, y)], t*.7)

def cloth(c, x0, y0, x1, y1, xs, w, dark=CD, lite=CL):
    for i, x in enumerate(xs):
        q = [(x, y0), (x + w*(.5 if i % 2 else -.5), (y0 + y1)/2), (x - w*.2, y1)]
        c.line(q, w, dark, w*.3, .85, True, 2)
        c.line([(a + w*.85, b) for a, b in q], w*.65, lite, w*.28, .75, True, 2)

def main():
    start(ISL, LE)
    headpaint.main()

    # ---- helmet dome: black iron with rivets, side rib, dark iron brim
    c = C("helm", (0, 0, 40, HL), IR)
    X = lambda a: a/180*40
    E = [(X(a), hy(low(a))) for a in (0, 14, 30, 44, 56, 62, 70, 88, 110, 136, 160, 180)]
    iron(c, [(-1, -1), (41, -1), (41, HL + 1), (-1, HL + 1)], 3)
    c.rect(-1, -1, 41, 8, IL, 2, .75); c.ell(X(42), 6.2, 5.2, 2.8, ILL, 1.3, .75); c.ell(X(125), 6.2, 5.0, 2.6, ILL, 1.4, .55)
    # horizontal iron band + rivets above the brim
    band = [(X(a), hy(low(a) + 4.2)) for a in (0, 30, 56, 70, 110, 150, 180)]
    c.line([(x, y + .6) for x, y in band], 2.2, IDD, .3, .85, True)
    c.line(band, 1.4, IL, .15, .9, True)
    for a in (30, 74, 112, 150): irivet(c, X(a), hy(low(a) + 2.2), .55)
    # vertical side rib
    c.line([(X(88), 2), (X(88), hy(low(88)))], 1.4, IDD, .2, .9); c.line([(X(88) - .5, 2), (X(88) - .5, hy(low(88)))], .6, ILL, .1, .8)
    # brim edge
    c.fill(E + [(41, HL + 2), (-1, HL + 2)], ID)
    c.line([(x, y - .7) for x, y in E], 1.8, INK, 0, .95); c.line([(x, y - .7) for x, y in E], 1.2, IL, .1, .9)
    c.put()

    # ---- helmet central ridge
    c = C("crest", (0, 0, 34, 10), IR); c.k = abs(c.ky)
    c.rect(-1, -1, 35, 2.8, ID); c.rect(-1, 7.2, 35, 11, ID)
    c.rect(-1, 3.0, 35, 7.0, IL, .2, .9); c.rect(-1, 4.2, 35, 5.8, ILL, .15, .85)
    for y in (2.9, 7.1): c.rect(-1, y - .15, 35, y + .15, INK)
    c.put()

    # ---- welder visor hood (charcoal black iron with beveled rivets & orange glow spill around the slit)
    c = C("visor", (-12, 0, 12, 12), IR); iron(c, [(-13, -1), (13, -1), (13, 13), (-13, 13)], 11)
    c.rect(-13, -1, 13, 2.6, IL, .6, .85); c.rect(-13, 8.8, 13, 13, IDD, .7, .9)
    c.rect(-10.5, 4.0, 10.5, 8.2, INK, .2, .95)
    c.rect(-9.8, 4.5, 9.8, 7.7, EM1, .5, .45)
    for s in (-1, 1):
        irivet(c, s*10.4, 2.2, .55); irivet(c, s*10.4, 9.6, .55)
    c.line([(-12, 3.4), (12, 3.4)], .5, ILL, .1, .8); c.put()

    # ---- glowing orange visor glass slit
    c = C("glass", (-10, 0, 10, 4), EM1)
    c.rect(-11, -1, 11, 5, EM1); c.rect(-9.6, .4, 9.6, 3.6, EM2, .35, .95)
    c.rect(-8.6, 1.0, 8.6, 3.0, EM3, .3, .95); c.ell(0, 1.8, 6.2, .65, EM4, .25, .95)
    # subtle bronze/iron corner ticks
    c.rect(-10.5, -1, -9.2, 5, INK); c.rect(9.2, -1, 10.5, 5, INK)
    c.rect(-11, -1, 11, .35, INK); c.rect(-11, 3.65, 11, 5, INK)
    c.glow([(-9.2, .35), (9.2, .35), (9.2, 3.65), (-9.2, 3.65)]); c.put()

    # ---- deep crimson neck cloth under the helmet, laid out flat: x round the neck, y down to the hem
    c = C("drape", (-21, 0, 21, 19), CR)
    for x in range(-18, 19, 6):             # folds falling from the rim, wider at the hem
        k = 1.12; c.fill([(x - .5, 2), (x + .5, 2), (x*k + 1.5, 20), (x*k - 1.1, 20)], CD, .7, .85)
        c.fill([(x + 1.4, 3), (x + 2.2, 3), (x*k + 3.6, 20), (x*k + 2.2, 20)], CL, .5, .8)
    for s, y in ((-1, 7.5), (1, 9.5), (-1, 12)): c.line([(s*15, y - 1.5), (s*7, y + .8), (0, y + 1.2)], .5, CD, .3, .6, True, 2)
    c.rect(-22, -1, 22, 4.2, CDD, 1.4, .95)                                      # shadow of the helmet; also the inner side
    c.rect(-22, 17.2, 22, 20, CD, .3, .75); c.line([(-22, 17.1), (22, 17.1)], .32, CDD); c.line([(-22, 17.5), (22, 17.5)], .28, CL, .05, .85)
    c.rect(-22, 18.65, 22, 20, CDD, .1, .95)
    for s in (-1, 1): c.line([(s*19.9, 3), (s*19.9, 20)], .3, CDD); c.line([(s*20.5, 4), (s*20.5, 19)], .45, CL, .1, .7)
    c.put()

    # ---- torso front: deep crimson jacket with standing collar, double-breasted buttons, leather waist band, left shoulder harness strap
    c = C("tfront", (-26, ZT_, 26, ZB_), CR)
    c.rect(-27, 146, 27, 90, CR); cloth(c, 0, 96, 0, 136, (-18, -11, -4, 4, 11, 18), 1.6)
    for s in (-1, 1): c.rect(s*27, 146, s*19.5, 90, CDD, 2.2, .75)
    c.rect(-27, 142, 27, 133, CL, 2.0, .45); c.rect(-27, 104, 27, 90, CDD, 1.6, .75)
    # central jacket seam + bronze buttons
    c.line([(-4.5, 136), (-4.5, 100)], .55, CDD); c.line([(-3.8, 136), (-3.8, 100)], .35, CL, .1, .7)
    for z in (104.5, 110.5, 116.5):
        brivet(c, -6.5, z, .72); brivet(c, 5.5, z, .72)
    # diagonal brown leather harness strap over his left shoulder (+X) down to right hip (-X)
    ST = [(11.5, 141), (15.5, 141), (11.5, 120), (6.5, 120)]
    c.fill([(x + .4, z - .6) for x, z in ST], CDD, .4, .8)
    c.fill(ST, LE); c.line([(12.6, 140), (8.2, 121)], .8, LL, .2, .85)
    c.line([(11.5, 141), (6.5, 120)], .35, INK); c.line([(15.5, 141), (11.5, 120)], .35, INK)
    buckle(c, 11.8, 131.0, 4.2, 3.0, .55)
    # lower brown leather waist band
    c.rect(-27, 100.2, 27, 93.8, LE); c.rect(-27, 99.6, 27, 97.6, LL, .4, .75); c.rect(-27, 95.4, 27, 93.8, LDD, .4, .85)
    c.line([(-27, 100.2), (27, 100.2)], .4, INK); c.line([(-27, 93.8), (27, 93.8)], .4, INK)
    # neck opening + skin
    N = [(-27, 139.6), (-12, 138.6), (-6, 136.8), (0, 133.4), (6, 136.8), (12, 138.6), (27, 139.6)]
    c.fill(N + [(27, 146), (-27, 146)], CD); c.rect(-27, 146, 27, 142.4, SKIN); c.line(N, .9, CDD); c.put()

    # ---- torso back: deep crimson jacket + leather harness straps for stove backpack
    c = C("tback", (0, ZT_, 26, ZB_), CR)
    cloth(c, 0, 96, 0, 136, (4, 10, 16, 22), 1.6); c.rect(18, 146, 27, 90, CDD, 2.5, .7)
    for d, col, w in ((0, INK, 4.2), (0, LE, 3.5), (-.7, LL, .8)):
        c.line([(10.5 + d, 141), (12.5 + d, 128), (15.5 + d, 116), (26, 108 + d)], w, col, 0, 1, True)
    c.rect(-1, 100.2, 27, 93.8, LE); c.rect(-1, 99.6, 27, 97.6, LL, .4, .75); c.rect(-1, 95.4, 27, 93.8, LDD, .4, .85)
    c.fill([(-1, 146), (27, 146), (27, 139.6), (-1, 139.6)], CD); c.fill([(-1, 146), (27, 146), (27, 142.4), (-1, 142.4)], SKIN); c.put()

    # ---- diagonal black iron chest plate
    c = C("chest", (-14, 0, 14, 14), IR); iron(c, [(-15, -1), (15, -1), (15, 15), (-15, 15)], 14)
    c.ell(-3, 4.5, 6.5, 2.6, ILL, 1.3, .7); c.rect(-15, 11.2, 15, 15, IDD, 1.0, .85)
    # beveled border + rivets
    P = [(-12.6, 1.2), (12.6, 1.2), (12.6, 12.6), (-12.6, 12.6), (-12.6, 1.2)]
    c.line(P, 1.2, INK); c.line([(x*.96, y) for x, y in P], .65, IL, .1, .85)
    for x, y in ((-10.8, 2.8), (10.8, 2.8), (-10.8, 11.0), (10.8, 11.0), (0, 2.6), (0, 11.2)):
        irivet(c, x, y, .58)
    c.put()

    # ---- standing crimson collar
    c = C("collar", (0, 0, 20, 5), CR)
    c.rect(-1, 2.8, 21, 6, CDD, .7, .85); c.rect(-1, 1.4, 21, 2.4, CL, .3, .8); c.line([(-1, .7), (21, .7)], .7, CDD); c.put()

    # ---- crimson sleeve with upper-arm leather band & skin overlap at bottom
    c = C("sleeve", (-19, -9, 19, 28), CR)
    c.rect(-20, -10, 20, 7, CD, 1.6, .8); cloth(c, 0, 1, 0, 24, (-14, -7, 0, 7, 14), 1.4)
    c.rect(-20, -10, -12, 26, CDD, 2, .65); c.rect(13, -10, 20, 26, CDD, 2, .65)
    # brown leather upper-arm strap
    c.rect(-20, 11.2, 20, 14.4, INK); c.rect(-20, 11.5, 20, 14.1, LE); c.rect(-20, 11.8, 20, 12.7, LL, .25, .85)
    # bottom cuff edge overlapping gloves
    c.rect(-20, 25.0, 20, 28.5, CDD, .4, .9); c.put()

    # ---- big 2-tier right pauldron (charcoal black iron with central ridge & rivets)
    c = C("paul", (-12, 0, 12, 20), IR); iron(c, [(-13, -1), (13, -1), (13, 21), (-13, 21)], 9)
    c.ell(0, 8.8, 9.2, 4.6, IL, 1.8, .95); c.ell(-1, 7.6, 5.2, 2.0, ILL, 1.0, .95)
    # central ridge down the dome
    c.line([(0, 1.5), (0, 18.5)], 1.2, IDD, .2, .9); c.line([(-.45, 1.5), (-.45, 18.5)], .55, ILL, .1, .85)
    # heavy dark beveled iron edge + rivets
    c.rect(-13, -1, 13, 2.4, IDD); c.rect(-13, 2.4, 13, 3.0, ILL, .1, .85)
    c.rect(-13, 16.8, 13, 21, IDD); c.rect(-13, 16.3, 13, 17.0, ILL, .1, .85)
    for s in (-1, 1):
        c.line([(s*11.2, 0), (s*11.2, 20)], 1.3, INK); c.line([(s*10.4, 0), (s*10.4, 20)], .6, IL, .1, .85)
        for y in (4.8, 10.2, 15.0): irivet(c, s*8.8, y, .65)
    c.put()

    # ---- second pauldron tier (lame)
    c = C("lame", (-9, 0, 9, 8), IR); iron(c, [(-10, -1), (10, -1), (10, 9), (-10, 9)], 12)
    c.rect(-10, -1, 10, 2.0, IDD, .6, .9); c.rect(-10, 2.8, 10, 4.5, IL, .5, .85)
    c.line([(-8.6, .6), (-8.6, 7.2), (8.6, 7.2), (8.6, .6)], 1.2, INK)
    for x in (-6.6, 0, 6.6): irivet(c, x, 5.2, .55)
    c.put()

    # ---- round copper-bronze stove backpack body
    c = C("stove", (0, 0, 36, 22), BR)
    c.leather(0, 0, 36, 22, BD, BL, 17, 36, .45)
    c.rect(-1, -1, 37, 6.5, BL, 2.0, .85); c.rect(-1, 15.5, 37, 23, BDD, 2.0, .85)
    c.ell(18, 5.5, 10, 2.8, BLL, 1.4, .65)
    # horizontal bronze riveted bands around stove belly
    for y in (4.5, 16.5):
        c.rect(-1, y - 1.2, 37, y + 1.2, INK); c.rect(-1, y - .95, 37, y + .95, BR); c.rect(-1, y - .7, 37, y - .1, BL, .15, .9)
        for x in np.arange(1.5, 36, 3.6): brivet(c, x, y, .45)
    # dark iron collar ring at top
    c.rect(-1, -1, 37, 1.8, IDD, .3, .9); c.put()

    # ---- stove back furnace grate door (iron frame + 4 bright glowing orange vertical slits!)
    c = C("grate", (-6, 0, 6, 9), BR)
    c.rect(-7, -1, 7, 10, BR); c.rect(-6.5, -1, 6.5, 1.8, BL, .5, .85); c.rect(-6.5, 7.4, 6.5, 10, BDD, .5, .85)
    c.rect(-5.6, .6, 5.6, 8.4, INK); c.rect(-5.2, 1.0, 5.2, 8.0, ID)
    # 4 vertical glowing orange furnace grate slits
    for x in (-3.3, -1.1, 1.1, 3.3):
        c.rect(x - .8, 1.6, x + .8, 7.4, EM1, .35, .8)
        c.rect(x - .62, 1.9, x + .62, 7.1, EM2, .12, 1.0)
        c.rect(x - .38, 2.4, x + .38, 6.6, EM3, .1, 1.0)
        c.rect(x - .18, 3.2, x + .18, 5.6, EM4, .08, .95)
        c.glow([(x - .62, 1.9), (x + .62, 1.9), (x + .62, 7.1), (x - .62, 7.1)])
    for s in (-1, 1):
        brivet(c, s*5.4, 1.4, .42); brivet(c, s*5.4, 7.6, .42)
    c.put()

    # ---- stove chimney cap & curved iron exhaust pipe
    c = C("pipe", (0, 0, 12, 16), IR); iron(c, [(-1, -1), (13, -1), (13, 17), (-1, 17)], 19)
    c.rect(-1, 8.5, 13, 17, BR, .3, .85); c.rect(-1, 9.0, 13, 10.6, BL, .3, .85); c.rect(-1, 14.5, 13, 17, BDD, .4, .85)
    c.rect(-1, 8.3, 13, 8.8, INK); c.rect(-1, .8, 13, 1.8, IDD, .2, .9); c.put()

    # ---- trousers, belt, buckle, pouch
    c = C("pelvis", (0, 100, 26, 79), TD); c.rect(-1, 92, 27, 78, INK, 2, .7); c.put()
    c = C("leg", (-24, 92, 24, 42), TR); c.leather(-24, 90, 24, 43, TD, TL, 7, 24, .4)
    c.rect(-25, 93, -13, 41, TD, 3, .75); c.rect(14, 93, 25, 41, TD, 3, .75); c.rect(-6, 76, 3, 50, TL, 2.2, .8)
    c.rect(-25, 93, 25, 73, TD, 2.4, .8); c.rect(-25, 45, 25, 41, TD, 1.2, .8)
    for q in ([(-9, 71), (-3, 68), (4, 69)], [(8, 65), (3, 62), (-3, 63)], [(-8, 57), (-2, 54.5), (6, 56)]):
        c.line(q, .8, TD, .25, .75, True, 2); c.line([(x + .5, y - .8) for x, y in q], .5, TL, .2, .7, True, 2)
    c.put()

    c = C("belt", (0, 0, 46, 5.2), LE)
    c.rect(-1, .6, 47, 1.9, LL, .4, .85); c.rect(-1, 3.6, 47, 6, LDD, .5, .85)
    c.line([(-1, .35), (47, .35)], .5, INK); c.line([(-1, 4.85), (47, 4.85)], .5, INK)
    c.stitch([(0, .9), (46, .9)], THR, .18, 1.2); c.stitch([(0, 4.3), (46, 4.3)], THR, .18, 1.2)
    for x in (7, 16, 25, 34, 42): brivet(c, x, 2.6, .55)
    c.put()

    c = C("buckle", (-4.1, 3.5, 4.1, -3.5), BD)
    Q = lambda a, b, k=.9: [(-a + k, b), (a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k)]
    c.fill(Q(4.0, 3.4), INK); c.fill(Q(3.7, 3.1), BR); c.fill([(-3, 3.1), (3, 3.1), (2.4, 2.3), (-2.4, 2.3)], BL)
    c.fill(Q(2.5, 2.0, .6), INK); c.fill(Q(2.3, 1.8, .6), LE); bronze(c, [(-2.4, 0), (3.2, 0)], .85); c.put()

    c = C("pouch", (-3.5, 4.2, 3.5, -4.2), STRAP); c.leather(-3.5, 4, 3.5, -4, LD, LL, 4, 22, .4)
    c.rect(-4, -2.4, 4, -5, LDD, .7, .8)
    F = [(-3.4, 4.4), (3.4, 4.4), (3.2, .4), (2.4, -.2), (-2.4, -.2), (-3.2, .4)]
    c.fill([(x, z - .4) for x, z in F], LDD, .3, .9); c.fill(F, LE); c.ell(-.4, 2.8, 2.4, .9, LL, .5, .95)
    c.line(F[1:] + F[:1], .22, LDD); buckle(c, 0, -.4, 1.7, 1.5, .36)
    c.stitch([(-2.8, -1), (-2.8, -3.3), (2.8, -3.3), (2.8, -1)], THR, .16, .7); c.put()

    # ---- split front brown leather apron
    c = C("apron", (0, 0, 22, 26), LE)
    c.leather(0, 0, 22, 26, LD, LL, 9, 32, .45)
    c.rect(-1, -1, 23, 5.5, LDD, 1.8, .85); c.rect(-1, 21.5, 23, 27, LD, 1.4, .75)
    cloth(c, 0, 3, 0, 23, (5, 11, 17), 1.6, LD, LL)
    # stitched border trim
    c.line([(1.0, 0), (1.0, 25.0), (21.0, 25.0), (21.0, 0)], 1.2, LDD)
    c.line([(1.6, 0), (1.6, 24.4), (20.4, 24.4), (20.4, 0)], .55, BR, .1, .85)
    c.stitch([(2.4, 1), (2.4, 23.6), (19.6, 23.6), (19.6, 1)], THR, .2, 1.1); c.put()

    # ---- split back crimson coat-tail skirt
    c = C("skback", (0, 0, 28, 25), CR)
    c.rect(-1, -1, 29, 5.5, CDD, 1.8, .85); cloth(c, 0, 3, 0, 22, (4, 10, 16, 22), 1.8)
    c.rect(-1, 22.8, 29, 26, LE); c.line([(-1, 22.7), (29, 22.7)], .6, INK); c.line([(-1, 23.4), (29, 23.4)], .5, LL, .1, .8)
    c.line([(1.0, 0), (1.0, 24)], 1.1, LE); c.line([(27.0, 0), (27.0, 24)], 1.1, LE); c.put()

    # ---- hanging iron forge tongs on front-right hip
    c = C("tongs", (-2.6, 9.2, 2.6, -9.2), LDD)
    # dark backing + sculpted iron jaws & long arms
    c.line([(-1.2, 8.2), (-1.7, 5.5), (-.5, 3.0), (.8, -8.4)], 1.1, INK, 0, 1, True)
    c.line([(1.2, 8.2), (1.7, 5.5), (.5, 3.0), (-.8, -8.4)], 1.1, INK, 0, 1, True)
    c.line([(-1.2, 8.2), (-1.7, 5.5), (-.5, 3.0), (.8, -8.4)], .72, BR, 0, 1, True)
    c.line([(1.2, 8.2), (1.7, 5.5), (.5, 3.0), (-.8, -8.4)], .72, BL, 0, 1, True)
    brivet(c, 0, 3.0, .65); c.put()

    # ---- glowing ember flask (round bottle with glowing orange lava liquid & glowing orange stopper)
    c = C("flask", (0, 0, 16, 11), LE)
    # stopper top (glowing orange)
    c.rect(-1, -1, 17, 1.9, EM2); c.rect(-1, .2, 17, 1.4, EM3, .2, .95); c.glow([(0, 0), (16, 0), (16, 1.8), (0, 1.8)])
    # bronze neck collar
    c.rect(-1, 1.9, 17, 3.4, BR); c.rect(-1, 2.1, 17, 2.7, BL, .15, .9); c.line([(-1, 1.9), (17, 1.9)], .3, INK); c.line([(-1, 3.4), (17, 3.4)], .3, INK)
    # round bottle belly: upper smoky bronze/glass, lower glowing lava wave!
    c.rect(-1, 3.4, 17, 6.4, BR); c.leather(0, 3.4, 16, 6.4, BD, BL, 5, 14, .4)
    c.rect(-1, 6.2, 17, 11.5, EM1); c.rect(-1, 6.6, 17, 9.6, EM2, .4, .95)
    # bright glowing wavy lava meniscus
    W = [(x, 6.8 + .45*math.sin(x*.8)) for x in np.linspace(-1, 17, 18)]
    c.line(W, .9, EM3, .15, .95, True); c.line(W, .4, EM4, .1, .95, True)
    c.glow([(0, 6.2), (16, 6.2), (16, 10.2), (0, 10.2)])
    # leather harness band
    c.rect(-1, 9.8, 17, 11.5, LDD, .3, .9); c.put()

    # ---- gloves: crimson leather cuff & glove, charcoal black iron forearm plate & iron knuckle plate
    c = C("fore", (-14, 24.8, 14, 41.4), CR)
    c.rect(-15, 24, -8, 42, CDD, 1.4, .75); c.rect(9, 24, 15, 42, CDD, 1.4, .75)
    c.rect(-15, 27.2, 15, 28.4, CL, .3, .85); c.rect(-15, 27.0, 15, 27.3, INK)
    c.rect(-15, 30.8, 15, 32.0, CDD, .3, .85); c.rect(-15, 38.6, 15, 41.8, ID)
    iron(c, [(-5.4, 28.4), (5.4, 28.4), (4.6, 41), (-4.6, 41)], 3); c.put()

    # forearm iron bracer plate
    c = C("bracer", (-6.5, 0, 6.5, 14.6), ID); iron(c, [(-6.5, 0), (6.5, 0), (6.5, 14.6), (-6.5, 14.6)], 21)
    c.line([(-5.8, .6), (5.8, .6), (5.8, 14.0), (-5.8, 14.0), (-5.8, .6)], 1.0, INK)
    c.line([(-5.1, 1.2), (5.1, 1.2), (5.1, 13.4), (-5.1, 13.4), (-5.1, 1.2)], .45, IL, .1, .85)
    c.line([(0, 1.4), (0, 13.2)], .5, ILL, .1, .7)
    for s in (-1, 1):
        for y in (2.2, 7.3, 12.4): irivet(c, s*4.2, y, .48)
    c.put()

    # fist: crimson leather glove + black iron knuckle plate with 4 iron rivets
    c = C("fist", (0, -4.8, 360, 4.8), CR); c.k = abs(c.ky)
    c.rect(128, -6, 290, 6, CR); c.rect(225, -6, 290, 6, CD, .6, .8); c.rect(290, -6, 361, 6, CDD, .5, .85)
    [c.ell(175, y, 26, .6, CL, .3, .9) for y in (-3.4, -1.05, 1.25, 3.5)]
    [c.rect(118, y - .13, 292, y + .13, CDD, .05) for y in (-2.25, .15, 2.35)]
    c.rect(16, -4.1, 102, 4.1, INK); c.rect(22, -3.7, 96, 3.7, IR); c.rect(30, .4, 86, 2.8, IL, .4, .9)
    for y in (-3.4, -1.05, 1.25, 3.5):
        c.ell(118, y, 13, .95, INK); c.ell(118, y, 11, .8, IL); c.ell(115, y + .2, 5, .35, ILL)
    c.put()

    c = C("palm", (0, 0, 24, 9), CR); c.rect(-1, -1, 25, 1.4, CDD, .5, .9); c.ell(18, 5, 5, 3, CL, 1.1, .8); c.stitch([(0, 2), (24, 2)], THR, .2, .9); c.put()
    c = C("finger", (0, 0, 8, 10), CR); c.rect(-1, 6, 9, 9, CL, 1, .7); c.rect(-1, -1, 9, 2, CDD, .6, .8); c.put()

    # ---- boots: black leather shaft, folded dark brown leather top cuff, iron shin plate, ember-rimmed sole
    c = C("boot", (-17, 48, 17, 6.5), BK); c.leather(-17, 44, 17, 8, BKD, BKL, 6, 22, .4)
    c.rect(-18, 48, -10, 6, BKD, 2.2, .75); c.rect(11, 48, 18, 6, BKD, 2.2, .75)
    # two buckled leather straps on the sides
    for z in (31, 19):
        c.rect(-18, z - 2.6, 18, z - 3.3, BKD, .3, .85); c.rect(-18, z, 18, z - 2.7, INK)
        c.rect(-18, z - .2, 18, z - 2.5, LE); c.rect(-18, z - .4, 18, z - 1.1, LL, .1, .85)
        for x in (9.2, -11.8): bronze(c, [(x, z + .3), (x + 2.6, z + .3), (x + 2.6, z - 3.0), (x, z - 3.0), (x, z + .3)], .5)
    c.put()

    # folded dark brown leather top cuff
    c = C("cuff", (-17, 0, 17, 10), LE); c.leather(-17, 0, 17, 10, LD, LL, 15, 22, .45)
    c.rect(-18, -1, 18, 2.4, LL, .6, .85); c.rect(-18, 7.6, 18, 11, LDD, .6, .9)
    c.line([(-18, 9.2), (18, 9.2)], .5, INK); c.stitch([(-17, 8.2), (17, 8.2)], THR, .2, 1.1); c.put()

    # iron shin greave
    c = C("greave", (-6.5, 0, 6.5, 30), ID); iron(c, [(-6.5, 0), (6.5, 0), (6.5, 30), (-6.5, 30)], 22)
    c.line([(-5.8, .8), (5.8, .8), (5.8, 29.2), (-5.8, 29.2), (-5.8, .8)], 1.2, INK)
    c.line([(-5.0, 1.5), (5.0, 1.5), (5.0, 28.5), (-5.0, 28.5), (-5.0, 1.5)], .5, IL, .1, .85)
    c.rect(-3.0, 4, -.8, 24, IL, .8, .85); c.line([(0, 1.6), (0, 28.4)], .4, ILL, .05, .8)
    for s in (-1, 1):
        for y in (4.2, 15.0, 25.5): irivet(c, s*3.8, y, .52)
    c.put()

    # boot foot: charcoal black leather & iron toe cap + BRIGHT GLOWING ORANGE EMBER STRIPE AROUND THE SOLE!
    c = C("foot", (0, 0, 27.6, 10), BK); c.leather(0, 0, 27, 7.5, BKD, BKL, 12, 20, .4)
    c.rect(-1, -1, 28, 2.2, BKL, 1.0, .75); c.rect(-1, 5.2, 28, 8.0, BKD, .9, .75)
    # iron instep & toe plates
    I = [(8.4, -1), (16.8, -1), (15.4, 5.6), (9.6, 5.6)]; iron(c, I, 31); c.line(I + I[:1], .7, INK); irivet(c, 12.6, 3.8, .48)
    T = [(19.0, -1), (28, -1), (28, 7.2), (18.4, 7.2)]; iron(c, T, 32); c.ell(23.2, 2.2, 2.8, 1.3, ILL, .6, .85); c.line([(19.0, -1), (18.4, 7.2)], .6, INK)
    # dark sole base + glowing orange lava stripe running all around the sole!
    c.rect(-1, 7.6, 28, 11, INK)
    c.rect(-1, 8.2, 28, 9.4, EM1)
    c.rect(-1, 8.45, 28, 9.15, EM2, .08, 1.0)
    c.rect(-1, 8.65, 28, 8.95, EM3, .06, .95)
    c.glow([(0, 8.3), (27.6, 8.3), (27.6, 9.3), (0, 9.3)])
    c.put()

    C("dark", (0, 0, 1, 1), IDD).put()
    finish(os.path.join(HERE, "rifle_g3"))

ZT_, ZB_ = B.ZT, B.ZB
if __name__ == "__main__": main()
