"""blender -b g5.blend --python sheet.py : sheet.png with front, side, 3/4, back, 3/4 from behind; last panel small: game camera (high from above) twice, LOD2 front and back; top row: the head from front, side, back, 3/4 from behind."""
import bpy, math, os, numpy as np
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); s = bpy.context.scene; arm = s.objects["root"]
cen, sc, RX, RY = (0, 0, 89), 196, 750, 1000
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; s.render.film_transparent = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; cam.data.ortho_scale = sc
L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
s.render.resolution_x, s.render.resolution_y = RX, RY; out = []
with bpy.data.libraries.load(os.path.join(HERE, "../head/medic-head.blend")) as (a, b): b.objects = ["medic_female_head_hq", "medic_female_head_hq_lod2"]
for o in b.objects: s.collection.objects.link(o); o.parent = arm; o.modifiers[0].object = arm
VIEWS = [(*v, cen, sc) for v in ((0, 0, 0), (90, 0, 0), (-35, 14, 0), (180, 0, 0), (145, 14, 0), (-30, 52, 0), (150, 52, 0), (0, 8, 1), (180, 8, 1))] + [(az, el, 0, (0, 4, 162), 68) for az, el in ((0, 0), (90, 0), (180, 0), (150, 25))]
for az, el, lod, cen, z in VIEWS:
    cam.data.ortho_scale = z
    for o in s.objects:
        if o.type == "MESH": o.hide_viewport = False; o.hide_render = o.name.endswith("_lod2") != bool(lod)
    q, e = math.radians(az), math.radians(el); d = V((math.sin(q)*math.cos(e), -math.cos(q)*math.cos(e), math.sin(e)))
    cam.location = V(cen) + d*1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k)*math.cos(f), -math.cos(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
    p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(RY, RX, 4); bpy.data.images.remove(im)
    al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([150, 170, 165])/255*(1 - al), np.ones_like(al)], 2))
h = [o.reshape(RY//2, 2, RX//2, 2, 4).mean((1, 3)) for o in out[5:9]]
close = out[9:]; out = out[:5] + [np.concatenate([np.concatenate(h[2:], 1), np.concatenate(h[:2], 1)], 0)]
S = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0)
c = np.concatenate([o[125:875, 94:656] for o in close], 1)[:, :S.shape[1]]; c = np.pad(c, ((0, 0), (0, S.shape[1] - c.shape[1]), (0, 0)), 'edge'); S = np.concatenate([S, c], 0)
im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel()
im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
