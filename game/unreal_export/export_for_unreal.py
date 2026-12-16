r"""Checks a character model against the Unreal budget and exports it as FBX.

Run from the repository root (the .blend file is never saved):

  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\rifle\rifle.blend" --python game\unreal_export\export_for_unreal.py -- --check-only
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\rifle\rifle.blend" --python game\unreal_export\export_for_unreal.py -- --out game\characters\rifle\SK_Rifle.fbx

All mesh objects are joined into one, loose geometry is removed, faces are triangulated, and the
result is checked. The export only happens when every check passes.
"""
import argparse
import sys

import bmesh
import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", help="FBX file to write, for example game\\characters\\rifle\\SK_Rifle.fbx")
    parser.add_argument("--max-tris", type=int, default=20000, help="triangle budget for LOD0")
    parser.add_argument("--max-tex", type=int, default=1024, help="largest allowed texture side in pixels")
    parser.add_argument("--check-only", action="store_true", help="report only, do not export")
    args = parser.parse_args(argv)
    if not args.check_only and not args.out:
        parser.error("--out is required unless --check-only is set")
    return args


def triangles(mesh):
    return sum(len(poly.vertices) - 2 for poly in mesh.polygons)


def clean(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.dissolve_degenerate(bm, dist=0.00001, edges=bm.edges)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def check_textures(max_tex):
    problems = []
    embedded = []
    for img in bpy.data.images:
        if img.type in ('RENDER_RESULT', 'COMPOSITING'):
            continue
        width, height = img.size
        if max(width, height) > max_tex:
            problems.append(f"texture {img.name} is {width}x{height} (limit {max_tex})")
        if img.packed_file is not None:
            embedded.append(img.name)
    if embedded:
        problems.append(f"{len(embedded)} texture(s) are embedded in the .blend, unpack them: {', '.join(embedded[:5])}")
    return problems


def main():
    args = parse_args()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    armatures = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    if not meshes:
        print("[check] FAIL: no mesh objects in this file")
        sys.exit(1)

    print(f"[check] source: {len(meshes)} mesh object(s), {len(armatures)} armature(s)")

    bpy.ops.object.select_all(action='DESELECT')
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active

    clean(obj)
    tris = triangles(obj.data)
    print(f"[check] triangles after cleanup: {tris} (budget {args.max_tris})")

    problems = check_textures(args.max_tex)
    if tris > args.max_tris:
        problems.append(f"{tris} triangles is over the budget of {args.max_tris}")

    for problem in problems:
        print(f"[check] FAIL: {problem}")
    if problems:
        print("[check] not exported")
        sys.exit(1)

    print("[check] PASS")
    if args.check_only:
        return

    bpy.ops.object.select_all(action='DESELECT')
    for item in armatures + [obj]:
        item.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=args.out,
        use_selection=True,
        apply_scale_options='FBX_SCALE_UNITS',
        bake_space_transform=False,
        object_types={'MESH', 'ARMATURE'},
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        path_mode='COPY',
        embed_textures=False,
    )
    print(f"[check] EXPORTED {args.out}")


main()
