r"""Swimming animation clips for Manny's skeleton (SK_Mannequin).

Two looping clips, rotation only, so they fit every hero:
  AN_Swim      moving: face down, crawl arms, flutter kick
  AN_SwimIdle  standing still in the water: upright, sculling arms, slow bicycle legs

All bends are about the world X axis at rest (forward and back), so the hinge axis of every bone is found by
rotating that axis into the bone's rest frame.

Run:  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/build_swim.py
Writes game/characters/manny/swim/AN_Swim.fbx and AN_SwimIdle.fbx; import_swim.py brings them into Unreal.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_manny_trial as mt

OUT = os.path.join(mt.base.REPO, "game", "characters", "manny", "swim")
FPS, FRAMES = 30, 30
SIDES = ("l", "r")


def clip_swim(t):
    """Angles in degrees by bone, for t in 0..1 over the loop."""
    a = {"pelvis": 68, "spine_01": -6, "spine_02": -6, "spine_03": -6, "spine_04": -5, "spine_05": -5,
         "neck_01": -6, "neck_02": -6, "head": -12}
    for k, side in enumerate(SIDES):
        phase = math.pi * k
        turn = math.tau * t + phase
        a[f"clavicle_{side}"] = 0
        a[f"upperarm_{side}"] = math.degrees(turn) % 360 - 0     # the arm circles once per cycle
        recovery = max(0.0, math.sin(turn + math.pi * 0.5))        # elbow bends while the arm comes forward
        a[f"lowerarm_{side}"] = -(15 + 70 * recovery)
        a[f"hand_{side}"] = 0
        kick = math.sin(math.tau * 2 * t + math.pi * k)
        a[f"thigh_{side}"] = 14 * kick
        a[f"calf_{side}"] = -(12 + 16 * max(0.0, -kick))
        a[f"foot_{side}"] = 28
    return a


def clip_idle(t):
    a = {"pelvis": 6, "spine_01": 2, "spine_02": 2, "spine_03": 0, "spine_04": 0, "spine_05": 0,
         "neck_01": -2, "neck_02": -2, "head": -2}
    for k, side in enumerate(SIDES):
        phase = math.pi * k
        turn = math.tau * t + phase
        a[f"upperarm_{side}"] = 28 + 14 * math.sin(turn)
        a[f"lowerarm_{side}"] = -(35 + 12 * math.sin(turn + 1.2))
        a[f"thigh_{side}"] = 30 * math.sin(turn)
        a[f"calf_{side}"] = -(35 + 25 * math.sin(turn - 0.9))
        a[f"foot_{side}"] = 18
    return a


def hinge(bone):
    """The bone's rotation axis (in its own rest frame) that is the world X axis at rest."""
    return (bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))).normalized()


def make(arm, name, angles, bob, path):
    action = bpy.data.actions.new(name)
    arm.animation_data_create().action = action
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    for f in range(FRAMES):
        t = f / FRAMES
        for bone_name, deg in angles(t).items():
            pb = arm.pose.bones.get(bone_name)
            if not pb:
                continue
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion(hinge(pb.bone), math.radians(deg))
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
        pelvis = arm.pose.bones["pelvis"]
        pelvis.location = Vector((0, 0, 0))
        pb_loc = bob(t)
        pelvis.location = Vector(pb_loc)
        pelvis.keyframe_insert("location", frame=f + 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, FRAMES
    bpy.context.scene.render.fps = FPS
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                             object_types={"ARMATURE"}, add_leaf_bones=False, bake_anim=True,
                             bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_simplify_factor=0.0, bake_anim_force_startend_keying=True)
    print(f"[swim] wrote {path}")


def main():
    mt.base.clear_scene()
    arm = mt.import_manny()
    arm.data.transform(Matrix.Scale(100.0, 4))
    bpy.context.scene.unit_settings.scale_length = 0.01
    os.makedirs(OUT, exist_ok=True)
    # The pelvis location is in bone-local axes; a gentle bob is enough.
    make(arm, "AN_Swim", clip_swim, lambda t: (0, 0, 0), os.path.join(OUT, "AN_Swim.fbx"))
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector((0, 0, 0))
    arm.animation_data.action = None
    make(arm, "AN_SwimIdle", clip_idle, lambda t: (0, 0, 0), os.path.join(OUT, "AN_SwimIdle.fbx"))


if __name__ == "__main__":
    main()
