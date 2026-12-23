"""Talos: the bronze giant, molten light in the cracks of his chest, a notched shield with a burning core and a huge sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

BZ, BZ_D, BZ_L, PAT = "#9c6f40", "#3d2719", "#ecc083", "#4f9484"
TR, TR_L = "#b98448", "#ffe0a6"
HOT, HOT_L = "#ff7a1c", "#ffd268"
C = right(HAND)
D = unit((-.62, -.46, -.62))
N = unit((.46, -.87, .18))
BULK = [(124, -1, 19, 14, 14), (134, -1, 23, 17, 17), (147, -2, 23, 17, 15), (160, -2, 26, 19, 16), (174, -1.5, 33, 24, 20), (188, 0, 36, 24.5, 22), (199, 1.5, 32, 18, 20), (208, 2, 20, 12, 15), (216, 1, 11, 9.5, 11), (229, -1, 10, 8.5, 10)]


def shape(m):
    torso(m, 1.12, 1.08, BULK, n=16, big=1.55, add=1, fr=(0, 2, 3, 5, 7, 9))
    arms(m, 1.42, fore=1.15, n=10)
    fists(m, 1.38)
    legs(m, 1.36, low=1.18, n=10)
    feet(m, 1.45)
    helmet(m, 1.0, 16)
    crest(m, 1.05, high=22, thick=4.4, n=12, a0=-46, a1=112)
    m.limb("collar", [(0, 0, 219, 16, 14, None, dict(bb=17)), (0, 1, 210, 27, 17, None, dict(bb=21))], 14, W=torso_w, plane=(0, 0, -1), size=(90, 14), both=True, skip=True)
    shoulder(m, c=(43, 3, 199), d=(.82, -.05, .57), rx=20, ry=22, high=9, n=12, lip=8, part="plate")
    shoulder(m, c=(38, 3, 208), d=(.60, -.05, .80), rx=24, ry=25, high=15, n=12, lip=9)
    m.limb("wing", [(24, -14, 206, 2.4, 6, "clavicle_l"), (25, -4, 226, 2.4, 6, "clavicle_l"), (26, 10, 228, 2.4, 6, "clavicle_l"), (26, 22, 210, 2.4, 6, "clavicle_l")], 6, up=(0, -.4, 1), mirror=True, caps=(1, 1), size=(24, 60), fn=3, fr=[0, 1, 2, 3])
    m.dish("elbow", (58, 1, 169), (.75, .5, .4), 9, 10, 5, on("lowerarm_l"), n=8, rings=(0, 1), lip=3, mirror=True, skip=True)
    m.dish("knee", (18, -17.5, 74), (.12, -1, .2), 11.5, 14, 5.5, on("calf_l"), n=8, rings=(0, .7, 1), lip=5, mirror=True, skip=True)
    skirt(m, [(150, -2, 28, 21, 19), (130, -2, 33, 24, 23), (100, -3, 39, 28, 27)], 18, fn=6)
    for s in (1, -1):
        w = {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}
        m.limb("tasset", [(25 * s, -9, 148, 13, 4, "pelvis"), (31 * s, -10, 126, 17, 6, w), (35 * s, -11, 102, 16, 5, w)], 6, up=(s, -.45, 0), size=(40, 48), plane=(0, 0, -1), e=.75, caps=(None, 0), fr=[0, 2], fn=4)
    m.limb("belt", [(0, -2, 154, 29, 22, None, dict(bb=19)), (0, -2, 143, 30.4, 23, None, dict(bb=20))], 14, W=lambda *a: {"pelvis": .6, "spine_01": .4}, plane=(0, 0, -1), caps=(-1, -1), size=(130, 16), skip=True)
    m.dish("buckle", (0, -25, 148), (0, -1, .03), 11, 11, 4, on("pelvis"), n=10, rings=(0, .7, 1), lip=3, skip=True, big=1.6)
    # Shield with notches.
    pts = [(-26, 58), (-15, 63), (-9, 50), (0, 46), (9, 50), (15, 63), (26, 58), (36, 44), (35, 22), (29, 14), (29, 4), (35, -4), (31, -34), (0, -76), (-31, -34), (-35, -4), (-29, 4), (-29, 14), (-35, 22), (-36, 44)]
    if m.far:
        pts = [(-20, 60), (0, 46), (20, 60), (36, 44), (29, 9), (31, -34), (0, -76), (-31, -34), (-29, 9), (-36, 44)]
    o = HAND + N * 15 + np.array((6, 0, -6))
    m.dish("shield", o, N, 0, 0, 10, on("hand_l"), corners=pts, rings=(0, 1) if m.far else (0, .5, .86, 1), lip=3, back=True, big=1.35)
    m.dish("core", o + N * 9, N, 13, 15, 5, on("hand_l"), n=6 if m.far else 12, fn=6, rings=(0, .7, 1), lip=3, big=1.4)
    sword(m, "hand_r", C, D, (.2, -.9, .3), 142, 12, guard=22, hilt=16, r=3)
    m.dish("gem", C + D * 9 + np.array((0, -4, 1)), (.2, -.9, .3), 4.5, 6, 3, on("hand_r"), n=6, rings=(0, 1), lip=0, skip=True, size=(16, 16))


def bronze(q, seed=1, amount=.55):
    metal(q, BZ, BZ_D, BZ_L, seed, PAT, amount)


def cracks(q, d, w, k=1.):
    """Molten light where d is near 0."""
    q.mix("#5a1c0c", .9 * k * step(w + 2.6, w + .6, d))
    glow(q, k * step(w + .5, w * .3, d), HOT, HOT_L)


def torso_p(q):
    bronze(q)
    muscles(q, BZ_D, BZ_L, .95)
    f = step(.1, -.1, q.N[:, 1])
    n = (noise(q.P, 7, 21) - .5) * 4
    P = np.c_[q.x + n, q.z + n * .5]
    q.mix("#e07a30", .45 * f * step(17, 3, np.hypot(q.x, (q.z - 172) * .5)))     # warm light round the cracks
    for pts, w in (([(5, 211), (1, 200), (-2, 190), (1, 180), (-1, 168), (1, 152)], 2.3), ([(0, 196), (6, 202), (13, 203), (19, 208)], 1.2), ([(-1, 188), (-8, 193), (-13, 191)], .9), ([(0, 177), (-9, 171), (-17, 173), (-26, 168)], 1.3), ([(0, 178), (10, 173), (19, 175), (27, 181)], 1.3),
                   ([(-9, 171), (-12, 162), (-9, 154)], .9), ([(10, 173), (13, 163), (11, 156)], .9)):
        d, at = line(P, pts)
        cracks(q, d, w, f)
    edge(q, np.where(f < .5, q.x, 99), 1.4, TR, TR_L)
    for pts in ([(4, 208), (16, 200), (22, 186), (12, 172)],):
        d, _ = line(np.c_[np.abs(q.x), q.z], pts)
        edge(q, np.where(f < .5, d, 99), 1.8, PAT, "#a8d8c4")
    d, _ = line(np.c_[np.abs(q.x), q.z], [(0, 170), (20, 166), (34, 176)])
    edge(q, np.where(f < .5, d, 99), 1.5, TR, TR_L)


def arm_p(q):
    bronze(q, 2)
    limb_lines(q, BZ_D, BZ_L, .8)
    j = step(.48, .49, q.T) * step(.58, .57, q.T)
    q.mix("#2b2422", j), q.mix("#8a6a4c", j * step(.2, .4, np.abs(q.T * 36 % 1 - .5)))
    for t in (.59, .95):
        edge(q, (q.T - t) * 80, 1.7, TR, TR_L)
    edge(q, np.where(q.T > .59, (np.abs(q.S - .5) - .2) * 60, 99), 1., TR, TR_L)


def leg_p(q):
    bronze(q, 3)
    limb_lines(q, BZ_D, BZ_L, .7, False)
    j = step(.46, .47, q.T) * step(.56, .55, q.T)
    q.mix("#2b2422", j), q.mix("#8a6a4c", j * step(.2, .4, np.abs(q.T * 40 % 1 - .5)))
    for t in (.57, .95):
        edge(q, (q.T - t) * 110, 1.8, TR, TR_L)
    k = step(.62, .64, q.T) * step(.92, .9, q.T)
    q.mix(PAT, .8 * k * step(.05, .035, np.abs(np.abs(q.S - .5) - .12)))


def helm_p(q):
    bronze(q, 4, .8)
    helm_slits(q, "#5ff2f0", 1., trim=TR_L)
    edge(q, np.where(q.y > -6, q.z - 219, 99), 1.5, TR, TR_L)
    brush(q, [(1, -17, 247), (8, -15, 251), (14, -5, 248)], 1.6, TR, .95)


def crest_p(q):
    q.base("#a8672f")
    u = np.abs(q.S - .5)
    q.mix("#e8ab62", .7 * step(.3, .0, u))
    q.mix("#4a2814", .8 * step(.24, .42, np.abs(q.T * 20 % 1 - .5)))
    q.mix(PAT, step(.36, .39, u)), q.mix(INK, step(.03, .01, np.abs(u - .36)))


def plate_p(q):
    bronze(q, 7, .9)
    r = np.hypot(q.S - .5, q.T - .5) * 2
    edge(q, (r - .88) * 25, 2.1, TR, TR_L)
    edge(q, (r - .30) * 25, 1.4, TR, TR_L)
    q.mix(TR_L, .7 * step(.16, .1, r))
    rivets(q, np.arctan2(q.S - .5, q.T - .5) * 17, (r - .68) * 25, 13.35, 1.5, TR_L)


def small_p(q):
    bronze(q, 8)
    r = np.hypot(q.S - .5, q.T - .5) * 2
    edge(q, (r - .84) * 12, 1.6, TR, TR_L)
    q.mix(BZ_L, .6 * step(.4, .1, r))


def shield_p(q):
    metal(q, "#4f7f72", "#1f3a38", "#a4d2bd", 8, "#8a6038", .75)
    lo = np.array((-36, -76.))
    x, y = q.S * 72 + lo[0], q.T * 139 + lo[1]
    pts = [(-26, 58), (-15, 63), (-9, 50), (0, 46), (9, 50), (15, 63), (26, 58), (36, 44), (35, 22), (29, 14), (29, 4), (35, -4), (31, -34), (0, -76), (-31, -34), (-35, -4), (-29, 4), (-29, 14), (-35, 22), (-36, 44), (-26, 58)]
    P = np.c_[x, y]
    d, _ = line(P, pts)
    edge(q, np.maximum(0, d - 2), 2.8, TR, TR_L)
    n = (noise(q.P, 6, 22) - .5) * 6
    P = np.c_[x + n, y + n]
    for pts, w in (([(0, -10), (1, -30), (-1, -62)], 1.8), ([(-6, -8), (-14, -24), (-20, -40)], 1.4), ([(6, -8), (14, -20), (19, -38)], 1.4), ([(1, -34), (8, -48)], 1.), ([(-8, 12), (-18, 26), (-20, 42)], .9), ([(8, 12), (17, 24), (22, 40)], .9)):
        d, _ = line(P, pts)
        cracks(q, d, w)
    edge(q, np.where(y > 14, x, 99), 1.8, TR, TR_L)


def core_p(q):
    bronze(q, 6, .2)
    r = np.hypot(q.S - .5, q.T - .5) * 2 + .1 * (noise(q.P, 5, 3) - .5)
    q.mix("#4a160a", step(.76, .70, r))
    glow(q, step(.68, .5, r), HOT, HOT_L)
    q.mix("#fffbe0", step(.3, .1, r))


def blade_p(q):
    metal(q, "#b07a48", "#5a321c", "#f6cf98", 5)
    s = np.abs(q.S * 2 % 1 - .5)
    q.mix(BZ_D, .7 * step(.03, .01, np.abs(s - .16)))
    q.mix("#ffe9c0", .7 * step(.36, .44, s))
    n = noise(q.P, 6, 12)
    e = step(.55, 1., q.T) * step(.30, .46, s + .3 * (n - .5))
    glow(q, e, HOT, HOT_L, .9)
    c = step(.035, .01, np.abs(n - .5)) * step(.45, .75, q.T)
    glow(q, c, HOT, None, .9)


PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (bronze(q, 9, .3), fist_lines(q, BZ_D)), thumb=lambda q: bronze(q, 9, .3), leg=leg_p, foot=lambda q: (bronze(q, 9), mace_rings(q, (.35, .5, .65, .8), .014, BZ_D)), helm=helm_p, crest=crest_p, collar=lambda q: (bronze(q, 5), edge(q, (q.T - .12) * 14, 1.3, TR, TR_L)),
             pauldron=plate_p, plate=plate_p, wing=lambda q: metal(q, TR, BZ_D, TR_L, 3), elbow=small_p, knee=small_p, skirt=lambda q: pteruges(q, 14, "#4c8076", "#1c3a3a", "#a4d6c4", TR, TR_L),
             tasset=lambda q: (metal(q, "#4f8a7c", "#1f3f3c", "#a4d6c4", 9, "#8a6038", .5), edge(q, (np.abs(q.S - .5) - .24) * 60, 1.8, TR, TR_L), [edge(q, (q.T - t) * 48, 1.7, TR, TR_L) for t in (.5, .93)]), belt=lambda q: (bronze(q, 6, .9), edge(q, (np.abs(q.T - .5) - .36) * 18, 1.2, TR, TR_L), rivets(q, q.S * 130, (q.T - .5) * 16, 13, 1.7, TR_L)),
             buckle=lambda q: (metal(q, TR, BZ_D, TR_L, 4), q.mix(INK, step(.30, .28, np.hypot(q.S - .5, q.T - .5))), q.mix("#3f9a8a", step(.27, .24, np.hypot(q.S - .5, q.T - .5))), q.mix("#b8f0dc", step(.12, .06, np.hypot(q.S - .54, q.T - .58)))), shield=shield_p, shield_back=lambda q: (leather(q, "#4b3428"), edge(q, (np.abs(q.S - .5) - .28) * 60, 1.8, BZ)), core=core_p,
             blade=blade_p, hilt=lambda q: (leather(q, "#4b2f24"), q.mix(TR_L, step(.3, .27, q.T))), guard=lambda q: metal(q, TR, BZ_D, TR_L, 4), gem=lambda q: (q.base("#3f9a8a"), q.mix("#b8f0dc", step(.3, .1, np.hypot(q.S - .56, q.T - .6)))))
build("talos", "hero", 420, (6000, 600), shape, PAINT, apart=("blade", "hilt", "guard", "gem"))
