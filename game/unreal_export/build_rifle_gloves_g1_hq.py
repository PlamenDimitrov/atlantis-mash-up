"""Blender background build: --python game/unreal_export/build_rifle_gloves_g1_hq.py -- rifle"""
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from build_rifle_armor_g1_hq import Armor, GEAR_DIR, ROOT, g, make_colored_mesh

V = Vector
NAME = "rifle_male_gloves_g1_hq"
DIGITS = ("index", "middle", "ring", "pinky", "thumb")
FINGER_SCALE = .74


def grip_space(joints):
    """Convert the existing G1 fantasy rifle's authoring coordinates to Manny."""
    forward, up = (V(axis).normalized() for axis in g.mt.HOLD["rifle"])
    up = (up-forward*up.dot(forward)).normalized()
    def basis(direction, vertical):
        return Matrix((direction, vertical, direction.cross(vertical))).transposed()
    rotation = basis(forward,up) @ basis(V((0,-1,0)),V((0,0,1))).transposed()
    anchor = (joints["hand_r"]+g.mt.GRIP_OFFSET)*1000
    origin = g.mt.OLD_GRIP["rifle"]*1000
    return rotation, lambda point: anchor+rotation@(V(point)-origin)


def right_finger_pose(joints):
    _, to_world = grip_space(joints)
    fingers = {}
    for finger,z in zip(DIGITS[:4],(1004,990,976,963)):
        for i,point in enumerate(((-39,-78,z),(-30,-107,z),(-7,-109,z)),1):
            fingers[f"{finger}_{i}"] = to_world(point)
    for i,point in enumerate(((-49,-14,1052),(-31,-13,1063),(-10,-13,1069)),1):
        fingers[f"thumb_{i}"] = to_world(point)
    return fingers


def fit_glove_rig():
    """Keep the original Manny digit chains in the armor's fitted armature."""
    old = g.mt.old_joints()
    arm = g.mt.import_manny()
    digits = [(bone.name, bone.parent.name, bone.matrix_local.copy(), bone.length)
              for bone in arm.data.bones
              if re.fullmatch(r"(?:index|middle|ring|pinky|thumb)_(?:metacarpal|0[1-3])_[lr]", bone.name)]
    hands = {side: arm.data.bones[f"hand_{side}"].head_local.copy() for side in "lr"}
    joints = g.mt.fit_skeleton(arm, old)
    right_pose = right_finger_pose(joints)
    if len(digits) != 38:
        raise RuntimeError(f"Expected Manny's 38 finger and metacarpal bones, got {len(digits)}")
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    pending = digits[:]
    while pending:
        previous = len(pending)
        for item in pending[:]:
            name, parent, matrix, length = item
            bones = arm.data.edit_bones
            if parent not in bones:
                continue
            side = name[-1]
            bone = bones.new(name)
            bone.parent = bones[parent]
            matrix.translation = joints[f"hand_{side}"] + (matrix.translation-hands[side])*FINGER_SCALE
            digit = name.removesuffix("_r").replace("_0","_")
            if side == "r" and digit in right_pose:
                matrix.translation = right_pose[digit]/1000
            bone.matrix = matrix
            bone.length = length*FINGER_SCALE
            pending.remove(item)
        if len(pending) == previous:
            raise RuntimeError("Missing a parent in Manny's finger rig")
    bpy.ops.object.mode_set(mode="OBJECT")
    joints.update({name: arm.data.bones[name].head_local.copy() for name, *_ in digits})
    return arm, joints


