"""Places the 12 Land City monsters as idle dummy actors in /Game/Maps/L_LandCity, 3 per region (folder 'DummyMobs').
They are only models: no server link yet. Later the server's monster spawns replace them (actor tag 'DummyMob').
Run in the open editor, Play stopped. Re-running replaces the old dummies."""
import json, math, unreal

REPO = r"D:\Projects\atlantismashup"
ROOT = "/Game/Characters/Mobs"
LEVEL = "/Game/Maps/L_LandCity"
# tiles (x, y) of the walk map, found once from walkmap.bin: walkable, not safe/low, 6+ tiles apart, nearest the region's centre
SPOTS = [["rock_troll", 58, 179], ["stone_golem", 52, 179], ["mountain_ogre", 58, 173], ["cyclops", 207, 178], ["chimera", 207, 172], ["nemean_hound", 213, 178], ["minotaur", 52, 52], ["bull_fighter", 46, 52], ["labyrinth_guard", 52, 46], ["dryad", 138, 36], ["faun", 132, 36], ["treant", 138, 30]]
BEASTS = ("chimera", "nemean_hound")
SCALE = {"chimera": 1.35}
IDLE = "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"
BEAST_IDLE = ROOT + "/Beasts/Anims/AN_Beast_Idle"


def pascal(n):
    return "".join(p.capitalize() for p in n.split("_"))


unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.actor_has_tag("DummyMob"):
        a.destroy_actor()


def ground(x, y):
    wx, wy = (x - 128) * 100.0, (y - 128) * 100.0
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(wx, wy, 5000), unreal.Vector(wx, wy, -2000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    h = hit.to_tuple()[4].z if hit is not None and hit.to_tuple()[0] else 0.0
    return wx, wy, h


out = []
for name, x, y in SPOTS:
    if True:
        wx, wy, h = ground(x, y)
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(wx, wy, h), unreal.Rotator(0, 0, math.degrees(math.atan2(-wy, -wx))))
        c = a.skeletal_mesh_component
        c.set_skeletal_mesh_asset(unreal.load_asset(f"{ROOT}/{pascal(name)}/SKM_{pascal(name)}"))
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_animation(unreal.load_asset(BEAST_IDLE if name in BEASTS else IDLE))
        c.play(True)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        s = SCALE.get(name, 1.0)
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        a.set_actor_label("Dummy_" + pascal(name))
        a.set_folder_path("DummyMobs")
        a.tags = ["DummyMob"]
        out.append((name, x, y, round(h)))
unreal.EditorLevelLibrary.save_current_level()
out
