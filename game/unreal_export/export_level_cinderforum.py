"""export_dungeon_level.py for Cinder Forum: that script only knows the names of the older maps, so its names are changed on the way in.
blender -b --python game/unreal_export/export_level_cinderforum.py [-- --look out.png,x,y,size ...]"""
import os
import sys

sys.argv += [] if "--" in sys.argv else ["--"]
sys.argv += ["--map", "cinderforum"] if "--look" not in sys.argv else []
if "--look" in sys.argv:
    sys.argv[sys.argv.index("--look"):sys.argv.index("--look")] = ["--map", "cinderforum"]
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export_dungeon_level.py")
code = open(__file__, encoding="utf-8").read()
assert '"meridian": "SM_MD_"}' in code or "cinderforum" in code
exec(compile(code.replace('"meridian": "SM_MD_"}', '"meridian": "SM_MD_", "cinderforum": "SM_CF_"}'), __file__, "exec"))
