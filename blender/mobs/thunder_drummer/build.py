"""Thunder Drummer: a blue storm demon with white hair and a tiger skirt, a ring of seven red drums behind him and a club in each hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

BU = ("#3f93a8", "#123a50", "#a2e6ea")
L = Look(metal=BRASS, skin=BU, trim=GOLD, leather=BROWN_, crack=0)
R = 1.2
O = np.array((0, 44, 208.))


def shape(m):
    torso(m, 1.16, 1.12, BIG)
    arms(m, 1.4, fore=1.1)
    fists(m, 1.56)
    legs(m, 1.24, 8)
    feet(m, 1.5)
    human_head(m, R, 12)
    horns(m, [(6, -11, 254, 3.6), (8, -13, 263, 3), (9, -13, 273, .3)], R)
    mane(m, R, back=22, z=220, n=11)
    spikes(m, [((0, -4, 262), (0, -4, 282), 7), ((8, 0, 262), (17, 4, 280), 7), ((13, 4, 252), (28, 10, 262), 7), ((14, 5, 240), (29, 12, 240), 6)], R)
    beard(m, R, 26, 1.0, 9, skip=True)
    skirt(m, [(152, -2, 27, 22, 20), (122, -2, 36, 27, 27), (84, -2, 43, 31, 33)], 14, part="tiger", jag=13, fn=7)
    m.limb("fluff", [(0, -2, 156, 26.5, 21.6, None, dict(bb=19.6)), (0, -2, 152, 31, 25.4, None, dict(bb=23)), (0, -2, 141, 32, 26, None, dict(bb=24.6))], 12, W=lambda *a: {"pelvis": .6, "spine_01": .4}, plane=(0, 0, -1), jag=5, both=True, size=(110, 20), skip=True)
    rope_belt(m, 1.16, 1.2, 150, 9)
    for a, b, part, w in (((58, -10.5, 156), (62, -15.5, 151), "cuff", "lowerarm_l"), ((18.4, 1, 22), (18.2, .6, 34), "cuff", "calf_l")):
        k = 12.6 if w[0] == "l" else 10.6
        m.limb(part, [(*a, k, k, w), (*b, k * .95, k * .95, w)], 8, up=(0, -1, 0), mirror=True, caps=(-2, -2), size=(60, 16), skip=True)
    S5 = "spine_05"
    N = np.array((0, -1, 0.))
    circle(m, "ring", O, N, 78, 3, S5, 21, 5, size=(16, 260), fr=list(range(0, 22, 3)))
    gear(m, "cog", (0, 25, 196), (0, 1, 0), 18, on(S5), 11, 3, 8, skip=True)
    for a in (0, 120, 240):
        d = np.array((math.sin(rad(a + 180)), 0, math.cos(rad(a + 180))))
        m.limb("ring", [(*(np.array((0, 30, 198.)) + d * 6), 2.6, 2.6, S5), (*(O + d * 78), 2.4, 2.4, S5)], 5, up=(0, 1, 0), size=(16, 260), skip=True)
    for i in range(7):
        a = rad(i * 360 / 7)
        c = O + np.array((math.sin(a), 0, math.cos(a))) * 78
        m.dish("drum", c + N * 9, N, 17, 17, 1.6, on(S5), n=10, rings=(0, .78, 1), lip=18, back=True, fn=6, size=(60, 60), big=1.2) if not m.far else m.dish("drum", c + N * 6, N, 18, 18, 7, on(S5), rings=(0, 1), lip=3, fn=5, size=(60, 60), big=1.2)
    for s, w, o in ((-1, "hand_r", C), (1, "hand_l", HAND)):
        D = unit((.62 * s, -.62, -.10))
        m.limb("club", [(*(o + D * t), r, r, w) for t, r in ((-18, 5), (-14, 3.4), (16, 3.6), (30, 8), (44, 11.4), (58, 11), (66, 6))], 8, up=(0, 0, 1), caps=(None, 1.5), size=(70, 90), fn=4, fr=[0, 2, 5], big=1.2)


def torso_p(q):
    L.skin(q), muscles(q, BU[1], BU[2], 1.1)
    d, _ = line(np.c_[np.abs(q.x), q.z], [(18, 212), (26, 186), (20, 158)])
    over(q, step(2.8, 2.4, d), L.hide), q.mix(INK, .8 * step(.6, .2, np.abs(d - 2.8)))


def tiger_p(q):
    tone(q, "#e0952e", "#7a3f14", "#ffd078", 4, 9, .8)
    v = q.T * 7 + .7 * np.sin(q.S * 31) + .4 * noise(q.P, 8, 3)
    k = np.abs(v % 1 - .5)
    q.mix("#221612", step(.30, .36, k + .10 * np.sin(q.S * 57 + np.floor(v) * 2))), q.mix("#f4e2b8", .8 * step(.90, .97, q.T))


def drum_p(q):
    r, a = disc(q)
    metal(q, *RED, 3)
    q.mix("#efdfb8", step(.68, .66, r)), q.mix("#c9a878", .7 * step(.5, .66, r) * step(.68, .66, r)), q.mix(INK, .9 * step(.02, .008, np.abs(r - .67)))
    for i in range(3):
        t = i * math.tau / 3
        x, y = r * np.cos(a - t), r * np.sin(a - t)
        k = step(.02, 0, np.hypot(x - .22, y) - .14)
        k = np.maximum(k, step(.02, 0, np.abs(r - .30) - .07 * np.clip(1 - (a - t) % math.tau / 1.7, 0, 1)) * step(1.7, 1.6, (a - t) % math.tau))
        q.mix("#24303c", k)
    rivets(q, a * 10, (r - .84) * 17, 10 * math.tau / 14, 1.5, GOLD[0]), L.trim(q, (r - .73) * 17, .9), L.trim(q, (r - .95) * 17, .9)


WHT = ("#dfe6ea", "#7c8c9c", "#ffffff")
PAINT = dict(torso=torso_p, arm=L.skin, hand=L.hand, thumb=L.skin, leg=L.skin, foot=lambda q: (L.skin(q), q.mix("#e6dcc0", step(.93, .95, q.T))), head=lambda q: oni_p(q, BU, "#ffd23a", R), nose=L.skin, horn=horn_p, mane=lambda q: hair(q, WHT, 14, 4, 3, .8), lock_=lambda q: hair(q, WHT, 4, 5, 1), beard=lambda q: beard_p(q, WHT), tiger=tiger_p, fluff=lambda q: hair(q, ("#d8c49c", "#84664a", "#fff2d2"), 22, 4, 2, .7), belt=rope_p, knot=lambda q: cord_p(q, 6), cuff=lambda q: (brass(q, 3), rivets(q, q.S * 60, (q.T - .5) * 16, 7.5, 1.8, GOLD[1])),
             ring=lambda q: brass(q, 4), cog=gear_p, drum=drum_p, drum_back=lambda q: (metal(q, *RED, 5), q.mix("#8a5a34", step(.68, .66, disc(q)[0])), L.trim(q, (disc(q)[0] - .7) * 17, 1.2)), club=lambda q: (brass(q, 5), over(q, step(.40, .39, q.T), L.hide), L.trim(q, (q.T - .42) * 90, 1.6), rivets(q, q.S * 60, ((q.T * 90) % 10) - 5 + 30 * (q.T < .5), 10, 2.4, GOLD[1])))
make_monster("thunder_drummer", "hero", 260, (3500, 400), shape, PAINT, apart=("horn", "lock_", "ring", "drum", "club"))
