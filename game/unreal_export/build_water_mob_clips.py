r"""Animations of the Water City monsters and, of the Under-Labyrinth, the two scarabs, Cerberon and the Gear Gorgon, of Meridian the Clock Spider and the Midnight Bell: Idle, Walk (swimming or crawling), Attack and Death for every model in blender/mobs/.

The models share bone names by kind (blender/mobs/watercity_rigs.py) but not bone lengths, so each gets its own four clips.
Attack is 0.9 s and strikes at 0.41 s (StrikeAfter in Mobs.cpp).

Run:  blender.exe -b --python game/unreal_export/build_water_mob_clips.py [-- reef_piranha kraken ...] [--sheet picture.png]
Writes game/characters/mobs/anims/water/AN_<Name>_<Clip>.fbx; import_water_mobs.py brings them into Unreal.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOBS = os.path.join(REPO, "blender", "mobs")
OUT = os.path.join(REPO, "game", "characters", "mobs", "anims", "water")
NAMES = ("reef_piranha spikeback_puffer razor_barracuda lancer_swordfish venom_lionfish thornback_ray trench_moray ironshell_crab "
         "hammerhead_crusher storm_eel abyss_angler magma_gulper old_ironjaw kraken "
         "labyrinth_scarab scarab_matriarch cerberon gear_gorgon clock_spider midnight_bell").split()
FPS = 30
LONG = {"Idle": 60, "Walk": 24, "Attack": 27, "Death": 30}      # frames
HIT = 0.41 * FPS / LONG["Attack"]
sin, cos, tau = math.sin, math.cos, math.tau


def ease(a, b, t):
    t = min(max((t - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def strike(t):
    """(drawn back, thrown forward) of an attack at t."""
    back = ease(0, HIT * .6, t) * (1 - ease(HIT * .6, HIT, t))
    return back, ease(HIT * .6, HIT, t) * (1 - ease(HIT + .12, .95, t))


def swimmer(clip, t, tails, size):
    """Fish and eels. Returns {bone: [(world axis, degrees)]} and the place of the body (cm)."""
    p, at = {}, Vector()
    eel = len(tails) > 4
    if clip in ("Idle", "Walk"):
        wide, lag = ((7, 13) if clip == "Idle" else (13, 22))[eel], .9 if eel else .55
        for i, b in enumerate(tails):
            p[b] = [("Z", wide * (.6 + .5 * i / len(tails)) * sin(tau * t - lag * (i + 1)))]
        p["head"] = [("Z", (-4 if clip == "Idle" else -8) * sin(tau * t))]
        p["jaw"] = [("X", 4 + 4 * sin(tau * t + 1))]
        flap = 12 if clip == "Idle" else 24
        p["fin_l"], p["fin_r"] = [("Y", -flap * (.4 + sin(tau * t + .8)))], [("Y", flap * (.4 + sin(tau * t + .8)))]
        p["lure"] = [("X", 8 * sin(tau * t + 2))]
        at.z = (.025 if clip == "Idle" else .012) * size * sin(tau * t)
    elif clip == "Attack":
        back, hit = strike(t)
        p["body"] = [("X", -10 * back + 7 * hit)]
        p["head"] = [("X", -16 * back + 6 * hit)]
        p["jaw"] = [("X", 34 * max(back, ease(HIT * .5, HIT * .8, t) * (1 - ease(HIT * .85, HIT + .03, t))))]
        for i, b in enumerate(tails):
            p[b] = [("Z", (10 * back - (5 if eel else 9) * hit) * (1 if i % 4 < 2 else -1)), ("Z", 9 * sin(tau * 2 * t - i) * ease(0, .1, t) * (1 - ease(.85, 1, t)))]
        p["fin_l"], p["fin_r"] = [("Y", -28 * back + 20 * hit)], [("Y", 28 * back - 20 * hit)]
        at.y = size * (.12 * back - .24 * hit)
    else:
        k = ease(0, .75, t)
        p["body"] = [("Y", 150 * k)]
        p["jaw"] = [("X", 24 * k)]
        for i, b in enumerate(tails):
            p[b] = [("Z", 8 * k), ("Z", 14 * (1 - k) * sin(tau * 1.5 * t - i))]
        at.z = -38 * ease(.1, 1, t) + .05 * size * sin(math.pi * min(t * 2, 1))
    return p, at


def ray(clip, t, size):
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        w = 9 if clip == "Idle" else 20
        a, b = w * sin(tau * t), w * 1.3 * sin(tau * t - 1)
        p["wing_l_01"], p["wing_l_02"], p["wing_r_01"], p["wing_r_02"] = [("Y", -a)], [("Y", -b)], [("Y", a)], [("Y", b)]
        for i in range(1, 5):
            p[f"tail_0{i}"] = [("Z", w * .5 * sin(tau * t - i * .7)), ("X", 2 * cos(tau * t - i))]
        at.z = -.03 * size * sin(tau * t)
    elif clip == "Attack":          # the sting comes over its back
        back, hit = strike(t)
        p["body"] = [("X", 14 * back - 16 * hit)]
        for s, k in (("l", -1), ("r", 1)):
            p[f"wing_{s}_01"], p[f"wing_{s}_02"] = [("Y", k * (24 * back - 16 * hit))], [("Y", k * (26 * back - 14 * hit))]
        for i in range(1, 5):
            p[f"tail_0{i}"] = [("X", 10 * back + 38 * hit)]
        at.y, at.z = size * (.05 * back - .1 * hit), size * .06 * back
    else:
        k = ease(0, .75, t)
        p["body"] = [("Y", 24 * k)]
        for s, d in (("l", 1), ("r", -1)):
            p[f"wing_{s}_01"], p[f"wing_{s}_02"] = [("Y", d * 14 * k)], [("Y", d * 20 * k)]
        for i in range(1, 5):
            p[f"tail_0{i}"] = [("Z", 14 * k)]
        at.z = -34 * k
    return p, at


def crab(clip, t, size):
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        for i in (1, 2, 3):
            for s, d in (("l", 1), ("r", -1)):
                a = tau * t + i * math.pi + (0 if d > 0 else math.pi)
                p[f"leg_{s}_{i}a"] = [("Z", 15 * sin(a)), ("Y", -d * 16 * max(cos(a), 0))] if walk else [("Y", d * 2 * sin(tau * t))]
                p[f"leg_{s}_{i}b"] = [("Y", d * (10 * max(cos(a), 0) if walk else -2 * sin(tau * t)))]
        for s, d in (("l", 1), ("r", -1)):
            p[f"claw_{s}_01"] = [("Y", -d * 5 * sin(tau * t + d))]
            p[f"claw_{s}_pinch"] = [("Y", -d * 6 * (1 + sin(tau * t + d)))]
        at.z = (.012 if walk else .015) * size * sin(tau * t * (2 if walk else 1))
    elif clip == "Attack":
        back, hit = strike(t)
        for s, d in (("l", 1), ("r", -1)):
            p[f"claw_{s}_01"] = [("Y", -d * 34 * back), ("X", 12 * hit)]
            p[f"claw_{s}_02"] = [("X", -46 * back + 18 * hit)]
            p[f"claw_{s}_pinch"] = [("Y", -d * 30 * back)]
        p["body"] = [("X", -12 * back + 9 * hit)]
        at.y, at.z = size * (.06 * back - .16 * hit), size * .03 * back
    else:
        k = ease(0, .7, t)
        p["body"] = [("Y", 172 * k)]
        for i in (1, 2, 3):
            for s, d in (("l", 1), ("r", -1)):
                p[f"leg_{s}_{i}a"], p[f"leg_{s}_{i}b"] = [("Y", -d * 20 * k)], [("Y", d * 60 * k)]
        for s, d in (("l", 1), ("r", -1)):
            p[f"claw_{s}_01"] = [("Y", d * 20 * k)]
        at.z = .22 * size * sin(math.pi * min(t / .7, 1)) - .03 * size * k
    return p, at


def kraken(clip, t, size):
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        w = 7 if clip == "Idle" else 13
        for i in range(8):
            for j in range(1, 5):
                a = tau * t - j * .8 + i * 1.7
                p[f"arm_{i + 1}_0{j}"] = [("Z", w * .7 * sin(a)), ("X", w * .45 * cos(a) * (1 if i in (0, 1, 6, 7) else -1) * (j > 1))]
        p["head"] = [("X", 3 * sin(tau * t)), ("Y", 2.5 * sin(tau * t + 1.5))]
        at.z = .012 * size * (1 + sin(tau * t))
    elif clip == "Attack":          # the two front arms rise and slam down
        back, hit = strike(t)
        for i in (1, 8):
            p[f"arm_{i}_01"], p[f"arm_{i}_02"] = [("X", -34 * back)], [("X", -44 * back + 6 * hit)]
            p[f"arm_{i}_03"], p[f"arm_{i}_04"] = [("X", -34 * back + 8 * hit)], [("X", -20 * back + 6 * hit)]
        for i, d in ((2, -1), (7, 1)):
            p[f"arm_{i}_02"], p[f"arm_{i}_03"] = [("Y", d * 16 * back)], [("Y", d * 16 * back)]
        p["head"] = [("X", -12 * back + 16 * hit)]
        at.y = size * (.02 * back - .04 * hit)
    else:
        k = ease(0, .8, t)
        p["head"] = [("X", -30 * k), ("Y", 34 * k)]
        for i in range(8):
            for j in range(2, 5):
                p[f"arm_{i + 1}_0{j}"] = [("Z", 13 * k * (1 if i % 2 else -1))]
        at.z = -.07 * size * k
    return p, at


def cerberon(clip, t, size):
    """The three-headed hound."""
    p, at = {}, Vector()
    heads = (("neck_02", "head", 0), ("neck_l", "head_l", 1), ("neck_r", "head_r", 2))
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        for n, h, i in heads:
            p[n], p[h] = [("Z", 5 * sin(tau * t + 2 * i))], [("X", 5 * sin(tau * t + 2 * i + 1))]
        p["jaw"] = [("X", 6 + 5 * sin(tau * t))]
        for leg, at_step in (("fl", 0), ("hl", .5)):
            for s, half in (("l", 0), ("r", .5)):
                a = tau * (t + at_step + half)
                if walk:
                    p[f"{leg}_upper_{s}"], p[f"{leg}_lower_{s}"] = [("X", 24 * sin(a))], [("X", 30 * max(-cos(a), 0))]
                    p[f"{leg}_paw_{s}"] = [("X", -14 * sin(a))]
        for i in (1, 2, 3):
            p[f"tail_0{i}"] = [("Z", (13 if walk else 8) * sin(tau * t - i * .7))]
        for s, d in (("l", 1), ("r", -1)):
            p[f"wing_{s}_01"], p[f"wing_{s}_02"] = [("Y", -d * 7 * sin(tau * t))], [("Y", -d * 8 * sin(tau * t - .8))]
        at.z = .008 * size * sin(tau * t * (2 if walk else 1))
    elif clip == "Attack":          # it rears up, then all three heads bite
        back, hit = strike(t)
        p["pelvis"] = [("X", -13 * back + 5 * hit)]
        for n, h, i in heads:
            p[n], p[h] = [("X", -20 * back + 16 * hit), ("Z", (0, -9, 9)[i] * hit)], [("X", -14 * back + 16 * hit)]
        p["jaw"] = [("X", 34 * max(back, ease(HIT * .5, HIT * .8, t) * (1 - ease(HIT * .85, HIT + .03, t))))]
        for s, d in (("l", 1), ("r", -1)):
            p[f"wing_{s}_01"], p[f"wing_{s}_02"] = [("Y", -d * (30 * back - 14 * hit))], [("Y", -d * (24 * back - 10 * hit))]
            p[f"fl_upper_{s}"], p[f"fl_lower_{s}"] = [("X", -26 * back - 12 * hit)], [("X", 40 * back)]
            p[f"hl_upper_{s}"] = [("X", 13 * back - 5 * hit)]
        at.y = size * (.04 * back - .1 * hit)
    else:                           # it falls on its side
        k = ease(0, .7, t)
        p["pelvis"] = [("Y", 80 * k)]
        for n, h, i in heads:
            p[n] = [("X", 18 * k)]
        for leg in ("fl", "hl"):
            for s in "lr":
                p[f"{leg}_upper_{s}"], p[f"{leg}_lower_{s}"] = [("X", -18 * k)], [("X", 30 * k)]
        for s, d in (("l", 1), ("r", -1)):
            p[f"wing_{s}_01"], p[f"wing_{s}_02"] = [("Y", d * 50 * k)], [("Y", d * 40 * k)]
        at.z = -80 * k
    return p, at


def gorgon(clip, t, size):
    """A woman on a snake's body; the crossbow is in her right hand."""
    p, at = {}, Vector()
    if clip in ("Idle", "Walk"):
        walk = clip == "Walk"
        w = 9 if walk else 4
        for i in range(3, 7):
            p[f"tail_0{i}"] = [("Z", w * sin(tau * t - i * .9))]
        p["pelvis"] = [("Z", w * .5 * sin(tau * t)), ("X", 5 if walk else 0)]
        p["tail_01"] = [("X", -5 if walk else 0)]
        p["spine_03"], p["head"] = [("Z", -w * .5 * sin(tau * t)), ("X", 2 * sin(tau * t))], [("Y", 3 * sin(tau * t))]
        for s, d in (("l", 1), ("r", -1)):
            p[f"upperarm_{s}"], p[f"lowerarm_{s}"] = [("X", d * w * sin(tau * t)), ("Y", -d * 3 * sin(tau * t))], [("X", -4 * sin(tau * t + 1))]
        at.z = .012 * size * sin(tau * t * (2 if walk else 1))
    elif clip == "Attack":
        aim = ease(0, HIT * .7, t) * (1 - ease(.7, 1, t))
        kick = ease(HIT - .02, HIT + .05, t) * (1 - ease(HIT + .1, HIT + .32, t))
        p["spine_02"], p["spine_04"] = [("Z", 10 * aim), ("X", -5 * kick)], [("Z", 8 * aim), ("X", -6 * kick)]
        p["head"] = [("Z", -14 * aim), ("X", 5 * aim)]
        p["upperarm_r"], p["lowerarm_r"] = [("X", -12 * aim - 16 * kick), ("Z", 2 * aim)], [("X", -14 * aim - 8 * kick)]
        p["upperarm_l"], p["lowerarm_l"] = [("X", -28 * aim), ("Z", -24 * aim)], [("X", -26 * aim), ("Z", -20 * aim)]
        for i in (4, 5, 6):
            p[f"tail_0{i}"] = [("Z", 7 * aim)]
        at.y = size * .05 * kick
    else:                           # she folds forward and sinks onto her coils
        k = ease(0, .75, t)
        for b, x in (("spine_01", 24), ("spine_03", 26), ("spine_05", 18), ("neck_01", 18), ("head", 12)):
            p[b] = [("X", x * k), ("Y", 5 * k)]
        p["tail_01"], p["tail_02"] = [("X", -52 * k)], [("X", 20 * k)]
        for s in "lr":
            p[f"upperarm_{s}"] = [("X", -60 * k)]
        at.z = -78 * k
    return p, at


