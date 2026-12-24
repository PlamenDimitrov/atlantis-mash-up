"""Paints rifle_g4.png and rifle_g4_glow.png for the Frost set: warm brown and dark red-brown leather, cream and grey fur, cream bone,
dark iron, tan rope, ice blue glow."""
import os, math, random
import numpy as np
from canvas import *
from shape import *
import headpaint
HERE = os.path.dirname(os.path.abspath(__file__)); SKIN, SKS, SKL = headpaint.SKIN, headpaint.SKS, headpaint.SKL
INK = hx("#1d1410")
IR, ID, IDD, IL, ILL = hx("#565b61"), hx("#373b41"), hx("#1f2226"), hx("#838a92"), hx("#c3cad0")       # iron
RE, RD, RDD, RL = hx("#73382d"), hx("#4c231d"), hx("#2f1512"), hx("#98533f")                           # red-brown leather
LE, LD, LDD, LL = hx("#835638"), hx("#573622"), hx("#332013"), hx("#ad7a51")                           # warm brown leather
DL, DD_, DLL = hx("#50372a"), hx("#33221a"), hx("#745342")                                             # dark leather: belt, gloves
TR, TD, TL = hx("#5d4934"), hx("#3c2e20"), hx("#7e6649")                                               # trousers
BO, BOD, BOL, BOE = hx("#d9caa4"), hx("#a08c66"), hx("#f6edd3"), hx("#6d5a3e")                         # bone
RO, ROD, ROL = hx("#b28c57"), hx("#6e5030"), hx("#dcbb84")                                             # rope
WO, WD, WL = hx("#8d6740"), hx("#5c3f25"), hx("#b38a5b")                                               # wood
SE, SED, SEL = hx("#83817f"), hx("#54524f"), hx("#aaa7a2")                                             # seal-skin
IC1, IC2, IC3, IC4 = hx("#2a8fc4"), hx("#55c4ee"), hx("#a5e8ff"), hx("#f0fcff")                        # ice glow
CREAM = [hx(x) for x in ("#7d6f5e", "#a89a85", "#cbbea8", "#e4dac6", "#f7f1e3")]
GREY = [hx(x) for x in ("#5c554d", "#827a70", "#a69d92", "#c5bdb1", "#e0dacf")]
mix = lambda a, b, t: tuple(round(x + (y - x)*t) for x, y in zip(a, b))

def zz(p, q, amp, step, seed=1):
    """Zigzag points from p to q, teeth to the side n = left of the way."""
    r = random.Random(seed); p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); n = max(2, int(L/step)); e = (q - p)/L; s = np.array([-e[1], e[0]]); out = []
    for i in range(n): a = p + e*L*i/n; out += [tuple(a), tuple(a + e*step*r.uniform(.3, .6) + s*amp*r.uniform(.6, 1.15))]
    return out + [tuple(q)]
def fur(c, P=None, d=1, w=1.5, l=3.4, pal=CREAM, seed=1, tone=None, axis="y", edge=True):
    """Soft clay-like fur: long tufts that all run one way, tips along +y (d=1) or -y (d=-1) of the island (axis x: along x). A smooth base
    with broad soft light and dark tufts over it, low contrast. tone(x, y) -> 0 dark .. 1 light, x and y 0..1 of the island."""
    r = random.Random(seed); W, H_ = c.im.size; k = c.k; sw, sl = w*k, l*k*1.25; N = 40
    T = np.array([[min(max(tone(i/(N - 1), j/(N - 1)) if tone else .6, 0), 1)*3.999 for i in range(N)] for j in range(N)]); Pal = np.array(pal, float); I = T.astype(int); base = Pal[I] + (Pal[np.minimum(I + 1, 4)] - Pal[I])*(T - I)[..., None]
    lay = Image.fromarray(base.astype(np.uint8)).resize((W, H_), Image.BICUBIC); B0 = np.asarray(lay, float); img = lambda col, t: Image.fromarray((B0*(1 - t) + np.array(col, float)*t).astype(np.uint8))
    A, B_ = (W, H_) if axis == "y" else (H_, W); sg = d*(1 if (c.ky if axis == "y" else c.kx) > 0 else -1); area = (A + sw)*(B_ + sl)/(sw*sl)
    def tufts(n, ww, ll, al, blur, col, t):
        m = Image.new("L", c.im.size); D = ImageDraw.Draw(m)
        for i in range(max(4, round(area*n))):
            x = ((i*.618034 + r.uniform(-.04, .04)) % 1)*(A + sw) - sw/2; y = r.uniform(-.5*sl, B_ + .5*sl); w_, L = sw*ww*r.uniform(.7, 1.3), sl*ll*r.uniform(.75, 1.25)
            Q = [(x + s*w_*.5*f, y + sg*L*(g - .5)) for s, G in ((-1, ((0, 0), (.6, .18), (1, .42), (.75, .7), (0, 1))), (1, ((.75, .7), (1, .42), (.6, .18)))) for f, g in G]
            D.polygon(Q if axis == "y" else [(q, p) for p, q in Q], fill=round(255*al*r.uniform(.6, 1)))
        lay.paste(img(col, t), (0, 0), m.filter(ImageFilter.GaussianBlur(blur*S)))
    tufts(.55, 1.5, 1.5, .7, 2.0, pal[1], .42); tufts(.5, 1.3, 1.4, .8, 1.4, pal[4], .7); tufts(.45, .55, 1.2, .75, .7, pal[1], .42); tufts(.6, .5, 1.1, .9, .6, pal[4], .85)
    if P is None: c.im.paste(lay, (0, 0)); return
    if edge: c.fill(P, INK, .28, .5); c.line(list(P) + [P[0]], .22, mix(pal[0], INK, .3))
    m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=255); c.im.paste(lay, (0, 0), m.filter(ImageFilter.GaussianBlur(1)))
