"""Kitsune Inquisitor: a priest in a white and red robe with a white fox mask, a ring staff and a glowing paper seal."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

WI = ("#a2323a", "#431218", "#e88478")
L = Look(metal=BRASS, skin=SKIN, trim=GOLD, leather=BROWN_, crack=0)
R = 1.14


def shape(m):
    torso(m, 1.0, 1., MAN_)
    arms(m, .94, 7, fr=(0, 4, 7))
    sleeve(m, 1.08, 22, jag=0, n=8, wide=1.05)
    fists(m, 1.12)
    shins(m, .92)
    feet(m, 1.14)
    f = lambda h: FH(h, R)
    human_head(m, R, 11, nose=False)
    m.limb("snout", [(0, -13 * R, f(238), 6.4, 5.4, "head"), (0, -21 * R, f(236.4), 4.4, 3.6, "head"), (0, -27 * R, f(235.6), 2.4, 2.2, "head")], 7, up=(0, 0, 1), caps=(None, 1), size=(40, 26), skip=True, big=1.4)
    m.horn("ear", [(8 * R, -8, f(256), 6), (10 * R, -7, f(266), 4.4), (12.4 * R, -6, f(280), .3)], on("head"), n=4, size=(30, 34), fr=[0, 2])
    m.limb("cowl", [(0, 0, f(264), 9 * R, 7 * R, "head", dict(bb=10 * R)), (0, 0, f(256), 15 * R, 11 * R, "head", dict(bb=17 * R)), (0, 0, f(243), 16.4 * R, 11.6 * R, "head", dict(bb=20 * R)), (0, 0, f(229), 15 * R, 10 * R, {"head": .7, "neck_01": .3}, dict(bb=17 * R))], 11, plane=(0, 0, -1), arc=(44, 316), both=True, caps=(3, None), size=(110, 60), fn=5, fr=[1, 3])
    fur_collar(m, .82, .98, 204, 0, 12, "scarf", 6, skip=True)
    m.limb("cape", [(0, 10, 212, 20, 11, None), (0, 15, 180, 26, 15, None), (0, 22, 128, 31, 19, None), (0, 30, 74, 36, 22, None)], 8, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-74, 74), both=True, jag=14, size=(90, 110), skip=True)
    skirt(m, [(58, -1, 32, 24, 27), (22, 0, 38, 27, 31)], 13, part="under", skip=True)
    skirt(m, [(151, -2, 20.6, 16, 16), (112, -2, 33, 25, 27), (46, -1, 41, 30, 35)], 14, part="robe", jag=7, fn=6, fr=[0, 2])
    m.limb("tabard", [(0, -20, 152, 8, 1.6, "pelvis"), (0, -27.5, 112, 8, 1.6, {"pelvis": .5, "thigh_l": .25, "thigh_r": .25}), (0, -32, 84, 8.6, 1.6, {"pelvis": .4, "thigh_l": .3, "thigh_r": .3})], 4, up=(0, -1, 0), e=.3, caps=(None, 0), size=(24, 70), skip=True)
    belt(m, .86, .88, False, 151, 13)
    beads(m, 1.06, 11, 3.4)
    D = unit((-.05, -.03, 1))
    m.limb("staff", [(*(C + D * t), r, r, "hand_r") for t, r in ((-128, .5), (-118, 3.4), (-116, 2.4), (98, 2.4))], 6, size=(16, 220), fn=3, fr=[0, 1, 3])
    o = C + D * 114
    circle(m, "ring", o, (0, 1, .05), 16, 2.6, "hand_r", 12, 5, size=(22, 120), fr=[0, 4, 8, 12], up0=tuple(D))
    for a in (0, 70, 290):
        d = D * math.cos(rad(a)) + np.array((1, 0, 0)) * math.sin(rad(a))
        m.horn("tip", [(*(o + d * 17), 3 if a else 4), (*(o + d * (24 if a else 34)), .3)], on("hand_r"), n=4, mirror=False, skip=a > 0, size=(14, 16))
    m.limb("tip", [(*(o - D * 15), 3.4, 3.4, "hand_r"), (*(o + D * 2), 4.4, 4.4, "hand_r"), (*(o + D * 15), 1.8, 1.8, "hand_r")], 5, up=(0, -1, 0), skip=True)
    for s in (1, -1):
        circle(m, "loop", o + D * -15 + np.array((9 * s, 0, -7)), (0, 1, 0), 5, 1.3, "hand_r", 6, 3, skip=True, size=(12, 40))
    d = unit((.30, -.25, -1))
    m.slab("seal", [(-8, 0), (8, 0), (8, 34), (0, 32), (-8, 35)], HAND + (4, -3, -4), unit(np.cross(d, (.2, -1, .3))), d, .8, on("hand_l"), size=(30, 60), skip=True, big=1.3)


def torso_p(q):
    cloth(q, *WHITE_, 6, 2, .7)
    f, x, z = step(.2, 0, q.N[:, 1]), q.x, q.z
    over(q, step(17, 18, np.abs(x)) * step(186, 188, z), lambda q: cloth(q, *WI, 6, 4, .7)), L.trim(q, np.where(z > 187, np.abs(x) - 17.5, 99), 1.)
    for s in (1, -1):
        d, _ = line(np.c_[x * s, z], [(12, 214), (-4, 178), (-12, 150)])
        over(q, f * step(3.4, 3, d), lambda q: tone(q, *WI, 3)), L.trim(q, np.where(f > .5, np.abs(d - 3.4), 99), .7)


def head_p(q):
    porcelain(q, 2, 0)
    head_space(q, R)
    f = step(0, -2, q.y)
    dot(q, (5, -14, 243), 4.6, "#c2392e", .9, stretch=(1.4, 1.4, .7)), eyes(q, (5, -14.5, 243), 2.0, "#ffb52a", "#fff2b0", stretch=(1.5, 2, .6), glows=1., big=1.35)
    brush(q, [(2, -16, 246), (7, -14, 248.6), (11, -10, 252)], 1.2, "#c2392e", 1.), dot(q, (0, -15, 253), 2.4, "#c2392e", 1., stretch=(.8, 2, 1.8))
    for z0 in (233, 236):
        brush(q, [(6.6, -14, z0), (11, -8, z0 + 2.4)], .9, "#c2392e", 1.)
    q.mix(INK, .85 * f * step(.6, .2, np.abs(q.z - 230.4 - .16 * np.abs(q.x))) * step(8, 7, np.abs(q.x)))


white = lambda q, n=6, s=3: cloth(q, *WHITE_, n, s, .8)
PAINT = dict(torso=torso_p, arm=lambda q: (tone(q, *CHAR, 3), over(q, step(.5, .49, q.T), lambda q: cloth(q, *WI, 5, 3, .7))), sleeve=lambda q: (white(q), over(q, step(.80, .81, q.T), lambda q: cloth(q, *WI, 6, 3, .6)), L.trim(q, (q.T - .80) * 46, 1.2), L.trim(q, (q.T - .97) * 46, 1.)), hand=L.hand, thumb=L.skin, leg=lambda q: white(q, 4), foot=lambda q: (tone(q, *WHITE_, 7), q.mix("#8e2c2c", step(.05, .03, np.abs(np.abs(q.S - .5) - .12)) * step(.4, .5, q.T))), head=head_p,
             snout=lambda q: (porcelain(q, 3, 0), q.mix(INK, step(.88, .92, q.T)), q.mix(INK, .8 * step(.025, .01, np.abs(np.abs(q.S - .5) - .24)))), ear=lambda q: (porcelain(q, 3, 0), q.mix("#c2392e", step(.17, .14, np.abs(q.S - .5)) * step(.1, .2, q.T))), cowl=lambda q: (cloth(q, *CHAR, 8, 4, .9), over(q, step(.03, .025, np.abs(q.T - .42)), lambda q: tone(q, *WI, 3))), scarf=lambda q: cloth(q, *CHAR, 9, 5, 1.), cape=lambda q: (cloth(q, *CHAR, 6, 5, 1.), q.mix(CHAR[2], .4 * step(.9, 1, q.T))),
             under=lambda q: (cloth(q, *WI, 17, 5, 1.), L.trim(q, (q.T - .9) * 36, 1.)), robe=lambda q: (white(q, 11, 4), torn(q, "#b08a5c", .55, .85), L.trim(q, (q.T - .95) * 104, 1.3), over(q, step(.045, .043, np.abs(np.abs(q.S - .5) - .12)), lambda q: cloth(q, *WI, 9, 4, .8)), [L.trim(q, (np.abs(np.abs(q.S - .5) - .12) - .045) * 200, .8)]), tabard=lambda q: (cloth(q, *CHAR, 2, 4, .8), L.trim(q, (q.T - .95) * 70, 1.2)), belt=lambda q: (tone(q, *WI, 3), q.mix(INK, .7 * step(.36, .46, np.abs(q.T * 3 % 1 - .5))), over(q, step(.12, .10, np.abs(q.S - .5)), lambda q: tone(q, *CHAR, 3))), beads=beads_p,
             staff=lambda q: (wood(q, "#6d4330", "#2d1812", "#a8724e"), over(q, step(.55, .56, q.T) * step(.74, .73, q.T), lambda q: tone(q, *WI, 3)), [L.trim(q, (q.T - t) * 220, 1.8) for t in (.06, .55, .74, .88)]), ring=lambda q: brass(q, 3), tip=lambda q: brass(q, 4), loop=lambda q: brass(q, 5), seal=seal_p)
make_monster("kitsune_inquisitor", "hero", 190, (2300, 250), shape, PAINT, apart=("ear", "staff", "ring", "tip", "loop", "seal"))
