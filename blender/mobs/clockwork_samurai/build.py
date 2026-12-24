"""Clockwork Samurai: a wind-up warrior of brass and wood in red plates, a golden key on his back and a long bladed pole in his hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

WD = ("#a5683a", "#4a2614", "#dda468")
L = Look(metal=BRASS, skin=WD, trim=GOLD, leather=BROWN_, crack=0)
R = 1.18


def shape(m):
    torso(m, 1.14, 1.12, MAN_)
    arms(m, 1.16, fore=1.2)
    fists(m, 1.42)
    shins(m, 1.16)
    feet(m, 1.4)
    human_head(m, R, 12)
    kabuto(m, R, 14)
    maedate(m, R, 1.0)
    sode(m, 1.06, 40, (36, 3, 212))
    kusazuri(m, 1.06, 1.04, 102, 14)
    rope_belt(m, 1.02, 1.04, 151, 11)
    S5 = "spine_05"
    gear(m, "cog", (8, -22.5, 186), (.12, -1, .05), 13, on(S5), 11, 2, 5)
    gear(m, "cog", (-12, -21.5, 176), (-.12, -1, 0), 9, on(S5), 9, 2, 4, skip=True)
    gear(m, "cog", (-9, -21, 195), (-.1, -1, .15), 7, on(S5), 8, 2, 4, skip=True)
    gear(m, "cog", (0, 20, 188), (0, 1, 0), 20, on(S5), 12, 3, 7, skip=True)
    key(m, (0, 24, 188), 1.5, S5, 35, 13)
    m.dish("knee", (17, -13.4, 71), (.1, -1, .1), 8.4, 9, 4, on("calf_l"), n=9, rings=(0, .6, 1), lip=5, mirror=True, skip=True, size=(30, 30))
    m.limb("elbow", [(47, 3, 173, 9, 9, "lowerarm_l"), (50, -.5, 167, 11.2, 11.2, "lowerarm_l"), (53, -4, 161, 9, 9, "lowerarm_l")], 8, up=(0, 0, 1), mirror=True, caps=(-1, -1), size=(60, 20), skip=True)
    D = unit((-.05, -.03, 1))
    m.limb("staff", [(*(C + D * t), 3, 3, "hand_r") for t in (-124, 74)], 6, up=(0, -1, 0), caps=(1, 0), size=(18, 210), fn=3)
    o = C + D * 76
    gear(m, "gear", o, (0, -1, .05), 12, on("hand_r"), 10, 3, 3, back=True, skip=False, fn=6)
    pts = [(-4, 6), (-5.4, 26), (-4, 50), (2, 72), (13, 92), (11, 66), (8.4, 44), (7, 24), (6, 6)]
    m.slab("blade", pts if not m.far else [pts[i] for i in (0, 2, 4, 6, 8)], o, (-1, 0, 0), D, 2.6, on("hand_r"), mid=(2.4, 44), size=(34, 100), big=1.2)


def planks_(q, n, seed=3):
    wood(q, *WD)
    q.mix(INK, .85 * step(.44, .485, np.abs(q.S * n % 1 - .5)))


def torso_p(q):
    wood(q, *WD)
    x, z = np.abs(q.x), q.z
    q.mix(INK, .85 * step(.8, .3, np.abs(x - 24 - .1 * (z - 180)))), q.mix(INK, .85 * step(.8, .3, np.abs(z - 166)))
    f = step(.1, -.1, q.N[:, 1])
    k = f * step(1.04, 1., np.hypot(q.x / 22, (z - 186) / 17.5))
    q.mix("#1c1416", k), L.trim(q, np.where(f > .5, (np.hypot(q.x / 22, (z - 186) / 17.5) - 1.04) * 20, 99), 1.8)
    over(q, step(206, 207, z), lambda q: metal(q, *IRON, 3))


def head_p(q):
    wood(q, *WD)
    head_space(q, R)
    f = step(0, -2, q.y)
    human_face(q, WD[1], WD[2], TEAL, 1., "#5a2418", r=2.3)
    for x in (4.6, ):
        brush(q, [(x, -16, 234), (x + .4, -15, 226)], .7, INK, 1.)
    brush(q, [(1.5, -17, 246), (6, -15, 249), (11, -11, 247)], 1.7, "#2a1410", 1.)


PAINT = dict(torso=torso_p, arm=lambda q: (planks_(q, 5), [over(q, step(.03, .025, np.abs(q.T - t)), lambda q: brass(q, 4)) for t in (.22, .92)]), elbow=lambda q: (brass(q, 5), rivets(q, q.S * 60, (q.T - .5) * 20, 10, 1.6, GOLD[1])), hand=lambda q: (wood(q, *WD), fist_lines(q, INK)), thumb=lambda q: wood(q, *WD), leg=lambda q: (planks_(q, 5), over(q, step(.42, .41, q.T), lambda q: cloth(q, "#7d6248", "#36271c", "#b8987a", 5, 4, .9)), [over(q, step(.025, .02, np.abs(q.T - t)), lambda q: brass(q, 4)) for t in (.62, .92)]), knee=lambda q: (brass(q, 3), L.trim(q, (disc(q)[0] - .5) * 9, 1.2)), foot=L.sandal, head=head_p, nose=lambda q: wood(q, *WD),
             bowl=lambda q: (metal(q, *RED, 4), [L.trim(q, (np.abs(q.S * 8 % 1 - .5) - .5) * 13, .9)], L.trim(q, (q.T - .06) * 44, 1.4)), peak=lambda q: (metal(q, *RED, 5), L.trim(q, (q.T - .9) * 18, 1.4)), shikoro=lambda q: (lames(q, RED, 4, w=22), plate_edge(q, .95, 0)), ear=lambda q: (metal(q, *RED, 5), L.trim(q, (disc(q)[0] - .85) * 9, 1.)), ear_back=lambda q: metal(q, *RED, 5), crest=lambda q: (brass(q, 3), q.mix("#fff0b0", .5 * step(.3, .8, q.T))), sun=gear_p, cog=gear_p, gear=gear_p, gear_back=gear_p, stem=lambda q: brass(q, 4), key=key_p,
             sode=lambda q: (lames(q, RED, 5, w=9), plate_edge(q, .95, .03, 60, w=1.8)), kusa=lambda q: (lames(q, RED, 4, w=26), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), plate_edge(q, .95, 0)), belt=rope_p, knot=lambda q: cord_p(q, 6), staff=lambda q: (wood(q, "#5a3426", "#26140f", "#94603f"), over(q, step(.44, .45, q.T) * step(.80, .79, q.T), lambda q: (tone(q, *RED, 3), q.mix(RED[1], .8 * step(.3, .45, np.abs((q.T * 40 + q.S) % 1 - .5))))), [L.trim(q, (q.T - t) * 210, 1.8) for t in (.03, .44, .80, .95)]), blade=lambda q: (steel(q, "#b9c4cd", "#59646f", "#ffffff"), q.mix("#ffffff", .7 * step(.3, .15, q.S))))
make_monster("clockwork_samurai", "hero", 250, (3500, 400), shape, PAINT, apart=("crest", "sun", "stem", "key", "staff", "gear", "blade"))
