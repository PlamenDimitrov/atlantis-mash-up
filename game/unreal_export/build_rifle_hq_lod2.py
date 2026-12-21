"""Blender: -b --python game/unreal_export/build_rifle_hq_lod2.py -- rifle"""
import math
import sys
import tempfile
from pathlib import Path
from mathutils import Vector
import bmesh

sys.path.insert(0,str(Path(__file__).parent))
import build_gear as g

BUDGET = dict(Head=160, Helm=80, Armor=190, Gloves=60, Pants=70, Boots=70, Weapon=150)


def build(joints):
    groups = {}

    def add(obj, color):
        groups.setdefault(part, []).append((obj,g.colour(color),bone))

    def shape(rows, sides, color, caps=(True,True), tilt=0):
        # Elliptical sections in the author's metre-scale reference pose.
        rings = [((x,y,z),(w,0,w*tilt),(0,d,0)) for x,y,z,w,d in rows]
        obj = g.loft(name,rings,sides)
        if not all(caps):
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            ends = [f for f in bm.faces if len(set(round(v.co.z-tilt*v.co.x,5) for v in f.verts))==1]
            assert len(ends)==2
            ends.sort(key=lambda f:f.calc_center_median().z)
            bmesh.ops.delete(bm,geom=[f for f,keep in zip(ends,caps) if not keep],context='FACES_ONLY')
            bm.to_mesh(obj.data)
            bm.free()
        add(obj,color)

    def panel(points, color, back=False):
        obj = g.raw(name,points,[tuple(range(len(points)))])
        face = obj.data.polygons[0]
        if (face.normal.y>0) != back:
            face.flip()
        add(obj,color)

    def rod(a,b,r,color,sides=4):
        add(g.limb(name,a,b,[(0,r),(1,r)],sides),color)

    def open_tube(a,b,r0,r1,color):
        axis = (Vector(b)-Vector(a)).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        vertices = [Vector(p)+r*d for p,r in ((a,r0),(b,r1)) for d in (u,v,-u,-v)]
        obj = g.raw(name,vertices,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
        if obj.data.polygons[0].normal.dot(u+v)<0:
            for face in obj.data.polygons:
                face.flip()
        add(obj,color)

    def limb(key,rings,color,sides=4):
        if len(rings)==2 and sides==4:
            a,b = joints[key]
            (t,r0),(end,r1) = rings
            open_tube(a.lerp(b,t),a.lerp(b,end),r0,r1,color)
        else:
            add(g.limb(name,*joints[key],rings,sides),color)

    part = name = "Head"
    bone = "head"
    shape([(0,0,1.50,.095,.098),(0,0,1.63,.127,.121),(0,.014,1.70,.124,.13)],8,"skin",(False,False))
    shape([(0,.014,1.66,.126,.135),(0,.014,1.713,.123,.131),(0,.014,1.767,.059,.067)],8,"leather",(False,True))
    shape([(0,-.116,1.319,.024,.026),(0,-.074,1.49,.12,.099),(0,-.076,1.568,.104,.083)],6,"beard",(False,False))
    shape([(0,-.133,1.557,.022,.023),(0,-.126,1.613,.032,.034)],4,"skin",(False,False))
    for sign in (-1,1):
        x = sign*.054
        for radius,y,tint in ((.04,-.149,"gold"),(.029,-.153,"glow")):
            panel([(x+radius*math.cos(i*math.pi/3),y,1.705+radius*math.sin(i*math.pi/3)) for i in range(6)],tint)
        panel([(sign*.012,-.124,1.628),(sign*.076,-.119,1.64),(sign*.05,-.126,1.602)],"eye_white")
        panel([(sign*.016,-.127,1.628),(sign*.078,-.122,1.647),(sign*.048,-.129,1.61)],"iris")
        shape([(sign*.074,-.163,1.303,.02,.02),(sign*.06,-.148,1.465,.026,.026)],4,"leather",(False,False))
        panel([(sign*.05,-.189,1.341),(sign*.095,-.189,1.341),(sign*.094,-.189,1.36),(sign*.05,-.189,1.36)],"gold")

    part = name = "Helm_G1"
    shape([(0,.011,1.65,.136,.132),(0,.014,1.72,.133,.137),(0,.012,1.789,.066,.075)],8,"teal",(False,True))
    shape([(0,.01,1.65,.14,.136),(0,.01,1.667,.14,.136)],8,"gold",(False,False))
    shape([(0,0,1.773,.036,.115),(0,0,1.834,.031,.067)],4,"gold")
    for sign in (-1,1):
        panel([(sign*x,y,z) for x,y,z in [(.09,-.09,1.66),(.14,.02,1.66),(.135,.045,1.53),(.108,-.09,1.48)]],"teal")
        panel([(sign*.09,-.091,1.66),(sign*.1,-.091,1.66),(sign*.115,-.091,1.48),(sign*.105,-.091,1.48)],"gold")
        panel([(0,.145,1.66),(sign*.14,.021,1.66),(sign*.14,.03,1.5),(0,.163,1.5)],"teal",True)

    for grade in (0,1):
        part = f"Armor_G{grade}"
        bone,name = "spine","Doublet"
        shape([(0,0,.92,.17,.12),(0,0,1.308,.22,.134),(0,0,1.433,.103,.08)],8,"leather" if grade else "g0_leather",(False,False))
        shape([(0,0,1.41,.07,.07),(0,0,1.51,.06,.06)],4,"skin",(False,False))
        if grade:
            for back,y in ((False,-.16),(True,.16)):
                for scale,tint in ((1,"gold"),(.92,"teal")):
                    panel([(x*scale,y/scale,1.23+z*scale) for x,z in
                           [(-.185,.14),(0,.08),(.185,.14),(.145,-.08),(0,-.17),(-.145,-.08)]],tint,back)
        else:
            panel([(-.06,-.14,1.39),(.06,-.14,1.39),(.045,-.14,.99),(-.045,-.14,.99)],"eye_white")
        y = -.185 if grade else -.15
        panel([(-.176,y,1.12),(-.135,y,1.06),(.173,y,1.34),(.137,y,1.396)],"g0_trim")
        for i in (-1,0,1):
            x,z = i*.056,1.206+i*.04
            panel([(x+dx,y-.034,z+dz) for dx,dz in [(-.052,.044),(-.012,.067),(.05,-.044),(.012,-.067)]],"glow" if grade else "gold")
            panel([(x+dx,y-.036,z+dz) for dx,dz in [(-.04,.018),(.002,.04),(.04,-.018),(-.002,-.04)]],"leather")
        for sign,side in ((-1,"L"),(1,"R")):
            name = "Pauldron_"+side
            x = sign*.237
            w = .123 if grade else .092
            shape([(x,0,1.30,w,w),(x,0,1.37,w*.9,w*.9),(x,0,1.435 if grade else 1.40,w*.41,w*.41)],6,
                  "teal" if grade else "leather",(False,True),-sign*.28)
            if grade:
                shape([(x,0,1.282,.124,.124),(x,0,1.31,.125,.125)],6,"gold",(False,False),-sign*.28)
            bone = "upper_arm_"+side
            name = "Sleeve"
            limb(bone,[(0,.084),(1.04,.067)],"leather" if grade else "eye_white")
            bone = "spine"

        part = f"Gloves_G{grade}"
        for sign,side in ((-1,"L"),(1,"R")):
            bone,name = "forearm_"+side,"Bracer"
            limb(bone,[(-.07,.062),(.24,.081 if grade else .061),(1.07,.054)],"teal" if grade else "skin")
            name = "Hand_"+side
            limb(bone,[(.87 if grade else .54,.059),(1.45,.055)],"g0_trim",3)

        part = f"Pants_G{grade}"
        bone,name = "spine","Belt"
        shape([(0,0,.815,.18,.12),(0,0,.994,.19,.146)],6,"leather")
        panel([(-.05,-.153,.926),(.05,-.153,.926),(.05,-.153,.989),(-.05,-.153,.989)],"gold")
        for sign,side in ((-1,"L"),(1,"R")):
            bone,name = "thigh_"+side,"Breeches"
            limb(bone,[(-.06,.105),(1.1,.077)],"leather" if grade else "g0_leather")
            bone,name = "spine","Panel"
            hem = .615 if grade else .77
            for back,y in ((False,-.169),(True,.175)):
                panel([(sign*x,y,z) for x,z in [(.008,.935),(.17,.935),(.222 if grade else .18,hem+.05),(.105,hem),(.025,hem+.027)]],
                      "teal_dark" if grade else ("leather" if back else "eye_white"),back)
            if grade:
                panel([(sign*.145,-.14,.935),(sign*.173,.11,.935),(sign*.265,.091,.65),(sign*.25,-.11,.69)],"teal")
        if grade:
            panel([(-.069,.18,.93),(.069,.18,.93),(.082,.19,.625),(0,.195,.595),(-.082,.19,.625)],"teal_dark",True)

        part = f"Boots_G{grade}"
        for sign,side in ((-1,"L"),(1,"R")):
            bone,name = "calf_"+side,"Greave"
            x = sign*.12
            limb(bone,[(-.14,.085),(.92,.066)],"g0_trim")
            if grade:
                for scale,tint in ((1,"gold"),(.84,"teal")):
                    panel([(x+dx*scale,-.095/scale,.31+dz*scale) for dx,dz in
                           [(-.081,.11),(0,.153),(.081,.11),(.05,-.109),(0,-.151),(-.05,-.109)]],tint)
            else:
                for i in range(3):
                    z = .17+i*.071
                    panel([(x-.04,-.083,z),(x+.04,-.083,z+.026),(x+.04,-.083,z+.038),(x-.04,-.083,z+.012)],"g0_leather")
            name = "Boot_"+side
            add(g.loft(name,[((x,-.055,z),(.080,.124,0),(-.080,.124,0))
                             for z in (.009,.108)],4),"teal" if grade else "leather")

    part = "Weapon_G1"
    name,bone = "Coil","rifle"
    rod((0,.211,1.047),(0,-.075,1.045),.078,"leather")
    rod((0,-.055,1.09),(0,-.365,1.09),.097,"teal_dark")
    rod((0,-.337,1.09),(0,-.946,1.09),.034,"teal_dark",4)
    rod((0,-.09,1.204),(0,-.412,1.204),.045,"teal")
    rod((0,-.396,1.204),(0,-.417,1.204),.048,"glow")
    for x in (-.066,.066):
        obj = g.raw(name,[(x,y,z) for y,z in [(-.115,1.067),(-.341,1.067),(-.341,1.11),(-.115,1.11)]],[(0,1,2,3)])
        if obj.data.polygons[0].normal.x*x<0:
            obj.data.polygons[0].flip()
        add(obj,"glow")
    for y in (-.532,-.676,-.82):
        open_tube((0,y-.012,1.09),(0,y+.012,1.09),.058,.058,"gold")
    open_tube((0,-.91,1.09),(0,-1.088,1.09),.054,.003,"teal")
    return groups

def export():
    g.base.clear_scene()
    joints = g.mt.old_joints()
    groups = build(joints)
    parts = [piece for group in groups.values() for piece in group]
    g.mt.resize(parts,joints)
    arm = g.mt.import_manny()
    g.base.bind_parts(g.mt.refit(parts,joints,g.mt.fit_skeleton(arm,joints)))
    with tempfile.TemporaryDirectory() as work:
        g.base.PALETTE_PATH = str(Path(work)/"palette.png")
        meshes = {key:g.make_item(objects,"rifle_male_"+key.lower()+"_hq_lod2",arm)
                  for key,objects in groups.items()}
        g.mt.to_centimetres(arm,list(meshes.values()))
        for part,mesh in meshes.items():
            budget = BUDGET[part.split("_")[0]]
            count = g.base.triangles(mesh)
            assert count <= budget,(part,count,budget)
            assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in mesh.data.vertices)
            bounds = [[round(fn(v.co[i] for v in mesh.data.vertices),1) for i in range(3)] for fn in (min,max)]
            print("[HQ]",part,count,budget,bounds)
            g.mt.export(str(Path(g.OUT_DIR)/(mesh.name+".fbx")),arm,mesh)


if __name__ == "__main__":
    export()
