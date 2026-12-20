r"""The two four-legged monsters of Mount Volcanus: the Nemean Hound and the Chimera, on one shared quadruped skeleton.

Run:  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python game/unreal_export/build_beasts.py
Writes game/characters/mobs/<name>/<name>_LOD{0,1,2}.fbx (and the palette).

Both beasts use the same bones in the same places (the skeleton asset is made from the first import), so every animation of
build_beast_anims.py plays on both. The Chimera is the same size here; it is scaled up 1.35 in the game. Front is -Y, Z up.
Wings (wing_*), the goat head (head2) and the snake tail (tail_*) are bones too: the Hound leaves wings and goat head unused.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mobs_common as mc                  # noqa: E402
from mobs_common import Mob, Palette      # noqa: E402

V = Vector
# name, parent, head, tail (metres, rest pose). Right side is the left mirrored in x.
BONES = [
    ("pelvis", None, (0, 0.5, 0.78), (0, 0.3, 0.8)),
    ("spine_01", "pelvis", (0, 0.3, 0.8), (0, 0.0, 0.82)),
    ("spine_02", "spine_01", (0, 0.0, 0.82), (0, -0.25, 0.84)),
    ("spine_03", "spine_02", (0, -0.25, 0.84), (0, -0.5, 0.86)),
    ("neck_01", "spine_03", (0, -0.5, 0.86), (0, -0.65, 0.98)),
    ("neck_02", "neck_01", (0, -0.65, 0.98), (0, -0.78, 1.05)),
    ("head", "neck_02", (0, -0.78, 1.05), (0, -1.0, 1.04)),
    ("jaw", "head", (0, -0.84, 1.0), (0, -1.0, 0.95)),
    ("head2", "spine_03", (0, -0.42, 0.98), (0, -0.52, 1.18)),
    ("tail_01", "pelvis", (0, 0.5, 0.8), (0, 0.8, 0.78)),
    ("tail_02", "tail_01", (0, 0.8, 0.78), (0, 1.05, 0.72)),
    ("tail_03", "tail_02", (0, 1.05, 0.72), (0, 1.3, 0.66)),
]
for side, sx in (("l", 1), ("r", -1)):
    BONES += [
        (f"fl_upper_{side}", "spine_03", (sx * 0.17, -0.45, 0.78), (sx * 0.17, -0.45, 0.45)),
        (f"fl_lower_{side}", f"fl_upper_{side}", (sx * 0.17, -0.45, 0.45), (sx * 0.17, -0.42, 0.12)),
        (f"fl_paw_{side}", f"fl_lower_{side}", (sx * 0.17, -0.42, 0.12), (sx * 0.17, -0.55, 0.02)),
        (f"hl_upper_{side}", "pelvis", (sx * 0.17, 0.52, 0.78), (sx * 0.17, 0.62, 0.45)),
        (f"hl_lower_{side}", f"hl_upper_{side}", (sx * 0.17, 0.62, 0.45), (sx * 0.17, 0.58, 0.12)),
        (f"hl_paw_{side}", f"hl_lower_{side}", (sx * 0.17, 0.58, 0.12), (sx * 0.17, 0.47, 0.02)),
        (f"wing_{side}_01", "spine_02", (sx * 0.15, -0.3, 0.9), (sx * 0.7, -0.25, 1.1)),
        (f"wing_{side}_02", f"wing_{side}_01", (sx * 0.7, -0.25, 1.1), (sx * 1.3, -0.1, 1.15)),
    ]


def build_rig():
    """The quadruped armature (object named root, like the heroes') in metres."""
    arm_data = bpy.data.armatures.new("root")
    arm = bpy.data.objects.new("root", arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, parent, head, tail in BONES:
        b = arm_data.edit_bones.new(name)
        b.head, b.tail = V(head), V(tail)
        if parent:
            b.parent = arm_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def J(name):
    return V(next(h for n, _, h, _ in BONES if n == name))


def T(name):
    return V(next(t for n, _, _, t in BONES if n == name))


def sheet(m, verts, faces, thickness, colour, bone):
    return m._add(mc.base.mesh_part("sheet", verts, faces, thickness), colour, bone)


def legs(m, fur, paw, claw, thick=1.0):
    for s in "lr":
        for pre, up, lo, pw, rs in (("fl", 0.085, 0.06, 0.05, 1.0), ("hl", 0.1, 0.055, 0.045, 1.0)):
            a, b, c = J(f"{pre}_upper_{s}"), J(f"{pre}_lower_{s}"), J(f"{pre}_paw_{s}")
            m.limb(a, b, up * thick, lo * thick, fur, f"{pre}_upper_{s}")
            m.limb(b, c, lo * thick, pw * thick, fur, f"{pre}_lower_{s}")
            tip = T(f"{pre}_paw_{s}")
            m.cone(c, tip, pw * 1.3 * thick, pw * 1.0 * thick, paw, f"{pre}_paw_{s}", 8)
            for k in (-1, 1):
                m.cone(tip + V((k * 0.025, 0, 0.0)), tip + V((k * 0.03, -0.08 if pre == "fl" else 0.0, -0.005)) + V((0, -0.05, 0)), 0.014, 0.0, claw, f"{pre}_paw_{s}", 4)


def hound():
    pal = Palette([("fur", (46, 40, 42), 0), ("fur2", (72, 56, 52), 0), ("mane", (150, 60, 26), 0), ("ember", (255, 126, 36), 1),
                   ("tooth", (230, 224, 204), 0), ("claw", (190, 182, 160), 0), ("nose", (20, 16, 16), 0)])
    arm = build_rig()
    m = Mob("nemean_hound", pal)
    m.sphere(J("pelvis") + V((0, -0.02, 0.0)), (0.2, 0.26, 0.2), "fur", "pelvis")
    m.sphere(V((0, 0.12, 0.82)), (0.2, 0.28, 0.19), "fur", "spine_01")
    m.sphere(V((0, -0.14, 0.84)), (0.21, 0.27, 0.2), "fur", "spine_02")
    m.sphere(V((0, -0.38, 0.86)), (0.24, 0.26, 0.24), "fur2", "spine_03")                      # deep chest
    m.sphere(V((0, -0.56, 0.95)), (0.2, 0.2, 0.22), "mane", "neck_01")                         # mane of embers
    m.cone(J("neck_01"), J("neck_02"), 0.16, 0.13, "fur", "neck_01", 10)
    m.cone(J("neck_02"), J("head"), 0.13, 0.12, "fur", "neck_02", 10)
    h = J("head")
    m.sphere(h + V((0, -0.06, 0.0)), (0.13, 0.15, 0.13), "fur", "head")
    m.cone(h + V((0, -0.12, -0.01)), h + V((0, -0.34, -0.03)), 0.09, 0.06, "fur", "head", 8)    # snout
    m.sphere(h + V((0, -0.34, -0.02)), (0.05, 0.03, 0.04), "nose", "head")
    m.box(h + V((0, -0.18, -0.07)), (0.05, 0.12, 0.018), "fur", "jaw")                         # lower jaw
    for sx in (-1, 1):
        m.sphere(h + V((sx * 0.06, -0.13, 0.05)), (0.025,) * 3, "ember", "head")
        m.cone(h + V((sx * 0.07, 0.0, 0.1)), h + V((sx * 0.12, 0.05, 0.28)), 0.045, 0.0, "fur2", "head", 5)   # ears
        m.cone(h + V((sx * 0.03, -0.25, -0.03)), h + V((sx * 0.03, -0.25, -0.1)), 0.012, 0.0, "tooth", "head", 4)
    for k in range(6):                                                                         # spines of ember along the back
        t = k / 5
        p = V((0, 0.3 - t * 0.85, 0.99 + 0.04 * t))
        m.cone(p, p + V((0, 0.05, 0.12)), 0.03, 0.0, "ember", "spine_01" if k < 3 else "spine_03", 4)
    for s in (-1, 1):                                                                          # glowing cracks on the flanks
        m.box(V((s * 0.205, 0.0, 0.84)), (0.006, 0.17, 0.012), "ember", "spine_02")
        m.box(V((s * 0.2, 0.28, 0.82)), (0.006, 0.11, 0.012), "ember", "spine_01")
    legs(m, "fur", "fur2", "claw")
    for name, r0, r1 in (("tail_01", 0.07, 0.055), ("tail_02", 0.055, 0.04), ("tail_03", 0.04, 0.0)):
        m.cone(J(name), T(name), r0, r1, "fur2" if name != "tail_03" else "mane", name, 8)
    return m, arm


def chimera():
    pal = Palette([("lion", (196, 144, 74), 0), ("lion2", (150, 100, 50), 0), ("mane", (86, 52, 30), 0), ("goat", (206, 200, 186), 0),
                   ("horn", (226, 214, 176), 0), ("scale", (74, 124, 56), 0), ("scale2", (120, 170, 70), 0), ("wing", (110, 40, 60), 0),
                   ("bone", (60, 30, 40), 0), ("eye", (255, 220, 40), 1), ("claw", (60, 52, 44), 0), ("tooth", (236, 230, 210), 0),
                   ("nose", (30, 22, 20), 0)])
    arm = build_rig()
    m = Mob("chimera", pal)
    m.sphere(J("pelvis") + V((0, -0.02, 0.0)), (0.21, 0.27, 0.21), "lion", "pelvis")
    m.sphere(V((0, 0.12, 0.82)), (0.21, 0.29, 0.2), "lion", "spine_01")
    m.sphere(V((0, -0.14, 0.84)), (0.22, 0.28, 0.21), "lion", "spine_02")
    m.sphere(V((0, -0.38, 0.86)), (0.27, 0.28, 0.26), "mane", "spine_03")
    m.sphere(V((0, -0.58, 0.95)), (0.24, 0.24, 0.26), "mane", "neck_01")                       # the lion's mane
    m.cone(J("neck_01"), J("neck_02"), 0.16, 0.13, "lion", "neck_01", 10)
    m.cone(J("neck_02"), J("head"), 0.13, 0.12, "lion", "neck_02", 10)
    h = J("head")
    m.sphere(h + V((0, -0.06, 0.0)), (0.14, 0.16, 0.14), "lion", "head")
    m.cone(h + V((0, -0.14, -0.01)), h + V((0, -0.3, -0.03)), 0.1, 0.08, "lion", "head", 8)
    m.sphere(h + V((0, -0.3, -0.01)), (0.06, 0.035, 0.045), "nose", "head")
    m.box(h + V((0, -0.17, -0.08)), (0.06, 0.12, 0.02), "lion", "jaw")
    for sx in (-1, 1):
        m.sphere(h + V((sx * 0.065, -0.14, 0.05)), (0.025,) * 3, "eye", "head")
        m.sphere(h + V((sx * 0.1, 0.0, 0.1)), (0.045, 0.02, 0.05), "lion2", "head")
        m.cone(h + V((sx * 0.04, -0.24, -0.04)), h + V((sx * 0.04, -0.24, -0.11)), 0.014, 0.0, "tooth", "head", 4)
    g = J("head2")                                                                             # the goat's head on the back
    m.cone(g + V((0, 0.06, -0.12)), g + V((0, 0.0, 0.0)), 0.13, 0.09, "goat", "head2", 8)
    m.sphere(g + V((0, -0.02, 0.05)), (0.09, 0.11, 0.1), "goat", "head2")
    m.cone(g + V((0, -0.08, 0.04)), g + V((0, -0.22, 0.0)), 0.06, 0.04, "goat", "head2", 8)
    for sx in (-1, 1):
        m.sphere(g + V((sx * 0.05, -0.08, 0.1)), (0.02,) * 3, "eye", "head2")
        m.cone(g + V((sx * 0.04, 0.0, 0.12)), g + V((sx * 0.1, 0.1, 0.3)), 0.03, 0.012, "horn", "head2", 6)
        m.cone(g + V((sx * 0.1, 0.1, 0.3)), g + V((sx * 0.06, 0.2, 0.28)), 0.012, 0.0, "horn", "head2", 5)
    legs(m, "lion", "lion2", "claw", 1.1)
    for name, r0, r1 in (("tail_01", 0.05, 0.04), ("tail_02", 0.04, 0.032), ("tail_03", 0.032, 0.03)):        # snake tail
        m.limb(J(name), T(name), r0, r1, "scale", name, joint=True)
    e = T("tail_03")
    m.sphere(e + V((0, 0.05, 0.02)), (0.05, 0.08, 0.045), "scale2", "tail_03")                     # snake head
    for sx in (-1, 1):
        m.sphere(e + V((sx * 0.03, 0.1, 0.05)), (0.012,) * 3, "eye", "tail_03")
    m.cone(e + V((0, 0.12, 0.01)), e + V((0, 0.22, 0.01)), 0.006, 0.0, "scale2", "tail_03", 4)
    for s, sx in (("l", 1), ("r", -1)):                                                         # bat wings
        a, b, c = J(f"wing_{s}_01"), J(f"wing_{s}_02"), T(f"wing_{s}_02")
        m.limb(a, b, 0.04, 0.03, "bone", f"wing_{s}_01")
        m.limb(b, c, 0.03, 0.012, "bone", f"wing_{s}_02")
        tips = [c, b + V((sx * 0.3, 0.45, 0.0)), b + V((sx * 0.05, 0.55, -0.1))]
        for t in tips[:2]:
            m.cone(b, t, 0.014, 0.004, "bone", f"wing_{s}_02", 4)
        root = V((sx * 0.14, 0.1, 0.84))
        verts = [a, b, c, tips[1], root + V((0, 0.25, 0.0)), root]
        sheet(m, verts, [(0, 1, 2, 3, 4, 5)], 0.01, "wing", f"wing_{s}_02")
    return m, arm


def cetus():
    """The sea monster of the lake, on the same bones: a thick scaled body on four flippers, a crocodile's jaws, a crest of
    fins along its back and a fish's fluke at the end of the tail."""
    pal = Palette([("hide", (30, 92, 108), 0), ("back", (16, 52, 74), 0), ("belly", (188, 206, 170), 0), ("fin", (214, 92, 76), 0),
                   ("horn", (228, 216, 180), 0), ("eye", (255, 214, 40), 1), ("tooth", (238, 234, 214), 0), ("maw", (96, 26, 40), 0),
                   ("glow", (90, 240, 220), 1)])
    arm = build_rig()
    m = Mob("cetus", pal)
    for centre, size, bone in (((0, 0.45, 0.78), (0.27, 0.3, 0.27), "pelvis"), ((0, 0.14, 0.8), (0.34, 0.34, 0.32), "spine_01"),
                               ((0, -0.14, 0.83), (0.38, 0.34, 0.35), "spine_02"), ((0, -0.42, 0.86), (0.34, 0.3, 0.32), "spine_03")):
        m.sphere(V(centre), size, "hide", bone)
        m.sphere(V(centre) + V((0, 0, -size[2] * 0.45)), (size[0] * 0.8, size[1] * 0.9, size[2] * 0.62), "belly", bone)
    m.cone(J("neck_01"), J("neck_02"), 0.24, 0.19, "hide", "neck_01", 10)
    m.cone(J("neck_02"), J("head"), 0.19, 0.17, "hide", "neck_02", 10)
    h = J("head")
    m.sphere(h + V((0, -0.04, 0.02)), (0.19, 0.2, 0.16), "hide", "head")
    m.cone(h + V((0, -0.12, 0.02)), h + V((0, -0.56, -0.01)), 0.13, 0.06, "back", "head", 8)        # the long snout
    m.box(h + V((0, -0.3, -0.06)), (0.075, 0.22, 0.012), "maw", "head")
    m.cone(h + V((0, -0.08, -0.13)), h + V((0, -0.52, -0.13)), 0.11, 0.04, "belly", "jaw", 8)       # lower jaw, hanging open
    for sx in (-1, 1):
        m.sphere(h + V((sx * 0.12, -0.13, 0.09)), (0.045,) * 3, "eye", "head")
        m.cone(h + V((sx * 0.1, 0.02, 0.12)), h + V((sx * 0.25, 0.2, 0.36)), 0.055, 0.0, "horn", "head", 6)
        sheet(m, [h + V((sx * 0.16, -0.02, 0.0)), h + V((sx * 0.42, 0.18, 0.12)), h + V((sx * 0.34, 0.2, -0.08)), h + V((sx * 0.14, 0.06, -0.1))],
              [(0, 1, 2, 3)], 0.012, "fin", "head")                                                  # ear fins
        for k in range(4):                                                                           # rows of teeth
            y = -0.22 - k * 0.09
            m.cone(h + V((sx * (0.085 - k * 0.012), y, -0.035)), h + V((sx * (0.085 - k * 0.012), y, -0.115)), 0.018, 0.0, "tooth", "head", 4)
    for bone, y, z, high in (("neck_02", -0.7, 1.2, 0.2), ("neck_01", -0.55, 1.17, 0.26), ("spine_03", -0.38, 1.14, 0.34),
                             ("spine_02", -0.14, 1.14, 0.4), ("spine_01", 0.13, 1.09, 0.34), ("pelvis", 0.42, 1.01, 0.24)):
        sheet(m, [V((0, y - 0.12, z - 0.06)), V((0, y + 0.08, z + high)), V((0, y + 0.14, z - 0.06))], [(0, 1, 2)], 0.02, "fin", bone)
    for sx in (-1, 1):                                                                               # glowing spots on the flanks
        for k, (y, x) in enumerate(((-0.3, 0.355), (-0.08, 0.375), (0.16, 0.33))):
            m.sphere(V((sx * x, y, 0.9)), (0.02, 0.035, 0.035), "glow", ("spine_03", "spine_02", "spine_01")[k])
    legs(m, "hide", "back", "horn", 1.35)
    for s, sx in (("l", 1), ("r", -1)):                                                              # webbed flippers
        for pre in ("fl", "hl"):
            c, tip = J(f"{pre}_paw_{s}"), T(f"{pre}_paw_{s}")
            sheet(m, [c + V((0, 0.03, 0.02)), tip + V((sx * 0.26, 0.02, 0.0)), tip + V((sx * 0.08, -0.16, 0.0)), tip + V((-sx * 0.1, -0.1, 0.0))],
                  [(0, 1, 2, 3)], 0.02, "fin", f"{pre}_paw_{s}")
    for name, r0, r1 in (("tail_01", 0.2, 0.14), ("tail_02", 0.14, 0.09), ("tail_03", 0.09, 0.05)):
        m.limb(J(name), T(name), r0, r1, "hide", name, joint=True)
    e = T("tail_03")
    sheet(m, [e + V((0, -0.08, 0.0)), e + V((0.34, 0.3, 0.05)), e + V((0, 0.16, 0.02)), e + V((-0.34, 0.3, 0.05))], [(0, 1, 2, 3)], 0.02, "fin", "tail_03")
    return m, arm


BEASTS = {"nemean_hound": hound, "chimera": chimera, "cetus": cetus}


def main():
    names = [a for a in sys.argv[sys.argv.index("--") + 1:] if a in BEASTS] if "--" in sys.argv else list(BEASTS)
    for name in names or list(BEASTS):
        mc.base.clear_scene()
        mob, arm = BEASTS[name]()
        mc.build_pair(mob, arm, name)


if __name__ == "__main__":
    main()
