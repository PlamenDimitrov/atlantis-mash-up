"""The Rifle hero's water revolver: the shapes of the present one, teal enamel, brass, a glass water cylinder with fish.
blender -b --factory-startup --python build.py
Static mesh in metres, barrel +X, up +Z, origin as game/characters/rifle/gear/rifle_revolver_hq_lod0.fbx."""
import math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# ---------- painting (system python with PIL; the drone's method, medic/drone/build.py) ----------
def hx(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
S, PAD = 4, 8
class Canvas:
    def __init__(c, w, h, bg):
        from PIL import Image
        c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
    def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in P]
    def mask(c, P):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=255); return m
    def put_mask(c, m, col, blur, glow):
        from PIL import Image, ImageFilter
        m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
        if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
    def fill(c, P, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, hx(col), blur, glow)
    def line(c, P, w, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BS)
    def clip(c, other, P):        # lay another canvas of the same size on this one, inside P only
        m = c.mask(P); c.im.paste(other.im, (0, 0), m); c.gl.paste(other.gl, (0, 0), m)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))
BR, BD, BL, BS, LN = "#b98a4a", "#7a5024", "#e3bd78", "#fff0c0", "#38210f"
def fish(c, x, y, s, k, body, fin):        # the drone's fish, s = size, k = +1 looks left, -1 looks right
    g = lambda pts: [(x + a*k*s, y + b*s) for a, b in pts]; circ = lambda r, n=14: [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)) for i in range(n)]
    c.fill(g([(8.5, 0), (17.4, -8.2), (15, 0), (17.4, 8.2)]), LN); c.fill(g([(-13.6, 0), (-6.4, -7.8), (3, -8.4), (11.4, 0), (3, 7.3), (-6.4, 6.9)]), LN); c.fill(g([(-4, -6), (2, -12.4), (7, -5)]), LN)
    c.fill(g([(10, 0), (15.8, -6), (14, 0), (15.8, 6)]), fin); c.fill(g([(-11.8, 0), (-5.4, -6.4), (3, -6.8), (10.5, 0), (3, 5.8), (-5.4, 5.4)]), body); c.fill(g([(-9, 1.4), (0, 1.8), (7.5, .8), (2, 4.6), (-5, 4.2)]), "#f4e8b0", .4, .9)
    c.fill(g([(-3, -6.2), (2, -11), (5.4, -5.6)]), fin); c.line(g([(-3.2, -4.6), (-1.6, 0), (-3.2, 4)]), .8*s, fin); c.fill(g([(0, 2), (5, 4), (1, 5.4)]), fin)
    c.fill(g([(-7.4 + a, -1.5 + b) for a, b in circ(2.5)]), "#ffffff"); c.fill(g([(-7.8 + a, -1.5 + b) for a, b in circ(1.7)]), "#0e1c26"); c.fill(g([(-8.3 + a, -2.1 + b) for a, b in circ(.65)]), "#ffffff")
def bubble(c, x, y, r): c.ell(x, y, r, r, "#d6fbff", 0, .85, 90); c.ell(x, y, r*.68, r*.68, "#56bfdc", 0, .9, 0); c.ell(x - r*.3, y - r*.3, r*.26, r*.26, "#ffffff", 0, 1, 140)
def weed(c, x, y, h, col, s=1):
    for i in (-1, 0, 1):
        P = [(x + (i*5 + 4*math.sin(t*.9 + i))*s, y - h*(1 - .22*abs(i))*t/7) for t in range(8)]; c.line(P, 3.8*s, "#1c4f38"); c.line([(a - .4, b) for a, b in P], 2.2*s, col)
def coral(c, x, y, s, col, lite):
    B = [[(0, 0), (-1, -14), (2, -30)], [(-1, -9), (-9, -18), (-11, -28)], [(-6, -16), (-15, -19)], [(0, -13), (9, -21), (12, -31)], [(6, -18), (15, -20)]]
    for w, k in ((5.4, "#4a1a28"), (3.8, col), (1.3, lite)):
        for b in B: c.line([(x + a*s, y + q*s) for a, q in b], w*s, k)
