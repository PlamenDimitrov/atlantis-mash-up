"""Steam Oni: a red demon in black plates with orange hair, a brass boiler on his back and a huge iron club."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hinokawa_common import *

OR = ("#e2701f", "#7a2410", "#ffc65a")
L = Look(metal=LACQ, skin=ONI, trim=GOLD, leather=BROWN_, crack=0)
D = unit((-.62, -.62, -.40))
R = 1.24


def shape(m):
    torso(m, 1.2, 1.14, BIG)
    arms(m, 1.46, fore=1.1)
    fists(m, 1.6)
    shins(m, 1.22)
    hakama(m, 1.1)
    feet(m, 1.5)
    human_head(m, R, 12)
    horns(m, ONI_H, R)
    mane(m, R, back=21, n=9)
    spikes(m, [((0, -6, 262), (0, -8, 279), 6), ((8, 2, 262), (15, 8, 276), 6)], R)
    sode(m, 1.16, 36, (39, 3, 212), 17)
    kusazuri(m, 1.2, 1.18, 100, 14)
    rope_belt(m, 1.16, 1.2, 151, 11)
    boiler(m, 42, 150, 204, 20, win=10, n=12)
    m.limb("pipe", [(x, y, z, 4.4, 4.4, "spine_05") for x, y, z in ((18, 42, 172), (30, 42, 180), (32, 42, 218), (35, 44, 234))], 6, up=(0, 1, 0), caps=(None, -1.5), size=(30, 80), skip=True)
    m.limb("hose", [(x, y, z, 2.8, 2.8, "spine_05") for x, y, z in curve([(16, -24, 192), (24, -14, 214), (24, 14, 220), (16, 34, 200)], 6)], 5, up=(0, 0, 1), mirror=True, size=(16, 70), skip=True)
    m.limb("club", [(*(C + D * t), r, r, "hand_r") for t, r in ((-20, 4.6), (-15, 3.6), (18, 3.6), (20, 8), (24, 8.4), (94, 14), (98, 11))], 8, up=(0, -.5, .8), caps=(None if m.far else 2, 0), size=(100, 130), fn=4, fr=[0, 3, 5], flat=True, big=1.2)
    U = unit(np.cross(D, (0, 0, 1)))
    V_ = np.cross(U, D)
    for i, t in enumerate((34, 50, 66, 82)):
        r = 8.8 + (t - 24) * .08
        for a in range(4):
            d = U * math.cos(rad(a * 90 + 45 * (i % 2))) + V_ * math.sin(rad(a * 90 + 45 * (i % 2)))
            m.horn("stud", [(*(C + D * t + d * (r - 1)), 2.6), (*(C + D * t + d * (r + 6)), .3)], on("hand_r"), n=4, mirror=False, skip=True, size=(12, 12), up=tuple(D))


def torso_p(q):
    do_p(q, LACQ, None, 9, RED)
    edge(q, np.where(q.N[:, 1] < .3, q.z - 170, 99), 1.6, *GOLD)
    q.mix(L.R[1], step(1.4, .9, np.hypot((np.abs(q.x) - 14), q.z - 192)) * step(.2, 0, q.N[:, 1]))


PAINT = dict(torso=torso_p, arm=lambda q: (L.skin(q), limb_lines(q, ONI[1], ONI[2]) if False else None, over(q, step(.60, .61, q.T), lambda q: (metal(q, *LACQ, 4), q.mix(INK, .7 * step(.36, .47, np.abs(q.S * 6 % 1 - .5))))), [L.trim(q, (q.T - t) * 84, 1.6) for t in (.61, .95)], edge(q, (q.T - .78) * 84, 1.6, RED[0], RED[2])), hand=L.hand, thumb=L.skin, leg=lambda q: (metal(q, *LACQ, 5), [L.trim(q, (q.T - t) * 110, 1.6) for t in (.60, .94)], edge(q, (q.T - .78) * 110, 1.8, RED[0], RED[2])), hakama=lambda q: cloth(q, *CHAR, 5, 4, 1.), foot=L.boot, head=lambda q: oni_p(q, ONI, r=R), nose=L.skin, horn=horn_p,
             mane=lambda q: hair(q, OR, 13, 4, 3, .8), lock_=lambda q: (hair(q, OR, 4, 5, 1), q.mix(OR[2], .7 * step(.4, 1, q.T))), sode=lambda q: (lames(q, LACQ, 4, "#c4392c", 9), over(q, step(.5, .51, q.T) * step(.74, .73, q.T), lambda q: lames(q, RED, 4, w=9)), plate_edge(q, .94, .03, 60, w=1.7)), kusa=lambda q: (lames(q, LACQ, 4, "#c4392c", 26), over(q, step(.75, .76, q.T), lambda q: lames(q, RED, 4, w=26)), q.mix(INK, .9 * step(.45, .49, np.abs(q.S * 6 % 1 - .5))), plate_edge(q, .95, 0, w=1.7)), belt=rope_p, knot=lambda q: cord_p(q, 6),
             boiler=lambda q: boiler_p(q, L), window=window_p, pipe=lambda q: (metal(q, *IRON, 3), mace_rings(q, (.3, .8), .025, BRASS[0])), hose=lambda q: (brass(q, 3), mace_rings(q, (.2, .5, .8), .03, BRASS[1])), club=lambda q: (metal(q, *IRON, 6), over(q, step(.31, .30, q.T), L.hide), q.mix(INK, .7 * step(.3, .45, np.abs(q.T * 24 % 1 - .5)) * step(.29, .28, q.T)), [L.trim(q, (q.T - t) * 130, 1.8) for t in (.33, .93)], rivets(q, q.S * 100, ((q.T * 8.5) % 1 - .5) * 15 + 50 * (q.T < .36), 12.5, 1.8, GOLD[1])), stud=lambda q: brass(q, 3))
make_monster("steam_oni", "hero", 230, (2500, 250), shape, PAINT, apart=("horn", "lock_", "club", "stud", "pipe"))
