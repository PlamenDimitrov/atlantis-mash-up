"""Frost Keel (sword), grade 4 (5 Revnsfjord). blender -b --factory-startup --python build.py   (method, armature and grip from ../weapon-g3)"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

# x along the blade to the tip, d across the flat side (same scale as weapon-g3)
def T(x): return 14.5 + (x - 378)*.0901
def A(d): return d*.11

ISL = dict(blade=(8, 8, 496, 176), guard=(8, 200, 240, 140), pommel=(264, 200, 140, 140), iron=(420, 200, 84, 62), dark=(420, 278, 84, 62), grip=(8, 356, 240, 140), wood=(264, 356, 240, 140))
BOX = dict(blade=(450, -116, 1620, 116), guard=(0, 380, 240, 500), pommel=(-1, -1, 1, 1))       # the guard is painted (|d|, x)
# (x, left edge, right edge, left shoulder, right shoulder, thickness): slightly uneven ice
STATIONS = [(437, -98, 98, -58, 56, 2.0), (560, -84, 86, -62, 50, 2.3), (640, -108, 104, -56, 62, 2.5), (705, -84, 82, -50, 56, 2.1), (860, -90, 86, -62, 50, 2.4), (930, -78, 88, -48, 60, 2.1), (1000, -92, 84, -60, 52, 2.4), (1130, -82, 90, -52, 60, 2.2),
            (1290, -86, 80, -60, 50, 2.4), (1420, -88, 88, -46, 46, 2.3), (1520, -56, 56, -22, 24, 1.7)]
TIP = 1612
CORE = [(437, 32), (1330, 25), (1440, 0)]       # old iron: x, half width
GUARD = [(0, 392, 490, 4.9), (26, 398, 464, 4.7), (64, 408, 447, 3.5), (118, 424, 446, 2.5), (130, 417, 459, 2.4), (152, 418, 472, 2.0), (224, 436, 492, 1.8), (232, 444, 488, 1.4)]       # d, low, high, half thickness
RUNE = dict(K=[[(-.7, -1), (-.7, 1)], [(.7, 1), (-.7, 0), (.7, -1)]], F=[[(-.6, -1), (-.6, 1), (.8, .4)], [(-.6, .4), (.8, -.2)]], S=[[(.7, 1), (-.6, .3), (.6, -.2), (-.7, -1)]], T=[[(0, -1), (0, 1)], [(-.9, .3), (0, 1), (.9, .3)]],
            O=[[(-.8, -1), (.7, .3), (0, 1), (-.7, .3), (.8, -1)]], M=[[(-.8, -1), (-.8, 1), (0, .2), (.8, 1), (.8, -1)]], P=[[(-.5, -1), (-.5, 1)], [(-.5, .6), (.7, 0), (-.5, -.6)]])
WORD = "OTPMOTSFK"

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    S = 4; canvas = np.zeros((512, 512, 3)); glow = np.zeros((512, 512)); rgb = lambda h: np.array(list(bytes.fromhex(h)), float)
    def mix(a, b, t): return a + (b - a)*np.clip(t, 0, 1)[..., None]
    def bump(x, c, w): return np.exp(-((x - c)/w)**2)
    def step(x, e, w): return np.clip((x - e)/w + .5, 0, 1)
    def put(key, col, gl=None):
        x, y, w, h = ISL[key]; down = lambda a: a.reshape(h, S, w, S, -1).mean((1, 3)); canvas[y-8:y+h+8, x-8:x+w+8] = np.pad(down(col), ((8, 8), (8, 8), (0, 0)), "edge")
        if gl is not None: glow[y-8:y+h+8, x-8:x+w+8] = np.pad(down(gl)[..., 0], 8, "edge")
    def grid(key): x, y, w, h = ISL[key]; v, u = np.mgrid[0:h*S, 0:w*S]; a, b, c, d = BOX.get(key, (0, 0, 1, 1)); return a + (u + .5)/(w*S)*(c - a), b + (v + .5)/(h*S)*(d - b)
    def draw(key, polys, width=None, blur=0):        # width in texture pixels, None = filled
        x, y, w, h = ISL[key]; a, b, c, d = BOX.get(key, (0, 0, 1, 1)); im = Image.new("L", (w*S, h*S)); dr = ImageDraw.Draw(im)
        for p in polys:
            q = [((q[0] - a)/(c - a)*w*S, (q[1] - b)/(d - b)*h*S) for q in p]
            if width: dr.line(q, 255, max(1, int(width*S)), "curve")
            else: dr.polygon(q, 255)
        return np.array(im.filter(ImageFilter.GaussianBlur(blur*S)) if blur else im, float)/255
    rng = np.random.default_rng(11); INK = rgb("17191d")
    IR_D, IR_M, IR_L, IR_X = rgb("33363c"), rgb("595e66"), rgb("8b929b"), rgb("cfd6dc")
    IC_D, IC_M, IC_L, IC_X = rgb("66a9c6"), rgb("a2d3e3"), rgb("d0edf6"), rgb("f6feff"); WHITE = rgb("ffffff")

    # ---- blade: pale ice with facets round the iron core
    x, d = grid("blade"); X = [s[0] for s in STATIONS] + [TIP]; I = lambda k, end: np.interp(x, X, [s[k] for s in STATIONS] + [end]); eL, eR, sL, sR = I(1, 0), I(2, 0), I(3, 0), I(4, 0); edge = np.minimum(d - eL, eR - d)
    tone = lambda t: np.where((t < .5)[..., None], mix(IC_D, IC_M, t*2), mix(IC_M, IC_L, t*2 - 1)); seg = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); outer = (d < sL) | (d > sR)
    tl, tr, il, ir = (rng.permutation(np.linspace(a, b, len(X)))[seg] for a, b in ((.62, .98), (.5, .9), (.3, .62), (.22, .55)))
    t = np.where(d < 0, np.where(outer, tl, il), np.where(outer, tr, ir)); col = tone(t)
    for _ in range(26):       # clean painted facets inside the ice
        cx, cy, l = rng.uniform(470, 1540), rng.uniform(28, 82)*rng.choice((-1, 1)), rng.uniform(40, 110); P = [(cx - l, cy + rng.uniform(-14, 14)), (cx + rng.uniform(-20, 20), cy - rng.uniform(10, 24)), (cx + l, cy + rng.uniform(-14, 14)), (cx + rng.uniform(-20, 20), cy + rng.uniform(8, 20))]
        col = mix(col, IC_X if rng.random() < .55 else IC_D, .34*draw("blade", [P], blur=.3))
    sh = [[(s[0], s[k]) for s in STATIONS] + [(TIP, 0)] for k in (3, 4)]; col = mix(col, IC_X, .75*draw("blade", sh, 1.3)); col = mix(col, IC_X, .6*draw("blade", [[(s[0], s[1 + k]), (s[0], s[3 + k])] for s in STATIONS[1:] for k in (0, 1)], 1.0))
    col = mix(col, IC_D, .5*bump(edge, 11, 3.5)); col = mix(col, WHITE, .95*step(8 - edge, 0, 2.5))
    cr = [[(640, -104), (668, -72), (655, -52), (700, -36)], [(930, 86), (905, 62), (930, 46), (912, 30)], [(1130, 88), (1165, 64), (1150, 44), (1188, 30)], [(1290, -84), (1262, -58), (1282, -40)], [(1520, 40), (1488, 20), (1500, 0), (1462, -14)], [(560, 82), (590, 58), (578, 40)]]
    cr += [[p[1], (p[1][0] - 26, p[1][1]*.72)] for p in cr]; col = mix(col, IC_D, .5*draw("blade", [[(a + 5, b + 2) for a, b in p] for p in cr], 1.6)); col = mix(col, WHITE, draw("blade", cr, 1.2))
    hw = np.interp(x, [c[0] for c in CORE], [c[1] for c in CORE]); a = abs(d); inside = step(hw - a, 0, 1.5)*(x < 1440)
    col = mix(col, rgb("3f86a8"), .75*np.exp(-np.maximum(a - hw, 0)/7)*(x < 1452)); irn = mix(IR_M, IR_D, .35 + .5*a/32 + .25*(d > 0)); irn = mix(irn, IR_L, .7*bump(a, hw - 5, 2.2)); irn = mix(irn, INK, .9*step(a, hw - 2.2, 1.6)); irn = mix(irn, IR_L, .35*draw("blade", [[(q, w), (q + 26, w + 3)] for q, w in zip(rng.uniform(470, 1330, 24), rng.uniform(-20, 20, 24))], .7)); col = mix(col, irn, inside)
    R = [[(560 + i*84 + q*25, p*13.5) for p, q in L] for i, k in enumerate(WORD) for L in RUNE[k]]
    halo = draw("blade", R, 6, 2.2); r1, r2 = draw("blade", R, 3.4), draw("blade", R, 1.5); col = mix(col, rgb("1f6f98"), .8*halo*inside); col = mix(col, rgb("52cdf6"), r1); col = mix(col, rgb("e4fbff"), .9*r2)
    put("blade", col, np.clip(np.maximum(255*np.maximum(r1, .3*halo*inside), 62*np.exp(-np.maximum(edge, 0)/9)*(1 - inside)), 0, 255))

    # ---- guard: an iron middle and two small oars, painted for both sides at once
    a, x = grid("guard"); lo, hi = (np.interp(a, [g[0] for g in GUARD], [g[k] for g in GUARD]) for k in (1, 2)); v = (x - lo)/(hi - lo)
    WO_D, WO_M, WO_L = rgb("4b3222"), rgb("8a6242"), rgb("c39a6c"); irn = mix(IR_M, IR_D, .9*(v < .5)*(1 - v)); irn = mix(irn, IR_L, .9*step(v, .58, .1)*step(.92 - v, 0, .1)); irn = mix(irn, IR_X, .85*bump(v, .86, .07)); irn = mix(irn, INK, .8*(step(.07 - v, 0, .05) + step(v, .96, .05)))
    w = mix(WO_M, WO_L, .55*step(v, .5, .08)); w = mix(w, WO_D, .85*draw("guard", [[(128, 424 + k*9 + rng.uniform(-3, 3)), (175, 429 + k*9), (236, 440 + k*9.5)] for k in range(-1, 6)], 1.1)); w = mix(w, WO_L, .8*draw("guard", [[(128, 427.5 + k*9), (175, 432 + k*9), (236, 443 + k*9.5)] for k in range(-1, 6)], .9)); w = mix(w, INK, .75*(step(.08 - v, 0, .06) + step(v, .93, .06))); w = mix(w, rgb("e0bd8c"), .8*bump(a, 228, 4))
    ton = [(112, 424), (150, 428), (188, 452), (150, 462), (112, 448)]; m = np.maximum(step(120 - a, 0, 1), draw("guard", [ton])); w = mix(w, INK, .85*draw("guard", [ton + ton[:1]], 4)); col = mix(w, irn, m); col = mix(col, IR_X, .8*draw("guard", [[(118, 445), (150, 458), (184, 452)]], 1.4))
    col = mix(col, INK, .9*draw("guard", [[(-9, 440), (0, 424), (15, 440), (0, 458), (-9, 440)]], 4)); col = mix(col, rgb("a9824c"), draw("guard", [[(-9, 440), (0, 426), (13, 440), (0, 456)]])); col = mix(col, rgb("ecd09a"), draw("guard", [[(0, 440), (0, 456), (13, 440)]]))
    for q in (38, 92):
        r = np.hypot((a - q)*1.0, (x - 431)*.82); col = mix(col, INK, step(8.5 - r, 0, 1.5)); col = mix(col, rgb("a9824c"), step(6.5 - r, 0, 1.5)); col = mix(col, rgb("ecd09a"), step(3 - np.hypot(a - q + 1.5, x - 433), 0, 1.5))
    put("guard", col)

    # ---- round iron pommel with a painted knot
    u, v = grid("pommel"); r = np.hypot(u, v); col = mix(IR_M, IR_L, .6 - .7*v - .3*u*0); col = mix(col, IR_X, .8*bump(r, .9, .05)*(v < .3)); col = mix(col, INK, .9*bump(r, .76, .045)); col = mix(col, IR_D, .85*step(.73 - r, 0, .03))
    q = np.linspace(0, 2*pi, 121); K = [(.6*sin(2*k)*cos(k)*1.05, .6*sin(2*k)*sin(k)*1.05) for k in q]; O = [(.36*cos(k), .36*sin(k)) for k in q]
    for L in (O, K): col = mix(col, INK, draw("pommel", [L], 13)); col = mix(col, rgb("a98a5c"), draw("pommel", [L], 8)); col = mix(col, rgb("e6cf9e"), draw("pommel", [[(a_ - .012, b_ - .02) for a_, b_ in L]], 2.4))
    P = [[(.36*cos(k), .36*sin(k)) for k in np.linspace(c - .28, c + .28, 9)] for c in (.25*pi - .3, .75*pi - .3, 1.25*pi - .3, 1.75*pi - .3)]; col = mix(col, INK, draw("pommel", P, 13)); col = mix(col, rgb("a98a5c"), draw("pommel", P, 8)); col = mix(col, rgb("e6cf9e"), draw("pommel", P, 2.2)); put("pommel", col)

    # ---- rope grip: thick turns with twisted strands, one strap crossing them
    u, v = grid("grip"); p = (v*7 + u) % 1; n = np.floor(v*7 + u); s = (u*9 + p*1.1) % 1; col = mix(rgb("7c5a34"), rgb("bf9760"), np.sin(pi*p)*1.1); col = mix(col, rgb("5e4225"), .8*(bump(s, 0, .13) + bump(s, 1, .13))); col = mix(col, rgb("e6c68e"), .7*bump(s, .42, .16)*np.sin(pi*p)); col = mix(col, rgb("24170d"), .95*(bump(p, 0, .1) + bump(p, 1, .1)))
    q = (v*2.5 - u) % 1; b = np.abs(q - .5); col = mix(col, rgb("24170d"), .9*step(.105 - b, 0, .02)); col = mix(col, mix(rgb("5e3f2b"), rgb("a57c58"), bump(q, .47, .05)), step(.08 - b, 0, .02)); put("grip", col)
    u, v = grid("iron"); col = mix(IR_L, IR_D, abs(v - .4)*1.6); col = mix(col, IR_X, .8*bump(v, .36, .08)); col = mix(col, INK, .7*(bump(v, 0, .06) + bump(v, 1, .06))); put("iron", col)
    u, v = grid("dark"); put("dark", mix(IR_M, IR_D, v)); u, v = grid("wood"); col = mix(WO_M, WO_D, abs(v - .4)*1.2); col = mix(col, WO_D, .6*(np.sin(v*40 + np.sin(u*7)) > .75)); put("wood", col)
    for a, f in ((canvas, ""), (glow, "_glow")): Image.fromarray(np.uint8(np.clip(a, 0, 255))).convert("RGB").save(os.path.join(HERE, f"warrior_weapon-g4{f}.png"))

if "--paint" in sys.argv: paint(); sys.exit()

import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion

def uv(key, u, v): x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, px, py): x0, y0, x1, y1 = BOX[key]; return uv(key, (px - x0)/(x1 - x0), (py - y0)/(y1 - y0))
def skin(F, rings, closed=True, flat=True):       # rings of (point, uv); triangles between them
    for r0, r1 in zip(rings, rings[1:]):
        n = len(r0)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for t in ((r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])): F.append(([p for p, _ in t], [u for _, u in t], flat))

def blade(lod):
    F, R = [], []; B = lambda x, d, b: ((A(-d), b, T(x)), proj("blade", x, d))
    for i in ((0, 2, 3, 9, 10) if lod else range(len(STATIONS))):
        x, l, r, sl, sr, th = STATIONS[i]; R.append([B(x, l, 0), B(x, 0, th + .6), B(x, r, 0), B(x, 0, -th - .6)] if lod else [B(x, l, 0), B(x, sl, th), B(x, 0, th + .5), B(x, sr, th), B(x, r, 0), B(x, sr, -th), B(x, 0, -th - .5), B(x, sl, -th)])
    skin(F, R); n = len(R[0]); tip = B(TIP, 0, 0)
    for i in range(n): t = (R[-1][i], R[-1][(i + 1) % n], tip); F.append(([p for p, _ in t], [u for _, u in t], True))
    return F
def core(s):       # the iron stands a little out of the ice, its foot is inside it
    F = []; B = lambda x, d, b: ((A(-d), s*b, T(x)), proj("blade", x, d)); R = [[B(x, -w, 1.5), B(x, -w*.8, 3.2), B(x, w*.8, 3.2), B(x, w, 1.5)] for x, w in CORE[:2]]; skin(F, R, False); tip = B(1440, 0, 2.3)
    for i in range(3): t = (R[-1][i], R[-1][i + 1], tip); F.append(([p for p, _ in t], [u for _, u in t], True))
    return F
def guard(lod):
    F, R = [], []; st = [GUARD[i] for i in ((0, 3, 6) if lod else range(len(GUARD)))]
    for s, g in [(-1, g) for g in st[:0:-1]] + [(1, g) for g in st]:
        d, lo, hi, th = g; m = (lo + hi)/2; P = lambda x, b: ((A(-s*d), b, T(x)), proj("guard", d, x)); q = lo + .12*(hi - lo), hi - .12*(hi - lo)
        R.append([P(lo, 0), P(m, th), P(hi, 0), P(m, -th)] if lod else [P(lo, .55*th), P(m, th), P(hi, .55*th), P(hi, -.55*th), P(m, -th), P(lo, -.55*th)])
    skin(F, R)
    for r in (R[0], R[-1]):
        for i in range(1, len(r) - 1): t = (r[0], r[i], r[i + 1]); F.append(([p for p, _ in t], [u for _, u in t], True))
    return F
def lathe(rows, n, key, flat=False): F = []; skin(F, [[((r*cos(2*pi*i/n), r*sin(2*pi*i/n), t), uv(key, i/n, j/(len(rows) - 1))) for i in range(n + 1)] for j, (t, r) in enumerate(rows)], False, flat); return F
def pommel(lod):
    F = []; n = 6 if lod else 14; c, R = -19.2, 5.6; Q = lambda r, b, i: ((r*sin(2*pi*i/n), b, c + r*cos(2*pi*i/n)), proj("pommel", r/R*sin(2*pi*i/n), -r/R*cos(2*pi*i/n)))
    for s in (1, -1): skin(F, [[Q(r, s*b, i) for i in range(n + 1)] for r, b in (((R, 1.8), (0, 2.8)) if lod else ((R, 1.8), (.76*R, 2.7), (0, 3.1)))], False)
    skin(F, [[(Q(R, b, i)[0], uv("iron", i/n, v)) for i in range(n + 1)] for b, v in ((1.8, .1), (-1.8, .9))], False); return F
def sword(lod):
    if lod: return [blade(2), guard(2), lathe([(-14.5, 2.7), (17.0, 2.7)], 4, "grip"), pommel(2)]
    return [blade(0), core(1), core(-1), guard(0), lathe([(-12.0, 2.55), (-7, 2.75), (0, 2.7), (7, 2.75), (13.4, 2.6)], 8, "grip"), lathe([(12.6, 2.5), (13.0, 3.6), (16.6, 3.6), (17.4, 2.5)], 8, "iron", True), lathe([(-14.4, 2.6), (-14.0, 3.5), (-11.8, 3.5), (-11.4, 2.5)], 8, "iron", True), pommel(0)]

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
    mat = bpy.data.materials.new("M_warrior_weapon_g4"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g4.png")); e.image = bpy.data.images.load(os.path.join(HERE, "warrior_weapon-g4_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75
    obs = []
    for lod in (0, 2):
        ob = make(sword(lod), "warrior_male_weapon_g4_hq" + ("_lod2" if lod else ""), arm, mat, G); obs.append(ob)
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g4.blend"), compress=True); print("SAVED")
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
    gl_fbx, gl_tex = (os.path.join(HERE, "../g4", f) for f in ("warrior_male_gloves_g4_hq.fbx", "warrior_g4.png"))
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=gl_fbx)
    new = [o for o in bpy.data.objects if o not in before]; glove = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type == "ARMATURE": o.scale = (1, 1, 1)
    gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(gl_tex); gm.node_tree.links.new(tx.outputs[0], gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
    front = shot(520, 0, 0, 400, 62, 0, True); hand = [shot(520, 0, t, 700, 66, 6, hand=True) for t in (0, 180)]
    out = [shot(410, 0, 0), shot(150, 0, 90), shot(410, 0, 180), shot(340, 0, -40), np.concatenate([hand[0], front], 0),
           np.concatenate([hand[1], shot(520, 0, 90, 400, 62, 6, hand=True)], 0), shot(410, 1, 0)]
    S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], H); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")

main()
