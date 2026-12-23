"""Run in the open editor (Play stopped), with __file__ set: makes the Mage's own clips AN_Mage_Idle / _Walk / _Run.

Copies of the unarmed Manny clips with the head raised RAISE degrees over the neck and head bones: Manny looks 12 (standing)
to 22 (running) degrees down, and from the game's camera her chin then hides the neck. The shoulders drop by DROP degrees at
the collar bones, for a longer neck, and the arms swing out by OUT degrees, so that the shield stays clear of her skirt. ABP_HeroMage plays them.
"""
import math
import os

import unreal

medic = {}      # the quaternion helpers of build_medic_cast_anims.py, without the clips it builds
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_medic_cast_anims.py"), encoding="utf-8").read().split("\nstr([build")[0], medic)
read, qmul, qinv, turn, norm = (medic[k] for k in ("read", "qmul", "qinv", "turn", "norm"))
DEST, BASE = medic["DEST"], medic["BASE"]
MESH = "/Game/Items/MageHQ/SKM_Mage_Head"
RAISE = (("neck_01", 4.0), ("neck_02", 8.0), ("head", 14.0))      # degrees in all, from the chest up
DROP = 12.0
OUT = {"Idle": 24.0, "Walk": 24.0, "Run": 20.0}      # 12 of them only undo what the drop does to the arms


def looks(pose):
    _, now = read(pose, "head")
    _, rest = read(pose, "head", ref=True)
    return turn(qmul(now, qinv(rest)), (0.0, 1.0, 0.0))


def build(name):
    path, library = f"{DEST}/AN_Mage_{name}", unreal.EditorAssetLibrary
    if not library.does_asset_exist(path):
        library.duplicate_asset(BASE[name], path)
    source, seq = unreal.load_asset(BASE[name]), unreal.load_asset(path)
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", unreal.load_asset(MESH))
    raw = unreal.AnimPoseEvaluationOptions()      # bone places as stored in the clip: the fitted ones would be fitted twice, and the head sinks
    raw.set_editor_property("should_retarget", False)
    frames = unreal.AnimationLibrary.get_num_frames(source)
    keys = {bone: ([], [], []) for bone in [b for b, _ in RAISE] + ["clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"]}
    for frame in range(frames + 1):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_frame(source, frame, options)
        stored = unreal.AnimPoseExtensions.get_anim_pose_at_frame(source, frame, raw)
        face = looks(pose)
        axis = norm((face[1], -face[0], 0.0))      # her right-left line: turning about it lifts the face
        _, parent = read(pose, "spine_05")
        for bone, degrees in RAISE:
            half = math.radians(degrees) / 2
            _, q = read(pose, bone)
            q = qmul((axis[0] * math.sin(half), axis[1] * math.sin(half), 0.0, math.cos(half)), q)
            local = unreal.AnimPoseExtensions.get_bone_pose(stored, bone, unreal.AnimPoseSpaces.LOCAL)
            for track, value in zip(keys[bone], (local.translation, unreal.Quat(*qmul(qinv(parent), q)), local.scale3d)):
                track.append(value)
            parent = q
        for side, sign in (("l", 1), ("r", -1)):
            _, parent = read(pose, "spine_05")
            for bone, degrees in (("clavicle_" + side, DROP), ("upperarm_" + side, DROP - OUT[name])):
                half = math.radians(degrees) / 2 * sign
                q = qmul((0.0, math.sin(half), 0.0, math.cos(half)), read(pose, bone)[1])
                local = unreal.AnimPoseExtensions.get_bone_pose(stored, bone, unreal.AnimPoseSpaces.LOCAL)
                for track, value in zip(keys[bone], (local.translation, unreal.Quat(*qmul(qinv(parent), q)), local.scale3d)):
                    track.append(value)
                parent = q
    controller = seq.controller
    controller.open_bracket("Mage head")
    for bone, (p, r, s) in keys.items():
        controller.add_bone_curve(bone)
        controller.set_bone_track_keys(bone, p, r, s)
    controller.close_bracket()
    library.save_loaded_asset(seq)
    down = [[round(-math.degrees(math.asin(looks(unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, options))[2])), 1)
             for t in (0.0, 0.3, 0.6)] for a in (source, seq)]
    high = [round(read(unreal.AnimPoseExtensions.get_anim_pose_at_time(a, 0.0, options), "head")[0][2], 1) for a in (source, seq)]
    high += [[round(read(unreal.AnimPoseExtensions.get_anim_pose_at_time(a, 0.0, options), b)[0][2], 1) for b in ("upperarm_l", "upperarm_r")] for a in (source, seq)]
    high += [[round(read(unreal.AnimPoseExtensions.get_anim_pose_at_time(a, 0.0, options), b)[0][0], 1) for b in ("hand_l", "hand_r")] for a in (source, seq)]
    return name, frames, "degrees down before, after:", down, "head and shoulder heights, hands sideways:", high


str([build(n) for n in ("Idle", "Walk", "Run")])