TOWER = [False]


def tower(clip, t, size, p, at):
    """The Midnight Bell stands high on its legs: it sways as it walks, stamps forward, and falls on its side."""
    if clip == "Walk":
        p["body"], at.z = [("Y", 4 * sin(tau * t)), ("X", 2 * sin(tau * 2 * t))], .02 * size * abs(sin(tau * t))
    elif clip == "Attack":
        back, hit = strike(t)
        p["body"], at.y, at.z = [("X", -12 * back + 14 * hit)], size * (.03 * back - .10 * hit), size * .04 * back
        for s in "lr":
            p[f"leg_{s}_1a"], p[f"leg_{s}_1b"] = [("X", -34 * back + 8 * hit)], [("X", 14 * back)]
    elif clip == "Death":
        k = ease(0, .8, t) ** 2
        p["body"], at.z = [("Y", 84 * k)], -.04 * size * k
        for i in (1, 3):
            for s, d in (("l", 1), ("r", -1)):
                p[f"leg_{s}_{i}a"], p[f"leg_{s}_{i}b"] = [("Y", -d * 14 * k)], [("Y", d * 26 * k)]


def pose(arm, clip, t, size):
    names = [b.name for b in arm.data.bones]
    if "claw_l_01" in names:
        p, at = crab(clip, t, size)
        if TOWER[0]:
            tower(clip, t, size, p, at)
    elif "neck_l" in names:
        p, at = cerberon(clip, t, size)
    elif "clavicle_l" in names:
        p, at = gorgon(clip, t, size)
    elif "arm_1_01" in names:
        p, at = kraken(clip, t, size)
    elif "wing_l_01" in names:
        p, at = ray(clip, t, size)
    else:
        p, at = swimmer(clip, t, sorted(n for n in names if n.startswith("tail_0")) + [n for n in ("tail_fin",) if n in names], size)
    for b in arm.pose.bones:
        rest = b.bone.matrix_local.to_3x3()
        turn = Matrix.Identity(3)
        for axis, degrees in p.get(b.name, ()):
            turn = Matrix.Rotation(math.radians(degrees), 3, axis) @ turn
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
        b.location = rest.inverted() @ at if b.name in ("body", "pelvis") else (0, 0, 0)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    picture = args[args.index("--sheet") + 1] if "--sheet" in args else None
    wanted = [n for n in NAMES if n in args] or NAMES
    os.makedirs(OUT, exist_ok=True)
    shots = []
    for name in wanted:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(MOBS, name, name + ".blend"))
        scene = bpy.context.scene
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        body = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("_lod2"))
        xs, ys = [v.co.x for v in body.data.vertices], [v.co.y for v in body.data.vertices]
        TOWER[0] = name == "midnight_bell"
        size = max(max(xs) - min(xs), max(ys) - min(ys))
        scene.render.fps = FPS
        pascal = "".join(w.capitalize() for w in name.split("_"))
        for clip, frames in LONG.items():
            arm.animation_data_clear()
            arm.animation_data_create()
            arm.animation_data.action = bpy.data.actions.new(f"AN_{pascal}_{clip}")
            for f in range(frames + 1):
                pose(arm, clip, f / frames, size)
                for b in arm.pose.bones:
                    b.keyframe_insert("rotation_quaternion", frame=f)
                    if b.name in ("body", "pelvis"):
                        b.keyframe_insert("location", frame=f)
            scene.frame_start, scene.frame_end = 0, frames
            if picture:
                for at in ((.25,) if clip in ("Idle", "Walk") else (.27, HIT) if clip == "Attack" else (1,)):
                    scene.frame_set(round(at * frames))
                    shots.append(render(scene, body, size, f"{picture}.{len(shots)}.png"))
                continue
            bpy.ops.object.select_all(action="DESELECT")
            arm.select_set(True)
            bpy.context.view_layer.objects.active = arm
            bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"AN_{pascal}_{clip}.fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                                     object_types={"ARMATURE"}, add_leaf_bones=False, bake_anim=True, bake_anim_use_nla_strips=False,
                                     bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)
        print("CLIPS", name, round(size))


def render(scene, body, size, file):
    if not scene.camera or scene.camera.name != "clipcam":
        cam = bpy.data.objects.new("clipcam", bpy.data.cameras.new("clipcam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
        cam.data.type, cam.data.clip_end = "ORTHO", 9000
        d = Vector((.75, -1, .75)).normalized()
        cam.location = Vector((0, 0, size * .3)) + d * 2000
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = size * 1.6
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "TEXTURE"
        scene.render.resolution_x = scene.render.resolution_y = 200
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o is not body
    scene.render.filepath = file
    bpy.ops.render.render(write_still=True)
    return file


main()
