"""Shapes shared by the parts: torso, arm, leg, waist, and the bone weights by position."""
from kit import *
SPINE = [("pelvis", 1.097), ("spine_01", 1.135), ("spine_02", 1.204), ("spine_03", 1.278), ("spine_04", 1.366),
         ("spine_05", 1.564), ("neck_01", 1.700), ("neck_02", 1.745), ("head", 1.80)]
def clean(d):
    d = {k: w for k, w in d.items() if w > .02}; s = sum(d.values()); return {k: w / s for k, w in d.items()}
def chain(z):
    if z <= SPINE[0][1]: return {"pelvis": 1.0}
    for (a, za), (b, zb) in zip(SPINE, SPINE[1:]):
        if z <= zb: t = (z - za) / (zb - za); return clean({a: 1 - t, b: t})
    return {"head": 1.0}
def w_torso(p):
    k = chain(min(p.z, 1.60)); c = sstep(.17, .34, abs(p.x)) * sstep(1.50, 1.66, p.z) * .6
    d = {b: w * (1 - c) for b, w in k.items()}
    if c > .02: d["clavicle_l" if p.x > 0 else "clavicle_r"] = c
    return clean(d)
def w_neck(p): return chain(p.z) if p.z > 1.66 else w_torso(p)

def sp(v, e): return math.copysign(abs(v) ** e, v)
# ---- torso
TR = [(1.06, .230, .188, .168), (1.15, .230, .190, .168), (1.23, .238, .200, .174), (1.31, .262, .218, .190), (1.39, .288, .234, .204),
      (1.46, .308, .246, .214), (1.54, .320, .236, .218), (1.61, .334, .196, .200)]
def torso(deg, z, off=0):
    hw, f, b = interp(TR, z); q = math.radians(deg); x = hw * sp(math.sin(q), .82); c = math.cos(q)
    y = -(f if c > 0 else b) * sp(c, .80) if c > 0 else b * abs(c) ** .80
    ax = abs(x)
    if c > 0:   # pecs over a crease, ribs, stomach
        y -= .016 * g(ax, .135, .085) * g(z, 1.49, .075); y += .012 * g(z, 1.395, .03) * g(ax, .13, .12)
        y += .012 * g(ax, 0, .03) * sstep(1.40, 1.5, z)
        y -= .008 * g(ax, .09, .07) * g(z, 1.29, .05)
    else:
        y += .014 * g(ax, .15, .075) * g(z, 1.55, .085); y -= .014 * g(ax, 0, .04) * sstep(1.2, 1.4, z)
        y += .008 * g(ax, .11, .07) * g(z, 1.26, .06)
    p = V((x, y, z)); return p + V((p.x, p.y, 0)).normalized() * off
COLLAR = [(0, 0, -.226, 1.572), (4, .037, -.198, 1.632), (12, .100, -.152, 1.666), (24, .126, -.100, 1.690), (45, .130, -.052, 1.708),
          (90, .122, .022, 1.724), (135, .095, .088, 1.730), (180, 0, .118, 1.732)]
def collar(deg):
    d = adiff(deg, 0); x, y, z = interp(COLLAR, abs(d)); return V((math.copysign(x, d) if x else 0, y, z))
def ridge(deg):      # top of the shoulders
    q = math.radians(deg); c = math.cos(q); return V((.340 * sp(math.sin(q), .62), -.128 * sp(c, .9) if c > 0 else .142 * abs(c) ** .9, 1.660 + .022 * abs(c)))
def yoke(deg): return ridge(deg).lerp(collar(deg), .52) + V((0, 0, .010))
# ---- arm (left)
S, E, W = V((.318, 0, 1.659)), V((.508, -.008, 1.390)), V((.650, -.204, 1.207))
AR = [(-.14, .012), (0, .055), (.12, .086), (.28, .106), (.45, .098), (.6, .094), (.75, .088), (.9, .076), (1.0, .073), (1.1, .075),
      (1.25, .081), (1.4, .079), (1.6, .067), (1.8, .055), (1.95, .050), (2.1, .047)]
def Rarm(t, a):
    r = interp(AR, t)[0]
    r += .017 * g(adiff(a, 95), 0, 65) * g(t, .22, .17) - .007 * g(adiff(a, 90), 0, 70) * g(t, .46, .06)
    r += .021 * g(adiff(a, 5), 0, 50) * g(t, .64, .14) + .015 * g(adiff(a, 180), 0, 55) * g(t, .55, .2)
    r += .009 * g(adiff(a, 60), 0, 50) * g(t, 1.2, .14)
    return r
arm = Limb([(-.2, S - (E - S) * .2 - V((0, 0, .085))), (0, S - V((0, 0, .022))), (1, E), (2, W), (2.3, W + (W - E) * .3)], Rarm)
def w_arm_t(t):
    f = sstep(.84, 1.16, t); h = sstep(1.90, 2.04, t); c = (1 - sstep(-.1, .12, t)) * .5
    return clean({"clavicle_l": c, "upperarm_l": (1 - f) * (1 - c), "lowerarm_l": f * (1 - h), "hand_l": h})
def along(a, b, p): return (p - a).dot(b - a) / (b - a).length_squared
# ---- leg (left)
HP, KN, AN = V((.136, 0, 1.067)), V((.163, -.001, .581)), V((.183, .040, .107))
LR = [(0, .126), (.2, .130), (.4, .125), (.6, .114), (.8, .102), (.92, .096), (1.0, .096), (1.08, .092), (1.2, .094), (1.35, .100),
      (1.5, .095), (1.7, .080), (1.85, .069), (2.0, .062), (2.1, .06)]
def Rleg(t, a):
    r = interp(LR, t)[0]
    r += .013 * g(adiff(a, 0), 0, 38) * g(t, .97, .07) + .010 * g(adiff(a, 40), 0, 40) * g(t, .62, .18) + .010 * g(adiff(a, 310), 0, 35) * g(t, .74, .12)
    r += .017 * g(adiff(a, 180), 0, 60) * g(t, 1.32, .22) - .006 * g(adiff(a, 180), 0, 50) * g(t, 1.0, .1)
    return r
leg = Limb([(-.2, HP + V((-.004, 0, .09))), (0, HP), (1, KN), (2, AN), (2.3, AN + (AN - KN) * .3)], Rleg)
def w_leg_t(t):
    c = sstep(.86, 1.14, t); f = sstep(1.90, 2.06, t); return clean({"thigh_l": 1 - c, "calf_l": c * (1 - f), "foot_l": f})
# ---- waist and skirt
KR = [(.48, .350, .295, .282), (.64, .335, .279, .267), (.78, .314, .260, .249), (.95, .278, .236, .220), (1.05, .258, .220, .200), (1.12, .250, .212, .190), (1.24, .252, .214, .190)]
def waist(deg, z, off=0):
    a, f, b = interp(KR, z); q = math.radians(deg); c = math.cos(q)
    return V(((a + off) * sp(math.sin(q), .92), -(f + off) * sp(c, .9) if c > 0 else (b + off) * abs(c) ** .9, z))
def n_out(p): return V((p.x, p.y * 1.4, 0)).normalized()
def w_skirt(p):
    k = sstep(1.03, .66, p.z) * .86 if p.z < 1.03 else 0
    s = sstep(-.17, .17, p.x)
    if k <= .02: return chain(p.z) if p.z > 1.12 else {"pelvis": 1.0}
    return clean({"pelvis": 1 - k, "thigh_l": k * s, "thigh_r": k * (1 - s)})
