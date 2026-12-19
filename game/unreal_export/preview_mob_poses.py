r"""Renders a mob in poses of its clips: contact sheet row to game/characters/mobs/preview/<mob>_<clip>.png.

Run:  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/preview_mob_poses.py -- <mob> <clip> t1 t2 t3 ...
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_beasts as bb          # noqa: E402
import build_mob_anims as ba       # noqa: E402
import build_mobs as bm            # noqa: E402
import mob_clips as clips          # noqa: E402
import mobs_common as mc           # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
mob_name, clip_name, times = args[0], args[1], [float(a) for a in args[2:]]
table = {**clips.HUMANOID, **clips.BEAST}
clip = table[clip_name][0]
OUT = os.path.join(mc.MOBS_DIR, "preview")
os.makedirs(OUT, exist_ok=True)
for i, t in enumerate(times):
    mc.base.clear_scene()
    mob, arm = (bm.MOBS.get(mob_name) or bb.BEASTS[mob_name])()
    meshes = mc.prepare(mob, arm, mob_name)
    pose, offset = clip(t)
    ba.apply_pose(arm, pose, offset)
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    for img in bpy.data.images:
        img.alpha_mode = "NONE"
    for m in meshes[1:]:
        m.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = 420, 420
    world = bpy.data.worlds.new("w")
    world.color = (0.55, 0.6, 0.66)
    scene.world = world
    cam_data = bpy.data.cameras.new("c")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 4.2 if mob_name in bb.BEASTS else 3.4
    cam = bpy.data.objects.new("c", cam_data)
    scene.collection.objects.link(cam)
    cam.location = Vector((5.0, -0.2, 1.0 if mob_name in bb.BEASTS else 1.0))      # side view: the mob faces -Y, we look from +X
    cam.rotation_euler = (math.radians(90), 0, math.radians(90))
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, f"pose_{i}.png")
    bpy.ops.render.render(write_still=True)
print("[poses] done", len(times))
