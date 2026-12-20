"""Reimport modular gear. Set HERO to Medic or Rifle before exec to select it."""
from pathlib import Path
import copy
import unreal


def reimport(part, hero, source_dir):
    assets = unreal.EditorAssetLibrary
    content = f"/Game/Items/{hero}"
    name = f"SKM_{hero}_{part}"
    path = f"{content}/{name}"
    original = unreal.load_asset(path)
    mesh_editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    skeleton = original.get_editor_property("skeleton")
    material = unreal.load_asset(f"{content}/M_{hero}_Gear")
    lod_count = mesh_editor.get_lod_count(original)

    ui = unreal.FbxImportUI()
    ui.automated_import_should_detect_type = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
    ui.import_mesh = True
    ui.import_animations = False
    ui.import_materials = False
    ui.import_textures = False
    ui.create_physics_asset = False
    ui.skeleton = skeleton

    task = unreal.AssetImportTask()
    gender = "male" if hero == "Rifle" else "female"
    task.filename = str(source_dir / f"{hero.lower()}_{gender}_{part.lower()}.fbx")
    task.destination_path = content
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.replace_existing_settings = False
    task.save = False
    task.options = ui
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    mesh = unreal.load_asset(path)
    assert task.imported_object_paths, f"Import failed for {name}"
    assert mesh.skeleton == skeleton, f"Skeleton changed for {name}"
    assert mesh_editor.get_lod_count(mesh) == lod_count, f"LOD count changed for {name}"
    slots = list(mesh.materials)
    if slots[0].material_interface != material:
        slot = copy.copy(slots[0])
        slot.material_interface = material
        slots[0] = slot
        mesh.set_editor_property("materials", slots)
    assert assets.save_loaded_asset(mesh), f"Save failed for {name}"
    return name, lod_count, mesh_editor.get_num_verts(mesh, 0)


project = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
hero = globals().get("HERO", "Mage")
source_dir = project.parents[1] / "game" / "characters" / hero.lower() / "gear"
parts = ("Armor_G0", "Pants_G0", "Boots_G0")
if hero == "Medic":
    parts += ("Head", "Weapon_G1")
elif hero == "Rifle":
    parts = ("Head", "Helm_G1", "Weapon_G1") + tuple(
        f"{slot}_G{grade}" for grade in (0, 1) for slot in ("Armor", "Gloves", "Pants", "Boots")
    )
str([reimport(part, hero, source_dir) for part in parts])
