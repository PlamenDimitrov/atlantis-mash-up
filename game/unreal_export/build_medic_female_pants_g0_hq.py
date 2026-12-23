"""Build the Medic field trousers (G0) in Blender. Run in background with -- medic.

The trousers are one closed leather shell: two legs that tuck into the boot shafts, a bridged crotch and a high
waist that stays inside the armour when the torso bends. Grade 1 is built by build_medic_female_pants_g1_hq.py.
"""
import math
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import GEAR, ROOT, Piece, V, g
from build_rifle_head_g1_hq import make_colored_mesh

TAU = math.tau
HIP_BAND = (790, 150)          # where the thigh starts to follow the pelvis (start, blend length)
KNEE_BAND = 110                # blend length above the knee joint

# (z, half width, half depth) of one leg from the hem inside the boot up to the crotch.
LEG = [(448, 38, 38), (505, 40, 40), (522, 46, 46), (545, 51, 51), (600, 54, 53),
       (660, 57, 56), (730, 61, 61), (800, 66, 69), (862, 70, 77)]
LEG_DISTANT = [(448, 39, 39), (600, 55, 54), (862, 70, 77)]
# (z, half width, front, back) of the hips and waist, lofted from the legs' outer boundary.
HIP = [(862, 154, 80, 76), (884, 154, 98, 98), (907, 153, 116, 108), (940, 150, 124, 108),
       (968, 143, 120, 106), (1000, 129, 93, 88), (1030, 118, 88, 82), (1058, 108, 82, 78)]
HIP_DISTANT = [HIP[1], HIP[3], HIP[7]]


class Weighted(Piece):
    """A Piece whose vertices carry explicit bone weights (one bone, or a blend)."""

    def __init__(self, lod):
        super().__init__(lod)
        self.weights = []
        self.blend = None

    def vertex(self, point):
        index = super().vertex(point)
        self.weights.append(self.blend or {self.bone: 1.0})
        return index

    def finish(self, name, arm, material):
        mesh = make_colored_mesh(name, self.vertices, self.faces, self.colors)
        groups = {}
        for index, weights in enumerate(self.weights):
            for bone, weight in weights.items():
                if weight <= 1e-8:
                    continue
                assert bone in arm.data.bones, bone
                if bone not in groups:
                    groups[bone] = mesh.vertex_groups.new(name=bone)
                groups[bone].add([index], weight, "REPLACE")
        for vertex in mesh.data.vertices:
            assert abs(sum(group.weight for group in vertex.groups) - 1) < 1e-5, (name, vertex.index)
        mesh.data.materials.append(material)
        g.base.attach(mesh, arm)
        return mesh


def clamp(value):
    return min(1.0, max(0.0, value))


def ellipse(z, width, front, back, count):
    return [(width*math.sin(TAU*(i+.5)/count),
             -(front if math.cos(TAU*(i+.5)/count) >= 0 else back)*math.cos(TAU*(i+.5)/count), z)
            for i in range(count)]


def interp(rows, z):
    """Linear lookup in a list of (z, ...) rows."""
    if z <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if z <= b[0]:
            t = (z-a[0])/(b[0]-a[0])
            return tuple(x+(y-x)*t for x, y in zip(a[1:], b[1:]))
    return rows[-1][1:]


