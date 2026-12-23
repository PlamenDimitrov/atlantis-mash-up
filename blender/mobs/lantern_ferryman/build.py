"""Lantern Ferryman: a dark hooded skeleton with a boat pole and a big green lantern."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

RO, RO_D, RO_L = "#2c4a52", "#111f27", "#5c8a8c"
IR, IR_D, IR_L = "#6a5344", "#2a211f", "#b8977a"
C = right(HAND)
D = unit((-.55, .10, .83))


def shape(m):
    torso(m, .92, .95, fr=(0, 2, 5, 8))
    arms(m, .86, fr=(0, 3, 7))
    sleeve(m, 1.0, 20, jag=9, n=10)
    fists(m, .95, side="r")
    open_hand(m, 1.0, "l", 2)
    skirt(m, [(154, -2, 22, 17, 15), (138, -2, 21.5, 17, 16), (108, -2, 28, 21, 23), (64, 1, 37, 28, 34), (18, 4, 48, 35, 46)], 18, part="robe", W=robe_w, jag=17, fn=8, fr=[0, 2, 4])
    hood(m, 1.06, 14, peak=5)
    m.limb("mantle", [(0, 1, 226, 12, 11, None), (0, 0, 219, 18, 16, None), (0, 1, 209, 30, 19, None, dict(bb=21)), (0, 0, 186, 37, 23, None, dict(bb=25))], 14, W=torso_w, plane=(0, 0, -1), jag=12, both=True, size=(110, 56), fn=6, fr=[0, 2, 3])
    m.limb("belt", [(0, -2, 143, 23.5, 19, None), (0, -2, 137, 23.5, 19, None)], 12, W=robe_w, plane=(0, 0, -1), caps=(-1, -1), size=(90, 10), skip=True)
    if not m.far:
        for x, y, w in ((19, -14, 7), (-20, 12, 7.5)):
            m.limb("pouch", [(x, y, 138, w * .8, 4.5, "pelvis"), (x * 1.05, y * 1.1, 131, w, 6, "pelvis"), (x * 1.07, y * 1.12, 122, w * .9, 5.5, "pelvis")], 6, up=(x, y, 0), plane=(0, 0, -1), caps=(1, 2), e=.7, size=(26, 22))
        m.chain("chain", [(-17, -17, 138), (-19, -20, 130), (-20, -21, 122), (-20.5, -22, 114), (-21, -23, 106), (-21.5, -23.5, 98)], {"pelvis": .6, "thigh_r": .4}, 2.6)
        m.chain("chain", [(20, 14, 138), (22, 17, 130), (23, 19, 122), (24, 20, 114), (24.5, 21, 106)], {"pelvis": .6, "thigh_l": .4}, 2.6)
    a, b = C - D * 152, C + D * 116
    shaft(m, a, b, 2.7, "hand_r", part="pole", n=7, size=(18, 230))
    m.limb("tip", [(*a, 3.4, 3, "hand_r"), (*(a - D * 6), 6.5, 2.2, "hand_r"), (*(a - D * 20), .3, .3, "hand_r")], 4, size=(20, 22), flat=True, skip=True)
    h = b + np.array((-13, 0, 6.))                                      # hook, then the lantern under it
    k = [(*(h + 13 * np.array((math.cos(rad(t)), 0, math.sin(rad(t))))), 2.6, 2.6, "hand_r") for t in (-30, 20, 70, 120, 170, 215)]
    m.limb("hook", k, 6, up=(0, 1, 0), size=(18, 60), caps=(0, 1), fn=3, fr=[0, 2, 4])
    x, y, z = h + (-10.6, 0, -6)
    prof = [(0, 1.6, 1), (-7, 2.4, 1), (-11, 5, 1), (-15, 7, 1), (-24, 15.5, 1), (-27, 15.5, 1), (-28, 11, 1), (-53, 11.5, 1), (-54, 15, 1), (-58, 14.5, 1), (-65, 7, 1), (-72, 4, 1), (-80, .3, 1)]
    m.limb("lantern", [(x, y, z + p[0], p[1], p[1], "hand_r") for p in prof], 8, plane=(0, 0, -1), big=1.7, fn=5, fr=[0, 4, 6, 7, 12], flat=True)
    for i in range(4):
        a = rad(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        m.horn("claw", [(x + 14 * c, y + 14 * s, z - 26, 1.8), (x + 20 * c, y + 20 * s, z - 20, 1.6), (x + 20 * c, y + 20 * s, z - 11, .2)], on("hand_r"), n=4, mirror=False, size=(12, 20), skip=True)


def robe(q, n=12, seed=1, k=.9):
    cloth(q, RO, RO_D, RO_L, n, seed, k)


def robe_p(q):
    robe(q, 14)
    q.mix(RO_D, .8 * step(.035, .01, np.abs(q.S - .5)) * step(.2, .3, q.T))
    torn(q, "#3d3430", .85, .82)


def face_p(q):
    q.base("#080c10")
    x, y = (q.S - .5) * 26 * 1.06, (.5 - q.T) * 40 * 1.06                # the skull in the shadow of the hood
    X = np.abs(x)
    h = np.maximum(np.hypot(x / 8.6, (y - 2) / 9.5), 0)
    jaw = np.maximum(X / 5.6, np.abs(y + 7) / 6.5)
    s = np.minimum(h, jaw)
    q.mix("#b9b8a0", step(1.05, .92, s))
    q.mix("#5f6a62", .6 * step(.55, 1., s))
    q.mix(INK, step(1.12, .95, np.hypot((X - 3.6) / 2.6, (y - .8) / 2.5)))
    a = step(1.1, .7, np.hypot((X - 3.6) / 1.1, (y - .8) / 1.))
    glow(q, a, "#5ff5d2", "#ffffff")
    q.mix(INK, step(1.1, .9, X / 1.3 + np.abs(y + 3.6) / 2.2))
    t = step(2.0, 1.6, np.abs(y + 8.6)) * step(4.8, 4.2, X)
    q.mix(INK, step(2.8, 2.3, np.abs(y + 8.6)) * step(5.4, 4.9, X))
    q.mix("#d8d4b8", t * step(.45, .35, np.abs(x / 1.9 % 1 - .5)))
    q.mix(INK, t * step(.45, .2, np.abs(y + 8.6)))


def bone_hand(q):
    tone(q, "#b3b096", "#4c4a40", "#e6e2c8", 5)


def lantern_p(q):
    metal(q, IR, IR_D, IR_L, 6)
    z = q.T
    zz = q.z
    top = zz.max()
    d = top - zz                                                       # from the top down
    g = step(28.0, 28.8, d) * step(53.4, 52.6, d)
    s = q.S * 8 % 1
    bar = step(.36, .42, np.abs(s - .5))
    a = g * (1 - bar)
    q.mix("#1c8f86", a)
    q.mix("#58f2d2", a * step(17, 6, np.hypot((s - .5) * 12, d - 40.5)))
    q.mix("#f0fff4", a * step(8, 3, np.hypot((s - .5) * 11, (d - 40.5) * .7)))
    q.G[:] = a
    edge(q, d - 25.5, 1.4, "#b8977a", "#f0d5b0")
    edge(q, d - 56, 1.4, "#b8977a", "#f0d5b0")


iron = lambda q: metal(q, IR, IR_D, IR_L, 8)
PAINT = dict(torso=lambda q: robe(q, 10), arm=lambda q: robe(q, 5, 2), sleeve=lambda q: (robe(q, 6, 3), torn(q, RO_D, .7, .9)), hand=lambda q: (bone_hand(q), fist_lines(q, "#3c3a32")), thumb=bone_hand, finger=lambda q: (bone_hand(q), mace_rings(q, (.35, .65), .03)),
             robe=robe_p, hood=lambda q: (robe(q, 7, 4, .8), edge(q, q.y + 18, 1.2, RO_L)), face=face_p, mantle=lambda q: (robe(q, 9, 6), q.mix(RO_L, .5 * step(.03, .01, np.abs(q.T - .93)))), belt=lambda q: (leather(q, "#5b3c2a"), rivets(q, q.S * 90, (q.T - .5) * 10, 9, 1., IR_L)),
             pouch=lambda q: (leather(q, "#6b4630"), q.mix(INK, .8 * step(.05, .02, np.abs(q.T - .45))), dot(q, (19, -20, 131), 1.2, IR_L)), chain=iron, pole=lambda q: (wood(q, "#4c3a30", "#1f1614", "#86664c"), mace_rings(q, (.1, .55, .6, .93), .008, IR_L)),
             tip=lambda q: (metal(q, "#4c7f7c", "#1f3f45", "#a6d6c8", 8)), hook=iron, claw=iron, lantern=lantern_p)
build("lantern_ferryman", "hero", 250, (3000, 400), shape, PAINT, apart=("pole", "tip", "hook", "lantern", "claw"))
