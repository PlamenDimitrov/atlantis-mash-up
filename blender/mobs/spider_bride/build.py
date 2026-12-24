"""Spider Bride: a pale woman in a white wedding robe on the body of a red and black spider, a golden needle in each hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

L = Look(metal=BRASS, skin=("#f0e2da", "#a58a90", "#ffffff"), trim=GOLD, crack=0)
LEGS = [("claw_l_01", "claw_l_02", (22, -30, 62), (50, -72, 92), (60, -102, 0)), ("leg_l_1a", "leg_l_1b", (32, -14, 62), (78, -36, 98), (104, -54, 0)), ("leg_l_2a", "leg_l_2b", (34, 6, 62), (84, 12, 98), (114, 18, 0)), ("leg_l_3a", "leg_l_3b", (28, 24, 62), (68, 60, 96), (92, 92, 0))]
J = dict(body=(0, 10, 70, 40), claw_l_pinch=(56, -88, 44, 18), **{b: (*p, l) for a, c, p, k, f in LEGS for b, p, l in ((a, p, 36), (c, k, 60))})
SS, TT = .74, (0, -18, -8)
R = 1.2


def lady(m):
    torso(m, 1., 1., LADY)
    arms(m, .84, 7, fr=(0, 4, 7))
    sleeve(m, 1.12, 34, jag=0, n=8, wide=1.1)
    if not m.far:
        fists(m, 1.1)
    f = lambda h: FH(h, R)
    human_head(m, R, 12)
    crown(m, [(236, 12.6, 6, 16), (250, 13.4, 13, 17), (260, 11.6, 11.6, 14.6), (268, 6, 6, 8)], R, part="hair", top=2, n=11, size=(90, 50), fr=[1, 3]) if False else m.limb("hair", [(0, -2.6 * R, f(270), 5 * R, 5 * R, "head", dict(bb=6 * R)), (0, -2.6 * R, f(262), 11.6 * R, 11.4 * R, "head", dict(bb=14.6 * R)), (0, -2.6 * R, f(250), 14 * R, 12 * R, "head", dict(bb=18 * R)), (0, -2.6 * R, f(232), 13.4 * R, 8 * R, "head", dict(bb=17 * R))], 11, plane=(0, 0, -1), arc=(42, 318), both=not m.far, caps=(2, None), size=(90, 60), fn=6, fr=[0, 2, 3])
    m.limb("bun", [(0, 6, f(264), 6, 6, "head"), (0, 9, f(270), 11, 10, "head"), (0, 11, f(279), 11, 10, "head"), (0, 12, f(285), 5, 5, "head")], 9, up=(0, -1, 0), plane=(0, 0, 1), caps=(1, 1), size=(50, 40), skip=True)
    m.limb("veil", [(0, -2.6 * R, f(273), 8 * R, 8 * R, "head", dict(bb=16 * R)), (0, -2.6 * R, f(264), 14.6 * R, 14.4 * R, "head", dict(bb=22 * R)), (0, -2.6 * R, f(251), 17 * R, 12 * R, "head", dict(bb=23 * R)), (0, 2, f(214), 21 * R, 8 * R, "head", dict(bb=22 * R))], 11, plane=(0, 0, -1), arc=(58, 302), both=not m.far, caps=(2, None), size=(110, 80), fn=6, fr=[0, 1, 3])
    for s in (1, -1):
        for a, l in ((42, 26), (66, 24)):
            d = np.array((s * math.sin(rad(a)), .1, math.cos(rad(a))))
            o = np.array((0, 10, f(276)))
            m.limb("pin", [(*(o + d * 6), 1.3, 1.3, "head"), (*(o + d * l), 1.3, 1.3, "head"), (*(o + d * (l + 1)), 3.4, 3.4, "head"), (*(o + d * (l + 6)), 1., 1., "head")], 5, up=(0, -1, 0), size=(16, 30), skip=True)
        m.limb("tassel", [(17.6 * R * s, -8 * R, f(252), 1.4, 1.4, "head"), (18 * R * s, -9 * R, f(242), 2.4, 2.4, "head"), (18 * R * s, -9 * R, f(226), 3, 3, "head")], 5, up=(0, -1, 0), caps=(None, 1), size=(12, 30), skip=True)
    m.limb("obi", [(0, -2, 168, 20, 17, None, dict(bb=14.4)), (0, -2, 146, 19, 16.4, None, dict(bb=15))], 12, plane=(0, 0, -1), caps=(-1, -1), size=(110, 30), skip=m.far)
    for s in (1, -1):
        m.limb("bow", [(0, 15, 160, 3, 4, "body"), (14 * s, 20, 165, 4, 10, "body"), (23 * s, 20, 163, 2, 9, "body")], 6, up=(0, 1, 0), caps=(1, 1), size=(30, 30), skip=True)
        m.limb("bow", [(3 * s, 16, 158, 4, 2, "body"), (12 * s, 26, 134, 6, 2, "body")], 5, up=(0, 1, 0), caps=(None, 0), size=(20, 30), skip=True)
    m.limb("gown", [(0, -2, 150, 18.6, 15, None, dict(bb=14.6)), (0, -4, 122, 32, 27, None, dict(bb=24)), (0, -6, 92, 45, 38, None, dict(bb=30)), (0, -8, 80, 50, 43, None, dict(bb=32))], 14, plane=(0, 0, -1), both=not m.far, jag=6, size=(170, 90), fn=7, fr=[0, 2, 3], big=1.2)
    d = unit((.55, -.45, .85))
    m.limb("needle", [(*(HAND + d * t), r, r, "hand_l") for t, r in ((-34, .3), (-10, 2), (40, 1.8), (46, 4), (53, 3.4), (58, .5))], 5, up=(0, -1, 0), mirror=True, size=(16, 100), skip=True)


def shape(m):
    B = "body"
    m.limb("belly", [(0, y, z, a, b, B, dict(bb=c)) for y, z, a, b, c in ((116, 82, 5, 6, 6), (106, 86, 24, 22, 20), (84, 91, 40, 34, 32), (58, 92, 45, 38, 34), (36, 86, 34, 28, 26), (22, 76, 18, 17, 17))], 14, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, None), big=1.35, fn=7, fr=[0, 3, 5])
    m.limb("chest", [(0, y, z, a, b, B, dict(bb=c)) for y, z, a, b, c in ((30, 72, 20, 17, 16), (8, 70, 33, 20, 20), (-14, 68, 32, 19, 19), (-30, 64, 23, 14, 14), (-37, 62, 14, 8, 8))], 12, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 2), big=1.1, fn=6, fr=[0, 2, 4])
    gear(m, "cog", (0, 66, 131), (0, .1, 1), 15, on(B), 10, 3, 8, skip=True)
    mini(m, SS, TT, "body", lady)
    k = 7
    for a, b, p, q, f in LEGS:
        p, q, f = (np.array(v, float) for v in (p, q, f))
        o = unit((q - p) * (1, 1, 0))
        i = p - o * 8
        m.limb("leg_a", [(*i, 6, 6, a), (*(p + (q - p) * .25), 7.4, 8.4, a), (*(p + (q - p) * .8), 6.2, 7, a), (*(q + o * 2), 7.8, 8.4, a)], k, up=(0, 0, 1), mirror=True, size=(46, 60), caps=(None, None if m.far else 2), fn=3, fr=[0, 3])
        m.limb("leg_b", [(*(q + (0, 0, 5)), 6, 6, b), (*(q + (f - q) * .14 + o * 3), 7.6, 8.6, b), (*(q + (f - q) * .5 + o * 5), 5, 5.8, b), (*(q + (f - q) * .56 + o * 5), 6.4, 7, b), (*(q + (f - q) * .82 + o * 3), 4, 4.6, b), (*f, .6, .6, b)], k, up=o, mirror=True, size=(46, 90), caps=(None if m.far else 1, None), fn=3, fr=[0, 5])


def belly_p(q):
    metal(q, *LACQ, 4)
    t = q.S - .5                                             # 0 = top
    a = np.abs(t)
    over(q, step(.12, .115, a), lambda q: metal(q, *RED, 3)), L.trim(q, (a - .12) * 230, 1.6)
    v = (q.T * 7 + 1.2 * a) % 1
    q.mix(INK, .9 * step(.08, .03, np.minimum(v, 1 - v)) * step(.30, .29, a)), L.trim(q, np.where(a < .30, (v - .14) * 16, 99), 1.)
    over(q, step(.30, .31, a), lambda q: (tone(q, "#5a3230", "#1f1012", "#9a6458", 4), q.mix(INK, .8 * step(.3, .46, np.abs(q.T * 12 % 1 - .5))))), L.trim(q, (a - .305) * 230, 1.6)
    emb = np.abs((q.S * 16) % 1 - .5)
    q.mix(RED[0], .9 * step(.18, .14, np.hypot(emb, ((v - .55) * .9))) * step(.14, .16, a) * step(.28, .27, a))


def leg_a(q):
    metal(q, *LACQ, 5)
    over(q, step(.20, .15, np.abs(q.S - .5)) * step(.28, .32, q.T) * step(.74, .72, q.T), lambda q: metal(q, *RED, 3)), over(q, step(.80, .81, q.T), lambda q: brass(q, 4)), [L.trim(q, (q.T - t) * 60, 1.2) for t in (.28, .78)], rivets(q, q.S * 46, (q.T - .9) * 60, 11, 1.6, GOLD[1])


def leg_b(q):
    metal(q, *LACQ, 6)
    over(q, step(.20, .15, np.abs(q.S - .5)) * step(.10, .14, q.T) * step(.5, .48, q.T), lambda q: metal(q, *RED, 3)), over(q, step(.50, .51, q.T) * step(.62, .61, q.T), lambda q: brass(q, 4)), [L.trim(q, (q.T - t) * 90, 1.3) for t in (.10, .50, .62)], over(q, step(.80, .81, q.T), lambda q: brass(q, 5))


def torso_p(q):
    in_mini(q, SS, TT)
    cloth(q, *WHITE_, 6, 2, .5)
    f, x, z = step(.2, 0, q.N[:, 1]), q.x, q.z
    over(q, f * step(0, -1, np.abs(x) - (z - 186) * .36) + step(209, 210, z), L.skin)
    for s in (1, -1):
        d, _ = line(np.c_[x * s, z], [(11, 212), (-2, 182), (-10, 150)])
        over(q, f * step(2.8, 2.4, d), lambda q: tone(q, *RED, 3)), q.mix(INK, .7 * f * step(.5, .2, np.abs(d - 2.8)))


def head_p(q):
    L.skin(q)
    in_mini(q, SS, TT)
    head_space(q, R)
    human_face(q, "#8f6a78", "#ffffff", "#c22a2a", 1., "#b3202c", r=2.)
    dot(q, (0, -15, 251), 1.6, "#b3202c", 1., stretch=(1, 2, 1))


def flowers(q, w, h, n=22, seed=3):
    r = np.random.default_rng(seed)
    x, y = q.S * w, q.T * h
    for cx, cy in np.c_[r.uniform(0, w, n), r.uniform(h * .3, h * .85, n)]:
        a, d = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy)
        q.mix(GOLD[0], .95 * step(.4, 0, d - 3.4 - 1.3 * np.cos(a * 5))), q.mix("#b3392c", step(1.3, .9, d))


BLK = ("#33303a", "#121015", "#7c7890")
PAINT = dict(belly=belly_p, chest=lambda q: (metal(q, *LACQ, 3), L.trim(q, np.where(q.z > 62, (np.abs(q.y + 5) % 22) - 11, 99), 1.2)), cog=lambda q: (gear_p(q), q.mix(RED[0], step(.2, .18, disc(q)[0]))), leg_a=leg_a, leg_b=leg_b, torso=torso_p, arm=lambda q: tone(q, *RED, 3), sleeve=lambda q: (cloth(q, *WHITE_, 6, 3, .6), flowers(q, 70, 50, 9, 4), over(q, step(.88, .89, q.T), lambda q: tone(q, *RED, 3)), L.trim(q, (q.T - .88) * 50, 1.2)), hand=L.hand, thumb=L.skin, head=head_p, nose=L.skin, hair=lambda q: hair(q, BLK, 16, 4, 3, .8), bun=lambda q: hair(q, BLK, 10, 4, 2, .8),
             veil=lambda q: (cloth(q, "#efe9e0", "#a39a9c", "#ffffff", 7, 4, .8), L.trim(q, (q.T - .95) * 80, 1.4), L.trim(q, (np.abs(q.S - .5) - .325) * 150, 1.2)), pin=lambda q: brass(q, 3), tassel=lambda q: hair(q, RED, 6, 3, 1), obi=lambda q: (cloth(q, *RED, 4, 3, .4), [L.trim(q, (q.T - t) * 30, 1.2) for t in (.08, .5, .92)], q.mix(GOLD[0], .9 * step(.2, .14, np.hypot(q.S * 9 % 1 - .5, (q.T * 2 % 1 - .5) * .9)))), bow=lambda q: (cloth(q, *RED, 3, 3, .8), L.trim(q, (q.T - .9) * 30, 1.2)),
             gown=lambda q: (cloth(q, *WHITE_, 14, 4, .9), flowers(q, 170, 80, 26), over(q, step(.90, .91, q.T), lambda q: cloth(q, *RED, 14, 4, .6)), L.trim(q, (q.T - .90) * 90, 1.4), over(q, step(.035, .033, np.abs(q.S - .5)), lambda q: cloth(q, *RED, 3, 4, .6)), L.trim(q, (np.abs(q.S - .5) - .035) * 170, 1.)), needle=lambda q: (brass(q, 3), q.mix("#fff4c0", .6 * step(.15, .05, np.abs(q.S - .5)))))
lab.build("spider_bride", "crab", 250, (3500, 400), shape, PAINT, J, axis=2, apart=("pin", "bun", "needle"))
