"""The portal in Water City's safe zone back to Land City's lake (World.PORTALS: map 2, tile 43, 40). Run in the open
editor, Play stopped, with L_WaterCity1 open; then save the level. Safe to run again."""
import unreal

world = unreal.EditorLevelLibrary.get_editor_world()
actors = {a.get_actor_label(): a for a in unreal.EditorLevelLibrary.get_all_level_actors()}
x, y = (43 - 128) * 100.0, (40 - 128) * 100.0
hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -5000),
                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, list(actors[k] for k in actors if k.startswith("WC_ReturnPortal")),
                                             unreal.DrawDebugTrace.NONE, True)
floor = hit.to_tuple()[4].z if hit else 0.0
warp = unreal.load_asset("/Game/Props/LandCity/M_LC_Warp")
water = unreal.load_asset("/Game/Props/LandCity/M_LC_Water")
for label, shape, z, scale, mat in (("WC_ReturnPortal", "Cylinder", 3.0, (2.4, 2.4, 0.04), warp),
                                    ("WC_ReturnPortalCentre", "Cylinder", 6.0, (1.4, 1.4, 0.04), water),
                                    ("WC_ReturnPortalLight", "Cone", 160.0, (1.0, 1.0, 2.6), warp)):
    at = unreal.Vector(x, y, floor + z)
    a = actors.get(label) or unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, at)
    a.set_actor_label(label)
    a.set_actor_location(at, False, False)
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(f"/Engine/BasicShapes/{shape}.{shape}"))
    c.set_material(0, mat)
    c.set_collision_profile_name("NoCollision")
    c.set_editor_property("can_ever_affect_navigation", False)
    a.set_actor_scale3d(unreal.Vector(*scale))
result = (bool(hit), floor)
exec(open(r"D:\Projects\atlantismashup\game\unreal_export\add_portal_aura.py").read())
result = (bool(hit), floor)
