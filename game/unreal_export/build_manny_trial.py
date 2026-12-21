r"""Trial: the Rifle man, Mage woman, Warrior or Medic on Manny's skeleton, with only the bones they need.

Reuses the parts of the current hero scripts. Manny's joints are moved (never rotated) to fit the hero, so
bone orientations stay Manny's and his animations play directly. The current heroes are not changed.

Needs game/characters/manny/SKM_Manny_Simple.fbx (exported from the Unreal project).
Writes game/characters/<hero>/manny/<name>_manny_LOD{0,1,2}.fbx.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_manny_trial.py -- rifle
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_manny_trial.py -- mage
  ... -- warrior   (the tank: as tall as the Rifle man, a little broader)
  ... -- medic     (without her drone, which is its own prop: build_medic_drone.py)
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_rifle_male as base

HERO = sys.argv[-1]
if HERO == "mage":
    import build_mage_female as hero
    NAME = "mage_female"
elif HERO == "warrior":
    import build_warrior_male as hero
    NAME = "warrior_male"
elif HERO == "medic":
    import build_medic_female as hero
    NAME = "medic_female"
else:
    hero = base
    NAME = "rifle_male"

OUT_DIR = os.path.join(base.REPO, "game", "characters", HERO, "manny")
MANNY_FBX = os.path.join(base.REPO, "game", "characters", "manny", "SKM_Manny_Simple.fbx")
base.OUT_DIR = OUT_DIR
base.PALETTE_PATH = os.path.join(OUT_DIR, NAME + "_manny_palette.png")

# Where Manny holds things, read from his animations, in his rest pose (Blender axes: front -Y, left +X).
GRIP_OFFSET = Vector((-0.0189, -0.0383, -0.0605))           # grip point from the right wrist
# Tilt around the grip so the hanging barrel clears the right leg in locomotion.
HOLD = {"rifle": ((-0.61, -0.7832624, -0.12), (0.3043, -0.893, 0.3316)),     # muzzle, top
        # Not read from animations. The mage's staff stands upright at her side (butt near the ground, orb above
        # the head), the medic's wand points forward and up. The warrior's sword is worked out from his idle, walk and jog
        # clips: it points forward and outward in them, so it never crosses his legs.
        # Mage: the arm swings in the walk and jog clips, so the staff is not upright in the hand's rest frame. This
        # direction is the one that stays most upright over her idle, walk and jog clips (mean tilt about 36 degrees).
        "mage": ((0.393, -0.541, 0.743), (1.0, 0.0, 0.0)),
        "warrior": ((-0.325, -0.933, 0.153), (-0.652, -0.336, 0.679)),
        "medic": ((-0.10, -0.60, 0.80), (0.0, 0.0, 1.0))}
# The point of the old weapon the hand closes on (old weapons lie along -Y at height 1.10).
OLD_GRIP = {"rifle": Vector((0.0, -0.06, 1.03)), "mage": Vector((0.0, -0.15, 1.10)),
            "warrior": Vector((0.0, 0.06, 1.10)), "medic": Vector((0.0, 0.05, 1.10))}

SPINE = ("spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02")
KEEP = {"pelvis", "head", *SPINE} | {f"{b}_{s}" for s in "lr" for b in
                                     ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball")}
# Size of each hero before the fit (width, depth, height): the Rifle man is the yardstick (1.90 m).
# The women are a little smaller; the Warrior is a tank, as tall as the Rifle man and broader.
SIZE = {"rifle": (1.0, 1.0, 1.0), "mage": (0.99, 0.99, 0.99),
        "warrior": (1.17, 1.17, 1.045), "medic": (0.975, 0.975, 0.975)}
WEAPON_SCALE = min(SIZE[HERO])
SIDE = {"L": "r", "R": "l"}     # the old scripts call the side on -X "L"; for Manny that is the right
PELVIS_PARTS = ("Skirt", "Belt", "Buckle", "Tabard", "Pouch", "Hem", "Slit", "Panel")


def old_joints():
    """Head and tail of every bone in the hero's own armature."""
    arm = hero.build_armature()
    joints = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
    bpy.data.objects.remove(arm)
    return joints


