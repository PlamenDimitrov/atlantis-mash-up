"""Joins pose_0..n.png (from preview_mob_poses.py) into one picture: python pose_sheet.py out.png count"""
import sys
from PIL import Image
out, n = sys.argv[1], int(sys.argv[2])
d = "D:/Projects/atlantismashup/game/characters/mobs/preview"
sheet = Image.new("RGB", (420 * n, 420))
for i in range(n):
    sheet.paste(Image.open(f"{d}/pose_{i}.png").convert("RGB"), (420 * i, 0))
sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3)).save(out)
