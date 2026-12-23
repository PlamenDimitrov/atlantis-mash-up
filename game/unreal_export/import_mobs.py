"""Imports the Land City monsters (build_mobs.py, build_beasts.py, build_mob_anims.py) into /Game/Characters/Mobs/.
Run in the open editor, Play stopped. Humanoids go on Manny's skeleton (SK_Mannequin), the beasts on SK_Quadruped (made from the
Nemean Hound's import). Each mob gets a palette texture, a material (glow from the palette's alpha), a skeletal mesh with 3 LODs;
the clips become animations on the matching skeleton."""
import unreal

REPO = r"D:\Projects\atlantismashup"
MOBS = REPO + r"\game\characters\mobs"
ROOT = "/Game/Characters/Mobs"
MANNY = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
HUMANOIDS = ["rock_troll", "stone_golem", "mountain_ogre", "cyclops", "minotaur", "bull_fighter", "labyrinth_guard", "dryad", "faun", "treant"]      # the Skeleton Archer is painted now: import_painted_heroes.py, HERO Medic
BEASTS = ["nemean_hound", "chimera"]
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)


def pascal(name):
    return "".join(p.capitalize() for p in name.split("_"))


def task(path, folder, name, options=None):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", path)
    t.set_editor_property("destination_path", folder)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    if options:
        t.set_editor_property("options", options)
    return t


def material(name, folder):
    tex_path = f"{folder}/T_{pascal(name)}_Palette"
    tools.import_asset_tasks([task(rf"{MOBS}\{name}\{name}_palette.png", folder, f"T_{pascal(name)}_Palette")])
    tex = unreal.load_asset(tex_path)
    tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    unreal.EditorAssetLibrary.save_asset(tex_path, False)
    path = f"{folder}/M_{pascal(name)}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = tools.create_asset(f"M_{pascal(name)}", folder, unreal.Material, unreal.MaterialFactoryNew())
    s = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, 0)
    s.set_editor_property("texture", tex)
    s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    lib.connect_material_property(s, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    glow = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 250)      # glowing swatches have alpha 255
    k = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -450, 330)
    k.set_editor_property("r", 4.0)
    lib.connect_material_expressions(s, "RGB", glow, "A")
    lib.connect_material_expressions(s, "A", glow, "B")
    boost = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -100, 250)
    lib.connect_material_expressions(glow, "", boost, "A")
    lib.connect_material_expressions(k, "", boost, "B")
    lib.connect_material_property(boost, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -450, 450)
    r.set_editor_property("r", 0.85)
    lib.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return mat


def import_mesh(name, skeleton):
    folder = f"{ROOT}/{pascal(name)}"
    mat = material(name, folder)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    if skeleton:
        ui.set_editor_property("skeleton", skeleton)
    asset = f"SKM_{pascal(name)}"
    base = rf"{MOBS}\{name}\{name}_LOD"
    tools.import_asset_tasks([task(base + "0.fbx", folder, asset, ui)])
    mesh = unreal.load_asset(f"{folder}/{asset}")
    for lod in (1, 2):
        sub.import_lod(mesh, lod, base + f"{lod}.fbx")
    slots = []
    for slot in mesh.materials:
        slot.set_editor_property("material_interface", mat)
        slots.append(slot)
    mesh.set_editor_property("materials", slots)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def import_anims(files, skeleton, dest):
    out = []
    for f in files:
        name = f.rsplit("\\", 1)[1][:-4]
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", False)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_animations", True)
        ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
        ui.set_editor_property("skeleton", skeleton)
        ui.anim_sequence_import_data.set_editor_property("import_uniform_scale", 1.0)
        tools.import_asset_tasks([task(f, dest, name, ui)])
        a = unreal.load_asset(f"{dest}/{name}")
        out.append((name, round(a.get_editor_property("sequence_length"), 2) if a else None))
    return out


report = []
manny = unreal.load_asset(MANNY)
for n in HUMANOIDS:
    m = import_mesh(n, manny)
    report.append((n, sub.get_lod_count(m), m.get_editor_property("skeleton").get_name()))
hound = import_mesh("nemean_hound", None)
skel = hound.get_editor_property("skeleton")
target = f"{ROOT}/Beasts/SK_Quadruped"
if not unreal.EditorAssetLibrary.does_asset_exist(target):
    unreal.EditorAssetLibrary.rename_asset(skel.get_path_name().split(".")[0], target)
skel = unreal.load_asset(target)
report.append(("nemean_hound", sub.get_lod_count(hound), skel.get_name()))
chim = import_mesh("chimera", skel)
report.append(("chimera", sub.get_lod_count(chim), chim.get_editor_property("skeleton").get_name()))
import glob
report += import_anims(sorted(glob.glob(MOBS + r"\anims\humanoid\*.fbx")), manny, f"{ROOT}/Anims")
report += import_anims(sorted(glob.glob(MOBS + r"\anims\beast\*.fbx")), skel, f"{ROOT}/Beasts/Anims")
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
report
