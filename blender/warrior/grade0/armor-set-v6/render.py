"""blender -b warrior-leather-v6.blend --python render.py -- <tag> [lod2] [walk] [close]"""
import bpy, math, os, sys
from mathutils import Vector as V, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index("--") + 1:]; tag = a[0]; s = bpy.context.scene
for o in s.objects:
    if o.type == "MESH": l2 = o.name.endswith("_lod2"); o.hide_viewport = o.hide_render = l2 != ("lod2" in a)
arm = s.objects["root"]
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.70, .70, .72, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .60; s.render.film_transparent = True
def sun(rot, e, sh=True): L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .15; L.use_shadow = sh; o = bpy.data.objects.new("s", L); o.rotation_euler = rot; s.collection.objects.link(o); return o
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; cam.data.clip_start = 1
key = sun((0, 0, 0), 3.0); fill = sun((0, 0, 0), .5, False)
def shot(name, az, el, tgt, scale, rx, ry):
    t = V(tgt) * 100; q = math.radians(az); e = math.radians(el); d = V((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))); cam.location = t + d * 1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for L, da, de in ((key, -35, 48), (fill, 50, 15)): k = math.radians(az + da); f = math.radians(de); v = V((math.sin(k) * math.cos(f), -math.cos(k) * math.cos(f), math.sin(f))); L.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale * 100; s.render.resolution_x = rx; s.render.resolution_y = ry; s.render.filepath = os.path.join(HERE, "renders", f"{tag}_{name}.png"); bpy.ops.render.render(write_still=True)
def turnb(n, ax, deg):
    b = arm.pose.bones[n]; q = b.bone.matrix_local.to_quaternion().inverted() @ V(ax); b.rotation_mode = "QUATERNION"; b.rotation_quaternion = Quaternion(q, math.radians(deg)) @ b.rotation_quaternion
if "holes" in a:       # backs of faces glow magenta: anything seen through a gap shows up
    nt = bpy.data.materials["M_warrior_male_gear"].node_tree; bpy.data.materials["M_warrior_male_gear"].use_backface_culling = False
    ge, em, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader"); em.inputs[0].default_value = (1, 0, 1, 1); em.inputs[1].default_value = 3
    nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]); nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
if "walk" in a:     # +x rotation swings a hanging limb forward? sign: -deg about X moves the foot to -Y
    for n, d in (("thigh_l", -28), ("calf_l", 14), ("thigh_r", 20), ("calf_r", 32), ("upperarm_l", 22), ("lowerarm_l", -8), ("upperarm_r", -24), ("lowerarm_r", -20), ("spine_03", 2), ("foot_r", 10)): turnb(n, (1, 0, 0), d)
    turnb("spine_03", (0, 0, 1), 6)
V4 = (("front", 0, 0), ("side", -90, 0), ("back", 180, 0), ("34", -38, 12))
if "zoom" in a:
    for n, az, el, t, sc in (("sh_back", 180, 0, (.36, 0, 1.66), .28), ("sh_front", 0, 0, (.36, 0, 1.66), .28), ("sh_top", -20, 50, (-.36, 0, 1.66), .3), ("ankle_back", 180, 0, (.18, 0, .16), .3), ("ankle_side", 90, 0, (.18, 0, .16), .4), ("nose", -90, 0, (0, -.1, 1.8), .25), ("collar", 0, 10, (0, -.1, 1.66), .4), ("lap", 0, 0, (0, 0, .85), .5)): shot(n, az, el, t, sc, 500, 500)
elif "close" in a:
    for n, az, el, t, sc in (("face", 0, 0, (0, 0, 1.76), .52), ("faceside", -90, 0, (0, .04, 1.74), .56), ("face34", -40, 8, (0, 0, 1.72), .6), ("chest", 0, 0, (0, 0, 1.42), .95), ("back", 180, 0, (0, 0, 1.5), 1.0), ("belt", 0, 0, (0, 0, .85), .85), ("boot", -35, 10, (-.18, 0, .27), .62), ("hand", -90, 0, (-.65, -.2, 1.2), .5), ("hand2", 0, 0, (-.65, -.2, 1.2), .5), ("top34", -30, 45, (0, 0, 1.55), 1.2)): shot(n, az, el, t, sc, 700, 700)
else:
    for n, az, el in V4 + ((("34b", 145, 12), ("game", -20, 50)) if "walk" in a or "lod2" in a or "holes" in a else ()): shot(n, az, el, (0, 0, .99), 2.1, 700, 850)
