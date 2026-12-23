"""Crypt Captain: a dead officer in green bronze with horned helmet, torn cape, tall shield and a glowing sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

BZ, BZ_D, BZ_L, PAT = "#8a6a44", "#3a2a20", "#dcb67a", "#4f8f88"
C = right(HAND)
D = unit((-.72, -.30, -.60))
N = unit((.50, -.84, .20))


def shape(m):
    torso(m, 1.0, 1.0, add=1., chest=1.08)
    arms(m, 1.02, fore=1.15)
    fists(m, 1.1)
    legs(m, 1.0, low=1.2)
    feet(m, 1.15)
    helmet(m, 1.0, 14, cheek=False)
    m.horn("horn", curve([(10, -2, 247, 4.8), (20, -3, 250, 4.4), (26, -4, 260, 3.4), (24, -5, 272, 2.0), (18, -6, 281, .3)], 7), on("head"), n=6, size=(26, 50), fr=[0, 3, 6])
    m.limb("collar", [(0, 0, 221, 14, 13, None, dict(bb=15)), (0, 1, 212, 20, 14, None, dict(bb=17))], 12, W=torso_w, plane=(0, 0, -1), size=(70, 14), both=True, skip=True)
    shoulder(m, c=(33, 3, 205), d=(.62, -.05, .78), rx=19, ry=19, high=11, n=11, lip=6)
    m.horn("spike", [(38, 3, 210, 4), (50, 3, 229, .3)], on("clavicle_l"), n=5, size=(14, 18), skip=True)
    m.dish("plate", (42.5, 3, 190), (.86, -.05, .5), 12, 15, 5, on("upperarm_l"), n=8, rings=(0, 1), lip=4, up=(0, -1, 0), mirror=True, skip=True)
    m.dish("knee", (17.4, -13.5, 73), (.1, -1, .15), 8, 10, 4, on("calf_l"), n=8, rings=(0, 1), lip=4, mirror=True, skip=True)
    skirt(m, [(148, -2, 22, 17, 16.5), (130, -2, 27, 19, 19), (104, -3, 32, 23, 22)], 16, jag=8, fn=6)
    m.limb("tabard", [(0, -20, 146, 8, .8, None), (0, -24, 116, 9, .8, None), (0, -27, 84, 9, .8, None)], 6, W=skirt_w, plane=(0, 0, -1), size=(24, 60), jag=14, skip=True)
    m.limb("cape", [(0, 6, 215, 22, 11, None), (0, 9, 204, 30, 15, None), (0, 15, 172, 33, 17, None), (0, 23, 120, 40, 22, None), (0, 32, 58, 46, 26, None)], 12, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-84, 84), both=True, jag=26, size=(110, 120), fn=5, fr=[0, 2, 4])
    pts = [(-20, 52), (0, 58), (20, 52), (30, 34), (27, -30), (0, -60), (-27, -30), (-30, 34)]
    m.dish("shield", HAND + N * 10 + np.array((3, 0, -4)), N, 0, 0, 9, on("hand_l"), corners=pts, rings=(0, .5, .86, 1), lip=2.5, back=True, fn=8, big=1.25)
    m.dish("boss", HAND + N * 18 + np.array((3, 0, 0)), N, 9, 9, 6, on("hand_l"), n=9, rings=(0, .7, 1), lip=2, skip=True)
    sword(m, "hand_r", C, D, (.2, -.9, .3), 104, 8.5, guard=16)


def bronze(q, seed=1, amount=.75):
    metal(q, BZ, BZ_D, BZ_L, seed, PAT, amount)


def torso_p(q):
    bronze(q)
    f = step(.1, -.2, q.N[:, 1]) * step(158, 161, q.z) * step(23, 21, np.abs(q.x) + .35 * np.abs(q.z - 184)) * step(204, 201, q.z)
    q.mix("#171c1f", f)                                              # open chest: dark with pale glowing ribs
    x = np.abs(q.x)
    for i, z in enumerate((198, 191, 184, 177, 170)):
        d, _ = line(np.c_[x, q.z], [(1, z), (9, z + 1.5), (17 - i, z - 4), (15 - i, z - 8)])
        q.mix("#33504f", f * step(3., 2.2, d))
        q.mix("#8fa79a", f * step(2.1, 1.3, d))
        q.G[:] = np.maximum(q.G, .0 * f * step(2.1, 1.3, d))
    q.mix("#8fa79a", f * step(2.6, 2., x) * step(172, 174, q.z))
    b = np.abs(np.abs(q.x) + .35 * np.abs(q.z - 184) - 22.5)
    edge(q, np.where((q.N[:, 1] < 0) & (q.z > 160) & (q.z < 203), b, 99), 1.2, BZ_L, "#fff0c4")
    edge(q, q.z - 148, 3, "#5b3c2a", "#8c6244")
    dot(q, (0, -17, 148), 4.4, BZ_L, sym=False)
    dot(q, (0, -17, 148), 2.6, "#49b9b2", sym=False)


def arm_p(q):
    bronze(q, 2)
    q.mix("#2b2422", step(.40, .41, q.T) * step(.58, .57, q.T))
    for t in (.40, .59, .95):
        edge(q, (q.T - t) * 80, 1.2, BZ_L, "#fff0c4")
    brush(q, [(52, -17, 162), (60, -25, 150)], 1., BZ_D)


def leg_p(q):
    bronze(q, 3)
    q.mix("#332a28", step(.50, .49, q.T))
    q.mix(BZ_D, .8 * step(.03, .012, np.abs(np.abs(q.S - .5) - .15)) * step(.55, .58, q.T))
    for t in (.51, .74, .95):
        edge(q, (q.T - t) * 110, 1.4, BZ_L, "#fff0c4")


def helm_p(q):
    bronze(q, 4)
    f = step(.15, -.2, q.N[:, 1]) * step(8.6, 7.8, np.abs(q.x)) * step(246, 244.5, q.z)
    q.mix("#b9b59c", f)
    c, g = q.C.copy(), q.G.copy()
    skull_face(q, "#3a2f2a", "#ffb04a", 1., dz=-6, dy=1)
    q.C[:] = c * (1 - f[:, None]) + q.C * f[:, None]
    q.G[:] = q.G * f
    edge(q, np.where(q.y < 0, np.maximum(np.abs(q.x) - 8.8, q.z - 246.5), 99), 1.3, BZ_L, "#fff0c4")
    edge(q, np.where((q.z > 247), q.x, 99), 1.5, BZ_L, "#fff0c4")


def pauldron_p(q):
    bronze(q, 7)
    r = np.hypot(q.S - .5, q.T - .5) * 38
    edge(q, r - 16, 1.5, BZ_L, "#fff0c4")
    edge(q, r - 8.5, 1., BZ_L, "#fff0c4")


def shield_p(q):
    metal(q, "#4c7f7c", "#1f3f45", "#a6d6c8", 8, "#7a6a4c", .5)
    x, y = (q.S - .5) * 64, (q.T - .5) * 124
    e = np.minimum(np.minimum(np.abs(np.abs(x) - 27.5 + .08 * np.abs(y + 4)), 99), 99)
    rim = np.maximum(np.maximum(np.abs(x) - 26.5 + .05 * y * (y > 0), np.abs(x) * 1.05 + y - 52), np.abs(x) * .5 - y - 53)
    edge(q, np.where(rim > -1.5, 0, rim + 1.5), 1.8, BZ, BZ_L)
    edge(q, x, 2.8, BZ, BZ_L)
    edge(q, y, 2.8, BZ, BZ_L)
    rivets(q, y, x, 13, 1.2, "#fff0c4")
    q.mix(INK, .6 * step(.02, .006, np.abs(noise(q.P, 13, 21) - .5)) * step(.5, .6, noise(q.P, 20, 22)))


def blade_p(q):
    q.base("#d98a45")
    q.mix("#ffd58c", step(.2, .05, np.abs(q.S * 2 % 1 - .5)))
    q.mix("#8a3f1c", .6 * step(.12, .02, np.abs(q.S * 4 % 1 - .5) - .3) * 0)
    g = noise(q.P, 5, 3)
    q.mix("#fff0b8", .8 * step(.55, .7, g))
    q.mix("#b0541f", .6 * step(.42, .3, g))
    q.G[:] = .6 + .4 * step(.5, .7, g)


bron = lambda q: bronze(q, 9, .5)
PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (bron(q), fist_lines(q, BZ_D)), thumb=bron, leg=leg_p, foot=lambda q: (bron(q), mace_rings(q, (.35, .5, .65, .8), .014, BZ_D)), helm=helm_p, horn=lambda q: bone(q, "#c8bda0", "#5a4a3a", "#f3ead2", 6),
             spike=lambda q: bone(q, "#9aa59c", "#3a4a48", "#e8efe6"), collar=bron, pauldron=pauldron_p, plate=pauldron_p, knee=pauldron_p, boss=pauldron_p,
             skirt=lambda q: (pteruges(q, 12, "#4c7f7c", "#1f3f45", "#a6d6c8", BZ_L), q.mix("#3a2a20", .5 * step(.6, .8, noise(q.P, 7, 12)))), tabard=lambda q: cloth(q, "#7a3a2a", "#3a1a18", "#b86a4a", 4, 6, .7, "#2a1614"),
             cape=lambda q: (cloth(q, "#2f6a6c", "#143238", "#5fa39a", 8, 5, .9), torn(q, "#5a3a2c", .9, .72), glow(q, 0 * q.S, "#000000")), shield=shield_p, shield_back=lambda q: (leather(q, "#4b3428"), edge(q, (np.abs(q.S - .5) - .28) * 60, 1.6, BZ)),
             blade=blade_p, hilt=lambda q: (leather(q, "#4b3428"), q.mix(BZ_L, step(.3, .27, q.T))), guard=bron)
build("crypt_captain", "hero", 230, (3500, 400), shape, PAINT, apart=("blade", "hilt", "guard"))
