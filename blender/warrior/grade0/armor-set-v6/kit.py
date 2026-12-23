"""Small mesh kit: parts made of coloured, weighted, flat-shaded triangles."""
import math, random
from mathutils import Vector as V, noise
from mathutils.bvhtree import BVHTree

RND = random.Random(6)
# ramps go dark to light, 8 shades each; one palette row per ramp
def ramp(a, b): return [tuple(round(a[i] + (b[i] - a[i]) * k / 7) for i in range(3)) for k in range(8)]
RAMPS = {
    "leather": ramp((70, 38, 23), (166, 112, 78)),
    "strap":   ramp((54, 31, 21), (128, 82, 55)),
    "cloth":   ramp((70, 54, 37), (156, 131, 99)),
    "skin":    ramp((160, 96, 64), (250, 196, 154)),
    "hair":    ramp((56, 32, 21), (142, 94, 65)),
    "stitch":  ramp((88, 64, 45), (166, 134, 100)),
    "gold":    ramp((112, 78, 32), (222, 180, 92)),
    "steel":   ramp((78, 80, 86), (188, 192, 200)),
    "eye":     [(14, 18, 24), (20, 70, 104), (38, 120, 160), (72, 160, 196), (196, 204, 208), (236, 240, 242), (255, 255, 255), (40, 24, 18)],
    "lip":     ramp((112, 60, 46), (200, 132, 104)),
}
NAMES = list(RAMPS)

def lerp(a, b, t): return a + (b - a) * t
def sstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def interp(rows, z):
    """rows: [(key, values...)] ascending; smooth-ish linear interpolation."""
    if z <= rows[0][0]: return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0]); return tuple(lerp(p, q, t) for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]
def g(x, c, s): return math.exp(-((x - c) / s) ** 2)
def adiff(a, b): return (a - b + 180) % 360 - 180

class Part:
    def __init__(s, name): s.name, s.v, s.w, s.t = name, [], [], []      # t: (i,j,k,ramp,shade)
    def add(s, verts, faces, col, wf, bias=0, vary=1.0, center=None, orient=True, light=1.0):
        """wf: bone name, function(point) or list of weights. bias: number or list per face."""
        verts = [V(p) for p in verts]
        if orient and faces:
            c = V(center) if center else sum(verts, V()) / len(verts)
            tot = 0
            for f in faces:
                n = V()
                for i in range(1, len(f) - 1): n += (verts[f[i]] - verts[f[0]]).cross(verts[f[i + 1]] - verts[f[0]])
                tot += n.dot(sum((verts[i] for i in f), V()) / len(f) - c)
            if tot < 0: faces = [tuple(reversed(f)) for f in faces]
        o = len(s.v); s.v += verts
        for i, p in enumerate(verts):
            s.w.append({wf: 1.0} if isinstance(wf, str) else (dict(wf[i]) if isinstance(wf, list) else wf(p)))
        for fi, f in enumerate(faces):
            b = bias[fi] if isinstance(bias, list) else bias
            r = col[fi] if isinstance(col, list) else col
            fixed = r.endswith("!"); r = r.rstrip("!")
            fr = RND.gauss(0, .22) * vary
            if len(f) == 4 and ((verts[f[1]] - verts[f[3]]).length < (verts[f[0]] - verts[f[2]]).length) != (RND.random() < .08): f = f[1:] + f[:1]
            for i in range(1, len(f) - 1):
                a, bb, c2 = verts[f[0]], verts[f[i]], verts[f[i + 1]]
                n = (bb - a).cross(c2 - a)
                if n.length < 1e-10: continue
                n.normalize(); m = (a + bb + c2) / 3
                if fixed: sh = b
                else:
                    q = noise.voronoi(m * 10.0)[1][0]; patch = (((q.x * 12.9898 + q.y * 78.233 + q.z * 37.719) * 43.7585) % 1 - .5) * 2.1 * vary      # one shade per hand-sized patch
                    sh = 3.4 + b + fr + RND.gauss(0, .22) * vary + patch + light * (n.z * 1.25 - n.y * .45)
                    sh = max(0, min(7, sh))
                s.t.append((o + f[0], o + f[i], o + f[i + 1], r, int(round(sh))))
        return o
    def mirror(s, o_v, o_t):
        """Mirror everything added since the marks (v count, t count) to the -X side."""
        n = len(s.v) - o_v; base = len(s.v)
        for i in range(o_v, o_v + n):
            p = s.v[i]; s.v.append(V((-p.x, p.y, p.z)))
            s.w.append({(k[:-2] + "_r" if k.endswith("_l") else k): w for k, w in s.w[i].items()})
        for a, b, c, r, sh in s.t[o_t:]:
            d = 0 if r in ("eye",) else RND.choice((-1, 0, 0, 0, 1))
            s.t.append((a - o_v + base, c - o_v + base, b - o_v + base, r, max(0, min(7, sh + d))))
    def mark(s): return len(s.v), len(s.t)
    def bvh(s, a=0, b=None): return BVHTree.FromPolygons(s.v, [t[:3] for t in s.t[a:b]])

