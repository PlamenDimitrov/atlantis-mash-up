"""Puts Port Mercy's props into the level L_WaterCity2 (server map 4). Run in the open editor with that level open,
Play stopped, after import_port_mercy.py and build_level_dungeon.py with MAP = "watercity2". Safe to run again: only actors called PM_* are replaced. Saves the level.
The places come from game/maps/watercity2/props.json (made by build_props_port_mercy.py)."""
import json

import unreal

DIR = r"D:\Projects\atlantismashup\game\maps\watercity2"
L = unreal.EditorLevelLibrary
if unreal.EditorLevelLibrary.get_editor_world().get_name() != "L_WaterCity2":
    raise RuntimeError("Open L_WaterCity2 first")
for a in L.get_all_level_actors():
    if a.get_actor_label().startswith("PM_"):
        a.destroy_actor()


def put(asset, x, y, z, label, scale, yaw=0.0, mat=None):
    a = L.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector((x - 128) * 100.0, (y - 128) * 100.0, z), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(asset))
    if mat:
        c.set_material(0, unreal.load_asset(mat))
    c.set_cast_shadow(False)
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_collision_profile_name("NoCollision")
    a.set_actor_scale3d(unreal.Vector(*scale))


props = json.load(open(DIR + r"\props.json"))
props = props.get("props", props) if isinstance(props, dict) else props
for i, p in enumerate(props):
    mesh = p.get("mesh") or p.get("kind") or p.get("name")
    mesh = mesh if mesh.startswith("SM_PM_") else "SM_PM_" + mesh
    put("/Game/Props/PortMercy/" + mesh, p["x"], p["y"], p.get("z", 0.0), f"PM_{mesh[6:]}_{i}", (p["scale"],) * 3, p["yaw"])
result = (len(props), L.save_current_level())
