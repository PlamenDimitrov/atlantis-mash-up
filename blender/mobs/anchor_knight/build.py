"""Anchor Knight: a diver in heavy shining brass armour with wide shoulders, a blue skirt and an anchor made into a sword."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portmercy_common import *

BG = ("#dda63a", "#64401a", "#ffeca4")
L = Look(metal=BG, skin=BOOT, trim=GOLD, leather=BOOT, crack=0)
D = unit((-.42, -.34, .84))
PO = ("#8c7a68", "#3a302c", "#cdbca4")


def shape(m):
    torso(m, 1.20, 1.18, MAN_)
    arms(m, 1.40, fore=1.22)
    fists(m, 1.6)
    legs(m, 1.36, 9, low=1.28)
    feet(m, 1.6)
    dive_helm(m, 1.10, 19.5, 242, win=12)
    gorget(m, 1.08, 1.12, low=196)
    shoulder(m, "pauldron", (38, 3, 210), (.55, -.05, .83), 23, 22, 13, 12, 14, big=1.6, fn=6, rings=(0, .6, 1))
    m.limb("lame", [(44, 2, 194, 16, 16.4, "upperarm_l"), (50, 1, 180, 15.6, 16, "upperarm_l")], 9, up=(0, -1, .2), mirror=True, caps=(-2, -2), size=(60, 24), skip=True)
    # Faulds of plates over a torn blue skirt.
    skirt(m, [(150, -2, 26, 20, 19), (112, -2, 35, 26, 27), (72, -1, 41, 29, 33)], 14, part="skirt", jag=13, fn=6, fr=[0, 2])
    m.limb("tasset", [(25, -15, 148, 15, 3.4, "pelvis"), (31, -22, 124, 16.5, 3.4, {"pelvis": .6, "thigh_l": .4}), (34, -25, 104, 15, 3, {"pelvis": .4, "thigh_l": .6})], 6, up=(.45, -1, 0), plane=(0, 0, -1), mirror=True, caps=(None, 1), size=(50, 60), big=1.2, skip=m.far > 1)
    m.limb("tabard", [(0, -23.5, 148, 10, 3, "pelvis"), (0, -29, 122, 11, 3, {"pelvis": .6, "thigh_l": .2, "thigh_r": .2}), (0, -32, 100, .5, 1, {"pelvis": .4, "thigh_l": .3, "thigh_r": .3})], 6, up=(0, -1, 0), size=(30, 56), skip=True)
    belt(m, 1.10, 1.12, True, 151, 12)
    m.dish("knee", (17, -15, 72), (.1, -1, .1), 11, 13, 6, on("calf_l"), n=9, rings=(0, .6, 1), lip=6, mirror=True, skip=True, size=(34, 40))
    tank(m, 0, 36, 158, 196, 16, n=11)
    for s in (1, -1):
        hose(m, [(s * 5, 37, 212), (s * 12, 40, 226), (s * 13, 30, 240), (s * 10, 14, 242)], 3, w="spine_05")
        hose(m, [(s * 14, 38, 160), (s * 26, 26, 152), (s * 27, 6, 158), (s * 18, -20, 170)], 3, w="spine_03")
    p = anchor(m, "hand_r", C, D, (.5, -.8, 0), 104, 26, 1.12, blade=7.5, bar=not m.far)


def bright(q, seed=3, pat=.2):
    metal(q, *BG, seed, "#4fa08c", pat)


def torso_p(q):
    bright(q)
    L.trim(q, np.where(q.N[:, 1] < .3, q.z - 172 + .3 * np.abs(q.x), 99), 1.6)
    for c in ((13, 187),):
        d = np.where(q.N[:, 1] < 0, np.hypot(np.abs(q.x) - c[0], q.z - c[1]), 99)
        q.mix(INK, step(5.6, 5, d)), q.mix(BG[2], step(4.8, 4.4, d)), glow(q, step(3.6, 3.1, d), GL, None, .9), q.mix("#d4fff6", .8 * step(2, 1, d))


def helm_b(q):
    dome_p(q, BG, .2), barnacles(q, 11, .10, 6)


def pauldron_p(q):
    bright(q, 7), L.trim(q, (disc(q)[0] - .84) * 22, 2.), L.trim(q, (disc(q)[0] - .5) * 22, 1.2), rivets(q, disc(q)[1] * 16, (disc(q)[0] - .67) * 22, 16 * math.tau / 10, 1.7, "#fff3c4"), barnacles(q, 11, .18, 3)


def blade_p(q):
    rusty(q, IRON, .55, 4)
    n = noise(q.P, 5, 6)
    e = np.minimum(q.S, 1 - q.S)
    glow_edge(q, step(.16, .06, e + .10 * n) * step(.3, .5, q.T)), q.mix(INK, .6 * step(.02, .01, np.abs(e - .24)))


def arm_a(q):
    rusty(q, IRON, .55, 6), glow_edge(q, step(.16, .06, np.abs(q.S - .5) + .05 * noise(q.P, 5, 3)))


PAINT = dict(torso=torso_p, arm=lambda q: (cloth(q, *NAVYC, 5, 3, .7), over(q, step(.52, .53, q.T), bright), [L.trim(q, (q.T - t) * 80, 1.9) for t in (.54, .72, .94)]), hand=lambda q: (L.hide(q), fist_lines(q, BOOT[1])), thumb=L.hide, leg=lambda q: (bright(q, 5), over(q, step(.42, .41, q.T), lambda q: cloth(q, *TROU, 5, 4, .9)), [L.trim(q, (q.T - t) * 110, 1.9) for t in (.60, .92)], barnacles(q, 12, .12, 5)), foot=lambda q: (bright(q, 6), L.trim(q, (q.T - .38) * 40, 1.5)), dome=helm_b, win=lambda q: window(q, 3, .9, BG), wins=lambda q: window(q, 2, .6, BG), cap=lambda q: window(q, 0, 0, BG) if False else bright(q),
             gorget=lambda q: (bright(q), L.trim(q, (q.T - .92) * 40, 1.8), rivets(q, q.S * 150, (q.T - .66) * 40, 12.5, 2., "#fff3c4")), pauldron=pauldron_p, lame=lambda q: (bright(q, 4), L.trim(q, (q.T - .85) * 20, 1.4), q.mix(INK, .8 * step(.05, .03, np.abs(q.T - .45)))), skirt=lambda q: (cloth(q, *NAVYC, 11, 5, 1.), torn(q, "#23304a", .6, .85), weed(q, .7, 9, step(.5, .7, q.T))), tasset=lambda q: (bright(q, 8), [L.trim(q, (q.T - t) * 48, 1.5) for t in (.34, .64, .95)]), tabard=lambda q: (bright(q, 9), L.trim(q, (np.abs(q.S - .75) - .17) * 60, 1.2) if False else rivets(q, q.T * 50, (q.S - .5) * 30, 14, 1.8, "#fff3c4")),
             belt=L.belt, buckle=L.plate, knee=lambda q: (bright(q, 3), L.trim(q, (disc(q)[0] - .8) * 11, 1.4)), tank=lambda q: tank_p(q, BG), hose=hose_p, shank=lambda q: (rusty(q), over(q, step(.9, .88, q.T), lambda q: cord_p(q, 24, ("#7a5640", "#33201a", "#b08a6a")))), blade=blade_p, arm_a=arm_a, fluke=lambda q: (rusty(q, IRON, .4, 5), glow_edge(q, step(.75, .95, q.S))), bar=lambda q: rusty(q, IRON, .5, 3), ring=lambda q: rusty(q))
make_monster("anchor_knight", "hero", 260, (3500, 400), shape, PAINT, apart=("shank", "blade", "arm_a", "fluke", "bar", "ring", "tank"))
