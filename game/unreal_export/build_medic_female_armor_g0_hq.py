"""Medic field leathers and common fitted torso. Run in Blender with -- medic."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import run, V, TAU


def foundation(m,joints,grade):
    # The G0 pants include their own high waist. G1 carries its belt on the torso.
    bottom = 1004 if grade==0 else 944
    rows = [(bottom,131,95,0),(1060,116,88,0),(1122,121,94,0),
            (1170,135,102,-7),(1226,154,117,-17),(1260,161,118,-19),
            (1308,170,102,-11),(1331,185,90,-3),(1362,148,75,0),
            (1388,87,63,0),(1400,54,51,2)]
    if m.lod==2:
        rows = [rows[i] for i in (0,5,7,10)]
    if grade:
        rows = [(z,w,d*.82 if 1120<z<1340 else d,0) for z,w,d,y in rows]
    m.loft([[(w*math.sin(TAU*i/m.n),y-d*math.cos(TAU*i/m.n),z)
             for i in range(m.n)] for z,w,d,y in rows],"leather" if grade else "g0_leather")
    m.shell([(1383,51,50),(1523,41,41)],"skin",m.n//2 if m.lod!=2 else 4)
    for sign,side in [(-1,"r"),(1,"l")]:
        m.bone = "upperarm_"+side
        a,b = (joints[key+side]*1000 for key in ("upperarm_","lowerarm_"))
        if m.lod==2:
            m.turned(a,b,[(-.07,58),(.6,52),(1.06,38)],
                     ["leather" if grade else "cream","skin"],4)
            continue
        m.turned(a,b,[(.39,46),(.65,46),(.89,39),(1.07,37)],"skin",m.n//2)
        sleeve = "leather" if grade else "cream"
        m.turned(a,b,[(-.22,29),(-.13,52),(.1,63),(.25,60),(.52,52),(.57,50)],
                 sleeve,m.n//2)
        trim = "g0_trim" if grade else "cream"
        m.turned(a,b,[(.43,54),(.46,60),(.49,61),(.58,59),(.6,56),(.61,50)],
                 [trim,sleeve,trim,trim,sleeve],m.n//2)
    m.bone = "spine_05"


def build(m,joints):
    foundation(m,joints,0)
    if m.lod==2:
        m.patch([(-68,-86,1388),(-34,-140,1269),(34,-140,1269),(68,-86,1388)],"cream")
        for s in (-1,1):
            m.patch([(s*x,y,z) for x,y,z in [(72,-75,1382),(172,-49,1375),
                    (191,-9,1314),(128,-94,1280)]],"leather")
            for z in [1287,1314]:
                m.rod((s*29,-144,z),(-s*29,-144,z+18),3,"leather",3)
        return
    m.shell([(1377,85,66),(1385,89,71),(1401,69,62),(1404,65,58)],
            ["leather","cream","cream"],m.n)
    m.plate([(-75,-62,1389),(-26,-98,1351),(0,-109,1344),(26,-98,1351),(75,-62,1389),
             (44,-110,1316),(32,-134,1263),(0,-141,1254),(-32,-134,1263),(-44,-110,1316)],
            "cream","leather",.91,23)
    for s in (-1,1):
        m.plate([(s*x,y,z) for x,y,z in [(73,-61,1386),(144,-58,1375),(206,-31,1364),
                 (171,-64,1291),(140,-88,1252),(112,-113,1300)]],"g0_leather","leather",.88,20)
        m.plate([(s*x,y,z) for x,y,z in [(68,59,1382),(177,48,1364),(161,58,1301),
                 (125,76,1211),(95,85,1242)]],"g0_leather","leather",.91,12,True)
        # A continuous saddle of leather over each linen sleeve.
        m.pipe([(s*144,-67,1315),(s*161,-54,1357),(s*168,-15,1367),
                (s*168,24,1367),(s*161,59,1356),(s*141,70,1300)],9,"leather",8)
        m.pipe([(s*41,-135,1266),(s*44,-122,1301),(s*46,-105,1339)],5,"leather")
        for k in range(3):
            z = 1269+22*k
            y = -145+8*k
            m.rod((s*33,y,z),(-s*33,y+7,z+20),3.1,"g0_trim")
            m.rod((s*33,y+10,z),(s*33,y-2,z),5,"bronze",8)
        for back in (False,True):
            seam = [(s*x,y if back else -d,z) for x,y,d,z in
                    [(69,79,79,1026),(68,75,75,1077),(74,77,80,1138),(83,80,100,1180),
                     (94,78,115,1230),(112,69,110,1273),(133,60,78,1327),(148,61,60,1361)]]
            m.pipe(seam,2.4,"leather",5)
            if m.fine:
                for a,b in zip(seam,seam[1:]):
                    a,b = V(a),V(b)
                    for i in range(3):
                        shift = V((-s*5,2 if back else -2,0))
                        m.rod(a.lerp(b,i/3)+shift,a.lerp(b,(i+.54)/3)+shift,1.15,"bronze",4)
        if m.fine:
            for i in range(6):
                m.rod((s*(124+6*i),-101+6*i,1302+10*i),
                      (s*(127+6*i),-98+6*i,1307+10*i),1.4,"bronze",4)
    m.shell([(1036,125,94),(1041,126,96),(1068,121,92),(1072,119,90)],
            ["g0_trim","leather","g0_trim"],m.n)
    m.plate([(-34,-96,1071),(34,-96,1071),(32,-96,1036),(-32,-96,1036)],
            "leather","bronze",.7,7)
    m.rod((-36,-105,1053),(3,-105,1053),3,"gold")


if __name__=="__main__":
    run("armor",0,build)
