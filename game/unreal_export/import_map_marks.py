"""Imports the marks of mobs, elites and bosses for the game's maps (game/ui/map-marks) into /Game/UI/MapMarks."""
import os

import unreal

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ui", "map-marks")
for name in ("mob", "elite", "boss", "arena", "rank"):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.abspath(os.path.join(SRC, name + ".png")))
    task.set_editor_property("destination_path", "/Game/UI/MapMarks")
    task.set_editor_property("destination_name", "T_Mark_" + name.capitalize())
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.load_asset("/Game/UI/MapMarks/T_Mark_" + name.capitalize())
    texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)   # drawn at 20 to 40 px
    texture.set_editor_property("filter", unreal.TextureFilter.TF_TRILINEAR)
    texture.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture, False)
