"""Medic field circlet and shared Blender export. Run with -- medic, optionally --lod 1 or 2."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
if sys.argv[-1] != "medic":
    sys.argv.append("medic")
from build_rifle_armor_g1_hq import Armor, ROOT, g

GEAR = ROOT / "game/characters/medic/gear"
V = Vector
TAU = math.tau


class Piece(Armor):
    def __init__(self, lod):
        super().__init__()
        self.lod = lod
        self.fine = lod == 0
        self.n = (24,16,6)[lod]

    def rod(self, a, b, r, color, sides=6):
        self.turned(a,b,[(0,r),(1,r)],color,sides)

    def pipe(self, path, r, color, sides=7):
        rings = []
        axis = V((1,0,0))
        for i,p in enumerate(path):
            tangent = (V(path[min(i+1,len(path)-1)])-V(path[max(0,i-1)])).normalized()
            if abs(axis.dot(tangent)) > .98:
                axis = tangent.orthogonal()
            axis = (axis-tangent*axis.dot(tangent)).normalized()
            other = tangent.cross(axis)
            rings.append([V(p)+r*(axis*math.cos(TAU*k/sides)+other*math.sin(TAU*k/sides))
                          for k in range(sides)])
        self.loft(rings,color)

    def patch(self,points,color,back=False):
        points = list(map(V,points))
        normal = (points[1]-points[0]).cross(points[2]-points[0])
        if (normal.y > 0) != back:
            points.reverse()
        self.face([self.vertex(p) for p in points],color)

    def band(self,rows,colors,count):
        # Elliptical open crown follows the hairline, with a dip over the brows.
        rings = []
        for z,w,d in rows:
            ring = []
            for i in range(count):
                a = TAU*i/count
                ring.append((w*math.sin(a),20-d*math.cos(a),z-12*max(0,math.cos(a))**8))
            rings.append(ring)
        self.loft(rings,colors,False)

    def medallion(self,x,y,z,r,stone):
        self.plate([(x+r*math.cos(TAU*i/8),y,z+r*math.sin(TAU*i/8)) for i in range(8)],
                   stone,"gold",.73,9)


def build(m,joints):
    m.bone = "head"
    if m.lod == 2:
        m.band([(1610,94,105),(1620,101,110),(1653,94,102)],["bronze","leather"],10)
        m.patch([(0,-94,1648),(19,-94,1626),(0,-94,1603),(-19,-94,1626)],"gold")
        for s in (-1,1):
            m.turned((s*87,-16,1608),(s*97,-16,1608),[(0,20),(1,18)],"leather",4)
        return
    m.band([(1600,88,102),(1600,99,114),(1606,102,118),(1646,100,115),
            (1653,92,101),(1653,86,96)],["g0_trim","bronze","g0_leather","bronze","g0_trim"],m.n)
    for s in (-1,1):
        m.turned((s*81,-16,1614),(s*101,-16,1614),[(0,24),(.64,25),(.78,24),(1,20)],
                 ["leather","bronze","g0_trim"],12)
        m.turned((s*100,-16,1614),(s*104,-16,1614),[(0,12),(1,8)],"bronze",8)
        m.plate([(s*x,y,z) for x,y,z in [(12,-86,1638),(40,-80,1641),(76,-49,1643),
                (63,-64,1624),(31,-84,1613),(13,-86,1615)]],"leather","g0_trim",.85,10)
        if m.fine:
            for i in range(15):
                a = .16+i*.18
                for z in (1620,1642):
                    def stitch(t):
                        return (s*102*math.sin(t),20-118*math.cos(t),z-12*max(0,math.cos(t))**8)
                    m.rod(stitch(a),stitch(a+.082),1.1,"bronze",4)
            for x,y in [(26,-94),(46,-87),(63,-73)]:
                m.stud(s*x,y,1627,2.7)
    m.plate([(0,-91,1652),(23,-91,1625),(0,-91,1599),(-23,-91,1625)],"leather","bronze",.76,8)
    m.plate([(0,-101,1638),(10,-101,1625),(0,-101,1612),(-10,-101,1625)],"gold","g0_trim",.73,6)


def preview(mesh,mat,helm):
    scene = bpy.context.scene
    if helm:
        # The existing head is a render mannequin only, loaded after export.
        bpy.ops.import_scene.fbx(filepath=str(GEAR/"medic_female_head.fbx"),use_image_search=False)
        head = next(o for o in bpy.context.selected_objects if o.type=="MESH")
        head.data.materials.clear()
        head.data.materials.append(mat)
        for f in head.data.polygons:
            f.material_index = 0
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 720 if helm else 900
    scene.render.resolution_y = 720 if helm else 864
    scene.world = bpy.data.worlds.new("Slate")
    scene.world.color = (.19,.23,.29)
    scene.view_settings.look = "AgX - Medium High Contrast"
    center = V((0,3,159.5)) if helm else V((0,4,119))
    for pos,power,tint in [((-80,-94,88),255000,(1,.85,.67)),((92,-76,39),126000,(.68,.86,1)),
                           ((-56,96,82),240000,(.82,.94,1)),((82,116,22),155000,(1,.82,.59))]:
        bpy.ops.object.light_add(type="AREA",location=center+V(pos))
        light = bpy.context.object
        light.data.energy = power
        light.data.color = tint
        light.data.size = 94
        light.rotation_euler = (-V(pos)).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    scene.camera = camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 36 if helm else 87
    camera.data.clip_end = 1000
    for label,offset in [("front",(0,-280,15)),("side",(280,0,15)),("back",(0,280,15))]:
        camera.location = center+V(offset)
        camera.rotation_euler = (-V(offset)).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath = str(ROOT/"tmp"/(mesh.name+"_"+label+".png"))
        bpy.ops.render.render(write_still=True)


def run(slot,grade,builder):
    g.base.clear_scene()
    old = g.mt.old_joints()
    g.mt.resize([],old)
    arm = g.mt.import_manny()
    joints = g.mt.fit_skeleton(arm,old)
    mat = bpy.data.materials.new("M_medic_female_gear")
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(GEAR/"medic_female_gear_palette.png"))
    tex.image.alpha_mode = "CHANNEL_PACKED"
    tex.interpolation = "Closest"
    shader = tree.nodes.get("Principled BSDF")
    tree.links.new(tex.outputs["Color"],shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = .52
    helm = slot=="helm"
    meshes = []
    for lod in range(3):
        part = Piece(lod)
        builder(part,joints)
        name = f"medic_female_{slot}_g{grade}" + (f"_lod{lod}" if lod else "") + "_hq"
        mesh = part.finish(name,arm,mat)
        if not helm and grade==0:
            for side in ("l","r"):
                shoulder = joints["upperarm_"+side]
                axis = joints["lowerarm_"+side]-shoulder
                sleeve = mesh.vertex_groups["upperarm_"+side]
                chest = mesh.vertex_groups["spine_05"]
                for v in mesh.data.vertices:
                    if v.groups[0].group != sleeve.index:
                        continue
                    along = (v.co-shoulder).dot(axis)/axis.length_squared
                    blend = max(0,min(1,(.2-along)/.54))
                    if blend:
                        chest.add([v.index],blend,"REPLACE")
                        sleeve.add([v.index],1-blend,"REPLACE")
                        v.co.z -= .038*blend
                        v.co.x -= math.copysign(.026*blend,v.co.x)
        tris = g.base.triangles(mesh)
        print("MEDIC",name,tris,"triangles",len(mesh.data.vertices),"vertices",flush=True)
        assert tris <= (8000 if lod<2 else 80 if helm else 190)
        if helm and lod==2:
            assert tris>=60
        meshes.append(mesh)
    g.mt.to_centimetres(arm,meshes)
    selected = int(sys.argv[sys.argv.index("--lod")+1]) if "--lod" in sys.argv else 0
    mesh = meshes[selected]
    for obj in meshes:
        obj.hide_render = obj != mesh
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(GEAR/(mesh.name+".fbx")),use_selection=True,
                             apply_scale_options="FBX_SCALE_NONE",object_types={"MESH","ARMATURE"},
                             add_leaf_bones=False,bake_anim=False,path_mode="RELATIVE",embed_textures=False)
    preview(mesh,mat,helm)


if __name__=="__main__":
    run("helm",0,build)
