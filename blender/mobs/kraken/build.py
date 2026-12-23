"""The Kraken, the boss: a dark violet giant with a pointed, thorny mantle, burning eyes and eight curling arms. It stands on the floor."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from watercity_common import *

# Body and mantle, bottom to top: height, middle (front to back), half width, half depth in front, half depth behind.
BODY = [(33, 0, 0, 0, 0), (34, 0, 40, 38, 40), (50, 0, 74, 68, 72), (78, 0, 78, 72, 78), (108, -2, 66, 62, 66), (138, -8, 56, 54, 54), (166, -14, 54, 50, 50), (190, -16, 60, 50, 54), (212, -12, 64, 48, 58), (238, 0, 68, 52, 58),
        (268, 18, 76, 58, 54), (300, 38, 76, 58, 48), (332, 60, 64, 50, 40), (362, 82, 44, 36, 28), (388, 102, 20, 18, 14), (408, 120, 0, 0, 0)]
EYE = np.array((36, -58, 196))
# Four arms on each side, front to back: places as (distance from the middle, height, sideways), then the curl at the end: its first
# direction, how far it turns (degrees, + is up and back towards the body) and its length.
ARMS = [
    ([(40, 92, 0), (80, 58, 0), (124, 28, 2), (168, 21, 8), (200, 27, 15)], 22, 330, 215, 1.2),
    ([(42, 98, 0), (84, 66, 0), (128, 40, 0), (164, 50, 2), (182, 92, 3), (182, 146, 3)], 92, -330, 215, 0),
    ([(42, 96, 0), (88, 58, 0), (138, 28, 0), (180, 32, -2), (206, 66, -4), (212, 104, -6)], 84, -320, 185, -.4),
    ([(40, 92, 0), (84, 54, 0), (134, 26, 0), (178, 21, -4), (210, 29, -8)], 20, 330, 235, -.8)]
THICK = [34, 32, 28.5, 25, 22, 19, 16, 13, 10, 7, 3.5]


def curl(points, start, turn, length, drift):
    """The places of an arm, with a spiral that gets tighter towards the tip."""
    out, a, n = list(points), start, 18
    r, z, s = out[-1]
    for k in range(n):
        a += turn / n * (.45 + 1.1 * k / n)
        d = length / n * (1.5 - 1.05 * k / n)
        r, z, s = r + d * math.cos(math.radians(a)), z + d * math.sin(math.radians(a)), s + drift
        out.append((r, z, s))
    return out


REACH = 1.


def heading(i):
    """Direction of arm i (1 to 4 on the left): away from the middle, and sideways."""
    a = (i - .5) * math.pi / 4
    return np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))


def arm_path(i, n):
    """The arm as a smooth line of n places with a thickness that ends in a point."""
    out, side = heading(i)
    p = np.array([out * (40 + (r - 40) * REACH) + side * s + np.array((0, 0, z)) for r, z, s in curl(*ARMS[i - 1])])
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fine = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            fine.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine = np.array(fine + [p[-1]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    t = np.linspace(0, 1, n) ** .8                                      # closer together at the curled tip
    pts = np.stack([np.interp(t * L[-1], L, fine[:, k]) for k in range(3)], 1)
    r = np.interp(t, np.linspace(0, 1, len(THICK)), THICK)
    r[-1] = 0
    return pts, r, t


for _ in range(4):                                                      # as wide as the picture: 5 metres for 4 metres of height
    REACH *= 255 / max((arm_path(i, 60)[0][:, 0] + arm_path(i, 60)[1]).max() for i in range(1, 5))


def girdle(z):
    return [float(np.interp(z, [b[0] for b in BODY], [b[k] for b in BODY])) for k in range(1, 5)]


def skin_at(a, z, out=0):
    """A place on the body: a from 0 (front) to 1 (back)."""
    yc, w, f, b = girdle(z)
    s, c = math.sin(a * math.pi), math.cos(a * math.pi)
    return np.array((w * s, yc - (f if c > 0 else b) * c, z)) + np.array((s, -c, 0)) * out


KEYS = [(60, "body"), (140, "body"), (175, "head"), (420, "head")]


def W(p, *_):
    t = max(0, min(1, (p[2] - 125) / 45))
    return {"body": 1 - t, "head": t}


def shape(m, far):
    rows = few(BODY[1:], 6) if far else BODY
    A = np.linspace(0, 1, 5 if far else 10)
    m.island("body", 270, 400)
    m.grid("body", [[tuple(skin_at(a, r[0])) for a in A] for r in rows], [[(a, 1 - (r[0] - 33) / 375) for a in A] for r in rows], W,
           lambda c: (c[0], c[1] - girdle(c[2])[0], .2), mirror=True, group="skin")
    for i in range(1, 5):
        n = 9 if far else 23
        pts, r, t = arm_path(i, n)
        out, side = heading(i)
        k = blend_on([(0, "body"), (.10, f"arm_{i}_01"), (.20, f"arm_{i}_01"), (.37, f"arm_{i}_02"), (.62, f"arm_{i}_03"), (.86, f"arm_{i}_04")])
        path = [(*p, x) for p, x in zip(pts, r)]
        m.tube("arm", path, 4 if far else 8, lambda p, s, t, k=k: k(t), up=(0, 0, 1), mirror=True, size=(150, 420))
    m.dome("eye", tuple(EYE), (.5, -.85, .12), 15.5, 7, on("head"), n=6 if far else 12, rings=(0, 1) if far else (0, .55, 1), size=(60, 60), stretch=1.15)
    # The hood: a thorny flange down each side of the mantle.
    root = [tuple(skin_at(.60, z, -3)) for z in (232, 256, 280, 304, 328, 350, 372, 390)]
    tip = [tuple(skin_at(.63, z - 4, o) + (0, y, 0)) for z, o, y in ((222, 14, 6), (262, 48, 22), (284, 34, 20), (318, 50, 26), (336, 32, 20), (366, 38, 22), (384, 22, 14), (402, 12, 8))]
    m.fin("hood", root, tip, on("head"), 7, (0, 1) if far else (0, .5, 1), mirror=True, size=(150, 60), pick=[0, 1, 3, 5, 7] if far else None)
    if far:
        return
    # Heavy brow over each eye, meeting low in the middle.
    m.tube("brow", [(0, -64, 196, 8), (14, -67, 203, 10.5), (34, -64, 217, 12.5), (54, -48, 226, 11), (68, -26, 228, 0)], 7, on("head"), up=(0, 0, 1), mirror=True, size=(60, 80))
    for a, b, r in (((60, -34, 232), (88, -44, 258), 8), ((68, -16, 256), (100, -20, 286), 8), ((66, 2, 290), (92, 4, 322), 7.5), ((52, -48, 226), (66, -66, 246), 6)):
        m.cone("thorn", a, b, r, on("head"), n=5, size=(26, 34))
    for z, h in ((232, 11), (254, 15), (278, 17), (302, 17), (326, 15), (350, 12)):                      # crest down the forehead
        a = skin_at(0, z, -3)
        m.cone("thorn", a, a + (0, -h * .75, h * 1.1), 6.5, on("head"), n=5, mirror=False)
    m.dome("ear", tuple(skin_at(.52, 188, -1)), (1, .05, .1), 11, 5, on("head"), n=10, size=(34, 34))
    # The beak, low in front between the arms.
    m.tube("beak", [(0, -56, 84, 15), (0, -74, 78, 12), (0, -84, 64, 6), (0, -82, 52, 0)], 6, on("body"), up=(0, 0, 1), size=(40, 40))


def blend_on(keys):
    def w(t):
        for (a, m), (b, n) in zip(keys, keys[1:]):
            if t <= b:
                k = max(0, (t - a) / (b - a))
                return {m: 1.} if m == n else {m: 1 - k, n: k}
        return {keys[-1][1]: 1.}
    return w


VIOLET, DEEP, HAZE, BLUE, INK, ROSE, PINK, GLOW = "#5a4f86", "#2f2a50", "#8b81b5", "#46528c", "#15112a", "#a8627a", "#dd9d94", "#3fe6d2"


def hide(q, seed=0, size=1.):
    n = noise(q.P, 34 * size, seed) * .5 + noise(q.P, 13 * size, seed + 1) * .3 + noise(q.P, 5 * size, seed + 2) * .2
    q.base(VIOLET)
    q.mix(DEEP, .85 * step(.52, .32, n))
    q.mix(HAZE, .55 * step(.54, .72, n))
    q.mix(BLUE, .45 * step(.55, .7, noise(q.P, 26 * size, seed + 5)))


def paint(part, q):
    if part == "body":
        hide(q)
        uv = np.c_[q.S * 190, q.z]
        d, who = cells(uv, 15, 3)
        up = step(215, 245, q.z)
        q.mix(HAZE, .55 * step(4.5 * who, 4.5 * who - 1.6, d) * (who > .55))
        q.mix(DEEP, .7 * step(2.2, .8, np.abs(d - 4.5 * who - 1)) * (who > .55))
        for i in range(6):                                              # folds that run from the forehead back over the mantle
            a = .1 + i * .13
            q.mix(INK, .6 * step(.011, .003, np.abs(q.S - a - .025 * np.sin(q.z * .035 + i))) * up * step(395, 350, q.z))
            q.mix(HAZE, .5 * step(.012, .003, np.abs(q.S - a - .018 - .025 * np.sin(q.z * .035 + i))) * up * step(395, 350, q.z))
        r = np.linalg.norm((q.P - EYE) * (1, .7, 1.1), axis=1)
        q.mix(INK, .92 * step(30, 17, r))
        q.mix("#1f7f86", .55 * step(27, 16, r))
        for i in range(4):                                              # wrinkles of the face, down to the arms
            a = .05 + i * .1
            q.mix(INK, .6 * step(.010, .003, np.abs(q.S - a - .03 * (180 - q.z) / 100)) * step(182, 165, q.z) * step(70, 100, q.z))
        q.mix(ROSE, .9 * step(82, 58, q.z))
        q.mix(PINK, .5 * step(62, 48, q.z))
        q.light(.66, 1.2)
    elif part == "arm":
        # s: 0 and 1 underneath, .5 on top.
        under = np.minimum(q.S, 1 - q.S)
        uv = np.c_[q.S * 130, q.T * 420]
        n = noise(uv, 30, 1) * .5 + noise(uv, 11, 2) * .3 + noise(uv, 4, 3) * .2
        q.base(VIOLET)
        q.mix(DEEP, .85 * step(.52, .32, n))
        q.mix(HAZE, .55 * step(.54, .72, n) + .35 * step(.38, .5, under))
        d, who = cells(uv, 13, 6)
        q.mix(HAZE, .6 * step(3.6 * who, 3.6 * who - 1.3, d) * (who > .6) * (under > .22))
        q.mix(DEEP, .5 * step(.24, .17, under))
        q.mix(ROSE, step(.165, .145, under))
        q.mix(INK, .8 * step(.012, .004, np.abs(under - .16)))
        # Two rows of suckers, smaller towards the tip.
        size = .029 - .016 * q.T
        k = np.floor(np.log(1 - q.T * .55) / math.log(1 - .55 * .029))
        mid = (1 - (1 - .55 * .029) ** (k + .5)) / .55
        e = np.hypot((q.T - mid) / (size * .46), (under - .072) / .058)
        q.mix(PINK, step(1.0, .85, e))
        q.mix(INK, .75 * step(.16, .05, np.abs(e - 1.05)))
        q.mix("#7d3a55", step(.52, .4, e))
        q.shade(.62 + .52 * step(0, .5, under) + .25 * step(.17, .1, under))
        q.shade(.8 + .25 * step(0, .22, q.T))
    elif part == "eye":
        x, y = q.S - .5, q.T - .5
        r = np.hypot(x, y)
        q.base(INK)
        q.mix("#0f7f86", step(.46, .42, r))
        q.mix(GLOW, step(.40, .28, r))
        q.mix("#d8fff4", step(.24, .08, r))
        q.mix("#06222b", step(.055, .035, np.abs(x) * (1 + 2.2 * np.abs(y))) * step(.32, .27, np.abs(y)))
        q.G[:] = step(.46, .36, r) * (1 - .9 * step(.055, .035, np.abs(x) * (1 + 2.2 * np.abs(y))) * step(.32, .27, np.abs(y)))
        lid(q, DEEP, .30, .24)
    elif part == "hood":
        q.base("#4a3a68")
        q.mix(ROSE, .55 * step(.25, .7, q.T))
        q.rays(7, INK, .7, .2)
        q.mix(VIOLET, step(.35, .05, q.T))
        q.mix(HAZE, .9 * step(.86, .97, q.T))
        q.shade(.85 + .25 * q.T)
    elif part == "brow":
        hide(q, 4, .6)
        q.mix(HAZE, .5 * step(.2, .9, q.N[:, 2]))
        q.mix(INK, .8 * step(-.2, -.8, q.N[:, 2]))
    elif part == "thorn":
        q.base(HAZE)
        q.mix(VIOLET, step(.6, .1, q.T))
        q.mix("#c9bfe0", .8 * step(.7, 1, q.T))
        q.shade(.8 + .25 * np.cos((q.S - .5) * 2 * np.pi))
    elif part == "ear":
        r = np.hypot(q.S - .5, q.T - .5)
        q.base("#8a6530")
        q.mix("#e0b762", step(.05, .02, np.abs(r - .38)) + step(.18, .14, r))
        q.mix("#3a2712", .9 * step(.04, .015, np.abs(r - .28)))
    else:
        q.base("#3a2b33")
        q.mix("#a8876a", .8 * step(.2, .9, q.N[:, 2]) * step(0, .3, q.T))
        q.mix("#e0c39a", .6 * step(.8, 1, q.T))


JOINTS = dict(body=(0, 0, 60, 80), head=(0, -10, 145, 150))
for i in range(1, 5):
    pts, _, t = arm_path(i, 101)
    long = np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()
    at = [pts[int(np.argmin(np.abs(t - k)))] for k in (.05, .28, .5, .74)]
    for j, p in enumerate(at, 1):
        for a, s in ((i, 1), (9 - i, -1)):
            JOINTS[f"arm_{a}_0{j}"] = (s * p[0], p[1], p[2], long * .22)

POSE = [("head", "X", -10), ("arm_2_02", "Y", -28), ("arm_2_03", "Y", -22), ("arm_7_02", "Y", 28), ("arm_7_03", "Y", 22), ("arm_1_02", "Z", 16), ("arm_1_03", "Z", 20), ("arm_8_03", "X", -16), ("arm_3_03", "Z", 24),
        ("arm_3_04", "Z", 30), ("arm_6_02", "Z", -18), ("arm_6_03", "Z", -24)]
build("kraken", "kraken", shape, paint, JOINTS, 500, axis=0, floor=0, limits=(6000, 600), pose=POSE)
