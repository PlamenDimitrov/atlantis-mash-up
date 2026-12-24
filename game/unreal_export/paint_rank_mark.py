"""Paints the leaderboard's sign (a cup in the style of the arena's) into game/ui/map-marks/rank.png. Then: import_map_marks.py."""
import os

from PIL import Image, ImageDraw

K = 4                                                  # painted larger, then shrunk
NAVY, AQUA, PALE, WHITE = (13, 34, 64, 255), (110, 205, 236, 255), (190, 224, 255, 255), (247, 250, 255, 255)
image = Image.new("RGBA", (256 * K, 256 * K))
d = ImageDraw.Draw(image)


def box(*v):
    return [x * K for x in v]


def shape(points, fill):
    p = [(x * K, y * K) for x, y in points]
    d.line(p + p[:2], fill=NAVY, width=16 * K, joint="curve")
    d.polygon(p, fill=fill)


for x in (28, 156):                                    # the handles
    d.ellipse(box(x, 52, x + 72, 128), outline=NAVY, width=26 * K)
    d.ellipse(box(x + 7, 59, x + 65, 121), outline=AQUA, width=12 * K)
shape([(114, 150), (142, 150), (146, 196), (110, 196)], AQUA)
shape([(82, 196), (174, 196), (184, 226), (72, 226)], AQUA)
cup = [(64, 34), (192, 34), (188, 88), (172, 128), (146, 152), (110, 152), (84, 128), (68, 88)]
shape(cup, WHITE)
d.polygon([(x * K, y * K) for x, y in [(64, 34), (100, 34), (104, 96), (122, 152), (110, 152), (84, 128), (68, 88)]], fill=PALE)
star = [(128, 54), (136, 76), (159, 77), (141, 91), (147, 113), (128, 100), (109, 113), (115, 91), (97, 77), (120, 76)]
d.polygon([(x * K, y * K) for x, y in star], fill=NAVY)
image.resize((256, 256), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ui", "map-marks", "rank.png"))
