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
    "landcity": dict(
        image="high level idea.png.png",
        x_knots=[(0, 38.0), (255, 645.0)],
        y_knots=[(0, 612.5), (100, 380.0), (200, 147.5), (240, 54.5), (255, 19.5)],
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


# picture pixels: along the colonnade, round the temple, the back edge, then the cliff edge
SCYLLA_ISLAND = [(49, 195), (60, 187), (81, 180), (91, 194), (132, 177), (134, 160), (140, 162), (170, 176), (190, 185), (215, 200), (214, 215),
                 (193, 228), (217, 240), (190, 246), (170, 240), (130, 240), (89, 235), (50, 211)]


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
    # the island in the corner by the compass: the light paper there reads as ground, so it is drawn along its outline (its temple is blocked)
    base[(xx < 217) & (yy < 230)] = False
    from PIL import ImageDraw
    corner = Image.new("L", (w, h))
    ImageDraw.Draw(corner).polygon(SCYLLA_ISLAND, fill=255)
    base |= np.array(corner) > 0
    walk = pixels_to_tiles(base, cfg)
    walk |= ellipse(20, 17, 7, 7)                                     # the warp from Poseidonia
    comp, n = ndi.label(walk)
    reach = comp == comp[17, 20]
    return reach, np.zeros_like(reach), n - 1


# ---- LandCity (map 1) --------------------------------------------------------------------------------------
# The picture is read on a 768 x 768 grid (3 px per tile, north up). The regions below are drawn in those pixels
# (see land_px), the river and the lava are read from the picture's colours. A rough base to refine.
LAND_SPAWN = (209, 54)           # the plaza of Land City, next to the welcome fountain; also in WalkMaps.java
CITY_DX, CITY_DY = 240, 195      # picture pixels from the middle of the map to the south-east corner, where the city stands


def in_corner(points):
    """City things are drawn where the city used to be (the middle) and moved to the corner by this."""
    return [(x + CITY_DX, y + CITY_DY) for x, y in points]
LAND_DOMS = ("walk", "blocked")


def land_px(points):
    return [(x / 3.0, (768 - y) / 3.0) for x, y in points]


def poly(points):
    """A mask of a polygon given in picture pixels of the 768 grid."""
    from PIL import ImageDraw
    pic = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(pic).polygon([(x, y) for x, y in land_px(points)], fill=255)
    return np.array(pic) > 0


def land_line(mask, points, width):
    thick_line(mask, land_px(points), width)


def land_disc(cx, cy, r):
    x, y = land_px([(cx, cy)])[0]
    return ellipse(x, y, r, r)


# The shallow lake in the middle of Land City's map (tile centre and radii): walkable, attribute bit 16.
LAKE_AT = (128, 116, 22, 16)


def build_landcity(cfg):
    global LAND_FIELDS
    img = np.array(Image.open(os.path.join(ROOT, "maps", NAME, cfg["image"])).convert("RGB")).astype(float)
    ys, xs = np.mgrid[0:256, 0:256]
    px = tile_to_px(cfg["x_knots"], xs + 0.5)
    py = tile_to_px(cfg["y_knots"], ys + 0.5)
    tile = img[py.astype(int), px.astype(int)]
    water = np.zeros((256, 256), bool)
    lava = np.zeros((256, 256), bool)
    # the river and the lava, drawn along the picture (picture pixels of the 768 grid)
    land_line(water, [(545, 355), (550, 420), (540, 470), (510, 505), (485, 535), (465, 578)], 5)     # west of the city
    land_line(water, [(180, 478), (215, 520), (255, 560), (330, 575), (400, 575), (465, 578)], 5)
    land_line(water, [(465, 578), (462, 640), (462, 748)], 5)
    land_line(lava, [(655, 135), (640, 175), (610, 225), (600, 260), (570, 290), (548, 330), (545, 360)], 4)
    walk = np.zeros((256, 256), bool)
    # regions of ground a hero can stand on (picture pixels of the 768 grid)
    walk |= poly([(15, 325), (130, 318), (250, 300), (250, 520), (180, 540), (60, 522), (15, 500)])               # Steppes of Helios
    walk |= poly([(45, 170), (240, 165), (262, 250), (242, 292), (60, 288), (35, 230)])                         # Cyclopean Mountains plateau
    walk |= poly([(275, 110), (465, 105), (482, 190), (466, 255), (400, 292), (330, 292), (275, 250)])          # Titan Peaks
    walk |= poly([(520, 150), (720, 140), (752, 230), (742, 345), (640, 352), (555, 358), (520, 300)])          # Mount Volcanus
    walk |= poly([(555, 340), (700, 336), (757, 380), (757, 700), (610, 748), (548, 742), (542, 600)])          # Harpy Cliffs
    walk |= poly([(250, 292), (522, 292), (548, 360), (548, 562), (250, 562)])                                  # the green around the city
    walk |= poly([(250, 555), (548, 555), (548, 748), (250, 748)])                                              # Dryad Woodlands
    walk |= poly([(20, 525), (252, 525), (252, 748), (20, 748)])                                                # Minotaur Labyrinth
    # roads between the regions
    for line in ([(232, 330), (236, 285), (214, 250)],                  # up to the Cyclopean plateau
                 [(385, 310), (385, 280), (372, 200)],                  # north gate to the Titan Peaks
                 [(500, 335), (530, 330), (545, 300), (540, 235)],      # volcano road
                 [(715, 345), (715, 300), (700, 250)],                  # the east side of the volcano
                 [(250, 560), (265, 575), (252, 590)]):
        land_line(walk, line, 6)

    # the river and the lava, with crossings (bridges) where the picture has them
    block = water | lava
    walk &= ~block
    for line in ([(520, 432), (578, 432)],                               # east road bridge
                 [(455, 493), (522, 535)],                               # south-east bridge
                 [(435, 627), (500, 627)],                               # the bridge to the city's west gate
                 [(195, 548), (250, 515)],                               # west bridge
                 [(385, 548), (385, 610)],                               # the road south of the middle
                 [(300, 548), (300, 610)]):
        land_line(walk, line, 5)

    # rock outcrops on the Harpy Cliffs and the Volcano
    # (the seven that stood where the city is now are in the middle of the map)
    for cx, cy, rx, ry in ((620, 395, 22, 9), (730, 432, 16, 14), (737, 482, 14, 12), (352, 313, 12, 14), (328, 417, 14, 12),
                           (508, 365, 10, 12), (450, 405, 13, 10), (400, 475, 16, 10), (340, 495, 10, 16), (460, 505, 14, 10),
                           (640, 205, 12, 10), (700, 300, 10, 10)):
        x, y = land_px([(cx, cy)])[0]
        walk &= ~ellipse(x, y, rx / 3.0 * 1.3, ry / 3.0 * 1.3)

    walk |= ellipse(*LAKE_AT)          # no rocks in the lake: one wades everywhere in it

    # the Minotaur Labyrinth: an outer wall with two ways in, and bars inside with gaps
    lab = poly([(20, 525), (252, 525), (252, 748), (20, 748)])
    ring = lab & ~ndi.binary_erosion(lab, iterations=4)
    walls = ring.copy()
    for a, bpt in (((60, 580), (210, 580)), ((60, 640), (160, 640)), ((100, 700), (240, 700)), ((140, 580), (140, 620)), ((100, 640), (100, 690))):
        land_line(walls, [a, bpt], 4)
    gaps = np.zeros((256, 256), bool)
    for a in ((252, 560), (252, 620), (130, 525), (120, 580), (80, 640), (190, 700), (140, 600), (100, 665)):
        gaps |= land_disc(a[0], a[1], 7)
    walls &= ~gaps
    walk &= ~walls

    # Land City: an octagon wall, four gates, safe inside
    oct_px = [(310, 305), (445, 305), (515, 375), (515, 490), (445, 552), (310, 552), (250, 490), (250, 375)]
    outer = poly(in_corner(oct_px))
    inner = ndi.binary_erosion(outer, iterations=3)
    ring = outer & ~inner
    gates = np.zeros((256, 256), bool)
    for a, bpt in (((378, 296), (378, 330)), ((237, 432), (272, 432))):   # north and west: the other two would face the map's edge
        a, bpt = in_corner([a, bpt])
        land_line(gates, [a, bpt], 7)
    walk |= outer
    walk &= ~(ring & ~gates)
    WALLS[:] = ring & ~gates
    layout = land_layout()
    for item in layout:
        walk &= ~footprint(item)
    walk &= ~(ellipse(*land_px(in_corner([(380, 398)]))[0], 4.2, 4.2))        # the fountain
    safe = inner & walk | (ring & gates)

    comp, n = ndi.label(walk)
    reach = comp == comp[LAND_SPAWN[1], LAND_SPAWN[0]]
    LAND_FIELDS = (water | lava) & ~reach
    return reach, safe & reach, n - 1


def land_layout():
    """The buildings of Land City on the grid (written to city_layout.json for the level builder): picture pixels of the 768 grid."""
    import json
    spec = [("house", 315, 357, 20, 17, 0), ("hall", 452, 365, 20, 17, 0), ("house", 290, 402, 10, 9, 0), ("house", 480, 402, 10, 9, 0),
            ("house", 290, 458, 11, 10, 0), ("house", 315, 488, 12, 10, 0), ("house", 425, 472, 12, 10, 0), ("house", 480, 462, 10, 9, 0),
            ("stall", 350, 465, 9, 8, 0), ("stall", 405, 470, 8, 7, 0), ("house", 345, 325, 10, 8, 0), ("house", 415, 330, 10, 8, 0)]
    out = []
    for mesh, x, y, w, h, yaw in spec:
        tx, ty = land_px(in_corner([(x, y)]))[0]
        out.append({"mesh": mesh, "x": tx, "y": ty, "yaw": yaw, "scale": 1.0, "half": [w / 3.0 * 0.5 * 1.0, h / 3.0 * 0.5 * 1.0]})
    with open(os.path.join(ROOT, "maps", "landcity", "city_layout.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return out


NAME = sys.argv[1] if len(sys.argv) > 1 else "watercity1"


def main():
    cfg = MAPS[NAME]
    walk, safe, lost = {"watercity1": build_watercity1, "watercity2": build_watercity2, "landcity": build_landcity}[NAME](cfg)
    att = np.where(walk, 0, BLOCKED).astype(np.uint8)
    att[safe] |= SAFE
    att[WALLS] |= WALL
    if NAME == "landcity":
        att[LAND_FIELDS] |= 8              # bit 8: low ground (river, lava): the terrain sinks there
        att[ellipse(*LAKE_AT) & walk] |= 16   # bit 16: the shallow lake
        sunken = os.path.join(ROOT, "maps", NAME, "sunken.txt")      # open on the picture, sunk in the built ground
        if os.path.exists(sunken):
            for line in open(sunken):
                x, y = map(int, line.split())
                att[y + 128, x + 128] |= BLOCKED | 8
    out_dir = os.path.join(ROOT, "maps", NAME)
    # row 0 is the south edge, as on the picture's scale
    att.tofile(os.path.join(out_dir, "walkmap.bin"))
    # the client's copy (WalkMap.cpp reads it by level name, so it never tries a step the server refuses)
    level = {"landcity": "LandCity", "watercity1": "WaterCity1", "watercity2": "WaterCity2"}.get(NAME)
    if level:
        client_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps")
        os.makedirs(client_dir, exist_ok=True)
        att.tofile(os.path.join(client_dir, level + ".bin"))
    pic = np.zeros((256, 256, 3), np.uint8)
    pic[att & BLOCKED > 0] = (20, 30, 50)
    pic[att == 0] = (210, 200, 150)
    pic[(att & SAFE) > 0] = (90, 190, 120)
    Image.fromarray(pic[::-1]).resize((768, 768), Image.NEAREST).save(os.path.join(out_dir, "walkmap_preview.png"))
    print(f"{NAME}: {int((att & BLOCKED == 0).sum())} walkable tiles, {int(((att & SAFE) > 0).sum())} in the safe zone, "
          f"{lost} unreachable pieces dropped")


if __name__ == "__main__":
    main()
