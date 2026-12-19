"""Joins the preview renders of the given mobs into one picture: python mobs_sheet.py out.png name1 name2 ..."""
import sys
from PIL import Image
out, names = sys.argv[1], sys.argv[2:]
d = "D:/Projects/atlantismashup/game/characters/mobs/preview"
W, H = 360, 460
sheet = Image.new("RGB", (W * len(names), H * 2))
for i, n in enumerate(names):
    for j, v in enumerate(("front", "side")):
        sheet.paste(Image.open(f"{d}/{n}_{v}.png").convert("RGB"), (i * W, j * H))
sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3)).save(out)
