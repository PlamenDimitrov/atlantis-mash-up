r"""Splits a hero on Manny's skeleton into body-region items, and builds its basic leather set.

Regions (each item replaces one region of the body, as in MU): head (always there), helm, armor (neck, torso,
upper arms), gloves (forearms, hands), pants (hips, thighs), boots (calves, feet), weapon (right hand).
Grade 1 ("G1") is the gear the hero wears now, cut apart. Grade 0 ("G0") is the basic leather set every hero wears until
armour is equipped: a leather tunic with short sleeves and a belt, trousers, light gloves and light boots. Neck, forearms
and the head are bare skin.

Every item is a skeletal mesh on the same 26 Manny bones as the body, so in the game they follow the body's
animation (a leader pose). Writes game/characters/<hero>/gear/<name>_<item>.fbx.

Run from the repository root, once per hero (rifle, mage, warrior, medic):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game\unreal_export\build_gear.py -- warrior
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
    mod.segments = 2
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
    add(body_loft("NkTorso", [
        (hip_z - 0.08, tx * 1.6, 0.10), (hip_z + 0.03, tx * 1.5, 0.095),
        (mid(0.35), tx * (1.15 if FEMALE else 1.35), 0.085), (mid(0.70), sw * (0.80 if FEMALE else 0.92), 0.105),
        (shoulder_z - 0.03, sw * (0.85 if FEMALE else 0.98), 0.10), (shoulder_z + 0.05, sw * 0.55, 0.075),
        (shoulder_z + 0.09, 0.06, 0.06)]), cloth, "spine")
    if not has_skin("Neck"):
        add(limb("NkNeck", (0, 0, shoulder_z + 0.04), (0, 0, head_z), ((0, 0.055 * f), (1, 0.05 * f))), skin, "spine")
    # A tunic hem over the hips, and a belt.
    add(body_loft("NkPelvis", [(hip_z + 0.05, tx * 1.62, 0.102), (hip_z - 0.06, tx * 1.72, 0.108), (hip_z - 0.14, tx * 1.4, 0.09)]),
        cloth, "spine")
    add(body_loft("NkBelt", [(hip_z + 0.07, tx * 1.66, 0.108), (hip_z + 0.115, tx * 1.62, 0.106)]), trim, "spine")

    for side in "LR":
        shoulder, elbow, wrist = old[f"upper_arm_{side}"][0], old[f"forearm_{side}"][0], old[f"forearm_{side}"][1]
        hip, knee, ankle = old[f"thigh_{side}"][0], old[f"calf_{side}"][0], old[f"calf_{side}"][1]
        thigh_r = half_width(parts, f"Thigh_{side}")
        thigh_r = max(0.055, min(0.085, thigh_r)) if thigh_r else 0.075 * f
        calf_r = 0.05 * f
        if not has_skin(f"UpperArm_{side}"):
            add(limb(f"NkUpperArm_{side}", shoulder, elbow, ((0, 0.060 * f), (1, 0.050 * f))), cloth, f"upper_arm_{side}")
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
    base.clear_scene()
    parts = hero.build_parts()
    if HERO == "warrior":
        parts += warrior_helm()
    if HERO == "medic":     # the drone is a separate prop
        for obj, _, bone in parts:
            if bone == "drone":
                bpy.data.objects.remove(obj)
        parts = [p for p in parts if p[2] != "drone"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    old = mt.old_joints()
    skin, cloth, trim = colour("skin"), colour("g0_leather"), colour("g0_trim")
    extra = naked_parts(old, parts, skin, cloth, trim)
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in extra:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = extra[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    everything = parts + extra
    mt.PELVIS_PARTS = mt.PELVIS_PARTS + ("NkPelvis", "NkBelt")
    mt.resize(everything, old)
    arm = mt.import_manny()
    new = mt.fit_skeleton(arm, old)
    fitted = mt.refit(everything, old, new)
    base.bind_parts(fitted)

    origin = {id(obj): bone for obj, _, bone in everything}
    naked_only = {id(obj) for obj, _, _ in extra}
    skin_names = lambda o, c: c == skin and o.name.startswith(SKIN_PARTS)
    groups = {}                         # item name -> parts
    for obj, col, target in fitted:
        r = region(origin[id(obj)], target, obj.name)
        if id(obj) not in naked_only:
            groups.setdefault(f"{r}_g1" if r not in ("head",) else "head", []).append((obj, col, target))
        # Grade 0: bare skin of the region (existing skin limbs and neck), plus what was made above.
        if r in ("armor", "gloves", "pants", "boots") and (id(obj) in naked_only or skin_names(obj, col)):
            dressed = col == skin and obj.name.startswith(("Thigh", "Calf", "UpperArm"))      # bare limbs get the leather
            groups.setdefault(f"{r}_g0", []).append((obj, cloth if dressed else col, target))
    # An existing skin hand or fist is replaced by the light glove, so it is not in gloves_g0 (not a skin name above).

    os.makedirs(OUT_DIR, exist_ok=True)
    items = {name: make_item(subset, f"{NAME}_{name}", arm) for name, subset in sorted(groups.items())}
    to_cm = list(items.values())
    mt.to_centimetres(arm, to_cm)
    for name, mesh in items.items():
        mt.export(os.path.join(OUT_DIR, f"{NAME}_{name}.fbx"), arm, mesh)
        print(f"[gear] {name}: {base.triangles(mesh)} triangles")
    print(f"[gear] {NAME}: {len(items)} items")


if __name__ == "__main__":
    main()
