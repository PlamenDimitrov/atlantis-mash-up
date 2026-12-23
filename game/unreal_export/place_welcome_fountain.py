"""Puts the welcome fountain on the plaza of the open level L_LandCity, in place of the old one (labels LC_Fountain*).
Run in the open editor, Play stopped, after import_welcome_fountain.py. Safe to run again. Does not save the level."""
import unreal

PLACE = "/Game/Props/WelcomeFountain/"
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world_now = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world_now.get_name() != "L_LandCity":
    raise RuntimeError("Open L_LandCity first")
old = [a for a in actors.get_all_level_actors() if a.get_actor_label().startswith("LC_Fountain")]
basin = next(a for a in old if a.get_actor_label() == "LC_FountainBasin")
at = basin.get_actor_location()
at.x, at.y = 7850.0, -6950.0      # the middle of the tiles the walk map blocks for it (203-210, 55-62)
if basin.static_mesh_component.static_mesh.get_name() != "SM_FountainBasin":
    at.z -= 40.0        # the old basin was a cylinder around its middle
for a in old:
    actors.destroy_actor(a)
for part in ("Basin", "Water", "Ball"):
    if part == "Ball":
        a = actors.spawn_actor_from_class(unreal.load_asset(PLACE + "BP_WelcomeBall").generated_class(), at)
    else:
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, at)
        a.static_mesh_component.set_static_mesh(unreal.load_asset(PLACE + "SM_Fountain" + part))
    a.static_mesh_component.set_collision_profile_name("NoCollision")
    a.static_mesh_component.set_editor_property("can_ever_affect_navigation", False)
    a.set_actor_label("LC_Fountain" + part)
str(at)
