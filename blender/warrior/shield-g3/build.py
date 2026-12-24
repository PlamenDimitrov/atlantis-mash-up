"""Ember Gate (Shield), grade 3 (4 Cinder Forum): curved Roman arched arena-gate shield with bronze laurel arch, charcoal iron portcullis bars, glowing furnace core, and leather arm straps.
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z, origin and size as shield-g2."""
import math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def hx(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
S, PAD = 4, 8

class Canvas:
    def __init__(c, w, h, bg):
        from PIL import Image
        c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
    def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in P]
    def put_mask(c, m, col, blur, glow):
        from PIL import Image, ImageFilter
        m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
        if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
    def fill(c, P, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, hx(col), blur, glow)
    def line(c, P, w, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BS)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

# Ember Gate palette
BR, BD, BL, BS, LN = "#9c6f42", "#55361d", "#ca9962", "#f4d196", "#141315"
IR, IRD, IRL, IRS = "#34373c", "#1d1f23", "#565b63", "#88909c"
LE, LED, LEL = "#633824", "#361c11", "#8c563a"

# Shield geometry dimensions (metres): arched Roman arena gate!
W_HALF = 0.265
Z_BOT  = -0.305
Z_ARCH = 0.045    # where the semicircular arch starts (top at Z_ARCH + W_HALF = +0.310)
CURVE  = 0.028    # scutum curvature backward in X at outer edges
XMID   = 0.032    # the middle stands forward, so that the back of the side edges ends at x = -0.008 like shield-g2

def x_curve(y): return XMID - CURVE * (y / W_HALF)**2

def arch_outline(n_arch=14, r=W_HALF, zb=Z_BOT, za=Z_ARCH):
    """Counter-clockwise 2D outline (y, z): bottom corners + semicircular arch."""
    pts = [(-r, zb), (r, zb)]
    for i in range(n_arch + 1):
        a = math.pi * i / n_arch  # 0 (+r, za) -> pi (-r, za)
        pts.append((r * math.cos(a), za + r * math.sin(a)))
    return pts

OUT = arch_outline(14)
OUT2 = arch_outline(6)

ISL = dict(
    front=(8, 8, 344, 376),
    back=(8, 400, 344, 104),
    edge=(368, 8, 136, 48),
    iron=(368, 72, 136, 48),
    gold=(368, 136, 136, 48),
    strap=(368, 200, 136, 36),
)

FX, FY, FW, FH = ISL["front"]
Z0, Z1 = Z_BOT, Z_ARCH + W_HALF + 0.025
SC = min((FW - 8)/(2*W_HALF), (FH - 8)/(Z1 - Z0))
def px(y, z): return (FW/2 + y*SC, FH/2 - (z - (Z0 + Z1)/2)*SC)
def fuv(y, z): a, b = px(y, z); return uv("front", a/FW, b/FH)
def buv(y, z): return uv("back", (z - Z_BOT)/(Z1 - Z_BOT), abs(y)/W_HALF)

def uv(isl, u, v):
    x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)

