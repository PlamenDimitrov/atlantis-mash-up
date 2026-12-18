"""Imports a hero built by build_manny_trial.py as a skeletal mesh on Manny's skeleton, with its 3 LODs.

Run it in the open editor (Play stopped), for example through unreal-mcp: set HEROES, then exec this file.
Creates /Game/Characters/<Folder>/Manny/SKM_<Name>_Manny and gives it the hero's existing palette material.
"""
import unreal

REPO = r"D:\Projects\atlantismashup"
SKELETON = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
# hero folder in game/characters, file name, Unreal folder, asset name, material
HEROES = [("warrior", "warrior_male", "Warrior", "SKM_Warrior_Manny", "/Game/Characters/Warrior/M_Warrior"),
          ("medic", "medic_female", "Medic", "SKM_Medic_Manny", "/Game/Characters/Medic/M_Medic"),
          ("mage", "mage_female", "MageFemale", "SKM_MageFemale_Manny", "/Game/Characters/MageFemale/M_MageFemale")]


def task(path, folder, name, ui):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", path)
    t.set_editor_property("destination_path", folder)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", ui)
    return t


def import_hero(src, file, folder, asset, material):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("skeleton", unreal.load_asset(SKELETON))
    dest = f"/Game/Characters/{folder}/Manny"
    base = rf"{REPO}\game\characters\{src}\manny\{file}_manny_LOD"
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task(base + "0.fbx", dest, asset, ui)])
    mesh = unreal.load_asset(f"{dest}/{asset}")
    sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for lod in (1, 2):
        sub.import_lod(mesh, lod, base + f"{lod}.fbx")
    mat = unreal.load_asset(material)
    slots = []
    for slot in mesh.materials:
        slot.set_editor_property("material_interface", mat)
        slots.append(slot)
    mesh.set_editor_property("materials", slots)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return asset, sub.get_lod_count(mesh), mesh.get_editor_property("skeleton").get_name()


result = [import_hero(*h) for h in HEROES]
