"""Makes everything again: blender -b --python build.py   (needs python with Pillow and numpy for the texture). Export code from ../g3/build.py."""
import bpy, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import shape
REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_armor_g0.fbx"))
LIMIT = {"helm_g4": (500, 60), "armor_g4": (1900, 105), "pants_g4": (1700, 65), "gloves_g4": (950, 45), "boots_g4": (1000, 65)}

def make(M, name, arm, mat):
    me = bpy.data.meshes.new(name); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}
    me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
    for p, u, fl in zip(me.polygons, M.uv, M.flat):
        p.use_smooth = not fl
        for l, q in zip(p.loop_indices, u): lay[l].uv = q
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); G = {}
    for i in used:
        s = sum(M.w[i].values())
        for b, w in M.w[i].items():
            assert b in arm.data.bones, b
            G[b] = G.get(b) or ob.vertex_groups.new(name=b); G[b].add([ix[i]], w / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", os.path.join(HERE, "paint.py")], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_medic_g4"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "medic_g4.png")); e.image = bpy.data.images.load(os.path.join(HERE, "medic_g4_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for piece, fn in shape.PIECES.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"medic_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob); n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD", "| z %.1f..%.1f" % (min(z), max(z)))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "g4.blend"), compress=True); print("SAVED")

main()
