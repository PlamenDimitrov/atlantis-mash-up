"""Build script for Warrior Grade 0 starter wooden sword.

Generates:
  - palette.png (16-swatch low-poly wood & leather palette, single material)
  - warrior_male_weapon_g0.blend (master scene with named parts per LOD)
  - warrior_male_weapon_g0.fbx       (LOD0, max 1200 tris)
  - warrior_male_weapon_g0_lod1.fbx  (LOD1, max 500 tris, hand-built)
  - warrior_male_weapon_g0_lod2.fbx  (LOD2, max 100 tris, hand-built)
  - renders/<prefix>_*.png           (sword alone, LOD comparison, in-hand views)

Run:
  blender.exe --background --python build.py -- --pass pass1
"""
import argparse
import math
import os
import pathlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
GEAR_DIR = REPO / "game" / "characters" / "warrior" / "gear"
REF_WEAPON_FBX = GEAR_DIR / "warrior_male_weapon_g1.fbx"
REF_HEAD_FBX = GEAR_DIR / "warrior_male_head.fbx"
REF_GLOVES_FBX = GEAR_DIR / "warrior_male_gloves_g0.fbx"
REF_ARMOR_FBX = GEAR_DIR / "warrior_male_armor_g0.fbx"
REF_PANTS_FBX = GEAR_DIR / "warrior_male_pants_g0.fbx"
REF_BOOTS_FBX = GEAR_DIR / "warrior_male_boots_g0.fbx"
REF_PALETTE_PNG = GEAR_DIR / "warrior_male_gear_palette.png"

OUT_PALETTE = HERE / "palette.png"
OUT_BLEND = HERE / "warrior_male_weapon_g0.blend"
RENDER_DIR = HERE / "renders"

# 16-swatch flat wood + leather palette (RGB 0-255, alpha 255 = matte)
PALETTE = [
    ("wood_blade_light",   (204, 168, 122)),  # 0: sunlit blade bevel
    ("wood_blade_mid",     (178, 138,  92)),  # 1: main blade wood
    ("wood_blade_dark",    (142, 105,  66)),  # 2: shaded blade bevel
    ("wood_blade_edge",    (122,  88,  54)),  # 3: worn wooden edge / bevel
    ("wood_blade_grain",   (156, 118,  76)),  # 4: wood grain accent / fuller
    ("wood_core_end",      (108,  76,  46)),  # 5: deep notch / end grain
    ("wood_guard_light",   (148, 100,  62)),  # 6: crossguard top highlight
    ("wood_guard_mid",     (118,  76,  44)),  # 7: crossguard / pommel hardwood
    ("wood_guard_dark",    ( 86,  54,  30)),  # 8: crossguard underside / shadow
    ("wood_pommel_accent", (164, 114,  68)),  # 9: warm carved pommel highlight
    ("leather_light",      (116,  72,  46)),  # 10: worn leather wrap highlight
    ("leather_mid",        ( 86,  50,  32)),  # 11: main dark brown leather wrap
    ("leather_dark",       ( 56,  32,  20)),  # 12: leather wrap recess / shadow
    ("leather_cord",       (132,  92,  58)),  # 13: leather stitching / band accent
    ("wood_collar_dark",   ( 74,  46,  26)),  # 14: smoked wood collar ring
    ("wood_peg",           (188, 146,  98)),  # 15: wooden dowel peg
]
IDX = {name: i for i, (name, _) in enumerate(PALETTE)}


# ------------------------------------------------------------------ palette & material

