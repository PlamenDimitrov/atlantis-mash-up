"""Lifebuoy Relic, grade 6 relic of the Medic. Grip, armature, export and sheet from ../weapon-g5/build.py.
blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))
ISL = dict(body=(8, 8, 104, 300), ring=(128, 8, 376, 96), ball=(128, 120, 150, 150), cross=(294, 120, 130, 130), gold=(440, 120, 60, 60), cord=(8, 324, 300, 28))
S0, S1 = -10.4, 19.4          # shaft along the staff axis (cm)
RC, RM, RT = 31.2, 8.4, 2.3   # lifebuoy: middle on the axis, radius of its ring, radius of the tube

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    import random
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    S = 4; PAD = 8
    A = Image.new("RGB", (512, 512), hx("#91601f")); GL = Image.new("L", (512, 512), 0)
    WH, WHD, WHL, WHX = hx("#e8e0d0"), hx("#b9ab9a"), hx("#fbf7ee"), hx("#87796b")       # white with warm grey shadows
    CO, COD, COL, COX = hx("#dc5a52"), hx("#a63a3c"), hx("#f59084"), hx("#6e2328")       # coral red
    GO, GOD, GOL, GOX, GOW = hx("#c4923c"), hx("#83591f"), hx("#edcb78"), hx("#4b3013"), hx("#fff2c4")      # old brass
    RP, RPD, RPL, RPX = hx("#b8925c"), hx("#805f38"), hx("#dfc08e"), hx("#503a20")       # rope
    BR, BRD, BRL, BRS = hx("#74492b"), hx("#472b19"), hx("#9a6a42"), hx("#c69462")       # wood
    TE, TED, TEL, TEW = hx("#34cfb5"), hx("#148a88"), hx("#93f7de"), hx("#eafffa")       # glowing teal
    class C:
        def __init__(c, isl, bg, f=None):
            c.isl = isl; x, y, c.w, c.h = ISL[isl]
            c.im = Image.new("RGB", ((c.w + 2 * PAD) * S, (c.h + 2 * PAD) * S), bg)
            c.gl = Image.new("L", c.im.size, 0); c.f = f or (lambda p: p)
        def q(c, P): return [((x + PAD) * S, (y + PAD) * S) for x, y in map(c.f, P)]
        def put_mask(c, m, col, blur, glow):
            m = m.filter(ImageFilter.GaussianBlur(max(blur * S, 1)))
            c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255 * al)); c.put_mask(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P)
            d.line(Q, fill=round(255 * al), width=max(1, round(w * S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=round(255 * al))
            c.put_mask(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None):
            c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
        def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None):
            c.fill([(x + rx * math.cos(t / 18 * math.pi), y + ry * math.sin(t / 18 * math.pi)) for t in range(36)], col, blur, al, glow)
        def put(c):
            x, y, w, h = ISL[c.isl]; box = (x - PAD, y - PAD)
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2 * PAD, h + 2 * PAD), Image.LANCZOS), box)

    fy = lambda v: (S1 - v)/(S1 - S0)*300
    def gold(c, y0, y1, x0=-9, x1=None):        # brass band lying across the island, light from above
        x1 = x1 or c.w + 9; h = y1 - y0; c.rect(x0, y0, x1, y1, GO); c.rect(x0, y0, x1, y0 + h*.3, GOL, h*.06); c.rect(x0, y0 + h*.7, x1, y1, GOD, h*.08, .9); c.line([(x0, y0), (x1, y0)], 1.4, GOX); c.line([(x0, y1), (x1, y1)], 1.4, GOX)
        for x in (26, 78): c.ell(x, (y0 + y1)/2, 3.4, 3.4, GOX, .3); c.ell(x - .3, (y0 + y1)/2 - .4, 2.5, 2.5, GOL); c.ell(x - .8, (y0 + y1)/2 - 1, 1.1, 1.1, GOW)
    # ---- shaft: wood wound with rope, brass rings
    c = C("body", BR); c.rect(-9, -9, 16, 309, BRD, 7, .8); c.rect(88, -9, 113, 309, BRD, 7, .8)
    for x in (30, 78): c.rect(x - 5, -9, x + 5, 309, BRL, 2.5, .9); c.rect(x - 1.2, -9, x + 1.2, 309, BRS, .8, .7)
    for x in (12, 43, 54, 66, 95): c.line([(x, -9), (x + 2, 90), (x - 1, 200), (x + 1, 309)], 1.3, BRD, .3, .8)
    def wind(y0, y1, k):         # turns of rope round the wood
        c.rect(-9, y0 - 3, 113, y1 + 3, BRD, 1.5, .8); h = (y1 - y0)/k
        for i in range(k):
            y = y0 + i*h; c.rect(-9, y, 113, y + h, RPX); c.rect(-9, y + .8, 113, y + h - .8, RP); c.rect(-9, y + h*.62, 113, y + h - .8, RPD, .8, .8)
            for x in np.arange(-8, 113, 8.7): c.line([(x, y + h - 1.4), (x + 6, y + 1.2)], 1.3, RPX, .2, .85); c.line([(x + 3, y + h*.55), (x + 6.4, y + 1.8)], 2.2, RPL, .5, .9)
    wind(fy(9.4), fy(6.4), 3); wind(fy(-3.0), fy(-6.4), 3)
    for s0, s1 in ((19.4, 17.4), (12.4, 11.0), (-6.6, -8.4), (-8.4, -10.4)): gold(c, fy(s0), fy(s1))
    c.put()
    # ---- lifebuoy: x around the ring from the top, y 0 outer edge .. 48 inner edge .. 96 outer edge
    c = C("ring", WH)
    def shade(x0, x1, d, l, k): c.rect(x0, 30, x1, 66, d, 8, .95); c.rect(x0, 9, x1, 22, l, 4, .95); c.rect(x0, 74, x1, 87, l, 4, .95); c.rect(x0, 42, x1, 54, k, 5, .5)
    shade(-9, 385, WHD, WHL, WHX); c.rect(150, -9, 226, 105, WHD, 22, .4)
    for i in range(4):
        x = 376*(i*2 + 1)/8; m0 = c.im.copy(); c.rect(x - 24, -9, x + 24, 105, WHX, 1.2, .7); c.rect(x - 22, -9, x + 22, 105, CO)
        for y0, y1, col, b, al in ((30, 66, COD, 7, .95), (9, 21, COL, 3, .95), (75, 87, COL, 3, .95)): c.rect(x - 21, y0, x + 21, y1, col, 3, al)
        for s in (1, -1): c.rect(x + s*22 - .9, -9, x + s*22 + .9, 105, COX)
    c.put()
    # ---- glowing ball; the painted cross lies under the real one and is seen in LOD2
    c = C("ball", TED); c.ell(75, 75, 75, 75, TED, 0, 1, 170); c.ell(75, 75, 64, 64, TE, 6, 1, 215); c.ell(80, 86, 44, 38, TEL, 12, .95, 245); c.line([(26, 66), (34, 42), (56, 26)], 9, TEW, 1.5, 1, 255); c.ell(27, 84, 4.5, 5, TEW, .8, 1, 255); [c.ell(x, y, r, r, TEW, .6, .9, 255) for x, y, r in ((112, 112, 4), (120, 92, 2.6), (92, 124, 2.6))]
    X = lambda k, l, o=0: [(75 + x + o, 75 + y + o) for x, y in ((-k, -l), (k, -l), (k, -k), (l, -k), (l, k), (k, k), (k, l), (-k, l), (-k, k), (-l, k), (-l, -k), (-k, -k))]
    c.fill(X(15, 39), GOX, .8, 1, 0); c.fill(X(12, 36), GO, .5, 1, 0); c.fill(X(7, 31), GOL, 1.5, 1, 0); c.put()
    c = C("cross", GOD); X = lambda k, l, o=0: [(65 + x + o, 65 + y + o) for x, y in ((-k, -l), (k, -l), (k, -k), (l, -k), (l, k), (k, k), (k, l), (-k, l), (-k, k), (-l, k), (-l, -k), (-k, -k))]
    c.fill(X(23, 66), GOL); c.fill(X(17.5, 58.5), GOX, .3); c.fill(X(16, 57), GO); c.fill([(49, 8), (81, 8), (81, 49), (122, 49), (122, 60), (8, 60), (8, 49), (49, 49)], GOL, 5, .8); c.ell(60, 58, 9, 8, GOW, 4, .9); c.put()
    c = C("gold", GO); c.rect(-9, -9, 69, 20, GOL, 5); c.rect(-9, 42, 69, 69, GOD, 5); c.rect(-9, 7, 69, 12, GOW, 2, .8); c.put()
    c = C("cord", RP); c.rect(-9, 20, 309, 37, RPD, 5, .7)
    for x in np.arange(-12, 312, 12.5): c.line([(x, 33), (x + 5, 17), (x + 12, 8), (x + 16, -5)], 2.0, RPX, .4); c.line([(x + 5, 26), (x + 9, 15), (x + 15, 6)], 3.6, RPL, 1, .9)
    c.put()
    A.save(os.path.join(HERE, "medic_weapon-g6.png")); GL.convert("RGB").save(os.path.join(HERE, "medic_weapon-g6_glow.png")); print("PAINTED")

if "--paint" in sys.argv:
    paint()
    sys.exit()

import bpy
from mathutils import Vector as V, Matrix, Quaternion

def lerp(a, b, t): return a + (b - a) * t
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2]); w = {k: x for k, x in w.items() if x > .004}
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
            U = uvs if not side else [[back(i / (C - 1), r / (R - 1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i + 1], U[r][i + 1]), (ids[r + 1][i + 1], U[r + 1][i + 1]), (ids[r + 1][i], U[r + 1][i]))
                    [m.tri([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3
                q = np.array(ref((m.s * c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s
                tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]

# Grip of the Medic's relic (identical to weapon-g1 / weapon-g2)
G, D = np.array([-47.47, -20.37, 95.28]), nrm((-.0995, -.597, .796))
E2 = nrm(np.array([0, 1, 0]) - D * D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1 * p[0] + E2 * p[1] + D * p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}

def relic(lod):
    m = Mesh(); low = lod == 2
    # local: x sideways, y = -forward, z along the staff
    def lathe(rows, n, key, vs, sq=(1, 1), grp=None, flat=False):          # rows (s, r) from the bottom upwards or reverse; vs: v of each row
        F = np.linspace(-pi, pi, n + 1); lo, hi = min(r[0] for r in rows), max(r[0] for r in rows); g = grp or f"+{key}{rows[0]}"
        for (s0, r0), (s1, r1), v0, v1 in zip(rows, rows[1:], vs, vs[1:]):
            c = (s0 + s1)/2 + ((2 if r1 > r0 else -2) if abs(s1 - s0) < .05 else -.9*(s1 - s0) if False else 0)
            m.grid([[(r*sin(f)*sq[0], -r*cos(f)*sq[1], z) for f in F] for z, r in ((s0, r0), (s1, r1))], [[uv(key, i/n, v) for i in range(n + 1)] for v in (v0, v1)], HAND, (0, 0, c), g, flat)
    def tube(P, R, n, key, vs, up, cap=True, along=True, grp=None):         # P points, R radii (a, b); along: the island's x runs along the tube
        P = [np.array(p, float) for p in P]; A = np.linspace(0, 2*pi, n + 1); pts, U = [], []
        for i, p in enumerate(P):
            t = nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); a = np.array(up, float); a = nrm(a - t*t.dot(a)); b = np.cross(t, a); r = R[i] if isinstance(R[i], tuple) else (R[i], R[i])
            pts.append([tuple(p + a*r[0]*cos(q) + b*r[1]*sin(q)) for q in A]); w = [(1 - cos(q))/2 for q in A]; U.append([uv(key, vs[i], x) if along else uv(key, x, vs[i]) for x in w])
        if cap: pts.append([tuple(P[-1])]*(n + 1)); U.append([U[-1][0]]*(n + 1))
        m.grid(pts, U, HAND, lambda q: min((P[i]*(1 - k) + P[i+1]*k for i in range(len(P) - 1) for k in (.05, .5, .95)), key=lambda c: np.linalg.norm(c - np.array(q))))
    bv = lambda rows: [(S1 - z)/(S1 - S0) for z, r in rows]
    F = lambda f, z, x=0: (x, -f, z)          # forward, along the staff, sideways
    at = lambda q, r, x: F(r*sin(q), RC + r*cos(q), x)
    def buoy(n, k, r):
        T = [2*pi*(i + (.5 if low else 0))/n for i in range(n + 1)]; P = [2*pi*j/k + (pi if low else 0) for j in range(k + 1)]; core = lambda p: at(math.atan2(-p[1], p[2] - RC), RM, 0)
        m.grid([[at(q, RM + r*cos(p), r*sin(p)) for q in T] for p in P], [[uv("ring", i/n, (j/k + .5) % 1 if low else j/k) if not (low and j == k) else uv("ring", i/n, .5) for i in range(n + 1)] for j, p in enumerate(P)], HAND, core)
    B = [(6.7, 0), (5.7, 2.6), (3.4, 4.0), (0, 4.5)]
    def ball(n, rows):
        A = [2*pi*i/n for i in range(n + 1)]
        for s in (1, -1): m.grid([[at(q, r, s*h) for q in A] for r, h in rows], [[uv("ball", .5 + .5*s*-r/6.7*sin(q), .5 - .5*r/6.7*cos(q)) for q in A] for r, h in rows], HAND, (-s*9, 0, RC))
    if low:
        R = [(-13.2, .4), (-10.4, 2.3), (-6.6, 1.85), (24.5, 1.95)]; lathe(R, 4, "body", bv(R)); buoy(8, 3, RT*1.15); ball(6, [(6.9, .4), (0, 4.6)]); R = [(12.4, 2.7), (17.2, 2.7)]; lathe(R, 4, "cord", (.1, .9)); return place(m)
    R = [(-13.2, 0), (-13.0, 1.15), (-12.0, 1.6), (-10.9, 1.3)]; lathe(R, 8, "gold", (1, .8, .3, .7))          # solid short end
    R = [(-11.0, .9), (-10.6, 2.25), (-8.5, 2.35), (-6.6, 1.9), (10.9, 1.82), (11.0, 2.15), (12.4, 2.15), (12.5, 1.75), (17.3, 1.85), (17.4, 2.55), (19.4, 2.75), (21.4, 2.55)]
    [lathe(R[i:j], 8, "body", bv(R[i:j]), grp=f"+b{i}") for i, j in ((0, 4), (3, 5), (4, 8), (7, 9), (8, 11))]; lathe(R[10:], 8, "gold", (.1, .5))
    buoy(16, 6, RT); ball(12, B)
    for i in range(4):          # rope along the outside, four loops lying on the ring
        a = pi/4 + i*pi/2; Q = np.linspace(a - .05, a + pi/2 + .05, 5); tube([at(q, RM + RT + h, 0) for q, h in zip(Q, (-.1, .15, .22, .15, -.1))], [.66]*5, 3, "cord", np.linspace(0, .55, 5), (1, 0, 0), False)
    k, l = 1.25, 3.7; O = [(-k, -l), (k, -l), (k, -k), (l, -k), (l, k), (k, k), (k, l), (-k, l), (-k, k), (-l, k), (-l, -k), (-k, -k), (-k, -l)]
    for s in (1, -1):           # thick brass cross on both flat sides
        f = lambda g, h: [(s*h, x*g, RC + z*g) for x, z in O]; u = lambda g: [uv("cross", .5 + x*g/2/l, .5 - z*g/2/l) for x, z in O]; m.grid([f(0, 5.1), f(1, 5.0)], [u(0), u(1)], HAND, (0, 0, RC), flat=True)
        m.grid([f(1, 5.0), f(1.04, 3.0)], [u(.97), u(.9)], HAND, lambda p: (p[0], p[1]*.0, RC), flat=True)
        for t in (1, -1): tube([F(t*2.0, 17.6, s*1.5), F(t*1.0, 20.6, s*2.75), F(-t*1.9, 24.6, s*2.3), F(-t*2.3, 26.2, s*1.0)], [.6, .62, .62, .55], 3, "cord", (0, .15, .35, .45), (1, 0, 0), False)       # lashing over the lower part of the ring
    R = [(12.6, 1.7), (13.0, 2.55), (13.8, 2.35), (14.5, 2.65), (15.3, 2.35), (16.0, 2.6), (16.6, 1.75)]; F_ = [2*pi*i/7 for i in range(8)]; m.grid([[(r*sin(q), -r*cos(q), z) for q in F_] for z, r in R], [[uv("body", i/7, v) for i in range(8)] for v in np.linspace(.436, .3356, 7)], HAND, lambda p: (0, 0, p[2]))     # rope knot, lying close
    tube([F(-1.6, 16.2, -1.9), F(-2.9, 14.8, -.9), F(-2.6, 13.0, .5)], [.7, .95, .7], 5, "cord", (0, .2, .4), (0, 0, 1)); tube([F(-2.6, 14.0, -.6), F(-2.5, 11.6, -.9), F(-2.3, 9.4, -.9)], [.62, .62, .8], 4, "cord", (0, .2, .4), (1, 0, 0))
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_weapon_g1.fbx"))
LIMIT = {"weapon_g6": (900, 120)}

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
    mat = bpy.data.materials.new("M_medic_weapon_g6"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g6.png"))
    e.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g6_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for piece, fn in {"weapon_g6": relic}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"medic_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob)
            n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD",
                  "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b) * c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g6.blend"), compress=True); print("SAVED")

main()

if "--nosheet" in sys.argv: sys.exit()
s = bpy.context.scene
own = [o for o in s.objects if o.type == "MESH"]
for o in own: o.hide_viewport = False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 900
before = set(bpy.data.objects)
g_fbx = os.path.join(HERE, "../g6/medic_female_gloves_g6_hq.fbx")
g_tex = os.path.join(HERE, "../g6/medic_g6.png")
if not os.path.exists(g_fbx):
    g_fbx = os.path.join(HERE, "../g1/medic_female_gloves_g1_hq.fbx")
    g_tex = os.path.join(HERE, "../g1/medic_g1.png")
bpy.ops.import_scene.fbx(filepath=g_fbx)
glove = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
gm = bpy.data.materials.new("glove"); gm.use_nodes = True; tx = gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(g_tex)
gb = gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Roughness"].default_value = .8; gm.node_tree.links.new(tx.outputs[0], gb.inputs["Base Color"])
for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"

def shot(wd, mid, sc, show, turn=0, tilt=0, h=H, hand=False, world=False):
    for o in own: o.hide_render = o.name != show
    for o in glove: o.hide_render = not hand
    r = Quaternion(D, math.radians(turn)) @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-tilt), 3, "X")
    if world: R = Matrix.Rotation(math.radians(35), 3, "X")
    cam.matrix_world = Matrix.Translation(G + D * mid + R.col[2] * 1000) @ R.to_4x4(); cam.data.ortho_scale = sc * max(wd, h) / h
    k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, h; p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]
    return np.concatenate([A[..., :3] * al + np.array([118, 136, 131]) / 255 * (1 - al), np.ones_like(al)], 2)

n = "medic_female_weapon_g6_hq"
out = [shot(540, 15.3, 62, n, -90), shot(300, 15.3, 59, n, 0), shot(540, 15.3, 62, n, 90), shot(500, 15.3, 62, n, 130, 28), shot(860, 31, 34, n, 50, 22),
       np.concatenate([shot(460, 2, 38, n, -90, 0, 540, True), shot(460, 16, 75, n, 0, 0, 360, True, True)], 0), shot(540, 15.3, 62, n + "_lod2", -90)]
if os.path.exists(os.path.join(HERE, "_v.png")): os.remove(os.path.join(HERE, "_v.png"))
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
