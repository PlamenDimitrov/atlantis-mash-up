"""Styx Relic, grade 2 weapon of the Medic. blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi
HERE=os.path.dirname(os.path.abspath(__file__))
ISL=dict(body=(8,8,112,496),snake=(136,8,72,496),ball=(224,8,280,208),ring=(224,232,280,24),
         finial=(224,272,160,72),head=(224,360,144,136),stud=(400,272,56,56))
S0,S1=-13.,28.9           # body strip: cm along the axis
BL=60                     # ball: latitude limit in degrees
def paint():
    from PIL import Image
    canvas=Image.new('RGB',(512,512),'#3a302a'); mask=Image.new('L',(512,512))
    def rgb(h):return np.array(list(bytes.fromhex(h)),float)
    def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
    def g(t,s):return np.exp(-(t/s)**2)
    INK=rgb('1c1511')
    for key,(x,y,w,h) in ISL.items():
        v,u=np.mgrid[0:h,0:w]/np.array([h-1,w-1])[:,None,None]
        px=u*w; py=v*h; glow=u*0
        def tone(base,light,dark,t): return mix(mix(rgb(base),rgb(light),(t-.1)*1.3),rgb(dark),(-t-.1)*1.3)
        r_=np.cos(4*pi*(u-.44))*.8+.35*np.cos(2*pi*(u-.44))      # a highlight on the front and one on the back
        bronze=tone('a57646','e6bb80','57391f',r_); dark=tone('352b24','645548','1d1613',r_)
        def rivet(dx,dy,r):
            q=np.hypot(dx,dy); col[q<r+1.3]=rgb('3c2614'); col[q<r]=rgb('c99a62'); col[np.hypot(dx+r*.3,dy+r*.35)<r*.45]=rgb('ffe3b0')
        if key=='body':
            s=S1+(S0-S1)*v; k=h/(S1-S0); col=dark.copy()
            grip=(s>-8)&(s<5.6)
            # slanting wrap with raised edges, a maze diamond in every turn
            p=(s/3.4-u)%1; wrap=mix(rgb('281f19'),rgb('544236'),np.sin(pi*p)*.8+.22*r_)
            wrap=mix(wrap,INK,.9*(g(p,.05)+g(p-1,.05))); wrap=mix(wrap,rgb('94785c'),.75*g(p-.1,.035)+.4*g(p-.9,.03))
            for u0 in (.0,.5,1.):
                for s0 in np.arange(-6.3+(1.7 if u0==.5 else 0),5,3.4):
                    dx=(u-u0)*12; dy=s-s0; q=abs(dx)/1.25+abs(dy)/1.45
                    wrap=mix(wrap,rgb('3a2d24'),(q<1)*.9); wrap=mix(wrap,rgb('a8865f'),.85*g(q-.93,.09)); wrap=mix(wrap,INK,.8*g(q-1.12,.07))
                    wrap=mix(wrap,rgb('a8865f'),.8*g(q-.45,.09)*((dx<.12)|(dy>0)))
            col[grip]=wrap[grip]
            for a,b in [(-11.7,-8.9),(-8.9,-8),(5.6,8.2),(26,28.9)]: q=(s>=a)&(s<=b); col[q]=bronze[q]
            q=(s>6.3)&(s<7.5); f=(u*14)%1
            col[q]=mix(mix(bronze,rgb('4a2f19'),.9*g(f-.5,.16)),rgb('f0c98e'),.5*g(f-.85,.1))[q]
            for i in range(8): rivet(((u-i/7)*w),(s+10.6)*k,3.4)
            col=mix(col,rgb('5fae8a'),.45*np.clip((s-19)/9,0,1)*(s<26))          # green light from the ball
            for a in (-11.7,-8.9,-8,5.6,6.3,7.5,8.2,26,27.4): col=mix(col,INK,.95*g(s-a,.13))
            for a in (-11.4,-9.2,-8.2,5.95,7.85,26.3,27.7,28.7): col=mix(col,rgb('f3cf97'),.75*g(s-a,.11))
            col=mix(col,INK,.5*np.clip((9.4-s)/1.2,0,1)*(s>8.2)+.45*np.clip((-7-s),0,1)*(s>-8)+.45*np.clip(s-4.6,0,1)*(s<5.6))
        elif key in('snake','head'):
            # u: .5 = back, 0 and 1 = belly. v: snake 0 = tail, 1 = neck; head 0 = neck, 1 = nose
            d=abs(u-.5)*2; hd=key=='head'
            back=mix(rgb('745638'),rgb('2f231b'),d*1.35); back=mix(back,rgb('a67d50'),.6*g(d,.16))
            n=62 if not hd else 9; m=8; row=v*n; i=np.floor(row); fy=row-i; fx=(u*m+.5*(i%2))%1-.5
            q=np.hypot(fx*1.5,(fy-.1)*.95); sc=mix(back,INK,.75*g(q-.76,.13)); sc=mix(sc,rgb('d0a575'),.3*g(q-.35,.2)*(1-d))
            t=(v*(74 if not hd else 9))%1
            belly=mix(rgb('8fe9b6'),rgb('4fae83'),(1-d)*2.6-.1); belly=mix(belly,rgb('23634a'),.85*(g(t,.11)+g(t-1,.11)))
            E=.62 if not hd else .72; col=sc; green=d>E
            col[green]=belly[green]; col=mix(col,INK,.9*g(d-E,.035)); glow=np.where(d>E+.03,85.,0.)
            if hd:
                plain=mix(rgb('a87f53'),rgb('49372a'),d*1.25); plain=mix(plain,rgb('dcb27c'),.7*g(d,.12))
                plain=mix(plain,INK,.7*g(abs(d-.22)-.05*np.sin(v*6),.02)*(v<.6))
                f=np.clip((v-.18)*7,0,1)*(d<E-.03); col=mix(col,plain,f)
                col=mix(col,INK,.95*g(d-.60,.03)*(v>.42)); col=mix(col,rgb('c79a66'),.6*g(d-.54,.025)*(v>.42))   # mouth
                for sg in (-1,1):
                    dx=(u-.5-sg*.165)*w; dy=(v-.46)*h; q=np.hypot(dx/9.5,dy/12)
                    col[q<1.45]=INK; col=mix(col,rgb('d9ab70'),.9*g(q-1.55,.12)); e=q<1; col[e]=mix(rgb('d8ffe6'),rgb('4fd493'),q*1.1)[e]; glow[e]=255
                    col[(abs(dx)<1.4)&(abs(dy)<7)]=rgb('123527')
                    col[np.hypot((u-.5-sg*.05)*w,(v-.88)*h)<2.4]=INK
            else: col=mix(col,INK,.35*np.clip(1-v*8,0,1))
        elif key=='ball':
            lat=(1-2*v)*BL
            U=u*8; cu=(U%1)-.5; a=np.floor(U).astype(int)
            col=mix(rgb('a2f2bd'),rgb('4db888'),abs(lat+4)/62)
            blob=g(np.sin(4*pi*(u-.30)),.75)*g(lat-4,30); col=mix(col,rgb('e4ffd2'),.6*blob)      # bright core
            for k_,c0,wd,c in ((0,-20,5,'93efb4'),(2,12,6,'d6ffd9'),(4.2,34,4,'7edcab'),(1.1,-42,4,'9df3bd')):       # soft mist
                f=g(lat-c0-7*np.sin(u*4*pi+k_)-3*np.sin(u*10*pi+k_),wd); col=mix(col,rgb(c),.6*f)
            for u0 in (.42,.92):
                col=mix(col,rgb('ffffff'),.95*g(np.hypot((u-u0)*w*.9,(lat-21)*1.0),5.5)); col=mix(col,rgb('ffffff'),.8*g(np.hypot((u-u0+.03)*w,(lat-10)*1.2),3))
            # bars: 8 upright ones, 2 round ones, the edges; dark line on both sides
            e=np.minimum(abs(cu+.5),abs(cu-.5))*w/8
            e2=np.minimum(abs(lat-31),abs(lat+31))*h/(2*BL); e3=np.minimum(BL-lat,lat+BL)*h/(2*BL)-2; e4=abs(lat)*h/(2*BL)-3
            q=np.minimum(np.minimum(e,e2),np.minimum(e3,e4))
            col=mix(col,rgb('2f8f68'),.55*g(np.maximum(q-4,0),3.2))
            bar=mix(rgb('b98852'),rgb('6d4928'),q/3.4+.25*(lat<-10)); bar=mix(bar,rgb('f0c78c'),.7*g(q-.4,.9)*(lat>-35))
            col[q<4.6]=rgb('2a1c12'); col[q<3.2]=bar[q<3.2]; glow=np.where(q<4.6,0,255.)
        elif key=='ring':
            col=mix(rgb('d8a86c'),rgb('6b4626'),v*1.1); col=mix(col,rgb('ffdfa8'),.8*g(v-.3,.12)); col=mix(col,INK,.8*(g(v,.09)+g(v-1,.09)))
        elif key=='finial':
            col=bronze.copy()                                 # v: 0 = top
            for a in (.36,.66,.98): col=mix(col,INK,.9*g(v-a,.03))
            for a in (.42,.73): col=mix(col,rgb('ffe0ac'),.8*g(v-a,.03))
            col=mix(col,rgb('f0c78c'),.5*g(v-.14,.12))
        elif key=='stud':
            q=(abs(u-.5)+abs(v-.5))*2; col=mix(rgb('e2b67c'),rgb('8a5d34'),(u+v-.5)); col=mix(col,INK,.9*g(q-.62,.07)); col=mix(col,rgb('ffe3b0'),.8*g(q-.5,.06)*(u+v<1)); col=mix(col,rgb('4a2f19'),.6*(q>.95))
        im=np.uint8(np.clip(col,0,255))
        canvas.paste(Image.fromarray(np.pad(im,((8,8),(8,8),(0,0)),mode='edge')),(x-8,y-8))
        mask.paste(Image.fromarray(np.pad(np.uint8(glow),8,mode='edge')),(x-8,y-8))
    canvas.save(os.path.join(HERE,'medic_weapon-g2.png')); mask.save(os.path.join(HERE,'medic_weapon-g2_glow.png'))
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


# grip of the present relic (medic_female_weapon_g1.fbx): centre of its handle and its direction, cm
G, D = np.array([-47.47, -20.37, 95.28]), nrm((-.0995, -.597, .796)); E2 = nrm(np.array([0, 1, 0]) - D*D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1*p[0] + E2*p[1] + D*p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}
BC, BR = 34.8, 7.0        # ball: centre along the axis, radius

def relic(lod):
    """local frame: s (z) along the staff, 0 = middle of the fist (glove from -5 to 5); -y = front; snakes' heads at +x and -x"""
    m=Mesh(); low=lod==2
    def strip(a,b,ua,ub,ref,flat=False,grp=None): m.grid([a,b],[ua,ub],HAND,ref,grp,flat)
    def lathe(rows,n,key,lo,hi):
        P=[[np.array((r*sin(f),-r*cos(f),s)) for f in np.linspace(-pi,pi,n+1)] for s,r in rows]; T=[[uv(key,i/n,(hi-s)/(hi-lo)) for i in range(n+1)] for s,r in rows]
        for j in range(len(rows)-1):
            (s0,r0),(s1,r1)=rows[j],rows[j+1]; c=(s0+s1)/2
            if abs(s1-s0)<.05: c+=2 if r1>r0 else -2
            strip(P[j],P[j+1],T[j],T[j+1],(0,0,c))
    if low: lathe([(-13,.8),(-11.3,2.9),(-8,1.9),(9,1.9),(17,2.6),(28.7,2.4)],3,'body',S0,S1)
    else: lathe([(-13,0),(-12.5,1.5),(-11.7,2.1),(-11.7,2.75),(-10.8,2.75),(-8.9,1.95),(-8.9,2.35),(-8,2.35),(-8,1.85),(5.6,1.85),(5.6,2.5),(8.2,2.5),(8.2,1.4),(26,1.4),(26,2.1),(27.4,2.9),(28.9,3.1)],7,'body',S0,S1)
    # ball, its real ring and four studs
    n=6 if low else 16
    lats=[math.radians(a) for a in ((-BL,-22,22,BL) if low else (-BL,-31,0,31,BL))]; R=BR*(1.05 if low else 1)
    def ring(lat,r): return [np.array((r*cos(lat)*sin(f),-r*cos(lat)*cos(f),BC+r*sin(lat))) for f in np.linspace(-pi,pi,n+1)]
    for a,b in zip(lats,lats[1:]): strip(ring(a,R),ring(b,R),*[[uv('ball',i/n,.5-math.degrees(q)/(2*BL)) for i in range(n+1)] for q in (a,b)],(0,0,BC),False,'+ball')
    if not low:
        L=math.radians(5.5); mid=ring(0,BR*1.065)
        for q in (L,-L): strip(ring(q,BR*.995),mid,[uv('ring',i/n,.0 if q>0 else 1) for i in range(n+1)],[uv('ring',i/n,.45) for i in range(n+1)],(0,0,BC))
        for k in range(4):
            f=k*pi/2; o=np.array((sin(f),-cos(f),0)); t=np.array((cos(f),sin(f),0)); z=np.array((0,0,1.)); c=np.array((0,0,BC))+o*BR*1.0; q=1.35
            C=[c-t*q,c+z*q,c+t*q,c-z*q,c-t*q]; T=[(0,.5),(.5,0),(1,.5),(.5,1),(0,.5)]
            strip([c+o*.75]*5,C,[uv('stud',.5,.5)]*5,[uv('stud',*a) for a in T],c-o*2,True)
    lathe([(40.7,3.7),(41.9,2.4),(43.65,0)] if low else [(40.6,3.7),(41.6,3.2),(41.7,1.9),(42.7,1.6),(43.65,0)],3 if low else 7,'finial',40.6,43.65)
    # snakes: (azimuth in degrees, distance from the axis, s, radius of the body)
    turns=1.75; H=12
    way=[(-90-360*turns*(1-t),1.75+1.25*t**.8,9.1+15.1*t**1.08,.32+.78*min(1,t*2.2)) for t in np.linspace(0,1,H+1)]
    way+=[(-48,4.6,25.3,1.15),(-20,7.3,26.2,1.2),(-4,9.3,27.7,1.2),(0,10.1,29.4,1.15),(0,9.75,30.9,1.05)]
    if low: way=[(-100,2.6,22.8,1.2),(-30,6.8,25.7,1.4),(-2,9.9,28.0,1.4),(0,9.8,31.0,1.5)]
    for turn in (0,180):
        P=[np.array((r*cos(math.radians(a+turn)),r*sin(math.radians(a+turn)),s)) for a,r,s,_ in way]; rad=[w[3] for w in way]
        out=np.array((cos(math.radians(turn)),sin(math.radians(turn)),0)); z=np.array((0,0,1.))
        tip=[out*r+z*s for r,s in ([(6.9,34.0)] if low else [(9.2,32.0),(8.2,33.0),(7.05,33.9)])]
        L=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(P,P[1:])]); k0=.75 if low else 0
        n_=3 if low else 5; C=P+tip; rows=[]
        for i,p in enumerate(C):
            q=nrm(C[min(i+1,len(C)-1)]-C[max(i-1,0)]); t=1 if low else sst(23,27,p[2]); up=p-z*lerp(p[2],BC,t); up=nrm(up-q*up.dot(q)); b=np.cross(q,up)
            j=i-len(P); hw,hh=(rad[i],rad[i]) if j<0 else ((0,0) if low else [(1.75,1.2),(1.55,1.0),(.6,.45)][j])
            rows.append([p+up*hh*cos(f)+b*hw*sin(f) for f in np.linspace(-pi,pi,n_+1)])
        hl=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(C[len(P)-1:],C[len(P):])]); g='+snake%d'%turn
        for i in range(len(C)-1):
            if i<len(P)-1: key,v0,v1='snake',lerp(k0,1,L[i]/L[-1]),lerp(k0,1,L[i+1]/L[-1])
            else: h=i-len(P)+1; key,v0,v1='head',hl[h]/hl[-1]*.93,hl[h+1]/hl[-1]*.93
            strip(rows[i],rows[i+1],*[[uv(key,a/n_,v) for a in range(n_+1)] for v in (v0,v1)],(C[i]+C[i+1])/2,False,g)
        if not low:       # nose: closes the end
            strip([C[-1]+nrm(C[-1]-C[-2])*.3]*(n_+1),rows[-1],[uv('head',a/n_,1) for a in range(n_+1)],[uv('head',a/n_,.93) for a in range(n_+1)],C[-2],False,g)
            strip([C[0]-nrm(C[1]-C[0])*.9]*(n_+1),rows[0],[uv('snake',a/n_,0) for a in range(n_+1)],[uv('snake',a/n_,0) for a in range(n_+1)],C[1],False,g)
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_weapon_g1.fbx")); LIMIT = {"weapon_g2": (900, 120)}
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
    mat = bpy.data.materials.new("M_medic_weapon_g2"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g2.png")); e.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-g2_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for piece, fn in {"weapon_g2": relic}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"medic_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob); n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD", "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b)*c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-g2.blend"), compress=True); print("SAVED")