def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BD)); GL = Image.new("L", (512, 512))
    c = Canvas(FW, FH, BD)
    rr = __import__("random").Random(9)

    # Outer bronze arched frame
    outer = [px(y, z) for y, z in arch_outline(28, W_HALF + 0.015, Z_BOT - 0.015, Z_ARCH)]
    c.fill(outer, BR)
    # Highlight along outer arch bevel
    arch_mid = [px(y, z) for y, z in arch_outline(28, W_HALF - 0.025, Z_BOT + 0.02, Z_ARCH)]
    c.line(arch_mid + arch_mid[:1], 14, BL, 2.5, .85)
    c.line(arch_mid + arch_mid[:1], 4, BS, 1.0, .65)
    c.line([px(y, z) for y, z in arch_outline(28, W_HALF - 0.004, Z_BOT + 0.004, Z_ARCH)], 4, LN, .5)

    # Laurel leaf wreath carved around the upper bronze arch!
    for i in range(1, 16):
        a = math.pi * i / 16
        yc, zc = (W_HALF - 0.027)*math.cos(a), Z_ARCH + (W_HALF - 0.027)*math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        nx, ny = math.cos(a), math.sin(a)
        p0 = px(yc, zc)
        p1 = px(yc + (tx*.016 + nx*.011), zc + (ty*.016 + ny*.011))
        p2 = px(yc + (tx*.016 - nx*.011), zc + (ty*.016 - ny*.011))
        c.line([p0, p1], 4.2, BD, .3); c.line([p0, p2], 4.2, BD, .3)
        c.line([p0, p1], 2.0, BS, .2, .85); c.line([p0, p2], 2.0, BS, .2, .85)

    # Charcoal iron studded vertical side borders (below the arch)
    for s in (-1, 1):
        y0, y1 = (s*(W_HALF - 0.052), s*(W_HALF - 0.008))
        xa, xb = min(px(y0, 0)[0], px(y1, 0)[0]), max(px(y0, 0)[0], px(y1, 0)[0])
        yt, yb = px(0, Z_ARCH)[1], px(0, Z_BOT + 0.015)[1]
        c.rect(xa - 2, yt, xb + 2, yb, LN)
        c.rect(xa + 1, yt + 2, xb - 1, yb - 2, IR)
        c.rect(xa + 4, yt + 4, xb - 6, yb - 4, IRL, 2, .8)
        for z in (-0.25, -0.17, -0.09, -0.01):
            c.rivet((xa + xb)/2, px(0, z)[1], 3.8)
    # Bronze corner blocks at bottom left/right + mid-arch brackets
    for s in (-1, 1):
        for zb, zt in ((Z_BOT - .01, Z_BOT + .055), (Z_ARCH - .028, Z_ARCH + .028)):
            y0, y1 = sorted((s*(W_HALF + .008), s*(W_HALF - .062)))
            p0, p1 = px(y0, zt), px(y1, zb)
            c.rect(p0[0], p0[1], p1[0], p1[1], LN); c.rect(p0[0]+2, p0[1]+2, p1[0]-2, p1[1]-2, BR)
            c.rect(p0[0]+4, p0[1]+4, p1[0]-5, p0[1]+10, BS, 1, .85)
    # Keystone arch emblem at top center
    k0, k1 = px(-0.048, Z_ARCH + W_HALF + .022), px(0.048, Z_ARCH + W_HALF - .065)
    c.rect(k0[0], k0[1], k1[0], k1[1], LN); c.rect(k0[0]+2, k0[1]+2, k1[0]-2, k1[1]-2, BR)
    c.rect(k0[0]+5, k0[1]+5, k1[0]-5, k0[1]+14, BS, 1, .85)
    c.ell((k0[0]+k1[0])/2, (k0[1]+k1[1])/2 + 4, 12, 16, BD)

    # Recessed glowing furnace fire interior!
    inner_r = W_HALF - 0.056
    inner_poly = [px(y, z) for y, z in arch_outline(24, inner_r, Z_BOT + 0.022, Z_ARCH)]
    c.fill([px(y, z) for y, z in arch_outline(24, inner_r + 0.010, Z_BOT + 0.014, Z_ARCH)], LN)
    c.fill(inner_poly, "#9c2408", 0, 1, 130)
    c.fill([px(y, z) for y, z in arch_outline(24, inner_r - 0.015, Z_BOT + 0.032, Z_ARCH)], "#e34e0c", 4, .95, 200)
    cx, cy = px(0, -0.04)
    c.ell(cx, cy, inner_r*SC*.82, 118, "#ff8c1a", 12, .95, 235)
    c.ell(cx, cy + 12, inner_r*SC*.56, 86, "#ffcc33", 10, .95, 255)
    c.ell(cx, cy + 20, inner_r*SC*.30, 52, "#fff7b8", 8, .95, 255)
    # Subtle vertical flame tongues inside furnace
    for fy in (-0.12, -0.05, 0.02, 0.09, 0.14):
        fx, fz = px(fy, -0.18)
        c.fill([(fx - 12, fz + 40), (fx, fz - 90 - rr.uniform(0, 35)), (fx + 12, fz + 40)], "#ffe678", 5, .55, 250)

    # Painted shadow behind portcullis bars on the furnace wall (3D bars sit right in front)
    for by in (-0.14, -0.048, 0.048, 0.14):
        ztop = Z_ARCH + math.sqrt(max(0, inner_r**2 - by**2))
        c.line([px(by, Z_BOT + 0.02), px(by, ztop)], 14, "#3a0e04", 3, .85, 20)
    for bz in (-0.19, 0.03):
        c.line([px(-inner_r, bz), px(inner_r, bz)], 18, "#3a0e04", 3, .85, 20)
    c.put(A, GL, ISL["front"])

    # ---- BACK OF SHIELD (half mirrored horizontally, laid sideways z along x, |y| along y) ----
    w, h = ISL["back"][2:]; c = Canvas(w, h, IR)
    c.rect(-8, -8, w + 8, h + 8, IR)
    c.rect(0, 0, w, h*.78, IRL, 10, .65)
    c.rect(-8, h*.82, w + 8, h + 8, BR); c.rect(-8, h*.82, w + 8, h*.87, BL, 1, .9)
    c.rect(-8, -8, 18, h + 8, BR); c.rect(w - 18, -8, w + 8, h + 8, BR)
    c.line([(18, 0), (18, h)], 3, LN); c.line([(w - 18, 0), (w - 18, h)], 3, LN)
    c.line([(0, h*.82), (w, h*.82)], 3, LN)
    # Shadow under the upright strap (one on each half)
    X = lambda z: (z - Z_BOT)/(Z1 - Z_BOT)*w
    c.rect(X(-.146), .072/W_HALF*h, X(.146), .142/W_HALF*h, "#121214", 4, .75)
    c.put(A, GL, ISL["back"])

    # ---- STRAP WITH BRONZE BUCKLE ----
    w, h = ISL["strap"][2:]; c = Canvas(w, h, LE)
    c.rect(-8, h*.62, w + 8, h + 8, LED, 4, .9); c.rect(-8, h*.14, w + 8, h*.36, LEL, 2.5, .85)
    for y in (h*.06, h*.94): c.line([(-8, y), (w + 8, y)], 2.2, LN, .4)
    # Bronze buckle in center of strap
    c.rect(w*.42, h*.05, w*.58, h*.95, LN); c.rect(w*.44, h*.12, w*.56, h*.88, BR)
    c.rect(w*.47, h*.24, w*.53, h*.76, LED); c.line([(w*.44, h*.5), (w*.52, h*.5)], 3.2, BS)
    c.rivet(14, h/2, 4.2); c.rivet(w - 14, h/2, 4.2); c.put(A, GL, ISL["strap"])

    # ---- IRON BARS, BRONZE TRIM, EDGE ----
    for name, b0, b1, b2, b3 in (
        ("iron", IR, IRD, IRL, IRS),
        ("gold", BR, BD, BL, BS),
        ("edge", BR, BD, BL, BS),
    ):
        w, h = ISL[name][2:]; c = Canvas(w, h, b0)
        c.rect(-8, h*.62, w + 8, h + 8, b1, h*.08, .9)
        c.rect(-8, h*.14, w + 8, h*.36, b2, h*.06, .95)
        c.line([(-8, h*.22), (w + 8, h*.22)], 2.2, b3, .7, .75)
        if name == "iron":
            for rx in (18, 52, 86, 120): c.rivet(rx, h/2, 4.0)
        c.put(A, GL, ISL[name])

    A.save(os.path.join(HERE, "warrior_shield-g3.png"))
    GL.convert("RGB").save(os.path.join(HERE, "warrior_shield-g3_glow.png"))
    print("PAINTED")

