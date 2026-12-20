import bpy
import sys
from mathutils import Vector

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
part = sys.argv[-1] if "--" in sys.argv else "armor_g0"
bpy.ops.import_scene.fbx(filepath=rf"D:\Projects\atlantismashup\game\characters\warrior\gear\warrior_male_{part}.fbx")
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    points = [obj.matrix_world @ v.co for v in obj.data.vertices]
    print("MESH", obj.name, len(points), "BOUNDS", [(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)])
    print("MATS", [m.name for m in obj.data.materials])
    print("TOP", [(round(p.x, 3), round(p.y, 3), round(p.z, 3)) for p in sorted(points, key=lambda p: -p.z)[:12]])
    uv = obj.data.uv_layers.active.data
    by_color = {}
    for loop in obj.data.loops:
        color = round(uv[loop.index].uv.x * 16 - 0.5)
        by_color.setdefault(color, set()).add(loop.vertex_index)
    for color, indices in sorted(by_color.items()):
        subset = [points[i] for i in indices]
        print("COLOR", color, len(subset), [(round(min(p[i] for p in subset), 3), round(max(p[i] for p in subset), 3)) for i in range(3)])
    for z in (1.55, 1.60, 1.65, 1.70, 1.73):
        subset = [p for p in points if abs(p.z-z)<0.025]
        if subset:
            print("BAND", z, len(subset), round(max(abs(p.x) for p in subset),3), round(max(abs(p.y) for p in subset),3))
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    remaining = set(bm.verts)
    while remaining:
        seed = remaining.pop()
        stack, island = [seed], [seed]
        while stack:
            current = stack.pop()
            for edge in current.link_edges:
                v = edge.other_vert(current)
                if v in remaining:
                    remaining.remove(v)
                    stack.append(v)
                    island.append(v)
        subset = [obj.matrix_world @ v.co for v in island]
        print("ISLAND", len(island), end=" ")
        print([(round(min(p[i] for p in subset), 3), round(max(p[i] for p in subset), 3)) for i in range(3)])
