"""The glow of a rare item: an additive overlay over the worn piece, light that moves over it and never covers the paint.

Run in the editor (or headless with -ExecutePythonScript=). Builds /Game/Items/M_RareGlow, water ripples: the default of every
grade. A grade with a glow of its own gets an entry "M_RareGlow_G<grade>" in GLOWS; UHeroGear::Glow takes it when it exists.
Code sees P (place on the hero, cm), T (seconds), N (world normal), and from COMMON: n (normal as the camera sees it),
s (bands of shine sliding over the shape, as MU does it) and rim (the edges). It returns the light to add.
"""
import unreal

COMMON = """float3 n = normalize(mul(normalize(N), (float3x3)ResolvedView.TranslatedWorldToView));
float a = n.x * 1.1 + n.y * 0.7, b = n.x * -0.8 + n.y * 1.3;
float s = pow(0.5 + 0.5 * sin(6.283 * (a - T * 0.35)), 7.0) + 0.55 * pow(0.5 + 0.5 * sin(6.283 * (b + T * 0.22 + 0.3)), 9.0);
float rim = pow(1.0 - saturate(abs(n.z)), 3.0);
"""
GLOWS = {
    # threads of light like the sun on the sea floor, about 16 cm apart
    "M_RareGlow": """float2 q = float2(P.x + P.y, P.z) / 16.0;
float w = 0.0;
for (int i = 0; i < 3; i++)
{
    q += float2(sin(q.y * 1.7 + T * 0.9 + i), cos(q.x * 1.5 - T * 0.7 + i * 2.0)) * 0.6;
    w += abs(sin(q.x + q.y));
}
w = pow(saturate(1.0 - w / 3.0), 3.0);
return float3(0.15, 0.75, 1.0) * (w * 1.5 + s * 0.25 + rim * 0.5);""",
}
PATH = "/Game/Items"
lib = unreal.MaterialEditingLibrary


def build(name, code):
    material = unreal.load_asset(f"{PATH}/{name}") or unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(material)
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("used_with_skeletal_mesh", True)
    light = lib.create_material_expression(material, unreal.MaterialExpressionCustom, -300, 0)
    light.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs = []
    for key in "PTN":
        entry = unreal.CustomInput()
        entry.set_editor_property("input_name", key)
        inputs.append(entry)
    light.set_editor_property("inputs", inputs)
    light.set_editor_property("code", COMMON + code)
    # measured from the hero, so the ripples stay on the armor while he runs
    place = lib.create_material_expression(material, unreal.MaterialExpressionSubtract, -600, 0)
    lib.connect_material_expressions(lib.create_material_expression(material, unreal.MaterialExpressionWorldPosition, -900, 0), "", place, "A")
    lib.connect_material_expressions(lib.create_material_expression(material, unreal.MaterialExpressionActorPositionWS, -900, 150), "", place, "B")
    lib.connect_material_expressions(place, "", light, "P")
    lib.connect_material_expressions(lib.create_material_expression(material, unreal.MaterialExpressionTime, -600, 200), "", light, "T")
    lib.connect_material_expressions(lib.create_material_expression(material, unreal.MaterialExpressionPixelNormalWS, -600, 300), "", light, "N")
    # The camera's exposure is taken out, so the light looks the same in the sun, at night and in the inventory picture.
    seen = lib.create_material_expression(material, unreal.MaterialExpressionEyeAdaptationInverse, 0, 0)
    lib.connect_material_expressions(light, "", seen, "LightValueInput")
    lib.connect_material_property(seen, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    print("built", material.get_path_name())


for glow, text in GLOWS.items():
    build(glow, text)
