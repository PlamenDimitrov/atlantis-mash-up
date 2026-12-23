"""Paints medic_head.png and medic_head_glow.png (plain Python with Pillow and numpy). Everything is drawn, nothing is copied from the picture."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK = dict(l.split()[:2] for l in open(os.path.join(HERE, "skin.txt")) if l.strip()); BASE, SHADOW, LIGHT = hx(SK["base"]), hx(SK["shadow"]), hx(SK["light"])
H = dict(line=hx("#08080b"), deep=hx("#101014"), shade=hx("#17171c"), mid=hx("#1f2026"), base=hx("#282a31"), light=hx("#3a3d47"), shine=hx("#666b78"))      # black hair
sk = lambda c: tuple(round(a * b / d) for a, b, d in zip(hx(c), BASE, hx("#f0c3a2")))        # the Mage's skin tones moved to her darker skin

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
    # traced from game/inspiring images/medic/medic face.webp, the front view enlarged 7 times (middle of the face at x = 776)
    T = lambda q, s=-1: [(352.5 - s*(x - 776)*.18, 320 + (y - 790)*.185) for x, y in q]      # s = 1: mirrored to the other side
    E = lambda x, y, rx, ry, s=-1: T(ell(x, y, rx, ry), s)
    c.fill(E(776, 420, 330, 230), LIGHT, 18, .7); c.fill(E(776, 1590, 150, 70), LIGHT, 7, .7)
    for s in (-1, 1):
        c.fill(T([(60, 60), (260, 100), (190, 600), (165, 1000), (260, 1300), (480, 1560), (700, 1720), (60, 1720)], s), SHADOW, 8, .5)
        c.fill(E(330, 1075, 165, 125, s), hx("#ee7f6c"), 11, .72); c.fill(E(520, 960, 110, 40, s), LIGHT, 5, .7)
        c.fill(T([(200, 640), (330, 545), (560, 575), (690, 610), (705, 760), (620, 830), (560, 680), (420, 610), (290, 650)], s), hx("#c4704f"), 4.5, .7)      # shadow under the brow
        c.fill(T([(690, 640), (722, 700), (715, 980), (660, 1100), (670, 960), (680, 800)], s), hx("#d98f70"), 3.5, .6)
        for x, y, r in ((262, 992, 19), (296, 1004, 11)): c.fill(E(x, y, r, r*.75, s), hx("#ffd9c8"), .5, .9)
    # nose
    c.fill(E(776, 890, 30, 130), hx("#fcdcc0"), 2.5, .8); c.fill(E(776, 1110, 112, 85), hx("#e08d74"), 4, .8); c.fill(E(776, 1080, 40, 24), hx("#fdd3bd"), 1.6, .95)
    c.fill(T([(648, 1140), (662, 1182), (720, 1206), (776, 1236), (832, 1206), (890, 1182), (904, 1140), (850, 1162), (776, 1172), (702, 1162)]), hx("#b5634d"), 1.5, .85)
    for s in (-1, 1):
        c.stroke(T([(662, 1085), (643, 1130), (656, 1178), (692, 1196)], s), [.4, 1.5, 1.7, .4], hx("#9b4d3c"), .4, .85); c.stroke(T([(688, 1168), (714, 1158), (740, 1182)], s), [1.4, 3.6, .8], hx("#5a231d"), .3)
    LASH = hx("#1d1214"); T0 = T; Big = lambda q, s=-1: T0([(440 + (x - 440)*1.07, 790 + (y - 790)*1.1) for x, y in q], s)      # the eyes a little larger, for the camera high above
    for s in (-1, 1):
        T = Big
        white = T(curvy([(605, 868), (588, 800), (562, 742), (520, 700), (460, 676), (400, 672), (340, 690), (295, 730), (268, 778), (266, 806), (286, 846), (330, 878), (390, 896), (450, 902), (520, 895), (572, 880)], 8), s)
        c.fill(T(curvy([(290, 660), (340, 630), (420, 628), (500, 656), (552, 700), (586, 748), (600, 820), (560, 750), (500, 700), (400, 672), (320, 690)], 8), s), hx("#e58c7e"), .6, .95)      # the lid
        c.fill(white, hx("#f5f1f0")); w = c.mask([white]); X, Y = T([(440, 788)], s)[0]
        c.fill(T([(250, 640), (620, 640), (605, 860), (570, 775), (500, 722), (400, 706), (300, 745), (262, 800)], s), hx("#a596a5"), 1.0, .7, w)
        for r, col in ((21.2, "#124a60"), (19.4, "#2389a0"), (16.6, "#37a9b8")): c.fill(ell(X, Y, r*.97, r), hx(col), .4, 1, w)
        c.fill(ell(X, Y + 10, 12.5, 7.5), hx("#7fe0dc"), 2.4, .95, w); c.fill(ell(X, Y - 13, 18, 9), hx("#123448"), 2.6, .9, w)
        for k in range(22): g = 2*math.pi*k/22; c.stroke([(X + 11*math.cos(g), Y + 11*math.sin(g)), (X + 16*math.cos(g), Y + 16*math.sin(g))], [.9, .2], hx("#b5f3ea") if math.sin(g) > .1 else hx("#1b6c84"), .3, .55, w)
        c.fill(ell(X, Y - 2.5, 9.2, 10), hx("#0c1722"), .4, 1, w)
        c.fill(ell(X - 7.6, Y - 8.2, 3.7, 4.1), (255, 255, 255), .3, 1, w); c.fill(ell(X + 7.8, Y - 7.8, 2.1, 2.4), hx("#dff4fa"), .3, .95, w)
        c.fill(T([(607, 872), (603, 815), (582, 742), (532, 688), (470, 661), (400, 652), (340, 655), (277, 650), (300, 672), (270, 684), (212, 678), (238, 706), (172, 722), (200, 758), (252, 782), (262, 812), (274, 778), (300, 736), (344, 700), (400, 682), (460, 686), (516, 708), (556, 748), (584, 804)], s), LASH, .15)
        c.stroke(T([(262, 795), (288, 850), (332, 884), (392, 902), (452, 907), (520, 899), (580, 880)], s), [2.4, 2.0, 1.6, 1.2, .9, .7, .3], hx("#4a221d"), .2)
        for q in (((272, 832), (244, 842)), ((292, 858), (268, 876)), ((322, 880), (306, 902))): c.stroke(T(q, s), [1.7, .3], LASH, .2)
        c.stroke(T([(296, 655), (340, 632), (420, 630), (500, 657), (552, 700), (582, 742)], s), [.4, 1.3, 1.6, 1.5, 1.2, .3], hx("#9c4650"), .3, .9)
        T = T0; brow = curvy([(170, 540), (215, 498), (330, 456), (450, 461), (588, 494), (612, 508), (628, 562), (608, 569), (540, 549), (430, 512), (330, 499), (230, 520)], 8)
        c.fill(T(brow, s), hx("#1c171c"), .3); c.stroke(T([(240, 502), (330, 472), (450, 477), (590, 512)], s), [.5, 1.6, 1.8, .6], hx("#443d44"), .6, .8)
    # lips, with a small smile
    U = T([(560, 1335), (640, 1320), (700, 1296), (740, 1297), (776, 1310), (812, 1297), (852, 1296), (912, 1320), (992, 1335), (902, 1354), (838, 1361), (776, 1374), (714, 1361), (650, 1354)])
    Lw = T([(580, 1343), (650, 1352), (714, 1360), (776, 1373), (838, 1360), (902, 1352), (972, 1343), (935, 1408), (872, 1458), (776, 1475), (680, 1458), (617, 1408)])
    c.fill(E(776, 1500, 105, 22), hx("#cf8463"), 2.5, .8); c.fill(Lw, hx("#e25f60"), .3); l = c.mask([Lw]); c.fill(E(776, 1472, 180, 26), hx("#bd4549"), 2, .85, l); c.fill(E(776, 1408, 80, 19), hx("#f7aaa2"), 1.4, .95, l)
    c.fill(U, hx("#c4454a"), .3)
    c.stroke(T([(528, 1322), (562, 1338), (650, 1353), (714, 1361), (776, 1374), (838, 1361), (902, 1353), (990, 1338), (1024, 1322)]), [.5, 2.0, 1.5, 1.5, 1.7, 1.5, 1.5, 2.0, .5], hx("#742326"), .2)
    # hair under the locks: brown roots with a soft edge
    edge = [(225, 262), (240, 240), (255, 222), (275, 207), (300, 199), (325, 196), (345, 197.5), (372, 199), (385, 198), (405, 196.5), (425, 199.5), (445, 211), (460, 228), (470, 245), (480, 262)]
    c.fill([(225, 150)] + [(x, y + 7) for x, y in edge] + [(480, 150)], sk("#a8705a"), 4.5, .75); c.fill([(225, 150)] + edge + [(480, 150)], hx("#141418"), .9)
    rnd = random.Random(3); root = 374
    for k in range(60):
        x = 228 + 250*k/59; y = float(np.interp(x, [e[0] for e in edge], [e[1] for e in edge])); a = (root + (x - root)*.25, 152); b = (root + (x - root)*.72, 152 + (y-152)*.45)
        c.stroke([a, b, (x, y + rnd.uniform(-3, 3))], [1.4, rnd.uniform(1.2, 3), .3], hx(rnd.choice(["#0c0c10", "#17171c", "#26272e", "#33353e"])), .3, .8)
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
    for i in range(4): put(f"lock{i}", paint_hair(108, 490, 11 + i, 13).im, 8)
    c = paint_hair(388, 216, 40, 44, False); c.fill([(-9, 150), (402, 150), (402, 230), (-9, 230)], H["shade"], 26, .7); c.fill([(-9, -9), (402, -9), (402, 4), (-9, 4)], H["mid"], 6, .8); put("mantle", c.im, 8)
    c = Canvas((-8, -8, 92, 92), 4, hx("#17171b")); r = random.Random(5)
    for k in range(14): x = r.uniform(0, 84); c.stroke([(x, -8), (x + 3, 40), (x, 94)], [2, r.uniform(2, 6), 2], hx(r.choice(["#0e0e12", "#24252b", "#131317", "#2b2d34"])), .8, .8)
    put("dark", c.im, 8)
    # neck: jaw shadow on top, plain skin at the seam
    c = Canvas((-8, -8, 228, 108), 4, BASE); c.fill([(-9, -9), (232, -9), (232, 40), (160, 47), (110, 58), (60, 47), (-9, 40)], sk("#b9705a"), 5, .92); c.fill([(-9, -9), (20, -9), (38, 60), (30, 110), (-9, 110)], SHADOW, 9, .7); c.fill([(232, -9), (200, -9), (182, 60), (190, 110), (232, 110)], SHADOW, 9, .7)
    c.fill([(-9, 96), (232, 96), (232, 110), (-9, 110)], BASE, 3, 1); put("neck", c.im, 8)
    # gold band: rails and grooves (drawn along the length)
    G = dict(line=hx("#4a2c14"), dark=hx("#8a5a2a"), base=hx("#b98947"), light=hx("#e6bd74"), shine=hx("#ffe9b0")); c = Canvas((-8, -8, 396, 76), 4, G["base"])
    for a, b, col, bl in ((-9, 13, G["light"], 1.5), (17, 30, G["dark"], 2), (30, 47, G["light"], 3), (53, 80, G["base"], 1), (63, 80, G["dark"], 2)): c.fill([(-9, a), (402, a), (402, b), (-9, b)], col, bl, .9)
    for yy in (15.5, 50): c.fill([(-9, yy - 1.4), (402, yy - 1.4), (402, yy + 1.4), (-9, yy + 1.4)], G["line"], .3)
    for yy in (3, 65): c.fill([(-9, yy - 1), (402, yy - 1), (402, yy + 1), (-9, yy + 1)], G["dark"], .8, .8)
    for xx in (52, 150, 245, 330): c.fill([(xx - 9, -9), (xx + 9, -9), (xx + 1, 80), (xx - 17, 80)], G["shine"], 4, .55)
    put("band", c.im, 8)
    c = Canvas((-8, -8, 92, 92), 4, hx("#a8804f")); q = [(42, 2), (82, 42), (42, 82), (2, 42)]; F = [("#dcb57c", q[0], q[3]), ("#c09660", q[0], q[1]), ("#7d5830", q[3], q[2]), ("#6b4a28", q[1], q[2])]
    big = lambda p: (42 + (p[0]-42)*1.5, 42 + (p[1]-42)*1.5)
    for col, a, b in F: c.fill([(42, 42), big(a), big(b)], hx(col))
    c.fill([(40, 14), (22, 36), (38, 33)], hx("#f5dfb8"), .8, .95); c.fill([(42, 24), (50, 42), (42, 60), (34, 42)], hx("#e2c08c"), 2, .5); put("gem", c.im, 8)
    # braid: plump lobes left and right down to .8, gold bead, tail
    c = Canvas((-8, -8, 116, 498), 4, H["deep"]); n = 8; hh = 490 * .78 / n
    for k in range(-1, n + 1):
        for s in (-1, 1):
            y = (k + (.5 if s > 0 else 0)) * hh; X = lambda x: 54 + s * x
            lobe = [(X(-6), y + hh * .95), (X(8), y + hh * .45), (X(34), y + hh * .02), (X(64), y - hh * .08), (X(64), y + hh * .62), (X(40), y + hh * .78), (X(14), y + hh * 1.12)]
            c.fill(curvy(lobe, 8), H["line"], 0); inn = [(54 + s * 30 + (x - 54 - s * 30) * .9, y + hh * .5 + (v - y - hh * .5) * .84) for x, v in lobe]; c.fill(curvy(inn, 8), H["base"], .5)
            c.stroke([(X(6), y + hh * .72), (X(26), y + hh * .3), (X(48), y + hh * .16)], [2, 9, 3], H["light"], 1.2, .95); c.stroke([(X(16), y + hh * .44), (X(28), y + hh * .28), (X(40), y + hh * .2)], [.5, 3.4, .5], H["shine"], .7, .9)
            c.stroke([(X(4), y + hh * .95), (X(26), y + hh * .56), (X(52), y + hh * .42)], [1, 1.8, .6], H["deep"], .3, .9); c.fill([(X(46), y), (X(64), y - 4), (X(64), y + hh * .6), (X(48), y + hh * .6)], H["shade"], 3, .7)
    t = paint_hair(108, 120, 77, 12).im; y0 = 490 * .8; c.im.paste(t, (0, round(y0 * 4)))
    Gd = dict(line=hx("#4a2c14"), dark=hx("#8a5a2a"), base=hx("#b98947"), light=hx("#e6bd74"), shine=hx("#ffe9b0"))
    c.fill([(-9, 374), (117, 374), (117, 404), (-9, 404)], Gd["line"]); c.fill([(-9, 377), (117, 377), (117, 401), (-9, 401)], Gd["base"]); c.fill([(-9, 379), (117, 379), (117, 386), (-9, 386)], Gd["light"], 1); c.fill([(-9, 394), (117, 394), (117, 401), (-9, 401)], Gd["dark"], 1); c.fill([(36, 376), (50, 376), (50, 402), (36, 402)], Gd["shine"], 3, .7); put("braid", c.im, 8)
    # headphones: leather band (length down), gold holder, cup side (cushion, gold ring, teal shell), teal disc
    LE = dict(line=hx("#2e1a13"), dark=hx("#5a3727"), base=hx("#7f5442"), light=hx("#a5745c"))
    c = Canvas((-8, -8, 58, 196), 4, LE["base"]); c.fill([(14, -9), (30, -9), (30, 200), (14, 200)], LE["light"], 5, .8); c.fill([(-9, 120), (60, 120), (60, 200), (-9, 200)], LE["dark"], 20, .6)
    for a, b in ((-9, 3), (47, 60)): c.fill([(a, -9), (b, -9), (b, 200), (a, 200)], LE["dark"], .5)
    for x in (4, 46): c.stroke([(x, -9), (x, 90), (x, 200)], [1.4] * 3, LE["line"], .2)
    for x in (8, 42):
        for y in range(-4, 196, 9): c.fill([(x - .8, y), (x + .8, y), (x + .8, y + 5), (x - .8, y + 5)], hx("#c89a74"), .2, .9)
    c.fill([(-9, 176), (60, 176), (60, 200), (-9, 200)], Gd["base"]); c.fill([(-9, 174), (60, 174), (60, 176.6), (-9, 176.6)], Gd["line"]); c.fill([(-9, 179), (60, 179), (60, 183), (-9, 183)], Gd["light"], .6); put("strap", c.im, 8)
    c = Canvas((-8, -8, 62, 98), 4, Gd["base"]); c.fill([(8, -9), (26, -9), (26, 99), (8, 99)], Gd["light"], 4, .9); c.fill([(38, -9), (63, -9), (63, 99), (38, 99)], Gd["dark"], 4, .8)
    for y in (30, 44): c.fill([(-9, y), (63, y), (63, y + 2.4), (-9, y + 2.4)], Gd["line"], .3)
    c.fill(ell(27, 15, 6, 6), Gd["line"]); c.fill(ell(27, 15, 4.6, 4.6), Gd["light"]); put("yoke", c.im, 8)
    c = Canvas((-8, -8, 116, 208), 4, hx("#33251f")); r = random.Random(4)
    c.fill([(-9, 14), (117, 14), (117, 44), (-9, 44)], hx("#54423a"), 8, .9)
    for x in range(-4, 116, 9): c.stroke([(x, -8), (x + 2, 40), (x, 88)], [1, 2, 1], hx("#1f1512"), .5, .8)
    c.fill([(-9, 88), (117, 88), (117, 122), (-9, 122)], Gd["line"]); c.fill([(-9, 91), (117, 91), (117, 119), (-9, 119)], Gd["base"]); c.fill([(-9, 94), (117, 94), (117, 102), (-9, 102)], Gd["light"], 1.2); c.fill([(-9, 112), (117, 112), (117, 119), (-9, 119)], Gd["dark"], 1.2)
    c.fill([(-9, 123), (117, 123), (117, 209), (-9, 209)], hx("#7f5442")); c.fill([(-9, 123), (117, 123), (117, 140), (-9, 140)], hx("#4f3024"), 5, .9); c.fill([(-9, 176), (117, 176), (117, 209), (-9, 209)], hx("#a5745c"), 6, .9)
    # light from above: the ring starts at the bottom (0 and 1), the middle of the strip is the top
    c.fill([(-9, 123), (20, 123), (20, 209), (-9, 209)], hx("#5a3727"), 10, .7); c.fill([(88, 123), (117, 123), (117, 209), (88, 209)], hx("#5a3727"), 10, .7); put("side", c.im, 8)
    c = Canvas((-8, -8, 116, 116), 4, hx("#7f5442")); c.fill(ell(54, 54, 55, 55), hx("#a5745c"), 1); c.fill(ell(54, 58, 50, 50), hx("#7f5442"), 2); c.fill(ell(54, 54, 37, 37), hx("#4f3024")); c.fill(ell(54, 54, 35, 35), hx("#8f6049")); c.fill(ell(50, 44, 26, 18), hx("#b98a6c"), 7, .8); c.fill(ell(56, 74, 26, 12), hx("#6b4535"), 6, .8)
    c.stroke([(26, 30), (40, 18), (58, 14), (74, 18)], [.5, 4, 4, .5], hx("#d2a988"), 1, .9)
    for q in ([(70, 66), (78, 60), (80, 50)], [(40, 78), (48, 84), (58, 84)], [(84, 78), (90, 70), (92, 62)]): c.stroke(q, [.5, 2.4, .4], hx("#a77a4c"), .5, .8)
    put("cup", c.im, 8)
    c = Canvas((-8, -8, 116, 68), 4, Gd["base"]); c.fill([(-9, 8), (117, 20), (117, 30), (-9, 26)], Gd["light"], 2); c.fill([(-9, 44), (117, 44), (117, 70), (-9, 70)], Gd["dark"], 3, .9); c.stroke([(0, 30), (50, 34), (108, 30)], [2.5, 2.5, 1], Gd["line"], .3, .9); put("leaf", c.im, 8)
    Image.fromarray(np.clip(A, 0, 255).round().astype(np.uint8)).save(os.path.join(HERE, "medic_head.png")); g = Image.new("RGB", (1024, 1024)); x, y, w, h = ISL["gem"]; ImageDraw.Draw(g).rectangle((x - 6, y - 6, x + w + 5, y + h + 5), fill=(0, 0, 0)); g.save(os.path.join(HERE, "medic_head_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
