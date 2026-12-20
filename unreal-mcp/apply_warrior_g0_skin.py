import unreal
import copy

lib = unreal.MaterialEditingLibrary
assets = unreal.EditorAssetLibrary
target = "/Game/Items/Warrior/M_Warrior_G0_Skin"
if assets.does_asset_exist(target):
    raise RuntimeError("G0 skin material already exists")
mat = assets.duplicate_asset("/Game/Characters/Warrior/M_Warrior_Skin", target)
nodes = lib.get_material_expressions(mat)
palette = next(n for n in nodes if isinstance(n, unreal.MaterialExpressionTextureSample)
               and n.get_editor_property("texture") != unreal.load_asset("/Game/Characters/Warrior/T_Warrior_SkinMottle"))
palette.set_editor_property("texture", unreal.load_asset("/Game/Items/Warrior/T_Warrior_GearPalette"))
centre = next(n for n in nodes if isinstance(n, unreal.MaterialExpressionConstant)
              and abs(n.get_editor_property("r") - 5.5 / 14) < 0.0001)
centre.set_editor_property("r", 5.5 / 16)
lib.recompile_material(mat)
assets.save_loaded_asset(mat)
for part in ("Head", "Armor_G0", "Gloves_G0", "Pants_G0", "Boots_G0"):
    mesh = unreal.load_asset("/Game/Items/Warrior/SKM_Warrior_" + part)
    slots = list(mesh.get_editor_property("materials"))
    slot = copy.copy(slots[0])
    slot.set_editor_property("material_interface", mat)
    slots[0] = slot
    mesh.set_editor_property("materials", slots)
    assets.save_loaded_asset(mesh)
"G0 skin assigned"
