"""Ember Dragon Pump, grade 3 main weapon of the Rifle hero. blender -b --factory-startup --python build.py
Same grip, origin, axes, and length as weapon-g2 / rifle_male_weapon_g1_hq.fbx."""
import math, os, subprocess, sys
import numpy as np
from math import sin, cos, pi

HERE = os.path.dirname(os.path.abspath(__file__))

ISL = dict(
    side=(8, 8, 488, 176),
    fore=(8, 200, 488, 84),
    drum=(8, 300, 240, 88),
    head=(264, 300, 232, 88),
    mouth=(8, 404, 96, 96),
    bronze=(120, 404, 116, 40),
    dark=(252, 404, 116, 40),
    wood=(384, 404, 116, 40),
    ember=(120, 460, 180, 40),
    horn=(316, 460, 180, 40),
)
BOX = dict(
    side=(-23, 12, 38, -10),
    fore=(36, 9.6, 80, -2.0),
    drum=(12, 12.2, 38, -3.2),
    head=(74, 13.5, 106, -3.0),
    mouth=(-5.0, 5.0, 5.0, -5.0),
)
STOCK = [(-20.4, -6.7, 6.5, 3.5), (-11.5, -4.6, 6.3, 3.2), (-3.5, -.4, 6.5, 2.7), (5.5, .4, 7.6, 2.8)]
GRIP = [(2.4, 1.6, 8.6, 2.5), (-3, 1.2, 8.3, 2.5), (-8.1, 1.0, 8.4, 2.6)]

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    S, PAD = 4, 8; rng = np.random.default_rng(13)
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    INK, BK, B2, B3 = "#15171a", "#2f3439", "#555e66", "#8c97a3"
    LOW, MID, HIGH, SHINE = "#52341c", "#96663a", "#c9965f", "#f5d39d"
    WD, WM, WL = "#3f2616", "#6e4426", "#9c6a40"
    E1, E2, E3, E4 = "#c9380a", "#ff6d14", "#ffba33", "#fff2aa"
    A = Image.new("RGB", (512, 512), hx(MID)); GL = Image.new("L", (512, 512))

    class C:
        def __init__(c, key, bg):
            c.key = key; c.w, c.h = ISL[key][2:]; c.b = BOX.get(key, (0, 0, 1, 1))
            c.im = Image.new("RGB", ((c.w + 2*PAD)*S, (c.h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
        def q(c, P):
            x0, y0, x1, y1 = c.b
            return [(((x - x0)/(x1 - x0)*c.w + PAD)*S, ((y - y0)/(y1 - y0)*c.h + PAD)*S) for x, y in P]
        def lay(c, m, col, blur, glow):
            if blur: m = m.filter(ImageFilter.GaussianBlur(blur*S))
            c.im.paste(Image.new("RGB", c.im.size, hx(col)), (0, 0), m)
            if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
        def fill(c, P, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.lay(m, col, blur, glow)
        def line(c, P, w, col, blur=0, al=1, glow=None):
            m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); r = w*S/2
            d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
            for x, y in (Q[0], Q[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=round(255*al))
            c.lay(m, col, blur, glow)
        def rect(c, x0, y0, x1, y1, *r, **k): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], *r, **k)
        def disc(c, x, y, r, col, *z, **k): c.fill([(x + r*cos(i*pi/18), y + r*sin(i*pi/18)) for i in range(36)], col, *z, **k)
        def rivet(c, x, y, r=.45): c.disc(x, y, r*1.45, INK); c.disc(x, y, r, HIGH); c.disc(x - r*.2, y + r*.3, r*.45, SHINE)
        def crack(c, P, w=2.2):
            c.line(P, w*3.0, E1, 1.5, .55, 110); c.line(P, w*1.5, E2, .3, 1, 220); c.line(P, w*.7, E3, .1, 1, 255)
        def grain(c, x0, x1, n, y0, y1):
            for i in range(n):
                f = (i + .5)/n + rng.uniform(-.03, .03); p = rng.uniform(0, 6); X = np.linspace(x0, x1, 36); a = rng.uniform(.1, .35)
                s, e = sorted(rng.integers(0, 36, 2)); e = max(e, min(s + 12, 36)); s = min(s, 24)
                Y = [y0(x) + (y1(x) - y0(x))*f + a*sin(x*.35 + p) for x in X]
                c.line(list(zip(X[s:e], Y[s:e])), rng.uniform(.9, 1.7), WD, .2, .75)
                c.line([(x, y - .22) for x, y in zip(X[s:e], Y[s:e])], .8, WL, .3, .5)
        def put(c):
            x, y, w, h = ISL[c.key]
            for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

    ip = lambda rows, j: (lambda x: float(np.interp(x, [r[0] for r in rows], [r[j] for r in rows])))

    # ---- stock & trigger grip (warm wood with glowing lava cracks & dark iron buttplate)
    c = C("side", WM); bot, top = ip(STOCK, 1), ip(STOCK, 2); X = [-23, -20.4, -11.5, -3.5, 5.5]
    c.fill([(x, top(x) + 2) for x in X] + [(x, top(x) - 1.9) for x in X[::-1]], WL, 1.6, .85)
    c.fill([(x, bot(x) - 2) for x in X] + [(x, bot(x) + 2.4) for x in X[::-1]], WD, 2.4, .85)
    c.grain(-22, 6, 12, bot, top)
    # glowing lava crack running through the stock!
    c.crack([(-18.5, -2.5), (-14.5, -0.5), (-10.8, 0.2), (-8.5, 2.2)], 2.4)
    c.crack([(-14.5, -0.5), (-13.0, -3.2)], 1.5)
    c.rect(-23, 12, -19.8, -10, BK); c.rect(-20.2, 12, -19.6, -10, INK)
    # trigger grip
    c.fill([(.4, -1.2), (9.4, -2.6), (9.4, -10), (.4, -10)], WM); c.rect(.4, 0, 2.8, -10, WL, 1.6, .7); c.rect(7, -1, 9.6, -10, WD, 1.8, .85)
    for i in range(5): c.line([(1.2 + i*1.7, -1.6), (1.6 + i*1.7 + .3*sin(i), -5), (1.1 + i*1.7, -9)], 1.2, WD, .2, .7)
    # receiver transition (bronze)
    c.rect(5.5, 12, 38, -10, MID); c.rect(5.5, 12, 38, 6, HIGH, 3, .8); c.rect(5.5, 0, 38, -10, LOW, 3, .85)
    c.rivet(8.5, 4.2, .5); c.rivet(8.5, 1.2, .5); c.put()

    # ---- fore-end barrel: wood with iron rails & bright glowing lava crack!
    c = C("fore", WM); c.rect(35, 11, 82, 6.2, WL, 2, .85); c.rect(35, 2.0, 82, -3, WD, 2.4, .85)
    c.grain(36, 80, 9, lambda x: .6, lambda x: 8.2)
    # top and bottom iron/bronze rails
    c.rect(35, 10.5, 82, 7.6, BK); c.rect(35, 7.6, 82, 7.2, INK)
    c.rect(35, 1.4, 82, -2.5, MID); c.rect(35, 1.6, 82, 1.2, INK)
    # glowing lava crack along fore-end!
    c.crack([(42, 4.5), (50, 5.2), (59, 4.1), (67, 5.0), (74, 4.3)], 2.3)
    c.crack([(59, 4.1), (61, 2.2)], 1.5)
    # bronze bands & rivets
    for x in (38.5, 76.5):
        c.rect(x - 1.2, 11, x + 1.2, -3, INK); c.rect(x - .9, 11, x + .9, -3, MID); c.rect(x - .5, 8.5, x + .5, 4.5, HIGH, .6)
        c.rivet(x, 6.2, .35); c.rivet(x, 2.6, .35)
    c.put()

    # ---- round bronze pressure drum / boiler
    c = C("drum", MID); c.rect(10, 14, 40, 6.5, HIGH, 3, .85); c.rect(10, 1.5, 40, -5, LOW, 3, .85)
    c.rect(10, 8.5, 40, 10.5, SHINE, 2, .5)
    # riveted bronze bands at both ends & middle
    for x in (14.5, 25.0, 35.5):
        c.rect(x - 1.6, 14, x + 1.6, -5, INK); c.rect(x - 1.25, 14, x + 1.25, -5, MID)
        c.rect(x - .9, 10, x + .9, 5, HIGH, .8); c.rect(x - .5, 8.5, x + .5, 6.5, SHINE, .4)
        for z in (9.5, 5.5, 1.5, -1.5): c.rivet(x, z, .42)
    # side pressure gauge / boss
    c.disc(20.0, 4.5, 2.8, INK); c.disc(20.0, 4.5, 2.3, HIGH); c.disc(20.0, 4.5, 1.5, LOW); c.line([(18.8, 4.5), (21.2, 4.5)], 2.5, INK)
    c.put()

    # ---- sculpted charcoal-black iron dragon head muzzle (scales, brow ridge, glowing orange eye & jaw magma!)
    c = C("head", BK); c.rect(72, 15, 108, 6.5, B2, 3, .9); c.rect(72, 2.0, 108, -4, INK, 2.5, .85)
    # dragon scale plates & brow ridges
    for x in (77, 81, 85):
        c.line([(x, 12.5), (x - 2.2, 8.5), (x, 4.5)], 3.2, INK); c.line([(x - .6, 12.5), (x - 2.6, 8.5), (x - .6, 4.5)], 1.6, B3, .3, .8)
    # fierce glowing orange dragon eye!
    ex, ey = 89.5, 8.4
    c.fill([(ex - 3.2, ey + .4), (ex - .4, ey + 2.0), (ex + 3.0, ey + .2), (ex + .2, ey - 1.5)], INK)
    c.fill([(ex - 2.4, ey + .3), (ex - .3, ey + 1.4), (ex + 2.2, ey + .2), (ex + .2, ey - 1.0)], E1, .2, 1, 180)
    c.disc(ex, ey + .1, 1.05, E2, .15, 1, 235); c.disc(ex - .2, ey + .2, .55, E4, .1, 1, 255)
    # nostril glow
    c.disc(101.5, 7.6, .8, INK); c.disc(101.5, 7.6, .45, E2, .1, 1, 210)
    # open mouth fire glow along the jaw split + sharp white-orange fangs!
    c.fill([(84, 4.2), (105, 5.2), (104, 1.2), (86, 1.0)], E1, .6, .9, 170)
    c.fill([(86, 3.6), (103, 4.2), (102, 1.8), (88, 1.6)], E2, .4, 1, 230)
    c.fill([(89, 3.2), (100, 3.4), (99, 2.2), (90, 2.2)], E3, .3, 1, 255)
    # fangs silhouette
    for fx in (91, 95, 99):
        c.fill([(fx - 1.1, 4.8), (fx + 1.1, 4.8), (fx, 2.6)], "#e8ddd0")
        c.fill([(fx - .9, 1.0), (fx + .9, 1.0), (fx, 2.9)], "#e8ddd0")
    c.put()

    # ---- molten furnace muzzle interior (looking straight down the dragon's throat!)
    c = C("mouth", INK); c.disc(0, 0, 4.6, E1, .5, 1, 180); c.disc(0, 0, 3.6, E2, .4, 1, 230)
    c.disc(0, 0, 2.4, E3, .3, 1, 255); c.disc(0, 0, 1.2, E4, .2, 1, 255); c.put()

    # ---- utility strips
    def strip(key, base, low, high, shine):
        c = C(key, base); c.rect(-1, .62, 2, 2, low, 4, .9); c.rect(-1, .16, 2, .5, high, 3, .9)
        if shine: c.rect(-1, .31, 2, .41, shine, 1, .9)
        return c
    strip("bronze", MID, LOW, HIGH, SHINE).put()
    strip("dark", BK, INK, B2, B3).put()
    strip("horn", BK, INK, B2, B3).put()
    c = strip("wood", WM, WD, WL, None)
    for i in range(6): c.line([(-.1, .1 + i*.16), (.5, .13 + i*.16), (1.1, .09 + i*.16)], 1, WD, .2, .7)
    c.put()
    c = C("ember", E2); c.rect(-1, -1, 2, 2, E2, glow=220); c.rect(-1, .2, 2, .8, E3, 1, 1, 255); c.rect(-1, .4, 2, .6, E4, .6, 1, 255); c.put()

    A.save(os.path.join(HERE, "rifle_weapon-g3.png"))
    GL.convert("RGB").save(os.path.join(HERE, "rifle_weapon-g3_glow.png"))
    print("PAINTED")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix

def uv(key, u, v):
    x, y, w, h = ISL[key]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
def proj(key, x, y):
    x0, y0, x1, y1 = BOX[key]; return uv(key, (x - x0)/(x1 - x0), (y - y0)/(y1 - y0))

class Mesh:
    def __init__(m): m.F = []; m.part = 0
    def new(m): m.part += 1
    def tri(m, P, U, out, flat=True):
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-6: return
        if n.dot(np.array(out, float)) < 0: P, U = P[::-1], U[::-1]
        m.F.append((m.part, P, list(U), flat))
    def quad(m, P, U, out, flat=True):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], out, flat)

