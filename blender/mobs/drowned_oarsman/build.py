"""Drowned Oarsman: a green drowned sailor with long weedy hair and a broken oar."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

SK, SK_D, SK_L = "#8fa596", "#4a5f58", "#cfdccb"
WEED, WEED_D, WEED_L = "#6c7440", "#363d22", "#a7ad66"
C = right(HAND)
D = unit((.80, -.10, .59))                       # along the oar, up and across the body


def shape(m):
    torso(m, .95, 1., add=1.)
    arms(m, .95)
    fists(m)
    legs(m, .88, low=1.05)
    feet(m, 1.05)
    human_head(m, 1.0)
    m.limb("hair", [(0, -1, 269, 5, 5, "head"), (0, -1.5, 260, 12.4, 12, "head", dict(bb=15)), (0, -1, 243, 14.6, 13.5, "head", dict(bb=17)), (0, 0, 222, 16.5, 14, {"neck_01": .5, "head": .5}, dict(bb=16)), (0, 0, 206, 19, 17, "spine_05", dict(bb=17))],
           12, plane=(0, 0, -1), arc=(34, 326), jag=17, both=True, caps=(2, None), big=1.25, fn=5, fr=[0, 2, 4])
    shoulder(m, c=(32, 3, 203), rx=14, ry=15, high=8, fn=4)
    for a, b, r in (((29, 5, 211), (33, 8, 229), 3.4), ((38, 4, 206), (49, 6, 219), 3)):
        m.crystal("crystal", a, b, r, on("clavicle_l"), mirror=True, skip=True)
    skirt(m, [(147, -2, 21.5, 16.5, 15.5), (128, -2, 26, 18, 18), (98, -3, 30, 21, 21)], 14, jag=26, fn=6)
    a, b = C - D * 92, C + D * 128
    shaft(m, C - D * 60, b, 2.7, "hand_r", part="oar", n=7)
    m.limb("knob", [(*(b - D * 4), 3, 3, "hand_r"), (*(b + D * 4), 5.6, 5.6, "hand_r"), (*(b + D * 9), 3.4, 3.4, "hand_r")], 6, caps=(None, 1), size=(24, 18), skip=True)
    m.limb("oarblade", [(*(C - D * 46), 3, 3, "hand_r"), (*(C - D * 62), 13, 2.6, "hand_r", dict(e=.7)), (*(C - D * 112), 15, 2.4, "hand_r", dict(e=.7))], 8, up=(0, -1, 0), caps=(None, 1), size=(60, 74), fn=4, fr=[0, 1, 2])
    if not m.far:
        k = C - D * 84
        m.limb("rope", [(*(k - D * 3.5), 15.4, 4, "hand_r", dict(e=.7)), (*(k + D * 3.5), 15.2, 4, "hand_r", dict(e=.7))], 8, up=(0, -1, 0), caps=(0, 0), size=(60, 14))
        k = C + D * 104
        m.limb("rope", [(*(k - D * 3), 4, 4, "hand_r"), (*(k + D * 3), 4, 4, "hand_r")], 6, caps=(0, 0), size=(60, 14))


def skin(q):
    tone(q, SK, SK_D, SK_L, 1, 9, .8)
    q.mix("#5e7f86", .5 * step(.6, .75, noise(q.P, 8, 21)))


def head_p(q):
    skin(q)
    skull_face(q, SK_D, "#9ff3ff", .9, teeth="#c9c79a")


def torso_p(q):
    tone(q, "#6d6a58", "#363a31", "#a5a287", 2, 9, .8)                       # rusty rings
    g = np.hypot((q.S * 60 + .5 * (np.floor(q.T * 46) % 2)) % 1 - .5, q.T * 46 % 1 - .5)
    q.mix("#2b2f29", .65 * step(.26, .42, g))
    q.mix("#8a5a36", .5 * step(.55, .7, noise(q.P, 8, 5)))
    k = step(203, 206, q.z)
    q.mix(SK, k)
    d, _ = line(np.c_[q.x, q.z], [(-24, 204), (2, 178), (22, 156)])
    edge(q, d, 3.6, "#7a4a30", "#a9714a")
    rivets(q, q.z, d, 8, .9, "#b98b52")
    edge(q, q.z - 146, 3.2, "#5a3a26", "#8a5f3f")
    dot(q, (0, -17, 146), 4.2, "#a87b45", sym=False)
    dot(q, (0, -17, 146), 2.4, INK, sym=False)


def arm_p(q):
    skin(q)
    limb_lines(q, SK_D, SK_L)
    q.mix("#6d6a58", step(.36, .34, q.T))
    q.mix("#363a31", .7 * step(.36, .34, q.T) * step(.2, .35, np.abs(q.T * 30 % 1 - .5)))
    k = step(.66, .67, q.T)
    q.mix("#7a5233", k)
    q.mix("#38241b", .85 * k * step(.28, .42, np.abs((q.T * 18 + q.S) % 1 - .5)))
    q.mix(WEED, .7 * step(.62, .75, noise(q.P, 6, 31)))


def leg_p(q):
    tone(q, "#7b8378", "#3b4640", "#b5bdac", 4, 8, .8)
    limb_lines(q, "#3b4640", "#b5bdac", arm=False)
    k = step(.66, .68, q.T)
    q.mix("#7a5233", k)
    q.mix("#38241b", .85 * k * step(.28, .42, np.abs((q.T * 17 + np.abs(q.S - .5) * 2) % 1 - .5)))
    edge(q, (q.T - .67) * 120, 1.6, "#9a6b42")
    q.mix(WEED, .6 * step(.6, .75, noise(q.P, 7, 32)))


def weed(q, n=11):
    tone(q, WEED, WEED_D, WEED_L, 6, 8, .5)
    folds(q, n, WEED_D, WEED_L, .85, 2, .03)
    fur(q, WEED_D, WEED_L, 6, .6)
    torn(q, "#2c3420", .7)


def skirt_p(q):
    cloth(q, "#6b7048", "#353b26", "#9aa06a", 8, 3, .7, "#2c3420")
    edge(q, (q.T - .06) * 50, 2.6, "#5a3a26", "#8a5f3f")
    d = np.abs((q.S - .5) * 90)
    q.mix("#7a4a30", step(10, 9, d - 5 * q.T) * step(.55, .5, q.T) * (q.S > .5))


PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (skin(q), fist_lines(q, SK_D)), thumb=skin, leg=leg_p, head=head_p, nose=skin, hair=weed, skirt=skirt_p, crystal=lambda q: crystal(q, glow=.6),
             foot=lambda q: (leather(q, "#6f4b31"), mace_rings(q, (.35, .55), .02)), pauldron=lambda q: (metal(q, "#94623c", "#4a2e20", "#d49b62", 4, "#5f7a68", .7), edge(q, (np.hypot(q.S - .5, q.T - .5) - .42) * 34, 1.2, "#b9824e", "#eabf86"), rivets(q, np.arctan2(q.S - .5, q.T - .5) * 14, (np.hypot(q.S - .5, q.T - .5) - .42) * 34, 7, .8, "#e0b070")),
             oar=lambda q: wood(q, "#75502f"), knob=lambda q: wood(q, "#8a6038"), oarblade=lambda q: (wood(q, "#8a5d36", "#45291a", "#bd8a54"), q.mix("#45291a", .8 * step(.03, .01, np.abs(q.S - .5) % .16)), q.mix("#4c5a3c", .6 * step(.7, 1, q.T + .2 * noise(q.P, 5, 3)))),
             rope=lambda q: (q.base("#8d8468"), q.mix("#3a3528", .9 * step(.25, .42, np.abs((q.S * 14 + q.T * 2) % 1 - .5))), q.shade(.8 + .3 * step(-.5, .7, q.N[:, 2]))))
build("drowned_oarsman", "hero", 190, (2300, 250), shape, PAINT, apart=("oar", "knob", "oarblade", "rope", "crystal"))
