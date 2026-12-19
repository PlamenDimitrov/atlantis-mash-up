"""Ground data of Land City: the texture (the painted picture, cleaned) and the height of every tile.

Run:  python game/unreal_export/build_landground_data.py
Reads game/maps/landcity/walkmap.bin and the picture, writes landcity_ground.png (1024 x 512: left half the ground
seen from above, right half the same darker, for the cliff sides) and landcity_height.npy (256 x 256, metres, [y, x]).
build_landterrain.py (Blender) builds the mesh from them.
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "game", "maps", "landcity")
X_KNOTS = [(0, 38.0), (255, 645.0)]
Y_KNOTS = [(0, 612.5), (100, 380.0), (200, 147.5), (240, 54.5), (255, 19.5)]
SIZE = 512                       # one half of the texture: 2 px per tile


def main():
    att = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256)
    img = np.array(Image.open(os.path.join(DIR, "high level idea.png.png")).convert("RGB")).astype(np.float32)
    # the red mob dots: painted over with the nearest colour that is not red
    red = ndi.binary_dilation((img[..., 0] > 140) & (img[..., 1] < 100) & (img[..., 2] < 100) & (img[..., 0] > img[..., 1] * 1.8), iterations=3)
    idx = ndi.distance_transform_edt(red, return_distances=False, return_indices=True)
    img = img[idx[0], idx[1]]
    # the labels, dots and the compass are thin and bright or dark: a median removes them
    clean = np.stack([ndi.median_filter(img[..., i], size=9) for i in range(3)], -1)
    clean = np.stack([ndi.gaussian_filter(clean[..., i], 1.0) for i in range(3)], -1)
    ts, ps = zip(*Y_KNOTS)
    t = (np.arange(SIZE) + 0.5) / 2.0                                  # tile coordinate of each texture pixel
    px = np.interp(t, [0, 255], [38.0, 645.0])
    py = np.interp(np.clip(t, 0, 255), ts, ps)
    cols = np.clip(px.astype(int), 0, img.shape[1] - 1)
    rows = np.clip(py.astype(int), 0, img.shape[0] - 1)
    top = clean[rows][:, cols]                                         # [y, x]; row 0 = tile row 0 (south)
    top = top.astype(np.uint8)
    # the picture's title banner and paper are not ground: from tile 214 north the rock colour of the rows below goes on
    band = top[2 * 195:2 * 212].astype(np.float32).mean(axis=0)                                       # [x, rgb]
    band = ndi.gaussian_filter1d(band, 16, axis=0) * 0.9
    top[2 * 214:] = band[None, :, :].astype(np.uint8)
    # the round "scroll down" button of the picture, south of the middle: paint it over with woodland from beside it
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    button = ((xx - 2 * 128) ** 2 + (yy - 2 * 7) ** 2) < (2 * 17) ** 2
    shifted = np.roll(top, 2 * 34, axis=1)
    top[button] = shifted[button]
    top[:, :12] = top[:, 12:13]
    top[:, -12:] = top[:, -13:-12]
    top[:8] = top[8:9]
    both = np.concatenate([top, (top * 0.55).astype(np.uint8)], axis=1)       # [y, x]: left top, right darker
    Image.fromarray(both[::-1]).save(os.path.join(DIR, "landcity_ground.png"))   # image row 0 = north (v = 1)

    blocked = (att & 4) != 0
    low = (att & 8) != 0
    wall = (att & 2) != 0
    safe = (att & 1) != 0
    dist = ndi.distance_transform_edt(blocked)
    # offset of each tile from the smooth ground: walkable 0, mountains 3 to 9 m (steps of 2 m), river and lava down, wall up
    off = np.zeros((256, 256), np.float32)
    off[blocked] = 3.0 + 2.0 * (np.minimum(dist, 9) // 3)[blocked]
    off[low] = -2.5
    off[wall] = 3.0
    np.save(os.path.join(DIR, "landcity_off.npy"), off)

    # the smooth ground: it climbs towards the mountains. The volcano is the highest point (5 m), then Titan Peaks (4 m),
    # the Cyclopean plateau (3.5 m) and the Harpy Cliffs (2.5 m). The city and its surroundings stay flat.
    yy, xx = np.mgrid[0:256, 0:256].astype(np.float32)
    smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    north = smooth((yy - 120) / 85.0)
    top = np.interp(xx, [0, 85, 110, 160, 185, 255], [3.0, 3.0, 3.4, 3.4, 3.5, 3.5])
    east = smooth((xx - 150) / 85.0) * 2.5
    field = np.maximum(north * top, east)
    field = ndi.gaussian_filter(field, 5)
    away = ndi.distance_transform_edt(~safe)
    keep = smooth(away / 14.0)                                              # 0 inside the city, 1 fourteen tiles out
    rng = np.random.default_rng(9)
    # hills: wide swells and smaller bumps, strongest away from the city; a dome on the volcano floor
    def noise(sigma, amp):
        n = ndi.gaussian_filter(rng.normal(size=(256, 256)), sigma)
        return n / np.abs(n).max() * amp
    dome = 1.5 * np.exp(-(((xx - 212) / 42.0) ** 2 + ((yy - 182) / 36.0) ** 2))
    hills = (noise(9, 1.0) + noise(5, 0.45) + dome) * smooth(away / 22.0)
    field = (field + hills) * keep
    field = np.clip(field, 0, 5.0)
    lattice = field[np.minimum(np.arange(65) * 4, 255)][:, np.minimum(np.arange(65) * 4, 255)]     # every 4 tiles, [v, u]
    import json
    with open(os.path.join(DIR, "landcity_base.json"), "w", encoding="utf-8") as f:
        json.dump(np.round(lattice, 2).tolist(), f)
    steepest = max(np.abs(np.diff(lattice, axis=0)).max(), np.abs(np.diff(lattice, axis=1)).max()) / 4.0

    # trees: where the picture is dark green and a hero can walk (decoration, no collision)
    ty = np.interp((np.arange(256) + 0.5), ts, ps)
    tx = np.interp(np.arange(256) + 0.5, [0, 255], [38.0, 645.0])
    cl = clean[np.clip(ty.astype(int), 0, img.shape[0] - 1)][:, np.clip(tx.astype(int), 0, img.shape[1] - 1)]
    r, g, b = cl[..., 0], cl[..., 1], cl[..., 2]
    forest = (g > r + 6) & (g > b + 22) & (g < 140) & ((att & 4) == 0) & ((att & 1) == 0)
    trees = []
    rng2 = np.random.default_rng(11)
    for y in range(2, 254, 3):
        for x in range(2, 254, 3):
            if forest[y, x] and rng2.random() < 0.8:
                trees.append([round(x + float(rng2.uniform(-1.2, 1.2)), 2), round(y + float(rng2.uniform(-1.2, 1.2)), 2), round(float(rng2.uniform(0.8, 1.5)), 2)])
    with open(os.path.join(DIR, "landcity_decor.json"), "w", encoding="utf-8") as f:
        json.dump({"trees": trees}, f)
    # a grain that tiles: it gives the ground fine detail at any distance (the picture itself has 2 pixels per tile)
    g = np.random.default_rng(5)
    def octave(sigma):
        n = ndi.gaussian_filter(g.normal(size=(256, 256)), sigma, mode="wrap")
        return n / np.abs(n).max()
    grain = 0.5 + 0.28 * octave(1.2) + 0.22 * octave(4.0)
    Image.fromarray((np.clip(grain, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DIR, "landcity_detail.png"))
    print("ground data written;", len(trees), "trees; highest ground %.1f m, steepest slope %.2f m per m" % (lattice.max(), steepest))


if __name__ == "__main__":
    main()
