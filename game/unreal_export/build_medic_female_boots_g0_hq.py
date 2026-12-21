"""Build the Medic leather boot pair in Blender. Run in background with -- medic."""
import math
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import GEAR, ROOT, Piece, V, g
from build_rifle_head_g1_hq import make_colored_mesh

TAU = math.tau


class Boots(Piece):
    """Millimetre-scale lofts on the fitted Medic rig."""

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
            for name, weight in weights.items():
                if weight <= 1e-8:
                    continue
                assert name in arm.data.bones, name
                if name not in groups:
                    groups[name] = mesh.vertex_groups.new(name=name)
                groups[name].add([index], weight, "REPLACE")
        for vertex in mesh.data.vertices:
            assert abs(sum(group.weight for group in vertex.groups) - 1) < 1e-5
        mesh.data.materials.append(material)
        g.base.attach(mesh, arm)
        return mesh

    @staticmethod
    def leg_center(ankle, knee, z):
        return ankle.lerp(knee, (z - ankle.z) / (knee.z - ankle.z))

    def outline(self, ankle, knee, z, width, toe, heel, sides=18, toe_shift=0):
        center = self.leg_center(ankle, knee, z)
        points = []
        for i in range(sides):
            a = TAU*i/sides
            x = width*math.sin(a)
            reach = toe if math.cos(a) >= 0 else heel
            y = -reach*math.cos(a)
            # The toe subtly turns out, while the ankle stays on Manny's pivot.
            shift = math.copysign(toe_shift, ankle.x)*max(0, math.cos(a))**2
            points.append((center.x+x+shift, center.y+y, z))
        return points

    def core(self, ankle, knee, side, armored=False):
        calf, foot = f"calf_{side}", f"foot_{side}"
        if self.lod == 2:
            # The outline and sole are retained without duplicating interior rings.
            profile = [(2,55,142,54,10),(50,54,124,51,9),
                       (105,44,51,42,0),(501,55,54,55,0)]
            colors = ["g0_trim","leather","leather"]
            sides = 5 if armored else 6
        else:
            profile = [
                (2,51,135,49,10),(8,56,143,54,11),(22,55,141,54,11),
                (28,52,136,51,10),(36,52,135,50,10),(49,49,118,45,9),
                (61,46,99,44,7),(76,45,73,43,4),(92,44,57,43,2),
                (111,43,47,44,0),(147,42,43,43,0),(199,45,43,46,0),
                (262,48,46,50,0),(325,54,50,55,0),(382,57,53,58,0),
                (438,56,52,57,0),(469,53,51,54,0),(488,50,48,51,0),
                (510,44,43,45,0),
            ]
            colors = ["g0_trim","g0_trim","g0_trim"] + ["leather"]*13 + ["g0_trim"]*2
            sides = 16
        rows = []
        for z,w,toe,heel,shift in profile:
            blend = min(1.0, max(0.0, (z-55)/59))
            self.blend = {foot: 1-blend, calf: blend}
            row = self.outline(ankle,knee,z,w,toe,heel,sides,shift)
            rows.append([self.vertex(p) for p in row])
        self.blend = None
        for r,(a,b,color) in enumerate(zip(rows,rows[1:],colors)):
            for i in range(sides):
                swatch = "cloth" if armored and self.lod==2 and r==1 and i in (0,1) else color
                self.face((a[i-1],a[i],b[i],b[i-1]),swatch)
        self.face(rows[0][::-1],colors[0])
        self.face(rows[-1],colors[-1])

    def wrap_band(self, ankle, knee, profile, colors, sides=16):
        rows = [self.outline(ankle,knee,z,w,d,d+3,sides) for z,w,d in profile]
        # A closed cross-section gives the edge thickness without hiding the shaft.
        self.loft(rows+[rows[0]],colors,False)

    def face_from(self, points, tint):
        self.face([self.vertex(p) for p in points], tint)

    def buckle(self, x, y, z, size=1, back=False):
        w,h = 14*size,12*size
        sy = 1 if back else -1
        points = [(x-w,y,z-h*.62),(x-w*.72,y,z-h),(x+w*.72,y,z-h),
                  (x+w,y,z-h*.62),(x+w,y,z+h*.60),(x+w*.68,y,z+h),
                  (x-w*.68,y,z+h),(x-w,y,z+h*.6)]
        center = V((x,y,z))
        rings = [[center.lerp(V(p),scale)+V((0,sy*depth,0)) for p in points]
                 for scale,depth in ((1,0),(1,3),(.72,4),(.72,0))]
        self.loft(rings+[rings[0]],["bronze","gold","bronze","bronze"],False)
        self.rod((x-w*.83,y+sy*4,z),(x+w*.38,y+sy*4,z),2.1*size,"gold",5)

    def heel(self, ankle, knee):
        """A low heel block and layered rounded outsole."""
        heel=[]
        for z,dx,front,back in ((2,44,-6,53), (8,49,-10,58), (23,49,-11,58)):
            c = self.leg_center(ankle,knee,z)
            ring = [(c.x + dx*math.sin(TAU*i/10), c.y + 21 +
                     (front-21 if math.cos(TAU*i/10)>0 else 21-back)*math.cos(TAU*i/10), z)
                    for i in range(10)]
            heel.append(ring)
        self.loft(heel,["g0_trim","g0_trim"])

    def eyelet(self, center, size=4.8):
        rows=[]
        for radius,offset in ((size,-1),(size,1.3),(size*.57,1.8)):
            rows.append([center+V((radius*math.cos(TAU*i/5),-offset,radius*math.sin(TAU*i/5)))
                         for i in range(5)])
        self.loft(rows+[rows[0]],["bronze","bronze","g0_trim"],False)


