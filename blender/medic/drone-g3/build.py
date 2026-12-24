"""The Medic's Ember Phoenix Chick Drone, grade 3 (Cinder Forum): blender -b --factory-startup --python build.py
Static mesh in metres, front -Y, up +Z, origin in the middle of the body. Method from ../drone-g2/build.py."""
import math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = .5420         # metres over the wings, like the grade 1 drone
ISL = dict(head=(8, 8, 496, 136), body=(8, 160, 496, 96), shell=(8, 272, 496, 104), eye=(8, 392, 104, 104), flame=(128, 392, 72, 112), feather=(216, 392, 56, 112),
           shoulder=(288, 392, 104, 64), brow=(288, 472, 104, 32), gold=(408, 392, 60, 60), nest=(408, 468, 36, 36))

def lerp(a, b, t): return a + (b - a) * t
nrm = lambda v: np.array(v, float) / np.linalg.norm(v)

# Profiles in local units (z, radius, y of the middle), from the top down. Angle 0 is the front.
HEAD = [(158, 0, 2), (150, 40, 0), (124, 74, -3), (84, 90, -6), (42, 80, -4), (14, 50, 2)]
BODY = [(30, 46, 4), (10, 80, 6), (-26, 100, 10), (-74, 96, 12)]
SHELL = [(-30, 124, 8), (-64, 126, 8), (-104, 110, 8), (-140, 66, 8), (-152, 0, 8)]
NZ = 12; TEETH = [-34, -66, -26, -60, -38, -68, -30, -62, -36, -66, -28, -58]        # broken edge of the shell, one height per column

class Prof:
    def __init__(s, T):
        s.T = T; a = np.concatenate([[0], np.cumsum([math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(T, T[1:])])]); s.a = a / a[-1]
    def v(s, z): return float(np.interp(z, [t[0] for t in s.T][::-1], s.a[::-1]))
PH, PB, PS = Prof(HEAD), Prof(BODY), Prof(SHELL)