class Gloves(Armor):
    def __init__(self):
        super().__init__()
        self.weights = []
        self.bone = "pelvis"

    def vertex(self, point):
        index = super().vertex(point)
        self.weights.append({self.bone: 1.0})
        return index

    def rows(self, rings, tones, weights):
        first = len(self.vertices)
        self.loft(rings, tones)
        for row, bone_weights in enumerate(weights):
            for index in range(first+row*len(rings[0]), first+(row+1)*len(rings[0])):
                self.weights[index] = bone_weights

    def oval(self, center, across, normal, width, depth, sides):
        return [center + across*width*math.cos(math.tau*i/sides)
                + normal*depth*math.sin(math.tau*i/sides) for i in range(sides)]

    def plate_on_hand(self, points, normal, color="teal", inset=.82, thickness=3):
        center = sum(points, V())/len(points)
        rings = [[center.lerp(p,k)+normal*d for p in points]
                 for k,d in ((.97,-thickness),(1,0),(inset,thickness))]
        self.loft(rings, ["g0_trim","gold"], caps=False)
        n = len(points)
        end = len(self.vertices)
        self.face(range(end-3*n,end-2*n), "g0_trim")
        self.face(range(end-n,end), color)

    def hand(self, joints, side, distant):
        first_vertex = len(self.vertices)
        hand, forearm = f"hand_{side}", f"lowerarm_{side}"
        wrist, elbow = (joints[k]*1000 for k in (hand,forearm))
        pts = {f"{finger}_{i}": joints[f"{finger}_0{i}_{side}"]*1000
               for finger in DIGITS for i in range(1,4)}
        knuckles = [pts[f"{finger}_1"] for finger in DIGITS[:4]]
        mid = sum(knuckles,V())/4
        along = (mid-wrist).normalized()
        across = (knuckles[-1]-knuckles[0]).normalized()
        across = (across-along*across.dot(along)).normalized()
        dorsal = along.cross(across).normalized()
        if dorsal.x*(1 if side=="l" else -1)<0:
            dorsal.negate()
        if side == "r":
            grip_axes, from_grip = grip_space(joints)
            along = grip_axes@V((0,-1,0))
            across = grip_axes@V((0,0,-1))
            dorsal = grip_axes@V((-1,0,0))
        cuff_axis = (wrist-elbow).normalized()
        cuff_cross = across-cuff_axis*across.dot(cuff_axis)
        cuff_cross.normalize()
        cuff_back = cuff_axis.cross(cuff_cross).normalized()
        if cuff_back.dot(dorsal)<0:
            cuff_back.negate()
        self.bone = forearm
        if distant:
            profile = ((-.04,55,50),(1.095,29,25))
            tones = "leather"
        else:
            profile = ((-.045,53,48),(.09,56,52),(.36,51,48),(.64,45,43),
                       (.79,40,37),(.83,42,38),(.91,39,35),(1.055,29,25))
            tones = ["leather","leather","leather","leather","g0_trim","leather","leather"]
        rings = [self.oval(elbow.lerp(wrist,t),cuff_cross,cuff_back,w,d,4 if distant else 10)
                 for t,w,d in profile]
        if side == "r":
            # Cut back the inner edge of the articulated cuff alongside the stock.
            origin = from_grip((0,0,0))
            to_grip = grip_axes.transposed()
            for ring in rings:
                for i,point in enumerate(ring):
                    local=to_grip@(point-origin)
                    if -26 < local.y < 208 and 975 < local.z < 1118:
                        local.x=min(local.x,-38 if local.y>=0 else -31)
                        ring[i]=from_grip(local)
        self.loft(rings,tones)
        palm = from_grip((-50,-53,998)) if side=="r" else wrist.lerp(mid,.55)
        self.bone = hand
        if distant:
            tip = sum((pts[f"{f}_3"] for f in DIGITS[:4]),V())/4
            hand_rings = ([self.oval(from_grip((-53,-21,1023)),across,dorsal,16,12,4),
                           self.oval(from_grip((-51,-72,984)),across,dorsal,30,14,4),
                           self.oval(from_grip((-34,-112,984)),across,dorsal,28,8,4)]
                          if side=="r" else
                          [self.oval(wrist,across,dorsal,27,24,4),self.oval(mid,across,dorsal,36,23,4),
                           self.oval(tip,across,dorsal,29,15,4)])
            self.rows(hand_rings, "leather", [{hand:1}, {hand:1}, {
                f"{finger}_02_{side}":.25 for finger in DIGITS[:4]}])
            plate_center = palm + dorsal*26
            outline = [plate_center+across*x+along*y for x,y in ((-24,-19),(23,-19),(31,25),(-27,25))]
            self.face([self.vertex(p) for p in outline],"teal")
            thumb = [pts["thumb_1"],pts["thumb_2"]+dorsal*9,pts["thumb_3"],pts["thumb_2"]-dorsal*10]
            self.bone = f"thumb_02_{side}"
            self.face([self.vertex(p) for p in thumb],"leather")
            return

        palm_rows = [
            (wrist-along*10,26,22),(wrist+along*6,28,24),(palm,35,25),(mid,36,22),
            (mid+along*8,34,17)]
        if side=="r":
            palm_rows = [(from_grip(p),w,d) for p,w,d in [
                ((-54,-16,1032),18,11),((-52,-28,1020),22,14),((-51,-49,1001),27,16),
                ((-49,-68,986),28,16),((-46,-76,984),27,13)]]
        self.rows([self.oval(c,across,dorsal,w,d,10) for c,w,d in palm_rows], "leather",
            [{forearm:.25,hand:.75},{hand:1},{hand:1},{hand:1},{hand:1}])
        center = palm+dorsal*(25 if side=="r" else 28)
        outline = [center+across*x+along*y+dorsal*d for x,y,d in [
            (-23,-22,-3),(22,-22,-3),(33,1,-1),(30,28,0),(15,39,-4),
            (-16,39,-4),(-32,26,-1),(-32,2,-1)]]
        self.plate_on_hand(outline,dorsal)
        for finger in DIGITS:
            coords = [pts[f"{finger}_{i}"] for i in range(1,4)]
            start = coords[0] - (coords[1]-coords[0]).normalized()*5
            tip = coords[-1] + (coords[-1]-coords[-2]).normalized()*(11 if finger=="thumb" else 9)
            points = [start, *coords, tip]
            radius = {"index":10.2,"middle":10.7,"ring":9.7,"pinky":8.4,"thumb":11.4}[finger]
            if side=="r":
                radius *= .78
            rings=[]
            for i,c in enumerate(points):
                axis=(points[min(i+1,4)]-points[max(i-1,0)]).normalized()
                side_axis = across-axis*across.dot(axis)
                if side_axis.length < .1:
                    side_axis = axis.orthogonal()
                side_axis.normalize()
                outward=axis.cross(side_axis).normalized()
                rings.append(self.oval(c,side_axis,outward,radius*(.65 if i==4 else 1),
                                       radius*(.62 if i==4 else .88),6))
            b1,b2,b3=(f"{finger}_0{i}_{side}" for i in range(1,4))
            self.rows(rings,"leather",[{hand:.35,b1:.65},{b1:1},{b1:.5,b2:.5},{b2:.35,b3:.65},{b3:1}])
            if finger != "thumb":
                self.bone=b1
                axis=(coords[1]-coords[0]).normalized()
                normal=dorsal-axis*dorsal.dot(axis)
                normal.normalize()
                c=coords[0].lerp(coords[1],.35)+normal*(radius*.89)
                w=radius*.64
                self.plate_on_hand([c+across*x+axis*y for x,y in ((-w,-7),(w,-7),(w,7),(-w,7))],
                                   normal,"teal_dark",.77,1.8)
        self.bone=forearm
        c=elbow.lerp(wrist,.60)+cuff_back*46
        outline=[c+cuff_cross*x+cuff_axis*y+cuff_back*(-y*.065) for x,y in
                 [(-29,-54),(22,-59),(34,-30),(31,30),(19,49),(-25,38)]]
        self.plate_on_hand(outline,cuff_back,"teal",.86,3)
        c=elbow.lerp(wrist,.82)+cuff_back*46
        strap=[c+cuff_cross*x+cuff_axis*y for x,y in ((-35,-7),(32,-7),(33,7),(-36,7))]
        self.plate_on_hand(strap,cuff_back,"leather",.91,1.7)
        buckle=[c+cuff_cross*x+cuff_axis*y+cuff_back*3 for x,y in ((6,-10),(26,-10),(26,10),(6,10))]
        self.plate_on_hand(buckle,cuff_back,"g0_trim",.67,2)
        pin=c-cuff_cross*19+cuff_back*3
        self.turned(pin-cuff_back,pin+cuff_back*3,[(0,4.7),(.7,4.7),(1,3.8)],"gold",6)
        if side=="r":
            # Keep the inner wrist and cuffs clear of the stock's raised inlays.
            origin=from_grip((0,0,0))
            to_grip=grip_axes.transposed()
            for index in range(first_vertex,len(self.vertices)):
                if self.weights[index].get(forearm,0) == 0:
                    continue
                p=to_grip@(V(self.vertices[index])-origin)
                if p.y>-30 and p.z>965:
                    p.x=min(p.x,-44 if p.y>-8 else -34)
                    self.vertices[index]=from_grip(p)

    def finish(self, name, arm, material):
        obj=make_colored_mesh(name,self.vertices,self.faces,self.colors)
        groups={}
        for index,weights in enumerate(self.weights):
            for bone,weight in weights.items():
                if bone not in groups:
                    assert bone in arm.data.bones, bone
                    groups[bone]=obj.vertex_groups.new(name=bone)
                groups[bone].add([index],weight,"REPLACE")
        assert all(abs(sum(group.weight for group in vert.groups)-1)<.00001 for vert in obj.data.vertices)
        obj.data.materials.append(material)
        g.base.attach(obj,arm)
        return obj


