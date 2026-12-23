"""The Warrior's aquarium shield: a round roman shield, brass, teal enamel, a trident over a domed window.
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z, origin as game/characters/warrior/gear/warrior_shield.fbx. Glass and water are painted."""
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
R = .288; CZ = 0.0; N = 16
OUT = [(R*math.sin(2*math.pi*i/N), R*math.cos(2*math.pi*i/N)) for i in range(N)]
ISL = dict(front=(8, 8, 384, 384), edge=(408, 8, 96, 40), gold=(408, 64, 96, 96), strap=(408, 176, 96, 32), back=(8, 408, 96, 96))
GLASS = .70
TRIDENT = [(-.011, -.150), (0, -.176), (.011, -.150), (.011, -.012), (.050, -.008), (.078, .020), (.082, .070), (.100, .066), (.072, .130), (.048, .066), (.062, .070), (.058, .036), (.040, .018), (.012, .014),
           (.012, .094), (.028, .090), (0, .166), (-.028, .090), (-.012, .094), (-.012, .014), (-.040, .018), (-.058, .036), (-.062, .070), (-.048, .066), (-.072, .130), (-.100, .066), (-.082, .070), (-.078, .020), (-.050, -.008), (-.011, -.012)]
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BR)); GL = Image.new("L", (512, 512)); w, h = FW, FH; m = w/2
    c = Canvas(w, h, BR)
    # brass frame: outer bevel light above, shaded below
    c.fill(ringpx(1.02), LN); c.fill(ringpx(.99), BR); c.fill(ringpx(.945), BL); c.fill(ringpx(.928), BR)
    for s, col, wd in ((.965, BL, 4), (.89, BD, 5), (.876, LN, 2.5)): P = ringpx(s); c.line(P + P[:1], wd, col)
    for i in range(N): a = 2*math.pi*(i + .5)/N; c.rivet(m + .912*R*SC*math.sin(a), m - .912*R*SC*math.cos(a), 6.2)
    # teal enamel ring with patina and brass clamps
    c.fill(ringpx(.868), LN); c.fill(ringpx(.856), "#4c837f")
    P = ringpx(.83); c.line(P + P[:1], 6, "#6fa79f", 1.5); P = ringpx(.775); c.line(P + P[:1], 6, "#315a59", 1.5)
    rr = __import__("random").Random(5)
    for k in range(46): a = rr.uniform(0, 7); r = rr.uniform(.77, .84)*R*SC; c.ell(m + r*math.sin(a), m - r*math.cos(a), rr.uniform(2, 6), rr.uniform(2, 5), ("#9a6a3c", "#8cc0b6", "#27494a")[k % 3], .8, .6)
    for i in range(4):
        a = math.pi/2*i + math.pi/4; p = lambda r, d: (m + r*R*SC*math.sin(a + d), m - r*R*SC*math.cos(a + d))
        c.fill([p(.865, -.085), p(.865, .085), p(.755, .08), p(.755, -.08)], LN); c.fill([p(.86, -.065), p(.86, .065), p(.76, .06), p(.76, -.06)], BR); c.fill([p(.86, -.065), p(.86, -.015), p(.76, -.015), p(.76, -.06)], BL, .5); c.rivet(*p(.81, 0), 3.6)
    c.fill(ringpx(.760), LN); c.fill(ringpx(.748), BR); P = ringpx(.732); c.line(P + P[:1], 3, BS, .4); P = ringpx(.712); c.line(P + P[:1], 3, BD, .4)
    # the aquarium window
    top, bot = m - GLASS*R*SC, m + GLASS*R*SC; q = Canvas(w, h, "#2784b6"); wl = water(q, w, h, top, bot); sand(q, w, h, bot - 40)
    weed(q, 92, bot - 26, 92, "#4fae6a", 1.5); weed(q, 306, bot - 34, 70, "#5fbf74", 1.3); weed(q, 232, bot - 12, 40, "#5fbf74", 1.1)
    coral(q, 268, bot - 17, 1.9, "#e0607a", "#ffb3b4"); coral(q, 132, bot - 12, 1.35, "#e98a4a", "#ffd0a0")
    for x, y, r, col in ((163, bot - 22, 11, "#a86bd0"), (180, bot - 13, 8, "#d987d6"), (305, bot - 24, 8, "#58b7d8"), (108, bot - 27, 7, "#58b7d8")): stone(q, x, y, r, col)
    for x, y, r in ((160, 110, 6), (228, 104, 4), (116, 210, 4.5), (250, 196, 6), (226, 260, 3.5), (150, 262, 5), (300, 150, 3.5), (210, 128, 3), (86, 142, 4)): bubble(q, x, y, r)
    fish(q, 110, 141, 2.3, -1, "#f08a2c", "#2f9a8c"); fish(q, 281, 156, 2.3, 1, "#ffc93c", "#d9622c"); fish(q, 121, 241, 2.05, -1, "#2fc4b4", "#e8952f"); fish(q, 260, 238, 2.25, 1, "#f06a2c", "#f4d060")
    glassshine(q, ((112, 104), (70, 190)), 20)
    P = ringpx(GLASS); q.line(P + P[:1], 15, "#0d3550", 4, .65)
    c.clip(q, ringpx(GLASS)); P = ringpx(GLASS); c.line(P + P[:1], 3.5, LN); c.line([P[i % N] for i in range(-4, 1)], 2, "#d8fffb", .5, .9, 120)
    c.put(A, GL, ISL["front"]); paint_common(A, GL); save(A, GL, "warrior_shield-water")

