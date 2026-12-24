"""blender -b g6.blend --python sheet.py : top row front, his left, his right, 3/4; bottom row back, 3/4 back, game camera, LOD2"""
import bpy, math, os, numpy as np
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); s = bpy.context.scene; arm = s.objects["root"]; HD = os.path.basename(HERE) == "head"
if not HD:
    with bpy.data.libraries.load(os.path.join(HERE, "../head/head.blend")) as (a, b): b.objects = [n for n in a.objects if n.startswith("warrior_male_head")]
    for o in b.objects: s.collection.objects.link(o); o.parent = arm; o.modifiers[0].object = arm
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
X, Y = 700, 900; s.render.resolution_x, s.render.resolution_y = X, Y; out = []; print("WHOLE", sum(len(o.data.polygons) for o in s.objects if o.type == "MESH" and not o.name.endswith("_lod2")))
for az, el, mode, sc, cz in ((0, 0, "", 252, 117), (90, 0, "", 252, 117), (-90, 0, "", 252, 117), (-38, 8, "", 252, 117), (180, 0, "", 252, 117), (142, 14, "", 252, 117), (35, 55, "", 380, 105), (145, 55, "", 380, 105), (38, 8, "lod2", 252, 117)):       # 7th and 8th: the game camera, front and back, half a picture each
    cam.data.ortho_scale = sc; C = V((0, 0, cz))
    for o in s.objects:
        if o.type == "MESH": o.hide_render = o.name.endswith("_lod2") != (mode == "lod2")
    q, e = math.radians(az), math.radians(el); d = V((math.sin(q)*math.cos(e), -math.cos(q)*math.cos(e), math.sin(e))); cam.location = C + d*1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k)*math.cos(f), -math.cos(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
    p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(Y, X, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([150, 170, 165])/255*(1 - al), np.ones_like(al)], 2))
out[6:8] = [np.concatenate([a[:, X//4:X//4 + X//2] for a in out[6:8]], 1)]
S = np.concatenate([np.concatenate(out[4:], 1), np.concatenate(out[:4], 1)], 0); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