def render(meshes, material):
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=860
    scene.render.resolution_y=480
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Gauntlet studio")
    scene.world.color=(.20,.20,.20)
    material.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.5
    center=V((0,-13,102))
    for pos,power in (((-110,-105,173),360000),((99,-134,143),260000),((52,91,156),320000)):
        bpy.ops.object.light_add(type="AREA",location=pos)
        lamp=bpy.context.object
        lamp.data.energy=power
        lamp.data.size=96
        lamp.rotation_euler=(center-lamp.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    camera=scene.camera=bpy.context.object
    camera.data.type="ORTHO"
    camera.data.clip_end=2000
    out=ROOT/"tmp"
    out.mkdir(exist_ok=True)
    for mesh in meshes:
        for other in meshes:
            other.hide_render=other!=mesh
        for view,target,offset,scale in (
            ("front",center,V((0,-290,43)),126),
            ("side",V((44,-12,102)),V((300,-61,24)),52)):
            camera.location=target+offset
            camera.rotation_euler=(-offset).to_track_quat("-Z","Y").to_euler()
            camera.data.ortho_scale=scale
            scene.render.filepath=str(out/f"{mesh.name}_{view}.png")
            bpy.ops.render.render(write_still=True)


def main():
    g.base.clear_scene()
    arm,joints=fit_glove_rig()
    mat=bpy.data.materials.new("M_rifle_male_gear")
    mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new("ShaderNodeTexImage")
    tex.image=bpy.data.images.load(str(GEAR_DIR/"rifle_male_gear_palette.png"))
    tex.image.alpha_mode="CHANNEL_PACKED"
    tex.interpolation="Closest"
    tree.links.new(tex.outputs["Color"],tree.nodes.get("Principled BSDF").inputs["Base Color"])
    meshes=[]
    for distant in (False,True):
        gloves=Gloves()
        for side in "lr":
            gloves.hand(joints,side,distant)
        mesh=gloves.finish(NAME+("_lod2" if distant else ""),arm,mat)
        count=g.base.triangles(mesh)
        print(f"GLOVES {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices")
        assert (55<=count<=80) if distant else (1150<=count<=2500), count
        meshes.append(mesh)
    g.mt.to_centimetres(arm,meshes)
    for mesh in meshes:
        g.mt.export(str(GEAR_DIR/f"{mesh.name}.fbx"),arm,mesh)
    render(meshes,mat)


if __name__=="__main__":
    main()
