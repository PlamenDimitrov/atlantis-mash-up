r"""Builds the male Rifle hero from primitives with a humanoid armature (v2, from the new reference images),
saves the .blend, and exports:

  game/characters/rifle/rifle_male_LOD{0,1,2}.fbx       mesh in the idle hold pose, with the armature
  game/characters/rifle/rifle_male_idle_mesh.fbx        mesh + looping idle clip (for the editor import)
  game/characters/rifle/rifle_male_run_mesh.fbx         mesh + looping run clip
  game/characters/rifle/rifle_male_aim_mesh.fbx         mesh + aim pose clip (rifle raised to the shoulder)
  game/characters/rifle/rifle_male_{idle,run,aim}.fbx   armature + clip only

Reference (images 5 and 6): armoured warrior with a horned helmet and glowing visor, big shoulder plates,
a teal armour set with gold trim, a long cape, a backpack with energy cells, and a long energy rifle.

Units: 1 Blender unit = 1 metre. FBX export uses FBX_SCALE_UNITS (1 unit = 1 cm in Unreal).
Front of the character faces -Y. Height about 1.9 m.

Bones: root, spine, head, upper_arm_L/R, forearm_L/R, thigh_L/R, calf_L/R.
Each part is bound rigidly to one bone (all vertices weight 1.0). The rifle is bound to its own bone "rifle"
(child of spine), which each clip points: beside the leg (idle), across the back (run), forward (aim).

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_rifle_male.py

Materials: one slot; colours come from rifle_male_palette.png, written by this script.
"""
import math
import os

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(REPO, "game", "characters", "rifle")
BLEND_PATH = os.path.join(OUT_DIR, "rifle_male.blend")

SKIN = (0.62, 0.42, 0.30, 1.0)
OUTFIT = (0.12, 0.40, 0.48, 1.0)   # teal armour; gold trim and energy glow share this slot

RUN_FRAMES = 24
IDLE_FRAMES = 48
LOD2_RATIO = 0.20                  # LOD2 about 20% of LOD0 triangles
LOD2_MAX_TRIS = 640                # crowd cap for one hero


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, rgba):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


PRIMITIVE_DETAIL = 1


def add_part(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), **kwargs):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12 * PRIMITIVE_DETAIL, ring_count=8 * PRIMITIVE_DETAIL, location=loc, rotation=rot, **kwargs)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, location=loc, rotation=rot, **kwargs)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=10, location=loc, rotation=rot, **kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=16 * PRIMITIVE_DETAIL, minor_segments=6 + 2 * (PRIMITIVE_DETAIL - 1), location=loc, rotation=rot, **kwargs)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    return obj


def cyl(name, a, b, radius):
    """Cylinder from point a to point b."""
    ax, ay, az = a
    bx, by, bz = b
    dx, dy, dz = bx - ax, by - ay, bz - az
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    cx, cy, cz = (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2
    vx, vy, vz = dx / length, dy / length, dz / length
    pitch = math.acos(max(-1.0, min(1.0, vz)))
    yaw = math.atan2(vy, vx) if (vx or vy) else 0.0
    return add_part("cylinder", name, (cx, cy, cz), (radius, radius, length / 2.0),
                    rot=(0, pitch, yaw), radius=1.0, depth=2.0)


# Palette swatches. Every face's UVs sit in one swatch of a small texture, so the whole hero uses a
# single material. Swatches with alpha 255 glow in Unreal.
PALETTE = [
    ("teal", (30, 100, 128), 0), ("teal_dark", (20, 62, 86), 0), ("gold", (205, 156, 52), 0),
    ("glow", (90, 215, 255), 255), ("leather", (96, 58, 34), 0), ("skin", (214, 150, 112), 0),
    ("beard", (112, 66, 36), 0), ("steel", (54, 62, 74), 0), ("eye_white", (236, 232, 220), 0),
    ("iris", (34, 24, 20), 0),
]
TEAL, TEAL_DARK, GOLD, GLOW, LEATHER, SKIN_C, BEARD_C, STEEL, EYE_WHITE, IRIS = range(len(PALETTE))
PALETTE_PATH = os.path.join(OUT_DIR, "rifle_male_palette.png")


def write_palette():
    import struct
    import zlib
    cell, height = 8, 8
    row = b"".join(bytes((*rgb, a)) * cell for _, rgb, a in PALETTE)
    raw = (b"\x00" + row) * height

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    head = struct.pack(">IIBBBBB", cell * len(PALETTE), height, 8, 6, 0, 0, 0)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(PALETTE_PATH, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw))
                 + chunk(b"IEND", b""))


