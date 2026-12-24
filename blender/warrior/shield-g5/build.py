"""Shogun Moon Gate, the Warrior's grade 5 shield (6 Hinokawa): a golden moon in a black window lattice over lit paper.
blender -b --factory-startup --python build.py   (method, size, origin and straps from ../shield-g4)
Static mesh in metres, face +X, up +Z. The window is painted on a closed face, only the moon is a real low shape."""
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
BR, BD, BL, BS, LN = "#c2923a", "#6e4717", "#e8c25f", "#fff0b4", "#170d0e"        # polished gold: base, dark, light, shine, line
RE, RD, RX, RL, RS = "#c52f26", "#8a1c1d", "#4a0f13", "#e2523d", "#f59079"        # red lacquer of the g5 armor
BK, BKD, BKS = "#2a2829", "#171516", "#686366"
WD, WDD, WDL = "#4e3424", "#2c1b13", "#6f4c34"
R = .288; CZ = 0.0; N = 24
OUT = [(R*math.sin(2*math.pi*i/N), R*math.cos(2*math.pi*i/N)) for i in range(N)]
ISL = dict(front=(8, 8, 368, 368), moon=(392, 8, 112, 150), edge=(392, 174, 112, 40), strap=(392, 230, 112, 36), back=(8, 392, 112, 112))
MO, MI = (0, -.03, .385), (0, .075, .285)       # moon: circle outside and circle inside (y, z, radius) in parts of the radius
def crescent(n=14):
    """Outer and inner points of the moon from one horn round below to the other."""
    d = MI[1] - MO[1]; zi = (MO[2]**2 - MI[2]**2 + d*d)/(2*d); a = math.acos(max(-1, min(1, zi/MO[2]))); b = math.atan2(MO[2]*math.sin(a), zi - d)
    f = lambda c, r, q: [(r*math.sin(t), c + r*math.cos(t)) for t in (q + (2*math.pi - 2*q)*i/n for i in range(n + 1))]
    return f(MO[1], MO[2], a), f(MI[1], MI[2], b)
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BR)); GL = Image.new("L", (512, 512)); w, h = FW, FH; m = w/2; U = R*SC; pol = lambda r, a: (m + r*U*math.sin(a), m - r*U*math.cos(a)); g = lambda P: [(m + x*U, m - y*U) for x, y in P]; circ = lambda r, n=96: [pol(r, 2*math.pi*i/n) for i in range(n + 1)]
    rd = math.radians; c = Canvas(w, h, BR)
    # gold rim with eight points that reach into the red ring
    c.fill(circ(1.04), BR); c.line(circ(.985), 4, BL, .5); c.line(circ(.992), 1.5, BS, .2); c.line(circ(.945), 5, BL, 1.2, .7)
    lobe = [pol(.905 - .10*max(0, 1 - min(a % 45, 45 - a % 45)/13)**1.7, rd(a)) for a in range(0, 361)]
    c.line(lobe, 7, BD, .8, .8); c.fill(lobe, RE); c.line([pol(math.hypot(x - m, m - y)/U + .022, math.atan2(x - m, m - y)) for x, y in lobe], 1.8, BS, .2, .9); c.line(lobe, 3, LN)
    c.line(circ(.80), 13, RL, 3, .85); c.line(circ(.725), 9, RD, 2, .9)
    for a in (-40, -6, 28, 62): c.line([pol(.835, rd(a + k)) for k in range(0, 15, 2)], 4, RS, 1.3, .7); c.line([pol(.845, rd(a + 3 + k)) for k in range(0, 8, 2)], 1.6, "#ffe3d6", .4, .8)
    c.line(lobe, 2.6, LN)
    for k in range(8): x, y = pol(.915, rd(45*k)); c.ell(x, y, 5.2, 5.2, LN); c.ell(x, y, 4, 4, BL); c.ell(x - 1, y - 1.2, 1.6, 1.6, BS)
    for a in (-67, -22, 22, 67):       # blossoms above, flames below
        x, y = pol(.80, rd(a)); T = [(x + 7.2*math.cos(t), y + 7.2*math.sin(t)) for t in (rd(a - 90 + 72*k) for k in range(5))]
        for px_, py_ in T: c.ell(px_, py_, 6.6, 6.6, RX, .4, .8)
        for px_, py_ in T: c.ell(px_, py_, 5.4, 5.4, BL); c.ell(px_ - .8, py_ - 1, 2.6, 2.6, BS, .5, .8)
        c.ell(x, y, 3.2, 3.2, BD); c.ell(x, y, 1.8, 1.8, BS)
    for a in (112, 157, 203, 248):
        s = 1 if a < 180 else -1; F = lambda P: [pol(r, rd(a + s*d)) for d, r in P]
        T = [([(15, .765), (6, .755), (-4, .775), (-9, .81), (-17, .815)], .034), ([(13, .775), (5, .79), (1, .825), (-6, .845), (-9, .875)], .030), ([(14, .78), (10, .815), (9, .845), (4, .87)], .026)]
        def tongue(Q, wd):       # a curved flame that ends in a point
            t = np.linspace(0, len(Q) - 1, 22); k = np.arange(len(Q)); sm = lambda v: np.convolve(np.pad(np.interp(t, k, v), 3, "reflect", reflect_type="odd"), np.ones(7)/7, "valid"); X = np.array(F(list(zip(sm([q_[0] for q_ in Q]), sm([q_[1] for q_ in Q])))))
            n = np.gradient(X, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1)/np.linalg.norm(n, axis=1)[:, None]; W = (wd*U*np.sin(np.pi*np.linspace(.22, 1, 22))**.8)[:, None]; return [tuple(p) for p in X + n*W] + [tuple(p) for p in (X - n*W)[::-1]], [tuple(p) for p in X[2:15]]
        L = [tongue(*z) for z in T]
        for P, _ in L: c.line(P + P[:1], 2.6, RX, .2)
        for P, _ in L: c.fill(P, BR)
        for _, X in L: c.line(X, 2.6, BL, .3); c.line(X[1:8], 1.1, BS, .2)
    # lit paper, strongest inside the moon
    q = Canvas(w, h, "#eed7a4"); q.fill(circ(.72), "#eed7a4", 0, 1, 60); q.ell(m, m, .54*U, .54*U, "#f8e8bd", 12, 1, 85); q.ell(m, m - .06*U, .33*U, .33*U, "#fff6d2", 7, 1, 200)
    q.line(circ(.67), 10, "#b9803a", 4, .7, 25)
    V = [(-.47, .47), (.47, .47)]; bars = [[(s*.45, -.7), (s*.45, .7)] for s in (1, -1)] + [[(-.7, s*.45), (.7, s*.45)] for s in (1, -1)] + [[(0, s*.45), (0, s*.7)] for s in (1, -1)] + [[(s*.45, 0), (s*.7, 0)] for s in (1, -1)]
    for P in bars: q.line([(x + 1.5, y + 2.5) for x, y in g(P)], 13, "#a8692c", 1.6, .65, 20)
    for P in bars: q.line(g(P), 11.5, LN, 0, 1, 0)
    for P in bars: q.line(g(P), 9, BK, 0, 1, 0); q.line([(x - 2.2, y - 2.2) for x, y in g(P)], 1.7, BKS, .3)
    c.clip(q, circ(.68)); c.line(circ(.685), 14.5, LN); c.line(circ(.685), 11.5, BK); c.line(circ(.70), 2, BKS, .3)
    # flat moon under the real one, for the far view
    O, I = crescent(28); P = g(O + I[::-1]); c.line([(x + 1, y + 3) for x, y in P + P[:1]], 6, "#7a4a1c", 2, .7); c.fill(P, "#a87426", 0, 1, 0); mid = [((a[0]*.45 + b[0]*.55), (a[1]*.45 + b[1]*.55)) for a, b in zip(O, I)]
    c.fill(g(I + mid[::-1]), "#d9a440", .3, 1, 0); c.line(P + P[:1], 4, LN); c.line(g(mid[2:-2]), 1.6, BS, .3); c.put(A, GL, ISL["front"])
    # moon: u along the crescent, v from the outer edge over the ridge to the inner edge
    w, h = ISL["moon"][2:]; c = Canvas(w, h, BR); c.rect(-8, -8, w + 8, h*.5, "#a87426"); c.rect(-8, h*.5, w + 8, h + 8, "#d9a440"); c.rect(-8, -8, w + 8, h*.14, "#4e3010", 4, .95); c.rect(-8, h*.28, w + 8, h*.42, BR, 4, .8); c.rect(-8, h*.46, w + 8, h*.53, BS, 1.2); c.rect(-8, h*.60, w + 8, h*.70, BL, 5, .8); c.rect(-8, h*.88, w + 8, h + 8, "#6b4212", 2, .9); c.put(A, GL, ISL["moon"])
    # back: dark planks, red ring with black clamps, gold edge
    w, h = ISL["back"][2:]; k = w/FW; c = Canvas(w, h, WD); b = lambda r, a: (w/2 + r*U*k*math.sin(a), h/2 - r*U*k*math.cos(a)); cb = lambda r: [b(r, 2*math.pi*i/48) for i in range(49)]
    for i in range(7): x = w*(i + .5)/7 - w/14; c.rect(x + 1.5, -8, x + 6, h + 8, WDL, 1.2, .7); c.line([(x, -8), (x, h + 8)], 1.4, "#1a0f0a"); c.line([(x + 9, 10 + 9*i % 40), (x + 10, 60 + 7*i % 40)], .7, WDD, .2)
    c.line(cb(.74), 5, "#1a0f0a", 1.5, .8); c.line(cb(.86), 11, RE); c.line(cb(.90), 2.6, RL, .5); c.line(cb(.765), 2.2, LN); c.line(cb(.80), 2, RD, .4); c.line(cb(.985), 4.6, BR); c.line(cb(.99), 1.6, BS, .2); c.line(cb(.94), 1.2, LN)
    for i in range(8): a = math.pi/4*i; P = [b(.95, a - .08), b(.95, a + .08), b(.75, a + .10), b(.75, a - .10)]; c.fill(P, BK); c.line(P + P[:1], 1.1, LN); c.ell(*b(.85, a), 1.9, 1.9, BL)
    c.put(A, GL, ISL["back"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#5d3a26"); c.rect(-8, h*.15, w + 8, h*.5, "#855a3c", 3); c.rect(-8, h*.78, w + 8, h + 8, "#3c2316", 1.5)
    for y in (h*.13, h*.87): c.line([(-8, y), (w + 8, y)], 1, "#281409")
    for x in (9, 24, w - 24, w - 9): c.rivet(x, h/2, 3.6)
    c.put(A, GL, ISL["strap"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, BR); c.rect(-8, h*.6, w + 8, h + 8, BD, 4, .8); c.rect(-8, h*.1, w + 8, h*.3, BL, 2.5, .95); c.rect(-8, h*.12, w + 8, h*.18, BS, .6, .6); c.put(A, GL, ISL["edge"])
    save(A, GL, "warrior_shield-g5")

def moon(m):       # low ridge that rises out of the paper
    O, I = crescent(); n = len(O) - 1; P = lambda p, x: (x, p[0]*R, p[1]*R); mid = [((a[0]*.45 + b[0]*.55), (a[1]*.45 + b[1]*.55)) for a, b in zip(O, I)]
    for i in range(n):
        for A_, B_, x0, x1, v0, v1 in ((O, mid, .030, .055, 0, .5), (mid, I, .055, .030, .5, 1)):
            c = np.array(P(((A_[i][0] + B_[i][0])/2, (A_[i][1] + B_[i][1])/2), 0)); m.quad([P(A_[i], x0), P(A_[i+1], x0), P(B_[i+1], x1), P(B_[i], x1)], [uv("moon", i/n, v0), uv("moon", (i+1)/n, v0), uv("moon", (i+1)/n, v1), uv("moon", i/n, v1)], False, (1, 0, 0))
def model(lod):
    m = Mesh()
    if lod: body(m, OUT[::2], [(1.0, -.002, True), (.80, .036, True), (.66, .034, False)], .040, None); return m
    body(m, OUT, [(1.0, .010, True), (.965, .032, True), (.90, .036, True), (.73, .041, True), (.645, .041, True), (.64, .034, False)], .037, -.008); straps(m, -.008, -.018, .13, ((.065, .026), (-.07, .026))); moon(m)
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
build_all("warrior_shield-g5", "warrior_shield_g5", (700, 80), model)
