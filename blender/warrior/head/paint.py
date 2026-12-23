"""Paints warrior_head.png and its (black) glow. Face in picture pixels (front view), hair in island pixels. Canvas code from the Mage."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
SK = dict(l.split()[:2] for l in open(os.path.join(HERE, "skin.txt")) if l.strip()); BASE, SHADOW, LIGHT = hx(SK["base"]), hx(SK["shadow"]), hx(SK["light"]); DEEP = hx("#93593f")
H = dict(line=hx("#2c1911"), deep=hx("#40271a"), shade=hx("#553424"), mid=hx("#664030"), base=hx("#765039"), light=hx("#8d6448"), shine=hx("#a88062")); BD = dict(line=hx("#301b12"), shade=hx("#4d2f20"), base=hx("#68432e"), light=hx("#835a40"))
class Canvas:
    def __init__(c, box, S, bg): c.b, c.S = box, S; c.im = Image.new("RGB", (round((box[2]-box[0])*S), round((box[3]-box[1])*S)), bg)
    def px(c, p): return ((p[0]-c.b[0])*c.S, (p[1]-c.b[1])*c.S)
    def mask(c, polys, blur=0, alpha=1.0):
        m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m)
        for q in polys: d.polygon([c.px(p) for p in q], fill=round(255*alpha))
        return m.filter(ImageFilter.GaussianBlur((blur or .35)*c.S))
    def fill(c, poly, col, blur=0, alpha=1.0, clip=None):
        m = c.mask([poly], blur, alpha)
        if clip is not None: m = Image.fromarray((np.asarray(m, float)*np.asarray(clip, float)/255).astype(np.uint8))
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
    def stroke(c, pts, widths, col, blur=0, alpha=1.0, clip=None):
        q = catmull([(*p, w) for p, w in zip(pts, widths)], 10*len(pts)); L, R = [], []
        for i, (x, y, w) in enumerate(q): t = q[min(i+1, len(q)-1)][:2] - q[max(i-1, 0)][:2]; t = t/(np.linalg.norm(t) + 1e-9); L.append((x - t[1]*w/2, y + t[0]*w/2)); R.append((x + t[1]*w/2, y - t[0]*w/2))
        c.fill(L + R[::-1], col, blur, alpha, clip)
def ell(x, y, rx, ry, n=40): return [(x + rx*math.cos(2*math.pi*i/n), y + ry*math.sin(2*math.pi*i/n)) for i in range(n)]
def paint_face():
    c = Canvas((-250, 120, 250, 655), 4, BASE); mir = lambda q: [(-x, y) for x, y in q]
    c.fill(ell(0, 243, 72, 30), LIGHT, 9, .85); c.fill(ell(-8, 236, 30, 13), hx("#f6d5b0"), 7, .7)
    for M in (lambda q: q, mir):
        c.fill(M([(96, 180), (260, 180), (260, 420), (140, 420), (118, 330), (112, 270)]), SHADOW, 9, .45); c.fill(M([(140, 180), (260, 180), (260, 500), (152, 440)]), DEEP, 9, .3)        # temple plane
        c.fill(ell(M([(96, 0)])[0][0], 392, 40, 30), SHADOW, 5, .85); c.fill(ell(M([(96, 0)])[0][0], 386, 35, 26), hx("#e39a75"), 6, .95); c.fill(ell(M([(92, 0)])[0][0], 376, 19, 11), hx("#f7cda6"), 5, .95); c.fill(ell(M([(88, 0)])[0][0], 372, 6, 3.5), hx("#ffeeda"), 2, .8)                    # cheek bone
        c.fill(M([(16, 300), (60, 312), (112, 312), (118, 334), (100, 352), (66, 362), (40, 356), (22, 335)]), hx("#a4674a"), 4, .85)     # eye socket
        c.fill(M([(18, 318), (26, 345), (48, 372), (54, 404), (44, 418), (34, 390), (15, 345)]), SHADOW, 3.5, .9)          # side of the nose
    c.fill([(-10, 300), (10, 300), (14, 372), (-14, 372)], LIGHT, 4, .85); c.fill(ell(0, 393, 46, 32), hx("#e2956f"), 5, .95); c.fill(ell(-5, 383, 26, 16), hx("#f7c9a2"), 5, .95); c.fill(ell(-8, 380, 8, 5), hx("#fff0de"), 2.2, .9)
    c.fill([(-42, 408), (-20, 405), (20, 405), (42, 408), (30, 422), (0, 428), (-30, 422)], hx("#a5664a"), 2.5, .8)
    for s in (-1, 1): c.fill(ell(s*17, 419, 7, 3), hx("#6b3a2a"), 1.6, .8)
    for s in (-1, 1):
        M = (lambda q: q) if s > 0 else mir; Z = lambda q: M([(68 + (x - 67)*1.2, 343 + (y - 341)*1.22) for x, y in q]); W = Z([(41, 346), (46, 334), (58, 326), (76, 325), (90, 332), (96, 341), (86, 352), (68, 357), (52, 354)]); c.fill(W, hx("#f1eeea")); w = c.mask([W]); ix = s*68
        c.fill(Z([(38, 320), (100, 320), (100, 336), (68, 332), (40, 342)]), hx("#8f8a92"), 1.5, .85, w); c.fill(ell(ix, 343, 18.6, 19.2), hx("#123c52"), 0, 1, w); c.fill(ell(ix, 343.5, 15.8, 16.4), hx("#2a7fa3"), 0, 1, w); c.fill(ell(ix, 351, 11.4, 7.2), hx("#7cc6dc"), 1.8, .95, w); c.fill(ell(ix, 342, 7.8, 8.3), hx("#0c1a26"), 0, 1, w); c.fill(ell(ix - 6, 336.5, 3.8, 3.8), (255, 255, 255), 0, 1, w)
        c.stroke(Z([(39, 348), (46, 333), (59, 325.5), (76, 324.5), (91, 331), (99, 342)]), [1.5, 3.6, 4.6, 4.8, 4.4, 1], hx("#2a1710"), .3); c.stroke(Z([(42, 348), (54, 355), (68, 358), (86, 353), (97, 342)]), [.6, 1.6, 2, 1.8, .8], hx("#6b3a29"), .4)
        B = M([(8, 318), (14, 302), (58, 292), (104, 276), (124, 279), (143, 303), (116, 305), (66, 322), (14, 337)]); c.fill(B, hx("#3a2116")); b = c.mask([B]); c.fill(M([(13, 299), (104, 277), (128, 288), (60, 306), (18, 315)]), hx("#6a432d"), 2, .95, b);
    # beard
    out = [(260, 285), (152, 285), (146, 320), (150, 350), (138, 378), (142, 402), (126, 420), (116, 412), (100, 434), (84, 424), (62, 432), (40, 424), (14, 432)]; BR = out + [(0, 428)] + mir(out)[::-1] + [(-260, 700), (260, 700)]; c.fill(BR, BD["base"]); b = c.mask([BR])
    c.fill([(x, y - 2) for x, y in BR[:13]] + [(x, y + 6) for x, y in BR[12::-1]], BD["shade"], .8, .5, b); r = random.Random(4)
    for M in (lambda q: q, mir):
        for q, col in (([(146, 300), (175, 300), (170, 420), (150, 450)], "light"), ([(120, 430), (148, 440), (140, 500), (112, 520)], "light"), ([(100, 440), (118, 440), (104, 520), (84, 545)], "shade"), ([(60, 505), (100, 480), (92, 560), (46, 600)], "light"), ([(110, 520), (150, 490), (120, 570), (80, 620)], "shade"), ([(0, 545), (40, 560), (20, 645), (0, 660)], "light"), ([(40, 560), (62, 590), (40, 650), (14, 650)], "shade"), ([(4, 432), (44, 432), (84, 462), (70, 470), (30, 452)], "light")): c.fill(M(q), BD[col], 1.0, .75, b)
        for k in range(9):
            x = 8 + 18*k + r.uniform(-3, 3); y = r.uniform(470, 530); L = r.uniform(70, 100); dx = -x*.18; q = [(x, y), (x + dx*.5 + 3, y + L*.5), (x + dx, y + L)]; c.stroke(M(q), [.5, r.uniform(9, 14), .5], BD[["light", "shade"][k % 2]], 1.0, .75, b)
        for k in range(9): y = 290 + k*15; c.stroke(M([(152, y), (190, y + 8), (240, y + 26)]), [.4, r.uniform(3, 6), .5], BD[r.choice(["light", "shade"])], .5, .75, b)
    S1 = [(0, 494), (30, 494), (58, 488), (54, 506), (40, 526), (24, 508), (0, 502)]; c.fill(S1 + mir(S1)[::-1], hx("#c98f6a"), .6); c.fill([(-54, 488), (54, 488), (50, 496), (-50, 496)], hx("#97593f"), 1.5, .7)
    U = [(0, 464), (20, 460), (52, 470), (70, 482), (50, 480), (0, 477)]; L = [(0, 476), (50, 479), (68, 483), (40, 492), (0, 495)]; c.fill(U + mir(U)[::-1], hx("#9c5a45")); c.fill(L + mir(L)[::-1], hx("#c5806a")); c.fill(ell(0, 486, 26, 3), hx("#dba08a"), 1.2, .9); c.stroke([(-72, 486), (-50, 480), (0, 477), (50, 480), (72, 486)], [2, 3, 3.2, 3, 2], hx("#4a2219"), .3)
    for M in (lambda q: q, mir): q = [(0, 430), (30, 430), (78, 452), (100, 480), (108, 520), (92, 512), (76, 486), (50, 468), (20, 459), (0, 463)]; c.fill(M(q), BD["base"]); mm = c.mask([M(q)]); c.fill(M([(0, 432), (30, 432), (76, 454), (92, 474), (50, 455), (0, 444)]), BD["light"], 1, .85, mm); [c.stroke(M([(6 + 9*k, 436 + 1.5*k), (14 + 10*k, 448 + 3*k), (16 + 11*k, 460 + 5*k)]), [.3, 2.4, .3], BD["shade"], .3, .8, mm) for k in range(8)]; c.stroke(M([(0, 463), (22, 460), (52, 469), (78, 488), (94, 514)]), [2, 2, 2.4, 2.4, .5], BD["line"], .4, .8)
    # hair roots at the hair line
    e = [(0, 190), (24, 178), (52, 164), (76, 178), (100, 212), (150, 240), (260, 250)]; e = mir(e)[::-1] + e[1:]; c.fill([(-260, 110)] + [(x, y + 7) for x, y in e] + [(260, 110)], DEEP, 3, .8); c.fill([(-260, 110)] + e + [(260, 110)], H["deep"], 1)
    x0, y0, w, h = ISL["face"]; pad = 8; X = (np.arange(-pad, w + pad) + .5)/w; Y = (np.arange(-pad, h + pad) + .5)/h; u = s2u(np.clip(X, 0, 1)); P = PTOP + (PBOT - PTOP)*np.clip(Y, 0, 1); W = np.array([smooth(WID, p) for p in P])
    xx = np.clip(u, -1, 1)[None, :]*W[:, None] + (np.sign(u)*np.clip((np.abs(u) - 1)/(US - 1), 0, 1)*95)[None, :]; yy = np.repeat(P[:, None], len(X), 1); src = np.asarray(c.im, float); fx, fy = np.clip((xx + 250)*4 - .5, 0, src.shape[1] - 2), np.clip((yy - 120)*4 - .5, 0, src.shape[0] - 2); ix, iy = fx.astype(int), fy.astype(int); a, b = (fx - ix)[..., None], (fy - iy)[..., None]
    return Image.fromarray((src[iy, ix]*(1-a)*(1-b) + src[iy, ix+1]*a*(1-b) + src[iy+1, ix]*(1-a)*b + src[iy+1, ix+1]*a*b).astype(np.uint8))
def paint_hair(w, h, seed, n, root=True):
    n = max(4, round(n*.5))       # clay: few wide strokes
    r = random.Random(seed); c = Canvas((-8, -8, w + 8, h + 8), 3, H["base"])
    for k in range(n):          # wide chiselled planes, then strands
        x = w*(k + r.uniform(0, 1))/n; y0 = h*r.uniform(-.1, .75); L = h*r.uniform(.2, .45); q = w/n*r.uniform(.7, 1.6); c.fill([(x - q/2, y0 + L*.3), (x, y0), (x + q/2, y0 + L*.35), (x + q*.3, y0 + L*.8), (x, y0 + L), (x - q*.4, y0 + L*.7)], H[r.choice(["light", "light", "mid", "shade"])], .5, .75)
    for k in range(n): x = w*(k*.618 % 1); y0 = h*r.uniform(-.1, .8); L = h*r.uniform(.15, .4); c.stroke([(x, y0), (x + r.uniform(-4, 4), y0 + L*.5), (x + r.uniform(-4, 4), y0 + L)], [.2, w/n*r.uniform(.2, .35), .2], H[r.choice(["light", "shine", "mid", "shade", "deep"])], .3, .75)
    for k in range(n): x = w*(k + r.uniform(.1, .9))/n; y0 = h*r.uniform(-.05, .5); L = h*r.uniform(.3, .5); c.stroke([(x, y0), (x + 3, y0 + L*.5), (x, y0 + L)], [.2, 2.6, .2], H["line"], .3, .8)
    if root: c.fill([(-9, -9), (w+9, -9), (w+9, h*.025), (-9, h*.025)], H["shade"], h*.012, .8)
    c.fill([(-9, h*.9), (w+9, h*.9), (w+9, h+9), (-9, h+9)], H["shade"], h*.04, .8); return c
def main():
    A = np.zeros((1024, 1024, 3), np.uint8) + np.array(H["mid"], np.uint8)
    def put(n, im): x, y, w, h = ISL[n]; A[y-8:y+h+8, x-8:x+w+8] = np.asarray(im.resize((w + 16, h + 16), Image.LANCZOS))
    put("face", paint_face()); c = paint_hair(368, 688, 7, 15)
    c.fill([(-9, 60), (380, 60), (380, 190), (-9, 190)], H["shine"], 35, .3); c.fill([(-9, 330), (380, 330), (380, 480), (-9, 480)], H["shade"], 50, .35); put("hair", c.im)
    for i in (0, 1): c = paint_hair(180, 304, 20 + i, 7); c.fill([(-9, -9), (14, -9), (14, 320), (-9, 320)], H["shade"], 8, .8); c.fill([(168, -9), (190, -9), (190, 320), (168, 320)], H["shade"], 8, .8); put(f"lock{i}", c.im)
    put("dark", Canvas((-8, -8, 128, 128), 2, H["deep"]).im); put("under", Canvas((-8, -8, 128, 108), 2, BD["shade"]).im)
    c = Canvas((-8, -8, 128, 158), 4, BASE); c.fill(ell(60, 72, 36, 50), SHADOW, 3, .9); c.stroke([(84, 14), (106, 50), (96, 96), (66, 132)], [2, 9, 9, 2], LIGHT, 1.5, .9); c.fill(ell(52, 82, 16, 24), hx("#8a4f38"), 3, .85); put("ear", c.im)
    c = Canvas((-8, -8, 264, 144), 4, BASE); c.fill([(-9, -9), (265, -9), (265, 30), (190, 62), (128, 76), (66, 62), (-9, 30)], DEEP, 7, .85)
    for s in (-1, 1): c.fill([(128 + s*20, 60), (128 + s*52, 30), (128 + s*40, 90), (128 + s*8, 120)], LIGHT, 3, .5)
    c.fill([(-9, 118), (265, 118), (265, 146), (-9, 146)], BASE, 5, 1); put("neck", c.im)
    Image.fromarray(A).save(os.path.join(HERE, "warrior_head.png")); Image.new("RGB", (1024, 1024)).save(os.path.join(HERE, "warrior_head_glow.png")); print("PAINTED")
if __name__ == "__main__": main()
