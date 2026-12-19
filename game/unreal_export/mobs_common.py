"""Shared helpers for the monster builders (build_mobs.py, build_beasts.py): palette, shapes, skinning, LODs, export.

A mob is a list of parts (object, palette colour index, bone name). Parts are rigid (weight 1.0 on one bone), like the
heroes. Shapes are built in metres in the rest pose of the skeleton, then the file is written in centimetres (as
the hero files are) so Unreal's scale stays 1.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_rifle_male as base          # noqa: E402  (palette writer, join, decimate, triangles helpers)

REPO = base.REPO
MOBS_DIR = os.path.join(REPO, "game", "characters", "mobs")
CROWD_LOD2_TRIS = 700                  # the proposed crowd rule: LOD2 at most about 700 triangles


class Palette:
    """Named swatches: Palette([(name, (r, g, b), glow)]) then pal["name"] gives the colour index."""

    def __init__(self, entries):
        self.entries = [(n, rgb, 255 if glow else 0) for n, rgb, glow in entries]
        self.index = {n: i for i, (n, _, _) in enumerate(self.entries)}

    def __getitem__(self, name):
        return self.index[name]


class Mob:
    """Collects parts for one monster. Positions are in metres, rest pose, front is -Y, Z up."""

    def __init__(self, name, palette):
        self.name, self.pal, self.parts = name, palette, []
        self.n = 0

    def _add(self, obj, colour, bone):
        self.n += 1
        obj.name = f"{self.name}_{self.n}"
        self.parts.append((obj, self.pal[colour] if isinstance(colour, str) else colour, bone))
        return obj

    def sphere(self, centre, size, colour, bone, rot=(0, 0, 0)):
        """An ellipsoid: size is (x, y, z) radii."""
        return self._add(base.add_part("sphere", "p", centre, size, rot, radius=1.0), colour, bone)

    def box(self, centre, size, colour, bone, rot=(0, 0, 0)):
        """A block: size is (x, y, z) half-extents."""
        return self._add(base.add_part("cube", "p", centre, size, rot, size=2.0), colour, bone)

    def cone(self, a, b, r_a, r_b, colour, bone, verts=10):
        """A cylinder or cone from point a (radius r_a) to point b (radius r_b)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        length = d.length
        quat = Vector((0, 0, 1)).rotation_difference(d.normalized())
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r_a, radius2=r_b, depth=length,
                                        location=(a + b) / 2, rotation=quat.to_euler())
        return self._add(bpy.context.active_object, colour, bone)

    def beam(self, a, b, width, depth, colour, bone):
        """A square bar from a to b."""
        a, b = Vector(a), Vector(b)
        d = b - a
        quat = Vector((0, 0, 1)).rotation_difference(d.normalized())
        obj = base.add_part("cube", "p", (a + b) / 2, (width, depth, d.length / 2), quat.to_euler(), size=2.0)
        return self._add(obj, colour, bone)

    def limb(self, a, b, r_a, r_b, colour, bone, joint=True):
        """A tapered limb segment with a round joint at b."""
        self.cone(a, b, r_a, r_b, colour, bone)
        if joint:
            self.sphere(b, (r_b * 1.08,) * 3, colour, bone)


def prepare(mob, arm, out_name):
    """Binds and joins the mob and makes its LODs, skinned to the armature (still in metres)."""
    base.OUT_DIR = os.path.join(MOBS_DIR, out_name)
    base.PALETTE = mob.pal.entries
    base.PALETTE_PATH = os.path.join(base.OUT_DIR, out_name + "_palette.png")
    os.makedirs(base.OUT_DIR, exist_ok=True)
    parts = mob.parts
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    base.bind_parts(parts)
    body = base.join_parts(parts)
    body.name = f"{out_name}_LOD0"
    body.data.materials[0].name = f"M_{out_name}"
    tris = base.triangles(body)
    meshes = (body, base.decimate_copy(body, 0.45, f"{out_name}_LOD1"),
              base.decimate_copy(body, min(0.25, CROWD_LOD2_TRIS / tris), f"{out_name}_LOD2"))
    for mesh in meshes:
        base.attach(mesh, arm)
    return meshes


def build_pair(mob, arm, out_name):
    """Binds, joins and writes LOD0, LOD1 and LOD2 of the mob. The armature is scaled to centimetres here."""
    meshes = prepare(mob, arm, out_name)
    scale = Matrix.Scale(100.0, 4)
    arm.data.transform(scale)
    for mesh in meshes:
        mesh.data.transform(scale)
    bpy.context.scene.unit_settings.scale_length = 0.01
    for lod, mesh in enumerate(meshes):
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        mesh.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(base.OUT_DIR, f"{out_name}_LOD{lod}.fbx"), use_selection=True,
                                 apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, path_mode="COPY", embed_textures=False)
        print(f"[mob] {out_name} LOD{lod}: {base.triangles(mesh)} triangles")
    return meshes[0]
