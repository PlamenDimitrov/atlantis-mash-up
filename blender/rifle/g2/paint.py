"""Paints rifle_g2.png and rifle_g2_glow.png. Everything is drawn: dark bronze plates with polished edges, grey cloth with a maze border, dark leather, ghost green glass."""
import os, sys
from canvas import *
from shape import *
import headpaint
HERE = os.path.dirname(os.path.abspath(__file__)); SKIN, SKS, SKL = headpaint.SKIN, headpaint.SKS, headpaint.SKL
TE, TD, TDD, TL, TLL = hx("#574a3f"), hx("#3a3029"), hx("#241d19"), hx("#8d7b69"), hx("#d0bda3"); INK = hx("#1a1412")
BC, BD, BDD, BL = hx("#585c5b"), hx("#3e4242"), hx("#2a2d2d"), hx("#7f8683"); MAZE, MAZD, GHOST = hx("#8fcdad"), hx("#2f4a40"), hx("#b9ffd8")
LE, LD, LDD, LL = hx("#533624"), hx("#372318"), hx("#22150f"), hx("#855c3e"); STRAP = hx("#6a432b"); THR = hx("#b8926a")
def shade(c, x0, y0, x1, y1, col, al=.8, b=1.2): c.rect(x0, y0, x1, y1, col, b, al)
def enamel(c, P, seed=1, end=True):       # teal plate: light above, dark below, a few worn chips and scratches
    X, Y = [p[0] for p in P], [p[1] for p in P]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y); w, h = x1 - x0, y1 - y0; u = c.up(); t, b = (y1, y0) if u > 0 else (y0, y1); a = min(w, h); r = random.Random(seed)
    c.fill(P, TE); c.mask(P); c.fill([(x0 - w, t + u*h*.2), (x1 + w, t + u*h*.2), (x1 + w, t - u*h*.22), (x0 - w, t - u*h*.22)], TL, a*.1, .8); c.fill([(x0 - w, b - u*h*.2), (x1 + w, b - u*h*.2), (x1 + w, b + u*h*.26), (x0 - w, b + u*h*.26)], TD, a*.1, .9)
    c.ell(x0 + w*.42, t - u*h*.3, w*.22, h*.12, TLL, a*.07, .6)
    for i in range(7): x, y = x0 + w*r.random(), y0 + h*r.random(); s = a*r.uniform(.015, .04); c.ell(x, y, s*1.8, s, TL if i % 2 else hx("#8a6a45"), s*.2, .6)
    for i in range(4): x, y = x0 + w*r.random(), y0 + h*r.random(); c.line([(x, y), (x + a*.1, y + u*a*.13)], a*.012, TLL, 0, .6, False)
    if end: c.clip = None
def trim(c, P, w, rivets=0): c.gold(P, w); [c.rivet(x, y, w*.34) for x, y in P[::rivets]] if rivets else None
def key(c, x0, x1, base, h, n, w, col=MAZE, lit=False, dirx=1):       # maze (Greek key) band standing on y = base, n hooks between x0 and x1
    u = c.up(); d = (x1 - x0)/n; seg = [[(x0, base), (x1, base)]]
    for i in range(n): X = lambda k: (x0 + d*(i + .1 + k*.8)) if dirx > 0 else (x1 - d*(i + .1 + k*.8)); Y = lambda k: base + u*h*k; seg.append([(X(0), Y(0)), (X(0), Y(1)), (X(1), Y(1)), (X(1), Y(.36)), (X(.45), Y(.36)), (X(.45), Y(.68))])
    for q in seg: c.line(q, w, col)
    if lit: [glowline(c, q, w) for q in seg]
