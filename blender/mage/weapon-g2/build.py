"""Styx Staff, grade 2 weapon of the Mage. blender -b --factory-startup --python build.py"""
import os, sys, math, subprocess
import numpy as np
from math import sin, cos, pi
HERE=os.path.dirname(os.path.abspath(__file__))
ISL=dict(shaft=(8,8,72,496),snake=(96,8,64,496),eye=(176,8,216,120),frame=(176,144,152,264),head=(344,144,160,136),
         edge=(176,424,152,24),jaw=(344,296,72,72),foot=(432,296,72,112))
# local frame, cm: z along the staff, 0 = middle of the fist; -y = front
S0,S1=-51.,42.            # shaft strip
EZ=56.                    # height of the eye
FX,FT,FB=19.6,73.4,40.2   # frame island: half width, top, bottom
EA,EB=11.4,6.2            # eye island: half width, half height
def lens(a,b,n): return [(a*cos(t),b*(1-cos(t)**2)*(1 if sin(t)>=0 else -1)) for t in np.arange(n)*2*pi/n]
def outline(low=False):
    """gear frame seen from the front: (x, z from the eye's centre, half thickness); starts at the right point, counter-clockwise"""
    P=lambda a,r,t=1.5:(r*cos(math.radians(a)),r*sin(math.radians(a)),t)
    if low: q=[(19,0,0),P(45,11,0),(0,17,0),P(135,11,0),(-19,0,0),P(225,10.4,0),(0,-15.5,0),P(315,10.4,0)]; return q
    up=[P(11,12.6),P(27,10.4),P(29,12.7),P(40,12.7),P(43,10.2),P(52,10.2),P(54,12.6),P(65,12.6),P(68,10.2),P(79,10.2)]
    dn=[P(-11,12.6),P(-33,10.2),P(-36,12.2),P(-52,12.2),P(-55,10),P(-79,10)]
    mir=lambda L:[(-x,z,t) for x,z,t in L][::-1]
    return [(19,0,0)]+up+[(0,17,0)]+mir(up)+[(-19,0,0)]+mir(dn)[::-1][::-1]+[(0,-15.5,0)]+dn[::-1]
