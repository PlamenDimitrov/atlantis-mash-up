"""Grade 6 Deep Water set of the Rifle hero, "The Lighthouse Keeper": lighthouse hat with railing, lantern room and brass goggles;
double-breasted navy sailor coat with stand-up collar, rope with cartridges, ship's lamp on the back; belt with oil can, pouch, horn and
bottles, split coat tails, striped trousers; dark leather gloves with rope; sea boots. Body and hands: body.py, the face: headshape.py."""
import math
import numpy as np
import body as B, headshape as H
from kit import *

SIZE = dict(
    face=(480, 226), hair=(130, 70), ear=(80, 100), nose=(120, 110), beard=(330, 266), beardback=(70, 50), moust=(170, 78), brow=(110, 36), braid=(60, 150), neck=(120, 40),
    crown=(420, 170), brim=(420, 110), under=(60, 30), rail=(420, 60), deck=(260, 60), lantern=(300, 100), dome=(200, 80), gog=(130, 80), lens=(110, 110),
    tfront=(420, 420), tback=(200, 330), sleeve=(190, 210), collar=(330, 110), rope=(420, 60), cart=(70, 110),
    drum=(300, 110), glass=(260, 260), tank=(230, 120), brass=(80, 60),
    leg=(230, 270), pelvis=(120, 50), belt=(400, 60), buckle=(90, 90), tail=(420, 230), pouch=(120, 120), can=(110, 130), horn=(120, 100), bell=(60, 60), bottle=(110, 160),
    fore=(180, 190), fist=(200, 126), palm=(90, 70), finger=(90, 60), cord=(170, 80),
    boot=(200, 250), cuff=(260, 110), foot=(250, 150), dark=(30, 30)
)

def pack(size, G=17, k=.90, seeds=(3, 5, 1, 7, 9, 11, 13, 17, 19, 23)):
    import random
    while True:
        for sd in seeds:
            r = random.Random(sd); j = {n: r.uniform(.6, 1.4) for n in size}
            R = sorted(((n, round(w*k), round(h*k)) for n, (w, h) in size.items()), key=lambda r: (-r[2]*j[r[0]], -r[1], r[0]))
            sky = np.full(1024, 8); out = {}
            for n, w, h in R:
                y, x = min((sky[x:x + w + G].max(), x) for x in range(8, 1016 - w + 1, 3))
                if y + h > 1016: break
                out[n] = (int(x), int(y), w, h); sky[x:x + w + G] = y + h + G
            else:
                print("PACK scale %.2f seed %d" % (k, sd)); return out
        k -= .01
ISL = Mesh.ISL = pack(SIZE)
HEAD = lambda p: {"head": 1.0}
rad = math.radians