def build(boot, joints):
    for side in "lr":
        ankle,knee = (joints[f"{key}_{side}"]*1000 for key in ("foot","calf"))
        boot.core(ankle,knee,side)
        if boot.lod == 2:
            continue
        boot.bone = "foot_"+side
        boot.heel(ankle,knee)
        welt = [boot.outline(ankle,knee,z,w,toe,heel,18,10)
                for z,w,toe,heel in ((24,54,140,53),(28,54,139,52),(31,52,136,51),(28,51,134,49))]
        boot.loft(welt+[welt[0]],["g0_trim","g0_leather","g0_trim","g0_trim"],False)
        q = boot.leg_center(ankle,knee,55)
        boot.pipe([(q.x+x,q.y+y,z) for x,y,z in
                   [(-39,-78,58),(-27,-99,61),(3,-109,59),(26,-104,58),(43,-83,55)]],
                  1.9,"g0_leather",5)
        boot.bone="calf_"+side
        boot.wrap_band(ankle,knee,[(414,56,54),(420,64,61),(448,64,61),(468,60,58),
                                    (473,53,53),(431,53,50)],
                       ["g0_trim","g0_leather","g0_leather","leather","g0_trim","leather"],18)
        for i in range(24):
            z = 426
            q = boot.leg_center(ankle,knee,z)
            def stitch(a):
                return (q.x+65*math.sin(a),q.y-(62 if math.cos(a)>=0 else 65)*math.cos(a),z)
            a=TAU*i/24
            boot.rod(stitch(a),stitch(a+.12),.95,"bronze",4)
        boot.wrap_band(ankle,knee,[(119,42,46),(123,48,50),(141,48,50),(146,42,45)],
                       ["g0_trim","g0_leather","g0_trim","leather"])
        q = boot.leg_center(ankle,knee,133)
        boot.buckle(q.x+math.copysign(12,ankle.x),q.y-52,133,.78)
        lower = [(175,41),(205,42),(235,44),(266,45),(297,47),(328,49),(359,50),(390,51)]
        anchors=[]
        for z,depth in lower:
            q=boot.leg_center(ankle,knee,z)
            # A recessed tongue and seams, with the laces riding over it.
            anchors.append([V((q.x+s*16,q.y-depth-2,z)) for s in (-1,1)])
        outline = [[V((p.x+s*9,p.y+2,p.z)) for p,s in zip(row,(-1,1))] for row in anchors]
        for a,b in zip(outline,outline[1:]):
            boot.face_from([a[0],a[1],b[1],b[0]],"g0_trim")
        for row in anchors:
            for p in row:
                boot.eyelet(p)
        for a,b in zip(anchors,anchors[1:]):
            for i in (0,1):
                mid=a[i].lerp(b[1-i],.5)+V((0,-3-i,0))
                boot.pipe([a[i]+V((0,-2,0)),mid,b[1-i]+V((0,-2,0))],1.9,"g0_leather",4)
        for side_sign in (-1,1):
            path=[]
            for z,w,d in ((150,42,44),(225,46,48),(300,52,54),(372,58,59),(409,60,61)):
                q=boot.leg_center(ankle,knee,z)
                path.append((q.x+side_sign*w*.69,q.y+d*.76,z))
            boot.pipe(path,1.7,"g0_leather",5)
        q=boot.leg_center(ankle,knee,454)
        boot.plate([(q.x-8,q.y+62,465),(q.x+8,q.y+62,465),(q.x+7,q.y+64,431),
                    (q.x-7,q.y+64,431)],"leather","g0_trim",.78,1,True)


