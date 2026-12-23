"""Paints rifle_g1.png and rifle_g1_glow.png. Everything is drawn: teal enamel, brass, sea blue cloth with waves, dark leather, glass with water."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from coral import coral
from canvas import *
from shape import *
import headpaint
HERE = os.path.dirname(os.path.abspath(__file__)); SKIN, SKS, SKL = headpaint.SKIN, headpaint.SKS, headpaint.SKL
TE, TD, TDD, TL, TLL = hx("#47797a"), hx("#305a60"), hx("#21434a"), hx("#6fa8a4"), hx("#a9d6cd"); INK = hx("#14262b")
BC, BD, BDD, BL = hx("#2a6d99"), hx("#1b4a72"), hx("#123452"), hx("#4c9cc4"); FOAM, WAVE = hx("#e2fbf7"), hx("#7fd9e4")
LE, LD, LDD, LL = hx("#54321f"), hx("#371f14"), hx("#24130c"), hx("#7e5236"); THR = hx("#c09664")
def shade(c, x0, y0, x1, y1, col, al=.8, b=1.2): c.rect(x0, y0, x1, y1, col, b, al)
def enamel(c, P, seed=1, end=True):       # teal plate: light above, dark below, a few worn chips and scratches
    X, Y = [p[0] for p in P], [p[1] for p in P]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y); w, h = x1 - x0, y1 - y0; u = c.up(); t, b = (y1, y0) if u > 0 else (y0, y1); a = min(w, h); r = random.Random(seed)
    c.fill(P, TE); c.mask(P); c.fill([(x0 - w, t + u*h*.2), (x1 + w, t + u*h*.2), (x1 + w, t - u*h*.22), (x0 - w, t - u*h*.22)], TL, a*.1, .8); c.fill([(x0 - w, b - u*h*.2), (x1 + w, b - u*h*.2), (x1 + w, b + u*h*.26), (x0 - w, b + u*h*.26)], TD, a*.1, .9)
    c.ell(x0 + w*.42, t - u*h*.3, w*.22, h*.12, TLL, a*.07, .6)
    for i in range(7): x, y = x0 + w*r.random(), y0 + h*r.random(); s = a*r.uniform(.015, .04); c.ell(x, y, s*1.8, s, TL if i % 2 else hx("#8a6a45"), s*.2, .6)
    for i in range(4): x, y = x0 + w*r.random(), y0 + h*r.random(); c.line([(x, y), (x + a*.1, y + u*a*.13)], a*.012, TLL, 0, .6, False)
    if end: c.clip = None
def trim(c, P, w, rivets=0): c.gold(P, w); [c.rivet(x, y, w*.34) for x, y in P[::rivets]] if rivets else None
def gem(c, x, y, rx, ry):
    u = c.up(); D = lambda k: [(x, y + u*ry*k), (x + rx*k, y + u*ry*.15*k), (x, y - u*ry*k), (x - rx*k, y + u*ry*.15*k)]; c.fill(D(1.5), LINE); c.fill(D(1.38), GOLD); c.fill([D(1.38)[i] for i in (3, 0, 1)] + [(x, y + u*ry*.6)], GL, 0, .8); c.fill(D(1.08), LINE); d = D(1); c.fill(d, hx("#35b9d6")); o = (x, y + u*ry*.15); c.fill([d[0], o, d[3]], hx("#d2fbff")); c.fill([d[0], d[1], o], hx("#7eeaf5")); c.fill([d[3], o, d[2]], hx("#5fdcee")); c.glow(d)
def swirl(c, x, y, r, w, s=1):       # engraved wave scroll
    u = c.up(); P = [(x + s*r*(1 - t/15)*math.cos(t*.62), y + u*r*(1 - t/15)*math.sin(t*.62)) for t in range(14)]; P = [(x + s*r*1.15, y - u*r*1.1)] + P; c.line([(a, b - u*w*.7) for a, b in P], w, TLL, 0, .6, True, 1); c.line(P, w, TDD, 0, .95, True, 1)
def waves(c, x0, x1, hem, h, n, up=None):       # painted sea along a cloth hem; hem(x) = height of the edge
    u = c.up(); X = np.linspace(x0, x1, 90); L = (x1 - x0)/n
    def crest(k, ph, sharp): return [(x, hem(x) + u*h*(k + .2*(abs(math.sin(math.pi*(x/L + ph)))**sharp))) for x in X]
    for k, ph, col in ((.8, .2, BL), (.46, .55, hx("#2f8fbb")), (.12, .1, hx("#1f6f9d"))):
        E = crest(k, ph, .6); c.fill(E + [(x1, hem(x1) - u*h), (x0, hem(x0) - u*h)], col); c.line(E, h*.085, FOAM if k > .3 else WAVE); c.line([(x, y - u*h*.1) for x, y in E], h*.05, WAVE, 0, .7)
    r = random.Random(int(h*100) + n)
    for i in range(n*3): x = lerp(x0, x1, r.random()); c.ell(x, hem(x) + u*h*r.uniform(1.12, 1.5), h*.035, h*.035, FOAM)
def cloth(c, x0, y0, x1, y1, xs, w): 
    for i, x in enumerate(xs): q = [(x, y0), (x + w*(.5 if i % 2 else -.5), (y0 + y1)/2), (x - w*.2, y1)]; c.line(q, w, BD, w*.3, .85, True, 2); c.line([(a + w*.9, b) for a, b in q], w*.7, BL, w*.28, .75, True, 2)
def water(c, x0, x1, top, bot, line, seed, n):       # glass full of water, water line at `line`
    H_ = bot - top; c.rect(x0, top, x1, line, hx("#b6eedd"))
    for k, col in ((0, "#7ce3ec"), (.22, "#55c6e2"), (.5, "#38a4d0"), (.78, "#2683b6")): y = lerp(line, bot, k); c.rect(x0, y, x1, bot + H_, hx(col), abs(H_)*.05 if k else 0)
    c.rect(x0, line - H_*.012, x1, line + H_*.012, hx("#f4fffd")); r = random.Random(seed); s = abs(H_)
    for i in range(n): x, y, q = lerp(x0, x1, r.uniform(.08, .92)), lerp(line, bot, r.uniform(.12, .92)), s*r.uniform(.012, .026); c.ell(x, y, q, q, hx("#c9f7fb")); c.ell(x, y, q*.65, q*.65, hx("#58c4e2"), 0, .8); c.ell(x - q*.3, y + c.up()*q*.3, q*.3, q*.3, (255, 255, 255))
def leather(c, x0, y0, x1, y1, seed): c.leather(x0, y0, x1, y1, LD, LL, seed, 24, .4)
def main():
    start(ISL, LE); headpaint.main()
    # helmet: x = 0 front .. 40 back (one side), y = cm down from the crown
    c = C("helm", (0, 0, 40, HL), TE); X = lambda a: a/180*40; E = [(X(a), hy(low(a))) for a in (0, 9, 25, 41, 57, 63, 67, 80, 98, 122, 150, 180)]; enamel(c, [(-1, -1), (41, -1), (41, HL + 1), (-1, HL + 1)], 3)
    c.rect(-1, -1, 41, 7, TL, 2, .5); c.rect(-1, 0, 41, 2.5, TLL, 1.4, .3)
    for a in (60, 118): c.line([(X(a), 5), (X(a), hy(167))], .5, TDD, .05, .9); c.line([(X(a) + .5, 5), (X(a) + .5, hy(167))], .3, TLL, .05, .7)
    b0, b1 = hy(172.2), hy(169.3); c.rect(-1, b0 - .25, 41, b1 + .25, INK); c.rect(-1, b0, 41, b1, LE); c.rect(-1, b0 + .3, 41, b0 + 1.1, LL, .2, .9); c.stitch([(0, b0 + .4), (40, b0 + .4)], THR, .16, 1); c.stitch([(0, b1 - .4), (40, b1 - .4)], THR, .16, 1); c.gold([(X(96), b0 - .3), (X(110), b0 - .3), (X(110), b1 + .3), (X(96), b1 + .3), (X(96), b0 - .3)], .5)
    c.rect(-1, b1 + .2, 41, b1 + 1.2, TDD, .4, .7); c.line([(x, y - 2.3) for x, y in E[6:]], .3, TDD, 0, .9); c.line([(x, y - 2.0) for x, y in E[6:]], .22, TLL, 0, .6); swirl(c, X(82), hy(155.5), 1.7, .5); ex, ey = X(104), hy(159.5)       # brass ear cap
    for r, col in ((3.5, LINE), (3.2, GOLD), (2.6, GD), (2.3, TD), (1.5, LINE), (1.25, GOLD), (.6, GL)): c.ell(ex, ey, r, r, col)
    for t in range(8): c.ell(ex + 2.9*math.cos(t*.785), ey + 2.9*math.sin(t*.785), .28, .28, GL)
    c.fill([(x, y) for x, y in E] + [(41, HL + 2), (-1, HL + 2)], GD); trim(c, [(x + (.55 if 4 <= i <= 5 else 0), y - .65) for i, (x, y) in enumerate(E)], 1.35, 0); [c.rivet(X(a), hy(low(a)) - .65, .36) for a in (18, 33, 48, 80, 98, 122, 150, 172)]; gem(c, 0, hy(166.7), 1.5, 1.6); c.put()
    c = C("crest", (0, 0, 32, 8), TE); c.k = abs(c.ky); c.rect(-1, 2.6, 33, 9, TE); c.rect(-1, 5.6, 33, 9, TD, .6, .8); [c.line([(x, 2.6), (x, 9)], .35, TDD) for x in range(3, 32, 4)]; [c.line([(x + .4, 2.6), (x + .4, 9)], .2, TLL, 0, .7) for x in range(3, 32, 4)]; c.rect(-1, -1, 33, 2.4, GOLD); c.rect(-1, .7, 33, 1.5, GL, .1, .8); c.rect(-1, 2.3, 33, 2.75, LINE); c.rect(-1, 2.75, 33, 3.6, GOLD); c.rect(-1, 3.6, 33, 3.9, LINE); c.put()
    c = C("rim", (0, 0, 8, 1), GOLD); c.k = abs(c.ky); c.rect(-1, .06, 9, .2, GL, .03, .9); c.rect(-1, .38, 9, .43, LINE); c.rect(-1, .5, 9, .64, GL, .04, .7); c.rect(-1, .78, 9, 1.2, GD, .05, .9); c.rect(-1, -.2, 9, .04, LINE); [(c.ell(i + .5, .2, .12, .07, LINE), c.ell(i + .5, .2, .08, .05, GL)) for i in range(8)]; c.put()
    c = C("glass", (-1, 1, 1, -1), hx("#1f86b4")); c.ell(0, 0, .95, .95, hx("#35bfe0"), .08); c.ell(0, -.25, .7, .55, hx("#8df0f8"), .15); c.ell(0, -.35, .4, .3, hx("#e0ffff"), .12); c.fill([(-.75, .12), (-.25, .72), (.05, .78), (-.6, -.12)], hx("#f4ffff"), .02, .9); c.line([(-.5, -.3), (.3, .72)], .07, hx("#f4ffff"), 0, .7); c.glow([(math.cos(t*.3927), math.sin(t*.3927)) for t in range(16)]); c.put()
    # chest: x = angle/90*26, y = height
    c = C("tfront", (-26, ZT_, 26, ZB_), LE); t = lambda x, z: (math.copysign(math.degrees(math.asin(min(1, abs(x)/(smooth(B.TOR, z, 1) + 1.4))**(1/.88)))/90*26, x), z); T = lambda P: [t(*p) for p in P]; lip = [(a/90*26, lz(a)) for a in range(-90, 91, 6)]
    leather(c, -26, 92, 26, 108, 4); c.rect(-27, 98.5, 27, 90, LDD, .8, .8); [(c.line([(x, 108), (x*.95, 92)], .3, LDD), c.stitch([(x + .8, 108), (x*.95 + .8, 92)], THR, .2, 1)) for x in (-18, -9, 9, 18)]
    P = lip + [(27, 146), (-27, 146)]; enamel(c, P, 5); c.mask(P); c.rect(-27, 140, 27, 128, TL, 2.5, .5)
    for s in (-1, 1): c.ell(s*8.5, 124.5, 6, 3.6, TL, 2, .95); c.ell(s*8, 126.4, 2.8, 1.1, TLL, .8, .85); c.ell(s*9.5, 117.6, 6.5, 1.4, TDD, 1.0, .75); c.rect(s*27, 146, s*20.5, 90, TDD, 2, .7)
    c.line([(0, 135), (0, 104)], 1.0, TDD, .3, .6); c.line([(.5, 134), (.5, 105)], .35, TLL, .05, .8); c.clip = None
    I = T([(12.2, 138), (13.6, 130), (15.0, 122), (13.6, 114.5), (9, 111.5), (0, 108.4)]); I = I + [(-x, z) for x, z in I[-2::-1]]; trim(c, I, 1.15); [c.rivet(x, z, .45) for x, z in I[1:-1] if abs(x) > .1]
    for s in (-1, 1): swirl(c, s*20, 121, 2.3, .55, -s); swirl(c, s*8.4, 114.4, 1.6, .45, s)
    trim(c, [(x, z + 1.0) for x, z in lip], 1.7); [c.rivet(x, z + 1.0, .42) for x, z in lip[1:-1:3]]; c.line([(x, z) for x, z in lip], .4, LINE); c.line([(x, z - 1) for x, z in lip], 1.4, LDD, .4, .8)
    N = [(-27, 139.4), (-13, 138.4), (-7, 136.6), (0, 132.6), (7, 136.6), (13, 138.4), (27, 139.4)]; c.fill(N + [(27, 146), (-27, 146)], SKIN); c.fill([(x, z + 1.8) for x, z in N] + N[::-1], SKS, .5, .9); c.fill(T([(-4, 141), (4, 141), (3, 135.5), (-3, 135.5)]), SKS, .7, .7); trim(c, N, 1.3); c.put()
    c = C("tback", (0, ZT_, 26, ZB_), LE); leather(c, 0, 92, 26, 107, 5); c.rect(-1, 98.5, 27, 90, LDD, .8, .8); lb = lz(90); P = [(-1, lb), (27, lb), (27, 139.6), (-1, 139.6)]; enamel(c, P, 6); c.rect(18, 146, 27, lb, TDD, 2.5, .6); c.line([(17, 139), (18.5, 120), (16, 107)], .4, TDD, 0, .9, True); c.line([(17.5, 139), (19, 120), (16.5, 107)], .25, TLL, 0, .7, True); [c.rivet(15, z, .5) for z in (112, 120, 128)]; trim(c, [(-1, lb + .9), (27, lb + .9)], 1.6); c.rect(-1, lb, 27, lb - 1.4, LDD, .4, .8)
    c.fill([(-1, 146), (27, 146), (27, 139.6), (-1, 139.6)], BC); c.fill([(-1, 146), (27, 146), (27, 142.4), (-1, 142.4)], SKIN); trim(c, [(-1, 139.4), (27, 139.4)], 1.0); c.put()
    # sleeve: x round (0 outside, + front), y along the arm: blue cloth to 18.3, skin below
    c = C("sleeve", (-19, -9, 19, 28), BC); c.rect(-20, -10, 20, 9, BD, 1.5, .8); cloth(c, 0, 3, 0, 13, (-15, -9, -2, 5, 12), 1.4); c.rect(-20, -10, -12, 19, BDD, 2, .6); c.rect(14, -10, 20, 19, BDD, 2, .6); waves(c, -20, 20, lambda x: 14.8, 3.2, 7); c.rect(-20, 14.8, 20, 18.4, LE); c.rect(-20, 15.4, 20, 16.6, LL, .3, .8); trim(c, [(-20, 15.2), (20, 15.2)], .7); trim(c, [(-20, 17.9), (20, 17.9)], .7)
    c.rect(-20, 18.4, 20, 29, SKIN); c.rect(-20, 18.3, 20, 20.4, SKS, .5, .95); c.rect(-20, 18.25, 20, 18.5, LINE); c.rect(-20, 20, -11, 29, SKS, 1.6, .75); c.rect(12, 20, 20, 29, SKS, 1.6, .75); c.ell(0, 25.5, 4.4, 2.6, SKL, 1.4, .7); c.put()
    c = C("collar", (0, 0, 20, 5), BC); c.rect(-1, 2.6, 21, 6, BD, .7, .8); c.rect(-1, 1.6, 21, 2.4, BL, .3, .8); trim(c, [(-1, .7), (21, .7)], .9); c.put()
    # shoulder plate: x front/back, y 0 neck .. 20 edge
    c = C("paul", (-12, 0, 12, 20), TE); enamel(c, [(-13, -1), (13, -1), (13, 21), (-13, 21)], 9); c.ell(0, 9, 7, 3.4, TL, 1.8, .9); c.ell(-.5, 7.6, 3.6, 1.2, TLL, .8, .85); [c.line([(x*.6, 3.4), (x, 16.8)], .3, TDD, .02, .9) for x in (-6.4, 6.4)]; [c.line([(x*.6 + .35, 3.4), (x + .35, 16.8)], .2, TLL, 0, .7) for x in (-6.4, 6.4)]; swirl(c, 0, 12.6, 1.9, .5)
    c.rect(-13, 2.5, 13, 3.8, TDD, .35, .8); c.rect(-13, -1, 13, 2.4, GOLD); c.rect(-13, .4, 13, 1.2, GL, .15, .85); c.rect(-13, 2.3, 13, 2.6, LINE); c.rect(-13, 17.0, 13, 21, GOLD); c.rect(-13, 17.4, 13, 18.2, GL, .15, .85); c.rect(-13, 19.3, 13, 21, GD, .2, .8); c.rect(-13, 16.8, 13, 17.1, LINE); [c.rivet(x, 18.5, .5) for x in (-9, -5.4, -1.8, 1.8, 5.4, 9)]
    for s in (-1, 1): trim(c, [(s*11.6, 0), (s*11.6, 20)], .9)
    c.put()
    c = C("lame", (-9, 0, 9, 8), TE); enamel(c, [(-10, -1), (10, -1), (10, 9), (-10, 9)], 12); c.rect(-10, -1, 10, 1.8, TDD, .7, .8); trim(c, [(-8.6, 0), (-8.6, 7.4), (8.6, 7.4), (8.6, 0)], 1.1); [c.rivet(x, 7.3, .36) for x in (-6, -2, 2, 6)]; c.put()
    c = C("strap", (0, 0, 110, 5), LE); c.k = abs(c.ky); c.rect(-1, .5, 111, 1.7, LL, .4, .8); c.rect(-1, 3.4, 111, 6, LDD, .5, .8); c.rect(-1, -1, 111, .3, INK); c.rect(-1, 4.7, 111, 6, INK); [c.rect(x, y, x + 1.1, y + .18, THR) for x in np.arange(0, 110, 2) for y in (.6, 4.2)]; [c.gold([(x, -.3), (x, 5.3)], .6) for x in (72, 76)]; c.put()
    # cartridge: glowing water between brass caps, held by a leather loop
    c = C("cart", (-1, 4, 1, -4), GOLD); c.k = abs(c.ky); water(c, -1.2, 1.2, 2.8, -2.8, 2.1, 5, 9); c.rect(-1.2, 1.7, 1.2, -2.8, hx("#5fe6f4"), .3, .45); c.rect(-.55, 2.8, -.3, -2.8, (255, 255, 255), .06, .85); c.rect(.7, 2.8, 1.2, -2.8, hx("#1d7fae"), .2, .6); [c.glow([(-1, a), (1, a), (1, b), (-1, b)]) for a, b in ((2.2, .85), (-.85, -2.8))]
    for a, b in ((4.5, 2.75), (-2.75, -4.5)): c.rect(-1.2, a, 1.2, b, GOLD); c.rect(-.6, a, -.2, b, GL, .1, .9); c.rect(.6, a, 1.2, b, GD, .15, .8)
    c.rect(-1.2, .8, 1.2, -.8, LE); c.rect(-.6, .8, 0, -.8, LL, .15, .8); [c.rect(-1.2, z + .1, 1.2, z - .1, LINE) for z in (2.75, -2.75, .8, -.8, 3.5, -3.5)]; c.put()
    # coral pack: x round the outside (sides 0..6.4 and 29.4..35.8, back between), y down
    c = C("tank", (0, 0, 35.8, 26.2), hx("#0c4a8c")); d = ImageDraw.Draw(c.im)
    def dot(x, y, r, col): (a, b), r = c.px((x, y)), r*c.k; d.ellipse((a - r, b - r, a + r, b + r), fill=hx(col))
    for x, rx in ((17.9, 6.5), (3.5, 2.2), (32.3, 2.2)): c.rect(x - rx*1.3, 20, x + rx*1.3, 24, hx("#08305f"), 2, .8); c.ell(x, 11.5, rx, 6.5, hx("#1c86cc"), 1.6, .95); c.ell(x, 6.5, rx*.7, 2.6, hx("#4fc0ea"), 1.2, .7)
    coral(dot, 17.9, 24.4, 20, 7.4, 1); coral(dot, 3.5, 24.2, 13, 2.2, 2, .6); coral(dot, 32.3, 24.2, 13, 2.2, 3, .6)
    for y0, y1 in ((-1, 2.6), (23.6, 27)): c.rect(-1, y0, 37, y1, GOLD); c.rect(-1, y0 + 1.4, 37, y0 + 2.1, GL, .15, .85); [c.rect(-1, y - .16, 37, y + .16, LINE) for y in (y0, y1)]; [c.rivet(x, (max(y0, 0) + min(y1, 26.2))/2, .5) for x in (1.2, 5, 10.5, 14.2, 17.9, 21.6, 25.3, 31, 34.6)]
    for a, b in ((-1, .7), (6.4, 9.4), (26.4, 29.4), (35.1, 37)): c.rect(a, 2.6, b, 23.6, GOLD); c.rect(lerp(a, b, .2), 2.6, lerp(a, b, .45), 23.6, GL, .15, .8); [c.rect(x - .14, 2.7, x + .14, 23.5, LINE) for x in (a, b)]
    c.put(); c = C("tanktop", (0, 0, 21, 8.6), GOLD); c.ell(10, 3.5, 9, 2.6, GL, 1.2, .7); c.line([(.7, .7), (20.3, .7), (20.3, 6.4), (18.4, 7.9), (2.6, 7.9), (.7, 6.4), (.7, .7)], .3, GD); [c.rivet(x, y, .4) for x in (2, 10.5, 19) for y in (1.8, 6.6)]; c.put()
    c = C("valve", (0, 0, 6, 3), GOLD); c.k = abs(c.ky); c.rect(-1, -1, 7, 1, GL); c.rect(-1, .95, 7, 1.15, LINE); [c.rect(x, 1.1, x + .15, 4, GD) for x in np.arange(0, 6, .5)]; c.rect(-1, 2.3, 7, 4, GD, .2, .8); c.put()
    # trousers, belt and what hangs on it
    c = C("pelvis", (0, 100, 26, 79), LD); c.rect(-1, 92, 27, 78, LDD, 2, .8); c.put()
    c = C("leg", (-24, 92, 24, 42), LE); leather(c, -24, 90, 24, 43, 7); c.rect(-25, 93, -13, 41, LDD, 3, .7); c.rect(14, 93, 25, 41, LDD, 3, .7); c.rect(-5, 76, 2, 50, LL, 2.2, .85); c.rect(-25, 93, 25, 73, LDD, 2.4, .8); c.rect(-25, 45, 25, 41, LDD, 1.2, .8)
    for q in ([(-9, 71), (-3, 68), (4, 69)], [(8, 65), (3, 62), (-3, 63)], [(-8, 57), (-2, 54.5), (6, 56)], [(-15, 60), (-12, 54), (-15, 48)], [(15, 62), (12, 55), (15, 49)]): c.line(q, .8, LDD, .25, .75, True, 2); c.line([(x + .5, y - .8) for x, y in q], .5, LL, .2, .7, True, 2)
    for x in (-12, 12): c.line([(x, 93), (x*.98, 41)], .3, LDD); c.stitch([(x + .8, 91), (x*.98 + .8, 43)], THR, .18, 1)
    c.put()
    c = C("belt", (0, 0, 46, 5.2), LE); c.rect(-1, .6, 47, 1.9, LL, .4, .85); c.rect(-1, 3.6, 47, 6, LDD, .5, .85); trim(c, [(-1, .35), (47, .35)], .55); trim(c, [(-1, 4.85), (47, 4.85)], .55); [c.rivet(x, 2.6, .6) for x in (6.5, 9, 18, 21, 31, 34, 40, 43)]; c.put()
    c = C("buckle", (-3.9, 3.4, 3.9, -3.4), GD); R = lambda a, b, k=.9: [(-a + k, b), (a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k)]; c.fill(R(3.8, 3.3), LINE); c.fill(R(3.6, 3.1), GOLD); c.fill([(-3, 3.1), (3, 3.1), (2.4, 2.3), (-2.4, 2.3)], GL); c.fill([(-3.6, 2.4), (-2.7, 1.8), (-2.7, -1.8), (-3.6, -2.4)], GL, 0, .6); c.fill(R(2.6, 2.1, .7), LINE); c.fill(R(2.4, 1.9, .7), TE); c.rect(-2, 1.7, 2, .8, TL, .2, .8); gem(c, 0, 0, 1.0, 1.15); c.put()
    c = C("pouch", (-3.5, 4.2, 3.5, -4.2), LE); leather(c, -3.5, 4, 3.5, -4, 4); c.rect(-4, -2.4, 4, -5, LDD, .7, .8); F = [(-3.4, 4.4), (3.4, 4.4), (3.1, .9), (0, -.7), (-3.1, .9)]; c.fill([(x, z - .4) for x, z in F], LDD, .3, .9); c.fill(F, hx("#6d4329")); c.ell(-.4, 2.8, 2.2, .8, LL, .5, .9); trim(c, [F[1], F[2], F[3], F[4], F[0]], .42); c.ell(0, .9, .95, .95, LINE); c.ell(0, .9, .8, .8, GOLD); c.ell(0, .9, .5, .5, hx("#6fe3f0")); c.stitch([(-2.8, 0), (-2.8, -3.3), (2.8, -3.3), (2.8, 0)], THR, .16, .7); c.line([(-3.2, 3.9), (3.2, 3.9), (3.2, -3.9), (-3.2, -3.9), (-3.2, 3.9)], .2, LINE); c.put()
    c = C("flask", (0, 98.6, 6, 87.5), GOLD); c.k = abs(c.ky); water(c, -1, 7, 96.4, 87, 93.8, 4, 12); c.glow([(0, 93.8), (6, 93.8), (6, 87.5), (0, 87.5)]); [(c.rect(x, 96, x + .4, 87, (255, 255, 255), .08, .7), c.rect(x + 1.5, 96, x + 1.9, 87, hx("#1d6f9e"), .2, .6)) for x in (.6, 3.6)]; c.rect(-1, 99.5, 7, 96.5, hx("#8a5a34")); c.rect(-1, 96.8, 7, 96.0, GOLD); c.rect(-1, 91.6, 7, 90.6, GOLD); c.rect(-1, 91.5, 7, 91.2, GL); [c.rect(-1, z + .08, 7, z - .08, LINE) for z in (96.8, 96, 91.6, 90.6)]; c.put()
    # cloth: skirt sides, back, long front panel
    def skirt(isl, W, H1, hem, n, xs, sides, h):
        c = C(isl, (0, 0, W, H1), BC); c.rect(-1, -1, W + 1, H1*.24, BDD, 1.6, .85); cloth(c, 0, H1*.15, 0, H1*.72, xs, 1.7); waves(c, -.5, W + .5, lambda x: hem, h, n); trim(c, [(-1, hem + .55), (W + 1, hem + .55)], 1.0)
        for x in sides: c.rect(x - .75, -1, x + .75, hem, hx("#79b9bd")); c.line([(x - .75, 0), (x - .75, hem)], .22, BDD); c.line([(x + .75, 0), (x + .75, hem)], .22, BDD); c.stitch([(x, 0), (x, hem)], hx("#e4f5ee"), .2, 1)
        return c
    skirt("skirt", 28, 22, 20.9, 6, (5, 10, 15, 20, 25), (.9,), 4.6).put(); skirt("skback", 40, 22, 20.9, 8, (4, 10, 16, 22, 28, 34), (), 4.6).put()
    c = skirt("tabard", 13, 27, 25.8, 3, (3.6, 9.4), (.9, 12.1), 5.4); x, y = 6.5, 12.4; c.line([(x + 2.9*(1 - i/16)*math.cos(i*.6), y + 2.9*(1 - i/16)*math.sin(i*.6)) for i in range(15)], .75, BDD, 0, 1, True, 1); c.line([(x + 2.9*(1 - i/16)*math.cos(i*.6), y - .1 + 2.9*(1 - i/16)*math.sin(i*.6)) for i in range(15)], .45, GL, 0, 1, True, 1); c.put()
    # forearm: skin, then a dark leather glove; the outside is teal for the far model, the bracer lies on it
    c = C("fore", (-14, 24.8, 14, 41.4), SKIN); c.rect(-15, 24, -8, 42, SKS, 1.4, .75); c.rect(9, 24, 15, 42, SKS, 1.4, .75); c.rect(-15, 27.4, 15, 28.8, SKS, .3, .9); c.rect(-15, 28.5, 15, 43, LE)
    for i, y in enumerate((28.5, 32.8, 37.1)): c.rect(-15, y + .3, 15, y + 1.4, LL, .25, .8); c.rect(-15, y + 3.9, 15, y + 4.4, LDD, .1); c.stitch([(-15, y + 3.4), (15, y + 3.4)], THR, .18, 1)
    enamel(c, [(-5.4, 28.4), (5.4, 28.4), (4.6, 41), (-4.6, 41)], 3); trim(c, [(-5.4, 28.4), (5.4, 28.4), (4.6, 41), (-4.6, 41), (-5.4, 28.4)], .8); c.rect(-15, 28.35, 15, 28.65, LINE); c.put()
    # plates with an aqua gem: outline runs along the island's border
    def guard(isl, w, h, gy, gr, sd):
        c = C(isl, (-w/2, 0, w/2, h), GOLD); a = w/2; e = 1.35; c.rect(-a - 1, -1, a + 1, h + 1, GOLD); c.rect(-a - 1, .25, a + 1, .75, GL, .1, .9); c.line([(-a + .45, 0), (-a + .45, h)], .4, GL, .05, .9); c.line([(a - .3, 0), (a - .3, h)], .4, GD, .05, .9); c.rect(-a - 1, h - .5, a + 1, h + 1, GD, .1, .8); I = [(-a + e, e), (a - e, e), (a - e, h - e), (-a + e, h - e)]; c.fill([(x*1.03, y + (.2 if y > h/2 else -.2)) for x, y in I], LINE); enamel(c, I, sd, False)
        c.fill([(0, 0), (a, 0), (a, h), (0, h)], TD, .3, .45); c.line([(0, gy), (0, h)], .3, TLL, .02, .8); c.line([(-a, h*.45), (0, h*.62), (a, h*.45)], .35, TDD); c.line([(-a, h*.45 + .4), (0, h*.62 + .4), (a, h*.45 + .4)], .22, TLL, 0, .8); c.clip = None; swirl(c, 0, h*.79, w*.12, .4); gem(c, 0, gy, gr, gr*1.35); [c.rivet(s*(a - e/2), y, .4) for s in (-1, 1) for y in (1.2, h/2, h - 1.2)]; c.put()
    guard("bracer", 11, 14.6, 4.3, 1.5, 21); guard("greave", 13, 34, 8.6, 2.3, 22)
    # fist: x = 0..360 from the back of the hand over the knuckles to the finger tips; full leather glove, brass knuckle plate
    c = C("fist", (0, -4.8, 360, 4.8), LE); c.k = abs(c.ky); c.rect(128, -6, 290, 6, hx("#623c27")); c.rect(225, -6, 290, 6, LD, .6, .8); c.rect(290, -6, 361, 6, LDD, .5, .8); [c.ell(175, y, 26, .6, LL, .3, .9) for y in (-3.4, -1.05, 1.25, 3.5)]; [c.ell(262, y, 11, .5, LL, .15, .8) for y in (-3.4, -1.05, 1.25, 3.5)]; [c.rect(118, y - .13, 292, y + .13, LDD, .05) for y in (-2.25, .15, 2.35)]; c.rect(20, -4.0, 112, 4.0, LINE); c.rect(24, -3.8, 108, 3.8, GOLD); c.rect(32, -3.3, 100, 3.3, TE); c.rect(36, .8, 96, 2.8, TL, .4, .9); [c.ell(104, y, 5, .3, GL) for y in (-3, -1, 1, 3)]; [c.rect(135, y - .7, 147, y + .7, THR, .1, .35) for y in (-3.4, -1.05, 1.25, 3.5)]; c.put()
    c = C("palm", (0, 0, 24, 9), LE); c.rect(-1, -1, 25, 1.4, LDD, .5, .9); c.ell(18, 5, 5, 3, LL, 1.1, .8); c.ell(6, 5, 5, 2.6, LL, 1.1, .5); c.stitch([(0, 2), (24, 2)], THR, .2, .9); c.put()
    c = C("finger", (0, 0, 8, 10), LE); c.rect(-1, 6, 9, 9, LL, 1, .7); c.rect(-1, -1, 9, 2, LDD, .6, .8); c.stitch([(0, 5), (8, 5)], THR, .2, .8); c.put()
    # boot shaft: x round (0 front), y height; two buckled straps, teal band on top
    c = C("boot", (-17, 49, 17, 7), LE); leather(c, -17, 45, 17, 8, 6); c.rect(-18, 48, -10, 6, LDD, 2.2, .7); c.rect(11, 48, 18, 6, LDD, 2.2, .7); c.rect(-9, 38, -5.5, 12, LL, 1.0, .7); c.rect(-18, 50, 18, 43.8, TE); c.rect(-18, 47.6, 18, 46.4, TL, .3, .9); trim(c, [(-18, 48.4), (18, 48.4)], .9); trim(c, [(-18, 44.2), (18, 44.2)], .9); c.rect(-18, 43.6, 18, 42, LDD, .4, .8)
    for z in (36, 27, 18): c.rect(-18, z - 2.7, 18, z - 3.4, LDD, .3, .8); c.rect(-18, z, 18, z - 2.8, LINE); c.rect(-18, z - .2, 18, z - 2.6, hx("#6b4229")); c.rect(-18, z - .4, 18, z - 1.1, LL, .1, .9); c.stitch([(-17, z - 2.2), (17, z - 2.2)], THR, .18, 1); [c.gold([(x, z + .3), (x + 2.6, z + .3), (x + 2.6, z - 3.1), (x, z - 3.1), (x, z + .3)], .5) for x in (9.4, -12)]
    c.put()
    # shoe: x heel..toe, y from the top (0) down to the sole (10); metal toe cap
    c = C("foot", (0, 0, 27.6, 10), LE); leather(c, 0, 0, 27, 8, 12); c.rect(-1, -1, 28, 2.2, LL, 1.1, .6); c.rect(-1, 5.4, 28, 8.4, LDD, 1.0, .7); c.rect(-1, -1, 4.6, 8.2, LD, .1, .9); c.fill([(9.0, -1), (13.4, -1), (12.8, 8.2), (8.4, 8.2)], LINE); c.fill([(9.3, -1), (13.1, -1), (12.5, 8.2), (8.7, 8.2)], hx("#6b4229")); c.gold([(8.8, 3.4), (13.0, 3.4), (12.8, 6.4), (8.6, 6.4), (8.8, 3.4)], .55)
    enamel(c, [(17.6, -1), (29, -1), (29, 8.2), (17.6, 8.2)], 31); c.ell(22.6, 1.6, 3, 1.1, TLL, .7, .8); c.line([(22.8, 0), (24.6, 8.2)], .25, TDD); trim(c, [(17.9, -1), (17.9, 8.2)], 1.1); [c.rivet(17.9, y, .36) for y in (1.4, 4, 6.6)]; trim(c, [(18, 7.7), (28, 7.7)], .8); c.rect(-1, 8.2, 28, 11, hx("#1f130d")); c.rect(-1, 8.35, 28, 8.9, hx("#54392a"), .08, .9); c.rect(-1, 8.05, 28, 8.3, LINE); c.put()
    C("dark", (0, 0, 1, 1), LDD).put(); finish(os.path.join(HERE, "rifle_g1"))
ZT_, ZB_ = B.ZT, B.ZB
if __name__ == "__main__": main()