class Trousers(Weighted):
    """Millimetre-scale lofts on the fitted Medic rig."""

    def setup(self, joints):
        self.joints = joints
        self.sides = 4 if self.lod == 2 else 20
        self.leg_rows = LEG_DISTANT if self.lod == 2 else LEG
        self.hip_rows = HIP_DISTANT if self.lod == 2 else HIP

    def leg(self, side):
        hip, knee, ankle = (self.joints[f"{key}_{side}"]*1000 for key in ("thigh", "calf", "foot"))
        return hip, knee, ankle

    def leg_weights(self, z, side):
        _, knee, _ = self.leg(side)
        thigh, calf = f"thigh_{side}", f"calf_{side}"
        knee_mix = clamp((z-knee.z)/KNEE_BAND)
        hip_mix = clamp((z-HIP_BAND[0])/HIP_BAND[1])
        return {calf: (1-knee_mix)*(1-hip_mix), thigh: knee_mix*(1-hip_mix), "pelvis": hip_mix}

    def leg_at(self, side, z):
        """Centre and radii of the leg at height z, with the weights set for the next vertices."""
        hip, knee, ankle = self.leg(side)
        if z > knee.z:
            center = knee.lerp(hip, (z-knee.z)/(hip.z-knee.z))
        else:
            center = ankle.lerp(knee, (z-ankle.z)/(knee.z-ankle.z))
        width, depth = interp(self.leg_rows, z)
        self.blend = self.leg_weights(z, side)
        return center, width, depth

    def ring(self, center, sign, z, width, depth, lift=0):
        return [(center.x+sign*(width+lift)*math.sin(TAU*i/self.sides),
                 center.y-(depth+lift)*math.cos(TAU*i/self.sides), z) for i in range(self.sides)]

    def base(self, hip_colors="leather"):
        """Two legs, the crotch bridge between them and the hips lofted from their outer boundary."""
        tops = {}
        for sign, side in ((1, "l"), (-1, "r")):
            rows = []
            for z, width, depth in self.leg_rows:
                center, _, _ = self.leg_at(side, z)
                rows.append([self.vertex(p) for p in self.ring(center, sign, z, width, depth)])
            self.blend = None
            self.face(rows[0][::-1], "g0_trim")
            for a, b in zip(rows, rows[1:]):
                for i in range(self.sides):
                    self.face((a[i-1], a[i], b[i], b[i-1]), "leather")
            tops[side] = rows[-1]
        n = self.sides
        inner_l = tops["l"][n//2:] + tops["l"][:1]
        inner_r = tops["r"][n//2:] + tops["r"][:1]
        for i in range(n//2):
            self.face((inner_l[i], inner_l[i+1], inner_r[i+1], inner_r[i]), "leather")
        outer = tops["l"][:n//2+1] + tops["r"][:n//2+1][::-1]
        self.blend = {"pelvis": 1.0}
        if isinstance(hip_colors, str):
            hip_colors = [hip_colors]*(len(self.hip_rows)-1)
        for (z, width, front, back), tone in zip(self.hip_rows, hip_colors+["leather"]):
            ring = [self.vertex(p) for p in ellipse(z, width, front, back, len(outer))]
            for i in range(len(outer)):
                self.face((outer[i-1], outer[i], ring[i], ring[i-1]), tone)
            outer = ring
        self.face(outer, "leather")
        self.blend = None

    # ------------------------------------------------------------------ decorations on the legs and hips

    def hip_at(self, z):
        """Width, front and back of the hips at height z, with the pelvis weight set."""
        self.blend = {"pelvis": 1.0}
        return interp(self.hip_rows, z)

    def hip_band(self, profile, colors, lift=5, count=22):
        """A closed band around the hips: profile of (z, extra lift)."""
        rings = []
        for z, extra in profile:
            width, front, back = self.hip_at(z)
            rings.append(ellipse(z, width+lift+extra, front+lift+extra, back+lift+extra, count))
        self.loft(rings+[rings[0]], colors, False)
        self.blend = None

    def leg_band(self, side, sign, z, profile, colors, sides=None):
        """A closed strap around one leg: profile of (dz, extra lift) relative to the leg surface."""
        sides = sides or self.sides
        rings = []
        for dz, extra in profile:
            center, width, depth = self.leg_at(side, z+dz)
            rings.append(self.ring(center, sign, z+dz, width, depth, extra))
        self.loft(rings+[rings[0]], colors, False)
        self.blend = None

    def leg_point(self, side, sign, z, angle, lift=0):
        center, width, depth = self.leg_at(side, z)
        a = math.radians(angle)
        return V((center.x+sign*(width+lift)*math.sin(a), center.y-(depth+lift)*math.cos(a), z))

    def face_from(self, points, color):
        """One flat patch (distant detail), each corner weighted to the leg it lies on."""
        indices = []
        for point in points:
            self.blend = self.leg_weights(point.z, "l" if point.x > 0 else "r")
            indices.append(self.vertex(point))
        self.blend = None
        self.face(indices, color)

    def leg_panel(self, side, sign, z0, z1, angles, steps, outer, inner, color, rim):
        """A curved shell hugging the leg between two heights (knee patch, thigh plate).
        `angles` is the angular span of each row in `steps` (same point count in every row)."""
        def grid(lift):
            return [[self.leg_point(side, sign, z0+(z1-z0)*t, a, lift) for a in row] for t, row in zip(steps, angles)]
        a_rows = [[self.vertex(p) for p in row] for row in grid(outer)]
        b_rows = [[self.vertex(p) for p in row] for row in grid(inner)]
        rows, cols = len(a_rows), len(a_rows[0])
        for r in range(rows-1):
            for c in range(cols-1):
                tone = rim if r in (0, rows-2) or c in (0, cols-2) else color
                self.face((a_rows[r][c], a_rows[r][c+1], a_rows[r+1][c+1], a_rows[r+1][c]), tone)
                self.face((b_rows[r][c+1], b_rows[r][c], b_rows[r+1][c], b_rows[r+1][c+1]), "g0_trim")
        edge = ([(0, c) for c in range(cols)] + [(r, cols-1) for r in range(1, rows)] +
                [(rows-1, c) for c in range(cols-2, -1, -1)] + [(r, 0) for r in range(rows-2, 0, -1)])
        for (r, c), (s, d) in zip(edge, edge[1:]+edge[:1]):
            self.face((a_rows[r][c], b_rows[r][c], b_rows[s][d], a_rows[s][d]), rim)
        self.blend = None

    def leg_pipe(self, side, sign, path, r, color, sides=5, lift=0):
        """A pipe along (z, angle) points on the leg surface."""
        self.pipe([self.leg_point(side, sign, z, a, lift) for z, a in path], r, color, sides)
        self.blend = None

    def buckle(self, center, normal, size=1.0, colors=("bronze", "gold", "bronze", "bronze")):
        """A frame buckle facing `normal`, with its pin across."""
        center, normal = V(center), V(normal).normalized()
        up = V((0, 0, 1))
        tangent = up.cross(normal).normalized()
        w, h = 14*size, 12*size
        outline = [(-w, -h*.62), (-w*.72, -h), (w*.72, -h), (w, -h*.62),
                   (w, h*.60), (w*.68, h), (-w*.68, h), (-w, h*.6)]
        rings = [[center+tangent*(u*scale)+up*(v*scale)+normal*depth for u, v in outline]
                 for scale, depth in ((1, 0), (1, 3), (.72, 4), (.72, 0))]
        self.loft(rings+[rings[0]], list(colors), False)
        self.rod(center-tangent*w*.83+normal*4, center+tangent*w*.38+normal*4, 2.1*size, "gold", 5)


def build_g0(pants, joints):
    """Plain field leather: stitched outer seams, a hip belt with a buckle, knee patches and a side pouch."""
    pants.setup(joints)
    pants.base()
    if pants.lod == 2:
        skirt_distant(pants, 930, "leather")
        return
    skirt(pants, 930, ["leather", "g0_leather"], "g0_trim", "g0_trim")
    for sign, side in ((1, "l"), (-1, "r")):
        # Stitched outer seam from the boot to the hip.
        seam = [(z, 90) for z in (556, 620, 700, 780, 850)]
        pants.leg_pipe(side, sign, seam, 1.8, "g0_trim", 5, 2.4)
        for a, b in zip(seam, seam[1:]):
            for i in range(3):
                z = a[0]+(b[0]-a[0])*i/3
                pants.leg_pipe(side, sign, [(z+3, 84.5), (z+13, 84.5)], 1.1, "bronze", 4, 2.6)
                pants.leg_pipe(side, sign, [(z+3, 95.5), (z+13, 95.5)], 1.1, "bronze", 4, 2.6)
        # A darker leather patch over each knee, cut hexagonal like a reinforced patch.
        pants.leg_panel(side, sign, 528, 652, [(-46, -30, -10, 10, 30, 46), (-62, -42, -14, 14, 42, 62)]*2
                        + [(-52, -35, -12, 12, 35, 52)], (0, .12, .86, 1), 3.5, 1, "g0_leather", "g0_trim")
    # Hip belt with a brass buckle; the high waist above it tucks under the armour hem.
    pants.hip_band([(926, -6), (931, 1), (963, 1), (968, -6)],
                   ["g0_trim", "leather", "leather", "g0_trim"])
    pants.plate([(-31, -129, 964), (31, -129, 964), (37, -129, 949), (29, -129, 933),
                 (-29, -129, 933), (-37, -129, 949)], "g0_trim", "gold", .69, 7)
    pants.rod((-34, -139, 949), (8, -139, 949), 4.2, "gold")
    # A small pouch hangs from the belt on the front of the right hip, with a darker flap.
    pants.shell([(862, 24, 20), (872, 31, 25), (908, 31, 25), (916, 33, 26), (946, 31, 25), (954, 26, 21)],
                ["g0_trim", "leather", "g0_trim", "g0_leather", "g0_trim"], 10, -150, -52)
    pants.stud(-150, -80, 926, 4.5)


# skirt panels: (angle from the front in degrees, half span, height of the pointed tip)
SKIRT = [(30, 27, 600), (-30, 27, 600), (80, 28, 645), (-80, 28, 645), (130, 28, 610), (-130, 28, 610), (180, 27, 575)]


def skirt_point(angle, z, top, lift):
    """A point on the flared skirt, with the weights it needs: the lower, the more it goes with the thigh under it."""
    a = math.radians(angle)
    drop = top-z
    width = 166+drop*.17+lift
    depth = (128 if math.cos(a) >= 0 else 116)+drop*.15+lift
    return V((width*math.sin(a), -depth*math.cos(a), z))


def skirt_vertex(pants, point, top):
    follow = .8*clamp((top-point.z)/260)
    left = clamp(.5+point.x/150)
    pants.blend = {"pelvis": 1-follow, "thigh_l": follow*left, "thigh_r": follow*(1-left)}
    index = pants.vertex(point)
    pants.blend = None
    return index


def skirt(pants, top, tones, lining, hem):
    """Separate pointed panels from the belt to above the knee, so the legs show between them when she moves."""
    for number, (angle, half, tip) in enumerate(SKIRT):
        tone = tones[number % len(tones)]
        lift = 6 if number % 2 else 0       # neighbours overlap without sharing a surface
        steps = (-1, -.5, 0, .5, 1)
        rows = [[(angle+half*k*.62, top) for k in steps],
                [(angle+half*k*.86, top-90) for k in steps],
                [(angle+half*k, tip+105) for k in steps],
                [(angle+half*k*.92, tip+62) for k in steps],
                [(angle+half*k*.92, tip+62-62*(1-abs(k))) for k in steps]]
        sides = []
        for inset in (0, -7):
            sides.append([[skirt_vertex(pants, skirt_point(a, z, top, lift+inset), top) for a, z in row] for row in rows])
        outer, inner = sides
        for r in range(len(rows)-1):
            for i in range(len(steps)-1):
                trim = r == len(rows)-2 or (r > 0 and i in (0, len(steps)-2) and half*.25 < 0)
                pants.face((outer[r][i], outer[r+1][i], outer[r+1][i+1], outer[r][i+1]), hem if trim else tone)
                pants.face((inner[r][i+1], inner[r+1][i+1], inner[r+1][i], inner[r][i]), lining)
        border = [(r, 0) for r in range(len(rows))] + [(len(rows)-1, i) for i in range(1, len(steps))] \
            + [(r, len(steps)-1) for r in range(len(rows)-2, -1, -1)]
        for (r0, i0), (r1, i1) in zip(border, border[1:]):
            pants.face((outer[r0][i0], inner[r0][i0], inner[r1][i1], outer[r1][i1]), hem)


def skirt_distant(pants, top, tone, sides=6):
    """Far away the skirt is one flared ring."""
    upper = [skirt_vertex(pants, skirt_point(360*i/sides, top, top, 0), top) for i in range(sides)]
    lower = [skirt_vertex(pants, skirt_point(360*i/sides, 630, top, 0), top) for i in range(sides)]
    for i in range(sides):
        pants.face((upper[i-1], lower[i-1], lower[i], upper[i]), tone)


def distant_patches(pants):
    """Grade 1 reads at distance: a green thigh plate on each leg and the green hip band."""
    pants.hip_band([(872, 0), (916, 0)], ["green_dark", "green"], 4, 11)
    for sign, side in ((1, "l"), (-1, "r")):
        pants.face_from([pants.leg_point(side, sign, z, a, 7) for z, a in
                         ((648, -58), (648, 58), (808, 48), (808, -48))], "green")


def material():
    mat = bpy.data.materials.new("M_medic_female_gear")
    mat.use_nodes = True
    tree = mat.node_tree
    texture = tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(GEAR/"medic_female_gear_palette.png"))
    texture.image.alpha_mode = "CHANNEL_PACKED"
    texture.interpolation = "Closest"
    shader = tree.nodes.get("Principled BSDF")
    tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(texture.outputs["Color"], shader.inputs["Emission Color"])
    tree.links.new(texture.outputs["Alpha"], shader.inputs["Emission Strength"])
    shader.inputs["Roughness"].default_value = .55
    return mat


def mannequins(names, mat):
    """The already built pieces of the same grade, as render mannequins only (loaded after export)."""
    for name in names:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(GEAR/f"{name}.fbx"), use_image_search=False)
        new = set(bpy.data.objects)-before
        for obj in new:
            if obj.type == "ARMATURE":
                # Every file carries the full skeleton: scale it so the head joint sits at 141.86 cm.
                obj.scale = tuple(s*141.86/(obj.data.bones["head"].head_local.z*obj.scale.z) for s in obj.scale)
            elif obj.type == "MESH":
                # The imported material treats the palette alpha as transparency.
                obj.data.materials.clear()
                obj.data.materials.append(mat)
                for face in obj.data.polygons:
                    face.material_index = 0


def render(meshes, mat, label, extras=()):
    scene = bpy.context.scene
    mannequins(extras, mat)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 760
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Slate")
    scene.world.color = (.19, .23, .29)
    scene.view_settings.look = "AgX - Medium High Contrast"
    center = V((0, 4, 90))
    for pos, power, tint in [((-80, -94, 88), 255000, (1, .85, .67)), ((92, -76, 39), 126000, (.68, .86, 1)),
                             ((-56, 96, 82), 240000, (.82, .94, 1)), ((82, 116, 22), 155000, (1, .82, .59))]:
        bpy.ops.object.light_add(type="AREA", location=center+V(pos))
        light = bpy.context.object
        light.data.energy = power
        light.data.color = tint
        light.data.size = 94
        light.rotation_euler = (-V(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    scene.camera = camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 188
    camera.data.clip_end = 2000
    for mesh in meshes:
        for other in meshes:
            other.hide_render = other != mesh
        for view, offset in [("front", (0, -500, 4)), ("side", (500, -8, 4)), ("back", (0, 500, 4))]:
            camera.location = center+V(offset)
            camera.rotation_euler = (-V(offset)).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = str(ROOT/"tmp"/f"{mesh.name}_{view}.png")
            bpy.ops.render.render(write_still=True)


def run(grade, builder, distant_builder=None, limit=5000, floor=55):
    g.base.clear_scene()
    old = g.mt.old_joints()
    g.mt.resize([], old)
    arm = g.mt.import_manny()
    joints = g.mt.fit_skeleton(arm, old)
    mat = material()
    meshes = []
    for lod in (0, 2):
        pants = Trousers(lod)
        pants.setup(joints)
        builder(pants, joints)
        if lod == 2 and distant_builder:
            distant_builder(pants)
        mesh = pants.finish(f"medic_female_pants_g{grade}{'_lod2' if lod else ''}_hq", arm, mat)
        count = g.base.triangles(mesh)
        print(f"MEDIC PANTS {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices", flush=True)
        assert (floor <= count <= 95) if lod == 2 else (0 < count <= limit), count
        meshes.append(mesh)
    g.mt.to_centimetres(arm, meshes)
    for mesh in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        mesh.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=str(GEAR/f"{mesh.name}.fbx"), use_selection=True,
                                 apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, path_mode="RELATIVE", embed_textures=False)
    render(meshes, mat, "pants", (f"medic_female_armor_g{grade}_hq", f"medic_female_boots_g{grade}_hq"))


if __name__ == "__main__":
    run(0, build_g0)
