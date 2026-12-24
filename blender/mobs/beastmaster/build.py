"""The Beastmaster: a scarred bald giant in grey wolf pelts, a wolf head on his right shoulder and a coiled whip."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cinder_common import *

SK = ("#c08a6a", "#6a3c30", "#f0c4a0")
FU = ("#6a686d", "#29272c", "#aaa6ab")
L = Look(metal=("#8a643c", "#38261b", "#dcb47c"), skin=SK, crack=0, eye="#ffb04a")
C = right(HAND)
RW = 1.02
A = rad(-52)
R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1.]])
MOVE = (R, np.array((-37, -3, 217.)) - R @ np.array((0, -66, 101.)))


def shape(m):
    torso(m, 1.14, 1.06, BIG, n=16, big=1.5)
    arms(m, 1.55, n=10)
    fists(m, 1.45)
    legs(m, 1.36, n=10, low=1.12)
    feet(m, 1.4)
    human_head(m, 1.08, 16)
    ears(m, (11.6, -2, 240), (16, 2, 247), 3.6, "lobe")
    m.limb("beard", [(0, -6, 236, 11.8, 12.2, "head"), (0, -8.5, 228, 11.4, 11.6, "head"), (0, -11, 219, 7.6, 9, "head"), (0, -13, 210, .5, .5, "head")], 9, plane=(0, 0, -1), size=(50, 30), fn=4, fr=[0, 1, 3], arc=(-112, 112), both=True)
    # Pelts: a cape of fur, a thick collar, the wolf's head on the right shoulder.
    m.limb("pelt", [(0, 6, 216, 25, 14, None), (0, 8, 204, 38, 20, None), (0, 14, 176, 40, 23, None), (0, 21, 138, 37, 23, None), (0, 26, 104, 33, 22, None)], 13, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-98, 98), both=True, jag=26, size=(120, 110), fn=6, fr=[0, 1, 2, 4], big=1.1)
    m.limb("collar", [(0, 1, 223, 15, 12, None, dict(bb=16)), (0, 1, 217, 25, 15, None, dict(bb=22)), (0, 1, 206, 33, 18, None, dict(bb=26))], 14, W=torso_w, plane=(0, 0, -1), jag=9, both=True, arc=(38, 322), size=(110, 34), skip=True)
    shoulder(m, "fur", c=(37, 3, 206), d=(.62, -.05, .78), rx=23, ry=26, high=13, n=11, lip=9, mirror=False, side=-1)
    c = "clavicle_r"
    one_side(m, lambda: wolf_head(m, c, c, (c, c, c), 12, True, RW, MOVE, "_w"))
    m.move = None
    roman_shoulders(m, 1.36, c=(39, 3, 209), mirror=False)
    for a, b in (((43, 0, 221), (50, -3, 240)), ((55, -4, 211), (72, -8, 221))):
        m.horn("spike", [(*a, 4.6), (*b, .3)], on("clavicle_l"), n=5, mirror=False, size=(18, 24), skip=True)
    skirt(m, [(148, -2, 28, 21.5, 20), (128, -2, 34, 24.5, 23.5), (98, -3, 39, 27.5, 27)], 18, fn=6)
    skirt(m, [(146, -2, 30, 20, 22), (120, 0, 38, 20, 28), (88, 2, 43, 20, 33)], 11, part="furskirt", jag=22, arc=(62, 298), fn=4) if not m.far else None
    belt(m, 1.17, 1.12, True, 151, 24)
    m.dish("knee", (18, -17.4, 73), (.1, -1, .15), 10.5, 13, 5, on("calf_l"), n=8, rings=(0, .7, 1), lip=4, mirror=True, skip=True)
    for t in (0, 1, 2):
        b = np.array((62 - t * 4.5, -12 + t * 5, 157 + t * 4.6))
        m.horn("spike", [(*b, 3), (*(b + np.array((9, 5, 9.))), .3)], on("lowerarm_l"), n=4, size=(18, 24), skip=True)
    # The whip: handle, the coil as one stiff ring, and the end with the hot tip.
    w = "hand_r"
    D = unit((-.25, -.75, .62))
    m.limb("handle", [(*(C + D * t), r, r, w) for t, r in ((-17, 4.6), (-13, 4.6), (-12, 3.2), (17, 3.4), (18, 4.8), (22, 4.4))], 7, caps=(1, 1), size=(20, 50), skip=True)
    o = C + (-9, -5, -31)
    u, v = unit((-.80, -.60, 0)), np.array((0, 0, 1.))
    nn = np.cross(u, v)
    p = [o + (u * math.sin(a) * 25 + v * math.cos(a) * 33) + nn * (3.4 * math.sin(a * .5)) for a in np.linspace(0, math.tau * 1.0, 8 if m.far else 19)]
    m.limb("coil", [(*q, 4.8, 6.4, w) for q in p], 6, up=tuple(nn), size=(40, 200), fn=3, fr=range(8))
    e = o - v * 33
    s = curve([(*(e + u * 2), 2.8), (*(e + u * 20 - v * 10), 2.7), (*(e + u * 36 - v * 9), 2.4), (*(e + u * 46 + v * 6), 2)], 7)
    m.limb("lash", [(*q[:3], q[3], q[3], w) for q in s], 5, up=tuple(nn), size=(16, 70), fn=3, fr=[0, 3, 6])
    q, d = np.array(s[-1][:3]), unit(np.array(s[-1][:3]) - s[-2][:3])
    flame(m, "tip", [(*(q - d * 2), 2.6), (*(q + d * 7), 5), (*(q + d * 22), .2)], w, up=tuple(nn), thin=.6)


def scar(q, pts, sym=False):
    brush(q, pts, 1.7, "#8a3e34", .9, sym=sym)
    brush(q, pts, .8, "#f2c0a4", .9, sym=sym)


def torso_p(q):
    L.chest(q, 0, (1,))
    f = q.N[:, 1] < 0
    P = np.c_[q.x, 0 * q.x, q.z]
    for pts in ([(-24, 0, 196), (-9, 0, 184)], [(-26, 0, 189), (-13, 0, 178)], [(8, 0, 172), (21, 0, 163)], [(16, 0, 200), (24, 0, 186)]):
        d, at = line(P, pts)
        s = np.sin(np.pi * np.clip(at, .06, .94))
        q.mix("#8a3e34", .9 * f * step(1.8 * s + .3, 1.8 * s - .4, d)), q.mix("#f2c0a4", .9 * f * step(.8 * s + .3, .8 * s - .3, d))


def head_p(q):
    L.skin(q)
    human_face(q, SK[1], SK[2], "#ffc870", .5, "#8a4a40", r=1.6)
    brush(q, [(1.2, -16.5, 243), (5.4, -15.5, 245.6), (10.5, -11, 246)], 1.6, "#2c1c1a", 1.)
    q.mix("#5a4038", .6 * step(238, 232, q.z) * step(.4, 0, q.N[:, 1]))
    scar(q, [(4, -13, 257), (6.4, -14, 246), (7.6, -13, 235)])
    scar(q, [(-3, -12, 260), (-8, -10, 253)])


def hair(q, n=20, seed=8):
    q.base(FU[0])
    s = noise(np.c_[q.S * n * 3, q.T * 9, 0 * q.S], 1.6, seed)
    q.mix(FU[1], .9 * step(.52, .72, s)), q.mix(FU[2], .8 * step(.44, .26, s))
    k = q.S * n                                                      # overlapping tufts, each strand at its own height
    t = (q.T * 4 + noise(np.c_[np.floor(k) * 7, 0 * k, 0 * k], 1.2, seed + 2) * 3 + .5 * np.abs(k % 1 - .5)) % 1
    q.mix(FU[1], .6 * step(.8, 1, t) * step(.5, .3, np.abs(k % 1 - .5)))
    q.shade(.86 + .2 * step(-.5, .6, q.N[:, 2]))


def wolf_p(q):
    tone(q, *FU, 2, 8, .85)
    o = np.array((0, -70, 104.))
    P = (q.P - MOVE[1]) @ R
    fur(q, FU[1], FU[2], 5, .7, 1.1, (0, 1, 0))
    q.P = o + (P - o) / RW
    q.x, q.y, q.z = q.P.T
    q.mix("#9b979c", .6 * step(-94, -102, q.y) * step(104, 100, q.z))
    eyes(q, (9.2, -89, 110), 2.4, "#1c1719", "#6a6064", stretch=(1.2, 1.5, .8), glows=0., big=1.6)
    brush(q, [(2, -99, 108.4), (8, -91, 114.6), (13, -78, 116)], 2., FU[1])
    brush(q, [(2, -99, 111), (8, -90, 117.6), (12, -78, 119.6)], 1., FU[2], .8)
    dot(q, (0, -114, 104), 4.4, INK, stretch=(1, 1, .8))


def coil_p(q):
    leather(q, "#6e4230", "#2a1614", "#b07a58", 4)
    k = np.abs((q.T * 34 + q.S * 2) % 1 - .5)
    q.mix("#2a1614", .9 * step(.3, .45, k)), q.mix("#c48e68", .6 * step(.16, .03, k))
    q.mix(INK, .9 * step(.05, .015, np.abs(q.S - .5)))                 # two turns of the whip in one ring


def lash_p(q):
    coil_p(q)
    glow(q, step(.8, 1., q.T), HOT, None)


fu = lambda q: tone(q, *FU, 3, 8, .85)
PAINT = dict(torso=torso_p, arm=lambda q: (L.arm(q, 0, .62), brush(q, [(38, -9, 190), (47, -8, 178)], 1.6, "#8a3e34", .9), brush(q, [(38, -9, 190), (47, -8, 178)], .7, "#f2c0a4", .9)), hand=L.hand, thumb=L.skin, leg=lambda q: L.leg(q, .56), foot=L.sandal, head=head_p, nose=L.skin, lobe=L.skin, ear=fu,
             beard=lambda q: (q.base("#33231f"), fur(q, "#150e0d", "#6a4a3e", 8, 1., 1.1)), pelt=hair, collar=hair, fur=lambda q: hair(q, 9, 4), furskirt=lambda q: hair(q, 16, 6), neck_w=lambda q: hair(q, 12, 5), head_w=wolf_p, jaw_w=fu, maw_w=lambda q: q.base("#3a1c1c"), tooth=lambda q: bone(q, "#e4dac2", "#8a7a62", "#fffaf0"),
             pauldron=L.bands, plate=L.bands, spike=lambda q: bone(q, "#a08a6c", "#40301f", "#efdcb4"), skirt=lambda q: L.strips(q, 14), belt=lambda q: L.belt(q, 28), buckle=L.plate, knee=L.plate, handle=lambda q: L.hilt(q), coil=coil_p, lash=lash_p, tip=flame_p)
make_monster("beastmaster", "hero", 300, (5000, 600), shape, PAINT, apart=("coil", "lash", "tip"))
