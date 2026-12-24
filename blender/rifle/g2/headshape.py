"""Head of the Rifle hero: face, big beard with two braids, moustache, leather cap with goggles. Fits rifle_male_head_hq.fbx."""
import math
import numpy as np
from kit import *
ISL = dict(face=(8, 8, 700, 330), hair=(724, 8, 292, 160), ear=(724, 184, 110, 150), nose=(850, 184, 166, 150), beard=(8, 354, 520, 420), moust=(544, 354, 240, 110), brow=(544, 480, 200, 64),
           braid=(800, 354, 90, 190), rim=(906, 354, 110, 60), glass=(906, 430, 110, 110), cap=(544, 560, 472, 300), neck=(8, 790, 300, 90), dark=(330, 794, 50, 50), beardback=(400, 794, 120, 90))
Mesh.ISL = ISL; HEAD = lambda p: {"head": 1.0}
# z, half width, front, back
SEC = [(146, 7.0, -5.8, 7.6), (149, 9.6, -8.4, 9.8), (152, 10.9, -9.8, 11.3), (155, 11.5, -10.4, 12.6), (158, 11.7, -10.5, 13.4), (161, 11.7, -10.5, 14.0), (164, 11.7, -10.4, 14.5), (168, 11.5, -10.0, 14.7)]
YC, PX, PY = 1.0, .82, .78
def sec(a, w, f, b, yc=YC): q = math.radians(a); s, c = math.sin(q), math.cos(q); return w*sp(s, PX), yc + ((f - yc) if c > 0 else (yc - b))*sp(c, PY)
def head_pt(a, z, off=0):
    w, f, b = (smooth(SEC, z, k) for k in (1, 2, 3)); x, y = sec(a, w + off, f - off, b + off)
    if abs(a) < 90:
        k = max(0, math.cos(math.radians(a)))**.5; X = abs(x)
        y += k*(.75*math.exp(-((X - 4.9)/2.6)**2 - ((z - 159)/1.7)**2) - .7*math.exp(-((X - 5)/4.5)**2 - ((z - 162.8)/1.1)**2) - 2.7*math.exp(-((X - 7.5)/2.3)**2 - ((z - 155.7)/2.0)**2))
    return (x, y, z)
def face_y(x, z): a = min(np.linspace(0, 90, 181), key=lambda a: abs(head_pt(a, z)[0] - abs(x))); return head_pt(a, z)[1]
_a = np.linspace(0, 90, 181); _p = np.array([sec(a, 11.7, -10.5, 13.4) for a in _a]); _s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_p, axis=0).T))]); SMAX = float(_s[-1])      # arc length on the face
def arc(a): return math.copysign(float(np.interp(abs(a), _a, _s)), a)
Z0, Z1 = 166.8, 149.2
def btop(a): a = abs(a); return lerp(152.0, 160.5, sst(26, 80, a)) if a < 97 else lerp(160.5, 149, sst(97, 112, a))
# beard: z, half width, front, back, centre
B = [(131.2, .1, -12.3, -12.1, -12.2), (132.8, 2.9, -13.0, -10.9, -11.9), (135, 5.4, -13.4, -9.0, -11), (138, 7.9, -13.6, -6.6, -9), (141, 10.0, -13.7, -3, -6), (144, 11.5, -13.7, 1.5, -3), (147, 12.4, -13.5, 5, -.5), (150, 12.7, -12.8, 7, 1), (153, 12.6, -11.9, 8, 1), (156, 12.4, -11.2, 8, 1), (161, 11.9, -10.7, 8, 1)]
def beard_pt(a, z): w, f, b, yc = (smooth(B, z, k) for k in (1, 2, 3, 4)); x, y = sec(a, w, f, b, yc); k = 1 + .022*math.cos(math.radians(a*12))*sst(151, 146, z); return (x*k, yc + (y - yc)*k, z)

