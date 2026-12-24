"""Tengu Swordmaster: a red long-nosed mountain spirit with big black wings, half open, and a sword in each hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

FE = ("#454b5e", "#14161f", "#8f9bbb")
OR = ("#d06a2a", "#5f2412", "#ffb566")
L = Look(metal=BRASS, skin=ONI, trim=GOLD, leather=BROWN_, crack=0)
R = 1.16


def wings(m):
    A = [np.array(p, float) for p in ((7, 18, 200), (34, 32, 228), (74, 38, 246), (112, 36, 236))]
    m.limb("wing", [(*p, a, b, "spine_05") for p, a, b in zip(A, (9, 13, 13, 5), (5, 5.4, 4.8, 2.6))], 8, up=(0, 1, 0), mirror=True, caps=(None, 3), size=(70, 120), fn=3, fr=[0, 2, 3])
    F = [(2.95, -14, 88), (2.5, -34, 102), (2.0, -52, 104), (1.5, -67, 98), (1.0, -80, 88), (.45, -92, 74)]
    if m.far:
        F = [F[i] for i in (0, 2, 4)]
    for i, (u, a, l) in enumerate(F):
        j = min(int(u), 2)
        o = A[j] + (A[j + 1] - A[j]) * (u - j)
        d = unit((math.cos(rad(a)), .22, math.sin(rad(a))))
        x = unit(np.cross(d, (0, 1, 0)))
        pts = feather_pts(l, 2.0 if not m.far else 3)
        m.slab("quill", pts if not m.far else [pts[k] for k in (0, 2, 4, 6)], o + (0, .8 + .8 * (i % 2), 0), x, d, 1.6, on("spine_05"), mirror=True, mid=(0, l * .5), size=(30, 100), big=1.2)
    for p, r in ((A[1], 9), (A[2], 7.5)):
        gear(m, "cog", p + (0, 5, 0), (0, 1, .1), r, on("spine_05"), 8, 2, 12, back=True, mirror=True, skip=True)


def shape(m):
    torso(m, 1.08, 1.04, MAN_)
    arms(m, 1.08, fr=(0, 4, 7))
    sleeve(m, 1.08, 16, jag=6, n=8)
    fists(m, 1.3)
    shins(m, 1.02)
    feet(m, 1.3)
    m.limb("geta", [(20, 6, 1.4, 9, 1.8, "foot_l"), (21, -12, 1.4, 10, 1.8, {"foot_l": .5, "ball_l": .5}), (22, -36, 1.4, 9.6, 1.8, "ball_l")], 4, up=(0, 0, 1), mirror=True, caps=(0, 0), e=.3, size=(40, 40), skip=True)
    human_head(m, R, 12, nose=False)
    f = lambda h: FH(h, R)
    m.horn("nose", [(0, -13 * R, f(240), 3.4 * R), (0, -20 * R, f(240.6), 2.9 * R), (0, -32 * R, f(243.4), 2.3 * R), (0, -40 * R, f(246), 1.8 * R), (0, -41.6 * R, f(246.4), .3)], on("head"), n=7, mirror=False, size=(24, 40), fr=[0, 3], up=(0, 0, 1))
    mane(m, R, back=22, z=222, n=11)
    beard(m, R, 26, 1.0, 9)
    m.limb("cap", [(0, -13 * R, f(257), 6.4, 5, "head"), (0, -13 * R, f(267), 6.8, 6, "head"), (0, -12.4 * R, f(270), 4, 3.6, "head")], 6, plane=(0, 0, 1), caps=(None, 1), size=(40, 20), skip=True)
    fur_collar(m, 1.0, 1.06, 196, 9, 14, "straw", 6, skip=True)
    wings(m)
    skirt(m, [(150, -2, 24, 18, 18), (108, -2, 36, 27, 28), (46, 0, 44, 32, 36)], 14, part="robe", jag=9, fn=6, fr=[0, 2])
    for x in (-10, 0, 10):
        m.limb("strip", [(x, -20.6, 150, 5, 1.6, "pelvis"), (x * 1.2, -29.4, 108, 5.4, 1.6, {"pelvis": .5, "thigh_l": .25 + x * .02, "thigh_r": .25 - x * .02}), (x * 1.3, -33.4, 72 - 6 * (x == 0), 5.6, 1.6, {"pelvis": .4, "thigh_l": .3 + x * .025, "thigh_r": .3 - x * .025})], 4, up=(0, -1, 0), e=.3, caps=(None, 0), size=(18, 70), skip=True)
    rope_belt(m, .96, .96, 151, 12, knot=False)
    for x, z in ((13, 192), (12, 172)):
        m.dish("pom", (x, -19 if z > 180 else -20, z), (.2, -1, .1), 6, 6, 5, on("spine_05"), n=7, rings=(0, .7, 1), lip=2, mirror=True, skip=True, size=(20, 20))
    sheath(m, ((26, -16, 154), (32, 4, 136), (39, 38, 112), (43, 64, 98)))
    for s, w, o in ((-1, "hand_r", C), (1, "hand_l", HAND)):
        katana(m, w, o, (.58 * s, -.48, -.42), (-.3 * s, -.9, .35), 112, 6.6)


def torso_p(q):
    cloth(q, *INDIGO, 6, 2, .8)
    f, x, z = step(.2, 0, q.N[:, 1]), q.x, q.z
    k = f * step(0, -1, np.abs(x) - (z - 176) * .30)
    over(q, k * step(176, 177, z), L.skin)
    for s in (1, -1):
        d, _ = line(np.c_[x * s, z], [(13, 214), (-2, 176), (-10, 150)])
        edge(q, np.where(f > .5, d, 99), 1.7, *OR[:2])
        d, _ = line(np.c_[x * s, z], [(14, 210), (12, 150)])
        over(q, f * step(2.2, 1.8, d), lambda q: tone(q, *RED, 3))


def head_p(q):
    oni_p(q, ONI, "#ffd23a", R, tusks=False, hairs=WHITE_)
    brush(q, [(2, -17, 245), (6, -15, 249), (12, -10, 253)], 2., WHITE_[0], 1.)


PAINT = dict(torso=torso_p, arm=lambda q: (L.skin(q), over(q, step(.56, .55, q.T), lambda q: cloth(q, *INDIGO, 5, 3, .8))), sleeve=lambda q: (cloth(q, *INDIGO, 6, 3, .9), over(q, step(.80, .81, q.T + .02 * np.sin(q.S * 40)), lambda q: cloth(q, *OR, 6, 3, .7)), q.mix(INK, .8 * step(.02, .01, np.abs(q.T + .02 * np.sin(q.S * 40) - .805)))), hand=L.hand, thumb=L.skin, leg=lambda q: (L.skin(q), over(q, step(.66, .67, q.T) * step(.93, .92, q.T), lambda q: tone(q, *WHITE_, 3)), q.mix(INK, .7 * step(.36, .46, np.abs((q.T * 26 + q.S) % 1 - .5)) * step(.66, .67, q.T) * step(.93, .92, q.T))), foot=lambda q: (L.skin(q), q.mix("#2a1416", step(.05, .03, np.abs(np.abs(q.S - .5) - .12)) * step(.45, .5, q.T))), geta=lambda q: wood(q, "#6b442c", "#2f1b12", "#a8754e"),
             head=head_p, nose=lambda q: (tone(q, *ONI, 4), q.mix(ONI[2], .6 * step(.12, .02, np.abs(q.S - .5)))), mane=lambda q: hair(q, WHITE_, 16, 4, 3, .8), beard=lambda q: beard_p(q, WHITE_), cap=lambda q: (metal(q, *LACQ, 3), L.trim(q, (q.T - .1) * 20, 1.2)), straw=lambda q: straw_p(q, 20, 2), wing=lambda q: plumes(q, FE, 7, 9), quill=lambda q: feather(q, FE, "#8f9cc8"), cog=gear_p, cog_back=gear_p,
             robe=lambda q: (cloth(q, *INDIGO, 13, 4, 1.), over(q, step(.80, .81, q.T + .03 * np.sin(q.S * 60)), lambda q: cloth(q, *OR, 13, 4, .8)), q.mix(INK, .8 * step(.012, .005, np.abs(q.T + .03 * np.sin(q.S * 60) - .805)))), strip=lambda q: (cloth(q, *OR, 2, 4, .8), q.mix(INK, .7 * step(.42, .47, np.abs(q.S - .5))), L.trim(q, (q.T - .93) * 70, 1.4)), belt=lambda q: (tone(q, *STRAW, 3, 8, .7), q.mix(STRAW[1], .7 * step(.36, .46, np.abs(q.T * 3 % 1 - .5)))), pom=lambda q: coat(q, WHITE_, 3, (0, 0, 1), 1.5, .4),
             blade=lambda q: (steel(q, "#b9c4cd", "#59646f", "#ffffff"), q.mix("#ffffff", .7 * step(.6, .8, q.S))), hilt=lambda q: (tone(q, *RED, 3), q.mix(STRAW[2], .8 * step(.2, .1, np.abs((q.T * 5 + np.abs(q.S * 2 % 1 - .5)) % 1 - .5)))), tsuba=lambda q: brass(q, 3), tsuba_back=lambda q: brass(q, 3), sheath=lambda q: (metal(q, *LACQ, 4), over(q, step(.07, .06, q.T) + step(.92, .93, q.T), lambda q: brass(q, 3))))
make_monster("tengu_swordmaster", "hero", 240, (3500, 400), shape, PAINT, apart=("wing", "quill", "cog", "blade", "hilt", "tsuba", "sheath"))
