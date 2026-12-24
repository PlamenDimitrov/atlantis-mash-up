"""The Rifle hero's Ember Salamander (grade 3 side arm): curved wood grip, round bronze pressure drum, charcoal-black iron dragon/salamander head muzzle with glowing orange eyes and molten furnace mouth.
blender -b --factory-startup --python build.py
Static mesh in metres, barrel +X, up +Z, origin and grip as blender/rifle/revolver-water/rifle_revolver_hq.fbx."""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

def hx(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
S, PAD = 4, 8

class Canvas:
    def __init__(c, w, h, bg):
        from PIL import Image
        c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
    def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in P]
    def mask(c, P):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=255); return m
    def put_mask(c, m, col, blur, glow):
        from PIL import Image, ImageFilter
        m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
        if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
    def fill(c, P, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, hx(col), blur, glow)
    def line(c, P, w, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P)
        d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*cos(t/18*pi), y + ry*sin(t/18*pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BS)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

BR, BD, BL, BS, LN = "#9c6a3d", "#5c3b1e", "#d49f68", "#f7d9a6", "#141619"
IR, ID, IL, ILL = "#33383e", "#1c1f23", "#606a73", "#98a4b0"
WO, WD, WDD, WL = "#6f4427", "#482a17", "#2b170c", "#9c6940"
E1, E2, E3, E4 = "#c9380a", "#ff6d14", "#ffba33", "#fff2aa"

ISL = dict(
    drum=(8, 8, 240, 140),
    head=(264, 8, 240, 140),
    grip=(8, 164, 180, 240),
    mouth=(204, 164, 120, 120),
    gold=(340, 164, 156, 54),
    dark=(340, 234, 156, 54),
    wood=(204, 304, 136, 54),
    ember=(356, 304, 140, 54),
    body=(204, 374, 292, 124),
)
SPAN = dict(
    drum=(.015, .165, .004, .106),
    head=(.150, .322, .000, .108),
    grip=(-.102, .008, -.131, .016),
    body=(-.058, .060, -.010, .092),
    mouth=(-.038, .038, -.038, .038),
)

def pos(isl, x, z): a, b, c, d = SPAN[isl]; return (x - a)/(b - a), (d - z)/(d - c)
def on(isl): w, h = ISL[isl][2:]; return lambda pts: [(u*w, v*h) for u, v in (pos(isl, *p) for p in pts)]
def tilt(cx, cz, deg):
    c, s = cos(math.radians(deg)), sin(math.radians(deg))
    return lambda a, b: (cx + a*c + b*s, cz - a*s + b*c)

GR = tilt(-.035, -.045, 24)
GRIP = [GR(a, b) for a, b in ((-.026, .060), (-.030, .030), (-.032, -.004), (-.030, -.034), (-.025, -.060), (.030, -.060), (.024, -.034), (.021, -.004), (.023, .030), (.028, .060))]
CAP = [GR(a, b) for a, b in ((-.029, -.053), (-.030, -.074), (-.024, -.0785), (.030, -.0785), (.036, -.074), (.034, -.053))]
RECV = [(-.050, .014), (-.038, -.004), (.042, -.004), (.052, .018), (.052, .084), (-.022, .084), (-.044, .062), (-.054, .038)]

def inset(poly, d):
    p = [np.array(q, float) for q in poly]; n = len(p)
    s = 1 if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else -1
    out = []
    for i in range(n):
        e, f = p[i] - p[i-1], p[(i+1) % n] - p[i]; e, f = e/np.linalg.norm(e), f/np.linalg.norm(f)
        a, b = s*np.array((-e[1], e[0])), s*np.array((-f[1], f[0])); m = a + b
        out.append(tuple(p[i] + m*d/max(1 + a.dot(b), .5)))
    return out

def strip(c, w, h, base, dark, lite):
    c.rect(-8, -8, w + 8, h + 8, base); c.rect(-8, h*.62, w + 8, h + 8, dark, h*.07, .9); c.rect(-8, h*.14, w + 8, h*.34, lite, h*.05, .9)

