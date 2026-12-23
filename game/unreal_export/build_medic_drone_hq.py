"""Build the Medic attack drone as two static, palette-mapped FBX meshes.

Run: blender -b --python game/unreal_export/build_medic_drone_hq.py -- medic
Coordinates below are millimetres, front is -Y, up is +Z.
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import Piece, ROOT, g
from build_rifle_head_g1_hq import make_colored_mesh

OUT = ROOT / 'game/props/drone'
PALETTE = ROOT / 'game/characters/medic/gear/medic_female_gear_palette.png'
V = Vector
TAU = math.tau

class Drone(Piece):
    def __init__(self,lod):
        super().__init__(lod)

    def cross(self, center, size, normal):
        c=V(center); n=V(normal)
        u=V((1,0,0)) if abs(n.z)>.5 else V((0,1,0))
        v=n.cross(u)
        s=size
        outline=[(-.3,-1),(.3,-1),(.3,-.3),(1,-.3),(1,.3),(.3,.3),(.3,1),(-.3,1),(-.3,.3),(-1,.3),(-1,-.3),(-.3,-.3)]
        self.face([self.vertex(c+u*(x*s)+v*(y*s)) for x,y in outline], 'cream')

    def rotor_ring(self,x,y,z):
        n=12
        def ring(r,h): return [(x+r*math.cos(TAU*i/n),y+r*math.sin(TAU*i/n),h) for i in range(n)]
        self.loft([ring(50,z-8),ring(53,z-3),ring(53,z+8),ring(45,z+8),ring(43,z+3),ring(43,z-7)],
                  ['g0_trim','bronze','gold','bronze','g0_trim'],False)
        self.turned((x,y,z-4),(x,y,z+10),[(0,10),(.45,13),(1,8)],['bronze','gold'],8)
        for angle in (0,math.pi/2,math.pi,3*math.pi/2):
            d=V((math.cos(angle),math.sin(angle),0)); t=V((-d.y,d.x,0)); c=V((x,y,z+1))
            self.face([self.vertex(c+d*a+t*b) for a,b in [(8,-5),(38,-8),(42,0),(11,6)]],'green_dark')

    def hull(self, lod):
        n=6 if lod else 12
        def ring(y,rx,rz):
            return [(rx*math.cos(TAU*i/n),y,rz*math.sin(TAU*i/n)) for i in range(n)]
        if lod:
            self.loft([ring(-125,70,62),ring(-65,98,88),ring(100,91,78),ring(155,57,51)],['bronze','green_dark','bronze'])
        else:
            self.loft([ring(-145,50,48),ring(-126,78,67),ring(-101,91,79),ring(-45,99,87),ring(74,99,87),ring(126,84,73),ring(148,62,54)],
                      ['g0_trim','bronze','gold','cloth','green_dark','bronze'])
            # Gold bands sit on top of the faceted hull.
            self.loft([ring(-104,92,80),ring(-97,95,82),ring(-90,96,83)],['bronze','gold'],False)
            self.loft([ring(74,100,88),ring(82,99,87),ring(88,97,85)],['gold','bronze'],False)

    def build(self,lod):
        self.hull(lod)
        if lod:
            # Four-sided rotors preserve the full-size silhouette in only 20 triangles.
            for s in (-1,1):
                x=s*218; y=24; z=45; r=52
                a=[self.vertex((x+dx,y+dy,z+dz)) for dx,dy,dz in [(-r,0,0),(0,-r,0),(r,0,0),(0,r,0),(0,0,-12),(0,0,12)]]
                for i in range(4):
                    self.face((a[i],a[(i+1)%4],a[5]),'bronze'); self.face((a[(i+1)%4],a[i],a[4]),'green_dark')
            self.cross((0,-4,89),30,(0,0,1))
            self.rod((0,105,65),(0,105,143),8,'bronze',4)
            # A glowing planar muzzle stays visible at a distance.
            self.face([self.vertex(p) for p in [(-25,-147,-25),(25,-147,-25),(25,-147,25),(-25,-147,25)]],'glow')
            return
        # Rotors mounted laterally on strong tapered arms.
        for s in (-1,1):
            self.turned((s*83,24,35),(s*218,24,45),[(0,17),(.12,20),(.88,14),(1,14)],['g0_trim','bronze','gold'],8)
            self.rotor_ring(s*218,24,45)
            self.turned((s*95,-32,0),(s*111,-32,0),[(0,26),(.5,29),(1,23)],['bronze','gold'],10)
            self.cross((s*113,-32,0),15,(s,0,0))
            # Two small medicine vials at the back make the silhouette identifiable.
            x=s*87
            self.turned((x,104,-69),(x,104,-21),[(0,10),(.12,14),(.24,14),(.76,14),(.88,11),(1,9)],
                        ['bronze','gold','glow','gold','bronze'],8)
        # The forward-facing concentric muzzle.
        self.turned((0,-132,-7),(0,-170,-7),[(0,45),(.16,49),(.35,49),(.42,39),(.75,35),(1,30)],
                    ['g0_trim','bronze','gold','green_dark','gold'],12)
        self.turned((0,-171,-7),(0,-173,-7),[(0,25),(1,25)],'glow',12)
        self.turned((0,-174,-7),(0,-175,-7),[(0,12),(1,12)],'cream',10)
        # Raised top panel: broad contrasting shape with inset medic symbol.
        self.loft([[(-62,-76,78),(62,-76,78),(70,55,78),(-70,55,78)],
                   [(-54,-69,91),(54,-69,91),(60,48,91),(-60,48,91)]], 'gold')
        self.face([self.vertex(p) for p in [(-50,-65,92),(50,-65,92),(55,44,92),(-55,44,92)]],'cloth')
        self.cross((0,-8,94),29,(0,0,1))
        for x in (-46,46):
            for y in (-55,35):
                self.turned((x,y,93),(x,y,96),[(0,3.8),(1,3)],'gold',6)
        # Beacon and antenna at rear; the luminous cell uses palette alpha.
        self.turned((0,105,66),(0,105,125),[(0,17),(.12,20),(.22,15),(.72,15),(.84,20),(1,12)],
                    ['bronze','gold','glow','gold','bronze'],10)
        self.rod((0,105,125),(0,105,143),3,'gold',6)
        self.turned((0,105,143),(0,105,147),[(0,6),(1,4)],'glow',6)
        # Rear fin and short landing rails, helpful in side and 3/4 views.
        self.loft([[(-39,124,30),(39,124,30),(29,162,20),(-29,162,20)],
                   [(-38,124,39),(38,124,39),(28,162,29),(-28,162,29)]],'bronze')
        for s in (-1,1):
            self.rod((s*65,-57,-65),(s*82,-76,-113),5,'bronze',6)
            self.rod((s*69,83,-60),(s*82,104,-113),5,'bronze',6)
            self.rod((s*82,-96,-113),(s*82,121,-113),6,'gold',6)

def material():
    m=bpy.data.materials.new('M_medic_female_gear'); m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links; shader=nodes.get('Principled BSDF')
    tex=nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(str(PALETTE)); tex.image.alpha_mode='CHANNEL_PACKED'; tex.interpolation='Closest'
    links.new(tex.outputs['Color'],shader.inputs['Base Color'])
    links.new(tex.outputs['Color'],shader.inputs['Emission Color'])
    links.new(tex.outputs['Alpha'],shader.inputs['Emission Strength'])
    shader.inputs['Roughness'].default_value=.48
    return m

def preview(obj):
    scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.use_denoising=True
    scene.render.resolution_x=850; scene.render.resolution_y=850; scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Drone studio'); scene.world.color=(.22,.25,.28)
    scene.view_settings.view_transform='AgX'
    for pos,power,size in [((-1,-1.3,2),45,2),((1,-.5,1.3),30,1.7),((0,1.3,1.5),50,1.8)]:
        bpy.ops.object.light_add(type='AREA',location=pos); a=bpy.context.object; a.data.energy=power; a.data.size=size
        a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(); camera=scene.camera=bpy.context.object; camera.data.type='ORTHO'; camera.data.ortho_scale=.73
    out=ROOT/'tmp'; out.mkdir(exist_ok=True)
    for name,pos,up in [('top',(0,0,2),'Y'),('front',(0,-2,0),'Y'),('side',(2,0,0),'Y'),('three_quarter',(1,-1.6,1.8),'Y')]:
        camera.location=pos; camera.rotation_euler=(-camera.location).to_track_quat('-Z',up).to_euler()
        scene.render.filepath=str(out/('medic_drone_hq_'+name+'.png')); bpy.ops.render.render(write_still=True)

def main():
    g.base.clear_scene(); mat=material(); meshes=[]; pivot=None
    for lod,name in [(0,'medic_drone_hq'),(2,'medic_drone_lod2_hq')]:
        drone=Drone(lod); drone.build(lod)
        if pivot is None:
            pivot=V(tuple((min(p[i] for p in drone.vertices)+max(p[i] for p in drone.vertices))/2 for i in range(3)))
        drone.vertices=[V(p)-pivot for p in drone.vertices]
        obj=make_colored_mesh(name,drone.vertices,drone.faces,drone.colors)
        obj.data.materials.append(mat)
        tris=g.base.triangles(obj)
        print('DRONE',name,'triangles',tris,'dimensions_m',tuple(round(x,4) for x in obj.dimensions),flush=True)
        assert tris <= (3000 if lod==0 else 100)
        assert len(obj.data.materials)==1 and len(obj.vertex_groups)==0
        bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,apply_scale_options='FBX_SCALE_UNITS',object_types={'MESH'},path_mode='COPY',embed_textures=False)
        meshes.append(obj)
    meshes[1].hide_render=True
    preview(meshes[0])

if __name__=='__main__': main()