def loft(m, rings, side, flat, caps=(None, None), n8=True, axis="t", k=.55, strip="dark"):
    m.new(); at = (lambda a, y, s: (a, y, s)) if axis == "t" else (lambda a, y, s: (a, s, y))
    R = []
    for s, lo, hi, w in rings:
        c, h = (lo + hi)/2, (hi - lo)/2
        q = [(w, -h*k), (w, h*k), (w*k, h), (-w*k, h), (-w, h*k), (-w, -h*k), (-w*k, -h), (w*k, -h)] if n8 else [(w, -h), (w, h), (-w, h), (-w, -h)]
        R.append([np.array(at(x, c + y, s)) for x, y in q])
    n = len(R[0]); S = [r[0] for r in rings]; tops = (2, 6) if n8 else (1, 3)
    for j in range(len(R) - 1):
        mid = (sum(R[j]) + sum(R[j+1]))/(2*n)
        for i in range(n):
            P = [R[j][i], R[j][(i+1) % n], R[j+1][(i+1) % n], R[j+1][i]]
            if i in tops:
                f = [(s - S[0])/(S[-1] - S[0]) for s in (S[j], S[j], S[j+1], S[j+1])]
                U = [uv(strip, f[q], (.15, .85, .85, .15)[q] if i == tops[0] else .85) for q in range(4)]
            else: U = [side(p[2], p[1]) for p in P]
            m.quad(P, U, sum(P)/4 - mid, flat)
    for e, cap in ((0, caps[0]), (-1, caps[1])):
        if cap:
            out = sum(R[e]) - sum(R[-1 - e if e == 0 else 0])
            for i in range(1, n - 1): m.tri([R[e][0], R[e][i], R[e][i+1]], [cap(p) for p in (R[e][0], R[e][i], R[e][i+1])], out, True)

