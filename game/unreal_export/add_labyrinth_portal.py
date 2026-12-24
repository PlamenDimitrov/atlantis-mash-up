"""The portal in Land City down to The Under-Labyrinth (World.PORTALS: map 1, tile 221, 47), across the square from the Cyclopean
one. Run in the open editor, Play stopped, with L_LandCity open; then save the level. Safe to run again."""
import unreal

actors = {a.get_actor_label(): a for a in unreal.EditorLevelLibrary.get_all_level_actors()}
assert "LC_Portal_0" in actors, "open L_LandCity first"
for name, like in (("LC_LabyrinthPortal", "LC_Portal_0"), ("LC_LabyrinthPortalCentre", "LC_PortalCentre_0")):
    old = actors[like]
    at = old.get_actor_location()
    a = actors.get(name) or unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, at)
    a.set_actor_label(name)
    a.set_actor_location(unreal.Vector((221 - 128) * 100.0, (47 - 128) * 100.0, at.z), False, False)
    a.set_actor_scale3d(old.get_actor_scale3d())
    c = a.static_mesh_component
    c.set_static_mesh(old.static_mesh_component.static_mesh)
    c.set_material(0, old.static_mesh_component.get_material(0))
    c.set_collision_profile_name("NoCollision")
    c.set_editor_property("can_ever_affect_navigation", False)
exec(open(r"D:\Projects\atlantismashup\game\unreal_export\add_portal_aura.py").read())
near = [(a.get_actor_label(), round(a.get_distance_to(actors["LC_Portal_0"]))) for a in unreal.EditorLevelLibrary.get_all_level_actors()
        if abs(a.get_actor_location().x - 9300) < 350 and abs(a.get_actor_location().y + 8100) < 350]
result = (done, near)
