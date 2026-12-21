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
    def shell_grid(self, outer, inner, colour, rim='gold'):
        """A closed plate from two grids of points (rows x columns); colour(r, c) names each outer tile."""
        front = [[self.vertex(p) for p in row] for row in outer]
        rear = [[self.vertex(p) for p in row] for row in inner]
        rows, cols = len(front), len(front[0])
        for r in range(rows-1):
            for c in range(cols-1):
                self.face([front[r][c], front[r][c+1], front[r+1][c+1], front[r+1][c]], colour(r, c))
                self.face([rear[r][c], rear[r+1][c], rear[r+1][c+1], rear[r][c+1]], 'g0_trim')
        ring = ([(0, c) for c in range(cols)] + [(r, cols-1) for r in range(1, rows)] +
                [(rows-1, c) for c in range(cols-2, -1, -1)] + [(r, 0) for r in range(rows-2, 0, -1)])
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            self.face([front[a][b], rear[a][b], rear[c][d], front[c][d]], rim)

    def greave(self, ankle, knee):
        """Curved shin guard wrapping the front of the leg, two-tone like the helm, pointed up to the knee."""
        angles = (-78, -66, -33, 0, 33, 66, 78)
        steps = (0, .08, .34, .62, .9, 1)
        def point(a, t, lift):
            u = abs(a)/78
            top, low = 436 - 66*u, 158 + 22*u
            z = low + (top-low)*t
            c = ankle.lerp(knee, (z-ankle.z)/(knee.z-ankle.z))
            w, d = 56 + (z-150)*.04 + lift, 58 + (z-150)*.04 + lift + (7 if a == 0 else 0)
            return V((c.x + w*math.sin(math.radians(a)), c.y - d*math.cos(math.radians(a)), z))
        outer = [[point(a, t, 12) for a in angles] for t in steps]
        inner = [[point(a, t, 2) for a in angles] for t in steps]
        def colour(r, c):
            if r in (0, len(steps)-2) or c in (0, len(angles)-2):
                return 'gold'
            return 'teal' if (r + c) % 2 == 0 else 'teal_dark'
        self.shell_grid(outer, inner, colour)
        gem = point(0, .78, 14)
        self.stone(gem.x, gem.y - 4, gem.z, 22)
        for a in (-50, 50):
            stud = point(a, .14, 14)
            self.stud(stud.x, stud.y, stud.z, 5)

    def toe_cap(self, x, y):
        stations = [(-208, 40, 46), (-188, 61, 68), (-150, 64, 82), (-112, 62, 88)]
        def section(dy, w, h, lift=0):
            return [(x+dx, y+dy, z) for dx, z in [(-w-lift, 26), (-w-lift, h*.66+lift), (-w*.55, h+lift),
                    (0, h+6+lift), (w*.55, h+lift), (w+lift, h*.66+lift), (w+lift, 26)]]
        rows = [[self.vertex(p) for p in section(*st)] for st in stations]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for k in range(len(a)):
                self.face([a[k-1], a[k], b[k], b[k-1]], 'teal' if (i + k) % 2 == 0 else 'teal_dark')
        self.face(rows[0][::-1], 'teal_dark')
        self.face(rows[-1], 'g0_trim')
        self.loft([section(-118, 62, 88, 5), section(-104, 62, 88, 5)], 'gold')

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
                self.bone = 'calf_'+side
                k = [self.vertex((ankle.x+dx,ankle.y-70,z)) for dx,z in [(-44,175),(44,175),(44,360),(-44,360)]]
                self.face(k,'teal')
                continue
            # The shaft surrounds the pants at all heights, with a leather upper cuff.
            rings=[]
            for z,w,d in [(48,47,50),(86,52,53),(110,53,54),(155,54,56),(220,55,58),(280,57,61),(340,59,64),(380,60,65)]:
                center=ankle.lerp(knee,(z-ankle.z)/(knee.z-ankle.z))
                rings.append([(center.x+w*math.sin(math.tau*i/16),center.y-d*math.cos(math.tau*i/16),z) for i in range(16)])
            self.loft(rings,['leather']*(len(rings)-1))
            c=ankle.lerp(knee,(356-ankle.z)/(knee.z-ankle.z))
            self.shell([(350,60,65),(355,63,68),(373,63,68),(378,60,65)],['g0_trim','leather','g0_trim'],16,c.x,c.y)
            self.greave(ankle, knee)
            # Strap lies above the ankle joint so it remains attached to the calf.
            c=ankle.lerp(knee,(137-ankle.z)/(knee.z-ankle.z))
            self.shell([(92,56,58),(96,60,62),(108,60,62),(112,56,58)],['g0_trim','gold','g0_trim'],16,ankle.x,ankle.y)
            self.shell([(125,54,56),(128,57,59),(147,57,59),(150,54,56)],['g0_trim','leather','g0_trim'],16,c.x,c.y)
            # Shoe and sole are lofted in horizontal sections, following the foot bone.
            self.bone='foot_'+side
            x,y=ankle.x,ankle.y
            def footprint(z, scale=1, front=-194, back=66):
                pts=[(-44,back),(-57,back-15),(-59,-79),(-53,front+20),(-39,front),(39,front),(53,front+20),(59,-79),(57,back-15),(44,back)]
                return [(x+dx*scale,y+dy,z) for dx,dy in pts]
            self.loft([footprint(0,1.04,-200,70),footprint(9,1.08,-202,72),footprint(24,1.08,-202,72),footprint(30,1.0,-195,66)],['g0_trim','g0_trim','leather'])
            self.loft([footprint(28),footprint(48,.98,-192,64),footprint(66,.86,-170,55),footprint(83,.66,-110,45)],['leather']*3)
            self.toe_cap(x, y)
            self.plate([(x+dx,y+74,z) for dx,z in [(-42,72),(0,88),(42,72),(34,30),(-34,30)]],'teal_dark','gold',.82,8,True)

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

