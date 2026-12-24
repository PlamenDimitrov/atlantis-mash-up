"""Ember Phoenix Egg (Ember Relic), grade 3 weapon of the Medic.
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(
    body=(8, 8, 128, 496),
    egg=(152, 8, 352, 272),
    petal=(152, 296, 160, 208),
    gold=(328, 296, 176, 96),
)
S0, S1 = -13.0, 22.8          # shaft + pommel + collar range along staff axis (cm)

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    canvas = Image.new("RGB", (512, 512), hx("#2b2624"))
    mask = Image.new("L", (512, 512), 0)

    def rgb(h): return np.array(list(bytes.fromhex(h)), float)
    def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
    def g(t, s): return np.exp(-(t / s) ** 2)
    INK = rgb("17110f")

    for key, (x, y, w, h) in ISL.items():
        v, u = np.mgrid[0:h, 0:w] / np.array([h - 1, w - 1])[:, None, None]
        glow = np.zeros((h, w), float)
        r_ = np.cos(4 * pi * (u - .42)) * .75 + .35 * np.cos(2 * pi * (u - .42))
        def tone(base, light, dark, t):
            return mix(mix(rgb(base), rgb(light), (t - .1) * 1.3), rgb(dark), (-t - .1) * 1.3)
        bronze = tone("b07e46", "efc484", "5a381b", r_)
        iron = tone("333236", "5f5e66", "18171a", r_)

        if key == "body":
            s = S1 + (S0 - S1) * v
            col = iron.copy()
            # deep crimson spiral cloth wrap around the grip (-7.8..12.8)
            grip = (s > -7.8) & (s < 12.8)
            p = (s / 3.6 - u * 1.0) % 1.0
            wrap = mix(rgb("5a171c"), rgb("9a2c33"), np.sin(pi * p) * .85 + .22 * r_)
            wrap = mix(wrap, INK, .9 * (g(p, .06) + g(p - 1, .06)))
            wrap = mix(wrap, rgb("c9484f"), .55 * g(p - .25, .12))
            col[grip] = wrap[grip]
            # bronze pommel, guard rings, and upper collar cup
            for a, b in [(-13.0, -8.4), (-8.4, -7.8), (12.8, 14.2), (16.5, 22.8)]:
                q = (s >= a) & (s <= b); col[q] = bronze[q]
            # fluted molding on upper collar
            q = (s > 17.5) & (s < 21.8); f = (u * 12) % 1.0
            col[q] = mix(mix(bronze, rgb("4d2d14"), .85 * g(f - .5, .18)), rgb("ffe0a8"), .55 * g(f - .85, .1))[q]
            # subtle warm lava bounce on upper collar
            col = mix(col, rgb("ff7a20"), .28 * np.clip((s - 18.0) / 5.0, 0, 1))
            for a in (-11.6, -9.2, -8.4, -7.8, 12.8, 14.2, 16.5, 19.2, 21.6):
                col = mix(col, INK, .95 * g(s - a, .16))
            for a in (-11.2, -8.8, 13.3, 17.0, 19.7, 22.1):
                col = mix(col, rgb("ffe0a8"), .7 * g(s - a, .14))
            im = np.uint8(np.clip(col, 0, 255))
            canvas.paste(Image.fromarray(np.pad(im, ((8, 8), (8, 8), (0, 0)), mode="edge")), (x - 8, y - 8))
            mask.paste(Image.fromarray(np.pad(np.uint8(glow), 8, mode="edge")), (x - 8, y - 8))

        elif key == "egg":
            # Dark volcanic charcoal egg with dramatic branching glowing lava cracks
            # v=0 is top apex, v=1 is bottom base
            shade = np.clip(1.0 - v * .9, 0, 1)
            col = mix(rgb("201e20"), rgb("484446"), shade * .75 + .25 * np.clip(r_, -.5, 1))
            # subtle rock texture variation
            rock = np.sin(u * 24 * pi + v * 9 * pi) * np.cos(v * 18 * pi - u * 12 * pi)
            col = mix(col, rgb("5c575a"), .22 * np.clip(rock, 0, 1))
            # draw crisp jagged branching lava cracks via PIL for clean hand-painted look
            S = 2
            em = Image.fromarray(np.uint8(np.clip(col, 0, 255))).resize((w * S, h * S), Image.BILINEAR)
            gm = Image.new("L", (w * S, h * S), 0)
            de, dg = ImageDraw.Draw(em), ImageDraw.Draw(gm)
            cracks = [
                # primary vertical/diagonal veins around the egg (u in 0..1, v in 0..1)
                [(0.08, 0.95), (0.12, 0.72), (0.06, 0.50), (0.14, 0.28), (0.10, 0.08)],
                [(0.12, 0.72), (0.22, 0.62), (0.29, 0.44), (0.24, 0.24)],
                [(0.34, 0.96), (0.31, 0.70), (0.39, 0.52), (0.33, 0.30), (0.41, 0.10)],
                [(0.39, 0.52), (0.50, 0.46), (0.57, 0.32)],
                [(0.58, 0.94), (0.54, 0.74), (0.63, 0.55), (0.56, 0.34), (0.62, 0.12)],
                [(0.63, 0.55), (0.74, 0.62), (0.81, 0.48)],
                [(0.82, 0.95), (0.86, 0.72), (0.79, 0.48), (0.88, 0.28), (0.84, 0.09)],
                [(0.86, 0.72), (0.96, 0.60), (1.02, 0.46)],
                [(-0.02, 0.46), (0.06, 0.50)],
                # cross connectors
                [(0.14, 0.28), (0.24, 0.24), (0.33, 0.30)],
                [(0.41, 0.10), (0.50, 0.18), (0.56, 0.34)],
                [(0.62, 0.12), (0.73, 0.20), (0.88, 0.28)],
                [(0.12, 0.72), (0.23, 0.80), (0.31, 0.70)],
                [(0.54, 0.74), (0.68, 0.78), (0.86, 0.72)],
            ]
            # outer red-orange bloom
            bm = Image.new("L", (w * S, h * S), 0); db = ImageDraw.Draw(bm)
            for cr in cracks:
                pts = [(p[0] * w * S, p[1] * h * S) for p in cr]
                db.line(pts, fill=220, width=18, joint="curve")
            bm = bm.filter(ImageFilter.GaussianBlur(7))
            em.paste(Image.new("RGB", em.size, hx("#d63d0e")), (0, 0), bm)
            # mid fiery orange crack
            for cr in cracks:
                pts = [(p[0] * w * S, p[1] * h * S) for p in cr]
                de.line(pts, fill=hx("#ff7a18"), width=8, joint="curve")
                dg.line(pts, fill=255, width=9, joint="curve")
            # bright yellow-white incandescent core
            for cr in cracks:
                pts = [(p[0] * w * S, p[1] * h * S) for p in cr]
                de.line(pts, fill=hx("#fff2a6"), width=3, joint="curve")
            em = em.resize((w, h), Image.LANCZOS)
            gm = gm.resize((w, h), Image.LANCZOS)
            canvas.paste(Image.fromarray(np.pad(np.asarray(em), ((8, 8), (8, 8), (0, 0)), mode="edge")), (x - 8, y - 8))
            mask.paste(Image.fromarray(np.pad(np.asarray(gm), 8, mode="edge")), (x - 8, y - 8))

        elif key == "petal":
            # Sculpted golden-bronze flame/laurel petal: u=0..1 across width, v=0 tip .. 1 base
            du = abs(u - .5) * 2.0
            col = mix(rgb("e8b976"), rgb("754b24"), du * .85 + v * .35)
            # raised golden center vein
            col = mix(col, rgb("ffe6b0"), .85 * g(du, .12) * (1.0 - v * .3))
            # dark engraved ribs & dark border outline
            for k in (.34, .66):
                col = mix(col, rgb("4d2e14"), .65 * g(du - k, .05))
            col = mix(col, INK, .9 * g(du - .94, .06))
            # warm ember bounce along inner base
            col = mix(col, rgb("ff7a20"), .22 * np.clip(v - .4, 0, 1) * (1 - du))
            im = np.uint8(np.clip(col, 0, 255))
            canvas.paste(Image.fromarray(np.pad(im, ((8, 8), (8, 8), (0, 0)), mode="edge")), (x - 8, y - 8))
            mask.paste(Image.fromarray(np.pad(np.uint8(glow), 8, mode="edge")), (x - 8, y - 8))

        elif key == "gold":
            col = mix(rgb("dfa96b"), rgb("644221"), v * 1.0)
            col = mix(col, rgb("ffe3ad"), .7 * g(v - .28, .16))
            im = np.uint8(np.clip(col, 0, 255))
            canvas.paste(Image.fromarray(np.pad(im, ((8, 8), (8, 8), (0, 0)), mode="edge")), (x - 8, y - 8))
            mask.paste(Image.fromarray(np.pad(np.uint8(glow), 8, mode="edge")), (x - 8, y - 8))

    canvas.save(os.path.join(HERE, "medic_weapon-g3.png"))
    mask.convert("RGB").save(os.path.join(HERE, "medic_weapon-g3_glow.png"))
    print("PAINTED")

if "--paint" in sys.argv:
    paint()
    sys.exit()

import bpy
from mathutils import Vector as V, Matrix, Quaternion

def lerp(a, b, t): return a + (b - a) * t
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2]); w = {k: x for k, x in w.items() if x > .004}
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
            U = uvs if not side else [[back(i / (C - 1), r / (R - 1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i + 1], U[r][i + 1]), (ids[r + 1][i + 1], U[r + 1][i + 1]), (ids[r + 1][i], U[r + 1][i]))
                    [m.tri([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3
                q = np.array(ref((m.s * c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s
                tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# Grip of the Medic's relic (identical to weapon-g1 / weapon-g2)
G, D = np.array([-47.47, -20.37, 95.28]), nrm((-.0995, -.597, .796))
E2 = nrm(np.array([0, 1, 0]) - D * D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1 * p[0] + E2 * p[1] + D * p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}

def relic(lod):
    m = Mesh(); low = lod == 2
    def strip(a, b, ua, ub, ref, flat=False, grp=None): m.grid([a, b], [ua, ub], HAND, ref, grp, flat)
    def lathe(rows, n, key, lo, hi, grp=None):
        P = [[np.array((r * sin(f), -r * cos(f), s)) for f in np.linspace(-pi, pi, n + 1)] for s, r in rows]
        T = [[uv(key, i / n, (hi - s) / (hi - lo)) for i in range(n + 1)] for s, r in rows]
        for j in range(len(rows) - 1):
            (s0, r0), (s1, r1) = rows[j], rows[j + 1]; c = (s0 + s1) / 2
            if abs(s1 - s0) < .05: c += 2 if r1 > r0 else -2
            strip(P[j], P[j + 1], T[j], T[j + 1], (0, 0, c), False, grp)

    # 1. Shaft, pommel, crimson-wrapped grip, flared bronze collar
    if low:
        lathe([(-13.0, .6), (-11.0, 2.7), (-8.0, 1.85), (14.0, 1.7), (19.5, 4.2), (22.8, 4.6)], 4, "body", S0, S1)
    else:
        lathe([
            (-13.0, 0.0), (-12.3, 1.6), (-11.2, 2.7), (-10.2, 2.7), (-8.8, 1.9), (-8.4, 2.35), (-7.8, 2.35), (-7.8, 1.82),
            (12.8, 1.82), (12.8, 2.35), (14.2, 2.35), (14.2, 1.65), (16.5, 1.85), (17.8, 2.8), (19.2, 2.5),
            (20.6, 3.8), (22.0, 4.7), (22.8, 4.4)
        ], 8, "body", S0, S1)

    # 2. Cracked Lava Phoenix Egg (s = 22.0..43.2)
    egg_rows = (
        [(22.0, 3.8), (28.0, 6.8), (35.5, 5.8), (43.2, 0.0)] if low else
        [(22.0, 3.6), (24.4, 5.4), (27.4, 6.65), (30.6, 6.95), (34.0, 6.35), (37.4, 5.05), (40.4, 3.2), (42.3, 1.45), (43.2, 0.0)]
    )
    lathe(egg_rows, 6 if low else 14, "egg", 22.0, 43.2, "+egg")

    # 3. Sculpted Golden-Bronze Flame/Laurel Petals cradling the egg
    n_petals = 4 if low else 6
    for k in range(n_petals):
        ang = 2 * pi * k / n_petals + (pi / 6 if not low else 0)
        tall = (k % 2 == 0)
        h_tip = 37.6 if tall else 34.6
        o = np.array((sin(ang), -cos(ang), 0.0))
        t = np.array((cos(ang), sin(ang), 0.0))
        if low:
            # simple 2-tri fin per petal for LOD2
            p0 = o * 4.4 + np.array((0, 0, 22.2))
            p1 = o * 7.6 + np.array((0, 0, 30.0))
            p2 = o * 5.8 + np.array((0, 0, h_tip))
            pts = [[p0 - t * 2.2, p0 + t * 2.2], [p1 - t * 2.4, p1 + t * 2.4], [p2, p2]]
            uvs = [[uv("petal", u, v) for u in (0, 1)] for v in (1, .5, 0)]
            m.grid(pts, uvs, HAND, (0, 0, 30), back=lambda u, v: uv("gold", u, v))
        else:
            # curved keeled 3D flame petal (outer + back face)
            VS = [0.0, 0.25, 0.55, 0.82, 1.0]      # 0 = base, 1 = flame tip
            US = [-1.0, 0.0, 1.0]
            pts, uvs = [], []
            for v in VS:
                s_z = lerp(21.8, h_tip, v)
                # hugs egg radius + gentle outward flare at upper flame curve
                r_egg = float(np.interp(s_z, [r[0] for r in egg_rows], [r[1] for r in egg_rows]))
                r_out = r_egg + lerp(0.55, 1.25, math.sin(v * pi)) + 0.6 * v * v
                hw = lerp(2.3, 3.2, math.sin(v * pi * .85)) * (1.0 - v ** 2.2)
                sway = 0.55 * math.sin(v * pi * 1.4) * (1 if tall else -1)
                row_p, row_u = [], []
                for u in US:
                    keel = 0.55 * (1.0 - abs(u)) * (1.0 - v * .5)
                    p = o * (r_out + keel) + t * (u * hw + sway) + np.array((0, 0, s_z))
                    row_p.append(p)
                    row_u.append(uv("petal", (u + 1) / 2, 1.0 - v))
                pts.append(row_p); uvs.append(row_u)
            m.grid(pts, uvs, HAND, (0, 0, 30), back=lambda u, v: uv("gold", u, v))

    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_weapon_g1.fbx"))
LIMIT = {"weapon_g3": (900, 120)}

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
    mat = bpy.data.materials.new("M_medic_weapon_g3"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g3.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g3_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for piece, fn in {"weapon_g3": relic}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"medic_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob)
            n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD",
                  "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b) * c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g3.blend"), compress=True); print("SAVED")

main()

if "--nosheet" in sys.argv: sys.exit()
s = bpy.context.scene
own = [o for o in s.objects if o.type == "MESH"]
for o in own: o.hide_viewport = False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 900
before = set(bpy.data.objects)
g_fbx = os.path.join(HERE, "../g3/medic_female_gloves_g3_hq.fbx")
g_tex = os.path.join(HERE, "../g3/medic_g3.png")
if not os.path.exists(g_fbx):
    g_fbx = os.path.join(HERE, "../g1/medic_female_gloves_g1_hq.fbx")
    g_tex = os.path.join(HERE, "../g1/medic_g1.png")
bpy.ops.import_scene.fbx(filepath=g_fbx)
glove = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(g_tex)
gb = gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Roughness"].default_value = .8; gm.node_tree.links.new(tx.outputs[0], gb.inputs["Base Color"])
for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"

def shot(wd, mid, sc, show, turn=0, tilt=0, h=H, hand=False, world=False):
    for o in own: o.hide_render = o.name != show
    for o in glove: o.hide_render = not hand
    r = Quaternion(D, math.radians(turn)) @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-tilt), 3, "X")
    if world: R = Matrix.Rotation(math.radians(35), 3, "X")
    cam.matrix_world = Matrix.Translation(G + D * mid + R.col[2] * 1000) @ R.to_4x4(); cam.data.ortho_scale = sc * max(wd, h) / h
    k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, h; p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]
    return np.concatenate([A[..., :3] * al + np.array([35, 44, 63]) / 255 * (1 - al), np.ones_like(al)], 2)

n = "medic_female_weapon_g3_hq"
out = [shot(350, 15.3, 59, n), shot(350, 15.3, 59, n, -90), shot(350, 15.3, 59, n, 180), shot(360, 15.3, 59, n, -35, 28), shot(520, 32, 27, n, -20, 20),
       np.concatenate([shot(420, 2, 34, n, 0, 0, 540, True), shot(420, 16, 75, n, 0, 0, 360, True, True)], 0), shot(350, 15.3, 59, n + "_lod2")]
if os.path.exists(os.path.join(HERE, "_v.png")): os.remove(os.path.join(HERE, "_v.png"))
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
