"""Paints rifle_head.png and rifle_head_glow.png. Everything is drawn; colours follow game/inspiring images/rifle/rifle leather base.webp."""
import os
from canvas import *
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); SK_ = dict(l.split()[:2] for l in open(os.path.join(HERE, "skin.txt")) if l.strip()); SKIN, SKS, SKL = (hx(SK_[k]) for k in ("base", "shadow", "light")); SKD = hx("#7d4630")
H = dict(line=hx("#2a140b"), deep=hx("#3a1d10"), shade=hx("#4a2817"), base=hx("#613820"), light=hx("#80502e"), shine=hx("#a87246")); HC = [H["light"]]*4 + [H["shade"]]*5 + [H["deep"], hx("#926039")]
CAPC, CAPD, CAPL = hx("#6b4029"), hx("#432516"), hx("#94623f")
def eye(c, s):
    M = lambda P: [(s*(5.05 + x), 158.75 + z) for x, z in P]; w = cat(M([(-2.45, -.55), (-1.7, .75), (-.3, 1.5), (1.2, 1.3), (2.5, .15), (1.7, -.85), (.2, -1.35), (-1.4, -1.15), (-2.45, -.55)]), 60)
    c.fill(cat(M([(-3.1, -.3), (-1.8, 1.9), (.4, 2.6), (2.6, 1.7), (3.4, 0), (2, -1.7), (0, -2.2), (-2, -1.8), (-3.1, -.3)]), 60), SKS, .5, .75)
    c.fill(w, hx("#f4efe8")); c.mask(w); ix = s*(5.05 - .12)
    c.fill(M([(-3, 2), (3, 2), (3, .5), (0, .85), (-3, .2)]), hx("#a08c86"), .2, .75); c.ell(ix, 158.75, 1.32, 1.34, hx("#2d160c")); c.ell(ix, 158.72, 1.16, 1.18, hx("#7a4520")); c.ell(ix, 158.2, .9, .58, hx("#d2914a"), .18, .95); c.ell(ix, 158.75, .6, .62, hx("#160b08")); c.ell(ix, 159.7, 1.4, .45, hx("#3a1e10"), .2, .8); c.ell(ix - .45, 159.2, .3, .28, (255, 255, 255)); c.ell(ix + .5, 158.2, .15, .13, hx("#fff0d8")); c.clip = None
    c.line(M([(-2.55, -.65), (-1.75, .82), (-.3, 1.58), (1.25, 1.38), (2.85, -.05)]), .42, H["line"], 0, 1, True, 2); c.line(M([(-1.5, .95), (-.3, 1.55), (1.25, 1.36), (2.5, .3)]), .3, H["line"], 0, 1, True)
    c.line(M([(-2.4, -.62), (-1.4, -1.22), (.2, -1.42), (1.7, -.92), (2.5, 0)]), .17, SKD, .02, .95, True); c.line(M([(-2.1, 1.35), (-.4, 2.25), (1.4, 2.05), (2.9, .9)]), .18, SKD, .05, .75, True, 2); c.line(M([(-1.9, -1.75), (0, -2.15), (1.9, -1.6)]), .16, SKD, .08, .5, True, 2)
    for a, b in (((3.3, .3), (4.4, .75)), ((3.4, -.35), (4.5, -.45))): c.line(M([a, ((a[0] + b[0])/2, (a[1] + b[1])/2 + .05), b]), .15, SKD, .04, .6, True, 1)