# ---- hat: a short lighthouse, leaning back a little. T: from the upright hat to the head
SN, CS = math.sin(rad(9)), math.cos(rad(9))
def T(p): x, y, z = p; return (x, 2 + (y - 2)*CS + (z - 166)*SN, 166 + (z - 166)*CS - (y - 2)*SN)
def TV(d): return np.array((d[0], d[1]*CS + d[2]*SN, d[2]*CS - d[1]*SN))
def oval(a, w, f, b, z, e=.9): q = rad(a); s, c = math.sin(q), math.cos(q); yc = 1.6; return (w*sp(s, e), yc + ((f - yc) if c > 0 else (yc - b))*sp(c, e), z)
# half width, front, back, height
IN, EDGE, RIM, BASE = (12.3, -11.0, 14.8, 164.8), (21.6, -16.7, 22.4, 162.1), (21.9, -17.0, 22.7, 163.6), (14.2, -12.9, 16.4, 167.6)
CR = [BASE, (12.6, -11.2, 14.6, 172.4), (10.8, -9.4, 12.6, 177.6)]
def hring(m, rows, A, isl, U, ref, flat=False): m.grid([[T(oval(a, *r[:4])) for a in A] for r in rows], [[m.U(isl, U(a), r[4]) for a in A] for r in rows], HEAD, ref, flat=flat)
def ring(A, r, z, y=1.6): return [T((r*math.sin(rad(a)), y - r*math.cos(rad(a)), z)) for a in A]
def hat(m, far):
    A = list(np.linspace(0, 360, 7 if far else 17)); U = lambda a: a/360; up = lambda p: (p[0]*.5, p[1]*.5, 130)
    if far:
        hring(m, [(*IN, 0), (*RIM, 1)], A, "under", U, lambda p: (p[0], p[1], 200)); hring(m, [(*RIM, 0), (*BASE, 1)], A, "brim", U, up)
        hring(m, [(*BASE, 1), (*CR[2], 0)], A, "crown", U, lambda p: (0, 2, 160)); Q = [45, 135, 225, 315, 405]
        m.grid([[T(oval(a, *CR[2])) for a in A], [T((0, 1.6, 179.5))]*7], [[m.U("deck", U(a), .8) for a in A], [m.U("deck", U(a), .9) for a in A]], HEAD, (0, 2, 160))
        Q = [0, 90, 180, 270, 360]; m.grid([ring(Q, 7.4, 178), ring(Q, 6.6, 185.2)], [[m.U("lantern", i/4, v) for i in range(5)] for v in (1, 0)], HEAD, lambda p: (0, 3.5, 176), flat=True)
        m.grid([ring(Q, 8.4, 184.8), [T((0, 1.6, 191.5))]*5], [[m.U("dome", i/4, v) for i in range(5)] for v in (1, .1)], HEAD, (0, 3, 180)); return
    hring(m, [(*IN, 0), (*EDGE, 1)], A, "under", U, lambda p: (p[0], p[1], 200)); hring(m, [(*EDGE, 0), (*RIM, .1), (*BASE, 1)], A, "brim", U, up)
    hring(m, [(*c, (177.6 - c[3])/10) for c in CR], A, "crown", U, lambda p: (0, 2, 160))
    # railing: one low solid band, its gaps are painted
    k = lambda t, z, o=0: tuple(lerp(BASE[i], RIM[i], t) + (o, -o, o)[i] for i in range(3)) + (z,)
    hring(m, [(*k(.66, 164.6), 1), (*k(.66, 168.9), .12), (*k(.66, 168.9, -1.3), 0)], A, "rail", U, lambda p: (0, 2, 164)); hring(m, [(*k(.66, 168.9, -1.3), 0), (*k(.66, 165.2, -1.3), 1)], A, "rail", U, lambda p: (p[0]*3, p[1]*3, p[2]))
    # gallery, lantern room, dome, knob
    G = np.linspace(0, 360, 13); g = lambda r, z, v: ([T(oval(a, r, 1.6 - r, 1.6 + r, z)) for a in G], [m.U("deck", a/360, v) for a in G])
    R = [g(10.0, 176.4, .02), g(12.0, 177.6, .12), g(12.0, 180.6, .62), g(10.9, 180.6, .7), g(10.6, 178.6, .85), g(6, 178.6, 1)]
    for i, rf in ((0, lambda p: (0, 2, 190)), (1, (0, 2, 178)), (2, (0, 2, 170)), (3, lambda p: (p[0]*3, p[1]*3, p[2])), (4, (0, 2, 160))): m.grid([R[i][0], R[i+1][0]], [R[i][1], R[i+1][1]], HEAD, rf)
    O = [22.5 + 45*i for i in range(9)]; m.grid([ring(O, 7.0, 178.4), ring(O, 6.2, 185.4)], [[m.U("lantern", i/8, v) for i in range(9)] for v in (1, 0)], HEAD, lambda p: (0, 3.5, 176), flat=True)
    D = [(5.6, 185.2, 1), (7.6, 185.2, .96), (7.5, 186.3, .8), (5.6, 188.6, .45), (1.2, 190.3, .19), (1.7, 191.4, .1), (0, 192.8, 0)]; N = [45*i for i in range(9)]
    m.grid([ring(N, *D[0][:2]), ring(N, *D[1][:2])], [[m.U("dome", a/360, 1) for a in N], [m.U("dome", a/360, .9) for a in N]], HEAD, (0, 3, 200)); m.grid([ring(N, r, z) for r, z, _ in D[1:]], [[m.U("dome", a/360, v) for a in N] for _, _, v in D[1:]], HEAD, (0, 3.5, 184))
