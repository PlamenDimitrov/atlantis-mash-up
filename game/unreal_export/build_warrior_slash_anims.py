"""Run in Unreal (Play stopped): makes the Warrior's two sword cuts, AN_Spell_Slash (right to left) and AN_Spell_Backslash.

Copies of Manny's idle with everything that counts posed from keys: a step of the right foot with the hips going forward and
down (two-bone IK for the legs), a turn and lean of the chest, both arms by IK, and the blade pointed along a direction.
HeroGear::Slash plays them in turn; the cut strikes at 0.18 s, first and last key are the idle itself.
Component space: x left+, y forward, z up, feet at 0. A key: (time, right hand, blade, left hand, turn (left+), lean
(forward+), hips (x, y, z), step of the right foot). None for a hand is where the idle has it.
"""
import math
import unreal

HELPERS = globals().get("REPO", "D:/Projects/atlantismashup") + "/game/unreal_export/build_medic_cast_anims.py"
exec(open(HELPERS, encoding="utf-8").read().split("\ndef arm(")[0])

IDLE = ANIMS + "MM_Idle"
BLADE = (-0.324, 0.934, 0.153)       # of both his swords in the bind pose
O = (0, 0, 0)
CUTS = {
    "Slash": [(0.00, None, None, None, 0, 0, O, 0),
              (0.09, (-44, -4, 158), (-.35, -.45, .82), (22, 34, 124), -34, -5, (0, -4, -2), 6),
              (0.18, (-14, 62, 122), (-.10, .99, -.05), (32, 14, 112), 10, 12, (0, 20, -8), 42),
              (0.27, (28, 46, 94), (.88, .42, -.22), (42, -6, 106), 38, 14, (0, 24, -9), 42),
              (0.42, (26, 42, 96), (.90, .36, -.22), (40, -4, 106), 32, 10, (0, 20, -7), 42),
              (0.70, None, None, None, 0, 0, O, 0)],
    "Backslash": [(0.00, None, None, None, 0, 0, O, 0),
                  (0.09, (22, 26, 142), (.70, -.45, .55), (34, 22, 112), 36, 0, (0, -3, -2), 6),
                  (0.18, (-10, 64, 124), (.10, .99, .05), (30, 2, 108), -4, 10, (0, 20, -7), 42),
                  (0.27, (-58, 30, 112), (-.92, .38, -.08), (22, 24, 112), -36, 8, (0, 23, -8), 42),
                  (0.42, (-56, 28, 110), (-.92, .34, -.18), (22, 24, 112), -30, 6, (0, 19, -6), 42),
                  (0.70, None, None, None, 0, 0, O, 0)],
}


def about(axis, degrees):
    h = math.radians(degrees) / 2
    return (*mul(axis, math.sin(h)), math.cos(h))


def between_keys(keys, t):
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = max(0.0, (t - a[0]) / (b[0] - a[0]))
            return a[1:], b[1:], k * k * (3 - 2 * k)
    return keys[-1][1:], keys[-1][1:], 1.0


def two_bones(s, e, h, target, pole):
    """Turns for the upper and lower bone that bring h to target with the joint towards pole, and by how much it falls short."""
    a, b = math.dist(s, e), math.dist(e, h)
    d = sub(target, s)
    want = math.sqrt(dot(d, d))
    far = min(max(want, abs(a - b) + 1.0), a + b - 0.5)
    d = norm(d)
    along = (a * a - b * b + far * far) / (2 * far)
    side = sub(pole, s)
    side = norm(sub(side, mul(d, dot(side, d))))
    joint = v(v(s, d, along), side, math.sqrt(max(0.0, a * a - along * along)))
    r1 = between(sub(e, s), sub(joint, s))
    r2 = between(turn(r1, sub(h, e)), sub(v(s, d, far), joint))
    return r1, qmul(r2, r1), max(0.0, want - far)


