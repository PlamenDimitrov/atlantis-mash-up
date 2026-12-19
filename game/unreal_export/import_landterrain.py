"""Imports the ground of Land City (built by build_landterrain.py) with its ground texture and material.
Run in the open editor, Play stopped. Creates /Game/Props/<Name>/T_<Name>_Ground, M_<Name>_Land, SM_<Name>_Land."""
import unreal

REPO = r"D:\Projects\atlantismashup"
FOLDER, NAME, SRC = "LandCity", "LandCity", "landcity"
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


task(rf"{REPO}\game\maps\{SRC}\{SRC}_ground.png", f"T_{NAME}_Ground")
tex = unreal.load_asset(f"{DEST}/T_{NAME}_Ground")
tex.set_editor_property("filter", unreal.TextureFilter.TF_BILINEAR)
unreal.EditorAssetLibrary.save_asset(f"{DEST}/T_{NAME}_Ground", False)

task(rf"{REPO}\game\maps\{SRC}\{SRC}_detail.png", f"T_{NAME}_Detail")
det = unreal.load_asset(f"{DEST}/T_{NAME}_Detail")
det.set_editor_property("filter", unreal.TextureFilter.TF_BILINEAR)
det.set_editor_property("srgb", False)
unreal.EditorAssetLibrary.save_asset(f"{DEST}/T_{NAME}_Detail", False)

mat_path = f"{DEST}/M_{NAME}_Land"
if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
    unreal.EditorAssetLibrary.delete_asset(mat_path)
mat = tools.create_asset(f"M_{NAME}_Land", DEST, unreal.Material, unreal.MaterialFactoryNew())
lib = unreal.MaterialEditingLibrary
sample = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 0)
sample.set_editor_property("texture", tex)
sample.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
# fine grain: the same tile of noise at two sizes (6 m and 24 m), from the world position, lightens or darkens the painted colour
wp = lib.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1100, 400)
mask = lib.create_material_expression(mat, unreal.MaterialExpressionComponentMask, -900, 400)
mask.set_editor_property("r", True)
mask.set_editor_property("g", True)
mask.set_editor_property("b", False)
mask.set_editor_property("a", False)
lib.connect_material_expressions(wp, "", mask, "")
factor = None
for k, (size, y) in enumerate(((600.0, 400), (2400.0, 700))):
    scale = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -900, y + 120)
    scale.set_editor_property("r", 1.0 / size)
    uv = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -700, y)
    lib.connect_material_expressions(mask, "", uv, "A")
    lib.connect_material_expressions(scale, "", uv, "B")
    grain = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, y)
    grain.set_editor_property("texture", det)
    grain.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    lib.connect_material_expressions(uv, "", grain, "UVs")
    gain = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, y + 150)
    gain.set_editor_property("r", 1.1 if k == 0 else 0.6)
    scaled = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -320, y)
    lib.connect_material_expressions(grain, "R", scaled, "A")
    lib.connect_material_expressions(gain, "", scaled, "B")
    base = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -320, y + 150)
    base.set_editor_property("r", 0.45 if k == 0 else 0.7)
    lift = lib.create_material_expression(mat, unreal.MaterialExpressionAdd, -160, y)
    lib.connect_material_expressions(scaled, "", lift, "A")
    lib.connect_material_expressions(base, "", lift, "B")
    if factor is None:
        factor = lift
    else:
        both = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, 0, 550)
        lib.connect_material_expressions(factor, "", both, "A")
        lib.connect_material_expressions(lift, "", both, "B")
        factor = both
tinted = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, 150, 100)
lib.connect_material_expressions(sample, "RGB", tinted, "A")
lib.connect_material_expressions(factor, "", tinted, "B")
lib.connect_material_property(tinted, "", unreal.MaterialProperty.MP_BASE_COLOR)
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
