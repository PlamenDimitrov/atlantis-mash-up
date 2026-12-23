"""Paints the battle controls after game/inspiring images/game menu controls design.webp: python build_hud_art.py
Writes game/ui/hud/T_Hud.png, 1024 x 1024. HudArt.h knows the cells:
  top half     sword button, joystick base (512 each)
  third row    skill ring, HERO button, joystick knob, dark glass button (256 each)
  last rows    glyphs of 128: see GLYPHS (5 a row), and right of them the MOB button (256)."""
import math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ui", "hud")
GLYPHS = ["bag", "stats", "tree", "gear", "auto", "skull", "sword", "shield", "coin", "lock"]
A = 3
CREAM, STEEL, GOLD, AQUA = (226, 232, 232), (112, 132, 144), (236, 190, 112), (96, 220, 244)

def disc(n, inner, outer, r=1.0, light=(-.3, -.45)):
    """A round glass: inner colour in the middle, outer at the rim, a soft light from the top left."""
    y, x = np.mgrid[0:n, 0:n]; x = (x + .5)/n*2 - 1; y = (y + .5)/n*2 - 1
    d = np.hypot(x, y)/r; t = np.clip(np.hypot(x - light[0]*r, y - light[1]*r)/(1.45*r), 0, 1)[..., None]
    c = np.array(inner[:3])*(1 - t) + np.array(outer[:3])*t; a = np.clip((1 - d)*n*r/2, 0, 1)*(inner[3]*(1 - t[..., 0]) + outer[3]*t[..., 0])
    return Image.fromarray(np.dstack([c, a]).clip(0, 255).astype(np.uint8), "RGBA")
def ring(n, r, w, top, low, a0=0, a1=360):
    """A metal ring: light on top, dark below. r and w as parts of the half size."""
    m = Image.new("L", (n, n)); k = n/2; d = ImageDraw.Draw(m); d.arc([k - r*k, k - r*k, k + r*k, k + r*k], a0, a1, fill=255, width=max(1, round(w*k)))
    g = np.linspace(0, 1, n)[:, None, None]; c = np.broadcast_to(np.array(top)*(1 - g) + np.array(low)*g, (n, n, 3)).astype(np.uint8)
    im = Image.fromarray(c, "RGB").convert("RGBA"); im.putalpha(m); return im
def glow(im, col, blur, power=1.0):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v*power))); g = Image.new("RGBA", im.size, col + (0,)); g.putalpha(a); return g
def stack(*ims):
    o = Image.new("RGBA", ims[0].size)
    for i in ims: o = Image.alpha_composite(o, i)
    return o
def draw(n, f): im = Image.new("RGBA", (n, n)); f(ImageDraw.Draw(im), n/100); return im
def poly(d, k, p, c): d.polygon([(x*k, y*k) for x, y in p], fill=c + (255,))
def line(d, k, p, w, c):
    d.line([(x*k, y*k) for x, y in p], fill=c + (255,), width=round(w*k), joint="curve")
    for x, y in (p[0], p[-1]): d.ellipse([(x - w/2)*k, (y - w/2)*k, (x + w/2)*k, (y + w/2)*k], fill=c + (255,))