def cyl_drum(m, rings, n, u_cen, uv_fn, cap_uvs=(None, None), flat=False):
    """Cylindrical boiler drum along t axis: rings = [(t, r_a, r_u)]."""
    m.new(); A = [2*pi*i/n for i in range(n)]
    R = [[np.array((ra*cos(a), u_cen + ru*sin(a), t)) for a in A] for t, ra, ru in rings]
    for j in range(len(R) - 1):
        mid = np.array((0, u_cen, (rings[j][0] + rings[j+1][0])/2))
        for i in range(n):
            k = (i+1) % n; P = [R[j][i], R[j][k], R[j+1][k], R[j+1][i]]
            m.quad(P, [uv_fn(p[2], p[1]) for p in P], sum(P)/4 - mid, flat)
    for e, cap in ((0, cap_uvs[0]), (-1, cap_uvs[1])):
        if cap:
            out = np.array((0, 0, -1 if e == 0 else 1))
            c0 = np.array((0, u_cen, rings[e][0]))
            for i in range(n):
                k = (i+1) % n; m.tri([c0, R[e][i], R[e][k]], [cap(c0), cap(R[e][i]), cap(R[e][k])], out, True)

def tube(m, path, r, key, n=4, flat=True, side=(1, 0, 0), ends=False):
    m.new(); P = [np.array(p, float) for p in path]; r = r if isinstance(r, (list, tuple)) else [r]*len(P); R = []
    for j, p in enumerate(P):
        d = P[min(j+1, len(P)-1)] - P[max(j-1, 0)]; d /= np.linalg.norm(d)
        s = np.array(side, float); s -= d*s.dot(d); s /= np.linalg.norm(s); w = np.cross(d, s)
        R.append([p + r[j]*(s*cos(2*pi*(i+.5)/n) + w*sin(2*pi*(i+.5)/n)) for i in range(n)])
    for j in range(len(P) - 1):
        for i in range(n):
            k = (i+1) % n; q = [R[j][i], R[j][k], R[j+1][k], R[j+1][i]]; o = sum(q)/4 - (P[j] + P[j+1])/2
            v = (.75, .1) if o[1] < 0 else (.1, .6)
            m.quad(q, [uv(key, .1, v[0]), uv(key, .1, v[1]), uv(key, .9, v[1]), uv(key, .9, v[0])], o, flat)
    if ends:
        for e, o in ((0, P[0] - P[1]), (-1, P[-1] - P[-2])):
            for i in range(1, n - 1): m.tri([R[e][0], R[e][i], R[e][i+1]], [uv(key, .3, .3), uv(key, .6, .3), uv(key, .6, .5)], o)