def generate_palette(path: pathlib.Path) -> bpy.types.Image:
    n = len(PALETTE)
    sw_w, sw_h = 16, 32
    w, h = n * sw_w, sw_h
    img = bpy.data.images.new("warrior_weapon_g0_palette", width=w, height=h, alpha=False)
    pixels = [0.0] * (w * h * 4)

    def srgb_to_linear(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    # Store sRGB colors directly with colorspace sRGB (Blender saves PNG correctly)
    for x in range(w):
        idx = min(x // sw_w, n - 1)
        r, g, b = PALETTE[idx][1]
        for y in range(h):
            p = (y * w + x) * 4
            pixels[p] = r / 255.0
            pixels[p + 1] = g / 255.0
            pixels[p + 2] = b / 255.0
            pixels[p + 3] = 1.0

    img.pixels.foreach_set(pixels)
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    img.reload()
    img.colorspace_settings.name = "sRGB"
    return img


def make_material(img: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("M_warrior_male_weapon_g0")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Roughness"].default_value = 0.85  # matte wood & leather
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    bsdf.inputs["Metallic"].default_value = 0.0
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.location = (-320, 0)
    tex.image = img
    tex.interpolation = "Closest"
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def uv_for_swatch(swatch_idx: int) -> tuple[float, float]:
    return ((swatch_idx + 0.5) / len(PALETTE), 0.5)


# ------------------------------------------------------------------ bmesh helpers

def new_bm_obj(name: str, bm: bmesh.types.BMesh, mat: bpy.types.Material, col: bpy.types.Collection) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def set_face_uv(uv_layer, face, swatch_idx: int):
    uv = uv_for_swatch(swatch_idx)
    for loop in face.loops:
        loop[uv_layer].uv = uv


def add_loft(bm: bmesh.types.BMesh, uv_layer, rings: list[list[Vector]], ring_swatches=None, cap_start=None, cap_end=None, face_fn=None):
    """Creates a closed loft between vertex rings of equal length."""
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for r in range(len(v_rings) - 1):
        a, b = v_rings[r], v_rings[r + 1]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            if face_fn is not None:
                sw = face_fn(r, i, n, f)
            elif ring_swatches is not None:
                sw = ring_swatches[r] if isinstance(ring_swatches, list) else ring_swatches
            else:
                sw = IDX["wood_blade_mid"]
            set_face_uv(uv_layer, f, sw)
    if cap_start is not None:
        f = bm.faces.new(tuple(reversed(v_rings[0])))
        set_face_uv(uv_layer, f, cap_start)
    if cap_end is not None:
        f = bm.faces.new(tuple(v_rings[-1]))
        set_face_uv(uv_layer, f, cap_end)
    return v_rings


def add_point_cap(bm: bmesh.types.BMesh, uv_layer, ring_verts, tip_pos: Vector, tip_swatch_fn, reverse=False):
    tip = bm.verts.new(tip_pos)
    n = len(ring_verts)
    for i in range(n):
        j = (i + 1) % n
        verts = (ring_verts[j], ring_verts[i], tip) if reverse else (ring_verts[i], ring_verts[j], tip)
        f = bm.faces.new(verts)
        set_face_uv(uv_layer, f, tip_swatch_fn(i, n))
    return tip


def add_box(bm: bmesh.types.BMesh, uv_layer, center: Vector, half: Vector, swatch: int, rot: Matrix = None):
    m = Matrix.Translation(center)
    if rot is not None:
        m = m @ rot.to_4x4()
    m = m @ Matrix.Diagonal((half.x * 2, half.y * 2, half.z * 2, 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    verts = set(res["verts"])
    for f in bm.faces:
        if all(v in verts for v in f.verts):
            set_face_uv(uv_layer, f, swatch)
    return verts


def ellipse_ring(y: float, rx: float, rz: float, seg: int, x_off=0.0, z_off=0.0, tilt_angle=0.0, phase=0.0) -> list[Vector]:
    pts = []
    for i in range(seg):
        a = phase + math.tau * i / seg
        x = rx * math.cos(a)
        z = rz * math.sin(a)
        dy = math.tan(tilt_angle) * x if tilt_angle != 0.0 else 0.0
        pts.append(Vector((x + x_off, y + dy, z + z_off)))
    return pts


# ------------------------------------------------------------------ sword geometry (local coords)
# Local space:
#   Y = blade axis (pommel at negative Y, tip at positive Y)
#   X = edge width axis (across crossguard / blade edges)
#   Z = blade flat normal (thickness)
#   Origin (0, 0, 0) = center of crossguard/blade junction

def build_blade(lod: int, mat: bpy.types.Material, col: bpy.types.Collection) -> list[bpy.types.Object]:
    objs = []
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    if lod == 0:
        # Chunky wooden broadsword blade with faceted 6-sided flat/ridge profile
        # Slight carved bevel along the outer edges so it reads as solid carved wood
        # y, half_width, edge_half_t, center_half_t, ridge_half_w
        profile = [
            (0.020, 0.056, 0.0040, 0.0200, 0.013),
            (0.075, 0.054, 0.0038, 0.0190, 0.012),
            (0.200, 0.051, 0.0035, 0.0175, 0.011),
            (0.360, 0.049, 0.0033, 0.0162, 0.010),
            (0.500, 0.046, 0.0030, 0.0148, 0.009),
            (0.610, 0.044, 0.0028, 0.0134, 0.008),
            (0.695, 0.036, 0.0024, 0.0105, 0.006),
            (0.765, 0.021, 0.0018, 0.0065, 0.004),
        ]
        rings = []
        for y, hw, et, ct, rw in profile:
            # 8-vertex cross-section around perimeter (CCW looking from +Y tip back to guard)
            # Gives flat crisp edge bands + broad faceted main bevels + raised central spine
            rings.append([
                Vector(( hw, y,  et)),  # 0 +X top edge
                Vector(( rw, y,  ct)),  # 1 +X top ridge shoulder
                Vector((-rw, y,  ct)),  # 2 -X top ridge shoulder
                Vector((-hw, y,  et)),  # 3 -X top edge
                Vector((-hw, y, -et)),  # 4 -X bot edge
                Vector((-rw, y, -ct)),  # 5 -X bot ridge shoulder
                Vector(( rw, y, -ct)),  # 6 +X bot ridge shoulder
                Vector(( hw, y, -et)),  # 7 +X bot edge
            ])

        def blade_sw(r, i, n, f):
            # Clean longitudinal facet shading matching warrior-leater.jpg (no horizontal stripes)
            is_tip_band = r >= 6
            if i == 0:
                return IDX["wood_blade_light"] if not is_tip_band else IDX["wood_blade_mid"]
            elif i == 1:
                return IDX["wood_blade_light"]
            elif i == 2:
                return IDX["wood_blade_mid"]
            elif i == 3:
                return IDX["wood_blade_edge"]
            elif i == 4:
                return IDX["wood_blade_dark"]
            elif i == 5:
                return IDX["wood_blade_dark"] if not is_tip_band else IDX["wood_blade_edge"]
            elif i == 6:
                return IDX["wood_blade_mid"]
            else:
                return IDX["wood_blade_edge"]

        v_rings = add_loft(bm, uv, rings, cap_start=IDX["wood_core_end"], face_fn=blade_sw)
        tip = Vector((0.0, 0.835, 0.0))

        def tip_sw(i, n):
            if i in (0, 1):
                return IDX["wood_blade_light"]
            elif i in (2, 6):
                return IDX["wood_blade_mid"]
            elif i in (3, 7):
                return IDX["wood_blade_edge"]
            else:
                return IDX["wood_blade_dark"]

        add_point_cap(bm, uv, v_rings[-1], tip, tip_sw, reverse=False)

        # Clean carved central wooden spine ridge (gives crisp reference center line!)
        spine_rings = []
        for y, hw, et, ct, rw in profile[:7]:
            shw = rw * 0.58
            shz = ct + 0.0038 * (1.0 - max(0.0, (y - 0.15) / 0.65) * 0.5)
            spine_rings.append([
                Vector(( shw, y,  ct - 0.0005)),
                Vector(( 0.0, y,  shz)),
                Vector((-shw, y,  ct - 0.0005)),
                Vector((-shw, y, -ct + 0.0005)),
                Vector(( 0.0, y, -shz)),
                Vector(( shw, y, -ct + 0.0005)),
            ])
        sv_rings = add_loft(
            bm, uv, spine_rings,
            cap_start=IDX["wood_blade_grain"],
            face_fn=lambda r, i, n, f: IDX["wood_blade_light"] if i in (0, 5) else (
                IDX["wood_blade_dark"] if i in (1, 2) else IDX["wood_blade_mid"]
            ),
        )
        add_point_cap(bm, uv, sv_rings[-1], Vector((0.0, 0.785, 0.0)),
                      lambda i, n: IDX["wood_blade_light"] if i in (0, 5) else IDX["wood_blade_dark"])

        # Base wooden ricasso / collar flare where blade enters crossguard
        ric_rings = [
            [
                Vector(( 0.060, 0.005,  0.009)),
                Vector(( 0.022, 0.005,  0.024)),
                Vector((-0.022, 0.005,  0.024)),
                Vector((-0.060, 0.005,  0.009)),
                Vector((-0.060, 0.005, -0.009)),
                Vector((-0.022, 0.005, -0.024)),
                Vector(( 0.022, 0.005, -0.024)),
                Vector(( 0.060, 0.005, -0.009)),
            ],
            [
                Vector(( 0.056, 0.052,  0.005)),
                Vector(( 0.015, 0.052,  0.021)),
                Vector((-0.015, 0.052,  0.021)),
                Vector((-0.056, 0.052,  0.005)),
                Vector((-0.056, 0.052, -0.005)),
                Vector((-0.015, 0.052, -0.021)),
                Vector(( 0.015, 0.052, -0.021)),
                Vector(( 0.056, 0.052, -0.005)),
            ],
        ]
        add_loft(bm, uv, ric_rings, cap_end=IDX["wood_guard_dark"],
                 face_fn=lambda r, i, n, f: IDX["wood_guard_mid"] if i in (0, 1, 6) else IDX["wood_guard_dark"])

        objs.append(new_bm_obj("Blade", bm, mat, col))

    elif lod == 1:
        # Clean diamond + chamfered wooden blade
        profile = [
            (0.020, 0.056, 0.022),
            (0.240, 0.050, 0.019),
            (0.460, 0.047, 0.016),
            (0.610, 0.044, 0.014),
            (0.730, 0.028, 0.009),
        ]
        rings = []
        for y, hw, ct in profile:
            rings.append([
                Vector(( hw, y,  0.002)),
                Vector(( 0.0, y,  ct)),
                Vector((-hw, y,  0.002)),
                Vector((-hw, y, -0.002)),
                Vector(( 0.0, y, -ct)),
                Vector(( hw, y, -0.002)),
            ])
        v_rings = add_loft(bm, uv, rings, cap_start=IDX["wood_core_end"],
                           face_fn=lambda r, i, n, f: IDX["wood_blade_light"] if i == 0 else (
                               IDX["wood_blade_mid"] if i in (1, 5) else (
                                   IDX["wood_blade_edge"] if i in (2, 4) else IDX["wood_blade_dark"]
                               )
                           ))
        add_point_cap(bm, uv, v_rings[-1], Vector((0.0, 0.835, 0.0)),
                      lambda i, n: IDX["wood_blade_light"] if i in (0, 5) else IDX["wood_blade_dark"])
        objs.append(new_bm_obj("Blade_LOD1", bm, mat, col))

    else:  # lod == 2 (bold diamond silhouette, minimal tris!)
        profile = [
            (0.020, 0.056, 0.021),
            (0.610, 0.044, 0.014),
        ]
        rings = [
            [
                Vector(( hw, y,  0.0)),
                Vector(( 0.0, y,  ct)),
                Vector((-hw, y,  0.0)),
                Vector(( 0.0, y, -ct)),
            ]
            for y, hw, ct in profile
        ]
        v_rings = add_loft(bm, uv, rings, cap_start=IDX["wood_core_end"],
                           face_fn=lambda r, i, n, f: IDX["wood_blade_light"] if i == 0 else (
                               IDX["wood_blade_mid"] if i in (1, 3) else IDX["wood_blade_dark"]
                           ))
        add_point_cap(bm, uv, v_rings[-1], Vector((0.0, 0.835, 0.0)),
                      lambda i, n: IDX["wood_blade_light"] if i == 0 else (
                          IDX["wood_blade_mid"] if i in (1, 3) else IDX["wood_blade_dark"]
                      ))
        objs.append(new_bm_obj("Blade_LOD2", bm, mat, col))

    return objs


def build_crossguard(lod: int, mat: bpy.types.Material, col: bpy.types.Collection) -> list[bpy.types.Object]:
    objs = []
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    if lod == 0:
        # Swept-downward arched wooden crossguard matching warrior-leater.jpg!
        # Built as a loft along X from -0.135 to +0.135 with flared tips and peaked center block
        # x, y_center, half_y, half_z
        stations = [
            (-0.138,  0.008, 0.026, 0.023),
            (-0.118,  0.016, 0.028, 0.025),
            (-0.088,  0.011, 0.023, 0.022),
            (-0.052,  0.001, 0.026, 0.026),
            (-0.024, -0.002, 0.033, 0.032),
            ( 0.000,  0.006, 0.041, 0.036),  # raised shield-like center peak
            ( 0.024, -0.002, 0.033, 0.032),
            ( 0.052,  0.001, 0.026, 0.026),
            ( 0.088,  0.011, 0.023, 0.022),
            ( 0.118,  0.016, 0.028, 0.025),
            ( 0.138,  0.008, 0.026, 0.023),
        ]
        rings = []
        for x, yc, hy, hz in stations:
            ch = 0.68  # octagon chamfer factor
            rings.append([
                Vector((x, yc + hy,      hz * ch)),
                Vector((x, yc + hy * ch, hz)),
                Vector((x, yc - hy * ch, hz)),
                Vector((x, yc - hy,      hz * ch)),
                Vector((x, yc - hy,     -hz * ch)),
                Vector((x, yc - hy * ch,-hz)),
                Vector((x, yc + hy * ch,-hz)),
                Vector((x, yc + hy,     -hz * ch)),
            ])
        add_loft(
            bm, uv, rings,
            cap_start=IDX["wood_guard_dark"],
            cap_end=IDX["wood_guard_light"],
            face_fn=lambda r, i, n, f: (
                IDX["wood_guard_light"] if i in (0, 1, 7) else (
                    IDX["wood_guard_dark"] if i in (3, 4, 5) else IDX["wood_guard_mid"]
                )
            ),
        )

        # Two carved wooden dowel pegs holding the wooden crossguard onto the tang
        for zsign in (1.0, -1.0):
            peg_r = 0.008
            r0 = ellipse_ring(0.0, peg_r, peg_r, 6)
            pr0 = [Vector((p.x, p.z + 0.004, zsign * 0.034)) for p in r0]
            pr1 = [Vector((p.x, p.z + 0.004, zsign * 0.041)) for p in r0]
            add_loft(bm, uv, [pr0, pr1],
                     cap_start=IDX["wood_guard_dark"],
                     cap_end=IDX["wood_peg"],
                     ring_swatches=[IDX["wood_peg"]])

        objs.append(new_bm_obj("Crossguard", bm, mat, col))

    elif lod == 1:
        stations = [
            (-0.138,  0.008, 0.026, 0.023),
            (-0.088,  0.011, 0.023, 0.022),
            (-0.030, -0.001, 0.031, 0.030),
            ( 0.000,  0.006, 0.040, 0.035),
            ( 0.030, -0.001, 0.031, 0.030),
            ( 0.088,  0.011, 0.023, 0.022),
            ( 0.138,  0.008, 0.026, 0.023),
        ]
        rings = []
        for x, yc, hy, hz in stations:
            ch = 0.72
            rings.append([
                Vector((x, yc + hy,      hz * ch)),
                Vector((x, yc + hy * ch, hz)),
                Vector((x, yc - hy * ch, hz)),
                Vector((x, yc - hy,      hz * ch)),
                Vector((x, yc - hy,     -hz * ch)),
                Vector((x, yc + hy,     -hz * ch)),
            ])
        add_loft(
            bm, uv, rings,
            cap_start=IDX["wood_guard_dark"],
            cap_end=IDX["wood_guard_light"],
            face_fn=lambda r, i, n, f: IDX["wood_guard_light"] if i in (0, 1) else (
                IDX["wood_guard_dark"] if i in (3, 4) else IDX["wood_guard_mid"]
            ),
        )
        objs.append(new_bm_obj("Crossguard_LOD1", bm, mat, col))

    else:  # lod == 2
        stations = [
            (-0.138,  0.010, 0.025, 0.023),
            ( 0.000,  0.004, 0.037, 0.033),
            ( 0.138,  0.010, 0.025, 0.023),
        ]
        rings = [
            [
                Vector((x, yc + hy,  hz)),
                Vector((x, yc - hy,  hz)),
                Vector((x, yc - hy, -hz)),
                Vector((x, yc + hy, -hz)),
            ]
            for x, yc, hy, hz in stations
        ]
        add_loft(
            bm, uv, rings,
            cap_start=IDX["wood_guard_dark"],
            cap_end=IDX["wood_guard_light"],
            face_fn=lambda r, i, n, f: IDX["wood_guard_light"] if i == 0 else (
                IDX["wood_guard_dark"] if i == 2 else IDX["wood_guard_mid"]
            ),
        )
        objs.append(new_bm_obj("Crossguard_LOD2", bm, mat, col))

    return objs


def build_grip_and_pommel(lod: int, mat: bpy.types.Material, col: bpy.types.Collection) -> list[bpy.types.Object]:
    objs = []

    # ---- Upper & lower wooden collar rings ----
    if lod == 0:
        for name, y0, y1, r_out, r_in in [
            ("UpperCollar", -0.056, -0.028, 0.030, 0.027),
            ("LowerCollar", -0.268, -0.244, 0.030, 0.027),
        ]:
            bm = bmesh.new()
            uv = bm.loops.layers.uv.new("UVMap")
            rings = [
                ellipse_ring(y0, r_in, r_in * 0.90, 10),
                ellipse_ring((y0 + y1) * 0.5, r_out, r_out * 0.90, 10),
                ellipse_ring(y1, r_in, r_in * 0.90, 10),
            ]
            add_loft(bm, uv, rings, cap_start=IDX["wood_collar_dark"], cap_end=IDX["wood_collar_dark"],
                     face_fn=lambda r, i, n, f: IDX["wood_guard_mid"] if i in (0, 1, 8, 9) else IDX["wood_collar_dark"])
            objs.append(new_bm_obj(name, bm, mat, col))

    # ---- Leather-wrapped grip ----
    bm_g = bmesh.new()
    uv_g = bm_g.loops.layers.uv.new("UVMap")
    if lod == 0:
        # Solid inner core cylinder (hidden under wraps, prevents any gaps)
        core_rings = [
            ellipse_ring(-0.260, 0.0235, 0.0215, 8),
            ellipse_ring(-0.042, 0.0245, 0.0225, 8),
        ]
        add_loft(bm_g, uv_g, core_rings, cap_start=IDX["leather_dark"], cap_end=IDX["leather_dark"],
                 ring_swatches=[IDX["leather_dark"]])

        # 9 distinct overlapping diagonal leather wrap bands for crisp readable texture!
        n_bands = 9
        y_start, y_end = -0.246, -0.054
        band_h = (y_end - y_start) / n_bands
        for b in range(n_bands):
            ya = y_start + b * band_h
            yb = ya + band_h * 0.92
            ym = (ya + yb) * 0.5
            # Slight barrel swell in the middle of the grip
            t = (b + 0.5) / n_bands
            swell = 1.0 + 0.10 * math.sin(t * math.pi)
            rx = 0.0265 * swell
            rz = 0.0238 * swell
            tilt = 0.14 if b % 2 == 0 else 0.14
            sw_main = IDX["leather_mid"] if b % 2 == 0 else IDX["leather_light"]
            sw_edge = IDX["leather_dark"]
            r_rings = [
                ellipse_ring(ya, rx * 0.92, rz * 0.92, 8, tilt_angle=tilt),
                ellipse_ring(ym, rx * 1.06, rz * 1.06, 8, tilt_angle=tilt),
                ellipse_ring(yb, rx * 0.92, rz * 0.92, 8, tilt_angle=tilt),
            ]
            add_loft(bm_g, uv_g, r_rings, cap_start=sw_edge, cap_end=sw_edge,
                     face_fn=lambda r, i, n, f, sm=sw_main, se=sw_edge: sm if r == 0 else se)

        # Raised mid-grip leather binding cord
        cr = [
            ellipse_ring(-0.156, 0.0295, 0.0265, 8),
            ellipse_ring(-0.150, 0.0320, 0.0285, 8),
            ellipse_ring(-0.144, 0.0295, 0.0265, 8),
        ]
        add_loft(bm_g, uv_g, cr, cap_start=IDX["leather_dark"], cap_end=IDX["leather_dark"],
                 face_fn=lambda r, i, n, f: IDX["leather_cord"])
        objs.append(new_bm_obj("LeatherGrip", bm_g, mat, col))

    elif lod == 1:
        # 5 thicker leather wrap ribs merged into one ribbed grip
        segs = 8
        y_pts = [
            (-0.260, 0.028, IDX["wood_collar_dark"]),
            (-0.242, 0.025, IDX["leather_dark"]),
            (-0.220, 0.029, IDX["leather_mid"]),
            (-0.195, 0.025, IDX["leather_dark"]),
            (-0.172, 0.030, IDX["leather_light"]),
            (-0.150, 0.026, IDX["leather_cord"]),
            (-0.128, 0.030, IDX["leather_light"]),
            (-0.105, 0.025, IDX["leather_dark"]),
            (-0.080, 0.029, IDX["leather_mid"]),
            (-0.056, 0.025, IDX["leather_dark"]),
            (-0.032, 0.029, IDX["wood_collar_dark"]),
        ]
        rings = [ellipse_ring(y, r, r * 0.90, segs, tilt_angle=0.10 if 0 < idx < len(y_pts) - 1 else 0.0)
                 for idx, (y, r, _) in enumerate(y_pts)]
        sws = [s for _, _, s in y_pts[:-1]]
        add_loft(bm_g, uv_g, rings, cap_start=IDX["wood_collar_dark"], cap_end=IDX["wood_collar_dark"],
                 ring_swatches=sws)
        objs.append(new_bm_obj("LeatherGrip_LOD1", bm_g, mat, col))

    else:  # lod == 2
        rings = [
            ellipse_ring(-0.265, 0.026, 0.024, 6),
            ellipse_ring(-0.030, 0.027, 0.025, 6),
        ]
        add_loft(bm_g, uv_g, rings, cap_start=IDX["leather_dark"], cap_end=IDX["leather_dark"],
                 face_fn=lambda r, i, n, f: IDX["leather_mid"] if i in (0, 1, 5) else IDX["leather_dark"])
        objs.append(new_bm_obj("LeatherGrip_LOD2", bm_g, mat, col))

    # ---- Faceted carved wooden pommel (diamond/octagonal bipyramid, matching reference!) ----
    bm_p = bmesh.new()
    uv_p = bm_p.loops.layers.uv.new("UVMap")
    if lod == 0:
        rings = [
            ellipse_ring(-0.265, 0.025, 0.022, 8, phase=math.pi / 8),
            ellipse_ring(-0.292, 0.044, 0.034, 8, phase=math.pi / 8),
            ellipse_ring(-0.312, 0.047, 0.035, 8, phase=math.pi / 8),
            ellipse_ring(-0.336, 0.034, 0.026, 8, phase=math.pi / 8),
        ]
        v_rings = add_loft(
            bm_p, uv_p, rings,
            cap_end=IDX["wood_guard_dark"],
            face_fn=lambda r, i, n, f: (
                IDX["wood_pommel_accent"] if (r == 1 and i in (0, 1, 7)) else (
                    IDX["wood_guard_light"] if i in (0, 1, 7) else (
                        IDX["wood_guard_dark"] if i in (3, 4, 5) else IDX["wood_guard_mid"]
                    )
                )
            ),
        )
        add_point_cap(
            bm_p, uv_p, v_rings[0], Vector((0.0, -0.358, 0.0)),
            lambda i, n: IDX["wood_pommel_accent"] if i in (0, 1, 7) else IDX["wood_guard_dark"],
            reverse=True,
        )
        # Small dowel end cap button
        add_point_cap(
            bm_p, uv_p, v_rings[-1], Vector((0.0, -0.358, 0.0)),
            lambda i, n: IDX["wood_peg"],
            reverse=False,
        )
        # Clean up: v_rings[0] is near collar (-0.265), v_rings[-1] is outer (-0.336)
        # Wait: let's keep only the outer cap on v_rings[-1] and cap v_rings[0] flat on collar!
        bmesh.ops.delete(bm_p, geom=[], context="VERTS")
        # Rebuild cleanly without duplicate cap:
        bm_p.clear()
        uv_p = bm_p.loops.layers.uv.new("UVMap")
        rings = [
            ellipse_ring(-0.338, 0.030, 0.023, 8, phase=math.pi / 8),  # outer shoulder (0)
            ellipse_ring(-0.312, 0.047, 0.035, 8, phase=math.pi / 8),  # widest ridge (1)
            ellipse_ring(-0.288, 0.043, 0.033, 8, phase=math.pi / 8),  # upper ridge (2)
            ellipse_ring(-0.264, 0.025, 0.022, 8, phase=math.pi / 8),  # collar neck (3)
        ]
        v_rings = add_loft(
            bm_p, uv_p, rings,
            cap_end=IDX["wood_guard_dark"],
            face_fn=lambda r, i, n, f: (
                IDX["wood_pommel_accent"] if (r == 0 and i in (0, 1, 7)) else (
                    IDX["wood_guard_light"] if i in (0, 1, 7) else (
                        IDX["wood_guard_dark"] if i in (3, 4, 5) else IDX["wood_guard_mid"]
                    )
                )
            ),
        )
        add_point_cap(
            bm_p, uv_p, v_rings[0], Vector((0.0, -0.358, 0.0)),
            lambda i, n: IDX["wood_pommel_accent"] if i in (0, 1, 7) else (
                IDX["wood_guard_mid"] if i in (2, 6) else IDX["wood_guard_dark"]
            ),
            reverse=True,
        )
        objs.append(new_bm_obj("Pommel", bm_p, mat, col))

    elif lod == 1:
        rings = [
            ellipse_ring(-0.335, 0.029, 0.022, 6, phase=math.pi / 6),
            ellipse_ring(-0.305, 0.047, 0.034, 6, phase=math.pi / 6),
            ellipse_ring(-0.252, 0.028, 0.024, 6, phase=math.pi / 6),
        ]
        v_rings = add_loft(
            bm_p, uv_p, rings,
            cap_end=IDX["wood_guard_dark"],
            face_fn=lambda r, i, n, f: IDX["wood_pommel_accent"] if (r == 0 and i in (0, 5)) else (
                IDX["wood_guard_light"] if i in (0, 5) else IDX["wood_guard_dark"]
            ),
        )
        add_point_cap(
            bm_p, uv_p, v_rings[0], Vector((0.0, -0.358, 0.0)),
            lambda i, n: IDX["wood_pommel_accent"] if i in (0, 5) else IDX["wood_guard_dark"],
            reverse=True,
        )
        objs.append(new_bm_obj("Pommel_LOD1", bm_p, mat, col))

    else:  # lod == 2
        rings = [
            ellipse_ring(-0.308, 0.046, 0.034, 4, phase=math.pi / 4),
        ]
        vr = [bm_p.verts.new(p) for p in rings[0]]
        add_point_cap(bm_p, uv_p, vr, Vector((0.0, -0.356, 0.0)),
                      lambda i, n: IDX["wood_pommel_accent"] if i in (0, 3) else IDX["wood_guard_dark"],
                      reverse=True)
        add_point_cap(bm_p, uv_p, vr, Vector((0.0, -0.242, 0.0)),
                      lambda i, n: IDX["wood_guard_light"] if i in (0, 3) else IDX["wood_guard_dark"],
                      reverse=False)
        objs.append(new_bm_obj("Pommel_LOD2", bm_p, mat, col))

    return objs


def build_sword_lod(lod: int, mat: bpy.types.Material, col: bpy.types.Collection, xform: Matrix) -> list[bpy.types.Object]:
    objs = []
    objs.extend(build_blade(lod, mat, col))
    objs.extend(build_crossguard(lod, mat, col))
    objs.extend(build_grip_and_pommel(lod, mat, col))
    for o in objs:
        o.data.transform(xform)
    return objs


# ------------------------------------------------------------------ reference frame extraction

def measure_g1_frame(ref_mesh: bpy.types.Object) -> tuple[Matrix, Vector]:
    """Compute world-space transform placing our local sword into g1's exact grip/axis."""
    verts_w = [ref_mesh.matrix_world @ v.co for v in ref_mesh.data.vertices]
    pom_vs = [v for v in verts_w if v.y > -0.06]
    tip_vs = [v for v in verts_w if v.y < -1.30]
    guard_vs = [v for v in verts_w if -0.47 < v.y < -0.36]

    pom_ctr = sum(pom_vs, Vector()) / len(pom_vs)
    tip_ctr = sum(tip_vs, Vector()) / len(tip_vs)
    guard_ctr = sum(guard_vs, Vector()) / len(guard_vs)

    axis = (tip_ctr - pom_ctr).normalized()

    d_max = -1.0
    best_pair = None
    for i, a in enumerate(guard_vs):
        for b in guard_vs[i + 1:]:
            d = (b - a).length
            if d > d_max:
                d_max = d
                best_pair = (a, b)
    edge_dir = best_pair[1] - best_pair[0]
    edge_dir = (edge_dir - axis * edge_dir.dot(axis)).normalized()
    if edge_dir.x < 0:
        edge_dir = -edge_dir
    flat_dir = axis.cross(edge_dir).normalized()

    # Local X -> edge_dir, Local Y -> axis, Local Z -> flat_dir
    rot = Matrix((
        (edge_dir.x, axis.x, flat_dir.x, 0.0),
        (edge_dir.y, axis.y, flat_dir.y, 0.0),
        (edge_dir.z, axis.z, flat_dir.z, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    ))
    # Place sword so the warrior's fist wraps dead-center around the leather grip (-0.15 local Y)
    shift = axis * -0.025
    world_origin = guard_ctr + shift
    return Matrix.Translation(world_origin) @ rot, world_origin


# ------------------------------------------------------------------ join, bind, export

def join_and_bind(objs: list[bpy.types.Object], name: str, arm: bpy.types.Object) -> bpy.types.Object:
    copies = []
    for o in objs:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        copies.append(c)

    bpy.ops.object.select_all(action="DESELECT")
    for c in copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name

    # Transform mesh vertices into armature's local space (centimetres, since arm.scale = 0.01)
    # Keep mesh's own local transform at identity so it inherits arm's scale only once!
    inv_arm = arm.matrix_world.inverted()
    joined.data.transform(inv_arm @ joined.matrix_world)
    joined.parent = arm
    joined.matrix_parent_inverse = Matrix.Identity(4)
    joined.matrix_basis = Matrix.Identity(4)

    # Bind 100% of verts to hand_r with weight 1.0 (exact match to g1)
    vg = joined.vertex_groups.new(name="hand_r")
    vg.add([v.index for v in joined.data.vertices], 1.0, "REPLACE")
    mod = joined.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return joined


def count_tris(obj: bpy.types.Object) -> int:
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def export_fbx(path: pathlib.Path, arm: bpy.types.Object, mesh: bpy.types.Object):
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(
        filepath=str(path),
        use_selection=True,
        apply_scale_options="FBX_SCALE_NONE",
        object_types={"MESH", "ARMATURE"},
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="COPY",
        embed_textures=False,
    )


# ------------------------------------------------------------------ rendering

def setup_render(width=960, height=720, bg=(0.18, 0.20, 0.23, 1.0)):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg_node = nt.nodes.new("ShaderNodeBackground")
    bg_node.inputs["Color"].default_value = bg
    bg_node.inputs["Strength"].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg_node.outputs["Background"], out.inputs["Surface"])


def look_at(obj, target: Vector):
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_lights(center: Vector):
    for obj in [o for o in list(bpy.data.objects) if o.type == "LIGHT"]:
        bpy.data.objects.remove(obj, do_unlink=True)
    specs = [
        ("KeyLight", "SUN", 3.2, (1.0, 0.96, 0.88), center + Vector((2.5, -2.5, 4.0))),
        ("FillLight", "SUN", 1.1, (0.78, 0.88, 1.0), center + Vector((-3.0, -1.5, 2.0))),
        ("RimLight", "SUN", 1.5, (1.0, 0.92, 0.80), center + Vector((-1.0, 3.0, 2.5))),
    ]
    for name, ltype, energy, color, pos in specs:
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = pos
        look_at(lo, center)


def render_view(cam: bpy.types.Object, pos: Vector, target: Vector, lens: float, out_path: pathlib.Path, ortho_scale=None):
    cam.location = pos
    look_at(cam, target)
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    bpy.context.scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def render_suite(prefix: str, mat: bpy.types.Material, world_xform: Matrix, arm: bpy.types.Object):
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    setup_render(960, 720)
    cam_data = bpy.data.cameras.new("RenderCam")
    cam = bpy.data.objects.new("RenderCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    # 1) Render sword alone upright at origin (in clean local coords, rotated upright along Z)
    upright_rot = Matrix.Rotation(math.pi / 2, 4, "X")  # local Y -> world Z
    alone_col = bpy.data.collections.new("TempAlone")
    bpy.context.scene.collection.children.link(alone_col)
    alone_l0 = build_sword_lod(0, mat, alone_col, upright_rot)
    alone_l1 = build_sword_lod(1, mat, alone_col, Matrix.Translation((0.40, 0, 0)) @ upright_rot)
    alone_l2 = build_sword_lod(2, mat, alone_col, Matrix.Translation((0.80, 0, 0)) @ upright_rot)

    # Hide L1/L2 for solo beauty shots
    for o in alone_l1 + alone_l2:
        o.hide_render = True

    ctr_alone = Vector((0.0, 0.0, 0.24))
    add_lights(ctr_alone)
    # Front (flat face) — generous ortho framing so tip & pommel never crop
    render_view(cam, Vector((0.0, -1.8, 0.24)), ctr_alone, 50, RENDER_DIR / f"{prefix}_alone_front.png", ortho_scale=1.55)
    # Side (edge profile)
    render_view(cam, Vector((1.8, 0.0, 0.24)), ctr_alone, 50, RENDER_DIR / f"{prefix}_alone_side.png", ortho_scale=1.55)
    # 3/4 view showing blade bevel, guard peak, leather wraps, pommel
    render_view(cam, Vector((0.95, -1.55, 0.55)), ctr_alone, 46, RENDER_DIR / f"{prefix}_alone_34.png")
    # Close-up on crossguard + leather grip + pommel
    render_view(cam, Vector((0.36, -0.68, -0.02)), Vector((0.0, 0.0, -0.11)), 50, RENDER_DIR / f"{prefix}_alone_grip.png")

    # LOD comparison side by side (LOD0 left, LOD1 middle, LOD2 right)
    for o in alone_l1 + alone_l2:
        o.hide_render = False
    ctr_lods = Vector((0.40, 0.0, 0.24))
    add_lights(ctr_lods)
    render_view(cam, Vector((0.40, -2.1, 0.24)), ctr_lods, 50, RENDER_DIR / f"{prefix}_lods.png", ortho_scale=1.65)

    # Clean up temp alone meshes
    for o in alone_l0 + alone_l1 + alone_l2:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(alone_col)

    # 2) Render sword in the warrior's hand using read-only FBX references
    ref_col = bpy.data.collections.new("TempRefs")
    bpy.context.scene.collection.children.link(ref_col)
    before = set(bpy.data.objects)
    for fbx in [REF_HEAD_FBX, REF_ARMOR_FBX, REF_GLOVES_FBX, REF_PANTS_FBX, REF_BOOTS_FBX]:
        if fbx.exists():
            bpy.ops.import_scene.fbx(filepath=str(fbx))
    ref_objs = [o for o in bpy.data.objects if o not in before]

    # Bind reference palette texture if present and unlink Alpha (alpha=0 is matte, not transparent!)
    if REF_PALETTE_PNG.exists():
        rp = bpy.data.images.load(str(REF_PALETTE_PNG), check_existing=True)
        for o in ref_objs:
            if o.type == "MESH":
                for m in o.data.materials:
                    if m and m.use_nodes:
                        nt = m.node_tree
                        for node in nt.nodes:
                            if node.type == "TEX_IMAGE":
                                node.image = rp
                                node.interpolation = "Closest"
                            elif node.type == "BSDF_PRINCIPLED":
                                alpha_in = node.inputs.get("Alpha")
                                if alpha_in:
                                    for lnk in list(alpha_in.links):
                                        nt.links.remove(lnk)
                                    alpha_in.default_value = 1.0

    hand_col = bpy.data.collections.new("TempHandSword")
    bpy.context.scene.collection.children.link(hand_col)
    hand_sword = build_sword_lod(0, mat, hand_col, world_xform)

    hand_ctr = Vector((-0.72, -0.45, 1.18))
    add_lights(hand_ctr)
    # Full hero 3/4 view (front-right showing warrior holding sword)
    render_view(cam, Vector((-1.95, -2.55, 1.95)), Vector((-0.25, -0.35, 1.05)), 42, RENDER_DIR / f"{prefix}_in_hand_hero.png")
    # Close-up on right hand & grip
    render_view(cam, Vector((-1.30, -0.82, 1.65)), Vector((-0.68, -0.26, 1.15)), 48, RENDER_DIR / f"{prefix}_in_hand_close.png")
    # Game-style top-down oblique view
    render_view(cam, Vector((-1.40, -2.20, 3.10)), Vector((-0.25, -0.35, 1.00)), 45, RENDER_DIR / f"{prefix}_in_hand_topdown.png")

    # Clean up temp ref & hand objects
    for o in ref_objs + hand_sword:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(ref_col)
    bpy.data.collections.remove(hand_col)
    bpy.data.objects.remove(cam, do_unlink=True)


# ------------------------------------------------------------------ main

def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--pass", dest="pass_name", default="pass1")
    return p.parse_args(argv)


def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Import reference weapon FBX read-only to clone its skeleton and measure grip frame
    bpy.ops.import_scene.fbx(filepath=str(REF_WEAPON_FBX))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ref_weapon = next(o for o in bpy.data.objects if o.type == "MESH")
    world_xform, world_origin = measure_g1_frame(ref_weapon)
    # Remove the reference mesh after measuring (keep armature only!)
    bpy.data.objects.remove(ref_weapon, do_unlink=True)

    img = generate_palette(OUT_PALETTE)
    mat = make_material(img)

    # Build named master collections for LOD0, LOD1, LOD2
    cols = {}
    built = {}
    for lod in (0, 1, 2):
        c = bpy.data.collections.new(f"LOD{lod}")
        bpy.context.scene.collection.children.link(c)
        cols[lod] = c
        built[lod] = build_sword_lod(lod, mat, c, world_xform)
        if lod > 0:
            c.hide_viewport = True
            c.hide_render = True

    # Export each LOD as skeletal mesh FBX bound to the exact g1 armature
    limits = {0: 1200, 1: 500, 2: 100}
    out_names = {
        0: "warrior_male_weapon_g0.fbx",
        1: "warrior_male_weapon_g0_lod1.fbx",
        2: "warrior_male_weapon_g0_lod2.fbx",
    }
    print("\n=== BUILD REPORT ===")
    for lod in (0, 1, 2):
        mesh_name = f"warrior_male_weapon_g0" if lod == 0 else f"warrior_male_weapon_g0_lod{lod}"
        joined = join_and_bind(built[lod], mesh_name, arm)
        tris = count_tris(joined)
        verts = len(joined.data.vertices)
        unweighted = sum(1 for v in joined.data.vertices if not v.groups)
        out_path = HERE / out_names[lod]
        export_fbx(out_path, arm, joined)
        status = "OK" if tris <= limits[lod] and unweighted == 0 else "OVER/FAIL"
        print(f"LOD{lod}: {out_names[lod]} | tris={tris}/{limits[lod]} | verts={verts} | unweighted={unweighted} | mats={len(joined.data.materials)} | {status}")
        bpy.data.objects.remove(joined, do_unlink=True)

    # Save master .blend
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"Saved master blend: {OUT_BLEND}")
    print(f"Saved palette:      {OUT_PALETTE}")

    # Render verification shots
    render_suite(args.pass_name, mat, world_xform, arm)
    print(f"Renders written to: {RENDER_DIR} (prefix={args.pass_name})")


if __name__ == "__main__":
    main()
