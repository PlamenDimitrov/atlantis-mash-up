"""Run in the open editor (Play stopped): makes AN_WaterGun_Idle / _Walk / _Run, the Rifle hero's clips for the HQ water rifle.

Each is a copy of the clip he used before with both arms moved, by two-bone IK: shoulders and arms reach out so that the
gun stays well clear of his chest, seen from above too (SHOULDER, PUSH, SWING, DIP), and it
is rolled about its barrel to stand upright instead of leaning its top on his beard (UPRIGHT), and the front fist closes round the water rifle's barrel in every frame. The gun is skinned to the
right hand, so the barrel follows that hand.
"""
import math
import os
import unreal

# the vector and pose helpers are the Medic script's
_src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "../../game/unreal_export/build_medic_cast_anims.py"), encoding="utf-8").read()
exec(_src[_src.index("def v(a, b"):_src.index("def arm(pose")])

DEST = "/Game/Characters/HeroSimple"
ANIMS = "/Game/Characters/Mannequins/Anims/Rifle/"
BASE = {"Idle": DEST + "/AN_Rifle_ShoulderIdle", "Walk": ANIMS + "Walk/MF_Rifle_Walk_Fwd", "Run": ANIMS + "Jog/MF_Rifle_Jog_Fwd"}
MESH = "/Game/Items/RifleHQ/SKM_Rifle_Head"
# Measured on the fitted gun, from the right hand in the bind pose (cm): the barrel's middle 33 cm ahead of the
# trigger grip (the thin part between the valves and the glowing rings; the body behind it is too thick for his fist), and the gun's own "up" there.
BARREL, UP = (-14.8, 39.8, -4.5), (0.675, 0.593, 0.442)
MUZZLE = (-0.61, 0.783, -0.12)   # the way the barrel points in the bind pose
FIST = (1.9, 3.8, -6.0)      # middle of the left fist from hand_l in the bind pose
UNDER = 6.0                  # the fist sits this far under the barrel's middle: the barrel is 8 cm thick, so it rests in the palm
# His arms are 41 cm long: a hand further out than that leaves the gun (build() prints how short an arm falls).
PUSH = (3.0, -3.0, -3.0)     # the right hand from where the old clip has it (cm): to his left, forward, up
ELBOW = (-69.0, 18.0, 111.0)   # the right elbow points here: outward, so the forearm lies beside the stock and not in it
SWING = 8.0                  # the muzzle turns this much from his left to the front (degrees)
SHOULDER = 10.0              # both collar bones turn this much forward (degrees), for more reach
UPRIGHT = 1.0                # how much of the gun's lean is taken out: 1 = it stands straight
DIP = 6.0                    # the muzzle dips this much (degrees)


def reach(s, e, h, target, pole, parent, qu, ql, qh):
    """Two-bone IK: the local turns of upper arm, lower arm and hand that bring the wrist to target, and how short it falls."""
    a, b = math.dist(s, e), math.dist(e, h)
    d = sub(target, s)
    want = math.sqrt(dot(d, d))
    far = min(max(want, abs(a - b) + 1.0), a + b - 0.5)
    d = norm(d)
    along = (a * a - b * b + far * far) / (2 * far)
    pole = sub(pole, s)
    side = norm(sub(pole, mul(d, dot(pole, d))))
    elbow = v(v(s, d, along), side, math.sqrt(max(0.0, a * a - along * along)))
    wrist = v(s, d, far)
    r1 = between(sub(e, s), sub(elbow, s))
    r2 = between(turn(r1, sub(h, e)), sub(wrist, elbow))
    qu2, ql2 = qmul(r1, qu), qmul(r2, qmul(r1, ql))
    return (qmul(qinv(parent), qu2), qmul(qinv(qu2), ql2), qmul(qinv(ql2), qh)), want - far


def carry(name, seq, source, frames, options):
    """Walk and run: the arms of the standing clip, so both hands stay on the gun while the legs move."""
    idle = unreal.AnimPoseExtensions.get_anim_pose_at_frame(unreal.load_asset(DEST + "/AN_WaterGun_Idle"), 0, options)
    bones = [f"{b}_{s}" for s in "rl" for b in ("clavicle", "upperarm", "lowerarm", "hand")]
    standing = unreal.load_asset(DEST + "/AN_WaterGun_Idle")
    held = {b: unreal.AnimationLibrary.get_bone_pose_for_frame(standing, b, 0, False) for b in bones}
    controller = seq.get_editor_property("controller") if hasattr(seq, "controller") else seq.controller
    controller.open_bracket("Arms of the standing pose")
    for bone in bones:
        t = held[bone]
        controller.add_bone_curve(bone)
        own = unreal.AnimationLibrary.get_bone_pose_for_frame(source, bone, 0, False)     # the clip's own offsets
        controller.set_bone_track_keys(bone, [own.translation] * (frames + 1), [t.rotation] * (frames + 1),
                                       [own.scale3d] * (frames + 1))
    # This clip's shoulders sit a little differently, so bring the front fist back to the barrel. Both arms are still
    # against the chest here, so one correction holds for every frame.
    pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, 0.0, options)
    (s, qu), (e, ql), (h, qh) = (read(pose, b + "_l") for b in ("upperarm", "lowerarm", "hand"))
    _, fist, goal = measure(pose, exact=True)
    turns, missed = reach(s, e, h, v(h, sub(goal, fist)), v(e, (5.0, 0.0, -10.0)), read(pose, "clavicle_l")[1], qu, ql, qh)
    for bone, q in zip(("upperarm_l", "lowerarm_l", "hand_l"), turns):
        own = unreal.AnimationLibrary.get_bone_pose_for_frame(source, bone, 0, False)
        controller.set_bone_track_keys(bone, [own.translation] * (frames + 1), [unreal.Quat(*q)] * (frames + 1),
                                       [own.scale3d] * (frames + 1))
    controller.close_bracket()
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    check = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, 0.0, options)
    return name, frames, measure(check), "short", round(missed, 1)


