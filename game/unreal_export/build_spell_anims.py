"""Run in Unreal (Play stopped, or headless): makes one clip per pressed class skill, AN_Spell_<Grenade|Nova|Ripple>.

Each is a copy of Manny's idle (body and legs kept) with the arms posed by two-bone IK from key poses, and a turn of the
spine. HeroGear::SpellClip plays them by these names. The arm mathematics comes from build_medic_cast_anims.py.
Component space: x left+, y forward, z up, feet at 0. A key: (time, right hand, left hand, spine turn in degrees, left+).
"""
import math
import unreal

HELPERS = globals().get("REPO", "D:/Projects/atlantismashup") + "/game/unreal_export/build_medic_cast_anims.py"
exec(open(HELPERS, encoding="utf-8").read().split("\ndef blend(")[0])

IDLE = ANIMS + "MM_Idle"
R, L = (-27, 14, 98), (27, 14, 98)
SPELLS = {
    # the rifle stays in his right hand: the left arm throws overarm
    "Grenade": [(0.0, (-20, 24, 108), (24, 18, 104), 0), (0.14, (-22, 22, 108), (32, -14, 158), 22),
                (0.26, (-24, 20, 106), (14, 48, 146), -18), (0.42, (-22, 22, 106), (6, 42, 104), -14), (0.70, (-20, 24, 108), (24, 18, 104), 0)],
    # both hands gather at the chest, then push out to the sides and up
    "Nova": [(0.0, R, L, 0), (0.15, (-10, 28, 118), (10, 28, 118), 0), (0.32, (-44, 30, 150), (44, 30, 150), 0),
             (0.55, (-46, 28, 148), (46, 28, 148), 0), (0.85, R, L, 0)],
    # the stick hand calls the drone's wave: up, then down in front
    "Ripple": [(0.0, R, (22, 24, 104), 0), (0.18, (-27, 14, 102), (24, 18, 172), 6), (0.34, (-28, 16, 104), (20, 46, 116), -8),
               (0.50, (-28, 16, 104), (20, 44, 114), -8), (0.80, R, (22, 24, 104), 0)],
}


def mix(keys, t):
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = max(0.0, (t - a[0]) / (b[0] - a[0]))
            k = k * k * (3 - 2 * k)
            return v(a[1], sub(b[1], a[1]), k), v(a[2], sub(b[2], a[2]), k), a[3] + (b[3] - a[3]) * k
    return keys[-1][1:]


def reach(pose, side, target, spin):
    """Local rotations of upper arm, lower arm and hand with the hand on target; the wrist keeps its idle bend."""
    pivot, _ = read(pose, "spine_03")
    turned = lambda p: v(turn(spin, sub(p, pivot)), pivot)
    _, parent = read(pose, "clavicle_" + side)
    parent = qmul(spin, parent)
    points, quats = zip(*(read(pose, b + side) for b in ("upperarm_", "lowerarm_", "hand_")))
    s, e, h = map(turned, points)
    qu, ql, qh = (qmul(spin, q) for q in quats)
    a, b = math.dist(s, e), math.dist(e, h)
    d = sub(target, s)
    want = math.sqrt(dot(d, d))
    far = min(max(want, abs(a - b) + 1.0), a + b - 0.5)
    d = norm(d)
    along = (a * a - b * b + far * far) / (2 * far)
    pole = sub(POLE[side], s)
    side_way = norm(sub(pole, mul(d, dot(pole, d))))
    elbow = v(v(s, d, along), side_way, math.sqrt(max(0.0, a * a - along * along)))
    r1 = between(sub(e, s), sub(elbow, s))
    r2 = between(turn(r1, sub(h, e)), sub(v(s, d, far), elbow))
    qu2, ql2, qh2 = qmul(r1, qu), qmul(r2, qmul(r1, ql)), qmul(r2, qmul(r1, qh))
    return (qmul(qinv(parent), qu2), qmul(qinv(qu2), ql2), qmul(qinv(ql2), qh2)), max(0.0, want - far)


def build_spell(name, keys):
    path = f"{DEST}/AN_Spell_{name}"
    library = unreal.EditorAssetLibrary
    if not library.does_asset_exist(path):
        library.duplicate_asset(IDLE, path)
    source, seq = unreal.load_asset(IDLE), unreal.load_asset(path)
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", unreal.load_asset(MESH))
    rate = unreal.AnimationLibrary.get_num_frames(source) / source.get_editor_property("sequence_length")
    frames = round(keys[-1][0] * rate)
    bones = ["spine_03"] + [f"{b}_{s}" for s in "rl" for b in ("upperarm", "lowerarm", "hand")]
    tracks = {b: ([], [], []) for b in bones}
    short = 0.0
    for frame in range(frames + 1):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_frame(source, frame, options)
        right, left, angle = mix(keys, frame / rate)
        half = math.radians(angle) / 2
        spin = (0.0, 0.0, -math.sin(half), math.cos(half))
        _, below = read(pose, "spine_02")
        _, chest = read(pose, "spine_03")
        local = {"spine_03": qmul(qinv(below), qmul(spin, chest))}
        for side, target in (("r", right), ("l", left)):
            rotations, missed = reach(pose, side, target, spin)
            short = max(short, missed)
            local.update(zip((f"{b}_{side}" for b in ("upperarm", "lowerarm", "hand")), rotations))
        for bone, q in local.items():
            # the clip's own raw translation: the evaluated one is retargeted and would move the joints
            raw = unreal.AnimationLibrary.get_bone_pose_for_frame(source, bone, frame, False)
            p, r, s = tracks[bone]
            p.append(raw.translation)
            r.append(unreal.Quat(*q))
            s.append(raw.scale3d)
    controller = seq.controller
    controller.open_bracket("Spell")
    controller.set_number_of_frames(unreal.FrameNumber(frames))
    for bone, (p, r, s) in tracks.items():
        controller.add_bone_curve(bone)
        controller.set_bone_track_keys(bone, p, r, s)
    controller.close_bracket()
    library.save_loaded_asset(seq)
    gaps = []
    for time, right, left, _ in keys:
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, min(time, frames / rate), options)
        gaps.append(tuple(round(math.dist(read(pose, "hand_" + s)[0], t), 1) for s, t in (("r", right), ("l", left))))
    return name, frames, round(seq.get_editor_property("sequence_length"), 2), "short", round(short, 1), "gaps", gaps


SPELL_RESULT = str([build_spell(n, k) for n, k in SPELLS.items()])
unreal.log("SPELLRESULT " + SPELL_RESULT)
SPELL_RESULT
