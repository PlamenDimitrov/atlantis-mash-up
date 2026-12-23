r"""The ten two-legged monsters of Land City, on Manny's skeleton (SK_Mannequin), so every Manny animation plays on them.

Run (all):  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/build_mobs.py
One mob:    ... --python game/unreal_export/build_mobs.py -- cyclops
Writes game/characters/mobs/<name>/<name>_LOD{0,1,2}.fbx and <name>_palette.png.

Mob   Region                 Mob   Region
rock_troll, stone_golem, mountain_ogre   Cyclopean Mountains (north west)
cyclops                                  Mount Volcanus (with chimera and nemean_hound from build_beasts.py)
minotaur, bull_fighter, labyrinth_guard  Minotaur Labyrinth (south west)
dryad, faun, treant                      Dryad Woodlands (south)

Each mob is the Manny skeleton scaled to its own proportions (joints moved, never rotated, as with the heroes), with
rigid parts built between the joints. Names are Greek myth and common fantasy creatures: free to use.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mobs_common as mc                  # noqa: E402
from mobs_common import Mob, Palette      # noqa: E402

MANNY_FBX = os.path.join(mc.REPO, "game", "characters", "manny", "SKM_Manny_Simple.fbx")
SPINE = ("spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02")
KEEP = {"pelvis", "head", *SPINE} | {f"{b}_{s}" for s in "lr" for b in
                                     ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball")}


def import_manny(scale):
    """Manny's armature, scaled (x, y, z), with only the bones the mobs use. Returns the armature and its joints."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=MANNY_FBX)
    new = set(bpy.data.objects) - before
    arm = next(o for o in new if o.type == "ARMATURE")
    world = arm.matrix_world.copy()
    arm.parent = None
    arm.matrix_world = world
    for obj in new - {arm}:
        bpy.data.objects.remove(obj)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    arm.name = "root"
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.data.edit_bones
    for bone in bones:
        bone.use_connect = False
    for bone in [b for b in bones if b.name not in KEEP]:
        bones.remove(bone)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.data.transform(Matrix.Diagonal((*scale, 1.0)))
    return arm, {b.name: b.head_local.copy() for b in arm.data.bones}


def torso(m, J, s, hip, belly, chest, shoulder=None, colour="skin", dark="skin", blocky=False):
    """Hips, belly, chest and shoulders from radii (x, y) scaled by the width factor s."""
    pel, s2, s4, s5 = J["pelvis"], J["spine_02"], J["spine_04"], J["spine_05"]
    cx = lambda c, w: (w[0] * s, w[1] * s)
    shape = m.box if blocky else m.sphere
    shape((0, pel.y, pel.z + 0.02), (hip[0] * s, hip[1] * s, 0.13), dark, "pelvis")
    shape((0, s2.y, s2.z + 0.02), (belly[0] * s, belly[1] * s, 0.17), colour, "spine_02")
    shape((0, s4.y, s4.z + 0.03), (chest[0] * s, chest[1] * s, 0.21), colour, "spine_04")
    if shoulder:
        shape((0, s5.y, s5.z - 0.02), (shoulder[0] * s, shoulder[1] * s, 0.1), colour, "spine_05")


def arms_and_legs(m, J, ra, rl, colour, leg_colour=None, hand=0.1, foot=(0.09, 0.17), blocky=False, hand_colour=None):
    """Both arms and legs as tapered segments with hands and feet. ra, rl: radii (top, middle, end)."""
    leg_colour = leg_colour or colour
    for side in "lr":
        sx = 1 if side == "l" else -1
        clav, up, low, hnd = J[f"clavicle_{side}"], J[f"upperarm_{side}"], J[f"lowerarm_{side}"], J[f"hand_{side}"]
        m.cone(clav, up, ra[0] * 0.9, ra[0], colour, f"clavicle_{side}", 8)
        m.limb(up, low, ra[0], ra[1], colour, f"upperarm_{side}")
        m.limb(low, hnd, ra[1], ra[2], colour, f"lowerarm_{side}")
        m.sphere(hnd + Vector((0, -0.02, -0.04)), (hand, hand * 1.05, hand * 1.1), hand_colour or colour, f"hand_{side}")
        th, ca, ft, ball = J[f"thigh_{side}"], J[f"calf_{side}"], J[f"foot_{side}"], J[f"ball_{side}"]
        m.limb(th, ca, rl[0], rl[1], leg_colour, f"thigh_{side}")
        m.limb(ca, ft, rl[1], rl[2], leg_colour, f"calf_{side}")
        m.box((ft.x, ft.y - foot[1] * 0.6, ft.z - 0.01), (foot[0], foot[1], 0.05), leg_colour, f"foot_{side}")


def head_at(J, up=0.09):
    h = J["head"]
    return Vector((0, h.y, h.z + up))


