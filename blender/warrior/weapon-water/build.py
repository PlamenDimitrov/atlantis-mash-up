"""blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi
HERE = os.path.dirname(os.path.abspath(__file__))
PIC = os.path.normpath(os.path.join(HERE, "../../../game/inspiring images/warrior/Gemini_Generated_Image_a25a167624f8bba0.jpeg"))
# Outline points are pixels of the side view, cut out and scaled 3x (x to the tip, y down, blade axis y = 313).
def T(x): return -22 + (x - 10) / 12.42          # cm along the blade from the hand
def A(y): return (313 - y) / 12.42               # cm across the flat
ISL = dict(blade=(8, 8, 496, 128), guard=(8, 156, 170, 348), grip=(200, 156, 96, 160), bronze=(312, 156, 96, 160), crystal=(200, 340, 256, 120))
SRC = dict(blade=(590, 150, 1860, 475), guard=(465, 10, 755, 615))
STATIONS = [(600,235,390),(690,232,395),(750,200,420),(838,170,458),(880,192,432),(935,201,425),(1190,196,428),(1345,186,440),(1610,186,438)]
TIP = (1848, 313)
GUARD = [(480,250),(540,250),(548,185),(542,128),(522,110),(488,104),(515,72),(545,82),(624,19),(706,66),(692,112),(656,96),(628,104),(611,135),(606,185),(612,250),(650,265),
         (650,362),(612,378),(606,440),(612,495),(630,522),(658,531),(691,514),(709,564),(625,604),(545,546),(515,555),(488,520),(522,515),(542,495),(548,440),(540,375),(480,375)]
CURL = [(590,255),(590,175),(640,162),(680,154),(738,180),(748,218),(734,251),(704,256),(698,236),(716,222),(700,206),(668,205),(642,228),(640,258)]
GEM_OUT = [(478,313),(545,254),(640,252),(712,314),(640,373),(545,372)]
GEM_IN = [(508,313),(553,272),(622,269),(668,314),(622,355),(553,354)]

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    pic = Image.open(PIC).convert("RGB"); k = pic.width / 1344
    side = pic.crop((int(50*k), int(325*k), int(670*k), int(535*k))).resize((1860, 630), Image.BICUBIC)
    c = np.array(side, float); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    fg = ~((g > 150) & (g - r > 60) & (g - b > 60))
    fg = Image.fromarray(np.uint8(fg*255)).filter(ImageFilter.MinFilter(15))       # drops the black outline and the green edge
    fg = np.array(fg) > 127
    canvas = np.zeros((512, 512, 3)); glow = np.zeros((512, 512))
    def put(key, col, gl):
        x, y, w, h = ISL[key]
        canvas[y-8:y+h+8, x-8:x+w+8] = np.pad(col, ((8, 8), (8, 8), (0, 0)), "edge")
        glow[y-8:y+h+8, x-8:x+w+8] = np.pad(gl, 8, "edge")
    for key in SRC:
        x, y, w, h = ISL[key]; box = SRC[key]
        cut = lambda a: np.array(Image.fromarray(np.float32(a)).resize((w, h), Image.BOX, box=box), float)
        m = cut(fg); col = np.stack([cut(c[..., i]*fg) for i in range(3)], -1) / np.maximum(m, 1e-3)[..., None]
        ok = m > .6
        while not ok.all():                                                         # spread the colours outwards
            s = np.zeros_like(col); n = np.zeros(ok.shape)
            for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
                o = np.roll(ok, d, ax); edge = [slice(None)]*2; edge[ax] = 0 if d > 0 else -1; o[tuple(edge)] = False
                s += np.roll(col, d, ax)*o[..., None]; n += o
            new = ~ok & (n > 0); col[new] = s[new] / n[new][:, None]; ok |= new
        im = Image.fromarray(np.uint8(np.clip(col, 0, 255))).filter(ImageFilter.UnsharpMask(1.2, 70, 2)); col = np.array(im, float)
        if key == "blade":
            gl = np.full((h, w), 55.0) + 25*(col[..., 2] > 230)
        else:
            gl = 55.0*((col[..., 2] - col[..., 0] > 70) & (col[..., 2] > 150))
            gm = Image.new("L", (w, h)); ImageDraw.Draw(gm).polygon([((px-box[0])*w/(box[2]-box[0]), (py-box[1])*h/(box[3]-box[1])) for px, py in GEM_IN], 255)
            gl = np.maximum(gl, np.array(gm, float))
        put(key, col, gl)
    rgb = lambda s: np.array(list(bytes.fromhex(s)), float)
    def blend(a, b, t): return a + (b - a)*np.clip(t, 0, 1)[..., None]
    def uvgrid(key):
        x, y, w, h = ISL[key]; v, u = np.mgrid[0:h, 0:w]; return u/(w-1), v/(h-1)
    u, v = uvgrid("grip")                                                           # leather wraps
    p = (v*6 + u*2) % 1
    col = blend(rgb("5c3424"), rgb("86533a"), (p - .15)*1.4)
    col[p < .14] = rgb("2f1a14"); col[(p > .84)] = rgb("9a6446")
    col *= (.9 + .18*np.cos(2*pi*(u - .15)))[..., None]
    put("grip", col, u*0)
    u, v = uvgrid("bronze")                                                         # aged brass
    col = blend(rgb("6b5030"), rgb("b08c52"), .5 + .6*np.cos(2*pi*(u - .3)))
    col = blend(col, rgb("e8cd8c"), np.exp(-((u - .3)/.07)**2))
    col = blend(col, rgb("5f8a80"), .55*np.clip(np.sin(9*u + 5*v*3)*np.sin(13*v*3 - 4*u) - .35, 0, 1)*2)
    for a in (0, 1): col[abs(v - a) < .045] = rgb("4a361f")
    for a in (.07, .93): col[abs(v - a) < .025] = rgb("d9bb78")
    put("bronze", col, u*0)
    u, v = uvgrid("crystal")                                                        # one column per facet
    n = np.minimum((u*8).astype(int), 7); f = (u*8) % 1
    pal = np.array([rgb(h) for h in ("bfeefa", "6cc6e2", "94dcee", "4aa9cc", "d6f7fd", "73cbe4", "a4e4f4", "57b6d6")])
    col = pal[n].copy()
    col = blend(col, rgb("2f86b4"), .55*(f + v*.8 > 1.15))
    col = blend(col, rgb("f2feff"), .75*((f*.9 + v < .5)))
    col = blend(col, rgb("e8fdff"), np.exp(-(f/.06)**2))
    put("crystal", col, u*0 + 90)
    Image.fromarray(np.uint8(np.clip(canvas, 0, 255))).save(os.path.join(HERE, "warrior_weapon-water.png"))
    Image.fromarray(np.uint8(glow)).save(os.path.join(HERE, "warrior_weapon-water_glow.png"))

if "--paint" in sys.argv:
    paint(); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.geometry import tessellate_polygon

def uv(key, u, v):
    x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, px, py):
    x0, y0, x1, y1 = SRC[key]; return uv(key, (px - x0)/(x1 - x0), (py - y0)/(y1 - y0))

# Parts are lists of faces; a face is (points, uvs, flat). Points are (across a, thickness b, along t) in cm.
def blade(lod):
    st = [STATIONS[i] for i in ((0, 3, 4, 7, 8) if lod else range(len(STATIONS)))]
    F = []; rings = []
    for x, yt, yb in st:
        th = 2.3 if x < 1500 else 1.8; bev = 36
        ym = (yt + yb)/2
        if lod: r = [(yt, 0), (ym, th), (yb, 0), (ym, -th)]
        else: r = [(yt, 0), (yt + bev, th*.7), (ym, th), (yb - bev, th*.7), (yb, 0), (yb - bev, -th*.7), (ym, -th), (yt + bev, -th*.7)]
        rings.append([((A(y), b, T(x)), proj("blade", x, y)) for y, b in r])
    n = len(rings[0]); face = lambda *q: F.append(([p for p, _ in q], [u for _, u in q], True))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n; face(r0[i], r0[j], r1[j]); face(r0[i], r1[j], r1[i])
    tip = ((A(TIP[1]), 0, T(TIP[0])), proj("blade", *TIP))
    for i in range(n): face(rings[-1][i], rings[-1][(i+1) % n], tip)
    for i in range(1, n - 1): face(rings[0][0], rings[0][i+1], rings[0][i])
    return F

def arm_th(p):                                   # the guard arms thin out towards their ends
    return 1.7 - .8*min(max((abs(p[1] - 313) - 63)/225, 0), 1)

def slab(pts, th, key="guard"):
    """A flat outline cut from the picture, extruded, the walls in brass or crystal."""
    F = []; tris = tessellate_polygon([[V((x, y, 0)) for x, y in pts]])
    for s in (1, -1):
        for t in tris:
            F.append(([(A(pts[i][1]), s*(th(pts[i]) if callable(th) else th), T(pts[i][0])) for i in t], [proj(key, *pts[i]) for i in t], True))
    return F

def walls(pts, th, wall):
    F = []; along = 0
    h = th if callable(th) else lambda _: th
    for i, p in enumerate(pts):
        q = pts[(i+1) % len(pts)]
        P = [(A(p[1]), h(p), T(p[0])), (A(q[1]), h(q), T(q[0])), (A(q[1]), -h(q), T(q[0])), (A(p[1]), -h(p), T(p[0]))]
        if wall == "bronze": U = [uv("bronze", .12, .2), uv("bronze", .12, .8), uv("bronze", .62, .8), uv("bronze", .62, .2)]
        else:                                    # a strip of the blade's water painting
            to = along + math.dist(p, q); y = 250 + 2*th*12.42
            U = [proj("blade", 900 + along, 250), proj("blade", 900 + to, 250), proj("blade", 900 + to, y), proj("blade", 900 + along, y)]; along = to
        F += [([P[0], P[1], P[2]], [U[0], U[1], U[2]], True), ([P[0], P[2], P[3]], [U[0], U[2], U[3]], True)]
    return F

def extrude(pts, th, wall): return slab(pts, th) + walls(pts, th, wall)

def gem():
    F = []
    for s in (1, -1):
        o = [((A(y), s*3.4, T(x)), proj("guard", x, y)) for x, y in GEM_OUT]
        m = [((A(y), s*4.6, T(x)), proj("guard", x, y)) for x, y in [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in zip(GEM_OUT, GEM_IN)]]
        i_ = [((A(y), s*4.5, T(x)), proj("guard", x, y)) for x, y in GEM_IN]
        apex = ((A(313), s*5.9, T(590)), proj("guard", 590, 313))
        face = lambda *q: F.append(([p for p, _ in q], [u for _, u in q], True))
        for k in range(6):
            j = (k+1) % 6
            for r0, r1 in ((o, m), (m, i_)): face(r0[k], r0[j], r1[j]); face(r0[k], r1[j], r1[k])
            face(i_[k], i_[j], apex)
        for k in range(1, 5): face(o[0], o[k], o[k+1])       # closes the half for the normals
    return F

def lathe(rows, n, key, flat=True, v=None, column=False):
    """rows: (t, radius). A radius of 0 makes a point."""
    F = []; R = []
    for j, (t, r) in enumerate(rows):
        vv = v[j] if v else j/(len(rows) - 1)
        R.append([((r*cos(2*pi*i/n), r*sin(2*pi*i/n), t), vv) for i in range(n + 1)])
    def U(i, vv, seg):
        if column: return uv(key, (seg + (.08 if i == seg else .92))/8, vv)
        return uv(key, i/n, vv)
    for j in range(len(R) - 1):
        for i in range(n):
            q = [(R[j][i][0], U(i, R[j][i][1], i)), (R[j][i+1][0], U(i+1, R[j][i+1][1], i)), (R[j+1][i+1][0], U(i+1, R[j+1][i+1][1], i)), (R[j+1][i][0], U(i, R[j+1][i][1], i))]
            if rows[j][1] == 0: tris = [(q[0], q[2], q[3])]
            elif rows[j+1][1] == 0: tris = [(q[0], q[1], q[2])]
            else: tris = [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            for tri in tris: F.append(([p for p, _ in tri], [u for _, u in tri], flat))
    return F

def sword(lod):
    if lod:
        low = [(480,260),(525,110),(515,72),(624,19),(706,66),(612,135),(650,265),(650,362),(612,495),(709,564),(625,604),(515,555),(525,515),(480,365)]
        return [blade(2), extrude(low, lambda p: 3.0 if abs(p[1] - 313) <= 63 else arm_th(p), "bronze"),
                lathe([(-11, 2.7), (15.5, 2.7)], 4, "grip", False),
                lathe([(-24, 0), (-16, 5.8), (-11, 2.7)], 4, "crystal", column=True, v=[.05, .7, 1])]
    curl2 = [(x, 626 - y) for x, y in CURL]
    a, b, c, d = (GUARD.index(q) for q in ((540,250), (612,250), (612,378), (540,375)))
    middle = GUARD[:a+1] + GUARD[b:c+1] + GUARD[d:]
    return [blade(0), extrude(middle, 3.3, "bronze"), extrude(GUARD[a:b+1], arm_th, "bronze"), extrude(GUARD[c:d+1], arm_th, "bronze"),
            extrude(CURL, 1.4, "crystal"), extrude(curl2, 1.4, "crystal"), gem(),
            lathe([(-9.5, 2.7), (13, 2.7)], 8, "grip", False),
            lathe([(12.4, 2.6), (13, 3.5), (15.6, 3.5), (17.5, 2.9)], 8, "bronze"),
            lathe([(-12, 2.8), (-11.4, 3.5), (-9.4, 3.5), (-8.8, 2.6)], 8, "bronze"),
            lathe([(-12, 3.0), (-15.6, 6.0), (-17, 5.6), (-17.2, 4.6)], 8, "bronze"),
            lathe([(-16.8, 4.9), (-19.8, 4.2), (-24.5, 0)], 8, "crystal", column=True, v=[0, .5, 1])]

D = V((-.32507751, -.93322258, .15303667)).normalized()
E1 = V((-.74987772, .15577142, -.64297641)); E1 = (E1 - D*E1.dot(D)).normalized()
E2 = D.cross(E1).normalized()
REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/warrior/gear/warrior_male_weapon_g1.fbx"))
LIMIT = {0: 900, 2: 120}

def make(parts, name, arm, mat, G):
    bm = bmesh.new(); lay = bm.loops.layers.uv.new("UVMap")
    for part in parts:
        verts = {}; faces = []
        for pts, uvs, flat in part:
            vs = []
            for p in pts:
                key = tuple(round(c, 3) for c in p)
                if key not in verts: verts[key] = bm.verts.new(G + E1*p[0] + E2*p[1] + D*p[2])
                vs.append(verts[key])
            if len(set(vs)) < 3 or bm.faces.get(vs): continue
            f = bm.faces.new(vs); f.smooth = not flat; faces.append(f)
            for l, q in zip(f.loops, uvs): l[lay].uv = q
        bmesh.ops.recalc_face_normals(bm, faces=faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.vertex_groups.new(name="hand_r").add(range(len(me.vertices)), 1.0, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    assert "hand_r" in arm.data.bones
    G = arm.data.bones["hand_r"].head_local.copy() + E1*4.7 + V((.57620137, -.32377596, -.75044061))*4.7
    print("HAND", tuple(arm.data.bones["hand_r"].head_local), "GRIP", tuple(G))
    mat = bpy.data.materials.new("M_warrior_weapon_water"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-water.png")); e.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-water_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for lod in (0, 2):
        ob = make(sword(lod), "warrior_male_weapon_g1_hq" + ("_lod2" if lod else ""), arm, mat, G); obs.append(ob)
        me = ob.data; me.calc_loop_triangles(); n = len(me.loop_triangles); W = [[g.weight for g in v.groups] for v in me.vertices]
        L = [(v.co - G).dot(D) for v in me.vertices]
        print("CHECK", ob.name, n, "/", LIMIT[lod], "ok" if n <= LIMIT[lod] else "TOO MANY", "| weights", "ok" if all(w == [1.0] for w in W) else "BAD",
              "| length %.1f (t %.1f .. %.1f)" % (max(L) - min(L), min(L), max(L)))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-water.blend"), compress=True); print("SAVED")
    sheet(obs, G)

def sheet(obs, G):
    s = bpy.context.scene; obs[1].hide_viewport = False
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    H = 1100; out = []; p = os.path.join(HERE, "sheet.png")
    def shot(wd, show, turn):
        for i, o in enumerate(obs): o.hide_render = i != show
        r = Quaternion(D, math.radians(turn)) @ E1
        R = Matrix((r, D, r.cross(D))).transposed()
        cam.matrix_world = Matrix.Translation(G + D*50.7 + R.col[2]*1000) @ R.to_4x4(); cam.data.ortho_scale = 162
        k = (R @ V((-.45, .75, .6))).normalized(); sun.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = wd, H; s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:]).reshape(H, wd, 4); bpy.data.images.remove(im)
        al = a[..., 3:]; out.append(np.concatenate([a[..., :3]*al + np.array([35, 44, 63])/255*(1 - al), np.ones_like(al)], 2))
    shot(360, 0, 0); shot(160, 0, 90); shot(360, 0, 180); shot(300, 0, -40); shot(360, 1, 0)
    S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], H); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")
main()