def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(IR)); GL = Image.new("L", (512, 512))
    def new(name, bg): w, h = ISL[name][2:]; return Canvas(w, h, bg), w, h

    # ---- round bronze pressure drum
    c, w, h = new("drum", BR); P = on("drum"); X = lambda x, z: P([(x, z)])[0]
    c.rect(-8, -8, w + 8, h*.34, BL, 8, .85); c.rect(-8, h*.66, w + 8, h + 8, BD, 10, .9)
    c.rect(-8, h*.16, w + 8, h*.26, BS, 4, .5)
    for x in (.036, .092, .148):
        px, _ = X(x, .05)
        c.rect(px - 10, -8, px + 10, h + 8, LN); c.rect(px - 7.5, -8, px + 7.5, h + 8, BR)
        c.rect(px - 5, h*.15, px + 5, h*.45, BL, 3, .85)
        for z in (.086, .055, .024): c.rivet(*X(x, z), 4.2)
    # center screw boss
    cx, cy = X(.065, .055); c.ell(cx, cy, 16, 16, LN); c.ell(cx, cy, 13, 13, BL); c.ell(cx, cy, 8, 8, BD); c.line([(cx - 8, cy), (cx + 8, cy)], 3, LN)
    c.put(A, GL, ISL["drum"])

    # ---- charcoal-black iron dragon/salamander head muzzle
    c, w, h = new("head", IR); P = on("head"); X = lambda x, z: P([(x, z)])[0]
    c.rect(-8, -8, w + 8, h*.36, IL, 9, .85); c.rect(-8, h*.66, w + 8, h + 8, ID, 10, .9)
    # scale ridges
    for x in (.170, .192, .212):
        q = P([(x, .098), (x - .014, .062), (x, .025)])
        c.line(q, 5.5, LN); c.line([(a + 3, b) for a, b in q], 2.5, ILL, .8, .8)
    # glowing orange salamander eye
    ex, ey = X(.228, .074)
    c.ell(ex, ey, 16, 11, LN); c.ell(ex, ey, 13, 8.5, E1, 1.5, 1, 180)
    c.ell(ex, ey, 9, 6, E2, 1, 1, 235); c.ell(ex - 2, ey - 1, 4.5, 3, E4, .5, 1, 255)
    # glowing nostril
    nx, ny = X(.298, .068); c.ell(nx, ny, 5.5, 4.5, LN); c.ell(nx, ny, 3.2, 2.5, E2, .5, 1, 210)
    # glowing fire mouth & fangs
    c.fill(P([(.200, .048), (.315, .054), (.308, .020), (.210, .020)]), E1, 2, .95, 180)
    c.fill(P([(.210, .043), (.304, .046), (.298, .026), (.218, .025)]), E2, 1.5, 1, 235)
    c.fill(P([(.225, .039), (.288, .040), (.284, .030), (.228, .030)]), E3, 1, 1, 255)
    for fx in (.242, .268, .292):
        c.fill(P([(fx - .007, .051), (fx + .007, .051), (fx, .034)]), "#eee3d6")
        c.fill(P([(fx - .006, .019), (fx + .006, .019), (fx, .035)]), "#eee3d6")
    c.put(A, GL, ISL["head"])

    # ---- molten furnace mouth interior
    c, w, h = new("mouth", LN)
    c.ell(w/2, h/2, w*.44, h*.44, E1, 3, 1, 180); c.ell(w/2, h/2, w*.35, h*.35, E2, 2.5, 1, 235)
    c.ell(w/2, h/2, w*.24, h*.24, E3, 2, 1, 255); c.ell(w/2, h/2, w*.12, h*.12, E4, 1, 1, 255)
    c.put(A, GL, ISL["mouth"])

    # ---- curved wood grip + bronze buttcap
    c, w, h = new("grip", WO); P = on("grip")
    for i in range(15):
        a = -.034 + i*.0048
        pts = [GR(a + .0045*sin((b + .06)*26 + i*.35), b) for b in (.062, .045, .03, .015, 0, -.015, -.03, -.045, -.062)]
        c.line(P(pts), 4 if i % 3 else 7, (WD, WL, WD, WL, WO)[i % 5], 1.3, .55)
        c.line(P([(x + .001, z) for x, z in pts]), 1, WDD, .2, .55)
    c.fill(P([GR(-.014, .045), GR(.004, .045), GR(0, -.045), GR(-.016, -.045)]), WL, 9, .6)
    q = P(GRIP); c.line(q + q[:1], 15, WD, 3.5, .8); c.line(q + q[:1], 4, WDD, 1)
    for a, b in ((-.004, .022), (0, -.040)): c.rivet(*P([GR(a, b)])[0], 6)
    q = P([GR(-.06, -.053), GR(.06, -.053), GR(.06, -.095), GR(-.06, -.095)]); c.fill(q, BR)
    for b, k, col in ((-.0535, 2.6, LN), (-.058, 7, BL), (-.075, 10, BD)):
        c.line(P([GR(-.06, b), GR(.06, b)]), k, col, 1.2)
    c.put(A, GL, ISL["grip"])

    # ---- rear receiver frame (bronze + iron)
    c, w, h = new("body", BR); P = on("body"); X = lambda x, z: P([(x, z)])[0]
    c.rect(-8, -8, w + 8, h*.32, BL, 8, .85); c.rect(-8, h*.66, w + 8, h + 8, BD, 9, .9)
    for x, z in ((-.036, .044), (-.030, .014), (-.010, .068)): c.rivet(*X(x, z), 5.5)
    c.put(A, GL, ISL["body"])

    # ---- strips
    for name, col in (("gold", (BR, BD, BL)), ("dark", (IR, ID, IL)), ("wood", (WO, WD, WL))):
        c, w, h = new(name, col[0]); strip(c, w, h, *col); c.put(A, GL, ISL[name])
    c, w, h = new("ember", E2); c.gl.paste(220, (0, 0) + c.gl.size)
    c.rect(-8, h*.2, w + 8, h*.8, E3, 3, 1, 255); c.rect(-8, h*.4, w + 8, h*.6, E4, 2, 1, 255); c.put(A, GL, ISL["ember"])

    A.save(os.path.join(HERE, "rifle_sidearm-g3.png"))
    GL.convert("RGB").save(os.path.join(HERE, "rifle_sidearm-g3_glow.png"))
    print("PAINTED")