# ---- the mobs ------------------------------------------------------------------------------------------------

def rock_troll():
    pal = Palette([("skin", (98, 112, 92), 0), ("dark", (66, 78, 64), 0), ("rock", (128, 124, 116), 0),
                   ("tusk", (226, 216, 190), 0), ("eye", (255, 190, 50), 1), ("cloth", (96, 66, 40), 0)])
    arm, J = import_manny((1.25, 1.25, 1.12))
    m = Mob("rock_troll", pal)
    torso(m, J, 1.0, (0.22, 0.17), (0.28, 0.2), (0.4, 0.24), (0.42, 0.2), "skin", "dark")
    arms_and_legs(m, J, (0.11, 0.1, 0.11), (0.13, 0.1, 0.09), "skin", "dark", hand=0.16, foot=(0.12, 0.2))
    h = head_at(J, 0.06) + Vector((0, -0.07, -0.02))
    m.sphere(h, (0.15, 0.16, 0.15), "skin", "head")
    m.box(h + Vector((0, -0.12, -0.08)), (0.1, 0.05, 0.05), "dark", "head")               # jaw
    for sx in (-1, 1):
        m.cone(h + Vector((sx * 0.07, -0.15, -0.08)), h + Vector((sx * 0.08, -0.16, 0.02)), 0.025, 0.0, "tusk", "head", 6)
        m.sphere(h + Vector((sx * 0.06, -0.14, 0.03)), (0.025,) * 3, "eye", "head")
    s4 = J["spine_04"]
    for i, (x, z, r) in enumerate(((0.0, 0.2, 0.09), (0.16, 0.12, 0.07), (-0.16, 0.12, 0.07), (0.08, -0.02, 0.06), (-0.08, -0.02, 0.06))):
        m.cone((x, s4.y + 0.18, s4.z + z), (x * 1.3, s4.y + 0.36, s4.z + z + 0.08), r, 0.0, "rock", "spine_04", 6)
    m.cone(J["pelvis"] + Vector((0, 0, 0.05)), J["pelvis"] + Vector((0, 0, -0.38)), 0.3, 0.38, "cloth", "pelvis", 12)
    m.sphere(J["hand_r"] + Vector((0, -0.02, -0.04)), (0.2, 0.2, 0.2), "rock", "hand_r")       # a boulder in the fist
    return m, arm


def stone_golem():
    pal = Palette([("stone", (116, 112, 104), 0), ("dark", (74, 72, 68), 0), ("moss", (84, 110, 66), 0),
                   ("glow", (255, 150, 40), 1)])
    arm, J = import_manny((1.35, 1.3, 1.3))
    m = Mob("stone_golem", pal)
    torso(m, J, 1.0, (0.24, 0.18), (0.28, 0.2), (0.42, 0.25), (0.46, 0.22), "stone", "dark", blocky=True)
    for side in "lr":
        for a, b, w in (("upperarm", "lowerarm", 0.12), ("lowerarm", "hand", 0.11), ("thigh", "calf", 0.14), ("calf", "foot", 0.12)):
            m.beam(J[f"{a}_{side}"], J[f"{b}_{side}"], w, w * 0.95, "stone", f"{a}_{side}")
        m.box(J[f"hand_{side}"] + Vector((0, -0.02, -0.06)), (0.15, 0.15, 0.17), "dark", f"hand_{side}")
        f = J[f"foot_{side}"]
        m.box((f.x, f.y - 0.1, f.z - 0.01), (0.12, 0.2, 0.06), "dark", f"foot_{side}")
        m.box(J[f"upperarm_{side}"], (0.17, 0.15, 0.12), "stone", f"upperarm_{side}")            # shoulder block
        m.box(J[f"lowerarm_{side}"], (0.12, 0.11, 0.09), "dark", f"lowerarm_{side}")
    h = head_at(J, 0.04)
    m.box(h, (0.14, 0.13, 0.12), "stone", "head")
    for sx in (-1, 1):
        m.box(h + Vector((sx * 0.06, -0.13, 0.02)), (0.03, 0.015, 0.02), "glow", "head")
    m.box(J["spine_04"] + Vector((0, -0.2, 0.02)), (0.1, 0.02, 0.12), "glow", "spine_04")      # glowing crack in the chest
    for i, x in enumerate((-0.2, 0.0, 0.2)):
        m.sphere((x, J["spine_05"].y + 0.05, J["spine_05"].z + 0.14), (0.1, 0.08, 0.05), "moss", "spine_05")
    return m, arm


