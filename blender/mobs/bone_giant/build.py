"""Bone Giant: a huge samurai skeleton in the rest of his red armour, ghost light in his chest, antlers on the helmet, a notched rusty sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

BN = ("#d6c7a0", "#6b5638", "#fff4d2")
RU = ("#8d5a3c", "#38201a", "#d39a6c")
RD = ("#a03a30", "#3c1614", "#e88a70")
GH = "#1fc9b8"
L = Look(metal=RU, skin=BN, trim=GOLD, leather=BROWN_, crack=0)
R = 1.24


def bone_limb(m, part, a, b, w, r, n=7, **k):
    """A bone: thick ends, thin middle."""
    a, b = np.array(a, float), np.array(b, float)
    m.limb(part, [(*(a + (b - a) * t), r * f, r * f * .9, w) for t, f in ((-.03, .62), (.04, 1.05), (.14, .92), (.30, .58), (.70, .55), (.86, .92), (.97, 1.05), (1.03, .62))], n, up=(0, -1, .2), mirror=True, caps=(1, 1) if not m.far else (None, None), fn=3, fr=[0, 3, 7], size=(40, 90), **k)


def shape(m):
    torso(m, .80, .80, [(z, y, a * (.8 if z < 150 else 1.6 if z < 165 else 1.36 if z < 200 else 1.), f * (1.2 if 150 < z < 200 else 1), b * (1.15 if 150 < z < 200 else 1)) for z, y, a, f, b in MAN_], n=11)
    # Ribs round the closed dark body.
    for i, (z, w, f, b) in enumerate(((203, 24, 14, 17), (192, 30, 20, 20), (180, 32.5, 23, 20.5), (168, 31, 22.5, 19.5), (156.5, 26, 19.5, 17))):
        p = []
        for a in np.linspace(12, 172, 8):
            s, c = math.sin(rad(a)), -math.cos(rad(a))
            p.append((w * s, (f if c < 0 else b) * c + 1, z - 5 + 9 * (a / 172) ** 1.2, 3.4, 2.7, "spine_04" if z > 175 else "spine_03"))
        m.limb("rib", p, 5, up=(0, 0, 1), mirror=True, size=(18, 110), caps=(None, None), fn=3, fr=[0, 3, 7], skip=i in (0, 2, 4))
    m.limb("sternum", [(0, -14, 208, 4.6, 3, "spine_05"), (0, -21, 196, 5.4, 3, "spine_05"), (0, -24.4, 178, 4.2, 3, "spine_04"), (0, -23, 164, 2.4, 2, "spine_03")], 6, up=(0, -1, 0), caps=(1, 1), size=(30, 60), fn=4, fr=[0, 1, 3])
    m.limb("collarb", [(3, -14, 207, 3.4, 3, "spine_05"), (17, -13, 212, 2.8, 2.6, {"clavicle_l": .6, "spine_05": .4}), (32, -2, 210, 4.4, 4, "clavicle_l")], 6, up=(0, 0, 1), mirror=True, caps=(1, 1), size=(24, 40), skip=True)
    for z, y in ((212, 14), (200, 20), (187, 22), (174, 21), (161, 18), (150, 17)):
        m.limb("vertebra", [(0, y - 6, z, 5, 4.4, "spine_04"), (0, y + 2, z - .5, 4.6, 4, "spine_04"), (0, y + 9, z - 5, 1.6, 1.6, "spine_04")], 5, up=(0, 0, 1), caps=(None, 1), size=(20, 20), skip=True)
    bone_limb(m, "armb", (29, 3, 203), (48, 2, 169), "upperarm_l", 9)
    bone_limb(m, "armb", (48, 2, 169), (66, -20, 146), "lowerarm_l", 7.6, skip=True)
    a, b = np.array((48, 2, 169.)), np.array((66, -20, 146.))
    m.limb("bracer", [(*(a + (b - a) * t), r, r, "lowerarm_l") for t, r in ((.22, 9.4), (.30, 10.6), (.82, 8.6))], 8, up=(0, -1, .2), mirror=True, caps=(-1, -1), size=(60, 44), fn=4, fr=[0, 2], e=.85)
    fists(m, 1.5)
    bone_limb(m, "legb", (14, -2, 130), (17.4, -4, 70), "thigh_l", 10.4)
    bone_limb(m, "legb", (17.4, -3, 70), (19, 1, 12), "calf_l", 9.4, skip=True)
    m.limb("greave", [(17.6, -4, 66, 10, 11, "calf_l"), (17.8, -3, 58, 11.4, 12.4, "calf_l"), (18.6, 0, 24, 8.8, 9.6, "calf_l")], 8, up=(0, -1, 0), mirror=True, caps=(-1, -1), size=(60, 60), fn=4, fr=[0, 2], e=.85)
    feet(m, 1.36)
    human_head(m, R, 12, nose=False)
    kabuto(m, R, 14)
    for q, sk in (([(9, -8, 258, 3.8), (19, -8, 268, 3.6), (27, -6, 284, 3.2), (29, -8, 302, 2.6), (24, -10, 318, .3)], False), ([(21, -8, 271, 2.8), (32, -10, 274, 2.4), (41, -12, 286, .3)], False), ([(28, -7, 292, 2.6), (38, -6, 299, 2.2), (44, -6, 313, .3)], True), ([(27.6, -7, 286, 2.4), (18, -10, 294, 1.9), (15, -12, 305, .3)], True)):
        horns(m, q, R, "antler", 6, skip=sk)
    sode(m, 1.16, 44, (35, 3, 212), 15)
    skirt(m, [(142, -2, 25, 20, 19), (98, -2, 33, 24.5, 25), (62, -1, 38, 28, 31)], 13, part="rags", jag=24, fn=6)
    kusazuri(m, 1.06, 1.06, 98, 14, jag=5)
    rope_belt(m, 1.0, 1.02, 150, 13)
    # Huge sword with notches.
    D = unit((-.60, -.46, -.36))
    N = unit(np.array((.25, -.9, .4)) - D * np.array((.25, -.9, .4)).dot(D))
    X = unit(np.cross(D, N))
    a_ = [(-10, 14), (-10.4, 60), (-9, 110), (-3, 158)]
    b_ = [(9, 140), (12, 118), (7, 112), (11.6, 104), (11, 80), (6.4, 74), (10.6, 66), (10, 42), (6.6, 37), (9.6, 30), (9, 14)]
    if m.far:
        b_ = [b_[i] for i in (0, 1, 2, 4, 5, 10)]
        a_ = [a_[i] for i in (0, 2, 3)]
    m.slab("blade", a_ + b_, C, X, D, 3.2, on("hand_r"), mid=(0, 78), size=(44, 170), big=1.2)
    m.limb("hilt", [(*(C + D * t), 3.4, 3, "hand_r") for t in (-30, 12)], 6, up=tuple(N), caps=(2, 0), size=(20, 50), fn=3)
    m.limb("guard", [(*(C + D * 11), 14, 6, "hand_r"), (*(C + D * 15), 14, 6, "hand_r")], 8, up=tuple(N), caps=(0, 0), size=(60, 14), skip=True)


def torso_p(q):
    q.base("#23222b"), q.mix("#3b3a48", .7 * step(.4, .8, noise(q.P, 7, 3)))
    k = step(.42, .62, noise(q.P, 11, 6)) * step(148, 158, q.z) * step(212, 204, q.z) * step(29, 18, np.abs(q.x))
    glow(q, k, GH, None, .85), q.mix("#9ff5e6", .7 * step(.62, .74, noise(q.P, 11, 6)) * k)
    over(q, step(207, 209, q.z), lambda q: (bone(q, *BN, 5), q.mix(INK, .8 * step(.3, .45, np.abs(q.z / 7 % 1 - .5)))))


bp = lambda q: (bone(q, *BN, 5), q.mix(BN[1], .7 * step(.52, .72, noise(q.P, 7, 4))), q.mix(INK, .6 * step(.025, .01, np.abs(q.T - .22)) * step(.3, .1, np.abs(q.S - .5))))
rust = lambda q: q.mix("#7a4a2c", .75 * step(.56, .70, noise(q.P, 8, 12)))


def red_plates(q, n, w, **k):
    lames(q, RD, n, w=w, **k), rust(q)


def head_p(q):
    bone(q, *BN, 5)
    head_space(q, R)
    skull_face(q, BN[1], GH, 1.)


PAINT = dict(torso=torso_p, rib=bp, sternum=bp, collarb=bp, vertebra=bp, armb=bp, legb=bp, bracer=lambda q: (red_plates(q, 4, 9, lace=None), plate_edge(q, .94, .05, 44), q.mix(ROPE[0], .9 * step(.05, .04, np.abs(q.T - .5)))), greave=lambda q: (red_plates(q, 5, 9, lace=None), plate_edge(q, .95, .04, 60), [q.mix(ROPE[0], .95 * step(.035, .03, np.abs(q.T - t))) for t in (.3, .75)]), hand=lambda q: (bone(q, *BN, 5), fist_lines(q, INK)), thumb=bp, foot=lambda q: (bone(q, *BN, 5), q.mix(INK, .85 * step(.34, .46, np.abs(q.S * 9 % 1 - .5)) * step(.42, .5, q.T))), head=head_p,
             bowl=lambda q: (metal(q, *RD, 4), [L.trim(q, (np.abs(q.S * 8 % 1 - .5) - .5) * 13, .9)], rust(q), L.trim(q, (q.T - .06) * 44, 1.4)), peak=lambda q: (metal(q, *RD, 5), rust(q), L.trim(q, (q.T - .9) * 18, 1.4)), shikoro=lambda q: (red_plates(q, 4, 22), plate_edge(q, .95, 0)), ear=lambda q: (metal(q, *RD, 5), L.trim(q, (disc(q)[0] - .85) * 9, 1.)), ear_back=lambda q: metal(q, *RD, 5), antler=lambda q: (bone(q, "#8a6a48", "#33231a", "#d2b088", 6), q.mix("#ead9b0", .8 * step(.8, 1, q.T))),
             sode=lambda q: (red_plates(q, 5, 9), plate_edge(q, .95, .03, 60, w=1.8)), kusa=lambda q: (red_plates(q, 5, 26), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), plate_edge(q, .94, 0)), rags=lambda q: (cloth(q, *CHAR, 12, 5, 1.), torn(q, "#5a4438", .7)), belt=rope_p, knot=lambda q: cord_p(q, 6),
             blade=lambda q: (metal(q, "#8f8078", "#3d322e", "#d6cbc0", 6), q.mix("#9a5226", .85 * step(.50, .66, noise(q.P, 12, 7))), q.mix("#e8e0d4", .8 * step(.80, .92, q.S)), q.mix(INK, .7 * step(.012, .004, np.abs(q.S - .72)))), hilt=lambda q: (tone(q, *BROWN_, 3), q.mix(STRAW[0], .8 * step(.2, .1, np.abs((q.T * 5 + np.abs(q.S * 2 % 1 - .5)) % 1 - .5)))), guard=lambda q: metal(q, *RU, 4))
make_monster("bone_giant", "hero", 400, (5000, 600), shape, PAINT, apart=("antler", "blade", "hilt", "guard"))
