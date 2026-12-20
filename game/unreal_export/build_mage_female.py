r"""Builds the female mage on the same rig and helpers as the Rifle hero (build_rifle_male.py).

Reference: blonde sorceress with a tiara, blue gown with a gold corset, blue cape, knee boots and a tall
staff with a glowing orb. Two stances: idle (staff upright) and cast (staff thrust forward, free hand out).

Writes game/characters/mage/mage_female.blend, mage_female_LOD{0,1,2}.fbx,
mage_female_{idle,run,cast,cast_run}_mesh.fbx and mage_female_palette.png.

The weapon bone keeps the name "rifle" so the shared pose helpers work; here it carries the staff.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_mage_female.py
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_rifle_male as base

OUT_DIR = os.path.join(base.REPO, "game", "characters", "mage")
base.OUT_DIR = OUT_DIR
base.PALETTE_PATH = os.path.join(OUT_DIR, "mage_female_palette.png")
base.PALETTE = [
    ("blue", (36, 122, 168), 0), ("blue_dark", (22, 66, 112), 0), ("gold", (196, 158, 78), 0),
    ("glow", (110, 225, 255), 255), ("bronze", (128, 88, 46), 0), ("skin", (240, 196, 166), 0),
    ("hair", (232, 194, 112), 0), ("aqua", (130, 196, 208), 0), ("wood", (92, 62, 38), 0),
    ("lips", (176, 86, 82), 0), ("eye_white", (240, 238, 232), 0), ("iris", (28, 104, 160), 0),
]
BLUE, BLUE_DARK, GOLD, GLOW, BRONZE, SKIN, HAIR, AQUA, WOOD, LIPS, EYE_WHITE, IRIS = range(len(base.PALETTE))
base.RIFLE_CENTRE = 0.15       # staff middle, measured from the weapon bone head
LOD2_MAX_TRIS = 640


def build_parts():
    parts = []

    def add(obj, colour, bone):
        parts.append((obj, colour, bone))
        return obj

    def box(name, loc, half, colour, bone, rot=(0, 0, 0), bevel=0.01):
        obj = base.add_part("cube", name, loc, half, rot=rot)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        if bevel:
            mod = obj.modifiers.new("Bevel", "BEVEL")
            mod.width = min(bevel, min(half) * 0.6)
            mod.segments = 1
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return add(obj, colour, bone)

    def ball(name, loc, half, colour, bone):
        return add(base.add_part("sphere", name, loc, half), colour, bone)

    def tube(name, a, b, radius, colour, bone):
        return add(base.cyl(name, a, b, radius), colour, bone)

    def ring(name, loc, major, minor, colour, bone, rot=(0, 0, 0), scale=(1, 1, 1)):
        return add(base.add_part("torus", name, loc, scale, rot=rot, major_radius=major, minor_radius=minor),
                   colour, bone)

    def cone(name, loc, r1, r2, depth, colour, bone, scale=(1, 1, 1), rot=(0, 0, 0)):
        return add(base.add_part("cone", name, loc, scale, rot=rot, radius1=r1, radius2=r2, depth=depth),
                   colour, bone)

    # ---- Head: face, long blonde hair, tiara ----
    ball("Head", (0, 0, 1.58), (0.095, 0.10, 0.115), SKIN, "head")
    ball("Nose", (0, -0.102, 1.565), (0.014, 0.018, 0.022), SKIN, "head")
    ball("Lips", (0, -0.092, 1.522), (0.03, 0.012, 0.011), LIPS, "head")
    for side, x in (("L", -1), ("R", 1)):
        ball(f"EyeWhite_{side}", (x * 0.036, -0.091, 1.590), (0.019, 0.008, 0.012), EYE_WHITE, "head")
        ball(f"Iris_{side}", (x * 0.035, -0.098, 1.589), (0.009, 0.004, 0.010), IRIS, "head")
        box(f"EyeBrow_{side}", (x * 0.038, -0.096, 1.621), (0.022, 0.004, 0.003), BRONZE, "head",
            rot=(0, math.radians(x * 6), 0), bevel=0)
    ball("Chin", (0, -0.038, 1.494), (0.038, 0.042, 0.028), SKIN, "head")
    ball("HairCap", (0, 0.022, 1.62), (0.115, 0.115, 0.11), HAIR, "head")
    box("HairFall", (0, 0.085, 1.42), (0.105, 0.04, 0.22), HAIR, "head", rot=(math.radians(8), 0, 0), bevel=0.035)
    ball("HairEnd", (0, 0.12, 1.20), (0.10, 0.045, 0.10), HAIR, "head")
    for side, x in (("L", -1), ("R", 1)):
        ball(f"HairSide_{side}", (x * 0.095, -0.005, 1.53), (0.035, 0.065, 0.13), HAIR, "head")
        tube(f"Lock_{side}", (x * 0.10, -0.03, 1.47), (x * 0.115, -0.09, 1.28), 0.024, HAIR, "head")
        ball(f"Earring_{side}", (x * 0.105, -0.02, 1.52), (0.012, 0.012, 0.022), GLOW, "head")
    ring("Tiara", (0, 0.0, 1.66), 0.098, 0.010, GOLD, "head", scale=(1, 1.08, 1))
    cone("TiaraPeak", (0, -0.104, 1.69), 0.025, 0.0, 0.07, GOLD, "head")
    ball("TiaraGem", (0, -0.113, 1.665), (0.014, 0.008, 0.018), GLOW, "head")

    # ---- Torso ----
    tube("Neck", (0, 0, 1.40), (0, 0, 1.49), 0.038, SKIN, "spine")
    ring("Necklace", (0, -0.012, 1.405), 0.065, 0.012, GOLD, "spine")
    ball("NeckGem", (0, -0.085, 1.385), (0.02, 0.01, 0.028), GLOW, "spine")
    ball("Chest", (0, 0.0, 1.30), (0.135, 0.095, 0.12), SKIN, "spine")
    for side, x in (("L", -1), ("R", 1)):
        ball(f"Bust_{side}", (x * 0.06, -0.065, 1.275), (0.07, 0.055, 0.065), BLUE, "spine")
        ring(f"BustTrim_{side}", (x * 0.06, -0.09, 1.31), 0.048, 0.008, GOLD, "spine", rot=(math.radians(62), 0, 0))
    cone("Corset", (0, 0, 1.11), 0.105, 0.14, 0.24, BRONZE, "spine", scale=(1, 0.75, 1))
    for z in (1.02, 1.11, 1.20):
        ring(f"CorsetTrim{z}", (0, 0, z), 0.105 + (z - 0.99) * 0.146, 0.008, GOLD, "spine", scale=(1, 0.75, 1))
    ball("CorsetGem", (0, -0.10, 1.14), (0.025, 0.012, 0.035), GLOW, "spine")
    ring("Belt", (0, 0, 0.98), 0.14, 0.028, GOLD, "spine", scale=(1, 0.8, 1))
    ball("BeltGem", (0, -0.142, 0.98), (0.03, 0.014, 0.03), GLOW, "spine")

    # ---- Long skirt, open at the front so the legs show, with a centre panel ----
    rows = ((0.98, 0.14, 0.11), (0.80, 0.21, 0.17), (0.52, 0.27, 0.23), (0.14, 0.36, 0.31))
    gap, steps = math.radians(34), 18
    angles = [-math.pi / 2 + gap + i * (math.tau - 2 * gap) / steps for i in range(steps + 1)]
    verts = [(math.cos(a) * rx, math.sin(a) * ry, z) for z, rx, ry in rows for a in angles]
    n = len(angles)
    faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i)
             for r in range(len(rows) - 1) for i in range(steps)]
    add(base.mesh_part("Skirt", verts, faces, 0.014), BLUE, "spine")
    z, rx, ry = rows[-1]
    for i in range(steps):
        a, b = angles[i], angles[i + 1]
        tube(f"Hem{i}", (math.cos(a) * rx, math.sin(a) * ry, z), (math.cos(b) * rx, math.sin(b) * ry, z),
             0.012, GOLD, "spine")
    for edge in (angles[0], angles[-1]):
        for (z0, rx0, ry0), (z1, rx1, ry1) in zip(rows, rows[1:]):
            tube(f"Slit{edge:.2f}_{z0}", (math.cos(edge) * rx0, math.sin(edge) * ry0, z0),
                 (math.cos(edge) * rx1, math.sin(edge) * ry1, z1), 0.012, GOLD, "spine")
    box("Panel", (0, -0.20, 0.68), (0.055, 0.008, 0.30), BLUE_DARK, "spine", rot=(math.radians(-12), 0, 0))
    for x in (-0.062, 0.062):
        box(f"PanelTrim{x}", (x, -0.205, 0.68), (0.009, 0.011, 0.305), GOLD, "spine", rot=(math.radians(-12), 0, 0))
    cone("PanelTip", (0, -0.272, 0.35), 0.0, 0.065, 0.10, GOLD, "spine", scale=(1, 0.2, 1))

    # ---- Cape ----
    rows = ((1.40, 0.17, 0.11), (1.15, 0.24, 0.20), (0.80, 0.32, 0.29), (0.45, 0.38, 0.37), (0.16, 0.42, 0.42))
    cols = (-1.0, -0.5, 0.0, 0.5, 1.0)
    verts = [(c * w, y - 0.05 * c * c, z) for z, w, y in rows for c in cols]
    n = len(cols)
    faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i)
             for r in range(len(rows) - 1) for i in range(n - 1)]
    add(base.mesh_part("Cape", verts, faces, 0.014), BLUE_DARK, "spine")
    z, w, y = rows[-1]
    for i in range(n - 1):
        tube(f"CapeHem{i}", (cols[i] * w, y - 0.05 * cols[i] ** 2, z),
             (cols[i + 1] * w, y - 0.05 * cols[i + 1] ** 2, z), 0.012, GOLD, "spine")

    # ---- Arms and legs ----
    for side, x in (("L", -1), ("R", 1)):
        top, elbow, wrist = (x * 0.18, 0.0, 1.35), (x * 0.14, -0.09, 1.12), (x * 0.14, -0.29, 1.10)
        ball(f"Pauldron_{side}", (x * 0.19, 0.0, 1.385), (0.08, 0.085, 0.055), BLUE, "spine")
        ring(f"PauldronRim_{side}", (x * 0.20, 0.0, 1.372), 0.074, 0.011, GOLD, "spine", rot=(0, math.radians(x * 22), 0))
        ball(f"PauldronGem_{side}", (x * 0.20, -0.08, 1.39), (0.018, 0.01, 0.018), GLOW, "spine")
        tube(f"UpperArm_{side}", top, elbow, 0.037, SKIN, f"upper_arm_{side}")
        ring(f"ArmBand_{side}", (x * 0.158, -0.052, 1.217), 0.04, 0.009, GOLD, f"upper_arm_{side}", rot=(math.radians(22), 0, 0))
        tube(f"Forearm_{side}", elbow, wrist, 0.031, SKIN, f"forearm_{side}")
        tube(f"Bracer_{side}", (x * 0.14, -0.15, 1.113), (x * 0.14, -0.27, 1.101), 0.043, BRONZE, f"forearm_{side}")
        for k, y in enumerate((-0.155, -0.265)):
            ring(f"BracerRim{k}_{side}", (x * 0.14, y, 1.107), 0.043, 0.008, GOLD, f"forearm_{side}", rot=(math.radians(90), 0, 0))
        ball(f"Hand_{side}", (x * 0.14, -0.325, 1.098), (0.032, 0.045, 0.035), SKIN, f"forearm_{side}")
        # loose aqua sash hanging from the shoulder, behind the arm
        box(f"Ribbon_{side}", (x * 0.215, 0.085, 1.10), (0.035, 0.007, 0.27), AQUA, "spine",
            rot=(math.radians(9), math.radians(x * -8), 0), bevel=0.0)
        tube(f"Thigh_{side}", (x * 0.085, 0.0, 0.92), (x * 0.09, 0.0, 0.50), 0.062, SKIN, f"thigh_{side}")
        tube(f"Calf_{side}", (x * 0.09, 0.0, 0.50), (x * 0.09, 0.0, 0.10), 0.045, SKIN, f"calf_{side}")
        cone(f"Boot_{side}", (x * 0.09, 0.0, 0.28), 0.05, 0.068, 0.38, BRONZE, f"calf_{side}")
        ring(f"BootTop_{side}", (x * 0.09, 0.0, 0.47), 0.066, 0.010, GOLD, f"calf_{side}")
        ball(f"BootGem_{side}", (x * 0.09, -0.064, 0.44), (0.016, 0.01, 0.022), GLOW, f"calf_{side}")
        box(f"Sandal_{side}", (x * 0.09, -0.035, 0.05), (0.052, 0.10, 0.038), BRONZE, f"calf_{side}", bevel=0.02)

    # ---- Staff along -Y at chest height, bound to the weapon bone: butt at +0.75, orb at -1.05 ----
    r = "rifle"
    tube("StaffShaft", (0, 0.75, 1.10), (0, -0.86, 1.10), 0.019, WOOD, r)
    cone("StaffButt", (0, 0.78, 1.10), 0.024, 0.0, 0.08, GOLD, r, rot=(math.radians(-90), 0, 0))
    for k in range(26):     # twisted vine around the shaft
        y0, y1 = -0.05 - k * 0.031, -0.05 - (k + 1) * 0.031
        a0, a1 = k * 0.9, (k + 1) * 0.9
        tube(f"Vine{k}", (0.022 * math.cos(a0), y0, 1.10 + 0.022 * math.sin(a0)),
             (0.022 * math.cos(a1), y1, 1.10 + 0.022 * math.sin(a1)), 0.008, GOLD, r)
    for y in (0.35, -0.02, -0.86):
        ring(f"StaffBand{y}", (0, y, 1.10), 0.024, 0.009, GOLD, r, rot=(math.radians(90), 0, 0))
    for side in (-1, 1):    # forked head holding the orb, in the Y/X plane
        tube(f"ProngA{side}", (0, -0.87, 1.10), (side * 0.11, -0.99, 1.10), 0.015, GOLD, r)
        tube(f"ProngB{side}", (side * 0.11, -0.99, 1.10), (side * 0.085, -1.13, 1.10), 0.012, GOLD, r)
        ball(f"Crystal{side}", (side * 0.125, -1.02, 1.10), (0.018, 0.032, 0.018), GLOW, r)
    tube("ProngMid", (0, -1.12, 1.10), (0, -1.19, 1.10), 0.011, GOLD, r)
    ball("Orb", (0, -1.03, 1.10), (0.075, 0.075, 0.075), GLOW, r)
    return parts


def build_armature():
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = arm.data.name = "MageFemale_Armature"
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    eb.remove(eb[0])

    def bone(name, head, tail, parent=None):
        b = eb.new(name)
        b.head, b.tail = head, tail
        if parent:
            b.parent = eb[parent]

    bone("root", (0, 0, 0.0), (0, 0, 0.10))
    bone("spine", (0, 0, 0.97), (0, 0, 1.42), "root")
    bone("head", (0, 0, 1.46), (0, 0, 1.75), "spine")
    bone("rifle", (0, 0, 1.10), (0, -0.60, 1.10), "spine")
    for side, x in (("L", -1), ("R", 1)):
        bone(f"upper_arm_{side}", (x * 0.18, 0.0, 1.35), (x * 0.14, -0.09, 1.12), "spine")
        bone(f"forearm_{side}", (x * 0.14, -0.09, 1.12), (x * 0.14, -0.29, 1.10), f"upper_arm_{side}")
        bone(f"thigh_{side}", (x * 0.085, 0.0, 0.92), (x * 0.09, 0.0, 0.50), "root")
        bone(f"calf_{side}", (x * 0.09, 0.0, 0.50), (x * 0.09, 0.0, 0.08), f"thigh_{side}")
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def solve_upper(arm, state):
    """Arm and staff pose for "idle", "run" or "cast". Her right side is -X (bones ending "_L")."""
    base.reset_pose(arm)
    if state == "idle":
        base.place_rifle(arm, (-0.40, -0.08, 0.93), (0.0, 0.0, 1.0))
        base.reach(arm, "L", (-0.39, -0.08, 1.10), (-0.4, 0.6, -0.5))
        base.reach(arm, "R", (0.27, -0.05, 0.92), (0.5, 0.6, 0.0))
    elif state == "run":
        base.place_rifle(arm, (0.0, 0.36, 1.12), (0.45, 0.0, 0.89))
        base.reach(arm, "L", (-0.29, -0.12, 0.98), (-0.4, 0.8, 0.0))
        base.reach(arm, "R", (0.29, -0.12, 0.98), (0.4, 0.8, 0.0))
    else:
        d = Vector((-0.30, -0.80, 0.50)).normalized()
        grip = Vector((-0.24, -0.34, 1.20))
        base.place_rifle(arm, grip + d * 0.25, d)
        base.reach(arm, "L", grip, (-1.0, 0.2, -0.6))
        base.reach(arm, "R", (0.55, -0.22, 1.20), (0.3, 0.2, -1.0))
    pose = {}
    for name in base.UPPER_BONES:
        pb = arm.pose.bones[name]
        pose[name] = (tuple(pb.location), tuple(pb.rotation_euler))
    base.reset_pose(arm)
    return pose


def bake(arm, name, state, frames, moving):
    pose = solve_upper(arm, state)
    base.new_action(arm, "mage_female_" + name)
    for f in range(1, frames + 1):
        t = (f - 1) / frames * math.tau
        if moving:
            base.key_legs(arm, t)
            base.set_bone_rot(arm, "spine", rx=math.radians(5))
        else:
            arm.pose.bones["root"].location = (0.0, 0.0, 0.006 * (1.0 - math.cos(t)))
            if state == "cast":     # braced stance, leaning into the spell
                base.set_bone_rot(arm, "thigh_L", rx=math.radians(16))
                base.set_bone_rot(arm, "calf_L", rx=math.radians(6))
                base.set_bone_rot(arm, "thigh_R", rx=math.radians(-16))
                base.set_bone_rot(arm, "spine", rx=math.radians(5 + 2 * math.sin(t)))
            else:
                base.set_bone_rot(arm, "spine", rx=math.radians(1.0) * math.sin(t))
        base.key_body(arm, f, legs=True)
        base.key_upper(arm, pose, f)
    return arm.animation_data.action


def make():
    """Mesh, armature and the three LOD meshes, attached."""
    base.clear_scene()
    parts = build_parts()
    base.bind_parts(parts)
    body = base.join_parts(parts)
    body.name = "MageFemale_LOD0"
    body.data.materials[0].name = "M_Mage"
    arm = build_armature()
    lod1 = base.decimate_copy(body, 0.45, "MageFemale_LOD1")
    lod2 = base.decimate_copy(body, min(0.20, LOD2_MAX_TRIS / base.triangles(body)), "MageFemale_LOD2")
    meshes = (body, lod1, lod2)
    for mesh in meshes:
        base.attach(mesh, arm)
    return arm, meshes


CLIPS = (("idle", "idle", base.IDLE_FRAMES, False), ("run", "run", base.RUN_FRAMES, True),
         ("cast", "cast", 36, False), ("cast_run", "cast", base.RUN_FRAMES, True))


def main():
    arm, meshes = make()
    os.makedirs(OUT_DIR, exist_ok=True)
    for lod, mesh in enumerate(meshes):
        base.export_fbx(os.path.join(OUT_DIR, f"mage_female_LOD{lod}.fbx"), arm, mesh=mesh)
        print(f"[mage] LOD{lod}: {base.triangles(mesh)} triangles")
    for name, state, frames, moving in CLIPS:
        action = bake(arm, name, state, frames, moving)
        base.export_fbx(os.path.join(OUT_DIR, f"mage_female_{name}_mesh.fbx"), arm, mesh=meshes[0], action=action)
    base.reset_pose(arm)
    arm.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "mage_female.blend"))
    print(f"[mage] done, bones={len(arm.data.bones)}")


if __name__ == "__main__":
    main()