def mesh_part(name, verts, faces, thickness):
    """A custom flat or curved sheet, given a thickness so both sides render."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 0.0
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def bolt(name, centre, size, thickness=0.012):
    """Lightning emblem facing forward (-Y)."""
    pts = [(0.15, 1.0), (-0.45, -0.05), (-0.05, -0.05), (-0.2, -1.0), (0.45, 0.15), (0.05, 0.15)]
    cx, cy, cz = centre
    verts = [(cx + x * size * 0.8, cy, cz + z * size) for x, z in pts]
    return mesh_part(name, verts, [tuple(range(len(pts)))], thickness)


def build_parts():
    """Returns a list of (object, palette_index, bone_name)."""
    parts = []

    def add(obj, colour, bone):
        parts.append((obj, colour, bone))
        return obj

    def box(name, loc, half, colour, bone, rot=(0, 0, 0), bevel=0.012):
        obj = add_part("cube", name, loc, half, rot=rot)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        if bevel:
            mod = obj.modifiers.new("Bevel", "BEVEL")
            mod.width = min(bevel, min(half) * 0.6)
            mod.segments = 1
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return add(obj, colour, bone)

    def ball(name, loc, half, colour, bone):
        return add(add_part("sphere", name, loc, half), colour, bone)

    def tube(name, a, b, radius, colour, bone):
        return add(cyl(name, a, b, radius), colour, bone)

    def ring(name, loc, major, minor, colour, bone, rot=(0, 0, 0), scale=(1, 1, 1)):
        return add(add_part("torus", name, loc, scale, rot=rot, major_radius=major, minor_radius=minor),
                   colour, bone)

    def spike(name, loc, radius, depth, colour, bone, rot=(0, 0, 0), scale=(1, 1, 1)):
        return add(add_part("cone", name, loc, scale, rot=rot, radius1=radius, radius2=0.0, depth=depth),
                   colour, bone)

    # ---- Head: face, beard, winged helmet, goggles ----
    ball("Head", (0, 0, 1.60), (0.112, 0.118, 0.125), SKIN_C, "head")
    ball("Hair", (0, 0.03, 1.645), (0.122, 0.115, 0.095), BEARD_C, "head")   # behind the face, inside the helmet
    for side, x in (("L", -1), ("R", 1)):
        ball(f"EyeWhite_{side}", (x * 0.044, -0.107, 1.618), (0.027, 0.014, 0.018), EYE_WHITE, "head")
        ball(f"Iris_{side}", (x * 0.042, -0.119, 1.617), (0.013, 0.007, 0.014), IRIS, "head")
        add(add_part("sphere", f"EyeBrow_{side}", (x * 0.048, -0.114, 1.645), (0.036, 0.016, 0.01),
                     rot=(0, -x * math.radians(12), 0)), BEARD_C, "head")   # frowning a little
        ball(f"Cheek_{side}", (x * 0.062, -0.07, 1.575), (0.042, 0.042, 0.034), SKIN_C, "head")
        ball(f"Ear_{side}", (x * 0.112, 0.0, 1.60), (0.018, 0.028, 0.038), SKIN_C, "head")
    ball("Nose", (0, -0.125, 1.585), (0.032, 0.035, 0.035), SKIN_C, "head")
    ball("Beard", (0, -0.085, 1.50), (0.12, 0.075, 0.10), BEARD_C, "head")
    spike("BeardTip", (0, -0.125, 1.40), 0.085, 0.20, BEARD_C, "head", rot=(math.radians(180), 0, 0),
          scale=(1, 0.6, 1))
    for side, x in (("L", -1), ("R", 1)):
        tube(f"Mustache_{side}", (0, -0.135, 1.555), (x * 0.09, -0.11, 1.49), 0.022, BEARD_C, "head")
        tube(f"Braid_{side}", (x * 0.055, -0.14, 1.47), (x * 0.075, -0.17, 1.34), 0.022, BEARD_C, "head")
        ring(f"BraidRing_{side}", (x * 0.073, -0.167, 1.355), 0.022, 0.008, GOLD, "head")
    ball("Helmet", (0, 0.015, 1.70), (0.14, 0.15, 0.115), TEAL, "head")
    ring("HelmetBrim", (0, 0.005, 1.675), 0.133, 0.016, GOLD, "head", scale=(1, 1.08, 1))
    box("HelmetCrest", (0, 0.01, 1.81), (0.016, 0.11, 0.022), GOLD, "head")
    box("BrowPlate", (0, -0.142, 1.715), (0.028, 0.014, 0.05), GOLD, "head")
    for side, x in (("L", -1), ("R", 1)):
        ring(f"GoggleRim_{side}", (x * 0.052, -0.126, 1.708), 0.034, 0.011, GOLD, "head",
             rot=(math.radians(90), 0, 0))
        ball(f"Goggle_{side}", (x * 0.052, -0.123, 1.708), (0.032, 0.014, 0.032), GLOW, "head")
        ball(f"WingRoot_{side}", (x * 0.14, 0.0, 1.71), (0.025, 0.045, 0.045), GOLD, "head")
        for i, (length, lean, z) in enumerate(((0.24, 18, 1.80), (0.19, 42, 1.75), (0.14, 66, 1.71))):
            a = math.radians(lean)
            box(f"Feather{i}_{side}", (x * (0.148 + math.sin(a) * length * 0.45), 0.03 + i * 0.025, z),
                (0.024, 0.008, length / 2.0), GOLD, "head", rot=(0, x * a, 0), bevel=0.008)

    # ---- Torso: breastplate, emblem, collar, belt, tabard ----
    box("Chest", (0, 0, 1.24), (0.22, 0.145, 0.18), TEAL, "spine", bevel=0.05)
    box("Waist", (0, 0, 1.04), (0.17, 0.115, 0.09), LEATHER, "spine", bevel=0.03)
    box("ChestTrimTop", (0, -0.148, 1.37), (0.16, 0.012, 0.018), GOLD, "spine")
    box("ChestTrimLow", (0, -0.148, 1.11), (0.16, 0.012, 0.018), GOLD, "spine")
    for x in (-0.15, 0.15):
        box(f"ChestTrim_{x}", (x, -0.148, 1.24), (0.016, 0.012, 0.13), GOLD, "spine")
    add(bolt("ChestBolt", (0, -0.162, 1.24), 0.095), GLOW, "spine")
    ring("Collar", (0, 0.0, 1.43), 0.125, 0.038, TEAL_DARK, "spine")
    ring("Gorget", (0, -0.01, 1.405), 0.15, 0.018, GOLD, "spine")
    add(add_part("cone", "Skirt", (0, 0, 0.83), (1, 0.8, 1), radius1=0.29, radius2=0.19, depth=0.28),
        TEAL, "spine")
    ring("SkirtHem", (0, 0, 0.695), 0.287, 0.016, GOLD, "spine", scale=(1, 0.8, 1))
    ring("Belt", (0, 0, 0.965), 0.18, 0.032, LEATHER, "spine", scale=(1, 0.75, 1))
    box("Buckle", (0, -0.165, 0.965), (0.055, 0.018, 0.048), GOLD, "spine")
    ball("BuckleGem", (0, -0.185, 0.965), (0.024, 0.012, 0.024), GLOW, "spine")
    box("Tabard", (0, -0.215, 0.79), (0.075, 0.012, 0.16), TEAL_DARK, "spine", rot=(math.radians(-13), 0, 0))
    add(bolt("TabardBolt", (0, -0.238, 0.79), 0.085), GLOW, "spine")
    for x in (-0.085, 0.085):
        box(f"TabardTrim_{x}", (x, -0.22, 0.79), (0.012, 0.014, 0.165), GOLD, "spine",
            rot=(math.radians(-13), 0, 0))
    for side, x in (("L", -1), ("R", 1)):
        box(f"Pouch_{side}", (x * 0.155, -0.14, 0.93), (0.045, 0.035, 0.055), LEATHER, "spine")
        box(f"PouchClasp_{side}", (x * 0.155, -0.178, 0.955), (0.014, 0.008, 0.014), GOLD, "spine")

    # ---- Cape (curved sheet with a gold hem) and power pack ----
    rows = ((1.45, 0.19, 0.150), (1.20, 0.26, 0.185), (0.90, 0.31, 0.215), (0.62, 0.35, 0.255),
            (0.42, 0.37, 0.290))
    cols = (-1.0, -0.5, 0.0, 0.5, 1.0)
    verts = [(c * w, y - 0.055 * c * c, z) for z, w, y in rows for c in cols]
    n = len(cols)
    faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i)
             for r in range(len(rows) - 1) for i in range(n - 1)]
    add(mesh_part("Cape", verts, faces, 0.018), TEAL_DARK, "spine")
    z, w, y = rows[-1]
    for i in range(n - 1):
        tube(f"CapeHem{i}", (cols[i] * w, y - 0.055 * cols[i] ** 2, z),
             (cols[i + 1] * w, y - 0.055 * cols[i + 1] ** 2, z), 0.016, GOLD, "spine")
    box("Backpack", (0, 0.185, 1.28), (0.12, 0.055, 0.14), STEEL, "spine", bevel=0.025)
    for side, x in (("L", -1), ("R", 1)):
        tube(f"EnergyCell_{side}", (x * 0.075, 0.245, 1.16), (x * 0.075, 0.245, 1.38), 0.03, GLOW, "spine")
        ring(f"CellCapTop_{side}", (x * 0.075, 0.245, 1.38), 0.028, 0.012, GOLD, "spine")
        ring(f"CellCapLow_{side}", (x * 0.075, 0.245, 1.16), 0.028, 0.012, GOLD, "spine")

    # ---- Arms and legs ----
    for side, x in (("L", -1), ("R", 1)):
        ua_top, ua_bot, fa_bot = (x * 0.22, 0.0, 1.31), (x * 0.13, -0.10, 1.12), (x * 0.13, -0.28, 1.10)
        ball(f"Pauldron_{side}", (x * 0.265, 0, 1.415), (0.155, 0.15, 0.11), TEAL, "spine")
        ring(f"PauldronRim_{side}", (x * 0.278, 0, 1.385), 0.145, 0.017, GOLD, "spine",
             rot=(0, math.radians(x * 18), 0))
        ball(f"PauldronTop_{side}", (x * 0.265, 0, 1.522), (0.06, 0.06, 0.022), GOLD, "spine")
        ball(f"PauldronGem_{side}", (x * 0.29, -0.142, 1.43), (0.032, 0.016, 0.032), GLOW, "spine")
        tube(f"UpperArm_{side}", ua_top, ua_bot, 0.078, TEAL_DARK, f"upper_arm_{side}")
        tube(f"Forearm_{side}", ua_bot, fa_bot, 0.066, LEATHER, f"forearm_{side}")
        tube(f"Bracer_{side}", (x * 0.13, -0.135, 1.116), (x * 0.13, -0.265, 1.101), 0.086, TEAL, f"forearm_{side}")
        for k, y in enumerate((-0.14, -0.26)):
            ring(f"BracerRim{k}_{side}", (x * 0.13, y, 1.108), 0.086, 0.012, GOLD, f"forearm_{side}",
                 rot=(math.radians(90), 0, 0))
        box(f"Hand_{side}", (x * 0.13, -0.318, 1.098), (0.055, 0.048, 0.06), LEATHER, f"forearm_{side}", bevel=0.025)
        tube(f"Thigh_{side}", (x * 0.12, 0.0, 0.88), (x * 0.12, 0.0, 0.46), 0.098, LEATHER, f"thigh_{side}")
        ball(f"Knee_{side}", (x * 0.12, -0.095, 0.46), (0.068, 0.045, 0.072), GOLD, f"calf_{side}")
        tube(f"Calf_{side}", (x * 0.12, 0.0, 0.46), (x * 0.12, 0.0, 0.10), 0.095, STEEL, f"calf_{side}")
        add(add_part("cone", f"Greave_{side}", (x * 0.12, -0.008, 0.29), (1, 1, 1), radius1=0.105,
                     radius2=0.128, depth=0.28), TEAL, f"calf_{side}")
        ring(f"GreaveTop_{side}", (x * 0.12, -0.008, 0.43), 0.122, 0.015, GOLD, f"calf_{side}")
        ring(f"GreaveLow_{side}", (x * 0.12, -0.008, 0.155), 0.106, 0.015, GOLD, f"calf_{side}")
        add(bolt(f"GreaveBolt_{side}", (x * 0.12, -0.128, 0.29), 0.075), GLOW, f"calf_{side}")
        box(f"Boot_{side}", (x * 0.12, -0.045, 0.085), (0.11, 0.165, 0.075), LEATHER, f"calf_{side}", bevel=0.04)
        box(f"ToeCap_{side}", (x * 0.12, -0.185, 0.07), (0.092, 0.04, 0.052), GOLD, f"calf_{side}", bevel=0.02)

    # ---- Energy rifle along -Y at chest height, bound to its own bone ----
    r = "rifle"
    box("RifleStock", (0.0, 0.11, 1.075), (0.032, 0.085, 0.085), TEAL_DARK, r, bevel=0.025)
    box("RifleButt", (0.0, 0.205, 1.07), (0.038, 0.018, 0.098), GOLD, r)
    box("RifleNeck", (0.0, 0.005, 1.10), (0.028, 0.05, 0.035), LEATHER, r)
    box("RifleReceiver", (0.0, -0.17, 1.10), (0.048, 0.13, 0.07), TEAL, r, bevel=0.02)
    box("RifleTopPlate", (0.0, -0.17, 1.175), (0.035, 0.12, 0.012), GOLD, r)
    for x in (-0.052, 0.052):
        box(f"RifleInlay_{x}", (x, -0.17, 1.10), (0.008, 0.10, 0.016), GLOW, r, bevel=0.0)
    box("RifleGrip", (0.0, -0.06, 1.01), (0.022, 0.028, 0.065), LEATHER, r, rot=(math.radians(18), 0, 0))
    box("RifleMag", (0.0, -0.20, 0.99), (0.028, 0.045, 0.05), GLOW, r)
    box("RifleForeGrip", (0.0, -0.40, 1.075), (0.038, 0.10, 0.036), LEATHER, r, bevel=0.018)
    tube("RifleBarrel", (0.0, -0.30, 1.10), (0.0, -0.98, 1.10), 0.026, STEEL, r)
    for z in (1.142, 1.058):
        box(f"RifleRail_{z}", (0.0, -0.69, z), (0.016, 0.30, 0.012), GOLD, r, bevel=0.006)
    for k, y in enumerate((-0.54, -0.67, -0.80)):
        ring(f"RifleCoil{k}", (0.0, y, 1.10), 0.042, 0.017, GLOW, r, rot=(math.radians(90), 0, 0))
    box("RifleMuzzle", (0.0, -0.995, 1.10), (0.042, 0.03, 0.072), GOLD, r)
    for z, tilt in ((1.165, 8), (1.035, -8)):
        box(f"RifleProng_{z}", (0.0, -1.10, z), (0.014, 0.095, 0.014), GOLD, r, rot=(math.radians(tilt), 0, 0))
    ball("RifleMuzzleGlow", (0.0, -1.07, 1.10), (0.045, 0.06, 0.045), GLOW, r)
    for k, z in enumerate((1.135, 1.065, 1.125)):
        tube(f"RifleArc{k}", (0.0, -1.09 - 0.045 * k, z), (0.0, -1.135 - 0.045 * k, 2.20 - z), 0.008, GLOW, r)
    tube("RifleScope", (0.0, -0.05, 1.235), (0.0, -0.33, 1.235), 0.036, TEAL, r)
    for y in (-0.05, -0.33):
        ring(f"ScopeRim_{y}", (0.0, y, 1.235), 0.04, 0.012, GOLD, r, rot=(math.radians(90), 0, 0))
        ball(f"ScopeLens_{y}", (0.0, y, 1.235), (0.03, 0.012, 0.03), GLOW, r)
    for y in (-0.11, -0.27):
        box(f"ScopeMount_{y}", (0.0, y, 1.19), (0.014, 0.016, 0.022), STEEL, r, bevel=0.0)
    for side, x in (("L", -1), ("R", 1)):
        tube(f"RifleBipod{side}", (x * 0.02, -0.62, 1.06), (x * 0.075, -0.64, 0.93), 0.011, STEEL, r)
    return parts


def build_armature():
    """Humanoid armature. Bones are defined by head and tail positions."""
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = "RifleMale_Armature"
    arm.data.name = "RifleMale_Armature"
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    eb.remove(eb[0])

    def bone(name, head, tail, parent=None):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent:
            b.parent = eb[parent]
        return b

    bone("root", (0, 0, 0.0), (0, 0, 0.10))
    bone("spine", (0, 0, 0.95), (0, 0, 1.40), "root")
    bone("head", (0, 0, 1.45), (0, 0, 1.78), "spine")
    bone("rifle", (0, 0, 1.10), (0, -0.60, 1.10), "spine")
    for side, x in (("L", -1), ("R", 1)):
        bone(f"upper_arm_{side}", (x * 0.22, 0.0, 1.31), (x * 0.13, -0.10, 1.12), "spine")
        bone(f"forearm_{side}", (x * 0.13, -0.10, 1.12), (x * 0.13, -0.28, 1.10), f"upper_arm_{side}")
        bone(f"thigh_{side}", (x * 0.12, 0.0, 0.88), (x * 0.12, 0.0, 0.46), "root")
        bone(f"calf_{side}", (x * 0.12, 0.0, 0.46), (x * 0.12, 0.0, 0.08), f"thigh_{side}")
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def bind_parts(parts):
    """Gives each part a vertex group named after its bone, all weight 1.0."""
    for obj, _, bone_name in parts:
        group = obj.vertex_groups.new(name=bone_name)
        group.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")


def join_parts(parts):
    """Puts each part's UVs on its palette swatch, joins everything and assigns the one material."""
    write_palette()
    for obj, colour, _ in parts:
        layer = obj.data.uv_layers.get("UVMap") or obj.data.uv_layers.new(name="UVMap")
        for loop in layer.data:
            loop.uv = ((colour + 0.5) / len(PALETTE), 0.5)
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = "RifleMale_LOD0"
    mat = bpy.data.materials.new("M_Rifle")
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(PALETTE_PATH)
    tex.interpolation = "Closest"
    mat.node_tree.nodes.active = tex
    mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    body.data.materials.clear()
    body.data.materials.append(mat)
    for poly in body.data.polygons:
        poly.material_index = 0
    return body


