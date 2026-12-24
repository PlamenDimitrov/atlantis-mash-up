"""The big map's picture of the arena in the sky: python game/unreal_export/paint_sky_arena.py  (after build_sky_arena.py).
Renders the real level with paint_maps.py's camera over painted storm clouds. Writes game/ui/maps/SkyArena.png and its numbers for MiniMap.cpp."""
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import paint_maps as P

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(P.GAME, "maps", "skyarena")
P.CITIES["skyarena"] = {"liquid": (-1, "7fb4ff", 0), "edge": "8e94a8"}
walk = np.fromfile(os.path.join(DIR, "walkmap.bin"), np.uint8).reshape(256, 256) == 0
ys, xs = np.where(walk)
P.PX, P.U0 = 13.6, P.W / 2 - 13.6 * ((ys - xs).min() + (ys - xs).max()) / 2 / 2 ** .5
P.V0 = 720 + 13.6 * P.FLAT * ((xs + ys - 256).min() + (xs + ys - 256).max()) / 2 / 2 ** .5
with open(os.path.join(HERE, "..", "..", "unreal", "AtlantisMashUp", "Content", "WalkMaps", "SkyArena.txt"), "w") as f:
    f.write(f"{P.W} {P.H} {P.PX:.5f} {P.U0:.3f} {P.V0:.3f} {P.FLAT}")
with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, "render.png")
    log = subprocess.run([P.BLENDER, "-b", "--factory-startup", "--python-exit-code", "3", "--python", *P.city_render("skyarena", tmp, out, False)], capture_output=True, text=True, errors="replace")
    assert os.path.exists(out), log.stdout[-1500:] + log.stderr[-2000:]
    isles = Image.open(out).convert("RGBA").resize((P.W, P.H), Image.LANCZOS)
c = np.asarray(Image.open(os.path.join(DIR, "skyarena_clouds.png")).convert("RGB").resize((1024, 1024), Image.LANCZOS), float) / 255
c = np.tile(c, (2, 2, 1))[:P.H, :P.W]
n = np.clip(c[..., 0] * .6 + c[..., 1] * .55 - .2, 0, 1)[..., None]
pic = Image.fromarray((np.clip(np.array((.05, .08, .19)) * (1 - n) + np.array((.30, .39, .66)) * n, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
shadow = Image.new("RGBA", pic.size)
shadow.paste((0, 0, 0, 170), (0, 40), isles.getchannel("A"))
pic.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(26)))
pic.alpha_composite(ImageEnhance.Brightness(isles).enhance(.9))
ImageDraw.Draw(pic).text((P.W / 2, 72), "Arena of Zeus", font=P.font(54, "georgiab.ttf"), fill=(236, 242, 255), anchor="mm", stroke_width=4, stroke_fill=(14, 22, 50))
pic.convert("RGB").save(os.path.join(P.GAME, "ui", "maps", "SkyArena.png"), optimize=True)
print("painted")
