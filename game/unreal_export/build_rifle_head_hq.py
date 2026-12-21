"""Run with python game/unreal_export/build_rifle_head_hq.py from the repo root."""
import math
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GEAR = ROOT / "game/characters/rifle/gear"
PARTS = ("Head", "Helm_G1")


def sculpt(g):
    from mathutils import Vector
    pieces = {"Head": [], "Helm_G1": []}
    target = pieces["Head"]

    def point(p):
        return Vector(p) / 1000

    def add(obj, color):
        target.append((obj, g.colour(color), "head"))
        return obj

    def oval(at, size, color, tilt=0):
        obj = add(g.ball(color, point(at), point(size)), color)
        obj.rotation_euler.y = math.radians(tilt)

    def form(rows, color, segments=16):
        rings = [(point((x,y,z)), point((w,0,0)), point((0,d,0)))
                 for x,y,z,w,d in rows]
        return add(g.loft(color, rings, segments), color)

    def sweep(path, color, sides=6):
        rings = []
        for i, (x,y,z,r) in enumerate(path):
            tangent = (point(path[min(i+1,len(path)-1)][:3]) -
                       point(path[max(0,i-1)][:3])).normalized()
            axis = tangent.orthogonal().normalized()
            if rings:
                axis = rings[-1][1]
                axis = (axis - tangent * axis.dot(tangent)).normalized()
            rings.append((point((x,y,z)), axis*r/1000, tangent.cross(axis)*r/1000))
        return add(g.loft(color, rings, sides), color)

    def disc(x,y,z,r,depth,color,sides=8):
        obj = add(g.limb(color, point((x,y,z)), point((x,y-depth,z)),
                         ((0,r*.91/1000),(.15,r/1000),(.82,r/1000),(1,r*.91/1000)), sides//2),color)
        for face in obj.data.polygons:
            face.use_smooth = False

    def plate(points, color, thickness):
        obj = add(g.base.mesh_part(color,[point(p) for p in points],
                  [tuple(range(len(points)))],thickness/1000),color)
        bevel = obj.modifiers.new("Edge", "BEVEL")
        bevel.width = .0016
        bevel.segments = 3
        g.bpy.ops.object.modifier_apply(modifier=bevel.name)

    oval((0,0,1600),(112,118,125),"skin")
    oval((0,16,1682),(122,127,86),"leather")
    form([(0,12,1684,124,132),(0,12,1704,123,131)],"g0_trim")
    form([(0,-125,1301,3,4),(0,-121,1360,43,33),(0,-99,1425,87,62),
          (0,-73,1490,119,84),(0,-65,1537,114,80),(0,-54,1565,99,66)],"beard")
    oval((0,-148,1518),(43,12,10),"iris")
    oval((0,-151,1512),(28,11,7),"skin")
    for sign in (-1,1):
        for j in range(5):
            x = sign*(9+j*18)
            sweep([(x,-131+j*5,1532,18),(x,-139+j*5,1470,21),
                   (x*.79,-151+j*5,1419+j*9,13),(x*.6,-147+j*5,1340+j*30,1)],
                  "beard" if j%2==0 else "leather")
        oval((sign*111,0,1601),(19,29,39),"skin")
        oval((sign*117,-21,1602),(10,9,24),"g0_leather")
        oval((sign*116,-25,1594),(7,7,12),"skin")
        oval((sign*73,-84,1589),(36,24,24),"skin")
        oval((sign*45,-107,1619),(30,16,19),"eye_white",-sign*10)
        oval((sign*39,-121,1617),(14,6,14),"iris")
        oval((sign*39-4,-127,1623),(3,2,3),"eye_white")
        sweep([(sign*11,-122,1632,5),(sign*31,-123,1640,13),
               (sign*59,-113,1647,12),(sign*85,-95,1645,3)],"g0_trim")
        sweep([(sign*2,-146,1554,15),(sign*28,-151,1558,23),
               (sign*62,-142,1548,23),(sign*91,-123,1514,3)],"leather",10)
        for j in range(3):
            sweep([(sign*14,-164,1557+j*5,2),(sign*42,-171,1546+j*6,4),
                   (sign*69,-159,1533+j*6,3),(sign*88,-133,1519,1)],"beard")
        for strand in range(3):
            braid = []
            for i in range(65):
                t = i/64
                angle = math.tau*(2.6*t+strand/3)
                braid.append((sign*(57+17*t+13*math.sin(angle)),
                              -143-24*t+9*math.sin(2*angle),1473-120*t,10))
            sweep(braid, "leather" if strand==1 else "beard")
        x = sign*74
        form([(x,-167,1341,19,18),(x,-167,1344,25,22),(x,-167,1357,25,22),
              (x,-167,1361,20,19)],"gold")
        form([(x,-167,1303,3,3),(x,-169,1327,21,19),(x,-167,1345,16,15)],"beard")
        sweep([(sign*120,15,1694,10),(sign*112,-65,1696,10),
               (sign*85,-120,1704,11),(0,-127,1704,10)],"leather")
        x = sign*54
        disc(x,-112,1706,39,26,"g0_trim")
        disc(x,-136,1706,38,12,"gold")
        disc(x,-147,1706,30,4,"teal_dark")
        disc(x,-150,1706,26,4,"teal",24)
        oval((x,-153,1706),(22,5,22),"glow")
        oval((x-8,-158,1715),(5,1,3),"eye_white")
    oval((0,-126,1585),(32,34,36),"skin")

    target = pieces["Helm_G1"]
    form([(0,10,1651,133,130),(0,15,1698,134,135),(0,16,1730,125,124),
          (0,14,1760,99,102),(0,10,1782,58,68),(0,10,1790,8,12)],"teal",24)
    form([(0,10,1650,134,131),(0,10,1654,136,132),(0,10,1664,136,132),
          (0,10,1667,133,131)],"gold",24)
    crest = [(-70,1760),(-70,1798),(-34,1834),(21,1834),(77,1791),(98,1740),(35,1773)]
    plate([(0,y,z) for y,z in crest],"gold",48)
    for sign in (-1,1):
        plate([(sign*24,y*.83,1792+(z-1792)*.74) for y,z in crest],"teal_dark",4)
        guard = [(95,-89,1659),(139,-30,1662),(132,50,1658),
                 (137,34,1531),(110,-84,1482),(94,-93,1580)]
        # Separate facets follow the temple around to the back of the ear.
        for indices in ((0,1,4,5),(1,2,3,4)):
            points = [(sign*guard[i][0],*guard[i][1:]) for i in indices]
            plate(points,"teal",9)
        for a,b in zip(guard,guard[1:]+guard[:1]):
            sweep([(sign*x,y,z,5) for x,y,z in (a,b)],"gold")
        sweep([(sign*109,-78,1645,4),(sign*120,-65,1586,5),(sign*116,-74,1514,2)],"teal_dark")
        for y,z in ((-82,1638),(-78,1520)):
            disc(sign*112,y,z,6,7,"gold")
        plate([(sign*x,y,z) for x,y,z in [(0,-130,1641),(48,-128,1660),
               (104,-99,1650),(112,-85,1717),(0,-126,1722)]],"teal_dark",8)
        sweep([(0,-139,1642,5),(sign*42,-136,1662,5),
               (sign*85,-117,1661,5),(sign*103,-92,1649,5)],"gold")
        for i in range(8):
            angle = math.tau*i/8
            disc(sign*54+33*math.cos(angle),-113,1706+33*math.sin(angle),3,9,"gold")
        sweep([(sign*86,-89,1733,3),(sign*76,-68,1761,3),
               (sign*53,-30,1783,3),(sign*36,13,1787,3)],"teal_dark")
    for size,y,color in ((22,-137,"gold"),(14,-142,"glow")):
        plate([(0,y,1674+size),(size*.78,y,1674),(0,y,1674-size),(-size*.78,y,1674)],color,6)
    # Faceted nape skirt tucked under the dome band and behind the ear guards.
    def arc(width, depth, height):
        return [(width*math.sin(angle), 10+depth*math.cos(angle), height)
                for angle in (math.radians(i*13) for i in range(-6,7))]

    def skirt(rows, color):
        vertices = [point(p) for row in rows for p in row]
        faces = [(i,i+1,i+14,i+13) for j in range(len(rows)-1)
                 for i in range(j*13,j*13+12)]
        obj = add(g.base.mesh_part("Nape",vertices,faces,.005),color)
        for face in obj.data.polygons:
            face.use_smooth = False

    skirt([arc(131,127,1655),arc(132,130,1555),arc(139,149,1500)],"teal")
    skirt([arc(140,150,1507),arc(141,152,1497)],"gold")
    for edge in (0,-1):
        sweep([(*arc(w,d,z)[edge],3) for w,d,z in
               ((131,127,1655),(132,130,1555),(140,151,1500))],"gold")
    return pieces

def export():
    sys.path.insert(0,str(Path(__file__).parent))
    import build_gear as g
    g.base.clear_scene()
    g.base.PRIMITIVE_DETAIL = 2
    old = g.mt.old_joints()
    if "--weapons" in sys.argv:
        from rifle_weapons_hq import build
        pieces = {"Weapon_G1": build(g)}
    elif "--body" in sys.argv or "--g1-back" in sys.argv:
        from rifle_body_hq import build
        pieces = build(g, old)
        if "--g1-back" in sys.argv:
            pieces = {key: pieces[key] for key in ("Armor_G1","Pants_G1")}
    else:
        pieces = sculpt(g)
    if "--helm-only" in sys.argv:
        del pieces["Head"]
    parts = [piece for group in pieces.values() for piece in group]
    g.bpy.ops.object.select_all(action="DESELECT")
    for obj, _, _ in parts:
        obj.select_set(True)
    g.bpy.context.view_layer.objects.active = parts[0][0]
    g.bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # Fit the mounted plates behind the shared goggles inside the legacy shell.
    for obj, _, _ in pieces.get("Helm_G1", []):
        for vertex in obj.data.vertices:
            p = vertex.co
            if p.y < -.080:
                p.y = -.080 + (p.y + .080) * .63
            p.z = max(1.480, min(1.834, p.z))
    g.mt.resize(parts,old)
    arm = g.mt.import_manny()
    fitted = g.mt.refit(parts,old,g.mt.fit_skeleton(arm,old))
    g.base.bind_parts(fitted)
    with tempfile.TemporaryDirectory() as work:
        g.base.PALETTE_PATH = str(Path(work)/"palette.png")
        meshes = {}
        for part, objects in pieces.items():
            name = "rifle_male_"+part.lower()+"_hq"
            meshes[name] = g.make_item(objects,name,arm)
        g.mt.to_centimetres(arm,list(meshes.values()))
        for name,mesh in meshes.items():
            assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in mesh.data.vertices)
            g.mt.export(str(GEAR/(name+".fbx")),arm,mesh)


def import_hq(folder, parts):
    subsystem = u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
    result = {}
    for part in parts:
        name = "SKM_Rifle_"+part
        destination = "/Game/Items/RifleHQ"
        path = destination+"/"+name
        original = u.load_asset(path)
        skeleton = original.skeleton
        slot = copy.copy(original.materials[0])
        ui = u.FbxImportUI()
        ui.automated_import_should_detect_type = False
        ui.mesh_type_to_import = u.FBXImportType.FBXIT_SKELETAL_MESH
        ui.skeleton = skeleton
        ui.import_mesh = True
        ui.import_animations = False
        ui.import_materials = False
        ui.import_textures = False
        ui.create_physics_asset = False
        ui.skeletal_mesh_import_data.import_mesh_lods = False
        task = u.AssetImportTask()
        task.filename = folder+"/rifle_male_"+part.lower()+"_hq.fbx"
        task.destination_path = destination
        task.destination_name = name
        task.options = ui
        task.automated = True
        task.replace_existing = True
        task.replace_existing_settings = True
        task.save = False
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh = u.load_asset(path)
        assert task.imported_object_paths and mesh.skeleton == skeleton
        mesh.set_editor_property("materials",[slot])
        if subsystem.get_lod_count(mesh) < 3:
            assert subsystem.regenerate_lod(mesh,3,True,False)
        for level,ratio in ((1,.5),(2,.25)):
            settings = f"(BaseLOD=0,NumOfTrianglesPercentage={ratio},NumOfVertPercentage={ratio},TerminationCriterion=SMTC_NumOfTriangles)"
            subsystem.set_lod_properties(mesh,level,{"ReductionSettings":settings})
        assert subsystem.regenerate_lod(mesh,3,True,False)
        counts = [subsystem.get_num_verts(mesh,i) for i in range(3)]
        assert counts[0]>counts[1]>counts[2]>0,counts
        assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
        result[part] = counts
    return result


def main():
    import inspect
    sys.path.insert(0,str(ROOT/"unreal-mcp"))
    from mcp_client import Editor
    editor = Editor()
    print(editor.call("EditorToolset.LevelToolset","GetCurrentLevel"))
    blender = Path("C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
    flags = ["--helm-only"] if "--helm-only" in sys.argv else []
    parts = ("Helm_G1",) if flags else PARTS
    if "--weapons" in sys.argv:
        flags = ["--weapons"]
        parts = ("Weapon_G1",)
    elif "--g1-back" in sys.argv:
        flags = ["--g1-back"]
        parts = ("Armor_G1","Pants_G1")
    elif "--body" in sys.argv:
        flags = ["--body"]
        parts = tuple(f"{slot}_G{grade}" for grade in (0,1)
                      for slot in ("Armor","Gloves","Pants","Boots"))
    subprocess.run([blender,"-b","--factory-startup","--python-exit-code","1",
                    "--python",__file__,"--",*flags,"rifle"],check=True,cwd=ROOT)
    print("Editor vertices LOD0, LOD1, LOD2",editor.run_python(
        "import unreal as u\nimport copy\n"+inspect.getsource(import_hq)+f"\nimport_hq({GEAR.as_posix()!r},{parts!r})"))


if __name__ == "__main__":
    if "bpy" in sys.modules:
        export()
    else:
        main()