def goggles(m, far):        # one side; m.s mirrors
    d = nrm(TV((.16, -1, .22))); r = nrm(np.cross((0, 0, 1), d)); r = r if r[0] > 0 else -r; u = np.cross(r, d); u = u if u[2] > 0 else -u; c = np.array(T((5.3, -10.0, 173.0))); n = 8; Q = [rad(360*i/n + 22.5) for i in range(n + 1)]
    P = lambda k, h: [tuple(c + d*h + r*k*math.cos(q) + u*k*math.sin(q)) for q in Q]; W = lambda v: [m.U("gog", i/n, v) for i in range(n + 1)]; G = lambda k: [m.U("lens", .5 + .5*k*math.cos(q), .5 - .5*k*math.sin(q)) for q in Q]
    if far:
        S = lambda k, h: [[tuple(c + d*h + r*x*k + u*y*k) for x in (-1, 1)] for y in (1, -1)]; m.grid(S(4.3, 4), [[m.U("lens", x, y) for x in (0, 1)] for y in (0, 1)], HEAD, tuple(c)); a = S(4.3, 4)[0]; m.grid([a, [tuple(np.array(p) - d*4) for p in a]], [[m.U("gog", x, .5) for x in (0, 1)]]*2, HEAD, tuple(c)); return
    m.grid([P(3.7, -1.8), P(3.7, 2.6), P(4.4, 2.9), P(4.4, 4.6), P(3.4, 4.8), P(3.2, 4.2)], [W(1), W(.62), W(.52), W(.2), W(.05), W(0)], HEAD, tuple(c + d*1.5), flat=False); m.grid([P(3.2, 4.2), P(0, 5.0)], [G(1), G(0)], HEAD, tuple(c))
def head(lod):
    m = Mesh(); far = lod == 2
    A = [-76, -40, 0, 40, 76] if far else [-90, -76, -62, -50, -40, -31, -22, -13, -5, 5, 13, 22, 31, 40, 50, 62, 76, 90]; Z = [167, 158, 149.5] if far else [166.8, 163.6, 161.2, 159.8, 158.2, 156.8, 155.4, 154, 152.2, 149.2]
    m.grid([[H.head_pt(a, z) for a in A] for z in Z], [[m.U("face", .5 + H.arc(a)/H.SMAX/2, (H.Z0 - z)/(H.Z0 - H.Z1)) for a in A] for z in Z], HEAD, lambda p: (0, 1, p[2]), "+h")
    A = [90, 104, 120, 140, 160, 180, 200, 220, 240, 256, 270]; Z = [166.8, 158.2, 150.5, 146.6]
    if far:         # one closed back of head and neck, from under the hat down into the collar, as wide as the beard
        A = [76, 135, 225, 284]; low = lambda w, f, k, z, q: [(s*w*x, y, z) for s, x, y in ((1, 1, f), (1, q, k), (-1, q, k), (-1, 1, f))]
        m.grid([[H.head_pt(a, 166) for a in A], low(12.2, -2.6, 9.9, 148.5, .54), low(7.2, -3.2, 5.8, 138, .4)], [[m.U("hair", abs(180 - a)/104, v) for a in A] for v in (.05, .5, .82)], lambda p: HEAD(p) if p[2] > 145 else {"neck_01": 1.0}, lambda p: (0, 0, p[2]))
    else: m.grid([[H.head_pt(a, z) for a in A] for z in Z] + [[(0, 3, 146.2)]*len(A)], [[m.U("hair", abs(180 - a)/104, (167 - z)/21) for a in A] for z in Z] + [[m.U("hair", .5, 1)]*len(A)], HEAD, lambda p: (0, 1, max(p[2], 151)), "+h")
    H.nose(m, far); H.beard(m, far); hat(m, far)
    if not far: H.neck(m)
    for m.s in (1, -1):
        H.moustache(m, far); goggles(m, far)
        if not far:
            H.brow(m); H.braid(m); H.ear(m); q = H.beard_pt(115, 147); P = [[H.head_pt(115, 151, .3), H.head_pt(115, 149, -.2), H.beard_pt(115, 147.8), q], [H.head_pt(128, 152, -.6), H.head_pt(128, 150, -.6), H.head_pt(128, 148.6, -.6), (q[0]*.8, 2 + (q[1] - 2)*.8, 151.0)]]       # closes the gap behind the beard
            m.grid(P, [[m.U("beardback", i/3, j*.3) for i in range(4)] for j in (0, 1)], HEAD, (6, -10, 149))
    m.s = 1
    if not far: a, b = T((-1.6, -11.9, 173.4)), T((1.6, -11.9, 173.4)); m.loft([np.array(a) - (0, 1.2, 0), np.array(b) - (0, 1.2, 0)], [(1.0, 1.2)]*2, 4, "gog", HEAD, vs=(.3, .5), cap=(0, 0))
    return m

