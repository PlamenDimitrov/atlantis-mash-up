"""The Mage's coral shield: a slender drop, gold frame with scrolls, an aqua gem, a domed window with one coral (../../coral.py).
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z, origin as game/characters/mage/gear/mage_shield.fbx. The coral is painted, not modelled."""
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
BR, BD, BL, BS, LN = "#b98a4a", "#7a5024", "#e3bd78", "#fff0c0", "#38210f"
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
# a drop: round below, drawn out to a point above
_right = [(0, .255), (.040, .208), (.090, .148), (.140, .082), (.178, .012), (.198, -.064), (.190, -.140), (.150, -.208), (.084, -.253), (0, -.270)]
OUT = _right + [(-y, z) for y, z in _right[-2:0:-1]]; CZ = -.050; N = len(OUT)
ISL = dict(front=(8, 8, 320, 424), edge=(344, 8, 160, 40), gold=(344, 64, 96, 96), strap=(344, 176, 96, 32), gem=(344, 224, 96, 96), back=(8, 448, 44, 56))
ISL["back"] = (344, 336, 128, 168)
GLASS = .77
# scrolls: (y, z, half width) from the frame outwards, curling
SCROLLS = [[(.160, -.010, .013), (.200, -.014, .011), (.220, .010, .009), (.214, .036, .007), (.196, .040, .005), (.188, .024, .003)],
           [(.100, -.232, .012), (.138, -.246, .010), (.170, -.230, .008), (.175, -.206, .006), (.160, -.196, .004), (.149, -.208, .002)]]
def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BR)); GL = Image.new("L", (512, 512)); w, h = FW, FH
    G, GD, GLi = "#d9a54c", "#8f6227", "#ffe39a"
    c = Canvas(w, h, G); line = lambda s, wd, col, blur=0: c.line(ringpx(s) + ringpx(s)[:1], wd, col, blur)
    c.fill(ringpx(1.03), LN); c.fill(ringpx(.985), G); line(.958, 4.5, GLi, .4); line(.922, 3, GD, .3)
    c.fill(ringpx(.915), LN); c.fill(ringpx(.903), "#1f7f79"); line(.882, 5, "#49b8ab", 1.5); line(.855, 4, "#12504f", 1)
    # thin gold scrolls in the teal enamel, as on her dress
    def curl(y, z, r, a0, turn):
        x, yy = px(y, z); P = [(x + r*(1 - i/17*.75)*math.cos(a0 + turn*i*.36), yy + r*(1 - i/17*.75)*math.sin(a0 + turn*i*.36)) for i in range(18)]; c.line(P, 2.1, GLi)
    for y, z in (ring2(.877)[i] for i in (2, 4, 6, 8)):
        for s in (1, -1): curl(s*y, z, 8.5, 1.4*s, s)
    c.fill(ringpx(.846), LN); c.fill(ringpx(.836), G); line(.815, 3.4, GLi, .3); line(.787, 3, GD, .3)
    for i in range(0, N): a, b = px(*ring2(.950)[i]); c.rivet(a, b, 2.7)
    xs, ys = [p[0] for p in ringpx(GLASS)], [p[1] for p in ringpx(GLASS)]; top, bot = min(ys), max(ys)
    sys.path.insert(0, os.path.join(HERE, "..", "..")); from coral import coral as red_coral
    q = Canvas(w, h, "#0c4a8c"); q.ell(w*.5, bot, w*.6, h*.22, "#08305f", 30, .9); q.ell(w*.5, top + (bot - top)*.42, w*.36, h*.27, "#1c86cc", 30, .95); q.ell(w*.5, top + (bot - top)*.22, w*.2, h*.13, "#4fc0ea", 22, .7)
    red_coral(lambda x, y, r, col: q.dot(x, y, r, col), w*.5, bot + 6, (bot - top)*.80, w*.31, 1)
    q.line(ringpx(GLASS) + ringpx(GLASS)[:1], 14, "#062043", 5, .75)
    c.clip(q, ringpx(GLASS)); line(GLASS, 3.2, LN)
    c.put(A, GL, ISL["front"]); paint_common(A, GL)
    w, h = ISL["gold"][2:]; c = Canvas(w, h, G); metalstrip(c, w, h, G, GD, GLi); c.put(A, GL, ISL["gold"])
    w, h = ISL["edge"][2:]; c = Canvas(w, h, G); metalstrip(c, w, h, G, GD, GLi); c.put(A, GL, ISL["edge"])
    w, h = ISL["gem"][2:]; c = Canvas(w, h, "#6cc6e2"); crystal(c, w, h); c.put(A, GL, ISL["gem"])
    save(A, GL, "mage_shield-water")

def gem(m, z, ry, rz, xf, xm):
    K = [(xm, 0, z + rz), (xm, ry, z), (xm, 0, z - rz*.75), (xm, -ry, z)]; U = [uv("gem", .5, 0), uv("gem", 1, .5), uv("gem", .5, 1), uv("gem", 0, .5)]
    for i in range(4):
        j = (i + 1) % 4; mid = np.array(K[i]) + K[j]
        for x, d in ((xf, 1), (xm - (xf - xm)*.6, -1)): m.tri([K[i], K[j], (x, 0, z)], [U[i], U[j], uv("gem", .5, .5)], True, (d*.6, mid[1], mid[2] - 2*z))
def scroll(m, pts, s):
    L, R = [], []
    for i, (y, z, hw) in enumerate(pts):
        a = np.array(pts[max(i-1, 0)][:2]); b = np.array(pts[min(i+1, len(pts)-1)][:2]); t = (b - a)/np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
        L.append((s*(y + n[0]*hw), z + n[1]*hw)); R.append((s*(y - n[0]*hw), z - n[1]*hw))
    g = lambda u, v: uv("gold", u, v)
    L, R, pts = L[:4] + L[5:], R[:4] + R[5:], pts[:4] + pts[5:]
    for i in range(len(pts) - 1):
        u0, u1 = i/len(pts), (i + 1)/len(pts)
        m.quad([(.016, *L[i]), (.016, *L[i+1]), (.016, *R[i+1]), (.016, *R[i])], [g(u0, .15), g(u1, .15), g(u1, .75), g(u0, .75)], True, (1, 0, 0))
        m.quad([(-.002, *L[i]), (-.002, *L[i+1]), (-.002, *R[i+1]), (-.002, *R[i])], [g(u0, .5), g(u1, .5), g(u1, .95), g(u0, .95)], True, (-1, 0, 0))
def model(lod):
    m = Mesh()
    if lod:
        o = [OUT[i] for i in (0, 3, 6, 9, 12, 15)]; body(m, o, [(1.03, -.002, True), (.76, .026, False)], .046, None); gem(m, .256, .032, .041, .034, .008); return m
    body(m, OUT, [(1.0, .006, True), (.93, .026, True), (.85, .018, True), (GLASS, .022, False), (.46, .045, False)], .053, -.008)
    straps(m, -.008, -.012, .09, ((.02, .022), (-.13, .022)))
    for p in SCROLLS:
        for s in (1, -1): scroll(m, p, s)
    gem(m, .252, .036, .045, .050, .016)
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
build_all("mage_shield-water", "mage_shield", (350, 40), model)
