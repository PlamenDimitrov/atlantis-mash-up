"""Writes the FBX files of Port Mercy's level (game/maps/watercity2/level/SM_PT_*) or a preview, with export_dungeon_level.py.
blender -b --python game/unreal_export/export_port_mercy_level.py [-- --look out.png,x,y,size ...]      the preview shows the props of props.json too"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if "--" not in sys.argv:
    sys.argv.append("--")
file = os.path.join(HERE, "export_dungeon_level.py")
code = open(file, encoding="utf-8").read()
PROPS = '''
def props():
    import json
    from mathutils import Matrix
    base = os.path.join(DIR, "props")
    mat = bpy.data.materials.new("Props")
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    a, g = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeTexImage")
    a.image, g.image = bpy.data.images.load(os.path.join(base, "port_mercy_props.png")), bpy.data.images.load(os.path.join(base, "port_mercy_props_glow.png"))
    m, e, o = t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    m.inputs[1].default_value = .55
    t.links.new(g.outputs[0], m.inputs[0]), t.links.new(m.outputs[0], e.inputs[1]), t.links.new(a.outputs[0], e.inputs[0]), t.links.new(e.outputs[0], o.inputs[0])
    kinds = {}
    for p in json.load(open(os.path.join(DIR, "props.json"))):
        if p["mesh"] not in kinds:
            old = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=os.path.join(base, p["mesh"] + ".fbx"))
            ob = (set(bpy.data.objects) - old).pop()
            bpy.context.view_layer.update()
            kinds[p["mesh"]] = ob.data, ob.matrix_world.copy()
            ob.data.materials.clear()
            ob.data.materials.append(mat)
            bpy.data.objects.remove(ob)
        me, w = kinds[p["mesh"]]
        ob = bpy.data.objects.new("prop", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = Matrix.Translation((p["x"] - 128, 128 - p["y"], 0)) @ Matrix.Rotation(-math.radians(p["yaw"]), 4, "Z") @ Matrix.Scale(p["scale"], 4) @ w
'''
for a, b in (('"meridian": "SM_MD_"', '"meridian": "SM_MD_", "watercity2": "SM_PT_"'), ('else "dungeon"  ', 'else "watercity2"  '), ("default_value = 2.2", "default_value = 1.6"), ('if "--look" not in args:', PROPS + 'if "--look" not in args:'),
             ("        at = np.array((", '        "Props" in bpy.data.materials or props()\n        at = np.array((')):
    assert a in code, a
    code = code.replace(a, b, 1)
exec(compile(code, file, "exec"), {"__file__": file, "__name__": "__main__"})