def water(c, w, h, top, bot):
    """Air above, white water line, blue water darker downwards, light rays; top and bot are the window's ends."""
    H = bot - top; X = list(range(-8, w + 9, 4)); wl = top + H*.15; wave = lambda x: wl + 2.2*math.sin(x*.055) + 1.4*math.sin(x*.12 + 2)
    c.rect(-8, -8, w + 8, h + 8, "#a9e8d2"); c.rect(-8, -8, w + 8, top + H*.07, "#7cc4ae", 5, .8)
    for f, col in ((0, "#74dbe6"), (.24, "#4fbfdc"), (.42, "#35a0cc"), (.62, "#2784b6"), (.78, "#1f6c9f")): c.fill([(x, wave(x) if f == 0 else top + H*f) for x in X] + [(w + 8, h + 8), (-8, h + 8)], col, 0 if f == 0 else 9)
    c.line([(x, wave(x)) for x in X], 3.4, "#f1fffc", 0, 1, 110); c.line([(x, wave(x) + 7) for x in X], 1.8, "#b8f6f5", .5, .8)
    for f in (.2, .47, .76): c.fill([(w*f - 9, wl + 6), (w*f + 8, wl + 6), (w*f + 26, top + H*.75), (w*f - 24, top + H*.75)], "#8fe9f2", 6, .3)
    return wl
def sand(c, w, h, y):
    X = list(range(-8, w + 9, 4))
    c.fill([(x, y - 7*math.sin(x*.035 + 1)) for x in X] + [(w + 8, h + 8), (-8, h + 8)], "#cfb27c", 1); c.fill([(x, y + 11 - 4*math.sin(x*.05)) for x in X] + [(w + 8, h + 8), (-8, h + 8)], "#a98850", 2)
def stone(c, x, y, r, col): c.ell(x, y, r + 1.4, r*.8 + 1.4, "#3b2348"); c.ell(x, y, r, r*.8, col); c.ell(x - r*.3, y - r*.3, r*.35, r*.28, "#fff0ff")
def glassshine(c, P, w):        # two diagonal reflections
    for k, (dx, al) in enumerate(((0, .55), (w*1.6, .45))):
        (x0, y0), (x1, y1) = P; a = w if k == 0 else w*.35; c.fill([(x0 + dx, y0), (x0 + dx + a, y0 - 2), (x1 + dx + a, y1), (x1 + dx, y1 + 3)], "#ffffff", .8, al)
def wood(c, w, h):
    c.rect(-8, -8, w + 8, h + 8, "#7b4f2c")
    for i in range(7):
        x = i*w/6; c.rect(x - w/12, -8, x - w/24, h + 8, "#8d5e35", 1.5, .9); c.line([(x, -8), (x, h + 8)], 1.6, "#47291a"); c.line([(x + 2.2, -8), (x + 2.2, h + 8)], .9, "#a9764a", .2, .8)
        c.line([(x + 6, h*.2 + 11*i % 50), (x + 8, h*.5 + 17*i % 40)], 1, "#5c3820", .3, .8)
def metalstrip(c, w, h, base=BR, dark=BD, lite=BL):
    c.rect(-8, -8, w + 8, h + 8, base); c.rect(-8, h*.62, w + 8, h + 8, dark, h*.07, .9); c.rect(-8, h*.14, w + 8, h*.34, lite, h*.05, .95)
def crystal(c, w, h):
    pal = ("#bfeefa", "#6cc6e2", "#94dcee", "#4aa9cc")
    c.rect(-8, -8, w + 8, h + 8, "#6cc6e2", 0, 1, 200); cx, cy = w/2, h/2; K = [(cx, -6), (w + 6, cy), (cx, h + 6), (-6, cy)]
    for i in range(4): c.fill([(cx, cy), K[i], K[(i + 1) % 4]], pal[i], 0, 1, 210)
    for p in K: c.line([(cx, cy), p], 1.6, "#e8fdff")
    c.ell(cx - w*.13, cy - h*.15, w*.09, h*.09, "#ffffff", .8, 1, 255)
