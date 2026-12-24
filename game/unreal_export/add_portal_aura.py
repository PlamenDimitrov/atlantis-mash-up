"""A moving green aura on every portal of the open level: a swirl with rings on the ground and light rising around it.
The movement is in the materials (no code, no ticking). Run in the open editor, Play stopped; then save the level.
Safe to run again."""
import unreal

DEST = "/Game/Props/LandCity"
PORTALS = ("LC_Portal_0", "LC_Portal_1", "LC_LakePortal", "LC_LabyrinthPortal", "WC_ReturnPortal", "UL_Portal_City", "UL_Portal_WayOut", "MD_Portal_City", "MD_Portal_WayOut",
           "CF_Portal_City", "CF_Portal_WayOut", "RF_Portal_City", "RF_Portal_WayOut", "HK_Portal_City", "HK_Portal_WayOut", "PT_Portal_City", "PT_Portal_WayOut")
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary


def aura(name, code):
    path = f"{DEST}/{name}"
    mat = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if mat:
        return mat
    mat = tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("two_sided", False)
    nodes = [("P", unreal.MaterialExpressionWorldPosition), ("C", unreal.MaterialExpressionObjectPositionWS),
             ("N", unreal.MaterialExpressionVertexNormalWS), ("T", unreal.MaterialExpressionTime)]
    custom = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -300, 0)
    inputs = []
    for pin, _ in nodes:
        i = unreal.CustomInput()
        i.set_editor_property("input_name", pin)
        inputs.append(i)
    custom.set_editor_property("inputs", inputs)
    custom.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    custom.set_editor_property("code", code)
    for y, (pin, cls) in enumerate(nodes):
        n = lib.create_material_expression(mat, cls, -600, y * 120)
        lib.connect_material_expressions(n, "", custom, pin)
    lib.connect_material_property(custom, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return mat


ground = aura("M_LC_AuraGround", """
float2 p = (P.xy - C.xy) / 220.0;
float r = length(p), a = atan2(p.y, p.x);
float swirl = pow(saturate(0.5 + 0.5 * sin(a * 3.0 + r * 9.0 - T * 4.0)), 3.0);
float ring = pow(frac(r * 2.0 - T * 0.9), 4.0);
float edge = saturate((1.0 - r) * 4.0) * saturate((r - 0.15) * 4.0);
return float3(0.08, 1.0, 0.22) * (swirl * 0.9 + ring * 1.4) * edge * saturate(N.z);
""")
column = aura("M_LC_AuraColumn", """
float2 p = P.xy - C.xy;
float a = atan2(p.y, p.x) / 6.2832;
float h = saturate((P.z - C.z) / 260.0 + 0.5);
float band = pow(frac(h * 2.0 - T * 0.8 + a * 3.0), 3.0);
return float3(0.05, 1.0, 0.2) * (0.12 + band * 0.9) * (1.0 - h) * (1.0 - abs(N.z));
""")

actors = {a.get_actor_label(): a for a in unreal.EditorLevelLibrary.get_all_level_actors()}
done = []
for name in PORTALS:
    portal = actors.get(name)
    if not portal:
        continue
    at = portal.get_actor_location()
    for suffix, mat, z, scale in (("_AuraGround", ground, 12.0, (4.4, 4.4, 0.02)), ("_AuraColumn", column, 130.0, (3.2, 3.2, 2.6))):
        label = name + suffix
        a = actors.get(label) or unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, at)
        a.set_actor_label(label)
        a.set_actor_location(unreal.Vector(at.x, at.y, at.z + z), False, False)
        c = a.static_mesh_component
        c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder"))
        c.set_material(0, mat)
        c.set_collision_profile_name("NoCollision")
        c.set_editor_property("can_ever_affect_navigation", False)
        c.set_cast_shadow(False)
        a.set_actor_scale3d(unreal.Vector(*scale))
    done.append(name)
result = done
