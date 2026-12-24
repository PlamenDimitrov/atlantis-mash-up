"""Salamander Queen: a long low lizard of black stone with legs spread wide, a crest of molten spines and a glowing belly."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

CO = ("#454249", "#19171d", "#807b85")
TAIL = [(50, 47), (116, 42.6), (171, 29.4), (226, 16.2)]          # the tail bones of the long body


def body_w(p, *_):
    """Trunk and tail along y, softly from bone to bone."""
    y = p[1]
    if y < 44:
        return trunk_w(p)
    keys = [(44, "pelvis"), (66, "tail_01"), (100, "tail_01"), (134, "tail_02"), (156, "tail_02"), (188, "tail_03")]
    for (a, m), (b, n) in zip(keys, keys[1:]):
        if y <= b:
            t = (y - a) / (b - a)
            t = t * t * (3 - 2 * t)
            return {m: 1.} if m == n else {m: 1 - t, n: t}
    return {"tail_03": 1.}


ROWS = [(-66, 58, 21, 17, 19), (-50, 53, 27, 23, 26), (-30, 50, 33, 27, 30), (-4, 48, 34, 27, 30), (22, 47, 31, 24, 28), (44, 46.5, 26, 21, 25), (62, 46, 20, 17.5, 20), (84, 44.5, 16, 15, 16), (106, 42, 14, 13, 14), (130, 37.5, 12, 11.4, 12), (154, 31.5, 10, 9.6, 10), (178, 25.5, 8, 7.8, 8), (202, 20, 5.8, 5.6, 5.8), (226, 16.5, 3.4, 3.4, 3.4), (246, 16, .3, .3, .3)]


def top(y):
    a = np.array(ROWS)
    return float(np.interp(y, a[:, 0], a[:, 1] + a[:, 3]))


def shape(m):
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in ROWS], 16, W=body_w, up=(0, 0, 1), plane=(0, 1, 0), caps=(1, None), fn=6, fr=[0, 2, 3, 5, 8, 11, 14], size=(150, 330), big=1.25)
    beast_head(m, [(-58, 63, 19, 16, 17), (-75, 69, 26.5, 17, 13), (-92, 69.5, 28, 15, 10), (-108, 66, 24, 12, 8), (-121, 63, 17.5, 9, 6.5), (-130, 61.4, 10, 6, 5)],
               [(-76, 55, 25, 6, 9), (-96, 52, 24.4, 5, 8), (-113, 51.4, 19, 4.4, 7), (-125, 52.4, 12, 4, 5.4)], [(-78, 60, 24, 5, 6), (-100, 57.6, 22.6, 5, 6), (-119, 56.6, 14.6, 4.4, 4.6)],
               ((21, -108, 61, 8), (24.6, -96, 62, 6), (13, -121, 60, 9), (17.6, -108, 53, -7)), 16)
    for a, b, r in (((17, -72, 81), (27, -46, 100), 6), ((24, -72, 70), (42, -50, 80), 5.4), ((9, -92, 82), (13, -80, 95), 4.4)):
        m.horn("horn", [(*a, r), (*((np.array(a) + b) / 2 + (1, -1, 1)), r * .7), (*b, .3)], on("head"), n=5, size=(20, 40), fr=[0, 2], skip=r < 5)
    # Crest of molten spines.
    S = [(-56, 26, 9), (-40, 40, 11), (-22, 47, 12), (-2, 42, 12), (18, 35, 11), (37, 28, 10), (56, 23, 9), (75, 19, 8), (94, 16, 7.4), (113, 14, 7), (132, 12, 6.4), (151, 10.5, 6), (170, 9, 5.4), (188, 7, 4.6), (205, 6, 4)]
    for i, (y, h, r) in enumerate(S):
        z = top(y) - 4
        flame(m, "spine", [(0, y, z, r), (0, y + h * .22, z + h * .5, r * .66), (0, y + h * .62, z + h + 4, .2)], lambda p, y=y: body_w((0, y, 0)), n=5, thin=.38, skip=i > 7 or i in (0, 5), fr=[0, 2], size=(26, 50))
    for s, y, j in ((1, -36, 0), (1, -16, 1), (1, 6, 2), (1, 28, 3)):                      # a smaller row on each flank
        m.horn("scale", [(17, y, top(y) - 7, 6), (23, y + 7, top(y) + 6, .3)], lambda *_: body_w((0, 0, 0)) if y == 999 else {"spine_03": 1.}, n=4, size=(18, 20), skip=True) if y < -30 else \
            m.horn("scale", [(17, y, top(y) - 7, 6), (23, y + 7, top(y) + 6, .3)], on("spine_02" if y < 0 else "spine_01"), n=4, size=(18, 20), skip=True)
    F, E, P = "fl_upper_l", "fl_lower_l", "fl_paw_l"
    st = [(18, -42, 52, 13, 15, {"spine_03": .6, F: .4}), (34, -45, 49, 13.5, 14, F), (45, -44, 38, 11.5, 11.5, {F: .6, E: .4}), (48, -47, 25, 10, 9.6, E), (46, -51, 13, 9, 8, {E: .5, P: .5})]
    m.limb("leg", st, 10, mirror=True, up=(0, -1, .2), fn=4, fr=[0, 2, 4], big=1.2)
    F, E, P = "hl_upper_l", "hl_lower_l", "hl_paw_l"
    st = [(14, 46, 50, 13, 16, {"pelvis": .6, F: .4}), (32, 44, 50, 14, 16, F), (47, 45, 40, 12, 13, {F: .6, E: .4}), (50, 54, 25, 10, 10, E), (47, 58, 13, 8.6, 8, {E: .5, P: .5})]
    m.limb("hind", st, 10, mirror=True, up=(0, -1, .2), fn=4, fr=[0, 2, 4], big=1.2)
    for x, y, w in ((46, -53, "fl_paw_l"), (47, 55, "hl_paw_l")):
        m.limb("paw", [(x, y + 9, 7, 7, 6, w), (x, y, 8, 10, 8, w), (x + 1, y - 11, 5.4, 13, 5.4, w), (x + 1.4, y - 18, 3.6, 12, 3.6, w)], 8, up=(0, 0, 1), plane=(0, -1, 0), mirror=True, caps=(0, 1), fr=[0, 2], e=.7, big=1.2)
        for i, d in enumerate((-10, -3.4, 3.4, 10)):
            m.horn("claw", [(x + 1 + d, y - 15, 4.6, 4), (x + 1 + d * 1.3, y - 24, 5.4, 3), (x + 1 + d * 1.6, y - 35, .5, .2)], on(w), n=5, size=(16, 24), up=(0, 0, 1), skip=True)


def stone(q, uv, size, amount, seed=4):
    tone(q, *CO, seed, 9, .9)
    d, who = cracks(uv, 9, seed + 20)                                  # small plates of skin
    q.mix(CO[1], .7 * step(1.2, .4, d)), q.mix(CO[2], .3 * step(.7, .9, who) + .3 * step(2.6, 3.6, d) * step(.1, .5, q.N[:, 2]))
    lava(q, uv, size, 1.5, seed, amount, plain=.2)


def belly(q, k):
    """Glowing underside with broad plates."""
    q.mix("#a83a14", k), q.mix("#e8641c", k * step(.3, .7, noise(q.P, 10, 3)))
    b = np.abs(q.y / 8 % 1 - .5)
    q.mix("#4a1810", k * step(.36, .46, b)), q.mix("#ffb04a", .8 * k * step(.2, .02, b))
    q.G[:] = np.maximum(q.G * (1 - k), .75 * k * step(.46, .36, b))


def body_p(q):
    a = np.arctan2(q.x, q.z - 46) * 27
    stone(q, np.c_[q.y, a], 24, .6)
    belly(q, step(-.52, -.68, q.N[:, 2]) * step(120, 70, q.y))
    glow(q, .9 * step(5, 1.5, np.abs(q.x)) * step(.3, .8, q.N[:, 2]), HOT, None)


def head_p(q):
    stone(q, np.c_[q.x, q.y + q.z * .6], 17, .34, 7)
    x, y, z = np.abs(q.x), q.y, q.z
    eyes(q, (19.6, -96, 79), 4.4, "#ffa52e", "#fff2b8", stretch=(1.2, 1.5, .8), glows=1., big=1.5)
    dot(q, (19.6, -96.5, 79), 2, INK, stretch=(.6, 1.2, 1.6))
    brush(q, [(9, -109, 77), (18, -100, 83.4), (27, -84, 83)], 2.6, CO[1], 1.)
    brush(q, [(8, -109, 80), (17, -99, 86.6), (25, -84, 86)], 1.4, CO[2], .8)
    dot(q, (4.4, -131, 64), 1.8, INK, stretch=(1.2, 1.4, .8))
    q.mix(CO[1], .8 * step(-.35, -.6, q.N[:, 2]))


def leg_p(q):
    stone(q, along(q, 74, 70), 17, .55, 9)


maw_p = lambda q: (q.base("#d0501a"), glow(q, .7 + .3 * noise(q.P, 5, 2), "#ff8a24", "#ffd070"), q.mix("#5a180c", step(.36, .46, np.abs(q.S * 26 % 1 - .5))))
PAINT = dict(body=body_p, head=head_p, jaw=lambda q: (stone(q, along(q, 80, 56), 14, .3, 6), belly(q, step(-.6, -.8, q.N[:, 2]))), maw=maw_p, tooth=lambda q: bone(q, "#ffdc9a", "#c86a2a", "#fffbe8"), horn=lambda q: (bone(q, "#5a565e", CO[1], "#8d8892"), q.mix("#b8401a", step(.35, .6, q.T)), glow(q, step(.5, .85, q.T), HOT, HOT_L)),
             spine=lambda q: flame_p(q, "#8a2410", "#f0601a", "#ffd070"), scale=lambda q: (tone(q, *CO), glow(q, step(.45, .9, q.T), HOT, HOT_L)), leg=leg_p, hind=leg_p, paw=lambda q: (paw_p(q, CO, .5), lava(q, along(q, 50, 40), 13, 1.1, 5, .4, plain=.2)), claw=claw_p)
make_monster("salamander_queen", "hound", 450, (5000, 600), shape, PAINT, axis=1, body=False, sizes={"fl_upper": (.5, 1.), "fl_lower": (.5, 1.), "hl_upper": (.5, 1.), "hl_lower": (.5, 1.), "tail_01": (2.2, 1.), "tail_02": (2.2, 1.), "tail_03": (2.2, 1.)}, shift={"fl_upper": (14, 0, 0), "hl_upper": (14, 0, 0)})
