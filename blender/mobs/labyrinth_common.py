"""Shared code of the Under-Labyrinth enemies: body pieces, painters, build, export and the picture sheet.

Hero monsters are modelled in the centimetres of blender/mobs/cyclops (its skeleton, 269 high) and then scaled to their size;
hounds in those of blender/mobs/nemean_hound. The left side is +x, the front is -y.
A monster's build.py has shape(m) and PAINT {part: painter}. m.far is True for the far model (LOD2).
The paint is made in 3D: every pixel of the texture knows its place on the model.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watercity_common as wc
from watercity_common import np, bpy, V, noise, step, rgb, line, cells, cracks, rigs, HERE

rad = math.radians
INK = "#1a1214"


def unit(v):
    v = np.array(v, float)
    return v / max(1e-9, np.linalg.norm(v))


def mixw(a, b, t):
    out = {k: w * (1 - t) for k, w in a.items()}
    for k, w in b.items():
        out[k] = out.get(k, 0) + w * t
    return out


# ---------------------------------------------------------------- weights of a hero body
SPINE = [(132, "pelvis"), (143, "spine_01"), (153, "spine_02"), (164, "spine_03"), (183, "spine_04"), (201, "spine_05"), (214, "neck_01"), (221, "neck_02"), (230, "head")]


def spine_w(p, *_):
    z = p[2]
    if z <= SPINE[0][0]:
        return {"pelvis": 1.}
    for (a, m), (b, n) in zip(SPINE, SPINE[1:]):
        if z <= b:
            return {m: 1 - (z - a) / (b - a), n: (z - a) / (b - a)}
    return {"head": 1.}


def torso_w(p, *_):
    w = spine_w(p)
    k = .55 * float(step(15, 30, abs(p[0])) * step(182, 198, p[2]))
    return mixw(w, {"clavicle_l" if p[0] > 0 else "clavicle_r": 1.}, k) if k > .01 and p[2] < 215 else w


def skirt_w(p, *_):
    """Skirts and robes: the pelvis at the top, the legs further down."""
    k = .8 * float(step(138, 95, p[2]))
    r = float(step(-9, 9, p[0]))
    low = .55 * float(step(75, 30, p[2]))
    w = {"pelvis": 1 - k}
    for s, x in (("l", r), ("r", 1 - r)):
        if x * k > .004:
            w["thigh_" + s] = k * x * (1 - low)
            if low:
                w["calf_" + s] = k * x * low
    w = dict(sorted(((a, b) for a, b in w.items() if b > .004), key=lambda i: -i[1])[:4])
    return w


def robe_w(p, *_):
    return spine_w(p) if p[2] > 138 else skirt_w(p)


def cape_w(p, *_):
    return mixw({"spine_05": 1.}, spine_w((0, 0, p[2])), .6) if p[2] > 138 else skirt_w(p)


def on(b):
    return lambda p, *_: {b: 1.}


# ---------------------------------------------------------------- modelling
class Mesh(wc.Mesh):
    def __init__(m, far):
        super().__init__()
        m.far, m.flat = far, set()
        m.poor = far == 1                       # the far model of a plain mob: 250 triangles, of an elite or boss more

    def mouth(m, part, c, d, r, depth, w, n=10, mirror=False, size=(30, 30), up=(0, .1, 1)):
        """The dark or glowing opening of a tube that ends at c with radius r and looks along d."""
        c, d = np.array(c, float), unit(d)
        v = unit(np.array(up, float) - d * np.array(up, float).dot(d))
        u, k = np.cross(d, v), 5 if m.far else n
        A = np.linspace(0, math.tau, k + 1)
        m.island(part, *size)
        m.grid(part, [[tuple(c - d * depth)] * (k + 1), [tuple(c + (u * math.sin(a) + v * math.cos(a)) * r) for a in A]], [[(.5, .5)] * (k + 1), [(.5 + .5 * math.sin(a), .5 + .5 * math.cos(a)) for a in A]], on(w), lambda q: d, mirror=mirror)

    move = None                                 # (matrix, vector): turns and shifts everything that is added

    def grid(m, part, P, ST, W, out, A=None, mirror=False, group=None, first=None):
        if m.move is not None:
            R, t = m.move
            back = lambda p: R.T @ (np.array(p) - t)
            P = [[tuple(R @ np.array(p, float) + t) for p in row] for row in P]
            W0, out0 = W, out
            W, out = (lambda p, *a: W0(tuple(back(p)), *a)), (lambda q: R @ np.array(out0(tuple(back(q))), float))
        super().grid(part, P, ST, W, out, A, mirror, group, first)

    def limb(m, part, st, n, W=None, up=(0, -1, 0), mirror=False, size=None, big=1., caps=(None, None), plane=None, fn=4, fr=None, skip=False, arc=None, jag=0,
             both=False, flat=False, e=1., point=0):
        """A closed or open form along a line of stations (x, y, z, half width, half depth, bones, options).
        Depth is towards `up` (s = .5 in the texture), the seam lies opposite. Options: bb depth of the other side, e squareness, ridge: front edge pushed out.
        fn, fr: corners and stations of the far model; skip: not in the far model. arc: only these degrees round (0 = up). jag: torn lower edge."""
        if m.far and skip:
            return
        c = np.array([s[:3] for s in st], float)
        r = np.array([(s[3] + s[4]) / 2 for s in st])
        L = np.r_[0, np.cumsum(np.hypot(np.linalg.norm(np.diff(c, axis=0), axis=1), np.diff(r) * .8))]
        head, tail = [r[0] * .8 if caps[0] is not None else 0, r[-1] * .8 if caps[1] is not None else 0]
        T = (L + head) / max(1e-6, L[-1] + head + tail)
        size = size or (2 * math.pi * max(r) * (abs(arc[1] - arc[0]) / 360 if arc else 1), L[-1] + head + tail)
        size = (size[0] * big, size[1] * big)
        if m.far:
            n = fn
            fr = fr if fr is not None else ([0, len(st) // 2, len(st) - 1] if len(st) > 3 else range(len(st)))
        ids = list(fr) if m.far else list(range(len(st)))
        bones = [s[5] if len(s) > 5 and s[5] else None for s in st]
        bones = [{b: 1.} if isinstance(b, str) else b for b in bones]
        if W is None:
            def W(p, s, t):
                i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2))
                return mixw(bones[i], bones[i + 1], float(np.clip((t - T[i]) / max(1e-9, T[i + 1] - T[i]), 0, 1)))
        ang = np.linspace(rad(arc[0]), rad(arc[1]), n + 1) if arc else np.linspace(-math.pi, math.pi, n + 1)
        rs = np.random.RandomState(len(st) + n)
        P, ST, u = [], [], np.array(up, float)
        frames = []
        for i in range(len(st)):
            d = unit(plane) if plane is not None else unit(c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)])
            v = unit(u - d * u.dot(d))
            if plane is None:
                u = v
            frames.append((d, v, np.cross(d, v)))
        for i in ids:
            s = st[i]
            d, v, side = frames[i]
            o = s[6] if len(s) > 6 else {}
            ee = o.get("e", e)
            row = []
            for j, a in enumerate(ang):
                x, y = math.sin(a), math.cos(a)
                x, y = math.copysign(abs(x) ** ee, x), math.copysign(abs(y) ** ee, y)
                q = c[i] + side * x * s[3] + v * y * (s[4] if y > 0 else o.get("bb", s[4]))
                if o.get("ridge") and abs(a) < 1e-6:
                    q = q + v * o["ridge"]
                if point and y > .9:
                    q = q + v * point
                if jag and i == len(st) - 1:
                    k = (.1, .9, .35, 1., .0, .75, .2, .95)[j % 8] if j < n or arc else .1
                    q = q - np.array((0, 0, 1.)) * jag * (k + .2 * rs.rand() * (0 < j < n))
                row.append(tuple(q))
            P.append(row)
            ST.append([(j / n, float(T[i])) for j in range(n + 1)])
        for k, i, sgn in ((0, ids[0], -1), (1, ids[-1], 1)):
            if caps[k] is not None:
                q = tuple(c[i] + frames[i][0] * sgn * caps[k] * (1 if plane is None else math.copysign(1, (c[-1] - c[0]).dot(frames[i][0]) or 1)))
                row, t = [q] * (n + 1), [(j / n, float(k)) for j in range(n + 1)]
                if k:
                    P.append(row), ST.append(t)
                else:
                    P.insert(0, row), ST.insert(0, t)
        m.island(part, *size)

        def out(q):
            q = np.array(q)
            if arc:
                k = int(np.argmin(np.linalg.norm(c - q, axis=1)))
                return (q - c[k]) * (1, 1, 0) if plane is not None else q - c[k]
            return q - min((a + (b - a) * min(1, max(0, (q - a).dot(b - a) / max(1e-6, (b - a).dot(b - a)))) for a, b in zip(c, c[1:])), key=lambda x: np.linalg.norm(x - q))
        if flat:
            m.flat.add(part)
        m.grid(part, P, ST, W, out, mirror=mirror)
        if both and not m.poor:
            m.grid(part, P, ST, W, lambda q: -np.array(out(q)), mirror=mirror, first=False)

    def dish(m, part, c, normal, rx, ry, high, W, n=10, rings=(0, .6, 1), up=(0, 0, 1), mirror=False, size=None, big=1., outline=None, lip=0, back=False, power=2., skip=False, fn=5,
             flat=False, corners=None):
        """A bulged plate: shield, shoulder plate, gem, eye. outline: function angle -> factor; corners: list of (x, y) as the rim instead.
        lip: the rim bends back this far; back: closed by a second plate, painted as <part>_back."""
        if m.far and skip:
            return
        c, d = np.array(c, float), unit(normal)
        u = unit(np.array(up, float) - d * np.array(up, float).dot(d))
        x = np.cross(u, d)
        if corners:
            rim = [np.array(p, float) for p in corners]
            if m.far and len(rim) > fn:
                rim = [rim[int(round(i * len(rim) / fn)) % len(rim)] for i in range(fn)]
        else:
            n = fn if m.far else n
            rim = [np.array((rx * math.cos(a), ry * math.sin(a))) * (outline(a) if outline else 1) for a in np.linspace(0, math.tau, n + 1)[:-1]]
        rim = rim + [rim[0]]
        rx, ry = max(abs(p[0]) for p in rim), max(abs(p[1]) for p in rim)
        if m.far:
            rings = (0, 1)
            lip = 0
        P, ST = [], []
        for k in rings:
            P.append([tuple(c + x * p[0] * k + u * p[1] * k + d * high * (1 - k ** power)) for p in rim])
            ST.append([(.5 + .47 * k * p[0] / rx, .5 - .47 * k * p[1] / ry) for p in rim])
        if lip:
            P.append([tuple(c + x * p[0] * .97 + u * p[1] * .97 - d * lip) for p in rim])
            ST.append([(.5 + .5 * p[0] / rx, .5 - .5 * p[1] / ry) for p in rim])
        m.island(part, *(np.array(size or (2 * rx, 2 * ry)) * big))
        if flat:
            m.flat.add(part)
        m.grid(part, P, ST, W, lambda q: d if not lip else unit(np.array(q) - c + d * high * .4), mirror=mirror)
        if back:
            b = part + "_back"
            m.island(b, rx * 1.1, ry * 1.1)
            m.grid(b, [[tuple(c - d * lip)] * len(rim), P[-1]], [[(.5, .5)] * len(rim), ST[-1]], W, lambda q: -d, mirror=mirror)

    def slab(m, part, pts, o, ex, ey, thick, W, size=None, big=1., mirror=False, skip=False, mid=None):
        """A blade: a flat outline, thick in the middle and sharp at the rim. pts (x, y) from o along ex and ey."""
        if m.far and skip:
            return
        o, ex, ey = np.array(o, float), unit(ex), unit(ey)
        nn = unit(np.cross(ex, ey))
        q = np.array(pts, float)
        lo, hi = q.min(0), q.max(0)
        mid = np.array(mid if mid is not None else q.mean(0), float)
        st = lambda p: tuple((np.array(p) - lo) / (hi - lo))
        rim = [tuple(p) for p in q] + [tuple(q[0])]
        m.island(part, *((hi - lo) * big if size is None else size))
        m.flat.add(part)
        for s in (1, -1):
            m.grid(part, [[tuple(o + ex * mid[0] + ey * mid[1] + nn * s * thick)] * len(rim), [tuple(o + ex * p[0] + ey * p[1]) for p in rim]],
                   [[st(mid)] * len(rim), [st(p) for p in rim]], W, lambda q, s=s: nn * s, mirror=mirror, first=None if s > 0 else False)

    def crystal(m, part, a, b, r, W, n=5, mirror=False, skip=False, mid=.62, size=None):
        """A cut crystal from a to b."""
        a, b = np.array(a, float), np.array(b, float)
        q = a + (b - a) * mid
        w = {k: x for k, x in W(tuple(a)).items()}
        m.limb(part, [(*a, r * .75, r * .75, w), (*q, r, r, w), (*b, 0, 0, w)], n, up=(.2, .9, .3), mirror=mirror, size=size or (20, 24), flat=True, skip=skip, fn=3, fr=[0, 2])

    def horn(m, part, pts, W, n=6, mirror=True, size=None, skip=False, fr=None, up=(0, -1, 0)):
        """A curved horn or spike: points (x, y, z, radius)."""
        w = W((0, 0, 0))
        m.limb(part, [(*p[:3], p[3], p[3], w) for p in pts], n, mirror=mirror, size=size, skip=skip, fn=3, fr=fr, up=up)

    def chain(m, part, pts, w, r=2.2, size=(12, 60), n=4):
        """A stiff hanging chain: links turned by 90 degrees each."""
        p = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            a, b = np.array(a, float), np.array(b, float)
            x, y = (r, r * .35) if i % 2 else (r * .35, r)
            p += [(*(a + (b - a) * .08), x, y, w), (*(a + (b - a) * .92), x, y, w)]
        m.limb(part, p, n, size=size, skip=True, caps=(0, 0))


def curve(pts, n):
    """n points on a soft curve through the given ones; works for any number of values."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(n):
        x = i / (n - 1) * (len(pts) - 1)
        k = min(int(x), len(pts) - 2)
        t = x - k
        a, b, c, d = p[k:k + 4]
        out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out


