import unreal

view = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera = unreal.Vector(330, -100, 5160)
view.set_level_viewport_camera_info(camera, unreal.MathLibrary.find_look_at_rotation(camera, unreal.Vector(0, 0, 5100)))
if not any(a.get_actor_label() == "Warrior G0 Preview Light" for a in actors.get_all_level_actors()):
    light = actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(160, -100, 5220))
    light.set_actor_label("Warrior G0 Preview Light")
    component = light.get_component_by_class(unreal.PointLightComponent)
    component.set_intensity(50000)
    component.set_attenuation_radius(800)
unreal.SystemLibrary.execute_console_command(view.get_editor_world(), "viewmode lit")
"Framed G0 preview"
