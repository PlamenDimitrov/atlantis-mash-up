"""The Medic's aquarium drone (medic/g1 drone.webp): blender -b --factory-startup --python build.py
Static mesh in metres, front -Y, up +Z, origin in the middle of the glass egg. Everything on the egg is painted. Method from ../../mage/staff-water/build.py."""
import math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); K = .5420 / 407        # metres for one picture pixel: as wide as the present drone
ISL = dict(body=(8, 8, 496, 250), ring=(8, 274, 240, 30), discT=(264, 274, 108, 108), discB=(388, 274, 108, 108), bottleA=(8, 320, 60, 110), bottleB=(84, 320, 60, 110), gold=(160, 320, 88, 62), knob=(160, 398, 60, 60), rope=(236, 398, 100, 28), steel=(352, 398, 60, 28), claw=(8, 446, 136, 50))
def lerp(a, b, t): return a + (b - a)*t
# egg: picture row, radius across; the depth is DEP times that
EGG = [(253, 0), (256, 23), (281, 38), (285, 56), (298, 64), (326, 85), (362, 99), (405, 105), (446, 98), (480, 78), (507, 45), (521, 0)]; DEP = 1.10; MID = 405
_a = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(EGG, EGG[1:])])]); _a /= _a[-1]
def p2v(P): return float(np.interp(P, [e[0] for e in EGG], _a))
def rad(P): return float(np.interp(P, [e[0] for e in EGG], [e[1] for e in EGG]))

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5)); S = 4; PAD = 8; A = Image.new("RGB", (512, 512), hx("#8a6032")); GL = Image.new("L", (512, 512))
    BR, BD, BL, BS, LN = hx("#b98a4a"), hx("#7a5024"), hx("#e3bd78"), hx("#fff0c0"), hx("#38210f"); CY, CL, CD = hx("#5fe6e4"), hx("#d8fffb"), hx("#1c8fa0")
    class C:
        def __init__(c, isl, bg, f=None): c.isl = isl; x, y, c.w, c.h = ISL[isl]; c.im = Image.new("RGB", ((c.w + 2*PAD)*S, (c.h + 2*PAD)*S), bg); c.gl = Image.new("L", c.im.size); c.f = f or (lambda p: p)
        def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in map(c.f, P)]
        def put_mask(c, m, col, blur, glow):
            m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None): m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
            c.put_mask(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
        def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
        def put(c):
            x, y, w, h = ISL[c.isl]; box = (x - PAD, y - PAD)
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), box)
    # ---- the egg: (degrees round it, 0 = front, + = its left; picture row)
    W, H = ISL["body"][2:]; f = lambda p: ((p[0] + 180)/360*W, p2v(p[1])*H if 253 <= p[1] <= 521 else (p[1] - 253)*.8 if p[1] < 253 else H + (p[1] - 521)*.8); c = C("body", hx("#3f716f"), f); R = lambda y0, y1, col, b=0, al=1, g=None: c.rect(-200, y0, 200, y1, col, b, al, g)
    def at(a, P, pts): return [(a + 57.3*x/max(rad(P), 20), P + y) for x, y in pts]        # a small drawing in picture pixels, unstretched
    def each(a, fn):
        for d in (-360, 0, 360):
            if -215 < a + d < 215: fn(a + d)
    circ = lambda r, n=30, ry=None: [(r*math.cos(2*math.pi*i/n), (ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
    fr = lambda a: 412 if abs(abs(a) if abs(a) <= 180 else 360 - abs(a)) >= 90 else lerp(452, 410, (abs(a)/90)**.8)        # lower edge of the window
    X = list(range(-200, 201, 4)); wave = lambda a: 331 + 1.8*math.sin(math.radians(a*5)) + 1.2*math.sin(math.radians(a*11 + 40))
    R(298, 340, hx("#a9e8d2")); R(296, 312, hx("#7cc4ae"), 3, .8)
    for y, col in ((332, "#74dbe6"), (350, "#4fbfdc"), (372, "#35a0cc"), (396, "#2784b6"), (420, "#1f6c9f")): c.fill([(a, max(y, wave(a) if y == 332 else y)) for a in X] + [(200, 470), (-200, 470)], hx(col), 5 if y > 332 else 0)
    c.line([(a, wave(a)) for a in X], 2.2, hx("#f1fffc")); c.line([(a, wave(a) + 4.5) for a in X], 1.3, hx("#b8f6f5"), .4, .8)
    for a in range(-170, 180, 46): each(a, lambda a: c.fill([(a - 5, 336), (a + 4, 336), (a + 13, 404), (a - 13, 404)], hx("#8fe9f2"), 4, .28))        # light falling into the water
    c.fill([(a, fr(a) - 15 - 4*math.sin(math.radians(a*4))) for a in X] + [(200, 470), (-200, 470)], hx("#cfb27c"), .8); c.fill([(a, fr(a) - 9) for a in X] + [(200, 470), (-200, 470)], hx("#a98850"), 1.5)
    def fish(a, P, s, k, body, fin):
        g = lambda pts: at(a, P, [(x*k*s, y*s) for x, y in pts]); c.fill(g([(9, 0), (17, -7), (15, 0), (17, 7)]), LN); c.fill(g([(-13, 0), (-6, -7), (3, -7.5), (11, 0), (3, 6.5), (-6, 6)]), LN); c.fill(g([(10, 0), (15.6, -5), (14, 0), (15.6, 5)]), hx(fin)); c.fill(g([(-11.5, 0), (-5, -5.8), (3, -6), (10.5, 0), (3, 5), (-5, 4.6)]), hx(body)); c.fill(g([(-9, 1.5), (0, 1.5), (7, 1), (2, 4), (-5, 3.8)]), hx("#f4e8b0"), .3, .9); c.fill(g([(-3, -6), (2, -11), (5, -5.5)]), hx(fin)); c.fill(g([(-7.5 + x, -1.4 + y) for x, y in circ(1.9, 10)]), hx("#0e1c26"))
        c.fill(g([(-8.1 + x, -2 + y) for x, y in circ(.7, 8)]), (255, 255, 255))
    for v in ((-26, 372, 1.15, -1, "#d9b14e", "#3f8f7f"), (25, 368, 1.1, 1, "#e0a04a", "#3a9a8c"), (6, 397, .75, 1, "#57c6b8", "#c98a3a"), (-62, 384, .9, 1, "#57c6b8", "#d9a04a"), (66, 378, 1.05, -1, "#d9b14e", "#3f8f7f"), (-130, 374, 1.05, 1, "#e0a04a", "#3a9a8c"), (128, 380, 1.0, -1, "#57c6b8", "#c98a3a")): fish(*v)
    def weed(a, h, col):
        for i in (-1, 0, 1): P = fr(a) - 10; c.line(at(a, P, [(i*5 + 4*math.sin(t*.9 + i), -h*(1 - .22*abs(i))*t/7) for t in range(8)]), 3.0, hx("#1c4f38")); c.line(at(a, P, [(i*5 + 4*math.sin(t*.9 + i) - .4, -h*(1 - .22*abs(i))*t/7) for t in range(8)]), 1.7, hx(col))
    def coral(a, s, col, lite):
        P = fr(a) - 9; B = [[(0, 0), (-1, -14), (2, -30)], [(-1, -9), (-9, -18), (-11, -28)], [(-6, -16), (-15, -19)], [(0, -13), (9, -21), (12, -31)], [(6, -18), (15, -20)]]
        for w, k in ((4.6, "#4a1a28"), (3.2, col), (1.1, lite)): [c.line(at(a, P, [(x*s, y*s) for x, y in b]), w, hx(k)) for b in B]
    weed(-44, 44, "#4fae6a"); weed(-75, 30, "#5fbf74"); weed(112, 36, "#4fae6a"); weed(-152, 32, "#5fbf74"); coral(43, 1.15, "#e0607a", "#ffb3b4"); coral(74, .75, "#e98a4a", "#ffd0a0"); coral(-112, .95, "#b565c8", "#eab6f4"); coral(146, .95, "#e0607a", "#ffb3b4")
    for a, r, col in ((-30, 7, "#a86bd0"), (-24, 5, "#d987d6"), (28, 6, "#58b7d8"), (-92, 5, "#e98a4a"), (100, 6, "#a86bd0")): P = fr(a) - 11; c.fill(at(a, P, circ(r + 1)), hx("#3b2348")); c.fill(at(a, P, circ(r)), hx(col)); c.fill(at(a, P, [(x - r*.3, y - r*.35) for x, y in circ(r*.35, 10)]), (255, 240, 255))
    rr = np.random.RandomState(4)
    for k in range(34): a, P, r = rr.uniform(-178, 178), rr.uniform(342, 398), rr.uniform(1.3, 3.6); c.fill(at(a, P, circ(r, 14)), hx("#d6fbff"), 0, .85); c.fill(at(a, P, circ(r*.68, 14)), hx("#56bfdc"), 0, .9); c.fill(at(a, P, [(x - r*.3, y - r*.3) for x, y in circ(r*.25, 8)]), (255, 255, 255))
    for a in (-52, 40, 142, -138): c.fill([(a - 7, 304), (a + 5, 303), (a - 4, 352), (a - 15, 350)], (255, 255, 255), .6, .55); c.fill([(a + 9, 304), (a + 12, 304), (a + 3, 346), (a, 346)], (255, 255, 255), .5, .45)
    # teal hull with patina
    c.fill([(a, fr(a)) for a in X] + [(200, 530), (-200, 530)], hx("#4c837f")); c.fill([(a, fr(a) + 26) for a in X] + [(200, 530), (-200, 530)], hx("#315a59"), 9, .9)
    for k in range(34): a, P = rr.uniform(-180, 180), rr.uniform(425, 498); q = [(x*rr.uniform(.5, 1.3), y*rr.uniform(.5, 1.3)) for x, y in circ(7, 9, 4)]; each(a, lambda a: c.fill(at(a, P, q), hx(("#9a6a3c", "#6ea39b", "#27494a")[k % 3]), .5, .6))
    for a in (-135, -65, 65, 135): c.line([(a, 420), (a, 505)], .9, hx("#1d3a3b"), .1, .8)
    # brass bands
    def band(P, w):
        c.line(P, w + 2.2, LN); c.line(P, w, BR); up = [(a, y - w*.24*1.2) for a, y in P]; c.line(up, w*.3, BL, .3); c.line([(a, y + w*.36*1.2) for a, y in P], w*.22, BD, .3, .9)
    band([(a, fr(a)) for a in X], 9.5)
    def vband(a): c.rect(a - 5.4, 296, a + 5.4, 414, LN); c.rect(a - 4.4, 296, a + 4.4, 414, BR); c.rect(a - 3.2, 296, a - .6, 414, BL, .4, .9); c.rect(a + 2.4, 296, a + 4.4, 414, BD, .4, .8)
    for a in (-90, 90): vband(a)
    def rivet(a, P, r=2.7): c.fill(at(a, P, circ(r + .9, 14)), LN); c.fill(at(a, P, circ(r, 14)), BL); c.fill(at(a, P, [(x + .5, y + .6) for x, y in circ(r*.7, 12)]), BR)
    for a in range(-176, 184, 16): each(a, lambda a: None if abs(abs(a) - 90) < 14 or abs(a) < 26 else rivet(a, fr(a)))
    for a in (-90, 90): [rivet(a, P) for P in (312, 338, 364)]
    # collar and lantern
    R(280, 301, BR); R(281, 286, BL, .6); R(286.2, 287.2, LN); R(293, 300, BD, 1, .8); R(299.6, 301, LN); [rivet(a, 292.5, 2.4) for a in range(-168, 180, 24)]
    R(240, 281, BR); R(240, 257.5, BL, .5); R(279, 281, LN)
    for a in range(-150, 181, 60): each(a, lambda a: (c.fill([(a - 23, 260), (a + 23, 260), (a + 24, 277), (a - 24, 277)], LN), c.fill([(a - 21, 261), (a + 21, 261), (a + 22, 276), (a - 22, 276)], CY, 0, 1, 255), c.fill([(a - 18, 262), (a - 4, 262), (a - 9, 275), (a - 20, 275)], CL, .4, .9)))
    R(508, 540, BR); R(508, 510, LN); R(511, 514, BL, .5)
    # big lamp in front, two small ones
    hexa = lambda r: [(r*math.sin(math.radians(60*i + 30)), r*math.cos(math.radians(60*i + 30))) for i in range(6)]; P = 469
    c.fill(at(0, P, hexa(43)), LN); c.fill(at(0, P, hexa(41)), BR); c.fill(at(0, P, [q for q in hexa(41) if q[1] < 1] + [(0, 0)]), BL, 1.2, .7); c.fill(at(0, P, hexa(32)), BD); c.fill(at(0, P, hexa(30)), BR); [rivet(57.3*x/rad(P), P + y, 2.6) for x, y in hexa(36.5)]
    def lamp(a, P, r): c.fill(at(a, P, circ(r*1.42)), LN); c.fill(at(a, P, circ(r*1.34)), BR); c.fill(at(a, P, [(x - r*.1, y - r*.16) for x, y in circ(r*1.12)]), BL, .6, .9); c.fill(at(a, P, circ(r*1.08)), LN); c.fill(at(a, P, circ(r)), CD, 0, 1, 255); c.fill(at(a, P, [(x, y + r*.12) for x, y in circ(r*.78)]), CY, r*.05, 1, 255); c.fill(at(a, P, [(x - r*.15, y - r*.2) for x, y in circ(r*.45)]), CL, r*.07, 1, 255)
    lamp(0, P, 20); lamp(-50, 476, 10); lamp(50, 476, 10)
    # gauges at the sides, porthole and pipes behind
    for a in (-90, 90):
        c.fill(at(a, 412, circ(24)), LN); c.fill(at(a, 412, circ(22.6)), BR); c.fill(at(a, 412, [(x - 1.5, y - 2) for x, y in circ(20)]), BL, .5); c.fill(at(a, 412, circ(17.5)), LN); c.fill(at(a, 412, circ(16.2)), hx("#f6ecd2"))
        for i in range(11): t = math.radians(150 + 24*i); c.line(at(a, 412, [(r*math.cos(t), r*math.sin(t)) for r in (11, 14.6)]), 1.1, hx("#b9402c" if i > 7 else "#4a3626"))
        c.line(at(a, 412, [(-3, 3), (8.5, -8.5)]), 1.7, hx("#b9402c")); c.fill(at(a, 412, circ(2.5, 12)), LN)
    def pipe(pts):
        for w, k in ((10.5, LN), (8.4, BR), (2.8, BL)): c.line([(a, P - (1.6 if k == BL else 0)) for a, P in pts], w, k)
        for a, P in pts[1:-1]: c.fill(at(a, P, circ(7.6, 16)), LN); c.fill(at(a, P, circ(6.3, 16)), BR); c.fill(at(a, P, [(x - 1, y - 1.4) for x, y in circ(3.6, 12)]), BL, .5)
    pipe([(-172, 372), (-150, 372), (-142, 420), (-146, 474), (-168, 474)]); pipe([(168, 474), (146, 474), (140, 442)]); pipe([(118, 470), (108, 455), (98, 462)]); pipe([(-118, 470), (-108, 455), (-98, 462)])
    def port(a):
        c.rect(a - 14, 466, a + 14, 483, LN); c.rect(a - 13, 467.5, a + 13, 481.5, hx("#8b979c")); c.rect(a - 13, 469, a + 13, 473, hx("#d3dcde"), .4)
        P = 412; c.fill(at(a, P, circ(36)), LN); c.fill(at(a, P, circ(34.4)), hx("#4c837f")); c.fill(at(a, P, [(x - 2, y - 3) for x, y in circ(30)]), hx("#6fa79f"), 1.4, .8); [rivet(a + 57.3*x/rad(P), P + y, 2.5) for x, y in circ(28.6, 8)]; c.fill(at(a, P, circ(21.5)), LN); c.fill(at(a, P, circ(20)), BR); c.fill(at(a, P, [(x - 1, y - 1.5) for x, y in circ(17.6)]), BL, .7); c.fill(at(a, P, circ(14.5)), hx("#24150d")); c.fill(at(a, P, [(x + 2, y + 4) for x, y in circ(8)]), hx("#4a2f1c"), 1.5, .8)
    each(180, port); c.put()
    # ---- small islands, in their own pixels
    def metal(isl, base=BR, dark=BD, lite=BL):
        x, y, w, h = ISL[isl]; c = C(isl, base); c.rect(-9, h*.62, w + 9, h + 9, dark, h*.07, .9); c.rect(-9, h*.14, w + 9, h*.36, lite, h*.05, .95); return c, w, h
    c, w, h = metal("ring")
    for i in range(11): x = i*w/10; c.rect(x - 3, -9, x + w/10*.4, h + 9, BL if i % 2 else BD, 2.5, .35); c.line([(x, -9), (x, h + 9)], .8, BD, .1, .8); c.ell(x + w/20, h*.5, 2.4, 2.4, LN); c.ell(x + w/20, h*.5, 1.6, 1.6, BS)
    for y in (1.2, h - 1.2): c.line([(-9, y), (w + 9, y)], 1.4, LN)
    c.put(); c, w, h = metal("gold"); c.put(); c, w, h = metal("steel", hx("#87949a"), hx("#4d5a60"), hx("#dbe4e6")); c.put(); c, w, h = metal("claw")
    for x in (38, 92): c.rect(x - 5, -9, x + 5, h + 9, BD); c.rect(x - 3.6, -9, x + 3.6, h + 9, BL, .5); [c.line([(x + k, -9), (x + k, h + 9)], 1, LN) for k in (-5, 5)]
    c.put(); c, w, h = metal("rope", hx("#c79a55"))
    for x in range(-10, 116, 8): c.line([(x, h + 9), (x + 9, -9)], 1.8, hx("#6d4420"), .2); c.line([(x + 3, h + 9), (x + 12, -9)], 1.4, hx("#f0d08e"), .3, .8)
    c.put()
    c = C("knob", BR); c.ell(30, 30, 40, 40, BD); c.ell(30, 30, 27, 27, BR); c.ell(27, 25, 19, 17, BL, 3); c.ell(30, 30, 14, 14, LN); c.ell(30, 30, 12, 12, BR); c.rect(17, 27.4, 43, 32.6, LN); c.rect(19, 28.6, 41, 31, BL); c.put()
    for isl in ("discT", "discB"):
        top = isl == "discT"; c = C(isl, hx("#27464d")); m = 54; c.ell(m, m, 70, 70, hx("#2f565c")); c.ell(m, m, 40, 40, hx("#3a6a70"), 6)
        if not top: c.ell(m, m, 49, 49, BR); c.ell(m, m, 47, 47, LN); c.ell(m, m, 46, 46, hx("#2b8fa0"), .5, 1, 160); c.ell(m, m, 42, 42, CL, .8, 1, 255); c.ell(m, m, 38, 38, hx("#35b9c4"), .8, 1, 160); c.ell(m, m, 34, 34, hx("#27464d"), 1, 1, 0)
        for i in range(3):
            t = math.radians(120*i + 20); r = lambda R_, d: (m + R_*math.cos(t + math.radians(d)), m + R_*math.sin(t + math.radians(d))); B = [r(8, -30), r(26, -20), r(48 if top else 36, -13), r(50 if top else 37, 10), r(28, 14), r(8, 34)]
            c.fill(B, hx("#1b2a2f")); c.fill([lerp(np.array(q), np.array(r(28, -2)), .09) for q in B], hx("#a9b8bb")); c.fill([r(8, -4), r(30, -4), r(47 if top else 35, 0), r(48 if top else 36, 8), r(28, 11), r(8, 26)], hx("#6d7e84"), .8, .9)
        c.ell(m, m, 13, 13, LN); c.ell(m, m, 11.5, 11.5, BR); c.ell(m - 2, m - 3, 7, 6, BL, 1.5); c.ell(m - 3, m - 4, 2.4, 2.2, BS, .5); c.put()
    for isl, wrap in (("bottleA", 0), ("bottleB", 1)):        # top to bottom: cork, neck, water
        c = C(isl, hx("#bfeef0")); r = lambda a, b, k, bl=0, al=1, g=None: c.rect(-9, a, 69, b, k, bl, al, g); r(-9, 24, hx("#a8753f")); r(4, 10, hx("#d2a066"), 1.5); r(23, 25, LN); r(25, 33, hx("#e6fbfb")); r(33, 35, hx("#6fa9b0")); r(48, 120, hx("#3fb8de"), 0, 1, 200); r(47, 51, CL, .3); r(84, 120, hx("#1f7fb4"), 7, .9)
        for x, y, q in ((12, 66, 3), (38, 76, 2.4), (22, 88, 2), (50, 62, 2.2), (44, 94, 3)): c.ell(x, y, q, q, CL); c.ell(x, y, q*.65, q*.65, hx("#3fb8de"))
        for x in (6, 36): c.rect(x, 28, x + 5, 96, (255, 255, 255), .8, .75)
        if wrap: r(56, 90, LN, 0, 1, 0); r(57.5, 88.5, hx("#74452e")); r(60, 66, hx("#a56b4a"), 1.5); [c.line([(x, 60), (x, 86)], .8, hx("#4a2a1c")) for x in (14, 30, 45)]
        else: r(66, 74, LN, 0, 1, 0); r(67.2, 72.8, BR); r(68, 69.6, BL, .3)
        r(106, 120, hx("#176a98"), 1.5); c.put()
    A.save(os.path.join(HERE, "medic_drone.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_drone_glow.png")); print("PAINTED")
if "--paint" in sys.argv: paint(); sys.exit()

nrm = lambda v: np.array(v, float)/np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
class Mesh:        # picture pixels: x its left, y back, z = MID - row
    def __init__(m): m.v, m.f, m.uv, m.flat = [], [], [], []
    def add(m, ids, uvs, flat):
        P = [np.array(m.v[i]) for i in ids]
        if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) > .05: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, ref, flat=False):       # faces look away from ref(point)
        n0 = len(m.f); key = {}; ids = []
        for r in pts:
            row = []
            for p in r:
                k = tuple(round(float(x), 2) for x in p)
                if k not in key: key[k] = len(m.v); m.v.append(k)
                row.append(key[k])
            ids.append(row)
        for r in range(len(pts) - 1):
            for i in range(len(pts[0]) - 1): a, b, c, d = ((ids[y][x], uvs[y][x]) for y, x in ((r, i), (r, i+1), (r+1, i+1), (r+1, i))); [m.add([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
        m.orient(n0, ref)
    def orient(m, n0, ref):
        tot = 0
        for f in m.f[n0:]: A, B, C = (np.array(m.v[i]) for i in f); q = (A + B + C)/3; tot += np.cross(B - A, C - A).dot(q - np.array(ref(q)))
        if tot < 0:
            for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]
    def tube(m, path, n, isl, u=(0, 1), turn=0, vv=None, flat=True, end=None):        # path: (x, y, z, radius); strip islands run along u, light on top
        P = [np.array(p[:3], float) for p in path]; rows, uvs = [], []; A = np.linspace(0, 360, n + 1) + turn
        for i, c in enumerate(P):
            t = nrm(P[min(i+1, len(P)-1)] - P[max(i-1, 0)]); s = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([0, -1., 0]); a = nrm(s - t*t.dot(s)); b = np.cross(t, a); rows.append([c + path[i][3]*(a*math.cos(math.radians(d)) + b*math.sin(math.radians(d))) for d in A])
            k = i/(len(P) - 1); uvs.append([uv(isl, lerp(*u, k), abs(1 - abs(1 - ((d % 360)/180)))*.9 + .05) if vv is None else uv(isl, j/n, vv[i]) for j, d in enumerate(A)])
        m.grid(rows, uvs, lambda q: min(((P[i] + (P[i+1] - P[i])*np.clip((q - P[i]).dot(P[i+1] - P[i])/max((P[i+1] - P[i]).dot(P[i+1] - P[i]), 1e-6), 0, 1)) for i in range(len(P) - 1)), key=lambda c: np.linalg.norm(c - q)), flat)
        if end: m.fan(rows[-1][:-1], end, P[0])
    def fan(m, ring, isl, inside):        # flat cap with a round picture
        c = np.mean(ring, 0); n0 = len(m.f); i0 = len(m.v); m.v += [tuple(p) for p in ring]; q = nrm(ring[0] - c); b = nrm(np.cross(nrm(c - np.array(inside)), q)); r = np.linalg.norm(ring[0] - c); U = [uv(isl, .5 + .5*(p - c).dot(q)/r, .5 + .5*(p - c).dot(b)/r) for p in ring]
        for i in range(1, len(ring) - 1): m.add([i0, i0 + i, i0 + i + 1], [U[0], U[i], U[i+1]], True)
        m.orient(n0, lambda q: inside)
def drone(lod):
    m = Mesh(); far = lod == 2; N = 6 if far else 12; E = [EGG[0], (290, 60), (400, 106), (478, 80), EGG[-1]] if far else EGG; D = np.linspace(-180, 180, N + 1)
    rows = [[(r*math.sin(math.radians(d)), -DEP*r*math.cos(math.radians(d)), MID - P) for d in D] for P, r in E]; uvs = [[uv("body", d/360 + .5, p2v(P)) for d in D] for P, r in E]; m.grid(rows, uvs, lambda q: (0, 0, np.clip(q[2], -60, 60)))
    for s in (-1, 1):
        c = np.array([147.5*s, 30, 98.]); up = nrm([.10*s, .16, 1]); a = nrm(np.cross([0, 1, 0], up)); b = np.cross(up, a); n = 5 if far else 10; A = np.linspace(0, 360, n + 1); ring = lambda r, h: [c + up*h + r*(a*math.cos(math.radians(d)) + b*math.sin(math.radians(d))) for d in A]; IN = lambda q: c
        m.grid([ring(55, 13), ring(55, -13)], [[uv("ring", i/n, v) for i in range(n + 1)] for v in (0, 1)], IN, True)
        if far: m.fan(ring(55, 13)[:-1], "discT", c); m.fan(ring(55, -13)[:-1], "discB", c)
        else:
            m.grid([ring(55, 13), ring(47.5, 13)], [[uv("gold", i/n, v) for i in range(n + 1)] for v in (.2, .3)], IN, True); m.grid([ring(47.5, 13), ring(47.5, 1)], [[uv("ring", i/n, v) for i in range(n + 1)] for v in (.3, 1)], lambda q: q + (q - c), True); m.fan(ring(47.5, 1)[:-1], "discT", c - up*30); m.fan(ring(55, -13)[:-1], "discB", c)
            m.tube([(84*s, 8, 66, 9), (106*s, 22, 88, 7)], 4, "gold"); m.tube([(100*s, 0, -1, 8), (118*s, 0, -1, 7), (118.1*s, 0, -1, 14), (128*s, 0, -1, 13)], 5, "gold", end="knob")
            isl = "bottleB" if s < 0 else "bottleA"; o = np.array([104*s, -26, -70.]); ax = nrm([-.20*s, .06, 1]); m.tube([(*(o + ax*h), r) for h, r in ((34, 0), (33.9, 7), (24, 6), (15, 13), (-27, 13), (-30, 0))], 5, isl, vv=(0, .03, .24, .42, .94, 1), flat=False)
        for k, z in ((-1, 1.0), (1, .8)):
            p0, p1, p2 = np.array([44*s, 34*k, -92.]), np.array([78*s*z, 62*k, -118.]), np.array([66*s*z, 78*k, -176. + 14*(k > 0)])
            if far:
                q = [p0 + (0, 8, 10), p0 + (0, -8, 10), p1*1.05, p2]; n0 = len(m.f); i0 = len(m.v); m.v += [tuple(x) for x in q]; [m.add([i0 + j for j in t], [uv("claw", *w) for w in ((0, 0), (0, 1), (1, .3))], True) for t in ((0, 2, 3), (2, 1, 3))]; m.orient(n0, lambda q: (0, 0, -120))
            else: m.tube([(*p0, 8), (*p1, 7)], 3, "claw", (0, .62)); m.tube([(*(p1 + (0, 0, 6)), 9), (*lerp(p1, p2, .5), 7), (*p2, 0)] if k < 0 else [(*(p1 + (0, 0, 6)), 8), (*p2, 0)], 3, "claw", (.3, 1), 180)
    if not far:
        q = np.linspace(0, 360, 11); c = np.array([0, -72., -146.]); R0 = 28; rr = [[(lambda e: c + e*(R0 + 5*math.cos(t)) + np.array([0, -5*math.sin(t), 0]))(np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))])) for t in (math.pi/2, 7*math.pi/6, 11*math.pi/6, math.pi/2)] for a in q]
        m.grid(rr, [[uv("rope", i/10, v) for v in (.2, .9, .9, .2)] for i in range(11)], lambda p: c + nrm((p - c)*np.array([1, 0, 1]))*R0); m.tube([(0, -40, -104, 6), (0, -70, -119, 5)], 3, "steel")
        m.tube([(-44, 26, 92, 7), (-52, 30, 124, 7), (-52.1, 30, 124.1, 10), (-53, 30, 136, 10)], 4, "steel", end="knob")
    m.v = [tuple(K*np.array(p)) for p in m.v]; return m

import bpy
from mathutils import Vector as V
def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_medic_drone"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True; t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image, e.image = (bpy.data.images.load(os.path.join(HERE, f)) for f in ("medic_drone.png", "medic_drone_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5; obs = []
    for lod, name, mx in ((0, "medic_drone_hq", 700), (2, "medic_drone_hq_lod2", 84)):
        M = drone(lod); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}; me = bpy.data.meshes.new(name); me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob); P = np.array([v.co for v in me.vertices]); print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(3), "to", P.max(0).round(3), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "medic-drone.blend"), compress=True); print("SAVED")
    if "--nosheet" in sys.argv: return
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = .60; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False; N = 800; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod in ((0, 0, 0), (90, 0, 0), (180, 0, 0), (-38, 25, 0), (145, 35, 0), (-38, 25, 1)):
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, e = math.radians(az), math.radians(el); d = V((math.sin(q)*math.cos(e), -math.cos(q)*math.cos(e), math.sin(e))); cam.location = V((0, 0, -.01)) + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k)*math.cos(f), -math.cos(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([80, 221, 128])/255*(1 - al), np.ones_like(al)], 2))
    S = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
main()