# ---- shapes: return (verts, faces)
def loft(rings, closed=True, cap0=False, cap1=False):
    n = len(rings[0]); vs = [p for r in rings for p in r]; fs = []
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n; fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    for flag, i in ((cap0, 0), (cap1, len(rings) - 1)):
        if flag:
            c = sum((V(p) for p in rings[i]), V()) / n; vs.append(c); ci = len(vs) - 1
            for j in range(n):
                k = (j + 1) % n; f = (i * n + j, ci, i * n + k)
                fs.append(f if i == 0 else tuple(reversed(f)))
    return vs, fs

def sheet(cols, normal_of, thick, inner=True):
    """cols: list of columns, each a list of outer points top->bottom. Returns a closed thin solid
    and per-face bias (worn light edges, dark inside)."""
    nc, nr = len(cols), len(cols[0])
    out = [V(p) for c in cols for p in c]
    ins = [p - normal_of(p) * thick for p in out]
    vs = out + ins; N = len(out); fs = []; bi = []
    at = lambda c, r: c * nr + r
    for c in range(nc - 1):
        for r in range(nr - 1):
            q = (at(c, r), at(c + 1, r), at(c + 1, r + 1), at(c, r + 1))
            # both sides use the same diagonal, so they cannot cross when the sheet bends
            two = ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (out[q[0]] - out[q[2]]).length <= (out[q[1]] - out[q[3]]).length else ((q[0], q[1], q[3]), (q[1], q[2], q[3]))
            for tri in two:
                fs.append(tri); bi.append(0)
                if inner: fs.append(tuple(N + i for i in reversed(tri))); bi.append(-2.2)
    edge = [at(c, 0) for c in range(nc)] + [at(nc - 1, r) for r in range(1, nr)] + \
           [at(c, nr - 1) for c in range(nc - 2, -1, -1)] + [at(0, r) for r in range(nr - 2, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]): fs.append((b, a, N + a, N + b)); bi.append(1.3)
    return vs, fs, bi

