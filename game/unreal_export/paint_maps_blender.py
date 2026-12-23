"""Called by paint_maps.py: builds one map as a small 3D model and renders it as the game camera would see it."""
import math
import random
import sys

import bpy
import numpy as np

src, out = sys.argv[sys.argv.index("--") + 1:]
data = np.load(src, allow_pickle=True)
W, H, ACROSS, U0, V0, FLAT = [float(v) for v in data["size"]]
draft, wet = bool(data["draft"]), bool(data["wet"])
rnd = random.Random(2)
Q = 1 / math.sqrt(2)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


hexa = lambda s: lin([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def material(name, strength=0.0):
    """Painted by the colours of the mesh; the alpha of a colour says how much of it glows."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Col"
    links.new(color.outputs["Color"], shader.inputs["Base Color"])
    links.new(color.outputs["Color"], shader.inputs["Emission Color"])
    times = nodes.new("ShaderNodeMath")
    times.operation = "MULTIPLY"
    times.inputs[1].default_value = 1.7
    links.new(color.outputs["Alpha"], times.inputs[0])
    links.new(times.outputs[0], shader.inputs["Emission Strength"])
    shader.inputs["Roughness"].default_value = .8
    return m


paint = material("Paint")


def make(name, verts, faces, colors, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    loops = np.empty(len(mesh.loops), int)
    per_face = np.repeat(np.asarray(colors, np.float32), [len(f) for f in faces], axis=0)
    layer.data.foreach_set("color", per_face.ravel())
    mesh.materials.append(paint)
    if smooth:
        mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return obj


# the ground: one flat square for every half tile, with walls where the height changes, so the edges stay sharp
h, col, glow, hole = data["h"], lin(data["col"]), data["glow"], data["hole"]
n = h.shape[0]
edge = (np.arange(n + 1)) / 2 - .5 - 128
spot = lambda a, b, z: ((b - a) * Q, (a + b) * Q, z)
verts, faces, colors = [], [], []
sharp = not wet
if sharp:
    base = -5.5
    for j in range(n):
        for i in range(n):
            if hole[j, i]:
                continue
            z, c = float(h[j, i]), (*col[j, i], glow[j, i])
            k = len(verts)
            verts += [spot(edge[i], edge[j], z), spot(edge[i + 1], edge[j], z), spot(edge[i + 1], edge[j + 1], z), spot(edge[i], edge[j + 1], z)]
            faces.append((k, k + 1, k + 2, k + 3))
            colors.append(c)
            side = (*(col[j, i] * .8), glow[j, i] * .4)
            for di, dj, a, b in ((-1, 0, 0, 3), (0, -1, 0, 1), (1, 0, 1, 2), (0, 1, 3, 2)):     # the first two face the camera
                y, x = j + dj, i + di
                other = base if not (0 <= x < n and 0 <= y < n) or hole[y, x] else float(h[y, x])
                if other < z - .02:
                    p, q = verts[k + a], verts[k + b]
                    m = len(verts)
                    verts += [p, q, (q[0], q[1], other), (p[0], p[1], other)]
                    faces.append((m, m + 1, m + 2, m + 3))
                    colors.append(side)
else:                                                       # under water everything is worn round
    index = -np.ones((n, n), int)
    for j in range(n):
        for i in range(n):
            if not hole[j, i]:
                index[j, i] = len(verts)
                verts.append(spot(edge[i] + .25, edge[j] + .25, float(h[j, i])))
    for j in range(n - 1):
        for i in range(n - 1):
            f = (index[j, i], index[j, i + 1], index[j + 1, i + 1], index[j + 1, i])
            if min(f) >= 0:
                faces.append(tuple(int(v) for v in f))
                colors.append((*col[j, i], glow[j, i]))
make("Ground", verts, faces, colors, smooth=wet)

verts, faces, colors = [], [], []


def add(points, polys, color, shine=0.0):
    k = len(verts)
    verts.extend(points)
    for p in polys:
        faces.append(tuple(k + i for i in p))
        colors.append((*(np.asarray(color)), shine))


def around(x, y, rings, color, sides=8, shine=0.0, turn=0.0, squash=1.0):
    """A turned shape: rings of (radius, height) from the bottom up."""
    r, s, _ = spot(x - 128, y - 128, 0)
    pts = [(r + a * math.cos(turn + i * math.tau / sides), s + a * squash * math.sin(turn + i * math.tau / sides), z) for a, z in rings for i in range(sides)]
    polys = [(q * sides + i, q * sides + (i + 1) % sides, (q + 1) * sides + (i + 1) % sides, (q + 1) * sides + i) for q in range(len(rings) - 1) for i in range(sides)]
    add(pts, polys + [tuple(range((len(rings) - 1) * sides, len(rings) * sides))], color, shine)


def block(x, y, w, d, z0, z1, color, shine=0.0):
    a, b = x - 128, y - 128
    pts = [spot(a + sx * w / 2, b + sy * d / 2, z) for z in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add(pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], color, shine)


def level(x, y):
    i, j = int((x + .5) * 2), int((y + .5) * 2)
    return float(h[min(max(j, 0), n - 1), min(max(i, 0), n - 1)])


for kind, x, y, _, s, extra, tint in data["props"]:
    c, z = hexa(tint), level(x, y) if kind not in ("house", "fountain", "tower", "volcano") else 0.0
    if kind in ("tree", "pine"):
        around(x, y, [(.22 * s, z), (.16 * s, z + .7 * s)], hexa("5a4028"), 5)
        if kind == "pine":
            for k in range(3):
                around(x, y, [(s * (.75 - k * .18), z + s * (.45 + k * .5)), (.02, z + s * (1.25 + k * .5))], c * (.8 + .2 * k), 7)
        else:
            around(x, y, [(.45 * s, z + .5 * s), (.85 * s, z + .95 * s), (.75 * s, z + 1.45 * s), (.3 * s, z + 1.85 * s)], c, 7, turn=rnd.random())
    elif kind == "crystal":
        around(x, y, [(.32 * s * .6, z), (.42 * s * .6, z + s * .55), (.02, z + s)], c, 5, .55, extra * 6)
    elif kind == "column":
        around(x, y, [(1.05, z), (1.05, z + .4), (.68, z + .5), (.6, z + s), (.95, z + s + .15), (.95, z + s + .5)], c, 10)
    elif kind in ("torch", "fire"):
        wide = 1.6 if kind == "fire" else .75
        around(x, y, [(wide, z), (wide * .7, z + .9), (wide * 1.1, z + 1.2)], hexa("3a3330"), 8)
        around(x, y, [(wide * .8, z + 1.2), (wide * .7, z + 1.8), (.05, z + 1.4 + s)], c, 6, 2.2)
    elif kind == "tent":
        around(x, y, [(s * .95, z), (.05, z + s * 1.15)], c, 6, turn=extra)
        around(x, y, [(.12, z + s * 1.05), (.1, z + s * 1.5)], hexa("5a4028"), 4)
    elif kind == "coral":
        for k in range(4):
            a = k * 1.6 + extra * 6
            around(x + .5 * math.cos(a), y + .5 * math.sin(a), [(.3, z), (.26, z + s * .5), (.42, z + s * (.8 + .1 * k)), (.1, z + s * (1 + .1 * k))], c * (.85 + .1 * k), 5)
    elif kind == "rock":
        around(x, y, [(s, z - .3), (s * .8, z + s * .7), (s * .3, z + s)], c, 6, turn=rnd.random() * 6)
    elif kind == "tower":
        block(x, y, 4, 4, 0, s, c)
        around(x, y, [(3.0, s), (.05, s + 3.2)], hexa("9c4030"), 4, turn=0)
    elif kind == "fountain":
        around(x, y, [(s, 0), (s, .9), (s * .85, .9)], c, 16)
        around(x, y, [(s * .84, .95), (.01, .95)], hexa("49b9e0"), 16, .35)
        around(x, y, [(s * .25, .9), (s * .16, 2.4), (s * .45, 2.6), (s * .45, 2.9)], c, 12)
        around(x, y, [(s * .30, 2.9), (s * .38, 3.6), (s * .3, 4.4), (.02, 4.8)], hexa("cfd9df"), 12)
    elif kind == "volcano":
        around(x, y, [(s, -.5), (s * .74, 4.5), (s * .5, 9), (s * .34, 13), (s * .27, 13.4), (s * .2, 12)], c, 18)
        around(x, y, [(s * .21, 12.3), (.02, 12.4)], hexa("ff6a18"), 18, 2.0)
    elif kind == "house":
        w, d = extra
        block(x, y, w, d, 0, s, hexa("d9cbaa"))
        a, b, over = x - 128, y - 128, .45
        w, d = w / 2 + over, d / 2 + over
        if w >= d:
            pts = [spot(a - w, b - d, s), spot(a + w, b - d, s), spot(a + w, b + d, s), spot(a - w, b + d, s), spot(a - w, b, s + d * .95), spot(a + w, b, s + d * .95)]
            polys = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
        else:
            pts = [spot(a - w, b - d, s), spot(a + w, b - d, s), spot(a + w, b + d, s), spot(a - w, b + d, s), spot(a, b - d, s + w * .95), spot(a, b + d, s + w * .95)]
            polys = [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5)]
        add(pts, polys, c)
make("Things", verts, faces, colors)

for x, y, z, power, tint in data["lights"]:
    lamp = bpy.data.lights.new("L", "POINT")
    lamp.energy, lamp.color, lamp.shadow_soft_size = power, hexa(tint), 1.0
    obj = bpy.data.objects.new("L", lamp)
    obj.location = spot(x - 128, y - 128, z)
    scene.collection.objects.link(obj)
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy, sun.color, sun.angle = (2.6, (.75, .95, 1.0), .15) if wet else (2.5, (1.0, .93, .82), .05)
obj = bpy.data.objects.new("Sun", sun)
obj.rotation_euler = (math.radians(38), math.radians(-34), 0)           # from the left and a little from the front
scene.collection.objects.link(obj)
world = bpy.data.worlds.new("World")
world.use_nodes = True
back = next(k for k in world.node_tree.nodes if k.type == "BACKGROUND")
back.inputs["Color"].default_value = (.35, .62, .85, 1) if wet else (.52, .58, .72, 1)
back.inputs["Strength"].default_value = .62
scene.world = world

cam = bpy.data.cameras.new("Cam")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", ACROSS, 2000
rise = math.asin(FLAT)
cam.shift_x, cam.shift_y = (W / 2 - U0) / W, (V0 - H / 2) / W
obj = bpy.data.objects.new("Cam", cam)
obj.location = (0, -600 * math.cos(rise), 600 * math.sin(rise))
obj.rotation_euler = (math.pi / 2 - rise, 0, 0)
scene.collection.objects.link(obj)
scene.camera = obj
r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12 if draft else 40
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
r.threads_mode, r.threads = "FIXED", 7
r.film_transparent = True
r.resolution_x, r.resolution_y, r.resolution_percentage = int(W), int(H), 50 if draft else 100
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
scene.view_settings.view_transform = "Standard"
r.filepath = out
bpy.ops.render.render(write_still=True)
