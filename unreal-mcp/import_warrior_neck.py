"""Replace the G0 torso mesh with the refined version, retaining its material."""
import copy
import unreal

assets = unreal.EditorAssetLibrary
path = "/Game/Items/Warrior/SKM_Warrior_Armor_G0"
original = unreal.load_asset(path)
material = original.get_editor_property("materials")[0].get_editor_property("material_interface")
ui = unreal.FbxImportUI()
ui.set_editor_property("automated_import_should_detect_type", False)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_animations", False)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("create_physics_asset", False)
ui.set_editor_property("skeleton", original.get_editor_property("skeleton"))
task = unreal.AssetImportTask()
task.filename = r"D:\Projects\atlantismashup\game\characters\warrior\gear\warrior_male_armor_g0_neck.fbx"
task.destination_path = "/Game/Items/Warrior"
task.destination_name = "SKM_Warrior_Armor_G0"
task.automated = True
task.replace_existing = True
task.replace_existing_settings = False
task.save = False
task.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh = unreal.load_asset(path)
slots = list(mesh.get_editor_property("materials"))
slot = copy.copy(slots[0])
slot.set_editor_property("material_interface", material)
slots[0] = slot
mesh.set_editor_property("materials", slots)
assets.save_loaded_asset(mesh)
str(mesh.get_bounds())
