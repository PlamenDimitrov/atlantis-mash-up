r"""Splits a hero on Manny's skeleton into body-region items, and builds its basic leather set.

Regions (each item replaces one region of the body, as in MU): head (always there), helm, armor (neck, torso,
upper arms), gloves (forearms, hands), pants (hips, thighs), boots (calves, feet), weapon (right hand).
Grade 1 ("G1") is the gear the hero wears now, cut apart. Grade 0 ("G0") is the basic leather set every hero wears until
armour is equipped: a leather tunic, or a fitted leather dress for the mage, with leggings, light gloves and boots. Neck, forearms
and the head are bare skin.

Every item is a skeletal mesh on the same 26 Manny bones as the body, so in the game they follow the body's
animation (a leader pose). Writes game/characters/<hero>/gear/<name>_<item>.fbx.

Run from the repository root, once per hero (rifle, mage, warrior, medic):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_gear.py -- warrior
  Add --starter before mage or medic to export their updated starter pieces.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_manny_trial as mt      # reads the hero from the last argument and fits Manny's skeleton to it

base, hero, HERO, NAME = mt.base, mt.hero, mt.HERO, mt.NAME
OUT_DIR = os.path.join(base.REPO, "game", "characters", HERO, "gear")
base.OUT_DIR = OUT_DIR
base.PALETTE_PATH = os.path.join(OUT_DIR, NAME + "_gear_palette.png")

FEMALE = HERO in ("mage", "medic")
# Grade 0 colours, added at the end of the hero's palette so the colours of its other parts keep their places.
base.PALETTE.append(("g0_leather", (118, 78, 48), 0))
base.PALETTE.append(("g0_trim", (64, 40, 26), 0))
# Parts of the head that are worn, not grown.
HELM = {"rifle": ("Helmet", "BrowPlate", "Goggle", "WingRoot", "Feather"), "mage": ("Tiara",),
        "medic": ("HairBand",), "warrior": ("Helm",)}[HERO]
SKIN_PARTS = ("Thigh", "Calf", "UpperArm", "Forearm", "Neck")     # existing parts that are bare skin when skin coloured


def colour(name):
    return [n for n, _, _ in base.PALETTE].index(name)


# ---------------------------------------------------------------- small shape helpers (as in build_warrior_male.py)

def raw(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def loft(name, rings, seg=12):
    seg *= base.PRIMITIVE_DETAIL
    verts, faces = [], []
    for c, u, v in rings:
        for i in range(seg):
            a = math.tau * i / seg
            verts.append(Vector(c) + Vector(u) * math.cos(a) + Vector(v) * math.sin(a))
    for r in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((r * seg + i, r * seg + j, (r + 1) * seg + j, (r + 1) * seg + i))
    faces.append(tuple(range(seg)))
    faces.append(tuple((len(rings) - 1) * seg + i for i in range(seg)))
    return raw(name, verts, faces)


def limb(name, a, b, radii, seg=10):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    u = axis.cross(Vector((0, 1, 0)))
    if u.length < 0.2:
        u = axis.cross(Vector((1, 0, 0)))
    u.normalize()
    v = axis.cross(u).normalized()
    return loft(name, [(a.lerp(b, t), u * r, v * r) for t, r in radii], seg)


def body_loft(name, rows, seg=16):
    """Upright shape from rows of (z, half width, half depth)."""
    return loft(name, [((0, 0, z), (rx, 0, 0), (0, ry, 0)) for z, rx, ry in rows], seg)


def ball(name, loc, half):
    obj = base.add_part("sphere", name, loc, half)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def box(name, loc, half, bevel=0.012):
    obj = base.add_part("cube", name, loc, half)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = min(bevel, min(half) * 0.6)
    mod.segments = 2 + (base.PRIMITIVE_DETAIL - 1)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


# ---------------------------------------------------------------- the naked set

def half_width(parts, name):
    """Half the width in x of an existing part, or None."""
    for obj, _, _ in parts:
        if obj.name == name:
            xs = [v[0] for v in obj.bound_box]
            return (max(xs) - min(xs)) / 2
    return None


def starter_dress(hip_z, shoulder_z, sw, tx, cloth, trim):
    """A fitted bodice and short flared skirt over the existing leggings."""
    waist = hip_z + 0.14
    chest = shoulder_z - 0.085
    collar = shoulder_z + 0.044
    # Give the front of the bodice more depth while keeping the shoulders compact.
    rings = [
        (waist - 0.04, tx * 1.48, 0.092, 0.000),
        (waist + 0.01, tx * 1.34, 0.084, 0.000),
        (chest - 0.065, sw * 0.73, 0.102, -0.010),
        (chest, sw * 0.83, 0.112, -0.022),
        (shoulder_z - 0.025, sw * (1.01 if HERO == "medic" else 0.91), 0.089, -0.004),
        (collar - 0.024, sw * 0.60, 0.069, 0.000),
        (collar, 0.047, 0.046, 0.000),
    ]
    bodice = loft("NkTorso", [((0, y, z), (w, 0, 0), (0, d, 0)) for z, w, d, y in rings], 16)
    seams = []
    for angle_index in (10, 14):
        ribbon = []
        for z, w, d, y in rings[1:-1]:
            angle = math.tau * angle_index / 16
            for offset in (-0.004, 0.004):
                ribbon.append((w * math.cos(angle) + offset, y + d * math.sin(angle) - 0.003, z))
        faces = [(i, i+1, i+3, i+2) for i in range(0, len(ribbon)-2, 2)]
        seams.append((raw(f"NkBodiceSeam{angle_index}", ribbon, faces), trim, "spine"))
    collar_band = body_loft("NkCollar", [(collar - 0.012, 0.060, 0.061), (collar + 0.003, 0.048, 0.048)], 14)
    skirt_rows = [
        (waist + 0.018, tx * 1.50, 0.095),
        (hip_z + 0.01, tx * 2.18, 0.128),
        (hip_z - 0.11, tx * 2.63, 0.155),
        (hip_z - 0.24, tx * 2.93, 0.180),
    ]
    # Use an open hem and shallow pleats. The belt and skirt share the pelvis bone.
    segments = 16
    verts = []
    for row, (z, w, d) in enumerate(skirt_rows):
        for i in range(segments):
            angle = math.tau * i / segments
            pleat = 1.0 - 0.024 * row * (i % 2)
            verts.append((w * math.cos(angle) * pleat, d * math.sin(angle) * pleat, z))
    faces = [(r*segments+i, r*segments+(i+1)%segments, (r+1)*segments+(i+1)%segments, (r+1)*segments+i)
             for r in range(len(skirt_rows)-1) for i in range(segments)]
    # The outer normals face away from the pelvis, including at the open bottom edge.
    skirt = raw("Skirt_NkLeather", verts, [f[::-1] for f in faces])
    if skirt.data.polygons[0].normal.x < 0:
        for face in skirt.data.polygons:
            face.flip()
    hem = verts[-segments:]
    hem_rows = [(x*1.012, y*1.012, z + dz) for dz in (0.0, 0.018) for x, y, z in hem]
    hem_faces = [(i, (i+1)%segments, (i+1)%segments+segments, i+segments) for i in range(segments)]
    hem_band = raw("Hem_NkLeather", hem_rows, hem_faces)
    if hem_band.data.polygons[0].normal.x < 0:
        for face in hem_band.data.polygons:
            face.flip()
    belt = body_loft("NkBelt", [(waist - 0.023, tx * 1.57, 0.100), (waist + 0.020, tx * 1.54, 0.099)], 16)
    clasp = box("Buckle_NkLeather", (0, -0.100, waist), (0.027, 0.010, 0.017), 0.004)
    parts = [(bodice, cloth, "spine"), (collar_band, trim, "spine"), (skirt, cloth, "spine"),
             (hem_band, trim, "spine"), (belt, trim, "spine"), (clasp, colour("bronze"), "spine"), *seams]
    if HERO == "medic":
        badge_y = -0.138
        parts.append((box("NkMedicBadge", (0, badge_y, chest), (0.038, 0.006, 0.033), 0.005), colour("cream"), "spine"))
        for label, half in (("Bar", (0.022, 0.002, 0.007)), ("Stem", (0.007, 0.002, 0.022))):
            parts.append((box(f"NkMedicCross{label}", (0, badge_y - 0.007, chest), half, 0.001), colour("lips"), "spine"))
        for i in range(2):
            x, y = 0.058 + 0.027 * i, -0.097 + 0.012 * i
            bottom = Vector((x + 0.015, y - 0.006, waist - 0.063))
            top = Vector((x, y, waist + 0.024))
            barrel = limb(f"BeltInjector{i}", bottom, top, ((0, 0.009), (0.16, 0.011), (0.83, 0.011), (1, 0.008)), 6)
            cap = limb(f"BeltInjectorCap{i}", top, top + Vector((-0.003, 0, 0.016)), ((0, 0.006), (0.70, 0.006), (1, 0.012)), 6)
            loop = limb(f"BeltInjectorLoop{i}", bottom.lerp(top, 0.54), bottom.lerp(top, 0.73), ((0, 0.013), (1, 0.013)), 6)
            parts.extend(((barrel, colour("green"), "spine"), (cap, colour("cream"), "spine"), (loop, trim, "spine")))
    return parts


def medic_lantern():
    """Build the equipped relic around the existing right-hand grip."""
    z = 1.10
    axis = lambda y: (0, y, z)
    parts = []
    def add(obj, swatch):
        parts.append((obj, colour(swatch), "rifle"))

    add(limb("RelicGrip", axis(0.135), axis(-0.067), ((0, 0.022), (0.13, 0.019), (0.8, 0.018), (1, 0.025)), 8), "bronze")
    add(limb("RelicBase", axis(-0.050), axis(-0.135), ((0, 0.022), (0.32, 0.040), (0.82, 0.063), (1, 0.058)), 8), "green")
    add(limb("RelicGlass", axis(-0.117), axis(-0.295), ((0, 0.042), (0.18, 0.054), (0.83, 0.054), (1, 0.037)), 8), "glow")
    add(limb("RelicCap", axis(-0.270), axis(-0.365), ((0, 0.058), (0.24, 0.064), (0.72, 0.029), (1, 0.013)), 8), "green")
    for i in range(8):
        a = i * math.tau / 8
        radial = Vector((math.cos(a), 0, math.sin(a)))
        start = Vector(axis(-0.126)) + radial * 0.058
        end = Vector(axis(-0.287)) + radial * 0.058
        add(limb(f"RelicCage{i}", start, end, ((0, 0.006), (0.5, 0.007), (1, 0.006)), 5), "bronze")
    for start, end, radius in ((0.108, 0.125, 0.024), (-0.124, -0.143, 0.064), (-0.263, -0.280, 0.064)):
        add(limb(f"RelicBand{start}", axis(start), axis(end), ((0, radius), (1, radius)), 8), "green_dark")
    add(limb("RelicFinial", axis(-0.353), axis(-0.371), ((0, 0.020), (1, 0.010)), 8), "gold")
    return parts


def naked_parts(old, parts, skin, cloth, trim):
    """The leather set (and bare skin where it shows) for every region, in the hero's own (old) coordinates."""
    out = []

    def add(obj, col, bone):
        out.append((obj, col, bone))

    def has_skin(prefix):
        return any(c == skin and o.name.startswith(prefix) for o, c, _ in parts)

    f = 0.88 if FEMALE else 1.0
    shoulder_z, hip_z = old["upper_arm_L"][0].z, old["thigh_L"][0].z
    sw, tx = abs(old["upper_arm_L"][0].x), abs(old["thigh_L"][0].x)
    head_z = old["head"][0].z

    # Torso: hips to shoulders, one skin shape. The old bodies are armour all the way, so none exists.
    mid = lambda t: hip_z + (shoulder_z - hip_z) * t
    tailored = HERO in ("mage", "medic")
    if tailored:
        out.extend(starter_dress(hip_z, shoulder_z, sw, tx, cloth, trim))
    else:
        add(body_loft("NkTorso", [
        (hip_z - 0.08, tx * 1.6, 0.10), (hip_z + 0.03, tx * 1.5, 0.095),
        (mid(0.35), tx * (1.15 if FEMALE else 1.35), 0.085), (mid(0.70), sw * (0.80 if FEMALE else 0.92), 0.105),
        (shoulder_z - 0.03, sw * (0.85 if FEMALE else 0.98), 0.10), (shoulder_z + 0.05, sw * 0.55, 0.075),
        (shoulder_z + 0.09, 0.06, 0.06)]), cloth, "spine")
    if not has_skin("Neck"):
        add(limb("NkNeck", (0, 0, shoulder_z + 0.04), (0, 0, head_z), ((0, 0.055 * f), (1, 0.05 * f))), skin, "spine")
    # A tunic hem over the hips, and a belt.
    if not tailored:
        add(body_loft("NkPelvis", [(hip_z + 0.05, tx * 1.62, 0.102), (hip_z - 0.06, tx * 1.72, 0.108), (hip_z - 0.14, tx * 1.4, 0.09)]),
            cloth, "spine")
        add(body_loft("NkBelt", [(hip_z + 0.07, tx * 1.66, 0.108), (hip_z + 0.115, tx * 1.62, 0.106)]), trim, "spine")

    for side in "LR":
        shoulder, elbow, wrist = old[f"upper_arm_{side}"][0], old[f"forearm_{side}"][0], old[f"forearm_{side}"][1]
        hip, knee, ankle = old[f"thigh_{side}"][0], old[f"calf_{side}"][0], old[f"calf_{side}"][1]
        thigh_r = half_width(parts, f"Thigh_{side}")
        thigh_r = max(0.055, min(0.085, thigh_r)) if thigh_r else 0.075 * f
        calf_r = 0.05 * f
        if tailored or not has_skin(f"UpperArm_{side}"):
            sleeve = ((-0.29, 0.048), (0.12, 0.058), (0.66, 0.044), (1.01, 0.041)) if tailored else ((0, 0.060 * f), (1, 0.050 * f))
            if HERO == "medic":
                sleeve = ((-0.34, 0.024), (-0.15, 0.043), (0.08, 0.049), (0.36, 0.047), (0.74, 0.042), (1.01, 0.040))
            add(limb(f"NkUpperArm_{side}", shoulder, elbow, sleeve, 12 if HERO == "medic" else 10), cloth, f"upper_arm_{side}")
        if not has_skin(f"Forearm_{side}"):
            add(limb(f"NkForearm_{side}", elbow, wrist, ((0, 0.044 * f), (1, 0.034 * f))), skin, f"forearm_{side}")
        if not has_skin(f"Thigh_{side}"):
            add(limb(f"NkThigh_{side}", hip, knee, ((0, thigh_r * 1.0), (1, thigh_r * 0.78))), cloth, f"thigh_{side}")
        if not has_skin(f"Calf_{side}"):
            add(limb(f"NkCalf_{side}", knee, ankle, ((0, calf_r * 1.05), (0.45, calf_r * 1.08), (1, calf_r * 0.8))), cloth, f"calf_{side}")
        # Light gloves: a cuff on the wrist and a mitten over the hand.
        along = (wrist - elbow).normalized()
        add(limb(f"NkCuff_{side}", wrist - along * 0.10, wrist + along * 0.01, ((0, 0.046 * f), (1, 0.042 * f))), trim, f"forearm_{side}")
        add(ball(f"Hand_NkGlove_{side}", wrist + along * 0.055, (0.05 * f, 0.062 * f, 0.05 * f)), trim, f"forearm_{side}")
        # Light boots: a short shaft up the calf and a shoe.
        shaft_top = ankle.lerp(knee, 0.30)
        add(limb(f"NkBootShaft_{side}", shaft_top, ankle - Vector((0, 0, 0.0)), ((0, calf_r * 0.85 + 0.022), (1, calf_r * 0.75 + 0.026))),
            trim, f"calf_{side}")
        if tailored:
            add(box(f"ToeCap_NkFoot_{side}", (ankle.x, ankle.y - 0.040, 0.041), (0.052, 0.087, 0.041), 0.017), trim, f"calf_{side}")
        else:
            add(box(f"Boot_NkFoot_{side}", (ankle.x, ankle.y - 0.05, 0.05), (calf_r + 0.028, 0.125, 0.05)), trim, f"calf_{side}")
    return out