def furband(c, x0, x1, ya, yb, za=0, zb=0, step=1.7, **kw):
    """Fur across the island between ya and yb; za, zb: depth of the teeth on each edge (0: straight)."""
    s = 1 if yb > ya else -1; a = [(x0, ya), (x1, ya)] if not za else [(x, 2*ya - y) if (y - ya)*s > 0 else (x, y) for x, y in zz((x0, ya), (x1, ya), za, step, 3)]
    b = [(x1, yb), (x0, yb)] if not zb else [(x, 2*yb - y) if (y - yb)*s < 0 else (x, y) for x, y in zz((x1, yb), (x0, yb), zb, step, 4)]
    fur(c, a + b, d=s, **kw)
def folds(c, y0, y1, xs, w, dark, lite, al=.8):
    for i, x in enumerate(xs):
        q = [(x, y0), (x + w*(.5 if i % 2 else -.5), (y0 + y1)/2), (x - w*.2, y1)]; c.line(q, w, dark, w*.3, al, True, 2); c.line([(a + w*.85, b) for a, b in q], w*.6, lite, w*.28, al*.85, True, 2)
def irivet(c, x, y, r): c.ell(x, y, r*1.35, r*1.35, INK); c.ell(x, y, r, r, IL); c.ell(x - r*.25, y + c.up()*r*.3, r*.45, r*.45, ILL)
def bar(c, P, w, col, lite, curve=False): c.line(P, w*1.4, INK, 0, .95, curve); c.line(P, w, col, 0, 1, curve); s = c.up(); c.line([(p[0] - .1*w, p[1] + s*.18*w) for p in P], w*.36, lite, 0, .95, curve)
def buckle(c, x, y, w, h, t=.5, col=IL, lite=ILL): bar(c, [(x - w/2, y - h/2), (x + w/2, y - h/2), (x + w/2, y + h/2), (x - w/2, y + h/2), (x - w/2, y - h/2)], t, col, lite); bar(c, [(x, y), (x + w/2, y)], t*.7, col, lite)
def bone(c, x0, y0, x1, y1, seed=1):
    """Bone plate with worn dark edge and cracks; y1 is the lower end."""
    r = random.Random(seed); w, h = x1 - x0, y1 - y0; a = min(abs(w), abs(h)); c.rect(x0, y0, x1, y1, BO); c.rect(x0, y0, x1, y0 + h*.3, BOL, a*.1, .8); c.rect(x0, y1 - h*.25, x1, y1, BOD, a*.12, .75); c.rect(x1 - w*.12, y0, x1, y1, BOD, a*.08, .5)
    for i in range(5):
        x, y = x0 + w*r.uniform(.1, .9), r.choice((y0, y1)); g = 1 if y == y0 else -1; Q = [(x, y), (x + a*.05, y + g*h*.13), (x - a*.04, y + g*h*r.uniform(.2, .32))]; c.line(Q, a*.025, BOE, 0, .9, False, 1)
    c.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], a*.10, BOE); c.line([(x0 + w*.07, y0 + h*.07), (x1 - w*.07, y0 + h*.07)], a*.035, BOL)
def glowline(c, P, w):
    c.line(P, w*2.6, IC1, w*.6, .55); c.line(P, w*1.25, IC2); c.line(P, w*.6, IC4)
    for a, b in zip(P, P[1:]): a, b = np.array(a, float), np.array(b, float); e = (b - a)/np.linalg.norm(b - a); n = np.array([-e[1], e[0]])*w*.75; a, b = a - e*w*.5, b + e*w*.5; c.glow([tuple(a + n), tuple(b + n), tuple(b - n), tuple(a - n)])