def build_cut(name, keys):
    path = f"{DEST}/AN_Spell_{name}"
    library = unreal.EditorAssetLibrary
    if not library.does_asset_exist(path):
        library.duplicate_asset(IDLE, path)
    source, seq = unreal.load_asset(IDLE), unreal.load_asset(path)
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", unreal.load_asset(MESH))
    rate = unreal.AnimationLibrary.get_num_frames(source) / source.get_editor_property("sequence_length")
    frames = round(keys[-1][0] * rate)
    limbs = [f"{b}_{s}" for s in "rl" for b in ("upperarm", "lowerarm", "hand", "thigh", "calf", "foot")]
    tracks = {b: ([], [], []) for b in ["pelvis", "spine_03"] + limbs}
    short = 0.0
    for frame in range(frames + 1):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_frame(source, frame, options)
        at = lambda bone: read(pose, bone)
        first, second, k = between_keys(keys, frame / rate)
        idle_blade = norm(turn(qmul(at("hand_r")[1], qinv(read(pose, "hand_r", ref=True)[1])), BLADE))
        rest = (at("hand_r")[0], idle_blade, at("hand_l")[0], 0, 0, O, 0)
        a, b = ([r if x is None else x for x, r in zip(key, rest)] for key in (first, second))
        lerp = lambda i: v(a[i], sub(b[i], a[i]), k) if isinstance(a[i], tuple) else a[i] + (b[i] - a[i]) * k
        right, blade, left, angle, lean, hips, step = (lerp(i) for i in range(7))
        spin = qmul(about((0, 0, 1), -angle), about((1, 0, 0), -lean))
        pivot, chest = at("spine_03")
        local = {"spine_03": qmul(qinv(at("spine_02")[1]), qmul(spin, chest))}
        turned = lambda p: v(v(turn(spin, sub(p, pivot)), pivot), hips)
        for side, target in (("r", right), ("l", left)):
            (s, qu), (e, ql), (h, qh) = (at(f"{n}_{side}") for n in ("upperarm", "lowerarm", "hand"))
            r1, r2, missed = two_bones(turned(s), turned(e), turned(h), target, v(POLE[side], hips))
            short = max(short, missed)
            qu, ql, qh = qmul(r1, qmul(spin, qu)), qmul(r2, qmul(spin, ql)), qmul(r2, qmul(spin, qh))
            if side == "r":
                qh = qmul(between(turn(qmul(qh, qinv(read(pose, "hand_r", ref=True)[1])), BLADE), blade), qh)
            parent = qmul(spin, at("clavicle_" + side)[1])
            local[f"upperarm_{side}"], local[f"lowerarm_{side}"], local[f"hand_{side}"] = qmul(qinv(parent), qu), qmul(qinv(qu), ql), qmul(qinv(ql), qh)
            (s, qu), (e, ql), (h, qh) = (at(f"{n}_{side}") for n in ("thigh", "calf", "foot"))
            forward = step if side == "r" else 0
            lift = 9 * math.sin(math.pi * k) if side == "r" and a[6] != b[6] else 0
            r1, r2, missed = two_bones(v(s, hips), v(e, hips), v(h, hips), v(h, (0, forward, lift)), v(v(e, hips), (0, 100, 0)))
            short = max(short, missed)
            qu, ql = qmul(r1, qu), qmul(r2, ql)
            local[f"thigh_{side}"], local[f"calf_{side}"], local[f"foot_{side}"] = qmul(qinv(at("pelvis")[1]), qu), qmul(qinv(qu), ql), qmul(qinv(ql), qh)
        for bone, (p, r, s) in tracks.items():
            raw = unreal.AnimationLibrary.get_bone_pose_for_frame(source, bone, frame, False)
            q = local.get(bone)
            p.append(raw.translation + unreal.Vector(*turn(qinv(at("root")[1]), hips)) if bone == "pelvis" else raw.translation)
            r.append(unreal.Quat(*q) if q else raw.rotation)
            s.append(raw.scale3d)
    controller = seq.controller
    controller.open_bracket("Cut")
    controller.set_number_of_frames(unreal.FrameNumber(frames))
    for bone, (p, r, s) in tracks.items():
        controller.add_bone_curve(bone)
        controller.set_bone_track_keys(bone, p, r, s)
    controller.close_bracket()
    library.save_loaded_asset(seq)
    pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, 0.18, options)
    return name, frames, round(seq.get_editor_property("sequence_length"), 2), "short", round(short, 1), {b: tuple(round(c) for c in read(pose, b)[0]) for b in ("pelvis", "hand_r", "hand_l", "foot_r", "foot_l")}


SLASH_RESULT = str([build_cut(n, k) for n, k in CUTS.items()])
unreal.log("SLASHRESULT " + SLASH_RESULT)
SLASH_RESULT