# ---------------------------------------------------------------- items

def region(orig, target, name):
    if orig == "rifle":
        return "weapon"
    if target == "head":
        return "helm" if HELM and name.startswith(HELM) else "head"
    if target == "pelvis" or target.startswith("thigh"):
        return "pants"
    if target.startswith(("calf", "foot", "ball")):
        return "boots"
    if target.startswith(("lowerarm", "hand")):
        return "gloves"
    return "armor"      # spine, clavicle, upper arm, neck


def make_item(subset, name, arm):
    """Joins copies of the given parts into one mesh bound to the armature."""
    copies = []
    for obj, col, target in subset:
        copy = obj.copy()
        copy.data = obj.data.copy()
        bpy.context.collection.objects.link(copy)
        copies.append((copy, col, target))
    mesh = base.join_parts(copies)
    mesh.name = name
    mesh.data.materials[0].name = f"M_{NAME}_gear"
    base.attach(mesh, arm)
    return mesh


def warrior_helm():
    """The warrior's helm (his model has none): a bronze dome over the skull, gold rim and nose guard, a crest and two horns."""
    dome = base.add_part("sphere", "HelmDome", (0, 0.016, 1.738), (0.114, 0.124, 0.108))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new()
    bm.from_mesh(dome.data)
    cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.730),
                                 plane_no=(0, 0, 1), clear_inner=True)["geom_cut"]
    bmesh.ops.holes_fill(bm, edges=[e for e in cut if isinstance(e, bmesh.types.BMEdge)])
    bm.to_mesh(dome.data)
    bm.free()
    out = [(dome, colour("bronze"), "head")]
    rim = base.add_part("torus", "HelmRim", (0, 0.016, 1.732), (1, 1.085, 1), major_radius=0.113, minor_radius=0.012)
    out.append((rim, colour("gold"), "head"))
    nose = base.add_part("cube", "HelmNose", (0, -0.121, 1.708), (0.011, 0.008, 0.034))
    out.append((nose, colour("gold"), "head"))
    crest = base.add_part("sphere", "HelmCrest", (0, 0.025, 1.840), (0.016, 0.105, 0.045))
    out.append((crest, colour("teal"), "head"))
    for x in (-1, 1):
        horn = base.add_part("cone", f"HelmHorn{x}", (x * 0.142, 0.005, 1.800), (1, 1, 1), rot=(0, math.radians(x * 48), 0),
                             radius1=0.030, radius2=0.002, depth=0.125)
        out.append((horn, colour("gold"), "head"))
    return out