# ---- armor
def cuirass(m):
    Z = [(93, .5), (98, .6), (103, .7), (108, .8), (114, .95), (120, 1.05), (125, 1.05), (129, .95), (132.5, .85), (135.5, .7), (138, .45), (141, .4), (145, .4)]
    for A, f in (([-90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90], lambda a, z: B.tuv(m, a, z)),
                 ([90, 112, 134, 157, 180], lambda a, z: m.U("tback", (180 - a)/90, (B.ZT - z)/(B.ZT - B.ZB))),
                 ([270, 248, 226, 203, 180], lambda a, z: m.U("tback", (a - 180)/90, (B.ZT - z)/(B.ZT - B.ZB)))):
        m.grid([[B.torso(a, z, o) for a in A] for z, o in Z], [[f(a, z) for a in A] for z, o in Z], B.w_tor, lambda p: (0, 0, p[2]), "+t")
# collar by angle from the front: foot radius, foot height, top radius, top height; round (0, 1.5)
CO = [(36, 9.0, 132.6, 14.6, 137.6), (50, 9.4, 134.6, 16.0, 141.0), (66, 9.4, 136.2, 16.6, 144.2), (90, 9.2, 137.2, 16.2, 146.8), (120, 9.2, 137.8, 15.4, 148.4), (150, 9.4, 138.0, 14.8, 149.2), (180, 9.5, 138.0, 14.4, 149.4)]
def w_col(p): n = .35*sst(138, 147, p[2]); return {"neck_01": n, "spine_05": 1 - n}
def cpt(a, k, o):
    b = a if a <= 180 else 360 - a; r0, z0, r1, z1 = (smooth(CO, b, c) for c in (1, 2, 3, 4)); r, z = lerp(r0, r1, k) + o, lerp(z0, z1, k) - o*.4; return (r*math.sin(rad(a)), 1.5 - r*math.cos(rad(a)), z)
def collar(m, far):
    A = [36, 90, 180, 270, 324] if far else [36, 50, 66, 90, 120, 150, 180, 210, 240, 270, 294, 310, 324]; U = lambda a: (a - 36)/288; out = lambda p: (0, 1.5, p[2]); inn = lambda p: (p[0]*4, 1.5 + (p[1] - 1.5)*4, p[2] + 3)
    R = [(0, 1.3), (1, 1.1)] if far else [(0, 1.3), (.55, 1.0), (1, 1.1)]; m.grid([[cpt(a, k, o) for a in A] for k, o in R], [[m.U("collar", U(a), .5 - .47*k) for a in A] for k, o in R], w_col, out)
    m.grid([[cpt(a, 1, 1.1 if far else 0) for a in A], [cpt(a, 0, 0) for a in A]], [[m.U("collar", U(a), v) for a in A] for v in (.54, 1)], w_col, inn)
    if far: return
    m.grid([[cpt(a, 1, 1.1) for a in A], [cpt(a, 1, 0) for a in A]], [[m.U("collar", U(a), v) for a in A] for v in (.03, .01)], w_col, lambda p: (p[0], p[1], 120))
    for a, s in ((36, 1), (324, -1)): m.grid([[cpt(a, k, 1.15 if k else 1.3), cpt(a, k, 0)] for k in (0, 1)], [[m.U("collar", (0 if s > 0 else 1), .5 - .47*k)]*2 for k in (0, 1)], w_col, (s*14, 8, 139))
# rope: from his left shoulder, over the shoulder, to his right hip. angle, height on the coat
RP = [(a, B.strap_pt(a, 0, 0)[2]) for a in (-92, -76, -60, -45, -31, -18, -6, 6, 18, 30, 42)] + [(54, 130.9), (68, 134.6), (90, 136.8), (116, 135.4), (130, 131.6), (146, 126.0), (157, 121.0)]
def surf(a, z): p = np.array(B.torso(a, z, .9)); u = np.array(B.torso(a + 1, z, .9)) - B.torso(a - 1, z, .9); v = np.array(B.torso(a, z + .5, .9)) - B.torso(a, z - .5, .9); n = nrm(np.cross(u, v)); return p, n
def rframe(i):
    P = [surf(*q) for q in RP]; p, n = P[i]; t = nrm(P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]); c = np.array((0, 0, p[2])); n = n if n.dot(p - c) > 0 else -n; n = nrm(n - t*n.dot(t)); return p, t, n, np.cross(n, t)
