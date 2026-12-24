"""Ronin: a masterless swordsman in a straw hat and straw cape, in a torn blue robe with a red vest, his sword drawn."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

L = Look(metal=BRASS, skin=("#c98f6c", "#6f4030", "#efc4a0"), trim=GOLD, leather=BROWN_, crack=0)
VE = ("#93383a", "#3a1418", "#d47a70")


def shape(m):
    torso(m, 1.06, 1.03, MAN_)
    arms(m, 1.02)
    sleeve(m, 1.02, 14, jag=7, n=8)
    fists(m, 1.22)
    shins(m, 1.0)
    feet(m, 1.24)
    human_head(m, 1.12, 12)
    kasa(m, 1.12, 36, 246, 270)
    skirt(m, [(150, -2, 22, 17, 17), (112, -2, 33, 25, 26), (42, -1, 42, 30, 33)], 14, part="robe", jag=9, fn=6, fr=[0, 2])
    skirt(m, [(151, -2, 24, 19, 19), (122, -2, 32, 25, 25), (86, -2, 40, 30, 32)], 12, part="vest", jag=12, arc=(34, 326), skip=True)
    rope_belt(m, .92, .94, 151, 11)
    fur_collar(m, 1.12, 1.12, 184, 13, 14, "straw", 6)
    m.limb("cape", [(0, 9, 210, 24, 12, None), (0, 14, 184, 34, 17, None), (0, 19, 150, 31, 20, None), (0, 22, 112, 17, 17, None)], 9, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-84, 84), both=True, jag=14, size=(110, 90), skip=True)
    katana(m, "hand_r", C, (-.62, -.42, -.46), (.3, -.9, .35), 118, 6.4)
    sheath(m)


def torso_p(q):
    cloth(q, *INDIGO, 6, 2, .8)
    f, x, z = step(.2, 0, q.N[:, 1]), q.x, q.z
    over(q, np.maximum(1 - f, step(13, 14, np.abs(x) + .1 * (200 - z))), lambda q: cloth(q, *VE, 6, 4, .7))
    for s in (1, -1):
        d, _ = line(np.c_[x * s, z], [(12, 214), (-4, 178), (-12, 150)])
        edge(q, np.where(f > .5, d, 99), 1.8, INDIGO[1], INDIGO[0])
    k = f * step(0, -1, np.abs(x) - (z - 192) * .42)
    over(q, k * step(192, 193, z), L.skin)


PAINT = dict(torso=torso_p, arm=lambda q: (L.skin(q), over(q, step(.56, .55, q.T), lambda q: cloth(q, *INDIGO, 5, 3, .8)), over(q, step(.70, .71, q.T), L.hide), q.mix(INK, .7 * step(.36, .46, np.abs((q.T * 30 + q.S * 2) % 1 - .5)) * step(.70, .71, q.T))), sleeve=lambda q: (cloth(q, *INDIGO, 6, 3, .9), torn(q, "#6b4a3a", .7, .8)), hand=L.hand, thumb=L.skin, leg=lambda q: (cloth(q, *INDIGO, 4, 4, .7), over(q, step(.68, .69, q.T), L.skin), over(q, step(.8, .81, q.T), L.hide), q.mix(INK, .7 * step(.36, .46, np.abs(q.T * 30 % 1 - .5)) * step(.8, .81, q.T))), foot=L.sandal,
             head=lambda q: (face(q, L, 1.12, hairs=("#3a3034", "#151114", "#7d7075")), q.mix("#5a4038", .45 * step(233, 231, q.z) * step(0, -2, q.y)), brush(q, [(1.6, -17, 243), (6, -15, 246.4), (10, -12, 247.4)], 1.5, "#1e1518", 1.)), nose=L.skin, kasa=hat_straw, robe=lambda q: (cloth(q, *INDIGO, 13, 4, 1.), torn(q, "#6b4a3a", .8), q.mix(INDIGO[1], .7 * step(.025, .008, np.abs(q.S - .5)))), vest=lambda q: (cloth(q, *VE, 11, 5, .9), torn(q, "#4a2a22", .8)),
             belt=lambda q: (cloth(q, "#8d8a8c", "#3f3d44", "#cfcccb", 3, 3, .4), q.mix(INK, .5 * step(.3, .45, np.abs(q.T * 3 % 1 - .5)))), knot=lambda q: cloth(q, "#8d8a8c", "#3f3d44", "#cfcccb", 2, 3, .7), straw=lambda q: straw_p(q, 20, 2), cape=lambda q: straw_p(q, 15, 5), blade=lambda q: (steel(q, "#b9c4cd", "#59646f", "#ffffff"), q.mix("#ffffff", .7 * step(.6, .8, q.S))), hilt=lambda q: (tone(q, *CHAR, 3), q.mix(STRAW[2], .8 * step(.2, .1, np.abs((q.T * 5 + np.abs(q.S * 2 % 1 - .5)) % 1 - .5)))), tsuba=lambda q: brass(q, 3), sheath=lambda q: (metal(q, *LACQ, 4), over(q, step(.07, .06, q.T) + step(.92, .93, q.T), lambda q: brass(q, 3))))
make_monster("ronin", "hero", 190, (2300, 250), shape, PAINT, apart=("blade", "hilt", "tsuba", "sheath"))
