import bpy
import pathlib
from mathutils import Vector

D = pathlib.Path(r"D:\Projects\atlantismashup\game\characters\warrior\gear")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

bpy.ops.import_scene.fbx(filepath=str(D / "warrior_male_weapon_g1.fbx"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH")

# Print exact world positions along Y (since Y span is 1.3313m)
verts_w = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
ys = sorted(set(round(v.y, 2) for v in verts_w))
print(f"Total verts: {len(verts_w)}")
print(f"hand_r head: {arm.matrix_world @ arm.data.bones['hand_r'].head_local}")
print(f"hand_r tail: {arm.matrix_world @ arm.data.bones['hand_r'].tail_local}")

# Bin vertices by Y in 0.05m slices
y_min = min(v.y for v in verts_w)
y_max = max(v.y for v in verts_w)
print(f"Y range: {y_min:.4f} to {y_max:.4f} (length={y_max-y_min:.4f})")

y = y_max
while y >= y_min - 0.05:
    sl = [v for v in verts_w if y - 0.05 < v.y <= y]
    if sl:
        xs = [v.x for v in sl]
        zs = [v.z for v in sl]
        cx = sum(xs) / len(xs)
        cz = sum(zs) / len(zs)
        print(f"Y ({y-0.05:6.2f}..{y:6.2f}) n={len(sl):3d}  X=[{min(xs):7.3f},{max(xs):7.3f}] w={max(xs)-min(xs):.3f}  Z=[{min(zs):7.3f},{max(zs):7.3f}] h={max(zs)-min(zs):.3f}  ctr=({cx:.3f},{cz:.3f})")
    y -= 0.05

# Find tip (min Y) and pommel end (max Y)
tip_v = min(verts_w, key=lambda v: v.y)
pom_v = max(verts_w, key=lambda v: v.y)
print(f"Tip vert (min Y): {tuple(round(c,4) for c in tip_v)}")
print(f"Pommel vert (max Y): {tuple(round(c,4) for c in pom_v)}")
axis = (tip_v - pom_v).normalized()
print(f"Axis (pommel->tip): {tuple(round(c,4) for c in axis)}")

# Print UV sample info
uv_layer = mesh.data.uv_layers.active.data
us = [round(d.uv[0], 3) for d in uv_layer]
vs = [round(d.uv[1], 3) for d in uv_layer]
print(f"UV U range: {min(us)}..{max(us)}, V range: {min(vs)}..{max(vs)}")
