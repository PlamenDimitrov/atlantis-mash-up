r"""Builds the complete Rifle G1 head item (face, beard, braids, helm and neck collar in one mesh):
  - game/characters/rifle/gear/rifle_male_head_g1_hq.fbx       (LOD0, <= 6,000 triangles)
  - game/characters/rifle/gear/rifle_male_head_g1_hq_lod2.fbx  (hand-built LOD2, ~240 triangles)

Run from the repository root:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python game/unreal_export/build_rifle_head_g1_hq.py -- rifle
"""
import math
import os
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_gear as g

ROOT = Path(__file__).resolve().parents[2]
GEAR_DIR = ROOT / "game" / "characters" / "rifle" / "gear"

LOD0_MAX_TRIS = 6000
LOD2_TARGET_TRIS = 240


def make_colored_mesh(name, verts_mm, faces, face_colors, smooth=False):
    """Creates a mesh from millimeter coordinates with per-face palette color indices."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(Vector(v) / 1000.0) for v in verts_mm], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = smooth
    uv_layer = mesh.uv_layers.new(name="UVMap")
    n_pal = len(g.base.PALETTE)
    for poly_idx, poly in enumerate(mesh.polygons):
        c_idx = g.colour(face_colors[poly_idx]) if isinstance(face_colors[poly_idx], str) else face_colors[poly_idx]
        u_coord = (c_idx + 0.5) / n_pal
        for loop_idx in poly.loop_indices:
            uv_layer.data[loop_idx].uv = (u_coord, 0.5)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def join_precolored(objects, name, arm):
    """Joins objects that already have UVMap assigned to palette swatches into one single-material skeletal mesh."""
    g.base.write_palette()
    copies = []
    for obj in objects:
        c = obj.copy()
        c.data = obj.data.copy()
        bpy.context.collection.objects.link(c)
        copies.append(c)
    bpy.ops.object.select_all(action="DESELECT")
    for c in copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    mesh_obj = bpy.context.active_object
    mesh_obj.name = name

    mat = bpy.data.materials.get("M_rifle_male_gear")
    if mat is None:
        mat = bpy.data.materials.new("M_rifle_male_gear")
        mat.use_nodes = True
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(g.base.PALETTE_PATH)
        tex.interpolation = "Closest"
        mat.node_tree.nodes.active = tex
        mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    mesh_obj.data.materials.clear()
    mesh_obj.data.materials.append(mat)
    for poly in mesh_obj.data.polygons:
        poly.material_index = 0
    g.base.attach(mesh_obj, arm)
    return mesh_obj


def add_tube(parts, name, path_mm, color, sides=8, smooth=False, cap_start=True, cap_end=True, scale_y=1.0):
    """Sweeps a tube along a list of (x, y, z, r) or (x, y, z, rx, ry) points in mm."""
    verts = []
    rings = len(path_mm)
    prev_u = None
    for i, item in enumerate(path_mm):
        p = Vector(item[:3])
        r1 = item[3]
        r2 = item[4] if len(item) > 4 else r1 * scale_y
        p_prev = Vector(path_mm[max(0, i - 1)][:3])
        p_next = Vector(path_mm[min(rings - 1, i + 1)][:3])
        tan = p_next - p_prev
        if tan.length < 1e-5:
            tan = Vector((0, 0, 1))
        else:
            tan.normalize()
        if prev_u is None:
            ref = Vector((1, 0, 0)) if abs(tan.x) < 0.85 else Vector((0, 1, 0))
            u = (ref - tan * ref.dot(tan)).normalized()
        else:
            u = prev_u - tan * prev_u.dot(tan)
            if u.length < 1e-5:
                u = tan.orthogonal().normalized()
            else:
                u.normalize()
        prev_u = u
        v = tan.cross(u).normalized()
        for s in range(sides):
            ang = math.tau * s / sides
            verts.append(p + u * (r1 * math.cos(ang)) + v * (r2 * math.sin(ang)))
    faces = []
    for r in range(rings - 1):
        for s in range(sides):
            sn = (s + 1) % sides
            faces.append((r * sides + s, r * sides + sn, (r + 1) * sides + sn, (r + 1) * sides + s))
    if cap_start and rings >= 2:
        faces.append(tuple(reversed(range(sides))))
    if cap_end and rings >= 2:
        base = (rings - 1) * sides
        faces.append(tuple(base + s for s in range(sides)))
    colors = [color] * len(faces)
    parts.append(make_colored_mesh(name, verts, faces, colors, smooth=smooth))


def add_ellipsoid(parts, name, center_mm, radii_mm, color, segs=12, rings=8, rot_deg=(0, 0, 0),
                  smooth=False, front_only=False):
    """Builds a controlled-resolution ellipsoid in mm (optionally front hemisphere only to avoid hidden faces)."""
    cx, cy, cz = center_mm
    rx, ry, rz = radii_mm
    rot = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    verts = []
    faces = []

    if front_only:
        # Only front hemisphere (-Y): phi from -pi/2 to +pi/2 across X, theta from 0 (pole -Y) to pi/2 (equator)
        n_rings = max(3, rings // 2)
        verts.append(Vector((cx, cy, cz)) + rot @ Vector((0, -ry, 0)))
        for r in range(1, n_rings + 1):
            th = (math.pi * 0.55) * r / n_rings
            sin_t, cos_t = math.sin(th), math.cos(th)
            for s in range(segs):
                ang = math.tau * s / segs
                local = Vector((rx * sin_t * math.cos(ang), -ry * cos_t, rz * sin_t * math.sin(ang)))
                verts.append(Vector((cx, cy, cz)) + rot @ local)
        for s in range(segs):
            sn = (s + 1) % segs
            faces.append((0, 1 + sn, 1 + s))
        for r in range(n_rings - 1):
            b0 = 1 + r * segs
            b1 = 1 + (r + 1) * segs
            for s in range(segs):
                sn = (s + 1) % segs
                faces.append((b0 + s, b0 + sn, b1 + sn, b1 + s))
    else:
        verts.append(Vector((cx, cy, cz)) + rot @ Vector((0, 0, -rz)))
        for r in range(1, rings):
            th = math.pi * r / rings
            sin_t, cos_t = math.sin(th), -math.cos(th)
            for s in range(segs):
                ang = math.tau * s / segs
                local = Vector((rx * sin_t * math.cos(ang), ry * sin_t * math.sin(ang), rz * cos_t))
                verts.append(Vector((cx, cy, cz)) + rot @ local)
        top_idx = len(verts)
        verts.append(Vector((cx, cy, cz)) + rot @ Vector((0, 0, rz)))
        for s in range(segs):
            sn = (s + 1) % segs
            faces.append((0, 1 + sn, 1 + s))
        for r in range(rings - 2):
            b0 = 1 + r * segs
            b1 = 1 + (r + 1) * segs
            for s in range(segs):
                sn = (s + 1) % segs
                faces.append((b0 + s, b0 + sn, b1 + sn, b1 + s))
        b_last = 1 + (rings - 2) * segs
        for s in range(segs):
            sn = (s + 1) % segs
            faces.append((b_last + s, b_last + sn, top_idx))

    parts.append(make_colored_mesh(name, verts, faces, [color] * len(faces), smooth=smooth))


def add_extruded_poly(parts, name, front_pts_mm, back_offset_mm, front_color, rim_color=None,
                      bevel_inset=0.0, bevel_push_mm=(0, 0, 0), close_back=True, smooth=False):
    """Builds a solid faceted plate from an ordered 3D polygon outline in mm, with optional raised beveled face."""
    n = len(front_pts_mm)
    front = [Vector(p) for p in front_pts_mm]
    back = [p + Vector(back_offset_mm) for p in front]
    rim_c = rim_color or front_color
    verts = []
    faces = []
    colors = []

    if bevel_inset > 0.0:
        center = sum(front, Vector()) / n
        push = Vector(bevel_push_mm)
        inner = [center.lerp(p, 1.0 - bevel_inset) + push for p in front]
        verts.extend(back)    # 0..n-1
        verts.extend(front)   # n..2n-1
        verts.extend(inner)   # 2n..3n-1
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
            colors.append(rim_c)
            faces.append((n + i, n + j, 2 * n + j, 2 * n + i))
            colors.append(rim_c)
        faces.append(tuple(2 * n + i for i in range(n)))
        colors.append(front_color)
        if close_back:
            faces.append(tuple(reversed(range(n))))
            colors.append(rim_c)
    else:
        verts.extend(back)
        verts.extend(front)
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
            colors.append(rim_c)
        faces.append(tuple(n + i for i in range(n)))
        colors.append(front_color)
        if close_back:
            faces.append(tuple(reversed(range(n))))
            colors.append(rim_c)

    parts.append(make_colored_mesh(name, verts, faces, colors, smooth=smooth))


def build_lod0():
    """Builds all parts of the complete Rifle G1 head at LOD0 (<= 6,000 triangles)."""
    parts = []

    # ------------------------------------------------------------------
    # 1. NECK & BOTTOM NECK COLLAR PLATE (overlaps Armor_G1 by ~1.6 cm)
    # Note: refit translates bone="head" by y += +16.2 mm, so y = -16 mm here
    # lands at world y = +0.2 mm (centered directly on Armor_G1's collar!).
    # Armor_G1 collar top is at z = 1450 mm (HQ) / 1460 mm (base), rx=64..67, ry=60..61.
    # ------------------------------------------------------------------
    n_seg = 16
    # Armored neck collar plate (gorget) from z = 1434 mm up to z = 1474 mm
    collar_rows = [
        # (z_base, rx, ry, y_c, front_dip)
        (1434, 82, 70, -16, 6),   # inner bottom tuck inside Armor_G1 doublet slope
        (1434, 90, 76, -16, 7),   # lower gold rim bottom
        (1443, 91, 77, -16, 7),   # lower gold rim top
        (1445, 88, 74, -16, 6),   # teal plate bottom
        (1466, 76, 66, -15, 3),   # teal plate top
        (1468, 78, 68, -15, 3),   # upper gold rim bottom
        (1475, 74, 65, -15, 2),   # upper gold rim top
    ]
    c_verts = []
    for z_b, rx, ry, yc, dip in collar_rows:
        for i in range(n_seg):
            ang = math.tau * i / n_seg  # 0 = +X, -pi/2 (3*n_seg/4) = -Y (front)
            frontness = max(0.0, -math.sin(ang))
            c_verts.append((rx * math.cos(ang), yc + ry * math.sin(ang), z_b - dip * (frontness ** 1.6)))
    c_faces = []
    c_cols = []
    band_tones = [
        "gold",       # bottom tuck
        "gold",       # lower gold rim
        "gold",       # step into teal
        None,         # weathered teal plates
        "gold",       # step out to upper gold rim
        "gold",       # upper gold rim
    ]
    collar_weathered = ["teal", "teal_dark", "teal", "steel", "teal_dark", "teal", "teal", "teal_dark",
                        "teal", "teal_dark", "steel", "teal", "teal_dark", "teal", "teal", "teal_dark"]
    for r in range(len(collar_rows) - 1):
        for i in range(n_seg):
            j = (i + 1) % n_seg
            c_faces.append((r * n_seg + i, r * n_seg + j, (r + 1) * n_seg + j, (r + 1) * n_seg + i))
            tone = band_tones[r] if band_tones[r] is not None else collar_weathered[i % len(collar_weathered)]
            c_cols.append(tone)
    parts.append(make_colored_mesh("NeckCollarPlate", c_verts, c_faces, c_cols, smooth=False))

    # Visible upper skin neck rising from inside the collar plate (z=1470) to jaw/ear base (z=1565)
    neck_rows = [
        (1470, 71, 62, -14),
        (1515, 76, 68, -10),
        (1562, 86, 78, -4),
    ]
    nk_verts = []
    for z_b, rx, ry, yc in neck_rows:
        for i in range(n_seg):
            ang = math.tau * i / n_seg
            nk_verts.append((rx * math.cos(ang), yc + ry * math.sin(ang), z_b))
    nk_faces = []
    for r in range(len(neck_rows) - 1):
        for i in range(n_seg):
            j = (i + 1) % n_seg
            nk_faces.append((r * n_seg + i, r * n_seg + j, (r + 1) * n_seg + j, (r + 1) * n_seg + i))
    parts.append(make_colored_mesh("NeckSkin", nk_verts, nk_faces, ["skin"] * len(nk_faces), smooth=True))

    # ------------------------------------------------------------------
    # 2. OPEN FACE MASK (NO hidden upper skull or back head!)
    # Covers only the open front face & ear-side walls (z = 1520..1662)
    # ------------------------------------------------------------------
    face_cols_angles = [math.radians(a) for a in (-104, -84, -64, -44, -26, -12, 0, 12, 26, 44, 64, 84, 104)]
    # angle = 0 is front (-Y), +-90 is +-X (ears at x=+-106, y=0)
    face_z_rows = [
        # (z, width_x, depth_y, y_center, cheek_bulge, socket_recess)
        (1522,  92,  98, -4, 0.0, 0.0),
        (1555, 104, 110, -2, 4.0, 0.0),
        (1584, 110, 114,  0, 7.0, 0.0),
        (1606, 109, 112,  0, 3.0, 4.0),
        (1624, 108, 111,  0, 0.0, 6.0),
        (1646, 107, 113,  2, 0.0, 1.5),
        (1664, 103, 108,  4, 0.0, 0.0),
    ]
    f_verts = []
    nc = len(face_cols_angles)
    for z_f, wx, dy, yc, cheek, sock in face_z_rows:
        for a in face_cols_angles:
            sx = math.sin(a)
            cy_f = -math.cos(a)  # -1 at front (a=0), 0 at side (a=+-90)
            # Subtle cheekbone fullness around |a| ~ 35..55 deg, and eye socket recess around |a| ~ 22..38 deg
            deg = abs(math.degrees(a))
            c_boost = cheek * math.exp(-((deg - 42.0) / 18.0) ** 2)
            s_dip = sock * math.exp(-((deg - 26.0) / 14.0) ** 2)
            r_scale_x = wx + c_boost * 0.7
            r_scale_y = dy + c_boost - s_dip
            f_verts.append((r_scale_x * sx, yc + r_scale_y * cy_f, z_f))
    f_faces = []
    for r in range(len(face_z_rows) - 1):
        for c in range(nc - 1):
            # Flip winding so normals point outward (-Y / +-X)
            i0 = r * nc + c
            i1 = r * nc + c + 1
            i2 = (r + 1) * nc + c + 1
            i3 = (r + 1) * nc + c
            f_faces.append((i0, i3, i2, i1))
    parts.append(make_colored_mesh("OpenFace", f_verts, f_faces, ["skin"] * len(f_faces), smooth=True))

    # Nose (matches current Rifle dwarf nose at (0, -126, 1585), size ~(31, 33, 34))
    add_ellipsoid(parts, "NoseMain", (0, -126, 1584), (29, 32, 31), "skin", segs=12, rings=8,
                  rot_deg=(-8, 0, 0), smooth=True, front_only=False)
    add_tube(parts, "NoseBridge", [(0, -113, 1618, 13, 11), (0, -124, 1596, 18, 15)], "skin", sides=8, smooth=True)
    for sign in (-1, 1):
        add_ellipsoid(parts, f"Nostril_{sign}", (sign * 20, -119, 1574), (12, 13, 11), "skin",
                      segs=8, rings=6, smooth=True)

    # Eyes, Irises & Fierce Dwarf Eyebrows (exact current positions: x=+-44, y=-107, z=1618)
    for sign in (-1, 1):
        add_ellipsoid(parts, f"EyeWhite_{sign}", (sign * 43, -106, 1618), (25, 13, 17), "eye_white",
                      segs=12, rings=8, rot_deg=(0, -sign * 9, 0), smooth=True, front_only=True)
        add_ellipsoid(parts, f"Iris_{sign}", (sign * 40, -116, 1617), (13.5, 5.5, 13.5), "iris",
                      segs=10, rings=6, smooth=True, front_only=True)
        # Angular low-poly furrowed eyebrow (dark brown g0_trim, matching reference sheet)
        add_tube(parts, f"Eyebrow_{sign}", [
            (sign * 11, -121, 1629, 6.5, 5.5),
            (sign * 34, -124, 1638, 11.5, 8.5),
            (sign * 61, -115, 1644, 10.5, 8.0),
            (sign * 83, -100, 1639, 5.0, 4.5),
        ], "g0_trim", sides=6, smooth=False)

    # Ears (exact current Rifle dwarf ear positions: x=+-111, y=0, z=1600, open inside the helm's ear arch!)
    for sign in (-1, 1):
        add_ellipsoid(parts, f"EarBase_{sign}", (sign * 109, 1, 1600), (16, 25, 36), "skin",
                      segs=10, rings=8, rot_deg=(0, sign * 8, -sign * 5), smooth=True)
        add_ellipsoid(parts, f"EarConcha_{sign}", (sign * 116, -1, 1601), (8, 14, 21), "g0_leather",
                      segs=8, rings=6, smooth=False)
        add_tube(parts, f"EarHelix_{sign}", [
            (sign * 114, -15, 1616, 6.5),
            (sign * 116, -4, 1631, 7.0),
            (sign * 117, 15, 1621, 7.0),
            (sign * 116, 18, 1592, 6.5),
            (sign * 113, 4, 1569, 7.5),
        ], "skin", sides=6, smooth=True)

    # ------------------------------------------------------------------
    # 3. MOUSTACHE, LOWER LIP, FACETED DWARF BEARD & TWO BRAIDS WITH GOLD RINGS
    # Kept from the current dwarf head (beard tip z=1302, braids & gold rings at x=+-74, z=1341..1361)
    # ------------------------------------------------------------------
    # Subtle lower lip & dark mouth shadow tucked cleanly under the moustache part
    add_ellipsoid(parts, "LowerLip", (0, -129, 1528), (18, 10, 6.5), "skin", segs=8, rings=6, smooth=False, front_only=True)
    add_ellipsoid(parts, "MouthCrease", (0, -127, 1535), (22, 9, 5.0), "iris", segs=8, rings=6, smooth=False, front_only=True)

    # Proud sweeping handlebar/walrus moustache (faceted low-poly tubes)
    for sign in (-1, 1):
        add_tube(parts, f"MoustacheMain_{sign}", [
            (sign * 2,  -138, 1556, 15, 13),
            (sign * 26, -147, 1556, 21, 17),
            (sign * 56, -139, 1543, 20, 16),
            (sign * 79, -125, 1520, 12, 10),
            (sign * 90, -114, 1500, 3.5, 3.5),
        ], "beard", sides=7, smooth=False)
        add_tube(parts, f"MoustacheUpper_{sign}", [
            (sign * 6,  -142, 1562, 10, 8),
            (sign * 34, -150, 1557, 12, 9),
            (sign * 64, -141, 1539, 10, 8),
            (sign * 85, -122, 1511, 3, 3),
        ], "leather", sides=6, smooth=False)

    # Main faceted dwarf beard volume (matching current head's z=1302..1562, half-width 114 mm)
    beard_rows = [
        # (z, y_c, rx, ry)
        (1302, -125,   4,  4),
        (1348, -121,  36, 27),
        (1408, -104,  74, 52),
        (1472,  -82, 106, 74),
        (1522,  -70, 113, 76),
        (1558,  -62,  98, 64),
    ]
    b_seg = 12
    b_verts = []
    for z_b, yc, rx, ry in beard_rows:
        for i in range(b_seg):
            ang = math.tau * i / b_seg
            # Flatten the back of the beard so it tucks cleanly against the collar/chest without poking inside
            sy = math.sin(ang)
            y_off = ry * sy * (0.55 if sy > 0 else 1.0)
            # Sharpen the front center keel slightly for that chiseled low-poly reference look
            keel = 1.08 if abs(math.cos(ang)) < 0.25 and sy < 0 else 1.0
            b_verts.append((rx * math.cos(ang), yc + y_off * keel, z_b))
    b_faces = []
    b_cols = []
    for r in range(len(beard_rows) - 1):
        for i in range(b_seg):
            j = (i + 1) % b_seg
            b_faces.append((r * b_seg + i, r * b_seg + j, (r + 1) * b_seg + j, (r + 1) * b_seg + i))
            b_cols.append("leather" if (i in (4, 8) and r >= 2) else "beard")
    b_faces.append(tuple(reversed(range(b_seg))))
    b_cols.append("beard")
    b_top = (len(beard_rows) - 1) * b_seg
    b_faces.append(tuple(b_top + i for i in range(b_seg)))
    b_cols.append("beard")
    parts.append(make_colored_mesh("BeardCore", b_verts, b_faces, b_cols, smooth=False))

    # Front sculpted beard locks (layered chevron ridges)
    add_tube(parts, "BeardCenterLock", [
        (0, -135, 1520, 16, 11),
        (0, -143, 1450, 19, 13),
        (0, -138, 1375, 14, 10),
        (0, -127, 1304, 3, 3),
    ], "beard", sides=6, smooth=False)
    for sign in (-1, 1):
        for j, (x0, x1, z_end, col) in enumerate((
            (22, 16, 1332, "leather"),
            (42, 30, 1372, "beard"),
        )):
            add_tube(parts, f"BeardLock_{sign}_{j}", [
                (sign * x0, -132 + j * 5, 1520, 15, 11),
                (sign * (x0 * 0.92), -140 + j * 6, 1452, 16, 11),
                (sign * x1, -135 + j * 7, z_end, 4, 4),
            ], col, sides=6, smooth=False)

        # Two woven dwarf braids + beveled gold rings + beard tuft tails (exact positions of current head!)
        n_links = 7
        for k in range(n_links):
            t = k / (n_links - 1)
            bx = sign * (57 + 17 * t)
            by = -140 - 25 * t
            bz = 1476 - 114 * t
            for side_off, tilt_z, col in ((-1, 24, "beard"), (1, -24, "leather" if k % 2 == 0 else "beard")):
                add_ellipsoid(
                    parts,
                    f"BraidPlait_{sign}_{k}_{side_off}",
                    (bx + side_off * 7.5, by - (1.5 if side_off > 0 else 0.0), bz - side_off * 4.0),
                    (13.5, 12.5, 13.5),
                    col,
                    segs=7,
                    rings=5,
                    rot_deg=(12, side_off * tilt_z, 0),
                    smooth=False,
                )

        # Gold braid ring at (sign*74, -167, 1341..1361)
        rx_b = sign * 74
        add_tube(parts, f"BraidGoldRing_{sign}", [
            (rx_b, -166, 1340, 19, 18),
            (rx_b, -166, 1344, 25, 23),
            (rx_b, -167, 1358, 25, 23),
            (rx_b, -167, 1362, 19, 18),
        ], "gold", sides=10, smooth=False)
        # Tapered beard tuft below the gold ring
        add_tube(parts, f"BraidTail_{sign}", [
            (rx_b, -166, 1343, 17, 16),
            (rx_b, -168, 1324, 21, 19),
            (rx_b, -166, 1302, 3, 3),
        ], "beard", sides=8, smooth=False)

    # ------------------------------------------------------------------
    # 4. DOMED HELM IN WEATHERED TEAL METAL (2-3 teal tones on neighbouring plates!)
    # ------------------------------------------------------------------
    d_seg = 16
    dome_rows = [
        # (z, y_c, rx, ry)
        (1654,  8, 129, 130),
        (1688, 11, 131, 133),
        (1724, 12, 121, 124),
        (1756, 11,  98, 103),
        (1780, 10,  62,  69),
        (1793,  9,  16,  20),
    ]
    d_verts = []
    for z_d, yc, rx, ry in dome_rows:
        for i in range(d_seg):
            ang = math.tau * i / d_seg
            d_verts.append((rx * math.cos(ang), yc + ry * math.sin(ang), z_d))
    d_verts.append((0, 9, 1796))
    apex_idx = len(d_verts) - 1

    # Neighbouring faceted plate tones: teal (main), teal_dark (weathered shadow), steel (weathered slate-teal)
    weathered_grid = [
        ["teal", "teal_dark", "teal", "teal", "steel", "teal", "teal_dark", "teal",
         "teal", "teal_dark", "teal", "steel", "teal", "teal", "teal_dark", "teal"],
        ["teal_dark", "teal", "steel", "teal", "teal_dark", "teal", "teal", "teal_dark",
         "teal", "teal", "teal_dark", "teal", "teal", "steel", "teal", "teal_dark"],
        ["teal", "teal", "teal_dark", "teal", "teal", "steel", "teal_dark", "teal",
         "teal_dark", "teal", "steel", "teal", "teal_dark", "teal", "teal", "teal"],
        ["teal", "teal_dark", "teal", "steel", "teal", "teal", "teal", "teal_dark",
         "teal", "teal_dark", "teal", "teal", "teal", "teal_dark", "steel", "teal"],
        ["teal_dark", "teal", "teal", "teal_dark", "teal", "teal", "teal_dark", "teal",
         "teal", "teal", "teal_dark", "teal", "teal_dark", "teal", "teal", "teal"],
    ]
    d_faces = []
    d_cols = []
    for r in range(len(dome_rows) - 1):
        for i in range(d_seg):
            j = (i + 1) % d_seg
            d_faces.append((r * d_seg + i, r * d_seg + j, (r + 1) * d_seg + j, (r + 1) * d_seg + i))
            d_cols.append(weathered_grid[r][i])
    top_ring = (len(dome_rows) - 1) * d_seg
    for i in range(d_seg):
        j = (i + 1) % d_seg
        d_faces.append((top_ring + i, top_ring + j, apex_idx))
        d_cols.append("teal" if i % 2 == 0 else "teal_dark")
    # Close dome bottom rim inwardly to face/neck so looking from below never sees inside the dome
    inner_rim_start = len(d_verts)
    for i in range(d_seg):
        ang = math.tau * i / d_seg
        d_verts.append((96 * math.cos(ang), 6 + 96 * math.sin(ang), 1654))
    for i in range(d_seg):
        j = (i + 1) % d_seg
        d_faces.append((j, i, inner_rim_start + i, inner_rim_start + j))
        d_cols.append("teal_dark")
    parts.append(make_colored_mesh("HelmDome", d_verts, d_faces, d_cols, smooth=False))

    # ------------------------------------------------------------------
    # 5. GOLD RIDGE BAND (from brow over dome to back nape) & NARROW CREST ON TOP
    # ------------------------------------------------------------------
    # Continuous beveled gold spine running from front brow (above diamond) over crown all the way down the back
    ridge_spine = [
        # (y, z_inner, y_outer, z_outer)
        (-124, 1696, -133, 1700),
        (-112, 1728, -121, 1735),
        ( -86, 1761,  -94, 1770),
        ( -48, 1785,  -53, 1796),
        (   0, 1795,    0, 1806),
        (  52, 1788,   57, 1799),
        (  96, 1765,  105, 1774),
        ( 126, 1728,  136, 1735),
        ( 138, 1684,  148, 1686),
        ( 138, 1640,  148, 1640),
        ( 138, 1564,  148, 1564),
    ]
    r_verts = []
    w_base, w_top = 17.5, 13.0
    for yi, zi, yo, zo in ridge_spine:
        r_verts.extend([
            (-w_base, yi, zi),
            (-w_top,  yo, zo),
            ( w_top,  yo, zo),
            ( w_base, yi, zi),
        ])
    r_faces = []
    for k in range(len(ridge_spine) - 1):
        b0, b1 = k * 4, (k + 1) * 4
        r_faces.append((b0 + 0, b0 + 1, b1 + 1, b1 + 0))
        r_faces.append((b0 + 1, b0 + 2, b1 + 2, b1 + 1))
        r_faces.append((b0 + 2, b0 + 3, b1 + 3, b1 + 2))
        r_faces.append((b0 + 3, b0 + 0, b1 + 0, b1 + 3))
    r_faces.append((0, 3, 2, 1))
    eb = (len(ridge_spine) - 1) * 4
    r_faces.append((eb + 0, eb + 1, eb + 2, eb + 3))
    parts.append(make_colored_mesh("GoldRidgeBand", r_verts, r_faces, ["gold"] * len(r_faces), smooth=False))

    # Narrow crest rising out of the top of the gold ridge band (Side view: curved forward-leaning fin,
    # segmented teal blade with narrow gold border/cap on top!)
    crest_arc = [
        # (y_bot, z_bot, y_mid, z_mid, y_top, z_top)
        (-74, 1768, -77, 1798, -78, 1808),
        (-46, 1786, -48, 1819, -49, 1829),
        (-10, 1795, -10, 1828, -10, 1838),
        ( 28, 1792,  30, 1821,  31, 1831),
        ( 64, 1779,  68, 1801,  70, 1810),
        ( 94, 1764,  97, 1773,  99, 1779),
    ]
    cr_verts = []
    wb_t, wm_t, wt_g = 11.0, 10.0, 12.5
    for yb, zb, ym, zm, yt, zt in crest_arc:
        # 6-point cross-section: left base -> left upper teal -> left gold lip -> right gold lip -> right upper teal -> right base
        cr_verts.extend([
            (-wb_t, yb, zb),
            (-wm_t, ym, zm),
            (-wt_g, ym, zm + 1.5),
            (-wt_g * 0.88, yt, zt),
            ( wt_g * 0.88, yt, zt),
            ( wt_g, ym, zm + 1.5),
            ( wm_t, ym, zm),
            ( wb_t, yb, zb),
        ])
    cr_faces = []
    cr_cols = []
    blade_tones = ["teal", "teal_dark", "teal", "steel", "teal_dark"]
    for k in range(len(crest_arc) - 1):
        b0, b1 = k * 8, (k + 1) * 8
        bt = blade_tones[k % len(blade_tones)]
        # Teal side panels
        cr_faces.append((b0 + 0, b0 + 1, b1 + 1, b1 + 0)); cr_cols.append(bt)
        cr_faces.append((b0 + 6, b0 + 7, b1 + 7, b1 + 6)); cr_cols.append(bt)
        # Gold top cap & overhang rim
        for s in (1, 2, 3, 4, 5):
            cr_faces.append((b0 + s, b0 + s + 1, b1 + s + 1, b1 + s))
            cr_cols.append("gold")
    # Front and back gold end-caps of the crest
    cr_faces.append((0, 7, 6, 5, 4, 3, 2, 1)); cr_cols.append("gold")
    ce = (len(crest_arc) - 1) * 8
    cr_faces.append((ce + 0, ce + 1, ce + 2, ce + 3, ce + 4, ce + 5, ce + 6, ce + 7)); cr_cols.append("gold")
    parts.append(make_colored_mesh("NarrowCrest", cr_verts, cr_faces, cr_cols, smooth=False))

    # Subtle vertical segment ribs on the sides of the teal crest blade (matching reference side view)
    for y_rib, z_lo, z_hi in ((-36, 1791, 1821), (8, 1795, 1824), (48, 1785, 1809)):
        for sign in (-1, 1):
            add_tube(parts, f"CrestRib_{sign}_{y_rib}", [
                (sign * 10.6, y_rib, z_lo, 2.2),
                (sign * 10.2, y_rib, z_hi, 2.2),
            ], "teal_dark", sides=5, smooth=False)

    # ------------------------------------------------------------------
    # 6. BROW VISOR PLATE, LEATHER GOGGLE STRAP, OCTAGONAL GOLD GOGGLES
    #    (GLOWING CYAN LENSES) & CENTER GLOWING DIAMOND PLATE
    # ------------------------------------------------------------------
    # Shaped brow visor plate dipping into a V between the brows and joining the cheek guards at the temples
    for sign in (-1, 1):
        brow_plate = [
            (0,          -133, 1638),
            (sign * 42,  -127, 1656),
            (sign * 82,  -110, 1655),
            (sign * 112,  -78, 1651),
            (sign * 124,  -32, 1651),
            (sign * 124,  -32, 1674),
            (sign * 110,  -80, 1684),
            (sign * 72,  -116, 1692),
            (0,          -131, 1694),
        ]
        if sign < 0:
            brow_plate = list(reversed(brow_plate))
        add_extruded_poly(parts, f"BrowPlate_{sign}", brow_plate, (0, 12, 0),
                          "teal" if sign < 0 else "teal_dark", rim_color="teal_dark", smooth=False)

        # Crisp 3D gold lower brow rim sweeping from center nose-bridge V out to ear arch
        add_tube(parts, f"BrowGoldRim_{sign}", [
            (0,          -135, 1637, 4.8),
            (sign * 42,  -129, 1655, 4.8),
            (sign * 82,  -112, 1654, 4.8),
            (sign * 112,  -79, 1650, 4.8),
            (sign * 125,  -32, 1650, 4.8),
        ], "gold", sides=6, smooth=False)

    # Small diamond plate between the goggles: gold beveled diamond bezel + glowing cyan center (alpha 255)
    diamond_outer = [
        (0,   -137, 1695),
        (19,  -135, 1673),
        (0,   -137, 1650),
        (-19, -135, 1673),
    ]
    add_extruded_poly(parts, "BrowDiamondGold", diamond_outer, (0, 10, 0),
                      "gold", rim_color="gold", bevel_inset=0.22, bevel_push_mm=(0, -3.5, 0), smooth=False)
    diamond_glow = [
        (0,   -141, 1685),
        (11,  -140, 1673),
        (0,   -141, 1661),
        (-11, -140, 1673),
    ]
    add_extruded_poly(parts, "BrowDiamondGlow", diamond_glow, (0, 4, 0),
                      "glow", rim_color="glow", bevel_inset=0.28, bevel_push_mm=(0, -2.2, 0), close_back=False, smooth=False)

    # Leather goggle strap hugging the dome around the sides & back (passing neatly under the back gold ridge!)
    strap_angles = [math.radians(a) for a in range(-48, 229, 12)]  # from right goggle (+X,-Y) around +X -> +Y (back) -> -X to left goggle
    st_verts = []
    for z_s, expand in ((1665, 1.015), (1668, 1.032), (1686, 1.030), (1689, 1.012)):
        for a in strap_angles:
            st_verts.append((130 * expand * math.cos(a), 10 + 131 * expand * math.sin(a), z_s))
    st_faces = []
    st_cols = []
    na = len(strap_angles)
    for r, col in enumerate(("g0_trim", "leather", "g0_trim")):
        for i in range(na - 1):
            st_faces.append((r * na + i, r * na + i + 1, (r + 1) * na + i + 1, (r + 1) * na + i))
            st_cols.append(col)
    parts.append(make_colored_mesh("GoggleLeatherStrap", st_verts, st_faces, st_cols, smooth=False))

    # Center leather bridge strap between the two goggles
    add_tube(parts, "GoggleBridgeStrap", [
        (-28, -129, 1703, 9, 6),
        (  0, -133, 1703, 9, 6),
        ( 28, -129, 1703, 9, 6),
    ], "leather", sides=6, smooth=False)

    # Two round goggles on the brow: tilted to hug the dome slope, octagonal gold rims, glowing cyan lenses!
    for sign in (-1, 1):
        g_center = Vector((sign * 50.0, -118.0, 1703.0))
        # Tilt backward 18 deg with dome slope and yaw outward 15 deg with forehead curvature
        g_rot = Euler((math.radians(-18), 0, math.radians(-sign * 15)), "XYZ").to_matrix()

        def g_pt(lx, ly, lz):
            return g_center + g_rot @ Vector((lx, ly, lz))

        # 8-sided octagonal goggle assembly (rotated pi/8 so top/bottom/sides are flat horizontal/vertical edges!)
        oct_pts = [(math.cos(math.tau * i / 8 + math.pi / 8), math.sin(math.tau * i / 8 + math.pi / 8)) for i in range(8)]

        # 1) Dark housing barrel seated deep into the dome so there is zero gap behind the goggle from side view
        barrel_rings = [
            (22, 34.0),   # deep inside dome
            ( 2, 34.5),   # back of gold bezel
        ]
        bv = [g_pt(cx * r, ly, cz * r) for ly, r in barrel_rings for cx, cz in oct_pts]
        bf = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]
        parts.append(make_colored_mesh(f"GoggleBarrel_{sign}", bv, bf, ["g0_trim"] * len(bf), smooth=False))

        # 2) Octagonal 3D beveled gold rim (outer bevel -> front flat -> inner bezel bevel)
        bezel_rings = [
            (  2.0, 34.5),
            ( -1.0, 36.5),
            ( -8.5, 36.0),
            (-10.5, 33.0),
            (-10.5, 24.5),
            ( -7.0, 23.0),
        ]
        zv = [g_pt(cx * r, ly, cz * r) for ly, r in bezel_rings for cx, cz in oct_pts]
        zf = []
        for r in range(len(bezel_rings) - 1):
            for i in range(8):
                j = (i + 1) % 8
                zf.append((r * 8 + i, r * 8 + j, (r + 1) * 8 + j, (r + 1) * 8 + i))
        parts.append(make_colored_mesh(f"GoggleGoldRim_{sign}", zv, zf, ["gold"] * len(zf), smooth=False))

        # 3) Glowing cyan convex lens (palette 'glow', alpha 255 — no baked white glare!)
        lv = [g_pt(cx * 23.5, -7.2, cz * 23.5) for cx, cz in oct_pts]
        lv.extend([g_pt(cx * 14.0, -11.0, cz * 14.0) for cx, cz in oct_pts])
        lv.append(g_pt(0.0, -12.4, 0.0))
        lf = []
        for i in range(8):
            j = (i + 1) % 8
            lf.append((i, j, 8 + j, 8 + i))
            lf.append((8 + i, 8 + j, 16))
        parts.append(make_colored_mesh(f"GoggleGlowLens_{sign}", lv, lf, ["glow"] * len(lf), smooth=False))

    # ------------------------------------------------------------------
    # 7. CHEEK GUARDS (WITH GOLD EDGES & WEATHERED PLATES), OPEN EAR ARCH,
    #    AND FLARED REAR / NAPE GUARD
    # ------------------------------------------------------------------
    for sign in (-1, 1):
        # Cheek guard sits in front of the ear cutout (y = -28..-100), leaving the ear open at y = -26..+26!
        # Divided into upper and lower-front faceted plates for the crisp diagonal crease seen in Side View.
        cg_top_ear   = (sign * 124, -26, 1650)
        cg_bot_ear   = (sign * 121, -26, 1528)
        cg_chin_tip  = (sign * 92,  -95, 1492)
        cg_mouth_in  = (sign * 93, -100, 1558)
        cg_cheek_in  = (sign * 102, -93, 1606)
        cg_temple_in = (sign * 98,  -94, 1650)
        cg_mid       = (sign * 109, -62, 1572)

        upper_pts = [cg_top_ear, cg_bot_ear, cg_mid, cg_cheek_in, cg_temple_in]
        lower_pts = [cg_bot_ear, cg_chin_tip, cg_mouth_in, cg_cheek_in, cg_mid]
        inward = (-sign * 10, 6, 0)
        if sign > 0:
            # Ensure outward normal (+X, -Y)
            upper_pts = list(reversed(upper_pts))
            lower_pts = list(reversed(lower_pts))
        add_extruded_poly(parts, f"CheekPlateUpper_{sign}", upper_pts, inward,
                          "teal", rim_color="teal_dark", smooth=False)
        add_extruded_poly(parts, f"CheekPlateLower_{sign}", lower_pts, inward,
                          "teal_dark" if sign > 0 else "steel", rim_color="teal_dark", smooth=False)

        # Continuous 3D gold border framing the entire cheek guard
        guard_border = [cg_temple_in, cg_cheek_in, cg_mouth_in, cg_chin_tip, cg_bot_ear, cg_top_ear]
        add_tube(parts, f"CheekGoldRim_{sign}", [(x + sign * 1.2, y - 1.2, z, 4.6) for x, y, z in guard_border],
                 "gold", sides=6, smooth=False)

        # Gold arch framing the top and back of the open ear cutout (z = 1651 above ear, y = +34 behind ear)
        add_tube(parts, f"EarArchGoldRim_{sign}", [
            (sign * 125, -27, 1650, 4.6),
            (sign * 128,   4, 1653, 4.6),
            (sign * 126,  35, 1650, 4.6),
            (sign * 125,  35, 1562, 4.6),
            (sign * 133,  38, 1528, 4.8),
        ], "gold", sides=6, smooth=False)

        # Small gold rivets on the cheek guard
        for rx_r, ry_r, rz_r in ((114, -44, 1626), (112, -46, 1546)):
            add_tube(parts, f"CheekRivet_{sign}_{rz_r}", [
                (sign * (rx_r - 2), ry_r + 1, rz_r, 4.2),
                (sign * (rx_r + 3), ry_r - 2, rz_r, 3.8),
            ], "gold", sides=6, smooth=False)

    # Flared Rear / Nape Guard behind the ears (from y = +35 around back +135..+149 to y = +35 on other side)
    nape_angles = [math.radians(a) for a in range(16, 165, 12)]  # 16 deg (+X, y=+36) through 90 deg (+Y back) to 164 deg (-X, y=+36)
    nape_rows = [
        # (z, rx, ry, y_c)
        (1666, 128, 128, 10),
        (1612, 127, 129, 10),
        (1562, 126, 130, 10),
        (1533, 136, 143, 12),   # flared lobster-tail nape kick
        (1525, 137, 145, 12),   # bottom gold rim
        (1530,  94,  92, -4),   # closed underside return tucked neatly into neck!
    ]
    np_verts = []
    na_n = len(nape_angles)
    for z_n, rx, ry, yc in nape_rows:
        for a in nape_angles:
            np_verts.append((rx * math.cos(a), yc + ry * math.sin(a), z_n))
    np_faces = []
    np_cols = []
    nape_tones = ["teal", "teal_dark", "teal", "steel", "teal", "teal_dark", "teal",
                  "teal_dark", "teal", "steel", "teal", "teal_dark", "teal"]
    for r in range(len(nape_rows) - 1):
        for i in range(na_n - 1):
            # Outward normal points toward +Y / +-X
            i0 = r * na_n + i
            i1 = r * na_n + i + 1
            i2 = (r + 1) * na_n + i + 1
            i3 = (r + 1) * na_n + i
            np_faces.append((i0, i3, i2, i1))
            if r == 3:
                np_cols.append("gold")
            elif r == 4:
                np_cols.append("teal_dark")
            else:
                np_cols.append(nape_tones[(i + r * 2) % len(nape_tones)])
    parts.append(make_colored_mesh("HelmNapeSkirt", np_verts, np_faces, np_cols, smooth=False))

    # Crisp 3D gold bottom rim along the flared nape edge
    nape_rim_path = [(137 * math.cos(a), 12 + 145 * math.sin(a), 1528, 4.8) for a in nape_angles]
    add_tube(parts, "NapeGoldBottomRim", nape_rim_path, "gold", sides=6, smooth=False)

    return parts


def build_lod2():
    """Hand-built LOD2 (~240 triangles), keeping the dome, ridge/crest, goggles, cheek guards,
    open face, beard/braids and neck collar in the exact same outline as LOD0."""
    parts = []

    # 1. Neck & bottom neck collar plate (6-sided, overlaps Armor_G1 down to z=1434 mm, 24 tris)
    n6 = 6
    c_rows = [
        (1434, 90, 76, -16),
        (1468, 77, 67, -15),
        (1558, 86, 78,  -4),
    ]
    cv = [(rx * math.cos(math.tau * i / n6), yc + ry * math.sin(math.tau * i / n6), zb)
          for zb, rx, ry, yc in c_rows for i in range(n6)]
    cf, cc = [], []
    for r, col in enumerate(("teal_dark", "skin")):
        for i in range(n6):
            j = (i + 1) % n6
            cf.append((r * n6 + i, r * n6 + j, (r + 1) * n6 + j, (r + 1) * n6 + i))
            cc.append("gold" if (r == 0 and i in (4, 5)) else col)
    parts.append(make_colored_mesh("LOD2_NeckCollar", cv, cf, cc, smooth=False))

    # 2. Open front face + nose + eyes (24 tris)
    f_angles = [math.radians(a) for a in (-95, -48, 0, 48, 95)]
    f_rows = [(1525, 96, 102, -3), (1590, 110, 114, 0), (1658, 105, 110, 3)]
    fv = [(wx * math.sin(a), yc - dy * math.cos(a), zf) for zf, wx, dy, yc in f_rows for a in f_angles]
    ff = []
    nf = len(f_angles)
    for r in range(2):
        for c in range(nf - 1):
            ff.append((r * nf + c, (r + 1) * nf + c, (r + 1) * nf + c + 1, r * nf + c + 1))
    parts.append(make_colored_mesh("LOD2_Face", fv, ff, ["skin"] * len(ff), smooth=False))

    # Nose pyramid/prism (6 tris)
    nv = [(0, -145, 1580), (-26, -112, 1572), (26, -112, 1572), (0, -114, 1614)]
    nf_faces = [(0, 2, 1), (0, 1, 3), (0, 3, 2)]
    parts.append(make_colored_mesh("LOD2_Nose", nv, nf_faces, ["skin"] * 3, smooth=False))

    # Eyes (4 tris)
    for sign in (-1, 1):
        ev = [(sign * 22, -112, 1626), (sign * 64, -108, 1628), (sign * 44, -114, 1605)]
        ef = [(0, 2, 1)] if sign > 0 else [(0, 1, 2)]
        parts.append(make_colored_mesh(f"LOD2_Eye_{sign}", ev, ef, ["eye_white"], smooth=False))
        iv = [(sign * 30, -115, 1625), (sign * 52, -113, 1626), (sign * 41, -117, 1608)]
        parts.append(make_colored_mesh(f"LOD2_Iris_{sign}", iv, ef, ["iris"], smooth=False))

    # 3. Beard + Moustache + 2 Braids with Gold Rings (46 tris)
    b6 = 6
    b_rows = [(1302, -125, 6, 6), (1475, -82, 108, 75), (1558, -64, 100, 66)]
    bv = [(rx * math.cos(math.tau * i / b6), yc + ry * math.sin(math.tau * i / b6) * (0.55 if math.sin(math.tau * i / b6) > 0 else 1.0), zb)
          for zb, yc, rx, ry in b_rows for i in range(b6)]
    bf = [(r * b6 + i, r * b6 + (i + 1) % b6, (r + 1) * b6 + (i + 1) % b6, (r + 1) * b6 + i)
          for r in range(2) for i in range(b6)]
    parts.append(make_colored_mesh("LOD2_Beard", bv, bf, ["beard"] * len(bf), smooth=False))

    for sign in (-1, 1):
        add_tube(parts, f"LOD2_Braid_{sign}", [
            (sign * 57, -140, 1474, 21),
            (sign * 74, -166, 1360, 21),
            (sign * 74, -166, 1342, 24),
            (sign * 74, -166, 1303, 5),
        ], "beard", sides=4, smooth=False, cap_start=False, cap_end=False)
        # Gold ring band on the braid (front/side quad collar, 6 tris)
        add_tube(parts, f"LOD2_BraidRing_{sign}", [
            (sign * 74, -166, 1341, 25),
            (sign * 74, -167, 1361, 25),
        ], "gold", sides=3, smooth=False, cap_start=False, cap_end=False)

    # 4. Domed Helm + Flared Rear Nape + Leather Strap Band (40 tris)
    d8 = 8
    d_rows = [
        (1654,  8, 130, 131),
        (1712, 11, 128, 130),
        (1768, 10,  72,  78),
    ]
    dv = [(rx * math.cos(math.tau * i / d8), yc + ry * math.sin(math.tau * i / d8), zd)
          for zd, yc, rx, ry in d_rows for i in range(d8)]
    dv.append((0, 9, 1796))
    ap = len(dv) - 1
    df, dc = [], []
    for r in range(len(d_rows) - 1):
        for i in range(d8):
            j = (i + 1) % d8
            df.append((r * d8 + i, r * d8 + j, (r + 1) * d8 + j, (r + 1) * d8 + i))
            if r == 0 and i not in (5, 6):
                dc.append("leather")
            else:
                dc.append("teal" if (i + r) % 2 == 0 else "teal_dark")
    tr = (len(d_rows) - 1) * d8
    for i in range(d8):
        df.append((tr + i, tr + (i + 1) % d8, ap))
        dc.append("teal")
    parts.append(make_colored_mesh("LOD2_Dome", dv, df, dc, smooth=False))

    # Rear flared nape skirt (16 tris)
    na_l2 = [math.radians(a) for a in (18, 54, 90, 126, 162)]
    nr_l2 = [(1656, 129, 129, 10), (1560, 127, 130, 10), (1527, 137, 145, 12)]
    npv = [(rx * math.cos(a), yc + ry * math.sin(a), zn) for zn, rx, ry, yc in nr_l2 for a in na_l2]
    npf, npc = [], []
    for r in range(2):
        for i in range(4):
            npf.append((r * 5 + i, (r + 1) * 5 + i, (r + 1) * 5 + i + 1, r * 5 + i + 1))
            npc.append("gold" if r == 1 else ("teal" if i % 2 == 0 else "teal_dark"))
    parts.append(make_colored_mesh("LOD2_Nape", npv, npf, npc, smooth=False))

    # 5. Gold Ridge Band + Narrow Crest (22 tris)
    # Ridge arch from brow over dome to back
    rv = [
        (-16, -132, 1696), (16, -132, 1696),
        (-15,  -45, 1797), (15,  -45, 1797),
        (-15,   55, 1798), (15,   55, 1798),
        (-16,  144, 1720), (16,  144, 1720),
        (-16,  146, 1564), (16,  146, 1564),
    ]
    rf = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(4)]
    parts.append(make_colored_mesh("LOD2_GoldRidge", rv, rf, ["gold"] * len(rf), smooth=False))

    # Narrow crest fin on top
    crv = [
        (-11, -75, 1770), (-11, -50, 1829), (-11, 15, 1837), (-11, 92, 1765),
        ( 11, -75, 1770), ( 11, -50, 1829), ( 11, 15, 1837), ( 11, 92, 1765),
    ]
    crf = [
        (0, 1, 2, 3),      # left teal face
        (7, 6, 5, 4),      # right teal face
        (0, 4, 5, 1),      # front gold edge
        (1, 5, 6, 2),      # top gold rim
        (2, 6, 7, 3),      # rear gold slope
    ]
    crc = ["teal", "teal", "gold", "gold", "gold"]
    parts.append(make_colored_mesh("LOD2_Crest", crv, crf, crc, smooth=False))

    # 6. Cheek Guards (L & R, gold outer rim + teal inner plate, same outline as LOD0! 20 tris)
    for sign in (-1, 1):
        outer = [
            (sign * 125, -26, 1652),
            (sign * 122, -26, 1528),
            (sign * 91,  -96, 1492),
            (sign * 98,  -97, 1652),
        ]
        inner = [
            (sign * 120, -34, 1642),
            (sign * 118, -34, 1536),
            (sign * 95,  -91, 1506),
            (sign * 100, -91, 1642),
        ]
        if sign > 0:
            outer = list(reversed(outer))
            inner = list(reversed(inner))
        parts.append(make_colored_mesh(f"LOD2_CheekGold_{sign}", outer, [(0, 1, 2, 3)], ["gold"], smooth=False))
        # Offset inner teal plate 2 mm outward so it never z-fights
        inner_out = [(x + sign * 2.0, y - 2.0, z) for x, y, z in inner]
        parts.append(make_colored_mesh(f"LOD2_CheekTeal_{sign}", inner_out, [(0, 1, 2, 3)], ["teal"], smooth=False))
        # Gold brow bar linking temple to center
        brow = [(0, -135, 1638), (0, -134, 1654), (sign * 99, -97, 1660), (sign * 98, -97, 1646)]
        if sign < 0:
            brow = list(reversed(brow))
        parts.append(make_colored_mesh(f"LOD2_Brow_{sign}", brow, [(0, 1, 2, 3)], ["gold"], smooth=False))

    # 7. Two Goggles (hexagonal gold rim + glowing cyan lens tilted on brow) + Center Glow Diamond (26 tris)
    d_glow = [(0, -139, 1690), (14, -137, 1673), (0, -139, 1656), (-14, -137, 1673)]
    parts.append(make_colored_mesh("LOD2_Diamond", d_glow, [(0, 3, 2, 1)], ["glow"], smooth=False))

    for sign in (-1, 1):
        gc = Vector((sign * 50.0, -121.0, 1703.0))
        gr = Euler((math.radians(-18), 0, math.radians(-sign * 15)), "XYZ").to_matrix()
        hex_p = [(math.cos(math.tau * i / 6), math.sin(math.tau * i / 6)) for i in range(6)]
        rim_v = [gc + gr @ Vector((cx * 35.0, -3.0, cz * 35.0)) for cx, cz in hex_p]
        lens_v = [gc + gr @ Vector((cx * 24.0, -6.0, cz * 24.0)) for cx, cz in hex_p]
        parts.append(make_colored_mesh(f"LOD2_GoggleRim_{sign}", rim_v, [(0, 1, 2, 3, 4, 5)], ["gold"], smooth=False))
        parts.append(make_colored_mesh(f"LOD2_GoggleLens_{sign}", lens_v, [(0, 1, 2, 3, 4, 5)], ["glow"], smooth=False))

    return parts


def export_all():
    g.base.clear_scene()
    old = g.mt.old_joints()

    lod0_objs = build_lod0()
    lod2_objs = build_lod2()

    # Tag all objects to the 'head' bone (exact same weighting & skeleton as SKM_Rifle_Head)
    lod0_parts = [(obj, 0, "head") for obj in lod0_objs]
    lod2_parts = [(obj, 0, "head") for obj in lod2_objs]
    all_parts = lod0_parts + lod2_parts

    bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in all_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = all_parts[0][0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    g.mt.resize(all_parts, old)
    arm = g.mt.import_manny()
    fitted = g.mt.refit(all_parts, old, g.mt.fit_skeleton(arm, old))
    g.base.bind_parts(fitted)

    n0 = len(lod0_parts)
    fitted_lod0 = [obj for obj, _, _ in fitted[:n0]]
    fitted_lod2 = [obj for obj, _, _ in fitted[n0:]]

    GEAR_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        g.base.PALETTE_PATH = str(Path(work) / "palette.png")
        mesh_lod0 = join_precolored(fitted_lod0, "rifle_male_head_g1_hq", arm)
        mesh_lod2 = join_precolored(fitted_lod2, "rifle_male_head_g1_hq_lod2", arm)

        g.mt.to_centimetres(arm, [mesh_lod0, mesh_lod2])

        for label, mesh, limit in (
            ("LOD0", mesh_lod0, LOD0_MAX_TRIS),
            ("LOD2", mesh_lod2, LOD2_TARGET_TRIS),
        ):
            tris = g.base.triangles(mesh)
            verts = len(mesh.data.vertices)
            assert tris <= limit, f"{label} exceeded budget: {tris} > {limit}"
            assert len(mesh.data.materials) == 1, f"{label} materials: {len(mesh.data.materials)}"
            assert all(len(v.groups) == 1 and abs(v.groups[0].weight - 1.0) < 1e-4 for v in mesh.data.vertices), (
                f"{label} has unweighted or multi-weighted vertices"
            )
            bounds = [[round(fn(v.co[i] for v in mesh.data.vertices), 2) for i in range(3)] for fn in (min, max)]
            out_fbx = GEAR_DIR / (mesh.name + ".fbx")
            g.mt.export(str(out_fbx), arm, mesh)
            print(f"[Rifle Head G1 HQ] {label}: {tris} triangles, {verts} Blender verts, bounds(cm)={bounds} -> {out_fbx}")


if __name__ == "__main__":
    export_all()
