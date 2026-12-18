r"""Builds the low-poly props of the UnderwaterCity map: the air bubble city and the sea around it.

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_underwater_props.py

Writes game/props/underwater/SM_*.fbx and underwater_palette.png. Every mesh takes its colours from
the one palette (UV0). SM_Bubbles also stores each bubble's starting height in UV1, for the material
that lets them rise. build_underwater_city.py imports them and builds the map.
"""
import math
import os
import random
import struct
import zlib

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(REPO, "game", "props", "underwater")
COLOURS = {
    "stone": (214, 200, 172), "stone_dark": (163, 148, 126), "paving": (196, 178, 146), "gold": (232, 188, 84),
    "roof": (184, 86, 74), "roof_blue": (66, 124, 146), "wood": (132, 92, 62), "cloth": (224, 214, 190),
    "glow": (255, 224, 156), "door": (74, 54, 48), "skin": (226, 176, 138), "robe": (84, 104, 168),
    "robe2": (158, 76, 108), "hair": (70, 48, 40), "rock": (52, 70, 82), "rock_light": (76, 100, 110),
    "coral_pink": (214, 82, 132), "coral_orange": (224, 122, 62), "coral_purple": (124, 84, 176),
    "weed": (44, 128, 92), "weed_light": (84, 164, 104), "bubble": (184, 232, 240), "glass": (170, 232, 244),
}
NAMES = list(COLOURS)
CITY_RADIUS = 28.0  # metres; build_underwater_city.py uses the same