def mountain_ogre():
    pal = Palette([("skin", (150, 120, 84), 0), ("dark", (110, 84, 58), 0), ("cloth", (86, 62, 40), 0),
                   ("wood", (98, 66, 38), 0), ("iron", (70, 72, 78), 0), ("tusk", (230, 220, 196), 0), ("eye", (230, 60, 40), 1)])
    arm, J = import_manny((1.5, 1.5, 1.22))
    m = Mob("mountain_ogre", pal)
    torso(m, J, 1.0, (0.24, 0.2), (0.34, 0.27), (0.42, 0.26), (0.43, 0.2), "skin", "dark")
    m.sphere(J["spine_02"] + Vector((0, -0.1, -0.02)), (0.33, 0.25, 0.2), "skin", "spine_02")          # the belly
    arms_and_legs(m, J, (0.12, 0.1, 0.1), (0.14, 0.11, 0.09), "skin", "dark", hand=0.14, foot=(0.12, 0.2))
    h = head_at(J, 0.05) + Vector((0, -0.04, 0))
    m.sphere(h, (0.16, 0.16, 0.15), "skin", "head")
    m.box(h + Vector((0, -0.1, -0.1)), (0.12, 0.06, 0.05), "dark", "head")
    for sx in (-1, 1):
        m.cone(h + Vector((sx * 0.08, -0.14, -0.09)), h + Vector((sx * 0.09, -0.15, 0.03)), 0.025, 0.0, "tusk", "head", 6)
        m.sphere(h + Vector((sx * 0.06, -0.15, 0.03)), (0.022,) * 3, "eye", "head")
    m.cone(J["pelvis"] + Vector((0, 0, 0.04)), J["pelvis"] + Vector((0, 0, -0.3)), 0.34, 0.4, "cloth", "pelvis", 12)
    hand = J["hand_r"] + Vector((0, -0.02, -0.04))                                                  # a spiked club
    m.cone(hand + Vector((0, 0, -0.2)), hand + Vector((0, -0.05, 0.75)), 0.04, 0.12, "wood", "hand_r", 8)
    for k in range(6):
        a = k * math.tau / 6
        p = hand + Vector((math.cos(a) * 0.12, -0.05 + math.sin(a) * 0.12, 0.62))
        m.cone(p, p + Vector((math.cos(a) * 0.07, math.sin(a) * 0.07, 0.0)), 0.025, 0.0, "iron", "hand_r", 5)
    return m, arm


def cyclops():
    pal = Palette([("skin", (178, 104, 80), 0), ("dark", (130, 74, 58), 0), ("cloth", (84, 60, 40), 0), ("wood", (92, 62, 36), 0),
                   ("iron", (62, 64, 70), 0), ("white", (236, 232, 220), 0), ("iris", (210, 70, 30), 1), ("pupil", (20, 16, 16), 0),
                   ("horn", (200, 190, 160), 0)])
    arm, J = import_manny((1.38, 1.3, 1.4))
    m = Mob("cyclops", pal)
    torso(m, J, 1.0, (0.22, 0.17), (0.27, 0.19), (0.4, 0.23), (0.44, 0.2), "skin", "dark")
    arms_and_legs(m, J, (0.11, 0.095, 0.09), (0.13, 0.1, 0.085), "skin", "dark", hand=0.12, foot=(0.1, 0.19))
    h = head_at(J, 0.08)
    m.sphere(h, (0.17, 0.17, 0.19), "skin", "head")
    m.sphere(h + Vector((0, -0.14, 0.04)), (0.085, 0.045, 0.085), "white", "head")                   # the one big eye
    m.sphere(h + Vector((0, -0.18, 0.04)), (0.045, 0.02, 0.045), "iris", "head")
    m.sphere(h + Vector((0, -0.2, 0.04)), (0.02, 0.012, 0.02), "pupil", "head")
    m.box(h + Vector((0, -0.12, -0.1)), (0.09, 0.05, 0.04), "dark", "head")
    m.cone(h + Vector((0, 0, 0.16)), h + Vector((0, -0.04, 0.34)), 0.05, 0.0, "horn", "head", 8)       # one horn above the eye
    m.cone(J["pelvis"] + Vector((0, 0, 0.04)), J["pelvis"] + Vector((0, 0, -0.3)), 0.28, 0.34, "cloth", "pelvis", 12)
    hand = J["hand_r"] + Vector((0, -0.02, -0.04))                                                  # a big hammer
    m.cone(hand + Vector((0, 0, -0.25)), hand + Vector((0, -0.05, 0.85)), 0.035, 0.035, "wood", "hand_r", 8)
    m.box(hand + Vector((0, -0.05, 0.88)), (0.14, 0.2, 0.12), "iron", "hand_r")
    return m, arm


