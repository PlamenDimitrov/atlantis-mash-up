"""blender -b medic-g1.blend --python sheet.py : front, side, 3/4, bust, back, back without hair, LOD2 and from above (with the head from ../head) in one sheet.png"""
import bpy, math, os, numpy as np
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); s = bpy.context.scene; arm = s.objects["root"]
with bpy.data.libraries.load(os.path.join(HERE, "../head/medic-head.blend")) as (a, b): b.objects = [n for n in a.objects if n == "medic_female_head_hq"]
for o in b.objects: s.collection.objects.link(o); o.parent = arm; o.modifiers[0].object = arm
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.08, .73, .22, 1) ; s.render.film_transparent = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; cam.data.ortho_scale = 178; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
s.render.resolution_x, s.render.resolution_y = 900, 1200; out = []
for az, el, mode, sc, cz in ((0, 0, "", 178, 86), (90, 0, "", 178, 86), (-38, 8, "", 178, 86), (0, 0, "", 75, 132), (180, 0, "", 178, 86), (150, 12, "nohair", 178, 86), (-38, 8, "lod2", 178, 86), (-30, 50, "", 150, 95)):
    cam.data.ortho_scale = sc
    for o in b.objects: o.hide_render = mode == "nohair"
    for o in s.objects:
        if o.type == "MESH" and "_g1_" in o.name: o.hide_render = o.name.endswith("_lod2") != (mode == "lod2") 
    q, e = math.radians(az), math.radians(el); d = V((math.sin(q)*math.cos(e), -math.cos(q)*math.cos(e), math.sin(e))); cam.location = V((0, 5, cz)) + d*1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k)*math.cos(f), -math.cos(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
    p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(1200, 900, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([80, 221, 128])/255*(1 - al), np.ones_like(al)], 2))
S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
