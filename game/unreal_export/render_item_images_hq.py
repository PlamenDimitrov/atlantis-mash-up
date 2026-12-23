"""Bag pictures of the painted items: renders the models of blender/<hero>/ to game/characters/<hero>/gear/images/<code>.png.
    blender -b --python game/unreal_export/render_item_images_hq.py -- mage medic ...
Then: python game/unreal_export/upload_item_images.py <code ...>. Projects that do not exist yet are skipped."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEX = {"mage": "female", "medic": "female", "rifle": "male", "warrior": "male"}
# hero -> item -> (project, model, texture); {h} hero, {s} sex
SETS = {f"{slot}_g{g}": (f"g{g}", "{h}_{s}_%s_g%d_hq" % (slot, g), "{h}_g%d" % g)
        for slot in ("armor", "pants", "gloves", "boots") for g in (0, 1)}
HELM = {"mage": ("head", "{h}_{s}_helm_g1_hq", "{h}_head"), "rifle": ("g1", "{h}_{s}_head_g1_hq", "{h}_g1")}
WEAPON = {"rifle": ("grade1/main-weapon", "rifle-grade1-weapon_LOD0", "palette"),      # a palette of flat colours, without glow
          "mage": ("staff-water", "{h}_{s}_weapon_g1_hq", "mage_staff_water")}
OFFHAND = {"medic": ("drone", "medic_drone_hq", "medic_drone"), "rifle": ("revolver-water", "rifle_revolver_hq", "rifle_revolver-water")}


def items(hero):
    found = dict(SETS)
    found["helm_g1"] = HELM.get(hero, ("g1", "{h}_{s}_helm_g1_hq", "{h}_g1"))
    found["weapon_g1"] = WEAPON.get(hero, ("weapon-water", "{h}_{s}_weapon_g1_hq", "{h}_weapon-water"))
    found["offhand_g1"] = OFFHAND.get(hero, ("shield-water", "{h}_shield_hq", "{h}_shield-water"))
    return {k: [part.format(h=hero, s=SEX[hero]) for part in v] for k, v in found.items()}


def material(folder, texture):
    mat = bpy.data.materials.new(texture)
    mat.use_nodes = True
    mat.use_backface_culling = True
    tree, shader = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.8
    for name, socket in ((texture + ".png", "Base Color"), (texture + "_glow.png", None)):
        if not os.path.exists(os.path.join(folder, name)):
            break
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(os.path.join(folder, name))
        if socket:
            base = node
            tree.links.new(node.outputs[0], shader.inputs[socket])
    tree.links.new(base.outputs[0], shader.inputs["Emission Color"])
    add = tree.nodes.new("ShaderNodeMath")          # a little light of its own everywhere, more where it glows
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value, add.inputs[2].default_value = 0.6, 0.18
    if node is not base:
        tree.links.new(node.outputs[0], add.inputs[0])
    else:
        add.inputs[0].default_value = 0
    tree.links.new(add.outputs[0], shader.inputs["Emission Strength"])
    return mat


def hero_of(code):
    return code.split("_")[0]


def picture(code, slot, folder, model, texture):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(folder, model + ".fbx"))
    points, mat = [], material(folder, texture)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    # a weapon lies diagonally, the rest is seen a little from the side and above
    for o in meshes:
        world = o.matrix_world.copy()
        o.parent = None
        o.modifiers.clear()
        o.data.transform(world)
        o.matrix_world = Matrix()
        o.data.materials.clear()
        o.data.materials.append(mat)
        if slot == "gloves":            # the hands hang far apart on the body: bring them together
            side = {i: 1 if v.co.x > 0 else -1 for i, v in enumerate(o.data.vertices)}
            for s in (-1, 1):
                own = [v for i, v in enumerate(o.data.vertices) if side[i] == s]
                near = min(abs(v.co.x) for v in own)
                for v in own:
                    v.co.x -= s * (near - 0.03)
        points += [v.co.copy() for v in o.data.vertices]
    if slot == "weapon":
        middle = sum(points, Vector()) / len(points)
        a = max(points, key=lambda p: (p - middle).length)
        b = max(points, key=lambda p: (p - a).length)
        low, high = (a, b) if (a - middle).length < (b - middle).length else (b, a)
        if hero_of(code) in ("mage", "medic"):          # their heavy end, the glass ball, belongs up
            low, high = high, low
        turn = (high - low).rotation_difference(Vector((0.62, 0, 0.78)))
        for o in meshes:
            o.data.transform(turn.to_matrix().to_4x4())
        points = [turn @ p for p in points]
    yaw, pitch = {"weapon": (0, 0), "offhand": (62 if "shield" in model else 25, 10), "helm": (28, 8)}.get(slot, (18, 6))
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    toward = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    look = (-toward).to_track_quat("-Z", "Y")
    flat = [look.inverted() @ p for p in points]
    lo = Vector([min(p[i] for p in flat) for i in range(3)])
    hi = Vector([max(p[i] for p in flat) for i in range(3)])
    size = max(hi.x - lo.x, hi.y - lo.y) * 1.06
    scene = bpy.context.scene
    eye = bpy.data.cameras.new("eye")
    eye.type, eye.ortho_scale, eye.clip_end = "ORTHO", size, 1000
    camera = bpy.data.objects.new("eye", eye)
    scene.collection.objects.link(camera)
    camera.rotation_mode = "QUATERNION"
    camera.rotation_quaternion = look
    camera.location = look @ Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z + size))
    scene.camera = camera
    for energy, angle in ((2.6, (50, 0, 35)), (1.0, (65, 0, -60))):
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy, sun.angle = energy, 0.3
        lamp = bpy.data.objects.new("sun", sun)
        lamp.rotation_euler = [math.radians(v) for v in angle]
        scene.collection.objects.link(lamp)
    scene.world = bpy.data.worlds.new("w")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(ROOT, "game", "characters", hero_of(code), "gear", "images", code + ".png")
    bpy.ops.render.render(write_still=True)
    print("PICTURE", code)


for name in sys.argv[sys.argv.index("--") + 1:]:
    hero, _, only = name.partition(":")          # mage or mage:offhand_g1
    for item, (project, model, texture) in items(hero).items():
        where = os.path.join(ROOT, "blender", hero, project)
        if (only and item != only) or not os.path.exists(os.path.join(where, model + ".fbx")):
            continue
        picture(f"{hero}_{item}", item.split("_")[0], where, model, texture)
