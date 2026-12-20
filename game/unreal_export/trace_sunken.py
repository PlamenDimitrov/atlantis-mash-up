"""Finds the LandCity tiles the walk map calls open although the ground there has sunk (river and lava banks), and writes
them to game/maps/landcity/sunken.txt (one "x y" client tile per line). build_walkmap.py blocks them.

Run inside the open editor with L_LandCity loaded and Play stopped, after the terrain changes (unreal-mcp, run_python).
"""
import os

import unreal

SUNK = -100.0   # cm: walkable ground is never this low; the river bed is 2.5 m down

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
root = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
tiles = open(os.path.join(unreal.Paths.project_content_dir(), "WalkMaps", "LandCity.bin"), "rb").read()
path = os.path.join(root, "game", "maps", "landcity", "sunken.txt")
found = set(tuple(map(int, line.split())) for line in open(path)) if os.path.exists(path) else set()
for sy in range(256):
    for sx in range(256):
        if tiles[sy * 256 + sx] & 4:
            continue
        x, y = sx - 128, sy - 128
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * 100, y * 100, 3000), unreal.Vector(x * 100, y * 100, -3000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        if hit and hit.to_tuple()[4].z < SUNK:
            found.add((x, y))
with open(path, "w", newline="\n") as out:
    out.writelines("%d %d\n" % t for t in sorted(found))
result = "%d sunken tiles" % len(found)
result
