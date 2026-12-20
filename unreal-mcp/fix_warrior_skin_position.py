import unreal

lib = unreal.MaterialEditingLibrary
mat = unreal.load_asset("/Game/Characters/Warrior/M_Warrior_Skin")
nodes = lib.get_material_expressions(mat)
old = next(n for n in nodes if isinstance(n, unreal.MaterialExpressionPreSkinnedPosition))
mask = next(n for n in nodes if isinstance(n, unreal.MaterialExpressionComponentMask)
            and n.get_editor_property("b") and not n.get_editor_property("g"))
pos = lib.create_material_expression(mat, unreal.MaterialExpressionLocalPosition, -1300, 400)
if not lib.connect_material_expressions(pos, "", mask, "Input"):
    raise RuntimeError("Could not connect local position")
lib.delete_material_expression(mat, old)
lib.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat)
"Local position connected"
