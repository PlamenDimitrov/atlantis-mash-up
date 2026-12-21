"""Rifle idle arm pose (plain python + numpy), for AN_Rifle_ShoulderIdle (the old clip is AN_Rifle_ShoulderIdle_Old).

Inputs next to the script: full.json (ref pose and clip poses of the arm and spine bones, read in the editor with
unreal.AnimPoseExtensions, WORLD and LOCAL), base.json (arm rotations of the old clip), rifle_pts.npy and body_pts.npy
(gun and armor/head/pants vertices of the FBXs, Blender metres). Always take bone positions from AnimPoseExtensions:
chaining bones by hand misses spine_04 and spine_05 and puts every hand about 25 cm off.
The gun pose (grip point, muzzle yaw/pitch) is chosen so that no gun vertex is inside the body. The result (printed
rotations) goes into the eight arm tracks with controller.set_bone_track_keys. Walk and jog still use the Mannequin clips.
"""
import json, numpy as np
D=json.load(open("full.json")); BASE=json.load(open("base.json"))["idle"]["pose0"]
F=np.diag([1,-1,1.])
def qmul(a,b):
    x1,y1,z1,w1=a;x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2])
def mat(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def quat(m):
    i=np.argmax([np.trace(m),*np.diag(m)])
    if i==0:
        s=np.sqrt(np.trace(m)+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i-=1;j,k=(i+1)%3,(i+2)%3;s=np.sqrt(m[i,i]-m[j,j]-m[k,k]+1)*2;q=[0,0,0,0]
        q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s
    q=np.array(q);return q/np.linalg.norm(q)
def rv(r):
    a=np.linalg.norm(r)
    if a<1e-9: return np.eye(3)
    x,y,z=r/a;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def basis(d,u):
    d=d/np.linalg.norm(d);u=u-d*(u@d);u/=np.linalg.norm(u);return np.array([d,u,np.cross(d,u)]).T
def bone(set_,b): p,q=D[set_][b];return np.array(p),mat(q)
ARM={s:[f"clavicle_{s}",f"upperarm_{s}",f"lowerarm_{s}",f"hand_{s}"] for s in "lr"}
def solve(clip,side,target,elbow,Rhand,iters=60):
    """Arm rotations that put the wrist on target (elbow as a soft wish); returns local quats, error, wrist bend."""
    names=ARM[side]; t=[np.array(D[clip+"_local"][b][0]) for b in names]; base=[mat(BASE[b][1]) for b in names]
    sp,sR=bone(clip,"spine_05")
    def fk(th):
        p,R=sp,sR;pos=[]
        for i in range(3):
            p=p+R@t[i];R=R@base[i]@rv(th[3*i:3*i+3]);pos.append((p,R))
        pos.append((p+R@t[3],None));return pos
    def res(th):
        pos=fk(th);return np.concatenate([pos[3][0]-target,0.12*(pos[2][0]-elbow),2.0*th])
    th=np.zeros(9)
    for _ in range(iters):
        r=res(th);J=np.array([(res(th+e)-r)/1e-4 for e in np.eye(9)*1e-4]).T
        st=np.linalg.solve(J.T@J+1e-2*np.eye(9),-J.T@r);th+=st
        if np.linalg.norm(st)<1e-5:break
    pos=fk(th)
    q=[quat(base[i]@rv(th[3*i:3*i+3])) for i in range(3)]
    low=pos[2][1]
    q.append(quat(low.T@Rhand))
    s=1 if side=="l" else -1
    bend=np.degrees(np.arccos(np.clip((s*low[:,0])@(s*Rhand[:,0]),-1,1)))
    return dict(zip(names,q)),np.linalg.norm(pos[3][0]-target),bend,pos
# ---- meshes
ref_hr=bone("ref","hand_r")[0]
hand_B=np.array([-0.439,-0.122,1.011]); shift=ref_hr-F@hand_B*100
P=np.load("C:/Users/baish/AppData/Local/Temp/rifle_pts.npy"); REL=(P-hand_B)@F*100      # gun, from the wrist, rest axes
def body(clip):
    B=np.load("C:/Users/baish/AppData/Local/Temp/body_pts.npy")
    B=B[~((np.abs(B[:,0])>0.26)&(B[:,2]>1.05))]                                      # arms and shoulder pads move
    out=[]
    for name,m in (("head",B[:,2]>1.52),("spine_05",(B[:,2]<=1.52)&(B[:,2]>1.2)),("spine_02",(B[:,2]<=1.2)&(B[:,2]>0.7))):
        p=B[m]@F*100+shift; rp,rR=bone("ref",name); ip,iR=bone(clip,name)
        out.append(ip+(p-rp)@(iR@rR.T).T)
    return np.vstack(out)
CELL=3.0
def front_map(pts):
    m=np.full((60,100),-1e9)
    ix=np.clip(((pts[:,0]+90)/CELL).astype(int),0,59);iz=np.clip((pts[:,2]/CELL).astype(int),0,99)
    np.maximum.at(m,(ix,iz),pts[:,1]);return m
def inside(m,pts,margin):
    ix=np.clip(((pts[:,0]+90)/CELL).astype(int),0,59);iz=np.clip((pts[:,2]/CELL).astype(int),0,99)
    depth=m[ix,iz]+margin-pts[:,1]
    return int((depth>0).sum()),float(max(0,depth.max()))

Rr=bone("ref","hand_r")[1]
D_rest=F@np.array([-0.61,-0.7832624,-0.12]);U_rest=F@np.array([0.3043,-0.893,0.3316])
g_rest=F@np.array([-0.0189,-0.0383,-0.0605])*100
x,y,z,yaw,pitch,roll,s=-9,41,118,58,16,20,28
a,p=np.radians(yaw),np.radians(pitch)
d=np.array([np.sin(a)*np.cos(p),np.cos(a)*np.cos(p),np.sin(p)]);up=rv(d*np.radians(roll))@np.array([0,0,1.]);G=np.array([x,y,z],float)
Rrel=basis(d,up)@basis(D_rest,U_rest).T;wr=G-Rrel@g_rest
u=up-d*(up@d);u/=np.linalg.norm(u);f=np.cross(u,d);f/=np.linalg.norm(f)
Rl=np.column_stack([f,-u,np.cross(f,-u)]);wl=G+d*s-0.3*u-5*f-1.5*u+6*u   # raised 6 cm to touch the gun
qr,er,br,pr=min((o for o in (solve("rifle","r",wr,np.array(e,float),Rrel@Rr) for e in ((-34,14,z-6),(-28,0,z-22),(-40,22,z+2),(-22,20,z-24))) if o[1]<1),key=lambda o:o[2])
ql,el,bl,pl=solve("rifle","l",wl,np.array([30.,28.,z-8.]),Rl)
print("err",round(er,2),round(el,2),"bend",round(br),round(bl),"overlap",inside(front_map(body("rifle")),wr+REL@Rrel.T,1.0))
print("want",wr.round(1),wl.round(1))
Q={k:v.tolist() for k,v in {**qr,**ql}.items()}

print({k:v.tolist() for k,v in {**qr,**ql}.items()})
