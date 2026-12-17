"""Adds simple city props to L_LandCity: buildings and pillars around a plaza, trees, and rocks.

All props are BasicShapes (cubes, cylinders, spheres) with collision, so the hero can be blocked by them.
Every prop is labelled LC_* and the script removes old LC_* props before placing new ones, so it is safe to run again.
The plaza around the origin (where the PlayerStart is) is kept clear.

Run inside the open editor (Output Log > Cmd box):
    py "D:/Projects/atlantismashup/game/unreal_export/improve_land_city.py"

Or headless, without saving (the level is changed in memory only):
    UnrealEditor-Cmd.exe <project> -ExecutePythonScript="...\\improve_land_city.py" -unattended -nop4 -nosplash -NullRHI

The script does not save the map. Review it in the viewport, then save with Ctrl+S.
"""
import math
import random

import unreal

MAP = "L_LandCity"
MAP_PATH = "/Game/Maps/L_LandCity"
PREFIX = "LC_"
CUBE = "/Engine/BasicShapes/Cube.Cube"
CYLINDER = "/Engine/BasicShapes/Cylinder.Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere.Sphere"
# Props use the default engine material, so their colour is the default grey.
# Colour them later with a material instance when the look is decided.


def open_map():
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world is None or world.get_name() != MAP:
        unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)


def actor_subsystem():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def remove_old_props(sub):
    for actor in sub.get_all_level_actors():
        if actor.get_actor_label().startswith(PREFIX):
            sub.destroy_actor(actor)


def place(sub, mesh_path, label, loc, scale, yaw=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    actor = sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc),
                                       unreal.Rotator(0.0, yaw, 0.0))
    actor.set_actor_label(f"{PREFIX}{label}")
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor


def polar(radius, angle_deg):
    a = math.radians(angle_deg)
    return (radius * math.cos(a), radius * math.sin(a))


def add_buildings(sub):
    """Eight buildings on a ring around the plaza, with varied heights."""
    rng = random.Random(7)
    for i in range(8):
        x, y = polar(1400.0, i * 45.0 + 22.5)
        w, d = rng.uniform(2.0, 3.5), rng.uniform(2.0, 3.5)
        h = rng.uniform(3.0, 7.0)
        place(sub, CUBE, f"Building_{i}", (x, y, h * 50.0), (w, d, h), yaw=rng.uniform(-10, 10))


def add_pillars(sub):
    """Four pillars around the start, leaving the middle open."""
    for i in range(4):
        x, y = polar(650.0, i * 90.0 + 45.0)
        place(sub, CYLINDER, f"Pillar_{i}", (x, y, 150.0), (1.0, 1.0, 3.0))


def add_trees(sub):
    """Six trees: a cylinder trunk with a sphere crown, spread outside the ring."""
    for i in range(6):
        x, y = polar(2300.0, i * 60.0 + 10.0)
        place(sub, CYLINDER, f"TreeTrunk_{i}", (x, y, 100.0), (0.4, 0.4, 2.0))
        place(sub, SPHERE, f"TreeCrown_{i}", (x, y, 320.0), (2.0, 2.0, 2.0))


def add_rocks(sub):
    """Rocks scattered at a distance, deterministic so repeat runs match."""
    rng = random.Random(21)
    for i in range(14):
        radius = rng.uniform(3000.0, 5500.0)
        x, y = polar(radius, rng.uniform(0.0, 360.0))
        s = rng.uniform(0.8, 2.2)
        place(sub, SPHERE, f"Rock_{i}", (x, y, 40.0 * s), (s, s, s * 0.7))


def main():
    open_map()
    sub = actor_subsystem()
    remove_old_props(sub)
    add_buildings(sub)
    add_pillars(sub)
    add_trees(sub)
    add_rocks(sub)
    unreal.log("Added city props to L_LandCity (8 buildings, 4 pillars, 6 trees, 14 rocks). Check the viewport, then save with Ctrl+S.")


main()
