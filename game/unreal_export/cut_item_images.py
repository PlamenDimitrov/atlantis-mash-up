"""Joins the colour and silhouette renders of render_item_images.py into transparent PNGs:
game/characters/<hero>/gear/images/<code>.png. Run with the system Python (needs Pillow and numpy):
  python game/unreal_export/cut_item_images.py"""
import glob
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for colour_path in sorted(glob.glob(os.path.join(ROOT, "game", "characters", "*", "gear", "images", "*_colour.png"))):
    mask_path = colour_path.replace("_colour.png", "_mask.png")
    out = colour_path.replace("_colour.png", ".png")
    colour = np.asarray(Image.open(colour_path).convert("RGB"), dtype=np.float32)
    # The silhouette is plain white (about 0.95); what the show-only list could not hide (a bluish horizon band) stays
    # under 0.65 in its weakest channel. So the weakest channel decides, with a soft edge between the two.
    mask = np.asarray(Image.open(mask_path).convert("RGB"), dtype=np.float32).min(axis=2) / 255.0
    alpha = np.clip((mask - 0.68) / 0.20, 0, 1)
    rgba = np.dstack([colour, alpha * 255.0]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(out)
    print(os.path.basename(out), f"{(alpha > 0).mean():.0%} of the picture is the item")
