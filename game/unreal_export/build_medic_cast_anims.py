"""Run in the open editor (Play stopped): makes the Medic's own clips AN_Medic_Idle / _Walk / _Run / _Shoot.

Each is a copy of an unarmed Manny clip (body and legs kept) with the arms posed by two-bone IK: the relic held at her
right side; the left arm hangs as Manny's does. _Shoot is the spell: the relic is raised, pushed forward, held, lowered.
Component space: x left+, y forward, z up, feet at 0.
"""
import math
import unreal

DEST = "/Game/Characters/HeroSimple"
ANIMS = "/Game/Characters/Mannequins/Anims/Unarmed/"
BASE = {"Idle": ANIMS + "MM_Idle", "Walk": ANIMS + "Walk/MF_Unarmed_Walk_Fwd", "Run": ANIMS + "Jog/MF_Unarmed_Jog_Fwd",
        "Shoot": ANIMS + "MM_Idle"}
MESH = "/Game/Items/MedicHQ/SKM_Medic_Head"
# where the relic and the stick point in the bind pose (they are one with their hands)
ITEM = {"r": (-0.1, 0.6, 0.8), "l": (0.0, 0.825, 0.522)}
POLE = {"r": (-30.0, -60.0, 104.0), "l": (60.0, -35.0, 112.0)}
LOWER = math.radians(7)      # her shoulders hang this much lower than Manny's (about 2 cm)
CLOSE = math.radians(9)
RELIC_RUNS, WRIST = (0.0, 0.8, 0.6), math.radians(55)     # most the wrist may turn
# (time, right hand, relic direction, left hand, stick direction)
HOLD = (0.0, (-24, 22, 101), (0, .45, .89), (22, 24, 104), (0, .25, .97))
CAST = [HOLD,
        (0.17, (-25, 12, 140), (0, -.15, .99), (20, 30, 118), (0, .2, .98)),
        (0.30, (-15, 44, 132), (0, .97, .25), (15, 36, 122), (0, .35, .94)),
        (0.55, (-15, 41, 133), (0, .95, .3), (15, 34, 122), (0, .35, .94)),
        (0.80,) + HOLD[1:]]


