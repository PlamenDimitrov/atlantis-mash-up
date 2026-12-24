r"""Animations of the Salamander Queen (Cinder Forum): Idle, Walk, Attack and Death. She has the bones of the quadruped, but half its legs and twice
its tail, so she keeps her own skeleton and gets her own clips, as Cerberon does. The other 17 monsters use Manny or SK_Quadruped.

Run:  blender.exe -b --python game/unreal_export/clips_cinderforum.py [-- --sheet picture.png]
Writes game/characters/mobs/anims/water/AN_SalamanderQueen_<Clip>.fbx, where import_water_mobs.py looks for them. Uses build_water_mob_clips.py.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
base = {"__name__": "clips", "__file__": os.path.join(HERE, "build_water_mob_clips.py")}
code = open(base["__file__"], encoding="utf-8").read()
exec(compile(code[:code.rindex("\nmain()")], base["__file__"], "exec"), base)
ease, strike, HIT = base["ease"], base["strike"], base["HIT"]
sin, cos, tau, Vector = base["sin"], base["cos"], base["tau"], base["Vector"]
LEGS = (("fl", "l", 0), ("hl", "r", 0), ("fl", "r", .5), ("hl", "l", .5))          # a lizard: opposite legs step together


def salamander(clip, t, size):
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        w = 9 if walk else 3
        p["pelvis"] = [("Z", w * .7 * sin(tau * t))]                                # the whole body bends like a snake
        p["spine_02"], p["spine_03"] = [("Z", -w * .8 * sin(tau * t))], [("Z", -w * .8 * sin(tau * t - .4))]
        p["neck_01"], p["head"] = [("Z", w * .6 * sin(tau * t - .8)), ("X", 0 if walk else 2.5 * sin(tau * t))], [("Z", w * .5 * sin(tau * t - 1))]
        p["jaw"] = [("X", 4 + 4 * sin(tau * t + 1))]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("Z", (13 if walk else 8) * sin(tau * t - i * .9))]
        if walk:
            for leg, s, half in LEGS:
                a = tau * (t + half)
                p[f"{leg}_upper_{s}"], p[f"{leg}_lower_{s}"] = [("X", 19 * sin(a))], [("X", 24 * max(-cos(a), 0))]
                p[f"{leg}_paw_{s}"] = [("X", -19 * sin(a))]
        else:
            at.z = -.006 * size * (1 - cos(tau * t)) * .5
    elif clip == "Attack":          # she draws back with an open mouth, then snaps forward and spits fire
        back, hit = strike(t)
        p["pelvis"] = [("X", -8 * back + 3 * hit)]
        p["spine_03"], p["neck_01"] = [("X", -8 * back + 4 * hit)], [("X", -16 * back + 10 * hit)]
        p["head"] = [("X", -12 * back + 8 * hit)]
        p["jaw"] = [("X", 30 * max(back, ease(HIT * .5, HIT * .8, t) * (1 - ease(HIT + .18, HIT + .3, t))))]
        for s in "lr":
            p[f"fl_upper_{s}"], p[f"fl_lower_{s}"] = [("X", -14 * back - 10 * hit)], [("X", 22 * back)]
            p[f"hl_upper_{s}"] = [("X", 10 * back - 6 * hit)]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("X", (13 if i == 1 else 4) * back - 3 * hit), ("Z", 12 * sin(tau * t - i * .7) * ease(0, .15, t) * (1 - ease(.8, 1, t)))]
        at.y = size * (.05 * back - .09 * hit)
    else:                           # she rolls onto her back, the tail falls last
        k, late = ease(0, .7, t), ease(.25, .95, t)
        p["pelvis"] = [("Y", 168 * k)]
        p["neck_01"], p["head"], p["jaw"] = [("Z", 12 * k)], [("Z", 14 * k)], [("X", 18 * k)]
        for leg in ("fl", "hl"):
            for s in "lr":
                p[f"{leg}_upper_{s}"], p[f"{leg}_lower_{s}"] = [("X", -14 * k)], [("X", 34 * k)]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("Z", 15 * late)]
        at.z = .04 * size * sin(3.1416 * min(t / .7, 1))
    at.z += LIFT[0]
    return p, at


LIFT = [0.0]        # cm; found anew for every picture, so that her lowest point touches the ground
base["cerberon"] = salamander
old_pose = base["pose"]


def pose(arm, clip, t, size):
    """pose() of the other script knows her by no bone of her own: it asks for neck_l, so her clip is chosen here."""
    class Names:                    # the same skeleton with one more name in its list
        def __init__(self, real):
            self.real = real

        def __iter__(self):
            yield from self.real
            yield type("B", (), {"name": "neck_l"})
    fake = type("A", (), {"data": type("D", (), {"bones": Names(arm.data.bones)}), "pose": arm.pose})
    LIFT[0] = 0.0
    old_pose(fake, clip, t, size)
    if clip != "Idle":
        bpy.context.view_layer.update()
        body = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("_lod2"))
        shown = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        low = min((shown.matrix_world @ v.co).z for v in shown.to_mesh().vertices)
        shown.to_mesh_clear()
        LIFT[0] = max(-low, -6.0 if clip == "Walk" else 0.0)
        old_pose(fake, clip, t, size)


base["pose"] = pose
base["NAMES"] = ["salamander_queen"]
if "--" not in sys.argv:
    sys.argv.append("--")
if __name__ == "__main__":
    base["main"]()
