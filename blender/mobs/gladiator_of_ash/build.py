"""Gladiator of Ash: the giant of the arena, his chest cracked open with light, one huge glowing sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#6e523a", "#291c17", "#c49c6c"), skin=("#6f6b6d", "#2c292e", "#aaa4a5"), trim=("#b5834a", "#f7d092"), crack=.34, eye="#ff9a2a")
C = right(HAND)
D = unit((-.60, -.50, -.62))
BULK = [(z, y, a * 1.03, f * 1.02, b) for z, y, a, f, b in BIG]


def shape(m):
    torso(m, 1.16, 1.08, BULK, n=18, big=1.7, fr=(0, 2, 3, 5, 7, 9))
    arms(m, 1.62, fore=1.14, n=12)
    fists(m, 1.55)
    legs(m, 1.46, n=12, low=1.14)
    feet(m, 1.5)
    helmet(m, 1.06, 16)
    crest(m, 1.08, high=24, thick=4.6, n=13, a0=-44, a1=120)
    cheeks(m, 1.1)
    roman_shoulders(m, 1.42, c=(41, 3, 209))
    m.dish("plate2", (58, 2, 184), (.92, -.05, .35), 13, 18, 5, on("upperarm_l"), n=8, rings=(0, 1), lip=4, up=(0, -1, 0), mirror=True, skip=True)
    for a, b, r in (((46, 1, 223), (52, 0, 247), 5.6), ((57, -4, 214), (78, -8, 228), 5.2), ((50, 15, 216), (62, 25, 234), 4.8)):
        m.horn("spike", [(*a, r), (*b, .3)], on("clavicle_l"), n=5, size=(18, 28), fr=[0, 1], skip=r < 5.5)
    skirt(m, [(148, -2, 28.5, 22, 20), (128, -2, 35, 25, 24), (94, -3, 42, 29, 28)], 20, fn=6)
    for s in (1, -1):
        w = {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}
        m.limb("tasset", [(26 * s, -9, 146, 13, 4, "pelvis"), (33 * s, -11, 124, 17, 6, w), (37 * s, -12, 102, 15, 5, w)], 6, up=(s, -.45, 0), size=(40, 48), plane=(0, 0, -1), e=.75, caps=(None, 0), fr=[0, 2], fn=4, skip=True)
    belt(m, 1.17, 1.13, True, 150, 22)
    m.dish("knee", (18, -18.6, 73), (.12, -1, .2), 12, 15, 6, on("calf_l"), n=8, rings=(0, .7, 1), lip=5, mirror=True, skip=True)
    m.dish("elbow", (59, 0, 168), (.75, .5, .4), 10, 11, 5, on("lowerarm_l"), n=8, rings=(0, 1), lip=3, mirror=True, skip=True)
    # The sword: broad, notched, cracked with light.
    T, n = "hand_r", np.array((.35, -.9, .3))
    X = unit(np.cross(D, n))
    o = C + D * 19
    pts = [(-11, 0), (-13, 12), (-16, 30), (-14, 44), (-17, 52), (-17, 88), (-14.5, 94), (-17, 101), (-16, 132), (0, 172), (16, 132), (17, 74), (14, 68), (17, 60), (16, 30), (13, 12), (11, 0)]
    far = [(-12, 0), (-17, 60), (-16, 132), (0, 172), (16, 132), (17, 60), (12, 0)]
    m.slab("blade", far if m.far else pts, o, X, D, 3.6, on(T), size=(60, 190), mid=(0, 74))
    m.limb("guard", [(*(o - X * 30 + D * 5), 3, 3.4, T), (*(o - X * 13), 3.4, 4, T), (*o, 6.4, 5.4, T), (*(o + X * 13), 3.4, 4, T), (*(o + X * 30 + D * 5), 3, 3.4, T)], 6, up=tuple(n), size=(22, 60), caps=(1, 1), fn=3, fr=[0, 4])
    m.limb("hilt", [(*(C + D * t), r, r, T) for t, r in ((-40, 3), (-36, 6.4), (-30, 6.4), (-28, 3.6), (18, 3.6))], 7, up=tuple(n), size=(24, 70), caps=(1, None), fn=3, fr=[1, 4])


def torso_p(q):
    L.skin(q)
    muscles(q, L.K[1], L.K[2], 1.)
    f = step(.15, -.1, q.N[:, 1])
    lava(q, around(q), 18, 1.2, 5, .42, L.K[1], .3)
    for s in (1, -1):                                               # crossed straps on the back
        d, _ = line(np.c_[q.x * s, q.z], [(34, 210), (0, 182), (-32, 152)])
        k = step(4.8, 4.4, d) * (1 - f)
        over(q, k, L.hide), q.mix(INK, .85 * (1 - f) * step(5.4, 4.9, d) * step(4.1, 4.5, d)), rivets(q, q.z, np.where(f < .5, d, 99), 9, 1.2, L.R[1])
    P = np.c_[q.x, q.z]
    q.mix("#b8401a", .75 * f * step(24, 6, np.hypot(q.x * .8, q.z - 189)))        # the open chest
    for pts, w in (([(-24, 199), (-13, 193), (-3, 188), (9, 191), (24, 200)], 3.4), ([(-3, 188), (-1, 177), (3, 166), (0, 154)], 2.8), ([(-13, 193), (-17, 184), (-26, 181)], 2.), ([(9, 191), (15, 182), (25, 178)], 2.2), ([(-3, 188), (2, 199), (0, 209)], 2.2), ([(-1, 177), (-12, 172), (-17, 164)], 1.7), ([(3, 168), (12, 164), (17, 156)], 1.6)):
        seam(q, P, pts, w, f)
    r = np.hypot(q.x * .9, (q.z - 189) * 1.1) + 5 * (noise(q.P, 5, 31) - .5)
    q.mix("#2a0f0c", f * step(9.4, 8, r)), glow(q, f * step(7.6, 5, r), HOT, "#fff0b0")


def blade_p(q):
    metal(q, "#9a7a5c", "#43291d", "#ecc89c", 5)
    x, y = (q.S - .5) * 34, q.T * 172
    q.mix("#43291d", .7 * step(1.2, .4, np.abs(np.abs(x) - 5)))
    e = np.abs(x) - np.interp(y, [0, 30, 132, 172], [11, 16, 16, 0])
    n = noise(q.P, 7, 12)
    q.mix("#c8501c", .8 * step(-6.5, -2, e + 3 * (n - .5))), glow(q, step(-4., -1, e + 3 * (n - .5)), HOT, HOT_L)
    m = (noise(q.P, 6, 21) - .5) * 4
    for pts, w in (([(0, 4), (2, 30), (-3, 52), (3, 80), (-2, 108), (1, 134), (0, 160)], 2.2), ([(-3, 52), (-12, 62)], 1.4), ([(3, 80), (12, 92)], 1.4), ([(-2, 108), (-11, 118)], 1.3), ([(2, 30), (11, 40)], 1.3)):
        d, _ = line(np.c_[x + m, y], pts)
        q.mix("#4a160c", .9 * step(w + 2, w + .6, d)), glow(q, step(w + .5, w * .3, d), HOT, "#ffe49a")


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, 0, .61), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q, .56), foot=L.sandal, helm=L.helm, cheek=lambda q: (L.metal(q, 5), L.trim(q, (np.abs(q.S - .5) - .3) * 16, .8)), crest=lambda q: L.feathers(q, "#6e4028", "#26140f", "#c07c48", 26), pauldron=L.bands, plate=L.bands, plate2=L.bands,
             spike=lambda q: bone(q, "#a08a6c", "#3a2a1f", "#efdcb4"), skirt=lambda q: (L.strips(q, 18), lava(q, along(q, 200, 54), 24, 1.1, 4, .2, plain=0)), tasset=lambda q: (L.metal(q, 9), L.trim(q, (np.abs(q.S - .5) - .24) * 60, 1.8), [L.trim(q, (q.T - t) * 48, 1.7) for t in (.5, .93)]), belt=lambda q: L.belt(q, 26),
             buckle=lambda q: (L.plate(q), glow(q, step(.17, .1, np.hypot(q.S - .5, q.T - .5)), HOT, HOT_L)), knee=L.plate, elbow=L.plate, blade=blade_p, guard=lambda q: (L.metal(q, 3), L.trim(q, (np.abs(q.T - .5) - .2) * 60, 1.2)), hilt=L.hilt)
make_monster("gladiator_of_ash", "hero", 400, (6000, 600), shape, PAINT, apart=("crest", "blade", "guard", "hilt", "spike"))
