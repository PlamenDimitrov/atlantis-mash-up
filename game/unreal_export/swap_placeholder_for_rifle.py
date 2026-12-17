"""Imports the male Rifle LOD0 FBX into Unreal and puts it in L_LandCity in place of the
placeholder Medic skeletal mesh. The placeholder Warrior is left alone.

Run headless from the repository root (close the level in the editor first, or it will not see the save):

  "D:\\Program Files\\Unreal data\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" "D:\\Projects\\atlantismashup\\unreal\\AtlantisMashUp\\AtlantisMashUp.uproject" -ExecutePythonScript="D:\\Projects\\atlantismashup\\game\\unreal_export\\swap_placeholder_for_rifle.py" -unattended -nop4 -nosplash -NullRHI

It saves the level file only when every step succeeds. Re-running it is safe.
"""
import os

import unreal

FBX = r"D:\Projects\atlantismashup\game\characters\rifle\rifle_male_LOD0.fbx"
DEST = "/Game/Characters/RifleMale"
MAP_PATH = "/Game/Maps/L_LandCity"
PLACEHOLDER_LABEL = "SK_Medic_Male"
RIFLE_LABEL = "SK_RifleMale"


def import_fbx():
    existing = f"{DEST}/rifle_male_LOD0"
    if unreal.EditorAssetLibrary.does_asset_exist(existing):
        return existing
    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", True)
    options.set_editor_property("import_animations", False)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("create_physics_asset", True)
    task = unreal.AssetImportTask()
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", "rifle_male_LOD0")
    task.set_editor_property("save", True)
    task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not unreal.EditorAssetLibrary.does_asset_exist(existing):
        raise RuntimeError(f"Import failed, {existing} was not created. Check the Output Log.")
    return existing


def main():
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world is None or world.get_name() != "L_LandCity":
        unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)

    asset_path = import_fbx()
    mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"{asset_path} is not a skeletal mesh")

    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    placeholder = None
    for actor in sub.get_all_level_actors():
        if actor.get_actor_label() == PLACEHOLDER_LABEL:
            placeholder = actor
            break
    if placeholder is None:
        raise RuntimeError(f"No actor labelled {PLACEHOLDER_LABEL} in L_LandCity")

    loc = placeholder.get_actor_location()
    sub.destroy_actor(placeholder)

    rifle = sub.spawn_actor_from_class(unreal.SkeletalMeshActor, loc, unreal.Rotator(0.0, 0.0, 0.0))
    rifle.set_actor_label(RIFLE_LABEL)
    rifle.skeletal_mesh_component.set_skeletal_mesh_asset(mesh)
    unreal.log(f"Replaced {PLACEHOLDER_LABEL} with {RIFLE_LABEL} at {loc}")

    saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"SAVE_DIRTY {saved}")


main()
