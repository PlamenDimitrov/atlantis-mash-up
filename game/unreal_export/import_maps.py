"""Imports the painted maps (game/ui/maps, made by paint_maps.py) into /Game/UI/Maps."""
import glob
import os

import unreal

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ui", "maps")
for path in glob.glob(os.path.join(SRC, "*.png")):
    name = "T_Map_" + os.path.splitext(os.path.basename(path))[0]
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.abspath(path))
    task.set_editor_property("destination_path", "/Game/UI/Maps")
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.load_asset("/Game/UI/Maps/" + name)
    texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
    texture.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture, False)
    print(name, texture.blueprint_get_size_x(), texture.blueprint_get_size_y())
