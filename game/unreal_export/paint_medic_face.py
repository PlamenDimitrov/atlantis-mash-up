"""Paints the Medic's head texture (needs Pillow): python game/unreal_export/paint_medic_face.py

Left half: the face, projected from the front (x -80..80 mm, z 1545..1721 mm). Right half: flat colour swatches for
everything else on the head and the earmuffs. build_medic_female_head_hq.py reads SWATCHES and the face box from here.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "game/characters/medic/gear/medic_female_face.png"
FACE_X, FACE_Z = (-80.0, 80.0), (1545.0, 1721.0)
SKIN = (232, 182, 148)          # the body's skin in the gear palette
SWATCHES = dict(skin=SKIN, hair=(92, 50, 32), hair_light=(128, 74, 44), hair_dark=(62, 32, 22), gold=(212, 160, 66),
                teal=(34, 128, 104), teal_dark=(20, 82, 70), white=(244, 242, 232), cross=(24, 150, 90),
                leather=(120, 72, 42), pad=(236, 222, 196), shadow=(204, 150, 122))


def swatch_uv(name):
    """Blender UV (origin bottom left) of the middle of a swatch in the 1024 x 512 texture."""
    i = list(SWATCHES).index(name)
    column, row = i % 4, i // 4
    return ((512 + column * 128 + 64) / 1024, 1 - (row * 128 + 64) / 512)


def face_uv(x, z):
    u = (x - FACE_X[0]) / (FACE_X[1] - FACE_X[0])
    v = (z - FACE_Z[0]) / (FACE_Z[1] - FACE_Z[0])
    return (min(max(u, 0.002), 0.998) * 0.5, min(max(v, 0.002), 0.998))


def main():
    from PIL import Image, ImageDraw, ImageFilter
    S = 2048                                   # the face is painted four times larger, then scaled down

    def px(x, z):
        return ((x - FACE_X[0]) / (FACE_X[1] - FACE_X[0]) * S, (FACE_Z[1] - z) / (FACE_Z[1] - FACE_Z[0]) * S)

    face = Image.new("RGBA", (S, S), SKIN + (255,))

    def soft(points, colour, alpha, blur):
        layer = Image.new("RGBA", (S, S), colour + (0,))
        ImageDraw.Draw(layer).polygon([px(*p) for p in points], fill=colour + (alpha,))
        face.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))

    def fill(points, colour):
        ImageDraw.Draw(face).polygon([px(*p) for p in points], fill=colour + (255,))

    def line(points, colour, widths):
        draw = ImageDraw.Draw(face)
        for (a, wa), (b, wb) in zip(zip(points, widths), zip(points[1:], widths[1:])):
            for k in range(25):
                t = k / 24
                x, y = px(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                r = (wa + (wb - wa) * t) * S / 320
                draw.ellipse((x - r, y - r, x + r, y + r), fill=colour + (255,))

    def curve(p0, p1, p2, n=12):
        return [tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t * t * p2[i] for i in (0, 1))
                for t in (k / n for k in range(n + 1))]

    def oval(cx, cz, rx, rz, n=40):
        return [(cx + rx * math.cos(math.tau * i / n), cz + rz * math.sin(math.tau * i / n)) for i in range(n)]

    for s in (-1, 1):
        soft(oval(s * 43, 1611, 17, 11), (240, 120, 116), 85, 38)                 # blush
        soft(oval(s * 30, 1654, 20, 8), (178, 108, 100), 80, 24)                  # eye shadow

        # the eye: almond, the outer corner a little higher
        inner, outer = (s * 14, 1641.5), (s * 47, 1645.5)
        top = curve(inner, (s * 27, 1658), outer)
        bottom = curve(outer, (s * 32, 1632), inner)
        fill(top + bottom, (250, 247, 244))
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).polygon([px(*p) for p in top + bottom], fill=255)
        eye = face.copy()
        draw = ImageDraw.Draw(eye)
        cx, cz = s * 30, 1644.5
        for r, colour in ((9.6, (32, 60, 46)), (8.6, (52, 112, 80)), (6.8, (74, 148, 100)), (4.2, (18, 24, 20))):
            a, b = px(cx - r, cz + r), px(cx + r, cz - r)
            draw.ellipse((a[0], a[1], b[0], b[1]), fill=colour + (255,))
        for dx, dz, r in ((-3.2, 3.6, 2.6), (3.0, -3.0, 1.2)):
            a, b = px(cx + dx - r, cz + dz + r), px(cx + dx + r, cz + dz - r)
            draw.ellipse((a[0], a[1], b[0], b[1]), fill=(255, 255, 255, 255))
        face.paste(eye, (0, 0), mask)

        line(top, (48, 24, 20), [0.7 + 1.0 * i / 12 for i in range(13)])          # upper lashes, heavier outwards
        line([outer, (s * 52, 1650.5)], (48, 24, 20), [1.5, 0.25])                # the flick
        line([(s * 41, 1649), (s * 46.5, 1654)], (48, 24, 20), [0.8, 0.2])
        line(bottom[:6], (120, 70, 58), [0.6, 0.55, 0.45, 0.35, 0.3, 0.2])
        line(curve((s * 18, 1652), (s * 31, 1661), (s * 45, 1654)), (186, 124, 106), [0.45] * 13)   # lid crease
        line(curve((s * 13, 1663), (s * 30, 1675), (s * 51, 1664)), (88, 50, 34),                   # brow
             [1.7 - 1.45 * (i / 12) ** 1.5 for i in range(13)])

    # nose: only a soft shadow each side and two small nostrils
    for s in (-1, 1):
        soft(oval(s * 8.5, 1627, 3.5, 17), (196, 126, 104), 62, 18)
        soft(oval(s * 4.6, 1612.5, 2.8, 1.5), (160, 82, 70), 170, 5)
    soft(oval(0, 1619, 3.5, 4), (255, 232, 214), 120, 14)

    # lips
    upper = [(-18, 1592.5), (-9, 1597), (-3.5, 1599.2), (0, 1597.6), (3.5, 1599.2), (9, 1597), (18, 1592.5),
             (8, 1591.6), (0, 1591), (-8, 1591.6)]
    lower = [(-18, 1592.5), (-8, 1591.6), (0, 1591), (8, 1591.6), (18, 1592.5), (11, 1585), (4, 1582.4),
             (-4, 1582.4), (-11, 1585)]
    fill(upper, (190, 80, 88))
    fill(lower, (214, 102, 108))
    soft(oval(0, 1586.5, 7, 2.4), (255, 196, 190), 190, 8)
    line([(-19.5, 1593.4), (-9, 1591.6), (0, 1591.1), (9, 1591.6), (19.5, 1593.4)], (128, 48, 58),
         [0.2, 0.55, 0.5, 0.55, 0.2])
    soft(oval(0, 1578, 12, 3), (190, 120, 100), 70, 16)

    atlas = Image.new("RGB", (1024, 512), SKIN)
    atlas.paste(face.convert("RGB").resize((512, 512), Image.LANCZOS), (0, 0))
    draw = ImageDraw.Draw(atlas)
    for i, colour in enumerate(SWATCHES.values()):
        x, y = 512 + i % 4 * 128, i // 4 * 128
        draw.rectangle((x, y, x + 127, y + 127), fill=colour)
    atlas.save(OUT)
    print("painted", OUT)


if __name__ == "__main__":
    main()
