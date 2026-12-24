"""Tower Guard: a brass giant with a small tower on each shoulder, clocks on chest and shield and a clock hand as spear."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

BL = ("#3f6597", "#172a48", "#94bbe6")
L = Look(metal=BRASS, skin=BL, trim=GOLD, leather=BROWN_, crack=0, eye=TEAL)
D = unit((-.10, -.06, 1))


def shape(m):
    torso(m, 1.2, 1.14, BIG, n=16, add=1)
    arms(m, 1.46, 10, fore=1.14)
    fists(m, 1.56)
    legs(m, 1.42, 10, low=1.14)
    feet(m, 1.55)
    helmet(m, 1.1, 14)
    for x, y, z, h in ((0, -3, 266, 28), (13, -5, 254, 20)):
        m.horn("spire", [(x, y, z, 3.6), (x, y, z + 5, 2.4), (x, y, z + 7, 3.4), (x, y, z + h, .3)], on("head"), n=6, mirror=x > 0, size=(20, 34), skip=x > 0, fr=[0, 3])
    m.dish("brow", (0, -17.4, 257), (0, -.95, .3), 7.6, 7.6, 2, on("head"), n=10, rings=(0, 1), lip=3, skip=True, size=(26, 26))
    m.limb("collar", [(0, 0, 222, 18, 16, None, dict(bb=18)), (0, 1, 211, 29, 20, None, dict(bb=24))], 12, W=torso_w, plane=(0, 0, -1), size=(90, 16), both=True, skip=True)
    roman_shoulders(m, 1.6, c=(42, 3, 205))
    # A tower on each shoulder.
    w = "clavicle_l"
    m.limb("tower", [(45, 3, z, a, a, w) for z, a in ((208, 10.5), (240, 10.5), (241, 13), (246, 13))], 8, up=(0, -1, 0), plane=(0, 0, 1), mirror=True, caps=(None, 0), e=.12, size=(110, 60), flat=True, fn=4, fr=[0, 1, 3])
    m.limb("roof", [(45, 3, 246, 11.5, 11.5, w), (45, 3, 262, 5.4, 5.4, w), (45, 3, 278, .3, .3, w)], 4, up=(.7, -.7, 0), plane=(0, 0, 1), mirror=True, size=(60, 36), flat=True, fn=4, fr=[0, 2])
    clock(m, "clock", (0, -30, 187), (0, -.95, .30), 16.5, on("spine_04"), n=14, high=2, lip=7, big=1.7, fn=7)
    skirt(m, [(149, -2, 30, 24, 22), (126, -3, 36, 28, 26), (98, -3, 41, 31, 30)], 16, fn=6)
    skirt(m, [(147, -2, 31, 26, 22), (104, -2, 34, 33, 27), (66, -2, 34, 35, 31)], 4, part="banner", arc=(-20, 20), jag=0, skip=True)
    belt(m, 1.18, 1.22, True, 150, 14)
    m.dish("knee", (17.8, -17.6, 73), (.1, -1, .15), 12.5, 15, 7, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    gear(m, "cog", (0, 25, 190), (0, .97, .22), 18, on("spine_05"), 11, 3, 5, skip=True)
    # Spear: the hand of a clock.
    r_ = "hand_r"
    m.limb("shaft", [(*(C + D * t), r, r, r_) for t, r in ((-134, .5), (-122, 4), (-120, 3), (92, 3))], 7, caps=(None, None), size=(20, 230), fn=3, fr=[0, 1, 3])
    X = unit(np.cross(D, (0, -1, 0)))
    gear(m, "wheel", C + D * 98 + (0, 3, 0), (0, -1, 0), 15, on(r_), 10, 3, 6, back=True, big=1.5)
    pts = [(-4, 10), (-5, 26), (-13, 38), (-8, 58), (-4, 78), (2, 108), (7, 74), (11, 50), (12, 36), (5, 26), (4, 10)]
    m.slab("tip", pts if not m.far else [(-4, 10), (-13, 38), (2, 108), (12, 36)], C + D * 98, X, D, 3, on(r_), mid=(0, 42), size=(40, 110))
    # Shield with a clock.
    N = unit((.36, -.91, .20))
    o = HAND + N * 13 + np.array((8, 0, -10.))
    pts = [(0, 72), (13, 60), (30, 54), (31, 30), (35, 10), (31, -36), (17, -58), (0, -68), (-17, -58), (-31, -36), (-35, 10), (-31, 30), (-30, 54), (-13, 60)]
    m.dish("shield", o, N, 0, 0, 8, on("hand_l"), corners=pts if not m.far else [(0, 72), (30, 54), (33, 0), (24, -50), (-24, -50), (-33, 0), (-30, 54)], rings=(0, .6, 1), lip=4, back=True, big=1.3, fn=7)
    clock(m, "face", o + N * 7 + (0, 0, 8), N, 21, on("hand_l"), n=14, high=2, lip=5, big=1.6, fn=8)


def torso_p(q):
    brass(q, 2), muscles(q, BRASS[1], BRASS[2], .8)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    k = step(171, 170, z + .2 * x * f)
    over(q, k, lambda q: metal(q, *BL, 4)), L.trim(q, z + .2 * x * f - 171, 1.8), q.mix(INK, .8 * k * step(.41, .47, np.abs((z + .15 * x) / 8 % 1 - .5)))
    d, _ = line(np.c_[x, z], [(17, 210), (24, 196), (32, 186)])
    over(q, f * step(4, 3.6, d), lambda q: metal(q, *BL, 4)), rivets(q, z, np.where(f < .5, x - 20, 99), 9, 1.5, GOLD[1])


def tower_p(q):
    brass(q, 3)
    u, z = (q.S * 4 + .5) % 1 - .5, q.z
    k = step(.17, .15, np.abs(u)) * step(214, 215, z) * step(1, .9, np.hypot(u / .165, np.maximum(0, z - 226) / 7))
    q.mix(INK, step(.22, .2, np.abs(u)) * step(212, 213, z) * step(1, .9, np.hypot(u / .215, np.maximum(0, z - 226) / 9.4))), glow(q, k, LAMP, LAMP_L), q.mix(INK, k * step(.025, .015, np.abs(u)))
    L.trim(q, z - 211, 1.), L.trim(q, z - 239, 1.1)
    q.mix(BRASS[1], .8 * step(.45, .48, np.abs(u)))


def shield_p(q):
    metal(q, *BL, 8)
    x, y = (q.S - .5) * 70 / .94, (.5 - q.T) * 144 / .94 + 2
    ax_, pts = np.abs(x), [(0, 72), (13, 60), (30, 54), (31, 30), (35, 10), (31, -36), (17, -58), (0, -68)]
    d, _ = line(np.c_[ax_, y], pts)
    over(q, step(6.4, 6, d), lambda q: brass(q, 3)), q.mix(INK, .9 * step(.8, .3, np.abs(d - 6.4))), rivets(q, y, np.where(d < 7, d - 3, 99), 9, 1.4, GOLD[1])
    for a in (0, 13):
        L.trim(q, np.where((y < -14) & (d > 6), ax_ - a, 99), 1.2)
    r = np.hypot(x, y + 40)
    q.mix(INK, step(6.6, 6, r)), q.mix(GOLD[1], step(5.4, 4.8, r))
    for u in (10, 20):
        k = step(3.4, 3, np.abs(ax_ - u)) * step(38, 39, y) * step(50, 49, y + np.abs(ax_ - u))
        q.mix("#121b2c", k)


PAINT = dict(torso=torso_p, arm=lambda q: (brass(q, 3), over(q, step(.43, .44, q.T) * step(.57, .56, q.T), lambda q: (q.base("#24252d"), q.mix(BRASS[2], step(.25, .4, np.abs(q.T * 34 % 1 - .5))))), over(q, step(.66, .67, q.T) * step(.88, .87, q.T), lambda q: metal(q, *BL, 4)), [L.trim(q, (q.T - t) * 84, 1.6) for t in (.58, .66, .88, .95)]), hand=L.glove, thumb=L.metal, leg=lambda q: (brass(q, 4), over(q, step(.44, .45, q.T) * step(.54, .53, q.T), lambda q: q.base("#24252d")), over(q, step(.64, .65, q.T) * step(.9, .89, q.T), lambda q: metal(q, *BL, 4)), [L.trim(q, (q.T - t) * 110, 1.7) for t in (.56, .64, .9)]), foot=L.boot,
             helm=lambda q: (L.helm(q), over(q, step(251, 252, q.z), lambda q: metal(q, *BL, 3)), L.trim(q, q.z - 251, 1.3)), spire=lambda q: brass(q, 5), brow=lambda q: clock_p(q, 9, 0), collar=lambda q: (brass(q, 5), L.trim(q, (q.T - .1) * 16, 1.)), pauldron=lambda q: (metal(q, *BL, 7), over(q, step(.68, .7, disc(q)[0]), lambda q: brass(q, 5)), L.trim(q, (disc(q)[0] - .68) * 27, 1.6), L.trim(q, (disc(q)[0] - .93) * 27, 1.4), rivets(q, disc(q)[1] * 20, (disc(q)[0] - .81) * 27, 12.56, 1.7, GOLD[1])), plate=L.plate,
             tower=tower_p, roof=lambda q: (metal(q, *BL, 4), q.mix(BL[1], .7 * step(.3, .45, np.abs(q.T * 7 % 1 - .5))), L.trim(q, (np.abs((q.S * 4) % 1 - .5) - .48) * 16, 1.), q.mix(GOLD[0], step(.84, .88, q.T))), clock=lambda q: clock_p(q, 10, 9), skirt=lambda q: (brass(q, 6), over(q, step(.45, .46, q.T) * step(.85, .84, q.T), lambda q: metal(q, *BL, 4)), q.mix(INK, .9 * step(.46, .49, np.abs(q.S * 10 % 1 - .5))), [L.trim(q, (q.T - t) * 54, 1.5) for t in (.45, .85, .96)]), banner=lambda q: (cloth(q, *BL, 3, 5, .8), L.trim(q, (np.abs(q.S - .5) - .43) * 26, 1.3), L.trim(q, (q.T - .94) * 80, 1.6), q.mix(GOLD[1], step(1, .8, np.hypot((q.S - .5) * 5, (q.T - .6) * 14)))),
             belt=lambda q: L.belt(q, 16), buckle=L.plate, knee=L.plate, cog=gear_p, shaft=lambda q: (wood(q, "#7a4e33", "#341d13", "#b67f54"), over(q, step(.08, .07, q.T) + step(.86, .87, q.T) + step(.02, .015, np.abs(q.T - .7)), lambda q: brass(q, 4))), wheel=lambda q: gear_p(q, spokes=5), wheel_back=lambda q: gear_p(q, spokes=5), tip=lambda q: (steel(q, "#b0bcc6", "#4f5a66", "#ffffff"), over(q, step(.18, .15, np.abs(q.S - .47)) * step(.62, .5, q.T), lambda q: brass(q, 4)), q.mix("#ffffff", .6 * step(.3, .45, np.abs(q.S - .5)) * step(.3, .4, q.T))), shield=shield_p, shield_back=lambda q: (wood(q), L.trim(q, (np.abs(q.S - .5) - .3) * 60, 2)), face=lambda q: clock_p(q, 2, 50))
make_monster("tower_guard", "hero", 280, (3500, 400), shape, PAINT, apart=("spire", "tower", "roof", "shaft", "wheel", "wheel_back", "tip"))
