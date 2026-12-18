"""Builds the walk map (256 x 256 tiles) of an underwater map from its high level idea picture.

Run:  python game/unreal_export/build_walkmap.py watercity1
Writes game/maps/<map>/walkmap.bin (65536 bytes, row y * 256 + x, y up) and walkmap_preview.png.

Tile attribute bits (same idea as MU): 1 = safe zone (no fighting), 2 = a raised wall (also blocked), 4 = blocked (not walkable). 0 = walkable.

How: the paths and platforms in the picture are read by colour (the sand coloured roads, the beige and the
mob spots), widened a little, then the picture's pixels are mapped to tiles through the numbers printed on its
axes. The result is a rough base to refine, not an exact trace. The city dome, its wall and gates, and any road
the colours missed are added by hand in tile coordinates below.
"""
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from sklearn.cluster import KMeans

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAFE, WALL, BLOCKED = 1, 2, 4      # a wall is blocked and drawn raised
WALLS = np.zeros((256, 256), bool)

# Picture axis numbers -> picture pixels, read off the printed scale: (tile, pixel) knots.
MAPS = {
    "watercity1": dict(
        image="high level idea.png.png",
        x_knots=[(0, 31.7), (100, 284.0), (240, 611.0), (255, 636.0)],
        y_knots=[(0, 558.0), (100, 339.5), (230, 23.5), (240, 0.0)],     # the picture is cut at about tile 240
        beige_clusters=2, floor_extra=lambda lbl, xx, yy: (lbl == "brown") & (xx > 400) & (yy < 320),
    ),
    "watercity2": dict(
        image="high level idea.png",
        x_knots=[(0, 32.7), (100, 253.7), (240, 561.7), (255, 591.0)],
        y_knots=[(0, 576.0), (10, 555.0), (100, 360.0), (255, 33.5)],
    ),
}


def tile_to_px(knots, t):
    ts, ps = zip(*knots)
    return np.interp(t, ts, ps)


def thick_line(mask, points, width):
    """Marks a path (tile coordinates) on the mask."""
    yy, xx = np.mgrid[0:256, 0:256]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0
        length2 = dx * dx + dy * dy or 1
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / length2, 0, 1)
        d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
        mask |= d <= width / 2


def ellipse(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:256, 0:256]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def read_picture(cfg):
    img = np.array(Image.open(os.path.join(ROOT, "maps", NAME, cfg["image"])).convert("RGB")).astype(float)
    smooth = np.stack([ndi.gaussian_filter(img[..., i], 1.5) for i in range(3)], -1)
    km = KMeans(10, n_init=3, random_state=1).fit(smooth.reshape(-1, 3))
    lbl = km.labels_.reshape(img.shape[:2])
    centres = km.cluster_centers_
    # sand: the two lightest warm clusters; brown: the dark red-brown one (the volcano floor)
    warm = [i for i, c in enumerate(centres) if c[0] > c[2] + 12 and c[0] > 150]
    brown = [i for i, c in enumerate(centres) if c[0] > c[2] + 8 and c[0] < 110]
    return img, lbl, warm, brown


def pixels_to_tiles(m, cfg):
    ys, xs = np.mgrid[0:256, 0:256]
    px = tile_to_px(cfg["x_knots"], xs + 0.5)
    py = tile_to_px(cfg["y_knots"], ys + 0.5)
    out = np.zeros((256, 256), bool)
    h, w = m.shape
    ok = (px >= 0) & (px < w) & (py >= 0) & (py < h)
    out[ok] = m[py[ok].astype(int), px[ok].astype(int)]
    return out


CITY_CENTRE = (44.0, 43.0)       # the middle of Poseidonia's wall, in tiles
CITY_SCALE = (1.25, 1.0)         # the old round city (radius 28 m) is stretched to the oval of the picture


