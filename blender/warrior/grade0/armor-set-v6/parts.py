from body import *

def jag(rows):  # [(deg, z)] -> interpolator with the same corner points
    return rows

# ============================================================ ARMOR
ARMBAND_BOTH = False    # the picture has one armband, on his right arm
def armor():
    P = Part("armor")
    # -- vest body
    degs = [0, 4, 12, 24, 37, 50, 63, 76, 90, 104, 118, 132, 145, 158, 169]; degs = degs + [180] + [-d for d in reversed(degs[1:])]
    zs = [1.075, 1.13, 1.18, 1.235, 1.29, 1.34, 1.39, 1.435, 1.48, 1.525, 1.565]
    rings = []
    for i, z in enumerate(zs):
        r = []
        for j, d in enumerate(degs):
            mid = abs(d) in (0, 180); k = 0 if i in (0,) or mid else 1
            dd = d + k * (RND.uniform(-3, 3) + (3.5 if i % 2 else -3.5) * (abs(d) > 13)); r.append(torso(dd, z + k * (RND.uniform(-.010, .010) + (.009 if j % 2 else -.009)), k * RND.uniform(-.003, .004)))
        rings.append(r)
    up = [torso(d, (1.625 if j % 2 else 1.598) if abs(d) > 13 else 1.590) if abs(d) > 3 else collar(d) - V((0, 0, .004)) for j, d in enumerate(degs)]
    rd = [ridge(d) if abs(d) > 25 else up[j].lerp(collar(d), .36) for j, d in enumerate(degs)]
    yk = [yoke(d) if abs(d) > 25 else up[j].lerp(collar(d), .70) for j, d in enumerate(degs)]
    co = [collar(d) for d in degs]
    out = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0))
    lip = [c + V((0, 0, .007)) - out(d) * .006 for c, d in zip(co, degs)]
    inn = [c - V((0, 0, .012)) - out(d) * .010 for c, d in zip(co, degs)]
    rings += [up, rd, yk, co, lip, inn]
    vs, fs = loft(rings)
    n = len(degs); bi = []
    for i, f in enumerate(fs):
        r = i // n; c = sum((V(vs[k]) for k in f), V()) / 4
        b = 1.25 * sstep(1.40, 1.47, c.z) - .35 + .4 * g(abs(c.x), .1, .09) * g(c.z, 1.52, .07) - (.8 if abs(c.x) > .27 and c.z < 1.6 else 0) - .7 * g(c.z, 1.405, .03)
        bi.append(1.2 if r >= len(rings) - 3 else b)
    m0 = P.mark(); P.add(vs, fs, "leather", w_torso, bias=bi, vary=.58, center=(0, 0, 1.35)); body = P.bvh()
    # -- neck and the skin in the V
    A = [c - V((0, 0, .010)) - out(d) * .006 for c, d in zip(co, degs)]
    def nk(z, r, y):
        return [V((r * math.sin(math.radians(d)) * 1.03, y - r * math.cos(math.radians(d)) - .008 * g(abs(adiff(d, 0)), 22, 12), z + (-.012 * math.cos(math.radians(d))))) for d in degs]
    mid = [a.lerp(b, .5) + V((0, -.010 * g(adiff(d, 0), 0, 30), -.004)) for a, b, d in zip(A, nk(1.700, .110, .040), degs)]
    vs, fs = loft([A, mid, nk(1.700, .108, .040), nk(1.735, .101, .034), nk(1.78, .098, .028)])
    P.add(vs, fs, "skin", w_neck, bias=-.6, center=(0, .03, 1.6), vary=.8)
    neck = P.bvh(m0[1])
    def hit(x, z, front=True):
        while True:
            h = body.ray_cast(V((x, -1 if front else 1, z)), V((0, 1 if front else -1, 0)))
            if h[0] is not None: return h[0], h[1]
            x *= .97        # just past the outline: step in
    def near(p): h = body.find_nearest(V(p)); return h[0], h[1]
    def stitch(p, nrm, d, L=.034, r=.0042):
        d = V(d); d = (d - nrm * d.dot(nrm)).normalized(); vs, fs = rod(p - d * L / 2 + nrm * .001, p + d * L / 2 + nrm * .001, nrm, r, 3, 5, .003); P.add(vs, fs, "stitch", w_torso, bias=.8, vary=.5)
    def seam(pts, w=.0055, h=.0035):
        """dark cut line following the vest facets"""
        L = []; R = []; T = []
        dense = []
        for a, b in zip(pts, pts[1:]):
            m = max(1, int((b[0] - a[0]).length / .022)); dense += [near(a[0].lerp(b[0], k / m)) for k in range(m)]
        dense.append(pts[-1])
        for i, (p, nn) in enumerate(dense):
            d = (dense[min(i + 1, len(dense) - 1)][0] - dense[max(i - 1, 0)][0]).normalized(); s = d.cross(nn).normalized()
            L.append(p - s * w / 2 - nn * .001); T.append(p + nn * h); R.append(p + s * w / 2 - nn * .001)
        vs, fs = loft([[a, b, c] for a, b, c in zip(L, T, R)], closed=False)
        nn = (V(vs[fs[0][1]]) - V(vs[fs[0][0]])).cross(V(vs[fs[0][2]]) - V(vs[fs[0][0]]))
        if nn.dot(dense[0][1]) < 0: fs = [tuple(reversed(f)) for f in fs]
        P.add(vs, fs, "strap", w_torso, bias=-3.2, vary=.2, orient=False, light=.3)
    # -- centre seam, laces
    seam([hit(0, z) for z in (1.565, 1.5, 1.44, 1.39, 1.34, 1.28, 1.2, 1.10)], .008)
    def cross(z, hw=.043, hh=.019):
        for s in (1, -1):
            a, na = hit(-hw * s, z + hh); b, nb = hit(hw * s, z - hh)
            top = min(a.y, b.y, hit(0, z)[0].y) ; lift = .003 if s > 0 else .009
            m = V((0, hit(0, z)[0].y - .004 - lift, z))
            for u, v, L in ((a, m, 0), (m, b, 0)):
                vs, fs = rod(u, v, V((0, -1, 0)), .0062, 3, 5, .001); P.add(vs, fs, "stitch", w_torso, bias=.9, vary=.5)
    cross(1.545); cross(1.352, .042, .024); cross(1.243, .036, .018)
    for z in (1.483,):
        a, _ = hit(-.030, z); b, _ = hit(.030, z + .003); vs, fs = rod(a, b, (0, -1, 0), .0065, 4, 5, .010); P.add(vs, fs, "stitch", w_torso, bias=.9)
    # -- rib seams with stitches
    for s in (1, -1):
        pts = [(0, 1.376), (.083, 1.352), (.157, 1.310), (.215, 1.290), (.262, 1.283)]
        seam([hit(s * x, z) for x, z in pts])
        for x, z in ((.095, 1.346), (.125, 1.329), (.155, 1.311)):
            p, nn = hit(s * x, z); stitch(p, nn, (s * .22, 0, 1), .044, .0048)
        seam([hit(s * .148, 1.685), hit(s * .165, 1.645), hit(s * .190, 1.60), hit(s * .188, 1.555)])
        for x, z in ((.168, 1.635), (.182, 1.610)):
            p, nn = hit(s * x, z); stitch(p, nn, (s, 0, -.65 * -1), .036, .005)
        for z in (1.36, 1.29, 1.23):    # side lacing
            h = body.ray_cast(V((s, -.03, z)), V((-s, 0, 0))); stitch(h[0], h[1], (0, 1, .1), .05, .005)
        h = [body.ray_cast(V((s, -.03, z)), V((-s, 0, 0)))[:2] for z in (1.42, 1.36, 1.30, 1.24, 1.12)]; seam(h, .007)
    # -- back
    seam([hit(0, z, False) for z in (1.70, 1.62, 1.54, 1.46, 1.38, 1.30, 1.2, 1.10)], .007)
    seam([hit(x, z, False) for x, z in ((.212, 1.50), (.185, 1.42), (.158, 1.34), (.135, 1.27), (.12, 1.20))], .008)
    for x, z in ((.182, 1.418), (.168, 1.368)): p, nn = hit(x, z, False); stitch(p, nn, (1, 0, .05), .046, .0055)
    seam([hit(x, z, False) for x, z in ((-.19, 1.558), (-.155, 1.545), (-.12, 1.526))]); p, nn = hit(-.128, 1.53, False); stitch(p, nn, (.35, 0, 1), .044, .0055)
    # -- arms: deltoid, biceps, triceps, elbow
    m1 = P.mark()
    ts = [-.12, 0, .1, .2, .31, .42, .52, .63, .74, .85, .94, 1.02, 1.1]
    rr = [arm.ring(t, 16, 0, (i % 2) * 11, 0 if t in (1.1,) else .0012) for i, t in enumerate(ts)]
    vs, fs = loft(rr, True, True); wl = [w_arm_t(t) for t in ts for _ in range(16)] + [w_arm_t(-.12)]
    P.add(vs, fs, "skin", wl, vary=.42, bias=.1); armb = P.bvh(m1[1])
    # -- torn leather sleeve flap and its stitched seam
    def arc(phi, r=1.0):
        q = math.radians(phi); return V((.322 + .010 * max(0, math.sin(q)), -.150 * r * math.cos(q), 1.520 + .155 * r * math.sin(q)))
    jagp = [(-62, .02), (-46, .035), (-32, .028), (-18, .050), (-6, .040), (4, .066), (14, .052), (24, .078), (33, .060), (43, .092), (53, .076), (63, .104), (72, .088), (84, .112),
            (94, .094), (104, .108), (114, .080), (125, .094), (136, .064), (147, .076), (158, .050), (170, .060), (183, .034), (198, .044), (214, .026), (232, .024), (245, .016)]
    cols = []
    for ph, L in jagp:
        a, na = near(arc(ph)); q = math.radians(ph); dr = (V((1.0, 0, 0)) + V((0, -math.cos(q) * .30, math.sin(q) * .16 - .20))).normalized()
        c = []
        for k in range(4):
            p = a + na * .007 + dr * (L * k / 3 - .012)
            if k == 0: p = a - na * .003 - dr * .006
            for _ in range(2 if k else 0):
                h = armb.find_nearest(p)
                if h[0] is not None and (p - h[0]).dot(h[1]) < .013: p = h[0] + h[1] * .013
            c.append(p)
        cols.append(c)
    cen = V((.33, 0, 1.52))
    def w_flap(p):
        k = sstep(.32, .43, p.x) * .55; d = {b: v * (1 - k) for b, v in w_torso(p).items()}; d["upperarm_l"] = d.get("upperarm_l", 0) + k; return clean(d)
    vs, fs, bi = sheet(cols, lambda p: (armb.find_nearest(p)[1]), .006)
    P.add(vs, fs, "cloth", w_flap, bias=[b + 1.0 for b in bi], vary=.6)
    # raised hem along the seam
    ps = [near(arc(ph)) for ph in range(-62, 246, 14)]
    tang = [(ps[min(i + 1, len(ps) - 1)][0] - ps[max(i - 1, 0)][0]) for i in range(len(ps))]
    vs, fs, bi = band([p + n * .001 for p, n in ps], [n for _, n in ps], [t.cross(n) for t, (_, n) in zip(tang, ps)], .016, .010, False, False)
    P.add(vs, fs, "strap", w_flap, bias=[b - 1 for b in bi], vary=.5, center=cen, orient=False)
    for ph in (-14, 14, 38, 60, 82, 104, 126, 148, 172, 196):
        p, nn = near(arc(ph)); q = math.radians(ph); d = V((.9, 0, 0)) + V((0, -math.cos(q), math.sin(q))) * -.35
        d = (d - nn * d.dot(nn)).normalized(); vs, fs = rod(p - d * .026 + nn * .006, p + d * .026 + nn * .010, nn, .0055, 3, 5, .007)
        P.add(vs, fs, "stitch", w_flap, bias=1.0, vary=.4)
    P.mirror(*m1)
    # -- armband on his right arm (built left, moved over)
    m2 = P.mark()
    N = 18; pth = [(0.53 + .035 * math.cos(math.radians(360 * j / N - 70)), 360 * j / N) for j in range(N)]
    vs, fs, bi = band([arm.P(t, a, .004) for t, a in pth], [arm.dirn(t, a) for t, a in pth], [arm.fr(t)[0] for t, a in pth], .050, .011)
    P.add(vs, fs, "cloth", lambda p: {"upperarm_l": 1.0}, bias=[b - .8 for b in bi], orient=False)
    P.mirror(*m2)
    if not ARMBAND_BOTH: nt = (len(P.t) - m2[1]) // 2; nv = (len(P.v) - m2[0]) // 2; del P.t[m2[1]:m2[1] + nt]; del P.v[m2[0]:m2[0] + nv]; del P.w[m2[0]:m2[0] + nv]; P.t[m2[1]:] = [(a - nv, b - nv, c - nv, r, s) for a, b, c, r, s in P.t[m2[1]:]]
    return P, body

