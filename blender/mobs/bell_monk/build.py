"""Bell Monk: a broad old monk with an iron yoke, chains round his arms and shoulders, who swings a huge temple bell."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

OR = ("#c9762e", "#5f2c14", "#f8b86a")
BZ = ("#8a7a48", "#2f2c1c", "#d8c67e")
L = Look(metal=IRON, skin=("#c08c68", "#6a3f2e", "#ecc09a"), trim=GOLD, leather=BROWN_, crack=0)
R = 1.2
D = unit((-.46, -.52, -.60))


def shape(m):
    torso(m, 1.24, 1.2, BIG)
    arms(m, 1.36, fore=1.1)
    fists(m, 1.6)
    shins(m, 1.2)
    feet(m, 1.5)
    human_head(m, R, 13)
    beard(m, R, 28, 1.05, 9)
    m.limb("yoke", [(0, 3, 222, 19, 16, None, dict(bb=17)), (0, 3, 219, 30, 22, None, dict(bb=23)), (0, 3, 208, 36, 25, None, dict(bb=28)), (0, 3, 203, 34, 23, None, dict(bb=26))], 14, W=torso_w, plane=(0, 0, -1), size=(170, 50), fn=7, fr=[0, 2, 3], big=1.2)
    for a in (.0, 1.):
        x, y = (27, -12) if a else (30, 14)
        m.limb("valve", [(x, y, 214, 4.4, 4.4, "spine_05"), (x, y, 226, 4.4, 4.4, "spine_05"), (x, y, 226.5, 6.4, 6.4, "spine_05"), (x, y, 231, 6.4, 6.4, "spine_05")], 7, up=(0, -1, 0), plane=(0, 0, 1), mirror=True, caps=(None, 1), size=(30, 30), skip=True)
    beads(m, 1.5, 15, 5.2, (212, 176), (12, -34))
    skirt(m, [(152, -2, 29, 23, 21), (110, -2, 41, 31, 31), (40, 0, 50, 36, 40)], 14, part="robe", jag=9, fn=7, fr=[0, 2])
    skirt(m, [(153, -2, 31, 25, 23), (118, -2, 42.5, 32.5, 32), (74, -1, 49, 37, 38)], 14, part="sash", jag=16, arc=(20, 300), skip=True)
    sleeve(m, 1.42, 16, jag=7, n=8, mirror=False, side="l")
    rope_belt(m, 1.22, 1.22, 151, 13)
    # The rest of the chain: over both shoulders and round the arms.
    for s in (1, -1):
        m.limb("chain", [(s * x, y, z, 3.4, 3.4, "spine_05") for x, y, z in curve([(4, -30, 172), (20, -29, 190), (33, -14, 212), (34, 8, 219), (24, 27, 204), (6, 30, 178)], 9)], 4, up=(0, 0, 1), size=(16, 130), skip=True)
    a0 = np.array((52.5, -3.5, 163.5))
    for t in (0, 7, 14):
        circle(m, "links", a0 + FORE * t, FORE, 13. - t * .10, 3.2, "lowerarm_l", 7, 4, skip=True, size=(14, 60))
        circle(m, "links", (a0 + FORE * t) * (-1, 1, 1), FORE * (-1, 1, 1), 13. - t * .10, 3.2, "lowerarm_r", 7, 4, skip=True, size=(14, 60))
    p = [C + D * t for t in (-9, 2, 13, 23)]
    m.chain("link", p, "hand_r", 4.6, size=(16, 40))
    if m.far:
        m.limb("link", [(*(C - D * 6), 2.4, 2.4, "hand_r"), (*(C + D * 24), 2.4, 2.4, "hand_r")], 3, size=(16, 40), fn=3)
    m.limb("bell", [(*(C + D * t), r, r, "hand_r") for t, r in ((20, 3.6), (25, 4.4), (26, 9), (30, 17), (38, 20.5), (66, 23), (82, 26), (90, 29), (94, 28))], 14, up=(0, -.6, .7), caps=(1, None), size=(190, 110), fn=7, fr=[0, 3, 5, 8], big=1.4)
    m.mouth("inside", C + D * 94, D, 28, 24, "hand_r", n=14, size=(50, 40))


def torso_p(q):
    L.skin(q), muscles(q, L.K[1], L.K[2], .9)
    f = np.where(q.N[:, 1] < 0, 1, -1)
    d, _ = line(np.c_[q.x, q.z], [(34, 212), (-22, 150)])
    side = (q.x - 34) * (150 - 212) - (q.z - 212) * (-22 - 34)
    over(q, step(0, 60, -side), lambda q: cloth(q, *OR, 7, 4, .9)), L.trim(q, np.where(d < 4, d, 99), 1.8)


PAINT = dict(torso=torso_p, arm=lambda q: (L.skin(q), [over(q, step(.03, .025, np.abs(q.T - t)), L.metal) for t in (.30, .40)]), hand=L.hand, thumb=L.skin, leg=lambda q: (L.skin(q), over(q, step(.62, .63, q.T), lambda q: tone(q, "#b9a584", "#6a5540", "#ead9b8", 3)), q.mix(INK, .7 * step(.36, .46, np.abs((q.T * 26 + q.S) % 1 - .5)) * step(.62, .63, q.T))), foot=L.sandal,
             head=lambda q: (man_p(q, L, TEAL, 1., R, old=True, brow="#8b8f96") if False else (L.skin(q), head_space(q, R), human_face(q, L.K[1], L.K[2], TEAL, 1., "#7a4038", r=2.1), brush(q, [(1.6, -17, 245), (6, -15, 247.6), (11, -11, 246)], 1.8, "#a9adb3", 1.), [dot(q, (x, -9, 259), 1., "#5b3022", .9) for x in (2.4, 7)], [brush(q, [(1.5, -16, z), (9, -13, z + .6)], .6, L.K[1], .7) for z in (250.5, 253.5)])), nose=L.skin, beard=lambda q: beard_p(q, ("#a5a9ae", "#54585f", "#e6e9ec")),
             yoke=lambda q: (metal(q, *IRON, 5, "#8a5a38", .4), [L.trim(q, (q.T - t) * 50, 1.6) for t in (.34, .9)], rivets(q, q.S * 170, (q.T - .62) * 50, 12.1, 2., BRASS[0])), valve=lambda q: brass(q, 4), beads=lambda q: beads_p(q, 20), robe=lambda q: (cloth(q, *INDIGO, 13, 4, 1.), torn(q, "#6b4a3a", .8)), sash=lambda q: (cloth(q, *OR, 12, 5, 1.), torn(q, "#6b3a1c", .8), L.trim(q, (np.abs(q.S - .5) - .37) * 220, 1.6)), sleeve=lambda q: (cloth(q, *OR, 6, 3, .9), torn(q, "#6b3a1c", .75)), belt=rope_p, knot=lambda q: cord_p(q, 6), chain=lambda q: chain_p(q, 16), links=lambda q: chain_p(q, 7), link=lambda q: metal(q, *IRON, 3),
             bell=lambda q: (metal(q, *BZ, 6, "#5f9a86", .12), [L.trim(q, (q.T - t) * 110, 1.6) for t in (.28, .50, .54, .86, .97)], rivets(q, q.S * 180, ((q.T * 110) % 7) - 3.5 + 40 * ((q.T < .30) | (q.T > .48)), 11.25, 2.2, GOLD[0]), q.mix(INK, .8 * step(.45, .485, np.abs(q.S * 4 % 1 - .5)) * step(.55, .56, q.T) * step(.85, .84, q.T))), inside=lambda q: q.base("#191712"))
make_monster("bell_monk", "hero", 270, (3500, 400), shape, PAINT, apart=("bell", "inside", "link", "valve"))
