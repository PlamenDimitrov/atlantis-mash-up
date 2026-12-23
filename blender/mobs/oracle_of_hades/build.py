"""Oracle of Hades: a tall priestess in dark violet robes with a horned golden mask and a sun staff."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

RO, RO_D, RO_L = "#41385a", "#1b172a", "#7a6c9c"
GO, GO_D, GO_L = "#c0914a", "#573a20", "#ffe2a0"
TE = "#35d8d8"
C = right(HAND)
D = unit((-.09, -.02, 1))
SLIM = [(124, -1, 19, 12, 14), (134, -1, 21, 14, 16), (147, -2, 16, 11.5, 11), (160, -2, 17, 13, 11), (172, -2, 21, 17, 12.5), (182, -2, 23, 20, 14), (194, 0, 23, 14, 14), (206, 2, 16, 9, 11), (214, 2, 7.6, 6.6, 7.6), (229, 0, 6.6, 6, 7)]


def shape(m):
    torso(m, 1, 1, SLIM, chest=1.02, fr=(0, 2, 5, 9))
    arms(m, .74, fr=(0, 3, 7))
    sleeve(m, .92, 24, jag=12, n=10)
    fists(m, .82, side="r")
    open_hand(m, .88, "l", 3, palm_up=True)
    skirt(m, [(151, -2, 16.8, 12.6, 12), (138, -2, 21.5, 15, 17), (108, -2, 27, 19, 24), (60, 1, 35, 25, 36), (16, 5, 47, 31, 52)], 18, part="robe", W=robe_w, jag=15, fn=8, fr=[0, 2, 4])
    for s in (1, -1):
        m.limb("hip", [(13 * s, -9, 150, 9, 5, "pelvis"), (19 * s, -9, 134, 12, 7, {"pelvis": .7, "thigh_" + "rl"[s > 0]: .3}), (23 * s, -11, 112, .5, .5, {"pelvis": .4, "thigh_" + "rl"[s > 0]: .6})], 6, up=(s, -.9, 0), size=(34, 40), plane=(0, 0, -1), skip=True)
    m.limb("tabard", [(0, -14.5, 146, 6, .8, None), (0, -19.5, 116, 7, .8, None), (0, -24, 80, 7.4, .8, None), (0, -27, 48, .5, .3, None)], 4, W=skirt_w, plane=(0, 0, -1), size=(24, 66), skip=True)
    human_head(m, .92, 12, dz=-6, dy=2)
    m.limb("veil", [(0, 0, 264, 7, 6, "head"), (0, 1, 253, 13, 9.5, "head", dict(bb=15)), (0, 3, 236, 14.6, 10, "head", dict(bb=17)), (0, 6, 214, 17, 10, {"neck_01": .5, "spine_05": .5}, dict(bb=17)), (0, 10, 186, 18, 8, "spine_04", dict(bb=17)), (0, 14, 158, 14, 4, "spine_02", dict(bb=15))],
           12, plane=(0, 0, -1), arc=(58, 302), jag=16, both=not m.far, caps=(2, None), big=1.1, fn=5, fr=[0, 2, 5])
    m.limb("crown", [(0, 0, 246, 13.4, 14.4, "head"), (0, 0, 252, 14.2, 15.2, "head", dict(ridge=2)), (0, 0, 258, 12.4, 13, "head", dict(ridge=5))], 12, plane=(0, 0, 1), arc=(-110, 110), both=True, size=(60, 14), skip=True)
    m.horn("horn", curve([(9, -4, 253, 4.2), (18, -5, 259, 4), (24, -5, 270, 3.2), (22, -7, 282, 2), (16, -9, 291, .3)], 7), on("head"), n=6, size=(26, 56), fr=[0, 3, 6])
    for a, b, r in (((17, 3, 208), (31, 5, 225), 5), ((22, -2, 205), (42, -4, 217), 5), ((25, 5, 202), (46, 8, 206), 4.6), ((12, 9, 210), (20, 16, 228), 4.2), ((14, -8, 207), (22, -14, 219), 3.6)):
        m.horn("spike", [(*a, r), (*b, .3)], on("clavicle_l"), n=4, size=(16, 26), fr=[0, 1], skip=r < 5)
    m.limb("collar", [(0, 1, 213, 10, 9.5, None), (0, 1, 205, 21, 13, None), (0, 0, 198, 25, 16, None)], 12, W=torso_w, plane=(0, 0, -1), size=(80, 24), jag=5, skip=True)
    for s in (1, -1):                                             # two long tails of the cape
        m.limb("tails", [(14 * s, 12, 204, 9, 1, "spine_05"), (22 * s, 24, 170, 11, 1, {"spine_04": .6, "spine_02": .4}), (32 * s, 40, 120, 12, 1, {"pelvis": 1.}), (44 * s, 56, 66, .6, .5, {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5})], 4, up=(.35 * s, 1, .2), plane=(0, 0, -1), size=(26, 90), fn=2, fr=[0, 2, 3])
    shaft(m, C - D * 137, C + D * 100, 2.2, "hand_r", part="shaft", size=(14, 200))
    h = C + D * 122
    x = unit(np.cross(D, (0, -1, 0)))
    ring = [(*(h + 17 * (x * math.sin(a) + D * math.cos(a))), 2.4, 3, "hand_r") for a in np.linspace(0, math.tau, 7 if m.far else 15)]
    m.limb("ring", ring, 5, up=(0, -1, 0), size=(20, 90), fn=3, fr=range(7))
    m.dish("sun", h + (0, -3.4, 0), (0, -1, 0), 13, 13, 4, on("hand_r"), n=12, rings=(0, .6, 1), size=(34, 34), fn=6)
    m.dish("sun", h + (0, 3.4, 0), (0, 1, 0), 13, 13, 4, on("hand_r"), n=12, rings=(0, .6, 1), size=(34, 34), fn=6)
    for i in range(8):
        a = math.tau * i / 8
        d = x * math.sin(a) + D * math.cos(a)
        m.horn("ray", [(*(h + d * 18), 3), (*(h + d * (42 if i == 0 else 29)), .3)], on("hand_r"), n=4, mirror=False, size=(14, 18), skip=i % 2 == 1 or i == 4)
    if not m.far:
        for s in (1, -1):
            m.crystal("drop", h + x * 20 * s - D * 20, h + x * 21 * s - D * 34, 3, on("hand_r"), n=4, mid=.6, size=(16, 16))
            m.limb("ray", [(*(h + x * 18 * s - D * 6), .6, .6, "hand_r"), (*(h + x * 20 * s - D * 20), .6, .6, "hand_r")], 3, up=(0, 1, 0))


def robe(q, n=12, seed=1, k=.9):
    cloth(q, RO, RO_D, RO_L, n, seed, k)


def gold(q, seed=1):
    metal(q, GO, GO_D, GO_L, seed)


def torso_p(q):
    robe(q, 10)
    f = step(.15, -.15, q.N[:, 1])
    x = np.abs(q.x)
    P = np.c_[x, q.z]
    k = f * step(0, 1.5, 192 - q.z + 0 * x) * step(0, 1.5, q.z - 172 + .9 * (x - 14)) * step(20, 18.5, x)          # breastplate
    c = q.C.copy()
    metal(q, "#5a7f9a", "#24384a", "#b5d9e6", 3)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    for pts in ([(0, 176), (9, 171), (18, 178), (20, 191)], [(0, 188), (8, 194), (20, 191)], [(0, 176), (6, 160), (0, 150)], [(9, 171), (14, 158), (10, 147)]):
        d, _ = line(P, pts)
        edge(q, np.where(q.N[:, 1] < .1, d, 99), 1.4, GO, GO_L)
    dot(q, (0, -16, 181), 3.2, GO_L, sym=False, stretch=(1, 3, 1))
    a = dot(q, (0, -16, 181), 2.2, TE, sym=False, stretch=(1, 3, 1))
    q.G[:] = np.maximum(q.G, .8 * a)
    d, _ = line(np.c_[x, q.z], [(0, 188), (14, 176)])
    edge(q, np.where(q.N[:, 1] > .1, d, 99), 1.4, GO, GO_L)
    k = step(195, 197, q.z)
    q.mix("#8fa3ad", k * f)


def robe_p(q):
    robe(q, 14)
    u = np.abs(q.S - .5)
    a = step(.035 + .03 * q.T, .02 + .02 * q.T, u) * step(.45, .8, q.T)      # light in the front slit
    glow(q, a * (.55 + .45 * step(.5, 1, q.T)), TE, "#dcffff", .9)
    edge(q, np.where(q.T > .2, (u - .055 - .04 * q.T) * 130, 99), 1.3, GO, GO_L)
    edge(q, (q.T - .1) * 140, 2., GO, GO_L)
    torn(q, "#262038", .6, .85)


def mask_p(q):
    tone(q, "#8fa3ad", "#46565f", "#dbe8ea", 4)
    f = step(.25, -.05, q.N[:, 1]) * step(228.5, 230, q.z)
    c = q.C.copy()
    gold(q, 5)
    q.C[:] = c * (1 - f[:, None]) + q.C * f[:, None]
    human_face(q, GO_D, GO_L, TE, 1., "#6b2f2a", dz=-7.2, dy=2.6, r=1.5)
    for s in ([(6, -9, 235), (8.5, -7, 230)], [(1.2, -13, 249), (3, -13, 245)]):
        brush(q, s, .7, GO_D)


def sun_p(q):
    r, a = np.hypot(q.S - .5, q.T - .5) * 2, np.arctan2(q.S - .5, q.T - .5)
    q.base("#1b8fa8")
    q.mix(TE, step(1., .5, r + .12 * np.sin(a * 8)))
    q.mix("#eaffff", step(.5, .2, r + .06 * np.sin(a * 8)))
    q.mix("#0f4a66", .7 * step(.06, .02, np.abs(r - .68)))
    q.G[:] = .95


def hands(q):
    tone(q, "#7fb6c4", "#33606e", "#d5f5f8", 6)
    q.G[:] = .25


PAINT = dict(torso=torso_p, arm=lambda q: robe(q, 5, 2), sleeve=lambda q: (robe(q, 6, 3), edge(q, (q.T - .93) * 50, 1.5, GO, GO_L)), hand=lambda q: (hands(q),), thumb=hands, finger=hands, drop=crystal, robe=robe_p,
             hip=lambda q: (metal(q, "#4a3f66", "#1f1a30", "#8c7fb0", 7), edge(q, (np.abs(q.S - .5) - .22) * 34, 1.5, GO, GO_L), edge(q, (q.T - .12) * 40, 1.5, GO, GO_L)), tabard=lambda q: (cloth(q, "#2d6f7a", "#143842", "#6fc0c4", 3, 6, .7), edge(q, (np.abs((q.S * 2) % 1 - .5) - .36) * 26, 1.1, GO, GO_L)),
             head=mask_p, nose=lambda q: gold(q, 5), veil=lambda q: (cloth(q, "#2f2a42", "#14111f", "#5f567c", 9, 5, 1.)), crown=lambda q: (gold(q, 6), rivets(q, q.S * 60, (q.T - .5) * 14, 7.5, 1.3, TE)), horn=lambda q: (gold(q, 7), mace_rings(q, (.15, .3, .45, .6), .012)), spike=lambda q: gold(q, 8),
             collar=lambda q: (gold(q, 9), edge(q, (q.T - .55) * 24, .9, GO_L), q.mix(GO_D, .7 * step(.25, .42, np.abs(q.S * 18 % 1 - .5)) * step(.55, .6, q.T))), tails=lambda q: (cloth(q, RO, RO_D, RO_L, 4, 8, .9), torn(q, "#262038", .6)), shaft=lambda q: (wood(q, "#4a3a34", "#1f1816", "#86705e"), mace_rings(q, (.03, .55, .62, .94), .012, GO_L)),
             ring=lambda q: gold(q, 10), ray=lambda q: gold(q, 11), sun=sun_p)
build("oracle_of_hades", "hero", 230, (3500, 400), shape, PAINT, apart=("shaft", "ring", "ray", "sun", "drop"))
