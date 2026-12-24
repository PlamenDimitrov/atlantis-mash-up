"""Organ Player: a thin masked man in a blue coat with a whole pipe organ on his back and its keyboard before his belly."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

CO = ("#34518c", "#14213f", "#86a9e4")
L = Look(metal=BRASS, skin=PORC, trim=GOLD, leather=BROWN_, crack=0)
TR = ("#5a5350", "#262120", "#978d86")
S5, S3 = "spine_05", "spine_03"


def shape(m):
    torso(m, .98, .96, MAN_, n=16)
    arms(m, .94, 10, fore=1.02)
    for s in "lr":
        open_hand(m, 1.2, s, 2)
    legs(m, .94, 10, low=1.15)
    feet(m, 1.12)
    human_head(m, 1.12, 14)
    collar_up(m, 1.1, 1.08, 224, skip=True)
    skirt(m, [(151, -2, 19, 14.6, 14.6), (118, -2, 27, 20, 23), (62, 2, 33, 22, 32)], 12, part="coat", arc=(40, 320), jag=14, fn=5, fr=[0, 2])
    m.dish("knee", (17.4, -11.5, 73), (.1, -1, .12), 8, 10, 4, on("calf_l"), n=8, rings=(0, 1), lip=3, mirror=True, skip=True)
    # The organ.
    m.limb("case", [(0, 31, z, a, b, S5, dict(bb=b)) for z, a, b in ((150, 30, 9), (154, 36, 12), (192, 38, 12), (196, 41, 14), (201, 41, 14))], 8, up=(0, 1, 0), plane=(0, 0, 1), caps=(0, 0), e=.35, size=(170, 60), big=1.1, fn=4, fr=[0, 4])
    hs = [330, 316, 298, 276, 252]
    for i, h in enumerate(hs):
        x, r = i * 8.8, 4.8
        st = [(x, 31, 200, r * .5, r * .5, S5), (x, 31, 208, r, r, S5), (x, 31, h, r, r, S5), (x, 31, h - 5, r * .72, r * .72, S5)]
        m.limb("pipe", st, 7, up=(0, -1, 0), plane=(0, 0, 1), mirror=i > 0, caps=(None, 0), size=(34, 150), fn=3, fr=[1, 2], skip=i in (1, 3))
    gear(m, "cog", (35, 18, 212), (.25, -.95, .2), 14, on(S5), 10, 2.4, 5, mirror=True, skip=True, back=True)
    m.limb("tube", [(x, y, z, 3, 3, S5) for x, y, z in curve([(26, 45, 170), (34, 52, 182), (30, 50, 208), (20, 40, 220)], 7)], 6, up=(0, 0, 1), size=(20, 60), skip=True)
    m.dish("dial", (0, 44, 176), (0, 1, .1), 10, 10, 2, on(S5), n=10, rings=(0, 1), lip=3, skip=True, size=(28, 28))
    # Keyboard close to the belly; bellows behind the hips.
    m.limb("board", [(x, -29.5, 151, 5.4, 11.5, S3) for x in (-32, -31, 31, 32)], 8, up=(0, -1, 0), caps=(0, 0), e=.3, size=(60, 100), fn=4, fr=[0, 3])
    for z, y, ry in ((157.2, -30.5, 9.6),):
        m.dish("keys", (0, y, z), (0, 0, 1), 0, 0, .2, on(S3), corners=[(-29, -ry), (29, -ry), (29, ry), (-29, ry)], rings=(0, 1), up=(0, 1, 0), size=(110, 38), fn=4)
    m.limb("stand", [(0, -46, 164, 30, 1.4, S3), (0, -41, 156, 30, 1.6, S3)], 4, up=(0, -1, .3), plane=(0, 0, -1), caps=(0, 0), e=.3, size=(66, 14), skip=True)
    m.limb("arm_b", [(29, -30, 151, 2.6, 2.6, S3), (29, 0, 155, 2.6, 2.6, S3), (27, 22, 160, 2.6, 2.6, S3)], 5, up=(0, 0, 1), mirror=True, size=(16, 60), skip=True)
    m.limb("bellows", [(28, 34, 160, 5, 7, S5), (30, 34, 160, 6, 9, S5), (52, 36, 163, 9, 19, S5), (56, 36, 163, 9, 20, S5)], 8, up=(0, 0, 1), mirror=True, caps=(0, 0), e=.4, size=(100, 50), fn=4, fr=[0, 3])


def torso_p(q):
    cloth(q, *CO, 6, 2, .7)
    f, x, z = step(.25, .05, q.N[:, 1]), np.abs(q.x), q.z
    w = 4 + .26 * (z - 146)
    k = f * step(w + .5, w - .5, x)
    over(q, k, lambda q: tone(q, "#7a6c5c", "#352c26", "#b5a48d", 4, 8, .7)), q.mix(INK, .9 * k * step(.8, .3, x)), rivets(q, z, np.where(k > .5, x - 3, 99), 7, 1.1, GOLD[1])
    u = f * step(10, 9, x + .5 * (212 - z)) * step(184, 186, z)
    over(q, u, lambda q: tone(q, "#ddd8cc", "#8f8a86", "#ffffff", 4, 5, .8)), q.mix("#8f8a86", .8 * u * step(.35, .45, np.abs((z + 1.2 * x) / 5 % 1 - .5)))
    L.trim(q, np.where(f > .5, x - w, 99), 1.2)
    d = np.abs(x - 19 - .05 * (z - 180))
    over(q, f * step(2.6, 2.2, d) * step(170, 172, z), L.hide)


def pipe_p(q):
    metal(q, "#d0a044", "#5f3f1a", "#fff3bc", 4, k=.9)
    s = np.abs(q.S - .5)
    q.mix("#fff6cc", .75 * step(.09, .03, np.abs(q.S - .40))), q.mix("#5f3f1a", .6 * step(.3, .45, s))
    q.mix(INK, step(.96, .965, q.T)), L.trim(q, (q.T - .92) * 130, 1.1), L.trim(q, (q.T - .11) * 130, 1.)
    q.mix(INK, .95 * step(1, .85, np.hypot(s / .11, (q.T - .2) / .035)))


def case_p(q):
    brass(q, 3)
    [L.trim(q, (q.T - t) * 60, 1.4) for t in (.18, .72)], rivets(q, q.S * 170, (q.T - .24) * 60, 12, 1.4, GOLD[1])
    b = step(.3, .6, np.abs(q.N[:, 1])) * step(.26, .28, q.T) * step(.66, .64, q.T)
    q.mix(COPPER[0], .8 * b * step(.42, .38, np.abs(q.x / 13 % 1 - .5))), q.mix(BRASS[1], .8 * b * step(.05, .03, np.abs(np.abs(q.x / 13 % 1 - .5) - .41)))


def keys_p(q):
    x, y = q.S * 26, q.T
    q.base("#f3eee0"), q.mix("#8d8579", .5 * step(.6, 1, y)), q.mix(INK, step(.40, .47, np.abs(x % 1 - .5)))
    n = np.floor(x + .5) % 7
    q.mix("#1c1a20", step(.30, .24, np.abs((x + .5) % 1 - .5)) * step(.62, .58, y) * ((n != 0) & (n != 3)))
    L.trim(q, (np.abs(q.T - .5) - .47) * 20, .8)


PAINT = dict(torso=torso_p, arm=lambda q: sleeve_p(q, CO, NAVY, at=.76), hand=lambda q: porcelain(q, 7, .3), finger=lambda q: (porcelain(q, 8, 0), q.mix(PORC[1], .7 * step(.06, .02, np.abs(q.T - .45)))), leg=lambda q: (cloth(q, *TR, 4, 3, .7), over(q, step(.56, .57, q.T), lambda q: metal(q, *IRON, 4)), L.trim(q, (q.T - .56) * 110, 1.4), L.trim(q, (q.T - .95) * 110, 1.4)), foot=shoe_p, knee=L.plate,
             head=lambda q: mask_p(q, 1.12, ("#4a3a34", "#1f1614", "#8a7266"), "#2a2c3a", 0, "#9a5a5e"), nose=lambda q: porcelain(q, 2, 0), collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 16, 1.1)), coat=lambda q: (coat_hem(q, CO, n=8), L.trim(q, np.where(q.y > 5, q.x, 99), 1.)), case=case_p, pipe=pipe_p, cog=gear_p, cog_back=lambda q: brass(q, 5), tube=lambda q: (metal(q, *COPPER, 4), mace_rings(q, (.15, .85), .03, BRASS[2])), dial=lambda q: clock_p(q, 2, 10),
             board=lambda q: (wood(q, "#7d4c2c", "#371d12", "#bb8150"), L.trim(q, (np.abs(q.T - .5) - .46) * 90, 1.6), L.trim(q, (q.S - .5) * 50, .9)), keys=keys_p, stand=lambda q: brass(q, 4), arm_b=L.metal, bellows=lambda q: (L.hide(q), q.mix(INK, .9 * step(.32, .46, np.abs(q.T * 9 % 1 - .5))), q.mix(BROWN_[2], .6 * step(.15, .03, np.abs(q.T * 9 % 1 - .5))), over(q, step(.16, .15, q.T) + step(.80, .81, q.T), lambda q: brass(q, 4))))
make_monster("organ_player", "hero", 230, (3500, 400), shape, PAINT, apart=("pipe", "case", "tube"))
