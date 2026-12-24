"""Aether Musketeer: a drowned officer with a skull face, a torn navy coat with gold, a hat with seaweed and barnacles, and a glowing musket across his body."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

SK = ("#6fb9ab", "#1f5054", "#c6f6e6")
L = Look(metal=BRASS, skin=SK, trim=GOLD, leather=BOOT, crack=0)
R = 1.16
CO = ("#2f4872", "#101a32", "#7292c4")
HT = ("#39404e", "#12151d", "#76839a")
TR = ("#3c4a4e", "#161e22", "#74868a")
D = unit((.80, -.10, .56))
S = .92
O = C + D * 52 * S


def shape(m):
    torso(m, 1.06, 1.02, MAN_)
    arms(m, 1.08)
    cuff_big(m, 1.06), frill(m, r=.95)
    fists(m, 1.28)
    legs(m, 1.02, 8, low=1.16)
    boot_tops(m, 1.02)
    feet(m, 1.26)
    human_head(m, R, 13)
    tri(m, R, 249, 1.14, 1.2)
    # Seaweed that hangs from the hat.
    f = lambda h: FH(h, R)
    for x, y, l, r in ((-19, -9, 24, 3.4), (-22, -2, 17, 3), (-15, -14, 13, 2.6), (20, -4, 15, 3)):
        m.limb("weed", [(x * R, y * R, f(255), r, 1.2, "head"), ((x * 1.08) * R, (y - 1) * R, f(255 - l * .5), r * 1.1, 1.2, "head"), ((x * 1.02) * R, y * R, f(255 - l), .4, .4, "head")], 4, up=(0, -1, 0), size=(16, 40), skip=True)
    collar_up(m, 1.08, 1.08, 224, skip=True)
    m.limb("jabot", [(0, -15, 215, 6, 3, "spine_05"), (0, -20, 206, 7.6, 3.6, "spine_05"), (0, -22, 192, 8.6, 1.6, "spine_05")], 6, up=(0, -1, 0), caps=(None, 1), size=(36, 44), skip=True)
    m.far or epaulets(m, 1.36, (35, 3, 207), 9, 11)
    sea_coat(m, 1.04, 1.04, 56, 15, 10)
    belt(m, .96, .96, True, 150, 11)
    gun(m, "hand_r", O, D, S, front=(0, .25, 1))


def head_p(q):
    man_p(q, L, "#e6fffa", 0, R, hairs=("#4f8f88", "#1c4246", "#9ad8cc"), brow="#143438", lips="#1c4448", old=True)
    f = step(.1, -.2, q.N[:, 1])
    x = np.abs(q.x)
    # Hollow cheeks, a black nose hole, bare teeth.
    dot(q, (8.8, -11, 234), 3.8, SK[1], .95, stretch=(1, 1.4, 1.6), soft=1.2)
    q.mix("#0f2a2e", f * step(1.1, .8, np.hypot(x / 1.9, (q.z - 237.6) / 2.6)))
    k = f * step(1.1, .95, np.hypot(x / 6.4, (q.z - 231.6) / 2.7))
    q.mix("#0f2a2e", k)
    over(q, k * step(5.6, 5.2, x) * step(2.0, 1.7, np.abs(q.z - 231.6)), lambda q: (q.base("#d8e6d0"), q.mix("#24484a", .9 * step(.30, .44, np.abs(q.x / 1.9 % 1 - .5))), q.mix("#0f2a2e", step(.45, .25, np.abs(q.z - 231.6)))))
    eyes(q, (5, -14.5, 241.4), 2.3, "#7ff5e6", "#ffffff", socket="#0c2a2e", stretch=(1.2, 2, .85), glows=1., big=2.1)
    brush(q, [(1.2, -17, 242.8), (4.8, -15.5, 245.4), (10, -12, 247)], 1.8, "#143438", 1.)


def lit_wood(q):
    """The stock with veins of light."""
    stock_p(q)
    d = np.abs(noise(q.P * (1, 1, 1), 8, 31) - .5)
    a = step(.06, .035, d) * np.maximum(step(.40, .32, q.T), step(.10, .06, np.abs(q.T - .60)))
    q.mix(INK, .7 * step(.10, .07, d) * np.maximum(step(.40, .32, q.T), step(.10, .06, np.abs(q.T - .60)))), glow(q, a, GL, None, .95)


def barrel_l(q):
    GUN["barrel"](q)
    for t in (.14, .46, .76):
        glow(q, step(.05, .035, np.abs(q.T - t)), GL, "#d4fff6", .9)


def coat_l(q):
    coat_low(q, CO, dirt="#3a4238"), rips(q, 6, 20, step(.45, .55, q.T))


PAINT = {**GUN, **dict(stock=lit_wood, barrel=barrel_l, lock=lambda q: (metal(q, *BRASS, 3), glow(q, step(.7, .8, q.T), GL, "#d4fff6", .9)),
         torso=lambda q: coat_t(q, CO, vest=("#5c7f80", "#213a40", "#a6cac4"), strap=1), arm=lambda q: (coat_arm(q, CO), rips(q, 14, 18, step(.62, .55, q.T))), cuffb=lambda q: cuff_c(q, CO), frill=lambda q: cloth(q, *WHITE_C, 9, 2, .7), hand=lambda q: (L.skin(q), fist_lines(q, SK[1])), thumb=L.skin, leg=lambda q: sea_leg(q, TR), boottop=boot_top, foot=boot_f, head=head_p, nose=lambda q: tone(q, "#1f5054", "#0f2a2e", "#3f8480", 3),
         hat=lambda q: hat_c(q, HT), brim=lambda q: (hat_b(q, HT), barnacles(q, 11, .42, 12, step(.2, .4, q.T))), weed=lambda q: (tone(q, *WEED, 3), q.mix(WEED[1], .7 * step(.10, .04, np.abs(q.S % .5 - .25)))), jabot=lambda q: (cloth(q, *WHITE_C, 5, 2, 1.), q.mix(WHITE_C[1], .7 * step(.04, .02, np.abs(q.T - .5)))), collar=lambda q: (cloth(q, *CO, 4, 6, .5), L.trim(q, (q.T - .9) * 14, 1.2)), epaulet=epaulet_p, coat=coat_l, belt=L.belt, buckle=L.plate)}
make_monster("aether_musketeer", "hero", 190, (2700, 260), shape, PAINT, apart=("hat", "brim", "weed", "stock", "barrel", "lock"))
