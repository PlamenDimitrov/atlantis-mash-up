"""The Other Hero: a dark mirror of our own heroes: closed helmet, torn blue cape, gears growing from one shoulder, a cracked sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

AR = ("#5b687c", "#1b212d", "#b9c9dd")
CA = ("#2f569c", "#10203f", "#82a9ea")
L = Look(metal=AR, skin=AR, trim=("#b88f4c", "#ffe3a4"), leather=BROWN_, crack=0, eye=TEAL)
D = unit((-.68, -.52, .20))
N = unit(np.array((.2, -.5, .84)) - D * np.array((.2, -.5, .84)).dot(D))


def shape(m):
    torso(m, 1.12, 1.1, BIG, n=18, add=1)
    arms(m, 1.34, 11, fore=1.14)
    fists(m, 1.5)
    legs(m, 1.30, 11, low=1.14)
    feet(m, 1.46)
    # Closed helmet with a visor that comes to an edge.
    f = lambda h: 222 + (h - 222) * 1.12
    H = [(221, 10, 13, 11, 2.5), (231, 12.4, 15.6, 13, 3.4), (240, 13.6, 16.4, 15, 3.4), (241.5, 13.6, 14.6, 15, 2.6), (250, 13.6, 14.4, 15.4, 2), (259, 11.6, 12, 14, 1), (265, 7, 7.4, 9, 0)]
    m.limb("helm", [(0, -3, f(h), a * 1.12, b * 1.12, "head", dict(bb=c * 1.12, ridge=g)) for h, a, b, c, g in H], 16, plane=(0, 0, 1), caps=(None, 3), big=2.2, fn=8, fr=[0, 2, 4, 6])
    m.limb("ridge", [(0, y, z, 2, h, "head") for y, z, h in ((-18, 257, 3), (-9, 269, 4), (3, 272, 4.4), (14, 264, 4), (17, 252, 3))], 5, up=(0, 0, 1), caps=(1, 1), size=(16, 60), skip=True)
    m.dish("ear", (15.2, -1, 243), (1, -.12, 0), 6, 6.6, 3, on("head"), n=8, rings=(0, 1), lip=2, mirror=True, skip=True, size=(20, 20))
    fur_collar(m, 1.18, 1.14, 196, 9, 14, "scarf", 6)
    m.limb("neck", [(0, 0, 212, 17, 16, None, dict(bb=16)), (0, -.5, 226, 15.4, 16, None, dict(bb=15))], 11, W=torso_w, plane=(0, 0, 1), size=(90, 18), skip=True)
    cape(m, 1.08, 34, 30, n=14)
    # Right shoulder: plates. Left shoulder: gears that grow out of it.
    roman_shoulders(m, 1.5, c=(40, 3, 205), mirror=False, side=-1)
    shoulder(m, "pauldron", c=(38, 3, 203), d=(.62, -.05, .78), rx=22, ry=23, high=11, n=11, lip=8, mirror=False, side=1)
    w = "clavicle_l"
    gear(m, "cog", (44, -4, 218), (.35, -.55, .76), 25, on(w), 12, 4, 7, back=True, big=1.4, fine=True, fn=8)
    gear(m, "cog2", (58, 10, 206), (.85, -.30, .42), 19, on(w), 10, 4, 6, back=True, skip=True, fine=True)
    gear(m, "cog", (30, 16, 226), (-.1, -.55, .83), 15, on(w), 9, 3, 6, back=True, skip=True, fine=True)
    m.dish("knee", (17.8, -17, 73), (.1, -1, .15), 12, 15, 7, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    skirt(m, [(149, -2, 28, 23, 21), (118, -2, 35, 27, 26), (70, -2, 40, 31, 33)], 14, jag=22, fn=6, fr=[0, 2])
    for s in (1, -1):
        w = {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}
        m.limb("tasset", [(27 * s, -8, 148, 14, 4.4, "pelvis"), (35 * s, -8, 126, 17.5, 6, w), (39 * s, -9, 100, 13, 5, w)], 7, up=(s, -.4, 0), size=(44, 54), plane=(0, 0, -1), e=.75, caps=(None, 0), fr=[0, 2], fn=4)
    belt(m, 1.1, 1.14, True, 150, 13)
    # The cracked sword.
    X = unit(np.cross(D, N))
    r_ = "hand_r"
    pts = [(-10, 18), (-10.5, 48), (-7, 52), (-10.6, 58), (-11, 92), (-6.4, 97), (-10.6, 104), (-9.4, 138), (0, 166), (9.6, 136), (10.6, 84), (6.6, 78), (10.6, 72), (10.4, 40), (10, 18)]
    m.slab("blade", pts if not m.far else [(-10, 18), (-11, 92), (-9.4, 138), (0, 166), (9.6, 136), (10, 18)], C, X, D, 3.6, on(r_), mid=(0, 84), size=(64, 230), big=1.3)
    m.limb("hilt", [(*(C + D * t), r, r, r_) for t, r in ((-24, 5), (-18, 5.6), (-15, 3), (13, 3))], 7, caps=(2, None), size=(24, 50), fn=3, fr=[0, 3])
    m.limb("guard", [(*(C + D * (15 + b) + X * a), r, r * .8, r_) for a, b, r in ((-27, 9, .6), (-22, 3, 3.4), (-8, 0, 4), (0, 0, 6.4), (8, 0, 4), (22, 3, 3.4), (27, 9, .6))], 7, up=tuple(N), size=(28, 70), fn=4, fr=[0, 3, 6])
    m.dish("gem", C + D * 15 + N * 5, N, 5, 5, 3, on(r_), n=8, rings=(0, 1), lip=1, skip=True, size=(14, 14))


def torso_p(q):
    metal(q, *AR, 2), muscles(q, AR[1], AR[2], .8)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    d = z - 172 + .3 * x * f
    L.trim(q, d, 1.7), q.mix(INK, .8 * f * step(-1.5, -2.5, d) * step(.41, .47, np.abs((z + .3 * x) / 8 % 1 - .5)))
    a, _ = line(np.c_[x, z], [(0, 198), (13, 194), (26, 182), (30, 172)])
    L.trim(q, np.where((f > .5) & (d > 0), a, 99), 1.4), L.trim(q, np.where((f > .5) & (d > 0), x, 99), 1.1)
    d2, _ = line(np.c_[q.x, z], [(-30, 206), (0, 182), (30, 152)])
    over(q, step(3.6, 3.2, d2), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d2 - 3.5)))
    scr = noise(q.P * (1, 1, .25), 4, 9)
    q.mix(AR[1], .5 * step(.72, .8, scr))


def helm_p(q):
    metal(q, *AR, 3)
    x, y, z = np.abs(q.x), q.y, q.z
    f = step(-3, -5, y)
    q.mix(INK, f * step(3.6, 3, np.abs(z - 243.2 - .10 * x))), glow(q, step(-6, -8, y) * step(1.7, 1.1, np.abs(z - 243.2 - .10 * x)), "#17c4b0", None, .8)
    q.mix(INK, .9 * f * step(3, 5, x) * step(12, 11, x) * step(238, 237, z) * step(226, 227, z) * step(.28, .40, np.abs(x / 3.1 % 1 - .5)))
    L.trim(q, np.where(f > .5, z - 247.4 - .10 * x, 99), 1.1), L.trim(q, np.where((f > .5) & (z < 240), x, 99), 1.1), L.trim(q, q.z - 224.5, 1.3)


def shoulder_p(q):
    L.plate(q), q.mix(AR[1], .5 * step(.7, .8, noise(q.P, 6, 9)))


def blade_p(q):
    steel(q, "#6b7785", "#262d38", "#dbe6ef")
    x, y = (q.S - .5) * 22, q.T * 148
    q.mix("#e8f1f7", .7 * step(6.6, 8.6, np.abs(x)))
    d1, _ = line(np.c_[x, y], [(0, 146), (-2, 120), (3, 104), (-2, 86), (2, 66), (-1, 44), (1, 14)])
    d = d1
    for a, b in (((3, 104), (9, 96)), ((-2, 86), (-9, 76)), ((2, 66), (9, 58)), ((-1, 44), (-8, 36)), ((-2, 120), (-8, 128))):
        d = np.minimum(d, line(np.c_[x, y], [a, b])[0])
    q.mix(INK, step(2.8, 2., d)), glow(q, step(1.7, 1., d), "#17c4b0", None, .8)


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, .36, .58), hand=lambda q: (metal(q, *AR, 7), fist_lines(q, AR[1])), thumb=L.metal, leg=lambda q: L.leg(q, .56), foot=L.boot, helm=helm_p, ridge=lambda q: metal(q, "#b88f4c", "#4e351c", "#ffe3a4", 3), ear=L.plate, scarf=lambda q: (cloth(q, *CA, 11, 5, 1.), q.mix(CA[1], .5 * step(.9, 1, q.T))), neck=lambda q: cloth(q, *CA, 6, 5, 1.),
             cape=lambda q: (cloth(q, *CA, 11, 6, 1.), torn(q, "#0b1122", .7), L.trim(q, (np.abs(q.S - .5) - .24) * 190, 1.2)), pauldron=shoulder_p, plate=L.plate, cog=lambda q: gear_p(q, spokes=5), cog_back=lambda q: brass(q, 5), cog2=lambda q: gear_p(q, spokes=6, col=COPPER), cog2_back=lambda q: metal(q, *COPPER, 5), knee=L.plate,
             skirt=lambda q: (cloth(q, *CA, 10, 4, 1.), torn(q, "#0b1122", .8)), tasset=lambda q: (metal(q, *AR, 6), L.trim(q, (np.abs(q.S - .5) - .24) * 60, 1.5), L.trim(q, (q.T - .93) * 54, 1.7), L.trim(q, (q.T - .5) * 54, 1.2)), belt=lambda q: L.belt(q, 15), buckle=lambda q: gear_p(q, spokes=6), blade=blade_p, hilt=lambda q: (L.hide(q), over(q, step(.26, .24, q.T), lambda q: brass(q, 3)), q.mix(INK, .7 * step(.3, .45, np.abs(q.T * 12 % 1 - .5)) * step(.3, .32, q.T))), guard=lambda q: metal(q, "#c1954b", "#523619", "#ffe9ae", 3), gem=lambda q: (q.base(TEAL), q.mix(TEAL_L, step(.6, .2, disc(q)[0])), q.G.__setitem__(slice(None), 1.)))
make_monster("other_hero", "hero", 300, (5000, 600), shape, PAINT, apart=("blade", "hilt", "guard", "gem", "cog", "cog2", "cog_back", "cog2_back"))
