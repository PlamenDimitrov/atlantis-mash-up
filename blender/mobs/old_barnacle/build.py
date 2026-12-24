"""Old Barnacle: a giant blue hermit crab that carries the cabin of a ship: glowing round windows, a lantern and a pirate flag."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

BL = ("#4583c0", "#17345f", "#a4d2f6")
SH = ("#b49a78", "#5a4632", "#ecd8b4")
WD = ("#a0704a", "#4a2e1e", "#dcae80")
L = Look(metal=BRASS, trim=GOLD, crack=0)
B = "body"
LEGS = [("claw_l_01", "claw_l_02", (28, -38, 58), (58, -72, 68), None), ("leg_l_1a", "leg_l_1b", (34, -8, 60), (82, -26, 90), (112, -42, 0)), ("leg_l_2a", "leg_l_2b", (36, 14, 58), (88, 20, 88), (122, 28, 0)), ("leg_l_3a", "leg_l_3b", (32, 36, 58), (74, 66, 86), (102, 94, 0))]
J = dict(body=(0, 10, 66, 40), claw_l_pinch=(48, -108, 58, 30), **{b: (*p, l) for a, c, p, k, f in LEGS for b, p, l in ((a, p, 36), (c, k, 60))})
A = rad(10)
MOVE = (np.array(((1, 0, 0), (0, math.cos(A), math.sin(A)), (0, -math.sin(A), math.cos(A)))), np.array((0, 34, 62.)))


def claw(m, s, k):
    """One arm with its claw. s: side, k: size of the claw."""
    a, b, c = ("claw_%s_%s" % ("l" if s > 0 else "r", i) for i in ("01", "02", "pinch"))
    X = lambda p: (p[0] * s, p[1], p[2])
    g = 1 if s > 0 else 1.25
    m.limb("arm", [(*X(p), r * g, r * g, a) for p, r in (((20, -30, 56), 9), ((34, -44, 62), 12), ((50, -62, 70), 13), ((58, -72, 68), 9))], 8, up=(0, 0, 1), caps=(None, 2), size=(60, 60), fn=4, fr=[0, 2, 3])
    W = np.array((58, -72, 68.))
    f = lambda x, y, z: X(W + np.array((x * k, y * k, z * (1 + (k - 1) * .35))))
    P = lambda part, w, pts, up, n, fr: m.limb(part, [(*f(*p), h * k, d * k, w) for p, h, d in pts], n, up=up, caps=(3, None if part != "palm" else 3), size=(90, 70) if part == "palm" else (50, 60), big=1.3, fn=4, fr=fr)
    P("palm", b, (((0, 3, 2), 8, 9), ((2, -8, 0), 14, 18), ((2, -24, -6), 16, 22), ((-2, -38, -14), 13, 18)), (0, .4, 1), 10, [0, 1, 3])
    P("finger", b, (((4, -34, -20), 10, 11), ((1, -50, -34), 9, 10), ((-8, -64, -46), 6, 6), ((-20, -73, -50), .5, .5)), (0, .5, 1), 7, [0, 1, 3])
    P("pinch", c, (((-8, -34, -6), 9, 9), ((-14, -50, -13), 8.4, 9), ((-22, -64, -26), 6, 6), ((-25, -73, -40), .5, .5)), (0, .5, 1), 7, [0, 1, 3])
    if not m.far:
        for d in ((14, -14, 12), (15, -28, 4), (8, -20, 20)):
            o, e = np.array(f(*d)), unit((s * .7, -.1, .7))
            m.horn("knob", [(*(o - e * 6 * k), 5 * k), (*(o + e * 5 * k), .4)], on(b), n=5, mirror=False, size=(20, 18))


def cabin(m):
    N = 12
    m.limb("hull", [(0, 0, z, a, b, B) for z, a, b in ((-10, 24, 32), (6, 43, 51), (24, 53, 61), (36, 56, 64))], N, up=(0, -1, 0), plane=(0, 0, 1), caps=(0, 0), e=.55, size=(300, 80), big=1.1, fn=8, fr=[0, 1, 3])
    m.limb("rail", [(0, 0, z, 61, 69, B) for z in (33, 43)], N, up=(0, -1, 0), plane=(0, 0, 1), caps=(0, 0), e=.55, size=(280, 18), skip=True)
    m.limb("house", [(0, 0, z, 45, 53, B) for z in (38, 86)], 8, up=(0, -1, 0), plane=(0, 0, 1), caps=(None, None if not m.far else 0), e=.14, flat=True, size=(280, 70), big=1.1, fn=4)
    for s in (1, -1):
        m.slab("gable", [(-46, 85), (46, 85), (0, 124)], (0, s * 53, 0), (1, 0, 0), (0, 0, 1), 1.5, on(B), mid=(0, 98), size=(90, 50), big=1.2)
    y = unit((-60, 0, 50))
    m.slab("roof", [(-68, -42), (-20, -42), (-14, -37), (30, -43), (70, -40), (68, 40), (-68, 40)] if not m.far else [(-68, -42), (70, -41), (68, 40), (-68, 40)], (31, 0, 101), (0, 1, 0), y, 4, on(B), mirror=True, mid=(0, 0), size=(150, 90), big=1.3)
    m.limb("beam", [(0, t, 128, 4.6, 4.6, B) for t in (-88, 74)], 6, up=(0, 0, 1), caps=(0, 0), size=(24, 120), fn=3)
    for c, n, r, k in (((0, -54, 99), (0, -1, 0), 14, False), ((0, 54, 97), (0, 1, 0), 13, False), ((45, -2, 65), (1, 0, 0), 15, True)):
        m.dish("window", c, n, r, r, 3, on(B), n=12, rings=(0, .72, 1), lip=4, mirror=k, fn=6, size=(40, 40), big=1.6)
    m.limb("beam", [(-40, -52, 82, 2.6, 2.6, B), (-76, -66, 88, 2.6, 2.6, B)], 5, up=(0, 0, 1), caps=(0, 1), size=(24, 120), skip=True)
    lantern(m, (-74, -65, 42), .92, B)
    m.limb("beam", [(38, 40, 92, 2.6, 2.6, B), (98, 62, 122, 2.2, 2.2, B)], 5, up=(0, 0, 1), caps=(0, 1), size=(24, 120), fn=3)
    u = unit((60, 22, 0))
    m.slab("flag", [(0, 2), (34, 19), (33, -30), (25, -20), (18, -40), (9, -26), (1, -36)] if not m.far else [(0, 2), (34, 19), (33, -30), (1, -36)], (60, 48, 101), u, (0, 0, 1), .6, on(B), mid=(17, -8), size=(60, 70), big=1.1)
    for c, r in (((34, 30, 104), 8), ((26, 44, 111), 7), ((42, 46, 98), 6), ((-30, -34, 107), 8), ((-42, -22, 97), 7), ((-24, 10, 112), 6)):
        shell(m, "shell", c, (.6 * np.sign(c[0]), 0, .8), r, B, high=.8)
    coral(m, "coral", (-34, 44, 103), (-.35, .2, 1), .9, B, (0, 1, .1), r=4)
    coral(m, "coral", (50, -58, 42), (.5, -.3, 1), .7, B, (0, 1, .1), r=4.4, skip=True)


def shape(m):
    m.limb("shell_", [(0, y, z, a, b, B, dict(bb=c)) for y, z, a, b, c in ((-63, 58, 13, 6, 7), (-58, 60, 25, 15, 15), (-42, 63, 35, 23, 20), (-14, 64, 40, 26, 24), (24, 62, 38, 22, 24))], 13, up=(0, 0, 1), plane=(0, -1, 0), caps=(2, None), size=(170, 90), big=1.4, fn=6, fr=[0, 2, 3, 4])
    m.limb("stalk", [(9, -50, 76, 3.6, 3.6, B), (12, -62, 93, 3, 3, B)], 6, up=(0, -1, 0), mirror=True, size=(18, 24), skip=True)
    m.limb("eye", [(12.4, -63, z, r, r, B) for z, r in ((90, 4), (95, 7), (101, 7), (106, 4))], 8, up=(0, -1, 0), plane=(0, 0, 1), mirror=True, caps=(1, 1), size=(40, 26), big=1.4, fn=3, fr=[0, 2])
    m.horn("feeler", [(6, -58, 72, 2.6), (16, -84, 90, 2.2), (34, -106, 92, 1.8), (54, -120, 82, .3)], on(B), n=5, size=(16, 60), skip=True)
    m.limb("jaw", [(8, -56, 56, 6, 5, B), (9, -66, 48, 6, 5, B), (5, -69, 38, 1, 1, B)], 6, up=(0, -1, 0), mirror=True, caps=(None, 0), size=(30, 30), skip=True)
    claw(m, 1, 1.05), claw(m, -1, 1.62)
    for a, b, p, q, f in LEGS[1:]:
        p, q, f = (np.array(v, float) for v in (p, q, f))
        o = unit((q - p) * (1, 1, 0))
        m.limb("leg_a", [(*(p - o * 10), 9, 10, a), (*(p + (q - p) * .5), 11, 12, a), (*(q - o * 1), 9.4, 10.6, a), (*(q + o * 5), 6, 7, a)], 7, up=(0, 0, 1), mirror=True, size=(56, 60), caps=(None, 1), fn=3, fr=[0, 3])
        g = lambda t, d: q + (f - q) * t + o * d
        m.limb("leg_b", [(*(q + (0, 0, 8)), 7, 7, b), (*g(.10, 4), 10.4, 11.4, b), (*g(.46, 6), 8.4, 9.4, b), (*g(.48, 6), 6.6, 7.4, b), (*g(.53, 6), 9, 10, b), (*g(.80, 4), 6, 7, b), (*f, .6, .6, b)], 7, up=o, mirror=True, size=(56, 100), caps=(1, None), fn=3, fr=[0, 2, 6])
    m.move = MOVE
    cabin(m)
    m.move = None


def crust(q, s=3):
    tone(q, *BL, s, 9, .9)
    n = noise(q.P, 5, s + 3)
    q.mix(BL[2], .55 * step(.64, .70, n)), q.mix(BL[1], .5 * step(.36, .30, n))


def claw_p(q, tip=.5):
    crust(q, 4), barnacles(q, 13, .16, 5, step(tip + .1, tip - .1, q.T))
    q.mix(SH[0], .8 * step(1.0, 1.15, q.T + .2 * noise(q.P, 6, 4))), q.mix(SH[2], .6 * step(.12, .04, np.abs(q.S % .5 - .25)) * step(.1, .3, q.T))


def finger_p(q):
    crust(q, 5), q.mix(SH[0], step(.3, .75, q.T + .2 * noise(q.P, 6, 4))), q.mix("#4c3626", .8 * step(.86, 1, q.T))
    q.mix(SH[2], .8 * step(.24, .3, np.abs(q.T * 7 % 1 - .5)) * step(.10, .07, np.abs(q.S - .5)))


def carapace(q):
    crust(q, 6)
    a = np.abs(q.S - .5)                       # 0 = top
    over(q, step(.27, .29, a), lambda q: (tone(q, *SH, 4, 6, .8), q.mix(SH[1], .7 * step(.3, .46, np.abs(q.T * 8 % 1 - .5)))))
    q.mix(INK, .8 * step(.012, .005, np.abs(a - .28)))
    for t in (.40, .62):
        q.mix(BL[1], .9 * step(.018, .008, np.abs(q.T - t - .25 * a)) * step(.28, .27, a)), q.mix(BL[2], .7 * step(.016, .006, np.abs(q.T - t - .03 - .25 * a)) * step(.28, .27, a))
    barnacles(q, 12, .16, 5, step(.27, .25, a))


def leg_p(q, bands=(.12, .50)):
    crust(q, 7)
    for t in bands:
        q.mix(BL[1], .9 * step(.05, .02, np.abs(q.T - t))), q.mix(BL[2], .7 * step(.03, .01, np.abs(q.T - t - .05)))
    q.mix(SH[0], .9 * step(.62, .86, q.T)), q.mix("#4c3626", .8 * step(.88, 1, q.T)), barnacles(q, 11, .07, 6)


def boards(q, n, rows=True, seed=3):
    """Old planks; rows: lying, else standing."""
    v, u = (q.T, q.S) if rows else (q.S, q.T)
    i = np.floor(v * n)
    wood(q, *WD)
    t = np.random.RandomState(seed).rand(64)[i.astype(int) % 64]
    q.mix(WD[1], .45 * step(.6, .9, t)), q.mix(WD[2], .4 * step(.35, .1, t))
    q.mix(INK, .9 * step(.40, .47, np.abs(v * n % 1 - .5))), q.mix(WD[2], .5 * step(.10, .04, np.abs(v * n % 1 - .16)))
    q.mix(INK, .8 * step(.012, .005, np.abs((u * (3 if rows else 1) + t) % 1 - .5)))


def hull_p(q):
    boards(q, 6)
    f = step(24, 20, np.abs(q.x)) * step(0, -.2, q.N[:, 1])
    q.mix("#0f2a30", f), glow(q, .6 * f * step(.55, .7, noise(q.P, 8, 3)), GL, None, .6)
    for a in np.arange(8) / 8 + .0625:
        d = np.abs(q.S - a) * 300
        k = step(3.4, 2.8, d) * (1 - f)
        q.mix(INK, step(4.6, 4, d) * (1 - f)), over(q, k, lambda q: rusty(q, IRON, .6)), rivets(q, q.T * 80, np.where(k > .5, d, 99), 13, 1.3, IRON[2])
    weed(q, 1, 7, step(.5, .9, q.T)), barnacles(q, 13, .18, 5, 1 - f)


def house_p(q):
    boards(q, 6, True, 5)
    c = np.abs(q.S * 4 % 1 - .5)
    q.mix(INK, .9 * step(.415, .425, c)), over(q, step(.43, .44, c), lambda q: wood(q, "#7a5236", "#33201a", "#b8885e"))
    weed(q, 1, 8, step(.7, 1, q.T)), barnacles(q, 11, .08, 6), q.mix("#4fae9c", .4 * step(.62, .72, noise(q.P, 12, 9)))


def roof_p(q):
    v = (1 - q.T) * 7
    u = q.S * 13 + .5 * (np.floor(v) % 2)
    t = np.random.RandomState(4).rand(400)[(np.floor(u) * 17 + np.floor(v) * 31).astype(int) % 400]
    wood(q, *WD)
    q.mix(WD[1], .7 * step(.6, .75, t)), q.mix(WD[2], .6 * step(.3, .15, t)), q.mix("#5f8a7c", .6 * step(.86, .88, t))
    q.mix(INK, .9 * np.maximum(step(.42, .47, np.abs(u % 1 - .5)), step(.80, .92, v % 1))), q.mix(WD[2], .6 * step(.62, .74, v % 1) * step(.84, .78, v % 1))
    q.mix("#14282c", step(.965, .97, t))
    weed(q, 1, 12), barnacles(q, 14, .24, 7, step(.5, .6, noise(q.P, 26, 5)))


def flag_c(q):
    cloth(q, "#4a4c58", "#1a1b22", "#8a8d9c", 4, 3, .8)
    x, y = (q.S - .52) * 34, (q.T - .56) * 58
    k = np.maximum(step(7, 6.4, np.hypot(x, y - 3)), step(4.4, 4, np.abs(x)) * step(6, 5.6, np.abs(y + 3)))
    for s in (1, -1):
        d, _ = line(np.c_[x, y], [(-12 * s, -14), (12 * s, 1)])
        k = np.maximum(k, step(1.8, 1.4, d))
    q.mix("#e8e4d4", k), q.mix(INK, step(2.2, 1.8, np.hypot(np.abs(x) - 2.8, y - 3))), q.mix(INK, step(1, .7, np.hypot(x, y + 1)))


PAINT = dict(shell_=carapace, stalk=lambda q: crust(q), eye=lambda q: (q.base("#17c4b0"), q.mix("#c4fff2", .9 * step(.3, .08, np.hypot(np.minimum(q.S, 1 - q.S) * 1.6, q.T - .6))), q.G.__setitem__(slice(None), .85)), feeler=lambda q: tone(q, *SH, 3), jaw=lambda q: tone(q, *SH, 5), arm=lambda q: (crust(q), q.mix(BL[1], .8 * step(.06, .03, np.abs(q.T - .8)))), palm=lambda q: claw_p(q, .9), finger=finger_p, pinch=finger_p, knob=lambda q: tone(q, *SH, 4), leg_a=lambda q: leg_p(q, (.7,)) if False else (crust(q, 7), q.mix(BL[1], .9 * step(.05, .02, np.abs(q.T - .78))), q.mix(BL[2], .7 * step(.04, .01, np.abs(q.T - .84))), barnacles(q, 11, .07, 6)), leg_b=leg_p,
             hull=hull_p, rail=lambda q: (rusty(q, IRON, .7), rivets(q, q.S * 280, (q.T - .5) * 12, 14, 1.8, IRON[2]), weed(q, 1, 5)), house=house_p, gable=lambda q: (boards(q, 9, False, 6), edge(q, np.minimum(q.T * 40, (1 - q.T - np.abs(q.S - .5) * 2) * 30), 2.2, WD[2], None), weed(q, .8, 5)), roof=roof_p, beam=lambda q: wood(q, "#7a5236", "#33201a", "#b8885e"), window=lambda q: window(q, 1 if False else 0, .9), lamp=lambda q: lamp_p(q, GL, "#c4fff2"), lamptop=lambda q: brass(q, 3), lampbase=lambda q: brass(q, 3), flag=flag_c, shell=shell_c, coral=lambda q: coral_p(q, ("#d8687e", "#6a2440", "#ffb4bc")))
lab.build("old_barnacle", "crab", 400, (6000, 600), shape, PAINT, J, axis=2, apart=("coral", "shell", "feeler"))
