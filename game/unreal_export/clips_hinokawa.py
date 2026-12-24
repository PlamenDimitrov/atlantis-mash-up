r"""Animations of the three Hinokawa monsters with their own skeleton: Lantern Ghost, Spider Bride and River Dragon (Idle, Walk, Attack, Death).

Same lengths, names and place as build_water_mob_clips.py, whose helpers it uses: the attack is 0.9 s and strikes at 0.41 s.
Run:  blender.exe -b --python game/unreal_export/clips_hinokawa.py [-- lantern_ghost ...] [--sheet picture.png]
Writes game/characters/mobs/anims/water/AN_<Name>_<Clip>.fbx.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_water_mob_clips.py")
water = {"__file__": file, "__name__": "clips"}
code = open(file, encoding="utf-8").read().rstrip()
assert code.endswith("main()")
exec(compile(code[:-len("main()")], file, "exec"), water)
ease, strike, HIT = water["ease"], water["strike"], water["HIT"]
sin, cos, tau = math.sin, math.cos, math.tau
SIDES = (("l", 1), ("r", -1))


def ghost(clip, t, size):
    """A paper lantern that floats: the lower half is its jaw, the tongue hangs out."""
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        w = 1.5 if walk else 1
        p["body"] = [("Y", 4 * w * sin(tau * t)), ("X", (11 if walk else 0) + 2 * sin(tau * t + 1))]
        p["jaw"] = [("X", 5 + 5 * w * sin(tau * t + .6))]
        for i in (1, 2, 3):
            p[f"tongue_0{i}"] = [("Z", 7 * w * sin(tau * t - i * .9)), ("X", 5 * w * sin(tau * t - i * .9 + 1.5) - (4 if walk else 0))]
        p["flame"] = [("X", -14 if walk else 0), ("Y", 9 * sin(tau * t * 2)), ("X", 6 * cos(tau * t * 2))]
        at.z = 6 * sin(tau * t + .5)
    elif clip == "Attack":          # it leans back with an open mouth, then snaps forward and lashes with the tongue
        back, hit = strike(t)
        bite = ease(HIT + .02, HIT + .16, t) * (1 - ease(.8, 1, t))
        p["body"] = [("X", -20 * back + 20 * hit)]
        p["jaw"] = [("X", 5 * (1 - bite) + 26 * max(back, hit * (1 - bite)))]
        for i, lift in ((1, -44), (2, -44), (3, -34)):
            p[f"tongue_0{i}"] = [("X", 14 * back + lift * hit), ("Z", 10 * sin(tau * 2 * t - i) * back)]
        p["flame"] = [("X", 16 * back - 24 * hit)]
        at.y, at.z = 18 * back - 42 * hit, 10 * back - 8 * hit
    else:                           # it drops, bounces once and rolls onto its side
        fall = ease(0, .45, t) ** 1.5
        hop = sin(math.pi * min(max((t - .45) / .25, 0), 1)) * 9
        k = ease(.2, .85, t)
        p["body"] = [("Y", 82 * k), ("Z", -16 * k)]
        p["jaw"] = [("X", 5 + 9 * k)]
        for i in (1, 2, 3):
            p[f"tongue_0{i}"] = [("X", -8 * k), ("Z", -10 * k)]
        p["flame"] = [("Y", 20 * k)]
        at.z = -52 * fall + hop - 14 * k
    return p, at


def bride(clip, t, size):
    """A woman on a spider's body: four pairs of legs, the first pair are the bones of a crab's claws."""
    p, at = {}, Vector()
    legs = lambda s: ((f"claw_{s}_01", f"claw_{s}_02"),) + tuple((f"leg_{s}_{i}a", f"leg_{s}_{i}b") for i in (1, 2, 3))
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        for s, d in SIDES:
            for i, (a, b) in enumerate(legs(s)):
                f = tau * t + i * math.pi + (0 if d > 0 else math.pi)
                up = max(cos(f), 0)
                p[a] = [("Z", d * 13 * sin(f)), ("Y", -d * 15 * up)] if walk else [("Y", d * 1.6 * sin(tau * t))]
                p[b] = [("Y", d * (9 * up if walk else -1.6 * sin(tau * t)))]
            if not walk:                                          # one front leg taps
                tap = max(sin(tau * 2 * t), 0) * ease(.45, .55, t) * (1 - ease(.9, 1, t)) if d > 0 else 0
                p[f"claw_{s}_02"] = [("X", -14 * tap)]
        p["body"] = [("Z", 3 * sin(tau * t)), ("Y", (2 if walk else 1) * sin(tau * t + 1))]
        at.z = 1.6 * sin(tau * t * (2 if walk else 1))
    elif clip == "Attack":          # she rears up, the front legs high, and stabs down
        back, hit = strike(t)
        p["body"] = [("X", -17 * back + 9 * hit)]
        for s, d in SIDES:
            p[f"claw_{s}_01"], p[f"claw_{s}_02"] = [("X", -40 * back + 14 * hit), ("Z", -d * 14 * hit)], [("X", -44 * back - 8 * hit)]
            p[f"leg_{s}_1a"], p[f"leg_{s}_1b"] = [("X", -14 * back + 6 * hit)], [("X", -10 * back)]
            for i in (2, 3):                                      # the hind legs stay on the ground
                p[f"leg_{s}_{i}a"] = [("X", 15 * back - 8 * hit)]
        at.y, at.z = 14 * back - 34 * hit, 12 * back - 4 * hit
    else:                           # the legs give way and curl in, she sinks forward
        k, c = ease(0, .6, t), ease(.35, 1, t)
        p["body"] = [("X", 20 * k), ("Y", 9 * c)]
        for s, d in SIDES:
            for i, (a, b) in enumerate(legs(s)):
                p[a], p[b] = [("Y", -d * (30 * k + 8 * c)), ("X", -14 * k)], [("Y", d * (16 * k + 34 * c))]
        at.z = -56 * k
    return p, at


def dragon(clip, t, size):
    """A long river dragon on four short legs; the neck stands up."""
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        w = 1.0 if walk else .45
        for i, b in enumerate(("spine_03", "neck_01", "neck_02", "head")):
            p[b] = [("Z", w * (5, 5, 5, -9)[i] * sin(tau * t - .5 * i))]
        p["neck_01"] += [("X", 3 * sin(tau * t))]
        p["head"] += [("X", -3 * sin(tau * t))]
        p["jaw"] = [("X", 4 + 4 * sin(tau * t + 1))]
        p["pelvis"], p["spine_01"] = [("Z", 4 * w * sin(tau * t + 2))], [("Z", -6 * w * sin(tau * t + 2))]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("Z", (11 if walk else 7) * sin(tau * t - i * .8))]
        if walk:
            for leg, at_step in (("fl", 0), ("hl", .5)):
                for s, half in (("l", 0), ("r", .5)):
                    a = tau * (t + at_step + half)
                    p[f"{leg}_upper_{s}"], p[f"{leg}_lower_{s}"] = [("X", 24 * sin(a))], [("X", 32 * max(-cos(a), 0))]
                    p[f"{leg}_paw_{s}"] = [("X", -14 * sin(a))]
        at.z = 1.5 * sin(tau * t * (2 if walk else 1))
    elif clip == "Attack":          # the neck draws back, then the head shoots forward with an open mouth: bite or water
        back, hit = strike(t)
        p["spine_03"] = [("X", -5 * back + 4 * hit)]
        p["neck_01"], p["neck_02"] = [("X", -16 * back + 20 * hit)], [("X", -14 * back + 15 * hit)]
        p["head"] = [("X", 18 * back - 22 * hit)]
        p["jaw"] = [("X", 12 * back + 30 * ease(HIT * .5, HIT * .9, t) * (1 - ease(.62, .85, t)))]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("Z", 13 * back - 11 * hit), ("X", 3 * back)]
        for s, d in SIDES:
            p[f"fl_upper_{s}"], p[f"fl_lower_{s}"] = [("X", 5 * back - 8 * hit)], [("X", 6 * hit)]
        at.y = 14 * back - 34 * hit
    else:                           # it rolls onto its side, the neck sinks last
        k, n = ease(0, .6, t), ease(.15, .85, t)
        p["pelvis"] = [("Y", 78 * k)]
        p["neck_01"], p["neck_02"], p["head"] = [("X", 26 * n)], [("X", 22 * n)], [("X", -10 * n)]
        p["jaw"] = [("X", 20 * n)]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("Z", 9 * n)]
        for leg in ("fl", "hl"):
            for s in "lr":
                p[f"{leg}_upper_{s}"], p[f"{leg}_lower_{s}"] = [("X", -20 * k)], [("X", 28 * k)]
        at.z = -58 * k
    return p, at


def pose(arm, clip, t, size):
    names = {b.name for b in arm.data.bones}
    p, at = (ghost if "tongue_01" in names else bride if "claw_l_01" in names else dragon)(clip, t, size)
    assert set(p) <= names, set(p) - names
    for b in arm.pose.bones:
        rest, turn = b.bone.matrix_local.to_3x3(), Matrix.Identity(3)
        for axis, degrees in p.get(b.name, ()):
            turn = Matrix.Rotation(math.radians(degrees), 3, axis) @ turn
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
        b.location = rest.inverted() @ at if b.name in ("body", "pelvis") else (0, 0, 0)
        if b.name == "flame":                                     # it hangs under the lower half, so it goes with the jaw
            jaw = Matrix.Rotation(math.radians(sum(d for _, d in p["jaw"])), 3, "X")
            hinge, own = arm.data.bones["jaw"].head_local, b.bone.head_local
            b.rotation_quaternion = (rest.inverted() @ jaw @ turn @ rest).to_quaternion()
            b.location = rest.inverted() @ (hinge + jaw @ (own - hinge) - own)
            b.keyframe_insert("location", frame=round(t * water["LONG"][clip]))


def render(scene, body, size, file):
    """A picture of a pose with the ground under it."""
    if not scene.camera or scene.camera.name != "clipcam":
        bpy.ops.mesh.primitive_plane_add(size=size * 1.5, location=(0, 0, -.5))
        bpy.context.object.name = "ground"
        cam = bpy.data.objects.new("clipcam", bpy.data.cameras.new("clipcam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
        d = Vector((.9, -.8, .45)).normalized()
        cam.data.type, cam.data.clip_end = "ORTHO", 9000
        cam.location = Vector((0, size * .1, max(90, size * .14))) + d * 2000
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = max(size * 1.05, 330)
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "TEXTURE"
        scene.render.resolution_x = scene.render.resolution_y = 300
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o is not body and o.name != "ground"
    scene.render.filepath = file
    bpy.ops.render.render(write_still=True)
    return file


water["render"] = render
water["NAMES"], water["pose"] = ["lantern_ghost", "spider_bride", "river_dragon"], pose
water["main"]()
