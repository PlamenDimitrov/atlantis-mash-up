"""Iron Coachman: a driver without a head; ghost fire burns in his high collar. Whip in the right hand, lantern in the left."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

CO = ("#2f5566", "#10222c", "#84b9c6")
L = Look(metal=IRON, skin=BLACK, trim=("#6fb0b4", "#c6f2ee"), leather=BROWN_, crack=0)


def cape_ww(p, *_):
    w = torso_w(p)
    k = .55 * float(step(24, 44, abs(p[0])) * step(214, 196, p[2]))
    return dict(sorted(mixw(w, {"upperarm_l" if p[0] > 0 else "upperarm_r": 1.}, k).items(), key=lambda i: -i[1])[:4]) if k > .01 else w


def norm(f):
    def g(p, *a):
        w = f(p)
        t = sum(w.values())
        return {k: v / t for k, v in w.items()}
    return g


def shape(m):
    torso(m, 1.14, 1.08, MAN_, n=16)
    arms(m, 1.24, 10, fore=1.14)
    fists(m, 1.36)
    legs(m, 1.16, 10, low=1.2)
    feet(m, 1.34)
    # High collar with the fire inside, on the head bone.
    H = {"neck_02": .5, "head": .5}
    m.limb("collar", [(0, 1, 208, 25, 17, "spine_05", dict(bb=20)), (0, 2, 222, 20, 16.5, {"spine_05": .4, "neck_01": .6}, dict(bb=19)), (0, 3, 243, 23.5, 19, H, dict(bb=22))], 12, plane=(0, 0, 1), arc=(26, 334), both=True, size=(130, 36), fn=6, fr=[0, 2])
    m.limb("fire", [(0, -1, 216, 9, 8, "head"), (0, -1, 226, 14.5, 12.5, "head"), (0, 0, 236, 14, 12, "head"), (0, 1, 246, 8.4, 7.6, "head"), (0, 3, 258, .3, .3, "head")], 8, caps=(1, None), size=(70, 50), fn=5, fr=[0, 2, 4])
    for x, y, z, l in ((8, -4, 238, 16), (-8, 3, 238, 13)):
        flame(m, "wisp", [(x, y, z, 5), (x * 1.3, y, z + l * .5, 4), (x * 1.1, y + 1, z + l, .2)], "head", up=(0, -1, 0), thin=.7, skip=True)
    for i, (lo, w, d) in enumerate(((176, 47, 25), (189, 43, 22.6), (200, 38, 20.4))):
        m.limb("capelet", [(0, 1, 214 + i, 17, 13, None, dict(bb=15)), (0, 1, 206 + i, 33 - i, 17, None, dict(bb=20)), (0, 1, lo, w, d, None, dict(bb=d + 4))], 14, W=norm(cape_ww), plane=(0, 0, -1), both=True, size=(150, 44), fn=6, fr=[0, 2], skip=i == 1)
    skirt(m, [(150, -2, 23.6, 18.4, 18), (118, -2, 33, 24, 26), (42, 2, 46, 31, 41)], 16, part="coat", arc=(20, 340), jag=9, fn=6, fr=[0, 2])
    belt(m, 1.0, 1.0, True, 150, 12)
    for x in (1, -1):
        m.limb("pouch", [(27 * x, -13, 150, 6, 5, "pelvis"), (29 * x, -14, 146, 7.4, 6.4, "pelvis"), (29 * x, -14, 130, 7, 6.4, "pelvis")], 6, up=(.7 * x, -.7, 0), plane=(0, 0, -1), caps=(1, 1), size=(30, 22), e=.7, skip=True)
    m.dish("knee", (17.8, -14.6, 73), (.1, -1, .15), 10, 12.5, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    # Whip: short, curved, stiff.
    D = unit((-.5, -.72, .3))
    m.limb("grip", [(*(C + D * t), r, r, "hand_r") for t, r in ((-15, 4.4), (-11, 3), (24, 3), (26, 4), (30, 2.6))], 7, caps=(1, None), size=(24, 60), fn=3, fr=[0, 4])
    p = C + D * 29
    w = curve([(*p, 3.2), (*(p + (-18, -20, 8)), 3), (*(p + (-36, -30, -8)), 2.8), (*(p + (-40, -30, -38)), 2.5), (*(p + (-28, -28, -62)), 2.2), (*(p + (-6, -30, -72)), 1.8), (*(p + (10, -34, -62)), .4)], 17)
    m.limb("whip", [(*a[:3], a[3], a[3], "hand_r") for a in w], 6, up=(0, -1, 0), size=(24, 190), fn=3, fr=[0, 4, 8, 12, 16])
    # Lantern under the left hand.
    x, y, z = HAND + (3, -4, 0)
    m.limb("ring", [(x + a, y, z + b, 1.6, 1.6, "hand_l") for a, b in ((-8, -22), (-9, -10), (-5, -2), (5, -2), (9, -10), (8, -22))], 5, up=(0, -1, 0), size=(12, 50), skip=True)
    lantern(m, (x, y, z - 57), 1.12, "hand_l", skip_base=False)


def coat(q, n=6, seed=2, k=.8):
    cloth(q, *CO, n, seed, k)


def torso_p(q):
    coat(q)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    L.trim(q, np.where(f > .5, q.x - 3, 99), .8), rivets(q, z, np.where(f > .5, x - 12, 99), 11, 1.6, "#c9a05c")
    d, _ = line(np.c_[q.x, z], [(-28, 206), (0, 180), (28, 152)])
    over(q, step(3.6, 3.2, d), L.hide), q.mix(INK, .85 * step(.6, .2, np.abs(d - 3.5)))


def fire_p(q):
    n = noise(q.P * (1, 1, .5), 6, 4)
    q.base("#19bfae"), q.mix("#0c6f74", .7 * step(.5, .3, n)), q.mix(TEAL_L, .9 * step(.48, .66, n + .25 * q.T)), q.mix("#ffffff", .7 * step(.7, 1, q.N[:, 2] * .6 + n * .6))
    q.G[:] = .8 + .2 * step(.5, .7, n)


PAINT = dict(torso=torso_p, arm=lambda q: (coat(q, 5, 3), L.wraps(q, .50, .6), over(q, step(.60, .61, q.T), lambda q: L.metal(q, 4)), L.trim(q, (q.T - .61) * 80, 1.2), L.trim(q, (q.T - .95) * 80, 1.2)), hand=lambda q: (metal(q, *BLACK, 7), fist_lines(q, BLACK[1])), thumb=lambda q: metal(q, *BLACK, 7), leg=lambda q: (cloth(q, "#5c524c", "#28211f", "#978a80", 4, 3, .8), over(q, step(.54, .55, q.T), lambda q: L.metal(q, 6)), L.trim(q, (q.T - .54) * 110, 1.4), L.trim(q, (q.T - .95) * 110, 1.4)), foot=L.boot,
             collar=lambda q: (coat(q, 5, 6, .6), L.trim(q, (q.T - .93) * 36, 1.5), q.mix(TEAL, .55 * step(.5, 1, q.T) * step(.0, .3, (q.N * np.c_[-q.x, -q.y, 0 * q.x]).sum(1) / 20)), glow(q, .35 * step(.6, 1, q.T) * step(.0, .3, (q.N * np.c_[-q.x, -q.y, 0 * q.x]).sum(1) / 20), TEAL)), fire=fire_p, wisp=fire_p,
             capelet=lambda q: (coat(q, 13, 7, .9), L.trim(q, (q.T - .93) * 44, 1.4), q.mix(CO[1], .5 * step(.75, .6, q.T))), coat=lambda q: (coat_hem(q, CO, L.R, n=12), q.mix("#7d6a50", .5 * step(.78, 1, q.T) * step(.45, .7, noise(q.P, 8, 5)))), belt=L.belt, buckle=lambda q: metal(q, *BRASS, 2), pouch=lambda q: (L.hide(q), q.mix(INK, .8 * step(.05, .02, np.abs(q.T - .45)))), knee=L.plate,
             grip=lambda q: (L.hide(q), over(q, step(.13, .12, q.T) + step(.78, .8, q.T), lambda q: brass(q, 3)), q.mix(INK, .6 * step(.3, .45, np.abs(q.T * 12 % 1 - .5)))), whip=lambda q: (tone(q, "#8a6a4e", "#35241b", "#d2ad85", 3), q.mix("#35241b", .8 * step(.2, .4, np.abs((q.T * 36 + q.S * 2) % 1 - .5))), over(q, step(.40, .43, np.abs(q.T * 6 % 1 - .5)), lambda q: brass(q, 3))), ring=lambda q: brass(q, 4), lamp=lambda q: lamp_p(q, TEAL, TEAL_L), lamptop=lambda q: brass(q, 3), lampbase=lambda q: brass(q, 4))
make_monster("iron_coachman", "hero", 240, (3500, 400), shape, PAINT, apart=("fire", "wisp", "whip", "grip"))
