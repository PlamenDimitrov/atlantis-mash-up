import unreal

material = unreal.load_asset("/Game/Characters/Warrior/M_Warrior")
result = {}
for prop in ("expressions", "base_color", "roughness", "metallic"):
    try:
        result[prop] = str(material.get_editor_property(prop))
    except Exception as exc:
        result[prop] = str(exc)
result["library"] = [n for n in dir(unreal.MaterialEditingLibrary) if "expression" in n or "connect" in n]
str(result)