if "--paint" in sys.argv:
    paint(); sys.exit()

import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon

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

def curved_box(m, y0, y1, z0, z1, dx0, dx1, isl, flat=True):
    """Curved rectangular bar following the shield's scutum curvature x_curve(y)."""
    ys = [y0, (y0 + y1)/2, y1] if (y1 - y0) > 0.15 else [y0, y1]
    for a, b in zip(ys, ys[1:]):
        xa0, xa1 = x_curve(a) + dx0, x_curve(a) + dx1
        xb0, xb1 = x_curve(b) + dx0, x_curve(b) + dx1
        u0, u1 = (a - y0)/(y1 - y0), (b - y0)/(y1 - y0)
        # Front face (+X)
        m.quad([(xa1, a, z0), (xb1, b, z0), (xb1, b, z1), (xa1, a, z1)],
               [uv(isl, u0, .9), uv(isl, u1, .9), uv(isl, u1, .1), uv(isl, u0, .1)], flat, (1, 0, 0))
        # Top & bottom walls
        m.quad([(xa0, a, z1), (xb0, b, z1), (xb1, b, z1), (xa1, a, z1)],
               [uv(isl, u0, .85), uv(isl, u1, .85), uv(isl, u1, .15), uv(isl, u0, .15)], flat, (0, 0, 1))
        m.quad([(xa0, a, z0), (xb0, b, z0), (xb1, b, z0), (xa1, a, z0)],
               [uv(isl, u0, .85), uv(isl, u1, .85), uv(isl, u1, .15), uv(isl, u0, .15)], flat, (0, 0, -1))
    # Left & right end walls
    for ye, sy in ((y0, -1), (y1, 1)):
        xe0, xe1 = x_curve(ye) + dx0, x_curve(ye) + dx1
        m.quad([(xe0, ye, z0), (xe1, ye, z0), (xe1, ye, z1), (xe0, ye, z1)],
               [uv(isl, .1, .85), uv(isl, .9, .85), uv(isl, .9, .15), uv(isl, .1, .15)], flat, (0, sy, 0))

