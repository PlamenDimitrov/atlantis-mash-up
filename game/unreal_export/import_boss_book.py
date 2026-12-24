"""Imports the boss book's pictures (build_boss_book_art.py) into /Game/UI/Monsters. Run in the open editor or headless."""
import glob, os, unreal
ROOT = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "..", "game", "ui"))
files = [(p, "T_Monster_" + os.path.splitext(os.path.basename(p))[0]) for p in glob.glob(os.path.join(ROOT, "monsters", "*.png"))]
files.append((os.path.join(ROOT, "effects", "effects.png"), "T_Effects"))
files = files[PART] if "PART" in globals() else files          # PART = slice(0, 40): some of them
for path, name in files:
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = path, "/Game/UI/Monsters", name
    task.automated = task.replace_existing = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.load_asset("/Game/UI/Monsters/" + name)
    texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)      # drawn from 60 px up
    texture.set_editor_property("filter", unreal.TextureFilter.TF_TRILINEAR)
    texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
    texture.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture, False)
str(len(files))
