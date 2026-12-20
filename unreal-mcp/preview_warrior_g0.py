"""Place a temporary, unsaved G0 preview in the current editor level."""
import unreal

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
view = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
editors = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
editors.close_all_editors_for_asset(unreal.load_asset("/Game/Characters/Warrior/warrior_male_LOD0"))
location = unreal.Vector(0, 0, 5000)
for part in ("Head", "Armor_G0", "Gloves_G0", "Pants_G0", "Boots_G0"):
    label = "Warrior G0 Preview " + part
    if any(a.get_actor_label() == label for a in actors.get_all_level_actors()):
        continue
    asset = unreal.load_asset("/Game/Items/Warrior/SKM_Warrior_" + part)
    if not asset:
        raise RuntimeError("Missing " + part)
    actor = actors.spawn_actor_from_object(asset, location)
    actor.set_actor_label(label)
camera = unreal.Vector(260, -420, 5170)
rotation = unreal.MathLibrary.find_look_at_rotation(camera, unreal.Vector(0, 0, 5100))
view.set_level_viewport_camera_info(camera, rotation)
"G0 preview placed without saving the level"
