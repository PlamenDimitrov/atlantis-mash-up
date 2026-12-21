"""Blender background build: --python game/unreal_export/build_rifle_armor_g1_hq.py -- rifle"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from build_rifle_head_g1_hq import g, GEAR_DIR, ROOT, make_colored_mesh

V = Vector
TAU = math.tau
NAME = "rifle_male_armor_g1_hq"


class Armor:
    """Closed shells in millimetres, authored on the fitted Manny reference pose."""
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.colors = []
        self.groups = {}
        self.bone = "spine_05"

    def vertex(self, point):
        index = len(self.vertices)
        self.groups.setdefault(self.bone, []).append(index)
        self.vertices.append(point)
        return index

    def face(self, indices, color):
        self.faces.append(tuple(indices))
        self.colors.append(color)

    def loft(self, rings, colors, caps=True):
        rows = [[self.vertex(p) for p in ring] for ring in rings]
        if isinstance(colors, str):
            colors = [colors] * (len(rows)-1)
        assert len(colors) == len(rows)-1
        for a,b,color in zip(rows, rows[1:], colors):
            for i in range(len(a)):
                self.face([a[i-1],a[i],b[i],b[i-1]], color)
        if caps:
            self.face(rows[0][::-1], colors[0])
            self.face(rows[-1], colors[-1])

    def shell(self, profile, colors, sides=14, x=0, y=0, slope=0):
        rings = []
        for z,w,d in profile:
            ring = []
            for i in range(sides):
                angle = TAU*i/sides
                dx = w*math.sin(angle)
                ring.append((x+dx,y-d*math.cos(angle),z+dx*slope))
            rings.append(ring)
        self.loft(rings,colors)

    def turned(self, start, end, profile, colors, sides=8):
        start,end = V(start),V(end)
        axis = (end-start).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        circles = [u*math.cos(TAU*i/sides)+v*math.sin(TAU*i/sides) for i in range(sides)]
        self.loft([[start.lerp(end,t)+r*d for d in circles] for t,r in profile],colors)

    def plate(self, points, color="teal", rim="gold", inset=.85, relief=16, back=False):
        outline = list(map(V,points))
        center = sum(outline,V())/len(outline)
        normal = V((0,1 if back else -1,0))
        rings = [[center.lerp(p,scale)+normal*depth for p in outline]
                 for scale,depth in ((.97,-12),(1,-4),(.985,2),(inset,6),(inset-.045,4))]
        self.loft(rings,["g0_trim",rim,rim,color],False)
        count = len(outline)
        first = len(self.vertices)-5*count
        self.face(range(first+count-1,first-1,-1),"g0_trim")
        peak = self.vertex(center+normal*relief)
        for i in range(count):
            self.face([peak,peak-count+i,peak-count+(i+1)%count],color)

    def stud(self,x,y,z,r=6,back=False):
        sign = 1 if back else -1
        self.turned((x,y-sign*5,z),(x,y+sign*5,z),[(0,r),(.7,r),(1,r*.64)],"gold",6)

    def stone(self,x,y,z,r):
        self.plate([(x,y,z+r),(x+r,y,z),(x,y,z-r),(x-r,y,z)],"glow","gold",.72,12)

    def body(self,joints):
        self.shell([(922,160,111),(1020,166,116),(1135,181,119),(1250,197,124),
                    (1320,202,110),(1370,164,92),(1404,89,72),(1452,61,55)],
                   ["g0_trim","leather","teal_dark","teal_dark","leather","g0_trim","skin"],18)
        self.shell([(1383,93,76),(1394,97,79),(1403,94,77),(1433,76,66)],
                   ["g0_trim","gold","leather"])
        # Stepped abdominal lames under a ridged breastplate.
        for z,w,y in [(1073,112,-127),(1140,137,-135)]:
            self.plate([(-w,y+29,z+70),(0,y,z+91),(w,y+29,z+70),(w*.81,y+14,z-13),
                        (42,y,z-4),(0,y-4,z-17),(-42,y,z-4),(-w*.81,y+14,z-13)],
                       inset=.88,relief=27)
        self.plate([(-165,-85,1348),(-87,-121,1370),(0,-129,1335),(87,-121,1370),
                    (165,-85,1348),(183,-79,1242),(141,-116,1177),(0,-156,1209),
                    (-141,-116,1177),(-183,-79,1242)],inset=.91,relief=47)
        self.stone(0,-153,1300,24)
        for sign,side in ((-1,"r"),(1,"l")):
            self.bone = "spine_05"
            self.plate([(sign*x,y,z) for x,y,z in [(96,-128,1336),(110,-84,1403),
                       (163,-58,1391),(147,-96,1310),(116,-126,1282)]],
                       "leather","g0_trim",.72,20)
            self.stud(sign*124,-126,1310,7)
            self.stud(sign*151,-114,1223,6)
            self.plate([(sign*x,y,z) for x,y,z in [(92,-126,1154),(170,-81,1114),
                       (176,-67,1070),(84,-124,1114)]],"leather","g0_trim",.81,10)
            # The articulated lower lame rotates with the upper arm.
            self.bone = "upperarm_"+side
            a,b = [joints[k+side]*1000 for k in ("upperarm_","lowerarm_")]
            self.turned(a,b,[(-.06,65),(.26,77),(.47,73),(.54,71),(.75,65),(.82,65),
                             (.85,62),(1.05,55)],["leather","leather","g0_trim","leather",
                             "g0_trim","g0_leather","leather"],12)
            self.turned(a,b,[(.12,78),(.29,86),(.48,86),(.5,91),(.56,92),(.58,85)],
                        ["teal_dark","teal","teal_dark","gold","g0_trim"],10)
            self.bone = "clavicle_"+side
            self.shell([(1282,114,106),(1291,123,117),(1306,124,118),(1310,115,111),
                        (1344,109,103),(1384,86,83),(1411,57,57),(1420,28,31)],
                       ["g0_trim","gold","gold","teal_dark","teal","teal","teal"],
                       12,sign*239,0,-sign*.29)
            for back in (False,True):
                sy = 1 if back else -1
                self.plate([(sign*x,sy*y,z) for x,y,z in [(146,69,1363),(190,80,1414),
                           (224,85,1409),(211,117,1321),(175,107,1294)]],
                           "teal_dark","gold",.8,24,back)
                for x,y,z in [(188,106,1320),(242,117,1298),(301,101,1280)]:
                    self.stud(sign*x,sy*y,z,6,back)
            self.bone = "spine_05"
        self.harness()
        self.back()
        self.belt()
        self.rear_skirt()

    def harness(self):
        # Recessed sling and three brass-capped luminous cartridges.
        self.plate([(-177,-84,1107),(-133,-130,1071),(152,-111,1295),
                    (119,-131,1335)],"leather","g0_trim",.94,57)
        axis = V((-.54,0,.842))
        for i in (-1,0,1):
            c = V((i*48,-181+abs(i)*6,1191+i*31))
            self.turned(c-axis*63,c+axis*63,[(0,17),(.035,22),(.13,22),(.15,20),
                        (.27,20),(.29,23),(.71,23),(.73,20),(.85,20),(.87,22),(.965,22),(1,17)],
                        ["gold","gold","g0_trim","glow","gold","g0_trim","gold","glow",
                         "g0_trim","gold","gold"],8)

    def back(self):
        self.plate([(-161,78,1340),(0,104,1397),(161,78,1340),(157,81,1180),
                    (99,114,1070),(0,122,1044),(-99,114,1070),(-157,81,1180)],
                   "teal","gold",.9,48,True)
        # Curved field pack and rolled canvas, integrated into the back shell.
        self.shell([(1065,107,45),(1082,135,65),(1204,144,72),(1319,131,66),
                    (1344,109,49)],"g0_leather",12,0,172)
        self.plate([(-119,210,1326),(119,210,1326),(116,213,1240),(77,239,1214),
                    (0,245,1204),(-77,239,1214),(-116,213,1240)],
                   "leather","g0_trim",.92,31,True)
        self.plate([(-95,226,1187),(95,226,1187),(97,221,1108),(0,235,1092),
                    (-97,221,1108)],"g0_leather","leather",.84,29,True)
        self.turned((-186,163,1377),(186,163,1377),
                    [(0,47),(.026,58),(.12,55),(.5,51),(.88,55),(.974,58),(1,47)],
                    "g0_leather",10)
        for s in (-1,1):
            for radius,depth,tint in [(41,188,"g0_trim"),(35,190,"g0_leather"),
                                      (24,192,"leather"),(17,194,"g0_leather"),(9,196,"g0_trim")]:
                self.turned((s*(depth-4),163,1377),(s*depth,163,1377),[(0,radius),(1,radius)],tint,8)
            self.turned((s*67-14,163,1377),(s*67+14,163,1377),[(0,59),(1,59)],"leather",10)
            self.turned((s*67,207,1352),(s*67,254,1281),[(0,14),(1,14)],"leather",6)
            for z,y in ((1260,254),(1148,255)):
                x = s*67
                self.plate([(x-14,y,z+61),(x+14,y,z+61),(x+14,y,z-50),(x,y,z-65),
                            (x-14,y,z-50)],"leather","g0_trim",.85,9,True)
                self.plate([(x-21,y+12,z+15),(x+21,y+12,z+15),(x+21,y+12,z-15),
                            (x-21,y+12,z-15)],"g0_trim","gold",.65,7,True)
            self.stud(s*67,263,1218,5,True)

    def belt(self):
        self.bone = "pelvis"
        self.shell([(976,189,145),(987,195,150),(1035,191,145),(1044,181,134)],
                   ["g0_trim","leather","g0_trim"],16)
        self.plate([(-52,-151,1040),(52,-151,1040),(61,-151,1026),(57,-151,989),
                    (44,-151,979),(-44,-151,979),(-57,-151,989),(-61,-151,1026)],
                   "g0_trim","gold",.7,8)
        self.turned((-62,-164,1011),(6,-164,1011),[(0,6),(1,6)],"gold",6)
        for sign in (-1,1):
            self.stud(sign*89,-129,1010)
            for i in range(2):
                x = sign*(137+32*i)
                z = 822+36*i
                y = -110+30*i
                self.plate([(x-14,y,1027),(x+14,y,1027),(x+sign*20+18,-157,z+14),
                            (x+sign*20,-160,z),(x+sign*20-18,-157,z+14)],
                           "teal_dark","gold",.89,20)
                self.stud(x,y-16,1005,6)

    def tiled_flap(self, corners, normal, tip):
        """A thick plate with a gold border and the helm's two-tone checker. corners: top left, top right,
        bottom left, bottom right; tip: how far the middle of the lower edge hangs below the corners."""
        tl, tr, bl, br = map(V, corners)
        normal = V(normal).normalized()
        cuts = (0, .1, .37, .63, .9, 1)
        def point(u, v, depth):
            p = tl.lerp(tr, u).lerp(bl.lerp(br, u), v)
            return p + V((0, 0, -tip * v * v * (1 - abs(2 * u - 1)))) + normal * depth
        front = [[self.vertex(point(u, v, 9)) for u in cuts] for v in cuts]
        rear = [[self.vertex(point(u, v, -4)) for u in cuts] for v in cuts]
        last = len(cuts) - 2
        for r in range(len(cuts) - 1):
            for c in range(len(cuts) - 1):
                edge = r in (0, last) or c in (0, last)
                color = "gold" if edge else ("teal" if (r + c) % 2 == 0 else "teal_dark")
                self.face([front[r][c], front[r][c+1], front[r+1][c+1], front[r+1][c]], color)
                self.face([rear[r][c], rear[r+1][c], rear[r+1][c+1], rear[r][c+1]], "g0_trim")
        ring = ([(0, c) for c in range(len(cuts))] + [(r, len(cuts)-1) for r in range(1, len(cuts))] +
                [(len(cuts)-1, c) for c in range(len(cuts)-2, -1, -1)] + [(r, 0) for r in range(len(cuts)-2, 0, -1)])
        for (ar, ac), (br_, bc) in zip(ring, ring[1:] + ring[:1]):
            self.face([front[ar][ac], rear[ar][ac], rear[br_][bc], front[br_][bc]], "gold")

    def rear_skirt(self):
        """Flaps hanging from the belt over the seat and hips. The middle one rides the hips, the others the thighs."""
        self.bone = "pelvis"
        self.tiled_flap([(-68,150,1000),(68,150,1000),(-74,168,858),(74,168,858)], (0,1,0), 55)
        self.stud(0,164,972,8,True)
        for sign,side in ((-1,"r"),(1,"l")):
            self.bone = "thigh_"+side
            # back quarter
            self.tiled_flap([(sign*76,145,998),(sign*168,110,998),(sign*82,166,866),(sign*188,124,868)],
                            (sign*.35,.94,0), 46)
            self.stud(sign*121,146,972,7,True)
            # hip side
            self.tiled_flap([(sign*193,-62,998),(sign*193,82,998),(sign*212,-60,862),(sign*210,82,862)],
                            (sign,0,0), 50)
            self.turned((sign*196,10,972),(sign*211,10,972),[(0,8),(.7,8),(1,5)],"gold",6)
        self.bone = "spine_05"

    def distant(self,joints):
        self.shell([(940,174,124),(1290,211,124),(1420,88,68)],"teal_dark",6)
        self.shell([(1065,128,64),(1336,138,69)],"g0_leather",6,0,168)
        self.turned((-186,163,1377),(186,163,1377),[(0,57),(1,57)],"g0_leather",4)

        def patch(points,color):
            self.face([self.vertex(p) for p in points],color)

        for scale,tint in [(1,"gold"),(.88,"teal")]:
            patch([(x*scale,-151/scale,1220+z*scale) for x,z in
                   [(-165,130),(-138,-66),(0,-144),(138,-66),(165,130),(0,96)]],tint)
        patch([(-153,-174,1115),(-118,-174,1080),(151,-174,1290),(118,-174,1329)],"leather")
        for i in (-1,0,1):
            patch([(48*i+x,-185,1191+i*31+z) for x,z in
                   [(-47,39),(-15,60),(47,-39),(15,-60)]],"glow")
        for sign,side in ((-1,"r"),(1,"l")):
            self.bone = "clavicle_"+side
            self.shell([(1282,123,117),(1311,124,118),(1421,56,58)],
                       ["gold","teal"],6,sign*239,0,-.29*sign)
            self.bone = "upperarm_"+side
            self.turned(joints["upperarm_"+side]*1000,joints["lowerarm_"+side]*1000,
                        [(0,91),(1.05,62)],"leather",4)
            self.bone = "pelvis"
            patch([(sign*x,-162,z) for x,z in [(144,1007),(172,821),(215,847),(202,1007)]][::sign],
                  "teal_dark")
        self.shell([(976,195,150),(1040,191,145)],"leather",5)
        patch([(-54,-159,982),(54,-159,982),(54,-159,1037),(-54,-159,1037)],"gold")

    def finish(self,name,arm,material):
        obj = make_colored_mesh(name,self.vertices,self.faces,self.colors)
        for bone,indices in self.groups.items():
            assert bone in arm.data.bones
            obj.vertex_groups.new(name=bone).add(indices,1,"REPLACE")
        obj.data.materials.append(material)
        g.base.attach(obj,arm)
        assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in obj.data.vertices)
        return obj


def render(mesh,material):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 880
    scene.render.resolution_y = 840
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.28,.32,.40)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .46
    center = V((0,3,113))
    for pos,power,color in [((-90,-95,214),260000,(1,.88,.72)),
                             ((117,-54,161),140000,(.68,.84,1)),
                             ((-58,111,200),300000,(1,.91,.73)),
                             ((85,124,140),135000,(.78,.9,1))]:
        bpy.ops.object.light_add(type="AREA",location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.color = color
        lamp.data.size = 82
        lamp.rotation_euler = (center-lamp.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    scene.camera = camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 95
    camera.data.clip_end = 2000
    out = ROOT/"tmp"
    out.mkdir(exist_ok=True)
    for view,offset in [("front",(0,-300,26)),("side",(300,-12,24)),("back",(0,300,26))]:
        camera.location = center+V(offset)
        camera.rotation_euler = (-V(offset)).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath = str(out/(mesh.name+"_"+view+".png"))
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
    high,low = Armor(),Armor()
    high.body(joints)
    low.distant(joints)
    # Reserve room for the receiver across the chest in the two-handed idle.
    for index in high.groups["spine_05"]:
        x,y,z = high.vertices[index]
        if y < 0:
            high.vertices[index] = (x, y*.86, z)
    meshes = [high.finish(NAME,arm,mat),low.finish(NAME+"_lod2",arm,mat)]
    g.mt.to_centimetres(arm,meshes)
    for mesh in meshes:
        print("ARMOR",mesh.name,g.base.triangles(mesh),len(mesh.data.vertices))
    assert g.base.triangles(meshes[0]) <= 8000
    assert g.base.triangles(meshes[1]) <= 190
    for mesh in meshes:
        g.mt.export(str(GEAR_DIR/(mesh.name+".fbx")),arm,mesh)
    meshes[1].hide_render = True
    render(meshes[0],mat)


if __name__ == "__main__":
    main()