# ---------------------------------------------------------------- body pieces (hero skeleton)
HAND = np.array((70.5, -26, 140.))               # middle of the left fist; the right one has -x
FORE = unit((17.6, -22.9, -22.9))
TORSO = [(124, -1, 17, 11, 12), (134, -1, 21, 14, 15), (147, -2, 19.5, 14, 13), (160, -2, 23, 16, 14), (174, -1.5, 28, 19, 17), (188, 0, 30, 19, 18), (199, 1.5, 27, 15, 17), (208, 2, 17, 10, 13),
         (216, 1, 10, 8.5, 10), (229, -1, 9.5, 8, 9.5)]


def right(p):
    return np.array((-p[0], p[1], p[2]))


def torso(m, w=1., d=1., rows=TORSO, n=14, part="torso", big=1.25, chest=1., fr=None, fn=None, W=torso_w, e=.86, add=0):
    """The trunk. w, d: width and depth; chest: extra width of the chest. add: thicker all round (armour)."""
    st = []
    for z, y, a, f, b in rows:
        k = 1 + (chest - 1) * float(step(150, 176, z) * step(222, 200, z))
        st.append((0, y, z, a * w * k + add, f * d + add, None, dict(bb=b * d + add)))
    m.limb(part, st, n, W=W, plane=(0, 0, 1), big=big, fn=fn or 6, fr=list(fr or ((0, 2, 5, 9) if m.poor else (0, 2, 5, 7, 9))), e=e)


def arms(m, r=1., n=8, part="arm", big=1.15, fore=1., up=1., fr=(0, 3, 5, 7), side=None, start=0):
    """Both arms from inside the chest to the wrist. side: only 'l' or 'r'."""
    U, F, H = "upperarm_l", "lowerarm_l", "hand_l"
    st = [((15, 4, 200), 9, 11, {"clavicle_l": .6, "spine_05": .4}), ((25, 3.5, 202), 11.5, 12, {"clavicle_l": .6, U: .4}), ((33.5, 3.2, 193), 11.5, 12, U), ((41, 3, 181), 9.6, 10.2, U),
          ((48, 2, 169.5), 8, 8.2, {U: .5, F: .5}), ((54.5, -6, 161), 9.2, 8.8, F), ((60.5, -13.5, 153.4), 7.4, 7.2, F), ((65.5, -20, 147), 5.8, 5.6, {F: .5, H: .5})]
    st = [(*p, a * r * (up if i < 4 else fore if i > 4 else 1), b * r * (up if i < 4 else fore if i > 4 else 1), w) for i, (p, a, b, w) in enumerate(st)][start:]
    if side == "r":
        st = [(-s[0], *s[1:5], {wc.twin(b): x for b, x in s[5].items()} if isinstance(s[5], dict) else wc.twin(s[5])) for s in st]
    m.limb(part, st, n, mirror=side is None, big=big, fn=3 if m.poor else 4, fr=[i - start for i in ((0, 4, 7) if m.poor else fr) if i >= start])


def fists(m, r=1., part="hand", big=1.6, side=None):
    d = unit((.5, -.55, -.67))
    a = np.array((65, -19.4, 147.6))
    s = 1 if side != "r" else -1
    w = "hand_l" if s > 0 else "hand_r"
    f = lambda p: (p[0] * s, p[1], p[2])
    st = [(*f(a + d * t), x * r, y * r, w, dict(e=.75)) for t, x, y in ((0, 5.2, 5), (5, 7, 7.6), (12, 7.4, 8.4), (18, 5.4, 6.8))]
    m.limb(part, st, 8, mirror=side is None, up=(-.75 * s, -.65, 0), big=big, caps=(None, 2), fr=[0, 2], fn=3 if m.poor else 4)
    m.limb("thumb", [(*f(a + d * 4 + np.array((-5, -4, 1)) * r), 2.6 * r, 2.6 * r, w), (*f(a + d * 10 + np.array((-6.5, -6, 0)) * r), 2.9 * r, 2.9 * r, w), (*f(a + d * 15 + np.array((-2, -9, 0)) * r), 1.8 * r, 1.8 * r, w)],
           5, mirror=side is None, caps=(None, 1), skip=True)


