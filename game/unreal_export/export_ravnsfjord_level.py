"""Writes the FBX files of Ravnsfjord from ravnsfjord_level.npz, or a preview: export_dungeon_level.py with the names of this map.
Run in Blender: -b --python export_ravnsfjord_level.py [-- --look out.png,x,y,size ...]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if "--" not in sys.argv:
    sys.argv.append("--")
sys.argv += ["--map", "ravnsfjord"] if "--look" not in sys.argv else []
if "--look" in sys.argv:
    k = sys.argv.index("--")
    sys.argv[k + 1:k + 1] = ["--map", "ravnsfjord"]
code = open(os.path.join(HERE, "export_dungeon_level.py"), encoding="utf-8").read()
start = code.index("PRE = {")
code = code[:start] + 'PRE = "SM_RF_"' + code[code.index("\n", start):]
exec(compile(code, os.path.join(HERE, "export_dungeon_level.py"), "exec"))