def arc(cx, cy, r, a0, a1, n=40): return [(cx + r*math.cos(math.radians(a0 + (a1 - a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]

def sword(n):
    def blade(d, k):
        def q(a, b): return (50 - (a + b)*.7071, 50 + (b - a)*.7071)          # a along the blade (up left), b across
        poly(d, k, [q(-14, -5), q(29, -5), q(39, 0), q(-14, 0)], (236, 246, 250)); poly(d, k, [q(-14, 5), q(29, 5), q(39, 0), q(-14, 0)], (142, 168, 184))
        line(d, k, [q(-12, 0), q(30, 0)], .9, (90, 118, 138)); line(d, k, [q(-15, -12.5), q(-15, 12.5)], 5.4, (120, 78, 34)); line(d, k, [q(-14.6, -12), q(-14.6, 12)], 3.4, GOLD)
        line(d, k, [q(-18, 0), q(-29, 0)], 5.4, (92, 52, 28)); [line(d, k, [q(-20 - 3*i, -2), q(-19 - 3*i, 2)], 1, (176, 112, 62)) for i in range(4)]
        poly(d, k, [q(-29, 0), q(-32, -4.4), q(-36, 0), q(-32, 4.4)], GOLD); poly(d, k, [q(-15, -3), q(-12, 0), q(-15, 3), q(-18, 0)], AQUA)
    def ways(d, k):                      # arrows across the blade, where the sword slides: up right to HERO, down left to MOB
        for s in (1, -1):
            q = lambda a, b: (50 + s*(a + b)*.7071, 50 - s*(a - b)*.7071)      # a towards the button, b across
            for a, w, c in ((13.5, 2.6, (214, 126, 40)), (20, 3.4, (255, 178, 66)), (27, 4.2, (255, 226, 150))):
                line(d, k, [q(a - 5.5, -8), q(a, 0), q(a - 5.5, 8)], w, c)
    b, s = draw(n, blade), draw(n, ways)
    rim = stack(ring(n, .86, .10, (92, 64, 34), (44, 30, 18)), ring(n, .85, .065, (255, 224, 156), (168, 112, 50)), ring(n, .765, .014, (120, 92, 56), (220, 170, 100)))
    out = stack(*(ring(n, .945, .02, AQUA, (60, 170, 210), a, a + 66) for a in (12, 102, 192, 282)))
    return stack(glow(out, AQUA, n*.018, 1.6), glow(rim, (4, 12, 18), n*.012), disc(n, (44, 62, 76, 236), (8, 14, 22, 244), .85), glow(s, (255, 150, 40), n*.02, 1.1), s, glow(b, (6, 12, 18), n*.01, 1.3), b, rim, out)
def stick(n):
    def ticks(d, k):
        for i in range(48):
            a = math.radians(i*7.5); c, s = math.cos(a), math.sin(a); big = i % 6 == 0; r = 32 if big else 36
            line(d, k, [(50 + 38.5*c, 50 + 38.5*s), (50 + r*c, 50 + r*s)], 1.1 if big else .45, (GOLD if i % 12 == 0 else AQUA))
        for a in range(0, 360, 90): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); poly(d, k, [(50 + 27*c, 50 + 27*s), (50 + 23.5*c - 3*s, 50 + 23.5*s + 3*c), (50 + 23.5*c + 3*s, 50 + 23.5*s - 3*c)], AQUA)
    t = draw(n, ticks); r = stack(ring(n, .95, .035, (120, 196, 214), (52, 100, 122)), *(ring(n, .87, .012, AQUA, AQUA, a, a + 50) for a in (20, 110, 200, 290)))
    return stack(glow(r, (2, 10, 16), n*.012), disc(n, (40, 60, 72, 120), (10, 22, 32, 165), .94), glow(t, AQUA, n*.008, .6), t, r)
def skill(n):
    r = stack(ring(n, .9, .10, (20, 48, 70), (8, 20, 32)), ring(n, .885, .06, (150, 226, 255), (44, 126, 190)))
    return stack(glow(ring(n, .9, .05, AQUA, AQUA), (70, 180, 255), n*.03, 1.3), r)
def target(n, inner, outer, rim, face):
    """A bright round button with a face on it: whom the sword goes for."""
    f = draw(n, face)
    return stack(disc(n, inner, outer, .9), glow(f, (4, 8, 12), n*.02, 1.4), f, ring(n, .95, .13, (18, 24, 30), (8, 10, 14)), ring(n, .93, .08, *rim))
def hero(n):
    def f(d, k):
        P = lambda p, c: poly(d, k, p, c)
        P([(16, 88), (20, 72), (36, 64), (64, 64), (80, 72), (84, 88)], (28, 108, 132)); P([(30, 88), (34, 70), (66, 70), (70, 88)], (58, 172, 192))      # shoulders
        P([(41, 54), (59, 54), (61, 72), (50, 78), (39, 72)], (198, 140, 100))
        P([(31, 38), (69, 38), (67, 58), (50, 70), (33, 58)], (246, 196, 150)); P([(50, 38), (69, 38), (67, 58), (50, 70)], (222, 164, 120))               # face
        P(arc(50, 26, 22, 200, 340) + [(66, 30), (34, 30)], (206, 52, 44)); P(arc(50, 26, 17, 205, 335) + [(62, 28), (38, 28)], (246, 104, 72))        # crest
        P(arc(50, 40, 24, 180, 360) + [(74, 62), (65, 68), (63, 46), (54, 46), (52, 60), (48, 60), (46, 46), (37, 46), (35, 68), (26, 62)], (240, 186, 88))    # helmet: cheeks and nose bar
        P(arc(50, 40, 24, 270, 360) + [(74, 62), (65, 68), (63, 46), (54, 46), (52, 60), (50, 60)], (196, 132, 52)); line(d, k, [(29, 41), (71, 41)], 2.6, (255, 232, 168))
        for x in (41.5, 58.5): d.ellipse([(x - 3)*k, 49*k, (x + 3)*k, 55*k], fill=(24, 60, 84, 255))
    return target(n, (70, 196, 214, 255), (12, 62, 88, 255), ((255, 232, 170), (190, 126, 52)), f)
def mob(n):
    def f(d, k):
        P = lambda p, c: poly(d, k, p, c)
        for s in (1, -1):
            X = lambda p: [(50 + (x - 50)*s, y) for x, y in p]
            P(X([(34, 42), (20, 36), (13, 14), (24, 25), (42, 29)]), (238, 222, 186)); P(X([(34, 42), (20, 36), (13, 14), (20, 32), (38, 36)]), (176, 150, 112))      # horns
        P([(27, 38), (38, 26), (62, 26), (73, 38), (74, 54), (66, 64), (34, 64), (26, 54)], (244, 238, 222)); P([(50, 26), (62, 26), (73, 38), (74, 54), (66, 64), (50, 64)], (208, 196, 174))
        P([(35, 62), (65, 62), (62, 84), (38, 84)], (226, 216, 196)); P([(32, 44), (46, 49), (44, 58), (33, 57)], (40, 8, 10)); P([(68, 44), (54, 49), (56, 58), (67, 57)], (40, 8, 10))
        for x in (39.5, 60.5): d.ellipse([(x - 3.4)*k, 50*k, (x + 3.4)*k, 56.8*k], fill=(255, 96, 32, 255))
        P([(50, 57), (45, 65), (55, 65)], (40, 8, 10)); line(d, k, [(37, 73), (63, 73)], 2.4, (60, 16, 18)); [line(d, k, [(x, 67), (x, 82)], 2, (60, 16, 18)) for x in (43, 50, 57)]
    return target(n, (226, 70, 52, 255), (92, 10, 18, 255), ((255, 158, 118), (150, 36, 30)), f)
def knob(n): return stack(disc(n, (92, 116, 130, 255), (22, 34, 44, 255), .8), ring(n, .84, .09, (255, 222, 156), (170, 112, 52)), ring(n, .60, .02, (150, 176, 188), (50, 66, 78)))
def button(n): return stack(disc(n, (66, 82, 92, 225), (16, 24, 32, 235), .93), ring(n, .95, .075, (30, 38, 44), (12, 16, 20)), ring(n, .94, .045, (168, 184, 190), (70, 84, 92)))

def glyph(name, n):
    def f(d, k):
        c, dark = CREAM, (36, 48, 58); L = lambda p, w=6, col=c: line(d, k, p, w, col); F = lambda p, col=c: poly(d, k, p, col); O = lambda x, y, r, col=c: d.ellipse([(x - r)*k, (y - r)*k, (x + r)*k, (y + r)*k], fill=col + (255,))
        if name == "bag": L(arc(50, 34, 13, 180, 360), 6); F([(26, 38), (74, 38), (81, 72), (75, 82), (25, 82), (19, 72)]); F([(26, 38), (74, 38), (70, 55), (30, 55)], (168, 180, 184)); F([(43, 49), (57, 49), (57, 63), (43, 63)], GOLD)
        elif name == "stats": [F([(x, y), (x + 17, y), (x + 17, 80), (x, 80)]) for x, y in ((20, 60), (41, 42), (62, 22))]
        elif name == "tree": L([(50, 30), (50, 52), (24, 52), (24, 70)], 5); L([(50, 52), (76, 52), (76, 70)], 5); L([(50, 52), (50, 70)], 5); O(50, 26, 12); [O(x, 73, 9.5) for x in (24, 50, 76)]
        elif name == "gear": [L([(50 + 22*math.cos(a), 50 + 22*math.sin(a)), (50 + 33*math.cos(a), 50 + 33*math.sin(a))], 11) for a in (math.pi*i/4 for i in range(8))]; O(50, 50, 26); O(50, 50, 11, dark)
        elif name == "auto":                                                     # a sword inside two arrows going round
            for t in (0, 180):
                L(arc(50, 50, 38, t + 200, t + 322), 7); a = math.radians(t + 326); c0, s0 = math.cos(a), math.sin(a)
                F([(50 + 25*c0, 50 + 25*s0), (50 + 51*c0, 50 + 51*s0), (50 + 38*c0 - 19*s0, 50 + 38*s0 + 19*c0)])
            F([(66, 31), (66, 40), (46, 60), (39, 53), (58, 33)]); L([(35, 50), (49, 64)], 5, GOLD); L([(39, 60), (32, 67)], 6, (190, 140, 84))
        elif name == "skull": O(50, 43, 28); F([(34, 62), (66, 62), (64, 84), (36, 84)]); O(39, 46, 8, dark); O(61, 46, 8, dark); F([(50, 54), (45, 63), (55, 63)], dark); [L([(x, 73), (x, 84)], 2.4, dark) for x in (43, 50, 57)]
        elif name == "sword": F([(82, 14), (85, 28), (42, 70), (31, 59), (70, 17)]); L([(24, 52), (48, 76)], 7, GOLD); L([(30, 70), (17, 83)], 8, (190, 140, 84))
        elif name == "shield": F([(50, 13), (82, 24), (79, 56), (50, 88), (21, 56), (18, 24)]); F([(50, 22), (73, 30), (71, 53), (50, 77)], (150, 172, 184))
        elif name == "coin": O(50, 50, 36, (176, 112, 26)); O(50, 48, 34, (255, 196, 66)); O(50, 48, 25, (222, 150, 36)); F([(50, 30), (62, 48), (50, 66), (38, 48)], (255, 226, 130))
        elif name == "lock": L(arc(50, 42, 15, 180, 360) + [(65, 52)], 6, (120, 140, 152)); L([(35, 42), (35, 52)], 6, (120, 140, 152)); F([(26, 48), (74, 48), (74, 82), (26, 82)], (120, 140, 152)); O(50, 63, 6, dark)
    g = draw(n, f); return stack(glow(g, (2, 6, 10), n*.03, 1.2), g)

if __name__ == "__main__":
    W = Image.new("RGBA", (1024, 1024)); put = lambda im, x, y, s: W.paste(im.resize((s - 8, s - 8), Image.LANCZOS), (x + 4, y + 4))
    put(sword(512*A), 0, 0, 512); put(stick(512*A), 512, 0, 512)
    for i, f in enumerate((skill, hero, knob, button)): put(f(256*A), 256*i, 512, 256)
    for i, g in enumerate(GLYPHS): put(glyph(g, 128*A), 128*(i % 5), 768 + 128*(i//5), 128)
    put(mob(256*A), 768, 768, 256)
    W.save(os.path.join(OUT, "T_Hud.png")); bg = Image.new("RGBA", W.size, (176, 160, 120, 255)); Image.alpha_composite(bg, W).convert("RGB").save(os.path.join(os.environ.get("TEMP", OUT), "hud_sheet.png"))
