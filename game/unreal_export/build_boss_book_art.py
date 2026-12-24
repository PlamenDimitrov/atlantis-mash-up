"""Pictures of the boss book: every monster cut out of its model sheet (blender/mobs/<code>/sheet.png, the angled view) as
game/ui/monsters/<server id>.png, and the round signs of the effects as game/ui/effects/effects.png (8 cells in the order of the
Debuff message: strike, poison, burn, bleed, stun, root, slow, sunder). Reads the ids from the running local server."""
import json, math, os, re, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SIZE = 512

def cut(code, out):
    sheet = Image.open(os.path.join(ROOT, "blender", "mobs", code, "sheet.png")).convert("RGB")
    views = 5 if sheet.width == 2800 else 4
    wide = sheet.width // views
    im = sheet.crop((3 * wide, 0, 4 * wide, sheet.height))
    a = np.asarray(im).astype(int)
    far = np.abs(a - a[2, 2]).max(axis=2)
    # the plain ground: joined to the border, or a hole of exactly its colour (between legs)
    parts, n = ndimage.label(far < 7)
    sizes = ndimage.sum(np.ones_like(parts), parts, range(n + 1))
    edge = set(np.unique(np.concatenate([parts[0], parts[-1], parts[:, 0], parts[:, -1]]))) - {0}
    ground = np.isin(parts, [i for i in range(1, n + 1) if i in edge or sizes[i] > 150])
    solid = ndimage.gaussian_filter((~ndimage.binary_dilation(ground)).astype(float), 0.8)
    pic = Image.fromarray(np.dstack([a.astype("uint8"), (solid * 255).astype("uint8")]), "RGBA")
    pic = pic.crop(pic.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    k = min((SIZE - 16) / pic.width, (SIZE - 16) / pic.height)
    pic = pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS)
    page = Image.new("RGBA", (SIZE, SIZE))
    page.paste(pic, ((SIZE - pic.width) // 2, SIZE - 8 - pic.height))
    page.save(out)

def effects(out):
    S = 512
    looks = [(150, 175, 185), (70, 205, 80), (255, 130, 30), (205, 40, 60), (250, 215, 80), (175, 120, 235), (90, 190, 255), (170, 150, 125)]
    page = Image.new("RGBA", (1024, 128))
    def polar(cx, cy, r, deg): return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))
    def drop(d, cx, cy, r, c):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
        d.polygon([(cx, cy - r * 2.3), polar(cx, cy, r, 205), polar(cx, cy, r, -25)], fill=c)
    for i, c in enumerate(looks):
        im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im); m = S / 2
        d.ellipse((12, 12, S - 12, S - 12), fill=tuple(v // 6 for v in c) + (245,), outline=c + (255,), width=26)
        light = tuple(min(255, v + 70) for v in c)
        if i == 0:
            d.polygon([polar(m, m, 165 if k % 2 == 0 else 70, k * 22.5 - 90) for k in range(16)], fill=c)
        elif i in (1, 3):
            drop(d, m, 300, 82, c); d.ellipse((m - 50, 290, m - 18, 335), fill=light)
            if i == 1: drop(d, 150, 210, 30, light); drop(d, 365, 190, 24, light)
            else: drop(d, 375, 230, 30, c)
        elif i == 2:
            d.polygon([(m, 85), (330, 190), (355, 165), (390, 290), (340, 395), (m, 420), (172, 395), (122, 290), (165, 200), (200, 240)], fill=c)
            d.polygon([(m + 5, 235), (310, 330), (290, 395), (m, 410), (222, 395), (202, 335)], fill=(255, 225, 120))
        elif i == 4:
            for x, y, r in ((m, 215, 105), (150, 340, 58), (362, 340, 58)):
                d.polygon([polar(x, y, r if k % 2 == 0 else r * .45, k * 36 - 90) for k in range(10)], fill=c)
        elif i == 5:
            for x in (165, 256, 347):
                d.line([(x, 410), (x - 26, 330), (x + 26, 250), (x, 170), (x + (m - x) * .35, 110)], fill=c, width=34, joint="curve")
            d.arc((95, 215, 417, 330), 0, 360, fill=light, width=26)
        elif i == 6:
            for k in range(3): d.line([(150, 130 + k * 85), (m, 215 + k * 85), (362, 130 + k * 85)], fill=c if k else light, width=40, joint="curve")
        else:
            d.polygon([(m, 90), (385, 135), (375, 300), (m, 425), (137, 300), (127, 135)], fill=c)
            d.line([(290, 80), (225, 190), (300, 255), (215, 340), (250, 430)], fill=tuple(v // 6 for v in c), width=30, joint="curve")
        page.paste(im.resize((128, 128), Image.LANCZOS), (i * 128, 0))
    page.save(out)

if __name__ == "__main__":
    known = [c for c in os.listdir(os.path.join(ROOT, "blender", "mobs")) if os.path.exists(os.path.join(ROOT, "blender", "mobs", c, "sheet.png"))]
    plain = lambda s: re.sub(r"[^a-z]", "", s.lower()).removeprefix("the") if hasattr(str, "removeprefix") else re.sub(r"^the", "", re.sub(r"[^a-z]", "", s.lower()))
    by = {plain(c): c for c in known}
    for m in json.load(urllib.request.urlopen("http://127.0.0.1:8095/game/api/monsters")):
        code = by.get(plain(m["name"].split(",")[0].split(" (")[0]))
        if not code: print("no sheet for", m["id"], m["name"]); continue
        cut(code, os.path.join(ROOT, "game", "ui", "monsters", "%d.png" % m["id"]))
    effects(os.path.join(ROOT, "game", "ui", "effects", "effects.png"))
