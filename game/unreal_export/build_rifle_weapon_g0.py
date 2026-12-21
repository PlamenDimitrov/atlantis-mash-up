r"""Builds the Rifle hero's grade 0 starter weapon: a wooden forked slingshot with leather grip wrap,
two elastic bands and a loaded leather pouch holding a round stone.

Writes (hand-made LODs, same Manny skeleton and right-hand hold as rifle_male_weapon_g1.fbx):
  - game/characters/rifle/gear/rifle_male_weapon_g0.fbx       (LOD0, ~350 triangles)
  - game/characters/rifle/gear/rifle_male_weapon_g0_lod1.fbx  (LOD1, ~160 triangles)
  - game/characters/rifle/gear/rifle_male_weapon_g0_lod2.fbx  (LOD2, ~70 triangles)
and renders them to tmp/ (front, side, top and one idle hold view with the G1 gloves).

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 --python game\unreal_export\build_rifle_weapon_g0.py -- rifle
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from build_rifle_pants_g1_hq import Pants, GEAR_DIR, ROOT, g

NAME = "rifle_male_weapon_g0"
V = Vector
WOOD = "g0_leather"
LEATHER = "leather"
DARK = "g0_trim"
STONE = "steel"

# Old-frame grip of the rifle (millimetres): the point the right fist closes on.
ORIGIN = V((0.0, -60.0, 1030.0))
# Local frame of the slingshot inside the old weapon frame (orthonormal, mm):
#   az = fork / shooting direction (old -Y, the rifle's muzzle axis, so the fist wraps the handle
#        exactly like the rifle grip); ax = prong separation (world horizontal once refitted);
#   ay = az x ax (world down once refitted, so -ay is the side facing the camera).
AX = V((-0.445, 0.0, 0.896))
AY = V((-0.896, 0.0, -0.445))
AZ = V((0.0, -1.0, 0.0))


# Two-handed idle hold. The wooden fork is in the LEFT fist and the pouch with the stone in the RIGHT
# fist; the bands stretch between the hands. (muzzle direction, top) in Manny's rest frame, measured
# from the slingshot idle clip AN_Sling_Idle (arms posed by game/unreal_export/sling_arms.py) so that in idle the fork points to world (0.1, 0.35, 0.93), nearly upright,
# (character left, forward, up) with its top up. Left and right hand have their own rest frames.
HOLD_LEFT = ((-0.3442, -0.932, 0.1135), (-0.7978, 0.3541, 0.4879))
HOLD_RIGHT = ((0.2818, -0.9058, 0.3165), (0.9574, 0.2871, -0.0308))
# inside the right fist of the gloves (the same point as the rifle grip), from the wrist in Manny's rest frame (metres)
PINCH_RIGHT = (-0.0189, -0.0383, -0.0605)
POUCH_LOCAL = (0.0, -46.0, 40.0)


def hold_matrix(anchor, hold, pivot):
    """Rigid transform (metres) putting the old-frame point `pivot` at `anchor` with direction `hold`."""
    d_new, up_new = (V(v).normalized() for v in hold)
    up_new = (up_new - d_new * up_new.dot(d_new)).normalized()
    d_old, up_old = V((0.0, -1.0, 0.0)), V((0.0, 0.0, 1.0))
    basis = lambda d, up: Matrix((d, up, d.cross(up))).transposed()
    return (Matrix.Translation(anchor)
            @ (basis(d_new, up_new) @ basis(d_old, up_old).transposed()).to_4x4()
            @ Matrix.Translation(-pivot))


class Slingshot(Pants):
    """Slingshot geometry in millimetres on the slingshot's local frame, left fist (fork) and right fist (pouch)."""

    def __init__(self):
        super().__init__()
        self.bone = "hand_l"

    def P(self, x, y, z):
        return ORIGIN + AX * x + AY * y + AZ * z

    def ring(self, z, rx, ry, sides, cx=0.0, cy=0.0):
        return [self.vertex(self.P(cx + rx * math.cos(math.tau * i / sides),
                                  cy + ry * math.sin(math.tau * i / sides), z)) for i in range(sides)]

    def connect(self, a, b, color):
        for i in range(len(a)):
            self.face((a[i - 1], a[i], b[i], b[i - 1]), color)

    def cap(self, ring, color):
        self.face(tuple(ring), color)

    def tube(self, sections, sides, colors, caps=(True, True)):
        """sections: [(z, rx, ry, cx, cy)]; colors: one per segment (or a single name)."""
        if isinstance(colors, str):
            colors = [colors] * (len(sections) - 1)
        rings = [self.ring(z, rx, ry, sides, cx, cy) for z, rx, ry, cx, cy in sections]
        for a, b, c in zip(rings, rings[1:], colors):
            self.connect(a, b, c)
        if caps[0]:
            self.cap(rings[0][::-1], colors[0])
        if caps[1]:
            self.cap(rings[-1], colors[-1])

    def band(self, sign, stations, width, thick, color):
        """A flat elastic strap from a prong tip to the pouch (stations: [(x, y, z)])."""
        rows = []
        pts = [self.P(*s) for s in (stations[0], stations[-1])]
        for i, p in enumerate(pts):
            self.bone = "hand_l" if i == 0 else "hand_r"
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            w = t.cross(AY).normalized() * thick          # thickness normal in the fork plane
            side = AY * width
            rows.append([self.vertex(p - side - w), self.vertex(p + side - w),
                         self.vertex(p + side + w), self.vertex(p - side + w)])
        self.bone = "hand_l"
        for a, b in zip(rows, rows[1:]):
            self.connect(a, b, color)

    def pouch(self, center, radius, angles, half_width, color):
        """Leather cup wrapped around the stone from below (arc in the fork plane, extruded along AY)."""
        cols = []
        self.bone = "hand_r"
        for ang in angles:
            a = math.radians(ang)
            p = self.P(center[0] + radius * math.cos(a), center[1], center[2] + radius * math.sin(a))
            cols.append((self.vertex(p - AY * half_width), self.vertex(p + AY * half_width)))
        for (a0, a1), (b0, b1) in zip(cols, cols[1:]):
            self.face((a0, b0, b1, a1), color)
        self.bone = "hand_l"

    def stone(self, center, radius, sides, rings, color):
        """Round stone centred at local (x, y, z), built around the AY axis."""
        cx, cy, cz = center
        levels = []
        self.bone = "hand_r"
        for lat in rings:
            la = math.radians(lat)
            r = radius * math.cos(la)
            y = cy + radius * math.sin(la)
            levels.append([self.vertex(self.P(cx + r * math.cos(math.tau * i / sides), y,
                                              cz + r * math.sin(math.tau * i / sides))) for i in range(sides)])
        top = self.vertex(self.P(cx, cy + radius, cz))
        bottom = self.vertex(self.P(cx, cy - radius, cz))
        for a, b in zip(levels, levels[1:]):
            self.connect(a, b, color)
        for i in range(sides):
            j = (i + 1) % sides
            self.face((levels[0][i], levels[0][j], top), color)
            self.face((levels[-1][j], levels[-1][i], bottom), color)
        self.bone = "hand_l"

    # ------------------------------------------------------------------ LODs

    def build_lod0(self):
        # Wooden handle with a thicker leather-wrapped grip and a small ring at the butt.
        self.tube([(-50, 15, 15, 0, 0), (-30, 18, 18, 0, 0), (20, 18, 18, 0, 0), (72, 20, 20, 0, 0)], 8, WOOD)
        self.tube([(-44, 21, 21, 0, 0), (-4, 21, 21, 0, 0)], 8, LEATHER)
        self.tube([(-58, 21, 21, 0, 0), (-48, 25, 25, 0, 0)], 8, DARK)
        # Fork shoulder.
        self.tube([(70, 21, 19, 0, 0), (86, 34, 19, 0, 0)], 8, WOOD, caps=(False, True))
        # Two curved prongs with dark bindings near the tips.
        for s in (-1, 1):
            self.tube([(86, 13, 13, s * 22, 0), (130, 12, 12, s * 48, 0), (195, 11, 11, s * 63, 0),
                       (250, 10, 10, s * 69, 0), (288, 8, 8, s * 71, 0)], 6, WOOD, caps=(False, True))
            self.tube([(254, 12, 12, s * 69.4, 0), (268, 11.5, 11.5, s * 69.8, 0)], 6, DARK, caps=(False, False))
            # Elastic band pulled back from the tip to the pouch.
            self.band(s, [(s * 70.5, 0, 274), (s * 50, -20, 150), (s * 30, -46, 32)], 6, 2, DARK)
        # Pouch cupping the stone, loaded and drawn back.
        self.pouch((0, -46, 40), 40, (195, 232.5, 270, 307.5, 345), 13, LEATHER)
        self.stone((0, -46, 40), 36, 6, (-50, 0, 50), STONE)

    def build_lod1(self):
        self.tube([(-48, 16, 16, 0, 0), (68, 19, 19, 0, 0)], 6, WOOD)
        self.tube([(-40, 21, 21, 0, 0), (-2, 21, 21, 0, 0)], 6, LEATHER)
        self.tube([(-56, 21, 21, 0, 0), (-46, 24, 24, 0, 0)], 6, DARK, caps=(False, False))
        self.tube([(70, 21, 19, 0, 0), (86, 34, 19, 0, 0)], 6, WOOD, caps=(False, True))
        for s in (-1, 1):
            self.tube([(86, 13, 13, s * 22, 0), (180, 11, 11, s * 58, 0), (282, 9, 9, s * 70, 0)],
                      4, WOOD, caps=(False, True))
            self.tube([(254, 12, 12, s * 69, 0), (270, 11, 11, s * 70, 0)], 4, DARK, caps=(False, False))
            self.band(s, [(s * 70.5, 0, 274), (s * 30, -46, 32)], 6, 2.4, DARK)
        self.pouch((0, -46, 40), 40, (195, 232.5, 270, 307.5, 345), 13, LEATHER)
        self.stone((0, -46, 40), 36, 4, (-45, 45), STONE)

    def build_lod2(self):
        self.tube([(-48, 17, 17, 0, 0), (66, 20, 20, 0, 0)], 4, WOOD)
        self.tube([(-38, 22, 22, 0, 0), (-4, 22, 22, 0, 0)], 4, LEATHER, caps=(False, False))
        self.tube([(70, 22, 19, 0, 0), (86, 34, 19, 0, 0)], 4, WOOD, caps=(False, True))
        for s in (-1, 1):
            self.tube([(84, 14, 14, s * 18, 0), (280, 10, 10, s * 70, 0)], 4, WOOD, caps=(False, True))
            self.band(s, [(s * 70.5, 0, 274), (s * 30, -46, 32)], 7, 3, DARK)
        self.pouch((0, -46, 40), 40, (210, 270, 330), 14, LEATHER)
        self.stone((0, -46, 40), 36, 4, (0,), STONE)