def minotaur():
    pal = Palette([("fur", (92, 56, 36), 0), ("dark", (60, 36, 26), 0), ("skin", (170, 110, 84), 0), ("horn", (222, 210, 176), 0),
                   ("cloth", (110, 30, 30), 0), ("iron", (96, 98, 106), 0), ("wood", (88, 60, 34), 0), ("eye", (255, 90, 40), 1),
                   ("nose", (40, 30, 28), 0)])
    arm, J = import_manny((1.28, 1.28, 1.28))
    m = Mob("minotaur", pal)
    torso(m, J, 1.0, (0.21, 0.16), (0.25, 0.18), (0.42, 0.23), (0.46, 0.2), "skin", "fur")
    arms_and_legs(m, J, (0.105, 0.095, 0.09), (0.13, 0.1, 0.085), "skin", "fur", hand=0.11, foot=(0.1, 0.19))
    for side in "lr":                                                                                 # hooves
        f = J[f"foot_{side}"]
        m.cone((f.x, f.y - 0.04, f.z + 0.03), (f.x, f.y - 0.2, f.z - 0.03), 0.06, 0.07, "dark", f"foot_{side}", 6)
    h = head_at(J, 0.07)
    m.sphere(h, (0.15, 0.17, 0.17), "fur", "head")
    m.cone(h + Vector((0, -0.08, -0.02)), h + Vector((0, -0.3, -0.06)), 0.09, 0.07, "fur", "head", 8)  # the bull snout
    m.sphere(h + Vector((0, -0.3, -0.06)), (0.08, 0.04, 0.06), "nose", "head")
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.07, -0.13, 0.06)), (0.028,) * 3, "eye", "head")
        m.cone(h + Vector((sx * 0.12, 0.0, 0.1)), h + Vector((sx * 0.3, -0.04, 0.12)), 0.035, 0.02, "horn", "head", 6)
        m.cone(h + Vector((sx * 0.3, -0.04, 0.12)), h + Vector((sx * 0.34, -0.16, 0.26)), 0.02, 0.0, "horn", "head", 6)
        m.sphere(h + Vector((sx * 0.16, 0.0, 0.0)), (0.07, 0.03, 0.045), "fur", "head")             # ears
    m.cone(J["pelvis"] + Vector((0, 0, 0.04)), J["pelvis"] + Vector((0, 0, -0.28)), 0.25, 0.28, "cloth", "pelvis", 12)
    hand = J["hand_r"] + Vector((0, -0.02, -0.04))                                                  # a double axe
    m.cone(hand + Vector((0, 0, -0.25)), hand + Vector((0, -0.04, 0.8)), 0.03, 0.03, "wood", "hand_r", 6)
    for sx in (-1, 1):
        m.sphere(hand + Vector((sx * 0.14, -0.04, 0.72)), (0.16, 0.012, 0.12), "iron", "hand_r")
        m.cone(hand + Vector((sx * 0.02, -0.04, 0.72)), hand + Vector((sx * 0.06, -0.04, 0.72)), 0.03, 0.03, "iron", "hand_r", 6)
    return m, arm


def bull_fighter():
    pal = Palette([("fur", (136, 98, 66), 0), ("dark", (80, 56, 40), 0), ("skin", (180, 126, 96), 0), ("horn", (230, 220, 190), 0),
                   ("bronze", (176, 124, 50), 0), ("cloth", (40, 60, 120), 0), ("iron", (150, 152, 160), 0), ("wood", (96, 66, 38), 0),
                   ("eye", (255, 220, 80), 1), ("nose", (50, 38, 34), 0)])
    arm, J = import_manny((1.12, 1.1, 1.14))
    m = Mob("bull_fighter", pal)
    torso(m, J, 1.0, (0.2, 0.15), (0.23, 0.17), (0.36, 0.2), (0.4, 0.18), "skin", "fur")
    arms_and_legs(m, J, (0.09, 0.08, 0.075), (0.11, 0.085, 0.075), "skin", "fur", hand=0.095, foot=(0.09, 0.17))
    for side in "lr":
        f = J[f"foot_{side}"]
        m.cone((f.x, f.y - 0.03, f.z + 0.03), (f.x, f.y - 0.17, f.z - 0.03), 0.05, 0.06, "dark", f"foot_{side}", 6)
    s4 = J["spine_04"]
    m.sphere((0, s4.y - 0.02, s4.z + 0.05), (0.3, 0.22, 0.23), "bronze", "spine_04")                 # breastplate
    for sx in (-1, 1):
        m.sphere(J[f"upperarm_{'l' if sx > 0 else 'r'}"], (0.14, 0.12, 0.1), "bronze", f"upperarm_{'l' if sx > 0 else 'r'}")
    h = head_at(J, 0.07)
    m.sphere(h, (0.13, 0.15, 0.15), "fur", "head")
    m.cone(h + Vector((0, -0.07, -0.02)), h + Vector((0, -0.25, -0.05)), 0.075, 0.06, "fur", "head", 8)
    m.sphere(h + Vector((0, -0.25, -0.05)), (0.07, 0.035, 0.05), "nose", "head")
    m.sphere(h + Vector((0, 0, 0.07)), (0.14, 0.15, 0.1), "bronze", "head")                          # helmet
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.06, -0.12, 0.05)), (0.022,) * 3, "eye", "head")
        m.cone(h + Vector((sx * 0.12, 0.0, 0.1)), h + Vector((sx * 0.25, -0.03, 0.2)), 0.03, 0.0, "horn", "head", 6)
    m.cone(J["pelvis"] + Vector((0, 0, 0.04)), J["pelvis"] + Vector((0, 0, -0.26)), 0.22, 0.26, "cloth", "pelvis", 12)
    hand = J["hand_r"] + Vector((0, -0.02, -0.04))                                                  # short sword
    m.beam(hand + Vector((0, -0.02, 0.0)), hand + Vector((0, -0.05, 0.7)), 0.025, 0.008, "iron", "hand_r")
    m.box(hand + Vector((0, -0.02, 0.04)), (0.08, 0.02, 0.015), "bronze", "hand_r")
    hl = J["hand_l"] + Vector((0.0, -0.1, -0.02))                                                   # round shield
    m.cone(hl + Vector((0.04, -0.06, 0.05)), hl + Vector((0.04, -0.11, 0.05)), 0.3, 0.3, "bronze", "hand_l", 14)      # facing front
    m.cone(hl + Vector((0.04, -0.11, 0.05)), hl + Vector((0.04, -0.16, 0.05)), 0.07, 0.0, "iron", "hand_l", 8)
    return m, arm


