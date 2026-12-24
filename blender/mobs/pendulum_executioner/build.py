"""Pendulum Executioner: a huge hooded machine; the pendulum disc of a tower clock, set with blades, is his axe."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

AR = ("#5d6a7e", "#1f2632", "#b3c3d8")
CL = ("#3a3a46", "#121218", "#83859a")
BZ = ("#a96f3d", "#472a18", "#f0bd80")
L = Look(metal=AR, skin=AR, trim=("#c08a48", "#ffdca0"), leather=BROWN_, crack=0, eye=TEAL)
D = unit((-.60, -.50, .62))
N = unit(np.array((.18, -.72, .38)) - D * np.array((.18, -.72, .38)).dot(D))


def shape(m):
    torso(m, 1.2, 1.12, BIG, n=16, add=1)
    arms(m, 1.46, 10, fore=1.14)
    fists(m, 1.6)
    legs(m, 1.38, 10, low=1.12)
    feet(m, 1.52)
    hood(m, 1.12, 14, peak=6)
    fur_collar(m, 1.2, 1.14, 190, 16, 14, "scarf", 5)
    roman_shoulders(m, 1.56, c=(41, 3, 205))
    m.dish("elbow", (51, 5, 170), (.6, .7, .35), 11, 12, 5, on("lowerarm_l"), n=8, rings=(0, 1), lip=4, mirror=True, skip=True)
    m.dish("knee", (17.8, -17.4, 73), (.1, -1, .15), 12.5, 15, 7, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    belt(m, 1.18, 1.2, True, 150, 14)
    for a, p, y in (((-26, 26), "rag", 0), ((154, 206), "rag", 0)):
        skirt(m, [(148, -2, 30, 25, 22), (110, -2, 34, 29, 27), (66, -2, 36, 31, 31)], 5, part=p, arc=a, jag=30, fn=2, fr=[0, 2])
    for s in (1, -1):
        w = {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}
        m.limb("tasset", [(26 * s, -8, 148, 14, 4.4, "pelvis"), (32 * s, -8, 126, 17.5, 6, w), (36 * s, -9, 98, 15.5, 5, w)], 6, up=(s, -.4, 0), size=(44, 54), plane=(0, 0, -1), e=.75, caps=(None, 0), fr=[0, 2], fn=4)
    gear(m, "cog", (0, 24, 192), (0, .97, .22), 15, on("spine_05"), 10, 3, 5, skip=True)
    # The pendulum axe.
    w = "hand_r"
    m.limb("shaft", [(*(C + D * t), r, r, w) for t, r in ((-52, .4), (-40, 4.4), (-39, 3.2), (62, 3.2))], 7, up=tuple(N), caps=(None, None), size=(24, 160), fn=3, fr=[0, 1, 3])
    o, X = C + D * 84, unit(np.cross(D, N))
    gear(m, "disc", o, N, 33, on(w), 12, 5, 9, back=True, big=1.7, up=tuple(D), fine=True, fn=10)
    for s in (1, -1):
        A = [rad(a) for a in ((-58, -30, 0, 30, 58) if not m.far else (-55, 0, 55))]
        out = [(math.cos(a) * 53, math.sin(a) * 53) for a in A]
        inn = [(math.cos(a) * 29, math.sin(a) * 29) for a in A[::-1]]
        m.slab("edge", out + ([(math.cos(A[-1] + .10) * 40, math.sin(A[-1] + .10) * 40)] if not m.far else []) + inn + ([(math.cos(A[0] - .10) * 40, math.sin(A[0] - .10) * 40)] if not m.far else []), o - N * 2, X * s, D, 3.4, on(w), mid=(36, 0), size=(60, 110))
    m.slab("spike", [(-6, 28), (-4, 44), (0, 66), (4, 44), (6, 28)], o - N * 2, X, D, 3, on(w), size=(18, 44))


def torso_p(q):
    metal(q, *AR, 2), muscles(q, AR[1], AR[2], .8)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    d = z - 172 + .25 * x * f
    over(q, step(-.4, .4, d), lambda q: metal(q, *BZ, 4)), L.trim(q, d, 1.7), rivets(q, x, np.where(d > 0, d - 5, 99), 9, 1.4, L.R[1])
    q.mix(INK, .8 * f * step(-1, -2, d) * step(.41, .47, np.abs((z + .2 * x) / 8 % 1 - .5)))


def face_p(q):
    q.base("#101116")
    x, y, z = q.x, q.y.mean(), q.z
    k = step(1, .92, np.hypot(x / 9.6, (z - 238) / 13.5))
    over(q, k, lambda q: metal(q, "#4c5a66", "#1a2028", "#a5bccb", 3)), q.mix(INK, k * step(.9, .4, np.abs(x)) * step(240, 238, z))
    eyes(q, (4.6, y, 241), 2.3, TEAL, TEAL_L, stretch=(1.5, 9, .7), glows=1., big=1.5)
    q.mix(INK, .9 * k * step(.28, .42, np.abs(x / 3.2 % 1 - .5)) * step(234, 233, z))


def sh_p(q):
    metal(q, *BZ, 7)
    r, a = disc(q)
    g = r + .06 * np.sign(np.sin(a * 9))
    L.trim(q, (r - .87) * 26, 2.), q.mix(INK, .85 * step(.60, .56, g)), over(q, step(.53, .5, g), lambda q: metal(q, *AR, 3)), q.mix(L.R[1], .9 * step(.05, .02, np.abs(r - .30))), rivets(q, a * 18, (r - .72) * 26, 14.1, 1.4, L.R[1])


rag = lambda q: (cloth(q, *CL, 4, 5, 1.), torn(q, "#0d0d12", .8), q.mix(CL[2], .5 * step(.40, .48, np.abs(q.S - .5))))
PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, 0, .60), over(q, step(.43, .44, q.T) * step(.58, .57, q.T), lambda q: (q.base("#24252d"), q.mix(BZ[2], step(.25, .4, np.abs(q.T * 34 % 1 - .5))))), over(q, step(.60, .61, q.T), lambda q: metal(q, *BZ, 5)), L.trim(q, (q.T - .6) * 84, 1.6), L.trim(q, (q.T - .95) * 84, 1.6), rivets(q, q.S * 60, (q.T - .68) * 84, 12, 1.5, L.R[1])), hand=lambda q: (metal(q, *BZ, 7), fist_lines(q, BZ[1])), thumb=lambda q: metal(q, *BZ, 7),
             leg=lambda q: (L.leg(q, .56), over(q, step(.40, .41, q.T) * step(.53, .52, q.T), lambda q: q.base("#24252d"))), foot=L.boot, hood=lambda q: (cloth(q, *CL, 8, 4, 1.), q.mix(CL[2], .7 * step(.93, .97, q.T))), face=face_p, scarf=lambda q: (cloth(q, *CL, 11, 5, 1.), q.mix(CL[2], .5 * step(.9, 1, q.T))), pauldron=sh_p, plate=lambda q: (metal(q, *BZ, 7), L.trim(q, (disc(q)[0] - .84) * 16, 1.5)), elbow=lambda q: (metal(q, *BZ, 7), L.trim(q, (disc(q)[0] - .8) * 11, 1.3)), knee=lambda q: (metal(q, *BZ, 7), L.trim(q, (disc(q)[0] - .84) * 14, 1.5)),
             belt=lambda q: L.belt(q, 16), buckle=lambda q: gear_p(q, spokes=6, col=BZ), rag=rag, tasset=lambda q: (metal(q, *AR, 6), L.trim(q, (np.abs(q.S - .5) - .24) * 60, 1.6), L.trim(q, (q.T - .93) * 54, 1.8)), cog=gear_p, shaft=lambda q: (metal(q, *IRON, 4), over(q, step(.12, .13, q.T) * step(.2, .19, q.T) + step(.60, .61, q.T), lambda q: metal(q, *BZ, 3)), over(q, step(.24, .25, q.T) * step(.58, .57, q.T), lambda q: (L.hide(q), q.mix(BROWN_[1], .8 * step(.25, .42, np.abs((q.T * 40 + q.S) % 1 - .5)))))),
             disc=lambda q: gear_p(q, spokes=8, col=("#cf9a42", "#5a3a1a", "#ffeab0"), hub=.26, inner=.66), disc_back=lambda q: (metal(q, *BZ, 3), L.trim(q, (disc(q)[0] - .7) * 33, 1.6)), edge=lambda q: (steel(q, "#a3b0bb", "#4b5663", "#f6fbfd"), q.mix("#ffffff", .8 * step(.74, .98, q.S)), q.mix("#4b5663", .7 * step(.03, .01, np.abs(q.S - .66)))), spike=lambda q: steel(q, "#a3b0bb", "#4b5663", "#f6fbfd"))
make_monster("pendulum_executioner", "hero", 260, (3500, 400), shape, PAINT, apart=("shaft", "disc", "disc_back", "edge", "spike"))