def main():
    start(ISL, LE); headpaint.main()
    # ---- cap
    c = C("helm", (0, 0, 40, 20), IR); c.rect(-1, -1, 41, 5, IL, 2, .8); c.rect(-1, 15, 41, 21, IDD, 2, .9); c.rect(-1, 10, 41, 16, ID, 2, .7)
    for x in (9, 31): c.ell(x, 6.5, 5, 3, ILL, 1.6, .75)
    c.leather(0, 2, 40, 16, ID, IL, 4, 26, .3)
    for a, b in ((13, 9), (27, 12), (22, 6), (36, 8)): c.line([(a, b), (a + 2, b + 2.2)], .22, ILL, 0, .7)
    c.put()
    c = C("crest", (0, 0, 34, 7), ID); c.rect(-1, 2, 35, 5, IL); c.rect(-1, 2.3, 35, 3.2, ILL, .1, .8); [c.rect(-1, y - .2, 35, y + .2, INK) for y in (1.9, 5.1)]; [irivet(c, x, 3.6, .85) for x in range(2, 34, 5)]; c.put()
    c = C("band", (0, 0, 40, 11), CREAM[2]); fur(c, d=1, w=1.9, l=3.6, seed=2, tone=lambda x, y: ip([(0, .55), (.15, .8), (.5, .75), (.8, .4), (1, .1)], y)); c.put()
    c = C("goggle", (-15, 0, 15, 9.5), BO); bone(c, -15, 0, 15, 9.5, 5)
    for s in (-1, 1):
        c.rect(s*13.2, -1, s*16, 11, DL); c.line([(s*13.2, -1), (s*13.2, 11)], .4, INK); irivet(c, s*14, 4.6, .5); x = s*6.6; c.ell(x, 4.7, 4.8, 1.9, BOD, .3, .9); c.ell(x, 4.7, 4.3, 1.4, INK); c.ell(x, 4.7, 3.9, 1.05, IC1); c.ell(x, 4.7, 3.6, .8, IC2, .1); c.ell(x, 4.6, 3.0, .45, IC4, .12)
        c.glow([(x + 3.9*math.cos(t/10*math.pi), 4.7 + 1.05*math.sin(t/10*math.pi)) for t in range(20)])
    c.put()
    c = C("drape", (-21, 0, 21, 27), RE); c.rect(-22, -1, 22, 7, RDD, 2, .85); folds(c, 5, 26, range(-15, 16, 6), 1.5, RD, RL); c.leather(-18, 5, 18, 24, RD, RL, 8, 20, .3)
    c.stitch([(-16.3, 2), (-16.3, 21.2), (16.3, 21.2), (16.3, 2)], RL, .25, 1.2)
    fur(c, zz((-22, 23), (22, 23), -1.3, 1.7) + [(22, 28), (-22, 28)], seed=6, tone=lambda x, y: .75 - .5*(y > .95)); [fur(c, ([(-22, 28), (-22, -1)] + zz((-18.4, -1), (-18.4, 28), -1.2, 1.7)) if s < 0 else ([(22, 28), (22, -1)] + zz((18.4, -1), (18.4, 28), 1.2, 1.7)), seed=7, w=1.3, l=3, tone=lambda x, y: .6) for s in (-1, 1)]; c.put()
    c = C("tusk", (0, 0, 14, 24), BO); c.rect(-1, 4, 15, 12, BOD, 2.5, .6); c.rect(-1, 16, 15, 25, BOL, 2.5, .95); c.rect(8.5, 4, 12.5, 25, BOD, 1.0, .75); c.rect(1.5, 4, 4.5, 25, BOL, .9, .9)
    for x, a, b in ((2, 6, 13), (6, 5, 11), (10, 8, 17), (13, 5, 12)): c.line([(x, a), (x + .3, (a + b)/2), (x, b)], .22, BOE, 0, .7, True, 2)
    c.rect(-1, -1, 15, 4.3, ID); c.rect(-1, .8, 15, 2.0, IL, .3); c.rect(-1, 3.9, 15, 4.6, INK); c.put()

    # ---- coat front, back
    c = C("tfront", (-26, ZT_, 26, ZB_), LE); folds(c, 104, 130, (-17, -10, -1, 9, 17), 1.7, LD, LL, .65); c.leather(-24, 130, 24, 102, LD, LL, 5, 30, .3)
    for s in (-1, 1): c.rect(s*27, 146, s*20.5, 90, RD, 1.6, .85)
    c.rect(-27, 146, 27, 127, LDD, 2.5, .6); c.rect(-27, 108, 27, 102, LD, 1.2, .8)
    c.line([(-7.4, 132), (-7.0, 100)], .9, LDD, .1); c.line([(-6.5, 132), (-6.1, 100)], .4, LL, .05, .9); c.stitch([(-5.6, 132), (-5.2, 101)], LL, .18, 1)
    for z in (107, 113, 119):
        for x in (-4.0, 6.4): c.line([(x, z), (x + 2.6, z)], .4, LDD); c.ell(x, z, 1.15, 1.15, INK); c.ell(x, z, .95, .95, BO); c.ell(x - .2, z + .25, .5, .45, BOL); c.ell(x, z, .2, .2, BOE)
    for s in (1,): c.line([(s*10.5, 136), (s*11.5, 124), (s*18, 110)], 3.6, INK, 0, 1, True); c.line([(s*10.5, 136), (s*11.5, 124), (s*18, 110)], 3.0, DL, 0, 1, True); c.line([(s*9.7, 136), (s*10.7, 124), (s*17.2, 110.4)], .6, DLL, 0, 1, True); buckle(c, 11.4, 122, 4.0, 3.2, .55)
    c.line([(-15.5, 124), (-22, 110)], 3.4, INK); c.line([(-15.5, 124), (-22, 110)], 2.8, DL); c.line([(-14.9, 124), (-21.4, 110)], .55, DLL)
    furband(c, -27, 27, 103.4, 99.0, 1.1, 1.0, seed=11, tone=lambda x, y: .8); c.rect(-27, 98.4, 27, 90, LDD, .5, .8)
    c.rect(-27, 146, 27, 142.4, SKIN); c.put()
    c = C("tback", (0, ZT_, 26, ZB_), LE); folds(c, 104, 134, (4, 11, 18), 1.7, LD, LL, .7); c.rect(20.5, 146, 27, 90, RD, 1.6, .85); c.rect(-1, 146, 27, 130, LDD, 2, .6); c.rect(-1, 108, 27, 102, LD, 1.2, .8); c.line([(.2, 135), (.2, 100)], .6, LDD)
    for w, col in ((3.6, INK), (3.0, DL)): c.line([(12, 134), (14, 122), (19, 113), (27, 109.5)], w, col, 0, 1, True)
    furband(c, -1, 27, 103.4, 99.0, 1.1, 1.0, seed=12, tone=lambda x, y: .8); c.rect(-1, 98.4, 27, 90, LDD, .5, .8); c.rect(-1, 146, 27, 142.4, SKIN); c.put()
    c = C("sleeve", (-19, -9, 19, 28), RE); c.rect(-20, -10, 20, 3, RDD, 2, .8); folds(c, 8, 23, (-15, -8, -1, 6, 13), 1.6, RD, RL); c.rect(-20, -10, -14, 24, RDD, 2, .6); c.rect(14, -10, 20, 24, RDD, 2, .6)
    c.rect(-20, 14.2, 20, 17.4, INK); c.rect(-20, 14.5, 20, 17.1, LE); c.rect(-20, 14.8, 20, 15.6, LL, .15); furband(c, -20, 20, 23.4, 29, 1.0, 0, seed=13, w=1.6, l=3.2, tone=lambda x, y: .8 - .6*(y > .96)); c.put()
    c = C("fcollar", (0, 0, 84, 22), CREAM[3]); fur(c, d=1, w=2.6, l=5.6, seed=14, tone=lambda x, y: ip([(0, .02), (.12, .2), (.25, .55), (.42, .95), (.7, .85), (.85, .5), (.93, .1), (1, 0)], y)); c.put()
    # harpoon rope: strands run across, twisted
    c = C("rope", (0, 0, 46, 7), RO); c.rect(-1, -1, 47, 1, ROD, .3); c.rect(-1, 6, 47, 8, ROD, .3)
    for y in (1.0, 2.9, 4.8):
        c.rect(-1, y - .12, 47, y + .12, INK)
        for x in np.arange(-1, 47, 1.1): c.line([(x, y + .2), (x + .9, y + 1.75)], .3, ROD); c.line([(x + .5, y + .35), (x + 1.2, y + 1.5)], .34, ROL, .03, .9)
    c.rect(-1, 6.6, 47, 6.9, INK); c.rect(29, -1, 32.4, 8, INK); c.rect(29.3, -1, 32.1, 8, DL); c.rect(29.6, -1, 30.4, 8, DLL)
    c.rect(35.8, -1, 38.2, 8, INK); c.rect(36.1, -1, 37.9, 8, IR); c.rect(36.4, -1, 36.8, 8, IL); c.put()
    c = C("shoulder", (-11, 0, 11, 15), LE); c.leather(-11, 0, 11, 15, LD, LL, 21, 24, .4); c.rect(-12, 3, 12, 5.5, LL, .8, .7); c.rect(-12, 8.4, 12, 11, LD, .8, .8)
    c.line([(-9.4, 3.6), (9.4, 3.6), (9.4, 10.2), (-9.4, 10.2), (-9.4, 3.6)], .3, LDD); [irivet(c, x, y, .55) for x in (-8, 8) for y in (4.9, 9)]; c.line([(-3, 5.5), (3, 8.6)], .3, LDD, 0, .8); c.line([(3, 5.5), (-3, 8.6)], .3, LDD, 0, .8)
    furband(c, -12, 12, -1, 2.6, 0, 1.0, seed=15, tone=lambda x, y: .7); furband(c, -12, 12, 11, 16, 1.0, 0, seed=16, tone=lambda x, y: .95 - .35*y); c.put()

    # ---- back pack: wooden box, rolled fur, lamp
    c = C("crate", (0, 0, 19, 22.5), WO)
    for i in range(5):
        y = i*4.5; c.rect(-1, y, 20, y + 1.4, WL, .4, .7); c.rect(-1, y + 3.3, 20, y + 4.5, WD, .4, .7); c.rect(-1, y + 4.35, 20, y + 4.65, INK); r = random.Random(i)
        for _ in range(4): x = r.uniform(0, 12); yy = y + r.uniform(.8, 3.8); c.line([(x, yy), (x + 3, yy + .15), (x + r.uniform(5, 9), yy)], .18, WD, 0, .9, True, 2)
    for x in (.9, 18.1): c.rect(x - 1.1, -1, x + 1.1, 24, INK); c.rect(x - .85, -1, x + .85, 24, WO); c.rect(x - .7, -1, x - .1, 24, WL, .1); [irivet(c, x, y, .35) for y in (1.5, 21)]
    for x in (5.6, 13.6): c.rect(x - 1.15, -1, x + 1.15, 24, INK); c.rect(x - .9, -1, x + .9, 24, DL); c.rect(x - .75, -1, x - .25, 24, DLL)
    buckle(c, 5.6, 7, 3, 2.6, .5); bar(c, [(0, 17.5), (6, 16), (13, 12.5), (19, 8.5)], .85, RO, ROL, True)
    c.ell(14.5, 14.5, 4.2, 6, IC3, 1.8, .4); c.put()          # light of the lamp on the wood
    c = C("plank", (0, 0, 12, 22.5), WO); [(c.rect(-1, y, 13, y + 1.4, WL, .4, .6), c.rect(-1, y + 3.4, 13, y + 4.5, WD, .4, .7), c.rect(-1, y + 4.35, 13, y + 4.65, INK)) for y in np.arange(0, 22, 4.5)]; [(c.rect(x - .9, -1, x + .9, 24, WD), c.line([(x + (1 if x < 6 else -1), -1), (x + (1 if x < 6 else -1), 24)], .25, INK)) for x in (.5, 11.5)]; c.put()
    c = C("roll", (0, 0, 32, 28.4), CREAM[3]); fur(c, axis="x", d=1, w=3.4, l=6.5, seed=22, pal=[mix(x, hx("#b08c5c"), .3) for x in CREAM], tone=lambda x, y: ip([(0, .9), (.2, .8), (.5, .35), (.8, .75), (1, .9)], x))
    for y in (7.6, 20.8): c.rect(-1, y - 1.9, 33, y + 1.9, CREAM[0], .5, .6); c.rect(-1, y - 1.2, 33, y + 1.2, INK); c.rect(-1, y - .95, 33, y + .95, LE); c.rect(-1, y - .75, 33, y - .2, LL)
    c.put()
    c = C("rollend", (-5, -5, 5, 5), CREAM[2]); c.ell(0, 0, 5.2, 5.2, CREAM[3]); c.ell(0, 0, 4.4, 4.4, CREAM[2], .3); S_ = [(t*.33*math.cos(t), t*.33*math.sin(t)) for t in np.linspace(.6, 14.2, 90)]; c.line(S_, .5, CREAM[0]); c.line([(x*1.06 - .15, y*1.06 - .25) for x, y in S_], .28, CREAM[4]); c.put()
    c = C("lamp", (0, 0, 19, 12.4), ID); c.rect(-1, -1, 20, 4, IR); c.rect(-1, .8, 20, 1.6, IL, .15); c.rect(-1, 2.3, 20, 2.9, ILL, .1); c.rect(-1, 3.8, 20, 4.2, INK)
    c.rect(-1, 4.1, 20, 10.3, IC1); c.rect(-1, 4.7, 20, 9.9, IC2, .4); c.rect(-1, 5.8, 20, 9.4, IC3, .5); [c.ell(x, 7.6, 1.1, 1.9, IC4, .3) for x in (2.4, 7.1, 11.9, 16.6)]; c.glow([(-1, 4.1), (20, 4.1), (20, 10.3), (-1, 10.3)])
    for x in (0, 4.75, 9.5, 14.25, 19): c.rect(x - .32, 4, x + .32, 10.4, IDD)
    c.rect(-1, 10.2, 20, 13, ID); c.rect(-1, 10.2, 20, 10.5, INK); c.rect(-1, 10.8, 20, 11.4, IL, .1); c.put()

    # ---- trousers
    c = C("pelvis", (0, 100, 26, 79), TD); c.put()
    c = C("leg", (-24, 92, 24, 42), TR); c.leather(-24, 90, 24, 43, TD, TL, 7, 26, .4); c.rect(-25, 93, -13, 41, TD, 3, .7); c.rect(14, 93, 25, 41, TD, 3, .7); c.rect(-25, 93, 25, 70, TD, 2.4, .85)
    K = [(-6.5, 63), (-5.5, 64.5), (6, 64.5), (7, 63), (6.5, 50), (-6, 50), (-6.5, 63)]; c.fill(K, TL, .3, .75); c.line(K, .3, TD); c.stitch([(x*.88, 57.2 + (z - 57.2)*.9) for x, z in K], LDD, .28, 1.1); c.line([(-5, 56), (0, 54), (5, 56.3)], .9, TR, .3, .9, True, 2)
    for q in ([(-14, 60), (-10, 57), (-7, 58)], [(16, 58), (11, 55), (8, 56.5)], [(-20, 56), (-16, 53), (-12, 54)], [(21, 62), (17, 59), (13, 60)]): c.line(q, .8, TD, .2, .85, True, 2); c.line([(x, z - .9) for x, z in q], .5, TL, .2, .8, True, 2)
    c.put()
    c = C("belt", (0, 0, 46, 5.2), DL); c.rect(-1, .5, 47, 1.7, DLL, .4, .9); c.rect(-1, 3.6, 47, 6, DD_, .5, .9); [c.line([(-1, y), (47, y)], .5, INK) for y in (.3, 4.9)]; c.stitch([(0, 1), (46, 1)], LL, .18, 1.2); c.stitch([(0, 4.2), (46, 4.2)], LL, .18, 1.2); [irivet(c, x, 2.6, .5) for x in (8, 11, 14, 24, 38)]; c.put()
    c = C("buckle", (-4.1, 3.5, 4.1, -3.5), DL); Q = lambda a, b, k=.9: [(-a + k, b), (a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k)]
    c.fill(Q(4.1, 3.5), INK); c.fill(Q(3.8, 3.2), BO); c.fill([(-3, 3.1), (3, 3.1), (2.4, 2.4), (-2.4, 2.4)], BOL); c.fill([(-3, -3.1), (3, -3.1), (2.4, -2.4), (-2.4, -2.4)], BOD); c.fill(Q(2.6, 2.0, .6), INK); c.fill(Q(2.4, 1.8, .6), DL); bar(c, [(-2.6, 0), (3.0, 0)], .85, BO, BOL); c.put()
    c = C("pouch", (-3.5, 4.2, 3.5, -4.2), RE); c.leather(-3.5, 4, 3.5, -4, RD, RL, 4, 22, .4); c.rect(-4, -2.4, 4, -5, RDD, .7, .8); F = [(-3.4, 4.4), (3.4, 4.4), (3.3, .8), (0, -1.0), (-3.3, .8)]
    c.fill([(x, z - .4) for x, z in F], RDD, .3, .9); c.fill(F, RL); c.fill([(-3.2, 4), (3.2, 4), (3, 2.2), (-3, 2.2)], LL, .5, .8); c.line(F[1:] + F[:1], .25, RDD); irivet(c, 0, .1, .5); c.put()
    # ---- skirt: 0 at the split, 1 at the hip; grey scaled seal-skin above, brown leather below, fur at every edge
    def skirt(isl, hook):
        c = C(isl, (0, 0, 20, 26), LE); c.leather(0, 12, 20, 24, LD, LL, 31, 24, .4); c.rect(-1, 15, 21, 18, LD, 1, .9); c.stitch([(2.6, 14), (2.6, 21.2), (21, 21.2)], LL, .22, 1)
        P = [(4.6, -1), (4.6, 12.5), (6.4, 15.4), (21, 16.2), (21, -1)]; c.fill([(x - .3, y + .8) for x, y in P], LDD, .5, .9); c.fill(P, SE); c.mask(P)
        for j in range(9):
            for i in range(-1, 11): x, y = 2.1*i + 1.05*(j % 2) + 1, 2.0*j - 1; c.fill([(x - 1.05, y), (x + 1.05, y), (x + 1.0, y + 1.3), (x, y + 2.5), (x - 1.0, y + 1.3)], mix(SED, SE, .55), .12, .9); c.line([(x - 1.05, y + .1), (x - 1.0, y + 1.3), (x, y + 2.5), (x + 1.0, y + 1.3), (x + 1.05, y + .1)], .24, SED); c.line([(x - .6, y + 1.2), (x, y + 1.9)], .28, SEL, .05, .9)
        c.clip = None; O = [(4.6, 3), (4.6, 12.5), (6.4, 15.4), (21, 16.2)]; c.line(O, 2.1, INK, .2, .7); c.line(O, 1.7, CREAM[2]); c.line([(x + .2, y - .3) for x, y in O], .7, CREAM[4], .1)
        for q in zz((4.6, 3), (4.6, 12.5), 1.2, 1.1)[1::2] + zz((6.4, 15.4), (21, 16.2), 1.2, 1.1)[1::2]: c.line([(4.8, q[1] - .5) if q[1] < 12.5 and q[0] < 5 else (q[0], 15.8), q if q[0] < 5 else (q[0], q[1] + .1)], .7, CREAM[3], 0, 1, True, 1)
        c.line([(-1, 6.2), (8, 7.0), (21, 5.8)], 2.6, INK, 0, 1, True); c.line([(-1, 6.2), (8, 7.0), (21, 5.8)], 2.1, LE, 0, 1, True); c.line([(-1, 5.7), (8, 6.5), (21, 5.3)], .5, LL, 0, 1, True)
        furband(c, -1, 21, -1, 3.2, 0, 1.2, seed=33, tone=lambda x, y: .65); furband(c, -1, 21, 22.6, 27, 1.1, 0, seed=34, tone=lambda x, y: .85 if y < .97 else .1)
        fur(c, [(-1, 27), (-1, -1)] + zz((1.2, -1), (1.2, 27), -.8, 1.4), seed=35, w=1.2, l=2.8, tone=lambda x, y: .7)
        if hook:         # bone pliers and knife, painted
            for w, col, o in ((1.5, INK, 0), (1.0, BO, 0), (.35, BOL, -.2)): c.line([(9.0 + o, 1.6), (7.7 + o, 4.0), (9.4 + o, 7.2)], w, col, 0, 1, True); c.line([(11.8 + o, 1.6), (13.1 + o, 4.0), (11.4 + o, 7.2)], w, col, 0, 1, True)
            K = [(9.2, 7), (11.6, 7), (11.5, 14), (10.4, 18), (9.3, 14)]; c.line(K + K[:1], .7, INK); c.fill(K, BO); c.fill([(9.5, 7), (10.2, 7), (10.3, 16), (9.6, 13.8)], BOL); c.ell(10.4, 7.4, 1.4, 1.4, INK); c.ell(10.4, 7.4, 1.1, 1.1, BO); c.ell(10.4, 7.4, .4, .4, BOE)
        c.put()
    skirt("skirt", False); skirt("skirtf", True)
    c = C("tongue", (-8, 0, 8, 22.5), SE); c.rect(-9, -1, 9, 5, SED, 1.4, .8); c.leather(-8, 3, 8, 21, SEL, SE, 41, 20, .5); r = random.Random(4)
    for i in range(20): x, y = r.uniform(-6.5, 6.5), r.uniform(4, 20); c.ell(x, y, r.uniform(.4, 1.0), r.uniform(.6, 1.4), SED, .15, .85)
    N = [(6*math.sin(t), 5 + 6.5*math.cos(t)) for t in np.linspace(-1.45, 1.45, 17)]; c.line(N, .25, LDD); [(c.ell(x, y + .3, .42, .75, INK), c.ell(x, y + .3, .28, .6, BO)) for x, y in N]
    fur(c, [(-9, 24), (-9, -1)] + zz((-6.6, -1), (-6.6, 24), -1.0, 1.5), seed=42, w=1.2, l=2.8, tone=lambda x, y: .7); fur(c, [(9, 24), (9, -1)] + zz((6.6, -1), (6.6, 24), 1.0, 1.5), seed=43, w=1.2, l=2.8, tone=lambda x, y: .7)
    furband(c, -9, 9, 20.4, 24, 1.1, 0, seed=44, tone=lambda x, y: .85); furband(c, -9, 9, -1, 1.6, 0, 1, seed=45, tone=lambda x, y: .6); c.put()
    c = C("bag", (0, 0, 24, 14), hx("#a18e74")); r = random.Random(8); c.rect(-1, 5, 25, 8, hx("#c9b798"), 1, .9); c.rect(-1, 10.5, 25, 15, hx("#6e5d49"), 1.2, .85)
    for i in range(34): c.ell(r.uniform(0, 24), r.uniform(4, 13), r.uniform(.3, .9), r.uniform(.3, .7), r.choice([hx("#77634c"), hx("#d8c9ad")]), .1, .7)
    c.rect(-1, -1, 25, 1.6, hx("#c0ad8d")); [c.line([(x, 0), (x + .3, 4)], .4, hx("#5f4e3b"), .05, .9) for x in np.arange(0, 24, 2)]; c.rect(-1, 1.5, 25, 3.1, INK); c.rect(-1, 1.75, 25, 2.8, LE); c.rect(-1, 1.9, 25, 2.2, LL); c.put()

    # ---- gloves
    c = C("fore", (-14, 24.8, 14, 41.4), DL); c.leather(-14, 30, 14, 41, DD_, DLL, 6, 20, .35)
    for s in (33.4, 35.3, 37.2, 39.1): c.rect(-15, s, 15, s + .3, INK); c.rect(-15, s + .4, 15, s + .9, DLL, .08, .9)
    c.rect(-15, 40.4, 15, 42, DD_); furband(c, -15, 15, 24, 31.0, 0, 1.0, seed=51, w=1.5, l=3, tone=lambda x, y: .95 - .8*max(0, y - .2)); c.put()
    c = C("bracer", (-6.5, 0, 6.5, 11), BO); bone(c, -6.5, 0, 6.5, 11, 9); [irivet(c, x, y, .5) for x in (-5, 5) for y in (1.6, 9.4)]
    glowline(c, [(0, 1.8), (2.1, 4.2), (0, 6.6), (-2.1, 4.2), (0, 1.8)], .5); glowline(c, [(0, 6.6), (-1.0, 9.4)], .5); c.put()
    c = C("fist", (0, -4.8, 360, 4.8), DL); c.k = abs(c.ky); c.rect(290, -6, 361, 6, DD_, .5, .85); c.rect(168, -6, 296, 6, SKIN); c.rect(230, -6, 296, 6, SKS, .5, .75)
    for y in (-3.4, -1.05, 1.25, 3.5): c.ell(196, y, 24, .55, SKL, .25, .9); c.ell(143, y, 17, .6, DLL, .3, .9); c.rect(166, y - 1.1, 171, y + 1.1, INK); c.rect(160, y - 1.05, 166, y + 1.05, DLL)
    [c.rect(112, y - .13, 294, y + .13, DD_, .05) for y in (-2.25, .15, 2.35)]
    c.rect(12, -4.4, 106, 4.4, INK); c.rect(18, -4.0, 100, 4.0, BOE); c.rect(22, -3.7, 96, 3.7, BO); c.rect(24, .8, 94, 3.4, BOL, .4, .9); c.rect(22, -3.7, 96, -2.4, BOD, .3, .8); [c.ell(x, y, 5, .34, INK) or c.ell(x, y, 3.8, .26, IL) for x in (32, 86) for y in (-2.8, 2.8)]; c.line([(50, 3.6), (56, 1.6), (48, .2)], .14, BOE); c.put()
    c = C("palm", (0, 0, 24, 9), DL); c.rect(-1, -1, 25, 1.4, DD_, .5, .9); c.ell(18, 5, 5, 3, DLL, 1.1, .8); c.put()
    c = C("finger", (0, 0, 8, 10), DL); c.ell(4, 3, 3, 1.6, DLL, .6, .8); c.rect(-1, 5.2, 9, 11, SKIN); c.rect(-1, 6.5, 9, 8, SKL, .6, .7); c.rect(-1, 4.7, 9, 5.3, INK); c.put()

    # ---- boots
    c = C("boot", (-17, 48, 17, 6.5), GREY[2]); fur(c, d=-1, w=2.0, l=4.4, seed=61, pal=GREY, tone=lambda x, y: .8 - .45*abs(2*x - 1)**2 - .5*(y > .95))
    for z0, z1 in ((36, 29), (27, 20), (19, 13)):
        for a, b in ((z0, z1), (z1, z0)):
            P = [(-17, (a + b)/2), (-8.5, b), (0, (a + b)/2), (8.5, a), (17, (a + b)/2)]; c.line([(x, z - .5) for x, z in P], 2.3, GREY[0], .3, .7); bar(c, P, 1.35, LE, LL)
    c.put()
    c = C("cuff", (-17, 0, 17, 13), CREAM[3]); fur(c, d=1, w=2.3, l=4.8, seed=62, tone=lambda x, y: ip([(0, .3), (.12, .65), (.3, .92), (.65, .7), (.9, .4), (.97, .1), (1, 0)], y)); c.put()
    G1, G2, G3 = hx("#6d5c4d"), hx("#46392f"), hx("#93816e"); c = C("foot", (0, 0, 27.6, 10), G1); c.leather(0, 0, 27, 7.5, G2, G3, 12, 22, .4); c.rect(-1, -1, 28, 2.0, G3, 1, .7); c.rect(-1, 5.4, 28, 8.2, G2, .8, .85); c.ell(22.5, 2.2, 3, 1.5, hx("#b5a48f"), .8, .85)
    c.line([(18.4, -1), (17.6, 7.8)], .4, INK); c.stitch([(17.9, 0), (17.1, 7.6)], G3, .22, .8); c.rect(10.2, -1, 12.4, 8, INK); c.rect(10.5, -1, 12.1, 8, LE); c.rect(10.7, -1, 11.2, 8, LL)
    c.rect(-1, 7.7, 28, 11, INK); c.rect(-1, 8.2, 28, 9.3, hx("#4a3222")); c.rect(-1, 8.3, 28, 8.6, hx("#7a5638")); c.put()
    C("dark", (0, 0, 1, 1), INK).put(); finish(os.path.join(HERE, "rifle_g4"))
ZT_, ZB_ = B.ZT, B.ZB
if __name__ == "__main__": main()
