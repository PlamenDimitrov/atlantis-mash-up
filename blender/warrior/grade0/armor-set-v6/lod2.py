"""LOD2, built by hand from the big shapes only."""
from body import *
from head import H, HR
def ring(fn, n, ph=0): return [fn(ph + 360 * j / n) for j in range(n)]
def armor2():
    P = Part("armor_lod2"); dg = [0, 40, 75, 105, 140, 180, 220, 255, 285, 320]
    rr = [[torso(d, z, .004) for d in dg] for z in (1.075, 1.235, 1.47)] + [[ridge(d) for d in dg]] + [[collar(d) + (V((0, .02, .06)) if d == 0 else V()) for d in dg]]
    vs, fs = loft(rr); P.add(vs, fs, "leather", w_torso, vary=.6, center=(0, 0, 1.3))
    k = [0, 90, 180, 270]; rr = [[V((.115 * math.sin(math.radians(d)), .035 - .11 * math.cos(math.radians(d)) - (.06 if d == 0 and z < 1.7 else 0), z - (.10 if d == 0 and z < 1.7 else 0))) for d in k] for z in (1.69, 1.77)]
    vs, fs = loft(rr); P.add(vs, fs, "skin", w_neck, bias=-.5, vary=.3)
    m = P.mark(); ts = [-.02, .25, .62, 1.18]; vs, fs = loft([ring(lambda a: arm.P(t, a, .004 if t < 1 else -.004), 5, 18) for t in ts], True, True); P.add(vs, fs, "skin", [w_arm_t(t) for t in ts for _ in range(5)] + [w_arm_t(0)], vary=.5)
    F = [(-40, .05), (45, .10), (105, .11), (150, .08), (220, .04)]; vs = []
    for ph, L in F:
        q = math.radians(ph); a = V((.325, -.155 * math.cos(q), 1.540 + .165 * math.sin(q))); vs += [a, a + V((L, -.022 * math.cos(q), .02 * math.sin(q) - L * .32))]
    P.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], "cloth", w_torso, bias=.4, vary=.3, center=(.33, 0, 1.45)); P.mirror(*m)
    b = [[(lambda p: V((-p.x, p.y, p.z)))(q) for q in ring(lambda a: arm.P(t, a, .016), 5, 18)] for t in (.46, .60)]
    vs, fs = loft(b); P.add(vs, fs, "cloth", "upperarm_r", bias=-1, vary=.2); return P