def city_layout():
    """The buildings of the old city, moved onto WaterCity1's grid. Also written to city_layout.json for the level."""
    import json
    with open(os.path.join(ROOT, "maps", "watercity1", "city_layout_old.json"), encoding="utf-8") as f:
        old = json.load(f)
    out = []
    for it in old["items"]:
        ox, oy, ex, ey = old["bounds"][it["mesh"]]
        out.append({"mesh": it["mesh"], "x": CITY_CENTRE[0] + it["x"] * CITY_SCALE[0] / 100,
                    "y": CITY_CENTRE[1] + it["y"] * CITY_SCALE[1] / 100, "yaw": it["yaw"], "scale": it["scale"],
                    "half": [ex * it["scale"] / 100, ey * it["scale"] / 100]})
    with open(os.path.join(ROOT, "maps", "watercity1", "city_layout.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return out


def footprint(item):
    """The tiles under one prop (tile centres on whole numbers, so a prop at 44.0 covers the middle of tile 44)."""
    yy, xx = np.mgrid[0:256, 0:256]
    a = math.radians(item["yaw"])
    dx, dy = xx - item["x"], yy - item["y"]
    u = dx * math.cos(a) + dy * math.sin(a)
    v = -dx * math.sin(a) + dy * math.cos(a)
    return (np.abs(u) <= item["half"][0] + 0.4) & (np.abs(v) <= item["half"][1] + 0.4)


def build_watercity1(cfg):
    img, lbl, warm, brown = read_picture(cfg)
    h, w = lbl.shape
    yy, xx = np.mgrid[0:h, 0:w]
    sand = np.isin(lbl, warm)
    red = (img[..., 0] > 150) & (img[..., 1] < 80) & (img[..., 2] < 80)
    floor = np.isin(lbl, brown) & (xx > 400) & (yy < 320)
    base = sand | ndi.binary_dilation(red, iterations=5) | floor
    base = ndi.binary_closing(base, iterations=3)
    comp, n = ndi.label(base)
    sizes = ndi.sum(base, comp, range(1, n + 1))
    base = np.isin(comp, [i + 1 for i, s in enumerate(sizes) if s > 250])
    base = ndi.binary_opening(ndi.binary_dilation(base, iterations=5), iterations=2)
    walk = pixels_to_tiles(base, cfg)
    walk[241:, :] = False                      # the picture ends at about tile 240

    # Roads the colours missed (tile coordinates): the way up from the Hippokampos Grove to the Gorgon Depths.
    thick_line(walk, [(214, 108), (222, 124), (231, 139), (234, 152)], 6)

    # Links the colours missed between pieces that belong together on the picture.
    thick_line(walk, [(84, 133), (78, 141), (73, 150)], 5)          # the crossing to the Triton Corridors
    walk |= ellipse(62, 96, 38, 12)                                  # Shallow Reefs seabed with its mobs
    thick_line(walk, [(46, 112), (46, 100)], 6)                      # the west ladder down to the reefs
    walk |= ellipse(96, 55, 9, 14)                                   # Nereid Nymphs
    thick_line(walk, [(77, 44), (90, 52)], 5)

    # Poseidonia: the dome is the safe zone; inside it the city wall is blocked except two gates.
    dome = ellipse(43, 48, 40, 36)
    wall_o, wall_i = ellipse(44, 43, 34, 28), ellipse(44, 43, 31, 25)
    ring = wall_o & ~wall_i
    walk |= dome
    walk &= ~ring
    gates = np.zeros((256, 256), bool)
    for t_deg, out_to in ((215, (9, 15)), (50, (70, 79))):
        t = math.radians(t_deg)
        gate = (44 + 32.5 * math.cos(t), 43 + 26.5 * math.sin(t))
        inner = (44 + 28 * math.cos(t), 43 + 22 * math.sin(t))
        thick_line(gates, [inner, gate, out_to], 6)
    walk |= gates
    WALLS[:] = ring & ~gates
    layout = city_layout()
    for item in layout:                                   # houses, stalls, lamps, townsfolk are solid
        walk &= ~footprint(item)
    walk |= ellipse(9, 14, 6, 6)            # the Lorencia warp
    walk |= ellipse(226, 232, 5, 5) & False  # the Deep Abyss warp is out of reach until its road exists

    # Keep what a hero can reach from the city.
    comp, n = ndi.label(walk)
    start = comp[46, 43]  # the fountain square
    reach = comp == start
    lost = n - 1
    safe = dome & reach
    return reach, safe, lost


def build_watercity2(cfg):
    """Map 2: bosses and golden monsters. Platforms and glowing roads are the light teal of the picture."""
    img = np.array(Image.open(os.path.join(ROOT, "maps", NAME, cfg["image"])).convert("RGB")).astype(float)
    smooth = np.stack([ndi.gaussian_filter(img[..., i], 1.5) for i in range(3)], -1)
    km = KMeans(8, n_init=3, random_state=1).fit(smooth.reshape(-1, 3))
    lbl = km.labels_.reshape(img.shape[:2])
    light = [i for i, c in enumerate(km.cluster_centers_) if c.mean() > 85]
    h, w = lbl.shape
    yy, xx = np.mgrid[0:h, 0:w]
    inside = (xx > 36) & (xx < 590) & (yy > 40) & (yy < 575)          # the grid frame, not the paper
    base = np.isin(lbl, light) & inside
    base = ndi.binary_opening(base, iterations=2)
    base = ndi.binary_closing(base, iterations=2)
    comp, n = ndi.label(base)
    sizes = ndi.sum(base, comp, range(1, n + 1))
    base = np.isin(comp, [i + 1 for i, s in enumerate(sizes) if s > 400])
    walk = pixels_to_tiles(base, cfg)
    walk[205:, :64] = False                                           # the paper corner with the compass
    walk |= ellipse(20, 17, 7, 7)                                     # the warp from Poseidonia
    comp, n = ndi.label(walk)
    reach = comp == comp[17, 20]
    return reach, np.zeros_like(reach), n - 1


NAME = sys.argv[1] if len(sys.argv) > 1 else "watercity1"


def main():
    cfg = MAPS[NAME]
    walk, safe, lost = {"watercity1": build_watercity1, "watercity2": build_watercity2}[NAME](cfg)
    att = np.where(walk, 0, BLOCKED).astype(np.uint8)
    att[safe] |= SAFE
    att[WALLS] |= WALL
    out_dir = os.path.join(ROOT, "maps", NAME)
    # row 0 is the south edge, as on the picture's scale
    att.tofile(os.path.join(out_dir, "walkmap.bin"))
    pic = np.zeros((256, 256, 3), np.uint8)
    pic[att & BLOCKED > 0] = (20, 30, 50)
    pic[att == 0] = (210, 200, 150)
    pic[(att & SAFE) > 0] = (90, 190, 120)
    Image.fromarray(pic[::-1]).resize((768, 768), Image.NEAREST).save(os.path.join(out_dir, "walkmap_preview.png"))
    print(f"{NAME}: {int((att & BLOCKED == 0).sum())} walkable tiles, {int(((att & SAFE) > 0).sum())} in the safe zone, "
          f"{lost} unreachable pieces dropped")


if __name__ == "__main__":
    main()