def open_hand(m, r=1., side="l", claw=0., part="hand", palm_up=False, big=1.5):
    """An open hand with four fingers and a thumb."""
    s = 1 if side == "l" else -1
    w = "hand_" + side
    d = unit((.72, -.6, -.1 if palm_up else -.55))
    a = np.array((65, -19.4, 147.6))
    x = unit(np.cross(d, (0, 0, 1)))                       # across the palm
    f = lambda p: (p[0] * s, p[1], p[2])
    m.limb(part, [(*f(a), 5 * r, 4.4 * r, w), (*f(a + d * 7), 6.6 * r, 3.4 * r, w, dict(e=.8)), (*f(a + d * 13), 6 * r, 2.8 * r, w, dict(e=.8))], 6, up=(0, 0, 1), big=big, caps=(None, 1), fr=[0, 2])
    for i, (o, l) in enumerate(((-4.6, 9), (-1.6, 11), (1.6, 10.5), (4.6, 8))):
        b = a + d * 12 + x * o * r
        k = b + (d + x * o * .035) * l * .55 * r + np.array((0, 0, 1.2))
        t = b + (d + x * o * .05) * (l + claw) * r + np.array((0, 0, 3 if palm_up else -3 - claw * .3))
        m.limb("finger", [(*f(b), 1.8 * r, 1.8 * r, w), (*f(k), 1.7 * r, 1.7 * r, w), (*f(t), .4, .4, w)], 4, up=(0, 0, 1), skip=True, size=(12, 14))
    b = a + d * 5 - x * 5.5 * r
    m.limb("finger", [(*f(b), 2 * r, 2 * r, w), (*f(b + (d - x * .5) * 5 * r), 1.7 * r, 1.7 * r, w), (*f(b + (d * 1.2 - x * .5) * (9 + claw * .6) * r), .4, .4, w)], 4, up=(0, 0, 1), skip=True, size=(12, 14))


def legs(m, r=1., n=8, part="leg", big=1., low=1., beast=False, fr=(0, 3, 6)):
    """Thighs and calves; beast: goat or bull legs with a heel that points back."""
    P, Q, F = "thigh_l", "calf_l", "foot_l"
    st = [((12.5, -1.5, 129), 12, 14, {"pelvis": .55, P: .45}), ((14.5, -3, 114), 12, 13.8, P), ((15.8, -4, 93), 10.6, 12, P), ((17, -4.5, 72), 8.4, 9, {P: .5, Q: .5}), ((17.8, -1, 55), 8.6, 9.6, Q),
          ((18.6, 1, 32), 6.8, 7.2, Q), ((19.3, 1.5, 13), 6, 6.6, {Q: .5, F: .5})]
    if beast:
        st[1:] = [((14.8, -4, 112), 13.5, 15.5, P), ((16, -7, 90), 11.5, 13, P), ((17, -8, 70), 9, 10, {P: .5, Q: .5}), ((17.8, 1, 50), 7.4, 8.4, Q), ((18.6, 6, 32), 6.4, 7, Q), ((19.6, -1, 13), 6.6, 6.8, {Q: .4, F: .6})]
    m.limb(part, [(*p, a * r * (low if i > 3 else 1), b * r * (low if i > 3 else 1), w) for i, (p, a, b, w) in enumerate(st)], n, mirror=True, big=big, fr=fr)


def feet(m, r=1., part="foot", big=1.1):
    B = {"foot_l": .4, "ball_l": .6}
    st = [(19, 9 * r, 5 * r, 4 * r, 4.4 * r, "foot_l"), (19.3, 5, 7.5 * r, 6.8 * r, 7.5 * r, "foot_l"), (20, -6, 6.6 * r, 7.4 * r, 6.6 * r, "foot_l"), (22, -17 * r, 4.6 * r, 8 * r, 4.6 * r, B), (23, -26 * r, 3 * r, 5.6 * r, 3 * r, "ball_l")]
    m.limb(part, st, 8, up=(0, 0, 1), plane=(0, -1, 0), mirror=True, big=big, caps=(0, 1), e=.8, fr=[1, 4], fn=3 if m.poor else 4)


def hooves(m, r=1., part="hoof", big=1.2):
    F, B = "foot_l", {"foot_l": .5, "ball_l": .5}
    st = [(19.6, -1, 16, 6.6 * r, 7 * r, F), (20, -4, 11, 8.6 * r, 9.4 * r, F), (20.6, -6, 5, 9.6 * r, 12 * r, B, dict(bb=8 * r)), (21, -7.5, 0, 10.6 * r, 14.5 * r, B, dict(bb=8.5 * r))]
    m.limb(part, st, 8, plane=(0, 0, -1), mirror=True, big=big, caps=(None, 0), fr=[0, 3], fn=3 if m.poor else 4)


def skirt(m, rows, n=12, part="skirt", W=skirt_w, both=True, jag=0, big=1., fn=6, fr=None, arc=None, e=.9, skip=False):
    """Skirt, robe or cape: rows (z, y, half width, front, back). Both sides are modelled."""
    m.limb(part, [(0, y, z, a, f, None, dict(bb=b)) for z, y, a, f, b in rows], n, W=W, plane=(0, 0, 1), jag=jag, both=both and not m.poor, big=big, fn=fn, fr=fr if fr is not None else [0, len(rows) - 1], arc=arc, e=e, skip=skip)


def human_head(m, r=1., n=12, part="head", big=2.2, nose=True, dy=0, dz=-5, fr=(0, 2, 4)):
    st = [(0, -8, 226.5, 4.5, 5, 9), (0, -5, 231, 8.4, 9.5, 10), (0, -3.6, 238, 10.6, 11.6, 12), (0, -3, 247, 11.6, 11.8, 14), (0, -2, 256, 11, 10.8, 13.6), (0, -1.2, 263.5, 7.4, 7.4, 9)]
    m.limb(part, [(x, y * r + dy, 227 + (z - 227) * r + dz, a * r, b * r, "head", dict(bb=c * r)) for x, y, z, a, b, c in st], n, plane=(0, 0, 1), big=big, caps=(1, 3.4 * r), fr=list(fr), fn=6)
    if nose:
        z = lambda q: 227 + (q - 227) * r + dz
        m.limb("nose", [(0, -14.2 * r + dy, z(247), 1.2 * r, 1.2 * r, "head"), (0, -17.6 * r + dy, z(240.4), 2.3 * r, 2.2 * r, "head"), (0, -14.6 * r + dy, z(237.6), 1.6 * r, 1. * r, "head")], 5, plane=(0, 0, 1), size=(16, 14), big=1.4, skip=True)


def helmet(m, r=1., n=12, part="helm", big=2.2, cheek=True, dy=0, dz=-5):
    """A Corinthian helmet: painted eye slits, a sharp brow and nose, cheeks that reach low in front."""
    z = lambda q: 227 + (q - 227) * r + dz
    st = [(0, -5, 221 if cheek else 226, 9.6, 11.5, 10, 2.), (0, -4, 230, 11.6, 13, 12, 2.4), (0, -3.5, 240, 12.8, 13.2, 14, 2.2), (0, -3, 249, 13.2, 13.4, 15, 1.6), (0, -2, 258, 12, 12, 14.4, .8), (0, -1.4, 265.5, 8, 8, 9.6, 0)]
    m.limb(part, [(x, y * r + dy, z(h), a * r, b * r, "head", dict(bb=c * r, ridge=g * r)) for x, y, h, a, b, c, g in st], n, plane=(0, 0, 1), big=big, caps=(None, 3.6 * r), fr=[0, 3, 5], fn=6)


