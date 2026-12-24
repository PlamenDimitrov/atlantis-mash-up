"""Wind-Up Soldier: a tin soldier in bright blue with white cross belts, a tall hat, a golden key in his back and a musket."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

L = Look(metal=BRASS, skin=("#e0a683", "#8a5241", "#fbd8bb"), trim=GOLD, leather=CREAM, crack=0)
WH = ("#e6e2d8", "#8f8a86", "#ffffff")
D = unit((-.05, -.04, 1))


def shape(m):
    torso(m, 1.02, 1., MAN_)
    arms(m, 1.04, fore=1.08)
    fists(m, 1.2)
    legs(m, 1.04, low=1.2)
    feet(m, 1.22)
    human_head(m, 1.14, 12)
    crown(m, [(247, 13.4, 13.8, 15.6), (252, 13.8, 14.2, 15.8), (276, 17, 17.4, 18.4), (280, 17.4, 17.8, 18.8)], 1.14, top=1.4, fr=[0, 3], size=(110, 56), fn=5)
    m.limb("visor", [(0, -9, 250.5, 15.8, 7.4, "head", dict(bb=2)), (0, -12, 248.6, 13.6, 13, "head", dict(bb=2))], 8, plane=(0, 0, -1), arc=(-92, 92), both=True, size=(40, 16), skip=True)
    m.limb("plume", [(0, -20, 276, 2.6, 2.4, "head"), (0, -21, 287, 4, 3.4, "head"), (0, -20.5, 296, .4, .4, "head")], 6, size=(24, 26), skip=True)
    epaulets(m)
    skirt(m, [(150, -2, 20.5, 15.6, 15), (132, -2, 25, 18.5, 19), (106, -3, 30, 22, 23)], 12, fn=5)
    skirt(m, [(120, 0, 26, 20, 22.5), (72, 5, 27, 20, 27)], 6, part="tails", arc=(112, 248), skip=True)
    belt(m, .86, .86, True, 150, 9)
    key(m, (0, 14, 184), 1.4, long=12)
    w = "hand_r"
    m.limb("stock", [(*(C + D * t + (0, y, 0)), a, b, w) for t, y, a, b in ((-128, 5, 3.4, 10), (-98, 3, 3.4, 7), (-78, 1, 2.8, 4.4), (-20, 0, 3, 4.4), (66, 0, 2.6, 3))], 6, up=(0, -1, 0), caps=(0, 0), size=(40, 200), fn=3, fr=[0, 2, 4])
    m.limb("barrel", [(*(C + D * t + (0, -3.6, 0)), 1.9, 1.9, w) for t in (-62, 88)], 5, caps=(None, 0), size=(14, 120), skip=True)
    m.limb("bayonet", [(*(C + D * 80 + (0, -3.6, 0)), 1.6, 2.4, w), (*(C + D * 96 + (0, -4.5, 0)), 1.5, 3.2, w), (*(C + D * 142 + (0, -4.5, 0)), .2, .2, w)], 4, size=(14, 50), fn=3, fr=[0, 2])
    m.limb("lock", [(*(C + D * -58 + (-2.8, -2, 0)), 2, 3, w), (*(C + D * -46 + (-3.4, -4, 0)), 2.2, 4, w)], 5, caps=(1, 1), size=(14, 14), skip=True)


def torso_p(q):
    cloth(q, *BLUE, 6, 2, .6)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    for h in (166, 174, 182, 190):
        edge(q, np.where((f > .5) & (x < 14 - .1 * (190 - h)), z - h, 99), .9, *GOLD)
        dot(q, (14, -16, h), 1.7, GOLD[1], stretch=(1, 9, 1))
    for s in (1, -1):
        d, _ = line(np.c_[q.x * s, z], [(24, 212), (0, 181), (-23, 150)])
        q.mix(INK, .9 * step(5.4, 4.7, d)), over(q, step(4.4, 4., d), lambda q: tone(q, *WH, 3, 8, .6))
    edge(q, z - 211, 1.2, *GOLD), over(q, step(211, 213, z), lambda q: cloth(q, *BLUE, 6, 2, .6))
    edge(q, np.where(f > .5, x, 99) * step(210, 213, z) + 99 * step(213, 210, z), 1., *GOLD)


def hat_p(q):
    cloth(q, *BLUE, 3, 6, .3)
    q.mix(BLUE[2], .5 * step(.4, .9, q.N[:, 2]))
    for t in (.10, .80):
        edge(q, (q.T - t) * 48, 1.4, *GOLD)
    d = np.hypot(q.x, q.z - 263.5 - (q.z.mean() - q.z.mean()))
    f = step(0, -.3, q.N[:, 1])
    q.mix(INK, f * step(8.4, 7.6, d)), over(q, f * step(7.4, 6.8, d), lambda q: metal(q, *BRASS, 2)), q.mix(GOLD[1], f * step(.9, .4, np.abs(d - 4)))


PAINT = dict(torso=torso_p, arm=lambda q: sleeve_p(q, BLUE, NAVY), hand=lambda q: (tone(q, *WH, 7), fist_lines(q, WH[1])), thumb=lambda q: tone(q, *WH, 7), leg=lambda q: boots_p(q, L, .54, BLUE, GOLD), foot=shoe_p,
             head=lambda q: man_p(q, L, r=1.14, moustache="#3a2016", cheeks="#e0675a"), nose=L.skin, hat=hat_p, visor=lambda q: (metal(q, *BLACK, 3), edge(q, (q.T - .93) * 16, .9, *GOLD)), plume=lambda q: metal(q, *BRASS, 5), epaulet=epaulet_p,
             skirt=lambda q: (cloth(q, *BLUE, 9, 4, .8), edge(q, (q.T - .95) * 46, 1.3, *GOLD), edge(q, np.where(q.y < 0, q.x, 99), 1., *GOLD)), tails=lambda q: (coat_hem(q, BLUE, n=4), edge(q, (q.S - .5) * 60, 1.2, *GOLD)), belt=lambda q: tone(q, *WH, 3, 8, .6), buckle=L.plate, key=key_p, stem=L.metal,
             stock=lambda q: (wood(q, "#80482c", "#3a1c12", "#bb7a4c"), [L.trim(q, (q.T - t) * 200, 1.6) for t in (.02, .62, .8, .95)]), barrel=lambda q: steel(q), bayonet=lambda q: steel(q, "#a9b6bf", "#4d5862", "#f4fafc"), lock=L.metal)
make_monster("wind_up_soldier", "hero", 190, (2300, 250), shape, PAINT, apart=("hat", "visor", "plume", "stock", "barrel", "bayonet", "lock"))
