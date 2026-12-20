"""The glow of a rare item: an overlay material over the worn piece, whitish with a gold band (about 13%), 30% opacity.

Run in the editor (or headless with -ExecutePythonScript=). Rebuilds /Game/Items/M_RareGlow.
"""
import unreal

PATH, NAME = "/Game/Items", "M_RareGlow"
lib = unreal.MaterialEditingLibrary

material = unreal.load_asset(f"{PATH}/{NAME}") or unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    NAME, PATH, unreal.Material, unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(material)
material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
material.set_editor_property("used_with_skeletal_mesh", True)

position = lib.create_material_expression(material, unreal.MaterialExpressionWorldPosition, -700, 0)
time = lib.create_material_expression(material, unreal.MaterialExpressionTime, -700, 200)
colour = lib.create_material_expression(material, unreal.MaterialExpressionCustom, -400, 0)
colour.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
inputs = []
for name in ("P", "T"):
    entry = unreal.CustomInput()
    entry.set_editor_property("input_name", name)
    inputs.append(entry)
colour.set_editor_property("inputs", inputs)
# a slanted gold band, 13% of each 60 cm, drifting up over the white
colour.set_editor_property("code", """float f = frac((P.z + P.x * 0.4 + P.y * 0.25) / 60.0 - T * 0.5);
float g = smoothstep(0.0, 0.03, f) * (1.0 - smoothstep(0.13, 0.16, f));
return lerp(float3(0.75, 0.8, 0.9), float3(1.0, 0.62, 0.08), g);""")
lib.connect_material_expressions(position, "", colour, "P")
lib.connect_material_expressions(time, "", colour, "T")
opacity = lib.create_material_expression(material, unreal.MaterialExpressionConstant, -400, 260)
opacity.set_editor_property("r", 0.3)
lib.connect_material_property(colour, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
lib.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
lib.recompile_material(material)
unreal.EditorAssetLibrary.save_loaded_asset(material)
print("built", material.get_path_name())
