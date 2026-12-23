"""Imports the four FBX again and checks them against RULES.md and the game's own mage head."""
import bpy, os
H = os.path.dirname(os.path.abspath(__file__)); LIM = dict(head_hq=3500, head_hq_lod2=160, helm_g1_hq=300, helm_g1_hq_lod2=60)
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); a = next(o for o in bpy.data.objects if o.type == "ARMATURE"); m = [o for o in bpy.data.objects if o.type == "MESH"]
    return a, m, {b.name: (tuple(round(x, 2) for x in a.matrix_world @ b.head_local * 100), b.parent.name if b.parent else None) for b in a.data.bones}
_, _, ref = load(os.path.join(H, "../../../game/characters/mage/gear/mage_female_head.fbx"))
for k, lim in LIM.items():
    a, ms, bones = load(os.path.join(H, f"mage_female_{k}.fbx")); o = ms[0]; me = o.data; n = sum(len(p.vertices) - 2 for p in me.polygons); w = [[g.weight for g in v.groups if g.weight > 0] for v in me.vertices]; z = [(o.matrix_world @ v.co).z * 100 for v in me.vertices]
    ok = dict(tris=n <= lim, bones=bones == ref, weights=all(0 < len(x) <= 4 and abs(sum(x) - 1) < 1e-3 for x in w), one_mesh=len(ms) == 1, one_material=len(me.materials) == 1, uv=all(0 <= c <= 1 for d in me.uv_layers[0].data for c in d.uv), no_images=not any(i.packed_file for i in bpy.data.images))
    print("CHECK", k, "tris", n, "/", lim, "z %.1f..%.1f cm" % (min(z), max(z)), "scale", tuple(round(s, 3) for s in a.scale), "PASS" if all(ok.values()) else ("FAIL", [q for q, v in ok.items() if not v]))
