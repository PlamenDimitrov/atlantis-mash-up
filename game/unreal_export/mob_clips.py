"""Animation clips for the monsters, as pure functions: clip(t) -> (pose, offset).

pose   {bone: (rx, ry, rz)} degrees, rotations about the WORLD axes at rest (x: sideways, y: forwards/back, z: up).
offset (x, y, z) metres: how far the pelvis moves in the world.
At rest a bone pointing down (a leg, an arm) swung by a NEGATIVE rx goes forwards (front is -Y), by a positive rx goes
backwards. A bone pointing up or forwards (spine, neck) tipped by a POSITIVE rx leans forwards / nose down.
Humanoid clips are for Manny's skeleton, beast clips for the quadruped of build_beasts.py. Frames at 30 fps.
"""
import math

TAU = math.tau


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def blend(keys, t):
    """keys: [(time, pose, offset)] with time 0..1: eased interpolation between neighbours."""
    for (t0, p0, o0), (t1, p1, o1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = smooth((t - t0) / (t1 - t0 or 1))
            pose = {}
            for bone in set(p0) | set(p1):
                a, b = p0.get(bone, (0, 0, 0)), p1.get(bone, (0, 0, 0))
                pose[bone] = tuple(x + (y - x) * k for x, y in zip(a, b))
            return pose, tuple(x + (y - x) * k for x, y in zip(o0, o1))
    return keys[-1][1], keys[-1][2]


Z3 = (0, 0, 0)

# ---- two-legged (Manny) ---------------------------------------------------------------------------------------


def h_attack(t):
    wind = {"upperarm_r": (-165, 0, 0), "lowerarm_r": (-55, 0, 0), "upperarm_l": (-70, 0, 12), "lowerarm_l": (-45, 0, 0),
            "spine_03": (-12, 0, 0), "spine_05": (-10, 0, 0), "head": (-8, 0, 0), "thigh_l": (8, 0, 0), "thigh_r": (-8, 0, 0)}
    hit = {"upperarm_r": (-45, 0, 0), "lowerarm_r": (-12, 0, 0), "upperarm_l": (-40, 0, 12), "lowerarm_l": (-20, 0, 0),
           "spine_03": (20, 0, 0), "spine_05": (14, 0, 0), "head": (8, 0, 0), "pelvis": (6, 0, 0), "thigh_l": (-18, 0, 0),
           "thigh_r": (14, 0, 0), "calf_l": (10, 0, 0)}
    follow = {k: tuple(v * 0.6 for v in val) for k, val in hit.items()}
    return blend([(0, {}, Z3), (0.32, wind, (0, 0.02, 0)), (0.5, hit, (0, -0.12, -0.04)), (0.72, follow, (0, -0.1, -0.03)), (1.0, {}, Z3)], t)


def h_hit(t):
    flinch = {"spine_03": (-16, 0, 0), "spine_05": (-8, 0, 0), "head": (-18, 0, 0), "upperarm_l": (15, 0, 10), "upperarm_r": (15, 0, -10)}
    return blend([(0, {}, Z3), (0.25, flinch, (0, 0.06, -0.02)), (1.0, {}, Z3)], t)


def h_death(t):
    stagger = {"spine_03": (10, 0, 0), "head": (14, 0, 0), "upperarm_l": (20, 0, 10), "upperarm_r": (20, 0, -10)}
    down = {"pelvis": (-88, 0, 0), "spine_03": (-6, 0, 0), "head": (-12, 0, 0), "thigh_l": (8, 0, 10), "thigh_r": (6, 0, -10), "calf_l": (-14, 0, 0),
            "calf_r": (-8, 0, 0), "upperarm_l": (28, 0, 28), "upperarm_r": (28, 0, -28), "lowerarm_l": (-14, 0, 0), "lowerarm_r": (-10, 0, 0)}
    return blend([(0, {}, Z3), (0.3, stagger, (0, 0.05, -0.05)), (0.8, down, (0, 0.2, -0.78)), (1.0, down, (0, 0.2, -0.78))], t)


# ---- four-legged ----------------------------------------------------------------------------------------------

def _legs(theta_fl, a_up, a_low, a_paw=0.5, hind_up=None):
    pose = {}
    return pose


def b_walk(t, amp=1.0, speed=1):
    pose, off = {}, (0, 0, 0.012 * math.sin(2 * TAU * t * speed) * amp)
    a = TAU * t * speed
    for s, (fl_ph, hl_ph) in (("l", (0.0, math.pi)), ("r", (math.pi, 0.0))):
        for pre, ph, up, low in (("fl", fl_ph, 24, 40), ("hl", hl_ph + math.pi, 22, 36)):
            th = a + ph
            swing = max(0.0, -math.cos(th))
            u = up * amp * math.sin(th)
            lo = low * amp * swing
            pose[f"{pre}_upper_{s}"] = (u, 0, 0)
            pose[f"{pre}_lower_{s}"] = (lo if pre == "fl" else -lo * 0.9, 0, 0)
            pose[f"{pre}_paw_{s}"] = (-lo * 0.4 if pre == "fl" else lo * 0.5, 0, 0)
    pose["spine_01"] = (2.5 * amp * math.sin(2 * a), 0, 3 * amp * math.sin(a))
    pose["spine_02"] = (-2.5 * amp * math.sin(2 * a), 0, -3 * amp * math.sin(a))
    pose["neck_01"] = (3 * math.sin(2 * a + 1), 0, 4 * math.sin(a))
    pose["head"] = (-2 * math.sin(2 * a + 1), 0, 0)
    for i, bone in enumerate(("tail_01", "tail_02", "tail_03")):
        pose[bone] = (0, 0, 14 * math.sin(a - i * 0.8))
    pose["wing_l_01"] = (0, 0, 0)
    return pose, off


def b_run(t):
    a = TAU * t
    pose, off = {}, (0, 0, 0.05 * math.sin(a * 2 + 1.0))
    phase = {"fl": 0.0, "fr": 0.3, "hl": math.pi * 1.0, "hr": math.pi * 1.3}
    for s in "lr":
        for pre in ("fl", "hl"):
            th = a + phase[pre[0] + ("l" if s == "l" else "r")] * 1.0
            swing = max(0.0, -math.cos(th))
            pose[f"{pre}_upper_{s}"] = (44 * math.sin(th), 0, 0)
            pose[f"{pre}_lower_{s}"] = (70 * swing if pre == "fl" else -64 * swing, 0, 0)
            pose[f"{pre}_paw_{s}"] = (-30 * swing if pre == "fl" else 34 * swing, 0, 0)
    pose["spine_01"] = (-9 * math.sin(a + 1.2), 0, 0)
    pose["spine_02"] = (9 * math.sin(a + 1.2), 0, 0)
    pose["neck_01"] = (8 * math.sin(a + 2.0), 0, 0)
    for i, bone in enumerate(("tail_01", "tail_02", "tail_03")):
        pose[bone] = (-8, 0, 8 * math.sin(a * 2 - i))
    for s in ("l", "r"):
        pose[f"wing_{s}_01"] = (0, 0, 0)
    return pose, off


def b_idle(t):
    a = TAU * t
    pose = {"spine_01": (1.2 * math.sin(a), 0, 0), "spine_02": (1.5 * math.sin(a + 0.4), 0, 0), "spine_03": (-1.2 * math.sin(a + 0.8), 0, 0),
            "neck_01": (3 * math.sin(a + 1.2), 0, 5 * math.sin(a * 2)), "head": (2 * math.sin(a + 2), 0, 6 * math.sin(a)),
            "jaw": (4 + 3 * math.sin(a * 3), 0, 0)}
    for i, bone in enumerate(("tail_01", "tail_02", "tail_03")):
        pose[bone] = (0, 0, 14 * math.sin(a - i * 0.9))
    for s, sx in (("l", 1), ("r", -1)):
        pose[f"wing_{s}_01"] = (0, sx * 3 * math.sin(a), 0)
    return pose, (0, 0, 0.004 * math.sin(a))


def b_attack(t):
    wind = {"spine_03": (-26, 0, 0), "spine_02": (-8, 0, 0), "neck_01": (-14, 0, 0), "head": (-10, 0, 0), "jaw": (38, 0, 0),
            "fl_upper_l": (-60, 0, 0), "fl_upper_r": (-60, 0, 0), "fl_lower_l": (50, 0, 0), "fl_lower_r": (50, 0, 0),
            "hl_upper_l": (10, 0, 0), "hl_upper_r": (10, 0, 0), "tail_01": (-14, 0, 0), "wing_l_01": (0, 10, 0), "wing_r_01": (0, -10, 0)}
    bite = {"spine_03": (22, 0, 0), "spine_02": (8, 0, 0), "neck_01": (22, 0, 0), "head": (12, 0, 0), "jaw": (4, 0, 0),
            "fl_upper_l": (-28, 0, 0), "fl_upper_r": (-28, 0, 0), "fl_lower_l": (24, 0, 0), "fl_lower_r": (24, 0, 0),
            "hl_upper_l": (-16, 0, 0), "hl_upper_r": (-16, 0, 0), "hl_lower_l": (-14, 0, 0), "hl_lower_r": (-14, 0, 0), "tail_01": (10, 0, 0)}
    follow = {k: tuple(v * 0.5 for v in val) for k, val in bite.items()}
    return blend([(0, {}, Z3), (0.3, wind, (0, 0.1, 0.06)), (0.48, bite, (0, -0.3, -0.04)), (0.72, follow, (0, -0.2, 0)), (1.0, {}, Z3)], t)


def b_hit(t):
    flinch = {"spine_03": (-8, 0, 0), "neck_01": (-18, 0, 4), "head": (-12, 0, 0), "jaw": (20, 0, 0), "tail_01": (0, 0, 20)}
    return blend([(0, {}, Z3), (0.25, flinch, (0, 0.08, -0.02)), (1.0, {}, Z3)], t)


def b_death(t):
    stagger = {"spine_03": (8, 0, 0), "neck_01": (12, 0, 0), "head": (10, 0, 0), "fl_upper_l": (-10, 0, 0), "fl_upper_r": (-10, 0, 0)}
    down = {"pelvis": (0, 84, 0), "neck_01": (10, 0, 0), "head": (6, 0, 12), "jaw": (28, 0, 0), "fl_upper_l": (-38, 0, 0), "fl_upper_r": (-30, 0, 0),
            "fl_lower_l": (16, 0, 0), "fl_lower_r": (22, 0, 0), "hl_upper_l": (28, 0, 0), "hl_upper_r": (22, 0, 0), "hl_lower_l": (-18, 0, 0),
            "hl_lower_r": (-24, 0, 0), "tail_01": (0, 0, 24), "tail_02": (0, 0, 18), "wing_l_01": (0, 40, 0), "wing_r_01": (0, 20, 0)}
    return blend([(0, {}, Z3), (0.3, stagger, (0, 0.1, -0.04)), (0.75, down, (0.0, 0.0, -0.6)), (1.0, down, (0.0, 0.0, -0.6))], t)


HUMANOID = {"AN_Mob_Attack": (h_attack, 45), "AN_Mob_Hit": (h_hit, 18), "AN_Mob_Death": (h_death, 60)}
BEAST = {"AN_Beast_Idle": (b_idle, 60), "AN_Beast_Walk": (lambda t: b_walk(t), 30), "AN_Beast_Run": (b_run, 24),
         "AN_Beast_Attack": (b_attack, 36), "AN_Beast_Hit": (b_hit, 18), "AN_Beast_Death": (b_death, 50)}
LOOPING = {"AN_Beast_Idle", "AN_Beast_Walk", "AN_Beast_Run"}