def write_palette(path):
    cell = 8
    row = b"".join(bytes((*COLOURS[n], 255)) * cell for n in NAMES)
    raw = (b"\x00" + row) * cell

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    head = struct.pack(">IIBBBBB", cell * len(NAMES), cell, 8, 6, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Mesh:
    def __init__(self):
        self.verts, self.faces, self.colours, self.extra = [], [], [], []

    def face(self, points, colour, extra=0.0):
        start = len(self.verts)
        self.verts.extend(points)
        self.faces.append(list(range(start, start + len(points))))
        self.colours.append(colour)
        self.extra.append(extra)

    def sheet(self, points, colour):
        """Seen from both sides (leaves, cloth)."""
        self.face(points, colour)
        self.face(points[::-1], colour)

    def box(self, cx, cy, z, sx, sy, sz, colour):
        x0, x1, y0, y1, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z + sz
        a, b, c, d = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        for quad in ((e, f, g, h), (a, b, f, e), (b, c, g, f), (c, d, h, g), (d, a, e, h), (d, c, b, a)):
            self.face(list(quad), colour)

    def lathe(self, profile, sides, colour, centre=(0, 0, 0), squash=1.0, extra=0.0, jitter=None):
        """Spins a profile of (radius, height) pairs, listed bottom to top, around the upright axis."""
        cx, cy, cz = centre
        rings = []
        for radius, height in profile:
            ring = []
            for i in range(sides):
                a = math.tau * i / sides
                r = radius * (jitter(i, height) if jitter else 1.0)
                ring.append((cx + r * math.cos(a), cy + r * math.sin(a) * squash, cz + height))
            rings.append(ring)
        for low, high, (r0, _), (r1, _) in zip(rings, rings[1:], profile, profile[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                if r1 == 0:
                    self.face([low[i], low[j], high[i]], colour, extra)
                elif r0 == 0:
                    self.face([low[i], high[j], high[i]], colour, extra)
                else:
                    self.face([low[i], low[j], high[j], high[i]], colour, extra)

    def tube(self, a, b, r0, r1, colour, sides=5):
        def ring(p, r):
            return [(p[0] + r * math.cos(math.tau * i / sides), p[1] + r * math.sin(math.tau * i / sides), p[2])
                    for i in range(sides)]
        low, high = ring(a, r0), ring(b, r1)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([low[i], low[j], high[j], high[i]], colour)
        self.face(high, colour)

    def export(self, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        uv = mesh.uv_layers.new(name="UVMap")
        second = mesh.uv_layers.new(name="Height")
        for poly, colour, extra in zip(mesh.polygons, self.colours, self.extra):
            for li in poly.loop_indices:
                uv.data[li].uv = ((NAMES.index(colour) + 0.5) / len(NAMES), 0.5)
                second.data[li].uv = (extra, 0.0)
        mesh.materials.append(bpy.data.materials.new("M_Underwater"))
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT_DIR, name + ".fbx"), use_selection=True,
                                 apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"},
                                 mesh_smooth_type="FACE", path_mode="COPY", embed_textures=False)
        print(f"[underwater] {name}: {sum(len(f) - 2 for f in self.faces)} triangles")


def house(roof):
    m = Mesh()
    m.lathe([(3.0, 0.0), (3.0, 0.3)], 12, "stone_dark")
    m.lathe([(2.7, 0.3), (2.6, 2.8)], 12, "stone")
    m.lathe([(3.0, 2.8), (2.6, 3.7), (1.6, 4.5), (0.25, 5.0), (0.0, 5.05)], 12, roof)
    m.lathe([(0.25, 5.0), (0.3, 5.35), (0.0, 5.7)], 6, "gold")
    m.box(2.62, 0, 0.3, 0.25, 1.3, 1.9, "door")
    m.box(2.72, 0, 2.2, 0.15, 1.7, 0.2, "gold")
    for side in (-1, 1):
        m.box(2.3, side * 1.4, 1.3, 0.25, 0.55, 0.8, "glow")
    return m


def stall():
    m = Mesh()
    m.box(0.4, 0, 0, 0.8, 2.6, 1.0, "wood")
    m.box(0.4, 0, 1.0, 1.0, 2.8, 0.1, "stone")
    for x in (-0.9, 0.9):
        for y in (-1.35, 1.35):
            m.box(x, y, 0, 0.14, 0.14, 2.6, "wood")
    for i in range(6):  # striped awning
        y0, y1 = -1.6 + i * 3.2 / 6, -1.6 + (i + 1) * 3.2 / 6
        m.sheet([(-1.2, y0, 3.0), (1.2, y0, 2.45), (1.2, y1, 2.45), (-1.2, y1, 3.0)], "roof" if i % 2 else "cloth")
    for i, colour in enumerate(("coral_orange", "gold", "weed_light", "coral_purple")):
        m.lathe([(0.0, 0.0), (0.18, 0.1), (0.14, 0.28), (0.0, 0.34)], 6, colour, (0.4, -0.9 + i * 0.6, 1.1))
    return m


def townsfolk(robe):
    m = Mesh()
    m.lathe([(0.42, 0.0), (0.34, 0.7), (0.26, 1.25), (0.14, 1.42)], 8, robe)
    m.lathe([(0.0, 1.4), (0.2, 1.52), (0.21, 1.68), (0.0, 1.82)], 8, "skin")
    m.lathe([(0.22, 1.68), (0.18, 1.82), (0.0, 1.9)], 8, "hair")
    for side in (-1, 1):
        m.tube((0, side * 0.42, 0.72), (0, side * 0.24, 1.28), 0.07, 0.09, robe)
    m.box(0.3, 0, 0.78, 0.04, 0.3, 0.45, "gold")
    return m


def lamp():
    m = Mesh()
    m.lathe([(0.3, 0.0), (0.12, 0.25), (0.09, 2.6), (0.18, 2.75)], 8, "stone_dark")
    m.lathe([(0.0, 2.75), (0.34, 3.05), (0.3, 3.3), (0.0, 3.55)], 8, "glow")
    return m


def gate():
    """Two pillars and an arch where a road leaves the bubble. It stands across the X axis."""
    m = Mesh()
    for side in (-1, 1):
        m.lathe([(0.8, 0.0), (0.6, 0.4), (0.5, 4.0), (0.7, 4.3)], 8, "stone", (0, side * 3.2, 0))
        m.lathe([(0.0, 4.3), (0.4, 4.65), (0.0, 5.0)], 6, "glow", (0, side * 3.2, 0))
    points = [(0, 3.2 * math.cos(math.pi * i / 10), 4.1 + 1.7 * math.sin(math.pi * i / 10)) for i in range(11)]
    for a, b in zip(points, points[1:]):
        m.tube(a, b, 0.22, 0.22, "gold")
    return m


def city_floor():
    m = Mesh()
    bands = [(0, 2.2, "gold"), (2.2, 3.0, "stone_dark"), (3.0, 7.5, "paving"), (7.5, 8.3, "stone_dark"),
             (8.3, 15.0, "stone"), (15.0, 15.6, "stone_dark"), (15.6, 25.5, "paving"), (25.5, CITY_RADIUS, "stone")]
    sides = 48
    for inner, outer, colour in bands:
        for i in range(sides):
            a, b = math.tau * i / sides, math.tau * (i + 1) / sides
            p = lambda r, t: (r * math.cos(t), r * math.sin(t), 0.02)
            shade = colour if colour != "paving" or i % 2 else "stone"
            if inner == 0:
                m.face([(0, 0, 0.02), p(outer, a), p(outer, b)], colour)
            else:
                m.face([p(inner, a), p(outer, a), p(outer, b), p(inner, b)], shade)
    for k in range(4):  # roads out to the gates
        c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        turn = lambda x, y: (x * c - y * s, x * s + y * c, 0.04)
        m.face([turn(2.5, -1.8), turn(34, -1.8), turn(34, 1.8), turn(2.5, 1.8)], "stone")
    return m


def rim():
    """The low glowing edge of the bubble. Heroes walk through it."""
    m = Mesh()
    m.lathe([(CITY_RADIUS + 0.55, 0.0), (CITY_RADIUS + 0.25, 0.22), (CITY_RADIUS - 0.05, 0.0)][::1], 96, "bubble")
    return m


def dome():
    """The bubble itself. Faces point outwards only, so from inside the city it is not drawn."""
    m = Mesh()
    profile = [(CITY_RADIUS * math.cos(t), 13.0 * math.sin(t)) for t in (i * math.pi / 2 / 8 for i in range(9))]
    profile[-1] = (0.0, 13.0)
    m.lathe(profile, 48, "glass")
    return m


def rock(seed):
    rng = random.Random(seed)
    m = Mesh()
    wobble = [[rng.uniform(0.72, 1.25) for _ in range(7)] for _ in range(5)]
    heights = [0.0, 0.5, 1.1, 1.6]
    m.lathe([(1.5, 0.0), (1.55, 0.5), (1.05, 1.1), (0.45, 1.6)], 7, "rock",
            jitter=lambda i, h: wobble[heights.index(h)][i])
    top = [(0.45 * wobble[3][i] * math.cos(math.tau * i / 7), 0.45 * wobble[3][i] * math.sin(math.tau * i / 7), 1.6)
           for i in range(7)]
    for i in range(7):
        m.face([top[i], top[(i + 1) % 7], (0, 0, 1.9)], "rock_light")
    return m


def coral(colour, seed):
    rng = random.Random(seed)
    m = Mesh()

    def branch(start, angle, lean, length, radius, depth):
        end = (start[0] + math.cos(angle) * lean * length, start[1] + math.sin(angle) * lean * length,
               start[2] + length * (1 - lean * 0.4))
        m.tube(start, end, radius, radius * 0.65, colour)
        if depth:
            for turn in (-1, 1):
                branch(end, angle + turn * rng.uniform(0.6, 1.5), rng.uniform(0.3, 0.8), length * 0.75,
                       radius * 0.65, depth - 1)

    for i in range(3):
        a = math.tau * i / 3 + rng.uniform(-0.4, 0.4)
        branch((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.0), a, rng.uniform(0.2, 0.5), rng.uniform(0.6, 0.9), 0.14, 2)
    return m


def seaweed(seed):
    rng = random.Random(seed)
    m = Mesh()
    for blade in range(7):
        x, y = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
        height, turn = rng.uniform(1.4, 3.2), rng.uniform(0, math.tau)
        dx, dy = math.cos(turn) * 0.16, math.sin(turn) * 0.16
        previous = None
        for step in range(6):
            t = step / 5
            bend = math.sin(t * 3.0 + blade) * 0.22
            w = 1 - t * 0.85
            here = ((x + bend - dx * w, y - dy * w, height * t), (x + bend + dx * w, y + dy * w, height * t))
            if previous:
                m.sheet([previous[0], previous[1], here[1], here[0]], "weed" if blade % 2 else "weed_light")
            previous = here
    return m


def bubbles():
    rng = random.Random(3)
    m = Mesh()
    for _ in range(14):
        x, y, z = rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0.0, 5.0)
        r = rng.uniform(0.04, 0.11)
        m.lathe([(0.0, -r), (r, 0.0), (0.0, r)], 5, "bubble", (x, y, z), extra=z / 5.0)
    return m


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    write_palette(os.path.join(OUT_DIR, "underwater_palette.png"))
    props = {
        "SM_HouseRed": house("roof"), "SM_HouseBlue": house("roof_blue"), "SM_Stall": stall(),
        "SM_TownsfolkBlue": townsfolk("robe"), "SM_TownsfolkRose": townsfolk("robe2"), "SM_Lamp": lamp(),
        "SM_Gate": gate(), "SM_CityFloor": city_floor(), "SM_BubbleRim": rim(), "SM_BubbleDome": dome(),
        "SM_Rock": rock(11), "SM_CoralPink": coral("coral_pink", 4), "SM_CoralOrange": coral("coral_orange", 9),
        "SM_CoralPurple": coral("coral_purple", 15), "SM_Seaweed": seaweed(2), "SM_Bubbles": bubbles(),
    }
    for name, mesh in props.items():
        mesh.export(name)
    print("[underwater] palette colours:", len(NAMES))


main()
