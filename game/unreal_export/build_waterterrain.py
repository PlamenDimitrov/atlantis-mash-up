r"""The ground of an underwater map, built from its walk map: flat tops where heroes can walk, cliffs on every edge,
a seabed far below. The edges are exactly the walk map's tile edges, so what the server allows the client can walk.

Run:  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/build_waterterrain.py -- watercity1
Writes game/maps/<map>/SM_<Name>_Land.fbx and <map>_palette.png (4 swatches: city, sand, rock, deep).

World: tile (x, y) is centred on world ((x - 128) * 100, (y - 128) * 100) cm. Blender's Y is mirrored on import, so the mesh is built with y negated.
"""
import os
import sys

import bmesh
import bpy
import numpy as np

NAME = sys.argv[-1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "game", "maps", NAME)
CLIFF_M = 12.0              # how far the cliffs drop, metres
COLOURS = {"city": (150, 150, 138), "sand": (196, 178, 128), "rock": (62, 74, 88), "deep": (22, 40, 58)}
INDEX = {k: i for i, k in enumerate(COLOURS)}


def main():
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)       # [y, x]
    walk = (att & 4) == 0
    safe = (att & 1) != 0
    img = bpy.data.images.new("pal", len(COLOURS) * 16, 16, alpha=False)
    px = np.zeros((16, len(COLOURS) * 16, 4), np.float32)
    for i, c in enumerate(COLOURS.values()):
        px[:, i * 16:(i + 1) * 16] = [(v / 255.0) ** 2.2 for v in c] + [1.0]     # the file is read as sRGB
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(DIR, f"{NAME}_palette.png")
    img.file_format = "PNG"
    img.save()

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    verts = {}

    def vert(i, j, z):
        key = (i, j, z)
        if key not in verts:
            verts[key] = bm.verts.new((i - 128.5, -(j - 128.5), z))        # vertex i lies between tile i-1 and tile i
        return verts[key]

    def quad(pts, colour):
        f = bm.faces.new([vert(*p) for p in pts])
        u = (INDEX[colour] + 0.5) / len(COLOURS)
        for loop in f.loops:
            loop[uv].uv = (u, 0.5)
        return f

    top, bottom, wall_top = 0.0, -CLIFF_M, 3.0
    wall = (att & 2) != 0
    height = np.where(walk, top, np.where(wall, wall_top, bottom))            # the height of each tile's top
    for y in range(256):
        for x in range(256):
            h = height[y, x]
            if h == bottom:
                continue
            colour = "rock" if wall[y, x] else "city" if safe[y, x] else "sand"
            quad([(x, y, h), (x + 1, y, h), (x + 1, y + 1, h), (x, y + 1, h)], colour)
            # a side wherever the neighbour is lower, down to the neighbour's height (the seabed for nothing at all)
            for dx, dy, a, b in ((0, -1, (x, y), (x + 1, y)), (0, 1, (x + 1, y + 1), (x, y + 1)),
                                 (-1, 0, (x, y + 1), (x, y)), (1, 0, (x + 1, y), (x + 1, y + 1))):
                nx, ny = x + dx, y + dy
                nh = height[ny, nx] if 0 <= nx < 256 and 0 <= ny < 256 else bottom
                if nh < h:
                    quad([(a[0], a[1], h), (b[0], b[1], h), (b[0], b[1], nh), (a[0], a[1], nh)], "rock")
    far = 400
    quad([(-far, -far, bottom), (256 + far, -far, bottom), (256 + far, 256 + far, bottom), (-far, 256 + far, bottom)], "deep")
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts, edges=bm.edges, use_dissolve_boundaries=False)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    # the walls were made in one winding and mirrored y flips it: point every normal away from the ground below
    for f in bm.faces:
        c = f.calc_center_median()
        up = f.normal.z
        if abs(up) > 0.9:
            if up < 0:
                f.normal_flip()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:      # recalc may flip the closed-surface guess; tops and the seabed face up
        if f.normal.z < -0.9:
            f.normal_flip()

    mesh = bpy.data.meshes.new("land")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = False
    obj = bpy.data.objects.new(f"SM_{NAME}_Land", mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.new(f"M_{NAME}_land")
    mesh.materials.append(mat)
    obj.data.transform(__import__("mathutils").Matrix.Scale(100.0, 4))
    bpy.context.scene.unit_settings.scale_length = 0.01
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    out = os.path.join(DIR, f"SM_{NAME}_Land.fbx")
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, apply_scale_options="FBX_SCALE_NONE",
                             object_types={"MESH"}, path_mode="COPY", embed_textures=False)
    print(f"[terrain] {NAME}: {len(mesh.polygons)} triangles -> {out}")


if __name__ == "__main__":
    main()
