import bpy, math, struct, zlib
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi
D=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
colors={
'brass':(174,122,56),'edge':(232,183,91),'shade':(96,66,34),
'dark':(40,54,60),'steel':(69,83,85),'water':(53,155,167),
'glass':(91,184,190),'glow':(76,217,248),'wood':(111,67,39),
'grain':(155,96,53),'stock':(83,111,103),'inset':(58,83,77),
'ivory':(221,207,161)}
def png(path):
    w,h=256,32
    vals=list(colors.items())
    rows=[]
    for y in range(h):
        row=bytearray([0])
        for x in range(w):
            k,c=vals[min(len(vals)-1,x*len(vals)//w)]
            row.extend(c if y>=h//2 else (c if k in ('glow','water','glass') else (0,0,0)))
        rows.append(row)
    def chunk(t,v): return struct.pack('!I',len(v))+t+v+struct.pack('!I',zlib.crc32(t+v)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b''))
png(D/'palette.png')
im=bpy.data.images.load(str(D/'palette.png'))
mat=bpy.data.materials.new('G1 Water | palette')
mat.use_nodes=True
n=mat.node_tree.nodes; l=mat.node_tree.links
p=n.get('Principled BSDF'); p.inputs['Roughness'].default_value=.43
tex=n.new('ShaderNodeTexImage'); tex.image=im; tex.interpolation='Closest'
l.new(tex.outputs['Color'],p.inputs['Base Color'])
uv=n.new('ShaderNodeTexCoord'); shift=n.new('ShaderNodeVectorMath'); shift.operation='ADD'
l.new(uv.outputs['UV'],shift.inputs[0]); shift.inputs[1].default_value=(0,.5,0)
e=n.new('ShaderNodeTexImage'); e.image=im; e.interpolation='Closest'
l.new(shift.outputs[0],e.inputs[0]); l.new(e.outputs['Color'],p.inputs['Emission Color'])
p.inputs['Emission Strength'].default_value=.7
im.pack()
keys=list(colors)
def finish(o,name,c,level=1):
    o.name=name; o.data.materials.clear(); o.data.materials.append(mat)
    layer=o.data.uv_layers.active or o.data.uv_layers.new()
    for v in layer.data: v.uv=((keys.index(c)+.5)/len(keys),.25)
    o['lod1']=level
    return o
def mesh(name,verts,faces,c,level=1):
    m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o)
    return finish(o,name,c,level)
def cyl(name,a,b,r,c,axis='Y',n=12,level=1,r2=None):
    if r2 is None:r2=r
    a=Vector(a); b=Vector(b); v=(b-a).normalized()
    u=v.cross(Vector((0,0,1)))
    if u.length<.01:u=v.cross(Vector((0,1,0)))
    u.normalize(); w=v.cross(u)
    vs=[tuple(pt+rad*(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))) for pt,rad in ((a,r),(b,r2)) for i in range(n)]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,vs,fs,c,level)
def tube(name,center,outer,inner,depth,c,axis='Y',n=16,level=1):
    idx={'X':0,'Y':1,'Z':2}[axis]; other=[i for i in range(3) if i!=idx]
    vs=[]
    for d,r in ((-depth/2,outer),(depth/2,outer),(-depth/2,inner),(depth/2,inner)):
        for i in range(n):
            v=list(center); v[idx]+=d; v[other[0]]+=r*cos(2*pi*i/n); v[other[1]]+=r*sin(2*pi*i/n); vs.append(v)
    fs=[]
    for i in range(n):
        j=(i+1)%n
        fs.extend([(i,j,n+j,n+i),(2*n+j,2*n+i,3*n+i,3*n+j),(j,i,2*n+i,2*n+j),(n+i,n+j,3*n+j,3*n+i)])
    if axis=='Y': fs=[tuple(reversed(f)) for f in fs]
    return mesh(name,vs,fs,c,level)
def box(name,loc,scale,c,level=1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,name,c,level)
def profile(name,points,width,c,level=1):
    vs=[(x,y,z) for x in (-width/2,width/2) for y,z in points]
    n=len(points); fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,vs,fs,c,level)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('Machined edges','BEVEL'); mod.width=.003; mod.segments=1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return o
def line(name,pts,r,c,level=0):
    for i in range(len(pts)-1): cyl(name+str(i),pts[i],pts[i+1],r,c,n=6,level=level)
# Coordinates in metres, forward -Y, grip at origin.
z=.105
cyl('Barrel', (0,-.52,z),(0,-.12,z),.033,'dark')
for y in (-.43,-.34):
    tube('Floating blue halo',(0,y,z),.050,.046,.006,'glow',n=20)
for y in (-.51,-.49):
    tube('Muzzle neck band',(0,y,z),.041,.029,.012,'edge')
cyl('Muzzle collar',(0,-.565,z),(0,-.52,z),.052,'brass')
tube('Muzzle crown',(0,-.578,z),.088,.065,.022,'brass',n=20)
tube('Crown highlight',(0,-.591,z),.083,.076,.006,'edge',n=20)
tube('Inner lip',(0,-.563,z),.067,.052,.016,'shade')
cyl('Muzzle aqua inset',(0,-.581,z),(0,-.579,z),.048,'water')
for i in range(8):
    a=2*pi*i/8; x=.087*cos(a); zz=z+.087*sin(a)
    cyl('Crown stud',(x,-.594,zz),(x,-.575,zz),.007,'edge',n=6,level=0)