def decimate_copy(body, ratio, name):
    copy = body.copy()
    copy.data = body.data.copy()
    copy.name = name
    bpy.context.collection.objects.link(copy)
    mod = copy.modifiers.new(name="Decimate", type="DECIMATE")
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = copy
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return copy


def attach(mesh, arm):
    mod = mesh.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm
    mesh.parent = arm


def triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def set_bone_rot(arm, name, rx=0.0, ry=0.0, rz=0.0):
    pb = arm.pose.bones[name]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (rx, ry, rz)


def key_bone(arm, name, frame, loc=True, rot=True):
    pb = arm.pose.bones[name]
    if loc:
        pb.keyframe_insert(data_path="location", frame=frame)
    if rot:
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def new_action(arm, name):
    arm.animation_data_create()
    action = bpy.data.actions.new(name)
    arm.animation_data.action = action
    return action


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.0, 0.0, 0.0)


# Upper-body poses. Each one is solved once with the body at rest and stored as local bone values, so
# the rifle and arms follow the body when it bobs and leans. Forward is -Y; the hero's right side is -X
# (bones suffixed "_L" are on -X). The rifle runs 0.17 m behind its bone head (stock) to 0.99 m ahead.
RIFLE_CENTRE = 0.41    # distance from the rifle bone head to the middle of the rifle
UPPER_BONES = ("upper_arm_L", "forearm_L", "upper_arm_R", "forearm_R", "rifle")


