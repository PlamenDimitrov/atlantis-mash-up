"""Imports the ground of an underwater map (built by build_waterterrain.py) with its palette texture and material.
Run in the open editor, Play stopped. Creates /Game/Props/<Name>/T_<Name>_Palette, M_<Name>_Land, SM_<Name>_Land."""
import unreal

REPO = r"D:\Projects\atlantismashup"
FOLDER, NAME, SRC = "WaterCity1", "WaterCity1", "watercity1"
DEST = f"/Game/Props/{FOLDER}"
tools = unreal.AssetToolsHelpers.get_asset_tools()


def task(filename, name, options=None):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", filename)
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    if options:
        t.set_editor_property("options", options)
    tools.import_asset_tasks([t])


task(rf"{REPO}\game\maps\{SRC}\{SRC}_palette.png", f"T_{NAME}_Palette")
tex = unreal.load_asset(f"{DEST}/T_{NAME}_Palette")
tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
unreal.EditorAssetLibrary.save_asset(f"{DEST}/T_{NAME}_Palette", False)

mat_path = f"{DEST}/M_{NAME}_Land"
if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
    unreal.EditorAssetLibrary.delete_asset(mat_path)
mat = tools.create_asset(f"M_{NAME}_Land", DEST, unreal.Material, unreal.MaterialFactoryNew())
lib = unreal.MaterialEditingLibrary
sample = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 0)
sample.set_editor_property("texture", tex)
sample.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
lib.connect_material_property(sample, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 300)
rough.set_editor_property("r", 0.95)
lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
lib.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(mat_path, False)

ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", False)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("import_animations", False)
ui.static_mesh_import_data.set_editor_property("combine_meshes", True)
ui.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
task(rf"{REPO}\game\maps\{SRC}\SM_{SRC}_Land.fbx", f"SM_{NAME}_Land", ui)
mesh = unreal.load_asset(f"{DEST}/SM_{NAME}_Land")
body = mesh.get_editor_property("body_setup")
body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
slots = mesh.get_editor_property("static_materials")
for i in range(len(slots)):
    mesh.set_material(i, mat)
unreal.EditorAssetLibrary.save_asset(f"{DEST}/SM_{NAME}_Land", False)
[mesh.get_name(), len(slots)]
