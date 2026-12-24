"""The hat with goggles. Made to sit over the hair of ../head/shape.py: crown outside the hair, brim plane above the brows and the braid round her head."""
import math
import numpy as np
import shape as S
HEAD = lambda p: {"head": 1.0}
#        z at y = 0, slope to the back, half width, front y, back y, v
BASE = (158.6, .17, 12.0, -12.4, 14.6)
ROWS = [BASE + (1,), (161.4, .15, 11.5, -12.0, 13.7, .72), (165.8, .08, 10.5, -11.5, 11.8, .29), (168.4, .05, 9.0, -10.0, 10.0, 0)]
TOP = [(168.4, .05, 9.0, -10.0, 10.0), (169.8, .03, 5.2, -5.8, 6.0)]
def pt(r, a, k=1):
    z, sl, w, f, b = r[:5]; q = math.radians(a); s, c = math.sin(q), math.cos(q); yc = (f + b)/2; x = w*k*math.copysign(abs(s)**.95, s); y = yc - (b - f)/2*k*math.copysign(abs(c)**.95, c); return (x, y, z - sl*y)
def brim(a, t):        # t 0 at the crown .. 1 at the edge; short and turned up in front, so the face stays free
    c = math.cos(math.radians(a)); e, d = (S.lerp(7.2, 3.6, c**1.4), S.lerp(-1.5, 1.7, c)) if c > 0 else (S.lerp(7.2, 6.4, -c), S.lerp(-1.5, -1.9, -c)); z, sl, w, f, b = BASE
    x, y, _ = pt((z, sl, w + e*t, f - e*t, b + e*t), a); return (x, y, z - sl*y + d*t**1.8)
def helm(lod):
    m = S.Mesh(); far = lod == 2; n = 6 if far else 20; A = np.linspace(-180, 180, n + 1) + (30 if far else 0); uvh = lambda isl, a, v: S.uv(isl, abs((a + 180) % 360 - 180)/180, v); mid = lambda p: (0, 1, min(p[2], 163))
    R = [ROWS[0], ROWS[2]] if far else ROWS; m.grid([[pt(r, a, 1.04 if far else 1) for a in A] for r in R], [[uvh("crown", a, r[5]) for a in A] for r in R], HEAD, mid, "+c")
    C = [(TOP[0], 1)] if not far else [(ROWS[2], 1.04)]; T = [[pt(r, a, k) for a in A] for r, k in C] + ([] if far else [[pt(TOP[1], a) for a in A]]) + [[(0, 0, 170.2)]*(n + 1)]; q = [1, 0] if far else [1, .58, 0]
    m.grid(T, [[S.uv("cap", .5 + .5*k*math.sin(math.radians(a)), .5 + .5*k*math.cos(math.radians(a))) for a in A] for k in q], HEAD, (0, 1, 160), "+c")
    V = [0, 1] if far else [0, .5, 1]; m.grid([[brim(a, t) for a in A] for t in V], [[uvh("brim", a, t) for a in A] for t in V], HEAD, (0, 1, 100))
    m.grid([[brim(a, 1) for a in A], [tuple(np.array(pt(BASE, a, .9)) - (0, 0, .5)) for a in A]], [[S.uv("bunder", .5, v)]*(n + 1) for v in (0, 1)], HEAD, (0, 1, 250))
    for s in (1, -1):
        ax = S.nrm((s*.22, -1, .12)); c = np.array([s*3.75, -11.2, 164.4])
        if far: u = S.nrm(np.cross([0, 0, 1.], ax)); v = np.cross(ax, u); m.grid([[tuple(c + ax*1.6 + u*x*2.6 + v*y*2.6) for x in (-1, 1)] for y in (1, -1)], [[S.uv("lens", .5 + .4*x, .5 - .4*y) for x in (-1, 1)] for y in (1, -1)], HEAD, tuple(c)); continue
        S.lathe2(m, c, ax, (0, 0, 1), [(-1.6, 3.0, 1), (1.8, 3.0, 0)], 8, "gog", HEAD); S.disc(m, c, ax, [(3.0, 1.8), (2.2, 2.2), (0, 1.9)], 8, "lens", 3.0, HEAD)
    if not far: m.grid([[(x, y, z) for x in (-1.2, 1.2)] for y, z in ((-11.6, 165.4), (-13.3, 165.1), (-13.3, 163.9), (-11.8, 163.5))], [[S.uv("gog", u, v) for u in (.3, .6)] for v in (0, .2, .8, 1)], HEAD, (0, -11.9, 164))
    return m