profile('Receiver frame',[(-.19,.065),(-.19,.146),(-.13,.168),(.035,.157),(.075,.106),(.035,.047),(-.13,.045)],.096,'brass')
profile('Receiver water pane',[(-.16,.077),(-.16,.129),(-.12,.143),(-.01,.14),(.02,.08)],.101,'water')
for y in (-.24,-.20,-.16):
    tube('Barrel jacket band',(0,y,z),.043,.032,.018,'brass',n=10)
for y in (-.245,-.195):
    cyl('Valve stem',(0,y,.14),(0,y,.17),.009,'shade',axis='Z',n=8)
    cyl('Valve cap',(0,y,.17),(0,y,.178),.019,'edge',axis='Z',n=10)
# upper reservoir
for y in (-.135,.045):
    box('Tank foot',(0,y,.172),(.028,.022,.035),'shade')
cyl('Upper reservoir water',(0,-.16,.216),(0,.065,.216),.034,'glass')
for y in (-.16,-.09,-.015,.065):
    tube('Tank brass hoop',(0,y,.216),.039,.030,.016,'brass',n=12)
cyl('Tank cap',(0,-.045,.251),(0,-.045,.266),.017,'edge',axis='Z',n=10)
# lower and lateral vessels
cyl('Lower water chamber',(0,-.145,.025),(0,-.035,.025),.022,'glass',n=10)
for y in (-.145,-.035):
    tube('Lower collar',(0,y,.025),.026,.018,.012,'brass',n=10)
for x in (-.065,.065):
    cyl('Side chamber',(x,-.135,.102),(x,-.045,.102),.021,'glass',n=10)
    for y in (-.135,-.045):
        tube('Side collar',(x,y,.102),.024,.016,.009,'edge',n=10)
profile('Wood grip',[(-.015,.071),(.035,.067),(.10,-.071),(.052,-.09),(.005,-.015)],.047,'wood')
profile('Grip heel',[(.047,-.075),(.097,-.061),(.107,-.078),(.053,-.096)],.053,'stock')
profile('Stock neck',[(.035,.12),(.15,.102),(.18,.059),(.07,.063)],.049,'wood')
profile('Stock body',[(.125,.105),(.31,.123),(.32,.095),(.31,-.043),(.275,-.048),(.13,.041)],.058,'stock')
profile('Butt plate',[(.30,.126),(.326,.13),(.335,.11),(.322,-.047),(.301,-.05)],.064,'brass')
for x in (-.031,.031):
    pts=[]
    for i in range(27):
        t=i/26*2*pi*1.35; r=.036*(1-i/30)
        pts.append((x,.245+r*cos(t),.047+r*sin(t)))
    line('Stock spiral',pts,.0025,'inset')
# ornamental gear discs and gauge
for s in (-1,1):
    x=s*.059
    cyl('Gear face',(x,.034,.105),(x+s*.013,.034,.105),.047,'shade',n=16)
    tube('Gear rim',(x+s*.014,.034,.105),.043,.016,.006,'brass',axis='X',n=16)
    for i in range(12):
        a=2*pi*i/12
        cyl('Gear spoke',(x+s*.019,.034+.019*cos(a),.105+.019*sin(a)),(x+s*.019,.034+.039*cos(a),.105+.039*sin(a)),.003,'edge',n=5,level=0)
    cyl('Gear hub',(x+s*.012,.034,.105),(x+s*.024,.034,.105),.014,'edge',n=10)
    cyl('Gauge rim',(s*.025,.103,.17),(s*.039,.103,.17),.027,'brass',n=12)
    cyl('Gauge dial',(s*.039,.103,.17),(s*.041,.103,.17),.020,'ivory',n=12)
    cyl('Gauge pointer',(s*.043,.103,.17),(s*.043,.113,.182),.0025,'dark',n=5,level=0)
line('Trigger guard',[(0,-.052,.05),(0,-.043,.005),(0,.003,-.002),(0,.024,.04)],.006,'brass',1)
line('Trigger',[(0,-.012,.05),(0,-.019,.025),(0,-.012,.016)],.004,'steel',0)
# Painted highlights and ornamental details, kept as separate objects.
for s in (-1,1):
    x=s*.052
    line('Receiver wave',[(x,-.15,.122),(x,-.13,.13),(x,-.10,.122),(x,-.07,.119),(x,-.035,.13),(x,-.01,.126)],.0025,'glass')
    line('Receiver glint',[(x,-.14,.092),(x,-.10,.096),(x,-.07,.092)],.0018,'glow')
    for i in range(3):
        y=-.125+i*.035
        line('Tank reflection',[(s*.032,y,.229),(s*.034,y+.016,.232)],.002,'glow')
    for i in range(8):
        a=2*pi*i/8
        cyl('Gear tooth',(s*.071,.034+.043*cos(a),.105+.043*sin(a)),(s*.071,.034+.052*cos(a),.105+.052*sin(a)),.0055,'brass',n=4,level=0)
    line('Grip grain',[(s*.024,.026,.015),(s*.024,.047,-.019),(s*.024,.067,-.058)],.002,'grain')
    line('Stock rim',[(s*.030,.15,.096),(s*.030,.29,.113)],.0025,'edge')
    cyl('Stock pin',(s*.03,.158,.08),(s*.035,.158,.08),.008,'brass',n=8,level=0)
    for i in range(5):
        a=pi*.2+i*pi*.15
        cyl('Dial mark',(s*.042,.103+.015*cos(a),.17+.015*sin(a)),(s*.042,.103+.018*cos(a),.17+.018*sin(a)),.0015,'dark',n=4,level=0)
tube('Aqua lens rim',(0,-.584,z),.054,.047,.004,'glow',n=16)
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        o.location.y *= 1.16
        o.scale.y *= 1.16
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'rifle-grade1-weapon.blend'))


