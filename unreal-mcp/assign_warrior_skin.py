"""Assign the generated material to the warrior mesh."""
import unreal
import copy

mesh = unreal.load_asset("/Game/Characters/Warrior/warrior_male_LOD0")
mat = unreal.load_asset("/Game/Characters/Warrior/M_Warrior_Skin")
slots = list(mesh.get_editor_property("materials"))
slot = copy.copy(slots[0])
slot.set_editor_property("material_interface", mat)
slots[0] = slot
mesh.set_editor_property("materials", slots)
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
str(mesh.get_editor_property("materials")[0].get_editor_property("material_interface"))
