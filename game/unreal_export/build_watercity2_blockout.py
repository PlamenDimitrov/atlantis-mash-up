"""Export the walkable seabed of Water City II with Blender."""
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "game/maps/watercity2"
tiles = (MAP / "walkmap.bin").read_bytes()
bpy.ops.wm.read_factory_settings(use_empty=True)

vertices, faces = [], []
for y in range(256):
    x = 0
    while x < 256:
        if tiles[y * 256 + x] & 4:
            x += 1
            continue
        start = x
        while x < 256 and not tiles[y * 256 + x] & 4:
            x += 1
        left, right = start - 128.5, x - 128.5
        # FBX import mirrors Blender Y for Unreal's coordinate system.
        near, far = 128.5 - y, 127.5 - y
        face = len(vertices)
        vertices.extend([(left, near, 0), (left, far, 0), (right, far, 0), (right, near, 0)])
        faces.append((face, face + 1, face + 2, face + 3))

mesh = bpy.data.meshes.new("Seabed")
mesh.from_pydata(vertices, [], faces)
mesh.update()
obj = bpy.data.objects.new("Seabed", mesh)
bpy.context.collection.objects.link(obj)
bpy.ops.export_scene.fbx(filepath=str(MAP / "SM_WaterCity2_Seabed.fbx"), axis_forward="-Y", axis_up="Z")
