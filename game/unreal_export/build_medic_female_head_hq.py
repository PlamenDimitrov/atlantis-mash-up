"""The Medic's high detail head (sculpted surface, painted face, new hair) and her cross earmuffs.

  python game/unreal_export/paint_medic_face.py
  blender -b --factory-startup --python game/unreal_export/build_medic_female_head_hq.py -- medic

Writes medic_female_head_hq(.fbx, _lod2) and medic_female_earmuffs_g1_hq(.fbx, _lod2) to the Medic's gear folder
(imported as SKM_Medic_Head and SKM_Medic_Helm_G1 into /Game/Items/MedicHQ) and renders to tmp/.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
if sys.argv[-1] != "medic":
    sys.argv.append("medic")
from build_rifle_armor_g1_hq import ROOT, g
from paint_medic_face import OUT as TEXTURE, face_uv, swatch_uv

GEAR = ROOT / "game/characters/medic/gear"
V = Vector
TAU = math.tau


class Part:
    """Faces with their own UVs, in millimetres; front is -Y."""

    def __init__(self):
        self.verts, self.weights, self.faces, self.uvs = [], [], [], []
        self.fixed = set()          # already where it belongs: the neck

    def vertex(self, p, weights=None):
        self.verts.append(V(p))
        self.weights.append(weights or {"head": 1.0})
        return len(self.verts) - 1

    def face(self, idx, colour, projected=False):
        self.faces.append(list(idx))
        if projected:
            self.uvs.append([face_uv(self.verts[i].x, self.verts[i].z) for i in idx])
        else:
            self.uvs.append([swatch_uv(colour)] * len(idx))

    def grid(self, rows, colour, closed=True, projected=None, weights=None):
        """rows: lists of points of equal length; projected(centre) says whether a tile takes the face picture."""
        ids = [[self.vertex(p, weights(p) if weights else None) for p in row] for row in rows]
        n = len(ids[0])
        for r in range(len(ids) - 1):
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                quad = [ids[r][i], ids[r][j], ids[r + 1][j], ids[r + 1][i]]
                centre = sum((self.verts[k] for k in quad), V()) / 4
                c = colour(r, i) if callable(colour) else colour
                self.face(quad, c, bool(projected and projected(centre)))
        return ids

    def cap(self, ring, colour, flip=False):
        self.face(ring[::-1] if flip else ring, colour)

    def tube(self, path, radii, colour, sides, flat=1.0):
        """A round (or flattened) strand along a path, closed at both ends."""
        rows = []
        across = V((1, 0, 0))
        for i, p in enumerate(path):
            t = (V(path[min(i + 1, len(path) - 1)]) - V(path[max(i - 1, 0)])).normalized()
            if abs(across.dot(t)) > .95:
                across = t.orthogonal()
            across = (across - t * across.dot(t)).normalized()
            up = t.cross(across).normalized()
            r = radii[i]
            rows.append([V(p) + across * r * math.cos(TAU * k / sides) + up * r * flat * math.sin(TAU * k / sides)
                         for k in range(sides)])
        ids = self.grid(rows, colour)
        self.cap(ids[0], colour, True)
        self.cap(ids[-1], colour)

    def build(self, name, arm, material):
        mesh = bpy.data.meshes.new(name)
        # head, hair and earmuffs are drawn around a chin at 1550: a bit bigger and down on the collar for the hero
        sits = [p if i in self.fixed else V((0, 4, 1482)) + (p - V((0, 4, 1550))) * 1.14 for i, p in enumerate(self.verts)]
        mesh.from_pydata([tuple(p / 1000) for p in sits], [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap").data
        for polygon, uvs in zip(mesh.polygons, self.uvs):
            polygon.use_smooth = True
            for loop, uv in zip(polygon.loop_indices, uvs):
                layer[loop].uv = uv
        mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        groups = {}
        for i, weights in enumerate(self.weights):
            for bone, w in weights.items():
                assert bone in arm.data.bones, bone
                groups.setdefault(bone, obj.vertex_groups.new(name=bone) if bone not in groups else groups[bone])
                groups[bone].add([i], w, "REPLACE")
        g.base.attach(obj, arm)
        return obj


# height, half width, front depth, back depth (mm): a narrow chin, soft jaw and full crown
SHAPE = [(1550, 6, 72, -52), (1554, 18, 79, -20), (1561, 31, 83, 14), (1571, 44, 85, 44), (1586, 57, 87, 66),
         (1603, 67, 88, 80), (1622, 74, 88, 89), (1643, 76, 87, 94), (1663, 76, 89, 96), (1682, 73, 85, 93),
         (1697, 63, 73, 82), (1709, 45, 52, 62), (1716, 24, 28, 36), (1719, 3, 4, 5)]


def measure(z):
    if z <= SHAPE[0][0]:
        return SHAPE[0][1:]
    for i in range(len(SHAPE) - 1):
        a, b = SHAPE[i], SHAPE[i + 1]
        if a[0] <= z <= b[0]:
            p, q = SHAPE[max(i - 1, 0)], SHAPE[min(i + 2, len(SHAPE) - 1)]
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(.5 * (2 * a[k] + (b[k] - p[k]) * t + (2 * p[k] - 5 * a[k] + 4 * b[k] - q[k]) * t * t
                               + (3 * a[k] - p[k] - 3 * b[k] + q[k]) * t ** 3) for k in (1, 2, 3))
    return SHAPE[-1][1:]


def bump(x, z, cx, cz, sx, sz):
    return math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)


def skin_point(a, z, grow=0.0):
    """The head's surface at angle a (0 straight ahead, positive to her left) and height z."""
    w, front, back = measure(z)
    c, s = math.cos(a), math.sin(a)
    x = (w + grow) * math.copysign(abs(s) ** .92, s)
    y = -(front + grow) * abs(c) ** .72 if c >= 0 else (back + grow) * abs(c) ** .9
    if c > 0 and not grow:
        face = c ** 2
        y += face * 5.0 * sum(bump(x, z, side * 30, 1646, 15, 11) for side in (-1, 1))          # eye sockets
        ridge = max(0.0, min((1654 - z) / 36, 1.0)) if z > 1615 else max(0.0, 1 - (1615 - z) / 7)
        y -= face * 9.0 * ridge * math.exp(-(x / 6.5) ** 2)                                     # a small straight nose
        y -= face * 4.0 * bump(x, z, 0, 1618, 7, 6)
        y -= face * 2.8 * bump(x, z, 0, 1594, 15, 4.5) + face * 2.6 * bump(x, z, 0, 1585, 12, 4)   # lips
        y += face * 2.0 * bump(x, z, 0, 1590.5, 16, 1.8)
        y -= face * 2.2 * sum(bump(x, z, side * 40, 1615, 18, 14) for side in (-1, 1))          # cheeks
    return V((x, y, z))