def model(lod):
    m = Mesh()
    if lod:
        # Clean curved arched slab for LOD2 (<= 80 tris)
        pts = OUT2; n = len(pts)
        front_p = [(x_curve(y) + .024, y, z) for y, z in pts]
        back_p  = [(x_curve(y) - .012, y, z) for y, z in pts]
        c_front = (x_curve(0) + .032, 0, -0.02); c_back = (x_curve(0) - .012, 0, -0.02)
        for i in range(n):
            j = (i + 1) % n
            m.tri([front_p[i], front_p[j], c_front], [fuv(*pts[i]), fuv(*pts[j]), fuv(0, -0.02)], False, (1, 0, 0))
            m.tri([back_p[i], back_p[j], c_back], [buv(*pts[i]), buv(*pts[j]), buv(0, -0.02)], True, (-1, 0, 0))
            ym, zm = (pts[i][0] + pts[j][0])/2, (pts[i][1] + pts[j][1])/2
            m.quad([back_p[i], back_p[j], front_p[j], front_p[i]],
                   [uv("edge", .1, .9), uv("edge", .9, .9), uv("edge", .9, .1), uv("edge", .1, .1)], True, (0, ym, zm))
        return m

    # ---- LOD0: Curved Roman Arched Gate Shield ----
    # 1) Outer bronze frame ring (raised at x_curve(y) + 0.032) & recessed glowing furnace opening (at x_curve(y) + 0.008)
    outer = arch_outline(14, W_HALF, Z_BOT, Z_ARCH)
    inner = arch_outline(14, W_HALF - 0.056, Z_BOT + 0.024, Z_ARCH)
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        yo0, zo0 = outer[i]; yo1, zo1 = outer[j]
        yi0, zi0 = inner[i]; yi1, zi1 = inner[j]
        po_f0, po_f1 = (x_curve(yo0) + .030, yo0, zo0), (x_curve(yo1) + .030, yo1, zo1)
        po_b0, po_b1 = (x_curve(yo0) - .012, yo0, zo0), (x_curve(yo1) - .012, yo1, zo1)
        pi_t0, pi_t1 = (x_curve(yi0) + .032, yi0, zi0), (x_curve(yi1) + .032, yi1, zi1)
        pi_d0, pi_d1 = (x_curve(yi0) + .006, yi0, zi0), (x_curve(yi1) + .006, yi1, zi1)
        # Outer perimeter edge wall
        ym, zm = (yo0 + yo1)/2, (zo0 + zo1)/2
        m.quad([po_b0, po_b1, po_f1, po_f0], [uv("edge", .1, .9), uv("edge", .9, .9), uv("edge", .9, .1), uv("edge", .1, .1)], True, (0, ym, zm))
        # Raised front frame face
        m.quad([po_f0, po_f1, pi_t1, pi_t0], [fuv(yo0, zo0), fuv(yo1, zo1), fuv(yi1, zi1), fuv(yi0, zi0)], True, (1, 0, 0))
        # Inner recessed bevel wall down to furnace
        m.quad([pi_t0, pi_t1, pi_d1, pi_d0], [uv("gold", .1, .1), uv("gold", .9, .1), uv("gold", .9, .9), uv("gold", .1, .9)], True, (0, -(yi0+yi1)/2, -(zi0+zi1)/2))

    # 2) Recessed glowing furnace backing (follows curvature cleanly via vertical fan/grid)
    c_f = (x_curve(0) + .006, 0, -0.02)
    for i in range(n):
        j = (i + 1) % n
        yi0, zi0 = inner[i]; yi1, zi1 = inner[j]
        m.tri([(x_curve(yi0) + .006, yi0, zi0), (x_curve(yi1) + .006, yi1, zi1), c_f],
              [fuv(yi0, zi0), fuv(yi1, zi1), fuv(0, -0.02)], False, (1, 0, 0))

    # 3) Raised 3D keystone arch crest at top center
    curved_box(m, -0.048, 0.048, Z_ARCH + W_HALF - 0.058, Z_ARCH + W_HALF + 0.024, 0.020, 0.042, "gold", True)

    # 4) Raised 3D charcoal-iron portcullis bars across the furnace opening!
    inner_r = W_HALF - 0.056
    for by in (-0.14, -0.048, 0.048, 0.14):
        ztop = Z_ARCH + math.sqrt(max(0, inner_r**2 - by**2))
        curved_box(m, by - 0.011, by + 0.011, Z_BOT + 0.022, ztop + 0.004, 0.008, 0.026, "iron", True)
    for bz in (-0.19, 0.03):
        curved_box(m, -inner_r - 0.004, inner_r + 0.004, bz - 0.016, bz + 0.016, 0.012, 0.031, "iron", True)

    # 5) Curved back face (two mirrored halves)
    c_b = (x_curve(0) - .012, 0, -0.02)
    rim = outer[:1] + [(0, Z_BOT)] + outer[1:]       # split at the middle line, so that the mirrored paint does not smear
    for i in range(n + 1):
        j = (i + 1) % (n + 1)
        yo0, zo0 = rim[i]; yo1, zo1 = rim[j]
        m.tri([(x_curve(yo0) - .012, yo0, zo0), (x_curve(yo1) - .012, yo1, zo1), c_b],
              [buv(yo0, zo0), buv(yo1, zo1), buv(0, -0.02)], True, (-1, 0, 0))

    zq = Z_BOT; xe, xm = x_curve(W_HALF), x_curve(0)
    m.tri([(xe - .012, -W_HALF, zq), (xe - .012, W_HALF, zq), (xm - .012, 0, zq)], [uv("edge", .1, .9), uv("edge", .9, .9), uv("edge", .5, .5)], True, (0, 0, -1))

    # 6) Two upright leather arm straps where shield-g2 has them (y = +-0.107, z to +-0.138, outer face x = -0.018); the ends go into the back
    h, l, xo = .027, .138, -.018
    for y in (-.107, .107):
        back = lambda yy: x_curve(yy) - .010
        for (za, fa), (zb, fb) in zip(((-l, 0), (-l + .03, 1), (l - .03, 1)), ((-l + .03, 1), (l - .03, 1), (l, 0))):
            X = lambda yy, f: xo if f else back(yy)
            ua, ub = .5 - za/(2*l), .5 - zb/(2*l); y0, y1 = y - h, y + h
            m.quad([(X(y0, fa), y0, za), (X(y1, fa), y1, za), (X(y1, fb), y1, zb), (X(y0, fb), y0, zb)],
                   [uv("strap", ua, .95), uv("strap", ua, .05), uv("strap", ub, .05), uv("strap", ub, .95)], True, (-1, 0, 0))
            for ys, sd in ((y0, -1), (y1, 1)):
                m.quad([(X(ys, fa), ys, za), (X(ys, fb), ys, zb), (back(ys), ys, zb), (back(ys), ys, za)],
                       [uv("strap", ua, .7), uv("strap", ub, .7), uv("strap", ub, .9), uv("strap", ua, .9)], True, (0, sd, 0))
    return m

VIEWS = ((0, 0, 0), (90, 0, 0), (180, 0, 0), (32, 14, 0), (25, 55, 0), (32, 20, 1))

def build_all(project, stem, limits, model_fn):
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_" + project); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, project + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .8
    obs = []
    for lod, name, mx in ((0, stem + "_hq", limits[0]), (2, stem + "_hq_lod2", limits[1])):
        M = model_fn(lod); me = bpy.data.meshes.new(name); me.from_pydata(M.v, [], M.f); lay = me.uv_layers.new(name="UVMap").data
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
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86
    s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2))
    cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.16; N = 560; base = cam.data.ortho_scale; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod in VIEWS:
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, ee = math.radians(az), math.radians(el)
        cam.data.ortho_scale = base*(3 if el == 55 else 1)
        d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee)))
        cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50)
        L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im)
        al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([34, 43, 62])/255*(1 - al), np.ones_like(al)], 2))
    Sh = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0)
    im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

build_all("warrior_shield-g3", "warrior_shield_g3", (700, 80), model)
