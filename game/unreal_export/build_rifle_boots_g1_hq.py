"""Build the fitted Rifle G1 boots. Run Blender in background with -- rifle."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
from build_rifle_pants_g1_hq import Pants, GEAR_DIR, ROOT, g

NAME = 'rifle_male_boots_g1_hq'
V = Vector

class Boots(Pants):
    def build(self, joints, distant=False):
        for sign, side in ((1,'l'),(-1,'r')):
            ankle = joints['foot_'+side]*1000
            knee = joints['calf_'+side]*1000
            self.bone = 'calf_'+side
            if distant:
                self.shell([(88,52,55),(180,53,56),(300,56,60),(370,57,62)], 'leather', 4, ankle.x, ankle.y)
                self.bone = 'foot_'+side
                # A tapered six-vertex shoe prism, integrated visually with the shaft.
                x,y = ankle.x,ankle.y
                a=[self.vertex((x+dx,y+dy,z)) for dx,dy,z in [(-53,65,0),(53,65,0),(0,-190,0),(-48,54,62),(48,54,62),(0,-170,48)]]
                for face in [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]: self.face([a[i] for i in face],'leather')
                continue
            # The shaft surrounds the pants at all heights, with a leather upper cuff.
            rings=[]
            for z,w,d in [(86,52,53),(110,53,54),(155,54,56),(220,55,58),(280,57,61),(340,59,64),(380,60,65)]:
                center=ankle.lerp(knee,(z-ankle.z)/(knee.z-ankle.z))
                rings.append([(center.x+w*math.sin(math.tau*i/16),center.y-d*math.cos(math.tau*i/16),z) for i in range(16)])
            self.loft(rings,['leather']*6)
            c=ankle.lerp(knee,(356-ankle.z)/(knee.z-ankle.z))
            self.shell([(350,60,65),(355,63,68),(373,63,68),(378,60,65)],['g0_trim','leather','g0_trim'],16,c.x,c.y)
            # Forward curved greave: gold outline, teal inset and centered cyan stone.
            c=ankle.lerp(knee,(245-ankle.z)/(knee.z-ankle.z))
            x,y=c.x,c.y
            outline=[(x-51,y-76,357),(x,y-76,373),(x+51,y-76,357),(x+46,y-76,166),(x,y-76,152),(x-46,y-76,166)]
            self.plate(outline,'teal','gold',.84,14)
            self.stone(x,y-91,329,15)
            self.stud(x-35,y-90,191,4.5)
            self.stud(x+35,y-90,191,4.5)
            # Strap lies above the ankle joint so it remains attached to the calf.
            c=ankle.lerp(knee,(137-ankle.z)/(knee.z-ankle.z))
            self.shell([(125,54,56),(128,57,59),(147,57,59),(150,54,56)],['g0_trim','leather','g0_trim'],16,c.x,c.y)
            # Shoe and sole are lofted in horizontal sections, following the foot bone.
            self.bone='foot_'+side
            x,y=ankle.x,ankle.y
            def footprint(z, scale=1, front=-194, back=66):
                pts=[(-44,back),(-57,back-15),(-59,-79),(-53,front+20),(-39,front),(39,front),(53,front+20),(59,-79),(57,back-15),(44,back)]
                return [(x+dx*scale,y+dy,z) for dx,dy in pts]
            self.loft([footprint(0,1.04,-200,70),footprint(9,1.08,-202,72),footprint(24,1.08,-202,72),footprint(30,1.0,-195,66)],['g0_trim','g0_trim','leather'])
            self.loft([footprint(28),footprint(48,.98,-192,64),footprint(66,.86,-170,55),footprint(83,.66,-110,45)],['leather']*3)
            # A faceted toe cap sits on the leather, with a restrained rim.
            self.loft([[(x-51,y-192,49),(x+51,y-192,49),(x+48,y-119,71),(x-48,y-119,71)], [(x-45,y-187,53),(x+45,y-187,53),(x+42,y-122,75),(x-42,y-122,75)]], 'teal_dark')

def main():
    g.base.clear_scene()
    arm=g.mt.import_manny()
    joints=g.mt.fit_skeleton(arm,g.mt.old_joints())
    mat=bpy.data.materials.new('M_rifle_male_gear'); mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(GEAR_DIR/'rifle_male_gear_palette.png'))
    tex.image.alpha_mode='CHANNEL_PACKED'; tex.interpolation='Closest'
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    meshes=[]
    for distant in (False,True):
        boot=Boots(); boot.build(joints,distant)
        mesh=boot.finish(NAME+('_lod2' if distant else ''),arm,mat)
        count=g.base.triangles(mesh)
        print('BOOTS',mesh.name,'triangles',count,'vertices',len(mesh.data.vertices))
        assert (60 <= count <= 95) if distant else (count <= 3500)
        meshes.append(mesh)
    g.mt.to_centimetres(arm,meshes)
    for mesh in meshes: g.mt.export(str(GEAR_DIR/(mesh.name+'.fbx')),arm,mesh)
    meshes[1].hide_render=True
    scene=bpy.context.scene
    scene.render.engine='CYCLES'; scene.cycles.samples=16; scene.cycles.use_denoising=True
    scene.render.resolution_x=800; scene.render.resolution_y=800; scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Boot studio'); scene.world.color=(.25,.25,.25)
    center=V((0,-2,19))
    for pos,power in [((-80,-100,100),90000),((90,-40,90),65000),((0,100,100),100000)]:
        bpy.ops.object.light_add(type='AREA',location=pos); lamp=bpy.context.object
        lamp.data.energy=power; lamp.data.size=70
        lamp.rotation_euler=(center-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(); camera=scene.camera=bpy.context.object
    camera.data.type='ORTHO'; camera.data.ortho_scale=57; camera.data.clip_end=2000
    out=ROOT/'tmp'; out.mkdir(exist_ok=True)
    for view,offset in [('front',(0,-300,15)),('side',(300,0,15))]:
        camera.location=center+V(offset); camera.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(NAME+'_'+view+'.png')); bpy.ops.render.render(write_still=True)

if __name__=='__main__': main()

