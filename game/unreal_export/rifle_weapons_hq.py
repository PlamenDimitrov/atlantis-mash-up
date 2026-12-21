"""Blender geometry for the HQ Rifle set. See build_rifle_head_hq.py --weapons."""
from math import cos, sin, tau
from pathlib import Path
import tempfile
from mathutils import Vector


def build(g, include_accessories=True):
    parts = []

    def add(obj, color):
        parts.append((obj,g.colour(color),"rifle"))

    def box(pos, size, color, angle=0):
        obj = g.box("Inlay",pos,size,.009)
        obj.rotation_euler.y = angle
        add(obj,color)

    def lathe(a,b,z,r,color,x=0,sides=10):
        add(g.limb("Band",(x,a,z),(x,b,z),[(0,r*.88),(.12,r),(.88,r),(1,r*.88)],sides),color)

    # Static accessories use a grip at the origin and local +X as forward.
    def accessory(item,lod):
        parts.clear()
        if item=="Holster":
            if lod==2:
                add(g.base.add_part("cube","Sheath",(.163,0,.038),(.14,.039,.048)),"leather")
            else:
                box((.15,0,.038),(.115,.038,.049),"leather")
                box((.265,0,.044),(.034,.031,.039),"g0_trim")
                box((.048,0,.038),(.013,.043,.055),"g0_trim")
                box((.06,.04,.085),(.022,.012,.04),"g0_trim")
                if lod==0:
                    for side in (-1,1):
                        for i in range(8):
                            box((.064+i*.023,side*.038,.006),(.006,.002,.002),"g0_leather")
                        box((.165,side*.039,.043),(.016,.004,.016),"gold",.785)
                        box((.165,side*.043,.043),(.01,.003,.01),"teal",.785)
        elif lod==2:
            grip = g.base.add_part("cube","Grip",(-.031,0,-.038),(.032,.024,.079),rot=(0,.42,0))
            add(grip,"leather")
            add(g.limb("Drum",(-.036,0,.032),(.1,0,.032),[(0,.055),(1,.055)],4),"teal")
            add(g.limb("Barrel",(.094,0,.052),(.29,0,.052),[(0,.026),(1,.026)],4),"gold")
        else:
            def cylinder(a,b,z,r,color,y=0):
                add(g.limb("Drum",(a,y,z),(b,y,z),[(0,r*.91),(.1,r),(.9,r),(1,r*.91)],
                           10 if lod==0 else 6),color)
            box((-.035,0,-.045),(.028,.022,.062),"leather",.42)
            box((-.062,0,-.105),(.033,.025,.012),"gold",.42)
            box((.035,0,.03),(.075,.021,.034),"steel")
            box((-.05,0,.068),(.014,.01,.022),"gold",-.52)
            cylinder(.012,.095,.028,.047,"teal")
            for x in (.012,.084):
                cylinder(x,x+.012,.028,.052,"gold")
            cylinder(.095,.285,.052,.022,"teal_dark")
            cylinder(.095,.25,.018,.012,"steel")
            cylinder(.265,.29,.052,.029,"gold")
            cylinder(.289,.291,.052,.018,"iris")
            box((.255,0,.082),(.012,.006,.012),"gold")
            box((.022,0,-.022),(.006,.006,.02),"gold",.26)
            add(g.base.add_part("torus","Guard",(.022,0,-.022),rot=(tau/4,0,0),
                                major_radius=.03,minor_radius=.005),"gold")
            for side in (-1,1):
                cylinder(.03,.078,.028,.008,"glow",side*.046)
                box((.178,side*.021,.052),(.061,.003,.004),"glow")
                if lod==0:
                    box((-.038,side*.022,-.049),(.018,.004,.04),"g0_trim",.42)
                    box((-.035,side*.026,-.044),(.01,.004,.01),"gold",.785)
                    for i in range(5):
                        box((.12+i*.027,side*.018,.064),(.004,.004,.007),"gold",.28)
            if lod==0:
                for i in range(6):
                    angle = tau*(i+.5)/6
                    cylinder(.027,.08,.028+.045*sin(angle),.005,"teal_dark",.045*cos(angle))
        mesh = g.base.join_parts(parts)
        mesh.name = f"rifle_{item.lower()}_hq_lod{lod}"
        mesh.data.materials[0].name = "M_rifle_male_gear"
        g.bpy.ops.object.select_all(action="DESELECT")
        mesh.select_set(True)
        g.bpy.ops.export_scene.fbx(filepath=str(Path(g.OUT_DIR)/(mesh.name+".fbx")),
                                   use_selection=True,object_types={"MESH"},apply_scale_options="FBX_SCALE_UNITS",
                                   path_mode="COPY",embed_textures=False)
        print(mesh.name,g.base.triangles(mesh))

    if include_accessories:
        with tempfile.TemporaryDirectory() as work:
            g.base.PALETTE_PATH = str(Path(work)/"palette.png")
            for item in ("Revolver","Holster"):
                for lod in range(3):
                    g.base.PRIMITIVE_DETAIL = 2 if lod==0 else 1
                    accessory(item,lod)
    parts.clear()
    g.base.PRIMITIVE_DETAIL = 2
    box((0,.103,1.046),(.036,.101,.066),"leather")
    box((0,.197,1.046),(.041,.015,.071),"gold")
    box((0,-.06,1.020),(.027,.035,.063),"g0_trim")
    box((0,-.211,1.09),(.064,.154,.07),"teal_dark")
    for x in (-.065,.065):
        box((x,-.217,1.09),(.006,.127,.046),"gold")
        box((x*1.08,-.217,1.09),(.005,.116,.038),"teal")
        box((x*1.16,-.217,1.09),(.004,.103,.015),"glow")
        for y in (-.329,-.105):
            for z in (1.058,1.122):
                add(g.limb("Pin",(x,y,z),(x*1.21,y,z),[(0,.007),(1,.006)],4),"gold")
        for i in range(4):
            box((x*.57,.045+.036*i,1.047),(.004,.006,.046),"g0_trim")
    lathe(-.31,-.947,1.09,.031,"teal_dark")
    lathe(-.092,-.403,1.204,.044,"teal")
    for y in (-.094,-.239,-.393):
        lathe(y+.016,y-.016,1.204,.053,"gold")
    lathe(-.407,-.416,1.204,.036,"glow")
    lathe(-.073,-.069,1.204,.036,"glow")
    for y in (-.137,-.289):
        box((0,y,1.16),(.027,.02,.025),"gold")
    for y in (-.532,-.676,-.820):
        lathe(y+.017,y-.017,1.09,.039,"glow")
        for delta in (-.021,.021):
            lathe(y+delta+.005,y+delta-.005,1.09,.042,"gold")
        add(g.base.add_part("torus","Halo",(0,y,1.09),rot=(tau/4,0,0),
                            major_radius=.055,minor_radius=.009),"gold")
    for x in (-.029,.029):
        lathe(-.37,-.88,1.09,.006,"glow",x,5)
    lathe(-.86,-.921,1.09,.055,"gold")
    add(g.limb("Crystal",(0,-.916,1.09),(0,-1.088,1.09),
               [(0,.039),(.28,.053),(.84,.018),(1,.002)],5),"teal")
    return parts
