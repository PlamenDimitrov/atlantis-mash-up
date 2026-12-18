"""Imports the swim clips built by build_swim.py as animations on Manny's skeleton. Run in the open editor, Play stopped."""
import unreal

REPO = r"D:\Projects\atlantismashup"
SKELETON = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
DEST = "/Game/Characters/Mannequins/Anims/Swim"
done = []
for name in ("AN_Swim", "AN_SwimIdle"):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", False)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_animations", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
    ui.set_editor_property("skeleton", unreal.load_asset(SKELETON))
    ui.anim_sequence_import_data.set_editor_property("import_uniform_scale", 1.0)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", rf"{REPO}\game\characters\manny\swim\{name}.fbx")
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("options", ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    a = unreal.load_asset(f"{DEST}/{name}")
    done.append((name, a.get_editor_property("sequence_length") if a else None))
done
