from body import *
HR = [(1.60, .046, -.100, .02), (1.655, .070, -.108, .06), (1.70, .083, -.117, .10), (1.745, .091, -.120, .135), (1.80, .096, -.119, .147), (1.85, .098, -.122, .150), (1.90, .092, -.113, .145), (1.94, .068, -.075, .11)]
YC = .02
def H(deg, z, off=0):
    hw, f, b = interp(HR, z); q = math.radians(deg); c = math.cos(q)
    x = hw * sp(math.sin(q), .86); y = YC + ((f - YC) * abs(c) ** .80 if c > 0 else (b - YC) * abs(c) ** .85)
    p = V((x, y, z)); return p + V((x, (y - YC) * .8, 0)).normalized() * off
def fy(x, z, off=0):
    hw = interp(HR, z)[0]; q = math.degrees(math.asin(max(-1, min(1, sp(x / hw, 1 / .86))))); return H(q, z).y - off
def relief(p):
    ax = abs(p.x); y = p.y
    y += .0125 * g(ax, .043, .021) * g(p.z, 1.797, .014)          # sockets
    y -= .008 * g(p.z, 1.824, .011) * (1 - sstep(.055, .085, ax))  # brow
    y -= .007 * g(ax, .066, .018) * g(p.z, 1.768, .014)            # cheekbones
    y += .005 * g(ax, .062, .018) * g(p.z, 1.735, .015)
    y -= .005 * g(ax, .030, .02) * g(p.z, 1.862, .02)
    return V((p.x, y, p.z))
C = V((0, .018, 1.828)); AX = V((.110, .146, .140))
def shell(p, off=0):        # push a point onto the skull ellipsoid
    d = V(p) - C; k = 1 / math.sqrt(sum((d[i] / AX[i]) ** 2 for i in range(3))); q = C + d * k
    n = V([(q[i] - C[i]) / AX[i] ** 2 for i in range(3)]).normalized(); return q + n * off, n
def hairline(d):
    d = abs(d); return interp([(0, 1.889), (10, 1.900), (24, 1.909), (38, 1.902), (52, 1.882), (62, 1.862), (72, 1.838), (80, 1.80)], d)[0]
def w_hair(p):
    k = sstep(1.70, 1.60, p.z) * .55 if p.z < 1.70 else 0; return clean({"head": 1 - k, "spine_05": k})
