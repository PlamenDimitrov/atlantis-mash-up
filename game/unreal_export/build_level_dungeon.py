"""Builds the level /Game/Maps/L_Dungeon (The Under-Labyrinth, server map 3). Run in the open editor, Play stopped, after
import_dungeon_level.py. Replaces everything in that level and saves it. Tile (x, y) is world ((x - 128) * 100, (y - 128) * 100).

The pieces have no collision: the server's walk map stops the hero, one hidden slab under the floor carries it."""
import json
import os

import unreal

MAP = globals().get("MAP", "dungeon")          # or "meridian"
PRE, LEVEL, DEST = {"dungeon": ("UL", "/Game/Maps/L_Dungeon", "/Game/Props/Dungeon/"), "meridian": ("MD", "/Game/Maps/L_Meridian", "/Game/Props/Meridian/"),
                    "cinderforum": ("CF", "/Game/Maps/L_CinderForum", "/Game/Props/CinderForum/"), "ravnsfjord": ("RF", "/Game/Maps/L_Ravnsfjord", "/Game/Props/Ravnsfjord/"),
                    "hinokawa": ("HK", "/Game/Maps/L_Hinokawa", "/Game/Props/Hinokawa/"),
                    "watercity2": ("PT", "/Game/Maps/L_WaterCity2", "/Game/Props/PortMercyLand/")}[MAP]          # watercity2: then dress_port_mercy.py
DIR = r"D:\Projects\atlantismashup\game\maps" + "\\" + MAP
data = json.load(open(DIR + r"\places.json"))
PORTALS = {PRE + "_Portal_City": data["gate"], PRE + "_Portal_WayOut": data["exit"]}          # the same tiles as World.PORTALS on the server
L = unreal.EditorLevelLibrary
place = lambda x, y, z=0.0: unreal.Vector((x - 128) * 100.0, (y - 128) * 100.0, z)

if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    L.load_level(LEVEL)
    before = [a.get_actor_label() for a in L.get_all_level_actors()]
    for a in L.get_all_level_actors():
        a.destroy_actor()
else:
    before = []
    L.new_level(LEVEL)


def mesh_actor(asset, loc, label, scale=(1, 1, 1), mat=None, collide=False):
    a = L.spawn_actor_from_class(unreal.StaticMeshActor, loc)
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(asset))
    if mat:
        c.set_material(0, unreal.load_asset(mat))
    c.set_cast_shadow(False)
    c.set_editor_property("can_ever_affect_navigation", False)
    if not collide:
        c.set_collision_profile_name("NoCollision")
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a


for path in sorted(unreal.EditorAssetLibrary.list_assets(DEST)):
    name = path.rsplit(".", 1)[1]
    if name.startswith(f"SM_{PRE}_") and not os.path.exists(DIR + rf"\level\{name}.fbx"):
        unreal.EditorAssetLibrary.delete_asset(DEST + name)          # a piece of an older layout
    elif name.startswith(f"SM_{PRE}_"):
        mesh_actor(DEST + name, unreal.Vector(0, 0, 0), name[3:])
slab = mesh_actor("/Engine/BasicShapes/Cube.Cube", unreal.Vector(-50, -50, -50), PRE + "_Floor", (260, 260, 1), collide=True)
slab.static_mesh_component.set_editor_property("visible", False)

for label, (x, y) in PORTALS.items():
    for suffix, shape, z, scale, mat in (("", "Cylinder", 3, (2.4, 2.4, .04), "M_LC_Warp"), ("Centre", "Cylinder", 6, (1.4, 1.4, .04), "M_LC_Water"),
                                         ("Light", "Cone", 160, (1, 1, 2.6), "M_LC_Warp")):
        mesh_actor(f"/Engine/BasicShapes/{shape}.{shape}", place(x, y, z), label + suffix, scale, "/Game/Props/LandCity/" + mat)

# one weak sun for the heroes and their shadows, a cold sky; everything else is painted light
sun = L.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, -58, 20))
sun.set_actor_label("Sun")
c = sun.get_editor_property("light_component")
c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
c.set_editor_property("intensity", 0.7)
c.set_editor_property("light_color", unreal.Color(r=214, g=226, b=255))
sky = L.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sky.set_actor_label("SkyLight")
c = sky.get_editor_property("light_component")
c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
c.set_editor_property("real_time_capture", False)          # true needs a SkyAtmosphere
c.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
c.set_editor_property("cubemap", unreal.load_asset("/Engine/EngineResources/GrayTextureCube"))
c.set_editor_property("intensity", 0.4)
start = L.spawn_actor_from_class(unreal.PlayerStart, place(*data["spawn"], 120))
start.set_actor_label("PlayerStart")

exec(open(r"D:\Projects\atlantismashup\game\unreal_export\add_portal_aura.py").read())
saved = L.save_current_level()
result = (before, len(L.get_all_level_actors()), done, saved)