def rope(m):
    F = [rframe(i) for i in range(len(RP))]; D = ((2.7, -.5), (2.1, 1.7), (0, 2.1), (-2.1, 1.7), (-2.7, -.5)); n = len(F)
    m.grid([[tuple(p + c*d + o*h) for p, t, o, c in F] for d, h in D], [[m.U("rope", i/(n - 1), v) for i in range(n)] for v in (0, .2, .5, .8, 1)], B.w_tor, lambda p: (0, 0, min(p[2], 130)))
    P = [f[0] for f in F]; L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]); M = float(L[6]) - 1.5
    for k in (-2, -1, 0, 1, 2):         # brass cartridges in leather loops
        s = M + k*4.7; i = min(max(int(np.searchsorted(L, s)) - 1, 0), n - 2); w = (s - L[i])/(L[i+1] - L[i]); p, t, o, c = (lerp(F[i][j], F[i+1][j], w) for j in range(4)); o = nrm(o); t = nrm(t); c = np.cross(o, t); c = c if c[2] > 0 else -c; q0 = p + o*1.4
        pr = [(-3.7, .3), (-3.6, 1.5), (2.4, 1.6), (4.2, .9), (4.3, .1)]; Q = [-90, -35, 35, 90]
        m.grid([[tuple(q0 + c*h + t*r*1.1*math.sin(rad(q)) + o*(r*1.35*math.cos(rad(q)) - .2)) for q in Q] for h, r in pr], [[m.U("cart", .5 + q/180, (4.3 - h)/8) for q in Q] for h, r in pr], B.w_tor, tuple(q0 - o*2))
LC, LR = (0, 119.6), 10.6
def lamp(m, far):
    w = lambda p: {"spine_04": .45, "spine_05": .55} if p[2] > 109 else {"spine_03": .5, "spine_04": .5}; x0, z0 = LC; n = 7 if far else 16; Q = [2*math.pi*i/n for i in range(n + 1)]
    P = lambda r, y: [(x0 + r*math.sin(q), y, z0 + r*math.cos(q)) for q in Q]; G = lambda k: [m.U("glass", .5 - .5*k*math.sin(q), .5 - .5*k*math.cos(q)) for q in Q]; W = lambda v: [m.U("drum", i/n, v) for i in range(n + 1)]
    if far: m.grid([P(LR, 9), P(LR, 20)], [W(0), W(1)], w, (x0, 14, z0)); m.grid([P(LR, 20), [(x0, 22, z0)]*(n + 1)], [G(1), G(0)], w, (x0, 14, z0))
    else:
        m.grid([P(9.4, 8.6), P(9.4, 16.4), P(LR, 16.8), P(LR, 19.6)], [W(0), W(.6), W(.68), W(1)], w, (x0, 14, z0)); m.grid([P(LR, 19.6), P(9.9, 20.4), P(7.6, 20.4), P(7.4, 20.0), P(4.6, 21.9), P(0, 22.6)], [G(1), G(.94), G(.72), G(.69), G(.42), G(0)], w, (x0, 13, z0))
        m.loft([(-4.6, 14.4, z0 + 8), (-4.4, 14.6, z0 + 12.2), (-2.6, 14.7, z0 + 13.8), (2.6, 14.7, z0 + 13.8), (4.4, 14.6, z0 + 12.2), (4.6, 14.4, z0 + 8)], [(1.0, 1.0)]*6, 5, "brass", w, up=(0, 1, 0), cap=(0, 0), u0=.36)
        for s in (1, -1): m.loft([(s*8.4, 13.4, z0), (s*11.6, 13.4, z0), (s*11.7, 13.4, z0)], [(1.9, 1.9), (1.9, 1.9), (1.2, 1.2)], 7, "brass", w, up=(0, 0, 1), cap=(0, 1), u0=.36)
        m.loft([(11.4, 13.4, z0 - .5), (11.2, 14.0, 111), (9.4, 14.8, 105.4), (7.6, 14.8, 104.8)], [(.85, .85)]*4, 5, "cord", w, up=(0, 1, 0), cap=(0, 0))
    K = [(-9.4, 4.2), (9.4, 4.2)] if far else [(-9.6, 2.6), (-8.4, 4.0), (-5.6, 4.0), (-5.5, 4.4), (-4.2, 4.4), (-4.1, 4.0), (4.1, 4.0), (4.2, 4.4), (5.5, 4.4), (5.6, 4.0), (8.4, 4.0), (9.6, 2.6)]
    if not far: K = [K[0], K[1], K[3], K[4], K[7], K[8], K[10], K[11]]
    m.loft([(x, 14.9, 104.9) for x, _ in K], [(r, r) for _, r in K], 4 if far else 9, "tank", w, up=(0, 1, 0), vs=[(x + 9.6)/19.2 for x, _ in K], cap=(0, 0) if far else (1, 1))