def skin(m, far):
    A = [-90, -45, 0, 45, 90] if far else [-90, -76, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 76, 90]; Z = [167, 158, 149.5] if far else [166.8, 164.6, 162.8, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + arc(a)/SMAX/2, (Z0 - z)/(Z0 - Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
    A = [90, 180, 270] if far else [90, 104, 120, 140, 160, 180, 200, 220, 240, 256, 270]; Z = [167, 158, 149.5] if far else [166.8, 162.8, 158.2, 154, 151.5, 149.2, 146.6]
    m.grid([[head_pt(a, z) for a in A] for z in Z] + [[(0, 3, 146.2)]*len(A)], [[m.U("hair", abs(180 - a)/90, (167 - z)/21) for a in A] for z in Z] + [[m.U("hair", .5, 1)]*len(A)], HEAD, lambda p: (0, 1, max(p[2], 151)), "+h")
def nose(m, far):
    N = [(162.2, .9, .1), (160.4, 1.25, .8), (159.4, 2.2, 2.6), (158.2, 3.2, 4.5), (156.5, 3.75, 5.7), (154.8, 3.5, 5.4), (153.4, 2.6, 4.0), (152.6, 1.5, 2.4), (152.3, .3, .8)]       # a clay ball
    N = [N[0], N[5], N[8]] if far else N; Q = [-90, 0, 90] if far else [-90, -62, -36, -12, 12, 36, 62, 90]
    m.grid([[(w*math.sin(math.radians(q)), head_pt(0, z)[1] + .45 - (p + .3)*math.cos(math.radians(q)), z) for q in Q] for z, w, p in N], [[m.U("nose", .5 + q/180, (162.2 - z)/9.9) for q in Q] for z, w, p in N], HEAD, (0, -8, 156))
def beard(m, far):
    A = [-115, -50, 0, 50, 115] if far else [-115, -103, -92, -80, -68, -56, -44, -32, -20, -8, 8, 20, 32, 44, 56, 68, 80, 92, 103, 115]; low = [143, 131.2] if far else [147, 144, 141, 138, 135, 132.8, 131.2]
    def col(a): t = btop(a); zs = [t, t - 1.2] + ([] if far else [lerp(t - 1.2, 147, .5)]) + low; zs = [min(z, 148.5 - .01*i) if i >= len(zs) - len(low) else z for i, z in enumerate(zs)]; return [head_pt(a, zs[0], -.25)] + [beard_pt(a, z) for z in zs[1:]]
    cols = [col(a) for a in A]; m.grid([[c[r] for c in cols] for r in range(len(cols[0]))], [[m.U("beard", .5 + a/230, (161 - c[r][2])/30.5) for a, c in zip(A, cols)] for r in range(len(cols[0]))], HEAD, lambda p: (0, ip(B, p[2], 4) , p[2]), "+b")
    if far: return
    A = [115, 145, 180, 215, 245]; Z = [147, 144, 141, 138, 135, 132.8, 131.2]; m.grid([[(beard_pt(a, 147)[0]*.8, 2 + (beard_pt(a, 147)[1] - 2)*.8, 151.0) for a in A]] + [[beard_pt(a, z) for a in A] for z in Z], [[m.U("beardback", (a - 115)/130, 0) for a in A]] + [[m.U("beardback", (a - 115)/130, (147 - z)/16) for a in A] for z in Z], HEAD, lambda p: (0, ip(B, p[2], 4), p[2]), "+b")
def moustache(m, far):
    P = [(.0, -12.6, 152.7), (1.6, -13.7, 152.6), (3.8, -14.2, 151.9), (6.4, -14.1, 150.4), (8.7, -13.5, 149.0), (10.6, -13.0, 148.8), (12.0, -12.4, 150.0), (12.5, -12.1, 151.4)]; R = [(1.0, .9), (2.0, 1.6), (2.45, 1.9), (2.2, 1.75), (1.65, 1.4), (1.2, 1.1), (.75, .7), (.06, .06)]
    if far: P, R = [P[1], P[3], P[6]], [(1.7, 1.2), (1.7, 1.2), (.1, .1)]
    m.loft(P, R, 3 if far else 7, "moust", HEAD, up=(.25, 0, 1), cap=(0, 0))
def brow(m):
    P = [(1.3, 160.7, .9), (3.0, 161.7, 1.35), (5.3, 162.9, 1.45), (7.6, 163.3, 1.25), (9.6, 162.7, .85), (10.8, 161.9, .06)]
    m.loft([(x, face_y(x, z) - .25, z) for x, z, r in P], [(r, r*1.05) for x, z, r in P], 5, "brow", HEAD, cap=(1, 0))
def ear(m):
    O = [(math.cos(q), math.sin(q)) for q in (2*math.pi*i/10 for i in range(11))]; pt = lambda a, b, k, h: (12.0 + h + 1.3*max(0, a)*k, 2.6 + 2.3*a*k - .3*b, 157.2 + 3.9*b*k*(1 - .1*(b < 0)))
    m.grid([[pt(a, b*(1 - .15*(b < 0)*abs(a)), k, h) for a, b in O] for k, h in ((.8, -.6), (1, 1.0), (.74, 1.15), (.4, .8), (0, .75))], [[m.U("ear", .5 + .48*a*k, .5 - .48*b*k) for a, b in O] for k in (1, .98, .74, .4, 0)], HEAD, (6, 2.6, 157.2))
# cap: z, half width, front, back, how far along the profile (cm)
CAP = [(165.6, 11.3, -10.2, 14.4), (164.8, 12.2, -11.0, 15.2), (165.5, 12.9, -11.6, 15.9), (167.2, 13.0, -11.7, 16.0), (167.9, 12.5, -11.2, 15.5), (170.4, 12.2, -10.8, 14.9), (172.8, 10.9, -9.4, 13.2), (174.8, 8.4, -6.9, 10.2), (176.1, 5.2, -3.8, 6.8), (176.7, 2.2, -1.0, 3.6)]
CL = [0] + list(np.cumsum([math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(CAP, CAP[1:])])); CLEN = CL[-1] + 2.2
def cap(m, far):
    A = [0, 60, 120, 180, 240, 300, 360] if far else list(range(0, 361, 18)); rows = [1, 6] if far else range(len(CAP))
    pts = [[sec(a, *CAP[i][1:]) + (CAP[i][0] + (1.1*math.cos(math.radians(a)) - .5)*sst(170, 166, CAP[i][0]),) for a in A] for i in rows] + [[(0, 1.3, 176.8)]*len(A)]
    m.grid(pts, [[m.U("cap", abs(180 - a)/180, 1 - CL[i]/CLEN) for a in A] for i in rows] + [[m.U("cap", abs(180 - a)/180, 0) for a in A]], HEAD, (0, 1, 166))
def goggle(m, far):
    d = nrm((.16, -1, .10)); r = nrm(np.cross((0, 0, 1), d))*-1; u = np.cross(r, d); u = u if u[2] > 0 else -u; c = np.array([5.05, -9.6, 170.5]); n = 4 if far else 8; Q = [math.radians(360*i/n + (45 if far else 22.5)) for i in range(n + 1)]
    P = lambda k, h: [tuple(c + d*h + r*k*math.cos(q) + u*k*math.sin(q)) for q in Q]; W = lambda v: [m.U("rim", i/n, v) for i in range(n + 1)]; G = lambda k: [m.U("glass", .5 + .5*k*math.cos(q), .5 - .5*k*math.sin(q)) for q in Q]
    if far: m.grid([P(4.4, 0), P(4.4, 4)], [W(1), W(.4)], HEAD, tuple(c), flat=True); m.grid([P(4.4, 4), P(0, 4.2)], [G(1.2), G(0)], HEAD, tuple(c)); return
    m.grid([[tuple(np.array(p) + d*(-1.5 - 3.4*max(0, p[2] - c[2])/3.6)) for p in P(3.6, 0)], P(3.6, 2.2), P(4.2, 2.5), P(4.2, 3.9)], [W(1), W(.72), W(.62), W(.36)], HEAD, tuple(c), flat=True); m.grid([P(4.2, 3.9), P(3.2, 4.3), P(2.95, 3.7)], [W(.34), W(.08), W(0)], HEAD, tuple(c), flat=True); m.grid([P(2.95, 3.7), P(1.7, 4.3), P(0, 4.55)], [G(1), G(.58), G(0)], HEAD, tuple(c))
BR = [(149.2, 1.0), (147.8, 1.55), (146.4, 1.25), (145.0, 1.6), (143.6, 1.25), (142.2, 1.55), (140.8, 1.2), (139.4, 1.5), (138.0, 1.15), (136.6, 1.4), (135.3, 1.05), (135.1, 1.6), (133.7, 1.6), (133.5, 1.1), (132.0, 1.45), (130.4, .85), (129.3, .06)]
def braid(m):
    X = [(129, 7.3, -13.0), (134, 7.2, -13.4), (140, 6.9, -14.2), (145, 6.3, -14.7), (149.2, 5.6, -13.7)]
    m.loft([(ip(X, z), ip(X, z, 2), z) for z, r in BR], [(r*1.3, r*1.25) for z, r in BR], 6, "braid", HEAD, up=(0, -1, 0), vs=[(149.2 - z)/20 for z, r in BR], cap=(0, 0))
def neck(m):
    N = [(151, 6.0, 1.2), (146.5, 5.6, 1.4), (143, 5.5, 1.9), (139.5, 5.6, 2.6), (136, 6.0, 3.2)]; A = range(0, 361, 30); K = [("neck_01", 137.1), ("neck_02", 141.1), ("head", 145.0)]
    def w(p):
        z = p[2]
        if z <= K[0][1]: return {"neck_01": 1.0}
        for (a, za), (b, zb) in zip(K, K[1:]):
            if z <= zb: t = (z - za)/(zb - za); return {a: 1 - t, b: t}
        return {"head": 1.0}
    m.grid([[(r*math.sin(math.radians(a)), y - r*math.cos(math.radians(a)), z) for a in A] for z, r, y in N], [[m.U("neck", a/360, (151 - z)/15) for a in A] for z, r, y in N], w, lambda p: (0, 2, p[2]))
def head(lod):
    m = Mesh(); far = lod == 2; skin(m, far); nose(m, far); beard(m, far); cap(m, far)
    if not far: neck(m); m.grid([[(x, -11.4 - .7*(1 - abs(x)/1.6), z) for x in (-1.6, 0, 1.6)] for z in (171.4, 169.6)], [[m.U("rim", .1 + i*.1, v) for i in range(3)] for v in (.4, .9)], HEAD, (0, -8, 170.5))
    for m.s in (1, -1):
        moustache(m, far); goggle(m, far)
        if not far: brow(m); ear(m); braid(m)
    m.s = 1; return m
PIECES = {"head": head}; LIMIT = {"head": (3400, 130)}
