r"""Builds the female medic hero and her drone. Shape helpers come from build_warrior_male.py.

Reference: dark hair in an updo, green plate armour with gold trim, leather strap skirt over a long green
skirt with open front slits, a backpack with glowing tanks and hoses, vials and pouches on the belt, a short
healing wand, and a winged bronze drone with rotors and a glowing lens.
Stances: idle (wand held low), run, aim (wand forward in both hands), aim_run.

The drone is part of her mesh, on its own bone "drone" (child of root). It circles her once per clip in idle
and run, and holds position beside her left shoulder while aiming. Every clip is 96 frames for that reason.

Writes game/characters/medic/medic_female.blend, medic_female_LOD{0,1,2}.fbx,
medic_female_{idle,run,aim,aim_run}_mesh.fbx and medic_female_palette.png.

Front is -Y. Her right side is -X (bones ending "_L").

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_medic_female.py
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_warrior_male as kit
from build_warrior_male import SIDES, ball, base, box, frame, hoop, limb, loft, loft_z, raw, spike

S = 1.0
kit.S = S
NAME = "medic_female"
OUT_DIR = os.path.join(base.REPO, "game", "characters", "medic")
base.OUT_DIR = OUT_DIR
base.PALETTE_PATH = os.path.join(OUT_DIR, NAME + "_palette.png")
base.PALETTE = [
    ("green", (58, 136, 104), 0), ("green_dark", (34, 92, 74), 0), ("cloth", (44, 122, 100), 0),
    ("gold", (204, 166, 84), 0), ("bronze", (140, 98, 52), 0), ("leather", (104, 62, 38), 0),
    ("skin", (232, 182, 148), 0), ("hair", (62, 38, 28), 0), ("glow", (90, 255, 160), 255),
    ("lips", (176, 84, 78), 0), ("dark", (34, 28, 26), 0), ("cream", (206, 192, 160), 0), ("eye_white", (238, 236, 228), 0), ("iris", (40, 116, 82), 0),
]
(GREEN, GREEN_DARK, CLOTH, GOLD, BRONZE, LEATHER, SKIN, HAIR, GLOW, LIPS, DARK, CREAM, EYE_WHITE, IRIS) = range(len(base.PALETTE))
LOD2_MAX_TRIS = 690
DRONE = Vector((0.66, 0.0, 1.92))       # drone centre in the rest pose
FRAMES = 96
NECK = 0.035                            # lowers the head parts, for a shorter neck


def skirt_weights(v):
    """Held by the waist, pulled partly along by each thigh, so the long cloth sways with the stride."""
    down = max(0.0, min(1.0, (0.94 - v.z) / 0.35)) * 0.62
    right = max(0.0, min(1.0, 0.5 - v.x / 0.16))
    return {"spine": 1.0 - down, "thigh_L": down * right, "thigh_R": down * (1.0 - right)}


def build_parts():
    parts = []

    def add(obj, colour, bone):
        if bone == "head":
            obj.location.z -= NECK
        parts.append((obj, colour, bone))

    # ---- Head: soft face, dark updo with loose strands, gold hair band ----
    h = "head"
    add(ball("Skull", (0, -0.005, 1.640), (0.078, 0.092, 0.102)), SKIN, h)
    add(ball("Chin", (0, -0.032, 1.578), (0.052, 0.060, 0.050)), SKIN, h)
    add(limb("Nose", (0, -0.092, 1.655), (0, -0.110, 1.618), ((0, 0.006), (0.8, 0.011), (1, 0.007)), 6), SKIN, h)
    # Follow the chin surface so the lip color stays flush with the face.
    mouth = []
    for x, lift in ((-0.017, 0.001), (-0.010, 0), (0, -0.001), (0.010, 0), (0.017, 0.001)):
        half = 0.0007 if abs(x) > 0.016 else 0.0025
        for z in (1.591 + lift - half, 1.591 + lift + half):
            y = -0.032 - 0.060 * math.sqrt(1 - (x / 0.052)**2 - ((z - 1.578) / 0.050)**2)
            mouth.append((x, y - 0.0015, z))
    add(raw("Lips", mouth, [(i, i+2, i+3, i+1) for i in range(0, 8, 2)]), LIPS, h)
    for side, x in SIDES:
        add(ball(f"EyeWhite_{side}", (x * 0.031, -0.088, 1.645), (0.016, 0.007, 0.010)), EYE_WHITE, h)
        add(ball(f"Iris_{side}", (x * 0.030, -0.094, 1.644), (0.008, 0.004, 0.009)), IRIS, h)
        add(box(f"Eyebrow_{side}", (x * 0.033, -0.094, 1.668), (0.018, 0.004, 0.004), rot=(0, math.radians(x * 6), 0)), HAIR, h)
        add(ball(f"Ear_{side}", (x * 0.079, 0.005, 1.632), (0.010, 0.018, 0.024)), SKIN, h)
        add(ball(f"Earring_{side}", (x * 0.083, 0.000, 1.596), (0.008, 0.008, 0.015)), GLOW, h)
        add(limb(f"Strand_{side}", (x * 0.064, -0.074, 1.700), (x * 0.084, -0.060, 1.560), ((0, 0.010), (0.5, 0.011), (1, 0.003)), 5), HAIR, h)
        add(limb(f"Sweep_{side}", (x * 0.020, -0.080, 1.728), (x * 0.070, 0.075, 1.690), ((0, 0.014), (0.4, 0.030), (0.8, 0.028), (1, 0.014)), 7), HAIR, h)
    add(ball("HairCap", (0, 0.024, 1.674), (0.089, 0.097, 0.088)), HAIR, h)
    add(ball("Bun", (0, 0.100, 1.742), (0.056, 0.052, 0.052)), HAIR, h)
    for k in range(5):
        a = k * math.tau / 5
        add(ball(f"BunCurl{k}", (0.040 * math.cos(a), 0.118, 1.742 + 0.036 * math.sin(a)), (0.024, 0.024, 0.024)), HAIR, h)
    add(hoop("HairBand", (0, 0.020, 1.715), (0.088, 0, 0), (0, 0.096, 0.016), 0.007, 16, 4), GOLD, h)

    # ---- Cuirass ----
    s = "spine"
    add(limb("Neck", (0, 0.005, 1.40), (0, -0.002, 1.56), ((0, 0.052), (0.5, 0.043), (1, 0.043))), SKIN, s)
    add(loft_z("Cuirass", ((0.97, 0.130, 0.100, 0), (1.05, 0.118, 0.092, 0), (1.12, 0.124, 0.096, 0), (1.22, 0.152, 0.112, 0),
                           (1.32, 0.172, 0.114, 0), (1.39, 0.146, 0.096, 0.003), (1.430, 0.078, 0.066, 0.004)), 18), GREEN, s)
    for side, x in SIDES:
        add(ball(f"Bust_{side}", (x * 0.066, -0.080, 1.268), (0.072, 0.056, 0.062)), GREEN, s)
        add(limb(f"SideTrim_{side}", (x * 0.112, -0.083, 1.205), (x * 0.070, -0.088, 1.015), ((0, 0.008), (1, 0.008)), 5), GOLD, s)
        add(limb(f"HarnessStrap_{side}", (x * 0.100, -0.092, 1.350), (x * 0.108, 0.095, 1.370), ((0, 0.016), (0.5, 0.020), (1, 0.016)), 6), LEATHER, s)
        for k, z in enumerate((1.165, 1.105)):
            add(limb(f"Plate{k}_{side}", (0.0, -0.108 + k * 0.006, z - 0.014), (x * 0.088, -0.080 + k * 0.004, z + 0.016), ((0, 0.007), (1, 0.005)), 4), GOLD, s)
    add(hoop("Collar", (0, 0.002, 1.424), (0.084, 0, 0), (0, 0.072, 0), 0.012), GOLD, s)
    add(limb("Sternum", (0, -0.112, 1.345), (0, -0.120, 1.200), ((0, 0.005), (0.4, 0.011), (1, 0.005)), 5), GOLD, s)
    add(ball("ChestGem", (0, -0.116, 1.350), (0.019, 0.011, 0.023)), GLOW, s)

    # ---- Belt with medallion, pouches on her left, glowing vials on her right ----
    add(loft_z("Belt", ((0.920, 0.150, 0.118, 0), (0.940, 0.154, 0.121, 0), (0.985, 0.142, 0.112, 0), (0.998, 0.134, 0.105, 0)), 18), LEATHER, s)
    add(hoop("BeltTop", (0, 0, 0.996), (0.140, 0, 0), (0, 0.109, 0), 0.007), GOLD, s)
    add(hoop("BeltLow", (0, 0, 0.926), (0.154, 0, 0), (0, 0.121, 0), 0.007), GOLD, s)
    add(ball("Medallion", (0, -0.122, 0.960), (0.042, 0.015, 0.042)), GOLD, s)
    add(ball("MedallionGem", (0, -0.136, 0.960), (0.018, 0.009, 0.018)), GLOW, s)
    for k, (x, y) in enumerate(((0.145, -0.060), (0.170, 0.030))):
        add(box(f"Pouch{k}", (x, y, 0.915), (0.034, 0.038, 0.046), rot=(0, 0, math.radians(62 + 30 * k)), bevel=0.012), LEATHER, s)
        add(box(f"PouchFlap{k}", (x * 1.06, y * 1.1, 0.940), (0.036, 0.032, 0.020), rot=(0, 0, math.radians(62 + 30 * k)), bevel=0.008), BRONZE, s)
    for k, a in enumerate((205, 226, 247)):
        c = Vector((0.172 * math.cos(math.radians(a)), 0.140 * math.sin(math.radians(a)), 0.0))
        add(limb(f"Vial{k}", c + Vector((0, 0, 0.850)), c + Vector((0, 0, 0.925)), ((0, 0.010), (0.15, 0.020), (0.8, 0.020), (1, 0.010)), 8), GLOW, s)
        add(limb(f"VialCap{k}", c + Vector((0, 0, 0.922)), c + Vector((0, 0, 0.950)), ((0, 0.014), (1, 0.014)), 7), GOLD, s)

    # ---- Long green skirt, open at the front so the legs show, gold hems ----
    gap, steps = 0.62, 20
    rows = ((0.945, 0.146, 0.114), (0.84, 0.190, 0.158), (0.62, 0.232, 0.204), (0.40, 0.252, 0.232), (0.20, 0.282, 0.268))
    angles = [-math.pi / 2 + gap + i * (math.tau - 2 * gap) / steps for i in range(steps + 1)]
    n = steps + 1
    verts = []
    for r, (z, rx, ry) in enumerate(rows):
        for i, a in enumerate(angles):
            fold = 1.0 + 0.016 * r * (1 if i % 2 else -1)
            verts.append((rx * fold * math.cos(a), ry * fold * math.sin(a), z + 0.05 * r / 4 * (1 if i in (0, steps) else 0)))
    faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(steps)]
    skirt = base.mesh_part("Skirt", verts, faces, 0.011)
    for p in skirt.data.polygons:
        p.use_smooth = True
    add(skirt, CLOTH, skirt_weights)
    last = (len(rows) - 1) * n
    edges = [(last + i, last + i + 1) for i in range(steps)] + [(r * n + c, (r + 1) * n + c) for r in range(len(rows) - 1) for c in (0, steps)]
    for k, (i, j) in enumerate(edges):
        add(limb(f"SkirtHem{k}", verts[i], verts[j], ((0, 0.009), (1, 0.009)), 4), GOLD, skirt_weights)
    for side, x in SIDES:                           # cream under-tunic beside the straps
        add(loft(f"Tunic_{side}", [((x * 0.090, -0.098, 0.93), (0.055, 0, 0), (0, 0.010, 0)), ((x * 0.105, -0.160, 0.70), (0.062, 0, 0), (0, 0.010, 0))],
                 6, smooth=False), CREAM, kit.kilt_weights)
    for i in range(7):                              # leather straps, longest in the middle
        a = -math.pi / 2 + (i - 3) * 0.235
        out, tan = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        top = Vector((0.156 * math.cos(a), 0.124 * math.sin(a), 0.935))
        bottom = Vector((0.225 * math.cos(a), 0.205 * math.sin(a), 0.585 + 0.022 * abs(i - 3)))
        add(loft(f"Strip{i}", [(top.lerp(bottom, t), tan * w, out * 0.008) for t, w in
                               ((0, 0.017), (0.35, 0.020), (0.9, 0.022), (1.0, 0.010))], 4, smooth=False, power=0.5), LEATHER, kit.kilt_weights)
        for t in (0.35, 0.62, 0.88):
            add(base.add_part("cube", f"Stud{i}_{t}", top.lerp(bottom, t) + out * 0.009, (0.007, 0.007, 0.009), rot=(0, 0, a)), GOLD, kit.kilt_weights)

    # ---- Layered shoulder plates ----
    for side, x in SIDES:
        arm = f"upper_arm_{side}"
        axis, u, v = frame((x * 0.78, 0.0, 0.62))
        crown = Vector((x * 0.244, 0.0, 1.462))
        add(loft(f"Pauldron_{side}", [(crown - axis * d, u * r, v * r) for d, r in
                                      ((0, 0.020), (0.015, 0.056), (0.042, 0.084), (0.078, 0.098))], 16), GREEN, s)
        add(hoop(f"PauldronRim_{side}", crown - axis * 0.078, u * 0.099, v * 0.099, 0.009), GOLD, s)
        add(hoop(f"PauldronInlay_{side}", crown - axis * 0.032, u * 0.078, v * 0.078, 0.005, 16, 4), GOLD, s)
        add(ball(f"PauldronGem_{side}", crown - axis * 0.040 + Vector((0, -0.086, 0.0)), (0.015, 0.010, 0.015)), GLOW, s)
        for k in range(2):
            axis2, u2, v2 = frame((x * (0.56 - k * 0.18), 0.0, 0.80 + k * 0.06))
            c = Vector((x * (0.238 + k * 0.004), 0.0, 1.382 - k * 0.044))
            r = 0.083 - k * 0.010
            add(loft(f"Lame{k}_{side}", [(c + axis2 * 0.026, u2 * (r - 0.014), v2 * (r - 0.010)), (c, u2 * r, v2 * r),
                                         (c - axis2 * 0.026, u2 * (r + 0.002), v2 * (r + 0.002))], 14), GREEN if k else GREEN_DARK, arm)
            add(hoop(f"LameRim{k}_{side}", c - axis2 * 0.026, u2 * (r + 0.003), v2 * (r + 0.003), 0.006, 14, 4), GOLD, arm)

    # ---- Arms: bracers with glowing cells ----
    for side, x in SIDES:
        up, fore = f"upper_arm_{side}", f"forearm_{side}"
        sh, el, wr = Vector((x * 0.205, 0, 1.385)), Vector((x * 0.235, 0.010, 1.130)), Vector((x * 0.250, -0.015, 0.890))
        add(limb(f"UpperArm_{side}", sh, el, ((0, 0.044), (0.35, 0.048), (1, 0.037)), 12), SKIN, up)
        add(limb(f"Forearm_{side}", el, wr, ((-0.07, 0.033), (0.15, 0.041), (0.4, 0.040), (1, 0.026)), 12), SKIN, fore)
        add(limb(f"Bracer_{side}", el, wr, ((0.20, 0.047), (0.28, 0.054), (0.62, 0.048), (0.96, 0.038)), 12), GREEN, fore)
        axis, u, v = frame(wr - el)
        for t, r in ((0.22, 0.054), (0.62, 0.049), (0.94, 0.040)):
            add(hoop(f"BracerRim{t}_{side}", el.lerp(wr, t), u * r, v * r, 0.006, 12, 4), GOLD, fore)
        add(limb(f"BracerCell_{side}", el.lerp(wr, 0.34) + Vector((x * 0.050, 0, 0)), el.lerp(wr, 0.82) + Vector((x * 0.042, 0, 0)),
                 ((0, 0.008), (0.1, 0.016), (0.9, 0.014), (1, 0.007)), 7), GLOW, fore)
        add(ball(f"Fist_{side}", wr + (wr - el).normalized() * 0.034, (0.029, 0.036, 0.040)), SKIN, fore)

    # ---- Legs ----
    for side, x in SIDES:
        th, ca = f"thigh_{side}", f"calf_{side}"
        hip, knee, ankle = Vector((x * 0.085, 0, 0.93)), Vector((x * 0.090, 0, 0.50)), Vector((x * 0.090, 0.008, 0.08))
        add(limb(f"Thigh_{side}", hip, knee, ((0, 0.080), (0.35, 0.078), (0.8, 0.056), (1, 0.048)), 12), SKIN, th)
        add(limb(f"Calf_{side}", knee, ankle, ((-0.06, 0.045), (0.30, 0.050), (1, 0.030)), 10), SKIN, ca)
        add(limb(f"Greave_{side}", knee, ankle, ((0.02, 0.052), (0.12, 0.059), (0.35, 0.062), (0.70, 0.047), (0.90, 0.045)), 14), GREEN, ca)
        axis, u, v = frame(ankle - knee)
        for t, r in ((0.05, 0.057), (0.88, 0.047)):
            add(hoop(f"GreaveRim{t}_{side}", knee.lerp(ankle, t), u * r, v * r, 0.008, 14, 4), GOLD, ca)
        add(limb(f"GreaveRidge_{side}", knee + Vector((0, -0.061, -0.07)), ankle + Vector((0, -0.046, 0.07)), ((0, 0.008), (0.4, 0.011), (1, 0.006)), 5), GOLD, ca)
        add(ball(f"KneeGuard_{side}", knee + Vector((0, -0.036, 0.012)), (0.044, 0.030, 0.054)), GREEN, ca)
        add(ball(f"KneeGem_{side}", knee + Vector((0, -0.065, 0.012)), (0.014, 0.009, 0.019)), GOLD, ca)
        add(limb(f"Foot_{side}", ankle + Vector((0, 0.026, -0.034)), ankle + Vector((x * 0.008, -0.130, -0.052)),
                 ((0, 0.026), (0.4, 0.033), (0.85, 0.027), (1, 0.016)), 8), SKIN, ca)
        add(box(f"Sole_{side}", (x * 0.094, -0.040, 0.011), (0.038, 0.106, 0.011)), LEATHER, ca)
        for k, y in enumerate((-0.080, -0.028)):
            add(hoop(f"SandalStrap{k}_{side}", (x * 0.094, y, 0.030), (0.036, 0, 0), (0, 0.006, 0.034), 0.008, 10, 4), LEATHER, ca)

    # ---- Backpack: two glowing tanks in bronze frames, hoses over the shoulder and to the belt ----
    add(box("PackPlate", (0, 0.135, 1.220), (0.105, 0.026, 0.150), bevel=0.02), LEATHER, s)
    for side, x in SIDES:
        a, b = Vector((x * 0.078, 0.205, 1.050)), Vector((x * 0.078, 0.205, 1.480))
        add(limb(f"Tank_{side}", a, b, ((0.12, 0.052), (0.18, 0.060), (0.82, 0.060), (0.88, 0.052)), 12), GLOW, s)
        add(limb(f"TankBase_{side}", a, b, ((0, 0.040), (0.04, 0.066), (0.18, 0.066), (0.20, 0.060)), 12), BRONZE, s)
        add(limb(f"TankTop_{side}", a, b, ((0.80, 0.060), (0.82, 0.066), (0.92, 0.064), (1.0, 0.034), (1.06, 0.016)), 12), BRONZE, s)
        for t in (0.20, 0.50, 0.80):
            add(hoop(f"TankRim{t}_{side}", a.lerp(b, t), (0.064, 0, 0), (0, 0.064, 0), 0.008, 14, 4), GOLD, s)
        for k in range(3):                         # frame bars in front of the glowing glass
            ang = math.radians(20 + 70 * k) if x > 0 else math.radians(160 - 70 * k)
            off = Vector((0.063 * math.cos(ang), 0.063 * math.sin(ang), 0))
            add(limb(f"TankBar{k}_{side}", a.lerp(b, 0.2) + off, a.lerp(b, 0.8) + off, ((0, 0.006), (1, 0.006)), 4), BRONZE, s)
        path = [b + Vector((0, 0, 0.02)), b + Vector((x * 0.070, 0.010, 0.060)), Vector((x * 0.210, 0.190, 1.440)),
                Vector((x * 0.225, 0.165, 1.250)), Vector((x * 0.185, 0.130, 1.060)), Vector((x * 0.140, 0.080, 0.970))]
        for k, (p, q) in enumerate(zip(path, path[1:])):
            add(limb(f"Hose{k}_{side}", p, q, ((-0.04, 0.013), (1.04, 0.013)), 7), GLOW if k in (1, 2, 3) else BRONZE, s)

    # ---- Healing wand along -Y; the weapon bone starts in the right-hand grip ----
    w, z0 = "rifle", 1.10
    add(limb("WandShaft", (0, 0.240, z0), (0, -0.420, z0), ((0, 0.012), (0.1, 0.017), (0.5, 0.015), (0.9, 0.018), (1, 0.024)), 8), BRONZE, w)
    add(ball("WandButt", (0, 0.250, z0), (0.024, 0.026, 0.024)), GOLD, w)
    for y in (0.120, -0.070, -0.240, -0.400):
        add(hoop(f"WandRim{y}", (0, y, z0), (0.022, 0, 0), (0, 0, 0.022), 0.007, 10, 4), GOLD, w)
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector((0, 0, z0))
        add(limb(f"WandClawA{k}", c + Vector((0, -0.405, 0)) + d * 0.015, c + Vector((0, -0.490, 0)) + d * 0.056, ((0, 0.010), (1, 0.009)), 5), GOLD, w)
        add(limb(f"WandClawB{k}", c + Vector((0, -0.485, 0)) + d * 0.056, c + Vector((0, -0.590, 0)) + d * 0.030, ((0, 0.009), (1, 0.002)), 5), GOLD, w)
    add(limb("WandCrystal", (0, -0.420, z0), (0, -0.680, z0), ((0, 0.016), (0.35, 0.040), (1, 0.002)), 6, smooth=False), GLOW, w)

    # ---- Drone: bronze body, glowing lens facing forward, feathered wings, four rotors, two emitters ----
    d, c = "drone", DRONE
    add(ball("DroneBody", c, (0.094, 0.104, 0.090)), BRONZE, d)
    add(hoop("DroneRing", c, (0.099, 0, 0), (0, 0.109, 0), 0.011), GOLD, d)
    add(hoop("DroneRing2", c, (0, 0.108, 0), (0, 0, 0.094), 0.008), GOLD, d)
    add(limb("DroneCap", c + Vector((0, 0, 0.075)), c + Vector((0, 0, 0.140)), ((0, 0.052), (0.5, 0.040), (1, 0.012)), 10), GREEN, d)
    add(ball("DroneLens", c + Vector((0, -0.084, 0.004)), (0.054, 0.034, 0.054)), GLOW, d)
    add(hoop("DroneLensRing", c + Vector((0, -0.090, 0.004)), (0.056, 0, 0), (0, 0, 0.056), 0.011, 14, 5), GOLD, d)
    for side, x in SIDES:
        for k in range(5):                         # wing feathers fanning out and back
            a = math.radians(38 - 22 * k)
            root = c + Vector((x * 0.080, 0.030, 0.020 - 0.012 * k))
            tip = root + Vector((x * math.cos(a), 0.45, math.sin(a))).normalized() * (0.245 - 0.026 * k)
            mid = root.lerp(tip, 0.5)
            t = (tip - root).normalized()
            wide = Vector((-t.z * x, 0, t.x * x)).normalized()
            add(loft(f"Feather{k}_{side}", [(root, wide * 0.012, Vector((0, 0.005, 0))), (mid, wide * 0.026, Vector((0, 0.006, 0))),
                                            (tip, wide * 0.004, Vector((0, 0.003, 0)))], 4, smooth=False), GOLD if k % 2 else BRONZE, d)
        for j, y in enumerate((-0.105, 0.125)):    # rotors
            hub = c + Vector((x * 0.175, y, 0.150))
            add(limb(f"RotorArm{j}_{side}", c + Vector((x * 0.050, y * 0.4, 0.060)), hub - Vector((0, 0, 0.015)), ((0, 0.012), (1, 0.009)), 5), BRONZE, d)
            add(limb(f"RotorHub{j}_{side}", hub - Vector((0, 0, 0.026)), hub + Vector((0, 0, 0.020)), ((0, 0.017), (1, 0.011)), 7), GOLD, d)
            add(hoop(f"RotorHoop{j}_{side}", hub, (0.088, 0, 0), (0, 0.088, 0), 0.007, 16, 4), GREEN, d)
            for b in range(3):
                a = b * math.tau / 3 + j
                end = Vector((math.cos(a), math.sin(a), 0))
                add(loft(f"RotorBlade{j}{b}_{side}", [(hub, end.cross(Vector((0, 0, 1))) * 0.008, Vector((0, 0, 0.003))),
                                                      (hub + end * 0.080, end.cross(Vector((0, 0, 1))) * 0.015, Vector((0, 0, 0.002)))], 4, smooth=False), CREAM, d)
        e0, e1 = c + Vector((x * 0.046, 0.000, -0.085)), c + Vector((x * 0.050, -0.115, -0.120))
        add(limb(f"Emitter_{side}", e0, e1, ((0, 0.018), (0.6, 0.020), (1, 0.014)), 7), BRONZE, d)
        add(ball(f"EmitterTip_{side}", e1, (0.015, 0.018, 0.015)), GLOW, d)
    return parts


def build_armature():
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = arm.data.name = "MedicFemale_Armature"
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    eb.remove(eb[0])

    def bone(name, head, tail, parent=None):
        b = eb.new(name)
        b.head, b.tail = Vector(head) * S, Vector(tail) * S
        if parent:
            b.parent = eb[parent]

    bone("root", (0, 0, 0), (0, 0, 0.10))
    bone("spine", (0, 0, 0.97), (0, 0, 1.42), "root")
    bone("head", (0, 0, 1.49 - NECK), (0, 0, 1.76 - NECK), "spine")
    bone("rifle", (0, 0, 1.10), (0, -0.40, 1.10), "spine")
    bone("drone", DRONE, DRONE + Vector((0, -0.20, 0)), "root")
    for side, x in SIDES:
        bone(f"upper_arm_{side}", (x * 0.205, 0, 1.385), (x * 0.235, 0.010, 1.130), "spine")
        bone(f"forearm_{side}", (x * 0.235, 0.010, 1.130), (x * 0.250, -0.015, 0.890), f"upper_arm_{side}")
        bone(f"thigh_{side}", (x * 0.085, 0, 0.93), (x * 0.090, 0, 0.50), "root")
        bone(f"calf_{side}", (x * 0.090, 0, 0.50), (x * 0.090, 0.008, 0.08), f"thigh_{side}")
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def solve(arm, state, phase, step, moving):
    """Local bone values for wand, arms, drone and (standing) legs, solved with the trunk at rest."""
    base.reset_pose(arm)

    def reach(side, target, hint):
        base.reach(arm, side, Vector(target) * S, hint)

    swing = math.sin(step)
    if state == "idle":
        grip = (-0.330, -0.100, 0.900)
        base.point_bone(arm, "rifle", (-0.50, -0.30, -0.80), at=Vector(grip) * S)
        reach("L", grip, (-0.6, 0.8, 0.0))
        reach("R", (0.315, -0.050, 0.885), (0.6, 0.8, 0.0))
    elif state == "run":
        grip = (-0.310, -0.030 - 0.100 * swing, 0.985)
        base.point_bone(arm, "rifle", (-0.35, -0.75, 0.25 - 0.15 * swing), at=Vector(grip) * S)
        reach("L", grip, (-0.5, 0.9, 0.0))
        reach("R", (0.270, -0.130 + 0.190 * swing, 1.040), (0.6, 0.9, -0.2))
    else:
        d = Vector((0.10, -1.0, 0.16)).normalized()
        grip = Vector((-0.040, -0.215, 1.130 + 0.005 * math.sin(phase)))
        base.point_bone(arm, "rifle", d, at=grip * S)
        reach("L", grip, (-1.0, 0.3, -0.4))
        reach("R", grip + d * 0.185, (1.0, 0.0, 0.1))
    bob = 0.030 * math.sin(3 * phase)
    if state == "aim":           # on station beside her left shoulder, lens on the target
        at, face = (0.600 + 0.020 * math.sin(phase), -0.180, 1.880 + bob), (0.0, -1.0, -0.12)
    else:                        # one lap around her per clip, leaning into the turn
        at = (0.740 * math.cos(phase), 0.080 + 0.700 * math.sin(phase), 1.900 + bob)
        face = (-0.45 * math.sin(phase), -1.0, -0.10)
    base.point_bone(arm, "drone", face, at=Vector(at) * S)
    names = ["upper_arm_L", "forearm_L", "upper_arm_R", "forearm_R", "rifle", "drone"]
    drop = 0.0
    if not moving:
        if state == "aim":
            legs = {"L": ((-0.30, 0.20, -0.93), (-0.10, 0.22, -0.97)), "R": ((0.30, -0.38, -0.87), (0.06, 0.16, -0.98))}
        else:
            legs = {"L": ((-0.04, 0.02, -1.0), (-0.01, 0.03, -1.0)), "R": ((0.12, -0.08, -1.0), (0.05, 0.07, -1.0))}
        for side, (thigh, calf) in legs.items():
            base.point_bone(arm, f"thigh_{side}", thigh)
            base.point_bone(arm, f"calf_{side}", calf)
            names += [f"thigh_{side}", f"calf_{side}"]
        drop = min(arm.pose.bones[f"calf_{side}"].tail.z for side in ("L", "R")) - arm.data.bones["calf_L"].tail_local.z
    pose = {n: (tuple(arm.pose.bones[n].location), tuple(arm.pose.bones[n].rotation_euler)) for n in names}
    base.reset_pose(arm)
    return pose, drop


def bake(arm, name, state, moving):
    base.new_action(arm, f"{NAME}_{name}")
    for f in range(1, FRAMES + 1):
        phase = (f - 1) / FRAMES * math.tau
        step = phase * FRAMES / base.RUN_FRAMES        # run cycles keep the other heroes' pace
        breath = math.sin(2 * phase)
        pose, drop = solve(arm, state, phase, step, moving)
        root = arm.pose.bones["root"]
        if moving:
            base.key_legs(arm, step)
            root.location = (0.0, 0.026 * abs(math.sin(step)), 0.0)
            base.set_bone_rot(arm, "spine", rx=math.radians(8 if state == "run" else 4), ry=math.radians(4) * math.sin(step))
            base.set_bone_rot(arm, "head", rx=math.radians(-5))
        else:
            root.location = (0.0, -drop, 0.0)
            lean = 4.0 if state == "aim" else 0.0
            base.set_bone_rot(arm, "spine", rx=math.radians(lean + 0.8 * breath))
            base.set_bone_rot(arm, "head", rx=math.radians(breath - lean * 0.5), ry=math.radians(6 if state == "idle" else 0))
        for n, (loc, rot) in pose.items():
            pb = arm.pose.bones[n]
            pb.rotation_mode = "XYZ"
            pb.location, pb.rotation_euler = loc, rot
        for pb in arm.pose.bones:
            base.key_bone(arm, pb.name, f)
    return arm.animation_data.action


CLIPS = (("idle", "idle", False), ("run", "run", True), ("aim", "aim", False), ("aim_run", "aim", True))

# Small trims that cannot be seen at LOD2 distance.
LOD2_SKIP = ("Stud", "Hem", "Rim", "Trim", "Inlay", "Eye", "Ear", "Nose", "Lips", "Strand", "Sweep", "Curl", "Band", "Plate0",
             "Plate1", "Strap", "Collar", "Sternum", "Gem", "BeltTop", "BeltLow", "Flap", "Vial", "Tunic", "Lame", "Cell",
             "Ridge", "Sole", "Bar", "Hose", "Claw", "Butt", "Ring", "Feather1", "Feather3", "Feather4", "RotorArm", "RotorHub", "Blade",
             "Emitter", "DroneCap", "Chin", "Pouch1", "Strip1", "Strip3", "Strip5", "Medallion", "KneeGuard")


def make():
    base.clear_scene()
    parts = build_parts()
    kit.bind(parts)
    far = []
    for obj, colour, bone in parts:
        if not any(word in obj.name for word in LOD2_SKIP):
            copy = obj.copy()
            copy.data = obj.data.copy()
            bpy.context.collection.objects.link(copy)
            far.append((copy, colour, bone))
    body = kit.join(parts, "MedicFemale_LOD0")
    far_body = kit.join(far, "MedicFemale_Far")
    mat = body.data.materials[0]
    mat.name = "M_Medic"
    far_body.data.materials[0] = mat
    arm = build_armature()
    lod1 = base.decimate_copy(body, 0.45, "MedicFemale_LOD1")
    lod2 = base.decimate_copy(far_body, min(1.0, LOD2_MAX_TRIS / base.triangles(far_body)), "MedicFemale_LOD2")
    bpy.data.objects.remove(far_body)
    meshes = (body, lod1, lod2)
    for mesh in meshes:
        base.attach(mesh, arm)
    return arm, meshes


def main():
    arm, meshes = make()
    for lod, mesh in enumerate(meshes):
        base.export_fbx(os.path.join(OUT_DIR, f"{NAME}_LOD{lod}.fbx"), arm, mesh=mesh)
        print(f"[medic] LOD{lod}: {base.triangles(mesh)} triangles")
    for name, state, moving in CLIPS:
        action = bake(arm, name, state, moving)
        base.export_fbx(os.path.join(OUT_DIR, f"{NAME}_{name}_mesh.fbx"), arm, mesh=meshes[0], action=action)
    base.reset_pose(arm)
    arm.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, f"{NAME}.blend"))
    print(f"[medic] done, bones={len(arm.data.bones)}")


if __name__ == "__main__":
    main()
