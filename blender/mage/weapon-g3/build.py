"""Ember Volcano Staff, grade 3 weapon of the Mage (Cinder Forum).
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

# 512x512 atlas islands (8px padding between islands)
ISL = dict(
    shaft=(8, 8, 88, 496),
    bowl=(112, 8, 192, 168),
    flame=(112, 192, 192, 192),
    laurel=(112, 400, 192, 96),
    lava=(320, 8, 184, 184),
    ribbon=(320, 208, 184, 144),
    pommel=(320, 368, 184, 136),
)

S0, S1 = -46.0, 38.0  # shaft z range in local cm

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    canvas = Image.new('RGB', (512, 512), '#2a2627')
    mask = Image.new('L', (512, 512), 0)

    def rgb(h): return np.array(list(bytes.fromhex(h)), float)
    def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
    def g(t, s): return np.exp(-(t / s) ** 2)

    INK = rgb('141010')
    IR, IRD, IRL, IRS = rgb('322e2f'), rgb('191718'), rgb('5a5355'), rgb('887f82')
    BR, BRD, BRL, BRS = rgb('a47846'), rgb('5a3d1f'), rgb('d8ab6e'), rgb('fae0a8')
    CR, CRD, CRL = rgb('7f2226'), rgb('471014'), rgb('ae373c')
    LAVA_D, LAVA_M, LAVA_L, LAVA_W = rgb('d9380a'), rgb('ff6a14'), rgb('ffc038'), rgb('fff4b8')

    for key, (x, y, w, h) in ISL.items():
        v, u = np.mgrid[0:h, 0:w] / np.array([h - 1, w - 1])[:, None, None]
        glow = u * 0.0
        r_ = np.cos(2 * pi * (u - .35)) * .7 + .3 * np.cos(4 * pi * (u - .35))

        if key == 'shaft':
            s = S1 + (S0 - S1) * v
            # Dark charcoal iron base with subtle vertical metallic highlight
            col = mix(mix(IR, IRL, np.clip(r_, 0, 1)), IRD, np.clip(-r_, 0, 1))
            # Crimson leather grip wrap in middle (-18..14)
            grip = (s >= -18.0) & (s <= 14.0)
            gcol = mix(mix(CR, CRL, np.clip(r_, 0, 1)), CRD, np.clip(-r_, 0, 1))
            # Diagonal leather wrap bands
            wp = ((s + 18.0) / 3.4 + u * 1.0) % 1.0
            seam = np.minimum(wp, 1.0 - wp)
            gcol = mix(gcol, INK, .85 * g(seam, .07))
            gcol = mix(gcol, CRL * 1.15, .45 * g(wp - .18, .12))
            col[grip] = gcol[grip]
            # Crimson tie collar below laurel ring (31..36)
            tie = (s >= 30.5) & (s <= 36.2)
            col[tie] = mix(mix(CR, CRL, np.clip(r_, 0, 1)), CRD, np.clip(-r_, 0, 1))[tie]
            # Bronze collars at transitions
            for a, b in ((-46.0, -43.5), (-19.2, -17.8), (13.8, 15.2), (36.2, 38.0)):
                q = (s >= a) & (s <= b)
                bcol = mix(mix(BR, BRL, np.clip(r_, 0, 1)), BRD, np.clip(-r_, 0, 1))
                col[q] = bcol[q]
                col = mix(col, INK, .85 * (g(s - a, .25) + g(s - b, .25)))

        elif key == 'pommel':
            # Faceted black iron pommel with bronze collar at top (v=0) and bronze edges
            col = mix(mix(IR, IRL, np.clip(r_, 0, 1)), IRD, np.clip(-r_, 0, 1))
            col = mix(col, IRS, .55 * g(v - .42, .08))
            col = mix(col, BR, np.clip((.18 - v) * 8, 0, 1))
            col = mix(col, BRL, .5 * g(v - .08, .05))
            # Facet ridge lines
            fr = np.abs((u * 6.0) % 1.0 - .5)
            col = mix(col, BR, .7 * g(fr - .5, .04))
            col = mix(col, INK, .8 * g(v - .18, .03))

        elif key == 'laurel':
            # Golden bronze laurel wreath ring
            col = mix(mix(BR, BRL, np.clip(np.sin(v * pi), 0, 1)), BRD, np.abs(v - .5) * 1.4)
            col = mix(col, BRS, .6 * g(v - .35, .12))
            col = mix(col, INK, .85 * (g(v, .06) + g(v - 1.0, .06)))
            # Engraved chevron laurel leaves repeating around u (10 leaves)
            lu = (u * 10.0) % 1.0
            lv = (v - .5) * 2.0
            leaf = np.abs(lu - .5 - np.abs(lv) * .45)
            col = mix(col, BRD, .75 * g(leaf, .06) * (np.abs(lv) < .78))
            col = mix(col, BRS, .65 * g(leaf - .12, .08) * (np.abs(lv) < .72))

        elif key == 'bowl':
            # Chunky volcanic basalt / black iron brazier with branching glowing orange lava cracks!
            # v = 0 is top rim, v = 1 is bottom base
            col = mix(mix(IR, IRL, np.clip(r_, 0, 1) * (1 - v * .5)), IRD, np.clip(-r_, 0, 1) + v * .35)
            # Faceted vertical rock creases (8 sides)
            fac = np.abs((u * 8.0) % 1.0 - .5)
            col = mix(col, IRL, .45 * g(fac - .46, .05))
            col = mix(col, INK, .65 * g(fac, .04))
            # Molten orange rim glow at very top (v < 0.14)
            rim = np.clip((.16 - v) / .16, 0, 1)
            col = mix(col, LAVA_D, rim * .9)
            col = mix(col, LAVA_M, rim ** 1.6)
            col = mix(col, LAVA_L, rim ** 3.0)
            glow = np.maximum(glow, rim ** 1.4 * 255.0)
            # Jagged vertical glowing lava cracks running down from top rim
            for c0, amp, freq, depth in ((.12, .025, 11.0, .82), (.37, .03, 9.0, .74), (.62, .022, 13.0, .86), (.87, .028, 10.0, .78)):
                du = ((u - c0 + .5) % 1.0 - .5) + amp * np.sin(v * freq + c0 * 20)
                fade = np.clip((depth - v) / .22, 0, 1)
                crk = g(du, .016) * fade
                crk_c = g(du, .007) * fade
                col = mix(col, LAVA_D, g(du, .032) * fade * .85)
                col = mix(col, LAVA_M, crk)
                col = mix(col, LAVA_L, crk_c)
                glow = np.maximum(glow, crk * 255.0)

        elif key == 'lava':
            # Glowing molten coal bed inside top of the bowl (radial gradient from center)
            rad = np.hypot(u - .5, v - .5) * 2.0
            ang = np.arctan2(v - .5, u - .5)
            col = mix(LAVA_W, LAVA_L, np.clip(rad * 1.1, 0, 1))
            col = mix(col, LAVA_M, np.clip((rad - .35) * 1.5, 0, 1))
            col = mix(col, LAVA_D, np.clip((rad - .70) * 2.5, 0, 1))
            # Dark floating ash crust chunks near outer edge
            crust = (np.sin(ang * 5 + rad * 4) * np.cos(ang * 3 - rad * 6) > .35) & (rad > .45) & (rad < .92)
            col[crust] = IRD
            glow = np.where(crust, 40.0, np.clip(1.15 - rad * .6, 0, 1) * 255.0)

        elif key == 'flame':
            # Solid painted stylized flame! v=0 is flame tip, v=1 is hot base in bowl
            # White-yellow core at base -> golden yellow -> vivid orange -> deep red-orange at tips
            core = np.clip(v ** .85, 0, 1)
            swirl = .08 * np.sin(v * 10.0 + u * 4 * pi)
            t = np.clip(core + swirl, 0, 1)
            col = mix(LAVA_D, LAVA_M, np.clip(t * 2.0, 0, 1))
            col = mix(col, LAVA_L, np.clip((t - .35) * 2.0, 0, 1))
            col = mix(col, LAVA_W, np.clip((t - .72) * 3.5, 0, 1))
            # Bright vertical stylized flame streaks
            streak = .5 + .5 * np.sin(u * 6 * pi + v * 4.0)
            col = mix(col, LAVA_L, streak * .28 * (1 - v * .3))
            glow = np.clip(.75 + .25 * t, 0, 1) * 255.0

        elif key == 'ribbon':
            # Deep crimson cloth ribbon with charred bottom tip and subtle folds
            col = mix(CR, CRL, .55 * np.sin(u * pi) * (1 - v * .4))
            col = mix(col, CRD, .6 * np.abs(u - .5) * 2.0)
            # Charred dark tip (v > 0.72)
            ch = np.clip((v - .68) / .28, 0, 1)
            col = mix(col, IRD, ch * .85)
            col = mix(col, BR, .55 * (g(u, .06) + g(u - 1.0, .06)) * (1 - ch))

        im = np.uint8(np.clip(col, 0, 255))
        canvas.paste(Image.fromarray(np.pad(im, ((8, 8), (8, 8), (0, 0)), mode='edge')), (x - 8, y - 8))
        mask.paste(Image.fromarray(np.pad(np.uint8(np.clip(glow, 0, 255)), 8, mode='edge')), (x - 8, y - 8))

    canvas.save(os.path.join(HERE, 'mage_weapon-g3.png'))
    mask.convert('RGB').save(os.path.join(HERE, 'mage_weapon-g3_glow.png'))
    print("PAINTED WEAPON G3")

if '--paint' in sys.argv:
    paint()
    sys.exit()

import bpy
from mathutils import Vector as V, Matrix, Quaternion

def lerp(a, b, t): return a + (b - a) * t
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def uv(isl, u, v):
    x, y, w, h = ISL[isl]
    return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2])
        w = {k: x for k, x in w.items() if x > .004}
        k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0])
            ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]
            U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i]))
                    for t in ((a, b, c), (a, c, d)): m.tri([k[0] for k in t], [k[1] for k in t], flat)
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3
                q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s
                tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# Exact grip of Mage Grade 1 / Grade 2 staff
G, D = np.array([-41.98, -18.95, 97.7]), nrm((.3924, -.5409, .7439))
E2 = nrm(np.array([0, 1, 0]) - D * D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1*p[0] + E2*p[1] + D*p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}

def staff(lod):
    m = Mesh(); low = lod == 2

    def lathe(rows, n, key, lo, hi, flat=False, grp=None):
        P = [[(r * sin(f), -r * cos(f), s) for f in np.linspace(-pi, pi, n + 1)] for s, r in rows]
        T = [[uv(key, i / n, (hi - s) / (hi - lo)) for i in range(n + 1)] for s, r in rows]
        m.grid(P, T, HAND, lambda p: (0, 0, p[2]), grp=grp, flat=flat)

    # 1. Straight black iron shaft + leather grip + bronze collars
    if low:
        lathe([(-58, 0), (-51, 3.2), (-46, 1.8), (38, 1.9)], 4, 'shaft', S0, S1)
    else:
        lathe([(-46, 2.2), (-43.8, 2.5), (-43.4, 1.7), (-19.2, 1.7), (-18.0, 2.25), (13.8, 2.25), (15.2, 1.7),
               (30.5, 1.7), (31.0, 2.3), (36.2, 2.3), (36.6, 2.7), (38.5, 2.7)], 6, 'shaft', S0, S1, grp="+shaft")
        # Faceted bottom pommel (-46 down to -58.5)
        lathe([(-46.0, 2.2), (-48.5, 2.6), (-52.5, 3.8), (-58.5, 0.0)], 6, 'pommel', -58.5, -46.0, flat=True)

    # 2. Flowing crimson ribbon tails tied below the laurel ring (double-sided)
    if not low:
        for side, dx, dy, ln, wd in ((1, 2.2, 0.4, 17.5, 1.7), (-1, 1.8, -0.9, 13.5, 1.4)):
            V_ = [0, .33, .67, 1.0]
            R_ = []
            for t in V_:
                cx = dx + side * (2.6 * t + 2.2 * t * t) + 1.8 * t
                cy = dy + side * 1.4 * t
                cz = 34.0 - ln * t
                w_ = wd * (1.0 - .45 * t)
                R_.append([(cx, cy - w_, cz), (cx + w_*.3, cy, cz), (cx, cy + w_, cz)])
            U_ = [[uv('ribbon', i/2, t) for i in range(3)] for t in V_]
            m.grid(R_, U_, HAND, (0, 0, 28), back=lambda u, v: uv('ribbon', u, v))

    # 3. Golden-bronze laurel wreath collar ring (z = 38..44)
    n_ring = 6 if low else 10
    if low:
        lathe([(38.5, 3.0), (40.5, 8.6), (43.5, 8.6), (44.5, 4.5)], n_ring, 'laurel', 38.5, 44.5, flat=True)
    else:
        lathe([(38.2, 2.6), (39.0, 7.6), (40.2, 9.2), (42.4, 9.2), (43.8, 7.4), (44.2, 4.8)], n_ring, 'laurel', 38.2, 44.2, flat=True)

    # 4. Chunky faceted volcanic black iron/stone fire bowl (z = 43.8..60.5)
    n_bowl = 6 if low else 8
    ang = np.linspace(-pi, pi, n_bowl + 1)
    # Jagged rim height variations for organic volcanic rock silhouette
    jag = [0.0, 1.6, -0.6, 1.4, -0.4, 1.8, -0.5, 1.2, 0.0] if not low else [0.0] * (n_bowl + 1)
    brows = [(44.0, 5.4), (52.5, 8.6), (60.2, 10.6), (59.2, 7.4)] if not low else [(44.0, 5.4), (60.0, 10.4)]
    P_bowl, T_bowl = [], []
    for ri, (z0, r0) in enumerate(brows):
        row_p, row_t = [], []
        for i, f in enumerate(ang):
            dz = jag[i] * (1.0 if ri >= 2 else .35 if ri == 1 else 0.0)
            dr = (0.6 if i % 2 == 1 and not low else 0.0) * (ri / max(1, len(brows) - 1))
            row_p.append(((r0 + dr) * sin(f), -(r0 + dr) * cos(f), z0 + dz))
            row_t.append(uv('bowl', i / n_bowl, (61.5 - (z0 + dz)) / 18.0))
        P_bowl.append(row_p); T_bowl.append(row_t)
    m.grid(P_bowl, T_bowl, HAND, lambda p: (0, 0, p[2]), flat=True)

    # Molten lava bed cap inside top of bowl (z = 59.2)
    P_cap = [[(7.5 * sin(f), -7.5 * cos(f), 59.2) for f in ang], [(0.0, 0.0, 60.2)] * (n_bowl + 1)]
    T_cap = [[uv('lava', .5 + .48 * sin(f), .5 - .48 * cos(f)) for f in ang], [uv('lava', .5, .5)] * (n_bowl + 1)]
    m.grid(P_cap, T_cap, HAND, (0, 0, 55.0))

    # 5. Big Sculpted Solid Stylized Flame rising from the bowl (z = 58.5..86.5)!
    def flame_tongue(cx, cy, z0, h, rmax, bend_x, bend_y, n_seg, n_rad):
        rows_p, rows_t = [], []
        ts = np.linspace(0, 1, n_seg + 1)
        A = np.linspace(-pi, pi, n_rad + 1)
        for t in ts:
            # Flame profile: swells slightly near bottom, tapers to sharp licking tip with S-curve
            rad = rmax * (math.sin(t * pi * .85) ** .72) * (1.0 - t) ** .35
            if t == 0: rad = rmax * .65
            if t == 1: rad = 0.0
            sx = cx + bend_x * math.sin(t * pi * 1.15) + bend_x * .35 * t * t
            sy = cy + bend_y * math.sin(t * pi)
            sz = z0 + h * t
            # Slightly flattened/sculpted cross-section
            rows_p.append([(sx + rad * cos(a), sy + rad * .78 * sin(a), sz) for a in A])
            rows_t.append([uv('flame', i / n_rad, 1.0 - t) for i in range(n_rad + 1)])
        m.grid(rows_p, rows_t, HAND, lambda p: (cx, cy, p[2] - 2.0))

    if low:
        flame_tongue(0, 0, 59.0, 27.0, 6.8, 1.8, 0.5, 3, 4)
    else:
        # Main tall central curling flame
        flame_tongue(0.0, 0.0, 58.8, 28.0, 6.4, 2.6, 0.6, 6, 7)
        # Left & right secondary flame tongues licking outward
        flame_tongue(-3.2, -0.6, 59.0, 17.5, 3.6, -3.0, -0.5, 4, 5)
        flame_tongue(3.4, 0.5, 59.0, 15.5, 3.4, 2.8, 0.6, 4, 5)
        flame_tongue(0.3, -2.5, 59.0, 13.0, 2.8, -1.2, -2.0, 3, 5)

    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../staff-water/mage_female_weapon_g1_hq.fbx"))
LIMIT = {"weapon_g3": (900, 120)}

def make(M, name, arm, mat):
    me = bpy.data.meshes.new(name); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}
    me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
    for p, u, fl in zip(me.polygons, M.uv, M.flat):
        p.use_smooth = not fl
        for l, q in zip(p.loop_indices, u): lay[l].uv = q
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); G_ = {}
    for i in used:
        s = sum(M.w[i].values())
        for b, w in M.w[i].items():
            assert b in arm.data.bones, b
            G_[b] = G_.get(b) or ob.vertex_groups.new(name=b); G_[b].add([ix[i]], w / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_mage_weapon_g3"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g3.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g3_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .9
    obs = []
    for piece, fn in {"weapon_g3": staff}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"mage_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob)
            n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]
            W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights",
                  "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD",
                  "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b)*c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g3.blend"), compress=True); print("SAVED WEAPON G3")

main()

if '--nosheet' in sys.argv: sys.exit()
s = bpy.context.scene
own = [o for o in s.objects if o.type == 'MESH']
for o in own: o.hide_viewport = False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 900
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "../g1/mage_female_gloves_g1_hq.fbx"))
glove = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, "../g1/mage_g1.png"))
gb = gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Roughness"].default_value = .8; gm.node_tree.links.new(tx.outputs[0], gb.inputs["Base Color"])
for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"

def shot(wd, mid, sc, show, turn=0, tilt=0, h=H, hand=False, world=False):
    for o in own: o.hide_render = o.name != show
    for o in glove: o.hide_render = not hand
    r = Quaternion(D, math.radians(turn)) @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-tilt), 3, 'X')
    if world: R = Matrix.Rotation(math.radians(35), 3, 'X')
    cam.matrix_world = Matrix.Translation(G + D * mid + R.col[2] * 1000) @ R.to_4x4()
    cam.data.ortho_scale = sc * max(wd, h) / h
    k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, h; p = os.path.join(HERE, "sheet.png"); s.render.filepath = p
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"
    A = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]
    return np.concatenate([A[..., :3] * al + np.array([35, 44, 63]) / 255 * (1 - al), np.ones_like(al)], 2)

n = "mage_female_weapon_g3_hq"; mid = 14.0
out = [shot(290, mid, 155, n), shot(170, mid, 155, n, -90), shot(290, mid, 155, n, 180), shot(290, mid, 155, n, -35, 28),
       shot(560, 62, 58, n), shot(380, 62, 58, n, -55, 22),
       np.concatenate([shot(400, 2, 42, n, 0, 0, 540, True), shot(400, 28, 82, n, 0, 0, 360, True, True)], 0),
       shot(290, mid, 155, n + "_lod2")]
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET WEAPON G3")
