r"""The ground of Land City, built from its walk map and height data: flat ground where heroes walk, raised mountains,
a sunken river and lava, the raised city wall. Colours come from one texture (the painted picture, cleaned).

Run:  python game/unreal_export/build_landground_data.py     (once, after the walk map changes)
      "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/build_landterrain.py
Writes game/maps/landcity/SM_landcity_Land.fbx.

World: tile (x, y) is centred on world ((x - 128) * 100, (y - 128) * 100) cm. Blender's Y is mirrored on import, so the mesh is built with y negated.
"""
import os

import bmesh
import bpy
import numpy as np

NAME = "landcity"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "game", "maps", NAME)
BOTTOM = -12.0


def main():
    import json
    off = np.load(os.path.join(DIR, "landcity_off.npy"))                          # [y, x] metres from the smooth ground
    L = np.array(json.load(open(os.path.join(DIR, "landcity_base.json"))))        # [v, u]: the smooth ground every 4 tiles

    def S(i, j):
        """The smooth ground at tile corner (i, j): two triangles per 4 x 4 cell, split along the / diagonal."""
        cu, cv = min(i // 4, 63), min(j // 4, 63)
        a, b = (i - 4 * cu) / 4.0, (j - 4 * cv) / 4.0
        l00, l10, l01, l11 = L[cv, cu], L[cv, cu + 1], L[cv + 1, cu], L[cv + 1, cu + 1]
        return float(l00 + (l10 - l00) * a + (l11 - l10) * b) if a >= b else float(l00 + (l11 - l01) * a + (l01 - l00) * b)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    verts = {}

    def vert(i, j, z):
        key = (i, j, round(z, 3))
        if key not in verts:
            verts[key] = bm.verts.new((i - 128.5, -(j - 128.5), z))        # vertex i lies between tile i-1 and tile i
        return verts[key]

    def face(pts, dark, up=None):
        f = bm.faces.new([vert(*p) for p in pts])
        for loop, (i, j, _z) in zip(f.loops, pts):
            loop[uv].uv = ((0.5 if dark else 0.0) + i / 256.0 * 0.5, j / 256.0)
        f.normal_update()
        return f

    def top(pts):
        f = face(pts, False)
        if f.normal.z < 0:
            f.normal_flip()

    def tri(x, y, o, size):
        """The two triangles of a block of size x size tiles with offset o (split along the / diagonal)."""
        c = [(x, y), (x + size, y), (x + size, y + size), (x, y + size)]
        p = [(i, j, S(i, j) + o) for i, j in c]
        top([p[0], p[1], p[2]])
        top([p[0], p[2], p[3]])

    for cy in range(64):
        for cx in range(64):
            block = off[cy * 4:cy * 4 + 4, cx * 4:cx * 4 + 4]
            if (block == block[0, 0]).all():
                tri(cx * 4, cy * 4, float(block[0, 0]), 4)
            else:
                for sy in range(cy * 4, cy * 4 + 4, 2):                  # a 2 x 2 block, or its four tiles
                    for sx in range(cx * 4, cx * 4 + 4, 2):
                        sub = off[sy:sy + 2, sx:sx + 2]
                        if (sub == sub[0, 0]).all():
                            tri(sx, sy, float(sub[0, 0]), 2)
                        else:
                            for y in range(sy, sy + 2):
                                for x in range(sx, sx + 2):
                                    tri(x, y, float(off[y, x]), 1)

    # sides: wherever a tile is higher than its neighbour, a wall down to the neighbour's top
    for y in range(256):
        for x in range(256):
            o = float(off[y, x])
            for dx, dy, a, b in ((0, -1, (x, y), (x + 1, y)), (0, 1, (x + 1, y + 1), (x, y + 1)),
                                 (-1, 0, (x, y + 1), (x, y)), (1, 0, (x + 1, y), (x + 1, y + 1))):
                nx, ny = x + dx, y + dy
                no = float(off[ny, nx]) if 0 <= nx < 256 and 0 <= ny < 256 else -8.0
                if no < o:
                    f = face([(a[0], a[1], S(*a) + o), (b[0], b[1], S(*b) + o), (b[0], b[1], S(*b) + no), (a[0], a[1], S(*a) + no)], True)
                    out = (dx, -dy)                                   # outwards, in Blender's mirrored y
                    if f.normal.x * out[0] + f.normal.y * out[1] < 0:
                        f.normal_flip()
    far = 400
    f = bm.faces.new([vert(-far, -far, BOTTOM), vert(256 + far, -far, BOTTOM), vert(256 + far, 256 + far, BOTTOM), vert(-far, 256 + far, BOTTOM)])
    for loop in f.loops:
        loop[uv].uv = (0.75, 0.5)
    bm.normal_update()
    for f in bm.faces:                                    # the seabed far below faces up too
        if f.normal.z < -0.9:
            f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces)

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