# x forward, z up, metres; the origin is the present file's (build_revolver.py: grip near x -0.035, z -0.045)
ISL = dict(side=(8, 8, 420, 372), water=(8, 396, 372, 80), band=(396, 396, 108, 32), barrel=(396, 440, 108, 56), disc=(428, 396, 76, 32) , bore=(440, 8, 64, 64), gold=(440, 88, 64, 64))
ISL["side"] = (8, 8, 416, 372); ISL["disc"] = (440, 168, 64, 64)
SX0, SX1, SZ0, SZ1 = -.100, .130, -.130, .076        # what the side island shows
SS = 1808.0        # its pixels a metre
def sp(x, z): return ((x - SX0)*SS, (SZ1 - z)*SS)
def suv(x, z): a, b = sp(x, z); return uv("side", a/416, b/372)
def tilt(cx, cz, deg):        # a point (along, up) of a part leaning deg as the old grip does
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda a, b: (cx + a*c + b*s, cz - a*s + b*c)
GR = tilt(-.035, -.045, 24); CAP = tilt(-.062, -.105, 24)
GRIP = [GR(a, b) for a, b in ((-.028, .062), (-.028, -.052), (-.020, -.062), (.020, -.062), (.028, -.052), (.030, .012), (.026, .062))]
FRAME = [(-.052, .012), (-.040, -.004), (.108, -.004), (.108, .058), (.088, .064), (-.014, .064), (-.040, .052), (-.052, .038)]

