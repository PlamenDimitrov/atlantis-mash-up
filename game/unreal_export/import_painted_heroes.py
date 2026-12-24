"""Imports the painted heroes from the Blender projects in blender/<hero>/: heads, helms, sets, weapons and the Medic's drone.

Run in the open editor (Play stopped), through unreal-mcp: exec this file with __file__ and HERO ("Mage", "Rifle", "Warrior" or
"Medic") set. ONLY = {"weapon_g1", ...} imports some pieces. Creates /Game/Items/<Hero>HQ/SKM_<Hero>_<Piece> (LOD1 reduced to 75 %,
since the painted models are light already, LOD2 by hand), shown by HeroGear on the High preset, with one painted texture, one glow
picture and one one-sided material per project. The Mage's wooden staff goes to /Game/Items/Mage: the lower presets have no other
grade 0 weapon. The drone replaces /Game/Props/MedicDrone/SM_MedicDrone_HQ, shields and the
revolver become /Game/Items/<Hero>HQ/SM_<Hero>_<Shield|Revolver>, the Medic's
Skeleton Archer /Game/Characters/Mobs/SkeletonArcher/SKM_SkeletonArcher.
GRADES = (2, 3, 4, 5) imports the later sets instead (Styx, Ember, Frost, Shogun: g<n>, weapon-g<n> and shield-, sidearm- or
drone-g<n>). Their second hand is SM_<Hero>_<Shield|Revolver>_G<n> or /Game/Props/MedicDrone/SM_MedicDrone_HQ_G<n>.
"""
import os

import unreal

HERO = globals().get("HERO", "Mage")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
SOURCE = os.path.join(ROOT, "blender", HERO.lower())
DEST = f"/Game/Items/{HERO}HQ"
SEX = {"Mage": "female", "Medic": "female"}.get(HERO, "male")
G0 = ("armor_g0", "pants_g0", "gloves_g0", "boots_g0")
G1 = ("armor_g1", "pants_g1", "gloves_g1", "boots_g1")
PROJECTS = {"Mage": {"head": ("mage_head", "Head", ("head", "helm_g1")),
            "g0": ("mage_g0", "G0", ("armor_g0", "pants_g0", "gloves_g0", "boots_g0")),
            "g1": ("mage_g1", "G1", ("armor_g1", "pants_g1", "gloves_g1", "boots_g1")),
            "staffs": ("mage_staffs", "Staffs", ("weapon_g0",)),
            "staff-water": ("mage_staff_water", "StaffWater", ("weapon_g1",)),      # the G1 Water set; the crystal staff is still in staffs/
            "shield-water": ("mage_shield-water", "ShieldWater", ("shield",))},
            "Rifle": {"head": ("rifle_head", "Head", ("head",)), "g0": ("rifle_g0", "G0", G0),
                      "g1": ("rifle_g1", "G1", ("head_g1",) + G1),      # head_g1: face, beard and helmet in one model
                      "revolver-water": ("rifle_revolver-water", "RevolverWater", ("revolver",))},
            "Warrior": {"head": ("warrior_head", "Head", ("head",)), "g0": ("warrior_g0", "G0", G0), "g1": ("warrior_g1", "G1", ("helm_g1",) + G1),
                        "shield-water": ("warrior_shield-water", "ShieldWater", ("shield",)),
                        "weapon-water": ("warrior_weapon-water", "WeaponWater", ("weapon_g1",))},
            "Medic": {"head": ("medic_head", "Head", ("head",)), "g0": ("medic_g0", "G0", G0), "g1": ("medic_g1", "G1", ("helm_g1",) + G1),
                      "weapon-water": ("medic_weapon-water", "WeaponWater", ("weapon_g1",)),
                      "skeleton-archer": ("skeleton_archer", "SkeletonArcher", ("skeleton_archer",)),
                      "drone": ("medic_drone", "Drone", ("drone",))}}[HERO]
SECOND = {"Rifle": "sidearm", "Medic": "drone"}.get(HERO, "shield")
if "GRADES" in globals():
    PROJECTS = {}
    for n in GRADES:
        low = HERO.lower()
        PROJECTS[f"g{n}"] = (f"{low}_g{n}", f"G{n}", tuple(f"{p}_g{n}" for p in ("head" if HERO == "Rifle" else "helm", "armor", "pants", "gloves", "boots")))
        PROJECTS[f"weapon-g{n}"] = (f"{low}_weapon-g{n}", f"Weapon_G{n}", (f"weapon_g{n}",))
        PROJECTS[f"{SECOND}-g{n}"] = (f"{low}_{SECOND}-g{n}", f"{SECOND.capitalize()}_G{n}", (f"{SECOND}_g{n}",))
FILES = {}      # (hero, piece): the project's own name for a piece, where it differs
E, L = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
gear = {}      # the helpers of import_gear.py, without the import it runs
exec(open(os.path.join(HERE, "import_gear.py"), encoding="utf-8").read().split("\ndone = []")[0], gear)


