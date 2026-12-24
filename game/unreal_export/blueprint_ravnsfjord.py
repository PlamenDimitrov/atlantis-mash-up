"""The blueprint of Ravnsfjord, the frozen fjords (map 6): where land, ice, water, bridges and monsters are.
A fjord with three long arms cuts the land into four bands; the way winds along the shores from the harbour camp to the Serpent's basin.
One pixel of the plan is one tile; u to the right and v down, 0 to 255 (tiles are x = 255 - u, y = 255 - v), as in blueprint_meridian.py.
build_ravnsfjord.py makes the walk map, the places and the pictures from it."""
import math
import os

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "ravnsfjord")
AREAS = ["Whitefang Woods", "Reaver Strand", "The Frozen Fleet", "Runestone Heights", "Troll Wastes", "Jarl's Hold", "Serpent's Basin"]
COLOR = ["4f7f5c", "8d6d4a", "3f86a8", "6a6fa8", "7d8b99", "9a4f3c", "2f9fc4"]
CAMP = (28, 226)
# key: (u, v), area, monster code, name, level, tier, count
SPOTS = {
    "wolf": ((78, 233), 0, "ice_wolf", "Ice Wolf", 310, 0, 7), "dire": ((125, 224), 0, "alpha_direwolf", "Alpha Direwolf", 315, 1, 1),
    "reaver": ((173, 234), 1, "fjord_reaver", "Fjord Reaver", 320, 0, 7), "bjorn": ((227, 230), 1, "berserker_bjorn", "Berserker Bjorn", 330, 1, 1),
    "ferry": ((169, 183), 2, "hels_ferrywoman", "Hel's Ferrywoman", 330, 2, 1), "oars": ((229, 181), 2, "frozen_oarsman", "Frozen Oarsman", 335, 0, 7),
    "carver": ((226, 133), 3, "rune_carver", "Rune Carver", 345, 1, 1), "shaman": ((178, 135), 3, "raven_shaman", "Raven Shaman", 350, 0, 7),
    "draugr": ((132, 143), 3, "draugr_captain", "Draugr Captain", 360, 1, 1), "giant": ((80, 139), 3, "frost_giant", "The Frost Giant", 360, 2, 1),
    "maiden": ((27, 147), 3, "shield_maiden", "Shield Maiden", 365, 0, 7), "raven": ((62, 185), 3, "raven_mother", "Raven Mother", 370, 1, 1),
    "troll1": ((28, 93), 4, "frost_troll", "Frost Troll", 380, 0, 10), "troll3": ((28, 38), 4, "frost_troll", "Frost Troll", 380, 0, 10),
    "bear": ((79, 88), 4, "ice_bear", "Ice Bear", 380, 1, 1), "mammoth": ((79, 34), 4, "mammoth_rider", "Mammoth Rider", 390, 1, 1),
    "troll2": ((130, 90), 5, "frost_troll", "Frost Troll", 380, 0, 10), "jarl": ((182, 84), 5, "jarl_ragnar", "Jarl Ragnar", 380, 2, 1),
    "guard1": ((233, 85), 5, "hearth_guard", "Hearth Guard", 395, 1, 1), "guard2": ((134, 38), 6, "hearth_guard", "Hearth Guard", 395, 1, 1),
    "serpent": ((212, 31), 6, "frost_serpent", "Frost Serpent", 400, 2, 1)}
CODES = ["ice_wolf", "fjord_reaver", "frozen_oarsman", "raven_shaman", "shield_maiden", "frost_troll", "alpha_direwolf", "berserker_bjorn", "rune_carver",
         "draugr_captain", "raven_mother", "ice_bear", "mammoth_rider", "hearth_guard", "hels_ferrywoman", "frost_giant", "jarl_ragnar", "frost_serpent"]
FIRST = 102
# the ways: ends and the bends between them
PATHS = [("camp", (54, 236), "wolf"), ("wolf", (101, 222), "dire"), ("dire", (150, 236), "reaver"), ("reaver", (200, 240), "bjorn"), ("bjorn", (236, 206), "oars"),
         ("reaver", (166, 210), "ferry"), ("ferry", (199, 176), "oars"), ("oars", (218, 157), "carver"), ("carver", (202, 140), "shaman"), ("shaman", (155, 132), "draugr"),
         ("draugr", (108, 150), "giant"), ("giant", (52, 136), "maiden"), ("maiden", (32, 172), "raven"), ("maiden", (20, 120), "troll1"), ("troll1", (18, 66), "troll3"),
         ("troll3", (53, 28), "mammoth"), ("mammoth", (106, 44), "guard2"), ("guard2", (165, 42), "serpent"), ("troll1", (54, 96), "bear"), ("bear", (104, 82), "troll2"),
         ("troll2", (152, 92), "jarl"), ("jarl", (208, 78), "guard1"), ("guard1", (228, 60), "serpent"), ("mammoth", (86, 61), "bear")]
TUNNELS = [("draugr", (126, 117), "troll2")]          # an ice cave: a short way, walked slowly
# the fjord: middle line and half its width
WATER = [([(-6, 200), (30, 201), (62, 207), (92, 203), (118, 193), (140, 184), (169, 184), (205, 188), (232, 183), (262, 186)], 7.5),
         ([(120, 192), (106, 172), (105, 150), (106, 128), (104, 113)], 5.5),
         ([(262, 107), (228, 109), (190, 110), (156, 114), (128, 116), (96, 113), (68, 113), (54, 106), (53, 84), (57, 66), (80, 62), (112, 64), (146, 62), (158, 48), (160, 26), (156, -6)], 6.5)]
