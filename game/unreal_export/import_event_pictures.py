"""Imports the pictures of the events window (game/ui/events) into /Game/UI/Events. Run in the open editor, Play stopped."""
import glob
import os

import unreal

for path in glob.glob(r"D:\Projects\atlantismashup\game\ui\events\*.png"):
    name = "T_Event_" + os.path.splitext(os.path.basename(path))[0].capitalize()
    task = unreal.AssetImportTask()
    for k, v in (("filename", path), ("destination_path", "/Game/UI/Events"), ("destination_name", name), ("automated", True), ("replace_existing", True)):
        task.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.load_asset("/Game/UI/Events/" + name)
    texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    texture.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture, False)
