"""Ironshell Crab: a rusty domed shell with horns, two heavy claws and six armoured legs."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

ONE = on("body")
# Outline of the shell from above, right half: angle from the front (degrees), distance.
RIM = [(0, 37), (14, 40), (26, 43), (36, 41), (50, 49), (64, 52), (78, 58), (92, 55), (106, 56), (120, 50), (134, 51), (148, 46), (164, 46), (180, 45)]


def rim(a):
    return float(np.interp(a, [r[0] for r in RIM], [r[1] for r in RIM]))


def at(a, k, z):
    r = rim(a) * k
    return (r * math.sin(math.radians(a)), 2 - r * math.cos(math.radians(a)), z)


def shell(k, a):
    """Height of the dome: steep at the rim, higher at the front, where the brow sits."""
    return 74 + 27 * (1 - k ** 2.3) + 3 * k * math.cos(math.radians(a))


def shape(m, far):
    A = [0, 36, 78, 120, 180] if far else [r[0] for r in RIM]
    K = (0, .62, 1) if far else (0, .3, .55, .76, .91, 1)
    top = [[at(a, k, shell(k, a)) for a in A] for k in K]
    # The shell is painted from straight above: its place in the texture is a flat drawing.
    flat = [[(p[0] / 60, (p[1] + 60) / 120) for p in row] for row in top]
    m.island("shell", 105, 150)
    m.grid("shell", top, flat, ONE, lambda c: (c[0], c[1], 30), mirror=True, group="shell")
    under = [(1, 0), (.86, -5), (.74, -14), (.58, -30), (.3, -40), (0, -41)] if not far else [(1, 0), (.74, -14), (.4, -40), (0, -41)]
    m.island("under", 120, 50)
    m.grid("under", [[at(a, k, shell(1, a) + d) for a in A] for k, d in under], [[(a / 180, -d / 41) for a in A] for k, d in under], ONE, lambda c: (c[0], c[1], c[2] - 80), mirror=True, group="under")
    # Horns: two on the brow, the small ones round the rim and on the back.
    horns = [((17, -24, 91), (24, -37, 117), 6.5), ((54, -8, 75), (69, -12, 86), 6), ((43, -30, 78), (55, -42, 88), 5), ((50, 20, 75), (65, 26, 84), 5.5),
             ((36, 36, 76), (46, 49, 84), 5), ((30, 14, 92), (38, 19, 105), 4.5)]
    for b, t, r in horns[:2] if far else horns:
        m.cone("horn", b, t, r, ONE, n=3 if far else 5, size=(16, 24))
    if not far:
        m.tube("jaws", [(7, -30, 60, 3), (8, -36, 55, 7), (6, -36, 46, 6), (3, -33, 40, 0)], 6, ONE, up=(0, -1, 0), mirror=True, size=(22, 24))
        m.dome("eye", (15, -37.5, 70), (.25, -1, .25), 4.6, 3, ONE, n=8, rings=(0, .6, 1), size=(12, 12))
    legs = [((36, -4, 52), (62, 0, 60), (72, -2, 0)), ((38, 16, 52), (64, 27, 61), (76, 36, 0)), ((32, 32, 52), (52, 52, 61), (62, 72, 0))]
    for i, (a, b, c) in enumerate(legs, 1):
        a, b, c = (np.array(x, float) for x in (a, b, c))
        n = 3 if far else 6

        def p(u, v, t, lift=0):
            return tuple(u + (v - u) * t + (0, 0, lift))
        if far:
            m.tube("leg_a", [(*a, 5.5), (*b, 6)], n, on(f"leg_l_{i}a"), mirror=True, size=(38, 34))
            m.tube("leg_b", [(*b, 6), (*c, 0)], n, on(f"leg_l_{i}b"), up=(1, 0, 0), mirror=True, size=(38, 66))
        else:
            m.tube("leg_a", [(*a, 5), (*p(a, b, .8, 1), 7), (*p(a, b, 1.08), 4)], n, on(f"leg_l_{i}a"), mirror=True, size=(38, 34), close=True)
            out = (b - a) * (.12, .12, 0)
            m.tube("leg_b", [(*p(b, c, -.05), 5), (*(np.array(p(b, c, .12)) + out), 6.6), (*(np.array(p(b, c, .52)) + out), 4.8), (*(np.array(p(b, c, .56)) + out), 5.6), (*c, 0)], n, on(f"leg_l_{i}b"), up=(1, 0, 0), mirror=True,
                   size=(38, 66))
    n = 3 if far else 8
    arm = [(38, -20, 56, 7), (52, -27, 64, 10), (62, -33, 68, 10), (69, -38, 66, 7)]
    m.tube("arm", arm[::3] if far else arm, n, on("claw_l_01"), mirror=True, size=(55, 36), close=not far)
    palm = [(70, -35, 73, 7), (75, -40, 67, 20), (73, -48, 52, 26), (65, -57, 37, 24), (58, -62, 29, 16)]
    m.tube("palm", [palm[i] for i in (0, 2, 4)] if far else palm, n, on("claw_l_02"), up=(-.5, -.5, .4), flat=.86, mirror=True, size=(100, 58), close=True)
    # The two fingers bend towards each other; the inner, upper one moves.
    low = [(69, -58, 32, 17), (66, -71, 21, 16), (57, -82, 13, 12), (44, -89, 10, 6), (30, -91, 12, 0)]
    up = [(52, -55, 45, 14), (38, -66, 43, 13.5), (27, -77, 35, 10), (23, -86, 25, 5), (24, -92, 15, 0)]
    m.tube("finger", low[::2] if far else low, n, on("claw_l_02"), up=(-.5, -.5, .4), mirror=True, size=(48, 46))
    m.tube("pinch", up[::2] if far else up, n, on("claw_l_pinch"), up=(-.5, -.5, .4), mirror=True, size=(48, 46))
    if not far:
        for b, t in (((90, -34, 68), (103, -30, 78)), ((95, -46, 52), (108, -45, 59)), ((78, -46, 72), (88, -36, 90))):
            m.cone("horn", b, t, 4.2, on("claw_l_02"), n=4)


IRON, BARK, SAND, RUST, INK, BONE = "#75604f", "#4b3a32", "#a48b70", "#b5582c", "#241a18", "#c9b393"


def armour(q, uv, seed=0, rust=.5):
    """Worn iron shell: patches, rust, dents and barnacles. uv is a flat place in centimetres."""
    n = noise(q.P, 16, seed) * .5 + noise(q.P, 6, seed + 1) * .3 + noise(q.P, 2.2, seed + 2) * .2
    q.base(IRON)
    q.mix(BARK, .8 * step(.5, .3, n))
    q.mix(SAND, .7 * step(.55, .72, n))
    r = noise(q.P, 11, seed + 7) * .65 + noise(q.P, 3, seed + 8) * .35
    q.mix(RUST, .8 * step(1 - rust * .85, 1.12 - rust * .85, r))
    d, who = cells(uv, 7, seed)
    k = who > .7
    q.mix(BARK, .8 * step(1.3, .7, d) * k)
    q.mix(SAND, .8 * step(.8, .3, np.hypot(d - 1.3, 0)) * k * step(-.2, .5, q.N[:, 2]))


def barnacles(q, uv, size, seed):
    d, who = cells(uv, size, seed)
    k = (who > .87) * 1.
    r = 1.1 + 3.0 * ((who - .87) / .13) ** 2
    q.mix(INK, .7 * k * step(r + .9, r + .2, d))
    q.mix(BONE, k * step(r + .1, r - .4, d))
    q.mix(INK, .85 * k * step(r * .5 + .2, r * .5 - .3, d))


def paint(part, q):
    if part == "shell":
        xy = np.c_[q.x, q.y]
        armour(q, xy, 0, .5)
        r = np.hypot(q.x, q.y - 2) / np.interp(np.degrees(np.arctan2(q.x, 2 - q.y)), [i[0] for i in RIM], [i[1] for i in RIM])
        lines = [[(0, -8), (12, -14), (19, -4), (15, 8), (20, 17), (0, 32)], [(19, -4), (34, -8), (50, -4)], [(20, 17), (34, 24), (44, 32)], [(12, -14), (18, -26), (20, -36)], [(0, 32), (0, 47)]]
        for l in lines:                                                 # the plates of the shell
            d, _ = line(xy, l)
            q.mix(INK, .85 * step(1.3, .5, d))
            d, _ = line(xy - (0, 1.9), l)
            q.mix(BONE, .45 * step(1.2, .3, d))
        q.mix(BONE, .3 * step(16, 4, np.hypot(q.x, q.y - 6)))
        barnacles(q, xy, 13, 5)
        q.mix(BARK, .75 * step(.84, .9, r))
        q.mix(SAND, .9 * step(.93, .965, r))
        q.light(.62, 1.14)
    elif part == "under":
        a, z = q.S * 180, q.T
        armour(q, np.c_[q.S * 120, q.z], 3, .25)
        q.mix(SAND, .45 * step(.3, .8, z))
        for t in (.42, .6, .78):
            q.mix(INK, .7 * step(.022, .01, np.abs(z - t - .05 * np.cos(np.radians(a) * 2))))
        front = step(60, 45, a)
        q.mix(BARK, .8 * front * step(.62, .5, z))
        q.mix(INK, .9 * step(26, 16, np.hypot(a - 24, (z - .2) * 90)) * step(.12, .16, z))
        q.mix(INK, .85 * step(.34, .1, z) * (z > .02))
        q.light(.75, 1.05)
    elif part == "jaws":
        q.base(IRON)
        q.mix(BONE, .8 * step(-.2, .8, -q.N[:, 1]) * step(.2, .45, q.T))
        q.mix(BARK, .8 * step(.4, .1, q.T) + .6 * step(.7, 1, q.T))
        q.mix(INK, .8 * step(.05, .02, np.abs(q.T - .52)))
        q.shade(.8 + .3 * step(-.6, .8, -q.N[:, 1]))
    elif part == "eye":
        r = np.hypot(q.S - .5, q.T - .5)
        q.base(INK)
        q.mix("#d98a26", step(.42, .38, r))
        q.mix("#ffd46b", step(.3, .12, r))
        q.mix(INK, step(.09, .065, np.abs(q.S - .5)) * step(.32, .28, r))
        q.mix("#ffffff", step(.08, .055, np.hypot(q.S - .36, q.T - .36)))
        q.mix(BARK, step(.33, .28, q.T + .25 * (q.S - .5)))
    elif part == "horn":
        q.base(BONE)
        q.mix(BARK, step(.55, 0, q.T))
        q.mix(BARK, .5 * step(.1, .02, np.abs((q.T * 5) % 1 - .5)) * (q.T < .8))
        q.shade(.86 + .2 * np.cos((q.S - .5) * 2 * np.pi))
    else:
        uv = np.c_[q.S * {"leg_a": 38, "leg_b": 38, "arm": 55, "palm": 100}.get(part, 48), q.T * {"leg_a": 34, "leg_b": 66, "arm": 36, "palm": 58}.get(part, 46)]
        armour(q, uv, 5, {"palm": .62, "pinch": .75, "finger": .35}.get(part, .45))
        if part in ("palm", "arm"):
            barnacles(q, uv, 11, 9)
        if part in ("finger", "pinch"):
            q.mix(RUST if part == "pinch" else BARK, .55)
            q.mix(BONE, .8 * step(.6, .97, q.T))
            q.mix(INK, step(.05, .02, q.T))
        for t in {"leg_b": (.56,), "arm": (.45, .8)}.get(part, ()):
            q.mix(INK, .9 * step(.03, .012, np.abs(q.T - t)))
            q.mix(SAND, .6 * step(.035, .01, np.abs(q.T - t - .05)))
        if part == "leg_b":
            q.mix(BONE, .7 * step(.75, 1, q.T))
        if part in ("leg_a", "palm"):
            q.mix(INK, .7 * step(.92, .98, q.T))
        q.light(.62, 1.15)


JOINTS = dict(body=(0, 0, 66, 30), claw_l_01=(38, -20, 56, 34), claw_l_02=(69, -38, 68, 40), claw_l_pinch=(56, -55, 42, 30))
for i, (a, b) in enumerate((((36, -4, 52), (62, 0, 60)), ((38, 16, 52), (64, 27, 61)), ((32, 32, 52), (52, 52, 61))), 1):
    JOINTS[f"leg_l_{i}a"] = (*a, 28)
    JOINTS[f"leg_l_{i}b"] = (*b, 58)
build("ironshell_crab", "crab", shape, paint, JOINTS, 160, axis=0, floor=0,
      pose=[("claw_l_01", "Y", -22), ("claw_l_02", "X", -45), ("claw_l_pinch", "Y", 22), ("claw_l_pinch", "X", -16), ("claw_r_pinch", "Y", -20), ("claw_r_pinch", "X", -14),
            ("leg_l_1b", "Y", -22), ("leg_l_2a", "Y", -16), ("leg_r_2a", "Y", 14), ("leg_r_3b", "Y", 20)])
