import unreal

original = unreal.load_asset("/Game/Items/Warrior/SKM_Warrior_Armor_G0")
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
task.destination_name = "SKM_Warrior_NeckTest"
task.automated = True
task.save = False
task.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
str(task.get_editor_property("imported_object_paths"))
