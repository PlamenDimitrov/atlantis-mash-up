"""Frost Ice Hole, the Warrior's grade 4 shield (5 Revnsfjord): lake ice in an iron ring, a raven frozen inside.
blender -b --factory-startup --python build.py   (method, size, origin and straps from ../shield-water)
Static mesh in metres, face +X, up +Z. The ice is painted, solid."""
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
BR, BD, BL, BS, LN = "#6d727a", "#3a3d43", "#9ca4ad", "#e4eaee", "#17191c"        # worn iron: base, dark, light, shine, line
WD, WDD, WDL = "#74523a", "#432c1e", "#a57c56"
R = .288; CZ = 0.0; N = 24
OUT = [(R*math.sin(2*math.pi*i/N), R*math.cos(2*math.pi*i/N)) for i in range(N)]
ISL = dict(front=(8, 8, 368, 368), clamp=(392, 8, 112, 150), edge=(392, 174, 112, 40), strap=(392, 230, 112, 36), back=(8, 392, 112, 112))
ICE = .775; CLAMPS = (0, 120, 240)       # degrees from the top; the ice reaches to ICE of the radius
CL = [(1.012, .036, .036), (.86, .036, .047), (.62, .034, .052), (.49, .0, .053)]       # one clamp: r, half width, height
def raven():        # y right, z up, in parts of the radius; wings open, head to the left
    W, F = [], []
    tips = [(.50, .52, .30, .33), (.575, .43, .31, .29), (.62, .32, .30, .24), (.625, .20, .28, .19), (.59, .08, .25, .14), (.52, -.03, .22, .10), (.44, -.11, .18, .07), (.35, -.165, .14, .04), (.25, -.19, .10, .0)]
    for s in (1, -1):
        W.append([(0, .20), (s*.10, .22), (s*.20, .33), (s*.31, .39), (s*.40, .385), (s*.42, .27), (s*.40, .14), (s*.32, .02), (s*.20, -.08), (s*.08, -.12), (0, -.1)])
        for x, y, a, b in tips:
            dx, dy = x - a, y - b; L = math.hypot(dx, dy); n = (-dy/L*.034, dx/L*.034); P = [(a + n[0], b + n[1]), (a + dx*.7 + n[0]*1.1, b + dy*.7 + n[1]*1.1), (x, y), (a + dx*.75 - n[0]*1.1, b + dy*.75 - n[1]*1.1), (a - n[0], b - n[1])]; F.append([(s*p, q) for p, q in P])
    B = [(-.07, .30), (-.12, .12), (-.125, -.04), (-.08, -.22), (0, -.30), (.08, -.22), (.125, -.04), (.12, .12), (.07, .28)]
    H = [(.075, .27), (.085, .36), (.05, .425), (-.01, .45), (-.08, .435), (-.12, .405), (-.20, .385), (-.255, .335), (-.268, .28), (-.215, .315), (-.13, .325), (-.09, .28)]
    T = [[(0, -.16), (x - .05, y + .1), (x, y), (x + .05, y + .1)] for x, y in ((-.20, -.47), (-.105, -.54), (0, -.575), (.105, -.54), (.20, -.47))]
    G = [[(s*.07, -.18), (s*.15, -.30)] for s in (1, -1)] + [[(s*.15, -.30), (s*(.15 + a), -.30 - b)] for s in (1, -1) for a, b in ((-.05, .07), (.02, .09), (.08, .05))]
    return W + [B, H] + T, F, G
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BR)); GL = Image.new("L", (512, 512)); w, h = FW, FH; m = w/2; U = R*SC; pol = lambda r, a: (m + r*U*math.sin(a), m - r*U*math.cos(a)); g = lambda P: [(m + x*U, m - y*U) for x, y in P]; circ = lambda r, n=72: [pol(r, 2*math.pi*i/n) for i in range(n + 1)]
    rr = __import__("random").Random(9); c = Canvas(w, h, BR)
    # iron ring with a band of knotwork
    c.fill(circ(1.04), BR); c.line(circ(.985), 5, BL, .4); c.line(circ(.995), 1.6, BS, .2); c.line(circ(.948), 3, LN); c.fill(circ(.94), "#2d2f34"); K = 20
    for i in range(K):
        a0 = 2*math.pi*i/K
        for s in (1, -1): P = [pol(.875 + s*.038*math.sin(math.pi*2*t/12), a0 + 2*math.pi/K*t/12) for t in range(13)]; c.line(P, 5.4, LN); c.line(P, 3.4, "#a39a88"); c.line([(x - .5, y - .7) for x, y in P], 1.0, "#ded6c4", .1)
        P = [pol(.875 + .038*math.sin(math.pi*2*t/12), a0 + 2*math.pi/K*t/12) for t in range(4, 9)]; c.line(P, 5.4, LN); c.line(P, 3.4, "#a39a88"); c.line([(x - .5, y - .7) for x, y in P], 1.0, "#ded6c4", .1)
    c.line(circ(.805), 5.5, LN); c.line(circ(.80), 3.8, BL); c.line(circ(.807), 1.1, BS, .1)
    for _ in range(26): a = rr.uniform(0, 6.3); x, y = pol(rr.uniform(.96, .99), a); c.line([(x, y), (x + rr.uniform(-4, 4), y + rr.uniform(-4, 4))], .7, rr.choice((BD, BS)), 0, .7)
    # the ice
    q = Canvas(w, h, "#a9dbea"); q.fill(circ(ICE), "#74b4cf"); q.ell(m, m, .66*U, .66*U, "#a6d9e9", 14); q.ell(m, m - .04*U, .46*U, .44*U, "#d3f1f8", 15)
    for _ in range(15): a, r = rr.uniform(0, 6.3), rr.uniform(.2, .7); x, y = pol(r, a); s = rr.uniform(18, 44); q.fill([(x + s*math.cos(t + rr.uniform(-.4, .4)), y + s*math.sin(t)*.7) for t in (0, 1.3, 2.6, 3.9, 5.2)], rr.choice(("#eafaff", "#eafaff", "#5fa3c2")), 2, .22)
    W, F, L = raven(); al = [g(p) for p in W + F]
    for p in al: q.line(p + p[:1], 13, "#e9fbff", 5, .5, 45)       # bright, faintly glowing ice round the bird
    for p in al: q.line(p + p[:1], 4, "#f6feff", 1.2, .85, 60)
    for p in L: q.line(g(p), 8, "#eefcff", 1.5, .7, 50)
    DK, MD, LT = "#1b2b3d", "#30475e", "#547089"
    for p in F: q.fill(g(p), DK, .2, 1, 0)
    for p in W: q.fill(g(p), DK, .2, 1, 0)
    for p in L: q.line(g(p), 4, DK, 0, 1, 0)
    for p in F: p = g(p); q.line([p[0], p[1], p[2]], 1.5, LT, .2, .85); q.line([((p[0][0] + p[4][0])/2, (p[0][1] + p[4][1])/2), p[2]], .8, "#0e1926")
    for s in (1, -1):
        for k in range(3): P = [(s*(.10 + .27*t), .17 - .07*k + (.17 - .02*k)*t**.8) for t in (0, .25, .5, .75, 1)]; q.line(g(P), 2.2, MD, .3); q.line(g([(x, y + .012) for x, y in P]), .9, LT, .2, .8)
    for y in (.16, .08, 0, -.08, -.16): q.line(g([(-.075, y + .03), (0, y - .02), (.075, y + .03)]), 1.6, MD, .3)
    q.line(g([(-.11, .355), (-.19, .35), (-.25, .31)]), 1, LT); q.ell(*g([(-.045, .375)])[0], 3.6, 3.2, "#0e1926", 0, 1, 0); q.ell(*g([(-.05, .378)])[0], 2.2, 2, "#dff9ff", 0, 1, 200)
    # white cracks from the rim, on the ice above the bird
    for i in range(17):
        a = 2*math.pi*(i + rr.uniform(.15, .85))/17
        if min(abs((math.degrees(a) - k + 180) % 360 - 180) for k in CLAMPS) < 11: continue
        P = [pol(ICE + .01, a)]; r = ICE; e = a
        for k in range(rr.choice((2, 3))): r -= rr.uniform(.045, .075); e += rr.uniform(-.12, .12); P.append(pol(r, e))
        q.line(P, 4, "#dff7ff", 2, .7, 45); q.line(P, 1.9, "#ffffff", 0, 1, 110); z = pol(ICE - .05, e + rr.choice((-.17, .17))); q.line([P[1], z], 1.2, "#ffffff", 0, 1, 120)
    for x0, wd, k in ((-.47, .055, .55), (-.37, .022, .5)): q.fill(g([(x0, .42), (x0 + wd, .45), (x0 + wd - .15, .10), (x0 - .15, .06)]), "#ffffff", 1.4, k*.6)
    q.line(circ(.768), 5, "#3b7898", 2, .7); c.clip(q, circ(ICE)); c.line([pol(.758, t/10) for t in range(-14, 5)], 1.8, "#ffffff", .4, .85)
    # clamps: the three small painted ones, and flat copies of the three real ones for the far view
    for d in (60, 180, 300):
        a = math.radians(d); P = [pol(1.03, a - .115), pol(1.03, a + .115), pol(.785, a + .135), pol(.785, a - .135)]; c.fill([(m + (x - m)*1.0, m + (y - m)*1.0) for x, y in P], BR); c.line(P + P[:1], 3.4, LN); c.line([P[3], P[0], P[1]], 1.5, BS, .2); c.fill([pol(.99, a - .06), pol(.99, a + .07), pol(.83, a + .05), pol(.83, a - .08)], BL, 2.5, .8); c.rivet(*pol(.89, a), 5)
    for d in CLAMPS:
        a = math.radians(d); T = lambda r, s: (m + r*U*math.sin(a) + s*SC*math.cos(a), m - r*U*math.cos(a) + s*SC*math.sin(a)); P = [T(1.03, -.036), T(1.03, .036), T(.62, .034), T(.49, 0), T(.62, -.034)]; c.fill(P, BR); c.fill([T(1, -.022), T(1, .012), T(.62, .012), T(.62, -.022)], BL, 3, .8); c.line(P + P[:1], 3.4, LN); c.line([T(.64, -.03), T(1, -.032)], 1.4, BS); c.rivet(*T(.90, 0), 5.5); c.rivet(*T(.66, 0), 5.5)
    c.put(A, GL, ISL["front"])
    # real clamp: u across, v along from the rim to the point
    w, h = ISL["clamp"][2:]; c = Canvas(w, h, BR); y = lambda r: (1.012 - r)/(1.012 - .49)*h
    c.rect(-8, -8, w + 8, y(.86), BL, 4, .75); c.fill([(18, y(.84)), (70, y(.84)), (56, y(.6)), (18, y(.6))], BL, 7, .9); c.rect(w*.74, -8, w + 8, h + 8, BD, 8, .55)
    for _ in range(22): x, z = rr.uniform(6, w - 6), rr.uniform(0, h - 30); c.line([(x, z), (x + rr.uniform(-12, 12), z + rr.uniform(4, 16))], .9, rr.choice((BS, BD)), 0, .6)
    e = [(w - 2, -8), (w - 4, y(.62)), (w/2, h - 1), (4, y(.62)), (2, -8)]; c.line(e, 7, LN); c.line(e, 3.6, BL); c.line(e[2:], 2, BS); c.line([(-8, y(.86)), (w + 8, y(.86))], 2.4, BD, .4); c.line([(-8, y(.86) + 3), (w + 8, y(.86) + 3)], 1.6, BS, .4)
    for r in (.93, .66): c.rivet(w/2, y(r), 13)
    c.put(A, GL, ISL["clamp"])
    # back: planks, iron rim with rivets and the feet of the clamps
    w, h = ISL["back"][2:]; k = w/FW; c = Canvas(w, h, WD); b = lambda r, a: (w/2 + r*U*k*math.sin(a), h/2 - r*U*k*math.cos(a)); cb = lambda r: [b(r, 2*math.pi*i/48) for i in range(49)]
    for i in range(7): x = w*(i + .5)/7 - w/14; c.rect(x + 1.5, -8, x + 7, h + 8, WDL, 1.2, .7); c.line([(x, -8), (x, h + 8)], 1.4, "#24160e"); c.line([(x + 9, 10 + 9*i % 40), (x + 10, 60 + 7*i % 40)], .7, WDD, .2); c.line([(x + 12, 50 - 6*i % 30), (x + 11.5, 100)], .6, WDD, .2)
    c.line(cb(.81), 4, "#24160e", 1.5, .8); c.line(cb(.93), 11, BR); c.line(cb(.985), 2, BL); c.line(cb(.86), 1.5, BL); c.line(cb(.82), 1.4, LN)
    for i in range(6): a = math.pi/3*i; P = [b(1.05, a - .13), b(1.05, a + .13), b(.79, a + .16), b(.79, a - .16)]; c.fill(P, BL); c.line(P + P[:1], 1.4, LN); c.rivet(*b(.9, a), 2.2); c.rivet(*b(.9, a + math.pi/6), 1.4)
    c.put(A, GL, ISL["back"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#6b3f28"); c.rect(-8, h*.15, w + 8, h*.5, "#96613f", 3); c.rect(-8, h*.78, w + 8, h + 8, "#472818", 1.5)
    for y in (h*.13, h*.87): c.line([(-8, y), (w + 8, y)], 1, "#33190d")
    for x in (9, 24, w - 24, w - 9): c.rivet(x, h/2, 3.6)
    c.put(A, GL, ISL["strap"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, BR); c.rect(-8, h*.6, w + 8, h + 8, BD, 4, .8); c.rect(-8, h*.1, w + 8, h*.3, BL, 2.5, .95); c.rect(-8, h*.12, w + 8, h*.18, BS, .6, .6); c.put(A, GL, ISL["edge"])
    save(A, GL, "warrior_shield-g4")

def clamp(m, deg):       # iron bent over the rim, reaching onto the ice with a point
    a = math.radians(deg); T = lambda r, s, x: (x, r*R*math.sin(a) + s*math.cos(a), r*R*math.cos(a) - s*math.sin(a)); U = lambda r, s: uv("clamp", .5 + s/.074, (1.012 - r)/(1.012 - .49)); up = (1, 0, 0)
    for (r0, h0, x0), (r1, h1, x1) in zip(CL, CL[1:]): m.quad([T(r0, -h0, x0), T(r0, h0, x0), T(r1, h1, x1), T(r1, -h1, x1)], [U(r0, -h0), U(r0, h0), U(r1, h1), U(r1, -h1)], True, up)
    for s in (1, -1):
        for i, ((r0, h0, x0), (r1, h1, x1)) in enumerate(zip(CL, CL[1:])):
            o = np.array(T(0, s, 0)) - np.array(T(0, 0, 0)) + (np.array(T(-.6, 0, 0)) if i == 2 else 0); lo = (-.006, .026, .030, .034); m.quad([T(r0, s*h0, lo[i]), T(r1, s*h1, lo[i+1]), T(r1, s*h1, x1), T(r0, s*h0, x0)], [uv("edge", .1, .8), uv("edge", .4, .8), uv("edge", .4, .2), uv("edge", .1, .2)], True, o)
    r, h, x = CL[0]; m.quad([T(r, -h, -.006), T(r, h, -.006), T(r, h, x), T(r, -h, x)], [uv("edge", .1, .9), uv("edge", .8, .9), uv("edge", .8, .1), uv("edge", .1, .1)], True, T(1, 0, 0))
def model(lod):
    m = Mesh()
    if lod: body(m, OUT[::2], [(1.0, -.002, True), (.80, .034, True), (.76, .026, False)], .056, None); return m
    body(m, OUT, [(1.0, .010, True), (.965, .034, True), (.80, .037, True), (.765, .024, False), (.42, .044, False)], .050, -.008); straps(m, -.008, -.018, .13, ((.065, .026), (-.07, .026)))
    for d in CLAMPS: clamp(m, d)
    return m
VIEWS = ((0, 0, 0, 1), (90, 0, 0, 1), (180, 0, 0, 1), (32, 14, 0, 1), (20, 55, 0, 3), (32, 20, 1, 1))       # the 5th is the game camera, small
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
    base = cam.data.ortho_scale
    for az, el, lod, zoom in VIEWS:        # az 0 = seen from +X
        cam.data.ortho_scale = base*zoom; obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, ee = math.radians(az), math.radians(el); d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee))); cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([34, 43, 62])/255*(1 - al), np.ones_like(al)], 2))
    Sh = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0); im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("warrior_shield-g4", "warrior_shield_g4", (700, 80), model)
