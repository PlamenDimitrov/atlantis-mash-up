"""Hand-built silhouettes for the modular Rifle gear, in the LOD0 authoring pose."""
import math
from mathutils import Vector


def goggle_straps(gear):
    straps = []
    for sign in (-1, 1):
        anchors = ((sign*.079,-.149,1.701),(sign*.108,-.093,1.698),(sign*.122,-.015,1.695))
        verts = [(x,y,z+height) for x,y,z in anchors for height in (-.011,.011)]
        faces = [(0,2,3,1),(2,4,5,3)]
        obj = gear.raw(f"ScoutGoggleStrap{sign}",verts,faces if sign > 0 else [f[::-1] for f in faces])
        straps.append((obj,gear.colour("leather"),"head"))
    return straps


def build(gear, joints, lod, full_detail=()):
    far = lod == 2
    hi = 12 if lod == 0 else (8 if lod == 1 else 6)
    sets = {0: [], 1: []}

    def add(grade, obj, tint, bone):
        sets[grade].append((obj, gear.colour(tint), bone))

    def loft(grade, name, rows, tint, bone, sides=hi):
        add(grade, gear.loft(name, rows, sides), tint, bone)

    def profile(grade, name, rows, tint, bone, sides=hi):
        loft(grade, name, [((x,y,z),(w,0,0),(0,d,0)) for x,y,z,w,d in rows], tint, bone, sides)

    def limb(grade, name, a, b, rings, tint, bone, sides=hi):
        add(grade, gear.limb(name,a,b,rings,sides), tint, bone)

    def block(grade, name, center, half, tint, bone):
        x,y,z = center
        dx,dy,dz = half
        verts = [(x+sx*dx,y+sy*dy,z+sz*dz) for sz in (-1,1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        add(grade, gear.raw(name, verts, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]), tint, bone)

    def panel(grade,name,outline,y,tint,bone):
        mesh = gear.raw(name, [(x,y,z) for x,z in outline], [tuple(range(len(outline)))])
        if mesh.data.polygons[0].normal.y > 0:
            mesh.data.polygons[0].flip()
        add(grade,mesh,tint,bone)

    def oval(grade,name,center,extent,tint,bone,sides=hi):
        x,y,z = center
        w,d,h = extent
        rows = [(x,y,z-h,w*.35,d*.35),(x,y,z,w,d),(x,y,z+h,w*.35,d*.35)]
        profile(grade,name,rows,tint,bone,sides)

    # The helm is shaped to wrap over the shared face, cap and goggles.
    dome = [(0,.011,1.658,.129,.126),(0,.018,1.730,.132,.133),(0,.025,1.774,.095,.105),
            (0,.029,1.801,.045,.056)]
    profile(1,"HelmetDomeScout",dome if not far else [dome[i] for i in (0,1,3)],"teal","head",hi)
    profile(1,"HelmetRimScout",[(0,.010,1.649,.133,.130),(0,.010,1.667,.134,.132)],"gold","head",hi)
    if lod == 0:
        add(1,gear.box("HelmetCrestScout",(0,.005,1.808),(.028,.075,.025),.012),"gold","head")
    else:
        block(1,"HelmetCrestScout",(0,.005,1.808),(.028,.075,.025),"gold","head")
    panel(1,"HelmetCrestInset",[(-.019,1.819),(0,1.834),(.019,1.819),(0,1.796)],-.071,"teal_dark","head")
    for sign in (-1,1):
        x=sign
        guard=[(x*.095,1.666),(x*.137,1.671),(x*.145,1.520),(x*.115,1.480),(x*.088,1.524)]
        panel(1,f"HelmetGuardRim{sign}",guard,-.087,"gold","head")
        center_x=sum(p[0] for p in guard)/len(guard)
        center_z=sum(p[1] for p in guard)/len(guard)
        panel(1,f"HelmetGuard{sign}",[(center_x+(a-center_x)*.75,center_z+(b-center_z)*.83) for a,b in guard],
              -.089,"teal","head")
    if lod == 0:
        return sets[1]

    sets[1].extend(goggle_straps(gear))
    if far:
        profile(1,"ScoutFace",[(0,-.006,1.493,.073,.092),(0,-.013,1.590,.112,.115),
                               (0,.010,1.701,.090,.098)],"skin","head",5)
        profile(1,"ScoutCap",[(0,.016,1.642,.120,.124),(0,.016,1.703,.122,.127),
                              (0,.027,1.768,.027,.039)],"leather","head",6)
    else:
        # Keep the original close-up landmarks, including the brow and layered beard.
        detailed = ("Head","Hair","Nose","Cheek_","Ear_","EyeBrow_","Beard","Mustache_")
        for obj, tint, bone in full_detail:
            if bone == "head" and obj.name.startswith(detailed):
                copy = obj.copy()
                copy.data = obj.data.copy()
                gear.bpy.context.collection.objects.link(copy)
                sets[1].append((copy,tint,bone))
        oval(1,"ScoutCap",(0,.016,1.682),(.122,.127,.086),"leather","head",12)
    if far:
        profile(1,"ScoutBeard",[(0,-.115,1.351,.026,.031),(0,-.106,1.445,.090,.061),
                                (0,-.090,1.543,.117,.072)],"beard","head",5)
        oval(1,"ScoutNose",(0,-.132,1.584),(.030,.029,.035),"skin","head",4)
    for sign in (-1,1):
        x=sign*.052
        shape=[(x+.035*math.cos(math.tau*i/hi),1.706+.036*math.sin(math.tau*i/hi)) for i in range(hi)]
        panel(1,f"ScoutGoggleRim{sign}",shape,-.148,"gold","head")
        panel(1,f"ScoutGoggle{sign}",[(x+(a-x)*.76,1.706+(b-1.706)*.76) for a,b in shape],-.151,"teal","head")
        x=sign*.042
        panel(1,f"ScoutEye{sign}",[(x-.023,1.616),(x-.012,1.632),(x+.019,1.628),(x+.019,1.607)],-.119,"eye_white","head")
        panel(1,f"ScoutPupil{sign}",[(x-.006,1.626),(x+.008,1.626),(x+.009,1.608),(x-.006,1.608)],-.122,"iris","head")
        limb(1,f"ScoutBraid{sign}",(sign*.054,-.138,1.470),(sign*.075,-.170,1.340),
             ((0,.023),(1,.020)),"beard","head",4 if far else 7)
        if not far:
            limb(1,f"ScoutBraidTie{sign}",(sign*.073,-.164,1.371),(sign*.074,-.167,1.355),
                 ((0,.024),(1,.025)),"gold","head",7)

    torso=[(0,0,.92,.165,.115),(0,0,1.04,.158,.115),(0,0,1.19,.191,.121),
           (0,0,1.32,.209,.117),(0,0,1.41,.146,.092),(0,0,1.46,.067,.061)]
    for grade in (0,1):
        profile(grade,"ScoutTorso",[torso[i] for i in ((0,1,3,5) if far else range(6))],
                "g0_leather" if grade==0 else "leather","spine",6 if far else 12)
        profile(grade,"NkPelvis",[(0,0,.79,.137,.095),(0,0,.925,.170,.123),(0,0,.980,.169,.123)],
                "g0_leather" if grade==0 else "leather","spine",6 if far else 8)
        panel(grade,"BuckleScout",[(-.042,.931),(.043,.931),(.043,.981),(-.042,.981)],-.152,"gold","spine")
        if not far:
            profile(grade,"NkBelt",[(0,0,.925,.177,.126),(0,0,.977,.177,.128)],"g0_trim","spine",8)
            for side in (-1,1):
                block(grade,f"PouchScout{side}",(side*.121,-.119,.923),(.039,.028,.049),"leather","spine")
            limb(grade,"ScoutHarness",(-.126,-.122,1.38),(.140,-.122,1.08),
                 ((0,.026),(1,.027)),"g0_trim","spine",5)
    panel(0,"ScoutLinenFront",[(-.057,1.39),(-.054,1.017),(.054,1.017),(.057,1.39)],-.127,"eye_white","spine")
    for i,(z,w,y) in enumerate(((1.16,.158,-.116),(1.26,.188,-.131),(1.35,.178,-.138))):
        border=[(-w,z+.05),(-w,z-.014),(-w*.65,z-.067),(w*.65,z-.067),(w,z-.014),(w,z+.05),(0,z+.025)]
        if not far or i == 2:
            panel(1,f"VanguardBorder{i}",border,y-.010,"gold","spine")
        panel(1,f"VanguardPlate{i}",[(x*.89,z+(h-z)*.80) for x,h in border],y-.013,"teal","spine")
    for i in range(3):
        x,z=-.061+i*.065,1.23-i*.044
        if far:
            panel(1,f"ScoutCell{i}",[(x-.025,z-.032),(x+.003,z-.037),(x+.028,z+.030),(x,z+.038)],
                  -.195,"glow","spine")
        else:
            limb(1,f"ScoutCell{i}",(x-.023,-.171,z-.045),(x+.019,-.177,z+.045),((0,.020),(1,.020)),"glow","spine",6)

    for sign,label in ((-1,"L"),(1,"R")):
        upper=f"upper_arm_{label}"
        lower=f"forearm_{label}"
        thigh=f"thigh_{label}"
        calf=f"calf_{label}"
        shoulder, elbow, wrist=joints[upper][0],joints[lower][0],joints[lower][1]
        hip,knee=joints[thigh]
        ankle=joints[calf][1]
        hand=wrist+(wrist-elbow).normalized()*.039
        for grade in (0,1):
            limb(grade,f"ScoutSleeve_{label}",shoulder,elbow,((-0.15,.058),(.22,.078),(.99,.063)),
                 "eye_white" if grade==0 else "teal_dark", upper,6 if far else 8)
            limb(grade,f"ScoutForearm_{label}",elbow,wrist,((-.05,.054),(1.05,.043)),
                 "skin" if grade==0 else "leather",lower,5 if far else 8)
            hand_tint="g0_trim" if grade==0 else "leather"
            block(grade,f"Hand_Scout_{label}",hand,(.049,.056,.052),hand_tint,lower)
            if not far and grade==0:
                limb(0,f"ScoutWrap_{label}",elbow,wrist,((.61,.055),(.95,.047)),"leather",lower,7)
            leg_profile = ((-.05,.092 if grade else .079),(1.05,.087 if grade else .065))
            if not far:
                leg_profile= (leg_profile[0],(.27,.097 if grade else .083),(.83,.089 if grade else .070),leg_profile[1])
            limb(grade,f"ScoutTrouser_{label}",hip,knee,leg_profile,
                 "leather" if grade else "g0_leather",thigh,5 if far else 10)
            boot_profile = ((-.04,.071),(.87,.085),(1.13,.055)) if far else (
                (-.04,.065),(.29,.071),(.81,.082),(.87,.085),(.92,.059),(1.13,.055))
            limb(grade,f"ScoutBootShaft_{label}",ankle,knee,boot_profile,
                 "teal_dark" if grade else "leather",calf,4 if far else 10)
            foot_half=(.107,.159,.074) if grade else (.075,.122,.054)
            block(grade,f"Boot_Scout_{label}",(ankle.x,ankle.y-.050,foot_half[2]),foot_half,"g0_trim",calf)
            x,z=ankle.x,ankle.lerp(knee,.54).z
            if grade:
                panel(1,f"GreaveTrim_{label}",[(x-.078,z+.106),(x+.078,z+.106),(x+.060,z-.102),(x-.060,z-.102)],
                      ankle.y-.085,"gold",calf)
                panel(1,f"Greave_{label}",[(x-.059,z+.084),(x+.059,z+.084),(x+.046,z-.083),(x-.046,z-.083)],
                      ankle.y-.087,"teal",calf)
        at=shoulder+Vector((sign*.022,0,.035))
        profile(1,f"PauldronScout_{label}",[(at.x,at.y,at.z-.049,.104,.099),(at.x,at.y,at.z-.013,.112,.110),
                    (at.x,at.y,at.z+.084,.038,.045)],"teal","spine",5 if far else 8)
        x,z=at.x,at.z
        panel(1,f"PauldronTrim_{label}",[(x-.103,z+.007),(x+.104,z+.007),(x+.083,z-.067),(x-.096,z-.058)],
              -.106,"gold","spine")
        for grade in (0,1):
            outline = ([(.022,.932),(.150,.950),(.216,.680),(.131,.626),(.055,.657)] if grade else
                       [(.011,.937),(.145,.936),(.166,.798),(.078,.779),(.025,.810)])
            panel(grade,f"PanelScout_{label}",[(sign*x,z) for x,z in outline],
                  -.162 if grade else -.129,"teal_dark" if grade else "eye_white","spine")
        anchor=elbow.lerp(wrist,.65)
        x,y,z=anchor
        panel(1,f"ScoutBracer_{label}",[(x-.065,z+.086),(x+.065,z+.086),(x+.046,z-.086),(x-.046,z-.086)],
              y-.070,"teal",lower)

    stock=(0,.103,1.046)
    block(1,"CoilSkinStock",stock,(.039,.107,.068),"leather","rifle")
    block(1,"CoilSkinReceiver",(0,-.211,1.09),(.062,.154,.070),"teal_dark","rifle")
    for x in (-.064,.064):
        panel_mesh=gear.raw("CoilSkinLight",[(x,y,z) for y,z in ((-.120,1.064),(-.338,1.064),(-.338,1.116),(-.120,1.116))],[(0,1,2,3)])
        if panel_mesh.data.polygons[0].normal.x*x < 0:
            panel_mesh.data.polygons[0].flip()
        add(1,panel_mesh,"glow","rifle")
    limb(1,"CoilSkinSpine",(0,-.30,1.09),(0,-.943,1.09),((0,.030),(1,.030)),"teal_dark","rifle",5 if far else 8)
    limb(1,"CoilSkinCell",(0,-.092,1.204),(0,-.402,1.204),((0,.043),(1,.043)),"teal","rifle",5 if far else 8)
    limb(1,"CoilSkinCrystal",(0,-.869,1.09),(0,-1.088,1.09),((0,.031),(.39,.052),(1,.003)),"teal","rifle",4 if far else 6)
    if not far:
        for y in (-.094,-.239,-.393):
            limb(1,f"CoilSkinCellBand{y}",(0,y-.017,1.204),(0,y+.017,1.204),((0,.050),(1,.050)),"gold","rifle",8)
        limb(1,"CoilSkinLens",(0,-.393,1.204),(0,-.414,1.204),((0,.035),(1,.035)),"glow","rifle",8)
    for i,y in enumerate((-.532,-.676,-.820)):
        # Two outward-facing, slightly offset rings keep the emissive halo readable.
        n=6 if far else 16
        verts=[(r*math.cos(math.tau*k/n), y+d, 1.09+r*math.sin(math.tau*k/n))
               for r,d in ((.046,.003),(.064,0),(.046,-.003)) for k in range(n)]
        faces=[(r*n+k,r*n+(k+1)%n,(r+1)*n+(k+1)%n,(r+1)*n+k) for r in range(2) for k in range(n)]
        add(1,gear.raw(f"CoilSkinHalo{i}",verts,faces),"glow","rifle")
    return sets[1], sets[0]
