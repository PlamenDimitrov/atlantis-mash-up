r"""Clips of the Frost Serpent, the last boss of Ravnsfjord: Idle, Walk (it slithers), Attack (it draws back and bites) and Death.
The other 17 monsters of the map share Manny's skeleton or SK_Quadruped and use the common clips.

The coil and the clock piece hang on one bone (body), so it moves as a whole; neck, head, jaw and tail do the rest. Attack is 0.9 s and strikes
at 0.41 s (StrikeAfter in Mobs.cpp), as all clips of build_water_mob_clips.py, whose way of writing files is used here.

Run:  blender.exe -b --python game/unreal_export/clips_ravnsfjord.py [-- --sheet folder/picture]
Writes game/characters/mobs/anims/water/AN_FrostSerpent_<Clip>.fbx; import_water_mobs.py brings them into Unreal ("frost_serpent" in its list)."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
base = {"__file__": os.path.join(HERE, "build_water_mob_clips.py"), "__name__": "clips"}
code = open(base["__file__"], encoding="utf-8").read()
exec(code[:code.rindex("\nmain()")], base)
ease, strike, HIT = base["ease"], base["strike"], base["HIT"]
sin, cos, tau = math.sin, math.cos, math.tau
LONG = {"Idle": 120, "Walk": 40, "Attack": 27, "Death": 45}          # frames at 30 a second
NECK, TAIL = ["neck_%02d" % i for i in range(1, 7)], ["tail_%02d" % i for i in range(1, 5)]
LIE = (74, 104, 110, 96, 86, 80, 86)          # degrees from upright of the six neck bones and the head when it lies dead
REST = []          # and as the model stands, read from its bones


def serpent(clip, t, size):
    """{bone: [(world axis, degrees)]} and the way of the body (cm). +X leans forward, +Y to its left, +Z turns to its left."""
    p, at = {}, Vector()
    if clip == "Idle":              # two slow sways to one breath; the head stays on the hero while the neck winds under it
        side = [5.5 * sin(tau * t * 2 - .75 * i) for i in range(6)]
        lean = [2.2 * sin(tau * t - .6 * i) for i in range(6)]
        for i, b in enumerate(NECK):
            p[b] = [("Y", side[i]), ("X", lean[i])]
        p["head"] = [("Y", -.75 * sum(side)), ("X", -.7 * sum(lean) + 2), ("Z", 7 * sin(tau * t))]
        p["jaw"] = [("X", 3 + 9 * ease(.40, .52, t) * (1 - ease(.60, .74, t)) + 2 * sin(tau * t * 2))]
        for i, b in enumerate(TAIL):
            p[b] = [("Z", 7 * sin(tau * t * 2 - .8 * i)), ("Y", 5 * sin(tau * t - .7 * i))]
        p["body"] = [("Z", 1.2 * sin(tau * t))]
    elif clip == "Walk":            # low and forward, a wave runs from the head to the tail
        side = [11 * sin(tau * t - .85 * i) for i in range(6)]
        for i, b in enumerate(NECK):
            p[b] = [("X", (9, 8, 5, 1, -3, -6)[i] + 2 * sin(tau * 2 * t - .5 * i)), ("Y", side[i]), ("Z", 4 * sin(tau * t - .85 * i + 1))]
        p["head"] = [("Y", -.8 * sum(side)), ("X", -9), ("Z", -4 * sin(tau * t - 2))]
        p["jaw"] = [("X", 5 + 3 * sin(tau * t))]
        p["body"] = [("Z", 7 * sin(tau * t + 1.2)), ("Y", 1.6 * sin(tau * t))]
        for i, b in enumerate(TAIL):
            p[b] = [("Z", (13, 15, 17, 18)[i] * sin(tau * t - .4 - .9 * i)), ("X", (0, -5, -7, -5)[i])]
        at.x, at.y = .030 * size * sin(tau * t), .022 * size * sin(tau * 2 * t)
    elif clip == "Attack":          # the neck draws up into an S, then the whole length shoots forward and the jaws close
        back, hit = strike(t)
        for i, b in enumerate(NECK):
            p[b] = [("X", (-13, -12, -8, 4, 10, 12)[i] * back + (25, 21, 14, 3, -9, -13)[i] * hit), ("Y", (3, 3, 2, -2, -3, -3)[i] * back)]
        p["head"] = [("X", 9 * back - 25 * hit)]
        wide = max(back, ease(HIT * .45, HIT * .8, t)) * (1 - ease(HIT * .90, HIT + .035, t))
        p["jaw"] = [("X", 34 * wide - 7 * hit * (1 - wide))]
        p["body"] = [("X", -2.5 * back + 2 * hit)]
        for i, b in enumerate(TAIL):
            p[b] = [("Z", (9, 11, 13, 13)[i] * (back - 1.2 * hit)), ("Y", -5 * hit)]
        at.y = size * (.035 * back - .075 * hit)
    else:                           # it rears up with a cry, then falls its whole length and the tail sinks beside it
        cry = ease(0, .20, t) * (1 - ease(.28, .52, t))
        fall = ease(.26, .78, t) ** 1.6
        bump = math.sin(math.pi * min(max((t - .78) / .14, 0), 1))          # it bounces once
        before = 0
        for i, b in enumerate(NECK):
            whole = LIE[i] - REST[i]                                        # how far this bone has turned when the neck lies
            p[b] = [("X", (-9, -9, -6, -5, -4, -4)[i] * cry + (whole - before) * fall - (5 if i == 1 else 0) * bump), ("Y", 5 * sin(tau * 2.5 * t - i) * cry),
                    (Vector((0, sin(math.radians(before * fall)), cos(math.radians(before * fall)))), (0, -4, -9, -13, -15, -13)[i] * fall)]
            before = whole
        p["head"] = [("X", -16 * cry + (LIE[6] - REST[6] - before) * fall)]
        p["jaw"] = [("X", 34 * cry + 3 * fall)]
        p["body"] = [("Z", 2.5 * sin(tau * 3 * t) * cry)]
        sink = ease(.35, .95, t)
        for i, b in enumerate(TAIL):
            p[b] = [("X", (-4, -34, -42, -12)[i] * sink), ("Z", 12 * sin(tau * 2 * t - i) * (1 - sink))]
    return p, at


def pose(arm, clip, t, size):
    if not REST:
        for n in NECK + ["head"]:
            d = arm.data.bones[n].tail_local - arm.data.bones[n].head_local
            REST.append(math.degrees(math.atan2(-d.y, d.z)))
    p, at = serpent(clip, t, size)
    for b in arm.pose.bones:
        rest = b.bone.matrix_local.to_3x3()
        turn = Matrix.Identity(3)
        for axis, degrees in p.get(b.name, ()):
            turn = Matrix.Rotation(math.radians(degrees), 3, axis) @ turn
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
        b.location = rest.inverted() @ at if b.name == "body" else (0, 0, 0)


def look(folder):
    """Poses of every clip as pictures, and how low the skin gets."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(base["MOBS"], "frost_serpent", "frost_serpent.blend"))
    scene = bpy.context.scene
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("_lod2"))
    c = [v.co for v in body.data.vertices]
    size = max(max(v[i] for v in c) - min(v[i] for v in c) for i in (0, 1))
    print("BONES", [b.name for b in arm.data.bones], "size", round(size), "scale", tuple(arm.scale))
    n = 0
    for clip, frames in LONG.items():
        for t in {"Idle": (0, .25, .5, .75), "Walk": (0, .25, .5, .75), "Attack": (.15, .27, .38, HIT, .62, 1), "Death": (.2, .45, .62, 1)}[clip]:
            pose(arm, clip, t, size)
            bpy.context.view_layer.update()
            me = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            low = min((body.matrix_world @ v.co for v in me.vertices), key=lambda v: v.z)
            front = min((body.matrix_world @ v.co).y for v in me.vertices)
            print("LOW", clip, round(t, 2), "z %.0f at %.0f %.0f" % (low.z, low.x, low.y), "front y %.0f" % front)
            if clip == "Death":
                print("   neck", [tuple(round(v) for v in arm.pose.bones[b].tail) for b in NECK + ["head"]])
            if n == 0:
                base["render"](scene, body, size, folder + "x.png")
                cam = scene.camera
                cam.data.ortho_scale = 940
                d = Vector((.75, -1, .55)).normalized()
                cam.location, cam.rotation_euler = Vector((-20, -70, 190)) + d * 2000, (-d).to_track_quat("-Z", "Y").to_euler()
                scene.render.resolution_x = scene.render.resolution_y = 300
            scene.render.filepath = f"{folder}{n:02d}_{clip}_{int(t * 100)}.png"
            bpy.ops.render.render(write_still=True)
            n += 1


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--sheet" in args:
    look(args[args.index("--sheet") + 1])
else:
    base.update(NAMES=["frost_serpent"], LONG=LONG, pose=pose)
    sys.argv = sys.argv[:1]
    base["main"]()
