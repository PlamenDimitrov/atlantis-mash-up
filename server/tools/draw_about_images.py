"""Draws the pictures of the About page (server/admin-ui/public/about): one scene per map, the clock and the heroes.
Run from the repository root: python server/tools/draw_about_images.py [name ...]. Needs Pillow and numpy."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, K = 1200, 600, 2
OUT = 'server/admin-ui/public/about/'
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


class Scene:
    """Drawn back to front. Coordinates are in 1200 x 600."""

    def __init__(self, seed, *stops):
        self.r = random.Random(seed)
        y = np.linspace(0, 1, H * K)
        c = np.stack([np.interp(y, np.linspace(0, 1, len(stops)), [rgb(s)[i] for s in stops]) for i in range(3)], 1)
        self.a = np.repeat(c[:, None, :], W * K, 1)

    def shape(self, draw, top, bottom=None, light=0, blur=0, alpha=1.0):
        """draw(d) fills a mask; it gets the colours from top to bottom and a lit edge on the left (light < 0: right)."""
        m = Image.new('L', (W * K, H * K)); draw(Pen(m))
        box = m.getbbox()
        if not box: return
        if blur: m = m.filter(ImageFilter.GaussianBlur(blur * K)); box = m.getbbox()
        x0, y0, x1, y1 = box; k = np.asarray(m, float)[y0:y1, x0:x1] / 255
        t = np.linspace(0, 1, y1 - y0)[:, None, None]; c = rgb(top) * (1 - t) + rgb(bottom or top) * t
        c = np.repeat(c, x1 - x0, 1)
        if light:
            s = int(3 * K * (1 if light > 0 else -1)); e = np.clip(k - np.roll(np.roll(k, s, 1), abs(s) // 2, 0), 0, 1)
            c = c + e[..., None] * 90 * abs(light)
        a = (k * alpha)[..., None]; self.a[y0:y1, x0:x1] = self.a[y0:y1, x0:x1] * (1 - a) + np.clip(c, 0, 255) * a

    def glow(self, x, y, r, colour, power=1.0, flat=1.0):
        yy, xx = np.ogrid[:H * K, :W * K]
        d = ((xx / K - x) ** 2 + ((yy / K - y) / flat) ** 2) / r ** 2
        self.a += (np.exp(-d * 3) * power)[..., None] * rgb(colour)
        np.clip(self.a, 0, 255, self.a)

    def light(self, draw, colour, blur, power=1.0):
        m = Image.new('L', (W * K, H * K)); draw(Pen(m)); m = m.filter(ImageFilter.GaussianBlur(blur * K))
        self.a = np.clip(self.a + (np.asarray(m, float) / 255 * power)[..., None] * rgb(colour), 0, 255)

    def haze(self, y, colour, power, spread=90):
        yy = np.arange(H * K) / K; a = (np.exp(-((yy - y) / spread) ** 2) * power)[:, None, None]
        self.a = self.a * (1 - a) + rgb(colour) * a

    def dots(self, n, colour, size=(1, 3), box=(0, 0, W, H), blur=.6, power=1.0):
        def f(d):
            for _ in range(n):
                x, y, s = self.r.uniform(box[0], box[2]), self.r.uniform(box[1], box[3]), self.r.uniform(*size); d.disc(x, y, s, fill=self.r.randint(90, 255))
        self.light(f, colour, blur, power)

    def paste(self, picture, x, foot, height, tint=None, tone=.25):
        p = picture.resize((round(picture.width * height * K / picture.height), round(height * K)), Image.LANCZOS)
        px, py = round(x * K - p.width / 2), round(foot * K - p.height)
        self.shape(lambda d: d.d.ellipse(((x - height * .2) * K, (foot - 7) * K, (x + height * .2) * K, (foot + 8) * K), fill=255), '#000000', blur=5, alpha=.45)
        q = np.asarray(p, float); h, w = min(q.shape[0], H * K - py), q.shape[1]; a = q[:h, :, 3:] / 255; c = q[:h, :, :3]
        if tint: c = c * (1 - tone) + c * rgb(tint) / 255 * tone * 1.3
        self.a[py:py + h, px:px + w] = self.a[py:py + h, px:px + w] * (1 - a) + np.clip(c, 0, 255) * a

    def save(self, name):
        n = np.random.default_rng(1).normal(0, 1, (H, W)); n = np.asarray(Image.fromarray((n * 40 + 128).clip(0, 255).astype('uint8')).resize((W * K, H * K), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)), float) - 128
        yy, xx = np.ogrid[-1:1:H * K * 1j, -1:1:W * K * 1j]; v = 1 - .32 * np.clip(xx ** 2 * .7 + yy ** 2 * .7 - .35, 0, 1)
        im = Image.fromarray(((self.a + n[..., None] * .1) * v[..., None]).clip(0, 255).astype('uint8')).resize((W, H), Image.LANCZOS)
        im.save(OUT + name + '.webp', quality=84); print(name)


class Pen:
    def __init__(self, m): self.d = ImageDraw.Draw(m)
    def poly(self, p, fill=255): self.d.polygon([(x * K, y * K) for x, y in p], fill=fill)
    def box(self, x0, y0, x1, y1, fill=255): self.d.rectangle((min(x0, x1) * K, min(y0, y1) * K, max(x0, x1) * K, max(y0, y1) * K), fill=fill)
    def disc(self, x, y, r, fill=255, flat=1): self.d.ellipse(((x - r) * K, (y - r * flat) * K, (x + r) * K, (y + r * flat) * K), fill=fill)
    def ring(self, x, y, r, w, fill=255): self.d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), outline=fill, width=round(w * K))
    def line(self, p, w, fill=255): self.d.line([(x * K, y * K) for x, y in p], fill=fill, width=max(1, round(w * K)), joint='curve')
    def taper(self, p, w0, w1):
        for i, (x, y) in enumerate(p): self.disc(x, y, w0 + (w1 - w0) * i / len(p))
    def arch(self, x, y, w, h, fill=0): self.box(x - w / 2, y - h + w / 2, x + w / 2, y, fill); self.disc(x, y - h + w / 2, w / 2, fill)
    def hills(self, r, y, amp, step, sharp=False):
        """A ridge over the whole width."""
        p, x = [(-20, H)], -20
        if sharp:
            while x < W + 60: p.append((x, y - r.uniform(.1, 1) * amp)); x += r.uniform(.5, 1.3) * step
        else:
            f = [(r.uniform(.5, 1.6), r.uniform(0, 6)) for _ in range(4)]
            for x in range(-20, W + 24, 6): p.append((x, y - amp * sum(math.sin(x / step * a + b) for a, b in f) / 4))
        self.poly(p + [(W + 60, H)])
    def temple(self, x, y, w, h, n=6):
        self.box(x - w / 2 - 6, y - h * .07, x + w / 2 + 6, y); self.box(x - w / 2, y - h * .13, x + w / 2, y)
        self.box(x - w / 2, y - h * .74, x + w / 2, y - h * .64); self.poly([(x - w / 2 - 7, y - h * .74), (x, y - h), (x + w / 2 + 7, y - h * .74)])
        for i in range(n):
            c = x - w / 2 + w * (i + .5) / n; self.box(c - w / n * .2, y - h * .66, c + w / n * .2, y - h * .1)
    def tower(self, x, y, w, h, roof=0):
        self.box(x - w / 2, y - h, x + w / 2, y)
        if roof: self.poly([(x - w * .65, y - h), (x, y - h - roof), (x + w * .65, y - h)])
        else:
            for i in (-1, 0, 1): self.box(x + i * w * .42 - w * .13, y - h - w * .2, x + i * w * .42 + w * .13, y - h)
    def gear(self, x, y, r, teeth, spin=0, hole=.62, spokes=5):
        for i in range(teeth):
            a = math.tau * i / teeth + spin; b = math.pi / teeth * .55
            self.poly([(x + q * math.cos(a + s * b * z), y + q * math.sin(a + s * b * z)) for q, s, z in ((r * .9, -1, 1.2), (r * 1.12, -1, .8), (r * 1.12, 1, .8), (r * .9, 1, 1.2))])
        self.disc(x, y, r * .95); self.disc(x, y, r * hole, 0)
        for i in range(spokes): a = math.tau * i / spokes + spin; self.line([(x, y), (x + r * .8 * math.cos(a), y + r * .8 * math.sin(a))], r * .1)
        self.disc(x, y, r * .2); self.disc(x, y, r * .08, 0)


def curve(p, n=90):
    """A smooth line through the points."""
    t = np.linspace(0, len(p) - 1, n); q = [p[0]] + list(p) + [p[-1]]; o = []
    for u in t:
        i = min(int(u), len(p) - 2); f = u - i; a, b, c, d = (np.array(q[i + j], float) for j in range(4))
        o.append(tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)))
    return o


def hero(name, column=2):
    """A hero cut out of his model sheet, seen from the front side."""
    m = Image.open(f'blender/{name}/g1/sheet.png').convert('RGB').crop((column * 900, 0, column * 900 + 900, 1200))
    a = np.asarray(m, float); bg = a[5, 5]; near = np.sqrt(((a - bg) ** 2).sum(2))
    g = ImageDraw; f = Image.fromarray(((near < 26) * 255).astype('uint8')); f = f.copy()
    for p in ((3, 3), (896, 3), (3, 1190), (896, 1190)): g.floodfill(f, p, 128) if f.getpixel(p) == 255 else None
    k = np.asarray(f) == 128
    lab = np.asarray(Image.fromarray(((near < 12) * 255).astype('uint8')).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(11))) > 0     # gaps between arm and body
    alpha = Image.fromarray((~(k | lab) * 255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    m.putalpha(alpha); return m.crop(alpha.getbbox())


def water(s, y, dark, bright, n=70):
    s.shape(lambda d: d.box(0, y, W, H), bright, dark)
    def f(d):
        for _ in range(n): x, v = s.r.uniform(0, W), s.r.uniform(0, 1) ** 1.6; w = 20 + 90 * v; yy = y + 4 + v * (H - y); d.box(x - w, yy, x + w, yy + 1 + 1.5 * v, s.r.randint(60, 200))
    s.light(f, '#ffffff', .8, .22)


def rays(s, colour, power=.22):
    def f(d):
        for i in range(9): x = s.r.uniform(-50, W); w = s.r.uniform(15, 60); d.poly([(x, -10), (x + w, -10), (x + w * 3 - 130, H), (x - 200, H)], s.r.randint(60, 200))
    s.light(f, colour, 14, power)


def bubbles(s, n=60):
    def f(d):
        for _ in range(n): d.ring(s.r.uniform(0, W), s.r.uniform(0, H), s.r.uniform(1.5, 6), 1, s.r.randint(80, 230))
    s.light(f, '#c8ffff', .4, .8)


def reef(s, y, top, bottom, n=26):
    s.shape(lambda d: d.hills(s.r, y, 16, 90), top, bottom, .4)
    def f(d):
        for _ in range(n):
            x = s.r.uniform(0, W); h = s.r.uniform(18, 62)
            for j in range(5): a = -1.57 + (j - 2) * .3; d.taper(curve([(x, y + 14), (x + h * .4 * math.cos(a), y - h * .4), (x + h * .8 * math.cos(a), y + h * math.sin(a))], 30), 4, 1.2)
    for c in ('#e4637a', '#f0a04b', '#8f5fd0'): s.shape(f, c, bottom, .3)


def story():
    s = Scene(1, '#071a2c', '#0d3a52', '#0a2233'); rays(s, '#5fd5ff', .14); s.glow(600, 290, 330, '#2fb6d8', .55)
    s.shape(lambda d: [d.temple(x, 560, w, h, 7) for x, w, h in ((150, 260, 210), (1060, 280, 240))], '#164a60', '#0b2b3c', .35)
    x, y = 600, 290
    for gx, gy, r, t, c in ((390, 420, 95, 18, '#7a5526'), (815, 415, 110, 20, '#7a5526'), (790, 165, 70, 14, '#8d6430'), (418, 172, 62, 13, '#8d6430')): s.shape(lambda d: d.gear(gx, gy, r, t, .2), c, '#3b2814', .8)
    s.shape(lambda d: d.disc(x, y, 214), '#e0a94f', '#6d4318', 1); s.shape(lambda d: d.disc(x, y, 190), '#1b4b5d', '#0c2b3b')
    s.shape(lambda d: d.ring(x, y, 188, 6), '#f3cf80', '#a56d2b'); s.shape(lambda d: d.gear(x, y, 118, 24, .1, .7, 6), '#b98238', '#5c3a17', 1)
    def marks(d):
        for i in range(12): a = math.tau * i / 12; c, q = math.cos(a), math.sin(a); d.line([(x + 146 * c, y + 146 * q), (x + 176 * c, y + 176 * q)], 9 if i % 3 == 0 else 5)
    s.shape(marks, '#ffe0a0', '#d49a48', .5)
    def crack(p): return lambda d: d.line(p, 4)
    r = s.r; cracks = []
    for a in (-.75, .35, 1.2, 2.5, 3.9):
        p = [(x, y)]
        for q in range(1, 9): p.append((x + q * 27 * math.cos(a + r.uniform(-.16, .16)), y + q * 27 * math.sin(a + r.uniform(-.16, .16))))
        cracks.append(p)
    s.shape(lambda d: [d.poly([(x, y)] + cracks[1][1:] + [(850, 440), (760, 520)] + cracks[2][:0:-1])], '#0a2233', '#0b2737')      # the piece that fell out
    s.light(lambda d: [d.line(p, 6) for p in cracks], '#5ff0ff', 7, 1.6); s.light(lambda d: [d.line(p, 2) for p in cracks], '#ffffff', .8, 1)
    s.shape(lambda d: [d.line([(x, y), (x - 62, y - 92)], 11), d.line([(x, y), (x + 20, y - 150)], 7), d.disc(x, y, 15)], '#fff0c8', '#d39a45', .6)
    def shards(d):
        for _ in range(26):
            a = r.uniform(.3, 1.35); q = r.uniform(215, 420); cx, cy, z = x + q * math.cos(a), y + q * math.sin(a) * .85, r.uniform(5, 22); b = r.uniform(0, 6)
            d.poly([(cx + z * math.cos(b), cy + z * math.sin(b)), (cx + z * .7 * math.cos(b + 1.9), cy + z * .7 * math.sin(b + 1.9)), (cx + z * math.cos(b + 3.8), cy + z * math.sin(b + 3.8))])
    s.shape(shards, '#f0bf68', '#8a5a24', 1); s.dots(150, '#7feaff', (.6, 2.4)); s.save('story')


def heroes():
    s = Scene(2, '#0a2740', '#17627a', '#0c3445'); rays(s, '#9fefff', .2); s.glow(600, 270, 420, '#38c3dc', .4)
    s.shape(lambda d: d.gear(600, 270, 235, 30, .1, .72, 8), '#2a6f80', '#14475a', .4, alpha=.6)
    s.shape(lambda d: [d.box(x - 17, 90, x + 17, 520) or d.box(x - 27, 76, x + 27, 94) for x in (60, 330, 870, 1140)], '#2b7284', '#123f50', .6)
    s.shape(lambda d: d.poly([(0, 520), (W, 520), (W, H), (0, H)]), '#2f6b74', '#0d2f3c'); s.glow(600, 540, 520, '#4fd0e0', .22, .16)
    for n, x, h in (('warrior', 215, 455), ('medic', 475, 420), ('rifle', 725, 425), ('mage', 985, 420)): s.paste(hero(n), x, 570, h)
    s.dots(110, '#bff6ff', (.6, 2.2)); s.save('heroes')


def land():
    s = Scene(3, '#5fa9d8', '#f6d9a0', '#f2b873'); s.glow(330, 120, 190, '#ffe6a8', .35); s.light(lambda d: d.disc(330, 120, 34), '#fff0c0', 3, .9)
    s.shape(lambda d: d.hills(s.r, 330, 170, 90, True), '#a9bccb', '#d8c7a8', .5)
    s.shape(lambda d: d.poly([(730, 400), (905, 125), (935, 140), (965, 122), (1190, 400)]), '#6d4a48', '#b08a6a', .5)
    s.light(lambda d: [d.disc(940, 130, 22), d.line(curve([(940, 130), (925, 200), (965, 270), (940, 390)]), 9)], '#ff6a1c', 5, 1.5)
    s.shape(lambda d: [d.disc(945 + i * 17, 105 - i * 15, 20 + i * 7) for i in range(7)], '#7b6b70', '#a08a86', blur=9, alpha=.75)
    s.haze(385, '#fbe3b4', .55, 60); s.shape(lambda d: d.hills(s.r, 415, 22, 150), '#8fa65c', '#6d8a45', .3)
    s.shape(lambda d: [d.temple(600, 372, 230, 135, 8), d.box(470, 365, 730, 420)] + [d.tower(x, 420, 26, h, 26) for x, h in ((455, 95), (505, 60), (700, 72), (752, 105))], '#fff3d6', '#d2ae7c', .6)
    s.shape(lambda d: [d.poly([(x - 24, 420 - h), (x, 385 - h), (x + 24, 420 - h)]) for x, h in ((455, 93), (752, 103))], '#d0623b', '#a8452a', .5)
    s.shape(lambda d: [d.box(330, 405, 870, 470)] + [d.box(330 + i * 20, 397, 341 + i * 20, 407) for i in range(27)] + [d.tower(x, 474, 44, 92) for x in (330, 480, 720, 870)] + [d.arch(600, 471, 54, 56)], '#efd5a4', '#b58a58', .7)
    s.shape(lambda d: d.poly([(575, 470), (625, 470), (760, 600), (440, 600)]), '#ecd2a0', '#c79c62'); s.shape(lambda d: [d.poly([(-10, 470), (560, 470), (420, 610), (-10, 610)]), d.poly([(640, 470), (1210, 470), (1210, 610), (780, 610)])], '#7d9a48', '#3f6330')
    def trees(d):
        for _ in range(46):
            x = s.r.choice((s.r.uniform(0, 330), s.r.uniform(890, 1200))); y = s.r.uniform(478, 520); h = s.r.uniform(36, 70); d.disc(x, y - h * .5, h * .16, flat=3); d.box(x - 2, y - h * .2, x + 2, y)
    s.shape(trees, '#6f9a45', '#234a2a', .6)
    s.paste(hero('warrior'), 235, 590, 300, '#fff0d0'); s.paste(hero('medic'), 965, 590, 275, '#fff0d0'); s.dots(60, '#fff2c0', (.6, 2)); s.save('land-city')


def undersea(seed, top='#0c6a8c', bottom='#052438', ray='#8ff2ff'):
    s = Scene(seed, '#2aa9bd', top, bottom); rays(s, ray, .25); return s


def waterc():
    s = undersea(4); s.shape(lambda d: d.hills(s.r, 400, 150, 120, True), '#13708a', '#0a4058', .2)
    def kraken(d):
        for p in ([(900, 420), (850, 300), (905, 200), (860, 95), (795, 110)], [(985, 420), (985, 280), (1040, 170), (1010, 60), (950, 70)], [(1070, 420), (1110, 300), (1085, 190), (1150, 110), (1190, 160)]): d.taper(curve(p, 260), 27, 4)
        d.disc(980, 380, 96, flat=1.1)
    s.shape(kraken, '#0c4a63', '#0a3a52', .5); s.light(lambda d: [d.disc(947, 345, 8), d.disc(1012, 345, 8)], '#ffb347', 3, 1.7)
    s.haze(430, '#1a7f98', .55, 70); s.shape(lambda d: d.hills(s.r, 455, 14, 160), '#2a8b92', '#0b4256', .3)
    s.glow(560, 400, 260, '#ffe2a0', .35)
    s.shape(lambda d: [d.temple(560, 455, 190, 145, 7), d.temple(430, 458, 100, 78, 5), d.temple(690, 458, 100, 78, 5)] + [d.tower(x, 458, 24, h, 24) for x, h in ((365, 48), (490, 105), (632, 105), (752, 48))], '#fff2d0', '#a99b78', .7)
    s.shape(lambda d: [d.box(320, 440, 800, 470)] + [d.tower(x, 474, 34, 52) for x in (330, 560, 790)] + [d.arch(560, 471, 24, 34)], '#d8cfae', '#7d8a78', .6)
    s.shape(lambda d: d.d.pieslice([(300) * K, (200) * K, (820) * K, (720) * K], 180, 360, fill=255), '#9ff4ff', '#4fc4d8', alpha=.16)
    s.light(lambda d: d.d.arc([300 * K, 200 * K, 820 * K, 720 * K], 180, 360, fill=255, width=4 * K), '#a8fbff', 1.6, .9); s.light(lambda d: d.d.arc([330 * K, 225 * K, 790 * K, 700 * K], 200, 245, fill=255, width=9 * K), '#ffffff', 5, .55)
    reef(s, 530, '#1d7a80', '#06303f'); s.paste(hero('rifle'), 110, 590, 285, '#a8f0ff', .4); s.paste(hero('mage'), 292, 594, 275, '#a8f0ff', .4); bubbles(s); s.save('water-city')


def dungeon():
    s = Scene(5, '#0b0d14', '#2b2230', '#120d12'); s.glow(600, 330, 340, '#ff7a2a', .5)
    s.shape(lambda d: [d.box(0, 60, W, 480)] + [d.arch(x, 480, 170, 330) for x in (120, 360, 600, 840, 1080)], '#2d2833', '#4a3230', .35)
    def giant(d):
        x = 600; d.disc(x, 150, 42); d.poly([(x - 48, 122), (x, 74), (x + 48, 122)]); d.poly([(x - 118, 205), (x + 118, 205), (x + 74, 372), (x - 74, 372)]); d.disc(x - 118, 218, 42); d.disc(x + 118, 218, 42)
        for q in (-1, 1): d.taper(curve([(x + q * 125, 225), (x + q * 160, 310), (x + q * 135, 400)], 60), 28, 23); d.disc(x + q * 135, 412, 31); d.taper(curve([(x + q * 42, 365), (x + q * 52, 440), (x + q * 50, 520)], 60), 36, 29)
    s.shape(giant, '#d79345', '#4b2a16', 1); s.shape(lambda d: [d.gear(600, 285, 48, 14, .1), d.gear(482, 218, 24, 10), d.gear(718, 218, 24, 10)], '#7a4a20', '#3e2412', 1)
    s.light(lambda d: [d.poly([(572, 143), (594, 152), (574, 157)]), d.poly([(628, 143), (606, 152), (626, 157)]), d.disc(600, 285, 14)], '#ffd060', 4, 2.4); s.light(lambda d: d.disc(600, 285, 9), '#ffffff', 2, 1)
    s.shape(lambda d: d.poly([(0, 480), (W, 480), (W, H), (0, H)]), '#4a342c', '#120c0e')
    def maze(d):
        for i in range(9): y = 484 + i * i * 1.6; d.box(0, y, W, y + 1 + i * .35)
        for i in range(-14, 15): d.line([(600 + i * 45, 480), (600 + i * 130, 610)], 1.6)
    s.shape(maze, '#1c1214', '#0b0709', alpha=.7); s.light(lambda d: d.line(curve([(-10, 560), (200, 530), (330, 568), (500, 545), (700, 585), (930, 545), (1210, 575)]), 13), '#ff5a12', 5, 1.6)
    def crystals(d):
        for x, y in ((90, 505), (150, 515), (1050, 508), (1110, 515), (1165, 500)):
            for q in (-.5, 0, .45): h = s.r.uniform(40, 95); d.poly([(x - 9, y), (x + q * h - 6, y - h * .85), (x + q * h, y - h), (x + q * h + 7, y - h * .82), (x + 11, y)])
    s.shape(crystals, '#a7f0ff', '#2a5fa8', 1); s.glow(110, 470, 110, '#3aa8ff', .4); s.glow(1110, 465, 120, '#3aa8ff', .4)
    for x in (240, 480, 720, 960): s.light(lambda d: d.disc(x, 235, 8, flat=1.8), '#ffb347', 5, 2); s.glow(x, 235, 70, '#ff8a2a', .45)
    s.dots(110, '#ffb060', (.6, 2.2)); s.save('dungeon')


def cinder():
    s = Scene(6, '#2a0f1c', '#a5321e', '#f2933c'); s.shape(lambda d: [d.disc(620 + s.r.uniform(-420, 420), s.r.uniform(-10, 120), s.r.uniform(40, 100), flat=.5) for _ in range(30)], '#1d0f18', '#5a2020', blur=18, alpha=.7)
    s.glow(620, 120, 260, '#ff8a2a', .8); s.shape(lambda d: d.poly([(150, 440), (540, 135), (580, 150), (620, 138), (665, 152), (700, 132), (1090, 440)]), '#3a1a20', '#7a3a2a', .4)
    def lava(d):
        for p in ([(620, 140), (600, 220), (650, 300), (610, 430)], [(660, 150), (740, 260), (720, 330), (800, 430)], [(575, 150), (500, 250), (520, 320), (420, 430)]): d.line(curve(p), 9)
        for _ in range(16): a = s.r.uniform(-2.5, -.65); q = s.r.uniform(60, 150); d.line(curve([(620, 140), (620 + q * .6 * math.cos(a), 140 + q * math.sin(a) * .9), (620 + q * 1.3 * math.cos(a), 140 + q * .75 * math.sin(a))], 20), 3)
    s.light(lava, '#ff7a1c', 4, 1.9); s.haze(420, '#ff9a4a', .5, 55)
    def colosseum(d):
        for k, (y, h) in enumerate(((330, 62), (392, 68), (460, 74))):
            d.box(120, y, 560 - (k == 0) * 130, y + h)
            for i in range(13): x = 145 + i * 33; d.arch(x, y + h - 6, 18, h - 16)
        d.poly([(400, 330), (450, 392), (430, 330)])
    s.shape(colosseum, '#e8b077', '#6e3426', .8); s.shape(lambda d: [d.temple(880, 535, 300, 200, 6)], '#f2c490', '#7a3b2a', .9)
    s.shape(lambda d: [d.box(690, 400, 712, 535), d.box(684, 392, 718, 402), d.poly([(1085, 535), (1085, 455), (1100, 440), (1108, 462), (1110, 535)])], '#e0a870', '#6e3426', .8)
    s.shape(lambda d: d.poly([(0, 532), (W, 532), (W, H), (0, H)]), '#7a3b28', '#1f0e14')
    def gladiator(d):
        x, y = 620, 585; d.disc(x, y - 150, 17); d.d.pieslice([(x - 26) * K, (y - 190) * K, (x + 26) * K, (y - 138) * K], 180, 360, fill=255); d.poly([(x - 32, y - 130), (x + 32, y - 130), (x + 22, y - 70), (x - 22, y - 70)]); d.poly([(x - 26, y - 74), (x + 26, y - 74), (x + 32, y - 45), (x - 32, y - 45)])
        d.line([(x - 13, y - 48), (x - 20, y)], 13); d.line([(x + 13, y - 48), (x + 24, y)], 13); d.line([(x + 28, y - 122), (x + 62, y - 142)], 12); d.poly([(x + 57, y - 138), (x + 64, y - 215), (x + 71, y - 140)]); d.disc(x - 42, y - 92, 31, flat=1.25)
    s.shape(gladiator, '#241018', '#120810', .9); s.light(lambda d: [d.disc(613, 436, 3), d.disc(627, 436, 3), d.line([(606, 462), (622, 474), (614, 488), (630, 508)], 3)], '#ff8a2a', 2, 2.2)
    s.dots(260, '#ffb060', (.6, 2.8)); s.save('cinder-forum')


def fjord():
    s = Scene(7, '#081430', '#1d4a72', '#8fc3d4'); s.dots(170, '#ffffff', (.4, 1.3), (0, 0, W, 260), .3)
    for c, y, a in (('#3dffb0', 120, .8), ('#4fc8ff', 80, .5), ('#a06bff', 165, .4)):
        p = curve([(-50, y + 60), (200, y - 30), (430, y + 50), (690, y - 40), (930, y + 35), (1250, y - 30)], 260); s.light(lambda d: [d.line([(x, v), (x + 14, v - 95)], 6, 150) for x, v in p], c, 11, a)
    s.shape(lambda d: d.hills(s.r, 380, 190, 110, True), '#c5dbe8', '#4a7596', .5, alpha=.9); s.haze(385, '#a9d5e2', .5, 50)
    s.shape(lambda d: [d.poly([(-10, 430), (-10, 90), (90, 70), (170, 170), (235, 210), (300, 330), (390, 430)]), d.poly([(1210, 430), (1210, 50), (1110, 95), (1050, 190), (960, 250), (905, 350), (830, 430)])], '#5b7f9a', '#1c3a55', .6)
    s.shape(lambda d: [d.poly([(-10, 92), (90, 70), (170, 170), (120, 150), (80, 165), (40, 130), (-10, 160)]), d.poly([(1210, 50), (1110, 95), (1050, 190), (1100, 165), (1140, 180), (1170, 140), (1210, 150)])], '#ffffff', '#cfe4ef')
    water(s, 428, '#0a2440', '#5a9db4'); s.light(lambda d: d.box(0, 430, W, 470), '#3dffb0', 25, .25)
    def serpent(d):
        for x, h, w in ((690, 60, 25), (800, 78, 28), (915, 50, 22)): d.taper(curve([(x - 48, 470), (x - 28, 470 - h), (x + 28, 470 - h), (x + 48, 470)], 90), w * .8, w * .8)
        d.taper(curve([(600, 475), (590, 380), (640, 300), (600, 235), (540, 250)], 160), 27, 17); d.poly([(560, 228), (490, 262), (500, 276), (560, 278)]); d.poly([(575, 232), (615, 195), (598, 245)])
        for x, y in ((655, 300), (640, 340), (622, 270)): d.poly([(x - 8, y + 14), (x + 26, y - 14), (x + 4, y + 26)])
    s.shape(serpent, '#d6f6ff', '#3d86ac', 1); s.light(lambda d: d.disc(556, 245, 5), '#8ffcff', 2.5, 2.5)
    s.shape(lambda d: [d.box(0, 430, W, 472, 0)] + [d.box(500, 468, 1000, 480)], '#2f6f8c', alpha=.0)
    def ship(d):
        d.poly(curve([(120, 470), (140, 520), (260, 545), (400, 545), (520, 520), (545, 455)], 60) + [(530, 500), (400, 515), (260, 515), (150, 495)]); d.poly([(140, 495), (530, 495), (500, 540), (180, 540)]); d.taper(curve([(540, 500), (556, 445), (540, 410), (565, 398)], 50), 8, 5); d.taper(curve([(128, 500), (108, 455), (122, 425)], 50), 8, 4); d.box(328, 325, 335, 515)
    s.shape(lambda d: d.poly(curve([(230, 345), (330, 338), (435, 345)], 20) + curve([(425, 465), (330, 478), (240, 465)], 20)), '#f3e3c4', '#c9a77c', .5)
    s.shape(lambda d: [d.poly([(230 + i * 58, 343), (259 + i * 58, 341), (257 + i * 54, 471), (232 + i * 54, 469)]) for i in range(0, 4, 2)], '#c23a34', '#8a2526'); s.shape(ship, '#8a5a34', '#33200f', .8)
    for i in range(9): s.shape(lambda d: d.disc(172 + i * 41, 502, 14), ('#d8b25a', '#b03a34', '#3b7f9c')[i % 3], '#4a3018', .8)
    s.shape(lambda d: d.hills(s.r, 588, 12, 130), '#f4fbff', '#9fc3d6', .4)
    def houses(d):
        for x in (900, 1015, 1125): d.poly([(x - 62, 545), (x, 465), (x + 62, 545)]); d.box(x - 42, 540, x + 42, 590); d.line([(x - 12, 478), (x + 14, 452)], 5); d.line([(x + 12, 478), (x - 14, 452)], 5)
    s.shape(houses, '#6a4730', '#2d1c12', .8); s.shape(lambda d: [d.poly([(x - 62, 545), (x, 465), (x + 62, 545), (x + 48, 545), (x, 484), (x - 48, 545)]) for x in (900, 1015, 1125)], '#ffffff', '#cfe4ef'); s.light(lambda d: [d.arch(x, 590, 20, 34, 255) for x in (900, 1015, 1125)], '#ffb347', 4, 1.6)
    s.dots(230, '#ffffff', (.7, 2.6)); s.save('ravnsfjord')


def hino():
    s = Scene(8, '#4a2352', '#d9566a', '#ffc27a'); s.glow(600, 300, 330, '#ffb070', .5); s.shape(lambda d: d.disc(600, 250, 128), '#ffdf9a', '#ff6a50'); s.glow(600, 250, 200, '#ff9a60', .3)
    s.shape(lambda d: d.poly(curve([(250, 420), (440, 300), (560, 175), (600, 165), (640, 175), (760, 300), (950, 420)], 80)), '#8a4a78', '#d9788a', .3); s.shape(lambda d: d.poly([(530, 206), (560, 175), (600, 165), (640, 175), (672, 206), (650, 220), (632, 204), (612, 228), (590, 206), (566, 226), (550, 208)]), '#fff2ec', '#ffd0c8')
    s.haze(400, '#ffb898', .6, 45); s.shape(lambda d: d.hills(s.r, 405, 24, 120), '#8a4068', '#5a2850', .2); water(s, 415, '#47204c', '#f0907a', 90)
    s.light(lambda d: [d.box(600 - w, 425 + i * 13, 600 + w, 429 + i * 13) for i, w in enumerate((120, 105, 112, 85, 96, 62, 70, 40))], '#ffd08a', 2.5, .7)
    def torii(d):
        for x in (510, 690): d.poly([(x - 9, 340), (x + 9, 340), (x + 13, 520), (x - 13, 520)])
        d.box(480, 372, 720, 387); d.box(592, 345, 608, 375); d.poly(curve([(445, 318), (600, 334), (755, 318)], 40) + curve([(748, 346), (600, 354), (452, 346)], 40))
    s.shape(torii, '#e2402f', '#6a1a24', .8); s.shape(lambda d: d.poly([(-10, 470), (330, 480), (420, 610), (-10, 610)]), '#4a2a4c', '#1d0f28', .4); s.shape(lambda d: d.poly([(1210, 465), (870, 480), (770, 610), (1210, 610)]), '#4a2a4c', '#1d0f28')
    P = 205
    s.shape(lambda d: [d.box(P - w, y, P + w, y + 60) for y, w in ((150, 40), (215, 52), (285, 64), (360, 76), (430, 88))], '#f6dcc0', '#a8706a', .6)
    s.light(lambda d: [d.box(P - w + 9 + i * (2 * w - 18) / n, y + 26, P - w + 17 + i * (2 * w - 18) / n, y + 50) for y, w, n in ((150, 40, 4), (215, 52, 5), (285, 64, 6), (360, 76, 7), (430, 88, 8)) for i in range(n)], '#ffc860', 1.2, .8)
    s.shape(lambda d: [d.box(P - 3, 60, P + 3, 130)] + [d.poly(curve([(P - w - 42, y + 16), (P - w * .6, y), (P, y - 26), (P + w * .6, y), (P + w + 42, y + 16)], 40) + [(P + w, y + 22), (P - w, y + 22)]) for y, w in ((142, 40), (207, 52), (277, 64), (352, 76), (422, 88))], '#5a2a50', '#2d1434', 1)
    def shogun(d):
        x, y = 960, 575; d.poly([(x - 75, y - 150), (x + 75, y - 150), (x + 52, y - 70), (x + 88, y), (x - 88, y), (x - 52, y - 70)]); d.disc(x, y - 185, 30); d.poly([(x - 52, y - 180), (x - 34, y - 215), (x + 34, y - 215), (x + 52, y - 180)]); d.poly([(x - 118, y - 125), (x - 100, y - 165), (x - 50, y - 160), (x - 62, y - 95)]); d.poly([(x + 118, y - 125), (x + 100, y - 165), (x + 50, y - 160), (x + 62, y - 95)])
        for q in (-1, 1): d.taper(curve([(x + q * 14, y - 212), (x + q * 50, y - 245), (x + q * 46, y - 290)], 50), 8, 1.5)
        d.line([(x - 90, y - 110), (x - 125, y - 60)], 22); d.line([(x + 90, y - 110), (x + 120, y - 58)], 22); d.poly(curve([(x - 118, y - 62), (x - 180, y - 160), (x - 205, y - 265)], 30) + curve([(x - 196, y - 262), (x - 170, y - 160), (x - 108, y - 66)], 30))
    s.shape(shogun, '#7a2436', '#1a0a1a', 1); s.light(lambda d: [d.poly([(938, 388), (955, 394), (940, 397)]), d.poly([(982, 388), (965, 394), (980, 397)])], '#ffe060', 1.8, 2.6)
    s.shape(lambda d: [d.taper(curve([(1200, 250), (1110, 170), (1010, 130), (900, 95)], 100), 15, 3), d.taper(curve([(1130, 185), (1080, 95), (1020, 40)], 80), 9, 2)], '#4a2233', '#2a1220', .5)
    def bloom(d):
        for _ in range(150): t = s.r.random(); d.disc(1210 - 330 * t + s.r.gauss(0, 34), 215 - 150 * t + s.r.gauss(0, 34), s.r.uniform(6, 15))
    s.shape(bloom, '#e87f9f', '#d0587f', .6); s.shape(bloom, '#ffc4d4', '#f08fae', .5, alpha=.9); s.dots(110, '#ffb0c8', (1.2, 3.6), blur=.5); s.save('hinokawa')


def port():
    s = undersea(9, '#0a5a62', '#04202a', '#9fffe0'); s.shape(lambda d: d.hills(s.r, 400, 130, 130, True), '#0f5a66', '#083a48', .2); s.haze(410, '#1a7f80', .5, 70)
    s.shape(lambda d: [d.poly([(118, 480), (132, 210), (178, 210), (192, 480)]), d.box(122, 196, 188, 212), d.box(136, 160, 174, 198), d.poly([(128, 162), (155, 130), (182, 162)])], '#8fc4b8', '#24525a', .8)
    s.light(lambda d: [d.disc(155, 180, 13), d.poly([(160, 176), (1210, -20), (1210, 210), (160, 186)], 75)], '#ffe59a', 7, 1.1)
    s.shape(lambda d: [z for x, w, h in ((265, 86, 88), (360, 78, 118), (440, 70, 80), (1040, 92, 110), (1135, 80, 82)) for z in (d.box(x - w / 2, 490 - h, x + w / 2, 490), d.poly([(x - w * .62, 492 - h), (x, 452 - h), (x + w * .62, 492 - h)]))], '#4f8f8c', '#173f4a', .7)
    s.light(lambda d: [d.box(x + i * 22 - 5, y, x + i * 22 + 5, y + 14) for x, y in ((265, 428), (360, 400), (360, 440), (440, 432), (1040, 405), (1040, 445), (1135, 432)) for i in (-1, 1)], '#8fffd0', 2, 1.1)
    s.shape(lambda d: d.hills(s.r, 500, 14, 150), '#2a7f7c', '#0a3a44', .3)
    def rot(p, a=-.13, cx=740, cy=470): return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in p]
    s.shape(lambda d: [d.line(rot([(x, 440), (x, t)]), 9) for x, t in ((610, 175), (740, 115), (865, 190))] + [d.line(rot([(x - w, y), (x + w, y)]), 6) for x, y, w in ((610, 225, 62), (610, 310, 74), (740, 170, 76), (740, 275, 92), (865, 240, 58), (865, 320, 66))] + [d.line(rot([(930, 430), (1040, 370)]), 7)], '#6a5a40', '#2d2a22', .6)
    def sails(d):
        for x, y0, y1, w in ((610, 228, 305, 60), (740, 173, 270, 74), (740, 280, 370, 88), (865, 243, 315, 55)):
            p = [(x - w, y0), (x + w, y0), (x + w * .9, y1 - 8)] + [(x + w * .9 - i * w * .3, y1 - s.r.uniform(0, 42)) for i in range(1, 6)] + [(x - w * .9, y1)]; d.poly(rot(p))
        for x, y in ((720, 215), (770, 330), (620, 262)): d.poly(rot([(x, y), (x + 22, y + 9), (x + 6, y + 30)]), 0)
    s.shape(sails, '#c8ecd8', '#4f9288', .6, alpha=.85)
    s.shape(lambda d: d.poly(rot([(495, 380), (560, 385), (580, 425), (880, 425), (930, 405), (985, 415), (935, 505), (880, 545), (590, 545), (530, 500)])), '#7a5a38', '#1f2420', .9)
    s.shape(lambda d: [d.line(rot([(530, y), (950, y - 4)]), 2.5) for y in (448, 470, 494, 518)], '#2b2218', alpha=.7); s.shape(lambda d: [d.poly(rot([(680, 470), (735, 460), (752, 500), (712, 528), (672, 508)]))], '#04161c'); s.light(lambda d: [d.box(*rot([(600 + i * 48, 452)])[0], rot([(600 + i * 48, 452)])[0][0] + 15, rot([(600 + i * 48, 452)])[0][1] + 13) for i in (0, 4, 5, 6)] + [d.disc(*rot([(712, 497)])[0], 16)], '#6fffc0', 4, 1.5)
    def captain(d):
        x, y = 1010, 590; d.poly(curve([(x - 34, y - 190), (x - 52, y - 110), (x - 74, y - 5)], 20) + curve([(x + 74, y - 12), (x + 50, y - 110), (x + 34, y - 190)], 20)); d.disc(x, y - 212, 23); d.poly(curve([(x - 58, y - 218), (x - 22, y - 262), (x, y - 250), (x + 22, y - 262), (x + 58, y - 218), (x, y - 232)], 40)); d.line([(x - 34, y - 172), (x - 72, y - 125)], 16); d.line([(x + 34, y - 172), (x + 80, y - 190)], 16); d.poly(curve([(x + 76, y - 186), (x + 112, y - 250), (x + 104, y - 320)], 20) + curve([(x + 96, y - 318), (x + 98, y - 250), (x + 68, y - 196)], 20))
    s.light(captain, '#4fffb8', 16, .75); s.shape(captain, '#c6ffe6', '#1f8f80', .8, alpha=.85); s.shape(lambda d: [d.disc(1001, 377, 5), d.disc(1019, 377, 5)], '#03181c'); s.light(lambda d: [d.disc(1001, 377, 3), d.disc(1019, 377, 3)], '#ffffff', 1.4, 1.6)
    reef(s, 572, '#1d6a68', '#052a34', 18); bubbles(s, 80); s.save('port-mercy')


def meridian():
    s = Scene(10, '#1c1a48', '#6a4a8c', '#f0a878'); s.dots(120, '#ffffff', (.4, 1.3), (0, 0, W, 220), .3); s.glow(600, 260, 300, '#ffcf90', .45)
    s.shape(lambda d: d.gear(600, 240, 250, 34, .05, .8, 0), '#7a5a98', '#b87a8a', .3, alpha=.45)
    def skyline(y, lo, hi, w, roofs=True):
        def f(d):
            x = -20
            while x < W: q = s.r.uniform(.7, 1.3) * w; h = s.r.uniform(lo, hi); d.tower(x + q / 2, H, q, H - y + h, s.r.uniform(15, 55) if s.r.random() < .75 else 1); x += q * .97
        return f
    s.shape(skyline(420, 10, 110, 52), '#6b4f8c', '#a86f88', .3); s.haze(440, '#f0b08a', .45, 60)
    X = 600
    s.shape(lambda d: [d.box(X - 62, 190, X + 62, 560), d.box(X - 74, 178, X + 74, 194), d.box(X - 74, 335, X + 74, 350), d.poly([(X - 70, 180), (X, 40), (X + 70, 180)]), d.box(X - 3, 12, X + 3, 50)] + [d.tower(X + q * 70, 180, 14, 28, 30) for q in (-1, 1)] + [d.box(X - 110, 400, X + 110, 560)], '#e0b06a', '#4a2c4c', .9)
    s.shape(lambda d: d.disc(X, 263, 56), '#8a5a2c', '#4f2f20', 1); s.shape(lambda d: d.disc(X, 263, 48), '#fff3cc', '#ffcf80'); s.glow(X, 263, 95, '#ffd890', .4)
    s.shape(lambda d: [d.line([(X + 38 * math.cos(i * math.pi / 6), 263 + 38 * math.sin(i * math.pi / 6)), (X + 45 * math.cos(i * math.pi / 6), 263 + 45 * math.sin(i * math.pi / 6))], 3.5) for i in range(12)] + [d.line([(X, 263), (X - 20, 240)], 6), d.line([(X, 263), (X + 6, 224)], 4), d.disc(X, 263, 5)], '#3a2030')
    def ship(x, y, z):
        s.shape(lambda d: [d.disc(x, y, 78 * z, flat=.42), d.poly([(x + 52 * z, y - 6 * z), (x + 100 * z, y - 34 * z), (x + 92 * z, y), (x + 100 * z, y + 34 * z), (x + 52 * z, y + 6 * z)])], '#f0c890', '#7a4650', .9); s.shape(lambda d: [d.line([(x + q * 78 * z, y - 30 * z * (1 - q * q) ** .5), (x + q * 90 * z, y + 30 * z * (1 - q * q) ** .5)], 2 * z) for q in (-.55, -.1, .35)], '#6a3a44', alpha=.8)
        s.shape(lambda d: [d.poly([(x - 34 * z, y + 46 * z), (x + 34 * z, y + 46 * z), (x + 24 * z, y + 62 * z), (x - 26 * z, y + 62 * z)])] + [d.line([(x + q * z, y + 28 * z), (x + q * z, y + 48 * z)], 1.6 * z) for q in (-26, 26)], '#8a5530', '#3a2028', .8); s.light(lambda d: [d.disc(x + q * z, y + 54 * z, 3 * z) for q in (-14, 0, 14)], '#ffdc80', 1.4, 1.6)
    ship(245, 150, 1.15); ship(985, 115, .85); ship(850, 235, .5)
    s.shape(skyline(500, 10, 95, 78), '#3d2c5e', '#1c1433', .6)
    def windows(d):
        for _ in range(170): x, y = s.r.uniform(0, W), s.r.uniform(470, 585); d.box(x, y, x + 5, y + 8, s.r.randint(120, 255))
    s.light(windows, '#ffc860', .9, 1); s.shape(lambda d: [d.gear(110, 560, 95, 18, .1), d.gear(245, 610, 62, 13, .3), d.gear(1090, 565, 105, 20, .2), d.gear(945, 612, 60, 12)], '#d29a4c', '#4a2a26', 1)
    s.dots(90, '#ffd890', (.6, 2.2)); s.save('meridian')


def damage():
    s = undersea(12, '#0a4a62', '#04161f', '#9fe8ff'); s.shape(lambda d: d.hills(s.r, 430, 90, 120, True), '#0d4356', '#062430', .2); s.haze(420, '#1a6f88', .4, 70)
    s.shape(lambda d: [d.temple(230, 480, 260, 190), d.temple(1000, 480, 210, 150)], '#6fa8b4', '#1b4a58', .6)
    s.shape(lambda d: d.hills(s.r, 505, 14, 150), '#c2a05c', '#4a3a22', .3)
    from PIL import ImageFont
    def number(text, x, y, size, colour, edge=None, glow=0.0):
        font = ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', size * K)
        put = lambda w: lambda d: d.d.text((x * K, y * K), text, font=font, fill=255, anchor='mm', stroke_width=round(w * K), stroke_fill=255)
        if glow: s.light(put(3), colour, 16, glow)
        s.shape(put(4), edge or '#0a0c10', blur=.4, alpha=1 if edge else .75); s.shape(put(0), colour, colour)
    number('1,250', 210, 300, 50, '#FFE066'); number('2,500', 415, 185, 64, '#38F2FF', '#063A4A', .5); number('3,750', 640, 320, 104, '#FF3B30', '#FFB703', 1.1)
    number('420', 850, 205, 34, '#7CFF3B', '#10300A', .4); number('‹1,250›', 1000, 330, 60, '#E056FD', '#2E0A3A', .8)
    def spark(x, y, r): s.light(lambda d: [d.poly([(x - r, y), (x, y - r * .09), (x + r, y), (x, y + r * .09)]), d.poly([(x, y - r), (x + r * .09, y), (x, y + r), (x - r * .09, y)])], '#ffd060', 1.2, 2.2)
    spark(475, 265, 46); spark(815, 375, 38); spark(760, 245, 24); bubbles(s, 60); s.save('damage')


ALL = {f.__name__: f for f in (damage, story, heroes, land, waterc, dungeon, cinder, fjord, hino, port, meridian)}
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
