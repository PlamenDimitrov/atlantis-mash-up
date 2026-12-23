"""Paints warrior_g0.png and its (black) glow. Each island is drawn in its own units; canvas code from the Mage's g0."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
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
A = np.zeros((1040, 1040, 3), np.uint8) + np.array(LE, np.uint8)
def rag(x0, x1, y, amp, n, seed): r = random.Random(seed); return [(lerp(x0, x1, i/n), y + (amp if i % 2 else -amp)*r.uniform(.3, 1)) for i in range(n + 1)]
def torso_paint():
    # x: cm along the front (angle mapped to the half width), y = height
    X = lambda x, z: 45*2/math.pi*math.asin(max(-1, min(1, math.copysign((abs(x)/smooth(TOR, z))**(1/.84) if abs(x) < smooth(TOR, z) else 1, x)))); T = lambda P: [(X(*p), p[1]) for p in P]; mir = lambda P: [(-x, z) for x, z in P]
    c = C("tfront", (-45, ZT, 45, ZB), LE)
    for M in (lambda q: q, mir):
        c.fill(M([(46, 175), (46, 100), (33, 100), (36, 135), (40, 160)]), LED, 2.5, .9); c.fill(M(T([(2, 143), (12, 140.5), (24, 143), (27, 140), (13, 136), (2, 139)])), LED, 1.0, .95)          # shadow under the chest
        c.fill(M(T([(3, 156), (13, 159), (22, 156), (20, 149), (11, 146), (4, 149)])), LEL, 1.6, .85); c.fill(M(T([(8, 155), (15, 157), (18, 153), (11, 151)])), hx("#b98d6c"), 1.2, .7)
        c.fill(M(T([(3, 134), (10, 133), (11, 126), (4, 125)])), LEL, 1.2, .55); c.fill(M(T([(3, 122), (10, 122), (9, 114), (3, 113)])), LEL, 1.2, .45); c.fill(M(T([(12, 134), (17, 134), (15, 112), (11, 112)])), LED, 1.4, .6)
        c.fill(M([(12, 172), (30, 168), (34, 163), (14, 166)]), LEL, 1.5, .8)
    c.rect(-46, 113, 46, 100, LED, 2.5, .8); c.facets(7.5, .10, 3)
    for M in (lambda q: q, mir): s = T([(23.5, 104), (23, 118), (25.5, 130), (28, 141)]); c.seam(M(s)); s = T([(1, 139.5), (9, 136.5), (18, 138), (27, 142)]); c.seam(M(s)); [c.stitch((1 if M is not mir else -1)*X(x, z), z, .25, 1.4, .55) for x, z in ((6, 137.6), (10, 136.6), (14.5, 137.2), (19, 138.4))]; s = T([(20, 166), (21.5, 158), (20, 151)]); c.seam(M(s)); [c.stitch((1 if M is not mir else -1)*X(x, z), z, 1.5, .4, .55) for x, z in ((20.5, 163.4), (21.3, 160), (21.2, 156.4), (20.4, 153))]
    # open neck, folded collar
    V = [(-46, 169.6), (-26, 169.0), (-15, 167.6), (-6.5, 162.4), (0, 154.6), (6.5, 162.4), (15, 167.6), (26, 169.0), (46, 169.6)]; c.fill(V + [(46, 180), (-46, 180)], LINE); up = [(x, z + .5) for x, z in V]; c.fill(up + [(46, 180), (-46, 180)], SKIN); c.fill([(-10, 166), (0, 155.4), (10, 166), (6, 169), (0, 163), (-6, 169)], SKS, .8, .8); c.rect(-46, 176, 46, 172.4, SKS, 1.4, .55); c.fill([(-3, 172), (3, 172), (1.5, 163), (-1.5, 163)], SKL, .8, .6)
    for s in (-1, 1): c.line([(s*3, 171), (s*1.2, 164.5)], .7, SKD, .4, .7)
    c.line([(x, z - .9) for x, z in V], 1.3, LEL, .15, .9); c.line([(x, z - 1.9) for x, z in V], .3, LINE, 0, .7)
    # laced slit down the middle
    c.line([(0, 155), (0, 103)], .8, LINE); c.line([(.8, 154), (.8, 103)], .3, LEL, 0, .8)
    for z in (151.5, 147.2, 134, 129.6, 118, 113.4): c.stitch(0, z, 2.6, 1.7 if z not in (147.2, 129.6) else 0, .8); z in (147.2, 129.6) or c.stitch(0, z, 2.6, -1.7, .8)
    c.put()
    c = C("tback", (0, ZT, 45, ZB), LE); c.fill([(2, 160), (18, 164), (28, 156), (22, 142), (5, 138)], LEL, 2, .7); c.fill([(5, 138), (22, 142), (30, 150), (34, 138), (20, 132), (4, 131)], LED, 1.6, .8); c.fill([(3, 130), (12, 129), (10, 112), (3, 112)], LEL, 1.4, .5); c.rect(33, 175, 46, 100, LED, 2.5, .9); c.rect(-1, 113, 46, 100, LED, 2.5, .8); c.rect(-1, 166, 2, 110, LED, .8, .8); c.facets(7.5, .10, 5)
    c.line([(-.1, 169), (-.1, 103)], .9, LINE); c.seam([(24, 167), (22, 150), (25, 132), (22, 104)]); [c.stitch(x, z, 1.5, .4, .55) for x, z in ((23.5, 163), (22.6, 157), (22.3, 146), (23.4, 139))]; [c.stitch(9 + k*1.6, 150 - 2.6*k, 1.1, .9, .5) for k in range(3)]; c.rect(-1, 180, 46, 169.4, LINE); c.rect(-1, 180, 46, 170, SKIN); c.rect(-1, 176, 46, 172, SKS, 1.2, .6); c.line([(-1, 168.6), (46, 168.6)], 1.3, LEL, .15, .9); c.put()
def main():
    torso_paint()
    # sleeve cap: x -122..122 round the shoulder (as cm -24..24), y 0 neck .. 20 rim
    c = C("flap", (-24, 0, 24, 20), LE); c.fill([(-10, 2), (10, 2), (14, 11), (-14, 11)], LEL, 1.5, .8); [c.rect(s*25, -1, s*16, 21, LED, 2, .8) for s in (-1, 1)]; c.facets(6, .10, 8); c.rect(-25, 12.2, 25, 22, CL); c.rect(-25, 12.2, 25, 13.8, CLD, .5, .9); c.rect(-25, 17, 25, 18.4, CLL, .5, .8); c.line([(-25, 12.1), (25, 12.1)], .4, LINE); c.line([(-25, 11.6), (25, 11.6)], .3, LEL)
    for x in np.arange(-22, 23, 4.0): c.stitch(x, 12.2, .5, 1.9, .55)
    c.rect(-25, 19.4, 25, 22, CLD, .3, .8); c.put()
    # upper arm: x degrees (0 outside, 90 front), y along
    c = C("arm", (-180, -2, 180, 36), SKIN); c.k = abs(c.ky)
    c.rect(-181, -3, -118, 37, SKS, 2, .95); c.rect(150, -3, 181, 37, SKS, 2, .9); c.fill([(-40, 3), (40, 3), (52, 9), (20, 16), (-10, 16.5), (-46, 10)], SKL, 1.2, .85); c.fill([(-48, 9), (-10, 16.4), (20, 16), (56, 8.5), (66, 12), (30, 19), (-14, 20), (-62, 13)], SKS, .7, .9)      # deltoid
    c.fill([(60, 16), (105, 15), (118, 22), (100, 29), (66, 27)], SKL, 1.1, .85); c.fill([(28, 20), (52, 18), (60, 28), (76, 32), (40, 33)], SKS, 1.0, .85); c.fill([(-105, 10), (-70, 13), (-62, 24), (-84, 28), (-108, 20)], SKL, 1.1, .7); c.fill([(-58, 16), (-36, 20), (-34, 31), (-60, 30)], SKS, 1.0, .8); c.fill([(-26, 24), (18, 22), (20, 35), (-22, 36)], SKL, 1.2, .5)
    c.rect(-181, -3, 181, 6.5, SKD, 2, .55); c.rect(-181, 21, 181, 23.4, SKD, .5, .75); c.facets(5.5, .055, 11); c.rect(-181, 16.2, 181, 21.8, LINE); c.rect(-181, 16.6, 181, 21.4, LE); c.rect(-181, 17.0, 181, 18.2, LEL, .2, .9); c.rect(-181, 20.0, 181, 21.4, LED, .3, .9); [c.line([(a, 16.6), (a + 7, 21.4)], .25, LINE, 0, .7) for a in (-130, -40, 60, 140)]; c.put()
    # cloth skirt: x -40..40 half way round, y down from z 100
    c = C("cloth", (-40, 0, 40, 52), CL); r = random.Random(9)
    for x in np.arange(-38, 40, 7.5): x += r.uniform(-1.5, 1.5); c.fill([(x, 5), (x + 1, 5), (x + 3.4, 53), (x - 1.2, 53)], CLD, .7, .85); c.fill([(x + 3.6, 16), (x + 4.6, 16), (x + 6.4, 53), (x + 3, 53)], CLL, .7, .8)
    c.rect(-41, -1, 41, 24, CLD, 4, .85); c.facets(6, .09, 13)
    for k in range(9): x = r.uniform(-36, 36); y = r.uniform(30, 40); c.line([(x, y), (x + r.uniform(-1, 1), y + 6)], .25, CLD, 0, .9)
    c.put()
    for isl, W, sd in (("panelB", 8, 21), ("panelA", 11, 22)):        # leather strips
        c = C(isl, (-W, 0, W, 31), LE); c.rect(-W-1, -1, W+1, 7, LED, 2, .95); c.fill([(-W*.5, 6), (W*.3, 5), (W*.5, 24), (-W*.2, 26)], LEL, 1.6, .65); c.fill([(W*.4, 4), (W+1, 4), (W+1, 32), (W*.6, 32)], LED, 1.4, .6); c.facets(5.5, .12, sd); c.rect(-W-1, 27, W+1, 32, LED, 1.5, .5)
        for s in (-1, 1): c.line([(s*(W - .15), -1), (s*(W - .15), 32)], .5, LINE); c.line([(s*(W - .75), -1), (s*(W - .75), 32)], .4, LEL, .05, .8)
        if isl == "panelA": c.line([(-1.2, 8), (-.6, 32)], .45, LINE); c.line([(-.6, 8), (0, 32)], .35, LEL, 0, .7)
        c.put()
    c = C("strap", (-3, 0, 3, 29), LE); c.rect(-2, 6, .4, 22, LEL, .7, .7); c.facets(4, .1, 4); [c.line([(s*2.8, -1), (s*2.8, 30)], .5, LINE) for s in (-1, 1)]; c.fill([(-4, 20.4), (0, 24.4), (4, 20.4), (4, 30), (-4, 30)], LINE); c.fill([(-4, 21), (0, 25), (4, 21), (4, 30), (-4, 30)], GOLD); c.fill([(-4, 21), (0, 25), (0, 26), (-4, 22)], GL); c.fill([(4, 23), (0, 27), (0, 30), (4, 30)], GD, .1, .8); c.put()
    C("dark", (0, 0, 1, 1), STD).put(); C("clothin", (0, 0, 1, 1), hx("#4a3d2f")).put()
    # waist: x -39..39, y 0..21 below z 118: cloth rim, belt (8..18), cloth
    for isl in ("waist", "waistb"):
        c = C(isl, (-39, 0, 39, 21), CL); c.rect(-40, -1, 40, 3.6, CLL, .7, .7); c.rect(-40, 5.4, 40, 8, CLD, .6, .95); c.rect(-40, 17.5, 40, 19.8, CLD, .6, .95); c.facets(4.5, .1, 6); c.rect(-40, 7.8, 40, 18.2, LINE); c.rect(-40, 8.2, 40, 17.8, LE); c.rect(-40, 8.9, 40, 11.2, LEL, .5, .85); c.rect(-40, 15.4, 40, 17.8, LED, .6, .9); m0 = c.im
        for y in (8.6, 17.4): c.line([(-40, y), (40, y)], .2, LINE, 0, .6)
        if isl == "waist":
            [c.ell(x, 13, .75, .75, LINE) for x in (-9, 8, 13)]; c.fill([(16, 8), (27, 9.6), (24, 13.4), (26, 17.8), (16, 18.4)], LINE); c.fill([(15, 8.4), (26, 10), (23.2, 13.4), (25, 17.2), (15, 17.8)], hx("#8a5a3e")); c.fill([(15, 9), (24, 10.4), (23, 12), (15, 11.4)], LEL, .3, .9); c.ell(20, 13.4, .6, .6, LINE)
            c.rect(-5, 7, 5, 19.2, LINE); c.rect(-4.7, 7.2, 4.7, 18.8, GOLD); c.rect(-4.7, 7.2, 4.7, 8.2, GL); c.rect(-4.7, 7.2, -3.8, 18.8, GL); c.rect(-4.7, 17.6, 4.7, 18.8, GD); c.rect(-2.6, 9.4, 4.8, 16.7, LINE); c.rect(-2.2, 9.8, 4.8, 16.3, LE); c.rect(-3.4, 12.1, 3, 13.9, GD); c.rect(-3.4, 12.1, 3, 13.2, GL)
        c.put()
    # leg: x degrees (0 front), y down from z 98
    c = C("leg", (-180, 98, 180, 36), SKIN); c.k = abs(c.ky); [c.fill([(s*181, 99), (s*100, 99), (s*118, 35), (s*181, 35)], SKS, 3, .9) for s in (-1, 1)]; c.fill([(-20, 84), (30, 84), (34, 68), (10, 65), (-16, 70)], SKL, 2, .8); c.fill([(-34, 63), (34, 63), (28, 53), (-28, 53)], SKL, 1.2, .9); c.fill([(-48, 68), (-34, 66), (-30, 52), (0, 49.5), (30, 52), (34, 66), (52, 68), (44, 48), (0, 45.5), (-42, 48)], SKS, 1.0, .9); c.fill([(-26, 65.6), (26, 65.6), (12, 63.8), (-12, 63.8)], SKS, .6, .8); c.rect(-181, 100, 181, 73, SKD, 5, .8); c.rect(-181, 49, 181, 45, SKD, 1.2, .7); c.facets(6.5, .06, 17); c.put()
    # shin: cloth z 49..12, criss-cross straps
    c = C("shin", (-180, 49, 180, 12), CL); c.k = abs(c.ky); c.fill([(-25, 38), (20, 38), (14, 16), (-20, 16)], CLL, 1.6, .7); [c.rect(s*181, 50, s*110, 11, CLD, 2.5, .8) for s in (-1, 1)]; c.facets(5, .1, 19)
    def band(P, w=3.0): c.line([(x, z - .5) for x, z in P], w + 1.0, LINE, .15, .85); c.line(P, w, ST); c.line([(x, z + w*.26) for x, z in P], w*.3, STL, .1, .9); c.line([(x, z - w*.36) for x, z in P], w*.2, STD, .05, .8)
    for q in (-360, 0, 360): band([(q - 180, 26), (q - 90, 30.5), (q, 35.5), (q + 90, 30.5), (q + 180, 26)][:3]); band([(q - 90, 34.5), (q, 29), (q + 90, 25)]); band([(q, 35.5), (q + 90, 30.5), (q + 180, 26)])
    band([(-190, 23.6), (-60, 22.4), (60, 24.4), (190, 23.6)]); band([(-190, 18.4), (190, 18.4)], 3.2); c.rect(-181, 50, 181, 39.4, CL); c.rect(-181, 47.4, 181, 44.6, CLL, .5, .8); c.rect(-181, 42, 181, 38.6, CLD, .9, .85); c.line([(-181, 38.2), (181, 38.2)], .5, LINE); [c.line([(a, 46), (a + 5, 40)], .3, CLD, 0, .8) for a in (-140, -75, -20, 40, 95, 150)]; c.rect(-181, 14, 181, 11, CLD, .5, .7); c.put()
    # fore arm: skin 31..36, bracer 36..58, skin
    c = C("fore", (-180, 31, 180, 62), SKIN); c.k = abs(c.ky); c.rect(-181, 34, 181, 37, SKD, .8, .85); c.rect(-181, 58, 181, 60.4, SKD, .6, .8); [c.rect(s*181, 30, s*125, 36, SKS, 1, .7) for s in (-1, 1)]; P0 = [(-181, 35.4), (181, 35.4), (181, 57.9), (-181, 57.9)]; c.fill(P0, LINE); c.rect(-181, 34, 181, 57.6, LE) if 0 else c.rect(-181, 35.2, 181, 57.6, LE); c.fill([(-40, 39), (30, 39), (24, 55), (-30, 55)], LEL, 1.4, .8); [c.rect(s*181, 35, s*115, 58, LED, 2, .8) for s in (-1, 1)]; c.facets(5, .11, 23); c.rect(-181, 34.6, 181, 37.2, LEL, .3, .8); c.line([(-181, 38), (181, 38)], .35, LINE); c.line([(-181, 55.8), (181, 55.8)], .35, LINE); c.rect(-181, 56, 181, 57.6, LEL, .2, .7)
    for y in (41.6, 50.6): c.rect(-181, y - .4, 181, y + 3.9, LINE); c.rect(-181, y, 181, y + 3.4, ST); c.rect(-181, y + .3, 181, y + 1.3, STL, .15, .9); c.buckle(12, y + 1.7, 11, 2.5, .75)
    c.put()
    # fist: x 0 back of the hand, 90 knuckles, 180 finger tips; y along the grip
    c = C("fist", (0, -5.6, 360, 5.6), SKIN); c.k = abs(c.ky); c.rect(-9, -6, 60, 6, SKS, .6, .35); c.rect(28, -6, 62, 6, SKL, .7, .8); c.rect(150, -6, 215, 6, SKS, .8, .7); c.rect(255, -6, 370, 6, SKS, .8, .6); c.facets(2.6, .05, 29); c.rect(228, -6, 240, 6, SKD, .12, .9); c.line([(64, -6), (64, 6)], .3, SKD, .15, .7); c.line([(128, -6), (128, 6)], .25, SKD, .1, .8)
    for y in (-2.7, .15, 2.9): c.line([(50, y), (232, y)], .32, hx("#6f3d2a"), .04, .95)
    for y in (-4.2, -1.3, 1.5, 4.3): c.ell(82, y, 14, .8, SKL, .25, .95); c.ell(205, y, 14, .7, SKL, .2, .7)
    c.put()
    c = C("palm", (0, 0, 20, 8), SKIN); c.rect(-1, 0, 21, 1.6, SKS, .6, .7); c.ell(15, 5, 4, 2.4, SKL, .9, .6); c.ell(5, 5, 4, 2, SKS, .9, .6); c.facets(3, .05, 31); c.put(); c = C("finger", (0, 0, 6, 8), SKIN); c.rect(-1, 5.2, 7, 5.6, SKS, .15, .9); c.rect(-1, -1, 7, 1.5, SKS, .6, .7); c.ell(1.6, 7, 1, .9, SKL, .15, .9); c.put()
    # sandal: x heel..toe 36 cm, y 0 middle of the instep, .82 side of the skin, .88 sole edge, 1 ground
    c = C("foot", (0, 0, 36, 10), SKIN); c.rect(-1, 5.5, 37, 8.6, SKS, .9, .85); c.rect(20, -1, 37, 3, SKL, 1, .7); c.rect(-1, -1, 14, 9, SKS, 1.5, .5); c.facets(4, .05, 37)
    for y, x0 in ((1.6, 30.5), (3.8, 30.6), (5.6, 30.0), (7.0, 29.4)): c.line([(x0, y), (37, y)], .3, SKD, .05, .95); c.ell(34.6, y - .9, .8, .5, hx("#f3d6b4"), .1, .9)
    for P in ([(24.5, -1), (25.5, 4), (28.5, 9)], [(17.5, -1), (21, 4), (22, 9)], [(10, -1), (12.5, 4), (19, 9)], [(-1, 4), (8, 3.4), (13, 5)], [(6, 9), (9, 4), (11, -1)]): c.line(P, 3.1, LINE, .1, .85); c.line(P, 2.4, ST); c.line([(x - .5, y) for x, y in P], .6, STL, .1, .9)
    c.rect(-1, 8.15, 37, 12, LINE); c.rect(-1, 8.35, 37, 8.95, STL); c.rect(-1, 9.0, 37, 12, STD); c.rect(-1, 9.1, 37, 9.4, ST, .05, .9); c.put()
    Image.fromarray(A[:1024, :1024]).save(os.path.join(HERE, "warrior_g0.png")); Image.new("RGB", (1024, 1024)).save(os.path.join(HERE, "warrior_g0_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