def armor(lod):
    m = Mesh(); far = lod == 2
    if far: B.shell(m, [90.5, 122, 134.5, 143], .9, [-90, -30, 30, 90], [90, 180])
    else: cuirass(m); rope(m)
    collar(m, far); lamp(m, far)
    for m.s in (1, -1):
        S = [(-9, 1.2), (15, 1.9), (29, .4)] if far else [(-7, -2.6), (-2, -.7), (4, .6), (10, 1.0), (13.6, 1.2), (14.0, 2.1), (16.6, 2.5), (19.6, 2.2), (20.0, .1), (23.2, 0), (28, 0)]
        B.arm(m, S, 4 if far else 10, "sleeve", -9, 28, "arm")
    m.s = 1; return m

# ---- pants: striped trousers, belt, split coat tails, things on the belt
def w_skirt(p): k = .62*sst(93, 71, p[2]); t = sst(-7, 7, p[0]); return {"pelvis": 1 - k, "thigh_l": k*t, "thigh_r": k*(1 - t)}
LO = [(42, 0), (49.4, 0), (51.5, .5), (55, 1.3), (61, 1.5), (68, 1.2), (76, .7), (83, .1), (92, 0)]
def tail_pt(u, v, hang=1.4):      # u: 0 front edge .. 1 back split, v: 0 belt .. 1 hem
    a = lerp(lerp(3, 25, v**1.3), 180 if v < .4 else lerp(180, 173.5, (v - .4)/.6), u); z = lerp(97, lerp(74.5, 68.0, sst(0, .55, u)), v); return B.torso(a, z, hang + v*(5.2*abs(math.sin(rad(a))) + 2.8))