# ============================================================ GLOVES
def gloves():
    P = Part("gloves"); m = P.mark()
    ts = [1.0, 1.1, 1.17, 1.24, 1.32]; rr = [[arm.P(t, 360 * j / 16, -.012 if i == 0 else 0) for j in range(16)] for i, t in enumerate(ts)]
    vs, fs = loft(rr); P.add(vs, fs, "skin", [w_arm_t(t) for t in ts for _ in range(16)], center=arm.c(1.15))
    # hand frame
    d = (W - E).normalized(); d = (d + V((-.10, .05, -.18))).normalized(); n = V((-1, 0, -.12)); n = (n - d * n.dot(d)).normalized(); a = n.cross(d); a = a if a.z > 0 else -a
    O = W
    H = lambda s_, a_, n_: O + d * s_ + a * a_ + n * n_
    wh = lambda p: (lambda h: clean({"hand_l": h, "lowerarm_l": 1 - h}))(sstep(-.05, .0, (p - O).dot(d)))
    pal = [(-.055, .046, .043, 0), (-.012, .046, .040, .001), (.024, .055, .040, .002), (.060, .063, .038, .004), (.098, .064, .032, .007), (.119, .057, .023, .010)]
    rr = []
    for s_, wa, wn, on in pal:
        rr.append([H(s_ + (.006 * math.cos(q) if s_ > .08 else 0), wa * sp(math.cos(q), .75), on + wn * sp(math.sin(q), .85)) for q in (2 * math.pi * (j + .5) / 12 for j in range(12))])
    vs, fs = loft(rr, True, False, True); P.add(vs, fs, "skin", wh, vary=.5)
    def finger(base, dirs, lens, r0, r1, side):
        p = V(base); rings = []; q0 = dirs[0]
        pts = [(p, dirs[0])]
        for L, dr in zip(lens, dirs): p = p + dr * L; pts.append((p, dr))
        seq = []
        for i, (q, dr) in enumerate(pts):
            nx = dirs[min(i, len(dirs) - 1)]; t = ((dr + nx) / 2).normalized(); r = lerp(r0, r1, i / (len(pts) - 1)); seq.append((q, t, r * (1.06 if 0 < i < len(pts) - 1 else 1) * (.80 if i == len(pts) - 1 else 1)))
            if 0 < i < len(pts) - 1 : pass
        q, t, r = seq[-1]; seq.append((q + dirs[-1] * r * .55, t, r * .5))
        for q, t, r in seq:
            sd = (side - t * side.dot(t)).normalized(); u = t.cross(sd)
            rings.append([q + sd * r * math.cos(x) + u * r * 1.05 * math.sin(x) for x in (2 * math.pi * (j + .5) / 6 for j in range(6))])
        vs, fs = loft(rings, True, False, True); P.add(vs, fs, "skin", "hand_l", vary=.5)
    def bend(deg, sp_=0): q = math.radians(deg); return (d * math.cos(q) + n * math.sin(q) + a * sp_).normalized()
    for i, (ao, L, c) in enumerate(((.046, 1.08, 0), (.0155, 1.19, 4), (-.0150, 1.13, 9), (-.0445, .94, 14))):
        finger(H(.102, ao, .007), [bend(14 + c, ao * .9), bend(48 + c, ao * .4), bend(80 + c)], [.052 * L, .038 * L, .026 * L], .0170, .0138, a)
    td = [(d * .62 + a * .62 + n * .42).normalized(), (d * .80 + a * .18 + n * .58).normalized(), (d * .80 - a * .02 + n * .62).normalized()]
    finger(H(.012, .030, .012), td, [.054, .045, .030], .0235, .0158, a.cross(td[0]).normalized())
    # bracer
    N = 16; A = [360 * j / N for j in range(N)]
    top = lambda q: 1.235 - .085 * g(adiff(q, 105), 0, 55) - .02 * g(adiff(q, 270), 0, 30); bot = lambda q: 1.87 + .02 * g(adiff(q, 60), 0, 60)
    rows = [(.02, -.004), (0, .010), (.0, .018), (.18, .0155), (.45, .0135), (.74, .0135), (1, .0165), (1, .006), (.97, -.016)]
    rr = [[arm.P(lerp(top(q), bot(q), u), q + (5 if 2 < i < 6 and i % 2 else 0), o + (RND.uniform(-.0015, .0015) if 2 < i < 6 else 0)) for q in A] for i, (u, o) in enumerate(rows)]
    vs, fs = loft(rr); bi = []
    for i in range(len(fs)): r, c = divmod(i, N); bi.append(1.4 if r in (1, 6) else (-2 if r in (0, 7) else (.5 if (c // 3) % 2 else -.4)))
    P.add(vs, fs, "leather", lambda p: w_arm_t(min(1.9, 1 + along(E, W, p))), bias=bi, center=arm.c(1.55))
    for q in (30, 150, 215, 325):       # plate seams
        pts = [arm.P(lerp(top(q), bot(q), u), q, .0165) for u in (.03, .35, .65, .97)]
        vs, fs, b = band(pts, [arm.dirn(1.5, q)] * 4, [arm.dirn(1.5, q + 90)] * 4, .006, .002, False, False); P.add(vs, fs, "strap", "lowerarm_l", bias=-2.5, vary=.2, orient=False)
    for t0, wd in ((1.37, .040), (1.73, .036)):
        pth = [(t0 + .035 * math.cos(math.radians(q - 100)) * (1 if t0 < 1.5 else -.6), q) for q in A]
        vs, fs, b = band([arm.P(t, q, .0155) for t, q in pth], [arm.dirn(t, q) for t, q in pth], [arm.fr(t)[0] for t, q in pth], wd, .008, True, False)
        P.add(vs, fs, "strap", "lowerarm_l", bias=[x + .3 for x in b], orient=False)
        q = 62; t = t0 + .035 * math.cos(math.radians(q - 100)) * (1 if t0 < 1.5 else -.6); c = arm.P(t, q, .0225); nn = arm.dirn(t, q); ax = arm.fr(t)[0]
        vs, fs = frame(c, nn, nn.cross(ax), .025, wd * .5 + .007, .0075, .009); P.add(vs, fs, "steel", "lowerarm_l", orient=False, vary=.6)
        s_ = nn.cross(ax).normalized(); vs, fs = rod(c - s_ * .021 + nn * .004, c + s_ * .010 + nn * .006, nn, .0035, 2, 4, .002); P.add(vs, fs, "steel", "lowerarm_l", bias=.6)
    P.mirror(*m); return P

# ============================================================ BOOTS
FR = [(-.135, .199, .070, .054), (-.105, .197, .073, .068), (-.075, .194, .071, .083), (-.045, .190, .067, .101), (-.012, .187, .062, .126), (.02, .184, .060, .150),
      (.05, .182, .058, .160), (.085, .180, .053, .135), (.112, .180, .043, .100), (.132, .180, .030, .070)]
def turn(p):
    q = math.radians(7); r = V(p) - AN; return V((AN.x + r.x * math.cos(q) - r.y * math.sin(q), AN.y + r.x * math.sin(q) + r.y * math.cos(q), p[2]))
def footP(y, deg, off=0):       # deg 0 = outer side, 90 = top, 180 = inner side
    cx, hw, top = interp(FR, y); q = math.radians(deg); lean = -.008 * math.sin(q) if y < .03 else 0
    return V((cx + (hw + off) * sp(math.cos(q), .72) + lean, y, .022 + (top - .022 + off) * max(0, math.sin(q)) ** .8))
def w_foot(p):
    b = sstep(-.075, -.13, p.y) * .85 if p.y < -.075 else 0
    c = sstep(.10, .17, p.z) * .8; return clean({"ball_l": b, "calf_l": c, "foot_l": 1 - b - c})
def boots():
    P = Part("boots"); m = P.mark()
    # foot
    ys = [r[0] for r in FR]; dg = [0, 22, 45, 68, 90, 112, 135, 158, 180]
    rr = [[turn(footP(y, q)) for q in dg] for y in ys]; vs, fs = loft(rr, True, True, True); P.add(vs, fs, "skin", w_foot, vary=.5)
    toes = [(-.047, .0230, .072, .030), (-.0095, .0150, .066, .024), (.0195, .0142, .055, .022), (.0455, .0134, .040, .020), (.0665, .0118, .022, .018)]
    for xo, hw, L, h in toes:
        rings = []
        for u, k, hh in ((0, .95, 1.25), (.45, .95, 1.05), (.82, 1.0, .92), (1.0, .55, .5)):
            y = -.118 - L * u; c = .198 + xo + .008 * u * (1 if xo < 0 else -1)
            rings.append([turn((c + hw * k * math.cos(q), y, .022 + max(0, h * hh * (.42 + .58 * math.sin(q))))) for q in (2 * math.pi * j / 8 for j in range(8))])
        vs, fs = loft(rings, True, False, True); P.add(vs, fs, "skin", w_foot, vary=.7, bias=.3)
    # sole
    R_ = [(.212 + 0, -.180), (.246, -.168), (.268, -.147), (.283, -.120), (.283, -.08), (.272, -.03), (.258, .03), (.250, .085), (.236, .125), (.205, .148)]
    L_ = [(.175, -.203), (.150, -.209), (.128, -.196), (.114, -.155), (.112, -.10), (.113, -.04), (.116, .03), (.120, .085), (.132, .125), (.158, .148)]
    out = [V((x, y, 0)) for x, y in R_] + [V((x, y, 0)) for x, y in reversed(L_)]; k = len(R_); n = 2 * k; cc = sum(out, V()) / n
    rr = [[turn(p * 1 + V((0, 0, z)) + (cc - p) * V((1, 1, 0)).length * s) for p in out] for z, s in ((0, .02), (.020, 0), (.026, .02))]
    vs = [p for r in rr for p in r]; fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)]
    for lay in (0, 2): fs += [tuple(lay * n + q for q in ((j, j + 1, n - 2 - j, n - 1 - j) if lay else (n - 1 - j, n - 2 - j, j + 1, j))) for j in range(k - 1)]
    P.add(vs, fs, "strap", w_foot, bias=[-.8] * (2 * n) + [-1] * (2 * (k - 1)), orient=True, vary=.6)
    # sandal straps
    def strap(yf, a0, a1, w, cols=11, off=.003, th=.007, dy=1):
        A = [lerp(a0, a1, i / (cols - 1)) for i in range(cols)]; pts = [turn(footP(yf(q), q, off)) for q in A]; ns = []; ws = []
        for i, q in enumerate(A):
            t = pts[min(i + 1, cols - 1)] - pts[max(i - 1, 0)]; e = turn(footP(yf(q) + .01, q, off)) - turn(footP(yf(q) - .01, q, off)); nn = t.cross(e); r = pts[i] - turn(V((.188, yf(q), .03)))
            if nn.dot(r) < 0: nn = -nn
            ns.append(nn); ws.append(nn.cross(t))
        vs, fs, b = band(pts, ns, ws, w, th, False, False); P.add(vs, fs, "strap", w_foot, bias=[x - .1 for x in b], orient=False, vary=.7)
    strap(lambda q: -.095 + .014 * math.cos(math.radians(q)), 0, 180, .036)
    strap(lambda q: -.040 + .022 * math.cos(math.radians(q)), 0, 180, .032)
    strap(lambda q: .072 - .085 * math.sin(math.radians(q)) ** 1.4, 0, 180, .026, 13, .005)
    # heel loop
    A = [i * 22.5 - 90 for i in range(9)]; pts = []; ns = []
    for q in A: c, s_ = math.cos(math.radians(q)), math.sin(math.radians(q)); pts.append(turn(V((.182 + .060 * s_, .055 + .072 * c, .062 + .034 * c)))); ns.append(V((s_, c, .1)))
    vs, fs, b = band(pts, ns, [V((0, 0, 1))] * 9, .026, .007, False, False); P.add(vs, fs, "strap", w_foot, bias=b, orient=False, vary=.7)
    # ankle skin
    ts = [1.80, 1.90, 1.98, 2.06]; rr = [[leg.P(t, 30 * j, 0) for j in range(12)] for t in ts]; vs, fs = loft(rr); P.add(vs, fs, "skin", [w_leg_t(t) for t in ts for _ in range(12)], center=leg.c(1.93), bias=-.4)
    # cloth wrap
    N = 14; ts = [1.26, 1.33, 1.49, 1.66, 1.82, 1.94]
    rr = [[leg.P(t + RND.uniform(-.015, .015) * (0 < i < 5), 360 * j / N + (i % 2) * 12, .012 + RND.uniform(-.002, .004) if 0 < i < 5 else -.005) for j in range(N)] for i, t in enumerate(ts)]
    vs, fs = loft(rr); P.add(vs, fs, "cloth", [w_leg_t(min(1.95, t)) for t in ts for _ in range(N)], center=leg.c(1.55), vary=1.1, bias=.2)
    wl = lambda p: w_leg_t(1 + max(.05, min(.97, along(KN, AN, p))))
    def cuff(t0, prof, o0, o1, bias):
        cols = []
        for q, t1 in prof + [(360, prof[0][1])]: cols.append([leg.P(lerp(t0(q), t1, u), q, lerp(o0, o1, u) + 0) for u in (0, 1)])
        ax = lambda p: (lambda c: (p - c).normalized())(leg.c(1 + along(KN, AN, p))); vs, fs, b = sheet(cols, ax, .009); P.add(vs, fs, "cloth", wl, bias=[x + bias for x in b])
    cuff(lambda q: 1.245 + .012 * math.sin(math.radians(q * 3)), [(0, 1.49), (20, 1.41), (34, 1.44), (55, 1.39), (80, 1.42), (105, 1.385), (135, 1.41), (165, 1.385), (195, 1.405), (225, 1.38), (255, 1.42), (280, 1.39), (305, 1.44), (325, 1.41), (343, 1.445)], .015, .031, .7)
    cuff(lambda q: 1.865, [(0, 1.965), (25, 1.99), (45, 1.955), (75, 2.0), (100, 1.96), (130, 1.99), (155, 1.955), (180, 1.985), (210, 1.95), (240, 1.99), (270, 1.955), (300, 1.985), (330, 1.955)], .016, .030, .5)
    for t0, am, ph, w in ((1.555, .085, 90, .029), (1.565, .085, -90, .029), (1.715, .030, 70, .027), (1.815, .010, 0, .027)):
        pth = [(t0 + am * math.cos(math.radians(20 * j - ph)), 20 * j) for j in range(18)]; o = .017 if ph >= 0 else .021
        vs, fs, b = band([leg.P(t, q, o) for t, q in pth], [leg.dirn(t, q) for t, q in pth], [(leg.fr(t)[0]) for t, q in pth], w, .008, True, False); P.add(vs, fs, "strap", wl, bias=[x + .2 for x in b], orient=False)
    P.mirror(*m); return P

# ============================================================ PANTS
def pants():
    P = Part("pants"); m = P.mark()
    N = 14; ts = [-.05, .24, .42, .56, .68, .79, .89, .98, 1.08, 1.22, 1.42]
    rr = [leg.ring(t, N, 0 if t < 1.1 else -.003, (i % 2) * 12, .002 if .1 < t < 1.1 else 0) for i, t in enumerate(ts)]
    vs, fs = loft(rr); P.add(vs, fs, "skin", [w_leg_t(t) for t in ts for _ in range(N)], center=leg.c(.6), bias=.1, vary=.5); P.mirror(*m)
    # torn cloth tunic, closed ring
    prof = [(-180, .575), (-170, .615), (-163, .605), (-155, .655), (-146, .635), (-138, .668), (-128, .640), (-117, .625), (-108, .668), (-98, .640), (-86, .622), (-76, .662), (-66, .632), (-56, .618), (-48, .655), (-39, .628), (-30, .640), (-22, .60),
            (22, .60), (31, .645), (40, .620), (50, .612), (58, .660), (68, .628), (78, .650), (88, .615), (99, .655), (108, .625), (119, .640), (128, .672), (138, .632), (147, .660), (156, .625), (164, .650), (172, .610), (180, .575)]
    cols = [[waist(q, lerp(1.06, z, u), (.006 if i % 2 else -.006) * u) for u in (0, .35, .7, 1)] for i, (q, z) in enumerate(prof)]
    vs, fs, b = sheet(cols, n_out, .007); P.add(vs, fs, "cloth", w_skirt, bias=[x - .5 for x in b])
    # long front strip
    pf = [(-25, .605), (-19, .592), (-13, .612), (-9, .565), (-4, .528), (0, .505), (6, .535), (12, .555), (14, .600), (17, .570), (23, .580), (30, .590)]
    cols = [[waist(q, lerp(1.05, z, u), .012 + (.004 if i % 2 else 0) * u) for u in (0, .3, .55, .8, 1)] for i, (q, z) in enumerate(pf)]
    vs, fs, b = sheet(cols, n_out, .008); P.add(vs, fs, "cloth", w_skirt, bias=[x + .5 for x in b])
    # leather panels
    def panel(a0, a1, bot, off, bias, fl=0):
        cols = []
        for u, z in bot:
            q = lerp(a0, a1, u); s_ = (1 - u * .0) ; br = .006 * (1 - abs(2 * u - 1))
            cols.append([waist(q + (u - .5) * fl * v, lerp(1.055, z, v), off + br * math.sin(math.pi * min(1, v * .8 + .1))) for v in (0, .33, .68, 1)])
        vs, fs, b = sheet(cols, n_out, .010); P.add(vs, fs, "leather", w_skirt, bias=[x + bias for x in b], vary=1.1)
    panel(-24, 18, [(0, .765), (.12, .752), (.24, .728), (.27, .755), (.5, .682), (.70, .722), (.75, .752), (.79, .728), (1, .760)], .026, .5)
    panel(-61, -28, [(0, .775), (.25, .770), (.32, .795), (.36, .765), (.62, .748), (.70, .785), (.76, .750), (1, .742)], .016, -.5)
    panel(34, 62, [(0, .748), (.3, .735), (.42, .762), (.5, .745), (.78, .772), (.84, .795), (1, .782)], .020, 0)
    panel(-98, -65, [(0, .765), (.3, .745), (.4, .78), (.48, .752), (.75, .742), (.82, .770), (1, .762)], .026, -.3)
    panel(66, 98, [(0, .775), (.2, .752), (.45, .745), (.52, .782), (.6, .755), (1, .765)], .026, -.3)
    panel(-131, -102, [(0, .755), (.35, .742), (.45, .772), (.55, .748), (1, .765)], .020, -.4)
    panel(102, 131, [(0, .765), (.4, .745), (.5, .770), (.62, .742), (1, .752)], .020, -.4)
    panel(-157, -135, [(0, .752), (.3, .725), (.7, .728), (1, .760)], .026, 0)
    panel(135, 157, [(0, .765), (.3, .728), (.7, .722), (1, .752)], .026, 0)
    panel(161, 199, [(0, .752), (.15, .722), (.35, .708), (.42, .735), (.55, .698), (.85, .722), (1, .755)], .021, .4)
    # torn cloth above and below the belt
    A = list(range(-180, 181, 12)); up = [RND.uniform(-.008, .008) for _ in A]; up[-1] = up[0]; lo = [RND.choice((-.012, .004, .012, 0)) for _ in A]; lo[-1] = lo[0]
    zt = lambda i, q: 1.208 + up[i] - .036 * g(adiff(q, 22), 0, 9) - .02 * g(adiff(q, 150), 0, 8)
    cols = [[waist(q, zt(i, q), .016), waist(q, 1.172, .007), waist(q, 1.13, .004)] for i, q in enumerate(A)]
    vs, fs, b = sheet(cols, n_out, .012); P.add(vs, fs, "cloth", lambda p: chain(min(p.z, 1.16)), bias=[x + .4 for x in b])
    zl = lambda i, q: 1.022 + lo[i] - .014 * g(adiff(q, -8), 0, 30) - .012 * g(adiff(q, 180), 0, 40)
    cols = [[waist(q, 1.075, .020), waist(q, 1.050, .042), waist(q, zl(i, q), .046)] for i, q in enumerate(A)]
    vs, fs, b = sheet(cols, n_out, .007); P.add(vs, fs, "cloth", "pelvis", bias=[x + .5 for x in b])
    # belt
    M = 32; B = [360 * j / M for j in range(M)]
    vs, fs, b = band([waist(q, 1.112, .012) for q in B], [n_out(waist(q, 1.1)) for q in B], [V((0, 0, 1))] * M, .076, .014, True, False); P.add(vs, fs, "strap", "pelvis", bias=[x + 1.0 for x in b], orient=False, vary=1.4)
    fy = lambda x, o: V((x, waist(math.degrees(math.asin(max(-1, min(1, sp(x / .264, 1 / .92))))), 1.11, .012 + o).y, 1.112))
    xs = [.03, .075, .12, .165, .205, .232]; pt = [fy(x, .017) + V((0, 0, -.004 - .12 * max(0, x - .08))) for x in xs]
    vs, fs, b = band(pt, [n_out(p) for p in pt], [V((.1, 0, 1)), V((.1, 0, 1)), V((.15, 0, 1)), V((.15, 0, 1)), V((.15, 0, 1)), V((-.2, 0, .55))], .062, .009, False); P.add(vs, fs, "strap", "pelvis", bias=[x + 1.4 for x in b], orient=False)
    c = fy(0, .017); vs, fs = frame(c + V((0, 0, 0)), (0, -1, 0), (1, 0, 0), .050, .052, .0125, .014); P.add(vs, fs, "gold", "pelvis", orient=False, vary=.6, bias=.4)
    vs, fs = rod(c + V((-.042, -.010, 0)), c + V((.018, -.012, 0)), (0, -1, 0), .0065, 2, 5, .003); P.add(vs, fs, "gold", "pelvis", bias=.8)
    for x in (-.115, .083, .125, .165):
        p = fy(x, .0155 if x < 0 else .0265); p.z -= 0 if x < 0 else .004 + .12 * max(0, x - .08); nn = n_out(p); s_ = nn.cross(V((0, 0, 1)))
        P.add([p + nn * .0008 + (s_ * math.cos(q) + V((0, 0, 1)) * math.sin(q)) * .0055 for q in (math.pi * j / 3 for j in range(6))], [tuple(range(6))], "strap!", "pelvis", bias=0, center=p - nn)
    # keeper loop and hanging strap with the gold tip
    def hang(q, z0, z1, w, off, tip):
        zz = [lerp(z0, z1, k / 5) for k in range(6)]; pt = [waist(q, z, off) for z in zz]
        ns = [n_out(p) for p in pt]; ws = [n.cross(V((0, 0, 1))) for n in ns]; vs, fs, b = band(pt, ns, ws, w, .009, False); P.add(vs, fs, "strap", w_skirt, bias=[x + .9 for x in b], orient=False)
        n_, s_ = ns[-1], ws[-1]; p = pt[-1]; o = lambda a_, z_, h: p + s_ * a_ + V((0, 0, z_)) + n_ * h; h = w / 2 + .003
        pl = [(-h, .028), (0, .004), (h, .028), (h, -.012), (0, -.040), (-h, -.012)]
        vs = [o(a_, z_, .012) for a_, z_ in pl] + [o(a_, z_, -.002) for a_, z_ in pl]
        P.add(vs, [(0, 1, 4, 5), (1, 2, 3, 4)] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)] + [(11, 10, 7, 6), (10, 9, 8, 7)], "gold", w_skirt, bias=.6, vary=.5)
    hang(36, 1.150, .865, .044, .036, True)
    return P
