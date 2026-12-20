r"""Builds the male warrior hero.

Reference: long-haired bearded warrior in an antique bronze muscle cuirass, layered shoulder plates (a beast
head on his left shoulder), fur at the shoulders and waist, studded leather strap skirt over a teal kilt,
engraved bracers and greaves, sandals, teal cape, and a broad sword with a glowing centre line.
Stances: idle (sword planted point-down in the right hand), run (sword trailing in the right hand),
aim (wide stance, sword raised in both hands), aim_run.

How it is made: lofted body shapes with smooth shading instead of boxes, blended weights on the kilt and
cape, two cape bones so the cape moves, and swinging arms in the run.

Writes game/characters/warrior/warrior_male.blend, warrior_male_LOD{0,1,2}.fbx,
warrior_male_{idle,run,aim,aim_run}_mesh.fbx and warrior_male_palette.png.

Front is -Y. His right side is -X (bones ending "_L", as on the Rifle hero).

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_warrior_male.py
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_rifle_male as base

S = 1.11                       # overall scale: about 2.0 m tall, slightly bigger than the 1.9 m Rifle hero
NAME = "warrior_male"
OUT_DIR = os.path.join(base.REPO, "game", "characters", "warrior")
base.OUT_DIR = OUT_DIR
base.PALETTE_PATH = os.path.join(OUT_DIR, NAME + "_palette.png")
base.PALETTE = [
    ("bronze", (146, 126, 74), 0), ("bronze_dark", (92, 78, 46), 0), ("gold", (204, 166, 84), 0),
    ("steel", (176, 194, 196), 0), ("leather", (104, 60, 36), 0), ("skin", (214, 158, 120), 0),
    ("hair", (104, 66, 38), 0), ("fur", (176, 152, 118), 0), ("teal", (34, 112, 116), 0),
    ("teal_dark", (22, 76, 84), 0), ("glow", (120, 235, 245), 255), ("dark", (36, 28, 24), 0), ("eye_white", (234, 230, 220), 0), ("iris", (70, 110, 130), 0),
]
(BRONZE, BRONZE_DARK, GOLD, STEEL, LEATHER, SKIN, HAIR, FUR, TEAL, TEAL_DARK, GLOW, DARK, EYE_WHITE, IRIS) = range(len(base.PALETTE))
LOD2_MAX_TRIS = 690
SIDES = (("L", -1), ("R", 1))


# ---------------------------------------------------------------- geometry helpers

def raw(name, verts, faces, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = smooth
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def loft(name, rings, seg=14, smooth=True, power=1.0):
    """Closed skin through rings of (centre, u, v). power < 1 makes the cross-section squarer."""
    verts, faces = [], []

    def shape(x):
        return math.copysign(abs(x) ** power, x)

    for c, u, v in rings:
        for i in range(seg):
            a = math.tau * i / seg
            verts.append(Vector(c) + Vector(u) * shape(math.cos(a)) + Vector(v) * shape(math.sin(a)))
    for r in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((r * seg + i, r * seg + j, (r + 1) * seg + j, (r + 1) * seg + i))
    faces.append(tuple(range(seg)))
    faces.append(tuple((len(rings) - 1) * seg + i for i in range(seg)))
    return raw(name, verts, faces, smooth)


def loft_z(name, rows, seg=16, power=1.0):
    """Upright body shape from rows of (z, half width, half depth, centre y)."""
    return loft(name, [((0, y, z), (rx, 0, 0), (0, ry, 0)) for z, rx, ry, y in rows], seg, power=power)


def frame(axis):
    axis = Vector(axis).normalized()
    u = axis.cross(Vector((0, 1, 0)))
    if u.length < 0.2:
        u = axis.cross(Vector((1, 0, 0)))
    u.normalize()
    return axis, u, axis.cross(u).normalized()


def limb(name, a, b, radii, seg=10, smooth=True):
    """Tube from a to b with a radius at each (t, r)."""
    a, b = Vector(a), Vector(b)
    _, u, v = frame(b - a)
    return loft(name, [(a.lerp(b, t), u * r, v * r) for t, r in radii], seg, smooth)


def hoop(name, centre, u, v, minor, seg=16, sides=5):
    """Trim band: a thin tube around the ellipse spanned by u and v."""
    centre, u, v = Vector(centre), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    verts, faces = [], []
    for i in range(seg):
        a = math.tau * i / seg
        p = u * math.cos(a) + v * math.sin(a)
        out = p.normalized()
        for k in range(sides):
            b = math.tau * k / sides
            verts.append(centre + p + out * (minor * math.cos(b)) + n * (minor * math.sin(b)))
    for i in range(seg):
        for k in range(sides):
            i2, k2 = (i + 1) % seg, (k + 1) % sides
            faces.append((i * sides + k, i2 * sides + k, i2 * sides + k2, i * sides + k2))
    return raw(name, verts, faces)


def ball(name, loc, half, rot=(0, 0, 0)):
    obj = base.add_part("sphere", name, loc, half, rot=rot)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def box(name, loc, half, rot=(0, 0, 0), bevel=0.008):
    obj = base.add_part("cube", name, loc, half, rot=rot)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = min(bevel, min(half) * 0.6)
    mod.segments = 1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def spike(name, a, b, r, seg=5):
    return limb(name, a, b, ((0, r), (0.45, r * 0.75), (1, r * 0.08)), seg, smooth=False)


# ---------------------------------------------------------------- weights

def kilt_weights(v):
    """Skirt: held by the waist at the top, following each thigh lower down, blended in the middle."""
    down = max(0.0, min(1.0, (0.92 - v.z) / 0.20)) * 0.85
    right = max(0.0, min(1.0, 0.5 - v.x / 0.16))
    return {"spine": 1.0 - down, "thigh_L": down * right, "thigh_R": down * (1.0 - right)}


def cape_weights(v):
    top = max(0.0, min(1.0, (1.46 - v.z) / 0.16))
    low = max(0.0, min(1.0, (1.02 - v.z) / 0.30))
    return {"spine": 1.0 - top, "cape_1": top * (1.0 - low), "cape_2": top * low}


def bind(parts):
    bpy.context.view_layer.update()
    for obj, _, bone in parts:
        for v in obj.data.vertices:
            weights = bone(obj.matrix_world @ v.co) if callable(bone) else {bone: 1.0}
            for name, w in weights.items():
                if w > 0.001:
                    group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                    group.add([v.index], w, "REPLACE")


# ---------------------------------------------------------------- the model

def build_parts():
    parts = []

    def add(obj, colour, bone):
        parts.append((obj, colour, bone))

    # ---- Head: strong jaw, full beard, swept-back long hair with braids ----
    h = "head"
    add(ball("Skull", (0, -0.005, 1.685), (0.084, 0.100, 0.112)), SKIN, h)
    add(ball("Jaw", (0, -0.030, 1.620), (0.068, 0.072, 0.066)), SKIN, h)
    add(ball("Brow", (0, -0.090, 1.712), (0.060, 0.020, 0.014)), SKIN, h)
    add(limb("Nose", (0, -0.098, 1.712), (0, -0.122, 1.662), ((0, 0.008), (0.8, 0.015), (1, 0.010)), 6), SKIN, h)
    add(ball("Beard", (0, -0.052, 1.598), (0.071, 0.066, 0.058)), HAIR, h)
    add(spike("BeardTip", (0, -0.075, 1.585), (0, -0.095, 1.490), 0.045, 7), HAIR, h)
    add(ball("Moustache", (0, -0.108, 1.640), (0.042, 0.016, 0.011)), HAIR, h)
    for side, x in SIDES:
        add(ball(f"EyeWhite_{side}", (x * 0.034, -0.096, 1.690), (0.016, 0.008, 0.009)), EYE_WHITE, h)
        add(ball(f"Iris_{side}", (x * 0.033, -0.103, 1.689), (0.007, 0.004, 0.008)), IRIS, h)
        add(box(f"Eyebrow_{side}", (x * 0.036, -0.108, 1.716), (0.024, 0.006, 0.006),
                rot=(0, math.radians(x * -12), 0)), HAIR, h)
        add(ball(f"Ear_{side}", (x * 0.086, 0.005, 1.680), (0.012, 0.022, 0.028)), SKIN, h)
        add(ball(f"Sideburn_{side}", (x * 0.072, -0.030, 1.635), (0.018, 0.034, 0.050)), HAIR, h)
        for k, (dx, y0, y1, z1) in enumerate(((0.092, -0.010, -0.035, 1.465), (0.100, 0.030, 0.030, 1.430))):
            add(limb(f"Braid{k}_{side}", (x * 0.078, y0, 1.735), (x * (dx + 0.022), y1, z1),
                     ((0, 0.014), (0.3, 0.019), (0.5, 0.014), (0.7, 0.018), (1, 0.006)), 6), HAIR, h)
    add(ball("HairCap", (0, 0.026, 1.724), (0.096, 0.104, 0.094)), HAIR, h)
    add(loft("HairMane", [((0, 0.075, 1.76), (0.070, 0, 0), (0, 0.040, 0)), ((0, 0.092, 1.67), (0.098, 0, 0), (0, 0.048, 0)),
                          ((0, 0.105, 1.56), (0.104, 0, 0), (0, 0.046, 0)), ((0, 0.125, 1.45), (0.088, 0, 0), (0, 0.036, 0)),
                          ((0, 0.135, 1.36), (0.040, 0, 0), (0, 0.016, 0))], 12), HAIR, h)
    for k, x in enumerate((-0.055, 0.0, 0.055)):     # swept locks over the crown
        add(limb(f"Lock{k}", (x, -0.070, 1.775), (x * 1.3, 0.115, 1.740),
                 ((0, 0.010), (0.35, 0.028), (0.7, 0.028), (1, 0.012)), 6), HAIR, h)

    # ---- Muscle cuirass ----
    s = "spine"
    add(limb("Neck", (0, 0.005, 1.46), (0, -0.005, 1.60), ((0, 0.070), (0.5, 0.058), (1, 0.056))), SKIN, s)
    add(loft_z("Cuirass", ((0.96, 0.150, 0.112, 0), (1.06, 0.152, 0.114, 0), (1.18, 0.178, 0.126, 0),
                           (1.30, 0.212, 0.138, 0), (1.40, 0.214, 0.130, 0), (1.47, 0.160, 0.104, 0.004),
                           (1.50, 0.100, 0.080, 0.005)), 18), BRONZE, s)
    for side, x in SIDES:
        add(ball(f"Pec_{side}", (x * 0.083, -0.094, 1.335), (0.088, 0.054, 0.068)), BRONZE, s)
        add(hoop(f"PecTrim_{side}", (x * 0.083, -0.112, 1.322), (0.072, x * 0.026, 0), (0, -0.018, 0.054), 0.006, 14, 4), GOLD, s)
        for k, z in enumerate((1.225, 1.150, 1.080)):
            add(ball(f"Ab{k}_{side}", (x * 0.041, -0.104 + k * 0.004, z), (0.038, 0.026, 0.033)), BRONZE, s)
        add(limb(f"SideTrim_{side}", (x * 0.120, -0.094, 1.26), (x * 0.085, -0.100, 1.02), ((0, 0.009), (1, 0.009)), 5), GOLD, s)
        add(limb(f"Strap_{side}", (x * 0.120, -0.095, 1.425), (x * 0.130, 0.075, 1.445), ((0, 0.020), (0.5, 0.024), (1, 0.020)), 6), LEATHER, s)
    add(hoop("Collar", (0, 0.002, 1.492), (0.104, 0, 0), (0, 0.086, 0), 0.013), GOLD, s)
    add(limb("Sternum", (0, -0.140, 1.395), (0, -0.126, 1.265), ((0, 0.007), (0.5, 0.012), (1, 0.006)), 5), GOLD, s)
    add(ball("ChestBoss", (0, -0.138, 1.415), (0.028, 0.014, 0.028)), GOLD, s)

    # ---- Wide belt with a round medallion ----
    add(loft_z("Belt", ((0.915, 0.168, 0.130, 0), (0.935, 0.174, 0.134, 0), (0.995, 0.166, 0.128, 0), (1.010, 0.158, 0.122, 0)), 18), LEATHER, s)
    add(hoop("BeltTop", (0, 0, 1.008), (0.164, 0, 0), (0, 0.126, 0), 0.009), GOLD, s)
    add(hoop("BeltLow", (0, 0, 0.922), (0.174, 0, 0), (0, 0.135, 0), 0.009), GOLD, s)
    add(ball("Medallion", (0, -0.136, 0.966), (0.056, 0.018, 0.056)), BRONZE, s)
    add(hoop("MedallionRim", (0, -0.140, 0.966), (0.054, 0, 0), (0, 0, 0.054), 0.008, 14, 4), GOLD, s)
    add(ball("MedallionBoss", (0, -0.154, 0.966), (0.020, 0.010, 0.020)), GOLD, s)
    for a in range(-3, 4):
        if a:
            ang = -math.pi / 2 + a * 0.42
            add(ball(f"BeltStud{a}", (0.174 * math.cos(ang), 0.135 * math.sin(ang), 0.966), (0.014, 0.014, 0.016)), GOLD, s)

    # ---- Teal kilt, fur at the waist, studded leather straps ----
    seg, rows = 24, ((0.94, 0.160, 0.124), (0.83, 0.198, 0.162), (0.72, 0.226, 0.190), (0.60, 0.250, 0.214))
    verts = []
    for r, (z, rx, ry) in enumerate(rows):
        for i in range(seg):
            a = math.tau * i / seg
            fold = 1.0 + (0.045 * r / 3.0) * (1 if i % 2 else -1)
            verts.append((rx * fold * math.cos(a), ry * fold * math.sin(a), z + (0.02 * math.sin(3 * a) if r == 3 else 0)))
    faces = [(r * seg + i, r * seg + (i + 1) % seg, (r + 1) * seg + (i + 1) % seg, (r + 1) * seg + i)
             for r in range(len(rows) - 1) for i in range(seg)]
    add(base.mesh_part("Kilt", verts, faces, 0.012), TEAL, kilt_weights)
    hem = verts[-seg:]
    for i in range(seg):
        add(limb(f"KiltHem{i}", hem[i], hem[(i + 1) % seg], ((0, 0.009), (1, 0.009)), 4), GOLD, kilt_weights)
    for i in range(11):
        a = -math.pi / 2 + (i - 5) * 0.36
        out, tan = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        top = Vector((0.180 * math.cos(a), 0.144 * math.sin(a), 0.935))
        bottom = Vector((0.262 * math.cos(a), 0.228 * math.sin(a), 0.650 if i % 2 else 0.625))
        add(loft(f"Strip{i}", [(top.lerp(bottom, t), tan * w, out * 0.009) for t, w in
                               ((0, 0.026), (0.35, 0.030), (0.9, 0.032), (1.0, 0.018))], 4, smooth=False, power=0.5), LEATHER, kilt_weights)
        for t in (0.35, 0.60, 0.86):
            p = top.lerp(bottom, t) + out * 0.010
            add(base.add_part("cube", f"Stud{i}_{t}", p, (0.009, 0.009, 0.011), rot=(0, 0, a)), GOLD, kilt_weights)
    for i in range(22):                              # fur hanging below the belt, open at the front
        a = -math.pi / 2 + 0.55 + i * (math.tau - 1.10) / 21
        c, sn = math.cos(a), math.sin(a)
        drop = 0.115 if i % 2 else 0.085
        add(spike(f"WaistFur{i}", (0.168 * c, 0.132 * sn, 0.930), (0.222 * c, 0.188 * sn, 0.930 - drop), 0.034), FUR, kilt_weights)

    # ---- Layered shoulder plates, fur, and the beast head on his left shoulder ----
    for side, x in SIDES:
        arm = f"upper_arm_{side}"
        axis, u, v = frame((x * 0.80, 0.0, 0.60))
        crown = Vector((x * 0.300, 0.0, 1.520))
        add(loft(f"Pauldron_{side}", [(crown - axis * d, u * r, v * r) for d, r in
                                      ((0, 0.025), (0.018, 0.070), (0.050, 0.104), (0.095, 0.122))], 16), BRONZE, s)
        add(hoop(f"PauldronRim_{side}", crown - axis * 0.095, u * 0.123, v * 0.123, 0.011), GOLD, s)
        add(hoop(f"PauldronInlay_{side}", crown - axis * 0.040, u * 0.097, v * 0.097, 0.006, 16, 4), GOLD, s)
        for k in range(3):                           # lames sliding down the arm
            axis2, u2, v2 = frame((x * (0.62 - k * 0.16), 0.0, 0.78 + k * 0.06))
            c = Vector((x * (0.292 + k * 0.006), 0.0, 1.425 - k * 0.048))
            r = 0.104 - k * 0.010
            add(loft(f"Lame{k}_{side}", [(c + axis2 * 0.030, u2 * (r - 0.016), v2 * (r - 0.012)),
                                         (c, u2 * r, v2 * r), (c - axis2 * 0.030, u2 * (r + 0.003), v2 * (r + 0.003))], 14),
                BRONZE_DARK if k % 2 else BRONZE, arm)
            add(hoop(f"LameRim{k}_{side}", c - axis2 * 0.030, u2 * (r + 0.004), v2 * (r + 0.004), 0.007, 14, 4), GOLD, arm)
        for i in range(9):                           # fur mantle from shoulder to shoulder behind the neck
            t = i / 8
            p = Vector((x * (0.06 + 0.24 * t), 0.085 + 0.030 * math.sin(t * math.pi), 1.500 - 0.020 * t))
            add(spike(f"Mantle{i}_{side}", p, p + Vector((x * 0.030, 0.065, -0.085 - 0.02 * (i % 2))), 0.042), FUR, s)
    b = Vector((0.335, -0.095, 1.500))               # beast: muzzle, brow, eyes, fangs, ears, mane
    add(ball("BeastSkull", b + Vector((0, 0.040, 0.020)), (0.058, 0.066, 0.052)), BRONZE, s)
    add(limb("BeastMuzzle", b + Vector((0, 0.010, 0.010)), b + Vector((0.010, -0.085, -0.020)), ((0, 0.046), (0.7, 0.036), (1, 0.026)), 8), BRONZE, s)
    add(limb("BeastJaw", b + Vector((0, 0.010, -0.040)), b + Vector((0.008, -0.062, -0.060)), ((0, 0.030), (1, 0.016)), 6), BRONZE_DARK, s)
    for x in (-1, 1):
        add(ball(f"BeastEye{x}", b + Vector((x * 0.032, -0.020, 0.038)), (0.011, 0.011, 0.009)), GLOW, s)
        add(spike(f"BeastFang{x}", b + Vector((x * 0.016, -0.070, -0.028)), b + Vector((x * 0.016, -0.076, -0.072)), 0.009, 4), GOLD, s)
        add(spike(f"BeastEar{x}", b + Vector((x * 0.040, 0.050, 0.050)), b + Vector((x * 0.066, 0.085, 0.112)), 0.022, 4), GOLD, s)
    for i in range(5):
        x = (i - 2) * 0.028
        add(spike(f"BeastMane{i}", b + Vector((x, 0.060, 0.050)), b + Vector((x * 1.5, 0.150, 0.066)), 0.020, 4), GOLD, s)

    # ---- Arms: muscles, long engraved bracers, fists ----
    for side, x in SIDES:
        up, fore = f"upper_arm_{side}", f"forearm_{side}"
        sh, el, wr = Vector((x * 0.245, 0, 1.43)), Vector((x * 0.285, 0.010, 1.150)), Vector((x * 0.300, -0.015, 0.890))
        add(limb(f"UpperArm_{side}", sh, el, ((0, 0.058), (0.35, 0.070), (0.65, 0.068), (1, 0.050)), 12), SKIN, up)
        add(limb(f"Forearm_{side}", el, wr, ((-0.08, 0.044), (0.10, 0.055), (0.35, 0.058), (1, 0.036)), 12), SKIN, fore)
        add(limb(f"Bracer_{side}", el, wr, ((0.22, 0.061), (0.30, 0.067), (0.60, 0.060), (0.96, 0.048)), 12), BRONZE, fore)
        axis, u, v = frame(wr - el)
        for t, r in ((0.24, 0.067), (0.60, 0.061), (0.94, 0.050)):
            add(hoop(f"BracerRim{t}_{side}", el.lerp(wr, t), u * r, v * r, 0.007, 12, 4), GOLD, fore)
        add(ball(f"Fist_{side}", wr + (wr - el).normalized() * 0.040, (0.040, 0.046, 0.048)), SKIN, fore)
        add(ball(f"Thumb_{side}", wr + Vector((x * -0.030, -0.030, -0.030)), (0.016, 0.018, 0.030)), SKIN, fore)

    # ---- Legs: thighs, greaves with knee guards, sandals ----
    for side, x in SIDES:
        th, ca = f"thigh_{side}", f"calf_{side}"
        hip, knee, ankle = Vector((x * 0.105, 0, 0.92)), Vector((x * 0.115, 0, 0.50)), Vector((x * 0.115, 0.008, 0.09))
        add(limb(f"Thigh_{side}", hip, knee, ((0, 0.092), (0.35, 0.094), (0.75, 0.074), (1, 0.060)), 12), SKIN, th)
        add(limb(f"Calf_{side}", knee, ankle, ((-0.06, 0.056), (0.30, 0.062), (1, 0.038)), 10), SKIN, ca)
        add(limb(f"Greave_{side}", knee, ankle, ((0.02, 0.064), (0.12, 0.072), (0.35, 0.076), (0.70, 0.058), (0.90, 0.056)), 14), BRONZE, ca)
        axis, u, v = frame(ankle - knee)
        for t, r in ((0.05, 0.069), (0.88, 0.058)):
            add(hoop(f"GreaveRim{t}_{side}", knee.lerp(ankle, t), u * r, v * r, 0.009, 14, 4), GOLD, ca)
        add(limb(f"GreaveRidge_{side}", knee + Vector((0, -0.074, -0.07)), ankle + Vector((0, -0.056, 0.07)), ((0, 0.010), (0.4, 0.013), (1, 0.007)), 5), GOLD, ca)
        add(ball(f"KneeGuard_{side}", knee + Vector((0, -0.044, 0.012)), (0.052, 0.036, 0.062)), BRONZE, ca)
        add(ball(f"KneeBoss_{side}", knee + Vector((0, -0.078, 0.012)), (0.020, 0.012, 0.026)), GOLD, ca)
        add(limb(f"Foot_{side}", ankle + Vector((0, 0.030, -0.040)), ankle + Vector((x * 0.010, -0.150, -0.060)),
                 ((0, 0.032), (0.4, 0.040), (0.85, 0.034), (1, 0.020)), 8), SKIN, ca)
        add(box(f"Sole_{side}", (x * 0.120, -0.045, 0.012), (0.048, 0.125, 0.012)), LEATHER, ca)
        for k, y in enumerate((-0.095, -0.035)):
            add(hoop(f"SandalStrap{k}_{side}", (x * 0.120, y, 0.034), (0.044, 0, 0), (0, 0.006, 0.040), 0.009, 10, 4), LEATHER, ca)

    # ---- Cape: pleated, two bones, gold hem ----
    cols, nr = 13, 8
    verts = []
    for r in range(nr):
        t = r / (nr - 1)
        for i in range(cols):
            c = 2 * i / (cols - 1) - 1
            width = 0.235 + 0.185 * t
            fold = 0.026 * t * math.cos(c * math.pi * 3)
            verts.append((c * width, 0.118 + 0.175 * t - 0.055 * c * c + fold, 1.470 - 1.190 * t + 0.02 * c * c * t))
    faces = [(r * cols + i, r * cols + i + 1, (r + 1) * cols + i + 1, (r + 1) * cols + i) for r in range(nr - 1) for i in range(cols - 1)]
    cape = base.mesh_part("Cape", verts, faces, 0.012)
    for p in cape.data.polygons:
        p.use_smooth = True
    add(cape, TEAL_DARK, cape_weights)
    border = [(nr - 1) * cols + i for i in range(cols)]
    edges = list(zip(border, border[1:])) + [(r * cols + c, (r + 1) * cols + c) for r in range(nr - 1) for c in (0, cols - 1)]
    for k, (i, j) in enumerate(edges):
        add(limb(f"CapeHem{k}", verts[i], verts[j], ((0, 0.010), (1, 0.010)), 4), GOLD, cape_weights)

    # ---- Broad sword along -Y; the weapon bone starts in the middle of the right-hand grip ----
    w, z0 = "rifle", 1.10
    sect = ((-0.105, 0.046), (-0.180, 0.040), (-0.420, 0.047), (-0.760, 0.058), (-0.940, 0.046), (-1.060, 0.004))
    verts = [(dx, y, z0 + dz) for y, hw in sect for dx, dz in
             ((-hw, 0), (-hw * 0.45, 0.011), (hw * 0.45, 0.011), (hw, 0), (hw * 0.45, -0.011), (-hw * 0.45, -0.011))]
    faces = [(r * 6 + i, r * 6 + (i + 1) % 6, (r + 1) * 6 + (i + 1) % 6, (r + 1) * 6 + i) for r in range(len(sect) - 1) for i in range(6)]
    faces += [tuple(range(6)), tuple(30 + i for i in range(6))]
    add(raw("Blade", verts, faces, smooth=False), STEEL, w)
    for dz in (-0.0115, 0.0115):
        add(box(f"Fuller{dz}", (0, -0.500, z0 + dz), (0.010, 0.340, 0.003), bevel=0.001), GLOW, w)
    add(limb("Grip", (0, 0.200, z0), (0, -0.075, z0), ((0, 0.017), (0.5, 0.021), (1, 0.018)), 8), LEATHER, w)
    for k in range(5):
        add(hoop(f"GripWrap{k}", (0, 0.170 - k * 0.052, z0), (0.021, 0, 0), (0, 0, 0.021), 0.005, 8, 4), GOLD, w)
    add(ball("GuardBoss", (0, -0.092, z0), (0.034, 0.030, 0.026)), GOLD, w)
    for x in (-1, 1):
        add(limb(f"Guard{x}", (0, -0.088, z0), (x * 0.135, -0.128, z0), ((0, 0.022), (0.6, 0.017), (1, 0.024)), 6), GOLD, w)
        add(limb(f"PommelProng{x}", (0, 0.205, z0), (x * 0.034, 0.275, z0), ((0, 0.010), (0.6, 0.010), (1, 0.003)), 5), GOLD, w)
    add(limb("PommelMid", (0, 0.195, z0), (0, 0.300, z0), ((0, 0.024), (0.2, 0.016), (0.7, 0.010), (1, 0.003)), 6), GOLD, w)
    return parts


def build_armature():
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = arm.data.name = "WarriorMale_Armature"
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    eb.remove(eb[0])

    def bone(name, head, tail, parent=None):
        b = eb.new(name)
        b.head, b.tail = Vector(head) * S, Vector(tail) * S
        if parent:
            b.parent = eb[parent]

    bone("root", (0, 0, 0), (0, 0, 0.10))
    bone("spine", (0, 0, 0.96), (0, 0, 1.48), "root")
    bone("head", (0, 0, 1.54), (0, 0, 1.82), "spine")
    bone("rifle", (0, 0, 1.10), (0, -0.60, 1.10), "spine")
    bone("cape_1", (0, 0.125, 1.44), (0, 0.200, 0.95), "spine")
    bone("cape_2", (0, 0.200, 0.95), (0, 0.290, 0.30), "cape_1")
    for side, x in SIDES:
        bone(f"upper_arm_{side}", (x * 0.245, 0, 1.43), (x * 0.285, 0.010, 1.150), "spine")
        bone(f"forearm_{side}", (x * 0.285, 0.010, 1.150), (x * 0.300, -0.015, 0.890), f"upper_arm_{side}")
        bone(f"thigh_{side}", (x * 0.105, 0, 0.92), (x * 0.115, 0, 0.50), "root")
        bone(f"calf_{side}", (x * 0.115, 0, 0.50), (x * 0.115, 0.008, 0.09), f"thigh_{side}")
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


# ---------------------------------------------------------------- animation

def solve(arm, state, t, moving):
    """Poses sword, arms, cape (and standing legs) with the trunk at rest; returns local bone values."""
    base.reset_pose(arm)

    def reach(side, target, hint):
        base.reach(arm, side, Vector(target) * S, hint)

    swing = math.sin(t)
    if state == "idle":          # sword planted point-down beside the right foot
        grip = (-0.440, -0.170, 1.075)
        base.point_bone(arm, "rifle", (0.03, 0.0, -1.0), at=Vector(grip) * S)
        reach("L", grip, (-0.8, 0.6, -0.3))
        reach("R", (0.370, -0.060, 0.895), (0.6, 0.8, 0.0))
    elif state == "run":         # sword trails low behind the right hand, left arm pumps
        grip = (-0.400, 0.020 - 0.07 * swing, 0.945)
        base.point_bone(arm, "rifle", (-0.28, 0.85, -0.22 + 0.06 * swing), at=Vector(grip) * S)
        reach("L", grip, (-0.5, 0.9, 0.0))
        reach("R", (0.300, -0.170 + 0.200 * swing, 1.060), (0.6, 0.9, -0.2))
    else:                        # sword raised in both hands, blade up and over his right
        d = Vector((-0.58, -0.05, 0.81)).normalized()
        grip = Vector((-0.130, -0.400, 1.250 + 0.006 * swing))
        base.point_bone(arm, "rifle", d, at=grip * S)
        reach("L", grip, (-1.0, 0.1, -0.5))
        reach("R", grip - d * 0.115, (0.9, 0.0, -0.7))
    flow = {"idle": 0.0, "run": 0.62, "aim": 0.18}[state] + (0.30 if moving and state == "aim" else 0.0)
    wave = (0.09 if moving else 0.025)
    base.point_bone(arm, "cape_1", (0.02 * swing, 0.15 + flow * 0.7 + wave * math.sin(2 * t if moving else t), -1.0))
    base.point_bone(arm, "cape_2", (0.04 * swing, 0.14 + flow * 1.3 + wave * 1.6 * math.sin((2 * t if moving else t) - 1.2), -1.0))
    drop = 0.0
    names = ["upper_arm_L", "forearm_L", "upper_arm_R", "forearm_R", "rifle", "cape_1", "cape_2"]
    if not moving:
        if state == "aim":       # wide, bent-knee stance, right leg back
            legs = {"L": ((-0.46, 0.06, -0.88), (-0.16, 0.22, -0.97)), "R": ((0.44, -0.42, -0.80), (0.10, 0.20, -0.97))}
        else:
            legs = {"L": ((-0.07, 0.02, -1.0), (-0.03, 0.03, -1.0)), "R": ((0.13, -0.06, -1.0), (0.06, 0.06, -1.0))}
        for side, (thigh, calf) in legs.items():
            base.point_bone(arm, f"thigh_{side}", thigh)
            base.point_bone(arm, f"calf_{side}", calf)
            names += [f"thigh_{side}", f"calf_{side}"]
        feet = [arm.pose.bones[f"calf_{side}"].tail.z for side in ("L", "R")]
        drop = min(feet) - arm.data.bones["calf_L"].tail_local.z
    pose = {n: (tuple(arm.pose.bones[n].location), tuple(arm.pose.bones[n].rotation_euler)) for n in names}
    base.reset_pose(arm)
    return pose, drop


def bake(arm, name, state, frames, moving):
    base.new_action(arm, f"{NAME}_{name}")
    for f in range(1, frames + 1):
        t = (f - 1) / frames * math.tau
        pose, drop = solve(arm, state, t, moving)
        root = arm.pose.bones["root"]
        if moving:
            base.key_legs(arm, t)
            root.location = (0.0, 0.030 * abs(math.sin(t)), 0.0)      # the root bone points up: Y is height
            base.set_bone_rot(arm, "spine", rx=math.radians(9 if state == "run" else 5), ry=math.radians(5) * math.sin(t))
            base.set_bone_rot(arm, "head", rx=math.radians(-6))
        else:
            root.location = (0.0, -drop, 0.0)
            lean = 7.0 if state == "aim" else 0.0
            base.set_bone_rot(arm, "spine", rx=math.radians(lean + 0.8 * math.sin(t)))
            base.set_bone_rot(arm, "head", rx=math.radians(1.5 * math.sin(t) - lean * 0.6), ry=math.radians(-6 if state == "idle" else 0))
        for n, (loc, rot) in pose.items():
            pb = arm.pose.bones[n]
            pb.rotation_mode = "XYZ"
            pb.location, pb.rotation_euler = loc, rot
        for pb in arm.pose.bones:
            base.key_bone(arm, pb.name, f)
    return arm.animation_data.action


CLIPS = (("idle", "idle", base.IDLE_FRAMES, False), ("run", "run", base.RUN_FRAMES, True),
         ("aim", "aim", 36, False), ("aim_run", "aim", base.RUN_FRAMES, True))


# Small trims that cannot be seen at LOD2 distance; they would use up its whole triangle budget.
LOD2_SKIP = ("Stud", "Hem", "Wrap", "Rim", "Trim", "Inlay", "Eye", "Ear", "Brow", "Nose", "Moustache", "Sideburn",
             "Braid", "Lock", "Ab", "Boss", "Strap", "Thumb", "Fang", "Jaw", "Mane", "Mantle", "Collar", "Sternum",
             "Ridge", "BeltTop", "BeltLow", "Prong", "Sole", "Beard", "WaistFur", "Lame0", "Lame2", "Pec", "PommelMid")


def join(parts, name):
    body = base.join_parts(parts)
    for v in body.data.vertices:          # bake the object transform and the hero's size into the mesh
        v.co = (body.matrix_world @ v.co) * S
    body.matrix_world.identity()
    body.name = name
    return body


def make():
    base.clear_scene()
    parts = build_parts()
    bind(parts)
    far = []
    for obj, colour, bone in parts:
        if "HairMane" in obj.name or not any(word in obj.name for word in LOD2_SKIP):
            copy = obj.copy()
            copy.data = obj.data.copy()
            bpy.context.collection.objects.link(copy)
            far.append((copy, colour, bone))
    body = join(parts, "WarriorMale_LOD0")
    far_body = join(far, "WarriorMale_Far")
    mat = body.data.materials[0]
    mat.name = "M_Warrior"
    far_body.data.materials[0] = mat
    arm = build_armature()
    lod1 = base.decimate_copy(body, 0.45, "WarriorMale_LOD1")
    lod2 = base.decimate_copy(far_body, LOD2_MAX_TRIS / base.triangles(far_body), "WarriorMale_LOD2")
    bpy.data.objects.remove(far_body)
    meshes = (body, lod1, lod2)
    for mesh in meshes:
        base.attach(mesh, arm)
    return arm, meshes


def main():
    arm, meshes = make()
    for lod, mesh in enumerate(meshes):
        base.export_fbx(os.path.join(OUT_DIR, f"{NAME}_LOD{lod}.fbx"), arm, mesh=mesh)
        print(f"[warrior] LOD{lod}: {base.triangles(mesh)} triangles")
    for name, state, frames, moving in CLIPS:
        action = bake(arm, name, state, frames, moving)
        base.export_fbx(os.path.join(OUT_DIR, f"{NAME}_{name}_mesh.fbx"), arm, mesh=meshes[0], action=action)
    base.reset_pose(arm)
    arm.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, f"{NAME}.blend"))
    print(f"[warrior] done, bones={len(arm.data.bones)}")


if __name__ == "__main__":
    main()
