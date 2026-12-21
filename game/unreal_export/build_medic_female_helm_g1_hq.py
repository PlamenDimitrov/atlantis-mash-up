"""Medic G1 crested field helm. Run in Blender with -- medic."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import run, TAU, V


def build(m,joints):
    m.bone = "head"
    if m.lod==2:
        m.shell([(1606,106,108),(1664,98,107),(1714,55,62)],
                ["leather","green"],7,y=16)
        m.band([(1599,109,113),(1612,107,112)],"gold",7)
        m.shell([(1692,23,106),(1745,18,79)],"green_dark",4,y=5)
        for s in (-1,1):
            m.patch([(s*x,y,z) for x,y,z in [(76,-65,1618),(106,40,1620),
                     (104,55,1504),(81,-62,1488)]],"green")
            m.patch([(s*43+x,-105,1641+z) for x,z in [(0,28),(29,0),(0,-28),(-29,0)]],"glow")
        return
    m.shell([(1609,101,107),(1638,100,109),(1668,95,107),(1696,76,88),
             (1716,46,57),(1721,21,34)],"green",m.n,y=14)
    m.band([(1600,105,117),(1603,109,121),(1612,109,121),(1616,105,117),
            (1646,107,119),(1649,102,115)],["bronze","gold","bronze","leather","g0_trim"],m.n)
    # A swept metal fin straddles the crown in front of the bun.
    profile = [(-91,1658),(-97,1698),(-75,1727),(-33,1744),(24,1752),(71,1745),
               (62,1704),(16,1695),(-57,1669)]
    rings = []
    for x,scale in [(-15,.77),(-17,.87),(-13,1),(13,1),(17,.87),(15,.77)]:
        rings.append([(x,y*scale,1706+(z-1706)*scale) for y,z in profile])
    m.loft(rings,["green_dark","gold","green","gold","green_dark"])
    for s in (-1,1):
        # The lower edge drops behind the ears, leaving the eyes and jaw open.
        rows = []
        steps = 9 if m.fine else 5
        for height,radius in [(0,97),(.03,105),(.13,106),(.16,101),(.95,105),(1,99)]:
            row = []
            for i in range(steps):
                t = i/(steps-1)
                a = 1.01+t*2.15
                bottom = 1484+49*t+13*math.sin(math.pi*t)
                row.append((s*radius*math.sin(a),17-1.16*radius*math.cos(a),
                            bottom+(1614-bottom)*height))
            rows.append(row)
        m.loft(rows,["bronze","gold","green_dark","green","green_dark"],False)
        m.pipe([row[0] for row in rows],4,"gold",6)
        for x,r,tint in [(95,32,"green_dark"),(106,29,"bronze"),(110,25,"green")]:
            m.turned((s*x,0,1565),(s*(x+9),0,1565),[(0,r),(.63,r),(1,r*.78)],tint,10 if m.fine else 6)
        if m.fine:
            m.turned((s*118,0,1565),(s*122,0,1565),[(0,10),(1,8)],"gold",8)
            m.turned((s*121,0,1565),(s*125,0,1565),[(0,7),(1,5)],"glow",8)
            for i in range(5):
                a = .98+i*.41
                m.rod((s*102*math.sin(a),20-114*math.cos(a),1630),
                      (s*109*math.sin(a),20-120*math.cos(a),1630),3,"gold")
        axis = V((s*.36,-.93,.12))
        center = V((s*44,-86,1643))
        m.turned(center-axis*16,center+axis*24,[(0,31),(.28,38),(.75,38),(.92,35),(1,30)],
                 ["g0_trim","bronze","gold","gold"],8)
        m.turned(center+axis*23,center+axis*32,[(0,27),(.45,26),(1,20)],["green_dark","glow"],8)
        if m.fine:
            m.rod((s*18,-106,1645),(s*4,-107,1645),6,"bronze")
    m.rod((-18,-106,1645),(18,-106,1645),5,"gold")
    m.stone(0,-107,1616,13)


if __name__=="__main__":
    run("helm",1,build)