def main():
    start(ISL, H["base"]); L = SMAX
    c = C("face", (-L, Z0, L, Z1), SKIN); A = np.linspace(-90, 90, 73); edge = [(arc(a), btop(a)) for a in A]
    c.ell(0, 163.6, 5, 1.0, SKL, .7, .6); c.rect(-L-1, 168, L+1, 165.2, SKS, .5, .95); c.rect(-L-1, 168, L+1, 165.9, SKD, .3, .8)
    for s in (-1, 1):
        c.fill([(s*(L+1), 168), (s*13.5, 168), (s*12.4, 158), (s*13, 149), (s*(L+1), 149)], SKS, 1.4, .8); c.ell(s*8.2, 155.3, 3.5, 2.5, SKS, .7, .8); c.ell(s*8.2, 155.7, 3.0, 2.2, hx("#dc8562"), .7, .95); c.ell(s*7.9, 156.6, 1.7, .9, hx("#f0b48e"), .5, .95); c.ell(s*7.5, 157.0, .6, .3, hx("#ffe6cc"), .2, .85); c.line([(s*3.6, 157.6), (s*4.4, 155.6), (s*4.2, 153)], 1.0, SKS, .4, .9, True)
        c.fill([(s*1.5, 162), (s*3, 162.4), (s*9.5, 162.2), (s*10, 160.6), (s*5, 161), (s*1.5, 159.8)], SKS, .45, .7); eye(c, s)
        pass
    c.fill([(x, z + .7) for x, z in edge] + [(L, 148), (-L, 148)], SKS, .4, .9); c.fill([(x, z + .15) for x, z in edge] + [(L, 148), (-L, 148)], H["shade"])
    for s in (-1, 1):
        P = [(s*(L+1), 168), (s*13.6, 168), (s*13.2, 163.6), (s*13.9, 161), (s*13.6, 159.4), (s*(L+1), 158)]; c.fill(P, H["shade"], .06); c.mask(P); c.hair(0, 0, 0, 0, HC, lambda x, t, s=s: (s*(13 + 7*x - .8*t), 167 - 9*t), 34, .5, 5); c.clip = None
    c.put()
    c = C("hair", (0, 167, 17, 146), H["base"]); c.rect(-1, 168, 18, 164.6, H["deep"], .7, .9); c.rect(-1, 151, 18, 145, H["shade"], 1.2, .9); c.hair(0, 0, 0, 0, HC, lambda x, t: (-1 + 19*x - 3*t*(x - .3), 166 - 17*t), 90, .55, 2); c.fill([(-1, 148.4), (5, 148.0), (10, 148.6), (18, 149.6), (18, 145), (-1, 145)], SKS, .15); c.put()
    c = C("ear", (-1, 1, 1, -1), SKIN); c.ell(-.1, 0, .62, .66, SKS, .1, .9); c.line([(-.2, .82), (.55, .6), (.72, 0), (.3, -.62)], .2, SKL, .05, .9, True, 2); c.ell(-.2, -.05, .33, .36, SKD, .08, .8); c.line([(-.55, .2), (-.1, .42), (.25, .1), (.05, -.35)], .12, SKIN, .03, .9, True, 2); c.ell(0, -.8, .4, .18, hx("#d98a68"), .08, .7); c.put()
    c = C("nose", (-1, 162.2, 1, 152.3), SKIN); c.rect(-1.2, 163, -.72, 152, SKS, .1, .75); c.rect(.72, 163, 1.2, 152, SKS, .1, .75); c.k = abs(c.ky); c.ell(0, 160.6, .4, 1.2, SKL, .4, .6); c.ell(0, 156.2, .92, 2.9, hx("#dd8560"), .7, .9); c.ell(-.1, 157.2, .5, 1.3, hx("#f0b08a"), .5, .95); c.ell(-.16, 157.8, .2, .5, hx("#fff0dc"), .15, .95); c.rect(-1.2, 153.7, 1.2, 152, SKS, .3, .95)
    
    c.put()
    # beard: x = angle/115*20, y = height
    c = C("beard", (-20, 161, 20, 130.5), H["base"]); wx = lambda x, z: x*lerp(1, .42, sst(150, 131, z)*0)
    for s in (-1, 1): c.fill([(s*21, 162), (s*13, 162), (s*12, 146), (s*15, 130), (s*21, 130)], H["shade"], 1.6, .85)
    c.rect(-21, 136, 21, 130, H["shade"], 1.6, .8); c.ell(0, 144.6, 5, 2.4, H["light"], 1.6, .6)
    c.hair(0, 0, 0, 0, HC, lambda x, t: ((x - .5)*42 + .5*math.sin(t*5 + x*20), 158 - 27*t - 3*(1 - abs(x - .5)*2)), 260, .75, 3)
    for x in (-13, -8.4, -3.4, 3.2, 8.2, 13.2): c.line([(x*1.05, 150 if abs(x) > 4 else 146.6), (x + .4, 143), (x*.95, 137), (x*.9, 131.5)], .34, H["line"], .05, .85, True, 2)
    for a, b in zip(edge[:-1], edge[1:]): pass
    E = [(a/115*20, btop(a)) for a in range(-115, 116, 3)]; c.line([(x, z - .5) for x, z in E], .8, H["deep"], .3, .7)
    # mouth: a friendly half smile under the moustache
    c.fill(cat([(-3.9, 151.35), (0, 152.05), (3.9, 151.35), (3.2, 149.15), (0, 147.95), (-3.2, 149.15), (-3.9, 151.35)], 50), H["shade"], .3, .9); c.fill(cat([(-3.0, 150.65), (-1.5, 150.25), (0, 150.15), (1.5, 150.25), (3.0, 150.65), (1.9, 149.05), (0, 148.55), (-1.9, 149.05), (-3.0, 150.65)], 60), hx("#b9674f")); c.ell(-.2, 149.55, 1.5, .3, hx("#e09a7c"), .12, .9); c.line([(-3.5, 151.15), (-1.6, 150.40), (0, 150.25), (1.6, 150.40), (3.5, 151.15)], .3, hx("#3a120c"), 0, 1, True, 2); c.put()
    c = C("beardback", (0, 0, 20, 15), H["shade"]); c.hair(0, 0, 0, 0, [H["deep"], H["base"], H["deep"]], lambda x, t: (x*20, 16*t), 60, .6, 4); c.put()
    # moustache: x round the tube (0 = top, over the front), y along
    c = C("moust", (0, 0, 24, 14), H["base"]); c.ell(5, 6, 3.2, 5, H["light"], 1.2, .7); c.rect(10, -1, 20, 15, H["shade"], 1.5, .8); c.hair(0, 0, 0, 0, HC + [H["shine"]], lambda x, t: (-1 + 26*x + 1.2*t, -1 + 16*t), 110, .7, 6); c.rect(-1, -1, 25, .8, H["deep"], .5, .8); c.put()
    c = C("brow", (0, 0, 10, 10), H["shade"]); c.hair(0, 0, 0, 0, [H["base"], H["deep"], H["light"], H["base"]], lambda x, t: (-1 + 12*x, -1 + 12*t), 60, .5, 7); c.put()
    # braid: weave down to z 135.3, gold ring, tuft. x 0..1 round (0 = front)
    c = C("braid", (0, 149.2, 6, 129.2), H["deep"]); n = 0; z = 149.6
    while z > 135.6:
        for k in range(-1, 4): x = k*2 + (n % 2); P = [(x - .15, z), (x + 1.0, z - .75), (x + 2.15, z), (x + 1.75, z - 1.25), (x + 1.0, z - 1.95), (x + .25, z - 1.25)]; c.fill(cat(P + P[:1], 30), H["base"]); c.line([(x + .3, z - .5), (x + 1, z - 1.05), (x + 1.7, z - .5)], .3, H["light"], .03, .95, True, 2); c.line([(x + .55, z - .5), (x + 1, z - .8), (x + 1.4, z - .5)], .1, H["shine"], .02, .9, True, 2)
        z -= 1.02; n += 1
    c.rect(-1, 135.4, 7, 133.4, GOLD); c.rect(-1, 135.1, 7, 134.6, GL, .06); c.rect(-1, 133.9, 7, 133.4, GD, .08)
    for z in (135.4, 133.4): c.rect(-1, z + .1, 7, z - .1, LINE)
    c.rect(-1, 133.3, 7, 128, H["base"]); c.hair(0, 0, 0, 0, HC, lambda x, t: (x*7 - .5, 133.4 - 4.5*t), 24, .4, 9); c.rect(-1, 133.3, 7, 132.7, H["deep"], .15, .9); c.put()
    # cap: x 0 back .. 20 front (mirrored), y = way up from the hidden rim (0) to the crown
    c = C("cap", (0, CLEN, 20, 0), CAPC); c.leather(0, 4, 20, CLEN, CAPD, CAPL, 3, 34, .3); c.ell(14.5, 13.0, 4.2, 1.9, CAPL, 1.2, .8); c.ell(15, 13.8, 1.8, .55, hx("#c08a5e"), .4, .8); c.rect(-1, CL[4] + 1.6, 21, CL[4] - .6, CAPD, .6, .8)
    for x in (0, 6.67, 13.33, 20): c.line([(x, CL[4]), (x, CLEN + 1)], .24, LINE, 0, .9); c.stitch([(x + .5, CL[4]), (x + .5, CLEN)], hx("#c59a68"), .13, .75); c.stitch([(x - .5, CL[4]), (x - .5, CLEN)], hx("#c59a68"), .13, .75)
    a, b = CL[4] + .35, CL[4] + 2.35; c.rect(-1, b + .2, 21, a - .2, LINE); c.rect(-1, b, 21, a, hx("#4a2c1d")); c.rect(-1, b - .15, 21, b - .75, hx("#7d5238"), .1, .9); c.stitch([(0, a + .3), (20, a + .3)], hx("#b58a5a"), .12, .7); c.gold([(6.2, a - .1), (6.2, b + .1), (8, b + .1), (8, a - .1), (6.2, a - .1)], .3)
    c.rect(-1, CL[4] - .1, 21, -1, hx("#5a3422")); c.rect(-1, CL[4] - .2, 21, CL[3] - .6, CAPL, .25, .8); c.rect(-1, CL[2] + .2, 21, -1, CAPD, .3, .9); c.rect(-1, CL[4] + .08, 21, CL[4] - .12, LINE); c.stitch([(0, CL[3] - 1.2), (20, CL[3] - 1.2)], hx("#c59a68"), .14, .8); c.put()
    c = C("rim", (0, 0, 8, 1), GOLD); c.k = abs(c.ky); c.rect(-1, .36, 9, .66, GD, .03, .85); c.rect(-1, .7, 9, 1.2, hx("#5a3a28")); c.rect(-1, .66, 9, .7, LINE); c.rect(-1, .08, 9, .32, GL, .04, .8); c.rect(-1, .32, 9, .36, GD); c.rect(-1, -.2, 9, .05, hx("#5a3a16"), .01)
    for i in range(8): c.ell(i + .5, .5, .09, .06, GL); c.rect(i - .03, -.1, i + .03, 1.1, GD, .01, .7)
    c.put()
    c = C("glass", (-1, 1, 1, -1), hx("#2e2520")); O = [(1.15*math.cos(t/16*math.pi), 1.15*math.sin(t/16*math.pi)) for t in range(32)]; c.ell(0, 0, 1.1, 1.1, hx("#1c1613")); c.ell(.05, -.12, .82, .82, hx("#42352c"), .12); c.ell(.15, -.35, .5, .42, hx("#6e5a49"), .14, .95); c.fill([(-.75, .15), (-.3, .72), (.0, .78), (-.62, -.05)], hx("#d9c7ad"), .03, .8); c.line([(-.62, -.22), (.18, .74)], .07, hx("#d9c7ad"), .02, .6); c.put()
    c = C("neck", (0, 151, 36, 136), SKIN); c.rect(-1, 152, 37, 143, SKD, 1.5, .75); c.rect(-1, 152, 37, 141, SKS, 1.5, .7); c.rect(-1, 139.4, 37, 135, SKIN, .6); c.put()
    C("dark", (0, 0, 1, 1), H["deep"]).put(); finish(os.path.join(HERE, "rifle_head"))
if __name__ == "__main__": main()
