"""Styx Mirror, grade 2, second hand of the Mage: a small oval of black bronze, bronze rim with a maze, a Gorgon relief, four snakes on the rim.
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z, origin, height and straps as blender/mage/shield-water/mage_shield_hq.fbx.
The face and hair paint starts from the picture (PIC), recoloured to the bronze of the set; everything else is drawn here."""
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
# colours of the Styx Sword (weapon-g2)
BR, BD, BL, BS, LN = "#a87c50", "#52351f", "#c99b67", "#f2d29c", "#1c1512"
def metalstrip(c, w, h, base=BR, dark=BD, lite=BL):
    c.rect(-8, -8, w + 8, h + 8, base); c.rect(-8, h*.62, w + 8, h + 8, dark, h*.07, .9); c.rect(-8, h*.14, w + 8, h*.34, lite, h*.05, .95)
BLACK, BLACK2, EDGE = "#2f2824", "#5a4d44", "#7d6e62"
PIC = os.path.join(HERE, *"../../../game/inspiring images/maps/3 under-labyrinth/set/mage/Gemini_Generated_Image_abff4a72c05560ce.jpeg".split("/"))
CROP = (330, 1000, 680, 1405)        # the front view; all picture places below are in this crop, 3 times enlarged
RY, RZ, CZ = .222, .2835, .0135        # half width, half height, middle
def oval(n): return [(RY*math.sin(2*math.pi*i/n), CZ + RZ*math.cos(2*math.pi*i/n)) for i in range(n)]
OUT, OUT2 = oval(18), oval(12)
ISL = dict(front=(8, 8, 322, 412), back=(346, 8, 158, 404), snake=(8, 440, 288, 64), edge=(312, 436, 192, 24), strap=(312, 476, 120, 28))
FX, FY, FW, FH = ISL["front"]; SC = FW/(2*RY)
def px(y, z): return (FW/2 + y*SC, FH/2 - (z - CZ)*SC)
def ring2(s, outline=None): return [(y*s, CZ + (z - CZ)*s) for y, z in (outline or OUT)]
def ringpx(s): return [px(y, z) for y, z in ring2(s, oval(90))]
def fuv(y, z): a, b = px(y, z); return uv("front", a/FW, b/FH)
def buv(y, z): return uv("back", abs(y)/RY, .5 - (z - CZ)/(2*RZ))
RINGS = [(1.0, .014, False), (.80, .021, True), (.77, .008, False), (.45, .025, False)]
def dome(y, z): s = math.hypot(y/RY, (z - CZ)/RZ); return float(np.interp(s, [.45, .77, .80, 1], [.025, .008, .021, .014]))
# picture -> shield. The rim is mapped straight; the Gorgon is swollen in the middle, so that the face gets larger
MX, MY, EX, EY, GROW, PM = 517, 640, 165, 225, .24, .00049
def edgepos(x, y): return ((x - 517)/483*RY, CZ - (y - 612)/578*RZ)
def g(r): t = np.clip((r - .95)/1.15, 0, 1); return 1 + GROW*(1 - t*t*(3 - 2*t))
def swell(x, y):
    dx, dy = x - MX, y - MY; k = float(g(math.hypot(dx/EX, dy/EY))); return dx*k*PM, CZ - (dy*k + MY - 612)*PM
# four snakes on the rim: picture place, height x, half width, half thickness; tail first, nose last
UP = [(72, 400, -.004, 0, 0), (72, 325, .004, .013, .011), (135, 283, .018, .017, .014), (222, 294, .025, .018, .015), (258, 215, .026, .0175, .015), (246, 135, .024, .016, .014), (292, 84, .024, .0145, .013), (350, 86, .026, .022, .014), (418, 112, .021, 0, 0)]
DOWN = [(68, 860, -.004, 0, 0), (78, 915, .004, .013, .011), (150, 937, .018, .017, .014), (232, 928, .025, .018, .015), (276, 990, .026, .0175, .015), (272, 1070, .024, .016, .014), (312, 1122, .024, .0145, .013), (372, 1124, .026, .022, .014), (442, 1100, .021, 0, 0)]
# big snakes of the hair (left ones, mirrored): tip first, root last
HAIR = [[(372, 246), (440, 222), (484, 268), (418, 320), (440, 372), (490, 410)], [(236, 378), (285, 334), (332, 380), (305, 440), (400, 440)],
        [(196, 520), (222, 452), (285, 520), (400, 500)], [(268, 862), (222, 762), (290, 738), (350, 700)], [(424, 1002), (396, 940), (352, 925), (400, 880), (352, 790)]]
