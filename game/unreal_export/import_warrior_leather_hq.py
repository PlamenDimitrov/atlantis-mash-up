"""Imports the Warrior's grade 0 leather set and his head in high detail, from blender/warrior/grade0/armor-set-v6/.

Run in the open editor (Play stopped), through unreal-mcp: exec this file with __file__ set. Creates
/Game/Items/WarriorHQ/SKM_Warrior_<Head, Armor_G0, Pants_G0, Gloves_G0, Boots_G0> (LOD1 reduced to half, LOD2 by hand) with
T_Warrior_Leather and M_Warrior_Leather. HeroGear shows them on the High quality preset.
"""
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "..", "blender", "warrior", "grade0", "armor-set-v6")
DEST = "/Game/Items/WarriorHQ"
E = unreal.EditorAssetLibrary
gear = {}      # the helpers of import_gear.py, without the import it runs
exec(open(os.path.join(HERE, "import_gear.py"), encoding="utf-8").read().split("\ndone = []")[0], gear)


def load(file, name, options=None):
    task = unreal.AssetImportTask()
    for key, value in (("filename", os.path.normpath(os.path.join(SOURCE, file))), ("destination_path", DEST), ("destination_name", name),
                       ("replace_existing", True), ("automated", True), ("save", False)):
        task.set_editor_property(key, value)
    if options:
        task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not task.imported_object_paths:
        raise RuntimeError(f"Unable to import {file}")
    return unreal.load_asset(f"{DEST}/{name}")


texture = load("palette.png", "T_Warrior_Leather")
texture.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
E.save_loaded_asset(texture)
if not E.does_asset_exist(DEST + "/M_Warrior_Leather"):
    E.duplicate_asset("/Game/Items/Warrior/M_Warrior_Gear", DEST + "/M_Warrior_Leather")
material = unreal.load_asset(DEST + "/M_Warrior_Leather")
for node in unreal.MaterialEditingLibrary.get_material_expressions(material):
    if isinstance(node, unreal.MaterialExpressionTextureSample):
        node.set_editor_property("texture", texture)
unreal.MaterialEditingLibrary.recompile_material(material)
E.save_loaded_asset(material)

options = unreal.FbxImportUI()
for key, value in (("import_mesh", True), ("import_as_skeletal", True), ("automated_import_should_detect_type", False),
                   ("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH), ("import_materials", False),
                   ("import_textures", False), ("import_animations", False), ("skeleton", unreal.load_asset(gear["SKELETON"]))):
    options.set_editor_property(key, value)
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
done = []
for part, name in (("head", "Head"), ("armor_g0", "Armor_G0"), ("pants_g0", "Pants_G0"), ("gloves_g0", "Gloves_G0"), ("boots_g0", "Boots_G0")):
    mesh = load(f"warrior_male_{part}_hq.fbx", f"SKM_Warrior_{name}", options)
    gear["build_hq_lods"](editor, mesh, os.path.normpath(os.path.join(SOURCE, f"warrior_male_{part}_hq_lod2.fbx")))
    gear["assign_palette"](mesh, material)
    if not E.save_loaded_asset(mesh):
        raise RuntimeError(f"Unable to save {name}")
    done.append((name, mesh.skeleton.get_name(), [editor.get_num_verts(mesh, i) for i in range(editor.get_lod_count(mesh))]))
str(done)
