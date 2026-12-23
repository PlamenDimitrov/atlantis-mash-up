"""The upgrade stones, cut out of the user's picture "game/inspiring images/items/weapon armor upgrade stones.png".
Run: python game/unreal_export/cut_upgrade_stones.py
Writes game/ui/upgrades/upgrade_stone_*.png (bag, then upload_item_images.py) and stone_drops.png (on the ground, then
import_stone_drops.py): four tiles of 256: weapon, armor, beam and ring (white, tinted in the game), sparkle."""
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SHEET = Image.open(os.path.join(ROOT, "inspiring images", "items", "weapon armor upgrade stones.png")).convert("RGB")
OUT = os.path.join(ROOT, "ui", "upgrades")
BAG = 690 / 208      # the outlines below were traced on crops this much larger
GROUND = 690 / 220
WEAPON = [(612, 64), (575, 270), (390, 466), (345, 474), (365, 490), (413, 483), (397, 527), (350, 553), (310, 547), (298, 512), (262, 490), (240, 493), (207, 547), (182, 582), (180, 621), (83, 630), (78, 585), (86, 533), (140, 526), (163, 488), (196, 456), (201, 412), (185, 400), (148, 392), (152, 350), (178, 308), (201, 288), (210, 330), (226, 366), (233, 318), (300, 268), (410, 128)]
ARMOR = [(345, 60), (467, 128), (592, 176), (588, 292), (543, 440), (538, 490), (512, 518), (345, 640), (198, 522), (148, 482), (146, 438), (116, 302), (98, 292), (98, 178), (223, 128)]
WEAPON_G = [(577, 93), (547, 238), (376, 353), (347, 349), (390, 366), (379, 397), (346, 414), (308, 415), (295, 387), (265, 370), (240, 377), (206, 407), (180, 432), (174, 467), (91, 467), (89, 440), (102, 389), (140, 384), (174, 361), (204, 335), (211, 311), (200, 306), (166, 296), (171, 262), (191, 234), (213, 220), (221, 250), (238, 270), (241, 244), (290, 211), (400, 139), (415, 121)]
ARMOR_G = [(251, 87), (350, 103), (471, 107), (483, 125), (513, 199), (577, 267), (574, 301), (511, 354), (492, 357), (380, 400), (371, 446), (318, 442), (150, 456), (117, 441), (107, 300), (110, 249), (150, 242), (204, 160), (201, 145)]


def shape(points, scale, size):
    big = Image.new("L", (size[0] * 8, size[1] * 8))
    ImageDraw.Draw(big).polygon([(x / scale * 8, y / scale * 8) for x, y in points], fill=255)
    return np.asarray(big.resize(size, Image.LANCZOS), float) / 255


def bag(left, points, name):
    crop = SHEET.crop((left, 165, left + 208, 371))
    c = np.asarray(crop, float) / 255
    solid = shape(points, BAG, crop.size)
    dark = np.array([30, 40, 52]) / 255                       # the slot behind it; what is lighter outside is the glow
    glow = np.clip(((c - dark) / (1 - dark)).max(2) * 1.6 - .04, 0, 1)
    glow = gaussian_filter(glow, .8) * np.clip(1 - distance_transform_edt(solid < .5) / 22, 0, 1)
    glow[:6] = glow[-6:] = glow[:, :6] = glow[:, -6:] = 0      # the slot's frame
    light = np.clip((c - dark * (1 - glow[..., None])) / np.maximum(glow[..., None], .05), 0, 1)
    a = np.maximum(solid, glow)
    rgb = c * solid[..., None] + light * (1 - solid[..., None])
    im = Image.fromarray((np.dstack([rgb, a]) * 255).astype("uint8"), "RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox())
    side = max(im.size) + 6
    square = Image.new("RGBA", (side, side))
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    square.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def ground(left, points):
    crop = SHEET.crop((left, 522, left + 220, 690))
    a = shape(points, GROUND, crop.size)
    im = Image.fromarray(np.dstack([np.asarray(crop), (a * 255).astype("uint8")]), "RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    k = 244 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    tile = Image.new("RGBA", (256, 256))
    tile.paste(im, ((256 - im.width) // 2, (256 - im.height) // 2))
    return tile


def white(a):
    a = (np.clip(a, 0, 1) * 255).astype("uint8")
    return Image.fromarray(np.dstack([np.full_like(a, 255)] * 3 + [a]), "RGBA")


y, x = np.mgrid[0:256, 0:256] + .5
x, up = (x - 128) / 128, (208 - y) / 208                       # the ring lies round (128, 208)
r = np.hypot(x / .92, (y - 208) / 44)
ring = np.exp(-((r - .94) / .045) ** 2) * .9 + np.clip(1 - r, 0, 1) * .45
fade = np.clip(up, 0, 1) ** .3 * np.clip(1 - up, 0, 1) ** 1.1
beam = (np.exp(-(x / .05) ** 2) * .85 + np.exp(-(x / .30) ** 2) * .38 + np.exp(-((np.abs(x) - .5) / .03) ** 2) * .22) * fade * 1.25
sx, sy = (np.mgrid[0:256, 0:256][::-1] + .5 - 128) / 128
star = np.exp(-np.hypot(sx, sy) * 9) + np.exp(-np.abs(sx) * 34) * np.clip(1 - np.abs(sy), 0, 1) ** 2 + np.exp(-np.abs(sy) * 34) * np.clip(1 - np.abs(sx), 0, 1) ** 2
star *= np.clip(1 - np.maximum(abs(sx), abs(sy)), 0, 1) ** .3

os.makedirs(OUT, exist_ok=True)
bag(232, WEAPON, "upgrade_stone_weapon")
bag(904, ARMOR, "upgrade_stone_armor")
sheet = Image.new("RGBA", (1024, 256))
for i, tile in enumerate((ground(230, WEAPON_G), ground(902, ARMOR_G), white(ring + beam), white(star))):
    sheet.paste(tile, (i * 256, 0))
sheet.save(os.path.join(OUT, "stone_drops.png"))
