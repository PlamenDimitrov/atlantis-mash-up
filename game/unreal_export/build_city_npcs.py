"""Run with Blender in background mode. Saves editable NPCs and their Unreal FBX exports."""
from pathlib import Path
from math import radians

import bpy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "game/characters/npc"
OUT.mkdir(parents=True, exist_ok=True)


def material(name, color, metallic=0, glow=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.43
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def part(name, kind, loc, size, mat, tilt=0):
    if kind == "box":
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    elif kind == "plate":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.5, location=loc)
    elif kind == "gem":
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.5, radius2=0, depth=1, location=loc)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.5, depth=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    obj.rotation_euler.y = radians(tilt)
    obj.data.materials.append(mat)
    if kind == "box":
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = obj.modifiers.new("Edge bevel", "BEVEL")
        bevel.width = min(size) * 0.14
        bevel.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def export(name):
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")))
    bpy.ops.export_scene.fbx(filepath=str(OUT / (name + ".fbx")), axis_forward="-Y", axis_up="Z",
                             apply_unit_scale=True, use_mesh_modifiers=True, add_leaf_bones=False)


def npc(keeper):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bronze = material("BrushedBronze", (0.54, 0.30, 0.09), 0.68)
    dark = material("PatinatedMetal", (0.065, 0.16, 0.18), 0.56)
    blue = material("HarborBlue", (0.025, 0.14, 0.31), 0.15)
    light = material("BeaconGlass", (0.025, 0.78, 0.95), 0.24, 1.4)
    stone = material("CarvedStone", (0.19, 0.29, 0.31), 0.10)
    skin = material("WeatheredSkin", (0.46, 0.24, 0.13))
    for sign in (-1, 1):
        x = sign * 0.20
        part("Boot", "box", (x, -0.07, 0.16), (0.30, 0.46, 0.32), dark)
        part("Leg", "plate", (x, 0, 0.53), (0.34, 0.38, 0.84), blue)
        part("Knee guard", "plate", (x, -0.18, 0.50), (0.31, 0.18, 0.35), bronze)
        part("Shoulder", "plate", (sign * 0.43, 0, 1.54), (0.45, 0.58, 0.37), bronze, sign * 20)
        part("Arm", "plate", (sign * 0.51, 0, 1.25), (0.26, 0.31, 0.62), dark)
        part("Bracer", "box", (sign * 0.54, -0.075, 1.12), (0.26, 0.30, 0.28), bronze, sign * 8)
        part("Hand", "plate", (sign * 0.55, -0.10, 0.97), (0.20, 0.24, 0.25), bronze if keeper else skin)
        part("Eye", "box", (sign * 0.083, -0.179, 1.83), (0.09, 0.034, 0.028), light if keeper else dark)
        for i in range(3):
            part("Armor trim", "box", (sign * 0.20, -0.235, 1.19 + i * 0.105), (0.28, 0.06, 0.048), bronze, sign * 15)
    part("Torso", "plate", (0, 0, 1.29), (0.85, 0.55, 0.79), dark if keeper else blue)
    part("Belt", "box", (0, 0, 0.96), (0.68, 0.41, 0.15), bronze)
    part("Buckle", "box", (0, -0.22, 0.96), (0.22, 0.06, 0.14), dark)
    part("Helmet" if keeper else "Head", "plate", (0, 0, 1.81), (0.40, 0.39, 0.46), bronze if keeper else skin)
    part("Crest", "gem", (0, -0.09, 2.035), (0.23, 0.26, 0.32), bronze)
    part("Gorget", "box", (0, 0, 1.61), (0.46, 0.37, 0.13), bronze)
    part("Chest emblem", "plate", (0, -0.28, 1.35), (0.30, 0.18, 0.36), light)
    if keeper:
        part("Vault counter", "box", (0, -0.57, 0.42), (1.66, 0.53, 0.80), stone)
        part("Countertop", "box", (0, -0.57, 0.85), (1.78, 0.68, 0.15), dark)
        part("Lockplate", "box", (0, -0.861, 0.48), (0.27, 0.08, 0.31), bronze)
        part("Seal", "plate", (0, -0.913, 0.49), (0.12, 0.05, 0.15), light)
        for x in (-0.62, 0.62):
            part("Counter inlay", "box", (x, -0.854, 0.43), (0.09, 0.06, 0.64), bronze)
    else:
        part("Mantle", "box", (0, 0.25, 0.91), (0.69, 0.11, 1.18), blue)
        part("Trident shaft", "rod", (0.64, -0.18, 1.13), (0.067, 0.067, 2.26), bronze)
        part("Trident crown", "box", (0.64, -0.18, 2.23), (0.39, 0.06, 0.07), bronze)
        for dx in (-0.17, 0, 0.17):
            part("Trident prong", "gem", (0.64 + dx, -0.18, 2.43), (0.125, 0.09, 0.45), light)
    export("SM_VaultKeeper" if keeper else "SM_CommanderKaelen")


npc(True)
npc(False)
