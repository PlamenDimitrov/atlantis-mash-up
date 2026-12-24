"""Imports Port Mercy's dressing and the clips of the gunners. Run in the open editor, Play stopped, after import_painted_mobs.py. No level is opened.
1. /Game/Props/PortMercy: SM_PM_*, T_PM_Props, T_PM_Props_Glow, M_PM_Props (one material for all).
2. /Game/Characters/Mobs/<Name>/AN_<Name>_Idle|Walk|Attack|Death for the six gunners, on Manny's skeleton (clips_gunners.py).
PARTS = ("props",) or ("clips",) does one of them. Old Barnacle comes with import_water_mobs.py.
Places are in tmp/agents/portmercy/props.json: location ((x - 128) * 100, (y - 128) * 100, 0), yaw and scale as they stand; NoCollision, no navigation."""
import glob
import os

import unreal

REPO = r"D:\Projects\atlantismashup"
PARTS = globals().get("PARTS", ("props", "clips"))
GUNNERS = ("HarborDeckhand", "AetherMusketeer", "HarpoonerQueen", "CannonCarrier", "AshigaruGunner", "MatchlockCaptain")
DEST = "/Game/Props/PortMercy"
tools, lib, E = unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary
result = []


def load(file, folder, name, options=None):
    t = unreal.AssetImportTask()
    for k, v in (("filename", file), ("destination_path", folder), ("destination_name", name), ("replace_existing", True), ("automated", True), ("save", True)):
        t.set_editor_property(k, v)
    if options:
        t.set_editor_property("options", options)
    tools.import_asset_tasks([t])
    asset = unreal.load_asset(f"{folder}/{name}")
    if not asset:
        raise RuntimeError("Unable to import " + file)
    return asset


if "props" in PARTS:
    SRC = REPO + r"\game\maps\watercity2\props"
    color, glow = load(SRC + r"\port_mercy_props.png", DEST, "T_PM_Props"), load(SRC + r"\port_mercy_props_glow.png", DEST, "T_PM_Props_Glow")
    path = DEST + "/M_PM_Props"
    mat = unreal.load_asset(path) if E.does_asset_exist(path) else tools.create_asset("M_PM_Props", DEST, unreal.Material, unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat)
    a = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -700, 0)
    b = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -700, 300)
    a.set_editor_property("texture", color), b.set_editor_property("texture", glow)
    own = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -700, 600)      # a little light of its own: the deep is dark
    own.set_editor_property("parameter_name", "OwnLight"), own.set_editor_property("default_value", .15)
    much = lib.create_material_expression(mat, unreal.MaterialExpressionAdd, -450, 400)
    out = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 250)
    lib.connect_material_expressions(b, "RGB", much, "A"), lib.connect_material_expressions(own, "", much, "B")
    lib.connect_material_expressions(a, "RGB", out, "A"), lib.connect_material_expressions(much, "", out, "B")
    lib.connect_material_property(a, "RGB", unreal.MaterialProperty.MP_BASE_COLOR), lib.connect_material_property(out, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -450, 700)
    rough.set_editor_property("r", .95)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    E.save_asset(path, False)
    ui = unreal.FbxImportUI()
    for k, v in (("import_mesh", True), ("import_as_skeletal", False), ("import_materials", False), ("import_textures", False), ("import_animations", False)):
        ui.set_editor_property(k, v)
    ui.static_mesh_import_data.set_editor_property("combine_meshes", True), ui.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
    for file in sorted(glob.glob(SRC + r"\SM_PM_*.fbx")):
        mesh = load(file, DEST, os.path.splitext(os.path.basename(file))[0], ui)
        mesh.set_material(0, mat)
        E.save_loaded_asset(mesh, False)
        size = mesh.get_bounds().box_extent
        result.append((mesh.get_name(), mesh.get_num_triangles(0), round(size.x * 2), round(size.y * 2), round(size.z * 2)))

if "clips" in PARTS:
    skeleton = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin")
    for name in GUNNERS:
        for clip in ("Idle", "Walk", "Attack", "Death"):
            ui = unreal.FbxImportUI()
            for k, v in (("import_mesh", False), ("import_as_skeletal", False), ("import_animations", True), ("import_materials", False), ("import_textures", False),
                         ("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION), ("skeleton", skeleton)):
                ui.set_editor_property(k, v)
            one = load(REPO + rf"\game\characters\mobs\anims\water\AN_{name}_{clip}.fbx", f"/Game/Characters/Mobs/{name}", f"AN_{name}_{clip}", ui)
            result.append((one.get_name(), round(one.get_editor_property("sequence_length"), 2)))
str(result)