def point_bone(arm, name, direction, at=None):
    """Points a bone along `direction` (armature space). `at` moves the bone head there."""
    from mathutils import Matrix, Vector
    pb = arm.pose.bones[name]
    pb.rotation_mode = "XYZ"
    bpy.context.view_layer.update()
    rest = arm.data.bones[name].matrix_local.copy()
    rest_dir = (rest.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized()
    q = rest_dir.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
    head = Vector(at) if at is not None else pb.head.copy()
    pb.matrix = Matrix.Translation(head) @ q @ Matrix.Translation(-rest.translation) @ rest
    bpy.context.view_layer.update()


def place_rifle(arm, centre, direction):
    """Puts the middle of the rifle at `centre`, muzzle towards `direction`."""
    from mathutils import Vector
    d = Vector(direction).normalized()
    point_bone(arm, "rifle", d, at=Vector(centre) - d * RIFLE_CENTRE)


def reach(arm, side, target, elbow_hint):
    """Two-bone reach: bends the arm so the hand lands on `target`, elbow towards `elbow_hint`."""
    from mathutils import Vector
    upper, fore = f"upper_arm_{side}", f"forearm_{side}"
    a = arm.data.bones[upper].length
    b = arm.data.bones[fore].length + 0.03
    bpy.context.view_layer.update()
    shoulder = arm.pose.bones[upper].head.copy()
    to = Vector(target) - shoulder
    dist = max(0.05, min(to.length, a + b - 0.001))
    axis = to.normalized()
    cos_a = max(-1.0, min(1.0, (a * a + dist * dist - b * b) / (2 * a * dist)))
    hint = Vector(elbow_hint)
    side_dir = (hint - axis * hint.dot(axis)).normalized()
    elbow = shoulder + axis * (a * cos_a) + side_dir * (a * math.sqrt(1.0 - cos_a * cos_a))
    point_bone(arm, upper, elbow - shoulder)
    point_bone(arm, fore, shoulder + axis * dist - elbow)


def solve_upper(arm, state):
    """Returns {bone: (location, rotation_euler)} for "idle", "run" or "aim"."""
    reset_pose(arm)
    if state == "idle":
        # Rifle stands upright beside the right leg, muzzle up, held by the right hand.
        place_rifle(arm, (-0.46, -0.08, 0.64), (0.0, 0.0, 1.0))
        reach(arm, "L", (-0.45, -0.08, 1.06), (-0.4, 0.6, -0.5))
        reach(arm, "R", (0.33, -0.04, 0.93), (0.5, 0.6, 0.0))
    elif state == "run":
        # Rifle slung diagonally across the back, muzzle up; arms free.
        place_rifle(arm, (0.0, 0.36, 1.20), (0.55, 0.0, 0.83))
        reach(arm, "L", (-0.34, -0.12, 0.95), (-0.4, 0.8, 0.0))
        reach(arm, "R", (0.34, -0.12, 0.95), (0.4, 0.8, 0.0))
    else:
        # Aim: stock in the right shoulder, barrel forward and raised, both hands on the rifle.
        from mathutils import Vector
        d = Vector((0.04, -1.0, 0.22)).normalized()
        stock = Vector((-0.13, -0.02, 1.42))
        place_rifle(arm, stock + d * 0.58, d)
        reach(arm, "L", stock + d * 0.28 + Vector((0.0, 0.0, -0.06)), (-1.0, 0.0, -0.4))
        reach(arm, "R", stock + d * 0.46 + Vector((0.0, 0.0, -0.06)), (0.6, 0.0, -1.0))
    pose = {}
    for name in UPPER_BONES:
        pb = arm.pose.bones[name]
        pose[name] = (tuple(pb.location), tuple(pb.rotation_euler))
    reset_pose(arm)
    return pose


def key_upper(arm, pose, frame):
    for name, (loc, rot) in pose.items():
        pb = arm.pose.bones[name]
        pb.rotation_mode = "XYZ"
        pb.location = loc
        pb.rotation_euler = rot
        key_bone(arm, name, frame)


def key_legs(arm, t):
    """Run-cycle legs, body bob and lean at phase t."""
    swing = math.radians(32)
    knee = math.radians(38)
    set_bone_rot(arm, "thigh_L", rx=swing * math.sin(t))
    set_bone_rot(arm, "thigh_R", rx=-swing * math.sin(t))
    set_bone_rot(arm, "calf_L", rx=knee * max(0.0, -math.sin(t)) + math.radians(4))
    set_bone_rot(arm, "calf_R", rx=knee * max(0.0, math.sin(t)) + math.radians(4))
    arm.pose.bones["root"].location = (0.0, 0.0, 0.035 * (1.0 - math.cos(2 * t)) / 2.0)
    set_bone_rot(arm, "root", rx=math.radians(4))


def key_body(arm, frame, legs):
    names = ("thigh_L", "thigh_R", "calf_L", "calf_R") if legs else ()
    for name in names + ("spine", "head"):
        key_bone(arm, name, frame, loc=False)
    key_bone(arm, "root", frame)


def bake_idle(arm):
    pose = solve_upper(arm, "idle")
    new_action(arm, "rifle_male_idle")
    for f in range(1, IDLE_FRAMES + 1):
        t = (f - 1) / IDLE_FRAMES * 2.0 * math.pi
        set_bone_rot(arm, "root", rz=math.radians(1.5) * math.sin(t))
        arm.pose.bones["root"].location = (0.0, 0.0, 0.006 * (1.0 - math.cos(t)))
        set_bone_rot(arm, "spine", rx=math.radians(1.0) * math.sin(t))
        key_body(arm, f, legs=True)
        key_upper(arm, pose, f)
    return arm.animation_data.action


def bake_run(arm):
    pose = solve_upper(arm, "run")
    new_action(arm, "rifle_male_run")
    for f in range(1, RUN_FRAMES + 1):
        key_legs(arm, (f - 1) / RUN_FRAMES * 2.0 * math.pi)
        set_bone_rot(arm, "spine", rx=math.radians(6))
        key_body(arm, f, legs=True)
        key_upper(arm, pose, f)
    return arm.animation_data.action


def bake_aim(arm):
    """Looping aim hold: head down to the scope, body slightly into the rifle."""
    pose = solve_upper(arm, "aim")
    new_action(arm, "rifle_male_aim")
    for f in range(1, 25):
        set_bone_rot(arm, "spine", rx=math.radians(2))
        set_bone_rot(arm, "head", rx=math.radians(8), rz=math.radians(-6))
        key_body(arm, f, legs=True)
        key_upper(arm, pose, f)
    return arm.animation_data.action


def bake_aim_run(arm):
    """Aiming while moving: run-cycle legs under the aim pose."""
    pose = solve_upper(arm, "aim")
    new_action(arm, "rifle_male_aim_run")
    for f in range(1, RUN_FRAMES + 1):
        key_legs(arm, (f - 1) / RUN_FRAMES * 2.0 * math.pi)
        set_bone_rot(arm, "head", rx=math.radians(8), rz=math.radians(-6))
        key_body(arm, f, legs=True)
        key_upper(arm, pose, f)
    return arm.animation_data.action


def export_fbx(path, arm, mesh=None, action=None):
    """Exports the armature (plus the mesh, when given). Bakes `action` into the file when given."""
    arm.animation_data_create()
    arm.animation_data.action = action
    if action is not None:
        # Export only the clip's own frames; otherwise the scene end (250) makes the clip too long.
        last = max(kp.co[0] for layer in action.layers for strip in layer.strips
                   for cb in strip.channelbags for fc in cb.fcurves for kp in fc.keyframe_points)
        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = int(round(last))
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    if mesh is not None:
        mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        apply_scale_options="FBX_SCALE_UNITS",
        bake_space_transform=False,
        object_types={"MESH", "ARMATURE"} if mesh is not None else {"ARMATURE"},
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        bake_anim=action is not None,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True,
        path_mode="COPY",
        embed_textures=False,
    )


