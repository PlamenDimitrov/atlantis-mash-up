"""Painting: every island is drawn in its own centimetre space. Adapted from blender/mage/g0/paint.py."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import cat
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5)); S = 3; PAD = 8; LINE = hx("#2b160d"); GOLD, GD, GL = hx("#bd8444"), hx("#774a24"), hx("#f0c388")
class C:
    ISL = {}; ATLAS = None; GLOW = []
    def __init__(c, isl, box, bg):      # box: left, top, right, bottom in the island's own units
        c.isl, c.b = isl, box; x, y, w, h = c.ISL[isl]; c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), bg); c.kx, c.ky = w/(box[2] - box[0])*S, h/(box[3] - box[1])*S; c.k = (abs(c.kx) + abs(c.ky))/2; c.clip = None
    def px(c, p): return ((p[0] - c.b[0])*c.kx + PAD*S, (p[1] - c.b[1])*c.ky + PAD*S)
    def _put(c, m, col):
        if c.clip is not None: m = Image.fromarray((np.asarray(m, float)*c.clip).astype(np.uint8))
        c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
    def mask(c, P):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=255); c.clip = np.asarray(m.filter(ImageFilter.GaussianBlur(1)), float)/255
    def fill(c, P, col, blur=0, al=1):
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([c.px(p) for p in P], fill=round(255*al)); c._put(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))), col)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al)
    def ell(c, x, y, rx, ry, col, blur=0, al=1): c.fill([(x + rx*math.cos(t/20*math.pi), y + ry*math.sin(t/20*math.pi)) for t in range(40)], col, blur, al)
    def line(c, P, w, col, blur=0, al=1, curve=False, taper=0):     # taper 1: thin at the end, 2: thin at both ends
        q = [c.px(p) for p in P]; q = cat(q, 14*len(q)) if curve or taper else np.array(q, float); m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); n = len(q); W = w*c.k; f = round(255*al)
        if taper:
            for i in range(n - 1): t = i/n; a = max(1, W*(1 - .85*t if taper == 1 else max(.12, math.sin(math.pi*t)**.7))); d.line([tuple(q[i]), tuple(q[i+1])], fill=f, width=round(a)); d.ellipse((q[i][0]-a/2, q[i][1]-a/2, q[i][0]+a/2, q[i][1]+a/2), fill=f)
        else: d.line([tuple(p) for p in q], fill=f, width=max(1, round(W)), joint="curve")
        c._put(m.filter(ImageFilter.GaussianBlur(max(blur*c.k, 1))), col)
    def up(c): return 1 if c.ky < 0 else -1     # +1 when larger y is higher on the model
    def stitch(c, P, col, w=.16, gap=.9):       # short dashes along a line
        q = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); at = lambda s: (np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1]))
        for s in np.arange(gap*.2, L[-1], gap): c.line([at(s), at(min(s + gap*.55, L[-1]))], w, col)
    def lace(c, P, L=1.1, w=.24, col=hx("#33190f"), gap=1.5):      # big whip stitches across an edge
        q = np.array(P, float); D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
        for s in np.arange(gap/2, D[-1], gap):
            p = np.array([np.interp(s, D, q[:, 0]), np.interp(s, D, q[:, 1])]); e = np.array([np.interp(s + .2, D, q[:, 0]), np.interp(s + .2, D, q[:, 1])]) - np.array([np.interp(s - .2, D, q[:, 0]), np.interp(s - .2, D, q[:, 1])]); e = e/(np.linalg.norm(e) + 1e-9); n = np.array([-e[1], e[0]])*.9 + e*.35; c.line([p - n*L/2, p + n*L/2], w*1.6, hx("#1f0f08"), .05, .6); c.line([p - n*L/2, p + n*L/2], w, col)
    def gold(c, P, w, curve=False): c.line(P, w*1.35, LINE, 0, .9, curve); c.line(P, w, GOLD, 0, 1, curve); s = c.up(); c.line([(p[0] - .08*w, p[1] + s*.16*w) for p in P], w*.36, GL, 0, .95, curve)
    def rivet(c, x, y, r): c.ell(x, y, r*1.3, r*1.3, LINE); c.ell(x, y, r, r, GOLD); c.ell(x - r*.25, y + c.up()*r*.3, r*.45, r*.45, GL)
    def leather(c, x0, y0, x1, y1, dark, lite, seed=1, n=26, al=.35):     # soft worn patches and a few scratches
        r = random.Random(seed); W, H = x1 - x0, y1 - y0; a = min(abs(W), abs(H))
        for i in range(n): c.ell(x0 + W*r.random(), y0 + H*r.random(), a*r.uniform(.04, .16), a*r.uniform(.02, .07), r.choice([dark, lite]), a*.03, al)
    def hair(c, x0, y0, x1, y1, cols, way, n, w, seed=1):      # clean tapered strands; way(x, t) -> point
        r = random.Random(seed); n = max(7, round(n*.27)); w *= 2.5       # clay: few wide strokes
        for i in range(n):
            x = (i*.618 + r.uniform(-.03, .03)) % 1; t0 = r.uniform(-.1, .45); L = r.uniform(.45, .8); c.line([way(x, t0 + L*t) for t in (0, .33, .66, 1)], w*r.uniform(.5, 1.2), r.choice(cols), .02, .9, True, 2)
    def glow(c, P): C.GLOW.append((c.isl, [c.px(p) for p in P]))
    def put(c):
        x, y, w, h = c.ISL[c.isl]; C.ATLAS[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = np.asarray(c.im.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS))
def start(isl, bg): C.ISL = isl; C.GLOW = []; C.ATLAS = np.zeros((1040, 1040, 3), np.uint8) + np.array(bg, np.uint8)
def finish(path):
    Image.fromarray(C.ATLAS[:1024, :1024]).save(path + ".png"); g = Image.new("L", (1024, 1024))
    for isl, P in C.GLOW: x, y, *_ = C.ISL[isl]; ImageDraw.Draw(g).polygon([(x - PAD + p[0]/S, y - PAD + p[1]/S) for p in P], fill=255)
    g.convert("RGB").save(path + "_glow.png"); print("PAINTED")
