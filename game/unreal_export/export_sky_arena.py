"""Writes the FBX files of the arena in the sky (or a preview) with export_dungeon_level.py.
blender -b --python game/unreal_export/export_sky_arena.py [-- --look out.png,x,y,size ...]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if "--" not in sys.argv:
    sys.argv.append("--")
i = sys.argv.index("--") + 1
sys.argv[i:i] = ["--map", "skyarena"]
file = os.path.join(HERE, "export_dungeon_level.py")
code = open(file, encoding="utf-8").read()
for a, b in (('"hinokawa": "SM_HK_"}', '"hinokawa": "SM_HK_", "skyarena": "SM_SA_"}'), ("default_value = 2.2", "default_value = 1.6")):
    assert a in code, a
    code = code.replace(a, b)
exec(compile(code, file, "exec"), {"__file__": file, "__name__": "__main__"})
