import bpy
import pathlib
from mathutils import Vector

D = pathlib.Path(r"D:\Projects\atlantismashup\game\characters\warrior\gear")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

files = [
    D / "warrior_male_weapon_g1.fbx",
    D / "warrior_male_head.fbx",
    D / "warrior_male_gloves_g0.fbx",
]

for f in files:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(f))
    new_objs = set(bpy.data.objects) - before
    print("\n" + "=" * 60)
    print("FILE:", f.name)
    for o in sorted(new_objs, key=lambda x: x.name):
        if o.type == "MESH":
            pts = [o.matrix_world @ Vector(v) for v in o.bound_box]
            bmin = tuple(round(min(v[i] for v in pts), 4) for i in range(3))
            bmax = tuple(round(max(v[i] for v in pts), 4) for i in range(3))
            tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
            print(f"MESH: {o.name} | verts={len(o.data.vertices)} tris={tris}")
            print(f"  loc={tuple(round(x,4) for x in o.location)} rot={tuple(round(x,4) for x in o.rotation_euler)} scale={tuple(round(x,4) for x in o.scale)}")
            print(f"  bounds_world min={bmin} max={bmax} size={tuple(round(bmax[i]-bmin[i],4) for i in range(3))}")
            print(f"  parent={o.parent.name if o.parent else None}")
            print(f"  mats={[m.name for m in o.data.materials]}")
            print(f"  uv_layers={[u.name for u in o.data.uv_layers]}")
            print(f"  vertex_groups={[g.name for g in o.vertex_groups]}")
            # Summarize weights per vertex group
            g_stats = {g.index: [g.name, 0, 0.0, 0.0] for g in o.vertex_groups}
            unweighted = 0
            for v in o.data.vertices:
                if not v.groups:
                    unweighted += 1
                for vg in v.groups:
                    st = g_stats[vg.group]
                    st[1] += 1
                    st[2] += vg.weight
                    if vg.weight > st[3]:
                        st[3] = vg.weight
            print(f"  unweighted_verts={unweighted}")
            for st in g_stats.values():
                if st[1] > 0:
                    print(f"    vg {st[0]}: count={st[1]} avg={st[2]/st[1]:.4f} max={st[3]:.4f}")
            # If weapon, print principal axis / vertices extent in local and world
            if "weapon" in f.name:
                xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]
                ys = [(o.matrix_world @ v.co).y for v in o.data.vertices]
                zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
                # Print cross-section info along longest axis
                spans = [max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)]
                print(f"  spans XYZ: {[round(s,4) for s in spans]}")
        elif o.type == "ARMATURE":
            print(f"ARMATURE: {o.name} | loc={tuple(round(x,4) for x in o.location)} rot={tuple(round(x,4) for x in o.rotation_euler)} scale={tuple(round(x,4) for x in o.scale)}")
            print(f"  bone_count={len(o.data.bones)}")
            for b in o.data.bones:
                if any(k in b.name.lower() for k in ["hand_r", "lowerarm_r", "index", "middle", "ring", "pinky", "thumb", "weapon", "root", "pelvis", "spine", "head"]):
                    if "_l" in b.name.lower():
                        continue
                    hl = o.matrix_world @ b.head_local
                    tl = o.matrix_world @ b.tail_local
                    print(f"  bone {b.name} (parent={b.parent.name if b.parent else None}): head={tuple(round(x,4) for x in hl)} tail={tuple(round(x,4) for x in tl)}")
