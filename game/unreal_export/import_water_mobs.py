"""Imports the 14 painted Water City monsters and, of the Under-Labyrinth, the two scarabs, Cerberon and the Gear Gorgon, of Meridian the Clock Spider and the Midnight Bell: model, texture and glow from blender/mobs/<name>/, their four clips from
game/characters/mobs/anims/water/ (build_water_mob_clips.py). Creates /Game/Characters/Mobs/<Name>/SKM_<Name>, AN_<Name>_<Clip>; each has its
own skeleton. Run in the open editor, Play stopped. ONLY = {"kraken", ...} imports some."""
import os
import unreal

HERE = r"D:\Projects\atlantismashup\game\unreal_export"
CLIPS = r"D:\Projects\atlantismashup\game\characters\mobs\anims\water"
WATER = ("reef_piranha", "spikeback_puffer", "razor_barracuda", "lancer_swordfish", "venom_lionfish", "thornback_ray", "trench_moray",
         "ironshell_crab", "hammerhead_crusher", "storm_eel", "abyss_angler", "magma_gulper", "old_ironjaw", "kraken",
         "labyrinth_scarab", "scarab_matriarch", "cerberon", "gear_gorgon", "clock_spider", "midnight_bell", "salamander_queen", "lantern_ghost", "spider_bride", "river_dragon", "old_barnacle", "frost_serpent")
land = {"__file__": os.path.join(HERE, "import_painted_mobs.py")}      # load(), paint() and the LOD helpers, without its import
exec(open(land["__file__"], encoding="utf-8").read().split("\ndone = []")[0], land)
E, editor, gear = land["E"], land["editor"], land["gear"]
report = []
for name in WATER:
    if name not in (globals().get("ONLY") or WATER):
        continue
    pascal = "".join(p.capitalize() for p in name.split("_"))
    folder = f"{land['ROOT']}/{pascal}"
    ui = unreal.FbxImportUI()
    for key, value in (("import_mesh", True), ("import_as_skeletal", True), ("automated_import_should_detect_type", False),
                       ("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH), ("import_materials", False),
                       ("import_textures", False), ("import_animations", False), ("create_physics_asset", False)):
        ui.set_editor_property(key, value)
    ui.skeletal_mesh_import_data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    material = land["paint"](name, pascal, folder)
    file = os.path.normpath(os.path.join(land["SOURCE"], name, name + "_hq"))
    mesh = land["load"](file + ".fbx", folder, f"SKM_{pascal}", ui)
    gear["build_hq_lods"](editor, mesh, file + "_lod2.fbx", 0.75)
    gear["assign_palette"](mesh, material)
    lengths = []
    for clip in ("Idle", "Walk", "Attack", "Death"):
        ui = unreal.FbxImportUI()
        for key, value in (("import_mesh", False), ("import_as_skeletal", False), ("import_animations", True), ("import_materials", False),
                           ("import_textures", False), ("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION), ("skeleton", mesh.skeleton)):
            ui.set_editor_property(key, value)
        one = land["load"](os.path.join(CLIPS, f"AN_{pascal}_{clip}.fbx"), folder, f"AN_{pascal}_{clip}", ui)
        lengths.append(round(one.get_editor_property("sequence_length"), 2))
    E.save_directory(folder, only_if_is_dirty=False)
    box = mesh.get_bounds()
    report.append((pascal, mesh.skeleton.get_name(), editor.get_lod_count(mesh), [editor.get_num_verts(mesh, i) for i in range(3)],
                   round(box.origin.z - box.box_extent.z), round(box.origin.z + box.box_extent.z), lengths))
str(report)