def head(torso_bvh):
    P = Part("head")
    # -- face
    xs = [-90, -76, -64, -54, -45, -37, -30, -23.5, -17, -11, -5, 0, 5, 11, 17, 23.5, 30, 37, 45, 54, 64, 76, 90]
    zs = [1.655, 1.675, 1.695, 1.714, 1.730, 1.746, 1.760, 1.774, 1.786, 1.797, 1.808, 1.820, 1.834, 1.852, 1.874, 1.896, 1.918]
    rr = [[relief(H(d, z)) for d in xs] for z in zs]; vs, fs = loft(rr, closed=False)
    bi = []
    for f in fs:
        c = sum((V(vs[k]) for k in f), V()) / 4; ax = abs(c.x)
        bi.append(.5 + .9 * g(c.z, 1.87, .03) + .7 * g(ax, .062, .02) * g(c.z, 1.768, .014) - 1.8 * g(ax, .043, .022) * g(c.z, 1.803, .012) - 1.2 * sstep(.075, .1, ax) - .5 * g(c.z, 1.735, .02))
    P.add(vs, fs, "skin", "head", bias=bi, center=(0, .05, 1.79), vary=.22)
    m = P.mark()
    # -- nose
    N = [(0, -.133, 1.824), (.0125, -.114, 1.820), (0, -.143, 1.792), (.0105, -.133, 1.790), (.021, -.102, 1.792), (0, -.156, 1.763), (.0130, -.149, 1.761), (.0275, -.121, 1.757), (.0215, -.128, 1.773), (0, -.150, 1.749), (.0225, -.106, 1.747), (.026, -.099, 1.775)]
    F = [(0, 1, 3, 2), (2, 3, 6, 5), (3, 8, 7, 6), (1, 4, 3), (3, 4, 8), (5, 6, 9), (6, 7, 10, 9), (4, 11, 8), (8, 11, 7)]
    P.add(N, F, "skin", "head", bias=[1.3, 1.5, -.2, -.3, -.4, -.8, -1.6, -.6, -.6], center=(-.02, -.09, 1.78), vary=.25)
    # -- eye
    ec = V((.0425, 0, 1.7965)); ey = relief(H(math.degrees(math.asin(sp(.0425 / .096, 1 / .86))), 1.7965)).y - .0085
    def disc(pts, col, sh, lift): P.add([V((ec.x + x, ey - lift + abs(x + .004) * .22 + max(0, x) * .25, ec.z + z)) for x, z in pts], [tuple(range(len(pts)))], col, "head", bias=sh, center=(ec.x, 0, ec.z))
    disc([(-.0225, -.003), (-.012, .0065), (.004, .0075), (.016, .0065), (.0235, .002), (.013, -.0085), (-.002, -.0105), (-.015, -.0085)], "eye!", 5, 0)
    circ = lambda r, x0, z0, n: [(x0 + r * math.cos(2 * math.pi * k / n), z0 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    disc(circ(.0088, -.001, -.0008, 10), "eye!", 1, .0010); disc(circ(.0068, -.001, -.0012, 10), "eye!", 2, .0016); disc(circ(.0038, -.001, -.0002, 8), "eye!", 0, .0022); disc(circ(.0017, .002, .0030, 5), "eye!", 6, .0028)
    lid = [(-.025, -.003), (-.013, .0068), (.004, .0080), (.017, .0072), (.026, .0015)]
    for up, col, b, r in ((1, "hair", -2.5, .0028), (-.92, "skin", -1.2, .0024)):
        for (x, z), (x2, z2) in zip(lid, lid[1:]):
            p = [V((ec.x + a, ey - .0015 + abs(a + .004) * .22 + max(0, a) * .25, ec.z + c * up)) for a, c in ((x, z), (x2, z2))]; vs, fs = rod(p[0], p[1], (0, -1, 0), r, 1, 4); P.add(vs, fs, col, "head", bias=b, vary=.2)
    # -- brow: angry wedge
    br = [(.010, 1.8130, .0065), (.030, 1.8215, .0085), (.052, 1.8300, .0085), (.069, 1.8310, .0065), (.083, 1.8210, .0020)]; rr = []
    for x, z, h in br: y = relief(H(math.degrees(math.asin(sp(min(.999, x / .097), 1 / .86))), z)).y; rr.append([(x, y + .004, z + h), (x, y - .009, z + h * .55), (x, y - .010, z - h * .5), (x, y + .004, z - h)])
    vs, fs = loft(rr, True, True, True); P.add(vs, fs, "hair", "head", bias=-1.0, vary=.4)
    # -- ear
    E0 = V((.099, .042, 1.792)); ax_y = V((.35, .94, .10)).normalized(); ax_z = V((.12, -.12, 1)).normalized(); no = ax_y.cross(ax_z); no = no if no.x > 0 else -no
    sh = [(math.cos(q) * (.021 if math.sin(q) > -.3 else .014), math.sin(q) * .037) for q in (2 * math.pi * k / 12 for k in range(12))]
    lay = [[E0 + ax_y * a * k + ax_z * b * k + no * h for a, b in sh] for k, h in ((.85, -.012), (1.06, .010), (1.0, .018), (.70, .017), (.55, .006))]
    vs, fs = loft(lay, True, False, True); P.add(vs, fs, "skin", "head", bias=[0] * 24 + [1.0] * 12 + [-2.4] * 24, orient=False, vary=.3) if (lambda f: (V(vs[f[1]]) - V(vs[f[0]])).cross(V(vs[f[2]]) - V(vs[f[0]])).dot(no) > 0)(fs[24]) else P.add(vs, [tuple(reversed(f)) for f in fs], "skin", "head", bias=[0] * 24 + [1.0] * 12 + [-2.4] * 24, orient=False, vary=.3)
    P.mirror(*m)
    # -- mouth: dark line, lower lip, frowning
    lipx = [-.036, -.022, 0, .022, .036]; mz = [1.714, 1.721, 1.7235, 1.721, 1.714]
    fr = lambda x, z, o: V((x, fy(x, z) - o, z))
    vs, fs = loft([[fr(x, z + .0012, .001), fr(x, z, .0040), fr(x, z - .001, .001)] for x, z in zip(lipx, mz)], False); P.add(vs, fs, "eye!", "head", bias=7, center=(0, 0, 1.72))
    vs, fs = loft([[fr(x, z - .001, .002), fr(x, z - .005, .0085 - abs(x) * .1), fr(x, z - .012 + abs(x) * .12, .006 - abs(x) * .08), fr(x, z - .016 + abs(x) * .2, .000)] for x, z in zip(lipx, mz)], False); P.add(vs, fs, "lip", "head", center=(0, 0, 1.71), vary=.4, bias=1.8)
    # -- beard shell
    top = [(0, 1.697), (9, 1.694), (17, 1.692), (25, 1.702), (33, 1.728), (42, 1.744), (52, 1.746), (62, 1.756), (72, 1.776), (84, 1.815), (96, 1.822)]
    bot = [(0, .0, -.143, 1.588), (9, .020, -.137, 1.606), (17, .036, -.126, 1.627), (25, .045, -.119, 1.642), (33, .054, -.105, 1.655), (42, .064, -.088, 1.666), (52, .075, -.064, 1.677), (62, .085, -.041, 1.686), (72, .093, -.016, 1.697), (84, .101, .010, 1.706), (96, .102, .030, 1.722)]
    ds = [-r[0] for r in reversed(bot[1:])] + [r[0] for r in bot]; rows = []
    for u in (0, .04, .30, .55, .80, 1.0):
        r = []
        for i, d in enumerate(ds):
            tz = interp(top, abs(d))[0]; bx, by, bz = interp(bot, abs(d)); a = H(d, tz, .001 if u == 0 else .011); b = V((math.copysign(bx, d) if bx else 0, by, bz)); k = 1 if i % 2 else -1
            p = a.lerp(b, u); p += V((p.x, p.y - .0, 0)).normalized() * (.010 * math.sin(math.pi * u) + (.0035 * k if u > .1 else 0)); r.append(p + V((0, 0, .004 * k if u == 1 else 0)))
        rows.append(r)
    und = [V((p.x * .72, p.y * .55 + .008, p.z + .030)) for p in rows[-1]]; rows.append(und)
    vs, fs = loft(rows, False); nb = len(ds) - 1
    P.add(vs, fs, "hair", "head", bias=[(.8 if i // nb == 0 else (-2.0 if i // nb == 5 else (.5 if (i % nb) % 2 else -.5))) for i in range(len(fs))], center=(0, .0, 1.72), vary=.6)
    def hl(path, normals, w, th, wf="head", bias=0, ridge=.35):
        vs, fs = lock(path, normals, w, th, ridge); P.add(vs, fs, "hair", wf, bias=[bias + (.7, .9, -.3, -.9, -1.4, -1.4)[i % 6] if i < (len(path) - 1) * 6 else bias for i in range(len(fs))], orient=True, vary=.6)
    taper = lambda w0, w1=.0015, k=.55: (lambda t: w0 * (.55 + .45 * min(1, t / .2)) if t < k else lerp(w0, w1, ((t - k) / (1 - k)) ** 1.5))
    m = P.mark()
    # moustache and beard wedges
    hl([(.001, -.128, 1.746), (.016, -.130, 1.741), (.034, -.122, 1.732), (.049, -.110, 1.715), (.056, -.101, 1.694)], [(0, -1, .2), (.1, -1, .2), (.3, -1, .1), (.6, -1, 0), (.7, -1, 0)], taper(.0115, .004, .6), .013, bias=.5)
    for (x0, z0), (x1, y1, z1), w in (((.012, 1.690), (.006, -.152, 1.594), .016), ((.032, 1.692), (.022, -.140, 1.618), .015), ((.052, 1.722), (.036, -.130, 1.634), .015), ((.066, 1.742), (.051, -.114, 1.650), .015), ((.078, 1.750), (.067, -.089, 1.665), .015), ((.088, 1.765), (.082, -.058, 1.678), .015), ((.094, 1.80), (.098, -.022, 1.680), .015)):
        d = math.degrees(math.asin(sp(min(.999, x0 / interp(HR, z0)[0]), 1 / .86))); a = H(d, z0, .010); b = V((x1, y1, z1)); nn = V((a.x * 1.1, a.y - .02, 0)).normalized()
        hl([a.lerp(b, t) + nn * .009 * math.sin(math.pi * min(1, t * 1.05)) for t in (0, .35, .7, 1)], [nn] * 4, taper(w), .008, bias=.1)
    P.mirror(*m)
    # -- scalp under the locks
    dg = list(range(0, 360, 15)); rr = []
    def low(d): d = abs(adiff(d, 0)); return hairline(d) if d < 80 else interp([(80, 1.83), (100, 1.825), (112, 1.78), (125, 1.73), (140, 1.70), (180, 1.68)], d)[0]
    for u in (0, .25, .5, .75, .92):
        r = []
        for d in dg:
            z = lerp(low(d), 1.962, u); q = math.radians(d); k = math.sqrt(max(.02, 1 - ((max(z, C.z) - C.z) / AX.z) ** 2)); r.append(V((AX.x * k * math.sin(q), C.y - AX.y * k * math.cos(q), z)))
            if u == 0 and abs(adiff(d, 0)) < 85: r[-1] = H(d, z, .002)
        rr.append(r)
    vs, fs = loft(rr, True, False, True); P.add(vs, fs, "hair", "head", bias=-.6, center=C)
    # -- locks swept back over the skull
    def swept(p0, p1, w, th=.013, n=8, off0=.004, bias=0, ridge=.35):
        pts = []; ns = []
        for i in range(n + 1):
            t = i / n; p, nn = shell(V(p0).lerp(V(p1), t) + V((0, 0, .06 * math.sin(math.pi * t))), .004 + (.002 if i % 2 else 0) + off0 * math.sin(math.pi * min(1, t * 1.6)))
            pts.append(p); ns.append(nn)
        pts[0] = V(p0); hl(pts, ns, lambda t: w * (.62 + .38 * math.sin(math.pi * min(.5, t * 1.4)) + .25 * t), th, bias=bias, ridge=ridge)
    for x, w in ((0, .024), (.030, .025), (-.030, .025), (.060, .024), (-.060, .024)):
        d = math.degrees(math.asin(sp(x / .092, 1 / .86))); z = hairline(d); p0 = H(d, z - .003, .006); swept(p0, (x * 1.35, .165, 1.80), w, .0125, 8, .006, bias=.4 if abs(x) < .03 else 0, ridge=.35 if x >= 0 else -.35)
    for s in (1, -1):
        for d, z, z1, x1, w in ((54, 1.890, 1.825, .095, .021), (65, 1.868, 1.795, .100, .020), (76, 1.844, 1.762, .104, .019)):
            p0 = H(d * s, z, .004); pts = []; ns = []
            for i in range(9):
                t = i / 8; a = math.radians(lerp(d, 158, t)); zz = lerp(z, z1 + .012, t) + .012 * math.sin(math.pi * t); p, nn = shell((C.x + math.sin(a) * s * .1, C.y - math.cos(a) * .13, zz + (zz - C.z) * .0), .010 + (.002 if i % 2 else 0)); p.z = zz; pts.append(p); ns.append(nn)
            pts[0] = p0; hl(pts, ns, taper(w, .010, .8), .014, bias=-.2)
    # -- long hair falling on the back and shoulders, kept clear of the vest
    def clear(p, mg=.014):
        for _ in range(3):
            loc, nn, _, _ = torso_bvh.find_nearest(p)
            if loc is None: break
            dd = (p - loc).dot(nn)
            if dd < mg and (p - loc).length < .12: p = p + nn * (mg - dd)
        return p
    def fall(pts, w, th=.017, bias=0, mg=.014, ridge=.35):
        L = [V(p) for p in pts]; dense = []
        for i in range(len(L) - 1):
            a, b = L[max(i - 1, 0)], L[min(i + 2, len(L) - 1)]
            for k in range(2):
                t = k / 2; p, q = L[i], L[i + 1]; dense.append(.5 * ((2 * p) + (q - a) * t + (2 * a - 5 * p + 4 * q - b) * t * t + (3 * p - a - 3 * q + b) * t ** 3))
        dense.append(L[-1]); dense = [clear(p, mg) if p.z < 1.77 else p for p in dense]
        ns = [V((p.x * 1.6, p.y - .02, .25)).normalized() for p in dense]; hl(dense, ns, taper(w, .0015, .62), th, w_hair, bias, ridge)
    # inner sheet so nothing shows between the locks
    rr = []
    for z, hw, yb, yf in ((1.86, .100, .140, .045), (1.80, .105, .150, .042), (1.75, .110, .165, .030), (1.70, .122, .185, .030), (1.65, .130, .208, .055), (1.615, .125, .222, .10)):
        r = []
        for i in range(13): q = math.pi * i / 12; r.append(clear(V((-hw * math.cos(q), yf + (yb - yf) * math.sin(q) ** .7, z - (.012 if i % 2 else 0))), .008))
        rr.append(r)
    inner = [[p + V((-p.x * .06, -.006, 0)) for p in r] for r in rr]; o = P.mark()
    vs, fs = loft(rr, False); P.add(vs, fs, "hair", w_hair, bias=-1.6, center=(0, .03, 1.7)); vs, fs = loft(inner, False); fs2 = fs; k0 = len(P.t); P.add(vs, fs2, "hair", w_hair, bias=-2.6, center=(0, .03, 1.7)); P.t[k0:] = [(a, c, b, r, s) for a, b, c, r, s in P.t[k0:]]
    for x, tx, tz, w, b in ((.033, .052, 1.548, .042, -.3), (-.036, -.046, 1.558, .042, 0), (0, .004, 1.520, .046, .6), (.066, .100, 1.572, .038, .3), (-.068, -.098, 1.580, .038, -.1)):
        yy = .165 * math.sqrt(max(.05, 1 - (x / .125) ** 2)); fall([(x, yy - .012, 1.835), (x * 1.08, yy + .004, 1.765), (lerp(x, tx, .5) * 1.05, yy + .022, 1.70), (lerp(x, tx, .85), yy + .045, 1.635), (tx, .235 - abs(tx) * .12, tz)], w, .020, b, .018, .3 if x >= 0 else -.3)
    for s in (1, -1):
        fall([(s * .101, .066, 1.830), (s * .111, .068, 1.765), (s * .124, .078, 1.710), (s * .142, .094, 1.660), (s * .158, .114, 1.608)], .030, .014, .2, .012)
        fall([(s * .098, .014, 1.800), (s * .106, .000, 1.755), (s * .114, -.035, 1.715), (s * .118, -.085, 1.680), (s * .118, -.130, 1.640), (s * .110, -.170, 1.575)], .021, .013, .1, .012)
        fall([(s * .098, .110, 1.79), (s * .108, .125, 1.74), (s * .122, .145, 1.69), (s * .138, .170, 1.63), (s * .150, .19, 1.582)], .029, .019, -.2, .016)
    for i, p in enumerate(P.v):       # head size against the body, as in the picture; then clear of the vest again
        q = V((p.x * 1.08, .02 + (p.y - .02) * 1.05, 1.60 + (p.z - 1.60) * 1.09 + .004))
        if q.z < 1.76 and abs(q.x) + max(0, q.y) > .10 and P.w[i].get("spine_05", 0) > 0:
            loc, nn, _, _ = torso_bvh.find_nearest(q); dd = (q - loc).dot(nn)
            if dd < .005 and (q - loc).length < .06: q = q + nn * (.005 - dd)
        P.v[i] = q
    return P
