"""Demon Shogun: the last boss of the city. Black and gold armour, a red demon mask, two red flags, a boiler with the glowing clock piece and a burning sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

L = Look(metal=LACQ, skin=ONI, trim=GOLD, leather=BROWN_, crack=0)
R = 1.28
G = np.array((0, 68, 203.))
GN_ = unit((0, .72, .69))
D = unit((-.62, -.50, -.28))


def shape(m):
    torso(m, 1.32, 1.24, BIG)
    arms(m, 1.62, fore=1.14)
    fists(m, 1.74)
    shins(m, 1.4)
    hakama(m, 1.26)
    feet(m, 1.66)
    human_head(m, R, 13)
    kabuto(m, R, 16, wide=1.08)
    maedate(m, R, 1.35, disc=8.4)
    m.limb("beard", [(0, -9 * R, FH(229, R), 8 * R, 7 * R, "head"), (0, -12 * R, FH(220, R), 6.4 * R, 4.6 * R, "head"), (0, -13 * R, FH(207, R), .5, .5, "head")], 7, plane=(0, 0, -1), size=(40, 30), skip=True)
    sode(m, 1.42, 40, (41, 3, 216), 17)
    skirt(m, [(150, -2, 32, 25, 24), (97, -2, 44, 32, 32), (50, 0, 53, 38, 42)], 15, part="rags", jag=22, fn=7, arc=(16, 344))
    kusazuri(m, 1.4, 1.34, 96, 15, fn=7)
    rope_belt(m, 1.34, 1.34, 151, 15)
    a0 = np.array((50, 0, 166.5))
    for t, l in ((2, 17), (12, 15)):
        for a in (-50, 10, 70):
            u = unit(np.cross(FORE, (0, 0, 1)))
            v = np.cross(u, FORE)
            d = -u * math.cos(rad(a)) + v * math.sin(rad(a)) * -1
            d = d if d[0] > -.2 else -d
            m.horn("spike", [(*(a0 + FORE * t + d * 9), 3.4), (*(a0 + FORE * t + d * (9 + l)), .3)], on("lowerarm_l"), n=5, size=(14, 20), skip=True, up=tuple(FORE))
    sheath(m, ((36, -18, 154), (43, 4, 136), (50, 40, 114), (54, 70, 100)), 4)
    # Boiler, clock piece, pipes.
    boiler(m, 46, 146, 208, 27, win=0, n=14, dome=12)
    S5 = "spine_05"
    m.limb("seat", [(*(G - GN_ * 26), 23, 23, S5), (*(G - GN_ * 2), 30, 30, S5), (*(G + GN_ * 1), 28, 28, S5)], 14, up=(0, 0, 1), size=(140, 30), caps=(None, 0), skip=True)
    gear(m, "piece", G + GN_ * 4, GN_, 33, on(S5), 12, 4, 5, big=2., up=(0, -.5, .8), fn=8)
    m.dish("core", G + GN_ * 8, GN_, 10, 10, 4, on(S5), n=9, rings=(0, .6, 1), lip=3, skip=True, size=(30, 30))
    for z in (196, 178):
        if z == 178:
            m.limb("hose", [(x, y, h, 3.2, 3.2, S5) for x, y, h in curve([(20, -28, 190), (32, -14, 214), (33, 20, 222), (22, 40, 204)], 6)], 5, up=(0, 0, 1), mirror=True, size=(16, 70), skip=True)
    m.limb("pipe", [(*p, r, r, S5) for p, r in (((22, 48, 176), 5.4), ((36, 50, 184), 5.4), ((40, 52, 212), 5.4), ((42, 54, 240), 5.4), ((42, 54, 241), 7.6), ((43, 55, 252), 7.6))], 8, up=(0, 1, 0), mirror=True, caps=(None, -3), size=(40, 90), fn=3, fr=[1, 5])
    for s in (1, -1):
        flag(m, (20 * s, 40, 160), (32 * s, 66, 352), 46, 84, s, out=(1, .1, 0))
    # Burning sword.
    katana(m, "hand_r", C, D, (.25, -.9, .4), 168, 14, grip=28, tsuba=12, curve_=.09, hands=1.3)
    N = unit(np.array((.25, -.9, .4)) - D * np.array((.25, -.9, .4)).dot(D))
    X = unit(np.cross(D, N))
    c = lambda t: C + D * t + X * (.09 * 168 * (t / 168) ** 2)
    for i, (t, s, l, r) in enumerate(((24, 1, 34, 8), (46, -1, 38, 9), (66, 1, 42, 10), (90, -1, 44, 10), (112, 1, 44, 10), (134, -1, 40, 9), (150, 1, 36, 8))):
        o = c(t)
        d = unit(D * .90 + X * .48 * s)
        r *= .72
        o = o + X * 5 * s
        flame(m, "fire", [(*(o - d * 6), r * .8), (*(o + d * l * .3), r), (*(o + d * l * .65 + D * 4), r * .55), (*(o + d * l + D * 12), .3)], "hand_r", up=tuple(N), thin=.5, n=6, size=(44, 60), skip=i in (0, 3, 5), fr=[0, 1, 3])


def torso_p(q):
    do_p(q, LACQ, None, 9.5)
    f = step(.2, 0, q.N[:, 1])
    x, z = np.abs(q.x), q.z
    for p, w in (([(2, 158), (10, 172), (6, 184), (16, 196)], 3.2), ([(14, 154), (22, 168), (18, 180), (28, 190)], 2.6)):
        d, at = line(np.c_[x, z], p)
        q.mix("#d8442a", .95 * f * step(.5, 0, d - w * (1 - at * .85))), q.mix("#ffb04a", .9 * f * step(.5, 0, d - w * .4 * (1 - at)))
    edge(q, np.where(q.N[:, 1] < .3, z - 152, 99), 1.8, *GOLD)


def piece_p(q):
    r, a = disc(q)
    metal(q, *BRASS, 3)
    t = np.abs(a / math.tau * 6 % 1 - .5)
    k = np.maximum(step(.66, .62, r) * step(.26, .30, r) * step(.40, .36, t), step(.80, .77, r) * step(.71, .74, r))
    glow(q, step(.90, .86, r), "#17c4b0", None, .8), q.mix("#a8fff0", .8 * step(.12, .02, t) * step(.62, .4, r))
    q.mix(INK, .95 * step(.90, .86, r) * (1 - k) * step(.24, .28, r)), q.G.__imul__(1 - step(.90, .86, r) * (1 - k) * step(.24, .28, r))
    L.trim(q, (r - .69) * 24, 1.2)


def flag_r(q):
    flag_p(q, ("#b5302a", "#56121a", "#f0705a"), "#f5bc48", 46, 84, 16)
    e = np.minimum(np.minimum(q.S, 1 - q.S) * 46, np.minimum(q.T, 1 - q.T) * 84)
    q.mix(GOLD[0], .9 * step(.8, .5, np.abs(e - 3)))


plates = lambda q, n, w: lames(q, LACQ, n, "#c4392c", w)
arm = lambda q: (metal(q, *LACQ, 4), q.mix(INK, .7 * step(.36, .47, np.abs(q.S * 6 % 1 - .5))))
PAINT = dict(torso=torso_p, arm=lambda q: (cloth(q, *CHAR, 5, 3, .8), over(q, step(.58, .59, q.T), arm), [L.trim(q, (q.T - t) * 84, 1.8) for t in (.59, .95)], edge(q, (q.T - .77) * 84, 1.6, RED[0], RED[2])), hand=lambda q: (tone(q, *CHAR, 3), fist_lines(q, INK)), thumb=lambda q: tone(q, *CHAR, 3), leg=lambda q: (metal(q, *LACQ, 5), [L.trim(q, (q.T - t) * 110, 1.8) for t in (.60, .94)], edge(q, (q.T - .78) * 110, 2., RED[0], RED[2])), hakama=lambda q: cloth(q, *CHAR, 6, 4, 1.), foot=L.boot, head=lambda q: oni_p(q, ONI, "#ffb52a", R, mask=True), nose=lambda q: tone(q, *ONI, 4), beard=lambda q: beard_p(q, ("#3a3438", "#151216", "#8a7f86")),
             bowl=lambda q: (metal(q, *LACQ, 4), [L.trim(q, (np.abs(q.S * 8 % 1 - .5) - .5) * 13, 1.1)], L.trim(q, (q.T - .06) * 44, 1.6)), peak=lambda q: (metal(q, *LACQ, 5), L.trim(q, (q.T - .9) * 18, 1.6)), shikoro=lambda q: (plates(q, 4, 22), plate_edge(q, .95, 0, w=1.7)), ear=lambda q: (metal(q, *RED, 5), L.trim(q, (disc(q)[0] - .85) * 9, 1.2)), ear_back=lambda q: metal(q, *RED, 5), crest=lambda q: (brass(q, 3), q.mix("#fff0b0", .5 * step(.3, .8, q.T))), sun=gear_p,
             sode=lambda q: (plates(q, 5, 9), plate_edge(q, .95, .03, 60, w=2.), over(q, step(.28, .26, np.abs(q.T - .5)) * 0, L.metal)), kusa=lambda q: (plates(q, 5, 26), over(q, step(.79, .80, q.T), lambda q: lames(q, RED, 5, w=26)), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), plate_edge(q, .95, 0, w=1.8)), rags=lambda q: (cloth(q, *RED, 13, 5, 1.), torn(q, "#3a1a1c", .75)), belt=rope_p, knot=lambda q: cord_p(q, 6), spike=lambda q: (metal(q, *GOLD[:2], "#fff0b0", 3)), sheath=lambda q: (metal(q, *LACQ, 4), over(q, step(.07, .06, q.T) + step(.92, .93, q.T), lambda q: brass(q, 3))),
             boiler=lambda q: boiler_p(q, L), seat=lambda q: (brass(q, 4), rivets(q, q.S * 140, (q.T - .6) * 30, 10, 1.8, GOLD[1])), piece=piece_p, core=lambda q: (q.base("#17c4b0"), q.mix("#a8fff0", step(.4, .1, np.hypot(q.S - .45, q.T - .45))), q.G.__setitem__(slice(None), .75)), hose=lambda q: (brass(q, 3), mace_rings(q, (.2, .5, .8), .03, BRASS[1])), pipe=lambda q: (metal(q, *COPPER, 3), mace_rings(q, (.3, .55), .025, BRASS[0]), glow(q, step(.86, .92, q.T), "#ff5a1e", None, .7)), pole=pole_wood, flag=flag_r,
             blade=lambda q: (steel(q, "#6b5a5e", "#2a2024", "#ffd0a0"), glow(q, step(.58, .70, q.S) + .9 * step(.55, .7, noise(q.P, 12, 6)), "#ff7a1e", "#ffe48c", .85)), hilt=lambda q: (tone(q, *RED, 3), q.mix(STRAW[2], .8 * step(.2, .1, np.abs((q.T * 5 + np.abs(q.S * 2 % 1 - .5)) % 1 - .5)))), tsuba=lambda q: brass(q, 3), tsuba_back=lambda q: brass(q, 3), fire=fire_t)
make_monster("demon_shogun", "hero", 360, (6000, 600), shape, PAINT, apart=("crest", "sun", "pole", "flag", "pipe", "blade", "hilt", "tsuba", "fire", "sheath"))
