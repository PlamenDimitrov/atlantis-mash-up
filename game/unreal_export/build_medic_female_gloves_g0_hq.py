"""Build the Medic work gloves (G0) in Blender. Run in background with -- medic.

Each hand is the rifle's solid curled fist (Gloves.fist from build_rifle_gloves_g1_hq.py): the heroes have no
finger bones, so the fingers close around the point every weapon grips. The forearm sleeve starts above the
elbow, outside the bare upper arm of the armour, so the elbow never opens. Grade 1 is built by
build_medic_female_gloves_g1_hq.py.
"""
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from build_medic_female_helm_g0_hq import GEAR, g
from build_medic_female_pants_g0_hq import Trousers, Weighted, V, material, render
from build_rifle_gloves_g1_hq import Gloves as RifleGloves

# (t along elbow -> wrist, half width along the knuckle row, half depth)
SLEEVE = [(-.08, 47, 43), (.02, 44, 40), (.3, 44, 40), (.6, 40, 36), (.85, 34, 30), (.99, 30, 27)]
SLEEVE_DISTANT = [(-.06, 47, 43), (1.0, 30, 27)]


class Gauntlets(Weighted):
    """Forearm sleeves and solid fists on the fitted Medic rig."""

    rows = RifleGloves.rows
    oval = RifleGloves.oval
    plate_on_hand = RifleGloves.plate_on_hand
    fist = RifleGloves.fist
    buckle = Trousers.buckle

    def frame(self, joints, side):
        """The wrist, the elbow and the axes Gloves.fist derives for this hand."""
        wrist, elbow = (joints[f"{key}_{side}"]*1000 for key in ("hand", "lowerarm"))
        grip = g.mt.GRIP_OFFSET*1000
        outward = V((1 if side == "l" else -1, 0, 0))
        if side == "l":
            grip = V((-grip.x, grip.y, grip.z))
        back = (outward-grip*outward.dot(grip)/grip.length_squared).normalized()
        reach = grip+back*16
        ahead, length = reach.normalized(), reach.length
        row = ahead.cross(back).normalized()          # index to little finger
        if row.y < 0:
            row.negate()
        return wrist, elbow, wrist+grip, row, back, ahead, length

    def sleeve(self, joints, side, profile, colors, sides):
        """Oval rings along the forearm: (t, half width, half depth), t from the elbow to the wrist."""
        wrist, elbow, _, row, back, _, _ = self.frame(joints, side)
        axis = (wrist-elbow).normalized()
        across = (row-axis*row.dot(axis)).normalized()
        depth = (back-axis*back.dot(axis)).normalized()
        self.bone = f"lowerarm_{side}"
        rings = [self.oval(elbow.lerp(wrist, t), across, depth, w, d, sides) for t, w, d in profile]
        self.loft(rings, colors)
        return elbow, wrist, across, depth

    def band(self, elbow, wrist, across, depth, profile, colors, sides):
        """A closed strap around the sleeve: (t, half width, half depth)."""
        rings = [self.oval(elbow.lerp(wrist, t), across, depth, w, d, sides) for t, w, d in profile]
        self.loft(rings+[rings[0]], colors, False)

    def hand(self, joints, side, grade, distant):
        wrist, elbow, hole, row, back, ahead, length = self.frame(joints, side)
        sides = 4 if distant else 10
        if distant:
            self.sleeve(joints, side, SLEEVE_DISTANT, "g0_leather" if grade == 0 else "leather", sides)
        elif grade == 0:
            self.sleeve(joints, side, SLEEVE, "g0_leather", sides)
        else:
            # Flared bell cuff, then a green bracer with gold edges over the leather sleeve.
            self.sleeve(joints, side, [(-.1, 58, 52), (-.06, 60, 54), (0, 50, 45), (.06, 44, 40), (.22, 43, 39),
                                       (.26, 48, 44), (.66, 43, 39), (.70, 46, 42), (.74, 40, 36), (.85, 34, 30),
                                       (.99, 30, 27)],
                        ["gold", "green", "green_dark", "leather", "gold", "green", "gold", "leather", "leather", "leather"],
                        sides)
        self.fist(wrist, side, distant, tone="g0_leather" if grade == 0 else "leather",
                  plate="leather" if grade == 0 else "green", knuckles=False)
        if distant or grade == 1:
            return
        # A wrist strap with a small brass buckle on the back of the wrist.
        elbow, wrist, across, depth = self.sleeve(joints, side, [], "g0_leather", sides) if False else (None,)*4
        wrist2, elbow2, _, row2, back2, _, _ = self.frame(joints, side)
        axis = (wrist2-elbow2).normalized()
        across = (row2-axis*row2.dot(axis)).normalized()
        depth = (back2-axis*back2.dot(axis)).normalized()
        self.bone = f"lowerarm_{side}"
        self.band(elbow2, wrist2, across, depth,
                  [(.84, 30, 26), (.865, 36, 32), (.955, 35, 31), (.98, 30, 26)],
                  ["g0_trim", "leather", "g0_trim", "g0_trim"], sides)
        self.buckle(elbow2.lerp(wrist2, .91)+depth*34, depth, .7)


def build_g0(gloves, joints):
    for side in "lr":
        gloves.hand(joints, side, 0, gloves.lod == 2)


def run(grade, builder):
    g.base.clear_scene()
    old = g.mt.old_joints()
    g.mt.resize([], old)
    arm = g.mt.import_manny()
    joints = g.mt.fit_skeleton(arm, old)
    mat = material()
    meshes = []
    for lod in (0, 2):
        gloves = Gauntlets(lod)
        builder(gloves, joints)
        mesh = gloves.finish(f"medic_female_gloves_g{grade}{'_lod2' if lod else ''}_hq", arm, mat)
        count = g.base.triangles(mesh)
        print(f"MEDIC GLOVES {mesh.name}: {count} triangles, {len(mesh.data.vertices)} vertices", flush=True)
        assert (40 <= count <= 80) if lod == 2 else (0 < count <= 5000), count
        meshes.append(mesh)
    g.mt.to_centimetres(arm, meshes)
    for mesh in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        mesh.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=str(GEAR/f"{mesh.name}.fbx"), use_selection=True,
                                 apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"},
                                 add_leaf_bones=False, bake_anim=False, path_mode="RELATIVE", embed_textures=False)
    render(meshes, mat, "gloves", (f"medic_female_armor_g{grade}_hq", f"medic_female_boots_g{grade}_hq",
                                   f"medic_female_pants_g{grade}_hq"))


if __name__ == "__main__":
    run(0, build_g0)
