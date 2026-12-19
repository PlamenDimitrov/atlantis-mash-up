"""Builds /Game/Maps/L_MobParade: every Land City monster standing in a row per region, idling, with its name over it.
Run in the open editor, Play stopped (import_mobs.py first). Open the level to look at the monsters."""
import unreal

ROOT = "/Game/Characters/Mobs"
LEVEL = "/Game/Maps/L_MobParade"
ROWS = [("Cyclopean Mountains", ["rock_troll", "stone_golem", "mountain_ogre"]),
        ("Mount Volcanus", ["cyclops", "chimera", "nemean_hound"]),
        ("Minotaur Labyrinth", ["minotaur", "bull_fighter", "labyrinth_guard"]),
        ("Dryad Woodlands", ["dryad", "faun", "treant"])]
SIZE = {"chimera": 1.35}                    # in the game the chimera is a third bigger than the shared skeleton's size
BEASTS = ("chimera", "nemean_hound")
IDLE = "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"
BEAST_IDLE = ROOT + "/Beasts/Anims/AN_Beast_Idle"


def pascal(n):
    return "".join(p.capitalize() for p in n.split("_"))


if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        a.destroy_actor()
else:
    unreal.EditorLevelLibrary.new_level(LEVEL)

floor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(500, 750, -10))
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube.Cube"))
floor.set_actor_scale3d(unreal.Vector(16, 22, 0.2))
floor.set_actor_label("Floor")
for r, (region, names) in enumerate(ROWS):
    y = r * 500.0
    label = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(-250, y, 20), unreal.Rotator(0, 0, 90))
    label.text_render.set_editor_property("text", region)
    label.text_render.set_editor_property("world_size", 46)
    label.set_actor_label(f"Label_{region}")
    for c, name in enumerate(names):
        x = c * 450.0
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(0, 0, -90))
        comp = a.skeletal_mesh_component
        comp.set_skeletal_mesh_asset(unreal.load_asset(f"{ROOT}/{pascal(name)}/SKM_{pascal(name)}"))
        comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        comp.set_animation(unreal.load_asset(BEAST_IDLE if name in BEASTS else IDLE))
        comp.play(True)
        s = SIZE.get(name, 1.0)
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        a.set_actor_label(pascal(name))
        t = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y - 120, 5), unreal.Rotator(0, 0, 90))
        t.text_render.set_editor_property("text", pascal(name))
        t.text_render.set_editor_property("world_size", 28)
        t.set_actor_label("Name_" + pascal(name))
sun = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, -45, 140))
sun.get_editor_property("light_component").set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sun.get_editor_property("light_component").set_editor_property("intensity", 5.0)
sky = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sc = sky.get_editor_property("light_component")
sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sc.set_editor_property("real_time_capture", True)
sc.set_editor_property("intensity", 0.8)
unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(450, -700, 120), unreal.Rotator(0, 0, 90))
unreal.EditorLevelLibrary.save_current_level()
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(450, -900, 420), unreal.Rotator(-18, 90, 0))
len(unreal.EditorLevelLibrary.get_all_level_actors())
