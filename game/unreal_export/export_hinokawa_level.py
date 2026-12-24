"""Writes the FBX files of Hinokawa (or a preview) with export_dungeon_level.py, which knows only the first two maps.
blender -b --python game/unreal_export/export_hinokawa_level.py [-- --look out.png,x,y,size ...]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if "--" not in sys.argv:
    sys.argv.append("--")
sys.argv += ["--map", "hinokawa"] if "--look" not in sys.argv else []
file = os.path.join(HERE, "export_dungeon_level.py")
code = open(file, encoding="utf-8").read()
for a, b in (('"meridian": "SM_MD_"}', '"meridian": "SM_MD_", "hinokawa": "SM_HK_"}'), ('else "dungeon"  ', 'else "hinokawa"  '), ('(("Styx",', '(("River", (.03, .42, .50, 1)), ("Styx",'), ("default_value = 2.2", "default_value = 1.6")):          # 1.6: about as bright as the level's material
    if '"hinokawa": "SM_HK_"' in code and "SM_MD_" in a:
        continue
    assert a in code, a
    code = code.replace(a, b)
exec(compile(code, file, "exec"), {"__file__": file, "__name__": "__main__"})