def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
W0 = lambda isl: (lambda i, t: uv(isl, .2 + .5*(i % 2), .15 + .7*t))

class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat, m.key = [], [], [], [], {}
    def id(m, p):
        k = tuple(round(float(x), 5) for x in p)
        if k not in m.key: m.key[k] = len(m.v); m.v.append(k)
        return m.key[k]
    def tri(m, P, U, flat, out=None):
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-7: return
        ids = [m.id(p) for p in P]
        if len(set(ids)) < 3: return
        if out is not None and n.dot(np.array(out, float)) < 0: ids, U = ids[::-1], U[::-1]
        m.f.append(ids); m.uv.append(list(U)); m.flat.append(flat)
    def quad(m, P, U, flat, out=None):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], flat, out)

def prism(m, poly, to3, lo, hi, cap_uv, wall_uv, caps=(True, True), flat=True):
    area = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if area < 0: poly = poly[::-1]
    T = lambda a, b, c: np.array(to3(a, b, c), float); axis = T(0, 0, 1) - T(0, 0, 0)
    tris = tessellate_polygon([[V((a, b, 0)) for a, b in poly]])
    for c, sign, on_ in ((hi, 1, caps[1]), (lo, -1, caps[0])):
        if on_:
            for t in tris: m.tri([T(*poly[i], c) for i in t], [cap_uv(*poly[i], c) for i in t], flat, sign*axis)
    for i, p in enumerate(poly):
        j = (i + 1) % len(poly); q = poly[j]; d = np.array(q, float) - np.array(p, float)
        out = T(d[1], -d[0], 0) - T(0, 0, 0)
        m.quad([T(*p, lo), T(*q, lo), T(*q, hi), T(*p, hi)], [wall_uv(i, 0), wall_uv(i + 1, 0), wall_uv(i + 1, 1), wall_uv(i, 1)], flat, out)

def slab(m, poly, half, isl, wall, cham=0, flat=True):
    U = lambda a, b, c=0: uv(isl, *pos(isl, a, b)) if isl in SPAN else uv(isl, (a*16) % 1, .15 + (b*9) % .6)
    T = lambda a, b, c: (a, c, b)
    if not cham: prism(m, poly, T, -half, half, U, wall, flat=flat); return
    I = inset(poly, cham); n = len(poly)
    prism(m, poly, T, -half + cham*1.3, half - cham*1.3, U, wall, (False, False), flat)
    for s in (1, -1):
        for t in tessellate_polygon([[V((a, b, 0)) for a, b in I]]): m.tri([T(*I[i], s*half) for i in t], [U(*I[i]) for i in t], flat, (0, s, 0))
        for i in range(n):
            j = (i + 1) % n
            m.quad([T(*poly[i], s*(half - cham*1.3)), T(*poly[j], s*(half - cham*1.3)), T(*I[j], s*half), T(*I[i], s*half)],
                   [U(*poly[i]), U(*poly[j]), U(*I[j]), U(*I[i])], flat, (0, s, 0))