def model(lod):
    m = Mesh(); full = not lod
    S = lambda t, u: proj("side", t, u); F = lambda t, u: proj("fore", t, u)
    DR = lambda t, u: proj("drum", t, u); HD = lambda t, u: proj("head", t, u)
    metal = lambda key: (lambda p: uv(key, .5 + p[0]/14, .5 - (p[1] - 4)/20))
    mouth_uv = lambda p: proj("mouth", p[0], p[1] - 4.0)

    # 1. Wooden shoulder stock + dark iron buttplate + right-hand trigger grip
    loft(m, STOCK if full else [STOCK[0], STOCK[2], STOCK[3]], S, False, n8=full, strip="wood", caps=(None if full else metal("dark"), None))
    if full:
        loft(m, [(-22.4, -6.7, 6.5, 3.3), (-21.8, -7.1, 6.9, 3.8), (-19.9, -6.9, 6.8, 3.75), (-19.7, -6.4, 6.2, 3.3)],
             lambda t, u: uv("dark", .5, .5 - u*.05), True, (metal("dark"), None), strip="dark")
    loft(m, GRIP if full else GRIP[::2], S, False, n8=full, axis="u", strip="wood", caps=(None, None if full else metal("bronze")))
    if full:
        loft(m, [(-7.9, .7, 8.7, 2.85), (-9.0, .9, 8.5, 2.6)], lambda t, u: uv("bronze", t/9, .35 if u > -8.5 else .7), True, (None, metal("bronze")), axis="u", strip="bronze")

    # 2. Receiver collar + Large Round Bronze Pressure Drum / Boiler
    loft(m, [(5.0, .2, 8.2, 3.4), (12.5, -1.2, 9.6, 5.0)] if full else [(5.0, -.5, 8.5, 3.8), (12.5, -1.0, 9.5, 5.2)],
         S, True, n8=full, strip="bronze", caps=(metal("bronze"), None))
    if full:
        drum_rings = [(12.2, 5.2, 5.2), (13.2, 7.1, 7.1), (15.8, 7.1, 7.1), (16.2, 6.5, 6.5),
                      (34.0, 6.5, 6.5), (34.4, 7.1, 7.1), (37.0, 7.1, 7.1), (38.0, 5.0, 5.0)]
        cyl_drum(m, drum_rings, 10, 4.6, DR, (metal("bronze"), metal("bronze")), flat=False)
        # Top pressure valve / cap on boiler
        tube(m, [(0, 10.8, 22.0), (0, 14.4, 22.0)], [2.1, 1.8], "bronze", 6, side=(0, 0, 1), ends=True)
        tube(m, [(0, 13.8, 22.0), (0, 15.0, 22.0)], [2.8, 2.6], "bronze", 6, side=(0, 0, 1), ends=True)
        # Lever-action trigger guard loop + trigger + hammer
        tube(m, [(0, -2.0, 18.5), (0, -6.8, 17.0), (0, -9.2, 12.6), (0, -8.4, 7.8)], .8, "bronze")
        tube(m, [(0, -2.0, 12.8), (0, -5.4, 11.4)], [.75, .4], "dark")
        tube(m, [(0, 7.6, 10.8), (0, 10.8, 8.4), (0, 11.4, 6.2)], [1.1, .9, .7], "dark", ends=True)
        # Side crank handle on the left side (-a) with vertical wood grip
        tube(m, [(-6.4, 4.6, 25.0), (-8.8, 4.6, 25.0), (-9.2, 1.4, 34.5), (-9.2, -0.4, 41.0)], [1.4, .85, .8, .8], "bronze", 4, side=(0, 1, 0), ends=True)
        tube(m, [(-9.2, -0.2, 41.0), (-9.2, -8.2, 41.0)], [1.1, 1.45], "wood", 6, side=(1, 0, 0), ends=True)
    else:
        cyl_drum(m, [(12.2, 6.8, 6.8), (38.0, 6.8, 6.8)], 6, 4.6, DR, (metal("bronze"), metal("bronze")), flat=True)

    # 3. Wooden & Iron Fore-end Barrel + Vertical Pump Foregrip
    loft(m, [(37.5, 1.0, 8.2, 3.8), (77.5, 1.0, 8.2, 3.8)], F, False, n8=full, strip="wood")
    if full:
        # Forward vertical pump foregrip for the left hand
        loft(m, [(1.6, 59.5, 67.5, 2.3), (-4.0, 58.5, 65.5, 2.1), (-8.6, 56.8, 64.0, 2.2)],
             lambda t, u: uv("wood", .5, (u + 9)/12), False, n8=False, axis="u", strip="wood", caps=(None, metal("bronze")))

    # 4. Sculpted Charcoal-Black Iron Dragon Head Muzzle with Glowing Molten Furnace Mouth!
    if full:
        # Upper dragon skull & snout (t = 76..105)
        HEAD_UP = [
            (76.0, 0.2, 9.6, 5.2),
            (81.5, 1.2, 11.4, 5.8),
            (89.0, 2.8, 11.0, 5.0),
            (97.0, 3.8, 9.2, 3.8),
            (103.5, 4.4, 8.0, 2.6),
            (105.5, 5.0, 6.8, 1.5),
        ]
        loft(m, HEAD_UP, HD, True, (metal("dark"), metal("dark")), n8=True, k=.62, strip="dark")
        # Open lower fanged jaw angled downward
        JAW = [
            (78.5, -1.6, 2.6, 4.4),
            (87.0, -2.4, 1.8, 3.8),
            (95.5, -1.6, 1.6, 2.9),
            (101.5, -0.4, 2.0, 1.8),
        ]
        loft(m, JAW, HD, True, (metal("dark"), metal("dark")), n8=False, strip="dark")
        # Swept-back dragon horns/ears on upper skull
        for s in (-1, 1):
            tube(m, [(s*4.2, 9.4, 81.5), (s*6.0, 12.2, 76.5), (s*6.6, 13.8, 72.5)], [1.6, 1.1, .4], "horn", 4, side=(0, 1, 0), ends=True)
            tube(m, [(s*4.8, 6.4, 80.5), (s*6.5, 7.6, 75.0)], [1.3, .5], "horn", 4, side=(0, 1, 0), ends=True)
        # Bright glowing molten furnace mouth core inside the open jaws!
        cyl_drum(m, [(83.5, 3.2, 2.6), (96.0, 2.4, 2.0)], 6, 3.2, lambda t, u: uv("ember", .5, .5), (None, mouth_uv), flat=True)
    else:
        # LOD2 chunky dragon head with glowing orange muzzle face
        loft(m, [(76.0, -1.5, 11.2, 5.4), (92.0, 0.0, 10.6, 4.4), (105.0, 1.8, 8.2, 2.4)], HD, True, (None, mouth_uv), n8=False, strip="dark")

    return m

