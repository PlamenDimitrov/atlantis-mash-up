"""Shared helpers of the Rifle hero (mesh class, canvas, export). Adapted from blender/mage/g0. Centimetres, front is -Y, +X is his left."""
import math, os
import numpy as np
def ip(rows, x, c=1): return float(np.interp(x, [r[0] for r in rows], [r[c] for r in rows]))
def lerp(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def sp(v, p): return math.copysign(abs(v) ** p, v)
def smooth(rows, x, c=1):       # Catmull-Rom through the key rows
    k = [r[0] for r in rows]; v = [r[c] for r in rows]; x = min(max(x, k[0]), k[-1]); i = min(max(int(np.searchsorted(k, x)) - 1, 0), len(k) - 2); h = k[i+1] - k[i]; t = (x - k[i]) / h
    m = lambda j: (v[min(j+1, len(v)-1)] - v[max(j-1, 0)]) / (k[min(j+1, len(k)-1)] - k[max(j-1, 0)])
    return (2*t**3 - 3*t*t + 1)*v[i] + (t**3 - 2*t*t + t)*h*m(i) + (-2*t**3 + 3*t*t)*v[i+1] + (t**3 - t*t)*h*m(i+1)
def cat(P, n):
    P = np.array(P, float); out = []
    for s in np.linspace(0, len(P) - 1, n):
        i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]; out.append(.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out)

class Mesh:
    ISL = {}
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def U(m, isl, u, v): x, y, w, h = m.ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)
    def vert(m, p, w, grp):
        sw = lambda k: k if m.s > 0 else k[:-2] + "_r" if k.endswith("_l") else k[:-2] + "_l" if k.endswith("_r") else k
        p = (m.s * p[0], p[1], p[2]); w = {sw(k): x for k, x in w.items() if x > .004}; k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) + 0. for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        """ref: point, or function point -> point, that the faces look away from. back: uv function for a second side."""
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0]); ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]; U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1):
                    a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i]))
                    for t in ((a, b, c), (a, c, d)): m.tri([k[0] for k in t], [k[1] for k in t], flat)
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3; q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s; tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]
    def loft(m, c, r, n, isl, wf, up=(0, 0, 1), vs=None, cap=(0, 1), grp=None, flat=False, half=False, u0=0, u1=1):
        """Tube through the centres c; r = (size along up, size across). half: only the outer half (angle 0..180). cap: close start, end."""
        c = [np.array(x, float) for x in c]; A = np.linspace(0, 180 if half else 360, n + 1); vs = list(vs if vs is not None else np.linspace(0, 1, len(c))); pts, uvs = [], []; up = np.array(up, float)
        for i, p in enumerate(c):
            t = nrm(c[min(i+1, len(c)-1)] - c[max(i-1, 0)]); a = nrm(up - t*np.dot(up, t)); b = np.cross(t, a); pts.append([tuple(p + a*r[i][0]*math.cos(math.radians(d)) + b*r[i][1]*math.sin(math.radians(d))) for d in A]); uvs.append([m.U(isl, lerp(u0, u1, d/A[-1]), vs[i]) for d in A])
        if cap[0]: pts.insert(0, [tuple(c[0])]*(n+1)); uvs.insert(0, uvs[0])
        if cap[1]: pts.append([tuple(c[-1])]*(n+1)); uvs.append(uvs[-1])
        q = np.array(c); m.grid(pts, uvs, wf, lambda p: _near(q, p), grp, flat)
    def box(m, o, ax, ay, az, isl, wf, taper=1.0, inset=.12):
        """Box: centre of the back face o, half axes ax (right), az (up), full depth ay (outwards). Front uses the whole island, the sides its border."""
        o, ax, ay, az = (np.array(x, float) for x in (o, ax, ay, az)); R = [(-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1)]; P = lambda k, d: [tuple(o + ax*x*k + az*z*k + ay*d) for x, z in R]; U = lambda k: [m.U(isl, .5 + x*k/2, .5 - z*k/2) for x, z in R]
        m.grid([P(1, 0), P(1, .8), P(taper, 1), [tuple(o + ay)]*5], [U(1), U(1 - inset/2), U(1 - inset), [m.U(isl, .5, .5)]*5], wf, tuple(o + ay*.4), flat=True)
def _near(q, p):     # nearest point on the polyline
    p = np.array(p); best = None
    for a, b in zip(q, q[1:]):
        d = b - a; t = min(max((p - a).dot(d) / max(d.dot(d), 1e-9), 0), 1); x = a + d*t; e = np.linalg.norm(p - x)
        if best is None or e < best[0]: best = (e, x)
    return best[1]