def load(file, name, options=None, folder=DEST):
    task = unreal.AssetImportTask()
    for key, value in (("filename", os.path.normpath(file)), ("destination_path", folder), ("destination_name", name),
                       ("replace_existing", True), ("automated", True), ("save", False)):
        task.set_editor_property(key, value)
    if options:
        task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not task.imported_object_paths:
        raise RuntimeError(f"Unable to import {file}")
    return unreal.load_asset(f"{folder}/{name}")


def paint(folder, texture, name):
    colour = load(os.path.join(SOURCE, folder, texture + ".png"), f"T_{HERO}_{name}")
    glow = load(os.path.join(SOURCE, folder, texture + "_glow.png"), f"T_{HERO}_{name}_Glow")
    for one in (colour, glow):
        one.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
        E.save_loaded_asset(one)
    path = f"{DEST}/M_{HERO}_{name}"
    if E.does_asset_exist(path):
        return unreal.load_asset(path)       # it reads the same textures, now with the new pictures
    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"M_{HERO}_{name}", DEST, unreal.Material, unreal.MaterialFactoryNew())
    # one-sided on purpose: skirts, capes and plates carry their own lining, which would cover the paint in a two-sided material
    L.set_material_usage(material, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    base = L.create_material_expression(material, unreal.MaterialExpressionTextureSample, -700, 0)
    base.set_editor_property("texture", colour)
    L.connect_material_property(base, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mask = L.create_material_expression(material, unreal.MaterialExpressionTextureSample, -700, 300)
    mask.set_editor_property("texture", glow)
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


def still(piece, folder, material):
    """The things without a skeleton: the drone, the shields and the revolver."""
    kind, _, grade = piece.partition("_g")
    kind = {"sidearm": "revolver"}.get(kind, kind)
    name, where = {"drone": ("SM_MedicDrone_HQ", "/Game/Props/MedicDrone")}.get(kind, (f"SM_{HERO}_{kind.capitalize()}", DEST))
    name += f"_G{grade}" if grade else ""
    flat = unreal.FbxImportUI()
    for key, value in (("import_mesh", True), ("import_as_skeletal", False), ("automated_import_should_detect_type", False),
                       ("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH), ("import_materials", False), ("import_textures", False)):
        flat.set_editor_property(key, value)
    flat.static_mesh_import_data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    flat.static_mesh_import_data.set_editor_property("combine_meshes", True)
    flat.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
    file = os.path.join(SOURCE, folder, f"{HERO.lower()}_{piece}_hq")
    mesh = load(file + ".fbx", name, flat, where)
    tool = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    steps = unreal.StaticMeshReductionOptions(auto_compute_lod_screen_size=False, reduction_settings=[
        unreal.StaticMeshReductionSettings(1.0, 1.0), unreal.StaticMeshReductionSettings(0.75, 0.3), unreal.StaticMeshReductionSettings(0.5, 0.12)])
    tool.set_lods(mesh, steps)
    if tool.import_lod(mesh, 2, os.path.normpath(file + "_lod2.fbx")) < 0:
        raise RuntimeError("Unable to import the far version")
    for index in range(len(mesh.static_materials)):
        mesh.set_material(index, material)
    E.save_loaded_asset(mesh)
    return (piece, [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())], len(mesh.static_materials), str(mesh.get_bounds().box_extent))


options = unreal.FbxImportUI()
for key, value in (("import_mesh", True), ("import_as_skeletal", True), ("automated_import_should_detect_type", False),
                   ("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH), ("import_materials", False),
                   ("import_textures", False), ("import_animations", False), ("skeleton", unreal.load_asset(gear["SKELETON"]))):
    options.set_editor_property(key, value)
options.skeletal_mesh_import_data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
done = []
for folder, (texture, material_name, pieces) in PROJECTS.items():
    pieces = [p for p in pieces if p in (globals().get("ONLY") or pieces)]
    if not pieces:
        continue
    material = paint(folder, texture, material_name)
    if pieces[0].split("_")[0] in ("drone", "shield", "revolver", "sidearm"):
        done.append(still(pieces[0], folder, material))
        continue
    for piece in pieces:
        archer = piece == "skeleton_archer"
        file = os.path.join(SOURCE, folder, "skeleton_archer_hq" if archer else f"{HERO.lower()}_{SEX}_{FILES.get((HERO, piece), piece)}_hq")
        where = "/Game/Characters/Mobs/SkeletonArcher" if archer else "/Game/Items/Mage" if piece == "weapon_g0" else DEST
        mesh = load(file + ".fbx", "SKM_SkeletonArcher" if archer else gear["asset_name"](HERO, piece), options, where)
        gear["build_hq_lods"](editor, mesh, os.path.normpath(file + "_lod2.fbx"), 0.75)
        gear["assign_palette"](mesh, material)
        if not E.save_loaded_asset(mesh):
            raise RuntimeError(f"Unable to save {piece}")
        box = mesh.get_bounds()
        done.append((piece, mesh.skeleton.get_name(), [editor.get_num_verts(mesh, i) for i in range(editor.get_lod_count(mesh))], round(box.origin.z - box.box_extent.z), round(box.origin.z + box.box_extent.z)))
str(done)
