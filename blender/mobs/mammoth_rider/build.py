"""Mammoth Rider: a young woolly mammoth with a small bearded Viking on its back, his spear upright."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

WO = ("#8a5633", "#3a2015", "#c58a55")
L = Look(metal=STEEL, skin=MAN, trim=("#8c98a2", "#e4eef2"), leather=HIDES, crack=0)
S, T = .47, (0, -8, 80.)
IVORY = ("#eadcb8", "#8d744e", "#fffaea")


def rider(m):
    torso(m, 1.1, 1.08, n=10, part="rtorso", fr=(0, 5, 9), fn=5)
    arms(m, 1.35, n=6, part="rarm", fr=(0, 7))
    if not m.far:
        fists(m, 1.5)
    human_head(m, 1.16, 10, part="rhead", fr=(0, 4))
    cap(m, 1.16, n=10)
    m.horn("rhorn", curve([(12, -2, 252, 5), (23, -3, 252, 4.6), (28, -4, 262, 3.4), (26, -5, 276, .4)], 5), on("head"), n=5, size=(24, 48), skip=True)
    beard(m, 1.18, 32, 1.05, 7)
    fur_collar(m, 1.25, 1.2, 196, 10, 10, skip=True)
    m.limb("rleg", [(12, -2, 134, 13, 13, "pelvis"), (34, -12, 134, 13, 12, "pelvis"), (56, -18, 122, 11.5, 11, "pelvis"), (67, -13, 96, 9.5, 10, "pelvis"), (72, -10, 70, 8, 9, "pelvis")], 7, up=(0, -1, .3), mirror=True, caps=(None, 1), fn=3, fr=[0, 2, 4])
    m.limb("rfoot", [(72, -4, 66, 6, 6, "pelvis"), (73, -16, 62, 7, 6.4, "pelvis"), (74, -32, 60, 5, 3.6, "pelvis")], 6, up=(0, 0, 1), mirror=True, caps=(1, 1), skip=True)
    m.limb("pole", [(*(C + (0, 0, t)), r, r, "hand_r") for t, r in ((-62, 4), (-56, 3.2), (120, 3.2))], 6, up=(0, -1, 0), caps=(1, None), size=(16, 120), fn=3, fr=[0, 2])
    m.slab("tip", [(-4, 0), (-10, 18), (-7, 38), (0, 60), (7, 38), (10, 18), (4, 0)], C + (0, 0, 116), (1, 0, 0), (0, 0, 1), 3, on("hand_r"), mid=(0, 24), size=(20, 60))


def shape(m):
    st = [(68, 88, 14, 15, 20), (56, 94, 27, 26, 36), (34, 98, 31, 29, 42), (8, 101, 32, 31, 44), (-16, 107, 33, 34, 48), (-38, 111, 31, 35, 47), (-54, 114, 25, 29, 34), (-64, 116, 18, 20, 22)]
    m.limb("body", [(0, y, z, a, b, None, dict(bb=c)) for y, z, a, b, c in st], 14, W=trunk_w, up=(0, 0, 1), plane=(0, -1, 0), caps=(3, 1), fn=6, fr=[0, 1, 4, 5, 7], big=1.35)
    m.poor = bool(m.far)
    beast_legs(m, 1.48, 10, "hoof", low=1.34)
    m.poor = False
    m.limb("head", [(0, y, z, a, b, "head", dict(bb=c)) for y, z, a, b, c in ((-50, 117, 20, 20, 22), (-62, 125, 23.5, 28, 28), (-75, 123, 21.5, 27, 26), (-86, 113, 16.5, 21, 20), (-94, 103, 11.5, 13, 13))], 12, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 1), big=1.5, fn=6, fr=[0, 1, 3, 4])
    tr = [(-88, 106, 12), (-97, 90, 10.4), (-102, 70, 8.8), (-103, 50, 7.4), (-106, 33, 6.4), (-114, 23, 5.6), (-123, 24, 4.4)]
    m.limb("trunk", [(0, y, z, r, r, "head") for y, z, r in tr], 8, up=(0, -.6, .8), caps=(None, .5), size=(60, 100), fn=4, fr=[0, 3, 6])
    m.limb("jaw", [(0, -74, 98, 12, 6, "jaw"), (0, -86, 90, 9, 6, "jaw"), (0, -93, 85, 4, 3, "jaw")], 7, up=(0, 0, 1), caps=(None, 1), size=(40, 24), skip=True)
    m.horn("tusk", curve([(11, -86, 96, 5.6), (18, -98, 78, 5.4), (25, -118, 62, 4.8), (25, -140, 62, 4), (16, -153, 78, 2.6), (8, -154, 92, .4)], 9), on("head"), n=7, size=(34, 110), fr=[0, 4, 8])
    m.dish("flap", (23, -55, 122), (.85, -.25, .2), 11, 16, 3, on("head"), n=8, rings=(0, 1), lip=2, back=True, up=(0, .3, 1), mirror=True, skip=True)
    m.limb("topknot", [(0, -58, 146, 13, 5, "head"), (0, -70, 154, 15, 8, "head"), (0, -84, 146, 14, 6, "head"), (0, -94, 130, 9, 4, "head"), (0, -99, 118, .5, .5, "head")], 8, up=(0, -.6, .8), caps=(1, None), size=(60, 60), skip=True)
    m.limb("tail", [(0, 66, 98, 4.6, 4.6, "tail_01"), (0, 80, 86, 3.6, 3.6, "tail_01"), (0, 90, 66, 3.4, 3.4, "tail_02"), (0, 94, 52, 5, 5, "tail_03"), (0, 95, 34, .3, .3, "tail_03")], 6, up=(0, 1, .3), fn=3, fr=[0, 2, 4], size=(26, 70))
    m.limb("saddle", [(0, 22, 103, 32.6, 31, "spine_01"), (0, 19, 103, 35, 33.6, "spine_01"), (0, 0, 104.5, 35.4, 35, "spine_02"), (0, -22, 108.5, 35.8, 37, "spine_03"), (0, -25, 109, 33.4, 34, "spine_03")], 12, up=(0, 0, 1), arc=(-92, 92), both=True, size=(120, 60), fn=5, fr=[1, 3])
    if not m.far:
        m.limb("roll", [(x, 25, 137, 7.4, 7.4, "spine_01") for x in (-25, -22, 22, 25)], 8, up=(0, 0, 1), caps=(1, 1), size=(48, 50))
    mini(m, S, T, "spine_03", rider)


def wool(q, k=1.):
    coat(q, WO, 1, (0, 0, 1), 2.4, .35 * k)


def body_p(q):
    wool(q), q.mix(WO[1], .55 * step(-.1, -.8, q.N[:, 2]))


def head_p(q):
    wool(q)
    eyes(q, (17.6, -84, 116), 2, "#2a1710", "#caa27a", stretch=(1, 1.5, .9), glows=0, big=1.7)
    brush(q, [(9, -93, 119), (16, -86, 121.6), (21, -76, 121)], 2., WO[1], 1.)


def small(f):
    return lambda q: (in_mini(q, S, T), f(q))


def trunk_p(q):
    wool(q), q.mix("#6b4530", .5 * step(.4, .8, q.T)), q.mix(WO[1], .75 * step(.3, .45, np.abs((q.T * 17 + .1 * np.cos(q.S * math.tau)) % 1 - .5)) * step(.12, .2, q.T))


PAINT = dict(body=body_p, head=head_p, trunk=trunk_p, jaw=wool, tusk=lambda q: bone(q, *IVORY), flap=lambda q: (wool(q), q.mix(WO[1], .5 * step(.4, .2, np.hypot(q.S - .5, q.T - .5)))), topknot=lambda q: hair(q, ("#7a4a2c", WO[1], "#b87f4e"), 8, 3, 3), leg=lambda q: (wool(q), q.mix(WO[1], .35 * step(.6, .95, q.T))), hind=lambda q: (wool(q), q.mix(WO[1], .35 * step(.6, .95, q.T))),
             hoof=lambda q: (tone(q, "#6b4a38", "#2c1b15", "#9a725a", 4), q.mix("#d9c6a0", step(.66, .7, q.T) * step(.3, .24, np.abs(q.S * 8 % 1 - .5)) * step(.3, .26, np.abs(q.S - .5)))), tail=lambda q: hair(q, WO, 6, 3, 4),
             saddle=lambda q: (L.hide(q), L.trim(q, (np.abs(q.T - .5) - .36) * 60, 1.3), L.trim(q, (np.abs(q.S - .5) - .45) * 120, 1.3), [q.mix("#a33f34", .85 * step(3.4, 3, np.abs(np.abs(((q.S * 11) % 1) - .5) * 14 + np.abs(q.T - .5) * 40 - 5)))]), roll=lambda q: (tone(q, "#9a7a58", "#453222", "#cfae88"), mace_rings(q, (.25, .75), .02, HIDES[0])),
             rtorso=small(lambda q: (L.hide(q), muscles(q, HIDES[1], HIDES[2], .7))), rarm=lambda q: (L.arm(q, 0, 1.), L.wraps(q, .6)), hand=L.hand, thumb=L.skin, rhead=small(lambda q: viking(q, L, "#4f86a8", 0, 1.16, mask=False, hairs=("#8a5a34", "#3d2416", "#c08c58"))), nose=L.skin, cap=lambda q: cap_p(q, L), rhorn=lambda q: bone(q, "#cdb98f", "#5a4430", "#f8eed0", 4), beard=lambda q: beard_p(q, ("#a5683a", "#4a2818", "#dc9f62"), 8),
             collar=lambda q: hair(q, PALE, 14, 5, 2), rleg=lambda q: (tone(q, "#4a4038", "#1f1915", "#7c6d5e"), L.wraps(q, .62)), rfoot=L.hide, pole=lambda q: pole_p(q, L, (.3, .42)), tip=lambda q: (L.metal(q, 3), q.mix(L.M[1], .8 * step(.05, .02, np.abs(q.S - .5)))))
make_monster("mammoth_rider", "hound", 320, (3500, 400), shape, PAINT, axis=1, apart=("tusk", "pole", "tip"))
