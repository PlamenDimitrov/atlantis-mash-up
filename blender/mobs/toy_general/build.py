"""Toy General: the tin soldier's officer with red cuffs, gold sash, medals, a red feather, a big golden key and a sabre."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meridian_common import *

DK = ("#2b4078", "#101a3a", "#7f9fe0")
RED = ("#c0302f", "#561318", "#f58a72")
L = Look(metal=BRASS, skin=("#dfa583", "#84503f", "#fbd8bb"), trim=GOLD, leather=BROWN_, crack=0)
WH = ("#e9e5db", "#8f8a86", "#ffffff")
D = unit((-.66, -.42, -.52))


def shape(m):
    torso(m, 1.08, 1.04, MAN_, n=16)
    arms(m, 1.12, 10, fore=1.12)
    fists(m, 1.26)
    legs(m, 1.08, 10, low=1.22)
    feet(m, 1.28)
    human_head(m, 1.16, 14)
    crown(m, [(247, 13.4, 13.8, 15.6), (252, 13.8, 14.2, 15.8), (270, 17.4, 17.8, 18.8), (275, 18.4, 18.8, 19.8)], 1.16, top=1.4, fr=[0, 3], size=(120, 56), n=14)
    m.limb("visor", [(0, -9, 250.5, 15.8, 7.4, "head", dict(bb=2)), (0, -12, 248.6, 13.6, 13, "head", dict(bb=2))], 8, plane=(0, 0, -1), arc=(-92, 92), both=True, size=(40, 16), skip=True)
    m.limb("feather", [(0, -21, 270, 2, 2, "head"), (0, -23, 286, 6, 4.6, "head"), (0, -21, 304, 7, 5, "head"), (0, -15, 320, .4, .4, "head")], 7, up=(0, -1, 0), size=(40, 60), fn=3, fr=[0, 2, 3])
    epaulets(m, 1.28, (35, 3, 206.5), 10, 14)
    m.limb("collar", [(0, 0, 212, 12.6, 11.4, None, dict(bb=13)), (0, 0, 222, 12.4, 11.6, None, dict(bb=13.4))], 10, W=torso_w, plane=(0, 0, 1), both=True, size=(70, 14), skip=True)
    skirt(m, [(150, -2, 21.6, 16.6, 16), (130, -2, 27, 20, 20.6), (102, -3, 32.6, 24, 25)], 14, fn=6)
    skirt(m, [(126, 0, 28, 21, 23.6), (86, 4, 34, 22, 31), (48, 9, 37, 22, 37)], 8, part="tails", arc=(98, 262), jag=0, fn=4, fr=[0, 2])
    belt(m, .92, .92, True, 150, 11)
    key(m, (0, 15, 186), 1.65, long=14)
    m.limb("sheath", [(27, -4, 146, 3, 4, "pelvis"), (36, 10, 112, 3, 4.2, "pelvis"), (43, 26, 78, 2.6, 3.6, "pelvis"), (45, 32, 68, 1, 1.4, "pelvis")], 6, up=(0, -1, 0), caps=(1, 1), size=(24, 90), skip=True)
    m.limb("rope", [(x, y, z, 1.5, 1.5, "spine_05") for x, y, z in curve([(-28, -12, 203), (-20, -23, 184), (-9, -23, 184), (0, -20, 200)], 7)], 5, up=(0, -1, 0), size=(10, 50), skip=True)
    X = unit(np.cross(D, (.3, -.9, .35)))
    pts = [(-2.4, 8), (-3.4, 40), (-1, 74), (5, 104), (15, 130), (9, 100), (5.6, 72), (3.6, 40), (2.6, 8)]
    m.slab("blade", pts if not m.far else [(-2.4, 8), (-1, 74), (15, 130), (5.6, 72)], C, -X, D, 1.4, on("hand_r"), mid=(1, 50), size=(30, 150))
    m.limb("hilt", [(*(C + D * t), 2.3, 2.3, "hand_r") for t in (-10, 8)], 6, caps=(2, 0), size=(14, 20), skip=True)
    m.limb("guard", [(*(C + D * t - X * u), 1.5, 2.6, "hand_r") for t, u in ((9, -7), (9, 5), (4, 11), (-6, 10), (-11, 2))], 5, up=unit((.3, -.9, .35)), caps=(1, 1), size=(14, 40), skip=True)


def torso_p(q):
    cloth(q, *DK, 6, 2, .6)
    f, x, z = step(.2, 0, q.N[:, 1]), np.abs(q.x), q.z
    for h in (158, 165, 172, 179, 186, 193):
        L.trim(q, np.where((f > .5) & (x < 13), z - h, 99), .8), dot(q, (13, -16, h), 1.8, GOLD[1], stretch=(1, 9, 1))
    d, _ = line(np.c_[q.x, z], [(-24, 212), (2, 180), (26, 150)])
    q.mix(INK, .9 * step(6.8, 6, d)), over(q, step(5.8, 5.4, d), lambda q: metal(q, "#d7a441", "#6b4519", "#fff0b0", 3)), q.mix("#fff3c4", step(.7, .3, np.abs(d - 3.8)))
    for i, (u, c) in enumerate(((11, "#cf3a3a"), (16, "#e6e2d8"), (21, "#3aa6a0"))):
        k = f * step(1.9, 1.6, np.abs(q.x - u)) * step(190, 191, z) * step(200, 199, z)
        q.mix(INK, f * step(2.8, 2.4, np.abs(q.x - u)) * step(189, 190, z) * step(201, 200, z)), q.mix(c, k)
        r = np.hypot(q.x - u, z - 187)
        q.mix(INK, f * step(3.4, 2.9, r)), q.mix(GOLD[1], f * step(2.6, 2.1, r))
    r = np.hypot(q.x - 18, z - 176) + .9 * np.cos(np.arctan2(q.x - 18, z - 176) * 8)
    q.mix(INK, f * step(5.6, 5, r)), q.mix("#dfe8ee", f * step(4.6, 4, r)), q.mix("#c0302f", f * step(2, 1.5, r))


def hat_p(q):
    cloth(q, *DK, 3, 6, .3)
    q.mix(DK[2], .5 * step(.4, .9, q.N[:, 2]))
    for t in (.10, .74):
        L.trim(q, (q.T - t) * 48, 1.8)
    q.mix(GOLD[1], step(.016, .008, np.abs(q.T - .5 - .10 * np.abs(np.sin(q.S * 4 * math.pi)))))
    d, f = np.hypot(q.x, q.z - 264), step(0, -.3, q.N[:, 1])
    q.mix(INK, f * step(9.4, 8.6, d)), over(q, f * step(8.4, 7.8, d), lambda q: metal(q, *BRASS, 2)), q.mix("#c0302f", f * step(3.4, 2.8, d))


PAINT = dict(torso=torso_p, arm=lambda q: (sleeve_p(q, DK, RED, at=.70), [L.trim(q, np.where(np.abs(q.S - .75) < .2, (q.T - .34 - i * .05 + .5 * np.abs(q.S - .75) * .4) * 90, 99), 1.) for i in range(2)]), hand=lambda q: (tone(q, *WH, 7), fist_lines(q, WH[1])), thumb=lambda q: tone(q, *WH, 7), leg=lambda q: boots_p(q, L, .54, DK, GOLD), foot=shoe_p,
             head=lambda q: man_p(q, L, r=1.16, moustache="#2e1a14", hairs=("#4c3022", "#1f110c", "#86583a")), nose=L.skin, hat=hat_p, visor=lambda q: (metal(q, *BLACK, 3), L.trim(q, (q.T - .9) * 16, 1.)), feather=lambda q: (hair(q, RED, 9, 3, 3), q.mix("#ffc24a", .9 * step(.62, .95, q.T))), epaulet=epaulet_p, collar=lambda q: (cloth(q, *RED, 4, 3, .4), L.trim(q, (np.abs(q.T - .5) - .4) * 14, 1.)),
             skirt=lambda q: (cloth(q, *DK, 9, 4, .8), L.trim(q, (q.T - .94) * 50, 1.8), L.trim(q, np.where(q.y < 0, q.x, 99), 1.2)), tails=lambda q: (coat_hem(q, DK, n=5, w=2.), over(q, step(-.05, -.25, q.N[:, 1]), lambda q: cloth(q, *RED, 5, 3, .8)), L.trim(q, (q.S - .5) * 70, 1.4)), belt=lambda q: (metal(q, "#d7a441", "#6b4519", "#fff0b0", 3), q.mix(INK, .7 * step(.04, .02, np.abs(np.abs(q.T - .5) - .3)))), buckle=L.plate, key=key_p, stem=L.metal,
             sheath=lambda q: (metal(q, *BLACK, 4), over(q, step(.12, .11, q.T) + step(.86, .87, q.T), L.metal)), rope=lambda q: (L.metal(q), q.mix(BRASS[1], .8 * step(.25, .4, np.abs((q.T * 14 + q.S) % 1 - .5)))), blade=lambda q: (steel(q, "#b7c2cb", "#5a6570", "#ffffff"), q.mix("#ffffff", .6 * step(.6, .9, q.S))), hilt=lambda q: L.hide(q), guard=L.metal)
make_monster("toy_general", "hero", 240, (3500, 400), shape, PAINT, apart=("hat", "visor", "feather", "blade", "hilt", "guard"))