def v(a, b, s=1.0): return tuple(x + y * s for x, y in zip(a, b))
def sub(a, b): return v(a, b, -1.0)
def mul(a, s): return tuple(x * s for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return mul(a, 1.0 / max(1e-9, math.sqrt(dot(a, a))))


def qmul(a, b):     # b first, then a, as FQuat
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qinv(q): return (-q[0], -q[1], -q[2], q[3])
def turn(q, p): return qmul(qmul(q, (p[0], p[1], p[2], 0.0)), qinv(q))[:3]


def between(a, b):
    a, b = norm(a), norm(b)
    w = 1.0 + dot(a, b)
    q = (*cross(a, b), w) if w > 1e-6 else (1.0, 0.0, 0.0, 0.0)
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def read(pose, bone, space=unreal.AnimPoseSpaces.WORLD, ref=False):
    get = unreal.AnimPoseExtensions.get_ref_bone_pose if ref else unreal.AnimPoseExtensions.get_bone_pose
    t = get(pose, bone, space)
    p, q = t.translation, t.rotation
    return (p.x, p.y, p.z), (q.x, q.y, q.z, q.w)


def shoulder(pose, side):
    """The lowered collar bone: its rotation (component space and local), and how far the whole arm moves with it."""
    c, q = read(pose, "clavicle_" + side)
    _, local = read(pose, "clavicle_" + side, unreal.AnimPoseSpaces.LOCAL)
    s, _ = read(pose, "upperarm_" + side)
    half = (LOWER if s[0] > c[0] else -LOWER) / 2
    down = (0.0, math.sin(half), 0.0, math.cos(half))
    lowered = qmul(down, q)
    return lowered, qmul(qmul(local, qinv(q)), lowered), sub(turn(down, sub(s, c)), sub(s, c))


def arm(pose, side, target, direction):
    """Local rotations of upper arm, lower arm and hand that put the hand on target with its item along direction."""
    parent, _, moved = shoulder(pose, side)
    s, qu = read(pose, "upperarm_" + side)
    e, ql = read(pose, "lowerarm_" + side)
    h, qh = read(pose, "hand_" + side)
    s, e, h = v(s, moved), v(e, moved), v(h, moved)
    _, bind = read(pose, "hand_" + side, ref=True)
    a, b = math.dist(s, e), math.dist(e, h)
    d = sub(target, s)
    far = min(max(math.sqrt(dot(d, d)), abs(a - b) + 1.0), a + b - 0.5)
    d = norm(d)
    along = (a * a - b * b + far * far) / (2 * far)
    pole = sub(POLE[side], s)
    side_way = norm(sub(pole, mul(d, dot(pole, d))))
    elbow = v(v(s, d, along), side_way, math.sqrt(max(0.0, a * a - along * along)))
    wrist = v(s, d, far)
    r1 = between(sub(e, s), sub(elbow, s))
    qu2, ql1 = qmul(r1, qu), qmul(r1, ql)
    r2 = between(turn(r1, sub(h, e)), sub(wrist, elbow))
    ql2 = qmul(r2, ql1)
    carried = qmul(r2, qmul(r1, qh))
    axis = turn(qmul(carried, qinv(bind)), ITEM[side])
    qh2 = qmul(between(axis, direction), carried)
    return qmul(qinv(parent), qu2), qmul(qinv(qu2), ql2), qmul(qinv(ql2), qh2)


def swing(pose, side, close=0.0):
    """Walking and running: Manny's own arms. Only the right wrist turns, part of the way, so the relic leans forward."""
    parent, _, _ = shoulder(pose, side)
    _, qu = read(pose, "upperarm_" + side)
    _, ql = read(pose, "lowerarm_" + side)
    _, qh = read(pose, "hand_" + side)
    if close:       # standing: the upper arm hangs this much nearer to her body; the forearm keeps its direction
        half = (close if side == "l" else -close) / 2
        qu = qmul((0.0, math.sin(half), 0.0, math.cos(half)), qu)
    if side == "r":
        _, bind = read(pose, "hand_r", ref=True)
        axis = norm(turn(qmul(qh, qinv(bind)), ITEM["r"]))
        lean = between(axis, RELIC_RUNS)
        angle = 2 * math.acos(max(-1.0, min(1.0, lean[3])))
        if angle > WRIST:
            k = math.sin(WRIST / 2) / math.sin(angle / 2)
            lean = (lean[0] * k, lean[1] * k, lean[2] * k, math.cos(WRIST / 2))
        qh = qmul(lean, qh)
    return qmul(qinv(parent), qu), qmul(qinv(qu), ql), qmul(qinv(ql), qh)


def blend(keys, t):
    for first, second in zip(keys, keys[1:]):
        if t <= second[0]:
            k = max(0.0, (t - first[0]) / (second[0] - first[0]))
            k = k * k * (3 - 2 * k)
            return [v(a, sub(b, a), k) for a, b in zip(first[1:], second[1:])]
    return list(keys[-1][1:])


def build(name):
    path = f"{DEST}/AN_Medic_{name}"
    library = unreal.EditorAssetLibrary
    if not library.does_asset_exist(path):
        library.duplicate_asset(BASE[name], path)
    source, seq = unreal.load_asset(BASE[name]), unreal.load_asset(path)
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", unreal.load_asset(MESH))
    frames = unreal.AnimationLibrary.get_num_frames(source)
    length = source.get_editor_property("sequence_length")
    bones = [f"{b}_{s}" for s in "rl" for b in ("clavicle", "upperarm", "lowerarm", "hand")]
    keys = {b: ([], [], []) for b in bones}
    hands = []
    for frame in range(frames + 1):
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_frame(source, frame, options)
        t = frame * length / max(1, frames)
        if name in ("Walk", "Run"):
            arms = [(side, swing(pose, side)) for side in "rl"]
        else:
            if name == "Shoot":
                right, relic, left, stick = blend(CAST, t)
            else:
                _, right, relic, left, stick = HOLD
                sway = math.sin(t / length * math.tau) * 0.7
                right, left = v(right, (0, 0, 1), sway), v(left, (0, 0, 1), -sway * 0.6)
            arms = [("r", arm(pose, "r", right, norm(relic))), ("l", swing(pose, "l", CLOSE))]      # the left hand is empty: Manny's own arm
        for side, rotations in arms:
            for bone, q in zip(("clavicle", "upperarm", "lowerarm", "hand"), (shoulder(pose, side)[1], *rotations)):
                local = unreal.AnimPoseExtensions.get_bone_pose(pose, f"{bone}_{side}", unreal.AnimPoseSpaces.LOCAL)
                p, r, s = keys[f"{bone}_{side}"]
                # the pose is already fitted to her body; the collar bone would be fitted (stretched) a second time, so its own raw place is kept
                p.append(unreal.AnimationLibrary.get_bone_pose_for_frame(source, f"{bone}_{side}", frame, False).translation
                         if bone == "clavicle" else local.translation)
                r.append(unreal.Quat(*q))
                s.append(local.scale3d)
    controller = seq.get_editor_property("controller") if hasattr(seq, "controller") else seq.controller
    controller.open_bracket("Medic arms")
    for bone, (p, r, s) in keys.items():
        controller.add_bone_curve(bone)
        controller.set_bone_track_keys(bone, p, r, s)
    controller.close_bracket()
    library.save_loaded_asset(seq)
    check = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, 0.4 if name == "Shoot" else 0.0, options)
    hands = [tuple(round(x) for x in read(check, "hand_" + s)[0]) for s in "rl"]
    before = unreal.AnimPoseExtensions.get_anim_pose_at_time(source, 0.4 if name == "Shoot" else 0.0, options)
    drop = [round(read(before, "upperarm_" + s)[0][2] - read(check, "upperarm_" + s)[0][2], 1) for s in "rl"]
    return name, frames, round(length, 2), hands, "shoulders lower by", drop


str([build(n) for n in BASE])
