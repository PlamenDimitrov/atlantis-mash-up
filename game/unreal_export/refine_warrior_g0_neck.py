"""Refine the G0 torso collar on the existing skinned mesh without adding triangles.

Run with Blender in background. The original FBX remains unchanged.
"""
import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "game" / "characters" / "warrior" / "gear"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
bpy.ops.import_scene.fbx(filepath=str(root / "warrior_male_armor_g0.fbx"))
mesh = next(o for o in bpy.context.scene.objects if o.type == "MESH")
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
world = mesh.matrix_world.copy()
inverse = world.inverted()
points = [world @ v.co for v in mesh.data.vertices]
neighbors = [set() for _ in points]
for edge in mesh.data.edges:
    a, b = edge.vertices
    neighbors[a].add(b)
    neighbors[b].add(a)
remaining = set(range(len(points)))
while remaining:
    seed = remaining.pop()
    stack, island = [seed], [seed]
    while stack:
        for index in neighbors[stack.pop()]:
            if index in remaining:
                remaining.remove(index)
                stack.append(index)
                island.append(index)
    subset = [points[i] for i in island]
    if max(p.z for p in subset) - min(p.z for p in subset) > 0.65:
        for index in island:
            p = points[index].copy()
            t = max(0.0, min(1.0, (p.z - 1.45) / (1.753 - 1.45)))
            p.z -= 0.12 * t * t * (3 - 2 * t)
            mesh.data.vertices[index].co = inverse @ p
mesh.data.update()
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=str(root / "warrior_male_armor_g0_neck.fbx"),
                        use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                        object_types={"MESH", "ARMATURE"}, add_leaf_bones=False,
                        bake_anim=False, path_mode="COPY", embed_textures=False)
