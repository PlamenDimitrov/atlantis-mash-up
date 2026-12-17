r"""Builds a stylised low-poly Edelweiss (Bulgarian: Еделвайс) flower clump as a static mesh prop.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_edelweiss.py

Writes game/props/edelweiss/SM_Edelweiss.fbx and edelweiss_palette.png (one material, colours from the
palette). Sized up from the real plant (about 45 cm across) so it reads from the top-down camera.
"""
import math
import os
import random
import struct
import zlib

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(REPO, "game", "props", "edelweiss")
PALETTE = [(244, 245, 232), (212, 218, 196), (238, 196, 52), (96, 132, 72)]
WHITE, SHADE, YELLOW, GREEN = range(len(PALETTE))


def write_palette(path):
    cell = 8
    row = b"".join(bytes((*rgb, 255)) * cell for rgb in PALETTE)
    raw = (b"\x00" + row) * cell

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    head = struct.pack(">IIBBBBB", cell * len(PALETTE), cell, 8, 6, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Builder:
    def __init__(self):
        self.verts, self.faces, self.colours = [], [], []

    def face(self, points, colour):
        start = len(self.verts)
        self.verts.extend(points)
        order = list(range(start, start + len(points)))
        for indices in (order, None):
            if indices is None:  # back face, so thin petals show from both sides
                start = len(self.verts)
                self.verts.extend(points)
                indices = list(range(start, start + len(points)))[::-1]
            self.faces.append(indices)
            self.colours.append(colour)

    def petal(self, base, angle, length, width, rise, colour):
        """A pointed, slightly arched petal made of two quads' worth of triangles."""
        bx, by, bz = base
        dx, dy = math.cos(angle), math.sin(angle)
        px, py = -dy * width, dx * width
        mid = (bx + dx * length * 0.55, by + dy * length * 0.55, bz + rise)
        tip = (bx + dx * length, by + dy * length, bz + rise * 0.55)
        left = (mid[0] + px, mid[1] + py, mid[2])
        right = (mid[0] - px, mid[1] - py, mid[2])
        ridge = (mid[0], mid[1], mid[2] + width * 0.45)
        for tri in ((base, right, ridge), (base, ridge, left), (ridge, right, tip), (left, ridge, tip)):
            self.face(list(tri), colour)

    def dome(self, centre, radius, height, colour, sides=6):
        cx, cy, cz = centre
        ring = [(cx + radius * math.cos(2 * math.pi * i / sides), cy + radius * math.sin(2 * math.pi * i / sides), cz)
                for i in range(sides)]
        for i in range(sides):
            self.face([ring[i], ring[(i + 1) % sides], (cx, cy, cz + height)], colour)

    def stem(self, a, b, radius, sides=4):
        def ring(p):
            return [(p[0] + radius * math.cos(2 * math.pi * i / sides),
                     p[1] + radius * math.sin(2 * math.pi * i / sides), p[2]) for i in range(sides)]
        low, high = ring(a), ring(b)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([low[i], low[j], high[j], high[i]], GREEN)


def flower(b, head, size, rng):
    b.stem((head[0] * 0.3, head[1] * 0.3, 0.0), head, 0.009)
    turn = rng.uniform(0, math.tau)
    for i in range(9):  # long outer woolly bracts
        angle = turn + i * math.tau / 9 + rng.uniform(-0.12, 0.12)
        b.petal(head, angle, size * rng.uniform(0.82, 1.12), size * 0.16, size * 0.16, WHITE)
    for i in range(6):  # short inner bracts
        angle = turn + math.tau / 12 + i * math.tau / 6
        b.petal((head[0], head[1], head[2] + 0.012), angle, size * 0.55, size * 0.13, size * 0.2, SHADE)
    b.dome((head[0], head[1], head[2] + 0.035), size * 0.14, size * 0.14, YELLOW)
    for i in range(5):
        a = turn + i * math.tau / 5
        b.dome((head[0] + math.cos(a) * size * 0.2, head[1] + math.sin(a) * size * 0.2, head[2] + 0.03),
               size * 0.085, size * 0.1, YELLOW, sides=5)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    palette = os.path.join(OUT_DIR, "edelweiss_palette.png")
    write_palette(palette)
    rng = random.Random(7)
    b = Builder()
    flower(b, (0.00, 0.02, 0.30), 0.17, rng)
    flower(b, (-0.17, -0.11, 0.20), 0.125, rng)
    flower(b, (0.17, -0.07, 0.17), 0.11, rng)
    for i in range(7):  # narrow leaves around the base
        angle = i * math.tau / 7 + 0.3
        b.petal((0.0, 0.0, 0.01), angle, rng.uniform(0.22, 0.30), 0.035, 0.07, GREEN)

    mesh = bpy.data.meshes.new("SM_Edelweiss")
    mesh.from_pydata(b.verts, [], b.faces)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly, colour in zip(mesh.polygons, b.colours):
        for li in poly.loop_indices:
            uv.data[li].uv = ((colour + 0.5) / len(PALETTE), 0.5)
    mesh.materials.append(bpy.data.materials.new("M_Edelweiss"))
    mesh.update()
    obj = bpy.data.objects.new("SM_Edelweiss", mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT_DIR, "SM_Edelweiss.fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, path_mode="COPY",
                             embed_textures=False)
    print(f"[edelweiss] {sum(len(f) - 2 for f in b.faces)} triangles")


main()