def cyl_x(m, rings, n, zc, side_uv, cap_uvs=(None, None), flat=False):
    """Cylinder along +X centered at (x, 0, zc): rings = [(x, ry, rz)]."""
    A = [2*pi*i/n for i in range(n)]
    R = [[np.array((x, ry*cos(a), zc + rz*sin(a))) for a in A] for x, ry, rz in rings]
    for j in range(len(R) - 1):
        mid = np.array(((rings[j][0] + rings[j+1][0])/2, 0, zc))
        for i in range(n):
            k = (i+1) % n; P = [R[j][i], R[j][k], R[j+1][k], R[j+1][i]]
            m.quad(P, [side_uv(p[0], p[2]) for p in P], flat, sum(P)/4 - mid)
    for e, cap in ((0, cap_uvs[0]), (-1, cap_uvs[1])):
        if cap:
            out = np.array((-1 if e == 0 else 1, 0, 0))
            c0 = np.array((rings[e][0], 0, zc))
            for i in range(n):
                k = (i+1) % n; m.tri([c0, R[e][i], R[e][k]], [cap(c0), cap(R[e][i]), cap(R[e][k])], True, out)

def model(lod):
    m = Mesh(); full = not lod
    DR = lambda x, z: uv("drum", *pos("drum", x, z))
    HD = lambda x, z: uv("head", *pos("head", x, z))
    cap_g = lambda p: uv("gold", .5, .4); cap_d = lambda p: uv("dark", .5, .4)
    cap_m = lambda p: uv("mouth", *pos("mouth", p[1], p[2] - .052))

    if lod:
        slab(m, [GR(-.030, .062), GR(-.030, -.0785), GR(.034, -.0785), GR(.026, .062)], .023, "grip", W0("wood"))
        cyl_x(m, [(.010, .036, .038), (.160, .038, .040)], 6, .054, DR, (cap_g, cap_g), flat=True)
        cyl_x(m, [(.158, .034, .038), (.250, .030, .034), (.318, .018, .024)], 6, .054, HD, (None, cap_m), flat=True)
        return m

    # 1. Curved wood grip + bronze buttcap + rear receiver
    slab(m, GRIP, .022, "grip", W0("wood"), .007, False)
    slab(m, CAP, .025, "grip", W0("gold"), .003)
    slab(m, RECV, .024, "body", W0("gold"), .003)
    # Hammer + trigger + trigger guard
    slab(m, [(-.024, .068), (-.046, .076), (-.058, .094), (-.050, .100), (-.040, .088), (-.018, .084)], .007, "dark", W0("dark"))
    slab(m, [(.016, -.002), (.028, -.002), (.026, -.022), (.030, -.038), (.022, -.036), (.016, -.020)], .005, "dark", W0("dark"))
    path = [(-.006, -.003), (-.006, -.034), (.008, -.052), (.036, -.052), (.052, -.034), (.052, -.003)]; mid = np.array((.022, -.010))
    ins = [tuple(mid + (np.array(p) - mid)*(.80 if p[1] < -.02 else .82)) for p in path]
    for i in range(5):
        a, b, c, d = path[i], path[i+1], ins[i+1], ins[i]
        g = [uv("gold", .2, .25), uv("gold", .8, .25), uv("gold", .8, .7), uv("gold", .2, .7)]
        out = np.array(((a[0] + b[0])/2, 0, (a[1] + b[1])/2)) - (mid[0], 0, mid[1])
        for y, s in ((.006, 1), (-.006, -1)): m.quad([(q[0], y, q[1]) for q in (a, b, c, d)], g, True, (0, s, 0))
        for p, q, s in ((a, b, 1), (d, c, -1)): m.quad([(p[0], -.006, p[1]), (q[0], -.006, q[1]), (q[0], .006, q[1]), (p[0], .006, p[1])], g, True, out*s)

    # 2. Round Bronze Pressure Drum / Boiler + Top Pressure Valve
    drum_rings = [(.024, .036, .036), (.032, .044, .044), (.046, .044, .044), (.048, .040, .040),
                  (.140, .040, .040), (.142, .044, .044), (.156, .044, .044), (.162, .034, .034)]
    cyl_x(m, drum_rings, 10, .054, DR, (cap_g, cap_g), flat=False)
    # Top pressure valve
    slab(m, [(.076, .092), (.106, .092), (.106, .106), (.112, .106), (.112, .114), (.070, .114), (.070, .106), (.076, .106)], .012, "gold", W0("gold"))

    # 3. Sculpted Charcoal-Black Iron Dragon/Salamander Head Muzzle!
    # Upper snout & brow
    HEAD_UP = [(.160, .038, .036), (.195, .042, .042), (.240, .036, .036), (.290, .026, .024), (.320, .015, .014)]
    cyl_x(m, HEAD_UP, 8, .062, HD, (cap_d, cap_d), flat=True)
    # Open lower jaw
    slab(m, [(.166, .016), (.225, .010), (.285, .016), (.308, .028), (.288, .038), (.220, .034), (.166, .038)], .025, "head", W0("dark"), .004)
    # Swept-back horns/scales
    for s in (-1, 1):
        p0 = np.array((.190, s*.028, .084)); p1 = np.array((.148, s*.044, .108))
        for q in (0, 1):
            a = p0 + np.array((0, 0, -.010 if q else .010)); b = p0 + np.array((0, s*.010, 0))
            m.tri([a, b, p1], [uv("dark", .2, .2), uv("dark", .8, .2), uv("dark", .5, .8)], True, (0, s, 1))
    # Bright glowing molten furnace mouth inside open jaws!
    cyl_x(m, [(.205, .024, .022), (.278, .019, .018)], 6, .046, lambda x, z: uv("ember", .5, .5), (None, cap_m), flat=True)
    return m