def paint():
    from PIL import Image
    canvas=Image.new('RGB',(512,512),'#3a302a'); mask=Image.new('L',(512,512))
    def rgb(h):return np.array(list(bytes.fromhex(h)),float)
    def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
    def g(t,s):return np.exp(-(t/s)**2)
    INK=rgb('1c1511')
    for key,(x,y,w,h) in ISL.items():
        v,u=np.mgrid[0:h,0:w]/np.array([h-1,w-1])[:,None,None]
        glow=u*0
        def tone(base,light,dark,t): return mix(mix(rgb(base),rgb(light),(t-.1)*1.3),rgb(dark),(-t-.1)*1.3)
        r_=np.cos(4*pi*(u-.44))*.8+.35*np.cos(2*pi*(u-.44))
        bronze=tone('a57646','e6bb80','57391f',r_); dark=tone('352b24','645548','1d1613',r_)
        if key=='shaft':
            s=S1+(S0-S1)*v; col=dark.copy()
            p=(s/8.2-u)%1; d=np.minimum(p,1-p)*8.2                       # thin spiral, stands on a dark line
            sp=(s>-41)&(s<37.5)
            c=mix(col,INK,.85*g(d,.75)); c=mix(c,bronze*1.05,(d<.38)*1.); c=mix(c,rgb('f0c98e'),.6*g(p*8.2-.12,.14)); col[sp]=c[sp]
            for a,b in ((-51,-41.4),(12,14.2),(27.3,29.3),(37.8,42)): q=(s>=a)&(s<=b); col[q]=bronze[q]
            for u0 in (.0,.5,1.):                                        # little shield on the foot collar
                q=abs(u-u0)*11/1.5+abs(s+44.7)/1.7; col=mix(col,rgb('4a2f19'),(q<1)*.85); col=mix(col,rgb('f0c98e'),.8*g(q-.9,.1)); col=mix(col,rgb('c99a62'),.9*(q<.45))
            for a in (-49.9,-47.6,-46.9,-42.6,-41.4,12,14.2,27.3,29.3,37.8,40.1): col=mix(col,INK,.9*g(s-a,.17))
            for a in (-49.4,-48,-42.1,-41.8,12.5,13.7,27.8,28.8,38.3,39.6): col=mix(col,rgb('f3cf97'),.75*g(s-a,.16))
            col=mix(col,INK,.45*np.clip((s-9.5)/2.5,0,1)*(s<12)+.4*np.clip((-38.5-s)/3,0,1)*(s>-41.4))
        elif key in('snake','head'):
            # u: .5 = back, 0 and 1 = belly. v: snake 0 = tail, 1 = neck; head 0 = neck, 1 = nose
            d=abs(u-.5)*2; hd=key=='head'
            back=mix(rgb('5d4c3c'),rgb('2a221c'),d*1.4); back=mix(back,rgb('87694a'),.6*g(d,.17))
            n=74 if not hd else 9; m=7; row=v*n; i=np.floor(row); fy=row-i; fx=(u*m+.5*(i%2))%1-.5
            q=np.hypot(fx*1.5,(fy-.1)*.95); sc=mix(back,INK,.75*g(q-.76,.13)); sc=mix(sc,rgb('b08a60'),.3*g(q-.35,.2)*(1-d))
            t=(v*(80 if not hd else 9))%1
            belly=mix(rgb('d0a468'),rgb('7d5a34'),(1-d)*2.8-.1); belly=mix(belly,rgb('4a3018'),.8*(g(t,.12)+g(t-1,.12)))
            E=.62 if not hd else .72; col=sc; q=d>E
            col[q]=belly[q]; col=mix(col,INK,.9*g(d-E,.035))
            if hd:
                plain=mix(rgb('8a6c4d'),rgb('3a2d24'),d*1.35); plain=mix(plain,rgb('c79f6e'),.7*g(d,.12))
                plain=mix(plain,INK,.7*g(abs(d-.24)-.05*np.sin(v*6),.02)*(v<.62))
                col=mix(col,plain,np.clip((v-.16)*7,0,1)*(d<E-.03))
                mo=(v>.36)&(d>.56); inside=mix(rgb('5a2a22'),rgb('24100d'),(d-.56)*3); col[mo]=inside[mo]
                saw=abs((v*11)%1-.5)*2; fang=(abs(v-.86)<.035)|(abs(v-.79)<.03)
                teeth=(v>.40)&(d>.57)&(d<.57+.11*(1-saw)+.12*fang); col[teeth]=rgb('efe2bd')
                col=mix(col,INK,.95*g(d-.545,.018)*(v>.34)); col=mix(col,rgb('c79a66'),.75*g(d-.50,.025)*(v>.34))
                for sg in (-1,1):
                    dx=(u-.5-sg*.17)*w; dy=(v-.50)*h; q=np.hypot(dx/9,dy/12)
                    col[q<1.45]=INK; col=mix(col,rgb('d9ab70'),.9*g(q-1.55,.12)); e=q<1; col[e]=mix(rgb('d8ffe6'),rgb('4fd493'),q*1.1)[e]; glow[e]=255
                    col[(abs(dx)<1.4)&(abs(dy)<7)]=rgb('123527'); glow[(abs(dx)<1.4)&(abs(dy)<7)]=0
                    col[np.hypot((u-.5-sg*.06)*w,(v-.9)*h)<2.4]=INK
        elif key=='jaw':      # left half: inside of the lower jaw, right half: outside. v 0 = throat, 1 = tip
            a=u*2; e=np.where(a<1,1-abs(a-.5)*2,1.); col=mix(rgb('7a3a2c'),rgb('24100d'),1-v)
            lim=v                                                      # the triangle narrows with v
            q=(1-lim)-abs(a-.5)*2; saw=abs((v*7)%1-.5)*2
            col[q<.10+.26*(1-saw)]=rgb('efe2bd'); col[q<.07]=rgb('8f6b45')
            out=mix(rgb('8a6c4d'),rgb('33281f'),(u-.5)*2); out=mix(out,rgb('c79a66'),.8*g(u-.55,.03)); out=mix(out,INK,.5*g((v*6)%1,.12))
            col[u>.5]=out[u>.5]
        elif key=='eye':
            X=(u-.5)*2*EA; Z=(.5-v)*2*EB; r=np.hypot(X,Z); a=np.arctan2(Z,X)
            rim=5.7*(1-(X/10.8)**2)-abs(Z)                             # distance to the lid
            col=mix(rgb('b4f0cd'),rgb('5fbd92'),(abs(X)-4.5)/6); col=mix(col,rgb('2f8462'),.8*g(np.maximum(rim,0),1.3))
            for k,w0,c in ((23,.28,'d9ffe6'),(37,.18,'47ad83')):
                f=np.sin(a*k+1.3*np.sin(a*7+k)); 
                if k==23: ir=mix(rgb('86e4b4'),rgb('3fa87d'),(r-1)/4.6)
                ir=mix(ir,rgb(c),.75*np.clip((f-.25)*1.6,0,1)*g(r-(3.0 if k==23 else 3.9),1.35))
            col=np.where((r<4.9)[...,None],ir,col); col=mix(col,rgb('1f6148'),.95*g(r-4.9,.27)); col=mix(col,rgb('c8ffde'),.5*g(r-4.4,.2))
            pu=(X/(1.15*np.sqrt(np.clip(1-(Z/4.1)**2,.0001,1))**1.5)); q=(abs(pu)<1)&(abs(Z)<4.1)
            hal=g(X,1.5)*g(Z,3.4); col=mix(col,rgb('d6ffe2'),.55*hal); 
            q2=(abs(X)<1.15*np.clip(1-(Z/4.35)**2,0,1)**.8+.2)&(abs(Z)<4.5); e=1.15*np.clip(1-(Z/4.35)**2,0,1)**.8-abs(X)-np.clip(abs(Z)-4.2,0,1)*3; col=mix(col,rgb('1f6148'),(e+.32)*6); col=mix(col,rgb('0c2a20'),(e+.02)*6)
            col=mix(col,rgb('ffffff'),.95*g(np.hypot((X+2.3)*.9,Z-2.2),.85)); col=mix(col,rgb('ffffff'),.6*g(np.hypot(X-2.4,Z+2.2),.45))
            glow=np.where(q2,0,np.where(r<4.9,255.,190.))*np.clip(rim/1.0+.1,0,1)
        elif key=='frame':
            X=u*FX; Z=FT-v*(FT-FB)-EZ; O=np.array(outline())[:,:2]; dist=X*0+99
            for A,B in zip(O,np.roll(O,-1,0)):
                e=B-A; t=np.clip(((X-A[0])*e[0]+(Z-A[1])*e[1])/(e@e),0,1); dist=np.minimum(dist,np.hypot(X-A[0]-t*e[0],Z-A[1]-t*e[1]))
            up=np.clip((Z+12)/26,0,1); r=np.hypot(X,Z)
            br=mix(rgb('7b522d'),rgb('c9965d'),up); dk=mix(rgb('2a211b'),rgb('5a4a3d'),up+.15*np.sin(np.arctan2(Z,X)*6))
            lid=7.3*(1-(X/12.3)**2)-abs(Z); inn=5.7*(1-(X/10.8)**2)-abs(Z)
            col=br.copy()
            ring=(r<9.7)&(lid<0); col[ring]=dk[ring]                   # dark ring between the lid and the bronze teeth
            for k in range(-2,3):                                      # joints of the ring
                a0=math.radians(90-k*19 if k>=0 else -90-k*19-19); col=mix(col,INK,.8*g((np.arctan2(Z,X)-a0)*r,.16)*ring)
            col=mix(col,INK,.9*g(r-9.7,.2)*(lid<0)*(r<12)); col=mix(col,rgb('f0c78c'),.55*g(r-10.05,.2)*(lid<0))
            col=mix(col,rgb('f3cf97'),.75*g(dist-.35,.24)); col=mix(col,INK,.5*g(dist,.12))
            for sx,sz,L in ((0,1,17),(0,-1,15.5),(1,0,19)):            # points: ridge, one lit and one dark side
                along=X*sx+Z*sz; off=(X if sz else Z); q=(along>8.2)&(abs(off)<(L-along)*(.36 if L<19 else .4)+.05)
                c=mix(rgb('c99a62'),rgb('8a5d34'),abs(off)*.9+.2*(along<10)) if sz else np.where((off>0)[...,None],rgb('d3a56a'),rgb('75502d'))
                q&=lid<0; col[q]=c[q]; col=mix(col,rgb('ffe3b0'),.8*g(off,.17)*q); lim=(L-along)*(.36 if L<19 else .4)
                col=mix(col,INK,.75*g(abs(off)-lim,.16)*(along>8.2)*(lid<0)*(along<L*.72))
            q=lid>=0; c=mix(rgb('dcac70'),rgb('7b522d'),.75-lid*.45+(Z<0)*.25); col[q]=c[q]
            col=mix(col,INK,.9*g(lid,.17)); col=mix(col,rgb('ffe3b0'),.8*g(inn+.35,.22)); col=mix(col,rgb('2a1c12'),(inn+.12)*5)
            for a in (35,60,-44):
                q=np.hypot(X-11.2*cos(math.radians(a)),Z-11.2*sin(math.radians(a)))
                col[q<.62]=rgb('3c2614'); col[q<.45]=rgb('e0b47c')
        elif key in('edge','foot'):
            col=mix(rgb('dcae74'),rgb('75502d'),abs(v-.45)*1.7) if key=='edge' else mix(bronze,rgb('57391f'),v*.3)
            if key=='edge': col=mix(col,rgb('ffe3b0'),.6*g(v-.4,.1)); col=mix(col,INK,.45*(g(v,.1)+g(v-1,.1)))
        im=np.uint8(np.clip(col,0,255))
        canvas.paste(Image.fromarray(np.pad(im,((8,8),(8,8),(0,0)),mode='edge')),(x-8,y-8))
        mask.paste(Image.fromarray(np.pad(np.uint8(glow),8,mode='edge')),(x-8,y-8))
    canvas.save(os.path.join(HERE,'mage_weapon-g2.png')); mask.save(os.path.join(HERE,'mage_weapon-g2_glow.png'))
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