def gloves2():
    P = Part("gloves_lod2"); m = P.mark(); ts = [(1.13, .022), (1.88, .016)]
    vs, fs = loft([ring(lambda a: arm.P(t, a, o), 4, 45) for t, o in ts]); vs = [arm.c(t) + (V(v) - arm.c(t)) * 1.10 for (t, o), v in zip([x for x in ts for _ in range(4)], vs)]
    P.add(vs, fs, "leather", [w_arm_t(min(1.88, t)) for t, _ in ts for _ in range(4)], vary=.5)
    d = ((W - E).normalized() + V((-.10, .05, -.18))).normalized(); n = V((-1, 0, -.12)); n = (n - d * n.dot(d)).normalized(); a = n.cross(d); a = a if a.z > 0 else -a
    rr = [[W + d * s + a * wa * x + n * (o + wn * y) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for s, wa, wn, o in ((-.10, .050, .046, 0), (.09, .078, .042, .006), (.165, .05, .02, .055))]
    vs, fs = loft(rr); P.add(vs, fs[:4] + fs[4:] , "skin", "hand_l", vary=.5); P.mirror(*m); return P
def boots2():
    P = Part("boots_lod2"); m = P.mark(); ts = [(1.16, .036), (1.42, .024), (1.97, .024)]
    vs, fs = loft([ring(lambda a: leg.P(t, a, o + .006), 5, 0) for t, o in ts]); P.add(vs, fs, ["cloth"] * 10, [w_leg_t(min(1.94, t)) for t, _ in ts for _ in range(5)], vary=.6, center=leg.c(1.5))
    T = [(.128, .13, .02), (.262, .13, .02), (.290, -.12, 0), (.185, -.215, 0), (.110, -.13, 0)]; vs = [V((x, y, 0)) for x, y, _ in T] + [V((.183 + (x - .183) * .86, y * .93, .15 if y > 0 else .055)) for x, y, _ in T]
    P.add(vs, [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], ["strap"] * 5, "foot_l", vary=.3); P.add([vs[i] for i in range(5, 10)], [tuple(range(5))], "skin", "foot_l", center=(.18, 0, 0)); P.mirror(*m); return P
def pants2():
    P = Part("pants_lod2"); dg = [0, 45, 90, 135, 180, 225, 270, 315]
    vs, fs = loft([[waist(d, z, o) for d in dg] for z, o in ((1.205, .02), (1.04, .03))]); P.add(vs, fs, "strap", w_skirt, bias=-.4, vary=.4, center=(0, 0, 1.1))
    lo = {0: .55, 180: .60}; vs, fs = loft([[waist(d, 1.04, .03) for d in dg], [waist(d, .75, .028) for d in dg]]); P.add(vs, fs, "leather", w_skirt, vary=.6, center=(0, 0, .9))
    vs, fs = loft([[waist(d, .75, .026) for d in dg], [waist(d, lo.get(d, .635), .01) for d in dg]]); P.add(vs, fs, "cloth", w_skirt, vary=.5, center=(0, 0, .7))
    m = P.mark(); vs, fs = loft([ring(lambda a: leg.P(t, a, .008), 5, 0) for t in (.62, 1.36)]); P.add(vs, fs, "skin", [w_leg_t(t) for t in (.62, 1.36) for _ in range(5)], vary=.4); P.mirror(*m); return P
def head2():
    P = Part("head_lod2"); xs = [-80, -38, 0, 38, 80]
    vs, fs = loft([[H(d, z, .003) for d in xs] for z in (1.70, 1.752, 1.80, 1.822, 1.905)], False)
    P.add(vs, fs, ["hair"] * 4 + ["skin"] * 12, "head", vary=.4, bias=[0] * 8 + [-.9] * 4 + [.5] * 4, center=(0, .05, 1.79))
    m = P.mark(); e = lambda x, z: V((x, H(math.degrees(math.asin(sp(x / .096, 1 / .86))), z).y - .012, z)); P.add([e(.022, 1.798), e(.066, 1.800), e(.062, 1.789), e(.026, 1.788)], [(0, 1, 2, 3)], "eye!", "head", bias=3, center=(.04, 0, 1.79)); P.add([e(.010, 1.808), e(.055, 1.836), e(.082, 1.820), e(.045, 1.814)], [(0, 1, 2, 3)], "hair", "head", bias=-1.2, center=(.04, 0, 1.79), vary=.2); P.mirror(*m)
    P.add([(0, -.130, 1.825), (.026, -.112, 1.752), (-.026, -.112, 1.752), (0, -.163, 1.760)], [(0, 1, 3), (0, 3, 2), (3, 1, 2)], "skin", "head", bias=.6, center=(0, -.10, 1.77), vary=.3)
    B = [(-.108, .02, 1.80), (-.072, -.112, 1.748), (0, -.142, 1.742), (.072, -.112, 1.748), (.108, .02, 1.80), (-.104, .02, 1.70), (-.062, -.115, 1.645), (0, -.146, 1.600), (.062, -.115, 1.645), (.104, .02, 1.70), (0, .0, 1.67)]
    P.add(B, [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (5, 6, 10), (6, 7, 10), (7, 8, 10), (8, 9, 10)], "hair", "head", center=(0, .03, 1.72), vary=.5)
    for s in (1, -1): P.add([(s * .106, .01, 1.80), (s * .102, .01, 1.69), (s * .10, .13, 1.67), (s * .11, .13, 1.80)], [(0, 1, 2, 3)], "hair", "head", bias=-1.5, center=(0, .05, 1.75), vary=.2)
    dg = [0, 45, 90, 135, 180, 225, 270, 315]; zl = {0: 1.888, 45: 1.895, 90: 1.80, 315: 1.895, 270: 1.80, 135: 1.76, 225: 1.76, 180: 1.76}
    r0 = [H(d, zl[d], .012) if d in (0, 45, 315) else V((.124 * math.sin(math.radians(d)), .02 - .158 * math.cos(math.radians(d)), zl[d])) for d in dg]; r1 = [V((.100 * math.sin(math.radians(d)), .018 - .125 * math.cos(math.radians(d)), 1.925 if d not in (0,) else 1.93)) for d in dg]
    vs, fs = loft([r0, r1], True, False, True); vs[-1] = V((0, .02, 1.977)); P.add(vs, fs, "hair", "head", vary=.6, center=(0, .02, 1.83))
    a = [(-.120, -.02, 1.80), (-.124, .03, 1.80), (-.088, .13, 1.77), (0, .178, 1.77), (.088, .13, 1.77), (.124, .03, 1.80), (.120, -.02, 1.80)]; b = [(-.120, -.200, 1.590), (-.172, .05, 1.735), (-.130, .235, 1.60), (0, .255, 1.525), (.130, .235, 1.60), (.172, .05, 1.735), (.120, -.200, 1.590)]
    vs, fs = loft([a, b], False); k0 = len(P.t); P.add(vs, fs, "hair", w_hair2, vary=.6, center=(0, .02, 1.7)); nv = len(P.v) - 14; P.v += [V(p) for p in P.v[nv:]]; P.w += [dict(w) for w in P.w[nv:]]; P.t += [(x + 14, z + 14, y + 14, r, max(0, s - 2)) for x, y, z, r, s in P.t[k0:]]      # own vertices: importers drop faces that share all three
    P.v = [V((p.x * 1.08, .02 + (p.y - .02) * 1.05, 1.60 + (p.z - 1.60) * 1.09 + .004)) for p in P.v]; return P
from head import w_hair as w_hair2