def pants(lod):
    m = Mesh(); far = lod == 2
    if far: A = [-180, -90, -30, 30, 90, 180]; m.grid([[B.torso(a, z, o) for a in A] for z, o in ((101.5, 2.0), (94, 2.6))], [[m.U("belt", abs(a)/180, v) for a in A] for v in (.05, .95)], B.w_pel, lambda p: (0, 0, p[2])); m.grid([[B.torso(a, z, .4) for a in (-30, 30)] for z in (95, 80)], [[m.U("pelvis", .5, .5)]*2]*2, B.w_pel, (0, 0, 88))
    else:
        A = np.linspace(-180, 180, 13); zs = [100, 97, 92, 86, 82]
        m.grid([[B.torso(a, z, 0) for a in A] for z in zs] + [[(0, .5, 79)]*len(A)], [[m.U("pelvis", abs(a)/180, (100 - z)/21) for a in A] for z in zs] + [[m.U("pelvis", abs(a)/180, 1) for a in A]], B.w_pel, lambda p: (0, .5, 92), "+p")
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [90, 62, 42] if far else [92, 83, 76, 69, 62, 56, 52.5, 49.5, 42]
        m.grid([[B.leg_pt(d, z, (-2.5 if z == 90 else 0) if far else ip(LO, z)) for d in D] for z in Z], [[m.U("leg", .5 + d/360, (92 - z)/50) for d in D] for z in Z], B.w_leg, lambda p: B.leg_c(p[2]), "leg")
        U_ = [0, .42, .74, 1] if far else [0, .12, .26, .42, .58, .74, .88, 1]; V = [0, 1] if far else [0, .39, .41, .7, 1]
        m.grid([[tail_pt(u, v, 3.0 if far else 1.4) for u in U_] for v in V], [[m.U("tail", u, v) for u in U_] for v in V], w_skirt, lambda p: (0, 0, p[2]), back=None if far else lambda u, v: m.U("dark", u, v))
    m.s = 1
    if far:
        for a0, a1, k in ((62, 100, "bottle"), (-58, -94, "pouch")): m.grid([[B.torso(a, z, o) for a in (a0, a1)] for z, o in ((94, 5.5), (84, 8.2))], [[m.U(k, u, v) for u in (0, .5 if k == "bottle" else 1)] for v in (.05, .95)], w_skirt, lambda p: (0, 0, p[2]))
        return m
    A = np.linspace(-180, 180, 19); W = [(101.6, .5, 0), (101.4, 2.2, .06), (95.2, 2.6, .94), (95.0, .5, 1)]
    m.grid([[B.torso(a, z, o) for a in A] for z, o, v in W], [[m.U("belt", abs(a)/180, v) for a in A] for z, o, v in W], B.w_pel, lambda p: (0, 0, p[2]))
    m.box((0, B.torso(0, 98.3, 2.2)[1], 98.3), (4.6, 0, 0), (0, -1.2, 0), (0, 0, 3.9), "buckle", lambda p: {"pelvis": 1.0})
    def lathe(a, z, off, prof, isl, n, u0=0, u1=1, flat=.85):      # upright round thing, prof: (height over z, radius)
        c, t, o = B.on_belt(a, z, off); Q = [2*math.pi*i/n for i in range(n + 1)]; h0, h1 = prof[0][0], prof[-1][0]
        m.grid([[tuple(c + t*r*math.cos(q) + o*r*flat*math.sin(q) + np.array([0, 0, h])) for q in Q] for h, r in prof], [[m.U(isl, lerp(u0, u1, i/n), (h0 - h)/(h0 - h1)) for i in range(n + 1)] for h, r in prof], w_skirt, lambda p: (c[0], c[1], z + min(max(p[2] - z, h1 + 1.5), h0 - 1.5)))
        return c, t, o
    c, t, o = B.on_belt(-84, 88.2, 3.0); m.box(c, t*4.0, o*3.6, (0, 0, 4.7), "pouch", w_skirt, .88)
    c, t, o = lathe(-50, 87.4, 6.0, [(6.8, .2), (6.6, 1.2), (4.6, 1.3), (4.3, 2.6), (2.4, 3.1), (-4.0, 3.4), (-4.6, 3.2), (-4.7, .2)], "can", 8)
    m.loft([c + (0, 0, 4.6), c - t*2.4 + (0, 0, 6.4), c - t*3.6 + (0, 0, 9.6)], [(.75, .75), (.6, .6), (.6, .6)], 4, "brass", w_skirt, up=(0, 1, 0), cap=(0, 1), u0=.36)         # spout, close to the belt
    K = [(76, 94.0, 3.2, .95), (64, 92.4, 4.4, 1.1), (50, 90.6, 5.4, 1.5), (42, 89.6, 6.0, 2.4), (35, 88.8, 6.6, 3.7)]; P = [B.torso(a, z, o) for a, z, o, r in K]       # horn, bell to the front
    m.loft(P, [(r, r) for *_, r in K], 8, "horn", w_skirt, cap=(1, 0)); d = nrm(np.array(P[-1]) - P[-2]); a = nrm(np.array((0, 0, 1.)) - d*d[2]); b = np.cross(d, a); Q = [2*math.pi*i/8 for i in range(9)]
    m.grid([[tuple(np.array(P[-1]) + d*h + a*3.7*k*math.cos(q) + b*3.7*k*math.sin(q)) for q in Q] for k, h in ((1, 0), (.8, .2), (0, -.9))], [[m.U("bell", .5 + .5*k*math.cos(q), .5 + .5*k*math.sin(q)) for q in Q] for k in (1, .8, 0)], w_skirt, tuple(np.array(P[-1]) - d*4))
    for a, z in ((78, 86.6), (101, 86.8)): lathe(a, z, 5.4, [(8.2, .2), (8.1, 1.1), (6.2, 1.1), (6.0, 1.35), (4.2, 1.35), (2.8, 2.6), (-3.8, 2.7), (-4.4, .2)], "bottle", 7)
    return m