KIND = dict(block=0, land=1, water=2, bridge=3, tunnel=4, safe=5, ice=6)
WALK = (1, 3, 4, 5, 6)
SIZE = {"jarl": 20, "serpent": 26, "ferry": 20, "giant": 19}
V, U = np.mgrid[0:256, 0:256]


def noise(size, seed):
    n = ndi.gaussian_filter(np.random.default_rng(seed).random((256, 256)), size)
    return (n - n.mean()) / n.std()


def curve(pts, step=.5):
    """A smooth line through the points."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, max(2, int(np.hypot(*(c - b)) / step)), endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


def spot(k):
    return CAMP if k == "camp" else SPOTS[k][0] if isinstance(k, str) else k


def lines():
    return [curve([spot(k) for k in p]) for p in PATHS], [curve([spot(k) for k in p]) for p in TUNNELS]


def far(points):
    return cKDTree(points).query(np.stack([U.ravel(), V.ravel()], 1))[0].reshape(256, 256)


def things():
    """What stands in the open and blocks: (kind, u, v, half its size in tiles)."""
    out = []
    ring = lambda key, kind, r, n, s, turn=0.0: out.extend((kind, round(SPOTS[key][0][0] + r * math.cos((i + turn) * math.tau / n)), round(SPOTS[key][0][1] + r * math.sin((i + turn) * math.tau / n)), s) for i in range(n))
    ring("giant", "menhir", 13, 9, 1, .25)
    ring("serpent", "spire", 19, 11, 1, .3)
    ring("ferry", "shard", 14.5, 6, 1, .35)
    u, v = SPOTS["jarl"][0]
    out += [("post", u + a, v + b, 0) for a in (-13, -5, 5, 13) for b in (-10, 10)] + [("throne", u - 14, v, 1), ("hearth", u + 8, v, 1)]
    u, v = CAMP
    out += [("fire", u, v, 1), ("tent", u - 10, v + 7, 2), ("tent", u + 1, v + 12, 2), ("tent", u + 11, v + 8, 2)]
    return out


def plan():
    """What every tile is, its area, and which tiles are the foot of a thing."""
    what = np.zeros((256, 256), int)
    n1, n2 = noise(3, 1), noise(5, 2)
    for pts, w in WATER:
        what[far(curve(pts)) + n2 * 1.5 < w] = 2
    d = np.hypot(U - 169, V - 184)
    what[d + n2 * 1.5 < 29] = 2                                  # the wide water of the Frozen Fleet
    what[np.hypot(U - 229, (V - 183) * 1.25) + n2 < 23] = 2
    d = np.hypot(U - 212, V - 31)
    what[(d + n2 < 31)] = 2                                      # and round the ice of the basin
    what[0:5] = np.where(what[0:5] == 2, 2, 0)
    d = np.stack([np.hypot(U - s[0][0], V - s[0][1]) for s in SPOTS.values()])
    area = np.array([s[1] for s in SPOTS.values()])[d.argmin(0)]
    wet = what == 2
    paths, tunnels = lines()

    area[np.hypot(U - 212, V - 31) < 38] = 6

    def walk(k, path=False):
        ice = (area == 2) | ((area == 6) & (np.hypot(U - 212, V - 31) < 34)) | (np.hypot(U - 84, V - 61) < 16) | (np.hypot(U - 54, V - 94) < 13)
        k = k & (np.minimum(np.minimum(U, 255 - U), np.minimum(V, 255 - V)) >= 5)
        what[k] = np.where(wet[k], np.where(ice[k], 6, 3 if path else 1), 1)
    for t in tunnels:
        what[far(t) <= 2.6] = 4
    for t in paths:
        walk(far(t) + n1 * .7 < 5.3, True)
    for key, (at, z, code, name, lv, tier, count) in SPOTS.items():
        r = SIZE.get(key, 16 if count == 10 else 12.5)
        if key == "jarl":
            walk((abs(U - at[0]) <= 18) & (abs(V - at[1]) <= 14))
        else:
            walk(np.hypot(U - at[0], V - at[1]) + n2 * (1.4 if tier < 2 else .8) < r)
    camp = np.hypot(U - CAMP[0], V - CAMP[1]) + n2 * .8 < 19.5
    walk(camp)
    keep = np.isin(what, WALK)
    keep[~ndi.binary_opening(keep, np.ones((3, 3)))] = False     # no single tiles that stick out
    lab, n = ndi.label(keep)
    keep = lab == lab[CAMP[1], CAMP[0]]
    hole = ndi.binary_fill_holes(keep) & ~keep
    lab, n = ndi.label(hole)
    for i in range(1, n + 1):
        if (lab == i).sum() < 30:
            keep |= lab == i
    what[keep & ~np.isin(what, WALK)] = 1
    what[~keep & (what != 2)] = 0
    what[~keep & wet] = 2
    # small pools and rocks in the water go
    lab, n = ndi.label(what == 2)
    for i, c in enumerate(np.bincount(lab.ravel())[1:], 1):
        if c < 40:
            what[lab == i] = 0
    safe = camp & np.isin(what, (1, 3, 5, 6))
    what[safe] = 5
    pier = np.zeros((256, 256), bool)                            # jetties of the harbour
    for u in (18, 33):
        pier[196:212, u:u + 3] = True
    what[pier & (what != 5)] = 3
    foot = np.zeros((256, 256), bool)
    for kind, u, v, s in things():
        foot[v - s:v + s + 1, u - s:u + s + 1] = True
    return what, area, foot, safe | pier & (what == 3)