def build_all(project, stem, limits, model):
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_" + project); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, project + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
    obs = []
    for lod, name, mx in ((0, stem + "_hq", limits[0]), (2, stem + "_hq_lod2", limits[1])):
        M = model(lod); me = bpy.data.meshes.new(name); me.from_pydata(M.v, [], M.f); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob)
        P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(4), "to", P.max(0).round(4), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, project.split("_", 1)[1] + ".blend"), compress=True)
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    ROOT = os.path.join(HERE, "..", "..", "..")
    for f in ("blender/rifle/revolver-water/rifle_revolver_hq.fbx", "game/characters/rifle/gear/rifle_holster_hq_lod0.fbx"):
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, f))
        obs.append(next(o for o in set(bpy.data.objects) - old if o.type == "MESH"))
        k = bpy.data.materials.new("ghost"); k.use_nodes = True
        k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = ((.1, .45, 1, 1), (.8, .16, .05, 1))[len(obs) - 3]
        obs[-1].data.materials.clear(); obs[-1].data.materials.append(k)
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2))
    cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.1; N = 600; s.render.resolution_x = s.render.resolution_y = N; BG = np.array([112, 124, 132])/255
    def shot(az, el, show):
        for i, o in enumerate(obs): o.hide_render = i != show
        q, ee = math.radians(az), math.radians(el); d = V((cos(q)*cos(ee), sin(q)*cos(ee), sin(ee)))
        cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((cos(k)*cos(f), sin(k)*cos(f), sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); return A
    def view(az, el, layers):
        c = np.ones((N, N, 3))*BG
        for show, op in layers: A = shot(az, el, show); al = A[..., 3:]*op; c = A[..., :3]*al + c*(1 - al)
        return np.concatenate([c, np.ones((N, N, 1))], 2)
    over = ((0, 1), (3, .4), (2, .4))
    top = [view(*v) for v in ((90, 0, ((0, 1),)), (0, 0, ((0, 1),)), (-90, 0, ((0, 1),)), (-90, 0, over))]
    low = [view(*v) for v in ((-50, 25, ((0, 1),)), (-90, 89.9, ((0, 1),)), (-50, 25, ((1, 1),)), (-90, 89.9, over))]
    Sh = np.concatenate([np.concatenate(low, 1), np.concatenate(top, 1)], 0)
    im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("rifle_sidearm-g3", "rifle_sidearm_g3", (600, 70), model)
