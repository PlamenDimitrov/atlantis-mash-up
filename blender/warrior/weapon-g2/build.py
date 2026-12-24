"""Styx Sword, grade 2. blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi
HERE = os.path.dirname(os.path.abspath(__file__))
# Shapes are pixels of the picture's flat side, cut out, turned and scaled 3x: x to the tip, d = distance from the blade axis.
def T(x): return 14.5 + (x - 378)*.0901          # cm along the sword from the hand; the guard starts above the fist
def A(d): return d*.11                           # cm across the flat
ISL = dict(blade=(8, 8, 496, 160), horn=(8, 184, 300, 96), guard=(324, 184, 150, 190), grip=(8, 296, 140, 130), pommel=(164, 296, 144, 130),
           bronze=(8, 442, 140, 56), dark=(164, 442, 144, 56))
BOX = dict(blade=(470, -112, 1620, 112), guard=(374, -98, 524, 98))
STATIONS = [(470,80),(490,85),(550,107),(610,92),(700,84),(870,80),(1000,87),(1100,97),(1200,102),(1290,97),(1400,78),(1500,50)]
TIP = 1615; BAND = 27                            # BAND: width of the polished edge
CHANNEL = [(470,54),(500,51),(600,44),(800,36),(1000,36),(1180,39),(1240,33),(1300,20),(1365,0),(1620,0)]
HORN = [(440,86,3.3),(441,116,3.35),(450,144,3.3),(470,169,3.1),(501,184,2.75),(535,186,2.25),(570,180,1.65),(605,178,1.05),(645,192,0)]   # x, d, radius in cm
GUARD = [(378,62),(398,92),(478,92),(492,58),(520,0)]
POMMEL = [(-11.6,2.9),(-12.4,3.4),(-15.6,4.9),(-16.2,6.0),(-18.6,6.0),(-21.6,5.0),(-23.7,2.9),(-24.5,0)]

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
    def grid(key):                               # picture coordinates where there is a BOX, else 0..1
        x, y, w, h = ISL[key]; v, u = np.mgrid[0:h*S, 0:w*S]; u = (u + .5)/(w*S); v = (v + .5)/(h*S)
        if key not in BOX: return u, v
        a, b, c, d = BOX[key]; return a + u*(c - a), b + v*(d - b)
    def lines(key, polys, width):
        x, y, w, h = ISL[key]; a, b, c, d = BOX.get(key, (0, 0, 1, 1)); im = Image.new("L", (w*S, h*S)); dr = ImageDraw.Draw(im)
        for p in polys: dr.line([((q[0] - a)/(c - a)*w*S, (q[1] - b)/(d - b)*h*S) for q in p], 255, int(width*S), "curve")
        return np.array(im, float)/255
    rng = np.random.default_rng(4)
    INK, BLACK, BLACK2 = rgb("1c1512"), rgb("2f2824"), rgb("5a4d44")
    LOW, MID, HIGH, SHINE = rgb("52351f"), rgb("8d6540"), rgb("bd9160"), rgb("f2d29c")
    # blade
    x, d = grid("blade"); a = abs(d); st = STATIONS + [(TIP, 0)]
    W = np.interp(x, *zip(*st)); C = np.interp(x, *zip(*CHANNEL)); e = W - a
    col = mix(BLACK, BLACK2, .15 + .75*(1 - (a - C)/np.maximum(W - BAND - C, 1)) - .35*(d > 0))
    col = mix(col, rgb("7d6e62"), .55*bump(a, 0, 2.5)*(C <= 0) + .4*bump(e, BAND + 6, 2.5))
    marks = []
    for _ in range(26):
        mx = rng.uniform(520, 1500); md = rng.choice([-1, 1])*rng.uniform(45, 80); l = rng.uniform(12, 40); marks.append([(mx, md), (mx + l, md - l*rng.uniform(.1, .6))])
    col = mix(col, rgb("85766a"), .4*lines("blade", marks, .7))
    col = mix(col, rgb("5fae8a"), .55*bump(a, C, 11)*(C > 1))                       # green light on the black metal
    t = e/BAND
    br = mix(HIGH, MID, t*1.5); br = mix(br, LOW, (t - .55)*1.5); br = mix(br, SHINE, .8*bump(t, .22, .1)*(.55 + .45*np.sin(x/47)))
    br = mix(br, LOW, .22*(d > 0)); col = mix(col, br, step(BAND - e, 0, 1.5))
    col = mix(col, INK, .9*bump(e, BAND, 3))
    inside = step(C - a, 0, 2)*(C > 0)
    gr = mix(rgb("a9f5cf"), rgb("5cc497"), (a/np.maximum(C, 1))*.9 - .1 + .3*(d > 0)); gr = mix(gr, rgb("d8ffea"), step(x, 1180, 190)*.6)
    c = 12.0; keys = []; h0 = -20; u = 7.6
    for i in range(9):
        o = 528 + i*6*c; keys.append([(o + px*c, h0 + py*u) for px, py in ((6 if i < 8 else 4.6,5.2),(0,5.2),(0,0),(4.6,0),(4.6,3.5),(1.6,3.5),(1.6,1.75),(3,1.75))])
    maze = lines("blade", keys, 2.3)
    gr = mix(gr, rgb("226b52"), maze*.95)
    col = mix(col, gr, inside); col = mix(col, rgb("173a2e"), .9*bump(a, C + 1, 3)*(C > 2))
    gl = inside*(200 - 165*maze) + 60*bump(a, C, 9)*(C > 1)
    put("blade", col, gl)
    # horns: u along, v round (0 outer side of the bend, .25 and .75 the flat sides, .5 inner side)
    u, v = grid("horn"); k = np.cos(2*pi*v)
    col = mix(LOW, MID, .75 + .5*abs(np.sin(2*pi*v)) + .25*k - .35*(k < -.6)); col = mix(col, HIGH, .85*(bump(v, .2, .085) + bump(v, .8, .085)))
    col = mix(col, SHINE, .75*(bump(v, .19, .028) + bump(v, .81, .028))*step(u, .3, .5)); col = mix(col, rgb("38230f"), .75*step(-u, -.1, .16))
    for r in (.17, .24, .31): col = mix(col, rgb("38230f"), .75*bump(u, r + .012*k, .007)); col = mix(col, SHINE, .4*bump(u, r + .016 + .012*k, .007))
    col = mix(col, rgb("dcb27a"), .6*step(u, .86, .2)); put("horn", col)
    # guard block
    x, d = grid("guard"); a = abs(d)
    col = mix(BLACK2, BLACK, a/70 + .25*(d > 0)); col = mix(col, rgb("8d7c6e"), .7*bump(a, 0, 2.2)); col = mix(col, INK, .5*step(-x, -392, 14))
    col = mix(col, rgb("85766a"), .5*lines("guard", [[(415, -50), (436, -30)], [(452, 38), (470, 22)], [(408, 30), (424, 44)], [(440, -62), (455, -55)]], 1))
    e2 = np.interp(x, [478, 492, 520], [92, 58, 0]) - a                             # bronze trim on the pointed upper rim
    rim = (e2 < 13) & (x > 474); col[rim] = mix(HIGH, LOW, np.clip(e2/13, 0, 1))[rim]; col = mix(col, INK, .85*bump(e2, 14.5, 2.2)*(x > 472))
    col = mix(col, SHINE, .6*bump(e2, 4, 2)*(x > 474)); put("guard", col)
    # leather grip, wound crosswise
    u, v = grid("grip")
    p = (v*5.5 + u) % 1; col = mix(rgb("3a261b"), rgb("6d4a35"), .15 + .9*np.sin(pi*p)); col = mix(col, rgb("1d120d"), .9*(bump(p, 0, .07) + bump(p, 1, .07)))
    q = (v*2.75 - u*1) % 1; col = mix(col, rgb("1d120d"), .8*(bump(q, 0, .035) + bump(q, 1, .035))); col = mix(col, rgb("936a4d"), .6*bump(q, .06, .03))
    col = mix(col, rgb("8a634a"), .22*np.sin(v*400 + 9*np.sin(u*2*pi))*(p > .2)); put("grip", col)
    # pommel: v follows the rows of POMMEL
    u, v = grid("pommel"); n = len(POMMEL) - 1; r = v*n
    col = mix(BLACK2, BLACK, (r - .6)/1.4); disc = mix(HIGH, LOW, abs(r - 3.4)/1.1); dome = mix(MID, LOW, (r - 4.2)/2.6)
    col[r < 1] = MID; col[r >= 2] = disc[r >= 2]; col[r >= 4] = dome[r >= 4]
    for j in (1, 2, 4): col = mix(col, INK, .85*bump(r, j, .1))
    col = mix(col, SHINE, .75*bump(r, 3.05, .16) + .45*bump(r, .5, .2) + .35*bump(r, 4.6, .3))
    col = mix(col, LOW, .16*(1 - np.cos(4*pi*u))); put("pommel", col)
    u, v = grid("bronze"); col = mix(HIGH, LOW, abs(v - .42)*1.7); col = mix(col, SHINE, .75*bump(v, .4, .08)); col = mix(col, INK, .7*(bump(v, 0, .06) + bump(v, 1, .06))); put("bronze", col)
    u, v = grid("dark"); col = mix(BLACK2, BLACK, v*1.2); put("dark", col)
    Image.fromarray(np.uint8(np.clip(canvas, 0, 255))).save(os.path.join(HERE, "warrior_weapon-g2.png"))
    Image.fromarray(np.uint8(np.clip(glow, 0, 255))).save(os.path.join(HERE, "warrior_weapon-g2_glow.png"))

if "--paint" in sys.argv:
    paint(); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion

def uv(key, u, v):
    x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, px, py):
    x0, y0, x1, y1 = BOX[key]; return uv(key, (px - x0)/(x1 - x0), (py - y0)/(y1 - y0))

# Parts are lists of faces; a face is (points, uvs, flat). Points are (across a, thickness b, along t) in cm.
def blade(lod):
    F = []; rings = []
    for x, w in ([STATIONS[i] for i in (0, 2, 5, 8, 10)] if lod else STATIONS):
        th = 2.7 if x < 1300 else 2.7 - (x - 1300)*.0045; i = w - BAND
        r = [(-w, 0), (0, th), (w, 0), (0, -th)] if lod else [(-w, 0), (-i, th*.72), (0, th), (i, th*.72), (w, 0), (i, -th*.72), (0, -th), (-i, -th*.72)]
        rings.append([((A(-d), b, T(x)), proj("blade", x, d)) for d, b in r])
    n = len(rings[0]); face = lambda *q: F.append(([p for p, _ in q], [u for _, u in q], True))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n; face(r0[i], r0[j], r1[j]); face(r0[i], r1[j], r1[i])
    tip = ((0, 0, T(TIP)), proj("blade", TIP, 0))
    for i in range(n): face(rings[-1][i], rings[-1][(i+1) % n], tip)
    return F

def guard(lod):
    """The dark block: a ridge down the middle of both flat sides, walls round it."""
    half = [(378, 75), (485, 88), (520, 0)] if lod else GUARD
    out = [(x, -d) for x, d in half] + [(x, d) for x, d in half[-2::-1]]
    F = []; rim = 3.5; n = len(out); add = lambda P, U: F.append((P, U, True))
    p3 = lambda q, b: (A(-q[1]), b, T(q[0]))
    M, P = (440, 0), (378, 0)
    for s in (1, -1):
        for q, r in zip(out, out[1:]) if not lod else ((out[0], out[1]), (out[1], out[2]), (out[2], out[3]), (out[3], out[4]), (out[4], out[0])):
            add([p3(M, s*5.2), p3(q, s*rim), p3(r, s*rim)], [proj("guard", *M), proj("guard", *q), proj("guard", *r)])
        if not lod:
            for q in (out[0], out[-1]): add([p3(M, s*5.2), p3(P, s*4.6), p3(q, s*rim)], [proj("guard", *M), proj("guard", *P), proj("guard", *q)])
    if not lod:                                  # underside, round the collar
        add([p3(out[0], rim), p3(P, 4.6), p3(out[-1], rim)], [uv("dark", 0, .6), uv("dark", .5, .4), uv("dark", 1, .6)])
        add([p3(out[0], -rim), p3(P, -4.6), p3(out[-1], -rim)], [uv("dark", 0, .6), uv("dark", .5, .4), uv("dark", 1, .6)])
    for i in range(n):
        q, r = out[i], out[(i+1) % n]; k = "bronze" if min(q[0], r[0]) >= 478 else "dark"
        a, b, c, d = p3(q, rim), p3(r, rim), p3(r, -rim), p3(q, -rim); U = [uv(k, .1, .15), uv(k, .9, .15), uv(k, .9, .85), uv(k, .1, .85)]
        add([a, b, c], U[:3]); add([a, c, d], [U[0], U[2], U[3]])
    return F

def tube(rows, n, key, side, us, smooth=True):
    """rows: (x, d, radius cm) along a bent centre line in the flat plane."""
    F = []; R = []; c = [(A(d), T(x)) for x, d, _ in rows]
    for j, (x, d, r) in enumerate(rows):
        p, q = c[max(j-1, 0)], c[min(j+1, len(c)-1)]; ta, tt = q[0]-p[0], q[1]-p[1]; l = math.hypot(ta, tt); na, nt = tt/l, -ta/l   # normal to the outside of the bend
        R.append([((side*(c[j][0] + r*cos(2*pi*i/n)*na), r*sin(2*pi*i/n), c[j][1] + r*cos(2*pi*i/n)*nt), uv(key, *us(j, i/n))) for i in range(n + 1)])
    for j in range(len(R) - 1):
        for i in range(n):
            q = [R[j][i], R[j][i+1], R[j+1][i+1], R[j+1][i]]
            for tri in ([(0, 1, 2)] if rows[j+1][2] == 0 else [(0, 1, 2), (0, 2, 3)]): F.append(([q[k][0] for k in tri], [q[k][1] for k in tri], not smooth))
    return F

def horn(side, lod):
    rows = [(440,66,3.3)] + [HORN[i] for i in (3, 5, 8)] if lod else HORN; at = {(440,66,3.3): 0} | {h: i for i, h in enumerate(HORN)}; L = [0]
    for p, q in zip(HORN, HORN[1:]): L.append(L[-1] + math.hypot(A(q[1]-p[1]), T(q[0])-T(p[0])))
    return tube(rows, 4 if lod else 8, "horn", side, lambda j, v: (L[at[rows[j]]]/L[-1], v))

def ring(side):                                  # bronze collar where the horn leaves the block
    return tube([(438,90,3.8),(438,93,4.15),(438,104,4.15),(438,107,3.3)], 8, "bronze", side, lambda j, v: (v, (0, .2, .8, 1)[j]), True)

def lathe(rows, n, key, flat=True, v=None, column=False):
    """rows: (t, radius). A radius of 0 makes a point."""
    F = []; R = []
    for j, (t, r) in enumerate(rows):
        vv = v[j] if v else j/(len(rows) - 1)
        R.append([((r*cos(2*pi*i/n), r*sin(2*pi*i/n), t), vv) for i in range(n + 1)])
    def U(i, vv, seg):
        if column: return uv(key, (seg + (.08 if i == seg else .92))/8, vv)
        return uv(key, i/n, vv)
    for j in range(len(R) - 1):
        for i in range(n):
            q = [(R[j][i][0], U(i, R[j][i][1], i)), (R[j][i+1][0], U(i+1, R[j][i+1][1], i)), (R[j+1][i+1][0], U(i+1, R[j+1][i+1][1], i)), (R[j+1][i][0], U(i, R[j+1][i][1], i))]
            if rows[j][1] == 0: tris = [(q[0], q[2], q[3])]
            elif rows[j+1][1] == 0: tris = [(q[0], q[1], q[2])]
            else: tris = [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            for tri in tris: F.append(([p for p, _ in tri], [u for _, u in tri], flat))
    return F

def sword(lod):
    if lod:
        return [blade(2), guard(2), horn(1, 2), horn(-1, 2), lathe([(-12, 2.7), (15, 2.7)], 4, "grip", False),
                lathe([(-24.5, 0), (-17.4, 6.2), (-11.5, 2.8)], 4, "pommel", False, v=[1, .45, 0])]
    return [blade(0), guard(0), horn(1, 0), horn(-1, 0), ring(1), ring(-1),
            lathe([(-9.5, 2.7), (13, 2.7)], 8, "grip", False),
            lathe([(12.4, 2.6), (12.9, 3.6), (14.7, 3.6)], 8, "bronze", False),
            lathe([(-12, 2.8), (-11.4, 3.5), (-9.4, 3.5), (-8.8, 2.6)], 8, "bronze", False),
            lathe(POMMEL, 8, "pommel", False)]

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
    mat = bpy.data.materials.new("M_warrior_weapon_g2"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g2.png")); e.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g2_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for lod in (0, 2):
        ob = make(sword(lod), "warrior_male_weapon_g2_hq" + ("_lod2" if lod else ""), arm, mat, G); obs.append(ob)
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g2.blend"), compress=True); print("SAVED")
    sheet(obs, G)

def sheet(obs, G):
    s = bpy.context.scene; obs[1].hide_viewport = False
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    H = 1100; out = []; p = os.path.join(HERE, "sheet.png")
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
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "../g1/warrior_male_gloves_g1_hq.fbx"))
    new = [o for o in bpy.data.objects if o not in before]; glove = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type == "ARMATURE": o.scale = (1, 1, 1)
    gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(HERE, "../g1/warrior_g1.png")); gm.node_tree.links.new(tx.outputs[0], gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
    front = shot(520, 0, 0, 400, 62, 0, True); hand = [shot(520, 0, t, 700, 66, 6, hand=True) for t in (0, 180)]
    out = [shot(330, 0, 0), shot(180, 0, 90), shot(330, 0, 180), shot(300, 0, -40), np.concatenate([hand[0], front], 0),
           np.concatenate([hand[1], shot(520, 0, 90, 400, 62, 6, hand=True)], 0), shot(330, 1, 0)]
    S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], H); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")
main()
