"""blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi
HERE=os.path.dirname(os.path.abspath(__file__))
ISL=dict(body=(8,8,112,496),ball=(136,8,368,200),crown=(136,224,368,64),cap=(136,304,240,56),
         gold=(136,376,160,24),vial=(312,376,64,128),dial=(392,376,112,112),crystal=(136,416,88,88),leather=(232,416,64,88))
S0,S1=-10.6,22.6          # body strip: cm along the axis
BL=66                     # glass ball: latitude limit in degrees
def paint():
    from PIL import Image,ImageDraw
    canvas=Image.new('RGB',(512,512)); mask=Image.new('L',(512,512))
    def rgb(h):return np.array(list(bytes.fromhex(h)),float)
    def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
    def gauss(t,s):return np.exp(-(t/s)**2)
    for key,(x,y,w,h) in ISL.items():
        v,u=np.mgrid[0:h,0:w]/np.array([h-1,w-1])[:,None,None]
        def tone(base,light,dark,t):
            c=mix(rgb(base),rgb(light),(t-.15)*1.5)
            return mix(c,rgb(dark),(-t-.1)*1.6)
        round_=np.cos(2*pi*(u-.38))+.25*np.cos(6*pi*(u-.3))
        bronze=tone('a97c43','f2d38c','5c3a1d',round_)
        teal=tone('6c9486','b4d6bd','3b5a52',round_)
        teal=mix(teal,rgb('8a6a46'),.55*gauss(np.sin(17*u+9*v)+np.sin(31*v-11*u)-1.5,.45))   # verdigris wear
        col=bronze.copy(); glow=u*0
        def band(c,sel,src=None):c[sel]=(bronze if src is None else src)[sel]
        def rivet(px,py,d,r=2.6):
            col[d<r+1]=rgb('5a371c'); col[d<r]=rgb('d9ae66'); col[np.hypot(px+r*.3,py+r*.35)<r*.45]=rgb('fff0b8')
        def gem(dx,dy,a,b,strength=110):
            d=abs(dx)/a+abs(dy)/b
            col[d<1.45]=rgb('5c3a1d'); col[d<1.28]=rgb('e9c67c'); sel=d<1
            col[sel]=np.where((dx+dy<0)[...,None],rgb('a4fbf2'),rgb('2fb6bd'))[sel]
            col[d<.32]=rgb('eafffb'); glow[sel]=strength
        if key=='body':
            s=S1+(S0-S1)*v; px=u*w; py=v*h; k=h/(S1-S0)
            col=bronze.copy()
            # grip: crossed leather straps
            g=(s>-5.4)&(s<8.6)
            leather=tone('754528','a8714a','45271a',round_)
            col[g]=leather[g]
            for sign,off,sel0 in [(1,0,g),(-1,.5,g&(s>-3.5)&(s<5.5))]:
                q=(s/3.1+sign*u*1+off)%1
                col[sel0&(q<.62)]=mix(col,rgb('98603c'),u*0+.35)[sel0&(q<.62)]
                col[sel0&(q<.09)]=rgb('3f2215'); col[sel0&(q>.55)&(q<.62)]=rgb('b98256')
            # teal parts: foot bell, gauge section, neck under the ball
            for a,b in [(-8.9,-7.0),(10.3,15.2),(17.1,20.2)]:
                sel=(s>a)&(s<b); col[sel]=teal[sel]
                col[(s>a)&(s<a+.28)]=rgb('4a3a24'); col[(s>b-.25)&(s<b)]=rgb('e0bd7a')
            for a,b in [(-10.6,-8.9),(-7.0,-5.4),(8.6,10.3),(15.2,17.1),(20.2,22.6)]:
                sel=(s>=a)&(s<=b); col[sel]=bronze[sel]
                col[(s>=a)&(s<a+.3)]=rgb('573619'); col[(s>b-.3)&(s<=b)]=mix(col,rgb('ffe7a8'),u*0+.7)[(s>b-.3)&(s<=b)]
            for s0 in [-6.2,9.4,16.1]:
                for i in range(7):
                    dx=px-(i+.5)/7*w; dy=py-(S1-s0)*k
                    rivet(dx,dy,np.hypot(dx,dy),3.4)
            for u0 in [.5,0.,1.]:                      # gem on the neck, front and back
                gem((u-u0)*w,py-(S1-18.9)*k,8,17)
        elif key=='ball':
            lat=(1-2*v)*BL
            col=mix(rgb('dcf6ee'),rgb('8cc9c2'),(BL-lat)/90)                      # empty glass
            line=12+4*np.sin(u*4*pi+.6)+2*np.sin(u*10*pi)
            water=mix(rgb('2f9f97'),rgb('1c6478'),(line-lat)/34)
            water=mix(water,rgb('49bd84'),(-lat-8)/30)
            water=mix(water,rgb('b9f27c'),(-lat-36)/24)
            col[lat<line]=water[lat<line]
            for k_,a,c,wd in [(0,-14,'8ff0c4',3.5),(2.1,-30,'b4f7a6',2.6),(4.0,-4,'62d8c8',2.4)]:      # swirls
                curve=a+13*np.sin(u*4*pi+k_)+3*np.sin(u*14*pi+k_)
                f=gauss(lat-curve,wd)*np.clip(.55+.6*np.sin(u*6*pi+k_*2),0,1)*(lat<line-3)
                col=mix(col,rgb(c),f)
            top=line+5*np.sin(u*4*pi+2.4)
            col[(lat>=line)&(lat<top)]=mix(col,rgb('7fd6b8'),u*0+.75)[(lat>=line)&(lat<top)]     # water surface
            col=mix(col,rgb('e8fff2'),gauss(lat-line,1.3)+.6*gauss(lat-top,1.0)*(top>line))
            glow=np.where(lat<line+1,255.,0.)
            # facets: one tone per facet, thin light edges
            lats=np.array([-BL,-36,0,36,BL]); r=np.clip(np.searchsorted(lats,lat)-1,0,3); c_=np.floor(u*16).astype(int)%16
            fu=(u*16)%1; fr=(lat-lats[r])/(lats[r+1]-lats[r])
            upper=(fu<fr).astype(int)
            shade=((c_*7+r*5+upper*3)%9-4)/4
            col=mix(col,rgb('ffffff'),np.clip(shade,0,1)*.16); col=mix(col,rgb('123f4c'),np.clip(-shade,0,1)*.13)
            edge=np.minimum(np.minimum(fu,1-fu)*w/16,abs(lat[...]-lats[np.argmin(abs(lat[...,None]-lats),-1)])*h/(2*BL))
            col=mix(col,rgb('e4fbf6'),.4*gauss(edge,1.3))
            for u0 in [.40,.90]:                              # reflections, front-left and back
                col=mix(col,rgb('ffffff'),.8*gauss(u-u0,.022)*gauss(lat-27,14))
                col=mix(col,rgb('ffffff'),.9*gauss(np.hypot((u-u0+.035)*w,(lat+2)*1.5),5))
            rng=np.random.default_rng(4)
            for i in range(46):
                a,b,rad=rng.random(),rng.uniform(-50,5),rng.choice([2,2.5,3,3,4,6])
                d=np.hypot(((u-a+.5)%1-.5)*w,(lat-b)*h/(2*BL))
                col=mix(col,rgb('d8fff0'),gauss(d-rad,.9)*.8+.15*(d<rad))
                col[np.hypot(((u-a+.5)%1-.5)*w+rad*.35,(lat-b)*h/(2*BL)+rad*.35)<rad*.3]=rgb('ffffff')
        elif key=='crown':
            # v: 1 = base (latitude 66), 0 = tip of a point (latitude 22); 8 points
            tri=1-abs((u*8)%1*2-1)               # 1 at a point
            edge=.5*(1-tri)                      # top edge in v
            col=bronze.copy()
            col=tone('a97c43','f2d38c','5c3a1d',np.cos(2*pi*(u*2-.3)))
            inner=(v>edge+.17)&(v<.80)
            col[inner]=tone('6c9486','b4d6bd','3b5a52',np.cos(2*pi*(u*2-.3)))[inner]
            col[(v>edge+.14)&(v<=edge+.17)]=rgb('553318'); col[(v>.80)&(v<.83)]=rgb('553318')
            col[(v<edge+.05)]=rgb('ffe6a6'); col[(v>.83)&(v<.87)]=rgb('ffe6a6'); col[v>.96]=rgb('6a4422')
            for i in range(8):
                gem((u-(i+.5)/8)*w,(v-.48)*h,6,13)
                dx=(u-i/8)*w; dy=(v-.69)*h; rivet(dx,dy,np.hypot(dx,dy),2.4)
        elif key=='cap':
            # v: 0 = stem top, 1 = lower rim
            col=bronze.copy()
            sel=(v>.36)&(v<.76); col[sel]=teal[sel]
            for a in [.34,.76]: col[abs(v-a)<.025]=rgb('553318')
            col[abs(v-.80)<.022]=rgb('ffe6a6'); col[abs(v-.30)<.022]=rgb('ffe6a6')
            for i in range(9):
                dx=(u-i/8)*w; dy=(v-.89)*h; rivet(dx,dy,np.hypot(dx,dy),2.6)
            for u0 in [0,.25,.5,.75,1]: col[(abs(u-u0)*w<3)&(v>.36)&(v<.76)]=rgb('b98d4f')
        elif key=='gold':
            col=tone('b2854a','f7da94','61401f',np.cos(2*pi*(u*2-.2))*(1-v*.3)+.35-v)
        elif key=='vial':
            # v: 0 = cork top, 1 = base
            glass=mix(rgb('d8f4ea'),rgb('9ad2c6'),u*0+v*.5)
            col=glass.copy()
            line=.52+.02*np.sin(u*4*pi)
            sel=v>line
            col[sel]=mix(rgb('8fe58c'),rgb('2f9d7f'),(v-.55)*2.6)[sel]
            glow=np.where(sel,110.,0.)
            col=mix(col,rgb('eafff0'),gauss(v-line,.012))
            for a,b,rad in [(.45,.62,3),(.58,.7,2),(.7,.58,2.5),(.2,.66,2)]:
                d=np.hypot((u-a)*w,(v-b)*h); col=mix(col,rgb('e8fff0'),gauss(d-rad,.8))
            col=mix(col,rgb('ffffff'),.85*(gauss(u-.36,.035)+gauss(u-.86,.025))*(v>.2))
            cork=tone('8a5a34','b98a58','533219',round_)
            col[v<.2]=cork[v<.2]; col[abs(v-.2)<.015]=rgb('43291a')
            sel=(v>.215)&(v<.29); col[sel]=mix(rgb('f2fffb'),rgb('9ccfc4'),u*0+(v-.215)*9)[sel]
            sel=v>.8; col[sel]=bronze[sel]; glow[sel|(v<.29)]=0
            col[abs(v-.8)<.012]=rgb('4f3017'); col[abs(v-.83)<.014]=rgb('ffe6a6')
        elif key=='leather':
            col=tone('754528','a8714a','45271a',round_)
        elif key=='dial':
            r=np.hypot(u-.5,v-.5)*2
            col=tone('a97c43','f2d38c','5c3a1d',np.cos((u+v)*4))
            col[r<.80]=rgb('553318'); col[r<.72]=mix(rgb('f6ead0'),rgb('cdbb98'),(u+v-.8))[r<.72]
        elif key=='crystal':
            f=np.floor(u*6).astype(int)
            base=np.array([rgb(c) for c in ['a8ece4','6fd0d2','d6fbf4','58b4c0','8ee2dc','c2f4ee']])
            col=mix(base[f%6],rgb('2b8190'),(v-.55)*.8)
            col=mix(col,rgb('f4ffff'),gauss(((u*6)%1-.05),.08)+gauss(v-.45,.04))
            glow=u*0+110
        im=Image.fromarray(np.uint8(np.clip(col,0,255)))
        if key=='dial':
            d=ImageDraw.Draw(im); c=w/2
            d.arc((24,24,w-24,h-24),-50,55,'#b8432f',7)
            for i in range(17):
                a=(.75+i*.09375)*pi
                d.line([(c+q*cos(a),c+q*sin(a)) for q in (29,37)],'#5b4128',2)
            d.line((c-13,c+11,c+24,c-20),'#3a241a',5); d.ellipse((c-7,c-7,c+7,c+7),'#6a4422')
        canvas.paste(Image.fromarray(np.pad(np.array(im),((8,8),(8,8),(0,0)),mode='edge')),(x-8,y-8))
        mask.paste(Image.fromarray(np.pad(np.uint8(glow),8,mode='edge')),(x-8,y-8))
    canvas.save(os.path.join(HERE,'medic_weapon-water.png'))
    mask.save(os.path.join(HERE,'medic_weapon-water_glow.png'))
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
BC, BR = 28.0, 7.2        # glass ball: centre along the axis, radius

def relic(lod):
    """local frame: s (z) along the staff, 0 = middle of the fist; -y = front; +x = bottle side"""
    m=Mesh(); low=lod==2
    def strip(a,b,ua,ub,ref,flat):
        """one band between two rows of points; its own vertices, so the edge to the next band stays hard"""
        m.grid([a,b],[ua,ub],HAND,ref,flat=flat)
    def tube(o,axis,rows,n,key,vs,flat=False,up=(0,-1,0),u0=0.):
        o=np.array(o,float); q=nrm(axis); a=nrm(np.array(up,float)-q*np.dot(up,q)); b=np.cross(q,a)
        # u = 0.5 is the side that "up" points to
        P=[[o+q*t+r*(a*cos(f)+b*sin(f)) for f in np.linspace(-pi,pi,n+1)] for t,r in rows]
        U=[[uv(key,i/n+u0,v) for i in range(n+1)] for v in vs]
        for j in range(len(rows)-1):
            t0,r0=rows[j]; t1,r1=rows[j+1]
            # reference point: on the axis, on the inner side of the band
            ref=o+q*((t0+t1)/2)
            if abs(t1-t0)<.5: ref=o+q*((t0+t1)/2 + (-1 if r1<r0 else 1)*2)
            strip(P[j],P[j+1],U[j],U[j+1],ref,flat)
    def disc(o,axis,r,h,n,key,side='gold',up=(0,0,1)):
        o=np.array(o,float); q=nrm(axis); a=nrm(np.array(up,float)-q*np.dot(up,q)); b=np.cross(q,a)
        ang=np.linspace(0,2*pi,n+1)
        ring=[o+q*h+r*(a*cos(t)-b*sin(t)) for t in ang]; base=[p-q*h for p in ring]
        strip(base,ring,[uv(side,i/n,1) for i in range(n+1)],[uv(side,i/n,0) for i in range(n+1)],o+q*h/2,True)
        strip([o+q*h]*(n+1),ring,[uv(key,.5,.5)]*(n+1),[uv(key,.5+.5*sin(t),.5-.5*cos(t)) for t in ang],o,True)
    def body(rows,n): tube((0,0,0),(0,0,1),rows,n,'body',[(S1-s)/(S1-S0) for s,r in rows])
    # foot crystal
    n=3 if low else 6
    tube((0,0,0),(0,0,1),[(-13,0),(-11.6,1.5),(-10.3,.9)],n,'crystal',[1,.45,0],True)
    if low:
        body([(-10.4,3.0),(-5.6,1.9),(10.3,2.7),(17,2.7),(21.8,4.4)],3)
    else:
        body([(-10.6,.9),(-10.1,3.2),(-9,3.2),(-7,2.0),(-6.6,2.5),(-5.6,2.5),(-5.3,1.85),(8.5,1.85),
              (8.8,2.9),(10.1,2.9),(10.4,2.4),(15.2,2.4),(15.5,2.9),(16.8,2.9),(17.2,2.4),(19,3.2),(20.4,4.5),(22.6,4.3)],7)
    # faceted glass ball
    def ring(lat,r,n): return [np.array((r*cos(lat)*sin(f),-r*cos(lat)*cos(f),BC+r*sin(lat))) for f in np.linspace(-pi,pi,n+1)]
    def buv(lat,n): return [uv('ball',i/n,.5-math.degrees(lat)/(2*BL)) for i in range(n+1)]
    n=6 if low else 16
    lats=[math.radians(a) for a in ([-34,34] if low else [-BL,-36,0,36,BL])]
    for a,b in zip(lats,lats[1:]): strip(ring(a,BR,n),ring(b,BR,n),buv(a,n),buv(b,n),(0,0,BC),not low)
    # crowns: lower and upper, 8 points
    for sign in (-1,1):
        if low:
            a,b=sign*math.radians(BL),sign*math.radians(34)
            strip(ring(a,BR,6),ring(b,BR,6),[uv('crown',i/6,1) for i in range(7)],[uv('crown',i/6,.25) for i in range(7)],(0,0,BC),False)
            continue
        base=ring(sign*math.radians(BL),BR*1.07,16); top=[]; tu=[]
        for i,f in enumerate(np.linspace(-pi,pi,17)):
            point=i%2==1
            lat=sign*math.radians(22 if point else 44); r=BR*(1.075 if point else 1.06)
            top.append(np.array((r*cos(lat)*sin(f),-r*cos(lat)*cos(f),BC+r*sin(lat)))); tu.append(uv('crown',i/16,0 if point else .5))
        strip(base,top,[uv('crown',i/16,1) for i in range(17)],tu,(0,0,BC),False)
    # cap and stem
    rows=[(34.2,4.2),(36.6,2.2),(39.2,.7)] if low else [(34.3,4.1),(35.5,3.5),(36.8,1.8),(37.3,1.0),(39.4,.85)]
    tube((0,0,0),(0,0,1),rows,4 if low else 10,'cap',[(rows[-1][0]-s)/(rows[-1][0]-rows[0][0]) for s,r in rows])
    # ring with a cross
    c=np.array((0,0,41.3))
    def circ(r,y,n,off=0): return [c+np.array((r*sin(t),y,-r*cos(t))) for t in np.linspace(off,off+2*pi,n+1)]
    n=6 if low else 10
    if low:
        for y in (-.5,.5): strip(circ(0,y,n),circ(2.4,y,n),[uv('gold',.3,.5)]*(n+1),[uv('gold',i/n,.2) for i in range(n+1)],c,True)
    else:
        sec=[circ(2.35,0,n),circ(1.95,-.65,n),circ(1.55,0,n),circ(1.95,.65,n),circ(2.35,0,n)]
        for j in range(4):
            a,b=sec[j],sec[j+1]
            for i in range(n):     # each face looks away from the middle of the tube
                t=(i+.5)*2*pi/n; strip(a[i:i+2],b[i:i+2],[uv('gold',i/n,j/4),uv('gold',(i+1)/n,j/4)],[uv('gold',i/n,(j+1)/4),uv('gold',(i+1)/n,(j+1)/4)],c+np.array((1.95*sin(t),0,-1.95*cos(t))),False)
        a_,b_=.55,1.65
        plus=[(-a_,b_),(a_,b_),(a_,a_),(b_,a_),(b_,-a_),(a_,-a_),(a_,-b_),(-a_,-b_),(-a_,-a_),(-b_,-a_),(-b_,a_),(-a_,a_)]
        for y in (-.45,.45):
            P=[c+np.array((x,y,z)) for x,z in plus]
            ids=[m.vert(p,HAND(p),'+plus%d'%int(y>0)) for p in P]
            faces=[(0,1,2),(0,2,11),(11,2,5),(11,5,8),(8,5,6),(8,6,7),(2,3,4),(2,4,5),(10,11,8),(10,8,9)]
            for f in faces:
                A,B,C=(np.array(m.v[ids[i]]) for i in f)
                if np.cross(B-A,C-A)[1]*y<0: f=f[::-1]
                m.tri([ids[i] for i in f],[uv('gold',.2+plus[i][0]*.08,.4-plus[i][1]*.15) for i in f],True)
        for i in range(12):
            (x0,z0),(x1,z1)=plus[i],plus[(i+1)%12]
            strip([c+(x0,-.45,z0),c+(x1,-.45,z1)],[c+(x0,.45,z0),c+(x1,.45,z1)],[uv('gold',.6,.3),uv('gold',.8,.3)],[uv('gold',.6,.8),uv('gold',.8,.8)],
                  c+np.array(((x0+x1)/2-(z1-z0)*.2/max(abs(z1-z0),.1)*(1 if z1!=z0 else 0),0,(z0+z1)/2+(x1-x0)*.2/max(abs(x1-x0),.1)*(-1 if x1!=x0 else 0))),True)
    # two corked vials at the top sides
    el=math.radians(53)
    for sx in (-1,1):
        rows=[(6.6,1.5),(12.9,1.35),(12.9,0)] if low else [(6.6,2.0),(8.3,1.8),(8.5,1.4),(11.2,1.4),(11.3,1.2),(13,1.1),(13,0)]
        vs=[1,0,0] if low else [1,.82,.78,.27,.2,.03,0]
        tube((0,0,BC),(sx*cos(el),0,sin(el)),rows,3 if low else 5,'vial',vs)
    if not low:
        # gauge on the front
        disc((0,-1.7,12.9),(0,-1,0),2.25,1.5,9,'dial')
        # little bottle and its strap
        tube((4.3,0,0),(0,0,1),[(10.6,0),(10.6,1.35),(15,1.35),(15.9,.75),(16.5,.9),(17.7,.85),(17.7,0)],6,'vial',[1,.97,.45,.29,.2,.03,0])
        tube((4.3,0,0),(0,0,1),[(12.2,1.55),(13.6,1.55)],6,'gold',[1,0])
        tube((0,0,12.9),(1,0,0),[(2.1,.7),(3.0,.7)],4,'leather',[1,0],True)
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../../../game/characters/medic/gear/medic_female_weapon_g1.fbx")); LIMIT = {"weapon_g1": (900, 120)}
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
    mat = bpy.data.materials.new("M_medic_weapon_water"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-water.png")); e.image = bpy.data.images.load(os.path.join(HERE, "medic_weapon-water_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for piece, fn in {"weapon_g1": relic}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"medic_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob); n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD", "| from fist %.1f to %.1f | height z %.1f to %.1f" % ((lambda q: (min(q), max(q)))([sum((a - b)*c for a, b, c in zip(v.co, G, D)) for v in ob.data.vertices]) + (min(z), max(z))))
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapon-water.blend"), compress=True); print("SAVED")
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
n="medic_female_weapon_g1_hq"
shot(300,15,62,[n])
shot(270,15,62,[n],-90)
shot(300,15,62,[n],180)
shot(360,15,62,[n],-35,28)
shot(640,31,29,[n],-20,35)
shot(260,15,62,[n+"_lod2"])
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")


