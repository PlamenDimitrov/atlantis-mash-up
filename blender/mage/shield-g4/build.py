"""Frost Snow Crystal, grade 4 shield of the Mage (Revnsfjord). Painting, export, origin, front and straps from ../shield-water/build.py.
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z."""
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
    def dot(c, x, y, r, col):
        from PIL import ImageDraw
        x, y, r = (x + PAD)*S, (y + PAD)*S, r*S; ImageDraw.Draw(c.im).ellipse((x - r, y - r, x + r, y + r), fill=hx(col))
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BS)
    def clip(c, other, P):        # lay another canvas of the same size on this one, inside P only
        m = c.mask(P); c.im.paste(other.im, (0, 0), m); c.gl.paste(other.gl, (0, 0), m)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))
BR, BD, BL, BS, LN = "#8f9aa5", "#58626d", "#c6ced5", "#f3f7f9", "#333c47"        # silver
def metalstrip(c, w, h, base=BR, dark=BD, lite=BL):
    c.rect(-8, -8, w + 8, h + 8, base); c.rect(-8, h*.62, w + 8, h + 8, dark, h*.07, .9); c.rect(-8, h*.14, w + 8, h*.34, lite, h*.05, .95)
ICE, ICD, ICDD, ICL, ICW = "#86c6e6", "#549bc6", "#35688f", "#c0e8f8", "#f2fcff"
PL, PLD, PLL = "#58728a", "#3b5067", "#7f9bb1"        # blue-grey ice of the plate
ISL = dict(arm=(8, 8, 160, 232), hexf=(184, 8, 200, 224), back=(8, 256, 200, 224), boss=(224, 256, 170, 170), crystal=(400, 8, 44, 110), strap=(400, 134, 96, 32), edge=(400, 182, 96, 28), aback=(404, 226, 100, 150))
CZ, R, HR = -.025, .270, .186        # middle, reach of the arms, reach of the plate (its corners lie under the arms)
R0, WM = .05, .084                   # the arm on its island: from this radius, half width
HEAD = [(R0, .022), (.194, .024), (.213, .050), (.242, .044), (R, .0)]        # half outline of an arm: radius, half width
PRONG = [(.122, .020), (.152, .020), (.197, .062), (.182, .080), (.160, .068)]
def ap(r, w): x, y, a, b = ISL["arm"]; return (a*(.5 + w/WM/2), b*(1 - (r - R0)/(R - R0)))
def hp(isl, y, z): x, t, a, b = ISL[isl]; return (a*(.5 + y/(HR*1.7321)), b*(.5 - (z - CZ)/(2*HR)))
HEX = lambda s: [(HR*s*math.sin(k*math.pi/3), CZ + HR*s*math.cos(k*math.pi/3)) for k in range(6)]
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BR)); GL = Image.new("L", (512, 512))
    # arm: silver edge, ice facets, one carved knot, thin glowing line
    w, h = ISL["arm"][2:]; c = Canvas(w, h, ICD); m = w/2
    for q in (-1, 1):
        O = [ap(r, q*x) for r, x in HEAD]; c.fill(O + [ap(R0, 0)], ICE if q < 0 else "#68afd6"); P = [ap(r, q*x) for r, x in PRONG]; c.fill(P, ICE if q < 0 else "#74b8dc"); c.line([ap(.146, q*.030), ap(.176, q*.068)], 3, ICL, .3)
        c.line(P + P[:1], 6.5, BD); c.line(P + P[:1], 4.6, BL if q < 0 else BR); c.line(O, 8, BD); c.line(O, 5.4, BL if q < 0 else BR); c.line([(x + 1, y) for x, y in O], 1.6, BS, .2, .9)
    c.fill([ap(.206, 0), ap(.225, -.026), ap(.258, 0)], ICL, 2, .8); c.rect(m - 12, h*.80, m + 12, h + 8, ICDD, 6, .6)
    K = [ap(r, x) for r, x in ((.196, 0), (.209, .013), (.222, 0), (.235, .012), (.249, 0), (.235, -.012), (.222, 0), (.209, -.013), (.196, 0))]; c.line([(x + 1, y + 1.2) for x, y in K], 3.4, ICDD, .3); c.line(K, 1.8, ICW, 0, 1, 90)
    c.line([ap(.07, 0), ap(.190, 0)], 5, ICL, 1, .8, 25); c.line([ap(.08, 0), ap(.188, 0)], 1.6, ICW, .2, 1, 110)
    for a, b in (((.120, -.006), (.140, -.013)), ((.10, .005), (.118, .013)), ((.168, .004), (.18, .014))): c.line([ap(*a), ap(*b)], 1.2, ICW, .2, .8)
    c.put(A, GL, ISL["arm"])
    # plate of dark ice in front, in the shadow of the arms
    w, h = ISL["hexf"][2:]; c = Canvas(w, h, PL); M = hp("hexf", 0, CZ); H = [hp("hexf", *p) for p in HEX(1)]
    for k in range(6):
        a, b = H[k], H[(k + 1) % 6]; c.fill([M, a, b], (PLL, PL, "#4c657c", PLD, "#4c657c", PL)[k], 1.5, .9); mid = ((a[0] + b[0])/2, (a[1] + b[1])/2)
        for t in (.45, .72): P = [(M[0] + (q[0] - M[0])*t, M[1] + (q[1] - M[1])*t) for q in (a, mid, b)]; c.line(P, 1.2, PLL, .4, .7)
    for p in H: c.line([M, p], 40, PLD, 5, .7)
    c.line(H + H[:1], 13, BD); c.line(H + H[:1], 9, BR); c.line([(x - .6, y - 1.4) for x, y in H + H[:1]], 2.4, BS, .3, .9); c.put(A, GL, ISL["hexf"])
    # planks behind
    w, h = ISL["back"][2:]; c = Canvas(w, h, "#5b4a3f"); H = [hp("back", *p) for p in HEX(1)]
    for i in range(7):
        x = (i + .5)*w/7; c.rect(x - w/14, -8, x + w/14, h + 8, ("#5a493e", "#665346", "#524238")[i % 3]); c.line([(x - w/14, -8), (x - w/14, h + 8)], 2, "#2c221c"); c.line([(x - w/14 + 2, -8), (x - w/14 + 2, h + 8)], 1, "#80695a", .2, .8)
        for j in range(3): y = (i*53 + j*71) % h; c.line([(x + j*5 - 6, y), (x + j*5 - 4, y + 26), (x + j*5 - 6, y + 50)], 1, "#42352c", .3, .8)
    c.line(H + H[:1], 30, "#2c221c", 2, .7); c.line(H + H[:1], 24, BD); c.line(H + H[:1], 20, BR); c.line([hp("back", *p) for p in HEX(.90) + HEX(.90)[:1]], 2, BS, .3, .9)
    for p in HEX(.935): x, y = hp("back", *p); c.ell(x, y, 5, 5, LN); c.ell(x, y, 4, 4, BL); c.ell(x - 1, y - 1.2, 1.5, 1.5, BS)
    c.put(A, GL, ISL["back"])
    # boss with the rune
    w, h = ISL["boss"][2:]; c = Canvas(w, h, BD); m = w/2; c.ell(m, m, m, m, BD); c.ell(m, m, m*.96, m*.96, BR); c.ell(m - m*.05, m - m*.07, m*.88, m*.88, BL, 4, .75); c.ell(m, m, m*.74, m*.74, LN); c.ell(m, m, m*.70, m*.70, "#6d7985"); c.ell(m, m + m*.22, m*.56, m*.42, "#46515d", 8, .8); c.ell(m - m*.22, m - m*.30, m*.32, m*.26, BL, 8, .9)
    for k in range(8): a = math.pi*(k + .5)/4; x, y = m + m*.85*math.sin(a), m + m*.85*math.cos(a); c.ell(x, y, 5.4, 5.4, LN); c.ell(x, y, 4.2, 4.2, BL); c.ell(x - 1.2, y - 1.4, 1.6, 1.6, BS)
    V_ = lambda P: [(m + x*m*.44, m - y*m*.46) for x, y in P]; RU = (V_([(-.5, -1), (-.5, 1)]), V_([(-.5, 1), (.55, .52), (-.5, .02)]), V_([(-.2, .14), (.62, -1)]))
    for P in RU: c.line(P, 17, "#2f86bb", 3, .8, 70)
    for P in RU: c.line(P, 10, "#58c4f0", .6, 1, 220)
    for P in RU: c.line(P, 4.4, "#eefcff", .5, 1, 255)
    c.put(A, GL, ISL["boss"])
    w, h = ISL["crystal"][2:]; c = Canvas(w, h, ICE); c.rect(-8, -8, w/2, h + 8, ICL); c.rect(w/2, -8, w + 8, h + 8, ICD); c.rect(-8, h*.75, w + 8, h + 8, ICDD, 10, .6); c.line([(w/2, 0), (w/2, h)], 1.8, ICW); c.put(A, GL, ISL["crystal"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#4a3327"); c.rect(-8, h*.12, w + 8, h*.5, "#76543f", 3)
    for y in (h*.14, h*.86):
        for x in range(4, w, 9): c.line([(x, y), (x + 4, y)], 1.2, "#c9b28e")
    for x in (9, w - 9): c.rect(x - 5, -8, x + 5, h + 8, BD); c.rect(x - 3.4, -8, x + 3.4, h + 8, BL)
    c.line([(w*.56, h*.16), (w*.72, h*.16), (w*.72, h*.84), (w*.56, h*.84), (w*.56, h*.16)], 3, BL); c.line([(w*.58, h/2), (w*.72, h/2)], 2, BL); c.put(A, GL, ISL["strap"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, BR); metalstrip(c, w, h); c.put(A, GL, ISL["edge"])
    w, h = ISL["aback"][2:]; c = Canvas(w, h, "#6f8aa0"); g = lambda r, x: (ap(r, x)[0]*w/160, ap(r, x)[1]*h/232)
    for q in (-1, 1):
        for O in ([g(r, q*x) for r, x in HEAD], [g(r, q*x) for r, x in PRONG + PRONG[:1]]): c.line(O, 12, ICE, 2.5, .8); c.line(O, 4.5, ICL, .5)
    c.fill([g(.205, 0), g(.226, -.030), g(.255, 0)], "#8eaabd", 2, .8); c.put(A, GL, ISL["aback"])
    save(A, GL, "mage_shield-g4")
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

def arm(m, k, far):
    a = k*math.pi/3; T = lambda x, r, w: (x, r*math.sin(a) + w*math.cos(a), CZ + r*math.cos(a) - w*math.sin(a)); U = lambda r, w: uv("arm", ap(r, w)[0]/ISL["arm"][2], ap(r, w)[1]/ISL["arm"][3]); E = lambda i, v: uv("edge", .1 + .2*i, v); Bk = lambda r, w: uv("aback", ap(r, w)[0]/ISL["arm"][2], ap(r, w)[1]/ISL["arm"][3])
    if far:        # closed flat pyramid
        O = [(.06, -.022), (.206, -.05), (R, 0), (.206, .05), (.06, .022)]; M = (.19, 0)
        for p, q in zip(O, O[1:] + O[:1]): m.tri([T(.012, *p), T(.012, *q), T(.040, *M)], [U(p[0], p[1]*.62), U(q[0], q[1]*.62), U(*M)], True, (1, 0, 0))
        for t in ((0, 1, 3), (0, 3, 4), (1, 2, 3)): m.tri([T(.012, *O[i]) for i in t], [Bk(*O[i]) for i in t], True, (-1, 0, 0))
        return
    top = lambda r: .047 - .055*(r - R0); B = .004        # the arms fall back a little towards the tips
    for q in (-1, 1):
        O = [(r, q*w) for r, w in HEAD]; side = np.array(T(0, 0, q)) - T(0, 0, 0)
        for i, (p, s) in enumerate(zip(O, O[1:])):
            e, f = top(p[0]) - .013, top(s[0]) - .013; out = side if i != 1 else np.array(T(0, -1, 0)) - T(0, 0, 0)
            m.quad([T(B, *p), T(B, *s), T(f, *s), T(e, *p)], [E(i, .9), E(i + 1, .9), E(i + 1, .1), E(i, .1)], True, out)
            m.quad([T(e, *p), T(f, *s), T(f if i == 3 else top(s[0]), s[0], 0), T(top(p[0]), p[0], 0)], [U(*p), U(*s), U(s[0], 0), U(p[0], 0)], True, (1, 0, 0))
        P = [(r, q*w) for r, w in PRONG]; hi = [.022, .022, .030, .028, .028]; cen = (.166, q*.054)
        for i in range(5):
            j = (i + 1) % 5; mid = (np.array(P[i]) + P[j])/2 - cen
            m.tri([T(hi[i], *P[i]), T(hi[j], *P[j]), T(.037, *cen)], [U(*P[i]), U(*P[j]), U(*cen)], True, (1, 0, 0))
            if i: m.quad([T(B, *P[i]), T(B, *P[j]), T(hi[j], *P[j]), T(hi[i], *P[i])], [E(i, .9), E(i + 1, .9), E(i + 1, .1), E(i, .1)], True, np.array(T(0, *mid)) - T(0, 0, 0))
        for t in ((1, 2, 3), (1, 3, 4)): m.tri([T(B, *P[i]) for i in t], [Bk(*P[i]) for i in t], True, (-1, 0, 0))
    O = [(.15, -.024), (.194, -.024), (.213, -.050), (.242, -.044), (R, 0), (.242, .044), (.213, .050), (.194, .024), (.15, .024)]
    for t in ((0, 1, 7), (0, 7, 8), (1, 2, 6), (1, 6, 7), (2, 3, 5), (2, 5, 6), (3, 4, 5)): m.tri([T(B, *O[i]) for i in t], [Bk(*O[i]) for i in t], True, (-1, 0, 0))
def model(lod):
    m = Mesh(); far = bool(lod); H = HEX(1); XB, XF = -.008, .014; hu = lambda isl, p, s=1: uv(isl, .5 + s*(hp(isl, *p)[0]/ISL[isl][2] - .5), hp(isl, *p)[1]/ISL[isl][3]); C_ = (0, CZ)
    for k in range(6):
        p, q = H[k], H[(k + 1) % 6]; mid = (0, p[0] + q[0], p[1] + q[1] - 2*CZ)
        m.quad([(XB, *p), (XB, *q), (XF, *q), (XF, *p)], [uv("edge", 0, .9), uv("edge", 1, .9), uv("edge", 1, .1), uv("edge", 0, .1)], True, mid)
        m.tri([(XF, *p), (XF, *q), (.024, *C_)], [hu("hexf", p), hu("hexf", q), hu("hexf", C_)], True, (1, 0, 0))
        if 0 < k < 5: m.tri([(XB, *H[0]), (XB, *p), (XB, *q)], [hu("back", H[0], -1), hu("back", p, -1), hu("back", q, -1)], True, (-1, 0, 0))
        arm(m, k, far)
        if not far:        # small crystals between the arms
            a = (k + .5)*math.pi/3; T = lambda x, r, w: (x, r*math.sin(a) + w*math.cos(a), CZ + r*math.cos(a) - w*math.sin(a)); K = [(.018, .065, 0, .5, 1), (.018, .118, -.016, 0, .35), (.014, .156, 0, .5, 0), (.018, .118, .016, 1, .35)]
            for i in range(4): s, t = K[i], K[(i + 1) % 4]; m.tri([T(*s[:3]), T(*t[:3]), T(.034, .118, 0)], [uv("crystal", *s[3:]), uv("crystal", *t[3:]), uv("crystal", .5, .35)], True, (1, 0, 0))
    n = 6 if far else 14; rows = [(.074, .040, 1.0), (0, .060, 0)] if far else [(.075, .020, 1.0), (.074, .050, .97), (.057, .052, .76), (.034, .060, .46), (0, .063, 0)]; an = [2*math.pi*(i + .5)/n for i in range(n)]
    for (r, x, t), (r2, x2, t2) in zip(rows, rows[1:]):
        for i in range(n):
            f, g = an[i], an[(i + 1) % n]; P = [(x, r*math.sin(f), CZ + r*math.cos(f)), (x, r*math.sin(g), CZ + r*math.cos(g)), (x2, r2*math.sin(g), CZ + r2*math.cos(g)), (x2, r2*math.sin(f), CZ + r2*math.cos(f))]
            m.quad(P, [uv("boss", .5 + .49*s*math.sin(b), .5 - .49*s*math.cos(b)) for s, b in ((t, f), (t, g), (t2, g), (t2, f))], x < .045, (1, 0, 0) if x > .03 else (.001, math.sin(f) + math.sin(g), math.cos(f) + math.cos(g)))
    if not far: straps(m, -.008, -.012, .09, ((.02, .022), (-.13, .022)))
    return m
VIEWS = ((0, 0, 0), (90, 0, 0), (180, 0, 0), (32, 14, 0), (0, 55, 0), (32, 20, 1))
def straps(m, xb, x, half, zs):
    for z, h in zs:
        prism(m, [(-half, z - h), (half, z - h), (half, z + h), (-half, z + h)], lambda a, b, c: (c, a, b), x, xb, lambda a, b, c: uv("strap", a/(2*half) + .5, (b - z)/(2*h) + .5), lambda i, t: uv("strap", .1 + .2*(i % 2), t*.3), caps=(True, False))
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
    if "--nosheet" in sys.argv: print("SAVED"); return
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2)); cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.14; N = 700; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod in VIEWS:        # az 0 = seen from +X
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, ee = math.radians(az), math.radians(el); d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee))); cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([142, 160, 152])/255*(1 - al), np.ones_like(al)], 2))
    Sh = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0); im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("mage_shield-g4", "mage_shield_g4", (700, 80), model)
