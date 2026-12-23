"""Warrior male, grade 0 leather set (HQ). Run: blender -b --python build.py
Saves warrior-leather-v6.blend and palette.png, exports five parts at LOD0 and LOD2."""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from kit import *
import parts, head as headmod, lod2
from mathutils import Matrix
GEAR = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "game", "characters", "warrior", "gear"))
LIMIT = {"head": (6000, 160), "armor": (6000, 190), "pants": (3500, 70), "gloves": (2500, 60), "boots": (3500, 70)}
CELL, PW, PH = 8, 64, 128

def palette():
    img = bpy.data.images.new("palette", PW, PH, alpha=True); px = [0.0] * (PW * PH * 4)
    for r, n in enumerate(NAMES):
        for k, c in enumerate(RAMPS[n]):
            for y in range(CELL):
                for x in range(CELL): i = ((PH - 1 - (r * CELL + y)) * PW + k * CELL + x) * 4; px[i:i + 3] = [v / 255 for v in c]
    img.alpha_mode = "CHANNEL_PACKED"; img.pixels = px; img.filepath_raw = os.path.join(HERE, "palette.png"); img.file_format = "PNG"; img.save()      # alpha 0 = no glow
    img.source = "FILE"; img.filepath = "//palette.png"; img.alpha_mode = "CHANNEL_PACKED"
    mat = bpy.data.materials.new("M_warrior_male_gear"); mat.use_nodes = True; nt = mat.node_tree; tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Closest"
    b = nt.nodes["Principled BSDF"]; nt.links.new(tex.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .85; mat.use_backface_culling = True; return mat

def make(P, name, arm, mat):
    P.t = [t for t in P.t if (P.v[t[1]] - P.v[t[0]]).cross(P.v[t[2]] - P.v[t[0]]).length > 2e-8]
    used = sorted({i for t in P.t for i in t[:3]}); ix = {o: n for n, o in enumerate(used)}
    me = bpy.data.meshes.new(name); me.from_pydata([P.v[i] * 100 for i in used], [], [tuple(ix[i] for i in t[:3]) for t in P.t]); uv = me.uv_layers.new(name="UVMap")
    for k, t in enumerate(P.t):
        for c in range(3): uv.data[k * 3 + c].uv = ((t[4] + .5) * CELL / PW, 1 - (NAMES.index(t[3]) + .5) * CELL / PH)
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); groups = {}
    for i in used:
        w = sorted(P.w[i].items(), key=lambda kv: -kv[1])[:4]; s = sum(v for _, v in w); assert s > 0, name
        for b, v in w:
            assert b in arm.data.bones, b
            if b not in groups: groups[b] = ob.vertex_groups.new(name=b)
            groups[b].add([ix[i]], v / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); mat = palette()
    bpy.ops.import_scene.fbx(filepath=os.path.join(GEAR, "warrior_male_head.fbx"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01       # centimetres, root scale 1, like the other gear
    for m in [m for m in bpy.data.materials if m is not mat]: bpy.data.materials.remove(m)
    A, tb = parts.armor(); full = A.bvh()
    L0 = {"armor": A, "head": headmod.head(tb), "pants": parts.pants(), "gloves": parts.gloves(), "boots": parts.boots()}
    L2 = {"armor": lod2.armor2(), "head": lod2.head2(), "pants": lod2.pants2(), "gloves": lod2.gloves2(), "boots": lod2.boots2()}
    ok = True; obs = []
    for lod, S in ((0, L0), (2, L2)):
        tot = 0
        for p, P in S.items():
            base = "warrior_male_head_hq" if p == "head" else f"warrior_male_{p}_g0_hq"; ob = make(P, base + ("_lod2" if lod else ""), arm, mat); n = len(ob.data.polygons); tot += n; mx = LIMIT[p][1 if lod else 0]
            good = n <= mx and (lod or n >= .8 * mx); ok = ok and bool(good); print(f"COUNT LOD{lod} {p:7s} {n:5d} / {mx}  {'ok' if good else 'OUT OF RANGE'}"); obs.append((ob, lod))
        print(f"COUNT LOD{lod} total {tot}")
    for ob, lod in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob, lod in obs: ob.hide_render = ob.hide_viewport = bool(lod)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "warrior-leather-v6.blend"), compress=True); print("BUILD", "OK" if ok else "COUNTS NEED WORK")
main()
