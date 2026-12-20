"""Rifle class gear based on the leather scout and teal Vanguard references."""
import math
from mathutils import Vector


def build(gear, parts, joints):
    """Return the common/G1 pieces and the separate G0 costume pieces."""
    g1, g0 = [], []
    replaced = ("Helmet", "BrowPlate", "Goggle", "WingRoot", "Feather", "Chest", "Gorget", "Collar",
                "Skirt", "Tabard", "Cape", "Backpack", "EnergyCell", "CellCap", "Pauldron",
                "Bracer", "Greave", "Knee", "Calf", "Rifle")
    for obj, tint, bone in parts:
        if not obj.name.startswith(replaced) and bone != "rifle":
            g1.append((obj, tint, bone))

    def place(set_, obj, colour, bone):
        set_.append((obj, gear.colour(colour), bone))

    def box(set_, name, loc, half, colour, bone, bevel=0.005):
        place(set_, gear.box(name, loc, half, bevel), colour, bone)

    def tube(set_, name, start, end, radius, colour, bone, sides=8):
        place(set_, gear.limb(name, start, end, ((0, radius), (1, radius)), sides), colour, bone)

    def plate(set_, name, outline, y, colour, bone, edging="gold"):
        """A narrow metal/leather border and a beveled raised center."""
        cx = sum(x for x, _ in outline) / len(outline)
        cz = sum(z for _, z in outline) / len(outline)
        rings = [[(cx + (x-cx)*scale, y+depth, cz + (z-cz)*scale)
                  for x, z in outline] for scale, depth in ((1.0, 0.008), (1.0, -0.003), (0.82, -0.015))]
        verts = [point for ring in rings for point in ring]
        n = len(outline)
        faces = [(r*n+i, r*n+(i+1)%n, (r+1)*n+(i+1)%n, (r+1)*n+i) for r in range(2) for i in range(n)]
        faces.extend((tuple(range(n-1, -1, -1)), tuple(range(2*n, 3*n))))
        shell = gear.raw(name + "Rim", verts, faces)
        for polygon in shell.data.polygons:
            polygon.use_smooth = False
        place(set_, shell, edging, bone)
        inner = [(cx + (x-cx)*0.82, y-0.016, cz + (z-cz)*0.82) for x,z in outline]
        face = gear.raw(name, inner, [tuple(range(n))])
        if face.data.polygons[0].normal.y > 0:
            face.data.polygons[0].flip()
        place(set_, face, colour, bone)

    # The leather cap and octagonal goggles are visible with either loadout.
    place(g1, gear.ball("ScoutCap", (0, 0.016, 1.682), (0.122, 0.127, 0.086)), "leather", "head")
    box(g1, "ScoutGoggleBridge", (0, -0.132, 1.697), (0.093, 0.014, 0.012), "leather", "head")
    for side in (-1, 1):
        x = side*0.053
        outline = [(x+0.036*math.cos(math.tau*i/8), 1.706+0.037*math.sin(math.tau*i/8)) for i in range(8)]
        plate(g1, f"ScoutGoggle{side}", outline, -0.145, "teal", "head")
        for i in range(4):
            z = 1.454 - i*0.023
            braid_x = side*(0.059+0.003*i)
            tube(g1, f"ScoutBraidRidge{side}_{i}", (braid_x-0.017,-0.151-0.005*i,z+0.006),
                 (braid_x+0.017,-0.151-0.005*i,z-0.006), 0.010, "leather", "head", 6)
    from rifle_gear_lods import build as build_lod, goggle_straps
    g1.extend(goggle_straps(gear))
    g1.extend(build_lod(gear, joints, 0))

    # Layered G1 breastplate and a cloth split below the belt.
    for i, (z, width, y) in enumerate(((1.16, 0.158, -0.116), (1.26, 0.188, -0.131), (1.35, 0.178, -0.138))):
        outline = [(-width, z+0.054), (-width, z-0.014), (-width*0.65, z-0.067),
                   (width*0.65, z-0.067), (width, z-0.014), (width, z+0.054), (0,z+0.025)]
        plate(g1, f"VanguardChest{i}", outline, y, "teal", "spine")
    for sign, label in ((-1, "L"), (1, "R")):
        shoulder, elbow = (joints[key][0] for key in (f"upper_arm_{label}", f"forearm_{label}"))
        center = shoulder + Vector((sign*0.022, 0, 0.035))
        rows = [((center.x, center.y, center.z+z), (w, 0, 0), (0, d, 0))
                for z,w,d in ((-0.051,0.102,0.102), (-0.014,0.112,0.111), (0.054,0.078,0.075), (0.085,0.038,0.044))]
        dome = gear.loft(f"PauldronScout_{label}", rows, 10)
        for polygon in dome.data.polygons:
            polygon.use_smooth = False
        place(g1, dome, "teal", "spine")
        x,z = center.x,center.z
        plate(g1, f"PauldronRimScout_{label}", [(x-0.105,z+0.011),(x-0.091,z-0.052),(x-0.049,z-0.083),
              (x+0.060,z-0.078),(x+0.107,z-0.043),(x+0.104,z+0.011),(x+0.050,z-0.016),(x-0.065,z-0.018)],
              -0.100, "teal_dark", "spine")
        # Front skirt panels leave the two legs free to separate while moving.
        panel = [(sign*x,z) for x,z in ((0.022,0.932),(0.150,0.950),(0.216,0.680),(0.131,0.626),(0.055,0.657))]
        plate(g1, f"PanelScout_{label}", panel, -0.162, "teal_dark", "spine", "teal")

        # G0 rolled linen sleeves and wrist wraps.
        wrist = joints[f"forearm_{label}"][1]
        arm = f"upper_arm_{label}"
        forearm = f"forearm_{label}"
        place(g0, gear.limb(f"ScoutSleeve_{label}", shoulder, elbow,
              ((-0.18,0.060),(0.12,0.078),(0.72,0.065),(0.89,0.060)), 12), "eye_white", arm)
        place(g0, gear.limb(f"ScoutSleeveRoll_{label}", shoulder, elbow, ((0.76,0.067),(0.97,0.063)), 12), "eye_white", arm)
        place(g0, gear.limb(f"ScoutForearm_{label}", elbow, wrist, ((-0.05,0.052),(0.30,0.058),(1.05,0.039)), 12), "skin", forearm)
        for i in range(3):
            place(g0, gear.limb(f"ScoutWrap{i}_{label}", elbow, wrist, ((0.49+i*0.13,0.053),(0.57+i*0.13,0.052)), 10), "leather", forearm)
        hand = wrist + (wrist-elbow).normalized()*0.039
        place(g0, gear.ball(f"Hand_Scout_{label}", hand, (0.047,0.052,0.050)), "g0_trim", forearm)
        # Fitted leggings, boot cuffs, soles, and laces.
        hip,knee = joints[f"thigh_{label}"]
        ankle = joints[f"calf_{label}"][1]
        place(g0, gear.limb(f"ScoutTrouser_{label}", hip, knee, ((-0.05,0.080),(0.40,0.082),(1.05,0.064)), 12),
              "g0_leather", f"thigh_{label}")
        for set_, tint in ((g0, "leather"), (g1, "teal_dark")):
            # The narrow lining continues under the trouser cuff through a bent knee.
            shaft = ((-0.04,0.065), (0.30,0.071), (0.81,0.082), (0.87,0.085),
                     (0.91,0.059), (1.13,0.055))
            place(set_, gear.limb(f"ScoutBootShaft_{label}", ankle, knee, shaft, 12),
                  tint, f"calf_{label}")
        box(g0, f"Boot_Scout_{label}", (ankle.x,ankle.y-0.054,0.057), (0.076,0.124,0.055), "g0_trim", f"calf_{label}", 0.022)
        for i in range(3):
            calf = ankle.lerp(knee, 0.29+i*0.13)
            tube(g0, f"ScoutLace{i}_{label}", (calf.x-0.027,calf.y-0.072,calf.z-0.013),
                 (calf.x+0.027,calf.y-0.072,calf.z+0.013), 0.005, "g0_leather", f"calf_{label}", 5)
        for name, anchor, owner, width, height in (
            ("ScoutGreave", ankle.lerp(knee,0.55), f"calf_{label}", 0.080, 0.105),
            ("ScoutBracer", elbow.lerp(wrist,0.65), forearm, 0.065, 0.086)):
            x,z = anchor.x,anchor.z
            plate(g1, f"{name}_{label}", [(x-width,z+height),(x+width,z+height),(x+width*0.72,z-height),
                  (x,z-height*1.12),(x-width*0.72,z-height)], anchor.y-0.069, "teal", owner)

    # The travel vest uses the same fitted core as the plate set.
    torso = [(0.92,0.165,0.115),(1.04,0.158,0.115),(1.19,0.191,0.121),(1.32,0.209,0.117),
             (1.41,0.146,0.092),(1.46,0.067,0.061)]
    for set_, tint in ((g0, "g0_leather"), (g1, "leather")):
        place(set_, gear.body_loft("ScoutTorso", torso), tint, "spine")
    plate(g0, "ScoutLinenFront", [(-0.057,1.39),(-0.050,1.22),(-0.055,1.015),(0.060,1.015),(0.047,1.22),(0.060,1.39)],
          -0.123, "eye_white", "spine", "g0_trim")
    for i in range(4):
        z = 1.076 + 0.065*i
        tube(g0, f"ScoutVestLacing{i}", (-0.038,-0.149,z-0.012),(0.038,-0.149,z+0.012),0.006,"leather","spine",5)
    place(g0, gear.body_loft("NkPelvis", [(0.98,0.164,0.113),(0.87,0.176,0.115),(0.79,0.137,0.095)]),
          "g0_leather", "spine")
    place(g0, gear.body_loft("NkBelt", [(0.928,0.173,0.125),(0.982,0.174,0.125)]), "g0_trim", "spine")
    box(g0, "Buckle_Scout", (0,-0.137,0.956),(0.041,0.012,0.023),"gold","spine")
    box(g0, "Buckle_ScoutInset", (0,-0.150,0.956),(0.028,0.004,0.013),"g0_trim","spine")
    for sign in (-1,1):
        box(g0, f"Pouch_Scout{sign}", (sign*0.121,-0.119,0.923),(0.040,0.028,0.049),"leather","spine",0.010)
        box(g0, f"Pouch_ScoutStud{sign}", (sign*0.121,-0.149,0.937),(0.008,0.005,0.009),"gold","spine")
        flap = [(sign*x,z) for x,z in ((0.011,0.937),(0.145,0.936),(0.166,0.798),(0.078,0.779),(0.025,0.810))]
        plate(g0, f"PanelScoutLinen{sign}", flap, -0.126, "eye_white", "spine", "g0_trim")

    # Shared diagonal harness, with small decorative energy cells on G1.
    for set_, tint in ((g0, "g0_trim"), (g1, "leather")):
        tube(set_, "ScoutHarness", (-0.126,-0.120,1.38),(0.140,-0.120,1.08),0.029,tint,"spine",6)
    for i in range(3):
        x, z = -0.061+i*0.065, 1.23-i*0.044
        tube(g1, f"ScoutCell{i}", (x-0.023,-0.171,z-0.045),(x+0.019,-0.177,z+0.045),0.021,"glow","spine")
        tube(g1, f"ScoutCellWrap{i}", (x-0.012,-0.174,z-0.025),(x+0.008,-0.175,z+0.025),0.025,"leather","spine")

    # Purely decorative energy skin. The existing grip origin and rig apply.
    bone = "rifle"
    box(g1, "CoilSkinStock", (0,0.103,1.046),(0.036,0.101,0.066),"leather",bone,0.020)
    box(g1, "CoilSkinStockCap", (0,0.197,1.046),(0.041,0.015,0.071),"gold",bone,0.010)
    box(g1, "CoilSkinGrip", (0,-0.06,1.020),(0.027,0.035,0.063),"leather",bone,0.012)
    box(g1, "CoilSkinReceiver", (0,-0.211,1.09),(0.064,0.154,0.070),"teal_dark",bone,0.025)
    for x in (-0.065,0.065):
        box(g1, f"CoilSkinLight{x}", (x,-0.229,1.090),(0.006,0.110,0.026),"glow",bone,0.004)
    tube(g1, "CoilSkinSpine", (0,-0.30,1.09),(0,-0.943,1.09),0.030,"teal_dark",bone,10)
    tube(g1, "CoilSkinCell", (0,-0.092,1.204),(0,-0.397,1.204),0.043,"teal",bone,10)
    for y in (-0.094,-0.239,-0.393):
        tube(g1, f"CoilSkinCellBand{y}", (0,y-0.017,1.204),(0,y+0.017,1.204),0.051,"gold",bone,10)
    tube(g1, "CoilSkinCellLens", (0,-0.383,1.204),(0,-0.414,1.204),0.034,"glow",bone,10)
    for i,y in enumerate((-0.532,-0.676,-0.820)):
        place(g1, gear.base.add_part("torus", f"CoilSkinHalo{i}", (0,y,1.09), (1,1,1),
              rot=(math.pi/2,0,0), major_radius=0.055, minor_radius=0.009), "glow", bone)
    place(g1, gear.limb("CoilSkinCrystal", (0,-0.869,1.09),(0,-1.088,1.09),
          ((0,0.032),(0.39,0.053),(1,0.002)), 5), "teal", bone)
    return g1, g0
