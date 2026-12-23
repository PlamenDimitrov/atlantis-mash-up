"""Uploads game/characters/<hero>/gear/images/<code>.png to the admin API (item picture + thumbnail).
Run with the backend started:  python game/unreal_export/upload_item_images.py [code ...]   (no codes = all)
The server keeps the picture within 1024 px and makes the 128 px thumbnail itself."""
import glob
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API = os.environ.get("ADMIN_API", "http://127.0.0.1:8095/admin/api")

with urllib.request.urlopen(API + "/items") as response:
    ids = {item["code"]: item["id"] for item in json.load(response)}
wanted = set(sys.argv[1:])
for path in sorted(glob.glob(os.path.join(ROOT, "game", "characters", "*", "gear", "images", "*.png")) + glob.glob(os.path.join(ROOT, "game", "ui", "upgrades", "*.png"))):
    code = os.path.basename(path)[:-4]
    if code.endswith(("_colour", "_mask")) or (wanted and code not in wanted):
        continue
    if code not in ids:
        print("no such item:", code)
        continue
    with open(path, "rb") as f:
        request = urllib.request.Request(f"{API}/items/{ids[code]}/image", data=f.read(), method="PUT",
                                         headers={"Content-Type": "image/png"})
    with urllib.request.urlopen(request) as response:
        print("uploaded", code, response.status)
