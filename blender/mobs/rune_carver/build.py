"""Rune Carver: a short, wide old smith with a glowing hammer and a huge rune stone tied to his back."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

L = Look(metal=STEEL, skin=MAN, trim=("#8c98a2", "#e4eef2"), leather=("#7a4c30", "#331d14", "#b07c52"), crack=0)
FAT = [(z, y, a * 1.06, f * 1.16, b) for z, y, a, f, b in BIG]
STONE = ("#7a8794", "#2f3944", "#b9c8d2")


def shape(m):
    torso(m, 1.18, 1.06, FAT, n=16, big=1.4)
    arms(m, 1.62, n=10)
    fists(m, 1.6)
    legs(m, 1.45, n=10)
    feet(m, 1.55)
    human_head(m, 1.1, 14)
    beard(m, 1.12, 44, 1.12, 11)
    fur_collar(m, 1.3, 1.22, 200, 9, 14)
    skirt(m, [(149, -2, 32, 26, 21), (122, -2, 37, 28, 25), (78, -3, 41, 30, 29)], 16, jag=5, fn=6)
    belt(m, 1.25, 1.26, True, 150, 18)
    cuffs(m, 46, 15, n=8)
    if not m.far:
        for x in (1, -1):
            m.limb("pouch", [(24 * x, -23, 146, 7, 4.5, "pelvis"), (25 * x, -25, 138, 8.4, 6, "pelvis"), (25 * x, -25, 128, 7.4, 5.4, "pelvis")], 7, up=(.5 * x, -.86, 0), plane=(0, 0, -1), caps=(1, 1), size=(30, 24))
    st = [(134, 34, 17, 7), (142, 35, 27, 12), (190, 38, 31, 14), (238, 38, 29, 13.5), (268, 36, 21, 12), (284, 34, 9, 8)]
    m.limb("stone", [(0, y, z, a, b, "spine_05") for z, y, a, b in st], 8, plane=(0, 0, 1), up=(0, 1, 0), e=.72, caps=(1, 2), size=(120, 150), big=1.25, flat=True, fn=6, fr=[0, 1, 3, 5])
    hammer(m, "hand_r", C, (-.62, -.66, .30), (-.2, -.2, -1), 40, 26, 3.2, 21, 13)


def stone_p(q):
    P = np.c_[q.x, q.z]
    tone(q, *STONE, 4, 14, .9)
    d, who = cracks(np.c_[q.x + q.y, q.z], 26, 6)
    q.mix(STONE[1], .7 * step(.8, .2, d)), q.mix(STONE[2], .35 * step(.7, .9, who))
    b = step(.2, .5, q.N[:, 1])
    runes(q, P, ((0, 256, 26, 1), (0, 222, 26, 3), (-15, 236, 17, 0), (15, 236, 17, 4), (-17, 196, 17, 6), (17, 196, 17, 2), (0, 162, 22, 5)), 1.4, b)
    runes(q, P, ((0, 262, 20, 1),), 1.2, step(-.2, -.5, q.N[:, 1]))
    for s in (1, -1):
        d, _ = line(np.c_[q.x * s, q.z], [(-36, 176), (36, 214)])
        over(q, step(3.6, 3.2, d), L.hide), q.mix(INK, .9 * step(.6, .2, np.abs(d - 3.5)))
    over(q, step(4, 3.6, np.abs(q.z - 150)), L.hide), q.mix(INK, .9 * step(.6, .2, np.abs(np.abs(q.z - 150) - 3.9)))


def torso_p(q):
    tone(q, "#8a6a4e", "#3b281d", "#bd9a76", 2, 9, .8), muscles(q, "#3b281d", "#bd9a76", .4)
    f = step(.35, .1, q.N[:, 1]) * step(27, 26, np.abs(q.x) + .35 * np.maximum(0, q.z - 180))
    over(q, f, L.hide), L.trim(q, np.where(q.N[:, 1] < .3, np.abs(q.x) + .35 * np.maximum(0, q.z - 180) - 26.5, 99), .9)


def hammer_p(q):
    metal(q, "#6e8494", "#26323d", "#c6dbe6", 5)
    for t in (.2, .8):
        L.trim(q, (q.T - t) * 60, 1.3)
    s = q.S * 4 % 1
    runes(q, np.c_[(s - .5) * 24, (q.T - .5) * 60], ((0, 0, 17, 0),), 1.3)
    glow(q, .8 * step(.97, 1, q.T) + .8 * step(.03, 0, q.T), LIT, None)


PAINT = dict(torso=torso_p, arm=lambda q: L.arm(q, 0, .62), hand=L.hand, thumb=L.skin, leg=lambda q: (L.leg(q, 1, ("#5a4638", "#261a14", "#8b705c")), L.wraps(q, .62)), foot=lambda q: (L.hide(q), mace_rings(q, (.4, .65), .014)), head=lambda q: viking(q, L, "#4f86a8", 0, 1.1, cap=False, mask=False, old=True, hairs=("#c3ccd2", "#6f7d88", "#f5fafc")), nose=L.skin,
             beard=lambda q: beard_p(q, n=13), collar=lambda q: hair(q, BROWN, 18, 5, 2), skirt=lambda q: (L.hide(q), folds(q, 7, L.H[1], L.H[2], .7), L.trim(q, (q.T - .9) * 70, 1.2)), belt=lambda q: L.belt(q, 22), buckle=L.plate, cuff=lambda q: hair(q, PALE, 10, 3, 1), pouch=lambda q: (L.hide(q), q.mix(INK, .8 * step(.05, .02, np.abs(q.T - .4)))), stone=stone_p, pole=lambda q: pole_p(q, L, (.2, .45)), hammer=hammer_p)
make_monster("rune_carver", "hero", 220, (3500, 400), shape, PAINT, apart=("stone", "hammer", "pole"), sizes={"head": 1.2, "neck_02": 1.1, "hand": 1.05, "thigh": (.72, 1.), "calf": (.72, 1.)}, shift={"head": (0, -2, -6)})
