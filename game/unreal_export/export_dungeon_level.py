"""Writes the FBX files of The Under-Labyrinth from dungeon_level.npz (or of Meridian with "-- --map meridian"). Run in Blender, after build_dungeon_level.py.
With "-- --look out.png x y size" it also draws a preview from the game's camera direction."""
import math
import os
import sys

import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MAP = args[args.index("--map") + 1] if "--map" in args else "dungeon"          # "--map meridian": from build_meridian_level.py
PRE = {"dungeon": "SM_UL_", "meridian": "SM_MD_", "cinderforum": "SM_CF_", "ravnsfjord": "SM_RF_", "hinokawa": "SM_HK_"}[MAP]
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", MAP)
OUT = os.path.join(DIR, "level")
bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(OUT, exist_ok=True)
data = np.load(os.path.join(DIR, MAP + "_level.npz"))
names = sorted({k.split("|")[0] for k in data.files})
objects = []
for name in names:
    v, uv, c = data[name + "|v"], data[name + "|uv"], data[name + "|c"]
    n = len(v)
    me = bpy.data.meshes.new(PRE + name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(n)
    order = np.arange(n).reshape(-1, 3)[:, ::-1].ravel()          # y was turned round, so the corners go the other way
    me.loops.foreach_set("vertex_index", order.astype(np.int32))
    me.polygons.add(n // 3)
    me.polygons.foreach_set("loop_start", np.arange(0, n, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[order].ravel())
    col = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
    col.data.foreach_set("color", c[order].ravel())
    me.validate()
    ob = bpy.data.objects.new(PRE + name, me)
    bpy.context.scene.collection.objects.link(ob)
    objects.append(ob)
if "--look" not in args:
    for ob in objects:
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                                 object_types={"MESH"}, path_mode="COPY", embed_textures=False, colors_type="LINEAR", mesh_smooth_type="FACE")
    print("[level]", MAP, len(objects), "files")
else:
    k = args.index("--look")
    for shot in args[k + 1:]:
        file, x, y, size = shot.split(",")
        if not bpy.data.materials:
            mat = bpy.data.materials.new("M")
            mat.use_nodes = True
            t = mat.node_tree
            t.nodes.clear()
            tex, col = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeVertexColor")
            tex.image = bpy.data.images.load(os.path.join(DIR, MAP + "_surfaces.png"))
            col.layer_name = "Col"
            mix, em, out = t.nodes.new("ShaderNodeMix"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
            mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
            mix.inputs[0].default_value = 1
            t.links.new(tex.outputs[0], mix.inputs[6])
            t.links.new(col.outputs[0], mix.inputs[7])
            t.links.new(mix.outputs[2], em.inputs[0])
            em.inputs[1].default_value = 2.2
            t.links.new(em.outputs[0], out.inputs[0])
            mat.use_backface_culling = True
            liquids = {}
            for n, c in (("Styx", (.03, .25, .38, 1)), ("Canal", (.02, .16, .30, 1)), ("Lava", (1, .25, .02, 1))):
                q = bpy.data.materials.new(n)
                q.use_nodes = True
                q.node_tree.nodes.clear()
                e, o = q.node_tree.nodes.new("ShaderNodeEmission"), q.node_tree.nodes.new("ShaderNodeOutputMaterial")
                e.inputs[0].default_value = c
                q.node_tree.links.new(e.outputs[0], o.inputs[0])
                liquids[n] = q
            for ob in objects:
                ob.data.materials.append(liquids.get(ob.name[6:], mat))
            s = bpy.context.scene
            s.render.engine = [e.identifier for e in s.render.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier][0] if any("EEVEE" in e.identifier for e in s.render.bl_rna.properties["engine"].enum_items) else "CYCLES"
            s.view_settings.view_transform = "Standard"
            s.render.resolution_x, s.render.resolution_y = 1280, 720
            cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
            s.collection.objects.link(cam)
            s.camera = cam
            cam.data.lens_unit, cam.data.angle = "FOV", math.radians(55)
            cam.data.clip_end = 500
        at = np.array((float(x) - 128, -(float(y) - 128), 1.0))
        way = np.array((math.cos(math.radians(50)) * .7071, -math.cos(math.radians(50)) * .7071, -math.sin(math.radians(50))))
        cam.location = at - way * float(size)
        from mathutils import Vector
        cam.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = file
        bpy.ops.render.render(write_still=True)
