"""Run inside Unreal via MCP. Creates a lightweight skin material for the warrior."""
import unreal

assets = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary
source = "/Game/Characters/Warrior/M_Warrior"
target = "/Game/Characters/Warrior/M_Warrior_Skin"
texture_path = "/Game/Characters/Warrior/T_Warrior_SkinMottle"
mesh_path = "/Game/Characters/Warrior/warrior_male_LOD0"
if assets.does_asset_exist(target):
    raise RuntimeError("Skin material already exists; inspect it before rerunning.")

task = unreal.AssetImportTask()
task.filename = r"D:\Projects\atlantismashup\unreal-mcp\textures\warrior_skin_mottle.png"
task.destination_path = "/Game/Characters/Warrior"
task.destination_name = "T_Warrior_SkinMottle"
task.automated = True
task.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
tex = unreal.load_asset(texture_path)
if not tex:
    raise RuntimeError("Texture import failed")
tex.set_editor_property("srgb", False)
assets.save_loaded_asset(tex)

mat = assets.duplicate_asset(source, target)
nodes = lib.get_material_expressions(mat)
palette = next(n for n in nodes if isinstance(n, unreal.MaterialExpressionTextureSample))
def node(cls, x, y):
    return lib.create_material_expression(mat, cls, x, y)
def wire(a, output, b, inp):
    if not lib.connect_material_expressions(a, output, b, inp):
        raise RuntimeError("Cannot connect " + inp)
def constant(value, x, y):
    n = node(unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", value)
    return n

# Reference-pose position keeps the pattern attached during animation.
pos = node(unreal.MaterialExpressionPreSkinnedPosition, -1300, 400)
mask = node(unreal.MaterialExpressionComponentMask, -1100, 400)
mask.set_editor_property("r", True)
mask.set_editor_property("g", False)
mask.set_editor_property("b", True)
wire(pos, "", mask, "Input")
scale = node(unreal.MaterialExpressionMultiply, -900, 400)
wire(mask, "", scale, "A")
wire(constant(0.035, -1100, 560), "", scale, "B")
sample = node(unreal.MaterialExpressionTextureSample, -680, 400)
sample.set_editor_property("texture", tex)
wire(scale, "", sample, "UVs")
strength = node(unreal.MaterialExpressionMultiply, -460, 400)
wire(sample, "R", strength, "A")
wire(constant(0.18, -680, 600), "", strength, "B")
factor = node(unreal.MaterialExpressionAdd, -240, 400)
wire(strength, "", factor, "A")
wire(constant(0.91, -460, 620), "", factor, "B")
tint = node(unreal.MaterialExpressionMultiply, 0, 300)
wire(palette, "RGB", tint, "A")
wire(factor, "", tint, "B")

# The skin is swatch 5 of the 14-color palette. UVs are constant per part.
uv = node(unreal.MaterialExpressionTextureCoordinate, -1300, 900)
red = node(unreal.MaterialExpressionComponentMask, -1080, 900)
red.set_editor_property("r", True)
red.set_editor_property("g", False)
wire(uv, "", red, "Input")
delta = node(unreal.MaterialExpressionSubtract, -850, 900)
wire(red, "", delta, "A")
wire(constant(5.5 / 14, -1080, 1100), "", delta, "B")
absolute = node(unreal.MaterialExpressionAbs, -640, 900)
wire(delta, "", absolute, "Input")
distance = node(unreal.MaterialExpressionMultiply, -420, 900)
wire(absolute, "", distance, "A")
wire(constant(48, -640, 1100), "", distance, "B")
inverse = node(unreal.MaterialExpressionOneMinus, -200, 900)
wire(distance, "", inverse, "Input")
alpha = node(unreal.MaterialExpressionSaturate, 0, 900)
wire(inverse, "", alpha, "Input")
blend = node(unreal.MaterialExpressionLinearInterpolate, 240, 300)
wire(palette, "RGB", blend, "A")
wire(tint, "", blend, "B")
wire(alpha, "", blend, "Alpha")
lib.connect_material_property(blend, "", unreal.MaterialProperty.MP_BASE_COLOR)
lib.recompile_material(mat)
assets.save_loaded_asset(mat)

mesh = unreal.load_asset(mesh_path)
slots = mesh.get_editor_property("materials")
slots[0].set_editor_property("material_interface", mat)
mesh.set_editor_property("materials", slots)
assets.save_loaded_asset(mesh)
"Warrior skin material saved and assigned"
