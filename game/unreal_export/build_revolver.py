r"""The rifle hero's revolver (second weapon) and its belt holster, as two static meshes, and the inventory picture.

Origin at the grip, barrel along +X, up +Z. Uses the gear palette (the hero's palette plus the two leather colours of
build_gear.py), so it wears the hero's M_Rifle_Gear material in Unreal.
Writes game/characters/rifle/gear/rifle_revolver.fbx, rifle_holster.fbx and images/rifle_offhand_g1.png.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_revolver.py
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_rifle_male as base

OUT = os.path.join(base.REPO, "game", "characters", "rifle", "gear")
base.OUT_DIR = OUT
base.PALETTE_PATH = os.path.join(OUT, "rifle_male_gear_palette.png")
base.PALETTE.append(("g0_leather", (118, 78, 48), 0))
base.PALETTE.append(("g0_trim", (64, 40, 26), 0))
LEATHER_G0, TRIM_G0 = len(base.PALETTE) - 2, len(base.PALETTE) - 1
ALONG_X = (0, math.radians(90), 0)


def box(name, loc, half, tilt=0.0):
    obj = base.add_part("cube", name, loc, half, rot=(0, math.radians(tilt), 0))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width, mod.segments = min(half) * 0.5, 1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def rod(name, x0, x1, z, radius, y=0.0):
    return base.add_part("cylinder", name, ((x0 + x1) / 2, y, z), (radius, radius, (x1 - x0) / 2), rot=ALONG_X,
                         radius=1.0, depth=2.0)


def revolver():
    parts = [(box("Grip", (-0.035, 0, -0.045), (0.028, 0.022, 0.062), 24), base.LEATHER, ""),
             (box("GripCap", (-0.062, 0, -0.105), (0.033, 0.025, 0.012), 24), base.GOLD, ""),
             (box("Frame", (0.035, 0, 0.03), (0.075, 0.02, 0.034)), base.STEEL, ""),
             (rod("Drum", 0.012, 0.095, 0.028, 0.047), base.TEAL, ""),
             (rod("DrumBandA", 0.012, 0.024, 0.028, 0.051), base.GOLD, ""),
             (rod("DrumBandB", 0.083, 0.095, 0.028, 0.051), base.GOLD, ""),
             (rod("Barrel", 0.095, 0.285, 0.052, 0.022), base.STEEL, ""),
             (rod("Under", 0.095, 0.25, 0.018, 0.012), base.STEEL, ""),
             (rod("Muzzle", 0.265, 0.29, 0.052, 0.029), base.GOLD, ""),
             (box("Sight", (0.255, 0, 0.082), (0.012, 0.006, 0.012)), base.GOLD, ""),
             (box("Hammer", (-0.05, 0, 0.068), (0.014, 0.01, 0.022), -30), base.GOLD, ""),
             (box("Trigger", (0.022, 0, -0.022), (0.006, 0.006, 0.02), 15), base.GOLD, ""),
             (base.add_part("torus", "Guard", (0.022, 0, -0.022), rot=(math.radians(90), 0, 0), major_radius=0.03,
                            minor_radius=0.006), base.GOLD, "")]
    for side, y in (("L", -0.046), ("R", 0.046)):
        parts.append((rod(f"Glow_{side}", 0.035, 0.07, 0.028, 0.008, y), base.GLOW, ""))
    return parts


def holster():
    return [(box("Pouch", (0.14, 0, 0.038), (0.095, 0.036, 0.047)), LEATHER_G0, ""),
            (box("PouchTip", (0.265, 0, 0.045), (0.035, 0.03, 0.035)), TRIM_G0, ""),
            (box("Lip", (0.05, 0, 0.038), (0.012, 0.042, 0.054)), TRIM_G0, ""),
            (box("Loop", (0.06, 0.04, 0.085), (0.022, 0.012, 0.04)), TRIM_G0, ""),
            (box("Stud", (0.15, -0.038, 0.038), (0.014, 0.006, 0.014)), base.GOLD, "")]


def export(parts, name):
    base.clear_scene()
    built = parts()
    mesh = base.join_parts(built)
    mesh.name = name
    mesh.data.materials[0].name = "M_rifle_male_gear"
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_UNITS", path_mode="COPY", embed_textures=False)
    print(f"[revolver] {name}: {base.triangles(mesh)} triangles")


def picture():
    """The revolver seen from the side, slanted, on a clear background."""
    base.clear_scene()
    for obj, colour, _ in revolver():
        _, rgb, _ = base.PALETTE[colour]
        mat = bpy.data.materials.new("c")
        mat.diffuse_color = [c / 255 for c in rgb] + [1]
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
    camera.type, camera.ortho_scale = "ORTHO", 0.43
    eye = bpy.data.objects.new("c", camera)
    scene.collection.objects.link(eye)
    scene.camera = eye
    aim = Vector((0.11, 0, -0.005))
    eye.location = aim + Vector((0.3, -2, 0.4))
    look = (aim - eye.location).to_track_quat("-Z", "Y")
    from mathutils import Quaternion
    eye.rotation_euler = (look @ Quaternion((0, 0, 1), math.radians(-32))).to_euler()
    scene.render.filepath = os.path.join(OUT, "images", "rifle_offhand_g1.png")
    bpy.ops.render.render(write_still=True)


export(revolver, "rifle_revolver")
export(holster, "rifle_holster")
picture()