def labyrinth_guard():
    pal = Palette([("bone", (216, 208, 184), 0), ("dark", (120, 112, 96), 0), ("rust", (126, 82, 50), 0), ("iron", (88, 90, 96), 0),
                   ("bronze", (150, 106, 46), 0), ("eye", (110, 255, 170), 1), ("cloth", (70, 48, 56), 0)])
    arm, J = import_manny((0.97, 0.95, 1.0))
    m = Mob("labyrinth_guard", pal)
    s2, s4 = J["spine_02"], J["spine_04"]
    m.sphere((0, J["pelvis"].y, J["pelvis"].z + 0.02), (0.15, 0.1, 0.09), "bone", "pelvis")
    m.cone((0, s2.y, s2.z - 0.05), (0, s4.y, s4.z + 0.1), 0.025, 0.025, "bone", "spine_02", 6)         # spine
    for k in range(5):                                                                                # ribs
        z = s2.z + 0.04 + k * 0.065
        m.sphere((0, s4.y - 0.03, z), (0.2 - abs(k - 2) * 0.02, 0.12, 0.014), "bone", "spine_04" if k > 1 else "spine_02")
    m.beam((0, s4.y + 0.0, s4.z + 0.12), (0, s4.y - 0.03, s4.z - 0.05), 0.02, 0.02, "bone", "spine_04")
    arms_and_legs(m, J, (0.035, 0.03, 0.028), (0.05, 0.04, 0.03), "bone", "bone", hand=0.04, foot=(0.05, 0.12))
    m.sphere(J["upperarm_l"], (0.05,) * 3, "bone", "upperarm_l")
    m.sphere(J["upperarm_r"], (0.05,) * 3, "bone", "upperarm_r")
    h = head_at(J, 0.07)
    m.sphere(h, (0.095, 0.11, 0.115), "bone", "head")                                                # skull
    m.box(h + Vector((0, -0.04, -0.12)), (0.06, 0.06, 0.03), "bone", "head")                           # jaw
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.04, -0.09, 0.02)), (0.028, 0.02, 0.03), "eye", "head")
    m.sphere(h + Vector((0, 0.0, 0.06)), (0.105, 0.115, 0.07), "bronze", "head")                      # a rusty helmet
    m.beam(h + Vector((0, 0.0, 0.1)), h + Vector((0, 0.1, 0.2)), 0.012, 0.03, "cloth", "head")         # crest
    hand = J["hand_r"] + Vector((0, -0.02, -0.04))                                                  # rusty sword
    m.beam(hand + Vector((0, -0.02, 0.0)), hand + Vector((0, -0.05, 0.85)), 0.025, 0.007, "rust", "hand_r")
    m.box(hand + Vector((0, -0.02, 0.04)), (0.09, 0.02, 0.015), "iron", "hand_r")
    hl = J["hand_l"] + Vector((0.0, -0.1, -0.02))
    m.cone(hl + Vector((0.04, -0.06, 0.05)), hl + Vector((0.04, -0.1, 0.05)), 0.27, 0.27, "bronze", "hand_l", 14)
    m.cone(hl + Vector((0.04, -0.1, 0.05)), hl + Vector((0.04, -0.14, 0.05)), 0.06, 0.0, "iron", "hand_l", 8)
    m.cone(J["pelvis"] + Vector((0, 0, 0.0)), J["pelvis"] + Vector((0, -0.02, -0.34)), 0.12, 0.2, "cloth", "pelvis", 10)
    return m, arm


