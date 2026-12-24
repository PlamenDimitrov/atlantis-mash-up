"""Shogun Thousand Cranes Staff, grade 5 weapon of the Mage (Hinokawa). Method, grip and export from ../weapon-g4/build.py.
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(shaft=(8, 8, 120, 496), moon=(144, 8, 120, 496), paper=(280, 8, 130, 260), body=(280, 284, 80, 80), tassel=(426, 8, 60, 260), gold=(376, 284, 110, 90))
S0, S1 = -46.0, 44.0        # part of the shaft on its island, cm from the fist

def paint():
    from PIL import Image
    canvas = Image.new('RGB', (512, 512), '#a26f24'); mask = Image.new('L', (512, 512), 0)
    def rgb(h): return np.array(list(bytes.fromhex(h)), float)
    def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
    def g(t, s): return np.exp(-(t / s) ** 2)
    RE, RD, RDD, RL = (rgb(x) for x in ('cc2a2e', '96161f', '5e0f19', 'e8504c')); BK, BD, BDD, BL, BH = (rgb(x) for x in ('3f3c43', '2c2a30', '1f1d22', '5c5963', '7d7a86'))        # colours of ../g5
    GO, GD, GDD, GL, GW = (rgb(x) for x in ('d8a03c', 'a26f24', '6b4517', 'f3cd6c', 'fff0b8')); PA, PD, PDD, PL = (rgb(x) for x in ('f1e9da', 'd3c7b4', 'a99b88', 'fffaf0'))
    for key, (x, y, w, h) in ISL.items():
        v, u = np.mgrid[0:h, 0:w] / np.array([h - 1, w - 1])[:, None, None]; glow = u * 0.0
        r_ = np.cos(2 * pi * (u - .35)) * .7 + .3 * np.cos(4 * pi * (u - .35)); lit, dark = np.clip(r_, 0, 1), np.clip(-r_, 0, 1); metal = mix(mix(GO, GW, lit * .8), GD, dark * .9)
        if key == 'shaft':
            s = S1 + (S0 - S1) * v; col = mix(mix(BK, BL, lit * .9), BD, dark * .9); col = mix(col, BH, .8 * g((u - .33 + .5) % 1 - .5, .025))        # black lacquer with a clean highlight
            grip = (s >= -18) & (s <= 14); gc = mix(mix(BK, BL, lit * .5), BDD, dark * .6); k = np.minimum(np.abs((u * 2 + s / 7) % 1 - .5), np.abs((u * 2 - s / 7) % 1 - .5))        # crossed red cord
            gc = mix(gc, BDD, .9 * np.clip((.17 - k) / .04, 0, 1)); cd = np.clip((.115 - k) / .02, 0, 1); gc = mix(gc, mix(mix(RE, RL, g(k, .05) * .8), RD, dark * .7), cd); col[grip] = gc[grip]
            q = (s >= 37.2) & (s <= 41.6); t = (s * 1.1 + u * .5) % 1; c2 = mix(mix(RE, RL, .7 * g(t - .45, .16)), RDD, .9 * g(np.minimum(t, 1 - t), .12)); c2 = mix(c2, RD, dark * .6); col[q] = c2[q]        # red cord collar
            for a, b in ((-46, -42.4), (-19.4, -17.6), (13.6, 15.4), (25.0, 26.4), (35.2, 37.2), (41.6, 44)):
                q = (s >= a) & (s <= b); col[q] = metal[q]; col = mix(col, GDD, .9 * (g(s - a, .2) + g(s - b, .2)))
        elif key == 'moon':        # u round the moon: 0 outer edge, .25 front ridge, .5 inner edge, .75 back ridge; v along it
            o = np.where(u < .5, u * 2, (1 - u) * 2); col = mix(np.where((o < .5)[..., None], GO, mix(GD, GO, .35)), GL, .55 * g(o - .30, .13)); col = mix(col, GW, .85 * g(o - .5, .035)); col = mix(col, GDD, .5 * g(o - .56, .03)); col = mix(col, GL, .8 * g(o, .07)); col = mix(col, GW, .45 * g((v * 7 + o * .6) % 1 - .5, .10) * (o < .46))
            col = mix(col, rgb('ffe08a'), .85 * g(o - 1, .16)); glow = 105 * g(o - 1, .17)
        elif key in ('paper', 'body'):        # folded paper, four planes; red tips on 'paper'
            col = np.array([PL, PA, PD, mix(PD, PDD, np.array(.35))])[(u * 4).astype(int) % 4]; col = mix(col, PDD, .75 * g((u * 4 + .5) % 1 - .5, .035))
            if key == 'paper':
                col = mix(col, PDD, .5 * g((u * 4) % 1 - .5 - .25 * v, .03)); red = np.array([RL, RE, RD, RD])[(u * 4).astype(int) % 4]; col = mix(col, red, np.clip((v - .70 + .03 * np.sin(u * 8 * pi)) / .035, 0, 1))
        elif key == 'tassel':        # v 0 .. .5 cord, .5 .. .62 gold bead, then threads
            t = (v * 14 + u) % 1; col = mix(mix(RE, RL, lit * .6), RDD, .85 * g(np.minimum(t, 1 - t), .14)); q = (v > .5) & (v < .63); th = mix(mix(RE, RL, .7 * g((u * 7) % 1 - .3, .16)), RDD, .85 * g((u * 7) % 1 - .75, .13)); z = v >= .63; col[z] = th[z]; col[q] = metal[q]; col = mix(col, RDD, .8 * (g(v - .5, .008) + g(v - .63, .008)))
        else:
            fac = (u * 4).astype(int) % 4; col = np.array([GL, GO, GD, GO])[fac]; col = mix(col, GW, .85 * g((u * 4 + .5) % 1 - .5, .05)); col = mix(col, GDD, .5 * g(v, .06))
        im = np.uint8(np.clip(col, 0, 255)); canvas.paste(Image.fromarray(np.pad(im, ((8, 8), (8, 8), (0, 0)), mode='edge')), (x - 8, y - 8)); mask.paste(Image.fromarray(np.pad(np.uint8(np.clip(glow, 0, 255)), 8, mode='edge')), (x - 8, y - 8))
    canvas.save(os.path.join(HERE, 'mage_weapon-g5.png')); mask.convert('RGB').save(os.path.join(HERE, 'mage_weapon-g5_glow.png')); print("PAINTED WEAPON G5")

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

MC, MR = 65.0, 17.6        # crescent: middle on the shaft line, outer radius
MW = [(10, .5), (-10, 1.2), (-45, 2.8), (-85, 3.8), (-130, 3.9), (-175, 3.4), (-215, 2.7), (-255, 1.5), (-285, .5)]        # angle from the top (minus = over the left side), width
def dia(c, a, b): c, a, b = (np.array(x, float) for x in (c, a, b)); return [c + a, c + b, c - a, c - b]
def staff(lod):
    m = Mesh(); low = lod == 2
    def lathe(rows, n, key, lo, hi, flat=False, grp=None, kx=lambda f, s: 1):
        P = [[(r*sin(f)*kx(f, s), -r*cos(f), s) for f in np.linspace(-pi, pi, n + 1)] for s, r in rows]
        m.grid(P, [[uv(key, i/n, (hi - s)/(hi - lo)) for i in range(n + 1)] for s, r in rows], HAND, lambda p: (0, 0, p[2]), grp=grp, flat=flat)
    def near(C_, p): p = np.array(p); return min((a + (b - a)*min(max((p - a).dot(b - a)/(b - a).dot(b - a), 0), 1) for a, b in zip(C_, C_[1:])), key=lambda x: np.linalg.norm(x - p))
    def loft(secs, isl, vs, cap=(1, 1)):
        n = len(secs[0]); secs = [[np.array(p, float) for p in q] for q in secs]; cen = [sum(q)/n for q in secs]; P = [[tuple(p) for p in q + q[:1]] for q in secs]; T = [[uv(isl, i/n, v) for i in range(n + 1)] for v in vs]
        if cap[0]: P = [[tuple(cen[0])]*(n + 1)] + P; T = [T[0]] + T
        if cap[1]: P.append([tuple(cen[-1])]*(n + 1)); T.append(T[-1])
        m.grid(P, T, HAND, lambda p: near(cen, p), flat=True)
    if low: lathe([(-58.4, 0), (-50, 2.9), (-45, 2.1), (44, 2.6), (49.5, 2.0)], 4, 'shaft', S0, S1)
    else:
        lathe([(-46, 2.6), (-42.4, 2.6), (-42.3, 1.8), (-19.4, 1.8), (-19.3, 2.6), (-17.7, 2.6), (-17.6, 2.2), (13.6, 2.2), (13.7, 2.6), (15.4, 2.6), (15.5, 1.8), (35.2, 1.8), (35.3, 2.6), (37.1, 2.5), (39.4, 2.75), (41.6, 2.5), (41.7, 2.9), (44, 2.7)], 8, 'shaft', S0, S1, grp="+shaft")
        loft([dia((0, 0, z), (r, 0, 0), (0, r, 0)) for z, r in ((-45.6, 2.2), (-48.2, 1.9), (-52.0, 3.3), (-58.0, .5))], 'gold', [0, .3, .6, 1])
        loft([dia((0, 0, z), (r, 0, 0), (0, -t, 0)) for z, r, t in ((42.8, 2.4, 2.4), (46.6, 4.4, 2.6), (51.0, .8, 1.3))], 'gold', [0, .5, 1])
    # crescent, open to the upper right; ridge in front and behind
    A = np.linspace(10, -285, 9 if low else 26); C_, P, T = [], [], []
    for i, a in enumerate(A):
        q = math.radians(a); wd = float(np.interp(-a, [-x for x, _ in MW], [y for _, y in MW])); th = max(.45, min(1.15, wd*.42)); n = np.array((sin(q), 0, cos(q))); o = np.array((0, 0, MC)) + n*MR; c = o - n*wd*.5
        if low: wd = max(wd, 1.6)*1.1 if 0 < i < 8 else 0; th = 1.3 if wd else 0
        C_.append(c); P.append([tuple(o), tuple(c + np.array((0, -th, 0))), tuple(o - n*wd), tuple(c + np.array((0, th, 0))), tuple(o)] if not low else [tuple(c + n*wd*.5 + np.array((0, -th, 0))), tuple(o - n*wd), tuple(c + n*wd*.5 + np.array((0, th, 0))), tuple(c + n*wd*.5 + np.array((0, -th, 0)))])
        T.append([uv('moon', x, i/(len(A) - 1)) for x in ((0, .25, .5, .75, 1) if not low else (.1, .5, .9, 1))])
    if not low: P = [[tuple(C_[0])]*5] + P + [[tuple(C_[-1])]*5]; T = [T[0]] + T + [T[-1]]
    m.grid(P, T, HAND, lambda p: near(C_, p), flat=True)
    # paper crane, looking to the front left, its breast set into the bottom of the moon
    f, r, Z = np.array((-.56, -.83, 0)), np.array((.83, -.56, 0)), np.array((0, 0, 1.)); c = np.array((0, 0, 53.6))
    if low:
        loft([dia(c + r*x + Z*z, f*a, Z*b) for x, z, a, b in ((-16.5, 8.5, .5, .5), (0, 0, 4.2, 3.4), (16.5, 8.5, .5, .5))], 'paper', [1, 0, 1], (0, 0)); loft([dia(c + f*x + Z*z, f*a, r*b) for x, z, a, b in ((1.5, 0, 2.0, 1.6), (8.5, 12.5, .6, .6))], 'paper', [0, .8], (0, 0)); loft([dia(c - f*x + Z*z, f*a, r*b) for x, z, a, b in ((1.5, 0, 2.0, 1.6), (8.0, 17, .5, .5))], 'paper', [0, 1], (0, 0)); return place(m)
    loft([dia(c + f*x + Z*z, r*a, Z*b) for x, z, a, b in ((-5.0, 1.2, 1.4, 1.8), (0, 0, 3.8, 4.6), (5.0, 1.2, 1.4, 1.8))], 'body', [0, .5, 1])
    for e in (-1, 1): loft([dia(c + r*e*x + Z*z, f*a, Z*b) for x, z, a, b in ((1.0, .6, 4.6, 2.1), (8.5, 5.0, 3.7, 1.3), (16.8, 9.4, .6, .55))], 'paper', [0, .5, 1], (0, 1))
    loft([dia(c + f*x + Z*z, nrm(f - Z*k)*a, r*b) for x, z, a, b, k in ((2.6, .4, 2.2, 1.7, .2), (7.8, 13.0, 1.0, .9, .4), (9.0, 13.8, .95, .9, 1.4), (12.2, 10.2, .55, .5, 1.4))], 'paper', [0, .62, .70, 1], (0, 1))
    loft([dia(c - f*x + Z*z, f*a, r*b) for x, z, a, b in ((2.4, .4, 2.2, 1.7), (8.6, 17.5, .6, .55))], 'paper', [0, 1], (0, 1))
    for e in (-1, 1):        # two short tassels
        loft([dia((e*x, y, z), (a, 0, 0), (0, a, 0)) for x, y, z, a in ((2.2, -.6, 40.2, .65), (4.1, -1.3, 37.6, .65), (5.0, -1.6, 33.4, .65), (5.1, -1.6, 32.2, 1.2), (5.1, -1.6, 30.8, .8), (5.3, -1.6, 25.8, 1.5))], 'tassel', [0, .25, .49, .56, .64, 1], (0, 1))
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../staff-water/mage_female_weapon_g1_hq.fbx"))
LIMIT = {"weapon_g5": (900, 120)}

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
    mat = bpy.data.materials.new("M_mage_weapon_g5"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g5.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g5_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .9
    obs = []
    for piece, fn in {"weapon_g5": staff}.items():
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g5.blend"), compress=True); print("SAVED WEAPON G5"); print("CHECK width", [round(float(f([np.dot(np.array(v.co) - G, E1) for v in obs[0].data.vertices])), 1) for f in (min, max)])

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
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "../g5/mage_female_gloves_g5_hq.fbx"))
glove = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, "../g5/mage_g5.png"))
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

n = "mage_female_weapon_g5_hq"; mid = 14.0
out = [shot(290, mid, 155, n), shot(170, mid, 155, n, -90), shot(290, mid, 155, n, 180), shot(290, mid, 155, n, -35, 28),
       shot(560, 62, 58, n), shot(380, 62, 58, n, -55, 22),
       np.concatenate([shot(400, 2, 42, n, 0, 0, 540, True), shot(400, 28, 82, n, 0, 0, 360, True, True)], 0),
       shot(290, mid, 155, n + "_lod2")]
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET WEAPON G5")
