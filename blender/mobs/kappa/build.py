"""Kappa: a bright green river imp with a big turtle shell, a beak, a bowl of water on his head and a bamboo spear."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

GR = ("#4fae5a", "#17502f", "#b6f08c")
BE = ("#c2cf86", "#6d7a40", "#f2f6c0")
SH = ("#7d8a3e", "#2e3718", "#c9d27c")
L = Look(metal=BRASS, skin=GR, trim=GOLD, leather=BROWN_, crack=0)
R = 1.3
FAT = [(z, y, a * .98, f * 1.12, b) for z, y, a, f, b in MAN_]


def shape(m):
    f = lambda h: FH(h, R)
    torso(m, 1.12, 1.1, FAT)
    arms(m, 1.10, fore=1.18)
    fists(m, 1.4, side="r")
    open_hand(m, 1.42, "l", 4)
    legs(m, 1.22, 8, low=1.1)
    feet(m, 1.5)
    for x in (-7, 0, 7):
        m.horn("toe", [(22 + x, -33, 4.6, 3.4), (23 + x * 1.3, -48, 3.4, 2.2), (23 + x * 1.4, -54, 2.4, .4)], on("ball_l"), n=4, size=(14, 18), up=(0, 0, 1), skip=True)
    human_head(m, R, 12, nose=False)
    m.limb("beak", [(0, -12 * R, f(235), 8, 5, "head", dict(bb=4)), (0, -20 * R, f(234), 6, 4.4, "head", dict(bb=3.4)), (0, -28 * R, f(230.5), 1.6, 1.6, "head")], 8, up=(0, 0, 1), caps=(None, 1), size=(50, 30), fn=4, fr=[0, 2], big=1.4)
    m.dish("eyeball", (6.2 * R, -14.4 * R, f(244)), (.4, -.9, .15), 6.4, 6.4, 4, on("head"), n=9, rings=(0, .6, 1), lip=2, mirror=True, skip=True, size=(24, 24), big=1.4)
    m.horn("ear", [(13 * R, 0, f(243), 5.4), (17.5 * R, 2, f(248), 3.6), (23 * R, 5, f(254), .3)], on("head"), n=4, size=(24, 26), skip=True)
    m.limb("fringe", [(0, -2.6 * R, f(264), 9.6 * R, 9.6 * R, "head"), (0, -2.6 * R, f(262), 14 * R, 14.6 * R, "head", dict(bb=15 * R)), (0, -2.6 * R, f(251), 16.6 * R, 17 * R, "head", dict(bb=19 * R))], 14, plane=(0, 0, -1), jag=6, both=True, size=(150, 30), fn=6, fr=[0, 2])
    m.limb("bowl", [(0, -2.6 * R, f(261), 9 * R, 9 * R, "head"), (0, -2.6 * R, f(267), 11 * R, 11 * R, "head"), (0, -2.6 * R, f(267), 9.6 * R, 9.6 * R, "head"), (0, -2.6 * R, f(265.4), 0, 0, "head")], 12, plane=(0, 0, 1), size=(120, 40), fn=5, fr=[1, 3], big=1.3)
    m.dish("shell", (0, 15, 174), (0, 1, .10), 37, 45, 24, on("spine_05"), n=14, rings=(0, .45, .8, 1), lip=9, big=1.4, fn=8, size=(110, 130))
    kusa = [(150, -2, 25, 21, 20), (126, -2, 30, 24, 24), (96, -2, 35, 27, 28)]
    skirt(m, kusa, 12, part="grass", jag=16, fn=6)
    belt(m, .98, 1.06, False, 151, 11)
    gear(m, "cog", (15, -24, 146), (.35, -.95, 0), 7, on("pelvis"), 8, 2, 2, skip=True)
    D = unit((-.05, -.05, 1))
    m.limb("spear", [(*(C + D * t), r, r, "hand_r") for t, r in ((-92, 3.6), (92, 3.2))], 6, caps=(None, None) if m.far else (1, 1), size=(18, 200), fn=3, fr=[0, 1])
    pts = [(-3.4, 0), (-4, 10), (-9.4, 24), (-7, 42), (2, 70), (6.6, 40), (6.4, 22), (3.6, 10), (3.4, 0)]
    m.slab("tip", pts if not m.far else [(-4, 0), (-9.4, 24), (2, 70), (6.6, 22)], C + D * 88, (1, 0, 0), D, 2.4, on("hand_r"), mid=(0, 28), size=(30, 80))


def skin(q, seed=1, spots=True):
    tone(q, *GR, seed, 10, .85)
    if spots:
        n = noise(q.P, 5, seed + 4)
        k = step(.2, -.4, q.N[:, 1] * -1) * .9 + .25
        q.mix("#22744a", np.clip(k, 0, 1) * step(.60, .64, n)), q.mix("#8fe07a", .7 * step(.58, .60, n) * step(.63, .61, n))


def torso_p(q):
    skin(q)
    f = step(.1, -.2, q.N[:, 1]) * step(23, 20, np.abs(q.x)) * step(206, 202, q.z)
    over(q, f, lambda q: (tone(q, *BE, 3, 9, .8), muscles(q, BE[1], BE[2], .9)))


def head_p(q):
    skin(q, 2)
    head_space(q, R)
    brush(q, [(1.4, -17, 245), (6, -15, 249.6), (11.6, -10, 251)], 2., GR[1], 1.), q.mix(BE[0], .8 * step(231, 228, q.z) * step(0, -4, q.y))
    brush(q, [(0, -16, 230), (7, -14, 229.4), (11, -9, 232)], .8, INK, .9), dot(q, (9, -11, 236), 2.6, GR[2], .6, soft=1.6)


def eye_p(q):
    r, a = disc(q)
    q.base("#f4f0d8"), q.mix(INK, step(.52, .46, r)), glow(q, step(.40, .35, r), "#ffc22e", None, .8), q.mix(INK, step(.2, .15, r)), q.mix("#ffffff", step(.09, .06, np.hypot(q.S - .42, q.T - .40))), q.mix(GR[1], step(.86, .92, r)), q.mix(GR[0], step(.26, .22, q.T))


def shell_p(q):
    r, a = disc(q)
    tone(q, *SH, 5, 9, .8)
    P = np.c_[(q.S - .5) * 74, (q.T - .5) * 90]
    d = np.full(len(r), 99.)
    hexes = [(0, 0), (0, -25), (0, 25), (21.6, -12.5), (21.6, 12.5), (-21.6, -12.5), (-21.6, 12.5)]
    c = np.array([np.max([np.abs((P - h) @ np.array((math.cos(t), math.sin(t)))) for t in (math.pi / 2, math.pi / 6, -math.pi / 6)], axis=0) for h in hexes])
    s = np.sort(c, axis=0)
    q.mix(SH[2], .7 * step(9, 3, s[0])), q.mix(INK, .95 * step(1.8, .9, s[1] - s[0]) * step(.86, .82, r)), q.mix(SH[1], .6 * step(.9, .4, np.abs(s[0] - 8)))
    q.mix(INK, .9 * step(.03, .012, np.abs(r - .84))), q.mix("#c2a75a", .8 * step(.86, .88, r)), q.mix(INK, .8 * step(.85, .87, r) * step(.40, .47, np.abs(a / math.tau * 16 % 1 - .5)))


def bowl_p(q):
    tone(q, GR[0], GR[1], GR[2], 4)
    k = step(.62, .66, q.T)
    q.mix("#3fb4dc", k), q.mix("#c9f6ff", .85 * k * step(.55, .65, noise(q.P, 7, 5))), q.mix("#ffffff", step(.03, .015, np.abs(q.T - .67))), q.mix(INK, .8 * step(.03, .012, np.abs(q.T - .60)))


PAINT = dict(torso=torso_p, arm=lambda q: (skin(q, 3), limb_lines(q, GR[1], GR[2]) if False else None), hand=lambda q: (skin(q, 5, False), fist_lines(q, GR[1])), thumb=lambda q: skin(q, 5, False), finger=lambda q: (skin(q, 6, False), q.mix("#e8dca8", step(.75, .85, q.T))), leg=lambda q: skin(q, 4), foot=lambda q: skin(q, 7), toe=lambda q: (skin(q, 7, False), q.mix("#e8dca8", step(.72, .85, q.T))), head=head_p, beak=lambda q: (bone(q, "#f0c24a", "#a8641c", "#fff0a8"), q.mix(INK, .9 * step(.03, .012, np.abs(np.abs(q.S - .5) - .27)))), eyeball=eye_p, ear=lambda q: (skin(q, 6, False), q.mix("#1f5a38", step(.14, .1, np.abs(q.S - .5)))),
             fringe=lambda q: hair(q, ("#2f4a34", "#101c14", "#6d9a68"), 22, 4, 2, .8), bowl=bowl_p, shell=shell_p, grass=lambda q: (straw_p(q, 22, 2)), belt=rope_p, cog=gear_p, spear=lambda q: (tone(q, "#c9a955", "#6b4c20", "#f6e39c", 4, 8, .7), q.mix("#6b4c20", .95 * step(.44, .485, np.abs(q.T * 8 % 1 - .5))), q.mix("#fff2b8", .6 * step(.36, .42, np.abs(q.T * 8 % 1 - .5)) * step(.45, .43, np.abs(q.T * 8 % 1 - .5))), over(q, step(.90, .91, q.T), lambda q: cord_p(q, 60))), tip=lambda q: (metal(q, "#c9a566", "#5c401f", "#fff0bc", 4), q.mix("#fff8d8", .7 * step(.3, .45, np.abs(q.S - .5)))))
make_monster("kappa", "hero", 160, (2300, 250), shape, PAINT, apart=("spear", "tip"), sizes={"head": 1.24, "neck_02": 1., "hand": 1.05, "thigh": (.70, 1.), "calf": (.70, 1.)}, shift={"head": (0, -5, -10)})