def dryad():
    pal = Palette([("skin", (142, 176, 110), 0), ("dark", (100, 132, 80), 0), ("leaf", (62, 132, 56), 0), ("leaf2", (110, 170, 60), 0),
                   ("bark", (96, 68, 42), 0), ("flower", (240, 150, 190), 0), ("eye", (255, 240, 120), 1), ("string", (220, 210, 180), 0)])
    arm, J = import_manny((0.9, 0.88, 0.98))
    m = Mob("dryad", pal)
    torso(m, J, 1.0, (0.17, 0.12), (0.17, 0.12), (0.22, 0.14), (0.25, 0.12), "skin", "skin")
    arms_and_legs(m, J, (0.05, 0.042, 0.035), (0.075, 0.055, 0.04), "skin", "skin", hand=0.05, foot=(0.05, 0.12))
    h = head_at(J, 0.08)
    m.sphere(h, (0.1, 0.11, 0.125), "skin", "head")
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.04, -0.09, 0.02)), (0.014,) * 3, "eye", "head")
        m.cone(h + Vector((sx * 0.09, 0.0, 0.0)), h + Vector((sx * 0.2, 0.02, 0.06)), 0.025, 0.0, "skin", "head", 5)    # pointed ears
    for k in range(9):                                                                               # leafy hair
        a = k * math.tau / 9
        base_p = h + Vector((math.cos(a) * 0.08, 0.02 + math.sin(a) * 0.05, 0.09))
        m.cone(base_p, base_p + Vector((math.cos(a) * 0.09, 0.14 + math.sin(a) * 0.04, 0.0)), 0.04, 0.0, "leaf" if k % 2 else "leaf2", "head", 5)
    m.sphere(h + Vector((0.08, -0.05, 0.12)), (0.035,) * 3, "flower", "head")
    pel = J["pelvis"]
    for k in range(10):                                                                              # a skirt of leaves
        a = k * math.tau / 10
        p = pel + Vector((math.cos(a) * 0.14, math.sin(a) * 0.1, 0.02))
        m.cone(p, p + Vector((math.cos(a) * 0.13, math.sin(a) * 0.1, -0.34)), 0.05, 0.0, "leaf" if k % 2 else "leaf2", "pelvis", 5)
    hl = J["hand_l"] + Vector((0.0, -0.08, -0.02))                                                  # a bow, held out in the left hand
    for k in range(6):
        t0, t1 = -1 + k * 0.4, -1 + (k + 1) * 0.4
        f = lambda t: hl + Vector((0.0, -0.18 * (1 - t * t), 0.45 * t))
        m.cone(f(t0), f(t1), 0.018, 0.018, "bark", "hand_l", 5)
    m.cone(hl + Vector((0, 0.0, 0.45)), hl + Vector((0, 0.0, -0.45)), 0.004, 0.004, "string", "hand_l", 3)
    return m, arm


def faun():
    pal = Palette([("skin", (200, 150, 112), 0), ("fur", (112, 78, 50), 0), ("dark", (66, 46, 32), 0), ("horn", (224, 212, 180), 0),
                   ("cloth", (84, 110, 64), 0), ("wood", (110, 78, 44), 0), ("iron", (140, 142, 150), 0), ("eye", (255, 220, 90), 1),
                   ("beard", (90, 62, 40), 0)])
    arm, J = import_manny((0.95, 0.95, 1.02))
    m = Mob("faun", pal)
    torso(m, J, 1.0, (0.19, 0.14), (0.2, 0.15), (0.3, 0.18), (0.34, 0.16), "skin", "fur")
    arms_and_legs(m, J, (0.065, 0.055, 0.045), (0.1, 0.075, 0.055), "skin", "fur", hand=0.065, foot=(0.05, 0.1), hand_colour="skin")
    for side in "lr":                                                                                 # goat hooves
        f = J[f"foot_{side}"]
        m.cone((f.x, f.y - 0.02, f.z + 0.03), (f.x, f.y - 0.13, f.z - 0.03), 0.045, 0.05, "dark", f"foot_{side}", 6)
    h = head_at(J, 0.08)
    m.sphere(h, (0.1, 0.115, 0.125), "skin", "head")
    m.cone(h + Vector((0, -0.08, -0.08)), h + Vector((0, -0.1, -0.2)), 0.05, 0.02, "beard", "head", 6)    # goatee
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.04, -0.1, 0.03)), (0.016,) * 3, "eye", "head")
        m.cone(h + Vector((sx * 0.09, 0.0, 0.0)), h + Vector((sx * 0.2, 0.03, 0.04)), 0.03, 0.0, "fur", "head", 5)
        m.cone(h + Vector((sx * 0.05, -0.02, 0.1)), h + Vector((sx * 0.1, -0.02, 0.22)), 0.03, 0.01, "horn", "head", 6)
        m.cone(h + Vector((sx * 0.1, -0.02, 0.22)), h + Vector((sx * 0.07, -0.1, 0.27)), 0.012, 0.0, "horn", "head", 5)
    m.cone(J["pelvis"] + Vector((0, 0, 0.04)), J["pelvis"] + Vector((0, 0, -0.18)), 0.2, 0.22, "cloth", "pelvis", 10)
    hand = J["hand_r"] + Vector((0, -0.02, -0.04))                                                  # a curved dagger
    m.cone(hand + Vector((0, 0, -0.08)), hand + Vector((0, -0.01, 0.05)), 0.022, 0.022, "wood", "hand_r", 6)
    m.cone(hand + Vector((0, -0.01, 0.05)), hand + Vector((0, -0.06, 0.38)), 0.03, 0.0, "iron", "hand_r", 4)
    return m, arm