def render(meshes):
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=720
    scene.render.resolution_y=720
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Medic boot studio")
    scene.world.color=(.20,.22,.24)
    target=V((0,-3,25))
    for offset,power,tint in (((-74,-92,109),280000,(1,.89,.76)),
                              ((98,-57,66),155000,(.80,.91,1)),
                              ((-65,93,76),215000,(.85,.94,1))):
        bpy.ops.object.light_add(type="AREA",location=target+V(offset))
        key=bpy.context.object
        key.data.energy,key.data.color,key.data.size=power,tint,83
        key.rotation_euler=(-V(offset)).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    camera=scene.camera=bpy.context.object
    camera.data.type="ORTHO"
    camera.data.ortho_scale=62
    camera.data.clip_end=1600
    for mesh in meshes:
        for other in meshes:
            other.hide_render=other != mesh
        for label,offset in (("front",(0,-260,15)),("side",(265,-16,15)),("back",(0,260,15))):
            camera.location=target+V(offset)
            camera.rotation_euler=(-V(offset)).to_track_quat("-Z","Y").to_euler()
            scene.render.filepath=str(ROOT/"tmp"/f"{mesh.name}_{label}.png")
            bpy.ops.render.render(write_still=True)


def run(grade, builder):
    g.base.clear_scene()
    old=g.mt.old_joints()
    g.mt.resize([],old)
    arm=g.mt.import_manny()
    joints=g.mt.fit_skeleton(arm,old)
    material=bpy.data.materials.new("M_medic_female_gear")
    material.use_nodes=True
    tree=material.node_tree
    texture=tree.nodes.new("ShaderNodeTexImage")
    texture.image=bpy.data.images.load(str(GEAR/"medic_female_gear_palette.png"))
    texture.image.alpha_mode="CHANNEL_PACKED"
    texture.interpolation="Closest"
    shader=tree.nodes.get("Principled BSDF")
    tree.links.new(texture.outputs["Color"],shader.inputs["Base Color"])
    tree.links.new(texture.outputs["Color"],shader.inputs["Emission Color"])
    tree.links.new(texture.outputs["Alpha"],shader.inputs["Emission Strength"])
    shader.inputs["Roughness"].default_value=.55
    meshes=[]
    for lod in (0,2):
        boots=Boots(lod)
        builder(boots,joints)
        suffix="_lod2" if lod else ""
        mesh=boots.finish(f"medic_female_boots_g{grade}{suffix}_hq",arm,material)
        count=g.base.triangles(mesh)
        print(f"MEDIC BOOTS {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices",flush=True)
        assert (60 <= count <= 95) if lod == 2 else (0 < count <= 5000), count
        meshes.append(mesh)
    g.mt.to_centimetres(arm,meshes)
    for mesh in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        mesh.select_set(True)
        bpy.context.view_layer.objects.active=arm
        bpy.ops.export_scene.fbx(filepath=str(GEAR/f"{mesh.name}.fbx"),use_selection=True,
                                 apply_scale_options="FBX_SCALE_NONE",object_types={"MESH","ARMATURE"},
                                 add_leaf_bones=False,bake_anim=False,path_mode="RELATIVE",embed_textures=False)
    render(meshes)


if __name__=="__main__":
    run(0,build)
