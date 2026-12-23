"""blender -b mage-staffs.blend --python sheet.py : both staffs whole, their heads from the front and turned, LOD2, and in the hand"""
import bpy, os, sys, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
import math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import shape
s = bpy.context.scene; arm = s.objects["root"]; own = [o for o in s.objects if o.type == "MESH"]; her = []
for f, names in (("../head/mage-head.blend", ("head_hq", "helm_g1_hq")), ("../g0/mage-g0.blend", ("armor_g0_hq", "pants_g0_hq", "gloves_g0_hq", "boots_g0_hq"))):
    with bpy.data.libraries.load(os.path.join(HERE, f)) as (a, b): b.objects = ["mage_female_" + n for n in names]
    for o in b.objects: s.collection.objects.link(o); o.parent = arm; o.modifiers[0].object = arm; her.append(o)
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (shape.D, shape.E1, shape.E2, shape.G)); H = 1400; out = []
def shot(wd, mid, sc, show, turn=0, hand=False):
    for o in own: o.hide_render = o.name not in show
    for o in her: o.hide_render = not hand
    if hand: R = Matrix.Rotation(math.radians(-30), 3, "Z") @ Matrix.Rotation(math.radians(90 - 8), 3, "X"); c = V((-6, 0, 88))
    else: q = Quaternion(D, math.radians(turn)); r = q @ E1; R = Matrix((r, D, r.cross(D))).transposed(); c = G + D*mid
    cam.matrix_world = Matrix.Translation(c + R.col[2]*1000) @ R.to_4x4(); cam.data.ortho_scale = sc; k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, H; p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(H, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([80, 221, 128])/255*(1 - al), np.ones_like(al)], 2))
n0, n1 = "mage_female_weapon_g0_hq", "mage_female_weapon_g1_hq"
shot(260, 7.5, 142, [n0]); shot(260, 7.5, 142, [n1]); shot(620, 56, 48, [n0]); shot(760, 56, 48, [n1]); shot(480, 56, 48, [n0], 50); shot(560, 56, 48, [n1], 50); shot(220, 7.5, 142, [n0 + "_lod2"]); shot(220, 7.5, 142, [n1 + "_lod2"]); shot(1000, 0, 190, [n1], hand=True)
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
