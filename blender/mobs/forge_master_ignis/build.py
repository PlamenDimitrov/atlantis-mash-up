"""Forge Master Ignis: a broad smith in black iron with a burning beard, chimneys on his shoulders, a hot hammer and a flail."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

L = Look(metal=("#4c484f", "#1b191e", "#a09aa4"), skin=("#8a5a4a", "#40241f", "#c08a72"), trim=("#b0793a", "#ffd48c"), crack=0, eye="#ffd45a")
C = right(HAND)
D = unit((-.78, -.40, .22))
U = unit(np.array((0, -.1, 1.)) - D * np.array((0, -.1, 1.)).dot(D))
FAT = [(124, -1, 21, 17, 17), (134, -1, 28, 22, 21), (147, -3, 31, 26, 21), (160, -3, 33, 28, 21), (174, -2, 38, 28, 24), (188, 0, 41, 27, 26), (201, 1.5, 37, 21, 24), (210, 2, 25, 14, 19), (219, 0, 15, 12, 14), (229, -2, 11, 10, 11)]


def shape(m):
    torso(m, 1.08, 1.02, FAT, n=16, big=1.5, e=.8)
    arms(m, 1.66, fore=1.2, n=10)
    fists(m, 1.62)
    legs(m, 1.5, n=10, low=1.2)
    feet(m, 1.6)
    helmet(m, 1.0, 14, cheek=False, dz=-6)
    m.horn("horn", curve([(10, -2, 246, 5), (20, -3, 249, 4.8), (25, -4, 259, 3.8), (23, -6, 270, 2.4), (17, -8, 279, .3)], 7), on("head"), n=7, size=(28, 56), fr=[0, 3, 6])
    m.limb("beard", [(0, -6, 236, 13.4, 13, "head"), (0, -10, 226, 16, 15, "head"), (0, -16, 210, 16, 14, {"head": .8, "neck_02": .2}), (0, -21, 192, 11, 10, {"head": .7, "neck_01": .3}), (0, -24, 172, .6, .6, {"head": .6, "neck_01": .4})], 11, plane=(0, 0, -1), size=(76, 80), fn=5, fr=[0, 2, 4], big=1.2)
    for a, b, c, r in (((9, -20, 214), (14, -27, 200), (15, -28, 184), 6), ((14, -12, 226), (22, -18, 214), (25, -19, 200), 5)):
        flame(m, "lock", [(*a, r), (*b, r * .8), (*c, .2)], {"head": .8, "neck_01": .2}, up=(0, -1, 0), thin=.6, n=5, mirror=True, skip=True)
    shoulder(m, c=(45, 3, 208), d=(.62, -.05, .78), rx=26, ry=27, high=16, n=12, lip=9, fn=5, big=1.35)
    m.dish("plate", (56, 3, 190), (.88, -.05, .45), 15, 19, 6, on("upperarm_l"), n=9, rings=(0, 1), lip=5, up=(0, -1, 0), mirror=True, skip=True)
    m.limb("rail", [(28, -22, 201, 3.6, 7, "clavicle_l"), (27, -11, 224, 3.6, 8, "clavicle_l"), (27, 11, 226, 3.6, 8, "clavicle_l"), (28, 27, 204, 3.6, 7, "clavicle_l")], 5, up=(0, -.4, 1), mirror=True, caps=(1, 1), size=(24, 70), fn=3, skip=True)
    m.horn("spike", [(55, -2, 219, 6), (66, -4, 230, 4.2), (72, -5, 246, .3)], on("clavicle_l"), n=6, size=(20, 32), fr=[0, 2])
    a, d = np.array((40, 13, 216.)), unit((.08, .12, 1))
    m.limb("chimney", [(*(a + d * t), r, r, "clavicle_l") for t, r in ((0, 9.6), (10, 9.6), (11, 7.8), (32, 7.4), (33, 9.6), (42, 9.6))], 9, up=(0, -1, 0), mirror=True, size=(56, 60), fn=4, fr=[0, 5])
    m.mouth("bore", a + d * 42, d, 9.6, 5, "clavicle_l", 9, True, (22, 22), up=(0, 1, 0))
    skirt(m, [(148, -3, 33, 28, 23), (128, -3, 38, 30, 27), (100, -4, 43, 32, 30)], 16, fn=6)
    m.limb("tabard", [(0, -31, 146, 11, .9, None), (0, -34.5, 118, 12, .9, None), (0, -37, 80, 12, .9, None)], 6, W=skirt_w, plane=(0, 0, -1), size=(30, 70), jag=14, skip=True)
    for s in (1, -1):
        w = {"pelvis": .5, "thigh_" + "rl"[s > 0]: .5}
        m.limb("tasset", [(29 * s, -12, 148, 13, 4, "pelvis"), (34 * s, -14, 126, 17, 6, w), (38 * s, -15, 104, 16, 5, w)], 6, up=(s, -.45, 0), size=(40, 48), plane=(0, 0, -1), e=.75, caps=(None, 0), fr=[0, 2], fn=4)
    belt(m, 1.32, 1.34, True, 150, 19)
    m.dish("knee", (18, -18.6, 72), (.1, -1, .15), 12, 14, 6, on("calf_l"), n=8, rings=(0, .7, 1), lip=5, mirror=True, skip=True)
    # Hammer.
    T = "hand_r"
    m.limb("shaft", [(*(C + D * t), r, r, T) for t, r in ((-46, 5.4), (-40, 5.4), (-39, 3.8), (52, 3.8))], 7, caps=(1, None), size=(22, 130), fn=3, fr=[0, 3])
    h = C + D * 66
    st = [(-40, 17), (-35, 19.5), (-20, 19.5), (-18, 15.5), (16, 15.5), (18, 19.5), (30, 19.5), (34, 17)]
    m.limb("hammer", [(*(h + U * t), r, r, T) for t, r in st], 8, up=D, e=.42, caps=(0, 0), big=1.25, flat=True, fn=4, fr=[0, 3, 4, 7])
    # Flail: short handle, stiff chain, spiked ball.
    T = "hand_l"
    d = unit((.55, -.62, .56))
    m.limb("grip", [(*(HAND + d * t), r, r, T) for t, r in ((-19, 5), (-14, 5), (-13, 3.4), (20, 3.4), (21, 5), (27, 5))], 7, caps=(1, 1), size=(20, 60), fn=3, fr=[0, 5])
    e = HAND + d * 25
    m.chain("chain", [tuple(e + (1.5 * i, -.5 * i, -8.6 * i)) for i in range(5)], T, 3.6, (16, 60))
    if m.far:
        m.limb("chain", [(*e, 1.6, 1.6, T), (*(e + (6, -2, -34)), 1.6, 1.6, T)], 3, size=(16, 60))
    b = e + (8, -2.6, -49)
    m.limb("ball", [(*(b + (0, 0, 15 * math.cos(rad(t)))), 15 * math.sin(rad(t)), 15 * math.sin(rad(t)), T) for t in (22, 60, 98, 135, 160)], 9, plane=(0, 0, -1), caps=(1.4, 1), fn=5, fr=[0, 2, 4], size=(70, 44), big=1.2)
    for v in ((1, 0, .1), (-1, 0, .1), (0, -1, .1), (0, 1, .1), (.62, -.62, .62), (-.62, -.62, .62), (.62, .62, -.55), (-.62, .62, -.55), (.62, -.62, -.6), (-.62, -.62, -.6), (0, 0, -1)):
        v = unit(v)
        m.horn("nail", [(*(b + v * 13), 4.2), (*(b + v * 25), .3)], on(T), n=4, mirror=False, size=(16, 20), up=(.3, .2, 1) if abs(v[2]) < .9 else (0, 1, 0), skip=v[2] > .5 or v[2] < -.5)


def gem(q, r=.17):
    a = step(r, r - .05, np.hypot(q.S - .5, q.T - .5))
    glow(q, a, HOT, HOT_L)


def torso_p(q):
    L.metal(q)
    P, f = np.c_[np.abs(q.x), q.z], step(.1, -.1, q.N[:, 1])
    for pts in ([(0, 200), (16, 192), (30, 178), (26, 164)], [(0, 176), (14, 166), (20, 156)]):
        d, _ = line(P, pts)
        L.trim(q, np.where(f > .5, d, 99), 1.8)
    for pts, w in (([(8, 186), (18, 180), (22, 170)], 1.5), ([(5, 164), (10, 158)], 1.2)):
        seam(q, P, pts, w, f)
    d, _ = line(P, [(0, 206), (14, 200), (22, 184), (14, 168), (0, 160)])
    L.trim(q, np.where(f < .5, d, 99), 1.8)
    dot(q, (0, 25, 186), 0, None)
    r = np.maximum(np.abs(np.abs(q.x) - 9) / 3.4, np.abs(q.z - 184) / 8)          # two hot slots on the back
    q.mix(INK, (1 - f) * step(1.45, 1.25, r)), glow(q, (1 - f) * step(1.1, .8, r), HOT, HOT_L)


def arm_p(q):
    L.arm(q, .0, .60, rings=False)
    r = np.hypot((q.S - .5) * 60, (q.T - .78) * 90)
    L.trim(q, r - 9, 1.2), glow(q, step(7, 5, r) * step(.35, .55, noise(q.P, 5, 4)), HOT, HOT_L)


def beard_p(q):
    t = np.clip(q.T + .12 * (noise(q.P, 7, 5) - .5), 0, 1)
    q.base("#ffc048")
    q.mix("#ff8a1e", step(.3, .7, t)), q.mix("#d8440f", step(.68, 1., t))
    s = np.abs((q.S * 13 + .45 * np.sin(q.T * 9 + q.S * 8)) % 1 - .5)
    q.mix("#b83a0c", .8 * step(.33, .47, s)), q.mix("#fff0a8", .8 * step(.18, .03, s) * step(.8, .3, t))
    q.G[:] = .95 - .35 * step(.33, .47, s)


def helm_p(q):
    L.metal(q, 4)
    f = step(.2, -.1, q.N[:, 1])
    over(q, f * step(10.5, 9.6, np.abs(q.x)) * step(246, 245, q.z), lambda q: (L.skin(q), dot(q, (4.8, -15, 239.6), 4, INK, .9, stretch=(1.4, 2, .8)), eyes(q, (4.8, -15, 239.6), 2, "#ffc23a", "#fffbe0", stretch=(1.4, 2, .8), glows=1., big=1.2)))
    L.trim(q, np.where(f > .5, np.maximum(np.abs(q.x) * .3 + 0, 0) * 0 + q.z - 246.6 + .12 * np.abs(q.x), 99), 1.8)
    L.trim(q, np.where((f > .5) & (q.z < 246) & (q.z > 234), np.abs(q.x) - .4, 99), 1.4)
    L.trim(q, np.where(q.z > 247, q.x, 99), 1.8)
    L.trim(q, np.where(q.y > -5, q.z - 224, 99), 1.6)


def hammer_p(q):
    L.metal(q, 9)
    n = noise(q.P, 8, 16)
    for t in (.24, .30, .66, .72):
        L.trim(q, (q.T - t) * 100, 1.)
    s = q.S * 4 % 1
    r = np.maximum(np.abs(s - .5) * 28 / 5, np.abs(q.T - .48) * 100 / 10)
    q.mix(INK, step(1.35, 1.15, r)), glow(q, step(1.05, .8, r), HOT, HOT_L)
    glow(q, step(.24, .06, q.T + .2 * (n - .5)), "#ff7a1c", HOT_L)


horn_p = lambda q: (bone(q, "#ff8a2a", "#7a2a14", "#ffe08a"), glow(q, step(.1, .5, q.T), "#ff9430", HOT_L, .9))
PAINT = dict(torso=torso_p, arm=arm_p, hand=L.glove, thumb=L.metal, leg=lambda q: (L.leg(q, .5, ("#3c2f30", "#1a1416", "#6e5a5a"))), foot=L.boot, helm=helm_p, horn=horn_p, spike=horn_p, beard=beard_p, lock=lambda q: flame_p(q, "#ff9a24", "#ff7a1c", "#e04a10"), pauldron=lambda q: (L.plate(q, 54), gem(q, .13), rivets(q, np.arctan2(q.S - .5, q.T - .5) * 20, (np.hypot(q.S - .5, q.T - .5) - .31) * 54, 10.5, 1.5, L.R[1])), plate=lambda q: L.plate(q),
             rail=lambda q: (metal(q, "#b0793a", "#4a2c18", "#ffd48c", 3), rivets(q, q.T * 70, (np.abs(q.S - .5) - .12) * 24, 11, 1.2, "#fff0c8")), chimney=lambda q: (bricks(q, q.S * 56, q.T * 60, 11, 6, 3, .8), over(q, np.minimum(1, step(.22, .2, q.T) + step(.78, .8, q.T)), lambda q: L.metal(q)), L.trim(q, (q.T - .21) * 60), L.trim(q, (q.T - .79) * 60)),
             bore=lambda q: (L.metal(q), glow(q, step(.38, .28, np.hypot(q.S - .5, q.T - .5)), HOT, HOT_L)), skirt=lambda q: L.strips(q, 14), tabard=lambda q: (cloth(q, "#8a2a1c", "#3c1212", "#c8583c", 3, 6, .8), L.trim(q, (np.abs((q.S * 2) % 1 - .5) - .38) * 28, 1.)), tasset=lambda q: (L.metal(q, 9), L.trim(q, (np.abs(q.S - .5) - .24) * 60, 1.8), [L.trim(q, (q.T - t) * 48, 1.7) for t in (.5, .93)]),
             belt=lambda q: L.belt(q, 22), buckle=lambda q: (metal(q, "#b0793a", "#4a2c18", "#ffd48c", 3), L.plate(q, 26) if 0 else None, gem(q, .30)), knee=lambda q: (L.plate(q), gem(q)), shaft=lambda q: (wood(q, "#4c3428", "#1f1412", "#7d5b46"), mace_rings(q, (.08, .3, .55, .8), .014, L.R[0])), hammer=hammer_p, grip=lambda q: (L.hilt(q), q.mix(L.R[0], step(.82, .84, q.T))), chain=lambda q: metal(q, *IRON),
             ball=lambda q: (L.metal(q, 5), lava(q, along(q, 80, 44), 15, 2., 5, .95, plain=0)), nail=lambda q: (metal(q, "#b0793a", "#4a2c18", "#ffd48c", 3), glow(q, step(.5, .9, q.T), HOT, HOT_L)))
make_monster("forge_master_ignis", "hero", 320, (5000, 600), shape, PAINT, apart=("horn", "chimney", "bore", "spike", "hammer"), sizes={"head": 1.24, "neck_01": .85, "neck_02": .9, "hand": 1.05, "thigh": (.84, 1.06), "calf": (.84, 1.06)}, shift={"head": (0, -3, -6)})