ROOT = os.path.normpath(os.path.join(HERE, "../../.."))
REF = os.path.join(ROOT, "game/characters/rifle/gear/rifle_male_weapon_g1_hq.fbx")
D = V((-.61, -.7832624, -.12)).normalized()
U = V((.675, -.593, .442)); U = (U - D*U.dot(D)).normalized(); R = D.cross(U)
LIMIT = {0: 900, 2: 120}

def load(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, use_image_search=False)
    new = [o for o in bpy.data.objects if o not in old]
    return next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH")

def make(M, name, arm, mat, O):
    bm = bmesh.new(); lay = bm.loops.layers.uv.new("UVMap"); ids = {}
    for part, P, W, flat in M.F:
        vs = []; P, W = P[::-1], W[::-1]
        for p in P:
            k = (part, *(round(float(c), 3) for c in p))
            if k not in ids: ids[k] = bm.verts.new(O + R*float(p[0]) + U*float(p[1]) + D*float(p[2]))
            vs.append(ids[k])
        if bm.faces.get(vs): vs = [bm.verts.new(v.co) for v in vs]
        f = bm.faces.new(vs); f.smooth = not flat
        for l, q in zip(f.loops, W): l[lay].uv = q
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.vertex_groups.new(name="hand_r").add(range(len(me.vertices)), 1.0, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); arm, ref = load(REF)
    O = arm.data.bones["hand_r"].head_local - R*5.3
    q = np.array([((v.co - O).dot(R), (v.co - O).dot(U), (v.co - O).dot(D)) for v in ref.data.vertices])
    print("REFERENCE t %.1f .. %.1f length %.1f, u %.1f .. %.1f" % (q[:, 2].min(), q[:, 2].max(), np.ptp(q[:, 2]), q[:, 1].min(), q[:, 1].max()))
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_rifle_weapon_g3"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, "rifle_weapon-g3" + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
    obs = []
    for lod in (0, 2):
        ob = make(model(lod), "rifle_male_weapon_g3_hq" + ("_lod2" if lod else ""), arm, mat, O); obs.append(ob)
        n = len(ob.data.polygons); P = [v.co - O for v in ob.data.vertices]
        s = lambda ax: (min(p.dot(ax) for p in P), max(p.dot(ax) for p in P))
        ok = all([g.weight for g in v.groups] == [1.0] for v in ob.data.vertices)
        print("CHECK", ob.name, n, "/", LIMIT[lod], "ok" if n <= LIMIT[lod] else "TOO MANY", "| weights", "ok" if ok else "BAD",
              "| t %.1f .. %.1f" % s(D), "length %.1f" % (s(D)[1] - s(D)[0]), "width %.1f" % (s(R)[1] - s(R)[0]), "u %.1f .. %.1f" % s(U))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g3.blend"), compress=True); print("SAVED"); sheet(obs, O)