def head(lod):
    m = Part()
    far = lod == 2
    angles = 10 if far else 56
    heights = ([1551, 1575, 1615, 1660, 1700, 1718] if far else
               [1550, 1553, 1557, 1562, 1568, 1574, 1579, 1583, 1587, 1590.5, 1594, 1598, 1603, 1608, 1613, 1618, 1624, 1630,
                1636, 1641, 1646, 1651, 1657, 1664, 1672, 1682, 1691, 1699, 1707, 1713, 1717, 1719])
    ring = lambda z: [skin_point(TAU * i / angles, z) for i in range(angles)]
    ids = m.grid([ring(z) for z in heights], "skin", projected=lambda c: c.y < -38)
    m.cap(ids[0], "skin", True)
    m.cap(ids[-1], "skin")

    # neck: one smooth column that widens into the collar. It wraps the armour's own skin stub (radius 51 to 41,
    # up to height 1523), so no second edge shows.
    sides = 8 if far else 24
    neck = [(1396, 74, 62, 2), (1418, 63, 58, 2), (1442, 55, 53, 2), (1470, 48, 49, 2), (1500, 45, 46, 2),
            (1524, 43, 44, 3), (1548, 36, 38, 4)]
    if far:
        neck = [neck[0], neck[2], neck[5], neck[6]]
    first = len(m.verts)
    m.grid([[V((w * math.sin(TAU * i / sides), cy - d * math.cos(TAU * i / sides), z)) for i in range(sides)]
            for z, w, d, cy in neck], "skin",
           weights=lambda p: {"spine_05": 1.0} if p.z < 1440 else ({"spine_05": .5, "neck_01": .5} if p.z < 1465 else
                              ({"neck_01": 1.0} if p.z < 1500 else ({"neck_01": .5, "head": .5} if p.z < 1520 else {"head": 1.0}))))
    m.fixed.update(range(first, len(m.verts)))
    if not far:
        for s in (-1, 1):
            m.tube([(s * 73, -2, 1612), (s * 80, 2, 1630), (s * 79, 6, 1648)], [7, 12, 8], "skin", 8, .55)

    # hair: a cap from a hairline that is high over the brow (parted a little to one side), low at the ears and nape
    def hairline(a):
        d = abs(math.atan2(math.sin(a), math.cos(a)))
        marks = [(0, 1692), (.5, 1688), (.9, 1668), (1.25, 1652), (1.55, 1655), (1.9, 1600), (2.4, 1578), (math.pi, 1570)]
        for (a0, z0), (a1, z1) in zip(marks, marks[1:]):
            if a0 <= d <= a1:
                z = z0 + (z1 - z0) * (d - a0) / (a1 - a0)
                break
        return z + 9 * math.exp(-((a - .35) / .22) ** 2)

    columns, levels = (10, 3) if far else (64, 12)
    rows = []
    for r in range(levels + 1):
        t = r / levels
        row = []
        for i in range(columns):
            a = TAU * i / columns
            z = hairline(a) + (1719 - hairline(a)) * t
            strand = 0 if far else 1.3 * math.sin(a * 19 + t * 3) * math.sin(math.pi * min(t * 1.4, 1))
            volume = 3 + 11 * math.sin(math.pi * min(t * .9 + .1, 1)) + strand
            p = skin_point(a, z, grow=volume if 0 < r else 1.5)
            p = p + V((0, 0, 9 * t ** 3))        # a round crown rather than a tip
            if r == levels:
                p = V((0, 8, 1727))
            row.append(p)
        rows.append(row)
    m.grid(rows, lambda r, i: "hair_light" if not far and i % 9 in (0, 1) else "hair")

    if far:
        m.tube([(0, 92, 1650), (0, 112, 1610), (0, 100, 1545)], [24, 22, 6], "hair", 4)
        return m
    for s in (-1, 1):
        # swept fringe from the parting, and a long lock in front of each ear
        m.tube([(14, -86, 1704), (s * 36 + 6, -93, 1693), (s * 62, -72, 1674), (s * 76, -44, 1650), (s * 79, -24, 1632)],
               [4, 10, 10, 7, 1], "hair", 8, .45)
        m.tube([(s * 72, -48, 1666), (s * 76, -50, 1628), (s * 70, -52, 1592), (s * 63, -50, 1560), (s * 66, -42, 1538)],
               [6, 8, 7, 5, 1], "hair_light" if s > 0 else "hair", 8, .55)
    # a braided tail: beads that shrink down the back of the neck, then a tuft
    spine = [(0, 90, 1656), (0, 108, 1634), (0, 108, 1608), (0, 100, 1586)]
    for i, (p, r) in enumerate(zip(spine, (27, 24, 20, 15))):
        sway = 5 if i % 2 else -5
        m.tube([(p[0] + sway, p[1], p[2] + r), (p[0] + sway * .4, p[1] + 3, p[2]), (p[0] - sway * .6, p[1], p[2] - r * .8)],
               [r * .45, r, r * .35], "hair" if i % 2 else "hair_light", 10, .8)
    m.tube([(0, 96, 1572), (0, 95, 1565)], [9, 9], "gold", 10)
    m.tube([(0, 95, 1565), (0, 94, 1551), (0, 91, 1540)], [8, 7, 1], "hair", 10)
    return m