def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BR)); GL = Image.new("L", (512, 512))
    W, H = 416, 372; c = Canvas(W, H, BR); P = lambda pts: [sp(*p) for p in pts]; k = SS
    def shape(pts, base, light=None, dark=None, edge=7):
        Q = P(pts); c.fill(Q, base)
        if light: c.line(Q + Q[:1], edge, light, 1.5)
        c.line(Q + Q[:1], 3, LN)
    # grip: brown leather, brass back strap, stitches, a brass diamond with an aqua drop
    shape(GRIP, "#74452e", "#a56b4a", edge=14)
    plate = [GR(a, b) for a, b in ((-.019, .022), (.019, .022), (.019, -.048), (-.019, -.048))]; shape(plate, "#8a5539", "#5c3424", edge=6)
    for i in range(12):
        for a in (-.0165, .0165): c.line(P([GR(a, .016 - i*.0054), GR(a, .013 - i*.0054)]), 1.6, "#e0c08a")
    d = [GR(0, .006), GR(.015, -.012), GR(0, -.030), GR(-.015, -.012)]; shape(d, BR, BL, edge=5)
    x, y = sp(*GR(0, -.012)); c.ell(x, y, 10, 10, LN); c.ell(x, y, 8, 8, "#5fe6e4", 0, 1, 255); c.ell(x - 3, y - 3, 3, 3, "#ffffff", 0, 1, 255)
    c.line(P([GR(-.026, .058), GR(-.026, -.050)]), 9, BR); c.line(P([GR(-.028, .058), GR(-.028, -.050)]), 3, BL)
    # cap under the grip
    cap = [CAP(a, b) for a, b in ((-.033, .012), (.033, .012), (.033, -.012), (-.033, -.012))]; shape(cap, BR, BL, edge=8); c.line(P([CAP(-.031, -.005), CAP(.031, -.005)]), 5, BD)
    # frame: teal enamel in a brass rim with rivets
    shape(FRAME, BR, BL, edge=10)
    inner = [(-.042, .016), (-.034, .006), (.100, .006), (.100, .050), (.086, .054), (-.012, .054), (-.034, .044), (-.042, .034)]; shape(inner, "#4c837f", "#6fa79f", edge=8)
    for x, z in ((-.030, .030), (-.004, .012), (-.004, .046), (.092, .015)): c.rivet(*sp(x, z), 5.5)
    x, y = sp(-.012, .029); c.ell(x, y, 14, 14, LN); c.ell(x, y, 12, 12, BR); c.ell(x - 2, y - 3, 7, 6, BL, 1.5); c.line([(x - 9, y + 3), (x + 9, y - 3)], 2.6, LN)
    c.put(A, GL, ISL["side"])
    # the glass water cylinder, painted standing (x along the axis, y round it from the top; .27 and .73 are the sides), stored turned
    W, H = ISL["water"][3], ISL["water"][2]; c = Canvas(W, H, "#3fb8de")
    c.rect(-8, -8, W + 8, H + 8, "#4fbfdc"); c.rect(-8, H*.27, W + 8, H*.73, "#2784b6", 9); c.rect(-8, H*.425, W + 8, H*.575, "#cfb27c", 2)
    c.rect(-8, -8, W + 8, H*.105, "#a9e8d2"); c.rect(-8, H*.895, W + 8, H + 8, "#a9e8d2")
    for v, d in ((.105, 1), (.895, -1)): c.line([(x, H*v + 1.8*math.sin(x*.11)) for x in range(-8, W + 9, 4)], 3.2, "#f1fffc", 0, 1, 180); c.line([(x, H*(v + d*.022) + 1.8*math.sin(x*.11)) for x in range(-8, W + 9, 4)], 1.6, "#b8f6f5", .4, .8, 100)
    def side(v, d, body, fin):        # d = +1: down is +y on this side
        at = lambda dy: H*v + d*dy
        for x, dy, r in ((17, -30, 4.5), (28, -21, 3), (58, -36, 3.2)): bubble(c, x, at(dy), r)
        for i in (0, 1): pts = [(13 + 7*i + 3.5*math.sin(t*.9 + i), at(44 - (30 - 8*i)*t/6)) for t in range(7)]; c.line(pts, 3.8, "#1c4f38"); c.line(pts, 2.2, "#4fae6a")
        for tx, ty in ((55, 22), (64, 17), (73, 26)): pts = [(63, at(46)), ((63 + tx)/2, at(34)), (tx, at(ty))]; c.line(pts, 4.6, "#4a1a28"); c.line(pts, 3, "#e0607a")
        f = Canvas(W, H, "#000000"); m = Canvas(W, H, "#000000")
        fish(f, 40, H*v, 2.0, d, body, fin); fish(m, 40, H*v, 2.0, d, "#ffffff", "#ffffff")
        from PIL import Image
        mask = m.im.convert("L").point(lambda q: 255 if q > 40 else 0)
        if d < 0:        # turned over about the fish, so that it stands upright on this side too
            cy = round((H*v + PAD)*S); box = (0, cy - 80*S, f.im.width, cy + 80*S)
            for I in (f.im, mask): I.paste(I.crop(box).transpose(Image.FLIP_TOP_BOTTOM), box[:2])
        c.im.paste(f.im, (0, 0), mask)
    side(.27, 1, "#f08a2c", "#2f9a8c"); side(.73, -1, "#ffc93c", "#d9622c")
    c.line([(9, H*.17), (9, H*.36)], 4, "#ffffff", .8, .7); c.line([(9, H*.64), (9, H*.83)], 4, "#ffffff", .8, .7)
    from PIL import Image
    x, y, w, h = ISL["water"]
    for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((W + 2*PAD, H + 2*PAD), Image.LANCZOS).transpose(Image.TRANSPOSE), (x - PAD, y - PAD))
    for name in ("band", "gold"):
        w, h = ISL[name][2:]; c = Canvas(w, h, BR); metalstrip(c, w, h)
        if name == "band":
            for x in range(8, w, 13): c.rivet(x, h/2, 3.4)
        c.put(A, GL, ISL[name])
    w, h = ISL["barrel"][2:]; c = Canvas(w, h, "#4c837f"); metalstrip(c, w, h, "#4c837f", "#315a59", "#7fbab0")
    for x in (4, w*.42, w*.76): c.rect(x - 4.5, -8, x + 4.5, h + 8, LN); c.rect(x - 3.4, -8, x + 3.4, h + 8, BR); c.rect(x - 2.6, -8, x - .6, h + 8, BL, .4)
    for x in (w*.2, w*.59): c.rect(x - 9, h*.42, x + 9, h*.6, LN); c.rect(x - 7.5, h*.45, x + 7.5, h*.57, "#5fe6e4", 0, 1, 230)
    c.put(A, GL, ISL["barrel"])
    for name in ("disc", "bore"):
        w, h = ISL[name][2:]; c = Canvas(w, h, BR); m = w/2; c.ell(m, m, m*1.5, m*1.5, BD); c.ell(m, m, m*.94, m*.94, LN); c.ell(m, m, m*.88, m*.88, BR); c.ell(m - 3, m - 4, m*.7, m*.66, BL, 3); c.ell(m, m, m*.6, m*.6, BR)
        if name == "disc":
            for i in range(5): a = 2*math.pi*i/5; c.rivet(m + m*.72*math.sin(a), m - m*.72*math.cos(a), 3.6)
            c.ell(m, m, m*.26, m*.26, LN); c.ell(m, m, m*.2, m*.2, BL, 1)
        else: c.ell(m, m, m*.54, m*.54, LN); c.ell(m, m, m*.44, m*.44, "#5fe6e4", 0, 1, 255); c.ell(m, m, m*.27, m*.27, "#24150d", 1.5, 1, 0)
        c.put(A, GL, ISL[name])
    A.save(os.path.join(HERE, "rifle_revolver-water.png")); GL.convert("RGB").save(os.path.join(HERE, "rifle_revolver-water_glow.png")); print("PAINTED")

