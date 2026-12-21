"""The stick that steers the Medic's Attack Drone: a grip with a collar and a button on top (static mesh).

  blender -b --factory-startup --python game/unreal_export/build_drone_stick.py -- medic
Writes game/props/drone/drone_stick.fbx, centred where the fist holds it, +Z up the stick.
"""
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
if sys.argv[-1] != "medic":
    sys.argv.append("medic")
from build_rifle_armor_g1_hq import ROOT, g, make_colored_mesh
from build_medic_female_helm_g0_hq import Piece, GEAR, V


def main():
    g.base.clear_scene()
    m = Piece(0)
    m.turned(V((0, 0, -62)), V((0, 0, -46)), [(0, 17), (1, 13)], "bronze", 10)                  # foot
    m.turned(V((0, 0, -46)), V((0, 0, 44)), [(0, 13), (.3, 16), (.55, 13), (.8, 16), (1, 13)], "leather", 10)   # grip
    m.turned(V((0, 0, 44)), V((0, 0, 60)), [(0, 17), (.6, 22), (1, 18)], "gold", 10)            # collar
    m.turned(V((0, 0, 60)), V((0, 0, 74)), [(0, 12), (.6, 14), (1, 7)], "glow", 10)             # the button
    m.turned(V((0, 16, 30)), V((0, 34, 30)), [(0, 4), (1, 4)], "bronze", 6)                       # trigger tab
    mesh = make_colored_mesh("drone_stick", m.vertices, m.faces, m.colors)
    material = bpy.data.materials.new("M_medic_female_gear")
    material.use_nodes = True
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(GEAR / "medic_female_gear_palette.png"))
    material.node_tree.links.new(texture.outputs["Color"],
                                 material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    mesh.data.materials.append(material)
    print("STICK", g.base.triangles(mesh), "triangles")
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(ROOT / "game/props/drone/drone_stick.fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, embed_textures=False)


if __name__ == "__main__":
    main()
