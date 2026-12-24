"""Powder Monkey: the barefoot ghost of a ship boy with a headband, a torn vest, a powder barrel wider than himself on his back and a burning match."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

L = Look(metal=BRASS, skin=GHOST, trim=GOLD, leather=BOOT, crack=0)
R = 1.24
HG = ("#7fe6d4", "#2a8f92", "#e2fff8")
VE = ("#41597f", "#182440", "#8aa6d4")
TR = ("#4a5c70", "#1c2734", "#8ea6b8")
BA = ("#3f4d5e", "#171f2a", "#8296a8")
D = unit((-.10, -.42, .90))
S5 = "spine_05"


def shape(m):
    torso(m, .98, .98, MAN_, fr=(0, 5, 9) if m.far else None)
    arms(m, 1.0, fr=(0, 4, 7))
    fists(m, 1.25)
    legs(m, 1.12, 8, low=1.0)
    boot_tops(m, 1.02, 50, part="hem")
    feet(m, 1.36)
    f = lambda h: FH(h, R)
    # A child's head: round cheeks, a short chin, a small painted nose.
    st = [(-7, 229.5, 5.6, 6, 9), (-4.8, 233, 10.4, 10.6, 11), (-3.6, 239, 12.7, 12.2, 13), (-3, 247, 12.9, 12.2, 14.4), (-2, 256, 11.4, 11, 13.6), (-1.2, 262, 7.4, 7.4, 9)]
    m.limb("head", [(0, y * R, f(z), a * R, b * R, "head", dict(bb=c * R)) for y, z, a, b, c in st], 13, plane=(0, 0, 1), big=2.2, caps=(1, 3 * R), fr=[0, 2, 4], fn=6)
    m.limb("ear", [(12 * R, -1 * R, f(243), 1.6 * R, 3.4 * R, "head"), (16 * R, 0, f(244.5), .8 * R, 3 * R, "head")], 5, up=(0, 0, 1), mirror=True, caps=(None, 1), size=(16, 14), skip=True)
    # Short wild hair, a headband with a knot at the side.
    m.limb("hair", [(0, -1.6 * R, f(251), 13.8 * R, 13.6 * R, "head", dict(bb=16 * R)), (0, -1 * R, f(258.5), 13.4 * R, 12.8 * R, "head", dict(bb=15.8 * R)), (0, 0, f(264.5), 8.8 * R, 8.6 * R, "head", dict(bb=10.4 * R))], 11, plane=(0, 0, 1), caps=(None, 2 * R), size=(110, 40), fn=5)
    m.limb("nape", [(0, -2 * R, f(249), 13.6 * R, 10 * R, "head", dict(bb=16.4 * R)), (0, 0, f(231), 12.4 * R, 7 * R, "head", dict(bb=14.4 * R))], 10, plane=(0, 0, -1), arc=(64, 296), both=not m.far, jag=6, size=(90, 34), skip=True)
    for x, y, z, a, b, c, r in ((-9, -9, 262, -13, -18, 251, 5), (-2, -12, 263, -4, -20, 250.5, 5.2), (6, -11, 263, 6, -19.6, 251, 5.2), (11, -6, 261, 17, -13, 252, 4.8), (-11, 0, 261, -22, 1, 258, 6), (11, 2, 261, 22, 4, 259, 6), (-5, 0, 266, -11, 3, 273, 6), (5, 1, 266, 9, 6, 273, 6), (-6, 9, 263, -11, 21, 260, 6), (6, 9, 263, 8, 22, 261, 6)):
        flame(m, "lock_", [(x * R, y * R, f(z), r * R), ((x + a) / 2 * R, (y + b) / 2 * R, f((z + c) / 2 + 2), r * .85 * R), (a * R, b * R, f(c), .3)], "head", up=(1, 0, .2), thin=.55, n=4, size=(18, 22), skip=True)
    m.limb("band", [(0, -2.6 * R, f(z), a * R, a * R, "head", dict(bb=(a + 2.6) * R)) for z, a in ((249.4, 13.4), (250, 14.2), (256.4, 14.0), (257, 13))], 13, plane=(0, 0, 1), size=(140, 20), fn=6, fr=[0, 2])
    for a, b, c in ((25, 6, 240), (22, 13, 236)):
        flame(m, "tail", [(13.6 * R, 3 * R, f(253), 2.4), ((13.6 + a) / 2 * R, b * .7 * R, f(249), 4), (a * R, b * R, f(c), 3.2)], "head", up=(.3, 0, 1), thin=.4, n=4, size=(20, 30), skip=True)
    # Vest: a short ragged skirt and torn shoulders.
    m.limb("vest", [(0, -2, 160, 21.6, 16.4, None, dict(bb=16)), (0, -2, 140, 26, 20, None, dict(bb=20)), (0, -2, 118, 29, 22, None, dict(bb=23))], 13, W=lambda p, *_: mixw({"pelvis": 1.}, {"thigh_l" if p[0] > 0 else "thigh_r": 1.}, .5 * float(step(140, 118, p[2]))), plane=(0, 0, -1), arc=(30, 330), both=not m.far, jag=9, size=(130, 40), fn=6, fr=[0, 2])
    m.limb("vestarm", [(30, 3, 203, 13.4, 14, {"clavicle_l": .6, "upperarm_l": .4}), (39, 2.6, 190, 13.6, 14, "upperarm_l")], 8, up=(0, -1, .2), mirror=True, both=not m.far, jag=4, size=(60, 20), skip=True)
    m.limb("sash", [(0, -2, 156, 21.6, 16.6, None, dict(bb=16)), (0, -2, 143, 22.6, 17.6, None, dict(bb=17.6))], 10, W=lambda *a: {"pelvis": .6, "spine_01": .4}, plane=(0, 0, -1), caps=(-1, -1), size=(100, 18), skip=True)
    # The barrel lies across his back and shows on both sides.
    m.limb("barrel", [(x, 49, 186, r, r, S5) for x, r in ((-63, 25), (-60, 27.5), (-26, 34), (26, 34), (60, 27.5), (63, 25))], 13, up=(0, 0, 1), caps=(-3, -3), size=(170, 120), big=1.3, fn=6, fr=[1, 4])
    m.limb("cork", [(46, 47, 214, 6.4, 6.4, S5), (47, 46, 226, 5.6, 5.6, S5)], 7, up=(0, 1, 0), caps=(None, 1), size=(24, 14), skip=True)
    m.limb("fuse", [(47, 46, 226, 1.9, 1.9, S5), (50, 45, 235, 1.9, 1.9, S5), (56, 43, 240, 1.9, 1.9, S5)], 4, up=(0, 1, 0), caps=(None, 1), size=(12, 20), skip=True)
    flame(m, "firet", [(56, 43, 237, 3), (58, 42, 246, 7), (56, 42, 256, 5), (60, 42, 270, .3)], S5, up=(1, 0, 0), thin=.7, n=5, size=(30, 50), fr=[1, 3])
    for s in (1, -1):
        m.limb("strap", [(s * x, y, z, 3.4, 2.6, S5) for x, y, z in ((19, 20, 214), (21, 4, 217), (20, -13, 206), (20, -19.6, 184), (25, -10, 166), (24, 14, 162))], 5, up=(0, 0, 1), size=(18, 110), skip=True, e=.5)
    # The match.
    m.limb("match", [(*(C + D * t), a, a, "hand_r") for t, a in ((-16, 1.9), (30, 1.9), (31, 3.2), (38, 2.8))], 5, up=(1, 0, 0), caps=(1, 1), size=(16, 60), fn=3, fr=[0, 3])
    o = C + D * 36
    flame(m, "fireo", [(*(o + (0, 0, -3)), 3.4), (*(o + (-1, 0, 7)), 8), (*(o + (2, 0, 18)), 5.6), (*(o + (-2, 0, 34)), .3)], "hand_r", up=(1, 0, 0), thin=.7, n=5, size=(30, 50), fr=[1, 3])


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=HG, brow="#2a8f92", lips="#1f6a70")
    f = step(.1, -.2, q.N[:, 1])
    over(q, f * step(10.5, 9.5, np.abs(q.x)) * step(227, 228, q.z) * step(249, 248, q.z), ghost)          # a clean child's face over the drawn one
    dot(q, (8.2, -12, 235.4), 2.6, "#9ff2e2", .7, soft=1.4)
    eyes(q, (5.4, -14.5, 241), 2.7, "#c8fff6", "#ffffff", socket="#2f8f92", stretch=(1.05, 2, 1.2), glows=1., big=1.22)
    brush(q, [(2.6, -17, 246), (5.6, -15.5, 247), (9, -12, 246.2)], 1., "#2a8f92", 1.)
    q.mix("#2f8f92", f * step(.7, .4, np.abs(q.z - 237.2 + .12 * q.x ** 2)) * step(1.9, 1.5, np.abs(q.x)))
    q.mix("#1f6a70", f * step(.75, .45, np.abs(q.z - 232.2 - .07 * q.x ** 2)) * step(4.2, 3.8, np.abs(q.x)))
    q.G[:] = np.maximum(q.G, .14)


def ghost(q, s=3):
    tone(q, *GHOST, s, 8, .7), q.G.__setitem__(slice(None), .14)


def leg_p(q):
    cloth(q, *TR, 5, 3, .8)
    n = noise(q.P, 9, 31)
    a = step(.10, .14, q.T) * step(.60, .56, q.T)
    q.mix(INK, .8 * a * step(.615, .635, n)), over(q, a * step(.645, .66, n), ghost)
    over(q, step(.66, .67, q.T), ghost)


def foot_p(q):
    ghost(q)
    for s in (.32, .42, .52, .62):
        q.mix(GHOST[1], .9 * step(.022, .010, np.abs(q.S - s)) * step(.72, .78, q.T))


def barrel_p(q):
    plank(q, 14)
    for t in (.055, .945):
        q.mix(INK, step(.050, .044, np.abs(q.T - t))), over(q, step(.040, .034, np.abs(q.T - t)), lambda q: metal(q, *IRON, 3)), rivets(q, q.S * 180, (q.T - t) * 120, 18, 1.4, IRON[2])
    RO = ("#c79a5c", "#6b4724", "#f2d296")
    x, z = q.x, q.z - 186
    for d in (np.abs(np.abs(x) - 27), np.where(q.y > 49, np.abs(z - x * .62) * .85, 99)):          # two ropes round it, one across the back
        q.mix(INK, .9 * step(5.6, 4.9, d)), over(q, step(4.6, 4.1, d), lambda q: (tone(q, *RO, 3), q.mix(RO[1], .9 * step(.24, .42, np.abs((q.S * 26 + q.x * .16) % 1 - .5)))))


def fire(q, a, b, c):
    q.base(a), q.mix(b, step(.55, .15, q.T + .25 * (noise(q.P, 4, 5) - .5))), q.mix(c, step(.35, .05, q.T))
    q.G[:] = .95


def shirt_p(q):
    coat_t(q, VE, ("#5f7ba6", "#a8c0e6"), shirt=("#d6dcd2", "#7e8c8a", "#ffffff"), open_=9., laps=False, skin=None)
    f = step(.25, 0, q.N[:, 1])
    over(q, f * step(0, 1.2, (q.z - 188) * .5 - np.abs(q.x)), ghost)
    for h in (190, 195, 200):
        q.mix("#6b4724", f * step(.9, .5, np.abs(np.abs(q.z - h) - np.abs(q.x) * .5)) * step(5, 4.4, np.abs(q.x)))


vest = lambda q: (cloth(q, *VE, 6, 3, .8), torn(q, "#2a3038", .7, .7), q.mix(VE[2], .5 * step(.64, .68, noise(q.P, 8, 21))))
hem = lambda q: (cloth(q, *TR, 5, 3, .8), torn(q, "#1c2734", .7, .7))
PAINT = dict(torso=shirt_p, arm=ghost, hand=lambda q: (ghost(q), fist_lines(q, GHOST[1])), thumb=ghost, leg=leg_p, hem=hem, foot=foot_p, head=head_p, ear=ghost, hair=lambda q: (hair(q, HG, 13, 4, 2, .8), q.G.__setitem__(slice(None), .22)), nape=lambda q: (hair(q, HG, 11, 4, 2, .8), q.G.__setitem__(slice(None), .22)), lock_=lambda q: (hair(q, HG, 3, 4, 1, .8), q.G.__setitem__(slice(None), .25)),
             band=lambda q: (cloth(q, *BA, 4, 3, .7), q.mix(INK, .5 * step(.10, .04, np.abs(q.T - .5)))), tail=lambda q: cloth(q, *BA, 2, 3, .8), vest=vest, vestarm=vest, sash=lambda q: (cloth(q, "#6f8a8e", "#2c4146", "#b4d0cc", 3, 3, .4), q.mix(INK, .5 * step(.3, .45, np.abs(q.T * 3 % 1 - .5)))),
             barrel=barrel_p, cork=lambda q: metal(q, *BRASS, 3), fuse=lambda q: cord_p(q, 8), strap=lambda q: cord_p(q, 16), match=lambda q: (wood(q, "#c79a62", "#6b4626", "#f0cc94"), q.mix("#3a2018", step(.80, .84, q.T))), firet=lambda q: fire(q, "#1fd0be", "#7ff5e6", "#eafffa"), fireo=lambda q: fire(q, "#f07a24", "#ffc04a", "#fff4c8"))
make_monster("powder_monkey", "hero", 140, (2700, 260), shape, PAINT, apart=("lock_", "match", "fireo", "firet", "barrel", "cork", "fuse"), sizes={"head": 1.36, "neck_02": .8, "hand": 1.12, "thigh": (.72, 1.), "calf": (.72, 1.)}, shift={"head": (0, -2, -9)})
