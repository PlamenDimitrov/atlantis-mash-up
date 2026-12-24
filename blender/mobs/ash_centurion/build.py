"""Ash Centurion: an officer with a wide red crest from ear to ear, a red-brown cape and a twisted vine staff."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#6b5a52", "#2a2122", "#bca694"), trim=("#b98a52", "#f7d79c"), crack=.32)
C = right(HAND)
RED = ("#c23a22", "#5a1615", "#ff7a48")


def shape(m):
    torso(m, 1.06, 1.05, add=1.6, chest=1.08, n=16)
    arms(m, 1.12, fore=1.12)
    fists(m, 1.2)
    legs(m, 1.08, low=1.2)
    feet(m, 1.2)
    helmet(m, 1.06, 14)
    neck_guard(m, 1.06)
    c, t = np.array((0, -2.4 * 1.06, 0)), rad(90)
    R = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1.]])
    m.move = (R, c - R @ c)                          # the crest stands across the head
    crest(m, 1.06, high=23, thick=4, n=13, a0=-92, a1=92, size=(34, 90))
    m.move = None
    roman_shoulders(m, 1.1)
    m.limb("scarf", [(0, 0, 222, 14, 13, None, dict(bb=14)), (0, 0, 215, 21, 18, None, dict(bb=17)), (0, 1, 208, 22, 17, None, dict(bb=18))], 12, W=torso_w, plane=(0, 0, -1), size=(90, 18), skip=True)
    skirt(m, [(150, -2, 24, 19, 18), (131, -2, 30, 22, 21), (99, -3, 36, 26, 25)], 18, fn=6)
    belt(m, 1.02, .98)
    m.dish("knee", (17.6, -14.6, 73), (.1, -1, .15), 8.6, 10.5, 4, on("calf_l"), n=7, rings=(0, 1), lip=4, mirror=True, skip=True)
    cape(m, 1., 50)
    w = "hand_r"
    x, y, z = C
    p = [(x + 5, y + 3, 11), (x + 1, y, 40), (x + 3, y + 1, 90), (x, y, 140), (x - 3, y - 1, 190), (x + 1, y, 236), (x + 2, y, 262), (x - 7, y, 276), (x - 20, y, 272), (x - 23, y, 259), (x - 14, y, 253)]
    r = [2.4, 3, 2.9, 3, 3.2, 3.4, 3.6, 3.8, 3.6, 3, 1.4]
    q = curve([(*a, b) for a, b in zip(p, r)], 21)
    m.limb("staff", [(*a[:3], a[3] * (1 + .16 * (i % 2)), a[3] * (1 + .16 * (i % 2)), w) for i, a in enumerate(q)], 6, up=(0, -1, 0), caps=(1, 1), size=(24, 220), fn=3, fr=[0, 7, 12, 15, 18, 20])


def cape_p(q):
    cloth(q, "#7c3426", "#331517", "#b86044", 8, 5, .95)
    torn(q, "#231314", .9, .78)
    glow(q, .8 * step(.96, 1.02, q.T + .1 * noise(q.P, 5, 7)), HOT, None)


def staff_p(q):
    wood(q, "#6b4c38", "#2c1c18", "#a57f60")
    k = np.abs((q.T * 26 + q.S * 1.) % 1 - .5)
    q.mix("#2c1c18", .85 * step(.36, .47, k)), q.mix("#b8926e", .5 * step(.14, .02, k))


red = lambda q: cloth(q, RED[0], RED[1], RED[2], 7, 3, .8)
PAINT = dict(torso=L.cuirass, arm=lambda q: L.arm(q), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q), foot=L.boot, helm=L.galea, guard_h=lambda q: (L.metal(q), L.trim(q, (q.T - .88) * 14)), crest=lambda q: L.feathers(q, "#e2401f", "#7a1a14", "#ff9a4c", 30, .36), pauldron=L.bands, plate=L.bands, scarf=red,
             skirt=lambda q: L.strips(q, 16, ("#8a2f22", "#3a1415", "#c8604a")), belt=L.belt, buckle=L.plate, knee=L.plate, cape=cape_p, staff=staff_p)
make_monster("ash_centurion", "hero", 240, (3500, 400), shape, PAINT, apart=("crest", "staff"))
