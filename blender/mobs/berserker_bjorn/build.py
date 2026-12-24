"""Berserker Bjorn: a bare-chested giant under a brown bear skin, the bear's head as his hood, with a huge axe."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=STEEL, skin=MAN, trim=("#8c98a2", "#e4eef2"), leather=HIDES, crack=0)
PANTS = ("#4a4038", "#1f1915", "#7c6d5e")
FUR = ("#5c3a25", "#27160f", "#8d6039")


def shape(m):
    torso(m, 1.12, 1.05, BIG, n=16, big=1.4)
    arms(m, 1.58, n=10)
    fists(m, 1.5)
    legs(m, 1.36, n=10)
    feet(m, 1.45)
    human_head(m, 1.06, 12, dy=1)
    beard(m, 1.05, 36, 1.0, 9)
    # The bear's head on top of his own.
    st = [(17, 240, 14, 16, 18), (8, 251, 19, 17, 14), (-4, 255, 18.5, 15.5, 11), (-13, 254, 13.5, 11.5, 8.5), (-23, 252, 11.4, 9.4, 6.8), (-30, 251.4, 9.4, 7.6, 5.6)]
    m.limb("bear", [(0, y, z, a, b, "head", dict(bb=c)) for y, z, a, b, c in st], 12, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, 1.6), size=(150, 90), fn=6, fr=[0, 1, 3, 5])
    m.limb("bearear", [(15, 3, 264, 6, 3, "head"), (17.5, 3, 270, 7.4, 3, "head"), (19, 3, 275, 5, 1.8, "head")], 6, mirror=True, up=(0, -1, 0), caps=(None, 1), size=(26, 18), skip=True)
    if not m.far:
        for x, y, l in ((5.4, -31, 9), (7.4, -25, 5), (9, -19, 5)):
            m.horn("tooth", [(x, y, 247.4, 1.8), (x * .97, y + .4, 247.4 - l, .15)], on("head"), n=4, size=(10, 10))
    # The skin hangs from the hood over shoulders and back.
    m.limb("hood", [(0, 2, 254, 17.6, 14, "head", dict(bb=17)), (0, 3, 238, 18.6, 13, "head", dict(bb=18)), (0, 4, 222, 24, 14, {"neck_01": .6, "spine_05": .4}, dict(bb=19)), (0, 4, 208, 38, 18, "spine_05", dict(bb=24))], 14, plane=(0, 0, -1), arc=(52, 308), both=True, size=(110, 60), fn=6, fr=[0, 3])
    m.limb("pelt", [(0, 6, 218, 25, 14, None), (0, 8, 206, 44, 21, None), (0, 13, 180, 45, 25, None), (0, 22, 130, 43, 26, None), (0, 30, 70, 40, 24, None)], 14, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-102, 102), both=True, jag=28, size=(130, 130), fn=4, fr=[0, 2, 4], big=1.1)
    skirt(m, [(147, -2, 28, 21, 20), (124, -2, 33, 24, 23), (92, -3, 37, 27, 26)], 14, jag=26, fn=6)
    belt(m, 1.16, 1.1, True, 149, 18)
    cuffs(m, 54, 14.4, n=8)
    m.dish("brooch", (22, -19, 206), (.3, -.9, .4), 7, 7, 3, on("clavicle_l"), n=8, rings=(0, .7, 1), lip=2, mirror=True, skip=True, size=(18, 18))
    axe(m, "hand_r", C, (-.62, -.52, .52), (-.35, -.1, -1), 58, 44, 3.2, 2.05, thick=3)


def bear_p(q):
    coat(q, FUR, 3, size=1.8, k=.25)
    q.mix("#a87d52", .7 * step(-17, -25, q.y))
    dot(q, (0, -33, 254), 4.4, INK, stretch=(1.2, 1.2, .9))
    eyes(q, (9.4, -16.4, 260), 1.6, "#1c1210", "#8a6a50", stretch=(1.2, 1.5, .9), glows=0, big=1.8)
    brush(q, [(3, -20, 262), (9, -15, 265), (14, -8, 265)], 1.6, FUR[1], .8)
    brush(q, [(0, -34, 250), (0, -33, 246.6)], .8, INK)
    q.mix(INK, .9 * step(-.75, -.92, q.N[:, 2]) * step(-8, -12, q.y))


def face_p(q):
    viking(q, L, "#5a7f94", 0, 1.06, cap=False, mask=False, hairs=("#5a3622", "#24130c", "#8d5c3a"))
    brush(q, [(1.6, -17, 244), (5, -15.5, 245.8), (10, -11, 245)], 1.6, "#4a2a1a", 1.)


br = lambda q: hair(q, FUR, 16, 5, 5)
PAINT = dict(torso=lambda q: (L.chest(q, 0, ()), brush(q, [(6, -25, 192), (15, -24, 184)], .9, "#8a3e34"), brush(q, [(9, -25, 194), (18, -24, 187)], .9, "#8a3e34")), arm=lambda q: (L.arm(q, 0, 1.), L.wraps(q, .58)), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1, PANTS), L.wraps(q, .58)), foot=lambda q: (L.hide(q), mace_rings(q, (.4, .65), .014)),
             head=face_p, nose=L.skin, beard=lambda q: beard_p(q, ("#7a4a2c", "#321a10", "#b47a4c"), 9, (.62, .8)), bear=bear_p, bearear=lambda q: (coat(q, FUR, 5), q.mix(FUR[1], .8 * step(.2, .08, np.abs(q.S - .5)))), tooth=lambda q: bone(q, "#f0e4c8", "#8f7a5c", "#fffbf0"), hood=br, pelt=br,
             skirt=lambda q: (cloth(q, *HIDES, 9, 4, .9), torn(q, HIDES[1])), belt=lambda q: L.belt(q, 22), buckle=L.plate, cuff=lambda q: hair(q, PALE, 10, 3, 1), brooch=L.plate, pole=lambda q: pole_p(q, L, (.28, .56)), axe=lambda q: (axe_p(q, L), q.mix(INK, .5 * step(1., .4, np.abs(np.hypot((q.S - .42) * 26, (q.T - .5) * 38) - 5)))))
make_monster("berserker_bjorn", "hero", 260, (3500, 400), shape, PAINT, apart=("axe", "pole", "bearear"))
