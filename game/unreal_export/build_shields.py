r"""The second-hand shield of the mage, medic or warrior: a static mesh in the hero's gear colours and its item picture.

Origin at the shield's middle, its face towards +X, up +Z. HeroGear.cpp hangs it on the left forearm.
Writes game/characters/<hero>/gear/<hero>_shield.fbx and images/<hero>_offhand_g1.png.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_shields.py -- warrior
"""
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_gear as gear

base, HERO = gear.base, gear.HERO
FLAT = (0, math.radians(90), 0)


def plate(name, outline, x0, x1):
    """A flat piece: the outline (y, z) pushed from x0 to x1."""
    n = len(outline)
    verts = [(x, y, z) for x in (x0, x1) for y, z in outline]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    obj = gear.raw(name, verts, faces)
    for polygon in obj.data.polygons:
        polygon.use_smooth = False
    return obj


def disc(name, x, radius, half_depth, y=0.0, z=0.0):
    return base.add_part("cylinder", name, (x, y, z), (radius, radius, half_depth), rot=FLAT, radius=1.0, depth=2.0)


def ring(name, x, major, minor, scale=(1, 1, 1)):
    return base.add_part("torus", name, (x, 0, 0), scale, rot=FLAT, major_radius=major, minor_radius=minor)


def ball(name, loc, half):
    return base.add_part("sphere", name, loc, half)


def shield():
    c = gear.colour
    if HERO == "warrior":       # a big round bronze shield
        parts = [(disc("Face", 0, 0.25, 0.018), c("bronze")), (disc("Inner", 0.02, 0.17, 0.008), c("teal")),
                 (ring("Rim", 0.012, 0.25, 0.022), c("gold")), (ring("Band", 0.028, 0.17, 0.010), c("gold")),
                 (ball("Boss", (0.035, 0, 0), (0.04, 0.07, 0.07)), c("gold")), (ball("Gem", (0.075, 0, 0), (0.014, 0.028, 0.028)), c("glow"))]
        parts += [(ball(f"Stud{i}", (0.03, 0.21 * math.cos(a), 0.21 * math.sin(a)), (0.012, 0.018, 0.018)), c("steel"))
                  for i, a in enumerate(math.tau * k / 8 for k in range(8))]
    elif HERO == "medic":       # a green kite with a glowing cross
        edge = [(-0.16, 0.17), (-0.08, 0.21), (0.08, 0.21), (0.16, 0.17), (0.14, -0.02), (0.0, -0.25), (-0.14, -0.02)]
        parts = [(plate("Rim", edge, -0.018, 0.012), c("gold")),
                 (plate("Face", [(y * 0.82, z * 0.82 + 0.004) for y, z in edge], -0.01, 0.024), c("green")),
                 (plate("CrossV", [(-0.026, -0.09), (0.026, -0.09), (0.026, 0.12), (-0.026, 0.12)], 0.02, 0.036), c("glow")),
                 (plate("CrossH", [(-0.09, 0.02), (0.09, 0.02), (0.09, 0.07), (-0.09, 0.07)], 0.022, 0.038), c("glow"))]
    else:                       # the mage: a round ward of water and gold with a crystal
        parts = [(disc("Face", 0, 0.18, 0.012), c("blue")), (disc("Inner", 0.016, 0.11, 0.006), c("aqua")),
                 (ring("Rim", 0.006, 0.18, 0.016), c("gold")), (ring("Band", 0.022, 0.11, 0.007), c("gold")),
                 (ball("Gem", (0.035, 0, 0), (0.028, 0.05, 0.072)), c("glow"))]
        for i in range(4):
            a = math.tau * i / 4 + math.pi / 2
            y, z = math.cos(a), math.sin(a)
            tip = [(y * 0.17 - z * 0.035, z * 0.17 + y * 0.035), (y * 0.27, z * 0.27), (y * 0.17 + z * 0.035, z * 0.17 - y * 0.035)]
            parts.append((plate(f"Point{i}", tip, -0.01, 0.014), c("gold")))
    return [(obj, col, "") for obj, col in parts]


def export():
    base.clear_scene()
    mesh = base.join_parts(shield())
    mesh.name = f"{HERO}_shield"
    mesh.data.materials[0].name = f"M_{gear.NAME}_gear"
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(gear.OUT_DIR, f"{HERO}_shield.fbx"), use_selection=True, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_UNITS", path_mode="COPY", embed_textures=False)
    print(f"[shield] {HERO}: {base.triangles(mesh)} triangles")


def picture():
    base.clear_scene()
    for obj, colour, _ in shield():
        mat = bpy.data.materials.new("c")
        mat.diffuse_color = [v / 255 for v in base.PALETTE[colour][1]] + [1]
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_object_outline = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.render.film_transparent = True
    camera = bpy.data.cameras.new("c")
    camera.type, camera.ortho_scale = "ORTHO", 0.62
    eye = bpy.data.objects.new("c", camera)
    scene.collection.objects.link(eye)
    scene.camera = eye
    eye.location = Vector((2, -0.7, 0.35))
    eye.rotation_euler = (-eye.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(gear.OUT_DIR, "images", f"{HERO}_offhand_g1.png")
    bpy.ops.render.render(write_still=True)


export()
picture()