def make_material():
    mat = bpy.data.materials.new("M_rifle_male_gear")
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(GEAR_DIR / "rifle_male_gear_palette.png"))
    tex.image.alpha_mode = "CHANNEL_PACKED"
    tex.interpolation = "Closest"
    mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def render(meshes, mat, grip_cm):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 900
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Slingshot studio")
    scene.world.color = (.22, .22, .22)
    out = ROOT / "tmp"
    out.mkdir(exist_ok=True)

    # A proper hand for the hold render: the existing fitted G1 gloves (same Manny rest pose, cm).
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(GEAR_DIR / "rifle_male_gloves_g1.fbx"))
    new_objects = set(bpy.data.objects) - before
    gloves = [o for o in new_objects if o.type == "MESH"]
    for o in new_objects:
        if o.type == "ARMATURE":
            o.scale = (1.0, 1.0, 1.0)      # the importer converts cm to m on the armature object
    for o in gloves:
        o.hide_render = True
        o.data.materials.clear()
        o.data.materials.append(mat)       # the imported material treats the palette alpha as transparency

    coords = [v.co.copy() for v in meshes[0].data.vertices]
    low = V((min(c.x for c in coords), min(c.y for c in coords), min(c.z for c in coords)))
    high = V((max(c.x for c in coords), max(c.y for c in coords), max(c.z for c in coords)))
    center = (low + high) / 2
    size = max(high - low)

    for pos, power in [((-90, -110, 120), 260000), ((110, -40, 90), 170000), ((20, 110, 130), 220000)]:
        bpy.ops.object.light_add(type="AREA", location=center + V(pos))
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.size = 80
        lamp.rotation_euler = (center - lamp.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.clip_end = 5000

    views = [("front", V((-0.25, -1.0, 0.25)), 1.25), ("side", V((-1.0, 0.15, 0.25)), 1.25),
             ("top", V((0.0, 0.001, 1.0)), 1.25)]
    for view, direction, zoom in views:
        camera.data.ortho_scale = size * zoom
        camera.location = center + direction.normalized() * 600
        camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{NAME}_{view}.png")
        bpy.ops.render.render(write_still=True)

    # Idle hold view: the weapon as fitted to the right hand, with the gloves for context.
    for o in gloves:
        o.hide_render = False
    hold_center = V(grip_cm) + V((-7.0, -10.0, -2.0))
    camera.data.ortho_scale = 105
    for suffix, direction in (("hold", V((-0.55, 0.45, 0.70))), ("hold_front", V((0.80, -0.60, 0.35)))):
        direction = direction.normalized()
        camera.location = hold_center + direction * 600
        camera.rotation_euler = (hold_center - camera.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{NAME}_{suffix}.png")
        bpy.ops.render.render(write_still=True)


def main():
    g.base.clear_scene()
    old = g.mt.old_joints()
    arm = g.mt.import_manny()
    new = g.mt.fit_skeleton(arm, old)
    pivot_w = V(ORIGIN) / 1000.0
    pivot_p = V(ORIGIN + AX * POUCH_LOCAL[0] + AY * POUCH_LOCAL[1] + AZ * POUCH_LOCAL[2]) / 1000.0
    grip_l = new["hand_l"] + V((-g.mt.GRIP_OFFSET.x, g.mt.GRIP_OFFSET.y, g.mt.GRIP_OFFSET.z))
    grip_r = new["hand_r"] + V(PINCH_RIGHT)
    mats = {"hand_l": hold_matrix(grip_l, HOLD_LEFT, pivot_w), "hand_r": hold_matrix(grip_r, HOLD_RIGHT, pivot_p)}
    weapon = mats["hand_l"]
    mat = make_material()
    budgets = {0: (300, 600), 1: (110, 210), 2: (50, 95)}
    meshes = []
    for lod in (0, 1, 2):
        shot = Slingshot()
        getattr(shot, f"build_lod{lod}")()
        assert set(shot.weights[i] and tuple(shot.weights[i]) for i in range(len(shot.vertices))) <= {("hand_l",), ("hand_r",)}
        name = NAME + (f"_lod{lod}" if lod else "")
        mesh = shot.finish(name, arm, mat)
        for index, vert in enumerate(mesh.data.vertices):
            vert.co = mats[next(iter(shot.weights[index]))] @ vert.co
        mesh.data.update()
        count = g.base.triangles(mesh)
        low, high = budgets[lod]
        print(f"SLINGSHOT {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices")
        assert low <= count <= high, (lod, count)
        assert len(mesh.data.materials) == 1
        meshes.append(mesh)
    # Bounds in working metres before the centimetre export.
    coords = [v.co for v in meshes[0].data.vertices]
    print("LOD0 bounds (m):",
          [round(min(c[i] for c in coords), 3) for i in range(3)],
          [round(max(c[i] for c in coords), 3) for i in range(3)])
    g.mt.to_centimetres(arm, meshes)
    for mesh in meshes:
        g.mt.export(str(GEAR_DIR / (mesh.name + ".fbx")), arm, mesh)
    render(meshes, mat, weapon @ V((0.0, -0.06, 1.03)) * 100.0)


if __name__ == "__main__":
    main()
