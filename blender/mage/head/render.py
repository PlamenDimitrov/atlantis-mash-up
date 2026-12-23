"""blender -b mage-head.blend --python render.py -- <tag> <views> [lod2] [nohelm] [run] [body] [holes]"""
import bpy, math, os, sys
from mathutils import Vector as V, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index("--") + 1:]; tag, want = a[0], a[1].split(","); s = bpy.context.scene; arm = s.objects["root"]
for o in list(s.objects):
    if o.type == "MESH": o.hide_render = o.hide_viewport = (o.name.endswith("_lod2") != ("lod2" in a)) or ("helm" in o.name and "nohelm" in a)
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
if "body" in a:
    m = bpy.data.materials.new("grey"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.12, .16, .36, 1)
    for p in ("armor_g1", "pants_g1", "boots_g1", "gloves_g1"):
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, f"../../../game/characters/mage/gear/mage_female_{p}.fbx"))
        for o in set(bpy.data.objects) - old:
            if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m); o.parent = arm; o.matrix_parent_inverse.identity(); o.matrix_basis.identity(); next(x for x in o.modifiers if x.type == "ARMATURE").object = arm
if "holes" in a:
    mt = bpy.data.materials["M_mage_head"]; mt.use_backface_culling = False; nt = mt.node_tree; ge, em, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader"); em.inputs[0].default_value = (1, 0, 1, 1); em.inputs[1].default_value = 3
    nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]); nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
def turn(n, ax, deg): b = arm.pose.bones[n]; b.rotation_mode = "QUATERNION"; b.rotation_quaternion = Quaternion(b.bone.matrix_local.to_quaternion().inverted() @ V(ax), math.radians(deg)) @ b.rotation_quaternion
if "run" in a:
    for n, d in (("thigh_l", -35), ("calf_l", 30), ("thigh_r", 35), ("calf_r", 45), ("upperarm_l", 40), ("upperarm_r", -40), ("spine_03", 8), ("neck_01", -5)): turn(n, (1, 0, 0), d)
    turn("head", (0, 0, 1), 14)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
cen = 171.3 - (375 - 82) * .07; full = 756 * .07
VIEWS = dict(front=(0, 0, (0, 0, cen), full), side=(90, 0, (0, 3, cen), full), back=(180, 0, (0, 3, cen), full), q34=(-38, 6, (0, 0, cen), full), q34b=(145, 12, (0, 3, cen), full), top=(-20, 50, (0, 0, 150), 190), cfront=(0, 0, (0, 0, 154.5), 26), cside=(90, 0, (0, -3, 154.5), 26), c34=(-38, 4, (0, -2, 154.5), 26), c34b=(35, 4, (0, -2, 154.5), 26), body=(-35, 10, (0, 0, 120), 115), bodyb=(150, 10, (0, 0, 120), 115), bodyf=(0, 0, (0, 0, 120), 115), bodys=(90, 0, (0, 0, 120), 115))
for n in want:
    az, el, t, sc = VIEWS[n]; q, e = math.radians(az), math.radians(el); d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))); cam.location = V(t) + d * 1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    k, f = math.radians(az - 30), math.radians(50); v = V((math.sin(k) * math.cos(f), -math.cos(k) * math.cos(f), math.sin(f))); L.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = sc; s.render.resolution_x = s.render.resolution_y = 160 if n == "top" else 756; s.render.filepath = os.path.join(HERE, "renders", f"{tag}_{n}.png"); bpy.ops.render.render(write_still=True)
