"""Fits the water rifle of the "rifle-grade1-weapon" Blender project into the Rifle hero's right hand.

  blender -b --factory-startup --python game/unreal_export/fit_rifle_water_gun.py -- rifle
Reads blender/rifle/grade1/main-weapon/ (its LOD FBX files and palette; the project is not changed). Writes
game/characters/rifle/gear/rifle_male_water_rifle(_lod1,_lod2).fbx and rifle_male_water_rifle_palette.png.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector as V

sys.path.insert(0, str(Path(__file__).parent))
import build_gear as g

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "blender/rifle/grade1/main-weapon"
GEAR = ROOT / "game/characters/rifle/gear"
SCALE = 1.1                       # the hero's rifle is a big one
GLOW = {7: 255, 5: 70, 6: 70}     # palette swatch -> glow (alpha): the rings brightly, the water softly


def palette():
    """The project's picture with the glow in its alpha, as the gear material reads it."""
    image = bpy.data.images.load(str(PROJECT / "palette.png"))
    w, h = image.size
    pixels = list(image.pixels)
    for y in range(h):
        for x in range(w):
            pixels[(y * w + x) * 4 + 3] = GLOW.get(int(x * 13 / w), 0) / 255
    out = bpy.data.images.new("water_rifle", w, h, alpha=True)
    out.alpha_mode = "CHANNEL_PACKED"
    out.pixels = pixels
    out.filepath_raw = str(GEAR / "rifle_male_water_rifle_palette.png")
    out.file_format = "PNG"
    out.save()


def main():
    old = g.mt.old_joints()
    g.base.clear_scene()
    palette()
    g.mt.resize([], old)
    arm = g.mt.import_manny()
    joints = g.mt.fit_skeleton(arm, old)
    forward, up = (V(a).normalized() for a in g.mt.HOLD["rifle"])
    up = (up - forward * up.dot(forward)).normalized()
    basis = lambda d, v: Matrix((d, v, d.cross(v))).transposed()
    turn = basis(forward, up) @ basis(V((0, -1, 0)), V((0, 0, 1))).transposed()
    anchor = joints["hand_r"] + g.mt.GRIP_OFFSET
    fit = Matrix.Translation(anchor) @ turn.to_4x4() @ Matrix.Scale(SCALE, 4)
    meshes = []
    for lod in (0, 1, 2):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(PROJECT / f"rifle-grade1-weapon_LOD{lod}.fbx"), use_image_search=False)
        new = set(bpy.data.objects) - before
        mesh = next(o for o in new if o.type == "MESH")
        bpy.context.view_layer.update()
        mesh.data.transform(fit @ mesh.matrix_world)
        mesh.parent = None
        mesh.matrix_world = Matrix()
        mesh.name = f"rifle_male_water_rifle{'' if lod == 0 else f'_lod{lod}'}"
        mesh.vertex_groups.clear()
        mesh.vertex_groups.new(name="hand_r").add(range(len(mesh.data.vertices)), 1.0, "REPLACE")
        g.base.attach(mesh, arm)
        meshes.append(mesh)
        print("RIFLE", mesh.name, g.base.triangles(mesh), "triangles")
    g.mt.to_centimetres(arm, meshes)
    for mesh in meshes:
        g.mt.export(str(GEAR / f"{mesh.name}.fbx"), arm, mesh)


if __name__ == "__main__":
    main()