def treant():
    pal = Palette([("bark", (92, 66, 42), 0), ("dark", (60, 42, 28), 0), ("leaf", (52, 118, 48), 0), ("leaf2", (96, 156, 52), 0),
                   ("moss", (80, 110, 56), 0), ("glow", (255, 190, 80), 1)])
    arm, J = import_manny((1.5, 1.5, 1.55))
    m = Mob("treant", pal)
    torso(m, J, 1.0, (0.24, 0.2), (0.27, 0.22), (0.36, 0.26), (0.4, 0.22), "bark", "dark")
    arms_and_legs(m, J, (0.1, 0.085, 0.07), (0.15, 0.115, 0.09), "bark", "dark", hand=0.07, foot=(0.12, 0.2))
    for side in "lr":
        hnd = J[f"hand_{side}"] + Vector((0, -0.02, -0.04))
        for k in range(5):                                                                            # twig fingers
            a = (k - 2) * 0.3
            m.cone(hnd, hnd + Vector((math.sin(a) * 0.15, -0.05, -0.28)), 0.03, 0.0, "bark", f"hand_{side}", 5)
        f = J[f"foot_{side}"]
        for k in range(4):                                                                            # roots
            a = (k - 1.5) * 0.5
            m.cone((f.x, f.y - 0.05, f.z), (f.x + math.sin(a) * 0.3, f.y - 0.3, f.z - 0.05), 0.045, 0.0, "dark", f"foot_{side}", 5)
    h = head_at(J, 0.05)
    m.sphere(h, (0.15, 0.15, 0.16), "bark", "head")
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.06, -0.13, 0.03)), (0.03, 0.015, 0.03), "glow", "head")
    m.box(h + Vector((0, -0.14, -0.06)), (0.05, 0.015, 0.02), "dark", "head")
    for k in range(7):                                                                               # a crown of leaves
        a = k * math.tau / 7
        p = h + Vector((math.cos(a) * 0.14, math.sin(a) * 0.14, 0.12))
        m.sphere(p + Vector((0, 0, 0.1)), (0.14, 0.14, 0.11), "leaf" if k % 2 else "leaf2", "head")
    m.sphere(h + Vector((0, 0, 0.3)), (0.22, 0.22, 0.14), "leaf2", "head")
    s5 = J["spine_05"]
    for sx in (-1, 1):
        m.sphere((sx * 0.38, s5.y, s5.z + 0.02), (0.14, 0.12, 0.08), "leaf", "spine_05")             # leaves on the shoulders
        m.cone((sx * 0.1, J["spine_04"].y + 0.15, J["spine_04"].z + 0.1), (sx * 0.22, J["spine_04"].y + 0.35, J["spine_04"].z + 0.4), 0.05, 0.0, "bark", "spine_04", 5)
    m.sphere((0, J["spine_04"].y - 0.1, J["spine_04"].z - 0.05), (0.2, 0.1, 0.1), "moss", "spine_04")
    return m, arm


