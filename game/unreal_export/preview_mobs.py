r"""Renders a contact sheet of mob models (front and three-quarter views) to game/characters/mobs/preview.png.

Run:  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/preview_mobs.py -- rock_troll cyclops ...
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mobs_common as mc  # noqa: E402

names = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.join(mc.MOBS_DIR, "preview")
os.makedirs(OUT, exist_ok=True)


def render(name, view, path):
    mc.base.clear_scene()
    bpy.ops.import_scene.fbx(filepath=os.path.join(mc.MOBS_DIR, name, f"{name}_LOD0.fbx"))
    for img in bpy.data.images:
        img.alpha_mode = "NONE"          # the palette's alpha marks glowing swatches for Unreal, not see-through ones
    objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    centre, size = (lo + hi) / 2, (hi - lo).length
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    scene.render.resolution_x, scene.render.resolution_y = 360, 460
    world = bpy.data.worlds.new("w")
    world.color = (0.55, 0.6, 0.66)
    scene.world = world
    cam_data = bpy.data.cameras.new("c")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = size * 0.92
    cam = bpy.data.objects.new("c", cam_data)
    scene.collection.objects.link(cam)
    yaw = math.radians(view)
    cam.location = centre + Vector((math.sin(yaw) * -size * 1.5, math.cos(yaw) * -size * 1.5, size * 0.15))
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


for n in names:
    render(n, 0, os.path.join(OUT, f"{n}_front.png"))
    render(n, 40, os.path.join(OUT, f"{n}_side.png"))
print("[preview] done")
