"""Styx Shield, grade 2, second hand of the Warrior: black bronze dome, bronze rim and maze, gear ring round a ghost green eye.
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z, origin and size as blender/warrior/shield-water/warrior_shield_hq.fbx."""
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
R = .288; CZ = 0.0
def circle(n, r=R): return [(r*math.sin(2*math.pi*i/n), r*math.cos(2*math.pi*i/n)) for i in range(n)]
OUT, OUT2 = circle(18), circle(12)
ISL = dict(front=(8, 8, 360, 360), back=(8, 384, 240, 120), edge=(392, 8, 104, 40), gold=(392, 72, 104, 40), strap=(392, 136, 104, 20))
RIM, GEAR_OUT, GEAR_IN, EYE = .895, .425, .355, .295        # radii, as parts of R
TEETH = 10
def tooth(i):        # one tooth of the gear: base, tip, tip, base as (radius, angle)
    a, s = 2*math.pi*i/TEETH, 2*math.pi/TEETH; return [(GEAR_IN, a - .30*s), (GEAR_OUT, a - .21*s), (GEAR_OUT, a + .21*s), (GEAR_IN, a + .30*s)]
def pol(r, a): return (R*r*math.sin(a), R*r*math.cos(a))
def ppx(r, a): return px(*pol(r, a))
def arc(r, a0=0, a1=2*math.pi, n=72): return [ppx(r, a0 + (a1 - a0)*i/n) for i in range(n + 1)]
def metal(c, P, w):        # a raised bronze line: dark edge, bronze, lit upper side
    up = lambda k: [(x - k*.5, y - k) for x, y in P]
    c.line([(x + 1, y + 2) for x, y in P], w + 5, "#120d0b", 1.6, .8); c.line(P, w + 2.6, LN); c.line(P, w, BD); c.line(up(.8), w - 1.8, BR); c.line(up(1.3), w - 4.4, BL, .5); c.line(up(2.1), 1.5, BS, .4, .85)
def maze(c):
    v0, v1, s = .505, .815, math.pi/4
    K = [(.115, 0), (.115, 1), (.90, 1), (.90, 0), (.385, 0), (.385, .64), (.645, .64), (.645, .36)]
    for pair in range(4):
        T = {}
        for k in (1, -1):        # two mirrored keys, joined at their inner foot
            Q = []
            for (u0, a), (u1, b) in zip(K, K[1:]): Q += [(u0 + (u1 - u0)*t/8, a + (b - a)*t/8) for t in range(9)]
            T[k] = [ppx(v0 + (v1 - v0)*v, pair*math.pi/2 + k*u*s) for u, v in Q]
        metal(c, T[-1][::-1] + T[1], 8.6)
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BD)); GL = Image.new("L", (512, 512)); c = Canvas(FW, FH, BD); m = FW/2; RP = R*SC
    rr = __import__("random").Random(5)
    # wide polished rim
    c.fill(arc(1.06), BD); c.fill(arc(.985), BR); 
    for r, col, w, b, al in ((.955, BL, 9, 2, 1), (.962, BS, 3, .8, .8), (.913, BD, 5, 1.5, .8)): c.line(arc(r), w, col, b, al)
    for a0 in (-.9, .75, 2.6, 4.0): c.line(arc(.95, a0, a0 + .5, 20), 6, BS, 3, .7)
    for _ in range(26): a = rr.uniform(0, 6.3); r = rr.uniform(.92, .97); c.line(arc(r, a, a + rr.uniform(.03, .1), 4), .8, rr.choice((BD, BS)), .2, .5)
    # black bronze dome
    c.fill(ringpx(RIM), LN); c.fill(arc(.868), BLACK); c.ell(m - 12, m - 34, RP*.62, RP*.58, BLACK2, 26, .75); c.line(arc(.852), 2.2, EDGE, .6, .7)
    for _ in range(60): a = rr.uniform(0, 6.3); r = rr.uniform(.45, .84); x, y = ppx(r, a); l = rr.uniform(3, 9); c.line([(x, y), (x + l, y - l*rr.uniform(-.3, .6))], .8, "#85766a", .2, .5)
    maze(c)
    # gear ring: only its flat top is seen from the front
    G = [ppx(r, a) for i in range(TEETH) for r, a in tooth(i)]
    c.line(G + G[:1], 13, "#120d0b", 4, .8); c.line(G + G[:1], 4, LN); c.fill(G, BR); c.line(G + G[:1], 2.4, BL, .4)
    c.line(arc(.352), 4, BL, 1); c.line(arc(.350, -1.3, .6, 20), 2, BS, .5); c.line(arc(.314), 3.4, BD, .8)
    c.fill(arc(EYE + .012), "#173a2e")
    # the eye
    e = EYE*RP; X = lambda x, y: (m + x*e, m + y*e)
    c.fill(arc(EYE - .012), "#5cc497", 0, 1, 120); c.ell(*X(0, -.2), e*.72, e*.6, "#8fe8bf", 7, .9, 150); c.fill(arc(EYE - .012), "#5cc497", 0, 0, None)
    c.line(arc(.262, 2.2, 4.1, 20), 5, "#3b946f", 2.5, .6)
    lid = lambda k, h: [X(-.86 + 1.72*t/24, k*h*math.sin(math.pi*t/24)**.85) for t in range(25)]
    c.line(lid(-1, .74), 3, "#226b52", .5, .9, 60)
    c.fill(lid(-1, .55) + lid(1, .5)[::-1], "#a5efcb", 0, 1, 150)
    c.ell(*X(0, 0), e*.47, e*.47, "#226b52", 0, 1, 70); c.ell(*X(0, 0), e*.40, e*.40, "#6fd6a8", 0, 1, 200); c.ell(*X(0, .08), e*.27, e*.25, "#c4ffe2", 2, .9, 230)
    c.ell(*X(0, 0), e*.19, e*.19, "#12382b", 0, 1, 10); c.ell(*X(-.14, -.17), e*.07, e*.07, "#e6fff2", 0, 1, 200)
    for k, h in ((-1, .56), (1, .5)): c.line(lid(k, h), 4.6, "#1b5844", 0, 1, 25)
    c.line(lid(-1, .66), 1.6, "#d8ffea", .5, .8, 200)
    c.put(A, GL, ISL["front"]); paint_common(A, GL); save(A, GL, "warrior_shield-g2")
