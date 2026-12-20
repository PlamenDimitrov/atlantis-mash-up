"""Import the NPC meshes and create the client menu and Water City II levels in Unreal."""
from pathlib import Path

import unreal

ROOT = Path(__file__).resolve().parents[2]
NPC = "/Game/Characters/NPC"
MAP = "/Game/Maps/L_WaterCity2"
MENU = "/Game/Maps/L_ClientMenu"
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()


def mesh(path, dest):
    task = unreal.AssetImportTask()
    options = unreal.FbxImportUI()
    options.set_editor_property("automated_import_should_detect_type", False)
    options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    data = options.static_mesh_import_data
    data.set_editor_property("combine_meshes", True)
    data.set_editor_property("auto_generate_collision", False)
    task.set_editor_property("options", options)
    task.set_editor_property("filename", str(path))
    task.set_editor_property("destination_path", dest)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    tools.import_asset_tasks([task])
    return unreal.load_asset(dest + "/" + path.stem)


def material(name, color, metallic=0, glow=False):
    path = NPC + "/M_" + name
    mat = unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(
        "M_" + name, NPC, unreal.Material, unreal.MaterialFactoryNew())
    edits = unreal.MaterialEditingLibrary
    edits.delete_all_material_expressions(mat)
    rgb = edits.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    rgb.set_editor_property("constant", unreal.LinearColor(*color, 1))
    edits.connect_material_property(rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        edits.connect_material_property(rgb, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    metal = edits.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
    metal.set_editor_property("r", metallic)
    edits.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    return mat


palette = {
    "BrushedBronze": ((0.54, 0.30, 0.09), 0.68),
    "PatinatedMetal": ((0.065, 0.16, 0.18), 0.56),
    "HarborBlue": ((0.025, 0.14, 0.31), 0.15),
    "BeaconGlass": ((0.025, 0.78, 0.95), 0.24, True),
    "CarvedStone": ((0.19, 0.29, 0.31), 0.10),
    "WeatheredSkin": ((0.46, 0.24, 0.13),),
}
palette = {name: material(name, *args) for name, args in palette.items()}
for name in ("SM_VaultKeeper", "SM_CommanderKaelen"):
    model = mesh(ROOT / "game/characters/npc" / (name + ".fbx"), NPC)
    for index, slot in enumerate(model.static_materials):
        mat = palette[str(slot.material_slot_name)]
        model.set_material(index, mat)
    assets.save_loaded_asset(model, False)
assets.save_directory(NPC, False)

if not assets.does_asset_exist(MENU):
    assert levels.new_level(MENU)
    assert levels.save_current_level()

if not assets.does_asset_exist(MAP):
    terrain = mesh(ROOT / "game/maps/watercity2/SM_WaterCity2_Seabed.fbx", "/Game/Props/WaterCity2")
    terrain.get_editor_property("body_setup").set_editor_property(
        "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assets.save_loaded_asset(terrain, False)
    assert levels.new_level(MAP)
    vec = unreal.Vector
    floor = actors.spawn_actor_from_class(unreal.StaticMeshActor, vec())
    floor.static_mesh_component.set_static_mesh(terrain)
    floor.static_mesh_component.set_material(0, unreal.load_asset("/Game/Shared/Materials/MI_Sand_Dark"))
    floor.static_mesh_component.set_collision_profile_name("BlockAll")
    floor.set_actor_label("Water City II - walkable seabed")
    bottom = actors.spawn_actor_from_class(unreal.StaticMeshActor, vec(0, 0, -240))
    bottom.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    bottom.static_mesh_component.set_material(0, unreal.load_asset("/Game/Shared/Materials/MI_Stone_Dark"))
    bottom.static_mesh_component.set_collision_profile_name("NoCollision")
    bottom.set_actor_scale3d(vec(256, 256, 1))
    bottom.set_actor_label("Water City II - deep water")
    actors.spawn_actor_from_class(unreal.PlayerStart, vec(-10800, -11100, 115))
    sun = actors.spawn_actor_from_class(unreal.DirectionalLight, vec(0, 0, 1000), unreal.Rotator(0, -45, 40))
    sun.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("intensity", 2.5)
    fog = actors.spawn_actor_from_class(unreal.ExponentialHeightFog, vec(0, 0, -200))
    fog.component.set_editor_property("fog_density", 0.014)
    fog.component.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.06, 0.29, 0.39, 1))
    assert levels.save_current_level()
