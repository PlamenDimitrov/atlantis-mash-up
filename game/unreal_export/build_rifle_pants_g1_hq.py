"""Blender background build: --python game/unreal_export/build_rifle_pants_g1_hq.py -- rifle"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from build_rifle_armor_g1_hq import Armor, GEAR_DIR, ROOT, g, make_colored_mesh

NAME = "rifle_male_pants_g1_hq"
V = Vector


class Pants(Armor):
    """A continuous split trouser shell, with fitted plates in millimetres."""

    def __init__(self):
        super().__init__()
        self.weights = []
        self.bone = "pelvis"

    def vertex(self, point):
        index = super().vertex(point)
        self.weights.append({self.bone: 1.0})
        return index

    def ring(self, points, weights):
        indices = [self.vertex(p) for p in points]
        for index in indices:
            self.weights[index] = weights
        return indices

    def connect(self, a, b, color):
        assert len(a) == len(b)
        for i in range(len(a)):
            self.face((a[i-1], a[i], b[i], b[i-1]), color)

    def trousers(self, joints, distant=False):
        sides = 4 if distant else 20
        legs = {}
        crotch = {}
        for sign, side in ((1, "l"), (-1, "r")):
            thigh, calf = f"thigh_{side}", f"calf_{side}"
            hip, knee, ankle = [joints[bone] * 1000 for bone in (thigh, calf, f"foot_{side}")]
            if distant:
                # The narrow lower ring stays inside the boot, even at full flex.
                profile = [(96, 42, 44), (501, 74, 77), (846, 91, 94)]
            else:
                profile = [(96, 40, 42), (154, 42, 43), (264, 46, 48), (368, 48, 50),
                           (433, 55, 59), (469, 59, 64), (502, 69, 72), (536, 79, 83),
                           (597, 85, 88), (665, 88, 91), (733, 91, 94), (792, 93, 97),
                           (846, 91, 97)]
            rows = []
            for z, width, depth in profile:
                a, b = (ankle, knee) if z <= knee.z else (knee, hip)
                center = a.lerp(b, (z - a.z) / (b.z - a.z))
                knee_mix = min(1.0, max(0.0, (z-426)/100))
                hip_mix = min(1.0, max(0.0, (z-780)/160))
                weights = {calf: (1-knee_mix)*(1-hip_mix), thigh: knee_mix*(1-hip_mix), "pelvis": hip_mix}
                points = []
                for i in range(sides):
                    angle = math.tau*i/sides
                    # The animation-ready cloth keeps its tone across the folds.
                    fold = 1.0 if distant else 1 + .022*math.cos(3*angle + z*.035)
                    points.append((center.x + sign*width*fold*math.sin(angle),
                                   center.y - depth*fold*math.cos(angle), z))
                rows.append(self.ring(points, weights))
            self.face(rows[0][::-1], "leather")
            for a,b in zip(rows, rows[1:]):
                self.connect(a, b, "leather")
            legs[side] = rows[-1][:sides//2+1]
            crotch[side] = rows[-1][sides//2:] + rows[-1][:1]

        # Bridge the inner leg arcs, then loft their shared outer boundary into
        # one waistband. The knee and hip are continuous across pose changes.
        for i in range(len(crotch["l"])-1):
            l, r = crotch["l"], crotch["r"]
            self.face((l[i],l[i+1],r[i+1],r[i]), "leather")
        outer = legs["l"] + legs["r"][::-1]
        hips = [(1014,177,129,"leather")] if distant else [
            (884,188,113,"leather"), (937,185,123,"leather"), (977,181,125,"leather"),
            (985,184,129,"g0_trim"), (1011,180,132,"leather"),
            (1024,176,129,"leather"), (1034,174,126,"g0_trim"),
        ]
        for z,width,depth,tint in hips:
            ring = []
            for i in range(len(outer)):
                a = math.tau*(i+.5)/len(outer)
                ring.append((width*math.sin(a), -depth*math.cos(a), z))
            blend = min(1.0, max(0.0, (z-845)/85))
            new = [self.vertex(p) for p in ring]
            for i,index in enumerate(new):
                thigh = "thigh_l" if i < len(new)//2 else "thigh_r"
                self.weights[index] = {"pelvis": blend, thigh: 1-blend}
            self.connect(outer, new, tint)
            outer = new
        self.face(outer, "leather")

    def thigh_plates(self, joints, distant=False):
        for sign,side in ((1,"l"),(-1,"r")):
            self.bone = f"thigh_{side}"
            outline = [(sign*x,y,z) for x,y,z in [
                (59,-111,923),(139,-111,945),(187,-84,914),(197,-87,713),
                (169,-97,646),(127,-113,620),(89,-109,643),(65,-92,703)]]
            if distant:
                self.flat_panel(outline[::2], "teal")
            else:
                self.tiled_flap([(sign*62,-122,928),(sign*188,-102,930),(sign*68,-114,706),(sign*190,-96,712)],
                                (sign*.18,-1,0), 82)
                self.stud(sign*104,-132,900,5)
                self.stud(sign*162,-120,900,5)
                # Closed leather welts and a doubled strap run down the outer thigh.
                self.turned((sign*201,-31,874),(sign*218,-35,650),
                            [(0,3.8),(.1,5),(.38,5.6),(.62,5.4),(.85,4.6),(1,3.5)],
                            "g0_trim",10)
                self.plate([(sign*x,y,z) for x,y,z in [
                    (182,-67,832),(201,-53,835),(223,-42,824),(227,-40,799),
                    (213,-54,793),(190,-70,801)]], "leather", "g0_trim", .80, 9)
                for z in (738,766,794):
                    self.turned((sign*203,-59,z),(sign*218,-45,z-4),
                                [(0,2.1),(.24,2.8),(.76,2.8),(1,1.9)],"g0_leather",6)
                self.plate([(sign*x,y,z) for x,y,z in [
                    (84,-132,978),(119,-134,982),(136,-128,933),
                    (111,-133,910),(86,-135,929)]], "leather", "g0_trim", .76, 8)
                self.bone = "pelvis"
                tab = [(sign*x,y,z) for x,y,z in [
                    (64,-130,1010),(94,-132,1013),(105,-133,959),
                    (84,-136,947),(64,-133,955)]]
                self.plate(tab, "g0_leather", "g0_trim", .78, 4)
                self.stud(sign*82,-148,976,5)
            self.bone = f"calf_{side}"
            knee = joints[self.bone] * 1000
            x = abs(knee.x)
            guard = [(sign*(x+dx),y,z) for dx,y,z in [
                (-38,-82,560),(0,-96,584),(43,-77,557),
                (32,-80,520),(0,-87,499),(-37,-83,515)]]
            if distant:
                self.flat_panel(guard[::2],"teal")
            else:
                # Pointed knee cop in the helm's two tones, with a glowing diamond.
                self.plate([(sign*(x+dx),y,z) for dx,y,z in [
                    (-52,-84,556),(0,-100,604),(56,-78,554),(44,-82,508),(0,-92,478),(-50,-84,505)]],
                    "teal_dark", "gold", .84, 20)
                self.plate(guard, "teal", "gold", .72, 34)
                self.stone(sign*x,-124,545,17)
                self.shell([(505,72,72),(509,77,76),(524,79,79),(532,74,75)],
                           ["g0_trim","leather","g0_trim"], 14, knee.x, knee.y)

    def flat_panel(self, outline, color):
        indices = [self.vertex(point) for point in outline]
        # A single angled rim edge is enough to read at distance.
        a = V(outline[0]).lerp(V(outline[-1]), .10)
        b = V(outline[1]).lerp(V(outline[2]), .10)
        a, b = self.vertex(a), self.vertex(b)
        self.face((indices[0], indices[1], b, a), "gold")
        self.face((a, b, *indices[2:]), color)

    def finish(self, name, arm, material):
        obj = make_colored_mesh(name, self.vertices, self.faces, self.colors, smooth=False)
        groups = {}
        for index,weights in enumerate(self.weights):
            for bone,weight in weights.items():
                if weight > 0.000001:
                    assert bone in arm.data.bones, bone
                    group = groups.get(bone)
                    if group is None:
                        group = groups[bone] = obj.vertex_groups.new(name=bone)
                    group.add([index],weight,"REPLACE")
        assert all(abs(sum(group.weight for group in vert.groups)-1) < .00001 for vert in obj.data.vertices)
        obj.data.materials.append(material)
        g.base.attach(obj,arm)
        return obj


def render(meshes, material):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 620
    scene.render.resolution_y = 760
    scene.render.resolution_percentage = 100
    world = scene.world = bpy.data.worlds.new("Pants studio")
    world.color = (.18,.18,.18)
    material.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = .51
    center = V((0,0,56.5))
    for pos,power in [((-115,-150,170),340000),((116,-94,124),195000),((65,113,142),285000)]:
        bpy.ops.object.light_add(type="AREA",location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.size = 93
        lamp.rotation_euler = (center-lamp.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 111
    camera.data.clip_end = 2000
    out = ROOT/"tmp"
    out.mkdir(exist_ok=True)
    for mesh in meshes:
        for other in meshes:
            other.hide_render = other != mesh
        for view,offset in (("front",(0,-300,13)),("side",(300,-15,13))):
            camera.location = center+V(offset)
            camera.rotation_euler = (-V(offset)).to_track_quat("-Z","Y").to_euler()
            scene.render.filepath = str(out/f"{mesh.name}_{view}.png")
            bpy.ops.render.render(write_still=True)


def main():
    g.base.clear_scene()
    old = g.mt.old_joints()
    arm = g.mt.import_manny()
    joints = g.mt.fit_skeleton(arm,old)
    mat = bpy.data.materials.new("M_rifle_male_gear")
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(GEAR_DIR/"rifle_male_gear_palette.png"))
    tex.image.alpha_mode = "CHANNEL_PACKED"
    tex.interpolation = "Closest"
    tree.links.new(tex.outputs["Color"],tree.nodes.get("Principled BSDF").inputs["Base Color"])
    meshes = []
    for distant in (False, True):
        pants = Pants()
        pants.trousers(joints, distant)
        pants.thigh_plates(joints, distant)
        mesh = pants.finish(NAME+("_lod2" if distant else ""), arm, mat)
        count = g.base.triangles(mesh)
        print(f"PANTS {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices")
        assert (55 <= count <= 95) if distant else (2300 <= count <= 5000), count
        meshes.append(mesh)
    g.mt.to_centimetres(arm,meshes)
    for mesh in meshes:
        g.mt.export(str(GEAR_DIR/f"{mesh.name}.fbx"),arm,mesh)
    render(meshes,mat)


if __name__ == "__main__":
    main()
