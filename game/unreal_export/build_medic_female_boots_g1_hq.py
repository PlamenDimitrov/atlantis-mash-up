"""Build the Medic greave pair in Blender. Run in background with -- medic."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).parent))
from build_medic_female_boots_g0_hq import run, V


def greave(boot, ankle, knee):
    """Two curved shells form a raised bronze rim around the inset metal."""
    angles=(-73,-59,-31,0,31,59,73)
    steps=(0,.085,.23,.46,.69,.88,1)

    def surface(angle,t,lift):
        u=abs(angle)/73
        top=486-70*u
        bottom=147+15*u
        z=bottom+(top-bottom)*t
        c=boot.leg_center(ankle,knee,z)
        tilt=math.radians(angle)
        w=49+11*t+lift
        d=49+12*t+lift
        return V((c.x+w*math.sin(tilt),c.y-d*math.cos(tilt)-7*(1-u),z))

    outer=[[surface(a,t,9) for a in angles] for t in steps]
    inner=[[surface(a,t,2) for a in angles] for t in steps]
    a=[[boot.vertex(p) for p in row] for row in outer]
    b=[[boot.vertex(p) for p in row] for row in inner]
    rows,cols=len(a),len(a[0])
    for r in range(rows-1):
        for c in range(cols-1):
            color="bronze" if r in (0,rows-2) or c in (0,cols-2) else "cloth"
            boot.face((a[r][c],a[r][c+1],a[r+1][c+1],a[r+1][c]),color)
            boot.face((b[r][c+1],b[r][c],b[r+1][c],b[r+1][c+1]),"green_dark")
    edge=([(0,c) for c in range(cols)] +
          [(r,cols-1) for r in range(1,rows)] +
          [(rows-1,c) for c in range(cols-2,-1,-1)] +
          [(r,0) for r in range(rows-2,0,-1)])
    for (r,c),(s,d) in zip(edge,edge[1:]+edge[:1]):
        boot.face((a[r][c],b[r][c],b[s][d],a[s][d]),"bronze")
    for sign in (-1,1):
        path=[surface(sign*angle,t,10) for angle,t in ((65,.01),(65,.23),(65,.60),(65,.92),(48,.98),(25,.98),(0,.98))]
        boot.pipe(path,2.9,"gold",5)
        toe_edge=[surface(sign*angle,t,10) for angle,t in ((65,.01),(43,.025),(22,.027),(0,.027))]
        boot.pipe(toe_edge,2.9,"gold",5)
        # A tapered dark channel reads as engraving beside the central ridge.
        path=[surface(sign*angle,t,10) for angle,t in ((12,.12),(12,.28),(23,.47),(38,.66),(39,.77))]
        boot.pipe(path,1.3,"green_dark",4)
        lower=surface(sign*48,.12,12)
        boot.stud(lower.x,lower.y-3,lower.z,3.8)
    gem=surface(0,.82,13)
    boot.plate([(gem.x,gem.y,gem.z+22),(gem.x+16,gem.y+3,gem.z+2),
                (gem.x,gem.y,gem.z-28),(gem.x-16,gem.y+3,gem.z+2)],
               "glow","bronze",.76,8)


def toe_armor(boot, ankle):
    """Overlapping faceted toe lames follow the shoe's rounded toe."""
    x,y=ankle.x,ankle.y
    sign=1 if x>0 else -1
    def section(d,w,h,top=0):
        return [(x+sign*min(10,abs(d)*.06)+dx,y+d,z+top) for dx,z in [
                (-w,31),(-w,39),(-w*.82,h-9),(-w*.4,h),
                (w*.4,h),(w*.82,h-9),(w,39),(w,31)]]
    boot.loft([section(*p) for p in ((-141,31,42),(-130,46,49),(-107,51,60),(-91,50,68))],
              ["cloth","cloth","cloth"])
    boot.loft([section(*p) for p in ((-101,53,64),(-97,54,67),(-77,50,77),(-64,47,80))],
              ["bronze","cloth","cloth"])
    boot.loft([section(*p) for p in ((-75,49,78),(-69,49,81),(-49,45,87),(-40,43,86))],
              ["green_dark","cloth","cloth"])
    # Wrap the heel's edge around the rear instead of placing a flat badge on it.
    heel=[(x-37,y+37,40),(x-25,y+47,39),(x,y+53,38),
          (x+25,y+47,39),(x+37,y+37,40)]
    boot.pipe(heel,2.6,"g0_leather",5)


def distant(boot, ankle, knee, side):
    c=boot.leg_center(ankle,knee,320)
    x,y=c.x,c.y
    boot.bone="calf_"+side
    boot.face_from([(x-39,y-48,416),(x,y-63,486),(x+40,y-48,416),
                    (x+32,y-48,165),(x-32,y-48,165)],"bronze")
    boot.face_from([(x-30,y-50,407),(x,y-65,474),(x+31,y-50,407),
                    (x+25,y-50,179),(x-25,y-50,179)],"cloth")
    boot.face_from([(x,y-67,459),(x+12,y-62,440),(x,y-67,414),(x-12,y-62,440)],"glow")
    heel=boot.leg_center(ankle,knee,448)
    boot.patch([(heel.x-32,heel.y+46,432),(heel.x+32,heel.y+46,432),
                (heel.x+33,heel.y+48,455),(heel.x-33,heel.y+48,455)],"cloth",True)


def build(boot,joints):
    for side in "lr":
        ankle,knee=(joints[f"{key}_{side}"]*1000 for key in ("foot","calf"))
        boot.core(ankle,knee,side,armored=True)
        if boot.lod == 2:
            distant(boot,ankle,knee,side)
            continue
        boot.bone="foot_"+side
        boot.heel(ankle,knee)
        toe_armor(boot,ankle)
        boot.bone="calf_"+side
        greave(boot,ankle,knee)
        for z,w,d in ((125,45,47),(367,57,57)):
            boot.wrap_band(ankle,knee,[(z-11,w-2,d-2),(z-8,w+3,d+4),
                       (z+8,w+3,d+4),(z+11,w-2,d-2)],
                       ["g0_trim","g0_leather","g0_trim","leather"],16)
            q=boot.leg_center(ankle,knee,z)
            boot.buckle(q.x+math.copysign(19,ankle.x),q.y+d+4,z,.83,True)
        boot.wrap_band(ankle,knee,[(434,53,54),(440,62,62),(464,61,61),(471,53,52)],
                       ["bronze","cloth","green_dark","leather"],16)
        for sign in (-1,1):
            path=[]
            for z,w,d in ((145,40,44),(215,41,46),(282,44,51),(337,49,54),(417,51,59)):
                q=boot.leg_center(ankle,knee,z)
                path.append((q.x+sign*w*.60,q.y+d*.83,z))
            boot.pipe(path,1.5,"g0_leather",5)


if __name__=="__main__":
    run(1,build)
