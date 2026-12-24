"""Raven Mother: a tall hooded witch with two big black wings, half open, and a crooked staff with a blue gem."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

RO = ("#3a3c50", "#14141f", "#6d7290")
L = Look(metal=("#7d7462", "#2f2a24", "#c9bf9f"), skin=("#cfa894", "#7a5148", "#f5d9c8"), trim=("#a3957a", "#ece0bd"), leather=("#5a4336", "#241813", "#8d6e58"), crack=0)
SLIM = [(124, -1, 19, 12, 14), (134, -1, 21, 14, 16), (147, -2, 16.5, 12, 11.5), (160, -2, 18.5, 13.5, 12), (173, -2, 23, 18, 13.5), (184, -2, 25.5, 19, 15), (196, 0, 25, 14.5, 15), (206, 2, 16.5, 9.5, 11.5), (214, 2, 8.6, 7.4, 8.4), (229, 0, 7.6, 7, 7.6)]


def wing(m):
    w = on("spine_05")
    A = [np.array(p, float) for p in ((7, 17, 200), (36, 30, 230), (76, 34, 243), (108, 32, 230))]
    m.limb("wing", [(*p, a, b, "spine_05") for p, a, b in zip(A, (9, 13, 13, 5), (5, 5, 4.4, 2.4))], 8, up=(0, 1, 0), plane=None, mirror=True, caps=(None, 3), size=(70, 120), fn=3, fr=[0, 2, 3])
    F = [(3, 0, -12, 74), (2.75, 0, -28, 84), (2.5, 0, -43, 88), (2.2, 0, -57, 86), (1.9, 0, -69, 80), (1.55, 0, -78, 74), (1.2, 0, -85, 68), (.85, 0, -90, 62), (.5, 0, -95, 54), (.15, 0, -100, 46)]
    if m.far:
        F = [F[i] for i in (0, 3, 6)]
    for i, (u, _, a, l) in enumerate(F):
        k = min(2, int(u))
        o = A[k] + (A[k + 1] - A[k]) * (u - k)
        d = unit((math.cos(rad(a)), .22, math.sin(rad(a))))
        x = unit(np.cross((0, 1, 0), d))
        pts = feather_pts(l, 1.35) if not m.far else [(-5, 0), (-13, l * .6), (0, l), (13, l * .6), (5, 0)]
        m.slab("quill", pts, o + (0, .9 * (i % 2) + .35 * i, 0), x, d, 1.1, w, mirror=True, mid=(0, l * .5), size=(22, 100), big=1.)


def shape(m):
    torso(m, 1., 1., SLIM)
    arms(m, .92, fr=(0, 3, 7))
    sleeve(m, .95, 16, jag=8, n=10)
    fists(m, 1.02)
    skirt(m, [(151, -2, 18, 13.6, 13), (136, -2, 24, 17, 18), (104, -2, 30, 21, 26), (56, 1, 36, 26, 35), (2, 4, 46, 33, 46)], 18, part="robe", W=robe_w, fn=8, fr=[0, 2, 4])
    skirt(m, [(152, -2, 19.4, 15, 14.4), (132, -1, 28, 19, 22), (86, 2, 38, 25, 36)], 14, part="over", W=robe_w, jag=34, arc=(24, 336), skip=True)
    hood(m, 1.02, 14, peak=5)
    for x, y, z, d, l in ((9, 0, 256, (.55, .5, .75), 30), (13, 2, 248, (.8, .55, .4), 26)):
        m.slab("plume", feather_pts(l, .7), (x, y, z), np.cross(d, (0, -1, .3)), d, 1.2, on("head"), mirror=True, skip=True, size=(16, 40))
    fur_collar(m, 1.05, 1.05, 194, 18, 14, "mantle")
    belt(m, .92, .94)
    wing(m)
    x, y, z = C
    staff(m, [(x + 5, y + 2, 9, 2.8), (x + 1, y, 60, 3), (x + 3, y, 110, 2.8), (x, y, 140, 2.9), (x - 3, y, 190, 3.1), (x + 1, y, 232, 3.4), (x - 7, y, 256, 3.6), (x - 3, y, 280, 3), (x + 9, y, 290, .6)], count=17, fr=[0, 11, 16])
    m.limb("prong", [(x - 4, y, 246, 3, 3, "hand_r"), (x + 9, y, 254, 2.8, 2.8, "hand_r"), (x + 13, y, 270, .4, .4, "hand_r")], 5, up=(0, -1, 0), size=(18, 44), skip=True)
    m.crystal("gem", (x + 4, y - 1, 252), (x + 4, y - 1, 286), 7.5, on("hand_r"), mid=.55, n=6, size=(40, 40))
    if not m.far:
        for dx, l in ((-6, 26), (4, 22)):
            m.slab("plume", feather_pts(l, .6), (x + dx, y - 3, 222), (1, 0, 0), (0, -.1, -1), 1, on("hand_r"), size=(16, 40))


def robe(q, n=12, seed=1):
    cloth(q, *RO, n, seed, 1.)


def face_p(q):
    q.base("#15131c")
    x, z = np.abs(q.x), q.z
    f = step(1.06, .94, np.hypot(x / 9.4, (z - 238) / 14.5))
    over(q, f, L.skin)
    q.mix(L.K[1], .7 * f * step(.6, 1, np.hypot(x / 9.4, (z - 238) / 14.5)))
    y = q.y.mean()
    s = (1.3, 9, .75)
    eyes(q, (4.2, y, 240), 1.8, LIT, "#ffffff", stretch=s, glows=1., big=1.7)
    q.mix("#1f1720", f * step(1.1, .5, np.abs(z - 243.6 - .22 * (x - 4))) * step(8, 7.4, x) * step(1.2, 1.8, x))
    q.mix(L.K[1], f * .6 * step(1.3, .6, np.hypot(x - 1.2, (z - 234.8))))
    q.mix("#7d2f3c", f * step(1, .8, np.hypot(x / 3.2, (z - 230.4) / 1.1)))
    q.mix("#3b4f8a", .8 * f * step(.8, .4, np.abs(x - 5)) * step(237, 236, z) * step(229, 231, z))


gem_p = lambda q: (shard(q, 1.), q.mix(LIT, .45))
PAINT = dict(torso=lambda q: robe(q, 9), arm=lambda q: robe(q, 5, 2), sleeve=lambda q: (robe(q, 6, 3), L.trim(q, (q.T - .84) * 46)), hand=L.hand, thumb=L.skin, robe=lambda q: (robe(q, 13), torn(q, RO[1], .7, .9), L.trim(q, (q.T - .93) * 150, 1.8)), over=lambda q: plumes(q, RAVEN, 12, 5), hood=lambda q: (robe(q, 8, 4), L.trim(q, (q.T - .95) * 40, 1.2)), face=face_p,
             plume=feather, mantle=lambda q: plumes(q, RAVEN, 14, 3), belt=L.belt, buckle=L.plate, wing=lambda q: plumes(q, RAVEN, 7, 9), quill=lambda q: feather(q, tip="#6f83b8"), staff=lambda q: wood(q, "#5f4a3c", "#251a15", "#97795f"), prong=lambda q: wood(q, "#5f4a3c", "#251a15", "#97795f"), gem=gem_p)
make_monster("raven_mother", "hero", 240, (3500, 400), shape, PAINT, apart=("wing", "quill", "plume", "staff", "prong", "gem"))
