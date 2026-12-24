"""Shogun Folding Umbrella, grade 5 shield of the Mage (Hinokawa). Painting, export, origin, front and straps from ../shield-g4/build.py.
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
RE, RD, RDD, RL = "#cc2a2e", "#96161f", "#5e0f19", "#e8504c"; GO, GD, GDD, GL_, GW = "#d8a03c", "#a26f24", "#6b4517", "#f3cd6c", "#fff0b8"; RB, RBD, RBL = "#3b302f", "#231c1c", "#66564f"        # colours of ../g5, dark ribs
ISL = dict(front=(8, 8, 300, 300), back=(8, 324, 180, 180), knob=(324, 8, 150, 150), strap=(324, 174, 110, 36), edge=(324, 226, 110, 28), rib=(204, 324, 150, 40))
CZ, R, RT, N = -.025, .262, .2705, 16        # middle, rim, end of the ribs, sides
X0, X1 = .012, .054                          # cone: front of the rim, height under the knob (at radius .04)
cone = lambda r: X0 + (X1 - X0)*(R - r)/(R - .04)
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(RD)); GL = Image.new("L", (512, 512))
    w = ISL["front"][2]; c = Canvas(w, w, GO); m = w/2; K = m/R; P = lambda r, a: (m + r*K*math.sin(a), m - r*K*math.cos(a)); st = 2*math.pi/N        # K: pixels in a metre
    circ = lambda x, y, r: [(x + r*math.cos(t*math.pi/24), y + r*math.sin(t*math.pi/24)) for t in range(49)]
    c.rect(-8, -8, w + 8, w + 8, GD); RI = [P(.247, k*st) for k in range(N)]
    for k in range(N):
        a = k*st; T = [P(0, 0), P(.262, a), P(.262, a + st)]; c.fill(T, (RE, "#c0262b")[k % 2]); c.fill([P(0, 0), P(.262, a), P(.262, a + st*.33)], RL, 2.5, .5); c.fill([P(0, 0), P(.262, a + st*.68), P(.262, a + st)], RD, 2.5, .65); c.line([P(.09, a + st/2), P(.247, a + st/2)], .9, RD, .3, .7)
    for r, col, al in ((.120, "#e2562c", .55), (.092, "#f08a34", .6), (.072, "#ffc95a", .7)): c.ell(m, m, r*K, r*K, col, 9, al)
    def swirl(cx, cy, rot, s):        # a stream of parallel lines that swings round once
        q = math.cos(rot), math.sin(rot); F = lambda x, y: (cx + s*(x*q[0] - y*q[1]), cy + s*(x*q[1] + y*q[0]))
        for i in range(4):
            o = i*5.4; Q = []
            for t in np.linspace(0, 1, 60): x = -96 + 192*t; Q.append(F(x, 12*math.sin(t*2*math.pi*1.7 + .35) + (o - 8)*(1 - .25*math.sin(t*math.pi))))
            c.line(Q, 1.7, GO); c.line([(x - .3, y - .35) for x, y in Q], .5, GL_, .1, .9)
    swirl(m - 58, m - 80, -.63, 1); swirl(m + 58, m + 80, -.63, 1)
    def bloom(x, y, r, rot=0):
        for i in range(5):
            a = 2*math.pi*i/5 + rot; ux, uy = math.sin(a), -math.cos(a); c.fill([(x + r*(.58*ux + .42*math.cos(t)*ux - .33*math.sin(t)*uy), y + r*(.58*uy + .42*math.cos(t)*uy + .33*math.sin(t)*ux)) for t in np.linspace(0, 2*math.pi, 18)], GL_); c.line([(x + r*.2*ux, y + r*.2*uy), (x + r*.6*ux, y + r*.6*uy)], .8, GD, .1, .9)
        c.ell(x, y, r*.16, r*.16, GD)
    for r, k, z in ((.205, 12.45, 11), (.200, 11.4, 9), (.150, 11.5, 6.5), (.196, 9.5, 8), (.196, 3.5, 11), (.205, 4.5, 9), (.150, 2.5, 6.5), (.205, 1.6, 8)): bloom(*P(r, k*st), z, k)
    for k in range(N): c.line([P(.03, k*st), P(.262, k*st)], 3.6, RB)
    O = [P(.255, k*st) for k in range(N + 1)]; c.line(O, .019*K, GDD); c.line(O, .015*K, GO); c.line([(m + (x - m)*1.006, m + (y - m)*1.006) for x, y in O], 2.6, GW, .5, .9); c.line([P(.2495, k*st) for k in range(N + 1)], 1.6, GD, .3, .9)
    c.gl.paste(0, (0, 0) + c.gl.size)        # weak soft ring round the knob
    from PIL import ImageDraw, ImageFilter
    g = Image.new("L", c.gl.size); d = ImageDraw.Draw(g)
    for r, v in ((.112, 22), (.092, 60), (.074, 105)): d.ellipse([(m + PAD - r*K)*S]*2 + [(m + PAD + r*K)*S]*2, fill=v)
    c.gl = g.filter(ImageFilter.GaussianBlur(7*S)); c.put(A, GL, ISL["front"])
    # back: red paper, dark ribs, gold rim and ring
    w = ISL["back"][2]; c = Canvas(w, w, GD); m = w/2; K = m/R; P = lambda r, a: (m + r*K*math.sin(a), m - r*K*math.cos(a))
    for k in range(N): a = k*st; c.fill([P(0, 0), P(.262, a), P(.262, a + st)], ("#a81f27", "#9c1b23")[k % 2]); c.fill([P(0, 0), P(.262, a), P(.262, a + st*.25)], RDD, 2, .6); c.fill([P(0, 0), P(.262, a + st*.75), P(.262, a + st)], RDD, 2, .6)
    O = [P(.254, k*st) for k in range(N + 1)]; c.line(O, .021*K, GDD); c.line(O, .016*K, GO); c.line([(x, y - .6) for x, y in O], 1.6, GL_, .3, .9); c.line(circ(m, m, .086*K), 3.4, GDD); c.line(circ(m, m, .086*K), 2.2, GO)
    for k in range(N): c.line([P(.0, k*st), P(.262, k*st)], 4.4, RBD); c.line([P(.0, k*st), P(.262, k*st)], 2.6, RB); c.line([(x - .6, y - .5) for x, y in (P(.03, k*st), P(.262, k*st))], .8, RBL, .1, .9)
    c.ell(m, m, .026*K, .026*K, RBD); c.ell(m, m, .021*K, .021*K, RB); c.ell(m - 1.5, m - 2, .009*K, .009*K, RBL, 1, .9); c.put(A, GL, ISL["back"])
    # knob: gold with rings, all of it glows
    w = ISL["knob"][2]; c = Canvas(w, w, GD); m = w/2; c.ell(m, m, m, m, GD)
    for f, col in ((.97, GO), (.90, GL_), (.80, GD), (.77, "#ffc94f"), (.66, GW), (.52, GD), (.49, "#ffd35c"), (.36, GW), (.22, "#fffbe0")): c.ell(m, m, f*m, f*m, col, 1.0)
    for k in range(N): a = (k + .5)*st; c.line([(m + .82*m*math.sin(a), m - .82*m*math.cos(a)), (m + .95*m*math.sin(a), m - .95*m*math.cos(a))], 1.6, GD, .3, .9)
    c.gl.paste(150, (0, 0) + c.gl.size); c.gl.paste(255, [(int((m*.2 + PAD)*S))]*2 + [int((m*1.8 + PAD)*S)]*2); c.put(A, GL, ISL["knob"])
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#4a3027"); c.rect(-8, h*.14, w + 8, h*.5, "#75503f", 3)
    for y in (h*.14, h*.86):
        for x in range(4, w, 9): c.line([(x, y), (x + 4, y)], 1.2, "#b89468")
    for x in (9, w - 9): c.rect(x - 5, -8, x + 5, h + 8, GDD); c.rect(x - 3.8, -8, x + 3.8, h + 8, GO); c.rect(x - 2, -8, x, h + 8, GL_, .3)
    Q = [(w*.56, h*.16), (w*.72, h*.16), (w*.72, h*.84), (w*.56, h*.84), (w*.56, h*.16)]; c.line(Q, 4, GDD); c.line(Q, 2.8, GO); c.line([(w*.58, h/2), (w*.74, h/2)], 2, GL_); c.put(A, GL, ISL["strap"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, GO); metalstrip(c, w, h, GO, GD, GW); c.put(A, GL, ISL["edge"])
    w, h = ISL["rib"][2:]; c = Canvas(w, h, RB); c.rect(-8, -8, w + 8, h*.33, RBL); c.rect(-8, h*.66, w + 8, h + 8, RBD); c.rect(-8, -8, w + 8, 2, RBD, .5); c.put(A, GL, ISL["rib"])
    save(A, GL, "mage_shield-g5")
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

def model(lod):
    m = Mesh(); far = bool(lod); XB = -.008; n = N; an = [2*math.pi*k/n for k in range(n)]; p = lambda x, r, a: (x, r*math.sin(a), CZ + r*math.cos(a))
    fu = lambda r, a: uv("front", .5 + .5*r/R*math.sin(a), .5 - .5*r/R*math.cos(a)); bu = lambda r, a: uv("back", .5 - .5*r/R*math.sin(a), .5 - .5*r/R*math.cos(a)); ku = lambda r, a: uv("knob", .5 + .5*r*math.sin(a), .5 - .5*r*math.cos(a)); r0 = .055 if far else .04
    for k in range(n):
        a, b = an[k], an[(k + 1) % n]; mid = (0, math.sin(a) + math.sin(b), math.cos(a) + math.cos(b))
        m.quad([p(XB, R, a), p(XB, R, b), p(X0, R, b), p(X0, R, a)], [uv("edge", 0, .9), uv("edge", 1, .9), uv("edge", 1, .1), uv("edge", 0, .1)], True, mid)
        if not far: m.quad([p(X0, R, a), p(X0, R, b), p(cone(r0), r0, b), p(cone(r0), r0, a)], [fu(R, a), fu(R, b), fu(r0, b), fu(r0, a)], True, (1, 0, 0))
        else: m.tri([p(X0, R, a), p(X0, R, b), p(.058, 0, 0)], [fu(R, a), fu(R, b), fu(0, 0)], True, (1, 0, 0))
        if 0 < k < n - 1: m.tri([p(XB, R, an[0]), p(XB, R, a), p(XB, R, b)], [bu(R, an[0]), bu(R, a), bu(R, b)], True, (-1, 0, 0))
    if far:        # knob as a low cap of its own
        for k in range(6): a, b = 2*math.pi*k/6, 2*math.pi*(k + 1)/6; m.tri([p(.046, .056, a), p(.046, .056, b), p(.0805, 0, 0)], [ku(.95, a), ku(.95, b), ku(0, 0)], True, (1, 0, 0))
        return m
    for k in range(n):        # ribs: closed ridges on the folds, the ends stand out over the rim
        a = an[k]; T = lambda x, r, w: (x, r*math.sin(a) + w*math.cos(a), CZ + r*math.cos(a) - w*math.sin(a)); E = [(r, [T(cone(r) - .004, r, -.0045), T(cone(r) + .006, r, 0), T(cone(r) - .004, r, .0045)]) for r in (.045, RT)]; U = lambda i, v: uv("rib", i, v)
        for i, (v0, v1) in enumerate(((.1, .33), (.4, .9), (.7, .95))):
            j = (i + 1) % 3; o = [T(1, 0, -1), T(1, 0, 1), T(-1, 0, 0)][i]; o = np.array(o) - T(0, 0, 0); m.quad([E[0][1][i], E[1][1][i], E[1][1][j], E[0][1][j]], [U(0, v0), U(1, v0), U(1, v1), U(0, v1)], True, o)
        m.tri(E[1][1], [U(1, .1), U(1, .33), U(1, .9)], True, np.array(T(0, 1, 0)) - T(0, 0, 0))
    q = 14; rows = [(.052, .048, 1.0), (.051, .060, .93), (.038, .064, .74), (.024, .066, .52), (.018, .074, .36), (0, .080, 0)]; an = [2*math.pi*(i + .5)/q for i in range(q)]
    for (r, x, t), (r2, x2, t2) in zip(rows, rows[1:]):
        for i in range(q): f, g = an[i], an[(i + 1) % q]; m.quad([p(x, r, f), p(x, r, g), p(x2, r2, g), p(x2, r2, f)], [ku(t, f), ku(t, g), ku(t2, g), ku(t2, f)], x < .05, (1, 0, 0) if x > .05 else (.001, math.sin(f) + math.sin(g), math.cos(f) + math.cos(g)))
    straps(m, -.008, -.012, .09, ((.02, .022), (-.13, .022)))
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
build_all("mage_shield-g5", "mage_shield_g5", (700, 80), model)
