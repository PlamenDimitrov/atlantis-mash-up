"""Swaps the hands of the other Rifle glove sets (G0, G0 HQ, G1) for the curled fist of the G1 HQ gloves.

The cuffs are kept as they are. Run it again after build_gear.py, rifle_body_hq.py or build_rifle_hq_lod2.py rewrite
these files:
  blender -b --factory-startup --python game/unreal_export/add_rifle_glove_fists.py -- rifle
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
from build_rifle_gloves_g1_hq import Gloves, GEAR_DIR, g, make_colored_mesh, render

# file suffix -> (distant fist, fist options)
G0 = dict(tone="g0_leather", plate=None, knuckles=False)
G1 = dict(tone="leather", plate="teal")
FILES = {
    "g0": (False, dict(G0, sides=4)), "g0_lod1": (True, G0), "g0_lod2": (True, G0),
    "g0_hq": (False, G0), "g0_hq_lod2": (True, G0),
    "g1": (False, dict(G1, sides=4)), "g1_lod1": (True, G1), "g1_lod2": (True, G1),
}


def cuffs(path, name, arm, material):
    """The old file's geometry without its hands, rebound to the freshly fitted armature (metres)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path))
    imported = [o for o in bpy.data.objects if o not in before]
    old = next(o for o in imported if o.type == "MESH")
    names = {group.index: group.name for group in old.vertex_groups}
    weights = [{names[w.group]: w.weight for w in v.groups if w.weight > 0} for v in old.data.vertices]
    keep = [i for i, w in enumerate(weights) if not max(w, key=w.get).startswith("hand_")]
    index = {v: i for i, v in enumerate(keep)}
    faces = [p for p in old.data.polygons if all(v in index for v in p.vertices)]
    data = bpy.data.meshes.new(name + "_cuffs")
    data.from_pydata([old.matrix_world @ old.data.vertices[i].co for i in keep], [],
                     [[index[v] for v in p.vertices] for p in faces])
    source, target = old.data.uv_layers.active.data, data.uv_layers.new(name="UVMap").data
    for new, face in zip(data.polygons, faces):
        for a, b in zip(new.loop_indices, face.loop_indices):
            target[a].uv = source[b].uv
    data.materials.append(material)
    obj = bpy.data.objects.new(name + "_cuffs", data)
    bpy.context.collection.objects.link(obj)
    groups = {}
    for i, v in enumerate(keep):
        for bone, weight in weights[v].items():
            if bone not in groups:
                groups[bone] = obj.vertex_groups.new(name=bone)
            groups[bone].add([i], weight, "REPLACE")
    for o in imported:
        bpy.data.objects.remove(o)
    return obj


def main():
    g.base.clear_scene()
    old = g.mt.old_joints()
    arm = g.mt.import_manny()
    joints = g.mt.fit_skeleton(arm, old)
    material = bpy.data.materials.new("M_rifle_male_gear")
    material.use_nodes = True
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(GEAR_DIR / "rifle_male_gear_palette.png"))
    texture.image.alpha_mode = "CHANNEL_PACKED"
    texture.interpolation = "Closest"
    material.node_tree.links.new(texture.outputs["Color"],
                                 material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    meshes = []
    for suffix, (distant, options) in FILES.items():
        name = f"rifle_male_gloves_{suffix}"
        cuff = cuffs(GEAR_DIR / f"{name}.fbx", name, arm, material)
        fists = Gloves()
        for side in "lr":
            fists.fist(joints[f"hand_{side}"] * 1000, side, distant, **options)
        mesh = fists.finish(name, arm, material)
        bpy.ops.object.select_all(action="DESELECT")
        cuff.select_set(True)
        mesh.select_set(True)
        bpy.context.view_layer.objects.active = mesh
        bpy.ops.object.join()
        mesh.name = mesh.data.name = name
        print(f"FISTS {name}: {g.base.triangles(mesh)} triangles")
        meshes.append(mesh)
    g.mt.to_centimetres(arm, meshes)
    for mesh in meshes:
        g.mt.export(str(GEAR_DIR / f"{mesh.name}.fbx"), arm, mesh)
    shown = [m for m in meshes if m.name.endswith(("_g0", "_g0_hq", "_g1"))]
    for mesh in set(meshes) - set(shown):
        mesh.hide_render = True
    render(shown, material)


if __name__ == "__main__":
    main()