def earmuffs(lod):
    """Winter earmuffs: a padded band over the hair and a round cup on each ear with the medic's cross."""
    m = Part()
    far = lod == 2
    sides = 6 if far else 24
    band = []
    for i in range(7 if far else 21):
        t = math.pi * i / (6 if far else 20)
        band.append((96 * math.cos(t), 6, 1634 + 101 * math.sin(t)))
    m.tube(band, [8] * len(band), "teal", 4 if far else 10, .7)
    for s in (-1, 1):
        def disc(x, radius):
            return [V((s * x, 2 + radius * math.cos(TAU * k / sides), 1630 + radius * 1.08 * math.sin(TAU * k / sides)))
                    for k in range(sides)]
        steps = ([(80, 30, "pad"), (100, 33, "teal"), (110, 24, "white")] if far else
                 [(76, 24, "pad"), (80, 32, "pad"), (87, 33, "pad"), (89, 31, "gold"), (92, 35, "gold"), (95, 34, "teal"),
                  (105, 30, "teal"), (109, 26, "gold"), (111, 24, "white")])
        rows = [disc(x, r) for x, r, _ in steps]
        ids = m.grid(rows, lambda r, i: steps[r + 1][2])
        m.cap(ids[0], "pad", True)
        m.cap(ids[-1], "white")
        # the cross, raised off the white face
        arm, half = 17, 6
        outline = [(-half, arm), (half, arm), (half, half), (arm, half), (arm, -half), (half, -half), (half, -arm),
                   (-half, -arm), (-half, -half), (-arm, -half), (-arm, half), (-half, half)]
        back = [m.vertex((s * 110, 2 + y, 1630 + z)) for y, z in outline]
        top = [m.vertex((s * 114.5, 2 + y, 1630 + z)) for y, z in outline]
        m.cap(top, "cross", s < 0)
        for k in range(12):
            m.face([back[k], back[(k + 1) % 12], top[(k + 1) % 12], top[k]], "cross")
    return m


