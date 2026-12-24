"""Vestal of Embers: a veiled priestess in ash-grey robes with ember hems and a bronze bowl of fire on her right hand."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

RO = ("#5c585c", "#262429", "#959095")
L = Look(skin=("#b9b0aa", "#5d5557", "#ece4dc"), trim=("#b98048", "#ffd898"), crack=0)
SLIM = [(124, -1, 19, 12, 14), (134, -1, 21, 14, 16), (147, -2, 16.5, 12, 11.5), (160, -2, 18, 13.5, 12), (173, -2, 22, 17.5, 13.5), (183, -2, 24, 20, 14.5), (195, 0, 24, 14.5, 14.5), (206, 2, 16, 9.5, 11.5), (214, 2, 8, 7, 8), (229, 0, 7, 6.4, 7.2)]
B = np.array((-73, -29, 151.))                    # the bowl on her palm


def shape(m):
    torso(m, 1, 1, SLIM, fr=(0, 2, 5, 9))
    arms(m, .8, fr=(0, 3, 7))
    sleeve(m, .95, 20, jag=6, n=10)
    fists(m, .92, side="l")
    open_hand(m, 1.05, "r", 1, palm_up=True)
    skirt(m, [(151, -2, 17.4, 13, 12.6), (138, -2, 22, 16, 17), (106, -2, 28, 20, 25), (58, 1, 36, 26, 35), (0, 4, 48, 34, 48)], 18, part="robe", W=robe_w, jag=0, fn=8, fr=[0, 2, 4])
    skirt(m, [(152, -2, 18.4, 14, 13.4), (134, -2, 24.5, 18, 19), (104, -2, 32, 23, 29)], 14, part="over", W=robe_w, jag=22, fn=5) if not m.far else None
    human_head(m, 1.0, 12, dz=-5, dy=1)
    m.limb("veil", [(0, 0, 267, 6, 6, "head"), (0, 0, 256, 13, 11, "head", dict(bb=15)), (0, 1, 238, 15.5, 11.5, "head", dict(bb=17.5)), (0, 3, 218, 18.5, 12, {"neck_01": .5, "spine_05": .5}, dict(bb=17)), (0, 6, 196, 29, 14, "spine_05", dict(bb=18)), (0, 12, 156, 31, 8, "spine_03", dict(bb=21))],
           14, plane=(0, 0, -1), arc=(42, 318), jag=20, both=True, caps=(2, None), big=1.2, fn=6, fr=[0, 2, 4, 5])
    m.limb("band", [(0, 0, 249, 14, 14, "head", dict(bb=16.4)), (0, 0, 256, 13.6, 13.6, "head", dict(bb=16, ridge=2.5))], 12, plane=(0, 0, 1), both=True, size=(80, 12), skip=True)
    m.limb("mantle", [(0, 0, 217, 11, 10.5, None), (0, 0, 207, 24, 16, None), (0, -1, 190, 31, 23, None, dict(bb=20))], 14, W=torso_w, plane=(0, 0, -1), jag=12, both=True, size=(100, 40), skip=True)
    m.limb("sash", [(0, -2, 156, 18.4, 14.4, None, dict(bb=13.6)), (0, -2, 146, 20, 15.4, None, dict(bb=15))], 12, W=robe_w, plane=(0, 0, -1), caps=(-1, -1), size=(80, 12), skip=True)
    if not m.far:
        m.limb("ends", [(0, -17, 148, 5, .8, None), (0, -21.5, 116, 5.6, .8, None), (0, -26, 76, 6.4, .8, None)], 4, W=skirt_w, plane=(0, 0, -1), size=(16, 60), caps=(None, 4))
    w = "hand_r"
    m.limb("bowl", [(*(B + (0, 0, z)), r, r, w) for z, r in ((0, 7), (2.5, 6), (5, 12), (10, 21), (14, 24.5), (15.5, 24.5))], 14, plane=(0, 0, 1), caps=(0, None), fn=6, fr=[0, 3, 5], size=(110, 34), big=1.1)
    m.mouth("embers", B + (0, 0, 15.5), (0, 0, 1), 24.5, 3, w, 14, size=(40, 40), up=(0, 1, 0))
    for i, (x, y, h, r, a) in enumerate(((0, 0, 42, 11, 0), (-11, 3, 27, 8, 60), (10, 4, 30, 8, -60), (1, -10, 23, 7.5, 90))):
        p = B + (x, y, 13)
        u = (math.sin(rad(a)), -math.cos(rad(a)), 0)
        flame(m, "flame", [(*p, r * .8), (*(p + (x * .1, 0, h * .3)), r), (*(p + (-x * .05 + 2, 0, h * .65)), r * .55), (*(p + (-2, 0, h)), .2)], w, up=u, thin=.6, skip=i > 1, fr=[0, 1, 3])


def robe(q, n=12, seed=1, k=1.):
    cloth(q, *RO, n, seed, k)


def hem(q, d, k=1.):
    """Bronze border with ember light under it."""
    L.trim(q, d, 1.7)


def low(q, at=.9):
    t = q.T + .10 * (noise(q.P, 7, 7) - .5)
    q.mix("#7a2a18", .8 * step(at, at + .08, t))
    glow(q, .95 * step(at + .05, at + .12, t), HOT, HOT_L)


def face_p(q):
    tone(q, "#8e8688", "#3e393d", "#cfc6c2", 2, 8, .8)
    human_face(q, "#3e393d", "#e8dfda", "#ffa040", 1., "#7a3a34", dy=1, r=1.8)
    f = step(.2, -.1, q.N[:, 1]) * step(237.5, 236, q.z)                # a thin veil over the mouth
    over(q, f, lambda q: cloth(q, "#6e6a6e", "#38353a", "#a39ea2", 5, 3, .8))
    L.trim(q, np.where(q.N[:, 1] < .1, q.z - 237, 99), .8)


gold = lambda q: L.metal(q, 3)
PAINT = dict(torso=lambda q: robe(q, 10), arm=lambda q: robe(q, 5, 2), sleeve=lambda q: (robe(q, 6, 3), L.trim(q, (q.T - .84) * 50), low(q, .9)), hand=L.skin, thumb=L.skin, finger=L.skin, robe=lambda q: (robe(q, 14), low(q, .9), L.trim(q, (q.T - .86) * 150, 2.), L.trim(q, np.where(q.T < .84, (np.abs(q.S - .5) - .07) * 150, 99), 1.2)),
             over=lambda q: (robe(q, 11, 6), L.trim(q, (q.T - .62) * 50, 1.6), low(q, .92)), head=face_p, nose=lambda q: tone(q, "#8e8688", "#3e393d", "#cfc6c2"), veil=lambda q: (cloth(q, "#4c484d", "#1e1c21", "#827c83", 10, 5, 1.), L.trim(q, (q.T - .76) * 120, 1.7), low(q, .93), L.trim(q, (np.abs(q.S - .5) - .47) * 90, 1.2)),
             band=lambda q: (gold(q), rivets(q, q.S * 80, (q.T - .5) * 12, 10, 1.5, "#ffb04a")), mantle=lambda q: (robe(q, 10, 7), L.trim(q, (q.T - .66) * 40, 1.6)), sash=lambda q: (gold(q), L.trim(q, (np.abs(q.T - .5) - .36) * 14, .9)), ends=lambda q: (robe(q, 2, 8), L.trim(q, (np.abs(q.S * 2 % 1 - .5) - .3) * 14, .9), low(q, .85)),
             bowl=lambda q: (gold(q), L.trim(q, (q.T - .93) * 34, 1.6), L.trim(q, (q.T - .45) * 34, 1.), rivets(q, q.S * 110, (q.T - .7) * 34, 11, 1.7, L.R[1])), embers=lambda q: (q.base("#a83210"), glow(q, .7 + .3 * noise(q.P, 4, 2), "#ff7a1c", HOT_L)), flame=flame_p)
make_monster("vestal_of_embers", "hero", 230, (3000, 400), shape, PAINT, apart=("flame", "bowl", "embers"))