def crest(m, r=1., part="crest", high=13, thick=3., n=8, a0=-40, a1=126, dy=0, dz=-5, size=(26, 70)):
    """A standing plume from the brow over the head to the neck: a thick strip, S = .5 is its outer edge."""
    st = []
    for t in np.linspace(0, 1, n):
        a = rad(a0 + (a1 - a0) * t)
        d = np.array((0, math.sin(a), math.cos(a)))
        h = high * (.62 + .38 * math.sin(math.pi * min(1, t * 1.1)) ** .7) / 2 * r
        c = np.array((0, -2.4 * r + dy, 227 + 21 * r + dz)) + d * (14.5 * r + h + 1.5 * t)
        st.append((*c, thick * r * (1 if t < .7 else 1.6 - t * .85), h, "head"))
    m.limb(part, st, 6, up=(0, -.6, 1), size=size, caps=(0, 0), e=.6, fn=3, fr=[0, n // 2, n - 1])


BULL = np.array((0, -7, -10.))                   # a bull's head sits lower and further forward than a man's


def bull_head(m, r=1., n=10, part="head", big=2.1, long=1., thin=1., fr=(0, 1, 3, 5), at=BULL):
    st = [(10, 238, 11, 11, 11), (-1, 244, 14.5, 13, 14), (-12, 243, 13.4, 11.6, 13), (-22, 237.5, 10.4, 9.4, 11), (-32, 231, 8.6, 7.8, 9), (-38, 227.5, 9.2, 6.8, 7.6)]
    m.limb(part, [(0, (y if y > -12 else -12 + (y + 12) * long) * r + at[1], 227 + (z - 227) * r + at[2], a * r * thin, b * r, "head", dict(bb=c * r)) for y, z, a, b, c in st], n, up=(0, 0, 1), big=big, caps=(None, 2.2 * r), fr=list(fr),
           fn=5 if m.poor else 6)


def bull_kit(m, horn, r=1., ear=True, mane=True, n=6):
    """Horns (points for a head of size 1), ears and a mane for bull_head."""
    f = lambda p: tuple(np.array((0, 0, 227.)) + (np.array(p[:3], float) - (0, 0, 227)) * r + BULL)
    m.horn("horn", [(*f(p), p[3] * r) for p in curve(horn, 8)], on("head"), n=n, size=(30, 72), fr=[0, 4, 7])
    if ear:
        ears(m, f((12, 3, 242)), f((29, 5, 237)), 5.5 * r)
    if mane:
        m.limb("mane", [(*f((0, -13, 253)), 6, 3, "head"), (*f((0, -3, 257.5)), 9.5, 4, "head"), (*f((0, 12, 250)), 13, 6, {"head": .5, "neck_01": .5}), (0, 19, 218, 15, 6, "spine_05"), (0, 24, 192, .5, .5, "spine_04")], 7, up=(0, .6, .8), size=(46, 66), fn=3,
               fr=[0, 2, 4], caps=(None if m.poor else 1, None))


def ears(m, c, tip, r, part="ear", w="head"):
    c, tip = np.array(c, float), np.array(tip, float)
    q = c + (tip - c) * .45
    m.limb(part, [(*c, r * .55, r * .4, w), (*q, r, r * .45, w), (*tip, .2, .2, w)], 5, mirror=True, up=(0, -1, .2), skip=True, size=(16, 14))


def hood(m, r=1., n=12, part="hood", big=1.7, peak=3., deep=9., dy=0, dz=-6):
    """A deep hood with a face, painted on a plate inside it."""
    z = 246 + dz
    st = [(0, 16, z - 8, 9, 12, 14), (0, 8, z, 14.5, 17, 20), (0, -4, z + 2, 16, 19.5, 23), (0, -13, z + 1, 14.4, 19, 21), (0, -18, z, 12.6, 17.6, 18.6)]
    m.limb(part, [(x, y * r + dy, h, a * r, b * r, "head", dict(bb=c * r)) for x, y, h, a, b, c in st], n, up=(0, 0, 1), plane=(0, -1, 0), big=big, caps=(5, None), fr=[0, 2, 4], fn=6, point=peak)
    ring = [(0, -18 * r + dy, z, 12.6 * r, 17.6 * r, 18.6 * r, peak), (0, (-18 + deep) * r + dy, z - 1.5, 10 * r, 13.4 * r, 15 * r, 1)]
    k = 6 if m.far else n
    P, ST = [], []
    for x, y, h, a, b, c, pk in ring + [(0, (-20.5 + deep) * r + dy, z - 1.5, 0, 0, 0, 0)]:
        A = np.linspace(-math.pi, math.pi, k + 1)
        P.append([(a * math.sin(t), y, h + math.cos(t) * (b if math.cos(t) > 0 else c) + (pk if math.cos(t) > .9 else 0)) for t in A])
        ST.append([(.5 + math.sin(t) * a / 26 / r, .5 - math.cos(t) * (b if math.cos(t) > 0 else c) / 40 / r) for t in A])
    m.island("face", 40 * r, 58 * r)
    m.grid("face", P, ST, on("head"), lambda q: (0, -1, 0) if abs(q[0]) + abs(q[2] - z) < 8 else (-q[0], -3, z - q[2]))


def shoulder(m, part="pauldron", c=(30, 3, 204), d=(.62, -.05, .78), rx=16, ry=17, high=9, n=10, lip=5, mirror=True, side=1, big=1.2, fn=4, W=None, outline=None, rings=(0, .6, 1)):
    W = W or on("clavicle_l" if side > 0 else "clavicle_r")
    w = W((0, 0, 0))
    w = mixw(w, {"upperarm_l" if side > 0 else "upperarm_r": 1.}, .5)
    m.dish(part, (c[0] * side, c[1], c[2]), (d[0] * side, d[1], d[2]), rx, ry, high, lambda *_: w, n=n, up=(0, -1, 0), mirror=mirror, lip=lip, big=big, fn=fn, outline=outline, rings=rings)


# ---------------------------------------------------------------- painters
def ax(q):
    return np.c_[np.abs(q.x), q.y, q.z]


def tone(q, base, dark, light, seed=0, rough=9., k=.7, low=.0):
    """Matt surface: skin, leather, cloth. Patches, light from above, shadow below."""
    n = noise(q.P, rough, seed) * .6 + noise(q.P, rough * .35, seed + 1) * .4
    q.base(base)
    h = q.N[:, 2] * .8 - q.N[:, 1] * .22 + (n - .5) * .7
    q.mix(dark, k * step(.12, -.55, h))
    q.mix(light, k * step(.22, .85, h))
    q.mix(dark, .35 * k * step(.55, .75, n))


def metal(q, base, dark, light, seed=0, patina=None, amount=.6, k=1.):
    """Painted metal: a bright band above, a dark one below it, a little light from the ground, wear and patina."""
    n = noise(q.P, 13, seed) * .6 + noise(q.P, 4, seed + 1) * .4
    q.base(base)
    h = q.N[:, 2] * .8 - q.N[:, 1] * .28 + (n - .5) * .55
    q.mix(dark, .8 * k * step(.05, -.55, h))
    q.mix(light, .8 * k * step(.28, .75, h))
    q.mix(dark, .4 * k * np.exp(-((h - .16) / .07) ** 2))
    if patina:
        p = noise(q.P, 10, seed + 3) * .65 + noise(q.P, 3, seed + 4) * .35
        q.mix(patina, amount * step(.47, .62, p))
    q.mix(light, .35 * step(.74, .84, noise(q.P * (1, 1, .25), 1.6, seed + 5)))
    q.mix(dark, .4 * step(.76, .86, noise(q.P, 2.2, seed + 6)))


def dot(q, c, r, col, k=1., sym=True, soft=.5, stretch=(1, 1, 1)):
    P = ax(q) if sym else q.P
    d = np.linalg.norm((P - np.array(c, float)) / np.array(stretch, float), axis=1)
    a = step(r + soft, r - soft, d)
    if col is not None:
        q.mix(col, k * a)
    return a


def brush(q, pts, wide, c, k=.9, sym=True, soft=.45, thin=True, side=None):
    """One brush stroke along 3D points. side: 'f' only on the front, 'b' only on the back."""
    d, at = line(ax(q) if sym else q.P, pts)
    w = wide * np.sin(np.pi * np.clip(at, .06, .94)) if thin else wide
    a = step(w + soft, w - soft * .5, d)
    if side:
        a = a * (step(.25, -.1, q.N[:, 1]) if side == "f" else step(-.25, .1, q.N[:, 1]))
    if c is not None:
        q.mix(c, k * a)
    return a


def edge(q, d, w, c, light=None, ink=INK, k=.95):
    """A raised trim with a dark outline where the distance d is near 0."""
    d = np.abs(d)
    q.mix(ink, .85 * k * step(w + 1.0, w + .35, d))
    a = step(w + .3, w - .2, d)
    q.mix(c, k * a)
    if light:
        q.mix(light, k * a * step(-.1, .6, q.N[:, 2] + .4 * step(w, 0, d)) * .7)
    return a


def rivets(q, u, v, gap, r, c, ink=INK):
    """Dots along a line: u along it, v across it."""
    d = np.hypot((u / gap % 1 - .5) * gap, v)
    q.mix(ink, .8 * step(r + .9, r + .2, d))
    q.mix(c, step(r + .2, r - .3, d))


def muscles(q, dark, light, k=.75, belly=True):
    """Chest, belly and back lines on the trunk."""
    f, b = "f", "b"
    for pts, w in (([(1.5, 0, 176), (12, 0, 171), (22, 0, 176), (28, 0, 187)], 1.5), ([(0, 0, 200), (0, 0, 180), (0, 0, 150)], 1.0), ([(3, 0, 204), (12, 0, 206), (22, 0, 204)], 1.1)) + \
            ((([(3, 0, 166), (9, 0, 164.5), (12, 0, 167)], .9), ([(3, 0, 157.5), (9, 0, 156), (11.5, 0, 158)], .9), ([(12.5, 0, 170), (12, 0, 158), (7, 0, 142)], 1.1), ([(17, 0, 170), (22, 0, 174)], .8), ([(17.5, 0, 163), (22, 0, 167)], .8)) if belly else ()):
        P = np.c_[np.abs(q.x), 0 * q.x, q.z]
        d, at = line(P, pts)
        s = np.sin(np.pi * np.clip(at, .05, .95))
        a = step(.25, -.1, q.N[:, 1])
        q.mix(dark, .45 * k * a * step(w * 3.4, 0, d) * s)
        q.mix(dark, k * a * step(w * s + .4, w * s - .4, d))
        d, at = line(P - (0, 0, 2.6), pts)
        q.mix(light, .4 * k * a * step(1.8, .3, d) * s)
    for pts, w in (([(0, 0, 208), (0, 0, 180), (0, 0, 140)], 1.4), ([(6, 0, 198), (17, 0, 188), (15, 0, 174), (5, 0, 170)], 1.2), ([(4, 0, 160), (14, 0, 150)], .9)):
        P = np.c_[np.abs(q.x), 0 * q.x, q.z]
        d, at = line(P, pts)
        s = np.sin(np.pi * np.clip(at, .05, .95))
        a = step(-.2, .15, q.N[:, 1])
        q.mix(dark, .4 * k * a * step(w * 3.4, 0, d) * s)
        q.mix(dark, .85 * k * a * step(w * s + .4, w * s - .4, d))


def limb_lines(q, dark, light, k=.7, arm=True):
    """Muscle lines on arms or legs, drawn in their flat picture (S round, T along)."""
    P = np.c_[q.S * 40, q.T * 90]
    for pts, w in ((([(8, 22), (14, 33), (13, 42)], 1.0), ([(27, 20), (24, 34), (28, 44)], 1.0), ([(18, 26), (20, 38), (17, 47)], .8), ([(12, 56), (17, 66), (18, 80)], .9), ([(28, 55), (25, 68), (24, 80)], .8)) if arm else
                   (([(14, 8), (17, 25), (15, 38)], 1.), ([(27, 6), (24, 24), (26, 38)], 1.), ([(16, 45), (20, 42), (24, 45)], .9), ([(10, 50), (14, 62), (12, 74)], .9), ([(30, 50), (27, 62), (28, 74)], .9))):
        d, at = line(P, pts)
        s = np.sin(np.pi * np.clip(at, .05, .95))
        q.mix(dark, .35 * k * step(w * 3.5, 0, d) * s)
        q.mix(dark, k * step(w * s + .4, w * s - .35, d))
        d, _ = line(P - (1.8, 0), pts)
        q.mix(light, .4 * k * step(1.3, .3, d) * s)


def fur(q, dark, light, seed=0, k=.7, size=1., tilt=(0, 0, 1)):
    """Hair strokes along `tilt`."""
    s = np.ones(3) - np.abs(np.array(tilt, float)) * .86
    a, b = noise(q.P * s, 1.5 * size, seed + 40), noise(q.P * s, 2.8 * size, seed + 41)
    q.mix(dark, k * step(.56, .72, a) * .8)
    q.mix(light, k * step(.58, .75, b) * .8)


def folds(q, n, dark, light, k=.6, seed=0, wave=.05, t0=0):
    """Cloth folds: soft lines that run down (T) and spread round (S)."""
    s = q.S * n + wave * n * np.sin(q.T * 5 + seed) + (noise(np.c_[q.S * 30, q.T * 14, 0 * q.S], 6, seed) - .5) * .9
    f = np.sin(s * math.tau)
    g = step(t0, t0 + .35, q.T)
    q.mix(dark, k * g * step(-.1, -.95, f))
    q.mix(light, k * .75 * g * step(.35, 1., f))


def torn(q, c, k=.8, at=.8):
    """Dirty, darker lower edge."""
    q.mix(c, k * step(at - .15, 1., q.T + .18 * (noise(q.P, 6, 77) - .5)))


def cloth(q, base, dark, light, n=9, seed=0, k=.6, edge_c=None):
    tone(q, base, dark, light, seed, 14, .6)
    folds(q, n, dark, light, k * .62, seed)
    if edge_c:
        torn(q, edge_c)


def leather(q, base="#6b4128", dark="#3a2018", light="#96643c", seed=3):
    tone(q, base, dark, light, seed, 6, .8)
    q.mix(dark, .5 * step(.72, .84, noise(q.P, 1.8, seed + 9)))


def wood(q, base="#7d5230", dark="#432615", light="#b07c48", seed=5):
    """Grain along T."""
    tone(q, base, dark, light, seed, 10, .5)
    g = noise(np.c_[q.S * 26, q.T * 5, 0 * q.S], 1.6, seed)
    q.mix(dark, .7 * step(.6, .74, g))
    q.mix(light, .55 * step(.40, .26, g))


def bone(q, base="#d6c8a4", dark="#7d6748", light="#f6edd0", rings=0, tip=None):
    """Horn or bone, darker at the root."""
    q.base(base)
    q.mix(dark, .85 * step(.45, 0, q.T))
    q.mix(light, .7 * step(.5, .95, q.T))
    if rings:
        q.mix(dark, .55 * step(.30, .44, np.abs(q.T * rings % 1 - .5)) * step(.95, .5, q.T))
    if tip:
        q.mix(tip, step(.7, .95, q.T))
    q.shade(.84 + .2 * step(-.6, .7, q.N[:, 2] - .3 * q.N[:, 1]))


def crystal(q, base="#35c3d6", dark="#157a9c", light="#c8fbff", glow=.8):
    """Each face its own tone, light edges, white tip."""
    f = np.floor(q.S * 5)
    q.base(base)
    q.mix(dark, .75 * ((f % 2) == 1))
    q.mix(light, .45 * ((f % 5) == 2))
    q.mix(light, .85 * step(.09, .03, np.minimum(q.S * 5 % 1, 1 - q.S * 5 % 1)))
    q.mix(light, .8 * step(.75, 1., q.T))
    q.mix(dark, .6 * step(.25, .0, q.T))
    q.G[:] = np.maximum(q.G, glow * (.45 + .55 * q.T))


def steel(q, base="#8d9aa3", dark="#48535d", light="#dfe8ea", seed=8):
    metal(q, base, dark, light, seed)


def glow(q, a, c, hot=None, k=1.):
    """Light from inside: colour c where a is 1, a hotter middle."""
    a = np.clip(a, 0, 1)
    q.mix(c, a)
    if hot:
        q.mix(hot, step(.75, 1., a))
    q.G[:] = np.maximum(q.G, k * a)


def eyes(q, c, r, col, hot="#ffffff", socket=INK, stretch=(1.3, 1, .8), glows=1., big=1.6):
    dot(q, c, r * big, socket, .9, stretch=stretch, soft=.7)
    a = dot(q, c, r, col, 1., stretch=stretch, soft=.4)
    dot(q, c, r * .45, hot, 1., stretch=stretch, soft=.4)
    q.G[:] = np.maximum(q.G, glows * a)


def fist_lines(q, dark):
    """Fingers on a closed fist."""
    for s in (.36, .5, .64):
        q.mix(dark, .8 * step(.028, .012, np.abs(q.S - s)) * step(.42, .5, q.T))
    q.mix(dark, .6 * step(.05, .02, np.abs(q.T - .5)) * (np.abs(q.S - .5) < .27))


def mace_rings(q, at, w=.02, c=None, light=None):
    for t in at:
        k = np.abs(q.T - t)
        q.mix(INK, .8 * step(w * 1.8, w * 1.1, k))
        if c:
            q.mix(c, step(w * 1.1, w * .8, k))


# ---------------------------------------------------------------- skeletons
def skeleton(kind, k, joints):
    if kind == "crab":
        return rigs.build(bpy, "crab", {b: (*(np.array(j[:3], float) * k), j[3] * k) for b, j in joints.items()})
    src = "nemean_hound" if kind in ("hound", "cerberon") else "cyclops"
    with bpy.data.libraries.load(os.path.join(HERE, src, src + ".blend")) as (a, b):
        b.objects = ["root"]
    arm = b.objects[0]
    bpy.context.collection.objects.link(arm)
    arm.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    E = arm.data.edit_bones
    if kind == "gorgon":
        for n in [b.name for b in E if b.name.split("_")[0] in ("thigh", "calf", "foot", "ball")]:
            E.remove(E[n])
    for n, parent, a, b in joints or ():
        e = E.new(n)
        e.head, e.tail, e.parent = V(a), V(b), E[parent]
        e.align_roll(V((0, 0, 1)) if abs((V(b) - V(a)).normalized().z) < .9 else V((0, -1, 0)))
    at = {b.name: (b.head * k, b.tail * k, b.roll) for b in E}
    for b in E:
        b.use_connect = False
    for b in E:
        b.head, b.tail, b.roll = at[b.name]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


# ---------------------------------------------------------------- build
def build(name, kind, size, limits, shape, PAINT, joints=None, axis=2, apart=(), finish=None):
    """size: centimetres along the axis (2 = high, 1 = long). apart: parts that do not count for the size (weapons)."""
    folder = os.path.join(HERE, name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = .01
    near, far = Mesh(0), Mesh(1 if limits[1] < 300 else 2)
    shape(near)
    shape(far)
    use = {i for f, p in zip(near.f, near.part) if p not in apart for i in f}
    p = np.array([near.v[i] for i in use])
    lo, hi = p.min(0), p.max(0)
    k = size / (hi[axis] - (0 if axis == 2 else lo[axis]))
    top = hi[2]
    floor = lo[2] if kind == "crab" else 0
    shift = (lo[1] + hi[1]) / 2 if kind == "crab" else 0

    def put(q):
        return (q[0] * k, (q[1] - shift) * k, (q[2] - floor) * k)
    if kind == "crab":
        joints = {b: (j[0], j[1] - shift, j[2] - floor, j[3]) for b, j in joints.items()}
    arm = skeleton(kind, k, joints)
    places = wc.pack(near.parts)

    def paint(part, q):
        f = PAINT.get(part) or PAINT.get(part.replace("_back", "") if part.endswith("_back") and part not in PAINT else part)
        if f is None:
            raise KeyError(name + ": no painter for " + part)
        f(q)
        q.shade(.84 + .2 * step(-.1 * top, .85 * top, q.z))
    colour, light = wc.texture(near, places, paint, name, folder)
    light.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new("M_" + name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .8
    b.inputs["Specular IOR Level"].default_value = .15
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = colour, light
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6])
    nt.links.new(e.outputs[0], x.inputs[7])
    nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .8
    obs = []
    for mesh, tail, limit in ((near, "_hq", limits[0]), (far, "_hq_lod2", limits[1])):
        ob = wc.make(mesh, name + tail, places, arm, mat, put)
        for poly, part in zip(ob.data.polygons, mesh.part):
            poly.use_smooth = part not in mesh.flat
        obs.append(ob)
        n = len(ob.data.polygons)
        W = [[g.weight for g in v.groups] for v in ob.data.vertices]
        z = np.array([put(v) for v in mesh.v])
        good = all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W)
        count = {}
        for part in mesh.part:
            count[part] = count.get(part, 0) + 1
        print("CHECK", ob.name, n, "/", limit, "| weights", "ok" if good else "BAD", "| size", np.round(np.ptp(z, axis=0)).astype(int), "| z %.1f" % z[:, 2].min(), "| k %.3f" % k)
        if n > limit or "count" in sys.argv:
            print("   ", dict(sorted(count.items(), key=lambda i: -i[1])))
        if n > limit or not good:
            raise ValueError(name + ": too many triangles or bad weights")
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(folder, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False,
                                 bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    obs[1].hide_render = obs[1].hide_viewport = True
    for i in bpy.data.images:
        i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, name + ".blend"), compress=True)
    if "nosheet" not in sys.argv:
        sheet(folder, obs[0])


