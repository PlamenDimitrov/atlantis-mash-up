"""Helm Wheel, the Warrior's grade 6 shield (7 Port Mercy): a ship's wheel closed by planks, brass ring, eight handles, teal glass dome.
blender -b --factory-startup --python build.py   (method, origin, front and straps from ../shield-g5)
Static mesh in metres, face +X, up +Z. Glass is a closed painted dome."""
import math, os, random, subprocess, sys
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
BR, BD, BL, BS, LN = "#a27a33", "#54391a", "#c79f4e", "#fbe6a8", "#16110f"        # old brass as on the g6 armor
WD, WDD, WDL, WDS = "#7a4c30", "#452818", "#a06a44", "#c99264"
GL, GLD, GLL, GLX = "#3fd6c0", "#0f6f6c", "#8ff5e2", "#eafff8"
CO, COD, COL, COX = "#d8505a", "#8e2a38", "#ee7b7c", "#ffc2b8"
R = .234; CZ = 0.0; N = 24
OUT = [(R*math.sin(2*math.pi*i/N), R*math.cos(2*math.pi*i/N)) for i in range(N)]
ISL = dict(front=(8, 8, 312, 312), back=(8, 336, 168, 168), handle=(336, 8, 70, 150), coral=(422, 8, 82, 150), edge=(336, 174, 168, 40), strap=(336, 230, 168, 50))
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(WD)); GL_ = Image.new("L", (512, 512)); w, h = FW, FH; m = w/2; U = R*SC; rd = math.radians
    def planks(c, xs, y0, y1, seed):
        r = random.Random(seed)
        for a, b in zip(xs, xs[1:]):
            k = b - a; c.rect(a, y0, b, y1, WD); c.rect(a + .1*k, y0, a + .5*k, y1, WDL, 1.6, .75); c.rect(a + .74*k, y0, b, y1, WDD, 1.6, .7); c.line([(a + 2.4, y0), (a + 2.4, y1)], 1.2, WDS, .2, .8)
            for _ in range(4): x, y = a + k*r.uniform(.2, .85), r.uniform(y0, y1*.8); c.line([(x, y), (x + 1.4, y + 20), (x, y + 40)], .9, r.choice((WDD, WDD, WDS)), .1, .8)
        for a in xs: c.line([(a, y0), (a, y1)], 2.2, LN, .1)
    c = Canvas(w, h, WD); pol = lambda r, a: (m + r*U*math.sin(a), m - r*U*math.cos(a)); circ = lambda r, n=96: [pol(r, 2*math.pi*i/n) for i in range(n + 1)]
    planks(c, [m + (i - 3.5)*.235*U for i in range(8)], -8, h + 8, 4); c.line(circ(.74), 22, LN, 5, .75); c.line(circ(.40), 14, LN, 5, .7)
    for k in range(8):       # turned spokes
        a = rd(45*k); P = [pol(.30, a), pol(.84, a)]; n = (math.cos(a), math.sin(a)); sh = lambda P, d: [(x + n[0]*d, y + n[1]*d) for x, y in P]
        s = -1 if n[0] + n[1]*.2 > 0 else 1; c.line([(x + 1.5, y + 3) for x, y in P], 17, LN, 2.5, .6); c.line(P, 14.5, LN); c.line(P, 11.5, WD); c.line(sh(P, s*2.6), 4.2, WDL, .5); c.line(sh(P, s*3.4), 1.6, WDS, .3); c.line(sh(P, -s*3.8), 3.4, WDD, .5, .9)
        for q in (.47, .69):
            bx = lambda e, v: [(x + n[0]*j, y + n[1]*j) for (x, y), j in ((pol(q - e, a), -v), (pol(q + e, a), -v), (pol(q + e, a), v), (pol(q - e, a), v))]
            c.fill(bx(.030, 8), LN); c.fill(bx(.017, 7), WD); c.line([(bx(.017, 5)[0 if s < 0 else 3]), (bx(.017, 5)[1 if s < 0 else 2])], 2.4, WDS, .4)
    # wooden rim and the brass ring on it
    c.line(circ(1.0), 26, WD); c.line(circ(.985), 5, WDS, 1.2, .7); mm = Canvas(w, h, BR); mm.line(circ(.875), 28, BR); mm.line(circ(.90), 8, BL, 1.6); mm.line(circ(.915), 2.6, BS, .5); mm.line(circ(.81), 6, BD, 1.8, .9)
    for a in (-52, -12, 34, 80, 140, 215, 265): mm.line([pol(.875, rd(a + j)) for j in range(0, 17, 2)], 15, BS, 2.6, .85)
    mm.fill([pol(.79, 2*math.pi*i/96) for i in range(97)], WD); ring = circ(.955) + circ(.795)[::-1]; c.clip(mm, ring); c.line(circ(.955), 2.6, LN); c.line(circ(.795), 3, LN); c.line(circ(.818), 1.3, BS, .2, .8)
    for k in range(8): c.rivet(*pol(.875, rd(45*k)), 4.2); c.rivet(*pol(.875, rd(45*k + 22.5)), 3)
    for a, r_, q in ((14, .90, 6), (22, .86, 4.2), (-70, .88, 5.5), (-62, .85, 3.8), (152, .885, 5.4)): x, y = pol(r_, rd(a)); c.ell(x, y, q*1.25, q*1.25, LN); c.ell(x, y, q, q, "#e6dcc4"); c.ell(x, y, q*.7, q*.7, "#a89a80"); c.ell(x, y, q*.42, q*.42, "#3a2f28")
    # hub with the glass
    c.ell(m, m, .375*U, .375*U, LN); c.ell(m, m, .35*U, .35*U, BR); c.line([pol(.31, rd(a)) for a in range(-100, 41, 5)], 9, BL, 1.6); c.line([pol(.325, rd(a)) for a in range(-80, 11, 5)], 4, BS, .8); c.line([pol(.29, rd(a)) for a in range(90, 230, 5)], 8, BD, 2, .8)
    for k in range(8): c.rivet(*pol(.29, rd(45*k + 22.5)), 2.6)
    c.ell(m, m, .235*U, .235*U, LN); c.ell(m, m, .215*U, .215*U, GLD, 0, 1, 150); c.ell(m, m, .19*U, .19*U, GL, 2, 1, 200); c.ell(m + 2, m + 4, .13*U, .12*U, GLL, 4, 1, 235); c.line([pol(.145, rd(a)) for a in range(-75, 6, 5)], 5, GLX, .5, 1, 255); c.ell(m + .08*U, m + .09*U, 2.6, 2.6, GLX, .4, 1, 255)
    c.put(A, GL_, ISL["front"])
    w, h = ISL["back"][2:]; k = w/FW; c = Canvas(w, h, WD); b = lambda r, a: (w/2 + r*U*k*math.sin(a), h/2 - r*U*k*math.cos(a)); cb = lambda r: [b(r, 2*math.pi*i/64) for i in range(65)]
    planks(c, [w*(i + .5)/7 - w/14 for i in range(-1, 9)], -8, h + 8, 7); c.line(cb(.76), 6, LN, 2, .7); c.line(cb(.90), 16, WD); c.line(cb(.93), 4, WDL, .8); c.line(cb(.965), 1.6, WDS, .3); c.line(cb(.82), 3, WDD, .6, .9); c.line(cb(.795), 2, LN); c.line(cb(1.0), 2, LN)
    for i in range(8): a = math.pi/4*(i + .5); P = [b(1.02, a - .085), b(1.02, a + .085), b(.77, a + .11), b(.77, a - .11)]; c.fill(P, BR); c.line([b(.95, a - .05), b(.82, a - .06)], 3, BS, .6); c.line(P + P[:1], 1.6, LN); c.ell(*b(.89, a + .03), 2.2, 2.2, BD)
    c.put(A, GL_, ISL["back"])
    w, h = ISL["handle"][2:]; c = Canvas(w, h, WD); c.rect(w*.1, -8, w*.45, h + 8, WDL, 5); c.rect(w*.2, -8, w*.32, h + 8, WDS, 2, .95); c.rect(w*.62, -8, w*.95, h + 8, WDD, 6, .85); c.rect(-8, h*.80, w + 8, h + 8, BR); c.rect(w*.1, h*.80, w*.4, h + 8, BS, 3); c.line([(-8, h*.79), (w + 8, h*.79)], 3, LN)
    for y in (h*.6, h*.66): c.line([(-8, y), (w + 8, y)], 2, WDD, .3)
    c.rect(-8, -8, w + 8, h*.08, WDS, 3, .6); c.put(A, GL_, ISL["handle"])
    w, h = ISL["coral"][2:]; c = Canvas(w, h, CO); c.rect(-8, -8, w + 8, h*.25, COX, 9, .9); c.rect(w*.3, -8, w*.6, h, COL, 6, .8); c.rect(-8, h*.78, w + 8, h + 8, COD, 9, .9); [c.ell((k*29) % 78 + 2, 16 + k*9, 2, 2.2, COX) for k in range(14)]; c.put(A, GL_, ISL["coral"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#5d3a26"); c.rect(-8, h*.15, w + 8, h*.5, "#855a3c", 3); c.rect(-8, h*.78, w + 8, h + 8, "#3c2316", 1.5)
    for y in (h*.13, h*.87): c.line([(-8, y), (w + 8, y)], 1.4, "#281409")
    for x in (13, 34, w - 34, w - 13): c.rivet(x, h/2, 4.4)
    c.put(A, GL_, ISL["strap"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, WD); c.rect(-8, h*.6, w + 8, h + 8, WDD, 4, .8); c.rect(-8, h*.12, w + 8, h*.42, WDL, 3, .95); c.rect(-8, h*.1, w + 8, h*.18, WDS, .8, .8); [c.line([(x, h*.5 + x % 9), (x + 22, h*.48 + x % 9)], 1, WDD, .2) for x in range(0, 168, 26)]; c.put(A, GL_, ISL["edge"])
    save(A, GL_, "warrior_shield-g6")

def tub(m, C, r, n, key, v0, v1, up=(1, 0, 0), cap=True):
    C = [np.array(c, float) for c in C]; k = len(C) - 1; rows = []
    for i, c in enumerate(C):
        d = C[min(i + 1, k)] - C[max(i - 1, 0)]; d /= np.linalg.norm(d); x = np.array(up, float); x -= d*x.dot(d); x /= np.linalg.norm(x); y = np.cross(d, x); rows.append([c + (x*math.cos(2*math.pi*j/n) + y*math.sin(2*math.pi*j/n))*r[i] for j in range(n + 1)])
    V_ = lambda i: v0 + (v1 - v0)*i/k
    for i in range(k):
        for j in range(n): P = [rows[i][j], rows[i][j+1], rows[i+1][j+1], rows[i+1][j]]; m.quad(P, [uv(key, j/n, V_(i)), uv(key, (j+1)/n, V_(i)), uv(key, (j+1)/n, V_(i+1)), uv(key, j/n, V_(i+1))], False, sum(P)/4 - (C[i] + C[i+1])/2)
    d = C[-1] - C[-2]; d /= np.linalg.norm(d)
    for j in range(n): m.tri([rows[-1][j], rows[-1][j+1], C[-1] + d*r[-1]*.6], [uv(key, j/n, v1), uv(key, (j+1)/n, v1), uv(key, .3, v1)], False, d)
def hub(m, rings, xc, n, a0=0):       # brass hub and glass dome, painted with the front
    P = lambda s, x, i: (x, s*R*math.sin(2*math.pi*(i + a0)/n), s*R*math.cos(2*math.pi*(i + a0)/n))
    for (s, x, fl), (s1, x1, _) in zip(rings, rings[1:]):
        for i in range(n): Q = [P(s, x, i), P(s, x, i + 1), P(s1, x1, i + 1), P(s1, x1, i)]; c = np.mean(Q, 0); m.quad(Q, [fuv(q[1], q[2]) for q in Q], fl, (.4, c[1]*9, c[2]*9) if x1 - x > .01 and s - s1 < .03 else (1, 0, 0))
    s, x, _ = rings[-1]
    for i in range(n): Q = [P(s, x, i), P(s, x, i + 1), (xc, 0, 0)]; m.tri(Q, [fuv(q[1], q[2]) for q in Q], False, (1, 0, 0))
def spokes(m):
    for k in range(8):
        a = math.pi/4*k; d, n = np.array((0, math.sin(a), math.cos(a))), np.array((0, math.cos(a), -math.sin(a))); X = np.array((1., 0, 0)); p = lambda r, s, x: d*r*R + n*s*.0092 + X*x
        T_ = [p(.33, -1, .0385), p(.33, 1, .0385), p(.80, 1, .0385), p(.80, -1, .0385)]; m.quad(T_, [fuv(q[1], q[2]) for q in T_], True, X)
        for s in (1, -1): Q = [p(.33, s, .0385), p(.80, s, .0385), p(.80, s*1.05, .028), p(.33, s*1.05, .028)]; m.quad(Q, [fuv(*(q - n*s*.001)[1:]) for q in Q], True, n*s)
def handles(m, far):
    for k in range(8):
        a = math.pi/4*k; d = np.array((0, math.sin(a), math.cos(a))); at = lambda r: d*r + np.array((.0155, 0, 0))
        if far:       # flat paddle: front and back
            n = np.array((0, math.cos(a), -math.sin(a))); P = [at(.222) - n*.010, at(.222) + n*.010, at(.309) + n*.013, at(.309) - n*.013]; u = [uv("handle", *q) for q in ((.1, 1), (.5, 1), (.5, 0), (.1, 0))]; m.quad(P, u, True, (1, 0, 0)); m.quad([p - np.array((.0005, 0, 0)) for p in P], u, True, (-1, 0, 0)); continue
        tub(m, [at(.228), at(.254), at(.287), at(.3015)], [.0118, .0112, .0172, .0140], 5, "handle", 1, 0)
def coral(m):
    o = np.array((.036, -.115, -.172)); u = np.array((.62, -.12, .55)); u /= np.linalg.norm(u); s = np.array((0, 1., 0)); p = lambda a, b: o + (u*a + s*b)*1.3
    tub(m, [p(0, 0), p(.024, .001), p(.05, -.002)], [.0100, .0085, .0062], 4, "coral", .95, 0); tub(m, [p(.010, 0), p(.038, .021)], [.0080, .0060], 4, "coral", .8, 0); tub(m, [p(.006, 0), p(.031, -.023)], [.0080, .0060], 4, "coral", .8, 0)
def model(lod):
    m = Mesh()
    if lod: body(m, OUT[::3], [(1.0, -.002, True), (.80, .038, True)], .040, None); handles(m, True); hub(m, [(.40, .036, True), (.20, .050, False)], .060, 4, .5); return m
    body(m, OUT, [(1.0, .010, True), (.975, .037, True), (.80, .041, True), (.785, .029, True)], .029, -.008); spokes(m); hub(m, [(.365, .027, True), (.35, .044, True), (.215, .047, True), (.15, .058, False)], .0635, 10); handles(m, False); coral(m)
    straps(m, -.008, -.018, .13, ((.065, .026), (-.07, .026)))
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
build_all("warrior_shield-g6", "warrior_shield_g6", (700, 80), model)