def sheet(obs, O):
    s = bpy.context.scene; obs[1].hide_viewport = False; s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8
    s.view_settings.view_transform = "Standard"; s.render.film_transparent = True
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .86
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 1.1; sun.data.angle = .3; s.collection.objects.link(sun)
    def flat(name, col=None, img=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8
        if col: b.inputs["Base Color"].default_value = col
        else: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        return m
    ra, ref = load(REF)
    g3_gloves = os.path.join(HERE, "../g3/rifle_male_gloves_g3_hq.fbx")
    g3_tex = os.path.join(HERE, "../g3/rifle_g3.png")
    if not os.path.exists(g3_gloves):
        g3_gloves = os.path.join(HERE, "../g2/rifle_male_gloves_g2_hq.fbx"); g3_tex = os.path.join(HERE, "../g2/rifle_g2.png")
    ga, glove = load(g3_gloves)
    for a, o, mt in ((ra, ref, flat("ref", (.12, .45, 1, 1))), (ga, glove, flat("glove", img=g3_tex))):
        a.scale = (1, 1, 1); o.data.materials.clear(); o.data.materials.append(mt)
    bm = bmesh.new(); bm.from_mesh(glove.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > 0], context="VERTS"); bm.to_mesh(glove.data); bm.free()
    p = os.path.join(HERE, "sheet.png"); allo = [obs[0], obs[1], glove, ref]; BG = np.array([35, 44, 63])/255
    def shot(wd, h, show, look, up, size, at, raw=False):
        for o in allo: o.hide_render = o not in show
        G = lambda v: R*v[0] + U*v[1] + D*v[2]; z = G(look).normalized(); y = G(up); y = (y - z*y.dot(z)).normalized(); X = y.cross(z); M = Matrix((X, y, z)).transposed()
        cam.matrix_world = Matrix.Translation(O + G(at) + z*1000) @ M.to_4x4(); cam.data.ortho_scale = size
        k = (M @ V((-.45, .75, .6))).normalized(); sun.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = wd, h; s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = a[..., 3:]
        return a if raw else np.concatenate([a[..., :3]*al + BG*(1 - al), np.ones_like(al)], 2)
    A, B, H, F = allo; mid = (0, 5, 42.5); up = (0, 1, 0); L = (-1, 0, 0)
    over = shot(1000, 300, [A], L, up, 136, mid); r = shot(1000, 300, [F], L, up, 136, mid, True); k = r[..., 3:]*.5; over[..., :3] = over[..., :3]*(1 - k) + r[..., :3]*k
    row = lambda *x: np.concatenate(x, 1)
    out = [row(shot(1000, 300, [A], L, up, 136, mid), shot(1000, 300, [A], (1, 0, 0), up, 136, mid)),
           row(over, shot(1000, 300, [B], L, up, 136, mid)),
           row(shot(1000, 470, [A], (0, 1, 0), (1, 0, 0), 136, mid), shot(500, 470, [A], (0, 0, 1), up, 52, (0, 5, 0)), shot(500, 470, [A, H], L, up, 60, (0, 3, 8))),
           row(shot(700, 520, [A], (-.75, .5, .75), up, 118, (0, 4, 44)), shot(700, 520, [A, H], (.8, .55, .35), up, 128, (0, 4, 42)), shot(600, 520, [A, H], (1, .25, -.1), up, 62, (0, 3, 10)))]
    S = np.concatenate(out[::-1], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save(); print("SHEET")

main()
