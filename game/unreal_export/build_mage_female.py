r"""Builds the female mage from primitives, with a simple root armature, then saves the
.blend and exports LOD0, LOD1 and LOD2 FBX files into game/characters/mage/.

Units: 1 Blender unit = 1 metre. The FBX export uses FBX_SCALE_UNITS, so Unreal gets 1 unit = 1 cm.
Front of the character faces -Y (Blender convention).

Run from the repository root:

  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_mage_female.py

Materials: two slots only, to match the 1-2 materials budget in CLAUDE.md.
  - Skin: very light skin.
  - Outfit: hair, green robe, gold armour, leather, cape, staff and orb.
"""
import math
import os

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(REPO, "game", "characters", "mage")
BLEND_PATH = os.path.join(OUT_DIR, "mage_female.blend")

SKIN = (0.93, 0.80, 0.72, 1.0)     # very light skin
OUTFIT = (0.12, 0.42, 0.30, 1.0)   # green robe base colour; gold, leather and hair share this slot


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, rgba):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def add_part(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), **kwargs):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=loc, rotation=rot, **kwargs)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, location=loc, rotation=rot, **kwargs)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=12, location=loc, rotation=rot, **kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=16, minor_segments=6, location=loc, rotation=rot, **kwargs)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    return obj


def build_parts():
    """Returns a list of (object, material_index) for the whole character."""
    parts = []

    def add(obj, mat):
        parts.append((obj, mat))

    # Skin: head, neck, arms, legs
    add(add_part("sphere", "Head", (0, 0, 1.52), (0.105, 0.11, 0.125)), 0)
    add(add_part("cylinder", "Neck", (0, 0, 1.36), (0.045, 0.045, 0.09), radius=1.0, depth=1.0), 0)
    for side, x in (("L", -1), ("R", 1)):
        add(add_part("cylinder", f"UpperArm_{side}", (x * 0.27, 0, 1.13), (0.05, 0.05, 0.30), rot=(0, math.radians(x * 12), 0), radius=1.0, depth=1.0), 0)
        add(add_part("cylinder", f"Forearm_{side}", (x * 0.31, -0.02, 0.86), (0.04, 0.04, 0.26), rot=(0, math.radians(x * 8), 0), radius=1.0, depth=1.0), 0)
        add(add_part("sphere", f"Hand_{side}", (x * 0.32, -0.03, 0.70), (0.045, 0.035, 0.07)), 0)
        add(add_part("cylinder", f"Thigh_{side}", (x * 0.11, 0, 0.66), (0.085, 0.085, 0.34), radius=1.0, depth=1.0), 0)

    # Outfit: torso, skirt, belt, gold armour, sleeves, boots, cape, hair, tiara, staff
    add(add_part("cube", "Bodice", (0, 0, 1.17), (0.15, 0.10, 0.17)), 1)
    add(add_part("cube", "ChestArmour", (0, -0.11, 1.21), (0.11, 0.02, 0.10)), 1)
    add(add_part("cylinder", "Waist", (0, 0, 0.92), (0.14, 0.11, 0.07), radius=1.0, depth=1.0), 1)
    add(add_part("cone", "Skirt", (0, 0, 0.62), (1, 1, 1), radius1=0.40, radius2=0.20, depth=0.60), 1)
    add(add_part("torus", "Belt", (0, 0, 0.90), (1, 1, 1), major_radius=0.17, minor_radius=0.02), 1)
    for side, x in (("L", -1), ("R", 1)):
        add(add_part("sphere", f"Pauldron_{side}", (x * 0.27, 0, 1.30), (0.12, 0.10, 0.07)), 1)
        add(add_part("cone", f"Sleeve_{side}", (x * 0.30, 0.0, 0.95), (1, 1, 1), radius1=0.13, radius2=0.07, depth=0.55), 1)
        add(add_part("cylinder", f"Boot_{side}", (x * 0.11, 0, 0.27), (0.095, 0.095, 0.55), radius=1.0, depth=1.0), 1)
        add(add_part("sphere", f"BootToe_{side}", (x * 0.11, -0.07, 0.04), (0.10, 0.16, 0.06)), 1)
    add(add_part("cube", "Cape", (0, 0.13, 1.00), (0.24, 0.01, 0.60)), 1)
    add(add_part("sphere", "HairCap", (0, 0.01, 1.58), (0.12, 0.12, 0.11)), 1)
    add(add_part("cube", "HairBack", (0, 0.07, 1.42), (0.11, 0.05, 0.22)), 1)
    add(add_part("torus", "Tiara", (0, -0.01, 1.66), (1, 1, 1), major_radius=0.11, minor_radius=0.012), 1)
    add(add_part("cylinder", "Staff", (-0.50, -0.02, 1.00), (0.013, 0.013, 2.10), rot=(math.radians(4), 0, 0), radius=1.0, depth=1.0), 1)
    add(add_part("sphere", "StaffOrb", (-0.52, -0.03, 2.14), (0.075, 0.075, 0.075)), 1)
    return parts


