"""Builds the level /Game/Maps/L_LandCity on the Land City grid. Run in the open editor, Play stopped.

Needs: the ground mesh (import_landterrain.py) and game/maps/landcity/city_layout.json, landcity_decor.json.
Tile (x, y) is world ((x - 128) * 100, (y - 128) * 100) cm. The old level is first copied to L_LandCity_Old (once).
"""
import json
import math
import random

import unreal

REPO = r"D:\Projects\atlantismashup"
DIR = REPO + r"\game\maps\landcity"
LEVEL = "/Game/Maps/L_LandCity"
OLD = "/Game/Maps/L_LandCity_Old"
MATS = "/Game/Props/LandCity/"
CUBE, CYL, SPHERE, CONE = ("/Engine/BasicShapes/" + n for n in ("Cube.Cube", "Cylinder.Cylinder", "Sphere.Sphere", "Cone.Cone"))
layout = json.load(open(DIR + r"\city_layout.json"))
decor = json.load(open(DIR + r"\landcity_decor.json"))
rng = random.Random(5)
SPAWN = (207, 47)
WARP = (223, 35)
FOUNTAIN = (207, 58)
PORTALS = ((199, 47), (78, 170))      # the city and the Cyclopean plateau: the same tiles as World.PORTALS on the server


BASE = json.load(open(DIR + r"\landcity_base.json"))      # the smooth ground every 4 tiles, [v][u], metres


def ground(i, j):
    """Height (m) of the smooth ground at tile corner (i, j): the same two triangles per 4 x 4 cell as the mesh."""
    cu, cv = min(int(i // 4), 63), min(int(j // 4), 63)
    a, b = (i - 4 * cu) / 4.0, (j - 4 * cv) / 4.0
    l00, l10, l01, l11 = BASE[cv][cu], BASE[cv][cu + 1], BASE[cv + 1][cu], BASE[cv + 1][cu + 1]
    return l00 + (l10 - l00) * a + (l11 - l10) * b if a >= b else l00 + (l11 - l01) * a + (l01 - l00) * b


def world(x, y, z=0.0):
    """Tile (x, y) at a height z above the ground there."""
    return unreal.Vector((x - 128) * 100.0, (y - 128) * 100.0, z + ground(x + 0.5, y + 0.5) * 100.0)


def colour_material(name, rgb, emissive=0.0):
    path = MATS + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, MATS.rstrip("/"), unreal.Material, unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    c = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    lib.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR if emissive else unreal.MaterialProperty.MP_BASE_COLOR)
    if emissive:
        k = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -150, 0)
        s = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
        s.set_editor_property("r", emissive)
        lib.connect_material_expressions(c, "", k, "A")
        lib.connect_material_expressions(s, "", k, "B")
        lib.connect_material_property(k, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 300)
    r.set_editor_property("r", 0.9)
    lib.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return mat


if unreal.EditorAssetLibrary.does_asset_exist(LEVEL) and not unreal.EditorAssetLibrary.does_asset_exist(OLD):
    unreal.EditorAssetLibrary.duplicate_asset(LEVEL, OLD)
if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        a.destroy_actor()
else:
    unreal.EditorLevelLibrary.new_level(LEVEL)

M = {"wall": colour_material("M_LC_Wall", (0.62, 0.52, 0.38)), "roof": colour_material("M_LC_Roof", (0.55, 0.16, 0.10)),
     "roofb": colour_material("M_LC_RoofBlue", (0.16, 0.28, 0.5)), "stone": colour_material("M_LC_Stone", (0.5, 0.49, 0.45)),
     "water": colour_material("M_LC_Water", (0.12, 0.45, 0.8)), "trunk": colour_material("M_LC_Trunk", (0.2, 0.12, 0.06)),
     "leaf": colour_material("M_LC_Leaf", (0.08, 0.28, 0.07)), "warp": colour_material("M_LC_Warp", (0.2, 0.55, 1.0), 6.0)}


