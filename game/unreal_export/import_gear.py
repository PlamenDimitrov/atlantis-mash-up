"""Imports the items built by build_gear.py as skeletal meshes on Manny's skeleton.

Run in the open editor (Play stopped), for example through unreal-mcp: exec this file.
Creates /Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade> (the head as SKM_<Hero>_Head) with a copy of the hero's palette material that uses the gear palette (T_<Hero>_GearPalette).
HeroGear.cpp finds them by these names.
"""
import glob
import os
import re
import copy

import unreal

REPO = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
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


def set_screen_size(editor, mesh, lod, size):
    properties = dict(editor.get_lod_properties(mesh, lod))
    properties["ScreenSize"] = f"(Default={size:.6f})"
    editor.set_lod_properties(mesh, lod, properties)


def build_hq_lods(editor, mesh, lod2_file, keep=0.5):
    # Create or replace LOD1 alone, then import the unchanged authored LOD2.
    while editor.get_lod_count(mesh) > 1:
        editor.remove_lod(mesh, editor.get_lod_count(mesh) - 1)
    if not editor.regenerate_lod(mesh, 2, False, False):
        raise RuntimeError(f"Unable to create HQ LOD1 for {mesh.get_name()}")
    reduction = dict(editor.get_lod_properties(mesh, 1))
    reduction["ReductionSettings"] = (
        "(BaseLOD=0,TerminationCriterion=SMTC_NumOfTriangles,"
        f"NumOfTrianglesPercentage={keep:.6f},NumOfVertPercentage=1.000000,"
        "MaxNumOfTriangles=4294967295,MaxNumOfVerts=4294967295)"
    )
    reduction["ScreenSize"] = "(Default=0.500000)"
    editor.set_lod_properties(mesh, 1, reduction)
    if not editor.regenerate_lod(mesh, 2, False, False):
        raise RuntimeError(f"Unable to reduce HQ LOD1 for {mesh.get_name()}")
    if editor.import_lod(mesh, 2, lod2_file) != 2:
        raise RuntimeError(f"Unable to import authored LOD2 for {mesh.get_name()}")
    set_screen_size(editor, mesh, 2, 0.25)


def assign_palette(mesh, material):
    # FBX LODs can have different imported slot names. Every section still
    # uses the same palette material, including slots added during import.
    slots = [copy.copy(slot) for slot in mesh.materials]
    for slot in slots:
        slot.material_interface = material
    mesh.set_editor_property("materials", slots)


def import_item(path, folder, name, material, hq=False, hq_in_place=False):
    lod_files = [f"{os.path.splitext(path)[0]}_lod{i}.fbx" for i in (1, 2)]
    custom_lods = any(os.path.isfile(file) for file in lod_files)
    if (custom_lods or folder == "Rifle") and not all(os.path.isfile(file) for file in lod_files):
        raise RuntimeError(f"{name} needs both authored LOD files")
    destination = "RifleHQ" if hq and not hq_in_place else folder
    source = f"{os.path.splitext(path)[0]}_hq.fbx" if hq else path
    if not os.path.isfile(source):
        raise RuntimeError(f"Missing {source}")
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("skeleton", unreal.load_asset(SKELETON))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source)
    task.set_editor_property("destination_path", f"/Game/Items/{destination}")
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("options", ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.load_asset(f"/Game/Items/{destination}/{name}")
    if not task.imported_object_paths or mesh is None:
        raise RuntimeError(f"Unable to import {source}")
    mat = unreal.load_asset(material)
    editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    if hq:
        build_hq_lods(editor, mesh, lod_files[1])
    elif custom_lods:
        for lod, (file, screen) in enumerate(zip(lod_files, (0.50, 0.25)), start=1):
            if editor.import_lod(mesh, lod, file) != lod:
                raise RuntimeError(f"Unable to import {file} into {name}")
            set_screen_size(editor, mesh, lod, screen)
    else:
        editor.regenerate_lod(mesh, 3, False, False)
    assign_palette(mesh, mat)
    if not unreal.EditorAssetLibrary.save_loaded_asset(mesh):
        raise RuntimeError(f"Unable to save {name}")
    counts = [editor.get_num_verts(mesh, lod) for lod in range(editor.get_lod_count(mesh))]
    unreal.log(f"{name} vertices per LOD: {counts}")
    return name, counts


def gear_material(src, prefix, folder, material):
    """The hero's material with the gear palette texture (the hero's palette plus the leather colours of grade 0)."""
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(REPO, "game", "characters", src, "gear", f"{prefix}_gear_palette.png"))
    task.set_editor_property("destination_path", f"/Game/Items/{folder}")
    task.set_editor_property("destination_name", f"T_{folder}_GearPalette")
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    tools.import_asset_tasks([task])
    tex = unreal.load_asset(f"/Game/Items/{folder}/T_{folder}_GearPalette")
    tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    path = f"/Game/Items/{folder}/M_{folder}_Gear"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.duplicate_asset(material, path)
    mat = unreal.load_asset(path)
    for node in unreal.MaterialEditingLibrary.get_material_expressions(mat):
        if isinstance(node, unreal.MaterialExpressionTextureSample):
            node.set_editor_property("texture", tex)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(f"/Game/Items/{folder}/T_{folder}_GearPalette", False)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return path


done = []
hq = globals().get("RIFLE_HQ", False)
hq_in_place = globals().get("RIFLE_HQ_IN_PLACE", False)
for src, prefix, folder, material in HEROES:
    if hq and src != "rifle":
        continue
    if "ONLY" in globals() and src != ONLY:
        continue
    current_material = f"/Game/Items/{folder}/M_{folder}_Gear"
    material = (current_material if hq and unreal.EditorAssetLibrary.does_asset_exist(current_material)
                else gear_material(src, prefix, folder, material))
    pattern = os.path.join(REPO, "game", "characters", src, "gear", f"{prefix}_*.fbx")
    for fbx in sorted(glob.glob(pattern)):
        item = os.path.basename(fbx)[len(prefix) + 1:-4]
        if re.search(r"(?:_lod[0-9]+|_hq)$", item):
            continue
        # the water rifle is fitted and imported on its own, and is the HQ G1 weapon: nothing here may replace it
        if item == "water_rifle" or (hq and item == "weapon_g1"):
            continue
        done.append(import_item(fbx, folder, asset_name(folder, item), material, hq, hq_in_place))
str(done)