def join_and_clean(parts):
    """Applies transforms, joins everything into one mesh, and assigns the two material slots."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = "MageFemale"

    skin = make_material("M_Mage_Skin", SKIN)
    outfit = make_material("M_Mage_Outfit", OUTFIT)
    body.data.materials.clear()
    body.data.materials.append(skin)
    body.data.materials.append(outfit)

    return body


def assign_material_indices(parts):
    """Set each part's faces to its material slot before joining, so the joined mesh keeps the slots."""
    for obj, mat_index in parts:
        for poly in obj.data.polygons:
            poly.material_index = mat_index


def add_root_armature():
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = "MageFemale_Armature"
    arm.data.name = "MageFemale_Armature"
    bpy.ops.object.mode_set(mode="EDIT")
    arm.data.edit_bones.active = arm.data.edit_bones[0]
    root = arm.data.edit_bones[0]
    root.name = "root"
    root.head = (0, 0, 0)
    root.tail = (0, 0, 0.2)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def decimate_copy(body, ratio, name):
    """Copy of the body mesh with its faces reduced to `ratio`. Runs before the rig is added."""
    copy = body.copy()
    copy.data = body.data.copy()
    copy.name = name
    bpy.context.collection.objects.link(copy)
    mod = copy.modifiers.new(name="Decimate", type="DECIMATE")
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = copy
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return copy


def rig(mesh, arm):
    """All vertices follow the root bone at full weight, then parent to the armature."""
    group = mesh.vertex_groups.new(name="root")
    group.add([v.index for v in mesh.data.vertices], 1.0, "REPLACE")
    mod = mesh.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm
    mesh.parent = arm


def triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def export_lod(arm, mesh, path):
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        apply_scale_options="FBX_SCALE_UNITS",
        bake_space_transform=False,
        object_types={"MESH", "ARMATURE"},
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        path_mode="COPY",
        embed_textures=False,
    )


def main():
    clear_scene()
    parts = build_parts()
    assign_material_indices(parts)
    body = join_and_clean(parts)
    lod0 = body
    lod1 = decimate_copy(body, 0.50, "MageFemale_LOD1")
    lod2 = decimate_copy(body, 0.25, "MageFemale_LOD2")
    lod0.name = "MageFemale_LOD0"
    arm = add_root_armature()
    for mesh in (lod0, lod1, lod2):
        rig(mesh, arm)

    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    for mesh, lod in ((lod0, 0), (lod1, 1), (lod2, 2)):
        export_lod(arm, mesh, os.path.join(OUT_DIR, f"mage_female_LOD{lod}.fbx"))
        print(f"[mage] LOD{lod}: {triangles(mesh)} triangles, materials={[m.name for m in mesh.data.materials]}")
    print(f"[mage] saved {BLEND_PATH}")


main()