def band(outer, normals, widthdirs, w, th, closed=True, chamfer=True):
    """Strap along a path: outer = centre points lying on the surface; a raised profile, no hidden back."""
    rings = []
    for p, n, d in zip(outer, normals, widthdirs):
        p, n, d = V(p), V(n).normalized(), V(d).normalized(); h = w / 2
        prof = [(-h, -.013), (-h, th * .6), (-h * .72, th), (h * .72, th), (h, th * .6), (h, -.013)] if chamfer else \
               [(-h, -.013), (-h, th), (h, th), (h, -.013)]
        rings.append([p + d * a + n * b for a, b in prof])
    m = len(rings[0]); vs = [p for r in rings for p in r]; fs = []; bi = []
    n = len(rings)
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        for j in range(m - 1):
            fs.append((i * m + j, k * m + j, k * m + j + 1, i * m + j + 1))
            bi.append(0 if j == (m - 1) // 2 else (1.0 if j > (m - 1) // 2 else -.8))
    if not closed:
        fs.append(tuple(range(m))); fs.append(tuple(reversed(range((n - 1) * m, n * m)))); bi += [.8, .8]
    # orientation: outward along the first normal
    a = fs[(m - 1) // 2]; nn = (vs[a[1]] - vs[a[0]]).cross(vs[a[2]] - vs[a[0]])
    if nn.dot(V(normals[0])) < 0: fs = [tuple(reversed(f)) for f in fs]
    return vs, fs, bi

def rod(a, b, up, r, segs=3, sides=5, sag=.0):
    """A stitch or cord: a fat bent rod whose ends dive into the surface."""
    a, b, up = V(a), V(b), V(up).normalized(); d = (b - a).normalized(); s = d.cross(up).normalized(); rings = []
    for i in range(segs + 1):
        t = i / segs; k = math.sin(math.pi * t); c = a.lerp(b, t) + up * (r * (.1 + .9 * k) + sag * k)
        rr = r * (.72 + .28 * k)
        rings.append([c + (up * math.cos(q) + s * math.sin(q)) * rr for q in (2 * math.pi * j / sides for j in range(sides))])
    return loft(rings, True, True, True)

def frame(c, n, a, hw, hh, bar, th):
    """Buckle: rounded rectangular ring facing n, long axis a."""
    c, n = V(c), V(n).normalized(); a = (V(a) - n * V(a).dot(n)).normalized(); b = n.cross(a)
    def loop(x, y, k): return [(x - k, y), (x, y - k), (x, -y + k), (x - k, -y), (-x + k, -y), (-x, -y + k), (-x, y - k), (-x + k, y)]
    O, I = loop(hw, hh, bar * .8), loop(hw - bar, hh - bar, bar * .3)
    P = lambda q, h: c + a * q[0] + b * q[1] + n * h
    prof = [[P(q, -.007) for q in O], [P(q, th * .75) for q in O], [P(((o[0] * .7 + i[0] * .3), (o[1] * .7 + i[1] * .3)), th) for o, i in zip(O, I)], [P(q, th * .8) for q in I], [P(q, -.007) for q in I]]
    vs = [p for r in prof for p in r]; fs = []
    for i in range(4):
        for j in range(8): k = (j + 1) % 8; fs.append((i * 8 + j, i * 8 + k, i * 8 + 8 + k, i * 8 + 8 + j))
    f = fs[8]; nn = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
    if nn.dot(n) < 0: fs = [tuple(reversed(q)) for q in fs]
    return vs, fs

def lock(path, normals, w, th, ridge=.35):
    """Hair lock: tapered blade with an off-centre ridge, closed underneath."""
    rings = []; n = len(path)
    for i, (p, nr) in enumerate(zip(path, normals)):
        p, nr = V(p), V(nr).normalized()
        d = (V(path[min(i + 1, n - 1)]) - V(path[max(i - 1, 0)])).normalized(); s = d.cross(nr).normalized(); nr = s.cross(d).normalized()
        ww = w(i / (n - 1)) if callable(w) else w; t = th * (.35 + .65 * min(1, ww / .02))
        rings.append([p - s * ww, p - s * ww * .45 + nr * t * .75, p + s * ww * ridge * .3 + nr * t, p + s * ww * .6 + nr * t * .55, p + s * ww, p - nr * t * .35])
    return loft(rings, True, True, True)

class Limb:
    """Round limb along control points, with radius function R(t, deg). 0 deg front, 90 outer, 180 back."""
    def __init__(s, pts, R): s.p, s.R = [(t, V(q)) for t, q in pts], R
    def c(s, t):
        P = s.p; i = 0
        while i < len(P) - 2 and t > P[i + 1][0]: i += 1
        t0, a = P[i]; t1, b = P[i + 1]; return a.lerp(b, (t - t0) / (t1 - t0))
    def cc(s, t): return (s.c(t - .1) + s.c(t) * 2 + s.c(t + .1)) / 4
    def fr(s, t):
        d = (s.c(t + .16) - s.c(t - .16)).normalized(); f = V((0, -1, 0)); f = (f - d * f.dot(d)).normalized()
        o = d.cross(f); o = o if o.x > 0 else -o; return d, f, o
    def dirn(s, t, deg):
        d, f, o = s.fr(t); q = math.radians(deg); return f * math.cos(q) + o * math.sin(q)
    def P(s, t, deg, off=0): return s.cc(t) + s.dirn(t, deg) * (s.R(t, deg) + off)
    def ring(s, t, n, off=0, ph=0, jit=0): return [s.P(t, ph + 360 * j / n, off + (RND.uniform(-jit, jit) if jit else 0)) for j in range(n)]
