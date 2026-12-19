r"""Builds the monster animation clips (mob_clips.py) as FBX files for Unreal.

Run:  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/build_mob_anims.py
Writes game/characters/mobs/anims/humanoid/AN_Mob_*.fbx (on Manny's skeleton) and anims/beast/AN_Beast_*.fbx (quadruped).
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mob_clips as clips                  # noqa: E402
import mobs_common as mc                   # noqa: E402

FPS = 30
OUT = os.path.join(mc.MOBS_DIR, "anims")


def local_rotation(bone, degrees):
    """A rotation about the world axes (x, then y, then z) at rest, as the bone's own quaternion."""
    world = Euler([math.radians(d) for d in degrees], "XYZ").to_matrix()
    m = bone.matrix_local.to_3x3()
    return (m.inverted() @ world @ m).to_quaternion()


def apply_pose(arm, pose, offset, unit=1.0):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector((0, 0, 0))
    for name, deg in pose.items():
        pb = arm.pose.bones.get(name)
        if pb:
            pb.rotation_quaternion = local_rotation(pb.bone, deg)
    pelvis = arm.pose.bones["pelvis"]
    pelvis.location = pelvis.bone.matrix_local.to_3x3().inverted() @ Vector(offset) * unit


def make(arm, name, clip, frames, path, loop):
    action = bpy.data.actions.new(name)
    arm.animation_data_create().action = action
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    count = frames if loop else frames + 1
    for f in range(count):
        t = f / frames
        pose, offset = clip(t)
        apply_pose(arm, pose, offset, 100.0)           # the armature is in centimetres here
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
        arm.pose.bones["pelvis"].keyframe_insert("location", frame=f + 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, count
    bpy.context.scene.render.fps = FPS
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"ARMATURE"},
                             add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_simplify_factor=0.0, bake_anim_force_startend_keying=True)
    print(f"[anim] {name}: {count} frames")


def main():
    import build_mobs as bm
    import build_beasts as bb
    mc.base.clear_scene()
    arm, _ = bm.import_manny((1.0, 1.0, 1.0))             # Manny, the bones the mobs use (all the animation needs)
    arm.data.transform(Matrix.Scale(100.0, 4))
    bpy.context.scene.unit_settings.scale_length = 0.01
    for name, (clip, frames) in clips.HUMANOID.items():
        make(arm, name, clip, frames, os.path.join(OUT, "humanoid", name + ".fbx"), False)
    mc.base.clear_scene()
    arm = bb.build_rig()
    arm.data.transform(Matrix.Scale(100.0, 4))
    bpy.context.scene.unit_settings.scale_length = 0.01
    for name, (clip, frames) in clips.BEAST.items():
        make(arm, name, clip, frames, os.path.join(OUT, "beast", name + ".fbx"), name in clips.LOOPING)


if __name__ == "__main__":
    main()