def stage():
    """Camera and light of the pictures."""
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 8
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .86
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.collection.objects.link(cam)
    s.collection.objects.link(sun)
    s.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_end = 20000
    sun.data.energy, sun.data.angle = 1.1, .3
    return s, cam, sun


def shot(s, cam, sun, file, X, Y, p, az, el, scale=None):
    """One picture of the points p from this direction: returns its pixels on the dark ground, and the scale it needs."""
    q, e = rad(az), rad(el)
    d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)))
    rot = (-d).to_track_quat("-Z", "Y").to_euler()
    M = np.array(rot.to_matrix())
    c = p @ M
    need = max(np.ptp(c[:, 0]), np.ptp(c[:, 1]) * X / Y) * 1.06
    if scale is None:
        return need
    mid = (c.min(0) + c.max(0)) / 2
    cam.location, cam.rotation_euler = V(M @ mid) + d * 5000, rot
    cam.data.ortho_scale = scale * max(1, X / Y) if X < Y else scale
    a, f = rad(az - 30), rad(50)
    sun.rotation_euler = (-V((math.sin(a) * math.cos(f), -math.cos(a) * math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = X, Y
    s.render.filepath = file
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(file, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    a = np.array(im.pixels[:]).reshape(Y, X, 4)
    bpy.data.images.remove(im)
    al = a[..., 3:]
    return np.concatenate([a[..., :3] * al + np.array([48, 63, 76]) / 255 * (1 - al), np.ones_like(al)], 2)


def write(file, a):
    im = bpy.data.images.new("sheet", a.shape[1], a.shape[0])
    im.pixels = a.astype(np.float32).ravel()
    im.filepath_raw = file
    im.file_format = "PNG"
    im.save()


def sheet(folder, ob):
    """Front, side, back and three quarters from above, all at one scale."""
    s, cam, sun = stage()
    p = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
    file = os.path.join(folder, "sheet.png")
    views = [(0, 0), (90, 0), (180, 0), (35, 38)]
    N = 640
    k = max(shot(s, cam, sun, file, N, N, p, *v) for v in views)
    write(file, np.concatenate([shot(s, cam, sun, file, N, N, p, *v, scale=k) for v in views], 1))
    print("SHEET", file)


# ---------------------------------------------------------------- shared pieces of several monsters
def shaft(m, a, b, r, w, part="shaft", n=6, up=(0, -1, 0), size=(14, 150), caps=(1, 1)):
    a, b = np.array(a, float), np.array(b, float)
    m.limb(part, [(*a, r, r, w), (*((a + b) / 2), r * .92, r * .92, w), (*b, r, r, w)], n, up=up, size=size, caps=caps, fn=3, fr=[0, 2])


def sword(m, w, grip, d, flat_n, length=100, wide=6.5, part="blade", guard=14, hilt=11, r=2.1):
    """A sword from the fist along d; flat_n: direction the broad side looks to."""
    grip, d = np.array(grip, float), unit(d)
    x = unit(np.cross(d, flat_n))
    m.limb(part, [(*(grip + d * hilt), wide * .82, 1.3, w), (*(grip + d * (hilt + length * .62)), wide, 1.4, w), (*(grip + d * (hilt + length * .84)), wide * .86, 1.1, w), (*(grip + d * (hilt + length)), .1, .1, w)],
           4, up=flat_n, size=(34, 120), flat=True, fn=4, fr=[0, 3])
    m.limb("hilt", [(*(grip - d * (hilt + 3)), 3, 3, w), (*(grip - d * hilt), 3.2, 3.2, w), (*(grip - d * (hilt - 2)), r, r, w), (*(grip + d * (hilt - 1)), r, r, w)], 6, up=flat_n, size=(20, 34), caps=(1, None), skip=True)
    c = grip + d * hilt
    m.limb("guard", [(*(c - x * guard + d * 3), 2.2, 1.8, w), (*(c - x * guard * .4), 2.2, 2.2, w), (*c, 4, 3, w), (*(c + x * guard * .4), 2.2, 2.2, w), (*(c + x * guard + d * 3), 2.2, 1.8, w)], 5, up=flat_n, size=(18, 40), caps=(0, 0), fn=3, fr=[0, 4])


def sleeve(m, r=1., long=10., part="sleeve", n=8, jag=5, big=1., fr=(0, 3), mirror=True, side="l", wide=1.):
    """A wide sleeve that hangs open under the wrist."""
    U, F = "upperarm_" + side, "lowerarm_" + side
    s = 1 if side == "l" else -1
    st = [((44, 3, 176), 10, 10, 10, {U: 1.}), ((51, -1.5, 166), 11, 10.5, 13, {U: .4, F: .6}), ((57, -9, 158), 11.5 * wide, 9.5, 15 + long * .5, F), ((63.5, -17.5, 149.5), 12.5 * wide, 8.5, 17 + long, F)]
    m.limb(part, [(p[0] * s, p[1], p[2], a * r, b * r, w, dict(bb=c * r)) for p, a, b, c, w in st], n, up=(0, 0, 1), mirror=mirror, both=True, big=big, fr=list(fr), jag=jag)


def scarab(m, spikes, scythe=False, mid=.62, horn=((-70, 38, 6.5), (-88, 36, 6), (-101, 46, 5), (-106, 60, 3.4), (-101, 74, .3)), n=14):
    """The big beetle on the crab skeleton. y: front is negative. spikes: list of (from, to, radius)."""
    B = on("body")
    st = [(66, 36, 12, 7, 6), (56, 38, 31, 24, 12), (36, 41, 46, 41, 17), (14, 43, 51, 49, 20), (6, 43, 51.5, 50, 20), (5, 43, 55, 54.5, 20), (-15, 43, 52, 53, 20), (-16, 43, 55, 56.5, 20), (-34, 42, 47, 49, 18), (-50, 39, 32, 33, 14)]
    m.limb("shell", [(0, y, z, a, b, "body", dict(bb=c)) for y, z, a, b, c in st], n, up=(0, 0, 1), plane=(0, -1, 0), caps=(3, 2), big=1.35, fn=6, fr=[0, 2, 5, 7, 9] if not m.poor else [0, 2, 7, 9], e=.92)
    m.limb("head", [(0, y, z, a, b, "body", dict(bb=c)) for y, z, a, b, c in ((-46, 37, 25, 20, 12), (-60, 34, 21, 16, 12), (-71, 31, 15, 11, 9), (-78, 28, 8, 5, 6))], 10, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 1), big=1.7, fn=5, fr=[0, 3])
    m.limb("horn", [(0, y, z, r * .8, r, "body") for y, z, r in horn], 6, up=(0, -.6, -1), size=(30, 60), fn=3, fr=[0, 2, 4])
    for a, b, r in spikes:
        m.crystal("crystal", a, b, r, B, mirror=a[0] > 0, skip=r < 5.5, n=5, mid=mid)
    if not m.far:
        m.limb("jaw", [(*p, r, r, "body") for p, r in (((8, -70, 27), 4), ((13, -80, 23), 4.2), ((11, -90, 18), 3), ((3, -95, 14), .3))], 5, up=(0, 0, 1), mirror=True, size=(22, 34))
    legs = [((40, -16, 34), (68, -20, 52), (84, -28, 0)), ((43, 14, 34), (70, 20, 52), (88, 30, 0)), ((36, 40, 33), (58, 58, 48), (74, 86, 0))]
    k = 3 if m.far else 6
    for i, (a, b, c) in enumerate(legs, 1):
        a, b, c = (np.array(x, float) for x in (a, b, c))
        o = unit((b - a) * (1, 1, 0))
        A, L = f"leg_l_{i}a", f"leg_l_{i}b"
        m.limb("leg_a", [(*a, 5.5, 5.5, A), (*(a + (b - a) * .75), 7, 7.5, A), (*(b + o), 5, 5, A)], k, up=(0, 0, 1), mirror=True, size=(38, 34), caps=(None, 1), fn=3, fr=[0, 2])
        m.limb("leg_b", [(*(b + (0, 0, 2)), 5, 5, L), (*(b + (c - b) * .22 + o * 3), 7, 7.5, L), (*(b + (c - b) * .56 + o * 2), 5, 5.4, L), (*(b + (c - b) * .60 + o * 2), 3.6, 4, L), (*(b + (c - b) * .82), 3.6, 4, L), (*(c + o * 5), .4, .4, L)],
               k, up=o, mirror=True, size=(38, 62), fn=3, fr=[0, 5])
    C1, C2, CP = "claw_l_01", "claw_l_02", "claw_l_pinch"
    if scythe:
        m.limb("arm", [(26, -44, 34, 8, 8, C1), (46, -56, 38, 7.5, 7.5, C1), (60, -62, 56, 6.5, 6.5, C1), (66, -64, 76, 5.5, 5.5, C1)], 7, up=(0, -1, 0), mirror=True, size=(44, 60), caps=(None, 1), fn=3, fr=[0, 1, 3])
        m.slab("scythe", [(-7, 6), (0, 26), (11, 12), (17, 14), (20, -2), (26, -4), (26, -20), (31, -24), (28, -44), (27, -58), (18, -84), (17, -60), (12, -40), (5, -20)], (66, -66, 72), (.72, -.62, 0), (0, -.08, 1), 4.6, on(C2), mirror=True, big=1.25, mid=(16, -16))
    else:
        m.limb("arm", [(28, -42, 34, 7, 7, C1), (44, -56, 42, 9, 9, C1), (54, -64, 48, 7, 7, C1)], 7, up=(0, 0, 1), mirror=True, size=(44, 40), caps=(None, 1), fn=3, fr=[0, 2])
        m.limb("claw", [(54, -64, 50, 7, 7, C2), (59, -71, 40, 10.5, 11, C2), (59, -75, 27, 9, 10, C2), (58, -76, 22, 10.5, 11, C2), (57, -78, 17, 7, 9, C2)], 7, up=(0, -1, 0), mirror=True, size=(56, 44), caps=(None, 1), fn=3, fr=[0, 4])
        m.limb("nail", [(62, -78, 19, 4.6, 5, C2), (65, -86, 9, 3.6, 4, C2), (58, -93, 0, .3, .3, C2)], 5, up=(0, -1, 0), mirror=True, size=(22, 30), fn=3, fr=[0, 2])
        m.limb("nail", [(52, -78, 19, 4, 4.4, CP), (49, -86, 10, 3.2, 3.6, CP), (54, -92, 1, .3, .3, CP)], 5, up=(0, -1, 0), mirror=True, size=(22, 30), skip=True)


SCARAB_JOINTS = dict(body=(0, 10, 44, 36), claw_l_01=(28, -42, 36, 32), claw_l_02=(56, -65, 50, 40), claw_l_pinch=(54, -78, 20, 18), leg_l_1a=(40, -16, 34, 30), leg_l_1b=(68, -20, 52, 50),
                     leg_l_2a=(43, 14, 34, 30), leg_l_2b=(70, 20, 52, 50), leg_l_3a=(36, 40, 33, 30), leg_l_3b=(58, 58, 48, 48))


def human_face(q, dark, light, eye="#ffffff", glows=0, lips="#8a3f3a", dz=-5, dy=0, brow=True, r=1.9):
    z = 246 + dz
    y = -14.5 + dy
    dot(q, (4.6, y, z), 4.2, dark, .55, stretch=(1.2, 1, .8), soft=2.)
    eyes(q, (4.6, y, z), r, eye, stretch=(1.4, 2, .7), glows=glows)
    if brow:
        brush(q, [(1.6, y - 1.5, z + 2.6), (5, y, z + 4.4), (9.5, y + 3, z + 3.2)], 1.1, dark, .95)
    dot(q, (0, y - 2, z + 9), 4.5, light, .5, stretch=(1.4, 2, .8), soft=2.5)
    dot(q, (7, y + 2, z - 6), 3, light, .45, soft=2.)
    brush(q, [(8.5, y + 3, z - 6), (6.6, y + 1, z - 11)], 1.0, dark, .6)
    brush(q, [(0, y - 1, z - 11.6), (2.4, y, z - 11.0), (4, y + 1, z - 11.6)], 1.2, lips, .95)
    brush(q, [(0, y - 1, z - 11.7), (4.2, y + 1, z - 11.7)], .5, INK, .9)
    q.mix(dark, .75 * step(233, 228.5, q.z - dz) * step(.0, -.4, q.N[:, 2]))


def skull_face(q, dark="#3a2f2a", eye="#7ff5ee", glows=.9, dz=-5, dy=0, teeth="#e6dcc0"):
    z = 246 + dz
    y = -14 + dy
    dot(q, (4.8, y, z), 3.9, INK, .96, stretch=(1.1, 2, 1), soft=.8)
    if eye:
        eyes(q, (4.8, y, z - .3), 1.25, eye, socket=INK, stretch=(1, 2, 1), glows=glows)
    dot(q, (0, y - 2, z - 6.6), 2., INK, .95, stretch=(.9, 3, 1.4))
    dot(q, (8.4, y + 3, z - 7.6), 3.0, dark, .75, stretch=(1, 1.4, 1.3), soft=1.6)
    brush(q, [(1.5, y - 1, z + 4.7), (5.5, y, z + 5.2), (9.5, y + 3, z + 2.6)], .9, dark, .8)
    f = step(0, -.35, q.N[:, 1]) * step(7.4, 6.8, np.abs(q.x))
    m = np.abs(q.z - (z - 12.2))
    q.mix(INK, f * step(3.4, 2.8, m))
    k = f * step(2.6, 2.2, m)
    q.mix(teeth, k)
    q.mix(INK, k * step(.34, .44, np.abs(q.x / 2.1 % 1 - .5)))
    q.mix(INK, k * step(.5, .2, m))


def helm_slits(q, eye=None, glows=1., z=239.5, y=-15, r=1.5, ink="#120d10", gap=2.6, low=234, trim=None):
    """The T-shaped opening of a Corinthian helmet, with or without glowing eyes."""
    f = step(.1, -.25, q.N[:, 1])
    ax_, zz = np.abs(q.x), q.z - z
    al = np.maximum(np.abs(zz + .16 * (ax_ - 5.2) * -1) / 2.7, np.abs(ax_ - 5.4) / 4.1)
    gp = np.maximum((ax_ - gap * (.65 + .35 * step(low, low - 14, q.z))) / 2.2 + 1, (q.z - low) / 2.2 + 1)
    s = np.minimum(np.hypot(zz - .22 * (ax_ - 5.2), 0) / 2.7 + np.maximum(0, np.abs(ax_ - 5.4) / 4.1 - .35), gp)
    if trim:
        q.mix(INK, f * step(1.62, 1.5, s) * .7)
        q.mix(trim, f * step(1.5, 1.4, s))
    q.mix(ink, f * step(1.06, .94, s))
    if eye:
        a = dot(q, (5.1, y, z), r, None, stretch=(1.5, 3, .75))
        q.mix(eye, a)
        q.mix("#ffffff", dot(q, (5.1, y, z), r * .45, None, stretch=(1.5, 3, .75)))
        q.G[:] = np.maximum(q.G, a * glows)


def pteruges(q, n, base, dark, light, trim=None, stud=None):
    """Hanging leather or metal strips of a soldier's skirt."""
    s = q.S * n % 1
    tone(q, base, dark, light, 11, 12, .6)
    q.mix(light, .5 * step(.35, .12, np.abs(s - .42)))
    q.mix(INK, .95 * step(.40, .47, np.abs(s - .5)))
    if trim:
        q.mix(trim, step(.36, .33, np.abs(s - .5)) * step(.24, .27, np.abs(s - .5)))
        q.mix(trim, step(.88, .9, q.T) * step(.40, .36, np.abs(s - .5)))
    if stud:
        rivets(q, q.S * n * 10, (q.T - .78) * 40, 10, 1.6, stud)


def bull_face(q, dark, light, eye="#ffd977", glows=.3, muzzle="#c99a86", teeth=True, ring=None, r=1.):
    """Face of a bull head of size r (see bull_head)."""
    p = lambda x, y, z: (x * r, y * r + BULL[1], 227 + (z - 227) * r + BULL[2])
    q.mix(muzzle, .75 * step(-31 * r + BULL[1], -36 * r + BULL[1], q.y))
    dot(q, p(4.2, -40.5, 230), 1.9 * r, INK, stretch=(1, 1.3, .8))
    brush(q, [p(8.5, -36, 224.5), p(8.8, -31, 224), p(9, -25, 226)], 1.2 * r, INK, .9)
    brush(q, [p(0, -42, 224), p(5, -41, 223.4), p(8.5, -36, 224.5)], 1.0 * r, INK, .9)
    if teeth:
        for x, y in ((3, -41.5), (6, -40)):
            dot(q, p(x, y, 222.3), 1.0 * r, "#efe2bf", stretch=(.8, 2, 1.3))
    dot(q, p(8.8, -20, 242), 4.4 * r, dark, .7, stretch=(1, 1.5, .9), soft=1.6)
    eyes(q, p(9.3, -20.5, 241.2), 1.7 * r, eye, stretch=(1.2, 1.5, .75), glows=glows, big=1.5)
    brush(q, [p(4, -27, 242), p(8, -22, 245), p(12, -13, 246)], 1.7 * r, dark, .95)
    dot(q, p(0, -20, 249), 5 * r, light, .45, stretch=(.8, 2, 1), soft=2)
    for y in (-26, -29, -32):
        brush(q, [p(0, y, 242), p(5, y + 1, 239)], .6 * r, dark, .5)
    if ring:
        dot(q, p(0, -43, 226.5), 2.3 * r, ring, stretch=(1.2, 2, 1))


# ---------------------------------------------------------------- hounds (skeleton of nemean_hound)
def hound_w(p, *_):
    """Trunk of a hound along y."""
    keys = [(-52, "spine_03"), (-36, "spine_03"), (-14, "spine_02"), (16, "spine_01"), (40, "pelvis")]
    y = p[1]
    if y <= keys[0][0]:
        return {"spine_03": 1.}
    for (a, m), (b, n) in zip(keys, keys[1:]):
        if y <= b:
            t = (y - a) / (b - a)
            return {m: 1.} if m == n else {m: 1 - t, n: t}
    return {"pelvis": 1.}


def headspace(q, r=1., move=None):
    """The paint points of a moved and scaled head, back at the place of the plain one."""
    P = q.P.copy()
    if move is not None:
        P[:, 0] = np.abs(P[:, 0])
        P = (P - move[1]) @ move[0]
        q.N[:] = q.N @ move[0]
    o = np.array((0, -70, 104.))
    q.P = o + (P - o) / r
    q.x, q.y, q.z = q.P.T


def wolf_head(m, head="head", jaw="jaw", neck=("spine_03", "neck_01", "neck_02"), n=10, teeth=True, r=1., move=None, tag=""):
    """Neck and head with an open jaw. The place of the head is the skeleton's; r: size round the root of the head."""
    m.move = move
    o = np.array((0, -70, 104.))
    f = lambda x, y, z: tuple(o + (np.array((x, y, z)) - o) * r)
    m.limb("neck" + tag, [(0, -40, 86, 17, 18, neck[0]), (0, -56, 94, 15.5 * r, 16 * r, neck[1]), (0, -70, 103, 13.5 * r, 13.5 * r, neck[2])], n, up=(0, 0, 1), mirror=move is not None, fn=5, fr=[0, 2], big=.9)
    st = [(-64, 106, 10, 9, 11), (-74, 108, 13.6, 12.4, 12), (-86, 107, 12.6, 11, 8), (-94, 104, 9.8, 9, 6.5), (-103, 101.8, 8.6, 8, 5), (-112, 101, 7.4, 7, 4.4)]
    m.limb("head" + tag, [(*f(0, y, z), a * r, b * r, head, dict(bb=c * r)) for y, z, a, b, c in st], n, up=(0, 0, 1), mirror=move is not None, plane=(0, -1, 0), caps=(None, 2 * r), big=1.7, fn=5, fr=[0, 2, 5], e=.85)
    m.limb("jaw" + tag, [(*f(0, y, z), a * r, b * r, jaw, dict(bb=c * r)) for y, z, a, b, c in ((-78, 95, 10.4, 5, 7), (-90, 88, 8.8, 3.4, 5.4), (-100, 83.4, 7.6, 3, 4.6), (-107, 82.4, 6, 2.6, 4))], 8, up=(0, 0, 1), mirror=move is not None, plane=(0, -1, 0), caps=(None, 1.5), big=1.2, fn=4, fr=[0, 3], e=.8)
    m.limb("maw" + tag, [(*f(0, y, z), a * r, b * r, w, dict(bb=c * r)) for y, z, a, b, c, w in ((-80, 98, 10.6, 5, 5, head), (-90, 95, 7.8, 5, 5.4, {head: .5, jaw: .5}), (-98, 92.5, 6, 3.6, 6, {head: .5, jaw: .5}))], 8, up=(0, 0, 1), mirror=move is not None, plane=(0, -1, 0), caps=(None, 1), size=(40, 26),
           fn=4, fr=[0, 2])
    for s in ((1, -1) if move else (1,)):
        m.horn("ear", [(*f(8 * s, -70, 116), 6 * r), (*f(10.5 * s, -68, 125), 4.6 * r), (*f(13 * s, -66, 138), .3)], on(head), n=5, size=(24, 26), fr=[0, 2], up=(0, -1, .2))
    if teeth and not m.far:
        for x, y, z, l, up in ((5.4, -110, 97.6, 9.5, 1), (6.8, -103, 98, 5.4, 1), (8, -96, 98.6, 5.4, 1), (4.4, -106, 84.4, -8, 0), (6.2, -100, 85.6, -5, 0), (7.4, -93, 87.6, -5, 0)):
            for s in ((1, -1) if move else (1,)):
                m.horn("tooth", [(*f(x * s, y, z), 1.7 * r), (*f(x * .96 * s, y + .5, z - l), .15)], on(head if up else jaw), n=4, size=(10, 10))
    m.move = None


def hound_legs(m, r=1., n=8, bolts=True, spread=0.):
    """Armoured legs with round joints. spread moves the paws outwards only in the mesh."""
    U, L, P = "fl_upper_l", "fl_lower_l", "fl_paw_l"
    st = [(15, -44, 90, 9, 13, {"spine_03": .5, U: .5}), (18, -45, 76, 10.5, 13.5, U), (18.5, -45, 60, 8, 10.4, U), (18, -45, 48, 6, 7, {U: .5, L: .5}), (18, -45, 45, 7.4, 8.6, L), (17.6, -43.5, 30, 7, 7.6, L), (17, -42, 13, 5.6, 6, {L: .5, P: .5})]
    m.limb("leg", [(x, y, z, a * r, b * r, w) for x, y, z, a, b, w in st], n, mirror=True, fr=[0, 2, 4, 6] if not m.poor else [0, 3, 6], fn=4, big=1.1, e=.85)
    U, L, P = "hl_upper_l", "hl_lower_l", "hl_paw_l"
    st = [(12, 49, 90, 9, 14, {"pelvis": .5, U: .5}), (17, 51, 76, 10.5, 16, U), (18.4, 56, 60, 8.4, 12, U), (18, 61.5, 47, 6, 7.4, {U: .5, L: .5}), (18, 63, 42, 6.8, 7.6, L), (17.6, 63, 28, 5.6, 6.4, L), (17, 58.5, 13, 5.4, 6, {L: .5, P: .5})]
    m.limb("hind", [(x, y, z, a * r, b * r, w) for x, y, z, a, b, w in st], n, mirror=True, fr=[0, 2, 4, 6] if not m.poor else [0, 3, 6], fn=4, big=1.1, e=.85)
    for y, w in ((-42, "fl_paw_l"), (58, "hl_paw_l")):
        m.limb("paw", [(17, y + 7, 6, 5.6 * r, 6 * r, w), (17, y - 3, 7, 7.6 * r, 7 * r, w), (17, y - 14, 5, 9 * r, 5 * r, w), (17, y - 20, 3.4, 7.6 * r, 3.4 * r, w)], 8, up=(0, 0, 1), plane=(0, -1, 0), mirror=True, caps=(0, 1), fr=[0, 2], fn=4, e=.7)
        if not m.far:
            for x in (-5.6, 0, 5.6):
                m.horn("claw", [(17 + x * r, y - 19, 4.4, 2.4), (17 + x * 1.15 * r, y - 25, 4, 1.8), (17 + x * 1.2 * r, y - 30, .4, .2)], on(w), n=4, size=(14, 16), up=(0, 0, 1))
    if bolts:
        for c, rr, w in (((26.5, -45, 78), 11, "fl_upper_l"), ((24.6, -45, 46), 6.6, "fl_lower_l"), ((25.6, 53, 77), 10.5, "hl_upper_l"), ((23.6, 62, 45), 6.2, "hl_lower_l")):
            m.dish("bolt", (c[0] * (1 if r <= 1 else .96 + .1 * r), c[1], c[2]), (1, 0, .05), rr * r, rr * r, 2.4, on(w), n=10, rings=(0, .7, 1), lip=5, mirror=True, skip=True)


def bolt_p(q, base, dark, light, gem=None):
    r = np.hypot(q.S - .5, q.T - .5) * 2
    metal(q, base, dark, light, 14)
    edge(q, (r - .86) * 11, 1.3, light)
    q.mix(INK, .85 * step(.62, .56, r))
    q.mix("#8b959b", step(.54, .50, r))
    q.mix("#dfe7e9", .7 * step(.54, .50, r) * step(.5, .3, q.T))
    q.mix(INK, step(.24, .20, r))
    if gem:
        a = step(.30, .24, r)
        glow(q, a, gem, "#e8ffff", .8)


def all_sheet(rows, file, ppm=112):
    """All monsters at one scale, standing side by side. rows: lists of (folder name, turn in degrees); ppm: pixels in a metre."""
    out = []
    for row in rows:
        items = []
        for name, turn in row:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.scene.unit_settings.scale_length = .01
            with bpy.data.libraries.load(os.path.join(HERE, name, name + ".blend")) as (a, b):
                b.objects = [name + "_hq"]
            ob = b.objects[0]
            for i in bpy.data.images:
                i.filepath = os.path.join(HERE, name, os.path.basename(i.filepath.replace("\\", "/")))
            for o in {ob, ob.parent} - {None}:
                bpy.context.collection.objects.link(o)
            bpy.context.view_layer.update()
            p = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
            items.append((name, turn, ob, p))
            q, e = rad(turn), rad(12)
            side, up = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q) * math.sin(e), math.cos(q) * math.sin(e), math.cos(e)))
            u, v = p @ side, p @ up
            X = int(np.ptp(u) * ppm / 100) + 26
            s, cam, sun = stage()
            lo, hi = -75., max(330., {0: 330., 1: 330., 2: 470.}[len(out)])
            frame = np.concatenate([p, [side * u.mean() + up * lo, side * u.mean() + up * hi]])
            Y = int((hi - lo) * ppm / 100)
            items[-1] = shot(s, cam, sun, file, X, Y, frame, turn, 12, scale=max(X, Y) * 100 / ppm)
        out.append(np.concatenate(items, 1))
    W = max(a.shape[1] for a in out)
    ground = np.array([48 / 255, 63 / 255, 76 / 255, 1])
    full = []
    for a in out:
        k = W - a.shape[1]
        full.append(np.concatenate([np.ones((a.shape[0], k // 2, 4)) * ground, a, np.ones((a.shape[0], k - k // 2, 4)) * ground], 1))
    write(file, np.concatenate(full[::-1], 0))
    print("ALL", file, W)


if __name__ == "__main__":
    all_sheet([[(n, 40 if n == "labyrinth_scarab" else 0) for n in ("crystal_satyr", "labyrinth_scarab", "drowned_oarsman", "minotaur_slave", "bronze_hoplite", "maze_spectre")],
               [(n, {"scarab_matriarch": 40, "gear_hound": 55}.get(n, 0)) for n in ("scarab_matriarch", "crypt_captain", "lantern_ferryman", "chainbreaker", "clockwork_centurion", "furnace_cyclops", "gear_hound", "oracle_of_hades")],
               [(n, 40 if n == "cerberon" else 0) for n in ("cerberon", "gear_gorgon", "labyrinth_overseer", "talos")]], os.path.join(HERE, "labyrinth_all.png"))