def side_prism(m, outline, half, cham=0.0):
    """A side view (x, z), thickness 2 half, with a slim brass-strap edge."""
    prism(m, outline, lambda a, b, c: (a, c, b), -half, half, lambda a, b, c: suv(a, b), lambda i, t: suv(*(np.array(outline[i % len(outline)]))) if cham else uv("gold", .2 + .5*(i % 2), .2 + .6*t))
def cyl(m, x0, x1, z, r, n, side_uv, caps=(None, "disc"), flat=False):        # along x; angle 0 = top
    P = lambda x, i: (x, r*math.sin(2*math.pi*i/n), z + r*math.cos(2*math.pi*i/n))
    for i in range(n):
        a = 2*math.pi*(i + .5)/n
        m.quad([P(x0, i), P(x1, i), P(x1, i+1), P(x0, i+1)], [side_uv(0, i/n), side_uv(1, i/n), side_uv(1, (i+1)/n), side_uv(0, (i+1)/n)], flat, (0, math.sin(a), math.cos(a)))
    for x, d, isl in ((x0, -1, caps[0]), (x1, 1, caps[1])):
        if isl:
            U = lambda i: uv(isl, .5 + .5*math.sin(2*math.pi*i/n)*d, .5 - .5*math.cos(2*math.pi*i/n))
            for i in range(1, n - 1): m.tri([P(x, 0), P(x, i), P(x, i+1)], [U(0), U(i), U(i+1)], True, (d, 0, 0))
def model(lod):
    m = Mesh(); strip = lambda isl: (lambda u, v: uv(isl, v, u) if isl == "water" else uv(isl, u, v))
    WZ, WR = .028, .049
    if lod:
        side_prism(m, [GR(-.030, .062), GR(-.033, -.072), GR(.033, -.072), GR(.026, .062)], .024)
        side_prism(m, [(-.052, .010), (.020, -.004), (.020, .062), (-.052, .044)], .020)
        cyl(m, .012, .095, WZ, .054, 6, strip("water"), ("disc", "disc"), True)
        cyl(m, .095, .291, .052, .024, 4, strip("barrel"), (None, "bore"), True)
        return m
    side_prism(m, GRIP, .022)
    side_prism(m, [CAP(a, b) for a, b in ((-.033, .006), (-.027, .012), (.027, .012), (.033, .006), (.033, -.012), (-.033, -.012))], .026)
    side_prism(m, FRAME, .021)
    cyl(m, .022, .085, WZ, WR, 10, strip("water"), (None, None))
    for x0, x1 in ((.010, .024), (.083, .097)): cyl(m, x0, x1, WZ, .054, 10, strip("band"), ("disc", "disc"), True)
    cyl(m, .095, .268, .052, .022, 8, strip("barrel"), (None, None))
    cyl(m, .097, .250, .017, .012, 6, strip("barrel"), (None, "disc"))
    cyl(m, .264, .291, .052, .029, 8, strip("band"), ("disc", "bore"), True)
    gold = lambda a, b, c=0: uv("gold", (a + c*3) % .05/.05, .3 + (b*20) % .4)
    wall = lambda i, t: uv("gold", .2 + .5*(i % 2), .2 + .6*t)
    def bit(poly, half): prism(m, poly, lambda a, b, c: (a, c, b), -half, half, gold, wall)
    bit([(.243, .070), (.267, .070), (.264, .094), (.248, .094)], .006)        # sight
    bit([(-.036, .046), (-.054, .044), (-.078, .070), (-.066, .079), (-.050, .064), (-.036, .060)], .010)        # hammer
    bit([(.016, -.002), (.028, -.002), (.022, -.040), (.012, -.038)], .005)        # trigger
    path = [(-.006, -.004), (-.006, -.034), (.008, -.052), (.036, -.052), (.052, -.034), (.052, -.004)]        # guard: a band
    mid = np.array((.022, -.010))
    ins = [tuple(mid + (np.array(p) - mid)*(.80 if p[1] < -.02 else .82)) for p in path]
    for i in range(len(path) - 1):
        a, b, c, d = path[i], path[i+1], ins[i+1], ins[i]; g = [uv("gold", .2, .25), uv("gold", .8, .25), uv("gold", .8, .7), uv("gold", .2, .7)]
        out = np.array(((a[0] + b[0])/2, 0, (a[1] + b[1])/2)) - (mid[0], 0, mid[1])
        for y, s in ((.006, 1), (-.006, -1)): m.quad([(q[0], y, q[1]) for q in (a, b, c, d)], g, True, (0, s, 0))
        m.quad([(a[0], -.006, a[1]), (b[0], -.006, b[1]), (b[0], .006, b[1]), (a[0], .006, a[1])], g, True, out)
    return m