# ---- gloves: dark leather up to below the elbow, brass edge, rope on the left forearm
def gloves(lod):
    m = Mesh(); far = lod == 2
    for m.s in (1, -1):
        if far: B.far_hand(m); continue
        B.arm(m, [(25.4, -.2), (25.0, 1.5), (27.4, 1.5), (31, .8), (36, .5), (41.3, .7), (41.5, -1.6)], 10, "fore", 24.8, 41.4, "f"); B.fist(m, far)
        for s, d, r in ((29.4, 34, 1.15), (32.2, 58, .9), (30.6, 6, .8)):        # barnacles
            p = np.array(B.arm_pt(s, d, .9)); n = nrm(p - B.path(s)); a = nrm(np.cross(n, (0, 0, 1))); b = np.cross(n, a); Q = [2*math.pi*i/5 for i in range(6)]
            if m.s > 0 and s > 30: continue
            m.grid([[tuple(p + n*h + (a*math.cos(q) + b*math.sin(q))*r*k) for q in Q] for k, h in ((1.2, -.4), (.6, .9), (0, .5))], [[m.U("brass", .02 + .2*i/5, v) for i in range(6)] for v in (1, .4, .2)], lambda p: {"lowerarm_l": 1.0}, tuple(p - n))
    m.s = 1
    if not far: D = np.linspace(-180, 180, 11); m.grid([[B.arm_pt(s, d, o) for d in D] for s, o in ((30.8, .3), (31.3, 1.9), (33.6, 2.1), (36.2, 1.8), (38.6, 1.7), (39.0, .3))], [[m.U("cord", .5 + d/360, v) for d in D] for v in (0, .08, .36, .66, .93, 1)], B.w_arm, lambda p: B.path(B.arm_s(p)))
    return m

# ---- boots: shaft up to the knee, wide folded cuff with a notch in front, brass toe cap
def low(d): d = abs(d); return 37.2 + 5.2*max(0, 1 - d/22)**.9 + .8*max(0, 1 - abs(180 - d)/30)
def boots(lod):
    m = Mesh(); far = lod == 2; w = lambda p: {"foot_l": 1 - sst(-5.5, -11, p[1])*.9, "ball_l": sst(-5.5, -11, p[1])*.9}
    for m.s in (1, -1):
        D = np.linspace(-180, 180, 5 if far else 13); Z = [(48.2, 3.4), (38, 2.8), (5.5, 1.0)] if far else [(47.2, .3), (38, .7), (29, .8), (19, 1.0), (13.5, 1.1), (9.5, .4), (6.5, -.4)]
        m.grid([[B.leg_pt(d, z, o) for d in D] for z, o in Z], [[m.U("boot", .5 + d/360, (48 - z)/41.5) for d in D] for z, o in Z], B.w_leg, lambda p: B.leg_c(p[2]), "b")
        if not far:
            C2 = [-180, -150, -120, -90, -60, -38, -20, 0, 20, 38, 60, 90, 120, 150, 180]; fl = [(46.4, -.1, 0), (48.4, 1.6, .07), (47.8, 2.7, .16), (43, 3.1, .5), (0, 3.7, .97), (0, .7, 1)]
            m.grid([[B.leg_pt(d, z or low(d), o) for d in C2] for z, o, v in fl], [[m.U("cuff", .5 + d/360, v) for d in C2] for _, _, v in fl], B.w_leg, lambda p: B.leg_c(min(p[2], 46) if p[2] > 40.5 else 42))
        F = [B.FOOT[i] for i in (0, 2, 8)] if far else [(y, x, k + (.9 if y < -7 else .2), h + (1.1 if y < -7 else .2)) for y, x, k, h in B.FOOT]; Q = [0, 90, 270, 360] if far else [0, 32, 62, 90, 91, 92, 268, 269, 270, 298, 328, 360]
        def fp(f, q):
            y, x, k, h = f; r = rad(min(q, 360 - q)); s = 1 if q <= 180 else -1
            if q in (91, 269): return (x + s*(k + .7), y*1.03, 2.4)
            if q in (92, 268): return (x + s*(k + .7), y*1.03, 0)
            return (x + s*k*math.sin(r), y, (2.4 if not far else 0) + (h - (2.4 if not far else 0))*max(0, math.cos(r))**.7)
        fv = lambda q: {91: .84, 269: .84, 92: 1, 268: 1}.get(q, min(q, 360 - q)/90*.80); c0 = lambda f: [(f[1], f[0], 1.4)]*len(Q)
        rows = [[fp(f, q) for q in Q] for f in F]; uvs = [[m.U("foot", (11 - f[0])/27.6, fv(q)) for q in Q] for f in F]
        if not far: rows = [c0(F[0])] + rows + [c0(F[-1])]; uvs = [uvs[0]] + uvs + [uvs[-1]]
        m.grid(rows, uvs, w, lambda p: (16.6, p[1]*.8, 2.5))
    m.s = 1; return m

PIECES = {"head_g6": head, "armor_g6": armor, "pants_g6": pants, "gloves_g6": gloves, "boots_g6": boots}
LIMIT = {"head_g6": (2400, 150), "armor_g6": (2000, 115), "pants_g6": (1700, 65), "gloves_g6": (950, 45), "boots_g6": (1000, 65)}