def skeleton_archer():
    pal = Palette([("bone", (222, 214, 190), 0), ("shade", (160, 150, 128), 0), ("dark", (38, 34, 32), 0), ("cloth", (44, 92, 72), 0),
                   ("leather", (96, 62, 40), 0), ("wood", (110, 74, 40), 0), ("iron", (130, 134, 142), 0), ("eye", (80, 255, 140), 1),
                   ("string", (230, 226, 210), 0)])
    arm, J = import_manny((0.95, 0.95, 0.98))
    m = Mob("skeleton_archer", pal)
    pel, s2, s4, s5 = J["pelvis"], J["spine_02"], J["spine_04"], J["spine_05"]
    m.box((0, pel.y, pel.z + 0.02), (0.13, 0.08, 0.07), "shade", "pelvis")                          # hips and backbone
    m.cone((0, pel.y + 0.02, pel.z), (0, s2.y + 0.02, s2.z), 0.035, 0.03, "bone", "pelvis", 6)
    m.cone((0, s2.y + 0.02, s2.z), (0, s4.y + 0.04, s4.z), 0.03, 0.035, "bone", "spine_02", 6)
    m.sphere((0, s4.y + 0.02, s4.z + 0.02), (0.11, 0.07, 0.15), "dark", "spine_04")               # the hollow of the ribs
    for i, (z, w) in enumerate(((-0.09, 0.13), (-0.02, 0.16), (0.05, 0.17), (0.12, 0.16))):
        for sx in (-1, 1):
            m.cone((0, s4.y + 0.08, s4.z + z + 0.02), (sx * w, s4.y - 0.01, s4.z + z), 0.016, 0.016, "bone", "spine_04", 5)
            m.cone((sx * w, s4.y - 0.01, s4.z + z), (sx * 0.02, s4.y - 0.1, s4.z + z - 0.02), 0.016, 0.012, "bone", "spine_04", 5)
    m.cone((0, s4.y - 0.1, s4.z - 0.11), (0, s4.y - 0.1, s4.z + 0.14), 0.02, 0.025, "shade", "spine_04", 6)
    m.cone((0, s5.y, s5.z), (0, J["head"].y, J["head"].z + 0.02), 0.03, 0.03, "bone", "spine_05", 6)
    arms_and_legs(m, J, (0.04, 0.03, 0.026), (0.05, 0.036, 0.03), "bone", "bone", hand=0.05, foot=(0.05, 0.1))
    for side in "lr":
        for part in ("upperarm", "lowerarm", "calf"):
            m.sphere(J[f"{part}_{side}"], (0.05, 0.05, 0.05), "shade", f"{part}_{side}")           # knobbly joints
    h = head_at(J, 0.09)
    m.sphere(h, (0.12, 0.13, 0.13), "bone", "head")                                                # the skull
    m.box(h + Vector((0, -0.07, -0.11)), (0.065, 0.055, 0.03), "bone", "head")
    for sx in (-1, 1):
        m.sphere(h + Vector((sx * 0.047, -0.11, 0.0)), (0.035, 0.022, 0.035), "dark", "head")
        m.sphere(h + Vector((sx * 0.047, -0.127, 0.0)), (0.016,) * 3, "eye", "head")
    m.box(h + Vector((0, -0.125, -0.045)), (0.014, 0.01, 0.022), "dark", "head")
    m.box(h + Vector((0, -0.12, -0.095)), (0.055, 0.008, 0.006), "dark", "head")                  # the grin
    m.sphere(h + Vector((0, 0.025, 0.045)), (0.145, 0.14, 0.115), "cloth", "head")                # a torn green hood
    m.cone(h + Vector((0, 0.1, 0.06)), h + Vector((0, 0.24, -0.08)), 0.07, 0.0, "cloth", "head", 6)
    m.cone(pel + Vector((0, 0, 0.06)), pel + Vector((0, 0, -0.2)), 0.15, 0.19, "cloth", "pelvis", 8)
    m.cone((0.14, s4.y - 0.1, s4.z + 0.18), (-0.14, pel.y - 0.1, pel.z + 0.08), 0.02, 0.02, "leather", "spine_04", 5)
    q = Vector((-0.08, s4.y + 0.14, s4.z))                                                         # quiver and arrows
    m.cone(q + Vector((-0.05, 0, -0.22)), q + Vector((0.08, 0, 0.18)), 0.05, 0.065, "leather", "spine_04", 8)
    for k in (-1, 0, 1):
        tip = q + Vector((0.13 + k * 0.035, 0.0, 0.33))
        m.cone(q + Vector((0.08 + k * 0.02, 0, 0.18)), tip, 0.008, 0.008, "wood", "spine_04", 4)
        m.cone(tip, tip + Vector((0.02, 0, 0.06)), 0.028, 0.0, "cloth", "spine_04", 4)
    hl = J["hand_l"] + Vector((0.0, -0.05, -0.03))                                                 # the bow, in the left hand
    f = lambda t: hl + Vector((0.0, -0.2 * (1 - t * t), 0.55 * t))
    for k in range(8):
        m.cone(f(-1 + k * 0.25), f(-1 + (k + 1) * 0.25), 0.022, 0.022, "wood", "hand_l", 5)
    m.cone(f(1), f(-1), 0.004, 0.004, "string", "hand_l", 3)
    return m, arm


MOBS = {f.__name__: f for f in (skeleton_archer, rock_troll, stone_golem, mountain_ogre, cyclops, minotaur, bull_fighter,
                                labyrinth_guard, dryad, faun, treant)}


def main():
    names = [a for a in sys.argv[sys.argv.index("--") + 1:] if a in MOBS] if "--" in sys.argv else list(MOBS)
    for name in names or list(MOBS):
        mc.base.clear_scene()
        mob, arm = MOBS[name]()
        mc.build_pair(mob, arm, name)


if __name__ == "__main__":
    main()
