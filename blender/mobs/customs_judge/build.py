"""Customs Judge: a dead judge with a big white curly wig, iron chains crossed on the chest, a golden hammer and a chain with three locks."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

SK = ("#62b8ac", "#1f585e", "#bdf4e6")
L = Look(metal=BRASS, skin=SK, trim=GOLD, leather=BOOT, crack=0)
R = 1.16
CO = ("#3c4c86", "#161c3a", "#8ea2dc")
WG = ("#ded8ca", "#827a70", "#ffffff")
GO = ("#ecb438", "#724812", "#fff2ac")
S5 = "spine_05"


def shape(m):
    torso(m, 1.10, 1.06, MAN_)
    arms(m, 1.12)
    cuff_big(m, 1.12), frill(m, r=1.0)
    fists(m, 1.36)
    legs(m, 1.08, 9, low=1.16)
    boot_tops(m, 1.04)
    feet(m, 1.3)
    f = lambda h: FH(h, R)
    human_head(m, R, 14, dy=0)
    tri(m, R, 252, 1.1, 1.0)
    # The wig: a shell of curls with thick rolls at the sides and at the back.
    W = {"head": .75, "spine_05": .25}
    m.limb("wig", [(0, -2.6 * R, f(256), 13.6 * R, 11.4 * R, "head", dict(bb=16.6 * R)), (0, -1.6 * R, f(240), 17 * R, 9.6 * R, "head", dict(bb=20.6 * R)), (0, 0, f(222), 19 * R, 9 * R, W, dict(bb=22 * R)), (0, 3, 203, 19 * R, 9 * R, W, dict(bb=22 * R))], 14, plane=(0, 0, -1), arc=(46, 314), both=not m.far, jag=5, size=(150, 76), big=1.2, fn=6, fr=[0, 2, 3])
    for i, (x, y, z0, z1, r) in enumerate(((15.6, -12.4, 246, 186, 6), (22, -4, 236, 192, 6.4), (24, 7, 230, 190, 6.4), (18, 19, 226, 184, 6.4), (7, 25, 226, 178, 6.6))):
        t = np.linspace(0, 1, 7)
        m.limb("roll", [(x + 3 * a, y, z0 + (z1 - z0) * a, r * (1.15 if j % 2 else .8), r * (1.15 if j % 2 else .8), "head" if a < .5 else W) for j, a in enumerate(t)], 6, up=(0, -1, 0), mirror=True, caps=(None, 1), size=(36, 80), skip=i > 0, fn=3, fr=[0, 3, 6])
    m.limb("jabot", [(0, -15, 216, 6, 3, S5), (0, -21, 204, 9, 4, S5), (0, -22.6, 196, 7, 3, S5), (0, -24, 180, 11, 2.4, S5)], 7, up=(0, -1, 0), caps=(None, 1), size=(36, 44), skip=True)
    collar_up(m, 1.1, 1.08, 222, skip=True)
    # A short cape over the shoulders, epaulets, a long coat.
    m.limb("mantle", [(0, 1, 214, 26, 15, None, dict(bb=17)), (0, 1, 206, 41, 19, None, dict(bb=22)), (0, 1, 176, 49, 23.6, None, dict(bb=24))], 16, W=lambda p, *_: mixw(torso_w(p), {"upperarm_l" if p[0] > 0 else "upperarm_r": 1.}, .75 * float(step(18, 36, abs(p[0])))), plane=(0, 0, -1), arc=(36, 324), both=not m.far, jag=9, size=(150, 46), fn=6, fr=[0, 1, 2])
    epaulets(m, 1.4, (37, 3, 210), 9, 12)
    sea_coat(m, 1.08, 1.06, 36, 15, 10)
    belt(m, .98, 1.0, False, 150, 10)
    # Crossed iron chains, front and back.
    for s in (1, -1):
        P = [(s * 24, -4, 219), (s * 20, -20, 206), (s * 6, -27, 186), (-s * 12, -27, 168), (-s * 27, -16, 150)]
        Q = [(s * 24, -4, 219), (s * 21, 19, 208), (s * 6, 26, 188), (-s * 12, 24, 168), (-s * 27, 10, 150)]
        for K in (P, Q):
            m.limb("chain", [(*p, 4.2, 3, S5 if p[2] > 175 else "spine_03" if p[2] > 155 else "spine_01") for p in curve(K, 3 if m.far else 9)], 4, up=(0, 1, .2), size=(20, 130), fn=3, skip=K is Q or s < 0)
    # Judge's hammer.
    D = unit((-.60, -.46, .60))
    B = unit(np.cross(D, (.5, -.8, .1)))
    w = "hand_r"
    m.limb("pole", [(*(C + D * t), a, a, w) for t, a in ((-34, 4), (-28, 4.6), (-24, 2.8), (52, 2.8))], 7, up=tuple(B), caps=(1, 0), size=(24, 110), fn=3, fr=[0, 3])
    o = C + D * 64
    m.limb("hammer", [(*(o + B * t), r, r, w) for t, r in ((-31, 14), (-29, 17), (-20, 17), (-19, 13.6), (-9, 13.6), (-8, 15.4), (8, 15.4), (9, 13.6), (19, 13.6), (20, 17), (29, 17), (31, 14))], 12, up=tuple(D), caps=(1, 1), size=(120, 90), big=1.4, fn=6, fr=[1, 10])
    # Short stiff chain with three big locks.
    h = "hand_l"
    c = np.array((71, -27, 136.))
    m.limb("chainl", [(*(c + (0, 0, t)), 4.6, 3.4, h) for t in np.linspace(4, -46, 6)], 4, up=(0, -1, 0), size=(20, 80), fn=3, fr=[0, 5])
    e = c + (0, 0, -44)
    padlock(m, h, e + (0, -3, -8), (0, -.1, -1), 1.75), padlock(m, h, e + (12, 1, -2), (.75, .1, -1), 1.6, skip=True), padlock(m, h, e + (-10, 5, -2), (-.6, .3, -1), 1.5, N=(.3, -1, 0), skip=True)


def torso_p(q):
    coat_t(q, CO, vest=("#46727e", "#1c343e", "#90c0c6"), open_=9)


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=None, brow="#1c4a50", lips="#1c4a50", old=True)
    skull_face(q, SK[1], None) if False else None
    dot(q, (8.6, -11, 233.6), 3.4, SK[1], .8, stretch=(1, 1.4, 1.5), soft=1.4)
    eyes(q, (4.9, -14.5, 241), 2.1, "#7ff5e6", "#ffffff", socket="#0f3a40", stretch=(1.2, 2, .8), glows=1., big=1.9)
    brush(q, [(1.2, -17, 242.6), (4.8, -15.5, 245), (9.8, -12, 246.4)], 1.6, "#123c42", 1.)
    f = step(0, -.2, q.N[:, 1])
    q.mix(INK, f * step(1.1, .9, np.hypot(q.x / 2, (q.z - 235) / 2.6)) * 0)
    q.G[:] = np.maximum(q.G, .06)


def curls(q, n=7, m_=14):
    """Rows of rolled curls."""
    v = q.T * n
    u = q.S * m_ + .5 * (np.floor(v) % 2)
    a, b = np.abs(u % 1 - .5), v % 1
    q.base(WG[0]), q.mix(WG[2], .9 * step(.35, .1, np.hypot(a, (b - .35) * .8))), q.mix(WG[1], .8 * step(.62, .95, b)), q.mix(WG[1], .9 * step(.40, .48, a)), q.mix("#4a4440", .8 * step(.10, .03, np.minimum(b, 1 - b)))
    q.mix(WG[1], .5 * step(.06, .03, np.abs(np.hypot(a, (b - .45) * .8) - .22)))


def roll_p(q):
    tone(q, *WG, 3, 5, .5)
    v = (q.T * 6 + .25 * np.sin(q.S * math.tau)) % 1
    q.mix(WG[1], .8 * step(.3, .46, np.abs(v - .5))), q.mix("#4a4440", .7 * step(.46, .49, np.abs(v - .5))), q.mix(WG[2], .7 * step(.15, .05, np.abs(v - .5)))


CH = ("#8a7c7c", "#352c30", "#d2c4c0")
PAINT = dict(torso=torso_p, arm=lambda q: coat_arm(q, CO), cuffb=lambda q: cuff_c(q, CO), frill=lambda q: cloth(q, *WHITE_C, 9, 2, .7), hand=lambda q: (L.hide(q), fist_lines(q, BOOT[1])), thumb=L.hide, leg=lambda q: sea_leg(q, CHAR), boottop=boot_top, foot=boot_f, head=head_p, nose=L.skin, hat=hat_c, brim=hat_b, wig=curls, roll=roll_p, jabot=lambda q: (cloth(q, *WHITE_C, 5, 2, 1.), q.mix(WHITE_C[1], .7 * step(.04, .02, np.abs(q.T - .55)))), collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 14, 1.2)),
             mantle=lambda q: (cloth(q, *CO, 11, 6, .9), torn(q, "#4d4a34", .7, .85), L.trim(q, (q.T - .93) * 46, 1.4), weed(q, .6, 7, step(.4, .7, q.T))), epaulet=epaulet_p, coat=lambda q: (coat_low(q, CO), rips(q, 6, 22, step(.5, .6, q.T))), belt=L.belt, chain=lambda q: chain_p(q, 11, CH), chainl=lambda q: chain_p(q, 5, CH), pole=lambda q: (wood(q, *GUNWOOD), L.trim(q, (q.T - .10) * 86, 3), L.trim(q, (q.T - .5) * 86, 1.6)),
             hammer=lambda q: (metal(q, *GO, 4), [L.trim(q, (q.T - t) * 72, 1.4) for t in (.17, .37, .63, .83)], rivets(q, q.S * 96, (q.T - .5) * 72, 12, 1.8, "#fff3c4")), padlock=lambda q: padlock_p(q, GO), shackle=lambda q: metal(q, *IRON, 3))
make_monster("customs_judge", "hero", 320, (5000, 600), shape, PAINT, apart=("hat", "brim", "pole", "hammer", "chainl", "padlock", "shackle"))