def import_manny():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=MANNY_FBX)
    new = set(bpy.data.objects) - before
    arm = next(o for o in new if o.type == "ARMATURE")
    world = arm.matrix_world.copy()
    arm.parent = None
    arm.matrix_world = world
    for obj in new - {arm}:
        bpy.data.objects.remove(obj)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    arm.name = "root"       # the armature object becomes Manny's "root" bone in the FBX
    return arm


def fit_skeleton(arm, old):
    """Drops the unused bones and moves the rest to the hero's proportions. Returns old and new joints."""
    manny = {b.name: b.head_local.copy() for b in arm.data.bones}

    def direction(a, b):
        return (manny[b] - manny[a]).normalized()

    def length(name):
        return (old[name][1] - old[name][0]).length

    new = {}
    pelvis_z = old["thigh_L"][0].z + 0.03
    head_z = old["head"][0].z
    scale = (head_z - pelvis_z) / (manny["head"].z - manny["pelvis"].z)
    for name in ("pelvis", "head", *SPINE):
        new[name] = Vector((0.0, manny[name].y - manny["pelvis"].y, pelvis_z + (manny[name].z - manny["pelvis"].z) * scale))
    for o, s in SIDE.items():
        sx = 1 if s == "l" else -1
        new[f"clavicle_{s}"] = Vector((sx * 0.02, new["spine_05"].y, old[f"upper_arm_{o}"][0].z + 0.02))
        shoulder = old[f"upper_arm_{o}"][0].copy()
        elbow = shoulder + direction(f"upperarm_{s}", f"lowerarm_{s}") * length(f"upper_arm_{o}")
        wrist = elbow + direction(f"lowerarm_{s}", f"hand_{s}") * length(f"forearm_{o}")
        new[f"upperarm_{s}"], new[f"lowerarm_{s}"], new[f"hand_{s}"] = shoulder, elbow, wrist
        hip = old[f"thigh_{o}"][0].copy()
        knee = hip + direction(f"thigh_{s}", f"calf_{s}") * length(f"thigh_{o}")
        ankle = knee + direction(f"calf_{s}", f"foot_{s}") * length(f"calf_{o}")
        new[f"thigh_{s}"], new[f"calf_{s}"], new[f"foot_{s}"] = hip, knee, ankle
        new[f"ball_{s}"] = ankle + direction(f"foot_{s}", f"ball_{s}") * 0.14

    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.data.edit_bones
    for bone in bones:
        bone.use_connect = False
    for bone in [b for b in bones if b.name not in KEEP]:
        bones.remove(bone)
    for bone in bones:
        delta = new[bone.name] - bone.head
        head, tail = bone.head + delta, bone.tail + delta
        bone.head, bone.tail = head, tail
    bpy.ops.object.mode_set(mode="OBJECT")
    return new


def turn(part, start, end, new_start, new_end):
    """Moves a mesh rigidly so the old limb segment lies along the new one."""
    q = (end - start).normalized().rotation_difference((new_end - new_start).normalized())
    part.data.transform(Matrix.Translation(new_start) @ q.to_matrix().to_4x4() @ Matrix.Translation(-start))


