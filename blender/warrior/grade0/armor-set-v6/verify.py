"""Re-imports the exported FBX files and checks them against the game's skeleton."""
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, "../../game/characters/warrior/gear/")
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); o = bpy.data.objects
    return next(x for x in o if x.type == "ARMATURE"), next(x for x in o if x.type == "MESH")
bones = lambda a: {b.name: (b.parent.name if b.parent else None, [round(v, 2) for r in b.matrix_local for v in r]) for b in a.data.bones}
a, m = load(G + "warrior_male_head.fbx"); ref = bones(a); rs = tuple(round(x, 4) for x in a.scale)
for f in sorted(f for f in os.listdir(HERE) if f.endswith(".fbx")):
    a, m = load(os.path.join(HERE, f)); b = bones(a)
    same = b.keys() == ref.keys() and all(b[k][0] == ref[k][0] and max(abs(x - y) for x, y in zip(b[k][1], ref[k][1])) < .03 for k in ref)
    ws = [sum(g.weight for g in v.groups) for v in m.data.vertices]; z = [(m.matrix_world @ v.co).z for v in m.data.vertices]
    print("CHECK", f, "tris", len(m.data.polygons), "bones same", same, "scale same", tuple(round(x, 4) for x in a.scale) == rs, "armature", a.name, "weights ok", all(abs(w - 1) < .01 for w in ws), "max bones", max(len(v.groups) for v in m.data.vertices), "mats", len(m.data.materials), "z %.2f..%.2f" % (min(z), max(z)))
