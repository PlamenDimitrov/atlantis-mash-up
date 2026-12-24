"""Coral Hulk: a huge drowned sailor, overgrown with red, orange and teal coral; his right fist is one big ball of coral."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

SK = ("#93b09c", "#42604f", "#d4ecd4")
L = Look(metal=BRASS, skin=SK, trim=GOLD, leather=BOOT, crack=0)
R = 1.16


def shape(m):
    torso(m, 1.26, 1.16, BIG)
    arms(m, 1.70, 9, fore=1.24)
    fists(m, 1.95, side="l")
    legs(m, 1.36, 8, low=1.16)
    boot_tops(m, 1.24)
    feet(m, 1.56)
    human_head(m, R, 13)
    beard(m, R, 30, 1.1, 9)
    tri(m, R, 249, 1.0, 1.0)
    skirt(m, [(150, -2, 32, 25, 23), (112, -2, 40, 30, 30), (58, 0, 46, 32, 38)], 15, part="coat", arc=(30, 330), jag=12, fn=6, fr=[0, 2])
    rope_belt(m, 1.24, 1.26, 148, 15)
    m.dish("buckle", (0, -31.5, 148), (0, -1, .03), 9, 9, 3, on("pelvis"), n=8, rings=(0, .7, 1), lip=2, skip=True, big=1.4)
    # The coral fist.
    c, w = np.array((-73, -29, 136.)), "hand_r"
    m.limb("ball", [(*(c + FORE * (-1, 1, 1) * t if False else c + right(FORE) * t), r, r, w) for t, r in ((-20, 9), (-15, 16), (-4, 21), (8, 20), (17, 13), (21, 5))], 9, up=(0, -1, .3), caps=(None, 1), size=(110, 80), big=1.4, fn=5, fr=[0, 2, 4])
    for i, d in enumerate(((-.8, -.5, .2), (-.3, -.9, -.4), (.3, -.95, .1), (-.95, .1, -.4), (-.6, .7, .1), (-.2, -.5, .85), (.1, -.5, -.9), (-.7, -.3, -.75))):
        d = unit(d)
        m.horn("knob", [(*(c + d * 17), 6.4), (*(c + d * 30), .5)], on(w), n=5, mirror=False, size=(24, 20), skip=i > 3)
    # Coral on the shoulders and arms: red, orange, teal.
    U = lambda s: {"clavicle_" + s: .5, "upperarm_" + s: .5}
    coral(m, "coral_o", (-34, 6, 214), (-.55, .2, 1), 1.25, U("r"), (-1, 0, .4), r=4)
    coral(m, "coral_t", (-22, 16, 214), (-.1, .5, 1), 1.15, U("r"), (-1, .3, 0), r=3.8)
    coral(m, "coral_r", (-45, -2, 204), (-1, -.3, .5), .95, U("r"), (0, -1, .2), r=4.4, skip=True)
    coral(m, "coral_t", (34, 6, 214), (.5, .15, 1), 1.25, U("l"), (1, 0, .4), r=4)
    coral(m, "coral_o", (46, 0, 203), (1, -.2, .5), 1.0, U("l"), (0, -1, .3), r=4.4, skip=True)
    coral(m, "coral_r", (22, 18, 214), (.2, .6, 1), 1.0, U("l"), (1, .3, 0), r=4, skip=True)
    for s, l in ((1, "l"), (-1, "r")):
        coral(m, "coral_r", (s * 62, -6, 166), (s * .9, .1, .7), .95, "lowerarm_" + l, (0, .8, .4), r=4.2, skip=s > 0)
        coral(m, "coral_o" if s > 0 else "coral_r", (s * 66, -14, 154), (s * 1, -.1, .1), .7, "lowerarm_" + l, (0, .8, .4), r=4.4, skip=True)
    for i in range(3):          # plates of coral under the shoulder
        m.limb("shelf", [(-50 - i * 1.6, 2 - i, 196 - i * 9, a, b, {"upperarm_r": 1.}) for a, b in ((13, 14),)] + [(-49 - i * 1.6, 2 - i, 191 - i * 9, 8, 9, "upperarm_r")], 8, plane=(0, 0, 1), up=(0, -1, 0), caps=(2, None), size=(50, 14), skip=True)
    coral(m, "coral_t", (-13, -6, FH(256, R)), (-.4, 0, 1), .62, "head", (-1, 0, .2), r=3.6, skip=True)
    coral(m, "coral_r", (14, -8, FH(256, R)), (.4, 0, 1), .75, "head", (1, 0, .2), r=3.6, skip=True)


def reef(q, k, seed=4):
    """Painted coral crust: red with orange and teal, light cracks."""
    n, o = noise(q.P, 11, seed), noise(q.P, 6, seed + 5)
    def f(q):
        tone(q, *CO_R, seed, 5, .8), q.mix(CO_O[0], step(.55, .62, n)), q.mix(CO_T[0], step(.40, .34, n)), q.mix(CO_R[2], .6 * step(.62, .7, o))
        q.mix("#4a1820", .8 * step(.03, .012, np.abs(n - .55))), q.mix("#4a1820", .6 * step(.03, .012, np.abs(n - .4)))
    q.mix(INK, .6 * step(.02, .3, k) * step(.95, .6, k)), over(q, k, f), barnacles(q, 11, .22, seed + 2, k)


def torso_p(q):
    L.skin(q), muscles(q, SK[1], SK[2], 1.1)
    reef(q, step(.60, .64, noise(q.P, 17, 12) + .0014 * (q.z - 180)))
    f, x = step(.25, 0, q.N[:, 1]), np.abs(q.x)
    w = 13 + .13 * np.maximum(0, q.z - 160)
    k = np.maximum(1 - step(0, .2, q.N[:, 1]), 0)
    front = f * step(w - .3, w + .3, x) + (1 - f) * step(190, 184, q.z + 10 * np.sin(q.x * .15))
    q.mix(INK, .9 * f * step(w - 1.4, w - .8, x)), over(q, np.clip(front, 0, 1) * step(206, 202, q.z), lambda q: cloth(q, *NAVYC, 6, 3, .8)), edge(q, np.where(f > .5, x - w - 1, 99), 1.4, *GOLD)
    cracked(q, around(q), 30, 5, 1., .62)


def arm_p(q):
    L.skin(q), limb_lines(q, SK[1], SK[2]) if False else None
    reef(q, np.maximum(step(.56, .62, q.T + .08 * noise(q.P, 6, 3)), step(.28, .22, q.T + .06 * noise(q.P, 6, 4))), 6)
    a = step(1, .75, np.hypot((q.S % .5 - .25) * 20, (q.T - .78) * 9))
    q.mix(INK, step(1.3, 1.1, np.hypot((q.S % .5 - .25) * 20, (q.T - .78) * 9))), glow(q, a, GL, None, .85)


def ball_p(q):
    reef(q, np.ones(len(q.P)), 9)
    a = np.hypot((q.S * 3 % 1 - .5) * 8, (q.T - .42) * 7)
    q.mix(INK, step(1.25, 1.05, a)), glow(q, step(1, .8, a), GL, None, .85)


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=WEED, brow="#3a5040", lips="#4c5c50", old=True)
    eyes(q, (4.8, -14.5, 241), 1.9, "#7ff5e6", "#ffffff", socket="#243c34", stretch=(1.2, 2, .8), glows=1., big=1.7)


PAINT = dict(torso=torso_p, arm=arm_p, hand=L.hand, thumb=L.skin, ball=ball_p, knob=lambda q: coral_p(q, CO_R, "#ffe0c0"), shelf=lambda q: (tone(q, *CO_O, 3, 5, .7), q.mix(CO_O[2], .8 * step(.4, .1, q.T))), leg=lambda q: sea_leg(q, TROU), boottop=lambda q: (boot_top(q), barnacles(q, 10, .25, 4)), foot=boot_f, head=head_p, nose=L.skin, beard=lambda q: beard_p(q, WEED), hat=hat_c, brim=hat_b, coat=lambda q: coat_low(q, NAVYC, at=.7), belt=rope_p, knot=rope_p, buckle=L.plate, coral_r=lambda q: coral_p(q, CO_R), coral_o=lambda q: coral_p(q, CO_O), coral_t=lambda q: coral_p(q, CO_T))
make_monster("coral_hulk", "hero", 280, (3500, 400), shape, PAINT, apart=("hat", "brim", "coral_r", "coral_o", "coral_t", "ball", "knob", "shelf"), sizes={"head": 1.10, "neck_02": 1., "hand": 1.05, "thigh": (.86, 1.), "calf": (.86, 1.)}, shift={"head": (0, -4, -8)})
