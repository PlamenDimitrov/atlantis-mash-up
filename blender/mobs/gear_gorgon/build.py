"""Gear Gorgon: a pale snake woman in bronze armour, snakes for hair, a coiled tail and a big crossbow."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

SK, SK_D, SK_L = "#a9b0b2", "#565f68", "#e4eae8"
BZ, BZ_D, BZ_L = "#a5703a", "#43281a", "#f0c17c"
SC, SC_D, SC_L = "#9a6a3c", "#4a2c1c", "#d8a868"
GR = "#46f08c"
C = right(HAND)
F = unit((-.46, -.72, -.52))                      # the crossbow points forward and down
SLIM = [(128, -1, 18, 14, 14), (140, -1, 19.5, 15, 15), (152, -2, 15, 11.5, 11), (164, -2, 16.5, 12.5, 11.5), (175, -2, 21.5, 17, 13), (184, -2, 24, 20.5, 14), (195, 0, 24, 14, 14), (206, 2, 16, 9.5, 11), (214, 2, 7.8, 6.8, 7.8), (229, 0, 6.8, 6.2, 7.2)]
# The tail as one line: down in front, round behind, the tip raised.
WAY = [(0, -1, 142), (0, -4, 124), (0, -10, 100), (0, -16, 74), (3, -18, 48), (11, -9, 26), (26, 4, 15.5), (43, 24, 13.5), (44, 50, 12.5), (22, 68, 11.5), (-10, 68, 10.5), (-38, 54, 9.4), (-52, 30, 8.4), (-60, 8, 10), (-70, -4, 22), (-74, 2, 38), (-66, 9, 48)]
WIDE = [19, 21, 21, 19.5, 19, 18, 16.5, 15, 13.6, 12.4, 11.2, 10, 8.6, 7, 5, 3, .3]
LINE = curve([(*p, r) for p, r in zip(WAY, WIDE)], 27)
CUT = [0, 3, 6, 9, 12.5, 17, 26]                 # where the six tail bones start and end on LINE
AT = [LINE[int(i)][:3] for i in CUT]
JOINTS = [("tail_%02d" % (i + 1), "pelvis" if i == 0 else "tail_%02d" % i, AT[i], AT[i + 1]) for i in range(6)]


def tail_bone(i):
    if i < 1:
        return {"pelvis": .75, "tail_01": .25}
    k = max(j for j in range(6) if CUT[j] <= i)
    t = (i - CUT[k]) / (CUT[k + 1] - CUT[k])
    a, b = "tail_%02d" % (k + 1), "tail_%02d" % min(6, k + 2)
    p = "pelvis" if k == 0 else "tail_%02d" % k
    return {a: 1.} if a == b and t > .25 or .25 <= t <= .75 else {a: .5 + 2 * t, p: .5 - 2 * t} if t < .25 else {a: 1.5 - 2 * t + .0, b: 2 * t - .5}


def shape(m):
    torso(m, 1, 1, SLIM, chest=1.02, big=1.35)
    arms(m, .84, fore=1.2)
    fists(m, .95, side="r")
    open_hand(m, 1.05, "l", 7)
    m.limb("tail", [(*p[:3], p[3], p[3] * .92, tail_bone(i)) for i, p in enumerate(LINE)], 12, fn=5, fr=[0, 4, 7, 9, 11, 13, 16, 19, 22, 26], big=1.15, size=(120, 420))
    human_head(m, .98, 14, dz=-5)
    m.limb("hair", [(0, 1, 266, 5, 5, "head"), (0, 0, 259, 12, 11.5, "head", dict(bb=13)), (0, 2, 248, 14.4, 10, "head", dict(bb=16)), (0, 5, 234, 14, 7, "head", dict(bb=15)), (0, 9, 214, 12, 5, {"head": .4, "neck_01": .3, "spine_05": .3}, dict(bb=10)), (0, 12, 196, 6, 3, "spine_05", dict(bb=6))],
           12, plane=(0, 0, -1), arc=(52, 308), caps=(1, 2), big=1.3, fn=5, fr=[0, 2, 5], jag=6)
    # Snakes: (root, bends, head), mirrored.
    S = [((6, -5, 259), (11, -9, 274), (22, -8, 283), (31, -13, 280)), ((11, 0, 255), (24, 0, 265), (33, 2, 260), (43, -6, 266)), ((12, 2, 247), (25, 3, 247), (32, 2, 238), (44, -6, 243)), ((12, 4, 239), (22, 6, 232), (33, 4, 224), (43, -5, 228)),
         ((5, 8, 262), (10, 17, 276), (18, 25, 280), (22, 31, 273)), ((10, 12, 250), (18, 25, 254), (27, 32, 246), (31, 40, 250)), ((8, 14, 238), (14, 27, 232), (22, 32, 222), (20, 40, 217))]
    for i, s in enumerate(S):
        p = curve(s, 7)
        r = [3.6, 3.5, 3.3, 3.1, 2.9, 2.7, 2.6]
        d = unit(np.array(p[-1]) - p[-2])
        e = np.array(p[-1])
        st = [(*q, a, a, "head") for q, a in zip(p, r)] + [(*(e + d * 3), 4.4, 3.2, "head"), (*(e + d * 7), 3.6, 2.6, "head"), (*(e + d * 11), 1.6, 1.4, "head")]
        m.limb("snake", st, 6, up=(0, 0, 1) if abs(d[2]) < .8 else (0, 1, 0), mirror=True, caps=(None, .6), size=(22, 80), fn=3, fr=[0, 3, 7, 9], skip=i in (4, 6))
    m.horn("lock", curve([(0, -6, 260, 3.6), (0, -12, 274, 3.2), (3, -8, 285, 2.6), (8, -12, 290, .4)], 6), on("head"), n=5, mirror=False, size=(18, 40), skip=True)
    shoulder(m, c=(30, 3, 204), d=(.66, -.05, .75), rx=15, ry=16, high=10, n=10, lip=6)
    m.dish("plate", (36.5, 3, 193), (.88, -.05, .45), 9.5, 13, 4, on("upperarm_l"), n=8, rings=(0, 1), lip=4, up=(0, -1, 0), mirror=True, skip=True)
    for s in (1, -1):
        w = {"pelvis": .85, "tail_01": .15}
        m.limb("hip", [(15 * s, -5, 148, 13, 5, w), (20 * s, -6, 132, 17, 7, w), (24 * s, -8, 112, 16, 6, w), (24 * s, -9, 98, 5, 3, w)], 6, up=(s, -.35, 0), size=(40, 46), plane=(0, 0, -1), e=.8, fr=[0, 3], fn=4)
    m.limb("belt", [(0, -1, 150, 17.6, 13.6, None), (0, -1, 143, 21, 16.6, None)], 12, W=lambda *a: {"pelvis": 1.}, plane=(0, 0, -1), caps=(-1, -1), size=(90, 12), skip=True)
    m.dish("buckle", (0, -18.6, 145), (0, -1, -.1), 7, 7, 3, on("pelvis"), n=8, rings=(0, .6, 1), lip=2, skip=True, big=1.6)
    for a, l in ((0, 17), (8, 13), (16, 9)):                       # blades on the bracers
        b = np.array((62 - a * .45, -11 + a * .55, 158 + a * .5))
        m.horn("nail", [(*b, 3), (*(b + np.array((.62, .3, .72)) * l), .3)], on("lowerarm_l"), n=4, size=(14, 18), skip=True)
    # Crossbow.
    R_ = "hand_r"
    X = unit(np.cross(F, (0, 0, 1)))
    U = np.cross(X, F)
    f = lambda a, x=0, u=0: C + F * a * 1.25 + X * x * 1.3 + U * u
    m.limb("stock", [(*f(-30, 0, -3), 3.4, 6, R_), (*f(-12, 0, 0), 3.4, 4, R_), (*f(6, 0, 3), 4.6, 5, R_), (*f(40, 0, 4), 4.2, 4.4, R_), (*f(58, 0, 4), 3.4, 3.4, R_)], 6, up=U, caps=(1, 1), size=(34, 110), e=.6, fn=4, fr=[0, 4])
    m.limb("box", [(*f(16, 0, -2), 4.4, 5, R_), (*f(16, 0, -13), 4.4, 5, R_)], 4, up=F, caps=(0, 0), size=(24, 18), e=.5, skip=True)
    for s in (1, -1):
        p = curve([(*f(50, 0, 4), 3.4), (*f(57, 16 * s, 4), 3), (*f(50, 32 * s, 4), 2.6), (*f(38, 40 * s, 4), 2), (*f(41, 46 * s, 4), 1.4)], 8)
        m.limb("bow", [(*q[:3], q[3] * .9, q[3], R_) for q in p], 5, up=U, fn=3, fr=[0, 3, 7], size=(18, 64), caps=(None, .5))
        m.limb("string", [(*f(38, 40 * s, 4), .55, .55, R_), (*f(6, 0, 8.4), .55, .55, R_)], 3, up=U, size=(4, 30), skip=True)
    m.limb("bolt", [(*f(8, 0, 8.6), 1.1, 1.1, R_), (*f(62, 0, 8.6), 1.1, 1.1, R_)], 4, up=U, size=(8, 40), skip=True)
    m.crystal("tip", f(60, 0, 8.6), f(80, 0, 8.6), 4.2, on(R_), n=4, mid=.3, skip=True)


def skin(q):
    tone(q, SK, SK_D, SK_L, 1, 10, .8)


def bronze(q, seed=1):
    metal(q, BZ, BZ_D, BZ_L, seed)


def torso_p(q):
    skin(q)
    x, z, f = np.abs(q.x), q.z, q.N[:, 1] < .1
    brush(q, [(0, -14, 168), (0, -14, 154)], .8, SK_D, .8, side="f")
    brush(q, [(8, -13, 170), (7, -13, 156)], .9, SK_D, .6, side="f")
    dot(q, (0, -14, 157), 1.2, SK_D)
    top, low = 194 - .012 * x * x + 3 * step(5, 0, x) * -1, 172 - 3 * np.cos(x / 6.5)
    k = step(-.4, .4, top - z) * step(-.4, .4, z - low)               # one closed breastplate
    c, g = q.C.copy(), None
    bronze(q, 3)
    muscles(q, BZ_D, BZ_L, .6, belly=False)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    edge(q, np.where(z > 183, z - top, 99), 1.4, "#d3934c", "#ffe3ac")
    edge(q, np.where(z < 183, z - low, 99), 1.4, "#d3934c", "#ffe3ac")
    edge(q, np.where((z > 172) & (z < 194), q.x, 99), 1.2, "#d3934c", "#ffe3ac")
    b = step(-.1, .2, q.N[:, 1]) * np.where((z > 172) & (z < 194), 1, 0)
    r = np.hypot(x, z - 184)
    q.mix(INK, b * step(7.4, 6.6, r)), q.mix("#d3934c", b * step(6.4, 5.6, r)), q.mix(BZ_D, b * step(3, 2.2, r))
    for s in ([(4, -8, 209), (7, -8, 218)], [(12, -8, 204), (20, -6, 202)]):
        brush(q, s, .8, SK_D, .7)


def arm_p(q):
    skin(q)
    limb_lines(q, SK_D, SK_L, .5)
    k = step(.59, .60, q.T)
    c = q.C.copy()
    bronze(q, 4)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    j = step(.51, .52, q.T) * step(.60, .59, q.T)
    q.mix("#3a4046", j), q.mix("#8b959b", j * step(.2, .4, np.abs(q.T * 34 % 1 - .5)))
    for t in (.61, .8, .96):
        edge(q, (q.T - t) * 80, 1.2, "#d3934c", "#ffe3ac")


def scales(q):
    """Big snake scales, a pale banded belly in front."""
    tone(q, SC, SC_D, SC_L, 6, 14, .6)
    n, l = 14, 46
    v = q.T * l
    row = np.floor(v)
    u = (q.S * n + .5 * (row % 2)) % 1 - .5
    w = v - row
    d = np.abs(u) * 1.0 + np.abs(w - .5) * .9
    q.mix(SC_D, .85 * step(.40, .5, d))
    q.mix(SC_L, .55 * step(.34, .1, d + .25 * (w - .5)))
    s = np.abs(q.S - .5)
    b = step(.155, .145, s)
    q.mix("#d9b57a", b)
    k = (q.T * 38 + 5 * s) % 1
    q.mix("#7a4f2c", .9 * b * step(.16, .05, k))
    q.mix("#f7dfaa", .6 * b * step(.16, .3, k) * step(.6, .35, k))
    q.mix(SC_D, .9 * step(.012, .005, np.abs(s - .152)))
    q.mix(SC_D, .4 * step(.55, .75, noise(q.P, 12, 9)) * (1 - b))


def head_p(q):
    skin(q)
    h = 250.5 + .035 * q.x ** 2 * -1 + .8 * np.sin(q.x * 2.6)              # hair line with small coils
    k = step(-.5, .5, q.z - h)
    q.mix("#7d5430", k)
    q.mix("#2f1c12", .9 * k * step(.3, .45, np.abs((q.x / 3.4 + .25 * np.sin(q.z * .8)) % 1 - .5)))
    q.mix("#d3a060", .6 * k * step(.2, .05, np.abs((q.x / 3.4 + .25 * np.sin(q.z * .8)) % 1 - .5)))
    q.mix(SK_D, .7 * step(1.6, .4, np.abs(q.z - h + .6)))
    dot(q, (4.8, -14.5, 241), 6, "#4f9a78", .55, stretch=(1.4, 1.2, .8), soft=3.)
    human_face(q, SK_D, SK_L, GR, 1., "#7a2f3a", r=2.)
    brush(q, [(7, -13, 238), (8, -12, 230)], .6, "#5fae88", .8)


def snake_p(q):
    tone(q, "#9a6a3a", "#4a2c1a", "#deb070", 7, 8, .6)
    k = q.T * 20 % 1
    q.mix("#4a2c1a", .6 * step(.3, .45, np.abs(k - .5)) * step(.72, .7, q.T) * step(.12, .2, np.abs(q.S - .5)))
    q.mix("#e6c48a", .6 * step(.36, .44, np.abs(q.S - .5)))
    d = np.hypot((np.abs(q.S - .5) - .16) * 22, (q.T - .84) * 80)
    q.mix(INK, step(2.5, 2., d)), glow(q, step(1.8, 1.2, d), GR, "#eafff0")


def hair_p(q):
    q.base("#7d5430")
    s = (q.S * 13 + .5 * np.sin(q.T * 9 + q.S * 20)) % 1
    q.mix("#2f1c12", .95 * step(.34, .47, np.abs(s - .5)))
    q.mix("#d3a060", .7 * step(.25, .05, np.abs(s - .42)))
    q.mix("#4a2c1a", .5 * step(.25, .4, np.abs(q.T * 22 % 1 - .5)))


def plate_p(q):
    bronze(q, 7)
    r = np.hypot(q.S - .5, q.T - .5) * 32
    edge(q, r - 13.6, 1.4, "#d3934c", "#ffe3ac")
    edge(q, r - 6, 1., "#d3934c", "#ffe3ac")


def hip_p(q):
    metal(q, "#2c6a68", "#12323a", "#7fc4b4", 8, "#7a6a4c", .25)
    s, t = np.abs(q.S - .5), q.T
    edge(q, (s - .235 + .12 * step(.7, 1, t)) * 46, 1.7, "#d3934c", "#ffe3ac")
    edge(q, (t - .1) * 46, 1.7, "#d3934c", "#ffe3ac")
    edge(q, (t - .93 + s * .5) * 46, 1.7, "#d3934c", "#ffe3ac")


brz = lambda q: bronze(q, 9)
PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (tone(q, "#7f8684", "#3a4046", "#ccd4d0", 5),), thumb=skin, finger=lambda q: (tone(q, "#7f8684", "#3a4046", "#ccd4d0", 5), q.mix("#2a2c30", step(.75, .85, q.T)), mace_rings(q, (.35, .6), .03)), tail=scales, head=head_p, nose=skin,
             hair=hair_p, snake=snake_p, lock=lambda q: tone(q, "#9a6a3a", "#4a2c1a", "#deb070", 7), pauldron=plate_p, plate=plate_p, buckle=lambda q: (plate_p(q), q.mix("#2c8a80", step(.14, .11, np.hypot(q.S - .5, q.T - .5)))), hip=hip_p, belt=lambda q: (brz(q), rivets(q, q.S * 90, (q.T - .5) * 12, 9, 1.2, "#ffe3ac")),
             nail=lambda q: bone(q, "#c9a26a", "#4a2c1a", "#ffeec4"), stock=lambda q: (wood(q, "#8a5a34"), mace_rings(q, (.35, .62, .85), .016, "#d3934c")), box=brz, bow=lambda q: (brz(q), mace_rings(q, (.2, .6), .02)), string=lambda q: q.base("#d8d2c0"), bolt=lambda q: q.base("#7a5638"), tip=lambda q: crystal(q, "#6fe0d8", "#2a8f98", "#f0ffff", .7))
build("gear_gorgon", "gorgon", 300, (5000, 600), shape, PAINT, JOINTS, apart=("stock", "bow", "string", "bolt", "tip", "box"))
