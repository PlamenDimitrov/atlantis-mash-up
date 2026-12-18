"""Builds the level /Game/Maps/L_WaterCity1 on the WaterCity1 grid. Run in the open editor, Play stopped.

Needs: the ground mesh (import_waterterrain.py), the underwater props in /Game/Props/Underwater, and
game/maps/watercity1/walkmap.bin and city_layout.json. Tile (x, y) is world ((x - 128) * 100, (y - 128) * 100).
The old level L_UnderwaterCity is not touched.
"""
import json
import math
import random

import unreal

REPO = r"D:\Projects\atlantismashup"
DIR = REPO + r"\game\maps\watercity1"
LEVEL = "/Game/Maps/L_WaterCity1"
UW = "/Game/Props/Underwater/"
raw = open(DIR + r"\walkmap.bin", "rb").read()
att = [[raw[y * 256 + x] for x in range(256)] for y in range(256)]
layout = json.load(open(DIR + r"\city_layout.json"))
rng = random.Random(7)


def world(x, y, z=0.0):
    return unreal.Vector((x - 128) * 100.0, (y - 128) * 100.0, z)


if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    unreal.EditorLevelLibrary.load_level(LEVEL)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        a.destroy_actor()
else:
    unreal.EditorLevelLibrary.new_level(LEVEL)


CITY, SEA = UW + "MI_UW_City", UW + "MI_UW_Sea"
MATERIALS = {"SM_CityFloor": CITY, "SM_BubbleRim": UW + "MI_UW_Shine", "SM_BubbleDome": UW + "M_UW_Dome", "SM_Gate": CITY,
             "SM_HouseBlue": CITY, "SM_HouseRed": CITY, "SM_Stall": CITY, "SM_TownsfolkRose": CITY, "SM_TownsfolkBlue": CITY,
             "SM_Lamp": CITY, "SM_Rock": SEA, "SM_CoralPurple": SEA, "SM_CoralPink": SEA, "SM_CoralOrange": SEA,
             "SM_Seaweed": UW + "M_UW_Seaweed", "SM_Bubbles": UW + "M_UW_Bubbles"}     # the meshes carry no material: the level sets them


def mesh_actor(asset, loc, yaw=0.0, scale=(1, 1, 1), label=None, collide=True):
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(0, 0, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(asset))
    mat = MATERIALS.get(asset.rsplit('/', 1)[1])
    if mat:
        c.set_material(0, unreal.load_asset(mat))
    a.set_actor_scale3d(unreal.Vector(*scale))
    if not collide:
        c.set_collision_profile_name("NoCollision")
        c.set_editor_property("can_ever_affect_navigation", False)
    if label:
        a.set_actor_label(label)
    return a


# ground
mesh_actor("/Game/Props/WaterCity1/SM_WaterCity1_Land", unreal.Vector(0, 0, 0), label="WC1_Land")

# the city: floor, rim and dome stretched from the old round city (radius 28 m) to the oval of the picture
dome_at = world(43, 48)
mesh_actor(UW + "SM_CityFloor", dome_at, scale=(1.18, 1.06, 1), label="WC1_City_Floor", collide=False)
mesh_actor(UW + "SM_BubbleRim", dome_at, scale=(1.43, 1.286, 1.2), label="WC1_City_Rim", collide=False)
mesh_actor(UW + "SM_BubbleDome", dome_at, scale=(1.43, 1.286, 1.2), label="WC1_City_Dome", collide=False)
for deg in (215, 50):                                         # the two gates of the wall
    t = math.radians(deg)
    mesh_actor(UW + "SM_Gate", world(44 + 32.5 * math.cos(t), 43 + 26.5 * math.sin(t)), yaw=deg, label=f"WC1_Gate_{deg}")
for i, it in enumerate(layout):
    mesh_actor(UW + it["mesh"], world(it["x"], it["y"]), yaw=it["yaw"], scale=(it["scale"],) * 3, label=f"WC1_City_{it['mesh']}_{i}")

# decoration on the ground outside the city: no collision
walkable = lambda x, y: (att[y][x] & 4) == 0
free = [(x, y) for y in range(2, 254) for x in range(2, 254)
        if not (att[y][x] & 1) and all(walkable(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1))]
rng.shuffle(free)
decor = [("SM_Seaweed", 120, (0.8, 1.3)), ("SM_Rock", 50, (0.7, 1.5)), ("SM_CoralPink", 25, (0.8, 1.3)),
         ("SM_CoralPurple", 25, (0.8, 1.3)), ("SM_CoralOrange", 20, (0.8, 1.3))]
k = 0
for name, count, (lo, hi) in decor:
    for _ in range(count):
        x, y = free[k]
        k += 1
        s = rng.uniform(lo, hi)
        mesh_actor(UW + name, world(x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3)), yaw=rng.uniform(0, 360),
                   scale=(s, s, s), label=f"WC1_{name}_{k}", collide=False)
for i in range(40):                                           # bubbles rising over the ground
    x, y = free[k]
    k += 1
    s = rng.uniform(0.8, 1.25)
    mesh_actor(UW + "SM_Bubbles", world(x, y), yaw=rng.uniform(0, 360), scale=(s, s, s), label=f"WC1_Bubbles_{i}", collide=False)

# light and water
sun = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, -50, 35))
sun.set_actor_label("Sun")
sun.get_editor_property("light_component").set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sun.get_editor_property("light_component").set_editor_property("intensity", 1.6)
sky = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sky.set_actor_label("SkyLight")
sc = sky.get_editor_property("light_component")
sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)   # no baked lighting in this level
sc.set_editor_property("real_time_capture", False)                     # true needs a SkyAtmosphere: the red error on screen
sc.set_editor_property("intensity", 1.2)
fog = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -200))
fog.set_actor_label("WC1_WaterFog")
fc = fog.get_editor_property("component")
fc.set_editor_property("fog_density", 0.004)
fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.10, 0.35, 0.45, 1))
fc.set_editor_property("fog_max_opacity", 0.55)
lamp = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PointLight, world(44, 43, 900))
lamp.set_actor_label("WC1_CityLight")
lamp.get_editor_property("light_component").set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
lamp.get_editor_property("light_component").set_editor_property("intensity", 0.45)
start = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, world(43, 46, 120))
start.set_actor_label("PlayerStart")

unreal.EditorLevelLibrary.save_current_level()
len(unreal.EditorLevelLibrary.get_all_level_actors())
