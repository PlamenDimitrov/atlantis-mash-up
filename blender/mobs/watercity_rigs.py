"""The five shared skeletons of the Water City monsters.

A skeleton is a fixed list of (bone, parent, direction). A monster only says where each bone starts and how long it is, so names, parents,
directions and rolls are the same for every monster on that skeleton, also for bones it does not use.
The armature object is called "root" and becomes the root bone in Unreal, as for the other mobs. Front is -Y, Z up, _l is +X.
"""
from math import cos, pi, sin

F, B, U = (0, -1, 0), (0, 1, 0), (0, 0, 1)
L = (1, 0, 0)


def chain(first, parent, count, d, fmt="%02d"):
    names = [first + fmt % i for i in range(1, count + 1)]
    return [(n, p, d) for n, p in zip(names, [parent] + names)]


RIGS = {
    "fish": [("body", None, F), ("head", "body", F), ("jaw", "head", F)] + chain("tail_", "body", 3, B) + [("tail_fin", "tail_03", B)]
            + [("fin_l", "body", L), ("fin_top", "body", U), ("lure", "head", F)],
    "eel": [("body", None, F), ("head", "body", F), ("jaw", "head", F)] + chain("tail_", "body", 6, B) + [("fin_l", "body", L)],
    "ray": [("body", None, F), ("head", "body", F)] + chain("wing_l_", "body", 2, L) + chain("tail_", "body", 4, B),
    "crab": [("body", None, F), ("claw_l_01", "body", (.8, -.6, 0)), ("claw_l_02", "claw_l_01", (-.3, -.6, -.74)),
             ("claw_l_pinch", "claw_l_02", (-.3, -.6, -.74))]
            + [b for i, y in ((1, -.1), (2, .35), (3, .6)) for b in ((f"leg_l_{i}a", "body", (.85, y, .4)), (f"leg_l_{i}b", f"leg_l_{i}a", (.25, y * .5, -1)))],
    # Eight arms, 1 to 8 clockwise from the front left; each keeps one direction along its whole length.
    "kraken": [("body", None, U), ("head", "body", U)]
              + [b for i in range(8) for b in chain(f"arm_{i + 1}_", "body", 4, (sin((i + .5) * pi / 4), -cos((i + .5) * pi / 4), 0))],
}


def mirrored(name):
    """The right-hand twin of a left bone, or None."""
    return name[:-2] + "_r" if name.endswith("_l") else name.replace("_l_", "_r_") if "_l_" in name else None


def bones(kind):
    """Every bone as (name, parent, direction, left twin or None)."""
    out = []
    for n, p, d in RIGS[kind]:
        out.append((n, p, d, None))
    for n, p, d in RIGS[kind]:
        r = mirrored(n)
        if r:
            out.append((r, mirrored(p) or p if p else None, (-d[0], d[1], d[2]), n))
    return out


def build(bpy, kind, joints):
    """joints: bone -> (x, y, z, length) in centimetres, left side only."""
    from mathutils import Vector as V
    data = bpy.data.armatures.new("root")
    arm = bpy.data.objects.new("root", data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, p, d, twin in bones(kind):
        x, y, z, length = joints[twin or n]
        e = data.edit_bones.new(n)
        e.head = V((-x if twin else x, y, z))
        e.tail = e.head + V(d).normalized() * length
        e.align_roll(V((0, 0, 1)) if abs(d[2]) < .9 * V(d).length else V((0, -1, 0)))
        if p:
            e.parent = data.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm
