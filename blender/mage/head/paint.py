"""Paints mage_head.png and mage_head_glow.png (plain Python with Pillow and numpy). Everything is drawn, nothing is copied from the picture."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK = dict(l.split()[:2] for l in open(os.path.join(HERE, "skin.txt")) if l.strip()); BASE, SHADOW, LIGHT = hx(SK["base"]), hx(SK["shadow"]), hx(SK["light"])
H = dict(line=hx("#561c14"), deep=hx("#7a2818"), shade=hx("#96351f"), mid=hx("#ab4326"), base=hx("#c0522d"), light=hx("#da7747"), shine=hx("#f3ab7c"))      # red hair

class Canvas:
    """Drawing in picture pixels, S times larger."""
    def __init__(c, box, S, bg): c.b, c.S = box, S; c.im = Image.new("RGB", (round((box[2]-box[0])*S), round((box[3]-box[1])*S)), bg)
    def px(c, p): return ((p[0] - c.b[0]) * c.S, (p[1] - c.b[1]) * c.S)
    def mask(c, polys, blur=0, alpha=1.0):
        m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m)
        for q in polys: d.polygon([c.px(p) for p in q], fill=round(255 * alpha))
        return m.filter(ImageFilter.GaussianBlur(blur * c.S)) if blur else m.filter(ImageFilter.GaussianBlur(.35 * c.S))
    def fill(c, poly, col, blur=0, alpha=1.0, clip=None):
        m = c.mask([poly], blur, alpha)
        if clip is not None: m = Image.fromarray((np.asarray(m, float) * np.asarray(clip, float) / 255).astype(np.uint8))
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
    def stroke(c, pts, widths, col, blur=0, alpha=1.0, clip=None):
        q = catmull([(*p, w) for p, w in zip(pts, widths)], 14 * len(pts)); L, R = [], []
        for i, (x, y, w) in enumerate(q):
            t = q[min(i+1, len(q)-1)][:2] - q[max(i-1, 0)][:2]; t = t / (np.linalg.norm(t) + 1e-9); L.append((x - t[1]*w/2, y + t[0]*w/2)); R.append((x + t[1]*w/2, y - t[0]*w/2))
        c.fill(L + R[::-1], col, blur, alpha, clip)
def ell(x, y, rx, ry, n=48): return [(x + rx*math.cos(2*math.pi*i/n), y + ry*math.sin(2*math.pi*i/n)) for i in range(n)]
def curvy(pts, n=10): return [tuple(p) for p in catmull(list(pts) + [pts[0]], n * len(pts))]

def paint_face():
    c = Canvas((225, 150, 480, 492), 6, BASE); mir = lambda pts: [(705 - x, y) for x, y in pts]
    # large soft forms, light from above
    c.fill(ell(352, 250, 62, 42), LIGHT, 20, .75); c.fill(ell(352, 462, 26, 11), LIGHT, 7, .7)
    for s in (0, 1):
        M = mir if s else (lambda q: q)
        c.fill(M([(225, 200), (262, 215), (252, 300), (247, 380), (268, 425), (310, 470), (300, 492), (225, 492)]), SHADOW, 9, .55)       # the face turns away
        c.fill(M(ell(266, 371, 28, 21)), hx("#ea9a80"), 13, .58)                     # blush
        c.fill(M(ell(300, 347, 26, 6)), LIGHT, 5, .8); c.fill(M(ell(303, 412, 13, 20)), LIGHT, 9, .5)
        c.fill(M([(250, 296), (268, 287), (295, 288), (318, 298), (334, 322), (326, 338), (318, 318), (300, 300), (268, 302), (250, 316)]), hx("#c9775f"), 4.5, .72)     # eye shadow
        c.fill(M([(262, 292), (278, 285), (300, 290), (296, 294), (274, 293)]), hx("#f0c0a0"), 2.5, .7)
        c.fill(M([(330, 300), (339, 320), (341, 350), (336, 372), (333, 350), (326, 325)]), hx("#dd9f82"), 4, .6)   # side of the nose
    c.fill(ell(352, 340, 6.5, 32), LIGHT, 5, .6)
    # under the nose
    c.fill(curvy([(331, 389), (337, 384.5), (345, 385.5), (352.5, 387.5), (360, 385.5), (368, 384.5), (374, 389), (369, 395.5), (360, 401), (352.5, 404), (345, 401.5), (336, 396)]), hx("#cb826a"), 1.6, .85)
    c.fill([(347, 404), (358, 404), (357, 412), (348, 412)], hx("#e3aa8c"), 2, .6); c.fill(ell(352.5, 378, 4, 3.4), hx("#fdebd8"), 1.4, .95)
    for q in ([(334.5, 373), (330.8, 381), (331.2, 388), (335, 393)], [(370.5, 373), (374.2, 381), (373.8, 388), (370, 393)]): c.stroke(q, [.2, 1.3, 1.5, .3], hx("#a9624a"), .3, .9)
    for q in ([(336.5, 390.6), (341, 388.8), (347.5, 393.8)], [(357.5, 393.8), (364, 388.8), (368.5, 390.6)]): c.stroke(q, [1.2, 2.3, .5], hx("#743428"), .15)
    # eyes
    for s in (0, 1):
        M0 = mir if s else (lambda q: q); ix = 411.5 if s else 293.5; big = lambda q: [(293 + (x - 293)*1.05, 321 + (y - 321)*1.13) for x, y in q]; M = lambda q: M0(big(q))      # bigger, rounder eyes
        white = M([(263, 318), (268, 313.5), (277, 310), (290, 308), (303, 310.5), (311, 317), (316.5, 325), (319, 331), (312, 333), (302, 335.8), (290, 337), (280, 335.6), (272, 331.3), (266.5, 325)])
        c.fill(white, hx("#f6f4f3")); w = c.mask([white])
        c.fill(M([(255, 305), (320, 305), (322, 329), (308, 319), (294, 314.5), (278, 316), (262, 323)]), hx("#a99aa6"), 1.2, .8, w)
        c.fill(M([(313, 333), (314.5, 326), (321, 332)]), hx("#dd9384"), .6, .9, w)
        c.fill(ell(ix, 319.6, 17.4, 17.6), hx("#12304f"), 0, 1, w); c.fill(ell(ix, 319.8, 15.4, 15.8), hx("#2c75b0"), 0, 1, w)
        c.fill(ell(ix, 327.5, 12, 7.5), hx("#8ed4f2"), 2.2, 1, w); c.fill(ell(ix, 309, 17, 6.5), hx("#17395e"), 2, .85, w)
        for k in range(18): a = 2*math.pi*k/18; c.stroke([(ix + 8*math.cos(a), 319.5 + 8*math.sin(a)), (ix + 13*math.cos(a), 319.5 + 13*math.sin(a))], [.8, .2], hx("#bfe8fa") if math.sin(a) > -.1 else hx("#4f93c6"), .2, .6, w)
        c.fill(ell(ix + .3, 318.4, 7.2, 7.4), hx("#101c33"), 0, 1, w); c.fill(ell(ix - 6, 314.6, 3.1, 2.9), (255, 255, 255), 0, 1, w); c.fill(ell(ix + 6, 325.5, 1.6, 1.3), hx("#e8f8ff"), .2, .9, w)
        c.stroke(M([(260.5, 316), (264.5, 325), (271.5, 331.8), (281, 336.2), (293, 337.6), (306, 335.8), (317, 332.6)]), [3.5, 2.4, 1.8, 1.3, 1.0, .7, .3], hx("#4a261c"), .2)
        top = curvy([(263, 317), (270, 312.5), (279, 310), (290, 308.8), (302, 311), (310, 317.5), (316, 326), (319.5, 333), (323, 331), (319, 322), (313, 315.5), (305.5, 309.2), (297, 305.6), (287, 304.2), (277, 305), (269, 307), (262.5, 310), (259, 314)], 8); c.fill(M(top), hx("#241410"))
        for q, wd in (([(268, 311), (258, 314), (248.5, 313.5)], [6, 4, .2]), ([(273, 307), (264, 308.5), (257, 306.5)], [3.6, 2.4, .2]), ([(281, 305), (273, 304.5), (267, 302)], [2.2, 1.4, .2]), ([(267, 326.5), (260, 330)], [1.5, .2])): c.stroke(M(q), wd, hx("#241410"))
        c.stroke(M([(266, 300.5), (277, 296.3), (291, 294.8), (305, 298.4), (315, 306.5), (321, 317)]), [.3, 1.4, 1.8, 1.6, 1.0, .2], hx("#7c382b"), .25, .95)
        # brow: flat and high, so that the look stays friendly from above
        M = lambda q: M0([(x, y - 4 - 7*sst(285, 328, x) + 3*sst(275, 249, x) + 1.5*math.exp(-((x - 276)/14)**2)) for x, y in q])
        br = curvy([(249, 283.5), (257, 277.5), (266, 273.8), (276, 272.4), (290, 274), (304, 277.4), (316, 281.4), (323.5, 286.5), (328, 294), (323, 295.2), (312, 292.2), (300, 288.4), (287, 284), (275, 281.2), (264, 281), (256, 282.5)], 8); c.fill(M(br), hx("#7c3f26"), .35)
        b = c.mask([M(br)]); c.stroke(M([(256, 281), (275, 280), (300, 287), (322, 294)]), [1, 2.2, 2.6, 1.5], hx("#54271a"), .7, .8, b)
        for k in range(9): x = 268 + 6.4*k; y = 278.2 + .015*max(0, x-280)**1.55; c.stroke(M([(x + 5, y + 3.5), (x, y - 1), (x - 6, y - 3.6)]), [.3, .9, .2], hx("#a05a38"), .15, .7, b)
    # lips
    U = [(312.5, 421.8), (322, 420.2), (332, 416), (341, 413.4), (347, 414.4), (352.5, 416.2), (358, 414.4), (364, 413.4), (373, 416), (383, 420.2), (392.5, 421.8), (384, 424.6), (373, 425), (362, 424.2), (352.5, 426.8), (343, 424.2), (332, 425), (321, 424.6)]
    Lw = [(318, 424), (332, 424.6), (343, 423.8), (352.5, 426.4), (362, 423.8), (373, 424.6), (387, 424), (381, 433), (371.5, 440.4), (361, 443.8), (352.5, 444.6), (344, 443.8), (333.5, 440.4), (324, 433)]
    full = lambda q: [(x, 424 + (y - 424)*(1.22 if y > 424 else 1.15)) for x, y in q]; U, Lw = full(U), full(Lw)      # fuller lips
    c.fill(ell(352.5, 451.5, 19, 4), hx("#cf8b70"), 2.4, .8); c.fill(U, hx("#c2604f"), .3); c.fill(Lw, hx("#df7f6a"), .3); l = c.mask([Lw])
    c.fill([(318, 424), (387, 424), (376, 429), (352, 430.5), (330, 429)], hx("#c96553"), 1.4, .7, l); c.fill(ell(352.5, 446.5, 20, 3.2), hx("#c4664f"), 1.6, .6, l)
    c.fill(ell(344, 434, 7, 2), hx("#fcc4ae"), .8, .95, l); c.fill(ell(361, 433.8, 6, 1.8), hx("#fcc4ae"), .8, .85, l)
    c.fill([(335, 418), (341, 415.3), (352.5, 418), (364, 415.3), (370, 418), (352.5, 421)], hx("#d47a66"), 1, .7); c.stroke([(338, 413), (343, 411.4), (352.5, 414.2), (362, 411.4), (367, 413)], [.3, 1.3, 1.4, 1.3, .3], hx("#fbe3ca"), .5, .8)
    c.stroke([(311, 421), (320, 424), (332, 425), (343, 424), (352.5, 426.8), (362, 424), (373, 425), (385, 424), (394, 421)], [2.0, 1.5, 1.2, 1.4, 1.7, 1.4, 1.2, 1.5, 2.0], hx("#5e1c17"), .2)
    # hair under the locks: brown roots with a soft edge
    edge = [(225, 262), (240, 240), (255, 222), (275, 207), (300, 199), (325, 196), (345, 197.5), (372, 199), (385, 198), (405, 196.5), (425, 199.5), (445, 211), (460, 228), (470, 245), (480, 262)]
    c.fill([(225, 150)] + [(x, y + 7) for x, y in edge] + [(480, 150)], hx("#d08d70"), 4.5, .75); c.fill([(225, 150)] + edge + [(480, 150)], hx("#7c2c1a"), .9)
    rnd = random.Random(3); root = 374
    for k in range(60):
        x = 228 + 250*k/59; y = float(np.interp(x, [e[0] for e in edge], [e[1] for e in edge])); a = (root + (x - root)*.25, 152); b = (root + (x - root)*.72, 152 + (y-152)*.45)
        c.stroke([a, b, (x, y + rnd.uniform(-3, 3))], [1.4, rnd.uniform(1.2, 3), .3], hx(rnd.choice(["#5e2015", "#6f2718", "#a3442a", "#b65532"])), .3, .8)
    # onto the unrolled face
    x0, y0, w, h = ISL["face"]; pad = 8; X = (np.arange(-pad, w + pad) + .5) / w; Y = (np.arange(-pad, h + pad) + .5) / h
    u = s2u(np.clip(X, 0, 1)); P = PTOP + (PBOT - PTOP) * np.clip(Y, 0, 1); W = np.array([smooth(WID, p) for p in P]); xx = 352 + np.clip(u, -1, 1)[None, :] * W[:, None]; yy = np.repeat(P[:, None], len(X), 1)
    src = np.asarray(c.im.filter(ImageFilter.GaussianBlur(1.0)), float); fx, fy = (xx - 225) * 6 - .5, (yy - 150) * 6 - .5; ix, iy = np.clip(fx.astype(int), 0, src.shape[1]-2), np.clip(fy.astype(int), 0, src.shape[0]-2); a, b = np.clip(fx-ix, 0, 1)[..., None], np.clip(fy-iy, 0, 1)[..., None]
    out = src[iy, ix]*(1-a)*(1-b) + src[iy, ix+1]*a*(1-b) + src[iy+1, ix]*(1-a)*b + src[iy+1, ix+1]*a*b
    side = np.clip((np.abs(u) - .97) / .2, 0, 1)[None, :, None] * np.clip((P - 235) / 60, 0, 1)[:, None, None]; out = out * (1 - side * .5) + np.array(SHADOW) * side * .5
    return out, (x0 - pad, y0 - pad)

def paint_hair(w, h, seed, strands, ends=True, S=4):
    """Clean painted strands running down; darker at the edges, roots and tip, one light sweep."""
    r = random.Random(seed); pad = 8; c = Canvas((-pad, -pad, w + pad, h + pad), S, H["base"]); W, Ht = w, h
    way = lambda x, y, ph: x + min(.03*W, 2.5)*math.sin(y/Ht*4 + ph)
    if ends:
        c.fill([(-9, -9), (W*.20, -9), (W*.14, Ht*.5), (W*.24, Ht+9), (-9, Ht+9)], H["mid"], W*.03, .9); c.fill([(W+9, -9), (W*.74, -9), (W*.82, Ht*.5), (W*.70, Ht+9), (W+9, Ht+9)], H["mid"], W*.03, .95)
        c.fill([(W+9, -9), (W*.91, -9), (W*.93, Ht*.5), (W*.88, Ht+9), (W+9, Ht+9)], H["shade"], W*.02, .9); c.fill([(-9, -9), (W*.05, -9), (W*.05, Ht+9), (-9, Ht+9)], H["shade"], W*.02, .8)
    for k in range(strands):            # broad tapered bands
        x = W*(((k*7) % strands) + r.uniform(.2, .8))/strands; y0 = Ht*r.uniform(-.15, .55); L = Ht*r.uniform(.45, .85); ph = r.uniform(0, 6); wd = min(W, 150)*r.uniform(.09, .24); col = r.choice([H["light"], H["light"], H["light"], H["mid"], H["mid"], H["shade"]])
        c.stroke([(way(x, y0 + L*t, ph), y0 + L*t) for t in (0, .25, .5, .75, 1)], [.2, wd*.8, wd, wd*.6, .1], col, .35, .9)
    for k in range(max(3, strands // 5)):       # shine
        x = W*r.uniform(.28, .66); y0 = Ht*r.choice([.12, .2, .5]) + Ht*r.uniform(-.04, .04); L = Ht*r.uniform(.12, .24); c.stroke([(way(x, y0 + L*t, 1), y0 + L*t) for t in (0, .5, 1)], [.2, min(W, 150)*r.uniform(.05, .1), .2], H["shine"], .4, .95)
    for k in range(strands // 4):       # dark lines between strands
        x = W*(k + r.uniform(.2, .8))/max(1, strands // 4); y0 = Ht*r.uniform(-.05, .45); L = Ht*r.uniform(.3, .6); ph = r.uniform(0, 6); c.stroke([(way(x, y0 + L*t, ph), y0 + L*t) for t in (0, .3, .6, 1)], [.1, min(W, 130)*.011, min(W, 130)*.013, .1], r.choice([H["deep"], H["line"], H["deep"]]), .2, .85)
    if ends: c.fill([(-9, Ht*.86), (W*.5, Ht*.93), (W+9, Ht*.86), (W+9, Ht+9), (-9, Ht+9)], H["shade"], Ht*.03, .75); c.fill([(-9, -9), (W+9, -9), (W+9, Ht*.015), (-9, Ht*.03)], H["shade"], Ht*.02, .8)
    return c

def main():
    A = np.zeros((1024, 1024, 3)) + np.array(H["mid"]); f, (x, y) = paint_face(); A[max(y, 0):y+f.shape[0], max(x, 0):x+f.shape[1]] = f[max(-y, 0):, max(-x, 0):]
    def put(name, im, pad):
        x, y, w, h = ISL[name]; im = im.resize((w + 2*pad, h + 2*pad), Image.LANCZOS); a = np.asarray(im, float); X0, Y0 = max(x-pad, 0), max(y-pad, 0); X1, Y1 = min(x+w+pad, 1024), min(y+h+pad, 1024); A[Y0:Y1, X0:X1] = a[Y0-(y-pad):Y1-(y-pad), X0-(x-pad):X1-(x-pad)]
    for i in range(6): put(f"lock{i}", paint_hair(108, 490, 11 + i, 13).im, 8)
    c = paint_hair(388, 216, 40, 44, False); c.fill([(-9, 150), (402, 150), (402, 230), (-9, 230)], H["shade"], 26, .7); c.fill([(-9, -9), (402, -9), (402, 4), (-9, 4)], H["mid"], 6, .8); put("mantle", c.im, 8)
    c = Canvas((-8, -8, 92, 92), 4, hx("#742a1a")); r = random.Random(5)
    for k in range(14): x = r.uniform(0, 84); c.stroke([(x, -8), (x + 3, 40), (x, 94)], [2, r.uniform(2, 6), 2], hx(r.choice(["#5a2014", "#91391f", "#672416", "#9d4527"])), .8, .8)
    put("dark", c.im, 8)
    # neck: jaw shadow on top, plain skin at the seam
    c = Canvas((-8, -8, 228, 108), 4, BASE); c.fill([(-9, -9), (232, -9), (232, 40), (160, 47), (110, 58), (60, 47), (-9, 40)], hx("#b9705a"), 5, .92); c.fill([(-9, -9), (20, -9), (38, 60), (30, 110), (-9, 110)], SHADOW, 9, .7); c.fill([(232, -9), (200, -9), (182, 60), (190, 110), (232, 110)], SHADOW, 9, .7)
    c.fill([(-9, 96), (232, 96), (232, 110), (-9, 110)], BASE, 3, 1); put("neck", c.im, 8)
    c = Canvas((-8, -8, 128, 158), 4, BASE); c.fill(ell(60, 72, 34, 46), hx("#c9775f"), 5, .85); c.stroke([(84, 20), (100, 52), (92, 92), (66, 122)], [2, 7, 7, 2], LIGHT, 2, .8); c.fill(ell(50, 84, 15, 20), hx("#a5553f"), 4, .7); put("ear", c.im, 8)
    # gold band: rails and grooves (drawn along the length)
    G = dict(line=hx("#6d431c"), dark=hx("#9c6a2c"), base=hx("#c99a4b"), light=hx("#f0cf7f"), shine=hx("#fff0b8")); c = Canvas((-8, -8, 396, 76), 4, G["base"])
    for a, b, col, bl in ((-9, 13, G["light"], 1.5), (17, 30, G["dark"], 2), (30, 47, G["light"], 3), (53, 80, G["base"], 1), (63, 80, G["dark"], 2)): c.fill([(-9, a), (402, a), (402, b), (-9, b)], col, bl, .9)
    for yy in (15.5, 50): c.fill([(-9, yy - 1.4), (402, yy - 1.4), (402, yy + 1.4), (-9, yy + 1.4)], G["line"], .3)
    for yy in (3, 65): c.fill([(-9, yy - 1), (402, yy - 1), (402, yy + 1), (-9, yy + 1)], G["dark"], .8, .8)
    for xx in (52, 150, 245, 330): c.fill([(xx - 9, -9), (xx + 9, -9), (xx + 1, 80), (xx - 17, 80)], G["shine"], 4, .55)
    put("band", c.im, 8)
    c = Canvas((-8, -8, 92, 92), 4, hx("#2d8fe0")); q = [(42, 2), (82, 42), (42, 82), (2, 42)]; F = [("#7fd0ff", q[0], q[3]), ("#3fa2ee", q[0], q[1]), ("#1a5fc0", q[3], q[2]), ("#1248a0", q[1], q[2])]
    big = lambda p: (42 + (p[0]-42)*1.5, 42 + (p[1]-42)*1.5)
    for col, a, b in F: c.fill([(42, 42), big(a), big(b)], hx(col))
    c.fill([(42, 18), (49, 38), (66, 42), (49, 47), (42, 66), (35, 47), (18, 42), (35, 38)], hx("#a8e6ff"), 1.2, .95); c.fill([(40, 14), (22, 36), (38, 33)], hx("#e6f8ff"), .8, .9); put("gem", c.im, 8)
    Image.fromarray(np.clip(A, 0, 255).round().astype(np.uint8)).save(os.path.join(HERE, "mage_head.png")); g = Image.new("RGB", (1024, 1024)); x, y, w, h = ISL["gem"]; ImageDraw.Draw(g).rectangle((x - 6, y - 6, x + w + 5, y + h + 5), fill=(255, 255, 255)); g.save(os.path.join(HERE, "mage_head_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
