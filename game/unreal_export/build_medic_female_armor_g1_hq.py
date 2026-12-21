"""Medic recovery cuirass with twin reservoirs. Run in Blender with -- medic."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import run, V
from build_medic_female_armor_g0_hq import foundation


def tanks(m):
    for sign in (-1,1):
        x = sign*74
        y = 172
        m.shell([(1041,21,21),(1055,39,39),(1079,48,48),(1085,55,55),
                 (1108,55,55),(1112,49,49),(1245,49,49),(1250,55,55),
                 (1273,55,55),(1279,49,49),(1306,42,42),(1324,23,23),
                 (1341,22,22)],["bronze","green_dark","bronze","gold","bronze",
                 "glow","bronze","gold","bronze","gold","gold","bronze"],18 if m.fine else 10,x,y)
        for offset in (-1,1):
            m.rod((x+offset*48,y,1094),(x+offset*48,y,1262),5,"bronze")
        if m.fine:
            for z in (1096,1261):
                for dx,dy in [(-34,42),(0,54),(34,42)]:
                    m.stud(x+dx,y+dy,z,4,True)
            for dx,z,r in [(-15,1163,6),(9,1194,9),(-4,1223,4)]:
                m.turned((x+dx,y+43,z),(x+dx,y+51,z),[(0,r),(1,r*.67)],"cream",6)
        upper = [(74,172,1331),(74,172,1366),(83,165,1392),(104,148,1407),
                 (131,128,1407),(153,122,1384),(161,118,1352),(166,120,1286),
                 (168,133,1221),(156,151,1177),(135,168,1165),(117,172,1165)]
        lower = [(74,172,1056),(74,172,1031),(61,169,1009),(37,158,1002),
                 (19,152,1019),(15,148,1061)]
        for path in (upper,lower):
            m.pipe([(sign*a,b,c) for a,b,c in path],10,"green",9 if m.fine else 5)
            if m.fine:
                m.pipe([(sign*a,b+8,c) for a,b,c in path],3,"glow",5)
        m.rod((x,y,1040),(x,y,1057),18,"gold")
        m.rod((x,y,1328),(x,y,1347),18,"gold")
        m.rod((sign*114,172,1165),(sign*134,172,1165),16,"gold")
    m.shell([(1050,89,29),(1090,120,36),(1250,127,37),(1312,107,30)],
            "g0_trim",12,0,110)


def distant(m):
    m.patch([(-156,-148,1334),(0,-148,1306),(156,-148,1334),(115,-148,1164),
             (0,-148,1095),(-115,-148,1164)],"green")
    m.patch([(-133,-165,1148),(-113,-165,1104),(126,-165,1274),(109,-165,1312)],"leather")
    for sign,side in ((-1,"r"),(1,"l")):
        m.bone = "clavicle_"+side
        m.shell([(1297,90,103),(1316,94,105),(1446,47,51)],["gold","green"],4,sign*193,0,-sign*.3)
        m.bone = "spine_05"
        m.shell([(1047,53,54),(1326,53,54)],"glow",4,sign*74,172)
        m.patch([(sign*x,-185,z) for x,z in [(12,1198),(40,1223),(71,1178),(45,1153)]],"glow")
        m.patch([(sign*x,-135,z) for x,z in [(130,970),(184,951),(175,847),(136,861)]],"leather")
    m.shell([(923,163,125),(992,145,114)],"leather",5)


def build(m,joints):
    foundation(m,joints,1)
    if m.lod==2:
        distant(m)
        return
    m.shell([(1366,90,75),(1374,97,80),(1387,95,78),(1406,69,60)],
            ["green_dark","gold","green"],m.n)
    m.plate([(-111,-78,1210),(0,-119,1250),(111,-78,1210),(90,-87,1111),
             (0,-107,1074),(-90,-87,1111)],"green_dark","gold",.9,37)
    m.plate([(-127,-83,1365),(-65,-113,1367),(0,-123,1335),(65,-113,1367),
             (127,-83,1365),(156,-90,1241),(110,-123,1177),(0,-145,1218),
             (-110,-123,1177),(-156,-90,1241)],"green","gold",.91,54)
    m.stone(0,-153,1302,17)
    m.plate([(-141,-79,1120),(-128,-91,1067),(151,-98,1298),(116,-126,1340)],
            "leather","g0_trim",.9,80)
    axis = V((-.54,0,.842))
    for k in (-1,0,1):
        c = V((k*43,-176+abs(k)*8,1205+k*31))
        m.turned(c-axis*55,c+axis*55,[(0,13),(.06,19),(.17,19),(.31,18),(.34,21),
                 (.66,21),(.69,18),(.83,19),(.94,19),(1,13)],
                 ["gold","bronze","glow","gold","g0_trim","gold","glow","bronze","gold"],
                 10 if m.fine else 6)
    for sign,side in ((-1,"r"),(1,"l")):
        m.bone = "upperarm_"+side
        a,b = (joints[key+side]*1000 for key in ("upperarm_","lowerarm_"))
        m.turned(a,b,[(.06,58),(.32,68),(.39,72),(.44,73),(.46,66)],
                 ["green","green_dark","gold","bronze"],12 if m.fine else 8)
        m.bone = "clavicle_"+side
        x = sign*190
        m.shell([(1307,85,96),(1313,94,107),(1330,94,107),(1336,88,103),
                 (1384,78,94),(1426,53,69),(1441,29,44)],
                ["g0_trim","gold","gold","green_dark","green","green"],16 if m.fine else 10,
                x,0,-sign*.34)
        for back in (False,True):
            sy = 1 if back else -1
            m.plate([(sign*a,sy*b,z) for a,b,z in [(108,57,1380),(133,55,1453),
                     (164,69,1449),(154,104,1352),(121,89,1325)]],"green_dark","gold",.77,17,back)
            if m.fine:
                for dx,y in [(0,106),(36,98),(-36,98)]:
                    m.stud(x+sign*dx,sy*y,1323-dx*.34,4,back)
        m.bone = "spine_05"
        for back in (False,True):
            sy = 1 if back else -1
            m.plate([(sign*a,sy*b,z) for a,b,z in [(60,97,1368),(91,48,1410),
                     (129,54,1399),(111,121,1330),(83,131,1316)]],"leather","bronze",.81,14,back)
    tanks(m)
    m.shell([(917,156,120),(929,162,128),(972,156,123),(985,146,116),
             (1002,143,112),(1013,132,106)],["g0_trim","leather","g0_trim","green_dark","green"],m.n)
    m.plate([(-42,-130,985),(42,-130,985),(54,-130,966),(47,-130,923),
             (-47,-130,923),(-54,-130,966)],"g0_trim","gold",.69,8)
    m.rod((-50,-143,953),(6,-143,953),5,"gold")
    for sign in (-1,1):
        x = sign*167
        m.shell([(850,33,27),(859,42,35),(936,48,40),(966,40,36)],"leather",10,x,-35)
        m.plate([(x-42,-69,966),(x+42,-69,966),(x+36,-73,918),(x,-75,906),
                 (x-36,-73,918)],"leather","g0_trim",.84,11)
        m.stud(x,-84,925,6)
        x = sign*121
        m.shell([(836,12,12),(846,24,24),(874,28,28),(889,23,23),(901,12,12),
                 (916,12,12),(925,16,16),(937,14,14)],["green_dark","glow","green",
                 "green","gold","bronze","leather"],10 if m.fine else 6,x,-120)
        m.rod((x,-120,929),(x,-89,960),8,"g0_trim")


if __name__=="__main__":
    run("armor",1,build)