# the relief, right half: (sideways, down the picture, height x); the centre line first
MID = [(290, None), (335, .040), (425, .058), (470, .055), (565, .060), (610, .062), (698, .079), (730, .062), (763, .066), (797, .058), (836, .065), (866, .044), (890, None)]
SIDE = [(115, 312, None), (218, 395, None), (250, 520, None), (235, 655, None), (205, 780, None), (120, 868, None), (95, 380, .048), (175, 440, .044), (85, 445, .058), (165, 535, .050), (195, 640, .036),
        (92, 505, .052), (62, 562, .060), (125, 566, .053), (32, 606, .050), (88, 608, .049), (145, 612, .040), (40, 706, .057), (100, 675, .055), (162, 690, .034), (55, 768, .055), (128, 785, .036), (62, 838, .050), (85, 855, .030)]
def smooth(P, n=8):
    Q = []
    for i in range(len(P) - 1):
        a, b, c, d = (np.array(P[min(max(j, 0), len(P) - 1)], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False): Q.append(tuple(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3)))
    return Q + [tuple(P[-1])]
def gorgon(c):
    """The Gorgon of the picture on canvas c: swollen, in the bronze of the set, without the dark ground."""
    from PIL import Image, ImageFilter
    src = Image.open(PIC).convert("RGB").crop(CROP); src = src.resize((1050, 1215), Image.LANCZOS)
    xs, ys = np.meshgrid(np.arange(c.im.width), np.arange(c.im.height)); y = (xs/S - PAD - FW/2)/SC; z = CZ - (ys/S - PAD - FH/2)/SC
    dx, dy = y/PM, (CZ - z)/PM + 612 - MY; r1 = np.hypot(dx/EX, dy/EY); t = np.linspace(0, 6, 3000); k = 1/g(np.interp(r1, t*g(t), t)); X, Y = MX + dx*k, MY + dy*k
    sx, sy = np.clip(X, 0, 1049).astype(int), np.clip(Y, 0, 1214).astype(int)
    a = np.asarray(src.filter(ImageFilter.UnsharpMask(5, 90, 2)), float)[sy, sx]; b = np.asarray(src.filter(ImageFilter.GaussianBlur(2)), float)[sy, sx]
    lum = a @ [.3, .59, .11]; m = np.clip((b[..., 0] - b[..., 2] - 20)/16, 0, 1)
    m *= np.hypot((X - 520)/352, (Y - 608)/440) < 1
    m *= ~(((X < 325) | (X > 709)) & (Y < 312) | ((X < 312) | (X > 722)) & (Y > 880))
    m = np.maximum(m, (np.hypot((X - 517)/150, (Y - 655)/195) < 1))
    M = Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(2))
    sh = Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(14)); c.im.paste(Image.new("RGB", c.im.size, hx("#120d0b")), (6, 14), sh.point(lambda v: min(255, int(v*1.1))))
    ramp = [hx(q) for q in (LN, "#38241a", "#7a5636", "#b0824f", "#dcb077", "#f7dcaa")]; at = (18, 45, 88, 128, 172, 215)
    col = np.stack([np.interp(lum, at, [q[i] for q in ramp]) for i in range(3)], 2)*.85 + a*.15
    c.im.paste(Image.fromarray(np.clip(col, 0, 255).astype("uint8")), (0, 0), M)
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BD)); GL = Image.new("L", (512, 512)); rr = __import__("random").Random(5)
    c = Canvas(FW, FH, BR); loop = lambda s, w, col, b=0, al=1: c.line(ringpx(s) + ringpx(s)[:1], w, col, b, al)
    # rim: two polished lips, a maze between them
    loop(.985, 7, BL, 1.5); loop(.99, 2, BS, .6, .8); c.fill(ringpx(.955), LN); c.fill(ringpx(.945), "#3b291d")
    D = oval(720); L = np.cumsum([0] + [math.dist(D[i], D[(i + 1) % 720]) for i in range(720)]); CELLS = 40
    def rp(u, v): i = float(np.interp(u % 1*L[-1], L, range(721))); q = 2*math.pi*i/720; s = .838 + v*.095; return px(RY*s*math.sin(q), CZ + RZ*s*math.cos(q))
    K = [(.06, -.15), (.06, 1), (.80, 1), (.80, .28), (.42, .28), (.42, .64)]
    for i in range(CELLS):
        P = [rp((i + a + (b - a)*t/4)/CELLS, v + (w - v)*t/4) for (a, v), (b, w) in zip(K, K[1:]) for t in range(5)]
        c.line(P, 3.3, BR); c.line([(x - .4, y - .6) for x, y in P], 1.3, BL, .3)
    c.fill(ringpx(.835), LN); c.fill(ringpx(.828), BR); loop(.812, 4, BL, .8); loop(.806, 1.4, BS, .4, .8); loop(.785, 3, BD, .8); c.fill(ringpx(.772), LN)
    # dark polished mirror
    q = Canvas(FW, FH, BLACK); q.ell(FW*.45, FH*.27, FW*.30, FH*.16, "#74665a", 20, .85); q.ell(FW*.55, FH*.80, FW*.25, FH*.07, "#4a4039", 14, .8)
    for _ in range(50): x, y = rr.uniform(40, FW - 40), rr.uniform(50, FH - 50); l = rr.uniform(4, 12); q.line([(x, y), (x + l, y - l*.7)], .8, "#85766a", .2, .45)
    P = ringpx(.765); q.line(P + P[:1], 9, "#120d0b", 4, .8); P = ringpx(.745); q.line(P + P[:1], 1.6, EDGE, .6, .6); c.clip(q, ringpx(.765))
    gorgon(c)
    # eyes, larger than in the picture
    for s in (-1, 1):
        E = lambda k, h: [px(*swell(517 + s*(90 + k*56*math.cos(t/20*math.pi)), 606 - 7*k*math.cos(t/20*math.pi) - h*(.95 if t < 20 else .8)*math.sin(t/20*math.pi)*abs(math.sin(t/20*math.pi))**.45)) for t in range(41)]
        c.fill(E(1.25, 42), "#4fb98a", 4, .55, 45); c.fill(E(1.12, 34), "#173a2e", .3, 1, 0); c.fill(E(.98, 27), "#6fe0ad", 0, 1, 210); c.fill(E(.62, 19), "#d2ffe9", 2, 1, 255)
        c.line(E(1.10, 34)[:21], 2.6, LN, .3, 1, 0)
    # the rim snakes also lie in the paint: shadow near by, snake far away
    for path in (UP, DOWN):
        for s in (-1, 1):
            P = [px(s*edgepos(p[0], p[1])[0], edgepos(p[0], p[1])[1]) for p in smooth([p[:2] for p in path])]
            c.line([(x + 1, y + 4) for x, y in P[4:-2]], 26, "#120d0b", 4, .7); c.line(P[4:-6], 19, "#3b342e", 1); c.line([(x, y - 3) for x, y in P[6:-8]], 5, "#85786a", 2.5, .8)
    c.put(A, GL, ISL["front"])
    # snake: along = tail to nose, across = belly, side, ridge, side, belly
    w, h = ISL["snake"][2:]; c = Canvas(w, h, "#30271f"); c.rect(-8, h*.32, w + 8, h*.68, "#6a5844", 6, .9)
    for i in range(-1, 50):
        for j in range(9):
            x, y = i*6 + 3*(j % 2), 4 + j*7; c.ell(x + .6, y + .5, 3.7, 3.9, "#1a1410", .2, .85); c.ell(x, y, 2.7, 3.0, "#a48a68" if abs(y - h/2) < 6 else "#6b5a47" if abs(y - h/2) < 13 else "#403529", .5, .9)
    c.rect(-8, -8, w + 8, h*.12, "#8a7350", 2, .8); c.rect(-8, h*.88, w + 8, h + 8, "#8a7350", 2, .8)
    for x in range(-6, w + 8, 5): c.line([(x, -8), (x, h*.11)], .9, "#3a2c1e"); c.line([(x, h*.89), (x, h + 8)], .9, "#3a2c1e")
    hd = w*.80; c.fill([(hd, h*.22), (w + 8, h*.22), (w + 8, h*.78), (hd, h*.78), (hd - 8, h*.5)], "#4b3e31", 2); c.ell(w*.87, h*.5, 18, 6, "#a08767", 3, .8)
    for s in (-1, 1):
        c.line([(hd + 6, h*(.5 + s*.30)), (w + 6, h*(.5 + s*.22))], 1.8, LN, .3); x, y = w*.885, h*(.5 + s*.15); c.ell(x, y, 6.2, 4.6, LN); c.ell(x, y, 4.8, 3.4, "#a5efb0", 0, 1, 110); c.ell(x, y, 1.1, 3, "#12382b", 0, 1, 0)
    c.put(A, GL, ISL["snake"])
    # back: one half, the other mirrors it
    w, h = ISL["back"][2:]; c = Canvas(w, h, BR); B = lambda y, z: (y/RY*w, h/2 - (z - CZ)/RZ*h/2); ring = lambda s: [(w*s*math.sin(t*math.pi/40), h/2 - h/2*s*math.cos(t*math.pi/40)) for t in range(-6, 47)]
    c.line(ring(.975), 5, BL, 1.2); c.line(ring(.985), 1.4, BS, .4, .7); c.line(ring(.90), 5, BD, 1.5, .8)
    q = Canvas(w, h, BLACK); q.ell(w*.35, h*.30, w*.5, h*.17, BLACK2, 18, .8); q.ell(w*.3, h*.82, w*.5, h*.1, BLACK2, 16, .8)
    for _ in range(9): x, y = rr.uniform(w*.2, w*.7), rr.uniform(h*.1, h*.9); l = rr.uniform(4, 12); q.line([(x, y), (x + l, y - l*.8)], .8, "#85766a", .2, .45)
    q.line(ring(.87), 7, "#120d0b", 3, .8); c.fill(ring(.875), LN); c.clip(q, ring(.865))
    for P, r in (([(-18, 0), (0, h*.155), (18, 0)], (0, h*.075)), ([(-18, h), (0, h*.845), (18, h)], (0, h*.925)), ([(w, h/2 - 20), (w*.76, h/2), (w, h/2 + 20)], (w*.90, h/2))):
        P[0], P[2] = [(x*1.15 if x < w else x, y) for x, y in (P[0], P[2])]; c.line(P, 4, LN); c.fill(P, BR); c.line(P, 1.4, BL, .3); c.rivet(*r, 3.6)
    for z in (.02, -.13): a, b = B(.096, z + .024); d, e = B(-.02, z - .032); c.rect(d, b, a, e, "#120d0b", 2.5, .8)
    c.put(A, GL, ISL["back"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#6d4a35"); c.rect(-8, h*.62, w + 8, h + 8, "#3a261b", 4, .9); c.rect(-8, h*.12, w + 8, h*.36, "#936a4d", 2.5, .8)
    for y in (h*.05, h*.95): c.line([(-8, y), (w + 8, y)], 2, "#1d120d", .4)
    c.rivet(11, h/2, 4.6); c.rivet(w - 11, h/2, 4.6); c.put(A, GL, ISL["strap"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, BR); metalstrip(c, w, h, "#8d6540"); c.line([(-8, h*.2), (w + 8, h*.2)], 1.6, BS, .6, .7); c.put(A, GL, ISL["edge"])
    save(A, GL, "mage_shield-g2")
def save(A, GL, project): A.save(os.path.join(HERE, project + ".png")); GL.convert("RGB").save(os.path.join(HERE, project + "_glow.png")); print("PAINTED")
def body(m, outline, rings, xc, xback):
    """rings: (scale, x, flat) from the rim inwards; then a centre point at xc and a flat back at xback."""
    n = len(outline); R = [[(x, y, z) for y, z in ring2(s, outline)] for s, x, _ in rings]
    for i in range(n):
        j = (i + 1) % n; ym, zm = (np.array(outline[i]) + outline[j])/2
        side = (0, ym, zm - CZ)
        m.quad([(xback, *outline[i]), (xback, *outline[j]), R[0][j], R[0][i]], [uv("edge", i*.9 % 1, .9), uv("edge", i*.9 % 1 + .3, .9), uv("edge", i*.9 % 1 + .3, .1), uv("edge", i*.9 % 1, .1)], True, side) if xback is not None else None
        for k in range(len(R) - 1):
            P = [R[k][i], R[k][j], R[k+1][j], R[k+1][i]]; m.quad(P, [fuv(p[1], p[2]) for p in P], rings[k][2], (1, 0, 0))
        P = [R[-1][i], R[-1][j], (xc or 0, 0, CZ)]; xc is None or m.tri(P, [fuv(p[1], p[2]) for p in P], False, (1, 0, 0))
    xb = xback if xback is not None else rings[0][1]
    for half in (outline[:n//2 + 1], outline[n//2:] + outline[:1]):        # two mirrored halves on one island
        for t in tessellate_polygon([[V((y, z, 0)) for y, z in half]]):
            P = [(xb, *half[i]) for i in t]; m.tri(P, [buv(p[1], p[2]) for p in P], True, (-1, 0, 0))

def rimsnake(m, path, s):        # four-sided closed tube, a point at both ends
    B = np.array(smooth(path[:7], 12)); a = np.cumsum([0] + [np.linalg.norm(q[:2] - p[:2]) for p, q in zip(B, B[1:])]); path = [tuple(np.interp(a[-1]*i/7, a, B[:, k]) for k in range(5)) for i in range(7)] + path[6:]      # evenly spaced body
    C = [np.array((p[2], *edgepos(p[0], p[1]))) for p in path]; C = [np.array((c[0], s*c[1], c[2])) for c in C]; L = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(C, C[1:])]); L = L/L[-1]; R = []
    U = [u if i < 7 else (.80, .885, 1)[i - 7] for i, u in enumerate(L*.80/L[7])]
    for i, p in enumerate(path):
        t = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]; t /= np.linalg.norm(t); n = np.cross((1, 0, 0), t); n /= np.linalg.norm(n); up = np.cross(t, n); e = C[i] - C[i - 1] if i else t; n = n/max(.8, abs(float(e.dot(t)))/np.linalg.norm(e)); R.append([C[i] - up*p[4]*.8, C[i] + n*p[3], C[i] + up*p[4], C[i] - n*p[3]])
    for i in range(len(C) - 1):
        for k in range(4):
            a, b, c, d = R[i][k], R[i][(k + 1) % 4], R[i+1][(k + 1) % 4], R[i+1][k]; m.quad([a, b, c, d], [uv("snake", U[i], k/4), uv("snake", U[i], k/4 + .25), uv("snake", U[i+1], k/4 + .25), uv("snake", U[i+1], k/4)], False, (a + b + c + d)/4 - (C[i] + C[i+1])/2)
def hairsnake(m, P, s):        # a ridge, open below; the paint of the front lies on it
    C = [swell(*p) for p in P]; n = len(C); R = []
    for i, (y, z) in enumerate(C):
        a, b = np.array(C[max(i-1, 0)]), np.array(C[min(i+1, n-1)]); t = (b - a)/np.linalg.norm(b - a); hw = 0 if i == 0 else .0125 + .003*i/n; f = i/(n - 1); x = dome(y, z)
        R.append([(x - .002, s*(y - t[1]*hw), z + t[0]*hw), (x + (.004 if i == 0 else .012 + .012*f), s*y, z), (x - .002, s*(y + t[1]*hw), z - t[0]*hw)])
    for i in range(n - 1):
        for k in (0, 1): Q = [R[i][k], R[i][k+1], R[i+1][k+1], R[i+1][k]]; m.quad(Q, [fuv(*p[1:]) for p in Q], False, (1, 0, 0))
def relief(m):
    from mathutils.geometry import delaunay_2d_cdt
    P = [(0, y, x) for y, x in MID] + SIDE; Q = []
    for a, b, x in P: y, z = swell(517 + a, b); Q.append((dome(y, z) - .002 if x is None else x, y, z))
    n = len(MID); r = delaunay_2d_cdt([V((q[1], q[2])) for q in Q], [(i, i + 1) for i in range(n - 1)], [], 0, 1e-6)
    for f in r[2]:
        T = [Q[r[3][i][0]] for i in f]
        for s in (1, -1): W = [(x, s*y, z) for x, y, z in T]; m.tri(W, [fuv(*p[1:]) for p in W], False, (1, 0, 0))
def model(lod):
    m = Mesh()
    if lod: body(m, OUT2, [(1, .016, False), (.45, .046, False)], .066, -.008); return m
    body(m, OUT, RINGS, None, -.008); relief(m)
    for z in (.02, -.13):        # arm straps, as on the grade 1 shield
        h, l = .022, .09; prism(m, [(-l, z - h), (l, z - h), (l, z + h), (-l, z + h)], lambda a, b, c: (c, a, b), -.012, -.008, lambda a, b, c: uv("strap", a/(2*l) + .5, .5 - (b - z)/(2*h)), lambda i, t: uv("strap", .3 + .2*(i % 2), .9), caps=(True, False))
    for s in (1, -1):
        for p in (UP, DOWN): rimsnake(m, p, s)
        for p in HAIR: hairsnake(m, p, s)
    return m
VIEWS = ((0, 0, 0), (90, 0, 0), (180, 0, 0), (32, 14, 0), (25, 55, 0), (32, 20, 1))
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
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2)); cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.14; N = 560; base = cam.data.ortho_scale; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod in VIEWS:        # az 0 = seen from +X
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, ee = math.radians(az), math.radians(el); cam.data.ortho_scale = base*(3 if el == 55 else 1); d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee))); cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([34, 43, 62])/255*(1 - al), np.ones_like(al)], 2))
    Sh = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0); im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("mage_shield-g2", "mage_shield_g2", (700, 80), model)
