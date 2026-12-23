"""Imports the skill menu's pictures (build_skill_menu_art.py) into /Game/UI/SkillMenu. Run in the open editor or headless."""
import os, unreal
ROOT = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "..", "game", "ui", "skill-menu"))
for name in ("T_SkillMenu", "T_SkillIcons"):
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = os.path.join(ROOT, name + ".png"), "/Game/UI/SkillMenu", name
    task.automated = task.replace_existing = task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.load_asset("/Game/UI/SkillMenu/" + name)
    texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
    texture.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture)