# grip of the grade 1 staff (staff-water/build.py): middle of the fist and direction, cm
G, D = np.array([-41.98, -18.95, 97.7]), nrm((.3924, -.5409, .7439)); E2 = nrm(np.array([0, 1, 0]) - D*D[1]); E1 = np.cross(E2, D)
def place(m): m.v = [tuple(G + E1*p[0] + E2*p[1] + D*p[2]) for p in m.v]; return m
HAND = lambda p: {"hand_r": 1.0}

def staff(lod):
    m=Mesh(); low=lod==2
    def strip(a,b,ua,ub,ref,flat=False,grp=None): m.grid([a,b],[ua,ub],HAND,ref,grp,flat)
    def face(P,U,out,grp,flat):
        P=[np.array(p,float) for p in P]
        if np.cross(P[1]-P[0],P[2]-P[0]).dot(out)<0: P,U=P[::-1],U[::-1]
        m.tri([m.vert(p,HAND(p),grp) for p in P],U,flat)
    def lathe(rows,n,key,lo,hi):
        P=[[np.array((r*sin(f),-r*cos(f),s)) for f in np.linspace(-pi,pi,n+1)] for s,r in rows]; T=[[uv(key,i/n,(hi-s)/(hi-lo)) for i in range(n+1)] for s,r in rows]
        for j in range(len(rows)-1):
            (s0,r0),(s1,r1)=rows[j],rows[j+1]; c=(s0+s1)/2
            if abs(s1-s0)<.05: c+=2 if r1>r0 else -2
            strip(P[j],P[j+1],T[j],T[j+1],(0,0,c))
    # shaft, collars and foot
    if low: lathe([(-60,0),(-53,3.6),(-41.5,2),(43,1.9)],3,'shaft',S0,S1)
    else:
        lathe([(-51,1.5),(-49.6,3.2),(-47.8,3.2),(-46.9,2.1),(-42.6,2.5),(-41.6,2.9),(-41.2,1.75),(12,1.75),(12.3,2.5),(14,2.5),(14.4,1.7),(37.8,1.7),(38.2,2.8),(39.8,2.8),(42.5,2.2)],6,'shaft',S0,S1)
        for s in (-1,1):
            C=[np.array(p,float) for p in ((.9*s,0,-50.3),(4.0*s,0,-53.6),(1.9*s,0,-57.2),(0,0,-60))]; R=[1.0,1.15,1.25,0]; rows=[]
            for i,p in enumerate(C):
                q=nrm(C[min(i+1,3)]-C[max(i-1,0)]); a=np.array((0,1.,0)); b=np.cross(q,a); b*=np.sign(b[0]*s) or 1
                rows.append([p+R[i]*(b*cos(f)*.9+a*sin(f)*1.5) for f in np.linspace(0,2*pi,4)])
            for i in range(3): strip(rows[i],rows[i+1],*[[uv('foot',k/3,j/3) for k in range(4)] for j in (i,i+1)],(C[i]+C[i+1])/2,True)
    # eye and gear frame: front and back are the same
    O=outline(low); n=6 if low else 12; A=lens(10.8,5.7,n); B=lens(12.3,7.3,n); z0=np.array((0,0,EZ))
    fuv=lambda x,z: uv('frame',abs(x)/FX,(FT-EZ-z)/(FT-FB)); euv=lambda x,z: uv('eye',.5+x/EA/2,.5-z/EB/2)
    for sd in (-1,1):
        out=np.array((0,sd,0)); pt=lambda p,y: np.array((p[0],sd*y,EZ+p[1]))
        E=lens(10.9,5.8,n); M=[(x*.55,z*.62) for x,z in E]
        for i in range(n):
            j=(i+1)%n; g='+eye%d'%sd
            if low: face([(0,sd*6.4,EZ),pt(B[i],2.6),pt(B[j],2.6)],[euv(0,0),euv(*A[i]),euv(*A[j])],out,g,False); continue
            face([(0,sd*6.7,EZ),pt(M[i],5.6),pt(M[j],5.6)],[euv(0,0),euv(*M[i]),euv(*M[j])],out,g,False)
            for t in ((0,1,2),(0,2,3)):
                Q=[(M[i],5.6),(E[i],2.9),(E[j],2.9),(M[j],5.6)]; face([pt(*Q[k]) for k in t],[euv(*Q[k][0]) for k in t],out,g,False)
                Q=[(A[i],3.5),(B[i],2.6),(B[j],2.6),(A[j],3.5)]; face([pt(*Q[k]) for k in t],[fuv(*Q[k][0]) for k in t],out,'+lid%d'%sd,False)
        # plate between the lid and the toothed outline: walk round both loops by angle
        an=lambda p,i,N: 2*pi if i==N else math.atan2(p[1],p[0])%(2*pi)
        i=j=0; N=len(O)
        while i<n or j<N:
            b,o=B[i%n],O[j%N]
            if j==N or (i<n and an(B[(i+1)%n],i+1,n)<an(O[(j+1)%N],j+1,N)): c=B[(i+1)%n]; cp=pt(c,2.6); i+=1
            else: c=O[(j+1)%N]; cp=pt(c,c[2]); j+=1
            face([pt(b,2.6),pt(o,o[2]),cp],[fuv(b[0],b[1]),fuv(o[0],o[1]),fuv(c[0],c[1])],out,'#plate%d'%sd,True)
    if not low:
        for k,(p,q) in enumerate(zip(O,O[1:]+O[:1])):
            e=np.array((q[1]-p[1],0,-(q[0]-p[0])))
            P=[(p[0],-p[2],EZ+p[1]),(q[0],-q[2],EZ+q[1]),(q[0],q[2],EZ+q[1]),(p[0],p[2],EZ+p[1])]; U=[uv('edge',a,.45+b) for a,b in ((.1,-p[2]/3.2),(.9,-q[2]/3.2),(.9,q[2]/3.2),(.1,p[2]/3.2))]
            for t in ((0,1,2),(0,2,3)): face([P[a] for a in t],[U[a] for a in t],e,'#edge%d'%k,True)
    # snakes: (azimuth in degrees, distance from the axis, z, radius of the body)
    az=[-540,-450,-360,-270,-180,-90]
    way=[(a,np.interp(a,az,[2.5,3.0,3.9,3.7,5.7,3.7]),np.interp(a,az,[15.6,17.4,20.4,24.4,29,34.6]),np.interp(a,az,[.4,.8,1.05,1.2,1.4,1.55])) for a in np.linspace(-540,-90,9)]
    way+=[(-32,8.6,38.4,1.6),(-8,15,42.6,1.65),(0,18.5,48.3,1.65),(0,15.6,54.6,1.6),(0,15.9,60,1.55),(0,18,65,1.5),(0,16.6,70.2,1.45),(0,13.4,72.3,1.4)]
    if low: way=[(-90,3.4,35,1.7),(-8,17.5,45,1.9),(0,15.6,56,1.8),(0,18,66,1.8),(0,12.4,72.2,2.3)]
    for turn in (0,180):
        P=[np.array((r*cos(math.radians(a+turn)),r*sin(math.radians(a+turn)),s)) for a,r,s,_ in way]; rad=[w[3] for w in way]
        ox=np.array((cos(math.radians(turn)),sin(math.radians(turn)),0)); oy=np.array((-ox[1],ox[0],0)); z=np.array((0,0,1.))
        tip=[ox*r+z*s for r,s in ([(5.6,71.6)] if low else [(11.4,72.7),(9.2,72.7),(6.6,72.0)])]
        L=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(P,P[1:])]); k0=.45 if low else 0
        n_=3 if low else 5; C=P+tip; rows=[]
        for i,p in enumerate(C):
            q=nrm(C[min(i+1,len(C)-1)]-C[max(i-1,0)])
            cen=ox*10+z*64 if p[2]>53 else z*lerp(p[2],EZ,sst(35,44,p[2])); up=p-cen; up=nrm(up-q*up.dot(q)); b=np.cross(q,up)
            j=i-len(P); hw,hh=(rad[i],rad[i]) if j<0 else ((0,0) if low else [(2.6,1.7),(2.75,1.7),(1.6,1.0)][j]); dn=1 if j<0 else .55
            rows.append([p+up*hh*cos(f)*(1 if cos(f)>0 else dn)+b*hw*sin(f) for f in np.linspace(-pi,pi,n_+1)])
        hl=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(C[len(P)-1:],C[len(P):])]); g='+snake%d'%turn
        for i in range(len(C)-1):
            if i<len(P)-1: key,v0,v1='snake',lerp(k0,1,L[i]/L[-1]),lerp(k0,1,L[i+1]/L[-1])
            else: h=i-len(P)+1; key,v0,v1='head',hl[h]/hl[-1]*.93,hl[h+1]/hl[-1]*.93
            strip(rows[i],rows[i+1],*[[uv(key,a/n_,v) for a in range(n_+1)] for v in (v0,v1)],(C[i]+C[i+1])/2,False,g)
        if not low:
            strip([C[-1]-ox*.9-z*.1]*(n_+1),rows[-1],[uv('head',a/n_,1) for a in range(n_+1)],[uv('head',a/n_,.93) for a in range(n_+1)],C[-2],False,g)
            strip([C[0]-nrm(C[1]-C[0])*1.5]*(n_+1),rows[0],[uv('snake',a/n_,0) for a in range(n_+1)],[uv('snake',a/n_,0) for a in range(n_+1)],C[1],False,g)
            # lower jaw of the open mouth
            J=[ox*12.9+z*72.1-oy*1.7,ox*12.9+z*72.1+oy*1.7,ox*7.5+z*68.7,ox*13.6+z*70.7]
            face([J[0],J[1],J[2]],[uv('jaw',.0,0),uv('jaw',.5,0),uv('jaw',.25,1)],z-ox*.5,'#jt',True)
            for a,s in ((0,-1),(1,1)): face([J[a],J[2],J[3]],[uv('jaw',.56,0),uv('jaw',.56,1),uv('jaw',.97,0)],oy*s-z*.5,'#js%d'%a,True)
    return place(m)

