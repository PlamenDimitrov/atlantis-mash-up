import bpy
import pathlib
from mathutils import Vector, Matrix

D = pathlib.Path(r"D:\Projects\atlantismashup\game\characters\warrior\gear")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

bpy.ops.import_scene.fbx(filepath=str(D / "warrior_male_weapon_g1.fbx"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH")
verts_w = [mesh.matrix_world @ v.co for v in mesh.data.vertices]

# Find grip axis by fitting line through middle grip region Y in [-0.35, -0.15]
grip_vs = [v for v in verts_w if -0.35 < v.y < -0.15]
grip_ctr = sum(grip_vs, Vector()) / len(grip_vs)

# Also check pommel and tip centers
pom_vs = [v for v in verts_w if v.y > -0.06]
pom_ctr = sum(pom_vs, Vector()) / len(pom_vs)
tip_vs = [v for v in verts_w if v.y < -1.30]
tip_ctr = sum(tip_vs, Vector()) / len(tip_vs)

# Guard vertices: widest region near Y in [-0.47, -0.36]
guard_vs = [v for v in verts_w if -0.47 < v.y < -0.36]
guard_ctr = sum(guard_vs, Vector()) / len(guard_vs)

axis = (tip_ctr - pom_ctr).normalized()
print(f"pom_ctr:   {tuple(round(c,4) for c in pom_ctr)}")
print(f"grip_ctr:  {tuple(round(c,4) for c in grip_ctr)}")
print(f"guard_ctr: {tuple(round(c,4) for c in guard_ctr)}")
print(f"tip_ctr:   {tuple(round(c,4) for c in tip_ctr)}")
print(f"axis:      {tuple(round(c,4) for c in axis)}")
print(f"total len: {(tip_ctr - pom_ctr).length:.4f}")
print(f"pom->grip: {(grip_ctr - pom_ctr).dot(axis):.4f}")
print(f"pom->guard:{(guard_ctr - pom_ctr).dot(axis):.4f}")
print(f"guard->tip:{(tip_ctr - guard_ctr).dot(axis):.4f}")

# Find widest crossguard pair perpendicular to axis
d_max = -1
best_pair = None
for i, a in enumerate(guard_vs):
    for b in guard_vs[i+1:]:
        d = (b - a).length
        if d > d_max:
            d_max = d
            best_pair = (a, b)
edge_dir = (best_pair[1] - best_pair[0])
# Orthogonalize against axis
edge_dir = (edge_dir - axis * edge_dir.dot(axis)).normalized()
if edge_dir.x < 0:
    edge_dir = -edge_dir
flat_dir = axis.cross(edge_dir).normalized()
print(f"guard max width: {d_max:.4f}")
print(f"edge_dir:  {tuple(round(c,4) for c in edge_dir)}")
print(f"flat_dir:  {tuple(round(c,4) for c in flat_dir)}")

# Check blade width/thickness along local coords (x=edge_dir, y=axis, z=flat_dir)
R = Matrix((edge_dir, axis, flat_dir))
def to_local(v):
    return R @ (v - guard_ctr)

print("\nLocal slices relative to guard_ctr (y along blade, x edge width, z thickness):")
lvs = [to_local(v) for v in verts_w]
y0 = min(v.y for v in lvs)
y1 = max(v.y for v in lvs)
print(f"Local Y range: {y0:.4f} (pommel) to {y1:.4f} (tip)")
for name, lo, hi in [
    ("pommel", -0.50, -0.35),
    ("grip_lo", -0.35, -0.20),
    ("grip_hi", -0.20, -0.05),
    ("guard", -0.05, 0.06),
    ("blade_base", 0.06, 0.35),
    ("blade_mid", 0.35, 0.70),
    ("blade_tip", 0.70, 1.00),
]:
    sl = [v for v in lvs if lo <= v.y < hi]
    if sl:
        xs = [v.x for v in sl]
        zs = [v.z for v in sl]
        print(f"  {name:10s} n={len(sl):3d}  X=[{min(xs):7.3f},{max(xs):7.3f}] w={max(xs)-min(xs):.3f}  Z=[{min(zs):7.3f},{max(zs):7.3f}] t={max(zs)-min(zs):.3f}")

# Check hand_r position in local coords
hand_head = arm.matrix_world @ arm.data.bones["hand_r"].head_local
hand_tail = arm.matrix_world @ arm.data.bones["hand_r"].tail_local
print(f"\nhand_r head in local: {tuple(round(c,4) for c in to_local(hand_head))}")
print(f"hand_r tail in local: {tuple(round(c,4) for c in to_local(hand_tail))}")
