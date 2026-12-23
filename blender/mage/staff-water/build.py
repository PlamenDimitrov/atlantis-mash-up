"""blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi
HERE=os.path.dirname(os.path.abspath(__file__))
ISL=dict(shaft=(8,8,96,496), ball=(120,8,384,184), tank=(120,208,112,144),
         arm=(248,208,84,144), gold=(348,208,156,48),rope=(348,272,156,32),
         pipe=(348,320,156,32), dial=(120,368,104,104), screw=(240,368,72,72),
         wheel=(328,368,80,80),gem=(424,368,80,80),drop=(240,464,80,40),glass=(336,464,168,40))
def paint():
    from PIL import Image,ImageDraw
    canvas=Image.new('RGB',(512,512)); mask=Image.new('L',(512,512))
    for key,(x,y,w,h) in ISL.items():
        v,u=np.mgrid[0:h,0:w]/np.array([h-1,w-1])[:,None,None]
        def rgb(h):return np.array(bytes.fromhex(h).hex() and list(bytes.fromhex(h)),float)
        def blend(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
        def gauss(t,s):return np.exp(-(t/s)**2)
        def metal(t):
            a=blend(rgb('723923'),rgb('d39a50'),.52+.42*np.cos(t*4*pi+.7))
            return blend(a,rgb('ffe99d'),.78*gauss((t+.26)%.5-.25,.065)+.3*gauss((t+.08)%.5-.25,.035))
        gold=metal(u)
        blue=blend(rgb('153755'),rgb('5995b0'),.49+.42*np.cos(4*pi*u+.7))
        col=gold.copy(); glow=u*0
        if key=='shaft':
            z=106*(1-v)
            grain=np.sin(92*u+2*np.sin(z*.45))+np.sin(156*u+np.sin(z*.16))
            col=blend(rgb('542b24'),rgb('ad6942'),.45+.32*np.cos(4*pi*u)+.083*grain)
            t=abs((u+.25+.079*np.sin(z*.31))%.5-.25)
            for width,c in [(.073,rgb('44251e')),(.055,rgb('41acda')),(.035,rgb('82e3fa')),(.014,rgb('ecffff'))]:
                sel=(t<width)&(z>7)&(z<89)
                col[sel]=c
            glow[(t<.055)&(z>7)&(z<89)]=255
            wrap=(z/3.6-u)%1
            sel=(z>52)&(z<68)
            col[sel]=blend(rgb('472325'),rgb('ad6844'),.31+.3*np.cos(u*4*pi)+.31*wrap)[sel]
            col[sel&(wrap<.095)]=rgb('41232a')
            col[sel&(wrap>.92)]+=32
            glow[sel]=0
            panel=((z>90)&(z<103))|((z>4)&(z<8))
            col[panel]=blue[panel]; glow[panel]=0
            for a,b in [(4,5),(7,8),(50.5,52),(68,69.5),(87,90),(96,97),(101.5,103),(104,106),(16,19),(38,41)]:
                q=z-(u-.5)*5 if a in (16,38) else z
                sel=(q>=a)&(q<=b)
                col[sel]=gold[sel];glow[sel]=0
                col[sel&(q<a+.33)]*=.58
                col[sel&(q>b-.31)]+=39
            for a in [6,51,54,58,62,66,88.5,102.2]:
                d=np.hypot(((u+.1)%.2-.1)*55,(z-a)*4.7)
                col[d<2.8]=rgb('663824');col[d<2]=rgb('ecc27a')
        elif key in ('ball','tank','drop','glass'):
            t=(u*2+.5)%1
            line=.36+.024*np.sin(u*8*pi)+.009*np.sin(u*18*pi)
            if key in ('drop','glass'):line=u*0-.1
            col=blend(rgb('bbf5fa'),rgb('588eb9'),v*2)
            sel=v>line
            water=blend(rgb('54ddea'),rgb('1748a0'),(v-.39)*1.8)
            water=blend(water,rgb('81f6f7'),.75*gauss(t-.69,.16)*gauss(v-.65,.24))
            col[sel]=water[sel]
            col=blend(col,rgb('e6ffff'),gauss(v-line,.012)+.5*gauss(v-line+.034,.019))
            col=blend(col,rgb('ecabed'),.76*gauss(v-.78,.105)*gauss(t-.72,.21)+.52*gauss(t-.1,.073))
            col=blend(col,rgb('cbffff'),.64*gauss(t-.03,.042)+.54*gauss(t-.96,.043)+.7*gauss(v-.87,.052))
            col=blend(col,rgb('ffffff'),.82*gauss(t-.34,.048)*gauss(v-.33,.17))
            col[((t-.36+.2*(v-.31))/.039)**2+((v-.31)/.089)**2<1]=rgb('ffffff')
            for a,b,r in [(.62,.56,.042),(.65,.48,.012),(.38,.67,.019),(.54,.71,.011),(.44,.45,.014),(.58,.63,.009)]:
                d=np.hypot(t-a,v-b)
                col=blend(col,rgb('dcffff'),gauss(d-r,.005)*.75+.23*(d<r))
                col[np.hypot(t-a+r*.37,v-b+r*.44)<r*.28]=255
            if key!='glass':glow[sel]=128 if key=='ball' else 255
            if key=='tank':
                for a in (v,1-v):
                    sel=a<.17
                    col[sel]=gold[sel];glow[sel]=0
                    col[abs(a-.13)<.012]+=48
                    col[abs(a-.165)<.012]*=.55
        elif key=='arm':
            t=(u*2)%1
            col=metal(v*.6)
            col[(t>.105)&(t<.895)]=rgb('603620')
            sel=(t>.15)&(t<.85)
            col[sel]=blue[sel]
            col[(t>.735)&(t<.84)]+=29
            for a in [.14,.43,.83]:
                d=np.hypot((t-.5)*42,(v-a)*144)
                col[d<4]=rgb('633725');col[d<3]=rgb('e5ab61');col[d<1.6]=rgb('fff1a3')
        elif key=='rope':
            t=(u*26+v)%1
            col=metal(v*.6)*(.58+.51*np.sin(pi*t))[...,None]
        elif key=='pipe':
            col=blend(rgb('208db8'),rgb('c5ffff'),.5+.47*np.sin(u*4*pi));glow[:]=255
        elif key in ('dial','wheel','screw','gem'):
            r=np.hypot(u-.5,v-.5)*2
            col=metal((u+v)*.37)
            col[abs(r-.82)<.045]*=.46
            col[abs(r-.91)<.025]+=47
            if key=='dial':col[r<.77]=rgb('fff2cd')
            if key=='wheel':
                col[r<.72]=rgb('5f3425')
                col[(r<.72)&(abs(np.sin(3*np.arctan2(v-.5,u-.5)))<.23)]=rgb('e7ac5b')
                col[r<.24]=rgb('ffcf72')
            if key=='gem':
                sel=r<.74
                col[sel]=blend(rgb('89ffff'),rgb('0678bb'),r)[sel]
                col[np.hypot(u-.39,v-.36)<.081]=255
                glow[sel]=255
            if key=='screw':
                col[r<.53]*=.77
                col[(abs(u+v-1)<.056)&(r<.48)]=rgb('492a21')
        im=Image.fromarray(np.uint8(np.clip(col,0,255)))
        if key=='dial':
            d=ImageDraw.Draw(im)
            for i in range(19):
                a=(.78+i*.08)*pi
                d.line([(52+r*cos(a),52+r*sin(a)) for r in (30,37)],'#bb4737' if i>13 else '#674127',3)
            d.line((43,59,80,34),'#ba4027',5);d.ellipse((46,46,58,58),'#5f3827')
        for target,src in [(canvas,im),(mask,Image.fromarray(np.uint8(glow)))]:
            target.paste(Image.fromarray(np.pad(np.array(src),[(8,8),(8,8)]+([(0,0)] if target==canvas else []),mode='edge')),(x-8,y-8))
    canvas.save(os.path.join(HERE,'mage_staff_water.png'))
    mask.save(os.path.join(HERE,'mage_staff_water_glow.png'))
if '--paint' in sys.argv:
    paint()
    sys.exit()
import bpy
from mathutils import Vector as V, Matrix, Quaternion

def lerp(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2]); w = {(k[:-2] + "_r" if m.s < 0 and k.endswith("_l") else k[:-2] + "_l" if m.s < 0 and k.endswith("_r") else k): x for k, x in w.items() if x > .004}; k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        """ref: point, or function point -> point, that the faces look away from. back: uv function for a second side with its own vertices."""
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0]); ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]; U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1): a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i])); [m.tri([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3; q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s; tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]


G, D = np.array([-41.98, -18.95, 97.7]), nrm((.3924, -.5409, .7439)); E2 = nrm(np.array([0, 1, 0]) - D*D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1*p[0] + E2*p[1] + D*p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}


def staff(lod):
    m=Mesh()
    low=lod==2
    tip=None
    def sweep(path,n,key,flat=True,up=(0,-1,0),vs=None,closed=False):
        pts=np.array(path,float)
        rows=[]; maps=[]
        for i,(*p,r) in enumerate(pts):
            q=nrm(pts[min(i+1,len(pts)-1),:3]-pts[max(i-1,0),:3]) if not closed or i not in (0,len(pts)-1) else np.array((1.,0,0))
            a=nrm(up-q*np.dot(q,up)); b=np.cross(q,a)
            rows.append([np.array(p)+r*(a*cos(t)+b*sin(t)) for t in np.linspace(-pi,pi,n+1)])
            maps.append([uv(key,i/(len(path)-1),k/n) if closed else uv(key,k/n,vs[i] if vs is not None else i/(len(path)-1)) for k in range(n+1)])
        nonlocal tip
        tip=rows[-1]
        # Each cross section winds positively around the direction of travel.
        m.n+=1
        ids=[[m.vert(p,HAND(p),str(m.n)) for p in row] for row in rows]
        for j in range(len(rows)-1):
            for i in range(n):
                for tri in (((j,i),(j,i+1),(j+1,i+1)),((j,i),(j+1,i+1),(j+1,i))):
                    m.tri([ids[y][x] for y,x in tri],[maps[y][x] for y,x in tri],flat)
    def lat(rows,n,key,flat=True,x=0,vs=None):
        sweep([(x,0,z,r) for z,r in rows],n,key,flat,vs=vs)
    def dial(p,axis,r,h,key,n):
        c=np.array(p); q=nrm(axis); a=np.array([0.,0.,1.]); b=np.cross(q,a)
        sweep([(*c,r),(*(c+q*h),r)],n,'gold',up=a)
        for side in [0,1]:
            o=c+q*h*side
            P=[o+r*(a*cos(t)+b*sin(t)) for t in np.linspace(0,2*pi,n+1)]
            U=[uv(key,.5-.5*sin(t),.5-.5*cos(t)) for t in np.linspace(0,2*pi,n+1)]
            m.grid([[o]*(n+1),P],[[uv(key,.5,.5)]*(n+1),U],HAND,c+q*h*.5,flat=True)
    # Heights in centimetres above the droplet.
    lat([(0,0),(2.3,1.9),(5,2.4)],3 if low else 7,'drop',False,vs=[1,.52,0])
    rows=[(4,2),(8,1.7),(88,1.7),(107.9,3.8)] if low else [(4,2.15),(7.7,2.45),(8,1.7),(87,1.7),(88,2.75),(97,2.65),(102,4.35),(107.9,4.55)]
    lat(rows,3 if low else 7,'shaft',False,vs=[1-z/106 for z,r in rows])
    if not low:
        for s in (-1,1):
            sweep([(1.65*s,0,5,.65),(2.9*s,0,2.7,.84),(2.55*s,0,1,0)],4,'gold')
    # Globe
    N=4 if low else 7
    lat([(115+8.5*sin(t),8.5*cos(t)) for t in np.linspace(-pi/2,pi/2,N+1)],6 if low else 12,'ball',False,vs=np.linspace(1,0,N+1))
    lat([(121.5,4.0),(125.1,1.1),(126.7,.76)] if low else [(121.5,4.6),(123,4.6),(124.5,2.2),(124.9,1.1),(126.9,.85)],3 if low else 6,'gold')
    # Rope ring starts on its underside
    count=6 if low else 12
    ring=[(4*sin(t),0,130.15-4*cos(t),.85) for t in np.linspace(0,2*pi,count+1)]
    if low:
        ring[3]=(0,0,134.264,.85)
    sweep(ring,3 if low else 4,'rope',False,closed=True)
    for s in (-1,1):
        path=[(2.7,103,1.9),(7.5,105,1.8),(10.2,109,1.65),(11.3,115,1.6),(10.7,118.6,1.42),(9.6,120.8,1.19)]
        if low:path=[(2,104,2.4),(11,111,2.45),(10,120,1.7)]
        sweep([(x*s,0,z,r) for x,z,r in path],3 if low else 4,'arm')
        for k in range(1,(3 if low else 4)-1):
            ids=[m.key[(str(m.n),1,tuple(round(c,2) for c in point))] for point in tip]
            m.tri([ids[0],ids[k],ids[k+1]],[uv('gold',u,v) for u,v in [(0,0),(.4,1),(.8,0)]],True)
        if not low:
            sweep([(8*s,0,115,1.9),(12.6*s,0,115,1.86),(13.8*s,0,115,.95)],6,'gold')
            dial((13.5*s,0,115),(s,0,0),1.85,1.23,'screw',6)
    if low:
        lat([(71,0),(74,2.7),(84,2.7),(86,0)],3,'tank',False,-2.62,[1,.83,.17,0])
    else:
        # External reservoir, curved tubes and metal end seats
        lat([(71,0),(71.6,2.32),(73.4,2.32),(83.6,2.32),(85.4,2.32),(86,0)],6,'tank',False,-5.7,[1,.957,.83,.17,.043,0])
        for z,d in [(72,-1),(85,1)]:
            sweep([(-5.7,0,z,.65),(-5.7,0,z+d*1.35,.67),(-4.8,0,z+d*1.97,.65),(-1,0,z+d*1.97,.65)],4,'pipe',False)
        sweep([(1,0,93,1.05),(6,0,93,.83)],5,'gold')
        dial((5.65,0,93),(1,0,0),2.68,.97,'wheel',8)
        sweep([(-1,0,93,1.1),(-5,0,93,1),(-6.3,0,94,.85),(-7,0,95.4,.84)],4,'gold')
        sweep([(-6.8,0,95,1.16),(-8.66,0,98.78,1.02)],6,'glass',False)
        dial((-9.5,.44,100.3),(0,-1,0),2.47,1.74,'dial',9)
        dial((0,-2.14,93),(0,-1,0),1.77,1.05,'gem',7)
        sweep([(4.9,0,120,1.44),(6.5,0,122.4,1.49)],6,'gold')
        sweep([(6.35,0,122.1,1.06),(7.65,0,123.9,.95),(8.2,0,124.6,1.42),(8.3,0,124.72,0)],6,'glass',False)
    m.v=[(x,y,z-60) for x,y,z in m.v]
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/mage/gear/mage_female_armor_g0.fbx")); LIMIT = {"weapon_g0": (900, 150), "weapon_g1": (900, 150)}
def make(M, name, arm, mat):
    me = bpy.data.meshes.new(name); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}; me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
    for p, u, fl in zip(me.polygons, M.uv, M.flat):
        p.use_smooth = not fl
        for l, q in zip(p.loop_indices, u): lay[l].uv = q
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); G = {}
    for i in used:
        s = sum(M.w[i].values())
        for b, w in M.w[i].items():
            assert b in arm.data.bones, b
            G[b] = G.get(b) or ob.vertex_groups.new(name=b); G[b].add([ix[i]], w / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob
def main():
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_mage_staff_water"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "mage_staff_water.png")); e.image = bpy.data.images.load(os.path.join(HERE, "mage_staff_water_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for piece, fn in {"weapon_g1": staff}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"mage_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob); n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD", "| length %.1f" % (lambda q: max(q) - min(q))([sum((a - b)*c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "mage-staff-water.blend"), compress=True); print("SAVED")
main()


s=bpy.context.scene
own=[o for o in s.objects if o.type=='MESH']
for o in own:o.hide_viewport=False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 1050; out = []
def shot(wd, mid, sc, show, turn=0, hand=False):
    for o in own: o.hide_render = o.name not in show
    q = Quaternion(D, math.radians(turn)); r = q @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-hand),3,'X')
    c = G + D*mid
    cam.matrix_world = Matrix.Translation(c + R.col[2]*1000) @ R.to_4x4(); cam.data.ortho_scale = sc; k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, H; p = os.path.join(HERE, "sheet.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(H, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([35, 44, 63])/255*(1 - al), np.ones_like(al)], 2))
n="mage_female_weapon_g1_hq"
shot(274,7.5,143,[n])
shot(242,7.5,143,[n],-90)
shot(610,44,68,[n])
shot(470,44,68,[n],-90)
shot(714,52,54,[n],-16,58)
shot(260,7.5,143,[n+"_lod2"])
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")


