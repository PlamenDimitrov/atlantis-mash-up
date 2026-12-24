"""Captain Dreadtide, last boss of Port Mercy: a green-blue coat with gold, glowing beard and shoulders, a glowing anchor sword, a hand cannon and the bronze gear with the teal gem on his chest."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

SK = ("#8fb4aa", "#34585a", "#d8f4e8")
L = Look(metal=BRASS, skin=SK, trim=GOLD, leather=BOOT, crack=0)
R = 1.18
CO = ("#1f8f86", "#0b3a40", "#7ce6d0")
GO = ("#ecb438", "#724812", "#fff2ac")
S5 = "spine_05"
D = unit((-.64, -.36, .68))
E = unit((.60, -.62, -.50))
G, GN_ = np.array((0, -24., 182)), unit((0, -1, .28))


def shape(m):
    torso(m, 1.18, 1.10, MAN_, n=16)
    arms(m, 1.26, 10, fore=1.1)
    m.limb("bracer", [(*(np.array((53, -4, 162.6)) + FORE * t), r, r, "lowerarm_l") for t, r in ((0, 16), (4, 14), (17, 12.4), (22, 14))], 9, up=(0, -1, .2), mirror=True, caps=(-2, -2), size=(80, 44), fn=4, fr=[0, 3])
    fists(m, 1.56)
    legs(m, 1.20, 10, low=1.2)
    boot_tops(m, 1.16)
    feet(m, 1.46)
    f = lambda h: FH(h, R)
    human_head(m, R, 14)
    tri(m, R, 249, 1.22, 1.35, n=18)
    plume(m, R, s=1.35)
    long_hair(m, R, 218, jag=8)
    # Beard of light: a solid body and a few long points.
    beard(m, R, 16, 1.06, 10)
    W = {"head": .85, "neck_02": .15}
    for x, y, l, r in ((0, -15, 22, 6), (8, -13, 19, 5.4), (-8, -13, 19, 5.4), (14, -8, 14, 4.6), (-14, -8, 14, 4.6)):
        flame(m, "beardl", [(x, y, 222, r), (x * 1.1, y - 6, 222 - l * .5, r * .9), (x * 1.3, y - 7, 222 - l, .3)], W, up=(0, -1, 0), thin=.6, n=5, size=(24, 40), skip=True)
    collar_up(m, 1.3, 1.2, 228, n=12)
    # Golden shoulders with crystals of light.
    shoulder(m, "pauldron", (40, 3, 212), (.55, -.05, .83), 25, 24, 14, 13, 14, big=1.6, fn=6, rings=(0, .6, 1))
    m.limb("lame", [(47, 2, 194, 17.4, 18, "upperarm_l"), (54, 0, 178, 17, 17.6, "upperarm_l")], 10, up=(0, -1, .2), mirror=True, caps=(-2, -2), size=(70, 26), skip=True)
    U = lambda *_: {"clavicle_l": .5, "upperarm_l": .5}
    for i, (a, b, r) in enumerate((((41, 3, 220), (56, 6, 264), 8.4), ((50, -6, 216), (74, -12, 246), 6.4), ((48, 13, 216), (68, 24, 248), 6.4), ((32, -4, 220), (34, -8, 246), 5))):
        m.crystal("light", a, b, r, U, 5, mirror=True, skip=i > 1)
    # Coat, belt, sash.
    sea_coat(m, 1.16, 1.12, 38, 17, 0, gap=30)
    belt(m, 1.10, 1.10, True, 149, 15)
    for s in (1, -1):
        m.limb("sashe", [(s * 8, -24, 144, 6, 2.4, "pelvis"), (s * 13, -30, 120, 7, 2, {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}), (s * 15, -32, 98, 6, 1.4, {"pelvis": .3, "thigh_" + "rl"[s > 0]: .7})], 5, up=(0, -1, 0), caps=(None, 0), size=(20, 50), skip=True)
    # The piece of the clock.
    gear(m, "piece", G, GN_, 21, on(S5), 10, 4, 5, big=2.4, fn=8)
    m.dish("core", G + GN_ * 3.6, GN_, 8.4, 8.4, 5, on(S5), n=9, rings=(0, .6, 1), lip=3, size=(30, 30), fn=5)
    # Anchor sword and hand cannon.
    anchor(m, "hand_r", C, D, (.5, -.8, 0), 118, 30, 1.34, blade=9.5)
    O = HAND + np.array((0, 0, 0.))
    UP = unit(np.array((0, 0, 1.)) - E * E[2])
    p = lambda t, u=0.: tuple(O + E * t + UP * u)
    m.limb("cannon", [(*p(t, 4), r, r, "hand_l") for t, r in ((-22, 4), (-19, 9), (-14, 13), (-5, 13.6), (-4, 11.4), (14, 11.4), (15, 13.6), (20, 13.6), (21, 11), (44, 11), (45, 14), (58, 16), (59, 12))], 11, up=tuple(UP), caps=(2, None), size=(100, 110), big=1.4, fn=6, fr=[1, 9, 11])
    m.mouth("bore", O + E * 59 + UP * 4, E, 12, 8, "hand_l", 11, size=(30, 30))


def torso_p(q):
    coat_t(q, CO, vest=("#3a4a58", "#141c26", "#8ca0ac"), open_=11, laps=True)


def piece_p(q):
    r, a = disc(q)
    metal(q, "#d08a4a", "#5a2f18", "#ffd49a", 3)
    t = np.abs(a / math.tau * 5 % 1 - .5)
    q.mix(INK, step(.72, .69, r) * step(.40, .43, r) * step(.40, .37, t)), glow(q, step(.68, .65, r) * step(.44, .47, r) * step(.36, .33, t), GL, None, .5)
    edge(q, (r - .76) * 21, .9, "#ffd49a"), rivets(q, a * 18, (r - .88) * 21, 18 * math.tau / 10, 1.3, "#fff0c8")


def lit(q, seed=3, k=.6):
    """Hair of light."""
    hair(q, ("#23c8b6", "#0f7f88", "#c0fff2"), 9, seed, 2, .95)
    q.G[:] = k


def blade_p(q):
    e = np.minimum(q.S, 1 - q.S)
    q.base("#25c4b4"), q.mix("#0f7880", .8 * step(.35, .5, e + .15 * (noise(q.P, 7, 4) - .5))), q.mix("#c4fff2", .85 * step(.16, .05, e))
    q.G[:] = .4 + .45 * step(.2, .05, e)
    d, _ = cracks(np.c_[q.S * 30, q.T * 110], 16, 5)
    q.mix("#c4fff2", .7 * step(.9, .4, d))


def arm_a(q):
    q.base("#25c4b4"), q.mix("#0f7880", .7 * step(.30, .5, noise(q.P, 7, 4))), q.mix("#c4fff2", .85 * step(.12, .04, np.abs(q.S - .5)))
    q.G[:] = .4 + .45 * step(.12, .04, np.abs(q.S - .5))


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=("#2f3f46", "#10191d", "#6f8a90"), brow="#1c3438", lips="#2c4c50", old=True)
    eyes(q, (4.8, -14.5, 241), 2.1, "#7ff5e6", "#ffffff", socket="#0f3438", stretch=(1.25, 2, .8), glows=1., big=1.8)
    brush(q, [(1.2, -17, 242.8), (4.8, -15.5, 245), (9.8, -12, 246)], 1.7, "#1c3438", 1.)


def gold(q, s=4):
    metal(q, *GO, s, "#4fae9c", .12)


def coat_p(q):
    coat_hem(q, CO, w=3.)
    v, u = (q.T - .82) * 113, (q.S * 14) % 1 - .5
    d = np.abs(np.hypot(u * 14, v) - 4.4 - 2 * np.sin(np.arctan2(v, u * 14)))
    q.mix(INK, .7 * step(1.9, 1.5, d) * step(.6, .62, q.T)), q.mix(GO[0], step(1.3, .9, d) * step(.6, .62, q.T))
    L.trim(q, np.where(q.T > .4, (q.S - .5) * 200, 99), 1.8), L.trim(q, (q.T - .70) * 113, 1.1)


BT = ("#6a4a3a", "#2a1a14", "#ac8468")
PAINT = dict(torso=torso_p, arm=lambda q: coat_arm(q, CO, CO), bracer=lambda q: (gold(q), [L.trim(q, (q.T - t) * 26, 1.3) for t in (.12, .88)], glow(q, step(1, .8, np.hypot((q.S * 3 % 1 - .5) * 9, (q.T - .5) * 6)), GL, None, .85)), hand=lambda q: (tone(q, *BT, 3), fist_lines(q, BT[1])), thumb=lambda q: tone(q, *BT, 3), leg=lambda q: sea_leg(q, CHAR, BT, patch=False), boottop=lambda q: (boot_top(q, BT), L.trim(q, (q.T - .9) * 20, 1.4)), foot=lambda q: boot_f(q, BT), head=head_p, nose=L.skin, hat=lambda q: hat_c(q, ("#2c5c62", "#0f262c", "#78b4b4")), brim=lambda q: (hat_b(q, ("#2c5c62", "#0f262c", "#78b4b4"), shells=False), L.trim(q, (q.T - .62) * 24, .9)), feather=lambda q: feather_t(q, ("#25c8b8", "#0f7880", "#c8fff4"), .45), hair=lambda q: hair(q, ("#2f3f46", "#10191d", "#6f8a90"), 13, 4, 1, .8),
             beard=lambda q: lit(q), beardl=lambda q: lit(q, 5, .65), collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .88) * 18, 2.)), pauldron=lambda q: (gold(q, 6), L.trim(q, (disc(q)[0] - .84) * 24, 2.2), glow(q, step(.24, .2, np.abs(disc(q)[1] / math.tau * 9 % 1 - .5)) * step(.62, .59, disc(q)[0]) * step(.36, .39, disc(q)[0]), GL, None, .75), L.trim(q, (disc(q)[0] - .3) * 24, 1.2)), lame=lambda q: (gold(q), L.trim(q, (q.T - .85) * 24, 1.6), q.mix(INK, .7 * step(.05, .03, np.abs(q.T - .5)))), light=lambda q: crystal(q, "#2fd0c0", "#128088", "#c8fff4", .8), coat=coat_p, belt=L.belt, buckle=L.plate, sashe=lambda q: cloth(q, "#a83a34", "#451416", "#ea8068", 2, 4, .9),
             piece=piece_p, core=lambda q: (q.base("#17c4b0"), q.mix("#d4fff6", step(.32, .1, np.hypot(q.S - .42, q.T - .6))), q.mix("#0f7f88", .8 * step(.38, .46, np.hypot(q.S - .5, q.T - .5))), q.G.__setitem__(slice(None), .8)), shank=lambda q: (gold(q), over(q, step(.92, .90, q.T) * step(.12, .14, q.T), lambda q: cord_p(q, 24, ("#7a5640", "#33201a", "#b08a6a")))), blade=blade_p, arm_a=arm_a, fluke=lambda q: (arm_a(q), q.mix("#c4fff2", .8 * step(.3, .05, q.T))), bar=lambda q: gold(q), ring=lambda q: gold(q),
             cannon=lambda q: (gold(q, 5), [L.trim(q, (q.T - t) * 88, 1.6) for t in (.18, .44, .76)], glow(q, step(.30, .26, np.abs(q.S * 5 % 1 - .5)) * step(.52, .54, q.T) * step(.70, .68, q.T), GL, None, .85)), bore=lambda q: (q.base("#0f3a40"), glow(q, step(.4, .1, np.hypot(q.S - .5, q.T - .5)), GL, None, .85)))
make_monster("captain_dreadtide", "hero", 360, (6000, 600), shape, PAINT, apart=("hat", "brim", "feather", "light", "shank", "blade", "arm_a", "fluke", "bar", "ring", "cannon", "bore"))