def main():
    hq = "--hq" in sys.argv
    if hq and HERO != "rifle":
        raise ValueError("--hq is available for Rifle gear")
    base.PRIMITIVE_DETAIL = 2 if hq else 1
    base.clear_scene()
    parts = hero.build_parts()
    old = mt.old_joints()
    rifle_starter = None
    if HERO == "rifle":
        from rifle_gear_skin import build
        parts, rifle_starter = build(sys.modules[__name__], parts, old)
        if hq:
            from rifle_gear_hq import detail
            parts, rifle_starter = detail(sys.modules[__name__], parts, rifle_starter, old)
    if HERO == "warrior":
        parts += warrior_helm()
    if HERO == "medic":
        parts = [(obj, colour("dark") if col == colour("hair") else col, bone)
                 for obj, col, bone in parts if bone not in ("drone", "rifle")]
        parts.extend(medic_lantern())
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    skin, cloth, trim = colour("skin"), colour("g0_leather"), colour("g0_trim")
    extra = rifle_starter if rifle_starter is not None else naked_parts(old, parts, skin, cloth, trim)
    variants = [(0, parts, extra)]
    if HERO == "rifle" and not hq:
        from rifle_gear_lods import build as build_lod
        variants.extend((lod, *build_lod(sys.modules[__name__], old, lod, parts)) for lod in (1, 2))
    for lod, equipped, starter in variants[1:]:
        bpy.ops.object.select_all(action="DESELECT")
        for obj, _, _ in equipped + starter:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = equipped[0][0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in extra:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = extra[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    everything = [part for _, equipped, starter in variants for part in equipped + starter]
    mt.PELVIS_PARTS = mt.PELVIS_PARTS + ("NkPelvis", "NkBelt")
    mt.resize(everything, old)
    arm = mt.import_manny()
    new = mt.fit_skeleton(arm, old)
    fitted = mt.refit(everything, old, new)
    base.bind_parts(fitted)
    if HERO == "medic":
        for obj, _, bone in fitted:
            if not obj.name.startswith("NkUpperArm_"):
                continue
            side = bone[-1]
            shoulder = new[bone]
            arm_axis = new[f"lowerarm_{side}"] - shoulder
            upper_arm = obj.vertex_groups[bone]
            chest = obj.vertex_groups.new(name="spine_05")
            for vertex in obj.data.vertices:
                along = (vertex.co - shoulder).dot(arm_axis) / arm_axis.length_squared
                blend = max(0.0, min(1.0, (0.20 - along) / 0.54))
                if blend > 0:
                    chest.add([vertex.index], blend, "REPLACE")
                    upper_arm.add([vertex.index], 1.0 - blend, "REPLACE")
                    # Tuck the sleeve cap into the bodice in the reference pose.
                    vertex.co.z -= 0.038 * blend
                    vertex.co.x -= math.copysign(0.026 * blend, shoulder.x)

    input_parts = {id(obj): (lod, bone, is_starter)
                   for lod, equipped, starter in variants
                   for is_starter, parts_at_grade in ((False, equipped), (True, starter))
                   for obj, _, bone in parts_at_grade}
    groups = {}                         # item name -> parts
    for obj, col, target in fitted:
        lod, bone, is_starter = input_parts[id(obj)]
        r = region(bone, target, obj.name)
        suffix = "_hq" if hq else f"_lod{lod}" if lod else ""
        if not is_starter:
            name = r if r == "head" else f"{r}_g1"
            groups.setdefault(name + suffix, []).append((obj, col, target))
        # Grade 0: bare skin of the region (existing skin limbs and neck), plus what was made above.
        original_sleeve = HERO in ("mage", "medic") and obj.name.startswith("UpperArm_")
        skin_part = col == skin and obj.name.startswith(SKIN_PARTS) and not original_sleeve
        if r in ("armor", "gloves", "pants", "boots") and (is_starter or skin_part):
            dressed = col == skin and obj.name.startswith(("Thigh", "Calf", "UpperArm"))      # bare limbs get the leather
            groups.setdefault(f"{r}_g0" + suffix, []).append((obj, cloth if dressed else col, target))
    # An existing skin hand or fist is replaced by the light glove, so it is not in gloves_g0 (not a skin name above).

    os.makedirs(OUT_DIR, exist_ok=True)
    if "--starter" in sys.argv:
        selected = ("armor_g0", "pants_g0", "boots_g0")
        if HERO == "medic":
            selected += ("head", "weapon_g1")
        elif HERO != "mage":
            raise ValueError("--starter is available for Mage and Medic")
        groups = {name: groups[name] for name in selected}
    items = {name: make_item(subset, f"{NAME}_{name}", arm) for name, subset in sorted(groups.items())}
    to_cm = list(items.values())
    mt.to_centimetres(arm, to_cm)
    for name, mesh in items.items():
        for vertex in mesh.data.vertices:
            assert abs(sum(group.weight for group in vertex.groups) - 1) < 0.0001, (name, vertex.index)
        mt.export(os.path.join(OUT_DIR, f"{NAME}_{name}.fbx"), arm, mesh)
        print(f"[gear] {name}: {base.triangles(mesh)} triangles")
    print(f"[gear] {NAME}: {len(items)} items")


if __name__ == "__main__":
    main()