def model(lod):
    m = Mesh()
    if lod:
        o = OUT[::2]; body(m, o, [(1, -.002, True), (.74, .030, False)], .062, None); return m
    body(m, OUT, [(1.0, .004, True), (.93, .032, True), (.868, .017, True), (.760, .025, True), (GLASS, .028, False), (.40, .054, False)], .064, -.008)
    straps(m, -.008, -.018, .13, ((.065, .026), (-.07, .026)))
    g = lambda a, b, c=0: uv("gold", a/.2 + .5, .5 - b/.36)
    prism(m, [(a*.8, b) for a, b in TRIDENT], lambda a, b, c: (c, a, b), .052, .086, g, lambda i, t: uv("gold", .2 + .5*(i % 2), .2 + .6*t), caps=(False, True))
    return m
VIEWS = ((0, 0, 0), (90, 0, 0), (180, 0, 0), (32, 14, 0), (0, 55, 0), (32, 20, 1))
# ---------- a shield: rings of the outline, front painted flat (y right, z up) ----------
FX, FY, FW, FH = ISL["front"]
YS = max(abs(y) for y, z in OUT); Z0, Z1 = min(z for y, z in OUT), max(z for y, z in OUT)
SC = min(FW/(2*YS), FH/(Z1 - Z0))        # texture pixels a metre
def px(y, z): return (FW/2 + y*SC, FH/2 - (z - (Z0 + Z1)/2)*SC)
def ring2(s, outline=None): return [(y*s, CZ + (z - CZ)*s) for y, z in (outline or OUT)]
def ringpx(s): return [px(y, z) for y, z in ring2(s)]
def fuv(y, z): a, b = px(y, z); return uv("front", a/FW, b/FH)
def buv(y, z): a, b = px(y, z); return uv("back", 1 - a/FW, b/FH)
def body(m, outline, rings, xc, xback):
    """rings: (scale, x, flat) from the rim inwards; then a centre point at xc and a flat back at xback."""
    n = len(outline); R = [[(x, y, z) for y, z in ring2(s, outline)] for s, x, _ in rings]
    for i in range(n):
        j = (i + 1) % n; ym, zm = (np.array(outline[i]) + outline[j])/2
        side = (0, ym, zm - CZ)
        m.quad([(xback, *outline[i]), (xback, *outline[j]), R[0][j], R[0][i]], [uv("edge", i*.9 % 1, .9), uv("edge", i*.9 % 1 + .3, .9), uv("edge", i*.9 % 1 + .3, .1), uv("edge", i*.9 % 1, .1)], True, side) if xback is not None else None
        for k in range(len(R) - 1):
            P = [R[k][i], R[k][j], R[k+1][j], R[k+1][i]]; m.quad(P, [fuv(p[1], p[2]) for p in P], rings[k][2], (1, 0, 0))
        P = [R[-1][i], R[-1][j], (xc, 0, CZ)]; m.tri(P, [fuv(p[1], p[2]) for p in P], False, (1, 0, 0))
    xb = xback if xback is not None else rings[0][1]
    for t in tessellate_polygon([[V((y, z, 0)) for y, z in outline]]):
        P = [(xb, *outline[i]) for i in t]; m.tri(P, [buv(p[1], p[2]) for p in P], True, (-1, 0, 0))
def straps(m, xb, x, half, zs):
    for z, h in zs:
        prism(m, [(-half, z - h), (half, z - h), (half, z + h), (-half, z + h)], lambda a, b, c: (c, a, b), x, xb, lambda a, b, c: uv("strap", a/(2*half) + .5, (b - z)/(2*h) + .5), lambda i, t: uv("strap", .1 + .2*(i % 2), t*.3), caps=(True, False))
def paint_common(A, GL):
    w, h = ISL["back"][2:]; c = Canvas(w, h, "#7b4f2c"); wood(c, w, h)
    for s, col, wd in ((.97, LN, 9), (.97, BD, 6), (.955, BR, 2.5)):
        P = [(a*w/FW, b*h/FH) for a, b in ringpx(s)]; c.line(P + P[:1], wd, col)
    for i in range(0, len(OUT), 2): a, b = px(*ring2(.86)[i]); c.rivet(a*w/FW, b*h/FH, 2.4)
    c.put(A, GL, ISL["back"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#5c3424"); c.rect(-8, h*.12, w + 8, h*.45, "#86533a", 3)
    for y in (h*.14, h*.86): 
        for x in range(4, w, 9): c.line([(x, y), (x + 4, y)], 1.2, "#e0c08a")
    c.rivet(9, h/2, 4); c.rivet(w - 9, h/2, 4); c.put(A, GL, ISL["strap"])
    for name in ("edge", "gold"):
        w, h = ISL[name][2:]; c = Canvas(w, h, BR); metalstrip(c, w, h)
        if name == "edge":
            for x in range(8, w, 18): c.line([(x, -8), (x, h + 8)], 1, BD, .2, .7)
        c.put(A, GL, ISL[name])
def save(A, GL, project): A.save(os.path.join(HERE, project + ".png")); GL.convert("RGB").save(os.path.join(HERE, project + "_glow.png")); print("PAINTED")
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
build_all("warrior_shield-water", "warrior_shield", (350, 40), model)
