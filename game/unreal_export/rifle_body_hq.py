"""Rifle clothing in millimetres. Run build_rifle_head_hq.py --body."""
from mathutils import Vector


def build(g, joints):
    pieces = {}

    def mm(p):
        return Vector(p) / 1000

    def add(obj, color):
        group.append((obj, g.colour(color), bone))
        return obj

    def box(p, size, color, tilt=0):
        obj = add(g.box(name, mm(p), mm(size), .012), color)
        obj.rotation_euler.y = tilt

    def tube(start, end, radius, color):
        add(g.limb(name, mm(start), mm(end), [(0,radius/1000),(1,radius/1000)], 6), color)

    def wrap(start, end, rings, color):
        add(g.limb(name, start, end, [(t,r/1000) for t,r in rings], 12), color)

    def shell(rows, color, x=0, y=0, slope=0):
        rings = [(mm((x,y,z)),mm((w,0,w*slope)),mm((0,d,0))) for z,w,d in rows]
        return add(g.loft(name,rings,16),color)

    def panel(points, color, trim, inset=.87):
        # Nested contours keep the rim continuous around pointed cloth hems.
        outline = [mm(p) for p in points]
        center = sum(outline,Vector())/len(outline)
        for scale, offset, tint in ((1,0,trim),(inset,-.007,color)):
            verts = [center.lerp(p,scale)+Vector((0,offset,0)) for p in outline]
            obj = add(g.base.mesh_part(name,verts,[tuple(range(len(verts)))],.009),tint)
            bevel = obj.modifiers.new("Rolled edge","BEVEL")
            bevel.width = .002
            bevel.segments = 2
            g.bpy.ops.object.modifier_apply(modifier=bevel.name)

    def rear_panel(points, color, trim, relief, inset):
        outline = [mm(p) for p in points]
        center = sum(outline, Vector()) / len(outline)
        count = len(outline)
        # A raised perimeter around a convex, triangulated center.
        inner = [center.lerp(p, inset) + mm((0,5,0)) for p in outline]
        rim = [p - mm((0,14,0)) for p in outline] + outline + inner
        faces = [(i, base+(i+1)%count, base+(i+1)%count+count, i+count)
                 for base in (0,count) for i in range(base,base+count)]
        faces.append(tuple(reversed(range(count))))
        border = add(g.raw(name,rim,faces),trim)
        front = inner
        peak = center + mm((0,relief,0))
        facets = [(i,(i+1)%count,count) for i in range(count)]
        plate = add(g.raw(name,front+[peak],facets),color)
        if plate.data.polygons[0].normal.y < 0:
            for face in plate.data.polygons:
                face.flip()
        if border.data.polygons[-1].normal.y > 0:
            for face in border.data.polygons:
                face.flip()
        for obj in (border,plate):
            for face in obj.data.polygons:
                face.use_smooth = False

    for grade in (0,1):
        armor, gloves, pants, boots = (pieces.setdefault(f"{slot}_G{grade}",[])
                                      for slot in ("Armor","Gloves","Pants","Boots"))
        group, bone, name = armor, "spine", "Doublet"
        shell([(920,165,113),(1030,162,116),(1160,186,124),(1290,212,123),
               (1360,201,112),(1415,137,88),(1450,64,60)],"leather" if grade else "g0_leather")
        shell([(1410,69,67),(1510,58,56)],"skin")
        if grade:
            name = "Backplate"
            rear_panel([(-146,94,1210),(0,135,1255),(146,94,1210),
                        (100,110,1084),(0,127,1052),(-100,110,1084)],
                       "teal","gold",57,.86)
            rear_panel([(-171,93,1230),(-128,104,1378),(0,132,1324),
                        (128,104,1378),(171,93,1230),(126,124,1165),
                        (0,164,1199),(-126,124,1165)],"teal","gold",66,.89)
            name = "Doublet"
            for z,w,d in ((1110,163,126),(1190,182,135),(1270,194,144)):
                panel([(0,-d,z+35),(w,-75,z+109),(w-14,-83,z-4),
                       (w*.55,-d,z-54),(0,-d-8,z-78),(-w*.55,-d,z-54),
                       (14-w,-83,z-4),(-w,-75,z+109)],"teal","gold",.91)
            shell([(991,180,131),(1010,182,132),(1045,174,128)],"teal_dark")
        else:
            panel([(-83,-112,1404),(0,-120,1360),(83,-112,1404),(51,-130,1260),
                   (59,-124,989),(-59,-124,989),(-51,-130,1260)],"eye_white","g0_trim")
            for z in range(1090,1331,44):
                for sign in (-1,1):
                    tube((sign*34,-145,z),(-sign*34,-145,z+30),4,"g0_trim")
                    tube((sign*34,-139,z),(sign*34,-149,z),7,"leather")
        # A broad shoulder sling with leather keepers and three cartridge cases.
        depth = -174 if grade else -151
        panel([(83,depth,1313),(119,depth,1264),(196,-68,1363),
               (147,-75,1410)],"leather","g0_trim")
        panel([(-168,-74,1030),(-198,-47,1081),(-106,depth,1165),
               (-73,depth,1101)],"leather","g0_trim")
        box((0,depth+6,1202),(157,13,39),"g0_trim",-.61)
        for j in (-1,0,1):
            center = Vector((j*57,depth-22,1202+j*40))
            axis = Vector((-.51,0,.86))
            for lo,hi,r,tint in ((-66,66,23,"leather"),(-55,-39,25,"glow" if grade else "gold"),
                                 (39,55,25,"glow" if grade else "gold"),(-32,32,27,"g0_trim"),
                                 (61,68,24,"gold")):
                tube(center+lo*axis,center+hi*axis,r,tint)

        group, name = pants, "Belt"
        if grade:
            name = "PanelRear"
            for sign in (-1,1):
                rear_panel([(sign*x,y,z) for x,y,z in
                            ((54,123,937),(167,73,937),(236,91,648),
                             (133,159,662),(86,162,730))],
                           "teal_dark","teal",51,.86)
            rear_panel([(-72,127,937),(72,127,937),(88,174,642),
                        (0,190,595),(-88,174,642)],"teal_dark","teal",31,.90)
            name = "Belt"
        shell([(798,144,99),(867,186,116),(967,170,114)],"g0_trim")
        shell([(918,182,137),(928,190,144),(987,185,142),(997,177,132)],"leather")
        box((0,-151,958),(54,14,35),"gold")
        box((0,-163,958),(39,7,22),"g0_trim")
        box((-25,-172,958),(27,4,5),"gold")
        for sign, side in ((-1,"L"),(1,"R")):
            group, bone, name = pants, "spine", "Panel"
            if grade:
                panel([(sign*x,y,z) for x,y,z in [(5,-132,933),(142,-118,938),
                       (218,-131,659),(130,-165,605),(36,-172,637)]],"teal_dark","teal")
                panel([(sign*x,y,z) for x,y,z in [(159,-104,933),(202,-45,930),
                       (265,-53,712),(223,-104,686)]],"teal","g0_trim")
            else:
                panel([(sign*x,y,z) for x,y,z in [(6,-130,935),(149,-107,937),
                       (182,-120,799),(76,-141,767),(26,-149,805)]],"eye_white","g0_trim")
            name = "Pouch"
            box((sign*130,-121,923),(43,32,57),"g0_trim")
            box((sign*130,-148,943),(44,12,30),"leather")
            tube((sign*130,-157,932),(sign*130,-167,932),8,"gold")
            bone, name = "thigh_"+side,"Breeches"
            hip,knee = joints[bone]
            wrap(hip,knee,[(-.07,88),(.16,100),(.54,90),(.82,75),(.88,80),
                           (.94,73),(1.09,65)],"leather" if grade else "g0_leather")
            wrap(hip,knee,[(.72,82),(.76,83),(.78,79)],"g0_trim")

            group, bone, name = armor,"spine","Pauldron_"+side
            x = sign*237
            if grade:
                shell([(1297,117,115),(1322,121,119),(1376,105,102),
                       (1421,65,68),(1435,26,32)],"teal",x,0,-sign*.29)
                shell([(1285,114,112),(1292,125,124),(1312,125,123),
                       (1318,119,118)],"gold",x,0,-sign*.29)
                shell([(1271,102,105),(1289,112,112)],"teal_dark",x,0,-sign*.29)
                for y in (-1,1):
                    tube((sign*165,y*98,1317),(sign*172,y*91,1378),9,"gold")
                    tube((sign*172,y*91,1378),(sign*185,y*53,1430),9,"gold")
                    tube((sign*185,y*53,1430),(sign*190,0,1441),9,"gold")
            else:
                shell([(1306,85,91),(1354,91,92),(1394,56,66),(1400,24,35)],
                      "leather",x,0,-sign*.28)
                for i in range(6):
                    tube((x-30+i*11,-90,1342),(x-25+i*11,-90,1353),2,"g0_leather")
            bone, name = "upper_arm_"+side,"Sleeve"
            shoulder,elbow = joints[bone]
            wrap(shoulder,elbow,[(-.12,66),(.22,82),(.63,72),(.79,67),(1.04,55)],
                 "leather" if grade else "eye_white")
            for t in (.67,.78):
                wrap(shoulder,elbow,[(t,70),(t+.04,76),(t+.105,71)],
                     "teal" if grade else "eye_white")
            wrap(shoulder,elbow,[(.88,72),(.93,69)],"gold" if grade else "g0_leather")

            group, bone, name = gloves,"forearm_"+side,"Bracer"
            elbow,wrist = joints[bone]
            wrap(elbow,wrist,[(-.12,53),(.27,61),(.99,42),(1.08,39)],"skin")
            wrap(elbow,wrist,[(.94,51),(1.1,50),(1.2,45)],"g0_trim")
            if grade:
                wrap(elbow,wrist,[(.13,77),(.24,80),(.83,58),(.97,58)],"teal")
                for t,r in ((.13,82),(.86,62)):
                    wrap(elbow,wrist,[(t,r),(t+.09,r)],"gold")
                for t in (.34,.48,.62):
                    wrap(elbow,wrist,[(t,82-27*t),(t+.035,82-27*t)],"teal_dark")
            else:
                for t in (.42,.56,.7,.84):
                    wrap(elbow,wrist,[(t,68-t*21),(t+.11,67-t*21)],"leather")
            name = "Hand_"+side
            x = sign*130
            box((x,-313,1097),(48,41,40),"g0_trim")
            for j in range(4):
                dx = x-33+j*22
                tube((dx,-333,1108),(dx,-362,1080),12,"leather")
                tube((dx,-362,1080),(dx,-338,1050),11,"g0_trim")
            tube((x-sign*39,-314,1112),(x-sign*52,-344,1081),16,"leather")

            group, bone, name = boots,"calf_"+side,"Greave"
            knee,ankle = joints[bone]
            x = ankle.x*1000
            wrap(ankle,knee,[(-.06,62),(.22,66),(.58,78),(.88,82),(1.11,64)],"leather")
            wrap(ankle,knee,[(.9,82),(.97,79),(1.08,77),(1.13,71)],"g0_trim")
            for t,r in ((.16,71),(.68,85),(.86,88)):
                wrap(ankle,knee,[(t,r),(t+.07,r)],"g0_trim")
            if grade:
                panel([(x+dx,y,z) for dx,y,z in [(-81,-57,424),(0,-92,463),(81,-57,424),
                       (54,-69,189),(0,-87,154),(-54,-69,189)]],"teal","gold")
                panel([(x+dx,-101,z) for dx,z in [(-30,393),(0,420),(30,393),(0,353)]],"glow","gold",.64)
            else:
                for i in range(6):
                    z = 166+36*i
                    for direction in (-1,1):
                        dx = direction*31
                        tube((x+dx,-70-i*3,z),(x-dx,-73-i*3,z+31),4,"g0_trim")
                        tube((x+dx,-65-i*3,z),(x+dx,-75-i*3,z),6,"gold")
            name = "Boot_"+side
            shell([(9,79,132),(16,86,139),(39,86,139),(45,83,136)],"g0_trim",x,-54)
            shell([(38,81,132),(76,80,129),(99,73,114),(129,59,76)],"leather",x,-49)
            shell([(39,76,69),(66,75,68),(88,68,60),(103,46,36)],
                  "teal" if grade else "g0_leather",x,-125)
            shell([(39,78,70),(48,78,70)],"gold" if grade else "g0_trim",x,-125)
            for i in range(3):
                tube((x-48,-97+i*12,113+i*6),(x+48,-97+i*12,113+i*6),5,
                     "teal_dark" if grade else "g0_trim")
    return pieces
