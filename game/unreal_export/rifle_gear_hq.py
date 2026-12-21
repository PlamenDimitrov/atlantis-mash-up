"""Surface details reserved for the Rifle's high-quality gear variant."""
import math
from mathutils import Vector


def detail(gear, equipped, starter, joints):
    def add(parts, obj, tint, bone):
        parts.append((obj, gear.colour(tint), bone))

    def block(parts, name, at, size, tint, bone, bevel):
        add(parts, gear.box(name, at, size, bevel), tint, bone)

    def wire(parts, name, points, radius, tint, bone, sides=6):
        """A low-profile rolled edge swept along an existing surface."""
        for i, (start, end) in enumerate(zip(points, points[1:])):
            obj = gear.limb(f"{name}{i}", start, end, ((0, radius), (1, radius)), sides)
            add(parts, obj, tint, bone)

    def pin(parts, name, pos, size, tint, bone):
        x,y,z = pos
        obj = gear.limb(name,(x,y+.002,z),(x,y-.003,z),((0,size),(.55,size),(1,size*.64)),5)
        add(parts,obj,tint,bone)

    # Fasteners follow the existing plate edges. Raised surfaces stay inside
    # the depth of the goggles, harness and shoulder pads.
    for i, (z,w,y) in enumerate(((1.16,.158,-.116),(1.26,.188,-.131),(1.35,.178,-.138))):
        for sign in (-1,1):
            wire(equipped,f"HQChestRoll{i}_{sign}_",[(sign*w*.85,y-.014,z+.038),
                 (sign*w*.85,y-.014,z-.012),(sign*w*.58,y-.015,z-.052)],.0024,"gold","spine")
            for j in range(3):
                pin(equipped,f"HQChestPin{i}_{sign}_{j}",(sign*w*.72,y-.019,z+.025-j*.022),.005,"gold","spine")
    for sign, side in ((-1,"L"),(1,"R")):
        # The helmet edge is clear at game angle and reads as inset cheek plates.
        guard=[(sign*.096,-.090,1.658),(sign*.134,-.090,1.658),
               (sign*.141,-.090,1.521),(sign*.115,-.090,1.486)]
        wire(equipped,f"HelmetHQGuardRoll_{side}_",guard,.0032,"gold","head")
        for i,z in enumerate((1.542,1.582,1.628)):
            pin(equipped,f"HelmetHQPin_{side}_{i}",(sign*.130,-.093,z),.0053,"gold","head")
        for i,(y,z) in enumerate(((-.087,1.730),(-.057,1.758),(-.019,1.778),(.021,1.790))):
            x=sign*(.095-i*.012)
            wire(equipped,f"HelmetHQDomeSeam{side}_{i}_",[(x,y,z),(x*.78,y+.016,z+.014),
                 (x*.69,y+.035,z+.018)],.0024,"teal_dark","head")
        for i in range(4):
            y=-.046+.027*i
            wire(equipped,f"HelmetHQCrestRidge{side}_{i}_",[(sign*.022,y,1.815),
                 (sign*.017,y,1.827),(sign*.009,y,1.832)],.0028,"gold","head")

        shoulder,elbow=joints[f"upper_arm_{side}"][0],joints[f"forearm_{side}"][0]
        wrist=joints[f"forearm_{side}"][1]
        x=shoulder.x+sign*.022
        z=shoulder.z+.035
        for i in range(4):
            pin(equipped,f"PauldronHQPin{side}_{i}",(x-.071+i*.047,-.111,z-.040),.007,"gold","spine")
        wire(equipped,f"PauldronHQPanel{side}_",[(x-.082,-.102,z+.004),(x-.053,-.073,z+.055),
             (x+.023,-.071,z+.061),(x+.071,-.102,z+.005)],.004,"teal_dark","spine")
        for i in range(5):
            sx=sign*(.111+i*.012)
            pin(starter,f"HQVestStud{side}_{i}",(sx,-.115,1.359-i*.044),.004,"gold","spine")

        forearm=f"forearm_{side}"
        for parts in (equipped,starter):
            at=(wrist+(wrist-elbow).normalized()*.039 if parts is starter else Vector((sign*.13,-.318,1.098)))
            # Replace the mitten with four separately shaped fingers over the palm.
            prefix="Hand_Scout_" if parts is starter else "Hand_"
            original=next(obj for obj,_,_ in parts if obj.name==prefix+side)
            parts[:]=[(obj,t,b) for obj,t,b in parts if obj!=original]
            tint="g0_trim" if parts is starter else "leather"
            block(parts,f"Hand_HQPalm_{side}",at,(.045,.036,.044),tint,forearm,.012)
            for i in range(4):
                dx=-.033+i*.022
                start=at+Vector((dx,-.020,.024))
                end=at+Vector((dx*.95,-.045,-.032+abs(i-1.5)*.004))
                finger=gear.limb(f"Hand_HQFinger{side}_{i}",start,end,((0,.012),(.38,.012),(.83,.010),(1,.007)),6)
                add(parts,finger,tint,forearm)
            thumb=gear.limb(f"Hand_HQThumb{side}",at+Vector((-sign*.031,-.010,-.022)),
                 at+Vector((-sign*.049,-.030,.015)),((0,.013),(.72,.011),(1,.007)),6)
            add(parts,thumb,tint,forearm)
            at=elbow.lerp(wrist,.75)
            wire(parts,f"HQCuff{side}_",[(at.x-.043,at.y-.049,at.z+.009),
                 (at.x,at.y-.057,at.z),(at.x+.043,at.y-.049,at.z-.009)],
                 .004,"steel" if parts is starter else "gold",forearm)

        hip,knee=joints[f"thigh_{side}"]
        ankle=joints[f"calf_{side}"][1]
        for parts in (equipped,starter):
            calf=f"calf_{side}"
            for i,t in enumerate((.33,.68)):
                at=ankle.lerp(knee,t)
                dx=.036
                wire(parts,f"HQBootStrap{side}_{i}_",[(at.x-.068,at.y-.040,at.z+.005),
                     (at.x-dx,at.y-.074,at.z),(at.x+dx,at.y-.075,at.z),(at.x+.068,at.y-.040,at.z+.008)],
                     .005,"leather",calf)
                buckle=[(at.x+sign*.020,at.y-.079,at.z+.013),(at.x+sign*.052,at.y-.079,at.z+.013),
                        (at.x+sign*.052,at.y-.079,at.z-.012),(at.x+sign*.020,at.y-.079,at.z-.012)]
                wire(parts,f"HQBootBuckle{side}_{i}_",buckle+buckle[:1],.0032,"gold",calf,5)
            width=.098 if parts is equipped else .069
            edge=[(ankle.x-width,ankle.y-.14,.035),(ankle.x-width,ankle.y-.05,.030),
                  (ankle.x-width,ankle.y+.045,.030)]
            wire(parts,f"Boot_HQSoleSeam{side}_",edge,.0038,"steel",calf)
            mid=hip.lerp(knee,.45)
            wire(parts,f"HQTrouserSeam{side}_",[(hip.x+sign*.070,hip.y-.028,hip.z-.06),
                 (mid.x+sign*.075,mid.y-.043,mid.z),(knee.x+sign*.060,knee.y-.024,knee.z+.035)],
                 .0037,"g0_trim",f"thigh_{side}")

        for i in range(3):
            y=-.533-i*.144
            for band in (-1,1):
                wire(equipped,f"HQCoilCollar{side}_{i}_{band}_",[(sign*.023,y+band*.012,1.110),
                    (sign*.031,y+band*.012,1.092),(sign*.023,y+band*.012,1.071)],.0024,"gold","rifle")
        # Inlays and fasteners are part of the fantasy skin's decorative shell.
        wire(equipped,f"HQStockInlay{side}_",[(sign*.027,.184,1.051),(sign*.034,.134,1.084),
             (sign*.034,.075,1.078),(sign*.028,.032,1.051)],.003,"gold","rifle")
        for i in range(4):
            y=-.126-i*.052
            at=(sign*.058,y,1.138)
            wire(equipped,f"HQReceiverFlute{side}_{i}_",[at,(sign*.058,y-.012,1.150),
                 (sign*.056,y-.026,1.150)],.0034,"gold","rifle")
    return equipped, starter
