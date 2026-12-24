"""Imports the painted Land City monsters, and those of the Under-Labyrinth, Meridian, Port Mercy, Cinder Forum, Ravnsfjord and Hinokawa that share their skeletons, from blender/mobs/<name>/ into /Game/Characters/Mobs/<Name>/, over the old palette models.
Run in the open editor, Play stopped. ONLY = {"faun", ...} imports some. LOD1 is reduced to 75 % by Unreal, LOD2 is made by hand.
Skeletons and clips stay: Manny for the two-legged, SK_Quadruped for the beasts. Sizes in the game: Breeds in Mobs.cpp."""
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "..", "blender", "mobs")
ROOT = "/Game/Characters/Mobs"
BEASTS = ("nemean_hound", "chimera", "elder_chimera", "cetus", "gear_hound", "ember_hound", "magma_bull", "ash_lion", "nine_tail_fox", "ice_wolf", "alpha_direwolf", "ice_bear", "mammoth_rider")
NAMES = ("faun", "dryad", "treant", "labyrinth_guard", "bull_fighter", "minotaur", "rock_troll", "stone_golem", "mountain_ogre", "cyclops",
         "bronze_hoplite", "crystal_satyr", "drowned_oarsman", "maze_spectre", "minotaur_slave", "crypt_captain", "lantern_ferryman", "chainbreaker",
         "clockwork_centurion", "furnace_cyclops", "oracle_of_hades", "labyrinth_overseer", "talos",
         "wind_up_soldier", "gear_rat", "lamplighter", "porcelain_dancer", "chimney_stalker", "brass_constable", "toy_general", "organ_player", "iron_coachman",
         "glass_alchemist", "pendulum_executioner", "twin_duellist", "tower_guard", "puppet_mistress", "other_hero", "the_clockmaker",
         "powder_monkey", "aether_musketeer", "harbor_deckhand", "bilge_brute", "barnacle_diver", "ironclad_bosun", "harpooner_queen", "cannon_carrier", "drowned_surgeon", "coral_hulk", "siren_of_the_wreck", "anchor_knight", "quartermaster_hook", "first_mate_vance", "customs_judge", "the_figurehead", "captain_dreadtide",
         "cinder_imp", "ash_legionary", "lava_slinger", "arena_netter", "hellfire_crusader", "pit_champion", "ash_centurion", "vestal_of_embers", "chariot_breaker", "forge_golem", "praetorian_of_cinders", "beastmaster", "forge_master_ignis", "gladiator_of_ash",
         "ashigaru_gunner", "ronin", "kitsune_inquisitor", "kappa", "steam_oni", "matchlock_captain", "tengu_swordmaster", "bell_monk", "bamboo_shinobi", "clockwork_samurai", "thunder_drummer", "bone_giant", "lady_of_the_red_moon", "demon_shogun",
         "fjord_reaver", "frozen_oarsman", "raven_shaman", "shield_maiden", "frost_troll", "berserker_bjorn", "rune_carver", "draugr_captain", "raven_mother", "hearth_guard", "hels_ferrywoman", "frost_giant", "jarl_ragnar") + BEASTS
E, L = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
gear = {}      # the helpers of import_gear.py, without the import it runs
exec(open(os.path.join(HERE, "import_gear.py"), encoding="utf-8").read().split("\ndone = []")[0], gear)
tools = unreal.AssetToolsHelpers.get_asset_tools()
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)


def load(file, folder, name, options=None):
    task = unreal.AssetImportTask()
    for key, value in (("filename", os.path.normpath(file)), ("destination_path", folder), ("destination_name", name),
                       ("replace_existing", True), ("automated", True), ("save", False)):
        task.set_editor_property(key, value)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    if not task.imported_object_paths:
        raise RuntimeError(f"Unable to import {file}")
    return unreal.load_asset(f"{folder}/{name}")


def paint(name, pascal, folder):
    pictures = [load(os.path.join(SOURCE, name, name + end + ".png"), folder, f"T_{pascal}{label}") for end, label in (("", ""), ("_glow", "_Glow"))]
    for one in pictures:
        one.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
        E.save_loaded_asset(one)
    path = f"{folder}/M_{pascal}_Painted"
    if E.does_asset_exist(path):
        return unreal.load_asset(path)
    material = tools.create_asset(f"M_{pascal}_Painted", folder, unreal.Material, unreal.MaterialFactoryNew())
    L.set_material_usage(material, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    base, mask = (L.create_material_expression(material, unreal.MaterialExpressionTextureSample, -700, y) for y in (0, 300))
    base.set_editor_property("texture", pictures[0])
    mask.set_editor_property("texture", pictures[1])
    L.connect_material_property(base, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    light = L.create_material_expression(material, unreal.MaterialExpressionMultiply, -400, 200)
    L.connect_material_expressions(base, "RGB", light, "A")
    L.connect_material_expressions(mask, "R", light, "B")
    L.connect_material_property(light, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for value, where, y in ((0.75, unreal.MaterialProperty.MP_ROUGHNESS, 450), (0.2, unreal.MaterialProperty.MP_SPECULAR, 550)):
        node = L.create_material_expression(material, unreal.MaterialExpressionConstant, -400, y)
        node.set_editor_property("r", value)
        L.connect_material_property(node, "", where)
    L.recompile_material(material)
    E.save_loaded_asset(material)
    return material


done = []
for name in NAMES:
    if name not in (globals().get("ONLY") or NAMES):
        continue
    pascal = "".join(p.capitalize() for p in name.split("_"))
    folder = f"{ROOT}/{pascal}"
    skeleton = unreal.load_asset(f"{ROOT}/Beasts/SK_Quadruped" if name in BEASTS else gear["SKELETON"])
    options = unreal.FbxImportUI()
    for key, value in (("import_mesh", True), ("import_as_skeletal", True), ("automated_import_should_detect_type", False),
                       ("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH), ("import_materials", False),
                       ("import_textures", False), ("import_animations", False), ("skeleton", skeleton)):
        options.set_editor_property(key, value)
    options.skeletal_mesh_import_data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    material = paint(name, pascal, folder)
    file = os.path.join(SOURCE, name, name + "_hq")
    old = unreal.load_asset(f"{folder}/SKM_{pascal}") if E.does_asset_exist(f"{folder}/SKM_{pascal}") else None
    if old and old.skeleton != skeleton:
        E.delete_asset(f"{folder}/SKM_{pascal}")      # an import over a model keeps its old skeleton
    old = None
    mesh = load(file + ".fbx", folder, f"SKM_{pascal}", options)
    gear["build_hq_lods"](editor, mesh, os.path.normpath(file + "_lod2.fbx"), 0.75)
    gear["assign_palette"](mesh, material)
    if not E.save_loaded_asset(mesh):
        raise RuntimeError(f"Unable to save {name}")
    box = mesh.get_bounds()
    done.append((pascal, mesh.skeleton.get_name(), [editor.get_num_verts(mesh, i) for i in range(editor.get_lod_count(mesh))],
                 round(box.origin.z - box.box_extent.z), round(box.origin.z + box.box_extent.z)))
unreal.log("MOBSIN " + str(done))
str(done)