def glowline(c, q, w):
    for a, b in zip(q, q[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); ex, ey, nx, ny = dx/L*w/2, dy/L*w/2, -dy/L*w/2, dx/L*w/2; c.glow([(a[0] - ex + nx, a[1] - ey + ny), (b[0] + ex + nx, b[1] + ey + ny), (b[0] + ex - nx, b[1] + ey - ny), (a[0] - ex - nx, a[1] - ey - ny)])
def gear(c, x, y, r, n=8, fy=1):       # painted gear wheel
    G = gear_pts(n, r); P = lambda k: [(x + a*k, y + b*k*fy) for a, b in G]; E = lambda q, col, b=0, al=1: c.ell(x, y, r*q, r*q*fy, col, b, al); c.fill(P(1.16), LINE); c.fill(P(1), GOLD); E(.7, GL, r*.06, .8); E(.6, GD, r*.04); E(.5, TD); E(.36, LINE); E(.3, GOLD); c.ell(x - r*.07, y + c.up()*r*.08*fy, r*.14, r*.14*fy, GL)
def buckle(c, x, y, w, h, t=.5): c.gold([(x - w/2, y - h/2), (x + w/2, y - h/2), (x + w/2, y + h/2), (x - w/2, y + h/2), (x - w/2, y - h/2)], t); c.gold([(x, y), (x + w/2, y)], t*.7)
def window(c, x0, y0, x1, y1, t):       # small pane of ghost glass in a bronze frame
    c.rect(x0 - t*1.4, y0 - t*1.4, x1 + t*1.4, y1 + t*1.4, LINE); c.rect(x0 - t*1.1, y0 - t*1.1, x1 + t*1.1, y1 + t*1.1, GOLD); c.rect(x0 - t*1.1, y0 - t*1.1, x1 + t*1.1, y0 - t*.6, GL); c.rect(x0 - t*.25, y0 - t*.25, x1 + t*.25, y1 + t*.25, LINE); c.rect(x0, y0, x1, y1, hx("#63c79c")); w, h = x1 - x0, y1 - y0; c.ell((x0 + x1)/2, (y0 + y1)/2, w*.36, h*.34, GHOST, min(w, h)*.12, .9)
    c.fill([(x0 + w*.1, y1 - h*.1), (x0 + w*.5, y0 + h*.1), (x0 + w*.7, y0 + h*.1), (x0 + w*.3, y1 - h*.1)], hx("#effff6"), 0, .7); c.glow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def cloth(c, x0, y0, x1, y1, xs, w): 
    for i, x in enumerate(xs): q = [(x, y0), (x + w*(.5 if i % 2 else -.5), (y0 + y1)/2), (x - w*.2, y1)]; c.line(q, w, BD, w*.3, .85, True, 2); c.line([(a + w*.9, b) for a, b in q], w*.7, BL, w*.28, .75, True, 2)
def leather(c, x0, y0, x1, y1, seed): c.leather(x0, y0, x1, y1, LD, LL, seed, 24, .4)
def main():
    start(ISL, LE); headpaint.main()
    # helmet: x = 0 front .. 40 back (one side), y = cm down from the crown
    c = C("helm", (0, 0, 40, HL), TE); X = lambda a: a/180*40; E = [(X(a), hy(low(a))) for a in (0, 10, 25, 40, 54, 60, 66, 80, 98, 122, 150, 180)]; enamel(c, [(-1, -1), (41, -1), (41, HL + 1), (-1, HL + 1)], 3)
    c.rect(-1, -1, 41, 8, TL, 2, .7); c.ell(X(45), 6, 5, 2.6, TLL, 1.3, .7); c.ell(X(125), 6, 5, 2.6, TLL, 1.4, .5)
    st = [(X(a), hy(z)) for a, z in ((0, 171), (50, 170), (90, 167), (135, 164), (180, 162.6))]; off = lambda k: [(x, y + k) for x, y in st]; fold = [(X(a), hy(z)) for a, z in ((60, 160.6), (80, 160.4), (122, 159.8), (180, 159))]
    c.line(off(.5), 4.2, TDD, .4, .7, True); c.line(st, 3.3, INK, 0, 1, True); c.line(st, 2.9, STRAP, 0, 1, True); c.line(off(-.7), .7, LL, .15, .9, True); buckle(c, X(74), hy(168.3), 2.6, 3.6)
    c.line(fold, .8, TDD, .15, .95, True); c.line([(x, y + .9) for x, y in fold], .9, TL, .25, .9, True); [c.rivet(X(a), hy(163.4), .5) for a in (66, 110)]
    c.fill(E + [(41, HL + 2), (-1, HL + 2)], GD); trim(c, [(x + (.6 if 4 <= i <= 5 else 0), y - .8) for i, (x, y) in enumerate(E)], 1.7); c.put()
    c = C("crest", (0, 0, 37, 10), GOLD); c.k = abs(c.ky)
    for y0, y1, col in ((-1, 2.6, GD), (2.8, 7.2, GOLD), (7.4, 11, GD)): c.rect(-1, y0, 38, y1, col)
    c.rect(-1, .8, 38, 1.7, GOLD, .2); c.rect(-1, 8.3, 38, 9.2, GOLD, .2); c.rect(-1, 3.1, 38, 3.9, GL, .1); c.rect(-1, 6.2, 38, 6.9, GL, .1, .7); [c.rect(-1, y - .13, 38, y + .13, LINE) for y in (2.75, 7.25)]; c.put()
    c = C("tooth", (0, 0, 1, 1), GOLD); c.rect(-1, -1, 2, .36, GL, .02, .85); c.rect(-1, .37, 2, .41, LINE); c.rect(-1, .42, 2, .56, GL, .04, .8); c.rect(-1, .86, 2, 2, GD, .06, .9); c.put()
    c = C("cheek", (-6, 0, 6, 13), GOLD); I = [(-4.6, -1), (4.6, -1), (4.6, 11.4), (-4.6, 11.4)]; c.fill([(x*1.05, y*1.02) for x, y in I], LINE); enamel(c, I, 8); c.ell(0, 5, 2.6, 2, TLL, .9, .5); c.rect(-7, 0, -5.4, 13, GL, .1, .8); [c.rivet(0, y, .6) for y in (4, 9.6)]; c.put()
    c = C("rim", (0, 0, 10, 1), GOLD); c.k = abs(c.ky); c.rect(-1, .06, 11, .2, GL, .03, .9); c.rect(-1, .38, 11, .43, LINE); c.rect(-1, .47, 11, .62, GL, .04, .8); c.rect(-1, .8, 11, 1.2, GD, .05, .9); c.rect(-1, -.2, 11, .04, LINE); c.put()
    c = C("glass", (-1, 1, 1, -1), hx("#3f9c78")); c.ell(0, 0, .95, .95, hx("#6fd6aa"), .08); c.ell(0, -.25, .7, .55, hx("#a6f3cd"), .15); c.ell(0, -.35, .4, .3, hx("#dcffec"), .12); c.fill([(-.75, .12), (-.25, .72), (.05, .78), (-.6, -.12)], hx("#f3fff9"), .02, .9); c.line([(-.5, -.3), (.3, .72)], .07, hx("#f3fff9"), 0, .7); c.glow([(math.cos(t*.3927), math.sin(t*.3927)) for t in range(16)]); c.put()
    # chest: x = angle/90*26, y = height
    c = C("tfront", (-26, ZT_, 26, ZB_), LE); t = lambda x, z: (math.copysign(math.degrees(math.asin(min(1, abs(x)/(smooth(B.TOR, z, 1) + 1.4))**(1/.88)))/90*26, x), z); T = lambda P: [t(*p) for p in P]; lip = [(a/90*26, lz(a)) for a in range(-90, 91, 6)]
    leather(c, -26, 92, 26, 108, 4); c.rect(-27, 98.5, 27, 90, LDD, .8, .8); [(c.line([(x, 108), (x*.95, 92)], .3, LDD), c.stitch([(x + .8, 108), (x*.95 + .8, 92)], THR, .2, 1)) for x in (-18, -9, 9, 18)]
    P = lip + [(27, 146), (-27, 146)]; enamel(c, P, 5); c.mask(P); c.rect(-27, 140, 27, 128, TL, 2.5, .5)
    for s in (-1, 1): c.ell(s*8.5, 124.5, 6, 3.6, TL, 2, .95); c.ell(s*8, 126.4, 2.8, 1.1, TLL, .8, .85); c.ell(s*9.5, 117.6, 6.5, 1.4, TDD, 1.0, .75); c.rect(s*27, 146, s*20.5, 90, TDD, 2, .7)
    c.line([(0, 135), (0, 104)], 1.0, TDD, .3, .6); c.line([(.5, 134), (.5, 105)], .35, TLL, .05, .8); c.clip = None
    for q in ([(-22.5, 124), (-17, 116), (-13, 106)], [(22.5, 124), (17, 116), (13, 106)]): trim(c, T(q), .9)
    for x in (-13.6, 13.6): c.rect(x - 2.2, 141, x + 2.2, 124, LINE); c.rect(x - 1.9, 141, x + 1.9, 124, STRAP); c.rect(x - 1.5, 141, x - .5, 124, LL, .25, .8); buckle(c, x, 128.5, 4.2, 3)
    trim(c, [(x, z + 1.2) for x, z in lip], 2.1); [c.rivet(x, z + 1.2, .5) for x, z in lip[1:-1:4]]; c.line([(x, z) for x, z in lip], .4, LINE); c.line([(x, z - 1) for x, z in lip], 1.4, LDD, .4, .8)
    N = [(-27, 139.4), (-13, 138.4), (-7, 136.6), (0, 132.6), (7, 136.6), (13, 138.4), (27, 139.4)]; c.fill(N + [(27, 146), (-27, 146)], BC); c.fill([(x, z + 1.4) for x, z in N] + N[::-1], BDD, .5, .9); c.line([(0, 133), (0, 142)], .4, BDD); c.rect(-27, 146, 27, 142.4, SKIN); trim(c, N, 1.3); c.put()
    c = C("tback", (0, ZT_, 26, ZB_), LE); leather(c, 0, 92, 26, 107, 5); c.rect(-1, 98.5, 27, 90, LDD, .8, .8); lb = lz(90); P = [(-1, lb), (27, lb), (27, 139.6), (-1, 139.6)]; enamel(c, P, 6); c.rect(18, 146, 27, lb, TDD, 2.5, .6); trim(c, [(17.5, 139), (19, 120), (16.5, 107)], .8); c.rect(-1, 135, 17, 131.6, TL, 1, .7)
    for d, col, w in ((0, LINE, 3.6), (0, STRAP, 3.0), (-.8, LL, .7)): c.line([(9 + d, 140), (9.5 + d, 128), (15 + d, 114), (27, 109 + d)], w, col, 0, 1, True)
    trim(c, [(-1, lb + 1.1), (27, lb + 1.1)], 2.0); c.rect(-1, lb, 27, lb - 1.4, LDD, .4, .8)
    c.fill([(-1, 146), (27, 146), (27, 139.6), (-1, 139.6)], BC); c.fill([(-1, 146), (27, 146), (27, 142.4), (-1, 142.4)], SKIN); trim(c, [(-1, 139.4), (27, 139.4)], 1.0); c.put()
    # sleeve: x round (0 outside, + front), y along the arm: blue cloth to 18.3, skin below
    c = C("sleeve", (-19, -9, 19, 28), BC); c.rect(-20, -10, 20, 9, BD, 1.5, .8); cloth(c, 0, 3, 0, 13, (-15, -9, -2, 5, 12), 1.4); c.rect(-20, -10, -12, 19, BDD, 2, .6); c.rect(14, -10, 20, 19, BDD, 2, .6); c.rect(-20, 14.8, 20, 18.4, LE); c.rect(-20, 15.4, 20, 16.6, LL, .3, .8); trim(c, [(-20, 15.2), (20, 15.2)], .7); trim(c, [(-20, 17.9), (20, 17.9)], .7)
    c.rect(-20, 18.4, 20, 29, SKIN); c.rect(-20, 18.3, 20, 20.4, SKS, .5, .95); c.rect(-20, 18.25, 20, 18.5, LINE); c.rect(-20, 20, -11, 29, SKS, 1.6, .75); c.rect(12, 20, 20, 29, SKS, 1.6, .75); c.ell(0, 25.5, 4.4, 2.6, SKL, 1.4, .7); c.put()
    c = C("collar", (0, 0, 20, 5), BC); c.rect(-1, 2.6, 21, 6, BD, .7, .8); c.rect(-1, 1.6, 21, 2.4, BL, .3, .8); trim(c, [(-1, .7), (21, .7)], .9); c.put()
    # shoulder plate: x front/back, y 0 neck .. 20 edge
    c = C("paul", (-12, 0, 12, 20), TE); enamel(c, [(-13, -1), (13, -1), (13, 21), (-13, 21)], 9); c.ell(0, 9.4, 9, 4.6, TL, 1.8, .95); c.ell(-1, 8, 5, 1.9, TLL, 1.0, .95); c.ell(-1.6, 7.6, 2, .7, hx("#efe2cd"), .5, .8); c.line([(-7, 13), (-5, 12.2), (-4.4, 13.6)], .22, TDD); c.line([(4, 5), (5.4, 6), (5, 7.2)], .22, TDD)
    c.rect(-13, 2.8, 13, 4, TDD, .35, .8); c.rect(-13, -1, 13, 2.7, GOLD); c.rect(-13, .4, 13, 1.5, GL, .15, .9); c.rect(-13, 2.5, 13, 2.8, LINE); c.rect(-13, 16.6, 13, 21, GOLD); c.rect(-13, 17.0, 13, 18.3, GL, .15, .9); c.rect(-13, 19.3, 13, 21, GD, .2, .8); c.rect(-13, 16.3, 13, 16.7, LINE)
    for s in (-1, 1): trim(c, [(s*11.4, 0), (s*11.4, 20)], 1.3); gear(c, s*7.6, 13.0, 2.7)
    c.put()
    c = C("lame", (-9, 0, 9, 8), TE); enamel(c, [(-10, -1), (10, -1), (10, 9), (-10, 9)], 12); c.rect(-10, 2.6, 10, 4, TL, .5, .8); c.rect(-10, -1, 10, 1.8, TDD, .7, .8); trim(c, [(-8.4, 0), (-8.4, 7), (8.4, 7), (8.4, 0)], 1.6); c.put()
    c = C("strap", (0, 0, 110, 5), STRAP); c.k = abs(c.ky); c.rect(-1, .5, 111, 1.7, LL, .4, .85); c.rect(-1, 3.4, 111, 6, LD, .5, .8); c.rect(-1, -1, 111, .3, INK); c.rect(-1, 4.7, 111, 6, INK); [c.rect(x, y, x + 1.1, y + .18, THR) for x in np.arange(0, 110, 2) for y in (.6, 4.2)]
    for x in (70, 27): c.rect(x - 2.6, -1, x + 2.6, 6, LINE); c.rect(x - 2.2, -1, x + 2.2, 6, GOLD); c.rect(x - 1.8, .3, x + 1.8, 1.2, GL); c.rect(x - 1.2, 1.2, x + 1.2, 3.8, LINE); c.rect(x - .9, 1.5, x + .9, 3.5, LL)
    c.put()
    c = C("bolt", (-1.4, 6.6, 1.4, -6.6), LD); c.rect(-1.5, 3.3, 1.5, -4.2, hx("#8a5d3a")); c.rect(-.5, 3.3, -.05, -4.2, hx("#c08a58"), .04, .9)       # shaft, pale fletching, glowing tip
    c.rect(-1.5, 7, 1.5, 3.1, hx("#cfc6b0")); c.rect(.0, 7, 1.5, 3.1, hx("#8f8672"), .1, .9); [c.line([(s*1.4, z + .8), (0, z)], .14, hx("#6d6453")) for z in np.arange(3.2, 6.5, .7) for s in (-1, 1)]; c.rect(-.14, 7, .14, 3, LINE); c.rect(-1.5, 3.2, 1.5, 2.6, GOLD); c.rect(-1.5, -3.5, 1.5, -4.1, GOLD); c.rect(-1.5, -4.1, 1.5, -7, hx("#8fe0bb")); c.rect(-1.5, -4.1, 0, -7, GHOST, .05); c.glow([(-1.4, -4.2), (1.4, -4.2), (1.4, -6.6), (-1.4, -6.6)]); c.put()
    # box pack: x across, y over the top and down the back (top 0..6.5, flap ..18.7, edge ..19.9, body ..37.3)
    c = C("pack", (-10.8, 0, 10.8, 37.3), STRAP); c.leather(-10.8, 0, 10.8, 37, LD, LL, 5, 26, .35); c.rect(-11, 1, 11, 5.4, LL, 1.2, .8); c.rect(-11, 7, 11, 9, LL, .8, .8); c.rect(-11, 14, 11, 19, LD, 1.4, .7); c.rect(-11, 18.6, 11, 22, LDD, .5, .95); c.rect(-11, 33, 11, 38, LD, 1.4, .8)
    for x in (-7.4, 7.4): c.rect(x - 1.3, -1, x + 1.3, 23.6, LINE); c.rect(x - 1.05, -1, x + 1.05, 23.4, LE); c.rect(x - .8, -1, x - .2, 23, LL, .1, .9); buckle(c, x, 21.6, 3, 2.6, .55)
    trim(c, [(-11, 6.6), (11, 6.6)], 1.5); trim(c, [(-11, 17.8), (11, 17.8)], 1.5); trim(c, [(-11, 36.3), (11, 36.3)], 1.7)
    for s in (-1, 1): trim(c, [(s*10, 6.6), (s*10, 17.8)], 1.3); trim(c, [(s*10, 20), (s*10, 36.3)], 1.3); [c.rivet(s*10, y, .5) for y in (8.5, 15.8, 24, 33)]
    window(c, -4.2, 9.2, 4.2, 15.0, .9); gear(c, 0, 28.3, 6.2); c.put()
    c = C("packside", (0, 0, 10.4, 28.6), STRAP); c.leather(0, 0, 10, 28, LD, LL, 6, 16, .35); c.rect(-1, 11, 11, 14, LDD, .5, .9); c.rect(-1, 25, 11, 30, LD, 1, .8); trim(c, [(0, 10.4), (10.4, 10.4)], 1.2); trim(c, [(0, 27.8), (10.4, 27.8)], 1.4); trim(c, [(0, .5), (10.4, .5)], 1.2); trim(c, [(7.6, 12), (7.6, 27)], 1.0); window(c, 3, 3, 6.6, 8, .8); gear(c, 4.2, 19.4, 3); c.put()
    c = C("gear", (-1, 1, 1, -1), GOLD); c.ell(0, 0, .98, .98, GOLD); c.ell(-.1, .35, .8, .5, GL, .15, .8); c.ell(0, 0, .62, .62, LINE); c.ell(0, 0, .57, .57, GD); c.ell(0, 0, .5, .5, TD); [c.line([(0, 0), (.55*math.sin(t), .55*math.cos(t))], .14, GOLD) for t in (math.pi*i/3 for i in range(6))]; c.ell(0, 0, .26, .26, LINE); c.ell(0, 0, .22, .22, GOLD); c.ell(-.05, .06, .1, .1, GL)
    c.put()
    # trousers, belt and what hangs on it
    c = C("pelvis", (0, 100, 26, 79), LD); c.rect(-1, 92, 27, 78, LDD, 2, .8); c.put()
    c = C("leg", (-24, 92, 24, 42), hx("#4a3f37")); c.leather(-24, 90, 24, 43, hx("#332a25"), hx("#6e5f53"), 7, 24, .4); c.rect(-25, 93, -13, 41, LDD, 3, .7); c.rect(14, 93, 25, 41, LDD, 3, .7); c.rect(-6, 76, 3, 50, hx("#75665a"), 2.2, .85); c.rect(-25, 93, 25, 73, LDD, 2.4, .8); c.rect(-25, 45, 25, 41, LDD, 1.2, .8)
    for q in ([(-9, 71), (-3, 68), (4, 69)], [(8, 65), (3, 62), (-3, 63)], [(-8, 57), (-2, 54.5), (6, 56)], [(-15, 60), (-12, 54), (-15, 48)], [(15, 62), (12, 55), (15, 49)]): c.line(q, .8, LDD, .25, .75, True, 2); c.line([(x + .5, y - .8) for x, y in q], .5, hx("#8a7a6c"), .2, .7, True, 2)
    for x in (-12, 12): c.line([(x, 93), (x*.98, 41)], .3, LDD); c.stitch([(x + .8, 91), (x*.98 + .8, 43)], THR, .18, 1)
    c.put()
    c = C("belt", (0, 0, 46, 5.2), LE); c.rect(-1, .6, 47, 1.9, LL, .4, .85); c.rect(-1, 3.6, 47, 6, LDD, .5, .85); trim(c, [(-1, .35), (47, .35)], .55); trim(c, [(-1, 4.85), (47, 4.85)], .55); [c.rivet(x, 2.6, .6) for x in (6.5, 9, 18, 21, 31, 34, 40, 43)]; c.put()
    c = C("buckle", (-3.9, 3.4, 3.9, -3.4), GD); Q = lambda a, b, k=.9: [(-a + k, b), (a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k)]; c.fill(Q(3.8, 3.3), LINE); c.fill(Q(3.6, 3.1), GOLD); c.fill([(-3, 3.1), (3, 3.1), (2.4, 2.3), (-2.4, 2.3)], GL); c.fill([(-3.6, 2.4), (-2.7, 1.8), (-2.7, -1.8), (-3.6, -2.4)], GL, 0, .6); c.fill(Q(2.5, 2.0, .6), LINE); c.fill(Q(2.3, 1.8, .6), LE); c.rect(-2, 1.4, 2, .6, LL, .2, .8); c.gold([(-2.4, 0), (3.2, 0)], .8); c.put()
    c = C("pouch", (-3.5, 4.2, 3.5, -4.2), STRAP); c.leather(-3.5, 4, 3.5, -4, LD, LL, 4, 24, .4); c.rect(-4, -2.4, 4, -5, LDD, .7, .8); F = [(-3.4, 4.4), (3.4, 4.4), (3.2, .4), (2.4, -.2), (-2.4, -.2), (-3.2, .4)]; c.fill([(x, z - .4) for x, z in F], LDD, .3, .9); c.fill(F, hx("#7a4f34")); c.ell(-.4, 2.8, 2.4, .9, LL, .5, .95); c.line(F[1:] + F[:1], .22, LDD); c.rect(-.7, 1.4, .7, -1.8, LINE); c.rect(-.55, 1.3, .55, -1.7, STRAP); buckle(c, 0, -.4, 1.7, 1.5, .34); c.stitch([(-2.8, -1), (-2.8, -3.3), (2.8, -3.3), (2.8, -1)], THR, .16, .7); c.line([(-3.2, 3.9), (3.2, 3.9), (3.2, -3.9), (-3.2, -3.9), (-3.2, 3.9)], .2, LINE); c.put()
    # cloth: skirt sides, back, long front panel
    def skirt(isl, W, H1, hem, n, xs, sides, h):       # grey cloth, maze band along the hem, thin green edge lines
        c = C(isl, (0, 0, W, H1), BC); c.rect(-1, -1, W + 1, H1*.24, BDD, 1.6, .85); cloth(c, 0, H1*.15, 0, H1*.8, xs, 1.7); c.rect(-1, hem - h - 1.6, W + 1, H1 + 1, MAZD, .1); key(c, 0, W, hem - .9, h - .6, n, .5); c.rect(-1, hem - h - 1.5, W + 1, hem - h - 1.0, MAZE); c.rect(-1, hem - .2, W + 1, hem + .3, MAZE); c.rect(-1, hem + .3, W + 1, H1 + 1, BDD)
        for x in sides: c.rect(x - .32, -1, x + .32, hem, MAZE)
        return c
    skirt("skirt", 28, 22, 21.2, 7, (5, 10, 15, 20, 25), (.8,), 3.6).put(); skirt("skback", 40, 22, 21.2, 10, (4, 10, 16, 22, 28, 34), (), 3.6).put(); skirt("tabard", 15, 25, 24.2, 4, (4.6, 10.4), (.8, 14.2), 3.8).put()
    # forearm: skin, then a dark leather glove; the outside is teal for the far model, the bracer lies on it
    c = C("fore", (-14, 24.8, 14, 41.4), SKIN); c.rect(-15, 24, -8, 42, SKS, 1.4, .75); c.rect(9, 24, 15, 42, SKS, 1.4, .75); c.rect(-15, 27.4, 15, 28.8, SKS, .3, .9); c.rect(-15, 28.5, 15, 43, LE)
    for i, y in enumerate((28.5, 32.8, 37.1)): c.rect(-15, y + .3, 15, y + 1.4, LL, .25, .8); c.rect(-15, y + 3.9, 15, y + 4.4, LDD, .1); c.stitch([(-15, y + 3.4), (15, y + 3.4)], THR, .18, 1)
    enamel(c, [(-5.4, 28.4), (5.4, 28.4), (4.6, 41), (-4.6, 41)], 3); trim(c, [(-5.4, 28.4), (5.4, 28.4), (4.6, 41), (-4.6, 41), (-5.4, 28.4)], .8); c.rect(-15, 28.35, 15, 28.65, LINE); c.put()
    # forearm guard: maze on a dark green field; the bright lines glow. The outline runs along the island's border
    def frame_(isl, w, h, e, sd):
        c = C(isl, (-w/2, 0, w/2, h), GOLD); a = w/2; c.rect(-a - 1, .25, a + 1, .8, GL, .1, .9); c.line([(-a + .5, 0), (-a + .5, h)], .5, GL, .05, .9); c.line([(a - .3, 0), (a - .3, h)], .4, GD, .05, .9); c.rect(-a - 1, h - .5, a + 1, h + 1, GD, .1, .8); I = [(-a + e, e), (a - e, e), (a - e, h - e), (-a + e, h - e)]; c.fill([(x*1.03, y + (.2 if y > h/2 else -.2)) for x, y in I], LINE); enamel(c, I, sd); return c, a
    c, a = frame_("bracer", 13, 14.6, 1.5, 21); c.fill([(-4.4, 2.1), (4.4, 2.1), (4.4, 12.5), (-4.4, 12.5)], MAZD); c.ell(0, 5, 3.4, 3, hx("#456a5b"), 1, .8); key(c, -4.0, 4.0, 6.7, 3.9, 2, .55, GHOST, True); key(c, -4.0, 4.0, 11.9, 3.9, 2, .55, GHOST, True, -1); [c.rivet(s*(a - .75), y, .42) for s in (-1, 1) for y in (1.2, 7.3, 13.4)]; c.put()
    c, a = frame_("greave", 13, 31, 1.6, 22); c.fill([(0, 0), (a - 1.7, 1.7), (a - 1.7, 29.3), (0, 29.3)], TD, .3, .45); c.rect(-3.4, 4, -1, 25, TL, .8, .9); c.rect(-2.4, 6, -1.4, 18, TLL, .4, .8); c.line([(0, 1.7), (0, 29.3)], .3, TLL, .02, .8); trim(c, [(-a, 25.6), (0, 27), (a, 25.6)], .9); [c.rivet(s*3.6, y, .5) for s in (-1, 1) for y in (4, 23.4)]; c.put()
    c = C("knee", (-1, 1, 1, -1), GOLD); c.ell(-.05, .06, .97, .97, GL, .04, .8); c.ell(.03, -.05, .9, .9, GOLD, .04); c.ell(0, 0, .78, .78, LINE); c.ell(0, 0, .74, .74, TE); c.ell(.05, -.25, .6, .42, TD, .16, .9); c.ell(-.05, .22, .5, .36, TL, .12, .95); c.ell(-.12, .32, .26, .17, TLL, .07, .95); [c.rivet(.58*math.cos(t), .58*math.sin(t), .06) for t in (.79, 2.36, 3.93, 5.5)]; c.put()
    # fist: x = 0..360 from the back of the hand over the knuckles to the finger tips; full leather glove, brass knuckle plate
    c = C("fist", (0, -4.8, 360, 4.8), LE); c.k = abs(c.ky); c.rect(128, -6, 290, 6, hx("#6a452f")); c.rect(225, -6, 290, 6, LD, .6, .8); c.rect(290, -6, 361, 6, LDD, .5, .8); [c.ell(175, y, 26, .6, LL, .3, .9) for y in (-3.4, -1.05, 1.25, 3.5)]; [c.ell(262, y, 11, .5, LL, .15, .8) for y in (-3.4, -1.05, 1.25, 3.5)]; [c.rect(118, y - .13, 292, y + .13, LDD, .05) for y in (-2.25, .15, 2.35)]; c.rect(16, -4.1, 100, 4.1, LINE); c.rect(20, -3.9, 96, 3.9, GOLD); c.rect(20, 3.2, 96, 3.7, GL); c.rect(30, -3.2, 86, 3.2, TE); c.rect(36, .4, 80, 2.6, TL, .4, .9); [(c.ell(118, y, 13, .95, LINE), c.ell(118, y, 11, .8, GOLD), c.ell(115, y + .2, 5, .35, GL)) for y in (-3.4, -1.05, 1.25, 3.5)]; c.put()
    c = C("palm", (0, 0, 24, 9), LE); c.rect(-1, -1, 25, 1.4, LDD, .5, .9); c.ell(18, 5, 5, 3, LL, 1.1, .8); c.ell(6, 5, 5, 2.6, LL, 1.1, .5); c.stitch([(0, 2), (24, 2)], THR, .2, .9); c.put()
    c = C("finger", (0, 0, 8, 10), LE); c.rect(-1, 6, 9, 9, LL, 1, .7); c.rect(-1, -1, 9, 2, LDD, .6, .8); c.stitch([(0, 5), (8, 5)], THR, .2, .8); c.put()
    # boot shaft: x round (0 front), y height; two buckled straps, teal band on top
    c = C("boot", (-17, 49, 17, 7), LE); leather(c, -17, 45, 17, 8, 6); c.rect(-18, 48, -10, 6, LDD, 2.2, .7); c.rect(11, 48, 18, 6, LDD, 2.2, .7); c.rect(-9, 38, -5.5, 12, LL, 1.0, .7); c.rect(-18, 50, 18, 41.4, STRAP); c.rect(-18, 48.2, 18, 46.6, LL, .4, .9); c.rect(-18, 41.9, 18, 41.4, LINE); c.stitch([(-17, 42.6), (17, 42.6)], THR, .2, 1); [gear(c, x, 45.4, 2.4) for x in (-9.6, 9.6)]; c.rect(-18, 41.4, 18, 40, LDD, .4, .8); c.rect(0, 0, 0, 0, LDD); c.rect(-18, 43.6, 18, 42, LDD, .4, .8)
    for z in (37, 19): c.rect(-18, z - 2.7, 18, z - 3.4, LDD, .3, .8); c.rect(-18, z, 18, z - 2.8, LINE); c.rect(-18, z - .2, 18, z - 2.6, hx("#6b4229")); c.rect(-18, z - .4, 18, z - 1.1, LL, .1, .9); c.stitch([(-17, z - 2.2), (17, z - 2.2)], THR, .18, 1); [c.gold([(x, z + .3), (x + 2.6, z + .3), (x + 2.6, z - 3.1), (x, z - 3.1), (x, z + .3)], .5) for x in (9.4, -12)]
    c.put()
    # shoe: x heel..toe, y from the top (0) down to the sole (10); a bronze plate over the instep, leather toe
    c = C("foot", (0, 0, 27.6, 10), LE); leather(c, 0, 0, 27, 8, 12); c.rect(-1, -1, 28, 2.4, LL, 1.1, .75); c.rect(-1, 5.4, 28, 8.4, LDD, 1.0, .7); c.rect(-1, -1, 4.6, 8.2, LD, .1, .9); c.stitch([(4.9, 0), (4.9, 8)], THR, .16, .8)
    I = [(8.8, -1), (17.2, -1), (15.4, 5.2), (10, 5.2)]; enamel(c, I, 31); c.ell(12.6, 1.2, 2.6, 1, TLL, .6, .8); trim(c, I, 1.1); c.rivet(12.6, 3.8, .45); c.rect(11.4, 5.8, 14.2, 8.2, LINE); c.rect(11.7, 5.8, 13.9, 8.2, STRAP); c.ell(22.4, 1.8, 2.6, 1.1, LL, .6, .9); c.line([(19.4, -1), (19, 8.2)], .25, LDD); c.stitch([(19.9, 0), (19.5, 8)], THR, .16, .8); c.rect(-1, 8.2, 28, 11, hx("#1b1310")); c.rect(-1, 8.35, 28, 8.9, hx("#54433a"), .08, .9); c.rect(-1, 8.05, 28, 8.3, LINE); c.put()
    C("dark", (0, 0, 1, 1), LDD).put(); finish(os.path.join(HERE, "rifle_g2"))
ZT_, ZB_ = B.ZT, B.ZB
if __name__ == "__main__": main()
