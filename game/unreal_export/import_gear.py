"""Imports the items built by build_gear.py as skeletal meshes on Manny's skeleton.

Run in the open editor (Play stopped), for example through unreal-mcp: exec this file.
Creates /Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade> (the head as SKM_<Hero>_Head) with the hero's palette material.
HeroGear.cpp finds them by these names.
"""
import glob
import os

import unreal

REPO = r"D:\Projects\atlantismashup"
SKELETON = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
# game/characters folder, file name prefix, Unreal folder, material
HEROES = [("rifle", "rifle_male", "Rifle", "/Game/Characters/RifleMale/M_RifleMale"),
          ("mage", "mage_female", "Mage", "/Game/Characters/MageFemale/M_MageFemale"),
          ("warrior", "warrior_male", "Warrior", "/Game/Characters/Warrior/M_Warrior"),
          ("medic", "medic_female", "Medic", "/Game/Characters/Medic/M_Medic")]


def asset_name(folder, item):
    if item == "head":
        return f"SKM_{folder}_Head"
    slot, grade = item.rsplit("_", 1)
    return f"SKM_{folder}_{slot.capitalize()}_{grade.upper()}"


def import_item(path, folder, name, material):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("skeleton", unreal.load_asset(SKELETON))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", path)
    task.set_editor_property("destination_path", f"/Game/Items/{folder}")
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("options", ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.load_asset(f"/Game/Items/{folder}/{name}")
    mat = unreal.load_asset(material)
    slots = []
    for slot in mesh.materials:
        slot.set_editor_property("material_interface", mat)
        slots.append(slot)
    mesh.set_editor_property("materials", slots)
    unreal.EditorAssetLibrary.save_asset(f"/Game/Items/{folder}/{name}", False)
    return name


done = []
for src, prefix, folder, material in HEROES:
    if "ONLY" in globals() and src != ONLY:
        continue
    for fbx in sorted(glob.glob(rf"{REPO}\game\characters\{src}\gear\{prefix}_*.fbx")):
        item = os.path.basename(fbx)[len(prefix) + 1:-4]
        done.append(import_item(fbx, folder, asset_name(folder, item), material))
result = done