def measure(check, exact=False):
    """How far the front fist is from its place under the barrel (cm), and the wrist and fist positions."""
    hr, qr = read(check, "hand_r")
    gun = qmul(qr, qinv(read(check, "hand_r", ref=True)[1]))
    hl, ql = read(check, "hand_l")
    fist = v(hl, turn(qmul(ql, qinv(read(check, "hand_l", ref=True)[1])), FIST))
    goal = v(v(hr, turn(gun, BARREL)), turn(gun, UP), -UNDER)
    if exact:
        return 0.0, fist, goal
    return round(math.dist(fist, goal), 1), [round(x) for x in fist], [round(x) for x in goal]


def build(name):
    path = f"{DEST}/AN_WaterGun_{name}"
    library = unreal.EditorAssetLibrary
    if not library.does_asset_exist(path):
        library.duplicate_asset(BASE[name], path)
    source, seq = unreal.load_asset(BASE[name]), unreal.load_asset(path)
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", unreal.load_asset(MESH))
    frames = unreal.AnimationLibrary.get_num_frames(source)
    if name != "Idle":
        return carry(name, seq, source, frames, options)
    bones = ("clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r")
    down, round_ = math.radians(DIP) / 2, math.radians(SWING) / 2
    # the gun lies across him, so its muzzle dips about his forward axis
    swing = qmul((0.0, 0.0, math.sin(round_), math.cos(round_)), (0.0, math.sin(down), 0.0, math.cos(down)))
    keys = {b: ([], [], []) for b in bones}
    short = short_r = 0.0
    roll, lean = None, 0.0
    for frame in range(frames + 1):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_frame(source, frame, options)

        def arm(side, target, pole, hand):
            """The collar bone turned forward and the arm bent to the target: their local turns."""
            half = math.radians(SHOULDER if side == "l" else -SHOULDER) / 2
            ahead = (0.0, 0.0, math.sin(half), math.cos(half))
            c, qc = read(pose, "clavicle_" + side)
            _, local = read(pose, "clavicle_" + side, unreal.AnimPoseSpaces.LOCAL)
            (s, qu), (e, ql), (h, _) = (read(pose, b + side) for b in ("upperarm_", "lowerarm_", "hand_"))
            s, e, h = (v(c, turn(ahead, sub(x, c))) for x in (s, e, h))
            collar = qmul(ahead, qc)
            turns, missed = reach(s, e, h, target, pole, collar, qmul(ahead, qu), qmul(ahead, ql), hand)
            return qmul(qmul(local, qinv(qc)), collar), turns, missed

        hr, qr = read(pose, "hand_r")
        _, qr0 = read(pose, "hand_r", ref=True)
        held, qheld = v(hr, PUSH), qmul(swing, qr)
        if roll is None:           # from the first frame, so the clip keeps its own sway
            gun = qmul(qheld, qinv(qr0))
            way, top = norm(turn(gun, MUZZLE)), norm(turn(gun, UP))
            straight = norm(sub((0.0, 0.0, 1.0), mul(way, way[2])))
            lean = math.atan2(dot(cross(top, straight), way), dot(top, straight))
            half = lean * UPRIGHT / 2
            roll = (*mul(way, math.sin(half)), math.cos(half))
        qheld = qmul(roll, qheld)
        collar_r, right, missed = arm("r", held, ELBOW, qheld)
        short_r = max(short_r, missed)
        gun = qmul(qheld, qinv(qr0))
        barrel = v(held, turn(gun, BARREL))
        h, qh = read(pose, "hand_l")
        _, qh0 = read(pose, "hand_l", ref=True)
        qh = qmul(swing, qh)       # the front hand turns with the gun
        last_target = sub(v(barrel, turn(gun, UP), -UNDER), turn(qmul(qh, qinv(qh0)), FIST))
        collar_l, left, missed = arm("l", last_target, (55.0, 10.0, 80.0), qh)
        short = max(short, missed)
        for bone, q in zip(bones, (collar_l, *left, collar_r, *right)):
            local = unreal.AnimationLibrary.get_bone_pose_for_frame(source, bone, frame, False)
            p, r, sc = keys[bone]
            p.append(local.translation)
            r.append(unreal.Quat(*q))
            sc.append(local.scale3d)
    controller = seq.get_editor_property("controller") if hasattr(seq, "controller") else seq.controller
    controller.open_bracket("Front hand on the water rifle")
    for bone, (p, r, sc) in keys.items():
        controller.add_bone_curve(bone)
        controller.set_bone_track_keys(bone, p, r, sc)
    controller.close_bracket()
    library.save_loaded_asset(seq)
    check = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, 0.0, options)
    wrist_now = [round(x) for x in read(check, "hand_l")[0]]
    return name, frames, measure(check), "lean", round(math.degrees(lean)), "short left/right", round(short, 1), round(short_r, 1), "wrist", wrist_now, [round(x) for x in last_target]


str([build(n) for n in BASE])