def render(meshes, label, views, scale, height):
    scene = bpy.context.scene
    for obj in scene.collection.objects:
        if obj.type == "MESH":
            obj.hide_render = obj not in meshes
    center = V((0, 0, height))
    for view, offset in views:
        scene.camera.location = center + V(offset)
        scene.camera.rotation_euler = (-V(offset)).to_track_quat("-Z", "Y").to_euler()
        scene.camera.data.ortho_scale = scale
        scene.render.filepath = str(ROOT / "tmp" / f"{label}_{view}.png")
        bpy.ops.render.render(write_still=True)


def studio():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 600
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (.5, .55, .6, 1)
    background.inputs["Strength"].default_value = .75
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(52), 0, math.radians(-28)))
    bpy.context.object.data.energy = 1.8
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.type = "ORTHO"
    scene.camera.data.clip_end = 2000


def main():
    g.base.clear_scene()
    old = g.mt.old_joints()
    g.mt.resize([], old)
    arm = g.mt.import_manny()
    g.mt.fit_skeleton(arm, old)
    material = bpy.data.materials.new("M_medic_face")
    material.use_nodes = True
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(TEXTURE))
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .75
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    meshes = {}
    for name, builder, most in (("medic_female_head", head, (8000, 420)), ("medic_female_earmuffs_g1", earmuffs, (2500, 200))):
        for lod, suffix in ((0, "_hq"), (2, "_lod2_hq")):
            mesh = builder(lod).build(name + suffix, arm, material)
            count = g.base.triangles(mesh)
            print(f"MEDIC {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices", flush=True)
            assert count <= most[lod // 2], count
            meshes[mesh.name] = mesh
    g.mt.to_centimetres(arm, list(meshes.values()))
    for name, mesh in meshes.items():
        g.mt.export(str(GEAR / f"{name}.fbx"), arm, mesh)
    studio()
    both = [meshes["medic_female_head_hq"], meshes["medic_female_earmuffs_g1_hq"]]
    views = [("front", (0, -300, 0)), ("angle", (-170, -250, 30)), ("side", (300, 0, 0)), ("back", (0, 300, 20))]
    render(both[:1], "medic_head", views, 33, 162)
    render(both, "medic_muffs", views, 33, 162)


if __name__ == "__main__":
    main()
