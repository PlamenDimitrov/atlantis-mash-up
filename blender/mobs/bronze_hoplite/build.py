"""Bronze Hoplite: a soldier of bronze with crested helmet, round shield and spear."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labyrinth_common import *

BZ, BZ_D, BZ_L = "#b07a35", "#54331b", "#f6cf80"
DK, DK_D, DK_L = "#5b3c2a", "#2c1b16", "#8c6244"
C = right(HAND)
D = unit((-.06, -.02, 1))
N = unit((.42, -.88, .22))


def shape(m):
    torso(m, 1.02, 1.02, add=1.6, chest=1.05)
    arms(m, .98, fore=1.12)
    fists(m, 1.05)
    legs(m, .98, low=1.16)
    feet(m, 1.1)
    helmet(m, 1.0, 14)
    crest(m, 1.0, high=13)
    shoulder(m, c=(31, 3, 203.5), rx=16.5, ry=17, high=10, n=10)
    shoulder(m, "plate", c=(39.5, 3, 193), d=(.86, -.05, .5), rx=11, ry=14, high=5, n=8, lip=3, rings=(0, 1), W=on("upperarm_l")) if not m.far else None
    skirt(m, [(150, -2, 22.5, 17, 16.5), (134, -2, 26.5, 19, 18.5), (103, -3, 32, 23, 22)], 16, jag=0, fn=6)
    m.dish("knee", (17.2, -13, 72), (.1, -1, .15), 7, 8.5, 3.5, on("calf_l"), n=7, rings=(0, 1), lip=3, mirror=True, skip=True)
    m.dish("shield", HAND + N * 9 + np.array((4, 0, 2)), N, 45, 45, 11, on("hand_l"), n=18, rings=(0, .3, .78, .82, 1), lip=2, back=True, fn=7, big=1.15, power=1.6)
    shaft(m, C - D * 136, C + D * 118, 2.5, "hand_r", part="shaft", size=(16, 210))
    t = C + D * 116
    m.limb("tip", [(*t, 2.6, 2.6, "hand_r"), (*(t + D * 9), 3.6, 3.4, "hand_r"), (*(t + D * 13), 3, 1.8, "hand_r"), (*(t + D * 22), 7.2, 1.8, "hand_r"), (*(t + D * 52), .1, .1, "hand_r")], 4, size=(30, 60), flat=True, fn=3, fr=[0, 3, 4])
    m.limb("butt", [(*(C - D * 128), 3.6, 3.6, "hand_r"), (*(C - D * 134), 4, 4, "hand_r"), (*(C - D * 139.5), .5, .5, "hand_r")], 5, size=(20, 14), skip=True)


def bronze(q, seed=1):
    metal(q, BZ, BZ_D, BZ_L, seed)


def torso_p(q):
    bronze(q)
    muscles(q, BZ_D, "#ffe6a8", .9)
    edge(q, np.where(q.N[:, 1] < .2, np.hypot(np.abs(q.x) * 1.0, q.z - 214) - 14, 99), 1.3, "#d9a44c", "#fff0bd")
    edge(q, q.z - 148.5, 2.4, "#8a5a28", "#e0ae5c")
    dot(q, (0, -18, 188), 3.4, BZ_D, sym=False)
    dot(q, (0, -18, 188), 2.5, "#f6cf80", sym=False)
    q.mix(DK_D, step(212, 215, q.z))


def arm_p(q):
    bronze(q, 2)
    q.mix(DK, step(.32, .33, q.T) * step(.60, .59, q.T))
    q.mix(DK_D, .8 * step(.32, .33, q.T) * step(.60, .59, q.T) * step(.25, .42, np.abs(q.T * 34 % 1 - .5)))
    for t in (.31, .61, .95):
        edge(q, (q.T - t) * 80, 1.1, "#d9a44c", "#fff0bd")
    brush(q, [(53, -18, 160), (60, -24, 150)], 1., BZ_D)


def leg_p(q):
    tone(q, DK, DK_D, DK_L, 3)
    k = step(.55, .56, q.T)
    c = q.C.copy()
    bronze(q, 3)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    q.mix(BZ_D, .8 * k * step(.03, .012, np.abs(np.abs(q.S - .5) - .14)) * step(.93, .8, q.T))
    q.mix("#ffe6a8", .6 * k * step(.05, .02, np.abs(q.S - .5)))
    edge(q, (q.T - .555) * 110, 1.4, "#d9a44c", "#fff0bd")
    edge(q, (q.T - .95) * 110, 1.4, "#d9a44c", "#fff0bd")


def helm_p(q):
    bronze(q, 4)
    helm_slits(q, trim="#e9bd6a")
    brush(q, [(2, -16, 251), (7, -14, 253.5), (13, -6, 251)], 1.1, BZ_D)
    edge(q, np.where(q.y > -6, q.z - 219, 99), 1.4, "#d9a44c", "#fff0bd")
    rivets(q, q.z, np.where(np.abs(q.x) > 6, q.y + 3, 99), 6, .8, "#ffe6a8")


def crest_p(q):
    q.base("#5a372b")
    u = np.abs(q.S - .5)
    q.mix("#a06a4e", .7 * step(.3, .0, u))
    q.mix("#231512", .8 * step(.22, .42, np.abs(q.T * 26 % 1 - .5)))
    q.mix("#c08a3e", step(.30, .33, u))
    q.mix(INK, step(.03, .01, np.abs(u - .30)))


def shield_p(q):
    bronze(q, 6)
    x, y = (q.S - .5) * 90, (q.T - .5) * 90
    r, a = np.hypot(x, y), np.arctan2(y, x)
    s = (r / 6.2 - a / math.tau) % 1                               # the spiral of the labyrinth
    k = step(29, 28, r)
    q.mix(BZ_D, .85 * k * step(.17, .10, np.abs(s - .5)))
    q.mix("#ffe6a8", .6 * k * step(.10, .04, np.abs(s - .72)))
    for t in (31, 41):
        edge(q, r - t, 1.2, "#e0ae5c", "#fff0bd")
    rivets(q, a / math.tau * 144, r - 36, 9, 1.7, "#ffe6a8")
    dot(q, (0, 0, 0), 0, None)
    q.mix("#ffe6a8", step(4.4, 3.6, r))
    q.mix(BZ_D, .8 * step(1.2, .6, np.abs(r - 5)))


def pauldron_p(q):
    bronze(q, 7)
    r = np.hypot(q.S - .5, q.T - .5) * 34
    edge(q, r - 14.4, 1.2, "#e0ae5c", "#fff0bd")
    edge(q, r - 6, .8, "#e0ae5c", "#fff0bd")


PAINT = dict(torso=torso_p, arm=arm_p, hand=lambda q: (bronze(q, 8), fist_lines(q, BZ_D)), thumb=bronze, leg=leg_p, foot=lambda q: (bronze(q, 9), mace_rings(q, (.35, .5, .65, .8), .014, BZ_D)), helm=helm_p, crest=crest_p, pauldron=pauldron_p, plate=pauldron_p,
             knee=pauldron_p, skirt=lambda q: (pteruges(q, 16, "#6b4630", DK_D, "#a87a52", None, "#e0ae5c"), edge(q, (q.T - .06) * 50, 2.4, "#c08a3e", "#f6cf80")), shield=shield_p,
             shield_back=lambda q: (leather(q, "#5b3c2a"), edge(q, (np.hypot(q.S - .5, q.T - .5) - .45) * 60, 1.8, "#b07a35")), shaft=lambda q: (wood(q, "#5f3d28", "#2c1b16", "#8c6244"), q.mix("#c08a3e", step(.9, .91, q.T)), q.mix("#2c1b16", .8 * step(.25, .4, np.abs((q.T * 70) % 1 - .5)) * step(.06, .055, np.abs(q.T - .5)))),
             tip=lambda q: (steel(q), q.mix("#ffffff", .7 * step(.06, .02, np.abs(q.S * 4 % 1 - .5))), q.mix("#c08a3e", step(.24, .22, q.T))), butt=bronze)
build("bronze_hoplite", "hero", 200, (2500, 250), shape, PAINT, apart=("shaft", "tip", "butt"))
