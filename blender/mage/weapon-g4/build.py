"""Frost Aurora Staff, grade 4 weapon of the Mage (Revnsfjord). Method, grip and export from ../weapon-g3/build.py.
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(shaft=(8, 8, 120, 496), ribbon=(144, 8, 130, 496), antler=(290, 8, 100, 330), bone=(406, 8, 98, 110), ice=(406, 134, 98, 110))
S0, S1 = -46.0, 44.0        # part of the shaft on its island, cm from the fist

def paint():
    from PIL import Image
    canvas = Image.new('RGB', (512, 512), '#a9b3bd'); mask = Image.new('L', (512, 512), 0)
    def rgb(h): return np.array(list(bytes.fromhex(h)), float)
    def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
    def g(t, s): return np.exp(-(t / s) ** 2)
    INK = rgb('38414c'); BRN = rgb('2b1c14')
    WO, WD, WL, WG = rgb('d2c2a4'), rgb('a18a68'), rgb('eee4cf'), rgb('6f5a40')        # birch
    LE, LD, LL = rgb('5f4333'), rgb('38261c'), rgb('8a6750')                           # leather
    SI, SD, SL, SW = rgb('929ca7'), rgb('5b6570'), rgb('c4ccd3'), rgb('eef3f6')        # silver
    IC, ID, IL, IW = rgb('62b5e0'), rgb('3a86be'), rgb('b4e7f9'), rgb('effcff')        # ice
    BO, BOD, BOL = rgb('dccfae'), rgb('a08d68'), rgb('f5edd8')
    for key, (x, y, w, h) in ISL.items():
        v, u = np.mgrid[0:h, 0:w] / np.array([h - 1, w - 1])[:, None, None]; glow = u * 0.0
        r_ = np.cos(2 * pi * (u - .35)) * .7 + .3 * np.cos(4 * pi * (u - .35)); lit, dark = np.clip(r_, 0, 1), np.clip(-r_, 0, 1)
        if key == 'shaft':
            s = S1 + (S0 - S1) * v; col = mix(mix(WO, WL, lit * .9), WD, dark * .85)
            for c0, a, f, k in ((.08, .035, .30, .010), (.24, .045, .22, .013), (.40, .03, .34, .009), (.55, .05, .20, .013), (.71, .035, .28, .010), (.88, .04, .24, .012)):        # long wavy grain
                d = (u - c0 - a * np.sin(s * f + c0 * 20) + .5) % 1 - .5; col = mix(col, WG, .62 * g(d, k) * (.55 + .45 * np.sin(s * .31 + c0 * 40))); col = mix(col, WL, .5 * g(d - .03, .014))
            for i, (cu, cs) in enumerate(((.2, 30), (.62, 25.5), (.35, 19.5), (.85, 21), (.45, -24), (.8, -30), (.15, -35))):        # knots and dark birch marks
                d = (u - cu + .5) % 1 - .5; col = mix(col, WG, .8 * np.exp(-(d / (.10 if i % 2 else .05)) ** 2 - ((s - cs) / (.35 if i % 2 else 1.1)) ** 2))
            grip = (s >= -18) & (s <= 14); wp = ((s + 18) / 3.6 + u) % 1; seam = np.minimum(wp, 1 - wp); gc = mix(mix(LE, LL, lit * .8), LD, dark); gc = mix(gc, BRN, .9 * g(seam, .06)); gc = mix(gc, LL * 1.12, .5 * g(wp - .17, .10)); col[grip] = gc[grip]
            for a, b, knot in ((-46, -39.5, 1), (-19.2, -17.8, 0), (13.8, 15.2, 0), (35.5, 44, 1)):
                q = (s >= a) & (s <= b); t = (s - a) / (b - a); m = mix(mix(SI, SW, lit * .75), SD, dark * .9)
                if knot:
                    k = np.minimum(np.abs((u * 4 + t) % 1 - .5), np.abs((u * 4 - t) % 1 - .5)); band = (t > .2) & (t < .8); n = mix(mix(SD, INK, dark * .4 + .15), SW, .95 * g(k, .13)); m = np.where(band[..., None], n, m)
                    m = mix(m, INK, .85 * (g(t - .2, .035) + g(t - .8, .035)))
                col[q] = m[q]; col = mix(col, INK, .85 * (g(s - a, .22) + g(s - b, .22)))
        elif key == 'ribbon':        # v 0 collar .. 1 tip; u round the band: edges at 0 and .5
            e = np.minimum(np.minimum(u, 1 - u), np.abs(u - .5)) * 4; f = np.where(u < .5, u * 2, (1 - u) * 2)
            col = mix(ID, IC, .35 + .65 * np.sin(np.clip(e, 0, 1) * pi / 2)); wav = 0
            for a, k, p, wd in ((.30, .10, 0, .085), (.55, .12, 1.3, .07), (.75, .08, 2.4, .05)):        # light waves along the band
                d = g(f - a - k * np.sin(v * 13 + p), wd) * (.65 + .35 * np.sin(v * 21 + p * 3)); wav = np.maximum(wav, d)
            col = mix(col, IL, .9 * wav); col = mix(col, IW, .8 * np.clip(wav - .62, 0, 1) * 2.2); col = mix(col, rgb('8fe6dc'), .28 * g(f - .45 - .2 * np.sin(v * 7), .16)); col = mix(col, IW, .75 * g(e, .10)); col = mix(col, IL, np.clip((v - .8) * 3.5, 0, .7))
            glow = 95 + 135 * wav + 30 * v
        elif key == 'antler':        # silver grey, v 0 root .. 1 tip
            col = mix(mix(mix(SI, SL, .35), SW, lit * .8), SD, dark * .8)
            for c0, k in ((.15, .02), (.4, .025), (.62, .018), (.85, .024)): d = (u - c0 - .04 * np.sin(v * 17 + c0 * 9) + .5) % 1 - .5; col = mix(col, SD, .6 * g(d, k)); col = mix(col, SW, .55 * g(d - .05, .025))
            col = mix(col, SW, np.clip((v - .72) * 2.6, 0, .75)); col = mix(col, INK, np.clip(.10 - v, 0, 1) * 6)
        elif key == 'bone':
            col = mix(mix(BO, BOL, lit), BOD, dark * .8 + np.clip(v - .55, 0, 1)); col = mix(col, rgb('5e4e39'), .8 * g(v, .05) + .55 * g(v - 1, .10))
        else:
            fac = (u * 4).astype(int) % 4; col = np.array([IL, IC, ID, IC])[fac]; col = mix(col, IW, .8 * g((u * 4 + .5) % 1 - .5, .07)); col = mix(col, IL, np.clip(v - .6, 0, 1)); glow = np.full_like(u, 70.0)
        im = np.uint8(np.clip(col, 0, 255)); canvas.paste(Image.fromarray(np.pad(im, ((8, 8), (8, 8), (0, 0)), mode='edge')), (x - 8, y - 8)); mask.paste(Image.fromarray(np.pad(np.uint8(np.clip(glow, 0, 255)), 8, mode='edge')), (x - 8, y - 8))
    canvas.save(os.path.join(HERE, 'mage_weapon-g4.png')); mask.convert('RGB').save(os.path.join(HERE, 'mage_weapon-g4_glow.png')); print("PAINTED WEAPON G4")

if '--paint' in sys.argv:
    paint()
    sys.exit()

import bpy
from mathutils import Vector as V, Matrix, Quaternion

def lerp(a, b, t): return a + (b - a) * t
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def uv(isl, u, v):
    x, y, w, h = ISL[isl]
    return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2])
        w = {k: x for k, x in w.items() if x > .004}
        k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0])
            ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]
            U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i]))
                    for t in ((a, b, c), (a, c, d)): m.tri([k[0] for k in t], [k[1] for k in t], flat)
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3
                q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s
                tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# Exact grip of Mage Grade 1 / Grade 2 staff
G, D = np.array([-41.98, -18.95, 97.7]), nrm((.3924, -.5409, .7439))
E2 = nrm(np.array([0, 1, 0]) - D * D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1*p[0] + E2*p[1] + D*p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}

BEAM = [(1.0, 0, 42.6), (5.0, .3, 49.0), (11.6, .6, 55.0), (16.0, .2, 63.0), (17.0, -.5, 71.5), (13.6, -1.0, 79.5), (8.4, -1.2, 85.6)]; BR = [1.45, 1.7, 1.55, 1.4, 1.2, .95, .6]        # one antler, left and right alike
TINE = [((10.0, .5, 53.6), (15.6, 2.0, 54.4), (19.6, 3.0, 58.6)), ((16.2, .1, 65.4), (19.4, -1.6, 69.6), (20.1, -2.4, 75.4))]
RIB = [(0, 0, 41.5, 1.5, 0), (-2.6, 2.4, 47, 2.7, -20), (-7.2, 3.6, 53, 3.5, -40), (-8.0, .4, 59.6, 4.0, -25), (-2.6, -3.4, 65, 4.2, 10), (4.4, -3.6, 69, 4.2, 30), (8.4, -.2, 74.4, 3.6, 35), (6.6, 3.2, 79.6, 2.3, 15), (1.6, 3.8, 83.6, 0, 0)]        # middle of the ribbon, half width, turn of its face
def cat(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)
def staff(lod):
    m = Mesh(); low = lod == 2
    def lathe(rows, n, key, lo, hi, flat=False, grp=None, kx=lambda f, s: 1):
        P = [[(r*sin(f)*kx(f, s), -r*cos(f), s) for f in np.linspace(-pi, pi, n + 1)] for s, r in rows]
        m.grid(P, [[uv(key, i/n, (hi - s)/(hi - lo)) for i in range(n + 1)] for s, r in rows], HAND, lambda p: (0, 0, p[2]), grp=grp, flat=flat)
    def near(C_, p): p = np.array(p); return min((a + (b - a)*min(max((p - a).dot(b - a)/(b - a).dot(b - a), 0), 1) for a, b in zip(C_, C_[1:])), key=lambda x: np.linalg.norm(x - p))
    def horn(C_, R, n, v0=0, tip=.8):
        C_ = [np.array(c, float) for c in C_]; up = np.array([0, -1., 0]); P, T = [], []
        for i, c in enumerate(C_):
            t = nrm(C_[min(i+1, len(C_)-1)] - C_[max(i-1, 0)]); a = nrm(up - t*up.dot(t)); b = np.cross(t, a); v = v0 + (1 - v0)*i/len(C_)
            P.append([tuple(c + (a*cos(f) + b*sin(f))*R[i]) for f in np.linspace(0, 2*pi, n + 1)]); T.append([uv('antler', k/n, v) for k in range(n + 1)])
        if tip: P.append([tuple(C_[-1] + nrm(C_[-1] - C_[-2])*tip)]*(n + 1)); T.append([uv('antler', k/n, 1) for k in range(n + 1)])
        m.grid(P, T, HAND, lambda p: near(C_, p))
    # shaft, grip, collars; bone end with an ice point
    if low: lathe([(-58.4, 0), (-49, 3.2), (-45, 2.0), (44, 2.4)], 4, 'shaft', S0, S1)
    else:
        lathe([(-46, 2.5), (-39.5, 2.5), (-39.4, 1.75), (-29, 1.95), (-19.2, 1.75), (-18, 2.25), (13.8, 2.25), (15.2, 1.75), (24, 2.05), (35.4, 1.75), (35.5, 2.7), (37.2, 2.45), (42.4, 2.5), (44, 3.3), (43.6, 0)], 8, 'shaft', S0, S1, grp="+shaft")
        lathe([(-45.8, 2.1), (-48.2, 2.3), (-50.0, 3.1), (-51.8, 2.8), (-52.4, 1.0)], 8, 'bone', -53.6, -45.8, kx=lambda f, s: 1.45 if s < -49 else 1)
        lathe([(-50.6, 1.4), (-53.4, 2.5), (-58.5, 0)], 4, 'ice', -58.5, -51.0, flat=True)
    for m.s in (1, -1):
        if low:
            horn([BEAM[0], BEAM[2], BEAM[4], (8.0, -1.2, 86.4)], [2.0, 1.7, 1.4, 0], 3, tip=0)
            for a, b, c in TINE: horn([a, c], [1.3, 0], 3, .5, 0)
        else:
            horn(BEAM, BR, 6)
            for a, b, c in TINE: horn([a, b, c], [1.15, .95, .55], 5, .45)
    m.s = 1
    # the frozen wave: one solid curved band
    C_ = cat(RIB, 6 if low else 15); P, T = [], []; X = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 0)] if low else [(1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1), (1, 0)]
    for i, c in enumerate(C_):
        t = nrm(C_[min(i+1, len(C_)-1)][:3] - C_[max(i-1, 0)][:3]); q = math.radians(c[4]); n = np.array([sin(q), -cos(q), 0]); n = nrm(n - t*n.dot(t)); a = np.cross(t, n); hw = max(c[3], 0); th = 1.15*min(1, hw/1.6) if i < len(C_) - 1 else 0
        if i == len(C_) - 1: hw = 0
        P.append([tuple(c[:3] + a*x*hw + n*y*th) for x, y in X]); T.append([uv('ribbon', k/(len(X) - 1), i/(len(C_) - 1)) for k in range(len(X))])
    K = [c[:3] for c in C_]; m.grid(P, T, HAND, lambda p: near(K, p))
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../staff-water/mage_female_weapon_g1_hq.fbx"))
LIMIT = {"weapon_g4": (900, 120)}

def make(M, name, arm, mat):
    me = bpy.data.meshes.new(name); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}
    me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
    for p, u, fl in zip(me.polygons, M.uv, M.flat):
        p.use_smooth = not fl
        for l, q in zip(p.loop_indices, u): lay[l].uv = q
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); G_ = {}
    for i in used:
        s = sum(M.w[i].values())
        for b, w in M.w[i].items():
            assert b in arm.data.bones, b
            G_[b] = G_.get(b) or ob.vertex_groups.new(name=b); G_[b].add([ix[i]], w / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_mage_weapon_g4"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g4.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g4_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .9
    obs = []
    for piece, fn in {"weapon_g4": staff}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"mage_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob)
            n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]
            W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights",
                  "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD",
                  "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b)*c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g4.blend"), compress=True); print("SAVED WEAPON G4"); print("CHECK width", [round(float(f([np.dot(np.array(v.co) - G, E1) for v in obs[0].data.vertices])), 1) for f in (min, max)])

main()

if '--nosheet' in sys.argv: sys.exit()
s = bpy.context.scene
own = [o for o in s.objects if o.type == 'MESH']
for o in own: o.hide_viewport = False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 900
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "../g4/mage_female_gloves_g4_hq.fbx"))
glove = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, "../g4/mage_g4.png"))
gb = gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Roughness"].default_value = .8; gm.node_tree.links.new(tx.outputs[0], gb.inputs["Base Color"])
for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"

def shot(wd, mid, sc, show, turn=0, tilt=0, h=H, hand=False, world=False):
    for o in own: o.hide_render = o.name != show
    for o in glove: o.hide_render = not hand
    r = Quaternion(D, math.radians(turn)) @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-tilt), 3, 'X')
    if world: R = Matrix.Rotation(math.radians(35), 3, 'X')
    cam.matrix_world = Matrix.Translation(G + D * mid + R.col[2] * 1000) @ R.to_4x4()
    cam.data.ortho_scale = sc * max(wd, h) / h
    k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, h; p = os.path.join(HERE, "sheet.png"); s.render.filepath = p
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"
    A = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]
    return np.concatenate([A[..., :3] * al + np.array([142, 160, 152]) / 255 * (1 - al), np.ones_like(al)], 2)

n = "mage_female_weapon_g4_hq"; mid = 14.0
out = [shot(290, mid, 155, n), shot(170, mid, 155, n, -90), shot(290, mid, 155, n, 180), shot(290, mid, 155, n, -35, 28),
       shot(560, 62, 58, n), shot(380, 62, 58, n, -55, 22),
       np.concatenate([shot(400, 2, 42, n, 0, 0, 540, True), shot(400, 28, 82, n, 0, 0, 360, True, True)], 0),
       shot(290, mid, 155, n + "_lod2")]
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET WEAPON G4")