def paint():
    from PIL import Image, ImageDraw, ImageFilter
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
    S = 4; PAD = 8
    A = Image.new("RGB", (512, 512), hx("#302c2c"))
    GL = Image.new("L", (512, 512), 0)

    IR, IRD, IRL, IRS = hx("#36353a"), hx("#1a191d"), hx("#585760"), hx("#858490")
    BR, BRD, BRL, BRS = hx("#b68246"), hx("#623e1d"), hx("#e5b472"), hx("#ffe4ae")
    CR, CRD, CRL = hx("#8e252c"), hx("#4c1016"), hx("#be3840")
    OR, ORD, ORY = hx("#ff7816"), hx("#cc2d0c"), hx("#ffe985")
    LN = hx("#171210")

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

    def wrap(isl, pr):
        W, H = ISL[isl][2:]
        return C(isl, IR, lambda p: ((p[0] + 180) / 360 * W, pr.v(p[1]) * H))

    def lava(c, P, w=1.0):
        c.line(P, 7*w, ORD, 2.2, .7, 60); c.line(P, 4.2*w, LN, .3, .8, 0); c.line(P, 2.8*w, OR, .3, 1, 255); c.line(P, 1.2*w, ORY, .2, 1, 255)
    def zig(c, P, w): c.line(P, w + 2, LN); c.line(P, w, BR); c.line([(x, z + (.8 if c.f((0, 1))[1] < c.f((0, 0))[1] else -.8)) for x, z in P], w * .4, BRL)
    saw = lambda z0, z1, n, off=0: [(-180 + 180 * i / n + off, z0 if i % 2 else z1) for i in range(2 * n + 1)]

    # ---- head: black iron with a crimson feather cap under the crest, bronze edges and glowing cracks
    c = wrap("head", PH)
    c.rect(-190, 170, 190, 96, IRL, 6, .8); c.rect(-190, 52, 190, 0, IRD, 6, .85)
    cap = saw(118, 98, 7); c.fill([(-190, 175)] + cap + [(190, 175)], CR); c.fill([(-190, 175)] + [(x, z + 20) for x, z in cap] + [(190, 175)], CRL, 3, .8); c.fill([(-190, 175)] + [(x, z + 32) for x, z in saw(118, 104, 7)] + [(190, 175)], OR, 3, .9, 120); zig(c, cap, 3.2)
    c.fill([(-72, 118), (-30, 100), (0, 74), (30, 100), (72, 118), (88, 80), (74, 44), (34, 30), (0, 44), (-34, 30), (-74, 44), (-88, 80)], LN); c.fill([(-69, 114), (-30, 98), (0, 72), (30, 98), (69, 114), (84, 80), (71, 47), (34, 34), (0, 48), (-34, 34), (-71, 47), (-84, 80)], BR); c.fill([(-66, 110), (-30, 96), (0, 72), (30, 96), (66, 110), (74, 88), (-74, 88)], BRL, 3, .6)      # bronze face mask
    for P in ([(104, 92), (118, 74), (112, 56), (130, 38)], [(118, 74), (140, 68), (150, 50)], [(-104, 90), (-122, 72), (-114, 54), (-134, 36)], [(-122, 72), (-146, 66)], [(180, 88), (168, 66), (176, 44)], [(-180, 88), (-192, 66)], [(-176, 74), (-158, 60)]): lava(c, P, .9)
    c.rect(-190, 22, 190, 0, BRD); c.line([(-190, 20), (190, 20)], 2.4, BRL); c.put()

    # ---- body: iron, crimson chest and collar with a bronze zigzag, cracks on the back
    c = wrap("body", PB)
    c.rect(-190, -2, 190, -34, IRL, 6, .6); c.rect(-190, -56, 190, -80, IRD, 5, .85)
    chest = [(-66, 40), (66, 40), (72, -30), (58, -80), (-58, -80), (-72, -30)]; c.fill(chest, LN); c.fill([(x * .95, z) for x, z in chest], CR); c.ell(0, -30, 40, 20, CRL, 5, .8)
    col = saw(6, -12, 9); c.fill([(-190, 40)] + col + [(190, 40)], CR); c.rect(-190, 40, 190, 16, CRD, 3, .8); zig(c, col, 3.4)
    for s in (-1, 1): c.line([(s * 68, -8), (s * 71, -32), (s * 57, -80)], 4.6, LN); c.line([(s * 68, -8), (s * 71, -32), (s * 57, -80)], 2.8, BR)
    for P in ([(120, -14), (134, -34), (126, -50), (140, -74)], [(134, -34), (152, -42)], [(-116, -14), (-132, -32), (-124, -52), (-136, -74)], [(-132, -32), (-150, -44)], [(-14, -44), (-4, -56), (-10, -72)], [(-4, -56), (14, -62)]): lava(c, P)
    c.put()

    # ---- egg shell: iron, broken edge with a pale crust, bronze band, glowing cracks
    c = wrap("shell", PS)
    c.rect(-190, -24, 190, -64, IRL, 5, .7); c.rect(-190, -112, 190, -160, IRD, 6, .85)
    for a0, k in ((-158, 1), (-98, -1), (-34, 1), (38, -1), (96, 1), (150, -1)):
        P = [(a0, -82), (a0 + 9 * k, -98), (a0 - 4 * k, -112), (a0 + 12 * k, -134)]; lava(c, P, 1.15); lava(c, [P[1], (a0 + 24 * k, -104), (a0 + 32 * k, -118)], .9); lava(c, [P[2], (a0 - 18 * k, -120)], .8)
        lava(c, [(a0 + 14, -62), (a0 + 9, -52), (a0 + 14, -42)], .8)
    T = [(-180 + 30 * i, TEETH[i % NZ]) for i in range(NZ + 1)]; c.line([(x, z - 3) for x, z in T], 5, LN); c.line([(x, z - 1) for x, z in T], 4, hx("#b9aea2"))
    c.rect(-190, -64, 190, -82, LN); c.rect(-190, -66, 190, -80, BR); c.rect(-190, -67, 190, -72, BRL, .8, .95); c.rect(-190, -77, 190, -80, BRD, .6, .9)
    for x in range(-165, 180, 30): c.ell(x, -73, 3.6, 3.6, LN); c.ell(x, -72.6, 2.6, 2.8, BRS)
    c.put()

    # ---- big glowing eye in a bronze ring
    c = C("eye", BRD); m = 52
    E = lambda r, col, b=0, al=1, g=None, dx=0, dy=0: c.ell(m + dx, m + dy, r, r, col, b, al, g)
    E(64, BRD); E(51, BR); E(49, BRL, 1.2, .9, None, -1.5, -2.5); E(42.5, LN); E(40, ORD, 0, 1, 255); E(35, OR, 2.5, 1, 255, 0, 2); E(23, ORY, 5, 1, 255, 2, 9)
    E(15, hx("#5a1406"), 1, .95, 0, 0, 0); c.ell(m - 12, m - 14, 9, 8, (255, 255, 255), .6, 1, 255); c.ell(m + 11, m + 11, 4, 3.5, ORY, .6, 1, 255); c.put()

    # ---- flame tongue: crimson root, orange, yellow core and tip; u 0 and 1 are its edges, .5 its ridge
    w, h = ISL["flame"][2:]; c = C("flame", ORD)
    c.rect(-8, -8, w + 8, h + 8, hx("#e8480f"), 0, 1, 210); c.rect(-8, h * .74, w + 8, h + 8, hx("#a81f14"), 9, .95, 90)
    tongue = lambda k, y0: [(w * .5 + k * w * a, h * b + (1 - b) * y0) for a, b in ((-.5, 1.08), (-.42, .72), (-.5, .5), (-.24, .56), (-.2, .3), (0, 0), (.2, .3), (.24, .56), (.5, .5), (.42, .72), (.5, 1.08))]
    c.fill(tongue(.82, -4), OR, 1.2, 1, 255); c.fill(tongue(.52, h * .12), hx("#ffb53a"), 1.2, 1, 255); c.fill(tongue(.24, h * .22), ORY, 1.5, .95, 255); c.rect(-8, -8, w + 8, h * .10, hx("#ffc348"), 5, .9, 255); c.put()

    # ---- bronze feather, ridge in the middle, tip at the top of the island
    w, h = ISL["feather"][2:]; c = C("feather", BR)
    c.rect(-8, h * .72, w + 8, h + 8, BRD, 6, .9); c.rect(-8, -8, w * .5, h * .7, BRL, 4, .75)
    for y in range(20, h + 24, 26): c.line([(-6, y - 26), (w / 2, y), (w + 6, y - 26)], 1.4, BRD, .5, .6)
    c.line([(-1, -8), (-1, h + 8)], 5, BRD, .8); c.line([(w + 1, -8), (w + 1, h + 8)], 5, BRD, .8); c.line([(w / 2, -8), (w / 2, h + 8)], 3.4, BRS, .3); c.put()

    # ---- shoulder of the wing: iron with a crimson patch and a scalloped bronze edge
    w, h = ISL["shoulder"][2:]; c = C("shoulder", IR); c.rect(-8, -8, w + 8, h * .4, IRL, 5, .9); e = [(w * i / 12, h * (.80 if i % 2 else .58)) for i in range(-1, 14)]; c.fill([(-9, h + 9)] + e + [(w + 9, h + 9)], CR); c.line(e, 6.5, LN); c.line(e, 4.4, BR); c.line([(x, y - .8) for x, y in e], 1.6, BRS)
    lava(c, [(w * .1, h * .1), (w * .22, h * .3), (w * .18, h * .5)], .7); lava(c, [(w * .6, h * .1), (w * .7, h * .3), (w * .64, h * .5)], .7); c.put()

    w, h = ISL["brow"][2:]; c = C("brow", BR); c.rect(-8, -8, w + 8, h * .4, BRL, 2); c.rect(-8, h * .72, w + 8, h + 8, BRD, 2)
    for x in range(10, w, 16): c.line([(x, h * .75), (x + 9, h * .12)], 1.6, BRD, .4, .8); c.line([(x + 2.5, h * .75), (x + 11.5, h * .12)], 1.2, BRS, .4, .8)
    c.put()
    w, h = ISL["gold"][2:]; c = C("gold", BR); c.rect(-8, -8, w + 8, h * .38, BRL, 3); c.rect(-8, h * .68, w + 8, h + 8, BRD, 3); c.put()
    w, h = ISL["nest"][2:]; c = C("nest", OR); c.rect(-8, -8, w + 8, h + 8, OR, 0, 1, 230); c.rect(-8, -8, w + 8, h * .45, hx("#8f2410"), 5, 1, 60); c.rect(-8, -8, w + 8, h * .12, hx("#b9aea2"), 1, 1, 0); c.put()

    A.save(os.path.join(HERE, "medic_drone-g3.png"))
    GL.convert("RGB").save(os.path.join(HERE, "medic_drone-g3_glow.png"))
    print("PAINTED")