def cloud_material(name, rgb, opacity):
    path = MATS + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, MATS.rstrip("/"), unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    lib = unreal.MaterialEditingLibrary
    c = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    lib.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    o = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 200)
    o.set_editor_property("r", opacity)
    lib.connect_material_property(o, "", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return mat


M["cloud"] = cloud_material("M_LC_Cloud", (0.92, 0.94, 0.98), 0.55)
M["smoke"] = cloud_material("M_LC_Smoke", (0.16, 0.15, 0.15), 0.6)


def shape(mesh, loc, scale, mat=None, yaw=0.0, label=None, collide=True):
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(0, 0, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(mesh))
    if mat:
        c.set_material(0, M[mat])
    a.set_actor_scale3d(unreal.Vector(*scale))
    if not collide:
        c.set_collision_profile_name("NoCollision")
        c.set_editor_property("can_ever_affect_navigation", False)
    if label:
        a.set_actor_label(label)
    return a


a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
a.static_mesh_component.set_static_mesh(unreal.load_asset("/Game/Props/LandCity/SM_LandCity_Land"))
a.set_actor_label("LC_Land")

# the city: every building stands on its walk-map footprint (half sizes in tiles)
for i, it in enumerate(layout):
    wx, wy = it["half"][0] * 200.0, it["half"][1] * 200.0          # full width and depth in cm
    at = world(it["x"], it["y"])
    blue = i % 3 == 0
    if it["mesh"] == "stall":
        shape(CUBE, at + unreal.Vector(0, 0, 60), (wx / 100 * 0.9, wy / 100 * 0.9, 1.2), "wall", it["yaw"], f"LC_Stall_{i}")
        shape(CUBE, at + unreal.Vector(0, 0, 240), (wx / 100 * 1.1, wy / 100 * 1.1, 0.12), "roofb" if blue else "roof", it["yaw"], f"LC_StallRoof_{i}", collide=False)
    else:
        h = 500.0 if it["mesh"] == "hall" else 360.0
        shape(CUBE, at + unreal.Vector(0, 0, h / 2), (wx / 100 * 0.92, wy / 100 * 0.92, h / 100), "stone" if it["mesh"] == "hall" else "wall", it["yaw"], f"LC_{it['mesh']}_{i}")
        shape(CONE, at + unreal.Vector(0, 0, h + 110), (wx / 100 * 1.05, wy / 100 * 1.05, 2.2), "roofb" if blue else "roof", it["yaw"], f"LC_Roof_{i}", collide=False)

# the fountain and the warp to Water City
shape(CYL, world(*FOUNTAIN, 40), (7.4, 7.4, 0.8), "stone", label="LC_FountainBasin")
shape(CYL, world(*FOUNTAIN, 82), (6.2, 6.2, 0.06), "water", label="LC_FountainWater", collide=False)
shape(CYL, world(*FOUNTAIN, 200), (1.0, 1.0, 2.4), "stone", label="LC_FountainColumn")
shape(CONE, world(*WARP, 150), (1.6, 1.6, 3.0), "warp", label="LC_WarpWater", collide=False)
warp_light = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PointLight, world(*WARP, 300))
warp_light.set_actor_label("LC_WarpLight")
warp_light.get_editor_property("light_component").set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
warp_light.get_editor_property("light_component").set_editor_property("light_color", unreal.Color(90, 160, 255, 255))
warp_light.get_editor_property("light_component").set_editor_property("intensity", 3000.0)

# portals: a glowing circle on the ground (the server moves a hero that steps on its tile)
for i, (x, y) in enumerate(PORTALS):
    shape(CYL, world(x, y, 6), (2.2, 2.2, 0.04), "warp", label=f"LC_Portal_{i}", collide=False)
    shape(CYL, world(x, y, 9), (1.4, 1.4, 0.04), "water", label=f"LC_PortalCentre_{i}", collide=False)

# trees (decoration, no collision)
for i, (x, y, s) in enumerate(decor["trees"]):
    at = world(x, y)
    shape(CYL, at + unreal.Vector(0, 0, 90 * s), (0.25 * s, 0.25 * s, 1.8 * s), "trunk", label=f"LC_TreeTrunk_{i}", collide=False)
    shape(SPHERE, at + unreal.Vector(0, 0, 260 * s), (1.9 * s, 1.9 * s, 1.9 * s), "leaf", yaw=rng.uniform(0, 360), label=f"LC_TreeCrown_{i}", collide=False)

# clouds drifting round the volcano's peak, and a plume of smoke from its crater (soft shapes, no collision, no shadow)
def puff(at, size, mat, label):
    a = shape(SPHERE, at, size, mat, label=label, collide=False)
    a.static_mesh_component.set_cast_shadow(False)


volcano = (217, 213)
for i in range(16):
    cx, cy = volcano[0] + rng.uniform(-42, 24), volcano[1] + rng.uniform(-62, 6)
    z = rng.uniform(1500, 2300)
    for k in range(3):
        puff(world(cx + rng.uniform(-4, 4), cy + rng.uniform(-4, 4), 0) + unreal.Vector(0, 0, z + rng.uniform(-100, 100)),
             (rng.uniform(9, 16), rng.uniform(7, 12), rng.uniform(1.6, 2.6)), "cloud", f"LC_Cloud_{i}_{k}")
for k in range(9):
    puff(world(volcano[0] + k * 1.6, volcano[1] + k * 1.0, 0) + unreal.Vector(0, 0, 1300 + k * 330),
         (3.0 + k * 0.9, 3.0 + k * 0.9, 2.4 + k * 0.5), "smoke", f"LC_Smoke_{k}")

# light
sun = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, -50, 35))
sun.set_actor_label("Sun")
sun.get_editor_property("light_component").set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sun.get_editor_property("light_component").set_editor_property("intensity", 5.0)      # half of the default 10: it was too bright
sky = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sky.set_actor_label("SkyLight")
sc = sky.get_editor_property("light_component")
sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sc.set_editor_property("real_time_capture", True)
sc.set_editor_property("intensity", 0.5)
unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)).set_actor_label("SkyAtmosphere_Land")
start = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, world(*SPAWN, 120))
start.set_actor_label("PlayerStart")

exec(open(REPO + r"\game\unreal_export\import_liquids.py").read())     # water, lava, crater (build_liquids.py first)
exec(open(REPO + r"\game\unreal_export\add_portal_aura.py").read())
unreal.EditorLevelLibrary.save_current_level()
len(unreal.EditorLevelLibrary.get_all_level_actors())