REF = os.path.normpath(os.path.join(HERE, "../staff-water/mage_female_weapon_g1_hq.fbx")); LIMIT = {"weapon_g2": (900, 120)}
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
    mat = bpy.data.materials.new("M_mage_weapon_g2"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g2.png")); e.image = bpy.data.images.load(os.path.join(HERE, "mage_weapon-g2_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for piece, fn in {"weapon_g2": staff}.items():
        for lod in (0, 2):
            ob = make(fn(lod), f"mage_female_{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob); n = len(ob.data.polygons); mx = LIMIT[piece][lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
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
before=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE,"../g1/mage_female_gloves_g1_hq.fbx"))
glove=[o for o in bpy.data.objects if o not in before and o.type=="MESH"]
gm=bpy.data.materials.new("glove"); gm.use_nodes=True; tx=gm.node_tree.nodes.new("ShaderNodeTexImage"); tx.image=bpy.data.images.load(os.path.join(HERE,"../g1/mage_g1.png"))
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
n="mage_female_weapon_g2_hq"
mid=7.4
out=[shot(290,mid,142,n), shot(170,mid,142,n,-90), shot(290,mid,142,n,180), shot(290,mid,142,n,-35,28), shot(730,55,51,n), shot(400,56,51,n,-65,25),
     np.concatenate([shot(420,2,42,n,0,0,540,True), shot(420,25,75,n,0,0,360,True,True)],0), shot(290,mid,142,n+"_lod2")]
S = np.concatenate(out, 1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
