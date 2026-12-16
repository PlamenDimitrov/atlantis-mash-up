r"""Builds flat-coloured placeholder characters (male and female) with three LODs and a basic skeleton.

Run from anywhere. Blender does not need to be opened; this runs headless:

  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python game\unreal_export\build_placeholder_characters.py

Output, per role and gender, in game\characters\<role>\:
  <role>_<gender>.blend      source scene (LOD0 mesh and skeleton)
  <role>_<gender>_LOD0.fbx   full detail
  <role>_<gender>_LOD1.fbx   medium detail
  <role>_<gender>_LOD2.fbx   far away
"""
import os

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

ROLES = {
    'rifle': (0.25, 0.32, 0.18, 1.0),
    'warrior': (0.50, 0.12, 0.10, 1.0),
    'mage': (0.15, 0.25, 0.62, 1.0),
    'medic': (0.80, 0.85, 0.85, 1.0),
}

GENDERS = {
    'male': {'shoulder': 0.21, 'hip': 0.16, 'leg': 0.09, 'head': 0.12},
    'female': {'shoulder': 0.17, 'hip': 0.19, 'leg': 0.08, 'head': 0.11},
}

LODS = {'LOD0': 16, 'LOD1': 8, 'LOD2': 5}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = 1.0
    mat.diffuse_color = color
    return mat


def body_parts(g, seg):
    parts = []

    def cube(loc, scale):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        obj = bpy.context.active_object
        obj.scale = scale
        parts.append(obj)

    def cylinder(loc, radius, depth):
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=radius, depth=depth, location=loc)
        parts.append(bpy.context.active_object)

    def sphere(loc, radius):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(3, seg * 3 // 4), radius=radius, location=loc)
        parts.append(bpy.context.active_object)

    shoulder = g['shoulder']
    for x in (-0.11, 0.11):
        cylinder((x, 0, 0.45), g['leg'], 0.9)
    cube((0, 0, 0.9), (g['hip'] * 2, 0.2, 0.2))
    cube((0, 0, 1.25), (shoulder * 2, 0.22, 0.65))
    cylinder((0, 0, 1.6), 0.05, 0.1)
    sphere((0, 0, 1.73), g['head'])
    for x in (-(shoulder + 0.06), shoulder + 0.06):
        cylinder((x, 0, 1.2), 0.05, 0.7)
    return parts


def make_body(name, g, seg, material):
    parts = body_parts(g, seg)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    body.name = name
    body.data.materials.clear()
    body.data.materials.append(material)
    bpy.ops.object.shade_flat()
    return body


def make_armature(g):
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm_obj = bpy.context.active_object
    arm_obj.name = 'Armature'
    bpy.ops.object.mode_set(mode='EDIT')
    bones = arm_obj.data.edit_bones
    root = bones[0]
    root.name = 'root'
    root.head = (0, 0, 0)
    root.tail = (0, 0, 0.1)
    arm_x = g['shoulder'] + 0.06
    layout = {
        'pelvis': ((0, 0, 0.9), (0, 0, 1.25), 'root'),
        'spine': ((0, 0, 1.25), (0, 0, 1.6), 'pelvis'),
        'head': ((0, 0, 1.6), (0, 0, 1.85), 'spine'),
        'leg_l': ((0.11, 0, 0.9), (0.11, 0, 0.02), 'pelvis'),
        'leg_r': ((-0.11, 0, 0.9), (-0.11, 0, 0.02), 'pelvis'),
        'arm_l': ((arm_x, 0, 1.5), (arm_x, 0, 0.85), 'spine'),
        'arm_r': ((-arm_x, 0, 1.5), (-arm_x, 0, 0.85), 'spine'),
    }
    for name, (head, tail, parent) in layout.items():
        bone = bones.new(name)
        bone.head = head
        bone.tail = tail
        bone.parent = bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm_obj


def skin(body, arm_obj):
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')


def export_fbx(path, body, arm_obj):
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        apply_scale_options='FBX_SCALE_UNITS',
        bake_space_transform=False,
        object_types={'MESH', 'ARMATURE'},
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        bake_anim=False,
        path_mode='COPY',
        embed_textures=False,
    )


def main():
    out_root = os.path.join(ROOT, 'game', 'characters')
    for role, color in ROLES.items():
        out_dir = os.path.join(out_root, role)
        os.makedirs(out_dir, exist_ok=True)
        for gender, g in GENDERS.items():
            reset_scene()
            material = make_material(f'{role}_{gender}_flat', color)
            arm_obj = make_armature(g)
            for lod, seg in LODS.items():
                body = make_body(f'{role}_{gender}_{lod}', g, seg, material)
                skin(body, arm_obj)
                if lod == 'LOD0':
                    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, f'{role}_{gender}.blend'))
                export_fbx(os.path.join(out_dir, f'{role}_{gender}_{lod}.fbx'), body, arm_obj)
                bpy.data.objects.remove(body, do_unlink=True)
            print(f'[build] {role} {gender} done')


main()