main()


if '--nosheet' in sys.argv: sys.exit()
s=bpy.context.scene
own=[o for o in s.objects if o.type=='MESH']
for o in own:o.hide_viewport=False
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
D, E1, E2, G = (V(tuple(x)) for x in (D, E1, E2, G)); H = 900; out = []
before=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE,"../g1/medic_female_gloves_g1_hq.fbx"))
glove=[o for o in bpy.data.objects if o not in before and o.type=="MESH"]
gm=bpy.data.materials.new("glove"); gm.use_nodes=True; tx=gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image=bpy.data.images.load(os.path.join(HERE,"../g1/medic_g1.png"))
gb=gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Roughness"].default_value=.8; gm.node_tree.links.new(tx.outputs[0],gb.inputs["Base Color"])
for o in glove: o.data.materials.clear(); o.data.materials.append(gm)
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"
def shot(wd, mid, sc, show, turn=0, tilt=0, h=H, hand=False, world=False):
    for o in own: o.hide_render = o.name != show
    for o in glove: o.hide_render = not hand
    r = Quaternion(D, math.radians(turn)) @ E1
    R = Matrix((r, D, r.cross(D))).transposed() @ Matrix.Rotation(math.radians(-tilt),3,'X')
    if world: R = Matrix.Rotation(math.radians(35),3,'X')          # game camera: 55 degrees down, hero looks at us
    cam.matrix_world = Matrix.Translation(G + D*mid + R.col[2]*1000) @ R.to_4x4(); cam.data.ortho_scale = sc*max(wd,h)/h; k = (R @ V((-.45, .75, .6))).normalized(); L.rotation_euler = (-k).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = wd, h; p = os.path.join(HERE, "sheet.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(h, wd, 4); bpy.data.images.remove(im); al = A[..., 3:]
    return np.concatenate([A[..., :3]*al + np.array([35, 44, 63])/255*(1 - al), np.ones_like(al)], 2)
n="medic_female_weapon_g2_hq"
out=[shot(350,15.3,59,n), shot(350,15.3,59,n,-90), shot(350,15.3,59,n,180), shot(360,15.3,59,n,-35,28), shot(520,32,27,n,-20,20),
     np.concatenate([shot(420,2,34,n,0,0,540,True), shot(420,16,75,n,0,0,360,True,True)],0), shot(350,15.3,59,n+"_lod2")]
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
