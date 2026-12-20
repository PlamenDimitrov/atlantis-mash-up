"""The water, the lava and the volcano's crater of Land City, as meshes over the sunken tiles of the walk map.

Writes game/maps/landcity/SM_landcity_{Water,Lava,Crater}.fbx (centimetres, same placing as the ground mesh).
  blender -b --python game\\unreal_export\\build_liquids.py
"""
import json
import math
import os
import random

import bmesh
import bpy
import mathutils
import numpy as np

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "maps", "landcity")
DEPTH = 1.1                                     # metres under the smooth ground (the bed is 2.5 under it)
# the lava flow as build_walkmap.py draws it (pixels of the 768 picture grid)
FLOW = [(x / 3.0, (768 - y) / 3.0) for x, y in [(655, 135), (640, 175), (610, 225), (600, 260), (570, 290), (548, 330), (545, 360)]]
CRATER = (217.0, 222.0)                         # the peak, on ground no hero can walk (as in build_level_landcity.py)

att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
L = np.array(json.load(open(os.path.join(DIR, "landcity_base.json"))))


def S(i, j):
    cu, cv = min(int(i // 4), 63), min(int(j // 4), 63)
    a, b = i / 4.0 - cu, j / 4.0 - cv
    l00, l10, l01, l11 = L[cv, cu], L[cv, cu + 1], L[cv + 1, cu], L[cv + 1, cu + 1]
    return float(l00 + (l10 - l00) * a + (l11 - l10) * b) if a >= b else float(l00 + (l11 - l01) * a + (l01 - l00) * b)


def point(i, j, z):
    return ((i - 128.5) * 100.0, -(j - 128.5) * 100.0, z * 100.0)      # as build_landterrain.py, in cm


def near_flow(x, y):
    for (x0, y0), (x1, y1) in zip(FLOW, FLOW[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = min(1.0, max(0.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - x0 - t * dx, y - y0 - t * dy) <= 4.5:
            return True
    return False


def write(name, verts, faces):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons:
        if p.normal.z < 0:
            p.flip()
    mesh.materials.append(bpy.data.materials.new(f"M_{name}"))
    obj = bpy.data.objects.new(f"SM_landcity_{name}", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.scene.unit_settings.scale_length = 0.01
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, f"SM_landcity_{name}.fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"}, path_mode="COPY", embed_textures=False)
    print(f"[liquids] {name}: {len(faces)} faces")


# one quad per low tile, its corners on the smooth ground so neighbours meet
surfaces = {"Water": ([], []), "Lava": ([], [])}
for y, x in zip(*np.nonzero(att & 8)):
    x, y = int(x), int(y)
    verts, faces = surfaces["Lava" if near_flow(x + 0.5, y + 0.5) else "Water"]
    n = len(verts)
    verts += [point(i, j, S(i, j) - DEPTH) for i, j in ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1))]
    faces.append((n, n + 1, n + 2, n + 3))
verts, faces = surfaces["Lake"] = ([], [])       # the shallow lake: its surface a little under the shore
for y, x in zip(*np.nonzero(att & 16)):
    x, y = int(x), int(y)
    n = len(verts)
    verts += [point(i, j, S(i, j) - 0.1) for i, j in ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1))]
    faces.append((n, n + 1, n + 2, n + 3))
for name, (verts, faces) in surfaces.items():
    if faces:
        write(name, verts, faces)

# the crater: a rough cone of rock (material slot 0) around a lake of lava and three streams down its sides
rng = random.Random(3)
cx, cy = CRATER
base = S(cx, cy) + 4.0
SIDES = 20
rings = [(12.0, base), (8.0, base + 7.0), (5.0, base + 11.0), (3.6, base + 13.0), (2.8, base + 11.8)]
verts, faces, mats = [], [], []
jitter = [1.0 + rng.uniform(-0.1, 0.1) for _ in range(SIDES)]
for radius, z in rings:
    for k in range(SIDES):
        a = math.tau * k / SIDES
        verts.append(point(cx + radius * jitter[k] * math.cos(a), cy + radius * jitter[k] * math.sin(a), z))
for r in range(len(rings) - 1):
    for k in range(SIDES):
        a, b = r * SIDES + k, r * SIDES + (k + 1) % SIDES
        faces.append((a, b, b + SIDES, a + SIDES))
        mats.append(1 if r >= 1 and k in (13, 16) or r >= 2 and k == 3 else 0)
top = (len(rings) - 1) * SIDES
faces.append(tuple(range(top, top + SIDES)))
mats.append(1)

bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new("crater")
mesh.from_pydata(verts, [], faces)
mesh.materials.append(bpy.data.materials.new("M_CraterRock"))
mesh.materials.append(bpy.data.materials.new("M_CraterLava"))
for p, m in zip(mesh.polygons, mats):
    p.material_index = m
    p.use_smooth = False
mesh.update()
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)      # outwards
if sum(f.normal.z for f in bm.faces) < 0:              # an open cone: make sure they do not all point in
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("SM_landcity_Crater", mesh)
bpy.context.collection.objects.link(obj)
bpy.context.scene.unit_settings.scale_length = 0.01
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(filepath=os.path.join(DIR, "SM_landcity_Crater.fbx"), use_selection=True,
                         apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"}, path_mode="COPY", embed_textures=False)
print(f"[liquids] Crater: {len(faces)} faces")
