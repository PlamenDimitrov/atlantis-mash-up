"""Ember Gatebreaker (Sword), grade 3 (4 Cinder Forum). blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

# Coordinate helpers matching weapon-g2: x along blade to tip, d across flat side
def T(x): return 14.5 + (x - 378)*.0901
def A(d): return d*.11

ISL = dict(
    blade=(8, 8, 496, 176),
    guard=(8, 200, 240, 140),
    plaque=(264, 200, 120, 140),
    grip=(8, 356, 140, 140),
    ring=(164, 356, 150, 140),
    bronze=(330, 356, 166, 62),
    dark=(330, 434, 166, 62),
)
BOX = dict(
    blade=(450, -145, 1620, 145),
    guard=(360, -195, 505, 195),
    plaque=(370, -75, 515, 75),
)

# Asymmetric heavy cleaver-gladius profile: (x, d_left, d_right) where d_left < 0, d_right > 0
# Features battle notches on both edges and a bold diagonal cleaver tip!
STATIONS = [
    (455, -108, 108),
    (560, -112, 112),
    (730, -114, 114),
    (830, -116, 116),
    (875, -88,  116),   # left battle notch
    (925, -116, 116),
    (1100, -118, 118),
    (1150, -118, 90),   # right battle notch
    (1200, -118, 118),
    (1390, -120, 120),
    (1475, -118, 120),  # start of diagonal cleaver bevel
    (1555, -25,  116),
    (1605,  88,  108),  # sharp cleaver point on +d side
]
# 3 glowing circular ember sockets along center spine
EMBERS = [660, 915, 1170]
EMBER_R = 42.0

def paint():
    from PIL import Image, ImageDraw
    S = 4; canvas = np.zeros((512, 512, 3)); glow = np.zeros((512, 512))
    rgb = lambda h: np.array(list(bytes.fromhex(h)), float)
    def mix(a, b, t): return a + (b - a)*np.clip(t, 0, 1)[..., None]
    def bump(x, c, w): return np.exp(-((x - c)/w)**2)
    def step(x, e, w): return np.clip((x - e)/w + .5, 0, 1)
    def put(key, col, gl=None):
        x, y, w, h = ISL[key]
        down = lambda a: a.reshape(h, S, w, S, -1).mean((1, 3))
        canvas[y-8:y+h+8, x-8:x+w+8] = np.pad(down(col), ((8, 8), (8, 8), (0, 0)), "edge")
        if gl is not None: glow[y-8:y+h+8, x-8:x+w+8] = np.pad(down(gl)[..., 0], 8, "edge")
    def grid(key):
        x, y, w, h = ISL[key]; v, u = np.mgrid[0:h*S, 0:w*S]; u = (u + .5)/(w*S); v = (v + .5)/(h*S)
        if key not in BOX: return u, v
        a, b, c, d = BOX[key]; return a + u*(c - a), b + v*(d - b)
    def lines(key, polys, width):
        x, y, w, h = ISL[key]; a, b, c, d = BOX.get(key, (0, 0, 1, 1))
        im = Image.new("L", (w*S, h*S)); dr = ImageDraw.Draw(im)
        for p in polys: dr.line([((q[0] - a)/(c - a)*w*S, (q[1] - b)/(d - b)*h*S) for q in p], 255, max(1, int(width*S)), "curve")
        return np.array(im, float)/255

    rng = np.random.default_rng(7)
    INK = rgb("141416")
    IR_D, IR_M, IR_L, IR_X = rgb("232528"), rgb("3c4046"), rgb("666c75"), rgb("9aa2ad")
    BR_D, BR_M, BR_L, BR_X = rgb("583a20"), rgb("986c40"), rgb("ca9860"), rgb("f4d094")
    LAVA_O, LAVA_M, LAVA_H = rgb("e84a0e"), rgb("ff9b20"), rgb("fff4aa")

    # ---- BLADE ----
    x, d = grid("blade")
    xs = [s[0] for s in STATIONS]; dL = np.interp(x, xs, [s[1] for s in STATIONS]); dR = np.interp(x, xs, [s[2] for s in STATIONS])
    eL = d - dL; eR = dR - d; edge_dist = np.minimum(eL, eR)
    BAND = 26.0
    col = mix(IR_D, IR_M, .3 + .55*(1 - abs(d)/120) - .2*(d > 0))
    # Bevelled forged steel edges
    bevel = step(BAND - edge_dist, 0, 2.0)
    steel = mix(IR_X, IR_L, np.clip(edge_dist/BAND, 0, 1))
    steel = mix(steel, IR_D, .22*(d > 0))
    col = mix(col, steel, bevel)
    col = mix(col, INK, .85*bump(edge_dist, BAND, 3.0))
    # Subtle forged scratches & facets
    marks = []
    for _ in range(34):
        mx = rng.uniform(500, 1520); md = rng.uniform(-95, 95); l = rng.uniform(15, 45)
        marks.append([(mx, md), (mx + l, md + l*rng.uniform(-.5, .5))])
    col = mix(col, IR_L, .35*lines("blade", marks, .9))

    # Molten orange spine channel + 3 circular ember sockets + cracks into the notches!
    spine_mask = step(14.0 - abs(d), 0, 2.5) * step(x, 515, 10) * step(1370 - x, 0, 15)
    spine_core = step(6.5 - abs(d), 0, 2.0) * step(x, 525, 10) * step(1355 - x, 0, 15)
    # Tapered molten channel at ends
    ember_ring = np.zeros_like(x); ember_core = np.zeros_like(x); ember_halo = np.zeros_like(x)
    for ex in EMBERS:
        r = np.hypot(x - ex, d)
        ember_halo = np.maximum(ember_halo, np.exp(-((r - EMBER_R)/22.0)**2) + np.exp(-(r/55.0)**2)*.7)
        ember_ring = np.maximum(ember_ring, step(EMBER_R - r, 0, 3.0))
        ember_core = np.maximum(ember_core, step((EMBER_R - 11.0) - r, 0, 3.0))
    # Molten cracks into the battle notches
    cracks = lines("blade", [
        [(875, -88), (855, -55), (885, -20)],
        [(1150, 90), (1135, 58), (1158, 22)],
        [(1370, 0), (1415, 18), (1450, 4)],
        [(605, -75), (630, -45)],
    ], 5.5)
    crack_hi = lines("blade", [
        [(875, -88), (855, -55), (885, -20)],
        [(1150, 90), (1135, 58), (1158, 22)],
        [(1370, 0), (1415, 18), (1450, 4)],
    ], 2.2)

    halo = np.clip(ember_halo + .65*bump(abs(d), 0, 24)*step(x, 500, 20)*step(1400 - x, 0, 20) + cracks*.8, 0, 1)
    col = mix(col, rgb("641c08"), halo*.72)
    fire_out = np.clip(np.maximum(np.maximum(spine_mask, ember_ring), cracks), 0, 1)
    fire_mid = np.clip(np.maximum(np.maximum(spine_core, ember_core), crack_hi), 0, 1)
    col = mix(col, LAVA_O, fire_out)
    col = mix(col, LAVA_M, fire_mid)
    # Bright white-yellow core inside the 3 ember orbs + dark iron outer bevel ring
    orb_center = np.zeros_like(x); orb_bevel = np.zeros_like(x)
    for ex in EMBERS:
        r = np.hypot(x - ex, d)
        orb_center = np.maximum(orb_center, step(17.0 - r, 0, 4.0))
        orb_bevel = np.maximum(orb_bevel, bump(r, EMBER_R + 2.5, 3.2))
    col = mix(col, LAVA_H, orb_center*.95)
    col = mix(col, INK, orb_bevel*.85)

    gl = np.clip(fire_out*185 + fire_mid*70 + orb_center*40, 0, 255)
    put("blade", col, gl)

    # ---- BRONZE CROSSGUARD WITH LAUREL LEAVES ----
    x, d = grid("guard"); a = abs(d)
    col = mix(BR_M, BR_D, abs(x - 432)/70 + .15*(d > 0))
    col = mix(col, BR_L, .65*bump(x, 438, 16))
    col = mix(col, BR_X, .55*bump(x, 444, 7))
    # Border grooves
    col = mix(col, INK, .85*(bump(x, 386, 4.5) + bump(x, 474, 4.5) + bump(a, 178, 5.0)))
    # Painted laurel leaves along left and right wings!
    leaves = []
    for s in (-1, 1):
        leaves.append([(432, s*68), (432, s*168)])
        for k in range(4):
            dc = s*(82 + k*24)
            leaves.append([(432, dc), (452, dc + s*14)])
            leaves.append([(432, dc), (412, dc + s*14)])
    col = mix(col, BR_D, .8*lines("guard", leaves, 4.5))
    col = mix(col, BR_X, .7*lines("guard", [[(p[0]+3, p[1]) for p in poly] for poly in leaves], 2.0))
    put("guard", col)

    # ---- CENTRAL ARENA-GATE PLAQUE ON GUARD ----
    x, d = grid("plaque"); a = abs(d)
    col = mix(BR_M, BR_D, a/75)
    col = mix(col, BR_L, .6*bump(x, 450, 20))
    col = mix(col, INK, .85*(bump(a, 58, 4.0) + bump(x, 384, 4.0) + bump(x, 492, 4.0)))
    # Recessed dark arena gate arch inside plaque
    arch_r = np.hypot(np.maximum(0, x - 442), d)
    in_gate = (x > 395) & (x < 476) & (a < 34) & ((x <= 442) | (arch_r < 34))
    col[in_gate] = BR_D * .45
    # Portcullis bars
    bars = lines("plaque", [
        [(396, -18), (468, -18)], [(396, 0), (475, 0)], [(396, 18), (468, 18)],
        [(418, -32), (418, 32)], [(442, -32), (442, 32)],
    ], 3.0)
    col = mix(col, BR_L, bars*in_gate*.9)
    put("plaque", col)

    # ---- LEATHER GRIP ----
    u, v = grid("grip")
    p = (v*6.0 + u) % 1
    col = mix(rgb("382317"), rgb("6a4732"), .18 + .85*np.sin(pi*p))
    col = mix(col, rgb("1a100b"), .9*(bump(p, 0, .07) + bump(p, 1, .07)))
    q = (v*3.0 - u) % 1
    col = mix(col, rgb("1a100b"), .75*(bump(q, 0, .035) + bump(q, 1, .035)))
    col = mix(col, rgb("946b4c"), .55*bump(q, .06, .03))
    put("grip", col)

    # ---- BRONZE RING POMMEL ----
    u, v = grid("ring")
    col = mix(BR_D, BR_M, .35 + .55*np.sin(pi*v))
    col = mix(col, BR_L, .75*bump(v, .35, .14))
    col = mix(col, BR_X, .65*bump(v, .30, .06))
    col = mix(col, INK, .65*(bump(v, .04, .04) + bump(v, .96, .04)))
    put("ring", col)

    # ---- BRONZE & DARK STRIPS ----
    u, v = grid("bronze")
    col = mix(BR_L, BR_D, abs(v - .42)*1.7); col = mix(col, BR_X, .75*bump(v, .4, .08))
    col = mix(col, INK, .7*(bump(v, 0, .06) + bump(v, 1, .06))); put("bronze", col)
    u, v = grid("dark"); col = mix(IR_L, IR_D, v*1.2); put("dark", col)

    Image.fromarray(np.uint8(np.clip(canvas, 0, 255))).save(os.path.join(HERE, "warrior_weapon-g3.png"))
    Image.fromarray(np.uint8(np.clip(glow, 0, 255))).save(os.path.join(HERE, "warrior_weapon-g3_glow.png"))

if "--paint" in sys.argv:
    paint(); sys.exit()

import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion

def uv(key, u, v):
    x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, px, py):
    x0, y0, x1, y1 = BOX[key]; return uv(key, (px - x0)/(x1 - x0), (py - y0)/(y1 - y0))

def blade(lod):
    F = []; rings = []
    sts = [STATIONS[i] for i in (0, 3, 6, 9, 10, 12)] if lod else STATIONS
    for x, dL, dR in sts:
        w = (dR - dL)/2; dm = (dL + dR)/2
        th = 2.8 if x < 1470 else max(.6, 2.8 - (x - 1470)*.015)
        bL = min(dL + 26, dm); bR = max(dR - 26, dm)
        if lod:
            r = [(dL, 0), (dm, th), (dR, 0), (dm, -th)]
        else:
            r = [(dL, 0), (bL, th*.78), (dm, th), (bR, th*.78), (dR, 0), (bR, -th*.78), (dm, -th), (bL, -th*.78)]
        rings.append([((A(-d), b, T(x)), proj("blade", x, d)) for d, b in r])
    n = len(rings[0]); face = lambda *q: F.append(([p for p, _ in q], [u for _, u in q], True))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n; face(r0[i], r0[j], r1[j]); face(r0[i], r1[j], r1[i])
    # Close diagonal cleaver tip cleanly
    tip = ((A(-98), 0, T(1612)), proj("blade", 1612, 98))
    for i in range(n): face(rings[-1][i], rings[-1][(i+1) % n], tip)
    return F

def guard(lod):
    """Wide sculpted bronze Roman crossguard with flared ends + raised center arena-gate plaque."""
    F = []; add = lambda P, U: F.append((P, U, True))
    # Main crossguard bar: x=382..468, d=-185..+185, flared wider at ends
    G_OUT = [
        (386, -185), (412, -162), (452, -162), (478, -185),
        (478,  185), (452,  162), (412,  162), (386,  185),
    ]
    if lod:
        G_OUT = [(386, -180), (474, -180), (474, 180), (386, 180)]
    rim = 3.6; p3 = lambda q, b: (A(-q[1]), b, T(q[0]))
    M = (432, 0); n = len(G_OUT)
    for s in (1, -1):
        for i in range(n):
            q, r = G_OUT[i], G_OUT[(i+1) % n]
            add([p3(M, s*4.8), p3(q, s*rim), p3(r, s*rim)], [proj("guard", *M), proj("guard", *q), proj("guard", *r)])
    for i in range(n):
        q, r = G_OUT[i], G_OUT[(i+1) % n]
        a, b, c, d = p3(q, rim), p3(r, rim), p3(r, -rim), p3(q, -rim)
        U = [uv("bronze", .1, .15), uv("bronze", .9, .15), uv("bronze", .9, .85), uv("bronze", .1, .85)]
        add([a, b, c], U[:3]); add([a, c, d], [U[0], U[2], U[3]])
    # Raised central arena-gate plaque on both flat sides (LOD0 only)
    if not lod:
        PQ = [(382, -62), (464, -62), (500, -30), (508, 0), (500, 30), (464, 62), (382, 62)]
        npq = len(PQ); pm = (442, 0)
        for s in (1, -1):
            for i in range(npq):
                q, r = PQ[i], PQ[(i+1) % npq]
                add([p3(pm, s*6.2), p3(q, s*5.4), p3(r, s*5.4)], [proj("plaque", *pm), proj("plaque", *q), proj("plaque", *r)])
                a, b, c, d = p3(q, s*3.4), p3(r, s*3.4), p3(r, s*5.4), p3(q, s*5.4)
                U = [uv("bronze", .1, .15), uv("bronze", .9, .15), uv("bronze", .9, .85), uv("bronze", .1, .85)]
                add([a, b, c], U[:3]); add([a, c, d], [U[0], U[2], U[3]])
    return F

def lathe(rows, n, key, flat=True):
    F = []; R = []
    for j, (t, r) in enumerate(rows):
        vv = j/(len(rows) - 1)
        R.append([((r*cos(2*pi*i/n), r*sin(2*pi*i/n), t), vv) for i in range(n + 1)])
    for j in range(len(R) - 1):
        for i in range(n):
            q = [(R[j][i][0], uv(key, i/n, R[j][i][1])), (R[j][i+1][0], uv(key, (i+1)/n, R[j][i+1][1])),
                 (R[j+1][i+1][0], uv(key, (i+1)/n, R[j+1][i+1][1])), (R[j+1][i][0], uv(key, i/n, R[j+1][i][1]))]
            if rows[j][1] == 0: tris = [(q[0], q[2], q[3])]
            elif rows[j+1][1] == 0: tris = [(q[0], q[1], q[2])]
            else: tris = [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            for tri in tris: F.append(([p for p, _ in tri], [u for _, u in tri], flat))
    return F

def ring_pommel(lod):
    """3D open bronze ring pommel at the base of the hilt (like Reference Image 4!)."""
    F = []; n_maj = 8 if lod else 14; n_min = 4 if lod else 6
    R_maj = 5.6; r_min = 1.65; tc = -17.6
    rings = []
    for i in range(n_maj + 1):
        ang = 2*pi*i/n_maj; ca, sa = cos(ang), sin(ang)
        row = []
        for j in range(n_min + 1):
            phi = 2*pi*j/n_min; cp, sp = cos(phi), sin(phi)
            rad = R_maj + r_min*cp
            p = (rad*sa, r_min*sp, tc + rad*ca)
            row.append((p, uv("ring", i/n_maj, j/n_min)))
        rings.append(row)
    for i in range(n_maj):
        for j in range(n_min):
            q = [rings[i][j], rings[i+1][j], rings[i+1][j+1], rings[i][j+1]]
            for tri in ((0, 1, 2), (0, 2, 3)):
                F.append(([q[k][0] for k in tri], [q[k][1] for k in tri], False))
    return F

def sword(lod):
    if lod:
        return [
            blade(2), guard(2),
            lathe([(-12.2, 2.7), (15.0, 2.7)], 4, "grip", False),
            lathe([(-23.0, 0), (-17.5, 6.2), (-12.0, 2.8)], 4, "ring", False),
        ]
    return [
        blade(0), guard(0),
        lathe([(-9.5, 2.7), (13.0, 2.7)], 8, "grip", False),
        lathe([(12.4, 2.6), (13.0, 3.8), (15.0, 3.8)], 8, "bronze", False),
        lathe([(-12.6, 3.2), (-11.6, 3.8), (-9.4, 3.8), (-8.8, 2.6)], 8, "bronze", False),
        ring_pommel(0),
    ]

D = V((-.32507751, -.93322258, .15303667)).normalized()
E1 = V((-.74987772, .15577142, -.64297641)); E1 = (E1 - D*E1.dot(D)).normalized()
E2 = D.cross(E1).normalized()
REF = os.path.normpath(os.path.join(HERE, "../weapon-water/warrior_male_weapon_g1_hq.fbx"))
LIMIT = {0: 900, 2: 120}

def make(parts, name, arm, mat, G):
    bm = bmesh.new(); lay = bm.loops.layers.uv.new("UVMap")
    for part in parts:
        verts = {}; faces = []
        for pts, uvs, flat in part:
            vs = []
            for p in pts:
                key = tuple(round(c, 3) for c in p)
                if key not in verts: verts[key] = bm.verts.new(G + E1*p[0] + E2*p[1] + D*p[2])
                vs.append(verts[key])
            if len(set(vs)) < 3 or bm.faces.get(vs): continue
            f = bm.faces.new(vs); f.smooth = not flat; faces.append(f)
            for l, q in zip(f.loops, uvs): l[lay].uv = q
        bmesh.ops.recalc_face_normals(bm, faces=faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.vertex_groups.new(name="hand_r").add(range(len(me.vertices)), 1.0, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ref = next(o for o in bpy.data.objects if o.type == "MESH"); q = [v.co.dot(D) for v in ref.data.vertices]; m = ref.matrix_local.to_scale()[0]
    print("REFERENCE length %.1f" % ((max(q) - min(q))*m))
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    assert "hand_r" in arm.data.bones
    G = arm.data.bones["hand_r"].head_local.copy() + E1*4.7 + V((.57620137, -.32377596, -.75044061))*4.7
    print("HAND", tuple(arm.data.bones["hand_r"].head_local), "GRIP", tuple(G))
    mat = bpy.data.materials.new("M_warrior_weapon_g3"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g3.png")); e.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g3_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75
    obs = []
    for lod in (0, 2):
        ob = make(sword(lod), "warrior_male_weapon_g3_hq" + ("_lod2" if lod else ""), arm, mat, G); obs.append(ob)
        me = ob.data; me.calc_loop_triangles(); n = len(me.loop_triangles); W = [[g.weight for g in v.groups] for v in me.vertices]
        L = [(v.co - G).dot(D) for v in me.vertices]
        print("CHECK", ob.name, n, "/", LIMIT[lod], "ok" if n <= LIMIT[lod] else "TOO MANY", "| weights", "ok" if all(w == [1.0] for w in W) else "BAD",
              "| length %.1f (t %.1f .. %.1f)" % (max(L) - min(L), min(L), max(L)))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g3.blend"), compress=True); print("SAVED")
    sheet(obs, G)

def sheet(obs, G):
    s = bpy.context.scene; obs[1].hide_viewport = False
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    H = 1100; p = os.path.join(HERE, "sheet.png")
    def shot(wd, show, turn, h=H, size=162, at=50.7, down=False, hand=False):
        for i, o in enumerate(obs): o.hide_render = i != show
        for o in glove: o.hide_render = not hand
        r = Quaternion(D, math.radians(turn)) @ E1
        R = Matrix((r, r.cross(D)*-1, D) if down else (r, D, r.cross(D))).transposed()
        cam.matrix_world = Matrix.Translation(G + D*at + R.col[2]*1000) @ R.to_4x4(); cam.data.ortho_scale = size
        k = (R @ V((-.45, .75, .6))).normalized(); sun.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = wd, h; s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im)
        al = a[..., 3:]; return np.concatenate([a[..., :3]*al + np.array([35, 44, 63])/255*(1 - al), np.ones_like(al)], 2)
    g3_gl = os.path.join(HERE, "../g3/warrior_male_gloves_g3_hq.fbx")
    gl_fbx = g3_gl if os.path.exists(g3_gl) else os.path.join(HERE, "../g1/warrior_male_gloves_g1_hq.fbx")
    gl_tex = os.path.join(HERE, "../g3/warrior_g3.png") if os.path.exists(g3_gl) else os.path.join(HERE, "../g1/warrior_g1.png")
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=gl_fbx)
    new = [o for o in bpy.data.objects if o not in before]; glove = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type == "ARMATURE": o.scale = (1, 1, 1)
    gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(gl_tex); gm.node_tree.links.new(tx.outputs[0], gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
    front = shot(520, 0, 0, 400, 62, 0, True); hand = [shot(520, 0, t, 700, 66, 6, hand=True) for t in (0, 180)]
    out = [shot(330, 0, 0), shot(180, 0, 90), shot(330, 0, 180), shot(300, 0, -40), np.concatenate([hand[0], front], 0),
           np.concatenate([hand[1], shot(520, 0, 90, 400, 62, 6, hand=True)], 0), shot(330, 1, 0)]
    S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], H); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")

main()
