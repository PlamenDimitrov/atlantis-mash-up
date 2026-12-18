r"""The simplest hero body: one box per limb on Manny's skeleton (26 bones), used as a stand-in.

Joints stay where Manny has them. Needs game/characters/manny/SKM_Manny_Simple.fbx.
Writes game/characters/manny/simple/hero_simple.fbx.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_hero_simple.py
"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_manny_trial as manny       # its hero argument is unused here
import build_rifle_male as base

OUT = os.path.join(base.REPO, "game", "characters", "manny", "simple", "hero_simple.fbx")


def block(name, a, b, width, depth, bone):
    """A box from point a to point b; width is left to right, depth front to back (both at a and b)."""
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    across = Vector((1.0, 0.0, 0.0))
    across = (across - axis * across.dot(axis)).normalized()
    front = axis.cross(across)
    wa, wb = width if isinstance(width, tuple) else (width, width)
    da, db = depth if isinstance(depth, tuple) else (depth, depth)
    verts = [p + across * (sx * w / 2) + front * (sy * d / 2)
             for p, w, d in ((a, wa, da), (b, wb, db)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    group = obj.vertex_groups.new(name=bone)
    group.add(range(len(verts)), 1.0, "REPLACE")
    return obj


def main():
    base.clear_scene()
    arm = manny.import_manny()
    j = {b.name: b.head_local.copy() for b in arm.data.bones}

    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bone in arm.data.edit_bones:
        bone.use_connect = False
    for bone in [b for b in arm.data.edit_bones if b.name not in manny.KEEP]:
        arm.data.edit_bones.remove(bone)
    bpy.ops.object.mode_set(mode="OBJECT")

    up = Vector((0.0, 0.0, 1.0))
    parts = [
        block("Hips", j["pelvis"] - up * 0.07, j["spine_02"], 0.30, 0.19, "pelvis"),
        block("Waist", j["spine_02"], j["spine_04"], (0.26, 0.28), 0.17, "spine_02"),
        block("Chest", j["spine_04"], j["neck_01"], (0.32, 0.42), (0.22, 0.20), "spine_05"),
        block("Neck", j["neck_01"], j["head"], 0.10, 0.10, "neck_01"),
        block("Head", j["head"], j["head"] + up * 0.23, 0.19, 0.21, "head"),
        block("Visor", j["head"] + Vector((0, -0.115, 0.09)), j["head"] + Vector((0, -0.115, 0.15)),
              0.15, 0.03, "head"),     # shows which way the hero faces
    ]
    for s in "lr":
        shoulder, elbow, wrist = j[f"upperarm_{s}"], j[f"lowerarm_{s}"], j[f"hand_{s}"]
        hip, knee, ankle, ball = j[f"thigh_{s}"], j[f"calf_{s}"], j[f"foot_{s}"], j[f"ball_{s}"]
        parts += [
            block(f"UpperArm_{s}", shoulder, elbow, (0.12, 0.09), (0.12, 0.09), f"upperarm_{s}"),
            block(f"LowerArm_{s}", elbow, wrist, (0.095, 0.075), (0.095, 0.075), f"lowerarm_{s}"),
            block(f"Hand_{s}", wrist, wrist + (wrist - elbow).normalized() * 0.11, 0.09, 0.09, f"hand_{s}"),
            block(f"Thigh_{s}", hip, knee, (0.17, 0.12), (0.17, 0.12), f"thigh_{s}"),
            block(f"Calf_{s}", knee, ankle, (0.12, 0.095), (0.13, 0.095), f"calf_{s}"),
            block(f"Foot_{s}", Vector((ankle.x, ankle.y + 0.07, 0.05)), Vector((ball.x, ball.y - 0.06, 0.035)),
                  0.11, (0.10, 0.07), f"foot_{s}"),
        ]

    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = "hero_simple"
    body.data.materials.append(bpy.data.materials.new("M_HeroSimple"))
    base.attach(body, arm)
    manny.to_centimetres(arm, (body,))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    manny.export(OUT, arm, body)
    print(f"[simple] {base.triangles(body)} triangles, bones={len(arm.data.bones) + 1}")


if __name__ == "__main__":
    main()