VIEWS = ((-90, 0, 0), (0, 0, 0), (90, 0, 0), (-55, 22, 0), (-90, 65, 0), (-55, 22, 1))
# ---------- geometry and export (Blender). Metres, face +X, up +Z, origin as in the present file ----------
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat, m.key = [], [], [], [], {}
    def id(m, p):
        k = tuple(round(float(x), 5) for x in p)
        if k not in m.key: m.key[k] = len(m.v); m.v.append(k)
        return m.key[k]
    def tri(m, P, U, flat, out=None):        # out: a direction the face has to look to
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-7: return
        ids = [m.id(p) for p in P]
        if len(set(ids)) < 3: return
        if out is not None and n.dot(np.array(out, float)) < 0: ids, U = ids[::-1], U[::-1]
        m.f.append(ids); m.uv.append(list(U)); m.flat.append(flat)
    def quad(m, P, U, flat, out=None):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], flat, out)
def prism(m, poly, to3, lo, hi, cap_uv, wall_uv, caps=(True, True), flat=True):
    """An outline (a, b) extruded from c=lo to c=hi; to3(a, b, c) places it."""
    area = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if area < 0: poly = poly[::-1]
    T = lambda a, b, c: np.array(to3(a, b, c), float); axis = T(0, 0, 1) - T(0, 0, 0)
    tris = tessellate_polygon([[V((a, b, 0)) for a, b in poly]])
    for c, sign, on in ((hi, 1, caps[1]), (lo, -1, caps[0])):
        if on:
            for t in tris: m.tri([T(*poly[i], c) for i in t], [cap_uv(*poly[i], c) for i in t], flat, sign*axis)
    for i, p in enumerate(poly):
        j = (i + 1) % len(poly); q = poly[j]; d = np.array(q, float) - np.array(p, float)
        out = T(d[1], -d[0], 0) - T(0, 0, 0)
        m.quad([T(*p, lo), T(*q, lo), T(*q, hi), T(*p, hi)], [wall_uv(i, 0), wall_uv(i + 1, 0), wall_uv(i + 1, 1), wall_uv(i, 1)], flat, out)

def build_all(project, stem, limits, model):
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_" + project); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image, e.image = (bpy.data.images.load(os.path.join(HERE, project + f)) for f in (".png", "_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .4
    obs = []
    for lod, name, mx in ((0, stem + "_hq", limits[0]), (2, stem + "_hq_lod2", limits[1])):
        M = model(lod); me = bpy.data.meshes.new(name); me.from_pydata(M.v, [], M.f); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob); P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(4), "to", P.max(0).round(4), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, project.split("_", 1)[1] + ".blend"), compress=True)
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2)); cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.14; N = 700; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod in VIEWS:        # az 0 = seen from +X
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, ee = math.radians(az), math.radians(el); d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee))); cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([34, 43, 62])/255*(1 - al), np.ones_like(al)], 2))
    Sh = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0); im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("rifle_revolver-water", "rifle_revolver", (500, 60), model)