def paint_common(A, GL):
    """Back: one half, laid on its side (top of the shield to the left, middle line along the upper edge); the other half mirrors it."""
    w, h = ISL["back"][2:]; c = Canvas(w, h, BLACK); B = lambda y, z: ((1 - z)*w/2, y*w/2); ring = lambda r: [B(r*math.sin(t*math.pi/36), r*math.cos(t*math.pi/36)) for t in range(-6, 43)]
    c.fill(ring(1.1), BD); c.line(ring(.975), 6, BR, .8); c.line(ring(.955), 3, BL, .8); c.line(ring(.965), 1.2, BS, .3, .7)
    c.fill(ring(.905), LN); c.fill(ring(.885), BLACK); c.ell(*B(.45, .1), 62, 34, BLACK2, 12, .7)
    for i in range(5):        # eight ribs with rivets
        a = i*math.pi/4; P = lambda r, d: B(r*math.sin(a) + d*math.cos(a), r*math.cos(a) - d*math.sin(a))
        for g, col in ((.016, LN), (0, BLACK2)): c.fill([P(.3, -.05 - g), P(.72, -.05 - g), P(.90, -.10 - g), P(.90, .10 + g), P(.72, .05 + g), P(.3, .05 + g)], col)
        c.line([P(.3, -.03), P(.88, -.03)], 1.4, "#85766a", .4, .8); c.rivet(*P(.82, 0), 2.8)
    rr = __import__("random").Random(3)
    for _ in range(26): x, y = B(rr.uniform(.4, .8), rr.uniform(-.7, .7)); l = rr.uniform(3, 8); c.line([(x, y), (x + l*.4, y + l)], .7, "#85766a", .2, .5)
    pad = lambda g: [B(y, z) for y, z in ((-.29 - g, -.33 - g), (-.29 - g, .33 + g), (0, .47 + g), (.29 + g, .33 + g), (.29 + g, -.33 - g), (0, -.47 - g))]
    c.fill(pad(.04), "#120d0b", 2, .8); c.fill(pad(.012), "#1d120d"); c.fill(pad(-.012), "#6d4a35"); P = pad(-.03); c.line(P + P[:1], 1.4, "#936a4d", .3); P = pad(-.065); c.line(P + P[:1], 1, "#3a261b", .3)
    c.fill([B(y, z) for y, z in ((-.2, -.34), (.2, -.34), (.2, -.05), (-.2, -.05))], "#523626", 8, .7)
    for y, z in ((0, .41), (0, -.41), (.235, .30), (.235, -.30)): c.rivet(*B(y, z), 2.3)
    c.fill([B(y, z) for y, z in ((.29, .52), (.48, .52), (.48, -.52), (.29, -.52))], "#120d0b", 2.5, .7)        # shadow under the strap
    c.put(A, GL, ISL["back"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#6d4a35"); c.rect(-8, h*.62, w + 8, h + 8, "#3a261b", 4, .9); c.rect(-8, h*.12, w + 8, h*.36, "#936a4d", 2.5, .8)
    for y in (h*.05, h*.95): c.line([(-8, y), (w + 8, y)], 2, "#1d120d", .4)
    for x in (17, w - 17): c.line([(x, 0), (x, h)], 1.6, "#1d120d", .3)
    c.rivet(8.5, h/2, 4); c.rivet(w - 8.5, h/2, 4); c.put(A, GL, ISL["strap"])
    for name in ("edge", "gold"):
        w, h = ISL[name][2:]; c = Canvas(w, h, BR); metalstrip(c, w, h, "#8d6540")
        c.line([(-8, h*.2), (w + 8, h*.2)], 2, BS, .8, .7); c.put(A, GL, ISL[name])

# ---------- a shield: rings of the outline, front painted flat (y right, z up) ----------
FX, FY, FW, FH = ISL["front"]
YS = max(abs(y) for y, z in OUT); Z0, Z1 = min(z for y, z in OUT), max(z for y, z in OUT)
SC = min(FW/(2*YS), FH/(Z1 - Z0))        # texture pixels a metre
def px(y, z): return (FW/2 + y*SC, FH/2 - (z - (Z0 + Z1)/2)*SC)
def ring2(s, outline=None): return [(y*s, CZ + (z - CZ)*s) for y, z in (outline or OUT)]
def ringpx(s): return [px(y, z) for y, z in ring2(s)]
def fuv(y, z): a, b = px(y, z); return uv("front", a/FW, b/FH)
def buv(y, z): return uv("back", .5 - z/(2*R), abs(y)/R)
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
def model(lod):
    m = Mesh()
    if lod:
        body(m, OUT2, [(1, .010, False), (GEAR_OUT, .053, False)], .082, -.008); return m
    body(m, OUT, [(1.0, .010, False), (.905, .021, True), (RIM, .010, False), (.64, .040, False), (.33, .056, False)], None, -.008)
    G = [[pol(r, a) for r, a in tooth(i)] for i in range(TEETH)]; top, eye = .067, []
    for i in range(TEETH):
        g, nx = G[i], G[(i + 1) % TEETH]; s = 2*math.pi/TEETH; a, b, a2 = pol(EYE, i*s), pol(EYE, (i + .5)*s), pol(EYE, (i + 1)*s)
        for t in ((a, g[0], g[1]), (a, g[1], g[2]), (a, g[2], g[3]), (a, g[3], b), (b, g[3], nx[0]), (b, nx[0], a2)): m.tri([(top, *p) for p in t], [fuv(*p) for p in t], True, (1, 0, 0))
        for k, (p, q) in enumerate(((g[0], g[1]), (g[1], g[2]), (g[2], g[3]), (g[3], nx[0]))):
            d = (0, q[1] - p[1], p[0] - q[0]); d = d if k in (0, 2) else (0, p[0] + q[0], p[1] + q[1])
            if k == 0: d = (0, *(np.array(p) - np.array(g[3])))
            if k == 2: d = (0, *(np.array(q) - np.array(g[0])))
            lo = [.042 if math.hypot(*w) > .40*R else .048 for w in (p, q)]
            m.quad([(lo[0], *p), (lo[1], *q), (top, *q), (top, *p)], [uv("gold", .1 + .2*k, 1), uv("gold", .3 + .2*k, 1), uv("gold", .3 + .2*k, .1), uv("gold", .1 + .2*k, .1)], True, d)
        c0, c1 = pol(.185, i*s), pol(.185, (i + 1)*s)        # the bulging eye
        for t in (((top, *a), (top, *b), (.081, *c0)), ((.081, *c0), (top, *b), (.081, *c1)), ((top, *b), (top, *a2), (.081, *c1)), ((.081, *c0), (.081, *c1), (.086, 0, 0))): m.tri(t, [fuv(*p[1:]) for p in t], False, (1, 0, 0))
    for y in (-.107, .107):        # arm straps
        h, l = .027, .138
        prism(m, [(y - h, -l), (y + h, -l), (y + h, l), (y - h, l)], lambda a, b, c: (c, a, b), -.018, -.008, lambda a, b, c: uv("strap", .5 - b/(2*l), .5 - (a - y)/(2*h)), lambda i, t: uv("strap", .3 + .2*(i % 2), .9), caps=(True, False))
    return m
VIEWS = ((0, 0, 0), (90, 0, 0), (180, 0, 0), (32, 14, 0), (25, 55, 0), (32, 20, 1))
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
build_all("warrior_shield-g2", "warrior_shield_g2", (396, 80), model)
