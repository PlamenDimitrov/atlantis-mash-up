r"""The medic's drone as its own prop: the drone parts of build_medic_female.py, centred on the origin.

Writes game/props/drone/medic_drone.fbx. It uses the medic's palette and material.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_medic_drone.py
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_medic_female as medic

base, kit = medic.base, medic.kit
OUT_DIR = os.path.join(base.REPO, "game", "props", "drone")
MAX_TRIS = 700


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    base.OUT_DIR = OUT_DIR                              # the palette is the medic's; write no other copy
    base.PALETTE_PATH = os.path.join(OUT_DIR, "medic_drone_palette.png")
    base.clear_scene()
    parts = medic.build_parts()
    for obj, _, bone in parts:
        if bone != "drone":
            bpy.data.objects.remove(obj)
    parts = [p for p in parts if p[2] == "drone"]
    kit.bind(parts)
    body = kit.join(parts, "medic_drone")
    body.vertex_groups.clear()
    corners = [body.matrix_world @ Vector(c) for c in body.bound_box]
    centre = sum(corners, Vector()) / 8
    body.data.transform(Matrix.Translation(-centre) @ body.matrix_world)
    body.matrix_world = Matrix()
    if base.triangles(body) > MAX_TRIS:
        small = base.decimate_copy(body, MAX_TRIS / base.triangles(body), "medic_drone_small")
        bpy.data.objects.remove(body)
        body = small
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT_DIR, "medic_drone.fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, path_mode="COPY",
                             embed_textures=False)
    print(f"[drone] {base.triangles(body)} triangles, size {tuple(round(v, 2) for v in body.dimensions)}")


if __name__ == "__main__":
    main()
