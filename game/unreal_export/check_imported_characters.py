"""Checks skeletal meshes that were imported into Unreal against the character budget.

Companion to export_for_unreal.py (the Blender check). The Blender check runs before import and
owns the triangle budget. This check looks at what Unreal actually made: LOD count, material slots,
and how much each LOD shrinks compared with LOD0 (measured in vertices, because Unreal 5.9 does not
expose a triangle count to Python).

Run headless from the repository root (close the project in the editor first):

  "D:\\Program Files\\Unreal data\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" "D:\\Projects\\atlantismashup\\unreal\\AtlantisMashUp\\AtlantisMashUp.uproject" -ExecutePythonScript="D:\\Projects\\atlantismashup\\game\\unreal_export\\check_imported_characters.py" -unattended -nop4 -nosplash -NullRHI

The log prints PASS or FAIL per mesh, then a summary line ("Checked N skeletal mesh(es), M failed.").
"""
import unreal

CONTENT_ROOT = "/Game/Characters"
MAX_MATERIALS = 2  # README budget: 1-2 materials per character
EXPECTED_LODS = 3  # LOD0, LOD1, LOD2
# Vertex-count ratio limits relative to LOD0 (triangle budget from the README: LOD1 ~50%, LOD2 ~25%).
VERT_RATIO_LIMITS = {1: 0.50, 2: 0.25}
MAX_LOD_PROBE = 8


def get_lod_vertex_counts(subsystem, mesh):
    """Vertices for each LOD, stopping at the first LOD that has none."""
    counts = []
    for lod in range(MAX_LOD_PROBE):
        verts = subsystem.get_num_verts(mesh, lod)
        if verts <= 0:
            break
        counts.append(verts)
    return counts


def check_mesh(mesh, subsystem):
    problems = []
    verts = get_lod_vertex_counts(subsystem, mesh)
    num_lods = len(verts)

    if num_lods != EXPECTED_LODS:
        problems.append(f"has {num_lods} LOD(s), expected {EXPECTED_LODS} (LOD0, LOD1, LOD2)")

    if num_lods:
        lod0 = verts[0]
        for lod, limit in VERT_RATIO_LIMITS.items():
            if lod < num_lods and lod0 > 0:
                ratio = verts[lod] / lod0
                if ratio > limit:
                    problems.append(f"LOD{lod} has {ratio:.0%} of LOD0 vertices, limit is {limit:.0%}")

    materials = mesh.get_editor_property("materials")
    if len(materials) > MAX_MATERIALS:
        problems.append(f"{len(materials)} material slots, limit is {MAX_MATERIALS}")

    summary = f"LODs={num_lods} verts={verts} materials={len(materials)}"
    return problems, summary


def main():
    subsystem = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    if subsystem is None:
        unreal.log_error("SkeletalMeshEditorSubsystem is not available. Is the Skeletal Mesh Editor plugin enabled?")
        return

    asset_paths = unreal.EditorAssetLibrary.list_assets(CONTENT_ROOT, recursive=True, include_folder=False)
    meshes = []
    for path in asset_paths:
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.SkeletalMesh):
            meshes.append((path, asset))

    if not meshes:
        unreal.log_warning(f"No skeletal meshes found under {CONTENT_ROOT}.")
        return

    failed = 0
    for path, mesh in meshes:
        problems, summary = check_mesh(mesh, subsystem)
        if problems:
            failed += 1
            unreal.log_error(f"FAIL {path}: {summary}")
            for p in problems:
                unreal.log_error(f"    - {p}")
        else:
            unreal.log(f"PASS {path}: {summary}")

    unreal.log(f"Checked {len(meshes)} skeletal mesh(es), {failed} failed.")


main()