def refit(parts, old, new):
    """Re-poses every part into Manny's rest pose and gives it a Manny bone."""
    d_new, up_new = (Vector(v).normalized() for v in HOLD[HERO])
    up_new = (up_new - d_new * up_new.dot(d_new)).normalized()
    d_old, up_old = Vector((0.0, -1.0, 0.0)), Vector((0.0, 0.0, 1.0))
    basis = lambda d, up: Matrix((d, up, d.cross(up))).transposed()
    weapon = (Matrix.Translation(new["hand_r"] + GRIP_OFFSET)
              @ (basis(d_new, up_new) @ basis(d_old, up_old).transposed()).to_4x4()
              @ Matrix.Translation(-OLD_GRIP[HERO] * WEAPON_SCALE))
    out = []
    for obj, colour, bone in parts:
        name = obj.name
        if callable(bone):      # skirt, kilt, tunic, cape: weighted on the old rig, here one bone each
            out.append((obj, colour, "spine_05" if name.startswith("Cape") else "pelvis"))
            continue
        side = SIDE.get(bone[-1]) if bone[-2:] in ("_L", "_R") else None
        if bone == "rifle":
            obj.data.transform(weapon)
            target = "hand_r"
        elif bone == "head":
            obj.data.transform(Matrix.Translation(new["head"] - old["head"][0]))
            target = "head"
        elif bone == "spine":
            if name.startswith("Pauldron"):
                target = "clavicle_" + SIDE["L" if "_L" in name else "R"]
            elif name.startswith(PELVIS_PARTS):
                target = "pelvis"
            else:
                target = "spine_02" if name.startswith("Waist") else "spine_05"
        elif bone.startswith("upper_arm"):
            turn(obj, *old[bone], new[f"upperarm_{side}"], new[f"lowerarm_{side}"])
            target = f"upperarm_{side}"
        elif bone.startswith("forearm"):
            turn(obj, *old[bone], new[f"lowerarm_{side}"], new[f"hand_{side}"])
            target = f"hand_{side}" if name.startswith(("Hand", "Fist")) else f"lowerarm_{side}"
        elif name.startswith(("Boot_", "ToeCap", "Sandal")):
            ankle = new[f"foot_{side}"] - old["calf_" + bone[-1]][1]
            obj.data.transform(Matrix.Translation((ankle.x, ankle.y, 0.0)))
            # A tall boot shaft belongs to the calf; a shoe to the foot.
            target = f"calf_{side}" if HERO == "mage" and name.startswith("Boot_") else f"foot_{side}"
        elif bone.startswith("thigh"):
            turn(obj, *old[bone], new[f"thigh_{side}"], new[f"calf_{side}"])
            target = f"thigh_{side}"
        else:
            turn(obj, *old[bone], new[f"calf_{side}"], new[f"foot_{side}"])
            target = f"calf_{side}"
        out.append((obj, colour, target))
    return out


def to_centimetres(arm, meshes):
    """Manny's animations need a root of scale 1, so the file is written in centimetres."""
    scale = Matrix.Scale(100.0, 4)
    arm.data.transform(scale)
    for mesh in meshes:
        mesh.data.transform(scale)
    bpy.context.scene.unit_settings.scale_length = 0.01


def export(path, arm, mesh):
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                             object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False,
                             path_mode="COPY", embed_textures=False)


def resize(parts, old):
    """Scales the hero (body and old joints) to SIZE; the weapon only by the smallest factor."""
    body = Matrix.Diagonal((*SIZE[HERO], 1.0))
    weapon = Matrix.Scale(WEAPON_SCALE, 4)
    for obj, _, bone in parts:
        obj.data.transform(weapon if bone == "rifle" else body)
    for name, (head, tail) in list(old.items()):
        old[name] = (body @ head, body @ tail)


def main():
    base.clear_scene()
    parts = hero.build_parts()
    if HERO == "medic":     # the drone is a separate prop (build_medic_drone.py)
        for obj, _, bone in parts:
            if bone == "drone":
                bpy.data.objects.remove(obj)
        parts = [p for p in parts if p[2] != "drone"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    old = old_joints()
    resize(parts, old)
    arm = import_manny()
    new = fit_skeleton(arm, old)
    parts = refit(parts, old, new)
    base.bind_parts(parts)
    os.makedirs(OUT_DIR, exist_ok=True)
    body = base.join_parts(parts)
    body.name = f"{NAME}_manny_LOD0"
    body.data.materials[0].name = f"M_{NAME}_manny"
    meshes = (body,
              base.decimate_copy(body, 0.45, f"{NAME}_manny_LOD1"),
              base.decimate_copy(body, min(0.20, 640 / base.triangles(body)), f"{NAME}_manny_LOD2"))
    for mesh in meshes:
        base.attach(mesh, arm)
    to_centimetres(arm, meshes)
    for lod, mesh in enumerate(meshes):
        export(os.path.join(OUT_DIR, f"{NAME}_manny_LOD{lod}.fbx"), arm, mesh)
        print(f"[manny] LOD{lod}: {base.triangles(mesh)} triangles")
    print(f"[manny] {NAME}: bones={len(arm.data.bones) + 1}")


if __name__ == "__main__":
    main()