if "--paint" in sys.argv:
    paint()
    sys.exit()

def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 512, 1 - (y + min(max(v, 0), 1) * h) / 512)

class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat = [], [], [], []
    def add(m, ids, uvs, flat):
        P = [np.array(m.v[i]) for i in ids]
        if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) > .05:
            m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, ref, flat=False, back=None):
        for side in ((0, 1) if back else (0,)):
            n0 = len(m.f); key = {}; ids = []
            for r in pts:
                row = []
                for p in r:
                    k = tuple(round(float(x), 2) for x in p)
                    if k not in key: key[k] = len(m.v); m.v.append(k)
                    row.append(key[k])
                ids.append(row)
            R, C_ = len(pts), len(pts[0])
            U = uvs if not side else [[back(i / (C_ - 1), r / (R - 1)) for i in range(C_)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C_ - 1):
                    a, b, c, d = ((ids[y][x], U[y][x]) for y, x in ((r, i), (r, i + 1), (r + 1, i + 1), (r + 1, i)))
                    [m.add([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); q = (A + B + C3) / 3
                tot += np.cross(B - A, C3 - A).dot(q - np.array(ref(q)))
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]
    def tube(m, path, n, isl, flat=True):
        P = [np.array(p[:3], float) for p in path]; rows, uvs = [], []; A = np.linspace(0, 360, n + 1)
        for i, c in enumerate(P):
            t = nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
            s = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([0, -1., 0])
            a = nrm(s - t * t.dot(s)); b = np.cross(t, a)
            rows.append([c + path[i][3] * (a * math.cos(math.radians(d)) + b * math.sin(math.radians(d))) for d in A])
            uvs.append([uv(isl, i / max(1, len(P) - 1), j / n) for j in range(n + 1)])
        m.grid(rows, uvs, lambda q: min(P, key=lambda c: np.linalg.norm(c - q)), flat)

    def tongue(m, isl, path, up, n=4, flip=False):
        """A plump pointed blade. path: (x, y, z, half width, half thickness), root first; up: where its ridge looks."""
        P = [np.array(p[:3], float) for p in path]; rows, uvs = [], []; A = [180 - 360 * i / n for i in range(n + 1)]
        for i, c in enumerate(P):
            t = nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); a = np.array(up, float); a = nrm(a - t * t.dot(a)); b = np.cross(t, a); w, h = path[i][3:5]
            rows.append([c + b * w * math.cos(math.radians(d)) + a * h * math.sin(math.radians(d)) for d in A]); v = 1 - i / (len(P) - 1); uvs.append([uv(isl, .5 - .5 * math.cos(math.radians(d)), v) for d in A])
        m.grid(rows, uvs, lambda q: min((lerp(p, r, k) for p, r in zip(P, P[1:]) for k in (0, .5, 1)), key=lambda c: np.linalg.norm(c - q)))

def drone(lod):
    m = Mesh(); far = lod == 2
    def skin(isl, pr, T, N, top=None):
        D = np.linspace(-180, 180, N + 1); Z = lambda i, r: top[i % N] if top and r == 0 else T[r][0]
        m.grid([[(T[r][1] * math.sin(math.radians(d)), T[r][2] - T[r][1] * math.cos(math.radians(d)), Z(i, r)) for i, d in enumerate(D)] for r in range(len(T))],
               [[uv(isl, d / 360 + .5, pr.v(Z(i, r))) for i, d in enumerate(D)] for r in range(len(T))], lambda q: (0, T[len(T) // 2][2], np.clip(q[2], T[-1][0] + 20, T[0][0] - 20)))
    skin("head", PH, [HEAD[0], (112, 88, -4), (24, 66, 0)] if far else HEAD, 5 if far else 10)
    skin("body", PB, [(44, 66, 4), (-70, 106, 10)] if far else BODY, 5 if far else 10)
    skin("shell", PS, [(-44, 130, 8), (-104, 116, 8), (-152, 0, 8)] if far else SHELL, 5 if far else NZ, None if far else TEETH)
    if not far:             # inside of the broken shell, glowing like embers, closed against the body
        D = np.radians(np.linspace(-180, 180, NZ + 1)); m.grid([[(r * math.sin(d), 8 - r * math.cos(d), TEETH[i % NZ] if k == 0 else -72) for i, d in enumerate(D)] for k, r in enumerate((124, 88))], [[uv("nest", .5, k)] * (NZ + 1) for k in (0, 1)], lambda q: (q[0] * 3, 8 + (q[1] - 8) * 3, -300))
    for s in (-1, 1):
        M = lambda x, y, z: np.array([x * s, y, z], float)
        # eyes
        c = M(37, -87, 80); n = nrm([.36 * s, -1, .12]); a = nrm(np.array([1, 0, 0]) - n * n[0]); b = np.cross(a, n); b = b if b[2] > 0 else -b; N = 4 if far else 8; A = [math.radians(d) for d in np.linspace(0, 360, N + 1) + (45 if far else 22.5)]
        R = lambda r, h: [c + n * h + r * (a * math.cos(t) + b * math.sin(t)) for t in A]; U = lambda r: [uv("eye", .5 + .5 * r / 35 * math.cos(t), .5 - .5 * r / 35 * math.sin(t)) for t in A]
        if far: q = R(44, 8); u = U(35); m.grid([[q[0], q[1]], [q[3], q[2]]], [[u[0], u[1]], [u[3], u[2]]], lambda q: c - n * 30)
        else: m.grid([R(36, -16), R(35, 5)], [[uv("gold", i / N, v) for i in range(N + 1)] for v in (1, .1)], lambda q: c + n * (q - c).dot(n)); m.grid([R(35, 5), R(0, 13)], [U(35), U(0)], lambda q: c - n * 30)
        # brow feathers: from the beak over the eye, out to a raised tip beside the head
        if not far:
            Lo = [(0, -108, 82), (36, -112, 113), (72, -76, 122), (98, -34, 134)]; Up = [(0, -101, 100), (34, -92, 130), (70, -58, 138), (98, -34, 134)]; Bk = [(0, -84, 92), (34, -70, 120), (66, -42, 122), (98, -34, 134)]
            m.grid([[M(*e[i]) for e in (Bk, Lo, Up, Bk)] for i in range(4)], [[uv("brow", i / 3, v) for v in (1, .9, 0, .5)] for i in range(4)], lambda q: M(*np.mean([[np.interp(abs(q[0]), [p[0] for p in e], [p[k] for p in e]) for k in range(3)] for e in (Lo, Up, Bk)], 0)), True)
        # wings: a plump shoulder on the body and long bronze feathers, slightly spread and swept back
        if far:
            m.tongue("shoulder", [(*M(78, 0, 14), 34, 26), (*M(140, 24, -26), 34, 16)], (s * .5, 0, 1), 3); m.tongue("feather", [(*M(118, 14, -8), 40, 14), (*M(190, 62, -34), 0, 0)], (s * .4, 0, 1), 3); continue
        F = [((112, -14, -14), (150, -8, -46), (166, -4, -84)), ((116, 6, -6), (164, 20, -30), (190, 32, -62)), ((112, 26, -2), (156, 52, -18), (186, 76, -40)), ((100, 42, -2), (130, 78, -14), (148, 112, -30))]
        for p, q, t in F: m.tongue("feather", [(*M(*p), 22, 12), (*M(*q), 27, 13), (*M(*t), 0, 0)], (s * .55, -.1, 1))
        m.tongue("shoulder", [(*M(66, -2, 14), 20, 12), (*M(92, 2, 8), 40, 26), (*M(124, 12, -10), 38, 20), (*M(140, 18, -22), 14, 6)][::-1], (s * .6, 0, 1), 6)
    # curved beak
    if far: m.tube([(0, -88, 66, 20), (0, -128, 46, 0)], 3, "gold")
    else: m.tube([(0, -86, 66, 19), (0, -114, 62, 14), (0, -130, 40, 0)], 5, "gold", False)
    # crest: flames growing out of the crown and sweeping back
    if far:
        for x in (-1, 0, 1): m.tongue("flame", [(x * 26, -14, 134, 30, 16), (x * 62, 62 + 14 * (x == 0), 176 + 26 * (x == 0), 0, 0)], (x * .3, -.6, 1), 3)
        for x in (-1, 0, 1): m.tongue("flame", [(x * 22, 84, -34, 40, 20), (x * 84, 150, 46 + 48 * (x == 0), 0, 0)], (0, 1, .4), 3)
    else:
        m.tongue("flame", [(0, -44, 132, 20, 12), (0, -22, 172, 31, 16), (0, 18, 194, 20, 11), (0, 56, 208, 0, 0)], (0, -.9, .6))
        for x in (-1, 1): m.tongue("flame", [(x * 22, -20, 132, 20, 12), (x * 46, 8, 160, 24, 13), (x * 68, 50, 174, 0, 0)], (x * .4, -.6, 1))
        m.tongue("flame", [(0, 18, 142, 28, 14), (0, 66, 138, 27, 13), (0, 112, 138, 0, 0)], (0, -.5, 1))
        # tail: a layered fan of fire out of the back, rising behind it
        m.tongue("flame", [(0, 84, -44, 26, 16), (0, 130, -4, 36, 14), (0, 146, 46, 25, 12), (0, 156, 104, 0, 0)], (0, -1, .5))
        for x in (-1, 1):
            m.tongue("flame", [(x * 18, 86, -46, 24, 14), (x * 46, 132, -12, 30, 12), (x * 66, 148, 26, 19, 10), (x * 76, 162, 66, 0, 0)], (x * -.2, -1, .6))
            m.tongue("flame", [(x * 34, 80, -50, 22, 13), (x * 76, 122, -30, 24, 11), (x * 112, 146, 16, 0, 0)], (x * -.3, -1, .8))
    K = WIDTH / (max(p[0] for p in m.v) - min(p[0] for p in m.v)); m.v = [tuple(K * np.array(p) - (0, 0, .018)) for p in m.v]
    return m

import bpy
from mathutils import Vector as V

def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_medic_drone_g3"); mat.use_nodes = True; nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, f)) for f in ("medic_drone-g3.png", "medic_drone-g3_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for lod, name, mx in ((0, "medic_drone_g3_hq", 700), (2, "medic_drone_g3_hq_lod2", 84)):
        M = drone(lod); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}
        me = bpy.data.meshes.new(name); me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f])
        lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob)
        P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(3), "to", P.max(0).round(3), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "drone-g3.blend"), compress=True); print("SAVED")
    if "--nosheet" in sys.argv: return
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = .60
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
    obs[1].hide_viewport = False; N = 560; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod, zoom in ((0, 0, 0, .6), (90, 0, 0, .6), (180, 0, 0, .6), (0, 89.9, 0, .6), (-35, 25, 0, .6), (145, 35, 0, .6), (-35, 25, 1, .6), (-20, 55, 0, 1.8)):
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; cam.data.ortho_scale = zoom
        q, e = math.radians(az), math.radians(el); d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)))
        cam.location = V((0, .02, .02)) + d * 5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k) * math.cos(f), -math.cos(k) * math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(HERE, "_v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im)
        al = A[..., 3:]; out.append(np.concatenate([A[..., :3] * al + np.array([88, 98, 120]) / 255 * (1 - al), np.ones_like(al)], 2))
    os.remove(p); S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0)
    im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

main()