def main():
    clear_scene()
    parts = build_parts()
    bind_parts(parts)
    body = join_parts(parts)
    arm = build_armature()
    lod0 = body
    lod1 = decimate_copy(body, 0.45, "RifleMale_LOD1")
    lod2 = decimate_copy(body, min(LOD2_RATIO, LOD2_MAX_TRIS / triangles(body)), "RifleMale_LOD2")
    for mesh in (lod0, lod1, lod2):
        attach(mesh, arm)

    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    for mesh, lod in ((lod0, 0), (lod1, 1), (lod2, 2)):
        export_fbx(os.path.join(OUT_DIR, f"rifle_male_LOD{lod}.fbx"), arm, mesh=mesh, action=None)
        print(f"[rifle] LOD{lod}: {triangles(mesh)} triangles, materials={[m.name for m in mesh.data.materials]}")

    idle = bake_idle(arm)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_idle.fbx"), arm, action=idle)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_idle_mesh.fbx"), arm, mesh=lod0, action=idle)
    run = bake_run(arm)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_run.fbx"), arm, action=run)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_run_mesh.fbx"), arm, mesh=lod0, action=run)
    aim = bake_aim(arm)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_aim.fbx"), arm, action=aim)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_aim_mesh.fbx"), arm, mesh=lod0, action=aim)
    aim_run = bake_aim_run(arm)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_aim_run.fbx"), arm, action=aim_run)
    export_fbx(os.path.join(OUT_DIR, "rifle_male_aim_run_mesh.fbx"), arm, mesh=lod0, action=aim_run)

    reset_pose(arm)
    arm.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"[rifle] bones={len(arm.data.bones)} saved {BLEND_PATH}")


if __name__ == "__main__":
    main()
