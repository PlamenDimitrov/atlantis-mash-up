"""Paints the experience bar at the bottom of the screen: python build_exp_bar.py
Writes game/ui/hud/T_ExpBar.png, 1024 x 512. SExpBar in PlayerHud.cpp knows the cells:
  0,0      256 x 256   the medallion of the level
  0,256   1024 x 64    the empty bar: a trough in a bronze rim, pointed at its right end
  0,320   1024 x 32    the filling, teal to yellow
  0,352   16 x 64 x 80 carved numbers: GLYPHS;  0,432 the same as their glow, white: tinted in the game
The numbers are our own: drawn with a flat pen, as Greek and Roman stone letters were."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from build_hud_art import OUT, disc, ring, glow, stack
GLYPHS = "0123456789,/%XP."
K = 6
def arc(cx, cy, rx, ry, a0, a1, n=70): return [(cx + rx*math.cos(math.radians(a0 + (a1 - a0)*i/n)), cy + ry*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]
SIX = [[(43, 5), (33, 13), (23, 26), (15, 42), (12, 56), (11.5, 68)], arc(30, 68, 18.5, 27, 0, 360)]
SHAPES = {
    "0": [arc(30, 50, 20, 45, 0, 360)], "1": [[(31, 5), (31, 95)], [(31, 6), (16, 19)], [(17, 96), (45, 96)]],
    "2": [arc(29, 28, 18, 23, 190, 385) + [(12, 93)], [(12, 95), (49, 95)], [(49, 95), (51, 83)]],
    "3": [arc(28, 27, 17, 22, 205, 445), arc(27, 72, 20, 24, -88, 155)], "4": [[(40, 95), (40, 5), (8, 68), (54, 68)], [(29, 96), (51, 96)]],
    "5": [[(47, 6), (18, 6), (15, 45)], [(47, 6), (49, 0)], arc(27, 68, 21, 27, -125, 150)], "6": SIX, "7": [[(10, 6), (50, 6), (24, 95)], [(10, 6), (9, 18)]],
    "8": [arc(30, 27, 15.5, 22, 0, 360), arc(30, 72, 19.5, 24, 0, 360)], "9": [[(60 - x, 100 - y) for x, y in p] for p in SIX],
    ",": [[(31, 90), (31, 96), (25, 108)]], "/": [[(46, 0), (14, 102)]], ".": [[(30, 93), (30, 95)]],
    "%": [[(50, 2), (10, 98)], arc(12, 24, 9, 17, 0, 360), arc(48, 76, 9, 17, 0, 360)],
    "X": [[(10, 5), (50, 95)], [(50, 5), (10, 95)], [(3, 5), (18, 5)], [(42, 5), (57, 5)], [(3, 95), (18, 95)], [(42, 95), (57, 95)]],
    "P": [[(17, 5), (17, 95)], [(8, 5), (26, 5)], [(8, 95), (27, 95)], arc(22, 28, 25, 22.5, -90, 90)]}

def mask(g):
    """One number in its 64 x 80 cell: a pen wide across and thin along."""
    im = Image.new("L", (64*K, 80*K)); d = ImageDraw.Draw(im); s = .60*K; ox, oy = 32*K - 30*s, 9*K
    rx, ry = (6.2, 6.2) if g in ",." else (5.0, 3.6) if g == "%" else (8.0, 4.9)
    for path in SHAPES[g]:
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0)*3))
            for i in range(n + 1):
                x, y = x0 + (x1 - x0)*i/n, y0 + (y1 - y0)*i/n; d.ellipse([ox + (x - rx)*s, oy + (y - ry)*s, ox + (x + rx)*s, oy + (y + ry)*s], fill=255)
    return im
def carved(m):
    """Gold with a light upper left edge, dark round it."""
    h, w = m.size[1], m.size[0]; t = np.linspace(0, 1, h)[:, None, None]; stops = np.array([[255, 250, 222], [255, 226, 140], [232, 168, 66], [255, 214, 120]], float)
    p = np.clip((t*h/K - 9)/62, 0, 1)*3; i = np.minimum(p.astype(int), 2); c = stops[i[..., 0]]*(1 - (p - i)) + stops[i[..., 0] + 1]*(p - i); c = np.repeat(c, w, 1)
    a = np.asarray(m, float)/255; b = np.asarray(m.filter(ImageFilter.GaussianBlur(K*1.1)), float)/255
    edge = np.roll(np.roll(b, K, 0), K, 1) - np.roll(np.roll(b, -K, 0), -K, 1); c = c - edge[..., None]*np.where(edge[..., None] < 0, 90, 150)*a[..., None]
    gold = Image.fromarray(np.dstack([c, a*255]).clip(0, 255).astype(np.uint8), "RGBA")
    return stack(glow(gold, (3, 22, 28), K*.9, 2.6), gold)
def medallion(n):
    k = n/100; keys = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(keys)
    for i in range(24):                                             # a Greek key round the rim, and four sea stones
        if i % 6 == 0: continue
        q = lambda r, a: (50*k + r*k*math.cos(math.radians(i*15 + a)), 50*k + r*k*math.sin(math.radians(i*15 + a)))
        d.line([q(37.4, -5), q(42.6, -5), q(42.6, 4), q(39, 4), q(39, -1)], fill=(70, 40, 14, 255), width=round(1.15*k), joint="curve")
    gems = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(gems)
    for a in range(0, 360, 90):
        x, y = 50 + 40*math.cos(math.radians(a)), 50 + 40*math.sin(math.radians(a))
        for r, c in ((5.6, (84, 50, 20)), (4.5, (20, 150, 160)), (2.6, (130, 246, 236))): d.polygon([((x + dx*r)*k, (y + dy*r)*k) for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))], fill=c + (255,))
    rim = stack(ring(n, .93, .24, (74, 46, 20), (38, 24, 12)), ring(n, .91, .20, (255, 226, 150), (176, 112, 46)), ring(n, .72, .025, (120, 76, 30), (255, 220, 140)))
    return stack(glow(ring(n, .93, .06, (0, 0, 0), (0, 0, 0)), (60, 230, 220), n*.014, 1.5), disc(n, (18, 122, 134, 255), (3, 26, 38, 255), .74), rim, keys, gems)
def bar(w, h):
    im = Image.new("RGBA", (w*3, h*3)); d = ImageDraw.Draw(im); W, H = w*3, h*3
    def shape(m, c): tip = H*.42; d.polygon([(0, m), (W - tip - m*.4, m), (W - 12 - m*1.1, H/2), (W - tip - m*.4, H - m), (0, H - m)], fill=c)
    shape(12, (40, 24, 10, 255)); shape(17, (236, 184, 98, 255)); shape(24, (110, 68, 28, 255)); shape(29, (4, 20, 28, 238))
    g = np.asarray(im).astype(float); y = np.linspace(1.18, .72, H)[:, None, None]; g[..., :3] = (g[..., :3]*y).clip(0, 255); return Image.fromarray(g.astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
def filling(w, h):
    x = np.linspace(0, 1, w)[None, :, None]; y = np.linspace(0, 1, h)[:, None, None]; s = np.array([[4, 74, 92], [8, 128, 134], [70, 168, 116], [246, 190, 52]], float); p = x*3; i = np.minimum(p.astype(int), 2)[0, :, 0]; f = p - i[None, :, None]
    c = s[i][None]*(1 - f) + s[i + 1][None]*f; light = np.where(y < .42, 1.28 - y*.4, .98 - (y - .42)*.65); c = c*light + np.where(y < .42, 26, 0)
    return Image.fromarray(np.dstack([np.broadcast_to(c, (h, w, 3)), np.full((h, w), 255)]).clip(0, 255).astype(np.uint8), "RGBA")

if __name__ == "__main__":
    W = Image.new("RGBA", (1024, 512)); W.paste(medallion(768).resize((252, 252), Image.LANCZOS), (2, 2)); W.paste(bar(1024, 64), (0, 256)); W.paste(filling(1024, 32), (0, 320)); wide = []
    for i, g in enumerate(GLYPHS):
        m = mask(g); b = m.getbbox(); wide.append(round((b[2] - b[0])/K + 3)); n = carved(m); W.paste(n.resize((64, 80), Image.LANCZOS), (64*i, 352))
        W.paste(glow(stack(n), (255, 255, 255), K*2.6, 1.7).resize((64, 80), Image.LANCZOS), (64*i, 432))
    W.save(os.path.join(OUT, "T_ExpBar.png")); print("advance of each number in cell units:", wide)
