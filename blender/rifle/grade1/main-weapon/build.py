"""Run with Blender -b rifle-grade1-weapon.blend -P build.py. Master is never saved."""
import bpy, math
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
D=Path(__file__).resolve().parent
if Path(bpy.data.filepath).resolve()!=D/'rifle-grade1-weapon.blend':
    bpy.ops.wm.open_mainfile(filepath=str(D/'rifle-grade1-weapon.blend'))
scene=bpy.context.scene
master=[o for o in scene.objects if o.type=='MESH']
mat=master[0].data.materials[0]
keys=['brass','edge','shade','dark','steel','water','glass','glow','wood','grain','stock','inset','ivory']
def count(obs):
    return sum(len(o.data.polygons) and sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs)
def activate(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
def joined_copy(name):
    copies=[]
    for o in master:
        q=o.copy(); q.data=o.data.copy(); scene.collection.objects.link(q); copies.append(q)
    activate(copies)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.join()
    q=bpy.context.object; q.name=name
    return q
def reduce(q,target):
    t=count([q])
    if t>target:
        mod=q.modifiers.new('Reduction','DECIMATE'); mod.ratio=target/t
        activate([q]); bpy.ops.object.modifier_apply(modifier=mod.name)
    # triangulate explicitly for reliable export counts
    mod=q.modifiers.new('Triangles','TRIANGULATE')
    activate([q]); bpy.ops.object.modifier_apply(modifier=mod.name)
def export(q,name):
    activate([q])
    bpy.ops.export_scene.fbx(filepath=str(D/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},apply_unit_scale=True,axis_forward='-Y',axis_up='Z',
        path_mode='AUTO',add_leaf_bones=False)
lod0=joined_copy('rifle-grade1-weapon_LOD0'); reduce(lod0,2498); export(lod0,lod0.name)
lod1=joined_copy('rifle-grade1-weapon_LOD1'); reduce(lod1,1098); export(lod1,lod1.name)
# Hand-authored distant silhouette. All coordinates use the master coordinate system.
low=[]
def mesh(name,verts,faces,col):
    m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces); m.update()
    o=bpy.data.objects.new(name,m); scene.collection.objects.link(o)
    m.materials.append(mat); uv=m.uv_layers.new()
    for v in uv.data:v.uv=((keys.index(col)+.5)/len(keys),.25)
    low.append(o); return o
def rod(name,y1,y2,z,r,col,n=4):
    v=[(r*cos(2*pi*i/n),y*1.16,z+r*sin(2*pi*i/n)) for y in (y1,y2) for i in range(n)]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh(name,v,f,col)
def shape(name,pts,w,col):
    n=len(pts); v=[(x,y*1.16,z) for x in (-w/2,w/2) for y,z in pts]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh(name,v,f,col)
rod('Barrel',-.55,-.15,.105,.032,'dark')
rod('Muzzle',-.594,-.55,.105,.081,'brass')
for y in (-.43,-.34):rod('Halo',y-.004,y+.004,.105,.048,'glow')
shape('Receiver',[(-.19,.06),(-.19,.15),(.035,.16),(.072,.10),(.03,.047)],.097,'brass')
shape('Water panel',[(-.15,.079),(-.15,.134),(-.01,.14),(.01,.08)],.101,'water')
rod('Tank',-.16,.065,.216,.034,'glass',6)
for y in (-.16,.065):rod('Tank collar',y-.008,y+.008,.216,.039,'brass')

shape('Grip',[(-.015,.071),(.035,.067),(.10,-.071),(.052,-.09),(.005,-.015)],.047,'wood')
shape('Stock neck',[(.035,.12),(.15,.102),(.18,.059),(.07,.063)],.049,'wood')
shape('Stock',[(.125,.105),(.31,.123),(.32,.095),(.31,-.043),(.275,-.048),(.13,.041)],.058,'stock')
shape('Butt',[(.30,.126),(.326,.13),(.322,-.047),(.301,-.05)],.064,'brass')
activate(low); bpy.ops.object.join(); lod2=bpy.context.object
lod2.name='rifle-grade1-weapon_LOD2'; reduce(lod2,99999); export(lod2,lod2.name)
print('TRIANGLES',{'master':count(master),'LOD0':count([lod0]),'LOD1':count([lod1]),'LOD2':count([lod2])},flush=True)
# Render only one asset at a time.
scene.render.engine='CYCLES'; scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=800; scene.render.resolution_y=480; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world.color=(.24,.24,.24)
scene.view_settings.view_transform='AgX'
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def area(pos,power,size):
    data=bpy.data.lights.new('Softbox','AREA'); data.energy=power; data.shape='DISK'; data.size=size
    o=bpy.data.objects.new('Softbox',data); scene.collection.objects.link(o); o.location=pos; aim(o,(0,-.08,.08))
area((1,-.7,1.3),65,1.1); area((-.8,.2,.9),45,.9); area((0,.9,1),35,.8)
cam=bpy.data.objects.new('Preview camera',bpy.data.cameras.new('Preview camera'))
scene.collection.objects.link(cam); scene.camera=cam; cam.data.type='ORTHO'
views={'side':(2,-.10,.10),'top':(0,-.10,2),'front':(0,-2,.105),'three-quarter':(1.45,-1.15,1.05)}
for label,obs in [('master',master),('LOD0',[lod0]),('LOD1',[lod1]),('LOD2',[lod2])]:
    for o in master+[lod0,lod1,lod2]:o.hide_render=True
    for o in obs:o.hide_render=False
    out=D/'renders'/label; out.mkdir(parents=True,exist_ok=True)
    for view,vec in views.items():
        target=Vector((0,-.105,.085)); cam.location=Vector(vec)
        aim(cam,target)
        if view=='top':cam.rotation_euler=(0,0,0)
        cam.data.ortho_scale=.55 if view=='front' else 1.48
        scene.render.filepath=str(out/(view+'.png'))
        bpy.ops.render.render(write_still=True)

