r"""Clips of the monsters that carry a gun: Idle, Walk, Attack (aims and shoots with recoil) and Death, on Manny's skeleton.

Harbor Deckhand (pistol), Aether Musketeer, Harpooner Queen and Cannon Carrier of Port Mercy, Ashigaru Gunner and Matchlock Captain of Hinokawa.
Every model has its own bone lengths (sizes and shift in make_monster), so each is posed on its own skeleton with inverse kinematics:
the gun is put in place first, then the right hand goes to its grip and the left to its barrel, and the feet to the ground.

Unreal plays the clip on SK_Mannequin, where the bones are set to "Animation Scaled": it multiplies every bone's translation by
(length in the model / length in Manny). So the clip is written with Manny's lengths in the model's directions (see `manny_lengths`),
and comes out at exactly the model's lengths. `--check` reads the files back and does that sum.

Attack is 0.9 s and the shot falls at 0.41 s (StrikeAfter in Mobs.cpp; clips of bOwnClips kinds play at speed 1).

Run:  blender.exe -b --python game/unreal_export/clips_gunners.py [-- harbor_deckhand ...] [--sheet folder] [--check]
Writes game/characters/mobs/anims/water/AN_<Name>_<Clip>.fbx (where import_water_mobs.py looks). --sheet: only pictures.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOBS = os.path.join(REPO, "blender", "mobs")
OUT = os.path.join(REPO, "game", "characters", "mobs", "anims", "water")
MANNY = os.path.join(REPO, "game", "characters", "manny", "SKM_Manny_Simple.fbx")
FPS = 30
LONG = {"Idle": 60, "Walk": 22, "Attack": 27, "Death": 33}
HIT = .41 * FPS / LONG["Attack"]
V = Vector
sin, cos, tau = math.sin, math.cos, math.tau
FIST_L, FIST_R = V((70.5, -26, 140)), V((-70.5, -26, 140))         # middle of the fists in the models' own units (labyrinth_common.HAND)
FORE = V((17.6, -22.9, -22.9)).normalized()
SPINE = ["spine_01", "spine_02", "spine_03", "spine_04", "spine_05"]


def smooth(t):
    t = min(max(t, 0.), 1.)
    return t * t * (3 - 2 * t)


def rot(a):
    """Turns about the world axes, degrees: x + leans forward, y + to his left, z + turns to his left. Front is -Y."""
    return (Matrix.Rotation(math.radians(a[2]), 3, "Z") @ Matrix.Rotation(math.radians(a[1]), 3, "Y") @ Matrix.Rotation(math.radians(a[0]), 3, "X"))


def frame(a, b):
    """Axes from a direction and a second one that is made square to it."""
    a = a.normalized()
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def aim(az, el):
    """A direction: az degrees to his left from straight ahead, el degrees up."""
    a, e = math.radians(az), math.radians(el)
    return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


# ---------------------------------------------------------------- poses
# Lengths are in the models' own units (a man is about 250 high), places of hands are counted from the joint of spine_05.
# pel: move of the hips, hip / chest / head: turns (chest is added to the hips, head is counted from the world).
# gun: place of the grip; to: (azimuth, elevation, roll) of the barrel; left: place of the left fist when it is free;
# hold: 1 = the left fist is at the barrel, `at` units ahead of the grip and `under` below it; foot_*: place of the ankles, from rest; toe_*: pitch of the feet; low: elbows hang.
BASE = dict(pel=(0, 0, 0), hip=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), gun=(-40, -30, -60), to=(0, 0, 0), left=(44, -14, -72), palm=(0, -90, 0), hold=0., at=40., under=5., foot_l=(0, 0, 0), foot_r=(0, 0, 0),
            toe_l=0., toe_r=0., yaw_l=0., yaw_r=0., el_r=(-1, .7, -.8), el_l=(1, .5, -1), right=0.)


def mixed(a, b, k):
    return {n: tuple(x + (y - x) * k for x, y in zip(a[n], b[n])) if isinstance(a[n], tuple) else a[n] + (b[n] - a[n]) * k for n in a}


def keys(t, *K):
    """K: (time, pose) with full poses; soft between them."""
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b:
            return mixed(p, q, smooth((t - a) / (b - a)))
    return dict(K[-1][1])


def add(p, **more):
    """A pose with something added to its values."""
    p = dict(p)
    for n, v in more.items():
        p[n] = tuple(x + y for x, y in zip(p[n], v)) if isinstance(v, tuple) else p[n] + v
    return p


def breathe(p, t, k=1.):
    s = sin(tau * t)
    return add(p, pel=(0, 0, -1.2 * k + 1.2 * k * s), chest=(1.6 * k * s, 0, 0), head=(0, 0, 5 * k * sin(tau * t + 1)), gun=(0, 0, 1.2 * k * sin(tau * t - .6)), left=(0, 0, 1.2 * k * sin(tau * t - .6)))


def stride(p, t, step=34., lift=15., sway=1., lean=6.):
    """Legs of a walk. The foot goes back on the ground for half of the time."""
    p = add(p, hip=(lean, 0, 0), pel=(0, 0, -5 + 3 * cos(2 * tau * t + 1.2)), chest=(0, 0, 0))
    for s, a in (("l", 0.), ("r", .5)):
        u = (t + a) % 1
        if u < .5:
            y, z, toe = -step + 4 * step * u, 0., 22 * max(0, (u - .32) / .18)
        else:
            w = (u - .5) * 2
            y, z, toe = step - 2 * step * smooth(w), lift * sin(math.pi * w), 22 * (1 - w) - 14 * sin(math.pi * w)
        p["foot_" + s], p["toe_" + s] = (0, y, z + (max(0, toe) * .27)), toe
    c = cos(tau * t)
    return add(p, hip=(0, 2.5 * sin(tau * t) * sway, -5 * c * sway), chest=(0, -2 * sin(tau * t) * sway, 8 * c * sway), gun=(1.5 * c, 0, 1.6 * cos(2 * tau * t)), left=(1.5 * c, 0, 1.6 * cos(2 * tau * t)))


def shoot(idle, ready, t, kick, up=13., back=9., lean=7., raised=.27):
    """From idle to the aim, the shot at HIT, the recoil, and back."""
    held = keys(t, (0, idle), (raised, ready), (.70, ready), (1, idle))
    k = smooth((t - HIT) / .07) if t < HIT + .07 else 1 - smooth((t - HIT - .07) / .28)
    k = k * kick if t > HIT else 0.
    d = aim(held["to"][0], 0)
    return add(held, to=(0, up * k, 0), gun=tuple(-d * back * k), chest=(-lean * k, 0, 0), hip=(-lean * .4 * k, 0, 0), pel=tuple(-d * 4 * k), head=(-lean * .6 * k, 0, 0))


FEET = dict(foot_l=(3, -17, 0), foot_r=(-5, 15, 0), yaw_l=-6., yaw_r=-38.)       # left foot ahead, right one behind, turned out


def fallen(idle, t, hand, to, left, side=0., high=19., back=60.):
    """Hit, a step back, then down on his back. hand, left: where the fists come to lie (from the chest)."""
    hurt = add(idle, pel=(0, 10, -10), hip=(-12, 0, 0), chest=(-10, 0, 8), head=(-22, 0, 0), foot_r=(-4, 24, 0), gun=(-10, 4, 6))
    hurt.update(hold=0., left=(46, -26, -30))
    sit = dict(BASE, pel=(0, back * .55, -58), hip=(-42, 0, side), chest=(6, 0, 0), head=(-20, 0, 0), gun=tuple(a + b for a, b in zip(hand, (-2, -8, 24))), to=tuple(a * .8 for a in to), left=tuple(a * .85 + b for a, b in zip(left, (0, -4, 20))),
               foot_l=(4, -16, 2), foot_r=(-6, -8, 2), toe_l=-20., toe_r=-18.)
    flat = dict(BASE, pel=(0, back, high - 123), hip=(-90, 0, side), chest=(3, 0, 0), head=(-80, 0, 22), gun=hand, to=to, left=left, foot_l=(9, back - 100, 4), foot_r=(-10, back - 86, 4), toe_l=-72., toe_r=-66., yaw_l=18., yaw_r=-22.)
    return keys(t, (0, idle), (.22, hurt), (.52, sit), (.76, flat), (.84, add(flat, pel=(0, 0, 2.5), gun=(0, 0, 1), left=(0, 0, 1))), (1, flat))


# ---- the six
PISTOL_IDLE = dict(BASE, hip=(0, 0, -8), chest=(3, 0, -4), gun=(-39, -36, -47), to=(14, -28, 0), left=(41, -10, -73), foot_l=(3, -6, 0), foot_r=(-3, 6, 0), yaw_l=4., yaw_r=-14.)
PISTOL_AIM = dict(PISTOL_IDLE, **{**FEET, "hip": (2, 0, 12), "chest": (3, 0, 20), "head": (2, 0, 2), "pel": (0, -3, -4), "gun": (-14, -67, 6), "to": (0, -3, 0), "left": (34, 12, -62), "el_r": (-1, .1, -.8), "foot_r": (-4, -15, 0), "foot_l": (4, 14, 0), "yaw_r": -4., "yaw_l": 34.})


def deckhand(c, t):
    if c == "Idle":
        return breathe(PISTOL_IDLE, t)
    if c == "Walk":
        p = stride(PISTOL_IDLE, t)
        return add(p, left=(-4, 22 * cos(tau * t), 6), gun=(0, -4 * cos(tau * t), 0))
    if c == "Attack":
        return shoot(PISTOL_IDLE, PISTOL_AIM, t, 1., 24, 8, 5)
    return fallen(PISTOL_IDLE, t, (-60, 2, -6), (-60, 4, 60), (60, 4, -4))


MUSKET_IDLE = dict(BASE, hip=(0, 0, -6), chest=(2, 0, -6), gun=(-27, -30, -50), to=(68, 36, 0), hold=1., at=38., under=4., foot_l=(3, -6, 0), foot_r=(-3, 6, 0), yaw_l=4., yaw_r=-16.)
MUSKET_AIM = dict(MUSKET_IDLE, **{**FEET, "hip": (3, 0, -18), "chest": (6, 0, -30), "head": (4, 0, -4), "pel": (0, -3, -6), "gun": (-34, -20, -17), "to": (3, -2, 0), "at": 40., "el_r": (-1, .1, .25), "el_l": (.5, .1, -1)})


def musketeer(c, t):
    if c == "Idle":
        return breathe(MUSKET_IDLE, t)
    if c == "Walk":
        return stride(MUSKET_IDLE, t, sway=.7)
    if c == "Attack":
        return shoot(MUSKET_IDLE, MUSKET_AIM, t, 1.)
    return fallen(MUSKET_IDLE, t, (-64, -6, -4), (6, 1, 90), (60, 6, -4))


ASHI_IDLE = dict(BASE, chest=(1, 0, 0), gun=(-44, -30, -58), to=(0, 89, 0), left=(40, -12, -73), foot_l=(3, -3, 0), foot_r=(-3, 3, 0), yaw_l=6., yaw_r=-10.)
ASHI_CARRY = dict(BASE, chest=(2, 0, -6), gun=(-33, -30, -58), to=(66, 48, 0), hold=1., at=36., under=4.)
ASHI_AIM = dict(ASHI_IDLE, **{**FEET, "hip": (3, 0, -18), "chest": (6, 0, -30), "head": (4, 0, -4), "pel": (0, -3, -6), "gun": (-38, -28, -32), "to": (3, -1, 0), "hold": 1., "at": 30., "el_r": (-1, .1, .25), "el_l": (.5, .1, -1)})


def ashigaru(c, t):
    if c == "Idle":
        p = breathe(ASHI_IDLE, t)
        return dict(p, gun=tuple(a - b for a, b in zip(ASHI_IDLE["gun"], p["pel"])))          # the butt stays on the ground
    if c == "Walk":
        return stride(ASHI_CARRY, t, sway=.7)
    if c == "Attack":
        return shoot(ASHI_IDLE, ASHI_AIM, t, 1.)
    return fallen(ASHI_IDLE, t, (-64, -20, -4), (5, 1, 90), (60, 6, -4))


# The captain keeps his fan: its rod lies square under the barrel when the fist holds it up.
CAP_IDLE = dict(ASHI_IDLE, gun=(-50, -32, -56), left=(26, -42, -36), palm=(20, 60, 0))
CAP_CARRY = dict(CAP_IDLE, gun=(-60, -30, -46), to=(4, 84, 0), left=(40, -24, -60), palm=(40, 20, 0))
CAP_AIM = dict(ASHI_AIM, gun=(-46, -28, -36), at=26., under=7., palm=(80, -12, 0))


def captain(c, t):
    if c == "Idle":
        p = breathe(CAP_IDLE, t)
        return dict(p, gun=tuple(a - b for a, b in zip(CAP_IDLE["gun"], p["pel"])))
    if c == "Walk":
        return add(stride(CAP_CARRY, t, sway=.7), left=(0, 12 * cos(tau * t), 0))
    if c == "Attack":
        return shoot(CAP_IDLE, CAP_AIM, t, 1.)
    return fallen(CAP_IDLE, t, (-74, -20, -10), (5, 1, 90), (60, 0, 16), high=30.)


HARP_IDLE = dict(BASE, hip=(0, 0, -8), chest=(2, 0, -10), gun=(-34, -30, -44), to=(40, -18, 0), hold=1., at=34., under=3., foot_l=(4, -8, 0), foot_r=(-4, 8, 0), yaw_l=6., yaw_r=-20.)
HARP_AIM = dict(HARP_IDLE, **{**FEET, "hip": (4, 0, -18), "chest": (7, 0, -30), "head": (4, 0, -4), "pel": (0, -4, -8), "gun": (-36, -26, -22), "to": (3, -2, 0), "at": 34., "el_r": (-1, .1, .25), "el_l": (.5, .1, -1)})


def harpooner(c, t):
    if c == "Idle":
        return breathe(HARP_IDLE, t)
    if c == "Walk":
        return stride(HARP_IDLE, t, sway=.7)
    if c == "Attack":
        return shoot(HARP_IDLE, HARP_AIM, t, 1.3)
    return fallen(HARP_IDLE, t, (-66, -8, 0), (4, 1, 90), (60, 6, -4))


# The cannon lies on spine_05: the trunk aims it. `gun` is the right fist here, `left` the left one at the barrel.
CAN_IDLE = dict(BASE, chest=(2, 0, 0), gun=(-46, -14, -72), left=(58, -34, 14), palm=(0, 70, 0), el_l=(1, -.1, -.8), foot_l=(5, -5, 0), foot_r=(-5, 5, 0), yaw_l=10., yaw_r=-12., right=1.)
CAN_AIM = dict(CAN_IDLE, pel=(0, -2, -14), hip=(8, 0, 0), chest=(12, 0, 0), head=(4, 0, 0), foot_l=(7, -22, 0), foot_r=(-9, 20, 0), yaw_r=-34., gun=(8, -44, 6), left=(58, -38, 4))


def carrier(c, t):
    if c == "Idle":
        return breathe(CAN_IDLE, t, .8)
    if c == "Walk":
        p = stride(CAN_IDLE, t, 30, 12, sway=.6, lean=4)
        return add(p, gun=(0, -18 * cos(tau * t), 4))
    if c == "Attack":
        p = shoot(CAN_IDLE, CAN_AIM, t, 1., 0, 0, 13, .3)
        k = max(0, math.sin(math.pi * min(max((t - HIT) / .3, 0), 1)))
        return add(p, pel=(0, 9 * k, -4 * k), gun=(0, 4 * k, 6 * k), left=(0, 4 * k, 5 * k))
    hurt = add(CAN_IDLE, pel=(-4, 6, -14), hip=(-8, -8, 0), chest=(-6, -6, 0), head=(-14, -8, 0))
    knee = dict(CAN_IDLE, pel=(-26, 0, -50), hip=(6, -38, 0), chest=(4, -10, 0), head=(8, -30, 0), gun=(-34, -46, -50), left=(40, -44, 2), foot_l=(0, 34, 12), foot_r=(6, 46, 12), toe_l=50., toe_r=55.)
    side = dict(CAN_IDLE, pel=(-64, 6, 44 - 118), hip=(0, -88, 0), chest=(4, 6, 0), head=(6, -74, 0), gun=(-16, -52, -22), left=(4, -52, 6), foot_l=(30, -6, 30), foot_r=(34, 14, 2), toe_l=20., toe_r=30., el_r=(-1, -.6, -.1), el_l=(0, -.6, 1))
    return keys(t, (0, CAN_IDLE), (.22, hurt), (.5, knee), (.78, side), (.86, add(side, pel=(0, 0, 2))), (1, side))


# name: (poses, grip of the gun in rest: direction, up side)
GUNNERS = dict(harbor_deckhand=(deckhand, (-.52, -.56, -.64), (0, -.35, 1)), aether_musketeer=(musketeer, (.80, -.10, .56), (0, .25, 1)), harpooner_queen=(harpooner, (-.60, -.62, -.46), (0, 0, 1)),
               cannon_carrier=(carrier, None, None), ashigaru_gunner=(ashigaru, (-.05, -.03, 1), (0, -1, 0)), matchlock_captain=(captain, (-.05, -.03, 1), (0, -1, 0)))


# ---------------------------------------------------------------- the skeleton
def plain_joints():
    """Joints of the unchanged skeleton the models were drawn on, in their own units."""
    src = "cyclops"
    with bpy.data.libraries.load(os.path.join(MOBS, src, src + ".blend")) as (a, b):
        b.objects = ["root"]
    J = {b.name: b.head_local.copy() for b in b.objects[0].data.bones}
    bpy.data.objects.remove(b.objects[0])
    return J


class Body:
    def __init__(self, name, arm, J):
        self.arm, (self.clip, d, u) = arm, GUNNERS[name]
        self.order = [b.name for b in arm.data.bones]             # parents first
        self.up = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
        self.H = {b.name: b.head_local.copy() for b in arm.data.bones}
        self.k = (self.H["lowerarm_l"] - self.H["upperarm_l"]).length / (J["lowerarm_l"] - J["upperarm_l"]).length
        self.fist = {s: (f - J["hand_" + s]) * 1.05 * self.k for s, f in (("l", FIST_L), ("r", FIST_R))}
        self.gun0 = frame(V(d), V(u)) if d else None
        self.short = 0.

    def solve(self, p):
        """{bone: (turn from rest in the world, place of its joint)}"""
        H, k, D, P = self.H, self.k, {}, {}
        D["pelvis"], P["pelvis"] = rot(p["hip"]), H["pelvis"] + V(p["pel"]) * k

        def follow(b, turn=None):
            q = self.up[b]
            P[b] = P[q] + D[q] @ (H[b] - H[q])
            D[b] = D[q] @ turn if turn else D[q].copy()
        for b in SPINE:
            follow(b, rot(tuple(a / 5 for a in p["chest"])))
        look = rot(p["head"]).to_quaternion()
        for b, w in (("neck_01", .3), ("neck_02", .6), ("head", 1.)):
            follow(b)
            D[b] = D["spine_05"].to_quaternion().slerp(look, w).to_matrix()
        chest = P["spine_05"]
        for s in "lr":
            follow("clavicle_" + s), follow("upperarm_" + s)
        # the gun, then the right hand
        axis = aim(*p["to"][:2])
        level = aim(p["to"][0], p["to"][1] + 90)
        roll = Matrix.Rotation(math.radians(p["to"][2]), 3, axis)
        grip = chest + V(p["gun"]) * k
        if self.gun0:
            G = frame(axis, roll @ level)
            turn = G @ self.gun0.inverted()
            self.limb(D, P, "r", grip - turn @ self.fist["r"], turn, V(p["el_r"]))
        else:
            self.free(D, P, "r", grip, V(p["el_r"]), None)
        self.grip, self.axis, self.level = grip, axis, (roll @ level).normalized()
        at = chest + V(p["left"]) * k
        rod = aim(*p["palm"][:2])
        if p["hold"] > 0:
            on = grip + axis * p["at"] * k - self.level * p["under"] * k
            at = at.lerp(on, p["hold"])
            if self.clip is not captain:
                rod = rod.lerp(axis, p["hold"]).normalized() if rod.dot(axis) > -.95 else axis
        self.free(D, P, "l", at, V(p["el_l"]), rod if (p["hold"] > 0 or self.clip in (captain, carrier)) else None, p["hold"])
        # legs
        for s in "lr":
            a, b, c, d = (n + "_" + s for n in ("thigh", "calf", "foot", "ball"))
            P[a] = P["pelvis"] + D["pelvis"] @ (H[a] - H["pelvis"])
            goal = H[c] + V(p["foot_" + s]) * k
            D[c] = rot((p["toe_" + s], 0, p["yaw_" + s]))
            knee = D["pelvis"] @ V((.12 if s == "l" else -.12, -1, 0)) + rot((0, 0, p["yaw_" + s])) @ V((0, -.4, 0))
            D[a], D[b], P[b], P[c], miss = self.two(H[a], H[b], H[c], P[a], goal, knee)
            P[d], D[d] = P[c] + D[c] @ (H[d] - H[c]), D[c].copy()
            if p["toe_" + s] > 0 and p["pel"][2] > -30:                       # the toes stay flat while the heel lifts
                D[d] = rot((0, 0, p["yaw_" + s]))
        return D, P

    def two(self, a0, b0, c0, a, goal, pole):
        """Two bones from a to goal, the joint between them towards pole."""
        l1, l2 = (b0 - a0).length, (c0 - b0).length
        v = goal - a
        far = min(max(v.length, abs(l1 - l2) + .5), (l1 + l2) * .995)
        d = v.normalized()
        side = (pole - d * pole.dot(d)).normalized()
        x = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
        b = a + d * x + side * math.sqrt(max(l1 * l1 - x * x, 0))
        c = a + d * far
        rest_side = (b0 - a0) - (c0 - a0).normalized() * (b0 - a0).dot((c0 - a0).normalized())
        n0, n = (c0 - a0).cross(rest_side), (c - a).cross(side)
        turn = lambda p, q, p0, q0: frame(q - p, n) @ frame(q0 - p0, n0).inverted()
        return turn(a, b, a0, b0), turn(b, c, b0, c0), b, c, v.length - far

    def limb(self, D, P, s, goal, turn, pole):
        H = self.H
        cl, a, b, c = (n + "_" + s for n in ("clavicle", "upperarm", "lowerarm", "hand"))
        reach = (H[b] - H[a]).length + (H[c] - H[b]).length
        for _ in range(3):                                      # the collar bone helps when the arm is too short
            lack = (goal - P[a]).length - reach * .93
            if lack <= 0:
                break
            u, w = (P[a] - P[cl]), (goal - P[cl])
            q = u.rotation_difference(w)
            angle = min(q.angle, lack / u.length * .7, math.radians(12))
            D[cl] = Matrix.Rotation(angle, 3, q.axis) @ D[cl] if q.angle > 1e-4 else D[cl]
            P[a] = P[cl] + D[cl] @ (H[a] - H[cl])
        D[a], D[b], P[b], P[c], miss = self.two(H[a], H[b], H[c], P[a], goal, pole)
        D[c] = turn if turn else D[b].copy()
        self.short = max(self.short, miss)

    def free(self, D, P, s, at, pole, rod, hold=1.):
        """A fist at a place; the hand goes on in the line of the forearm. rod: what lies through the fist."""
        c, b = "hand_" + s, "lowerarm_" + s
        turn = None
        for _ in range(4):
            t = turn or D["upperarm_" + s]
            save = D["clavicle_" + s].copy(), P["upperarm_" + s].copy()
            self.limb(D, P, s, at - t @ self.fist[s], turn, pole)
            turn = D[b].copy()
            if rod:
                f0 = V((FORE.x if s == "l" else -FORE.x, FORE.y, FORE.z))
                r0 = V((0, 0, 1)) - f0 * f0.z
                f = D[b] @ f0
                if hold >= 1 or self.clip is captain:
                    turn = frame(rod, f) @ frame(r0, f0).inverted()
                else:
                    turn = D[b].to_quaternion().slerp((frame(rod, f) @ frame(r0, f0).inverted()).to_quaternion(), hold).to_matrix()
            D["clavicle_" + s], P["upperarm_" + s] = save if _ < 3 else (D["clavicle_" + s], P["upperarm_" + s])
        D[c] = turn

    def matrices(self, p):
        """Pose matrices in the armature's space."""
        D, P = self.solve(p)
        return {b: Matrix.Translation(P[b]) @ (D[b] @ self.arm.data.bones[b].matrix_local.to_3x3()).to_4x4() for b in self.order}


def apply(arm, M):
    """Sets the pose: every bone's own turn and move against its parent."""
    for pb in arm.pose.bones:
        rest = pb.bone.matrix_local
        if pb.parent:
            local = (pb.parent.bone.matrix_local.inverted() @ rest).inverted() @ (M[pb.parent.name].inverted() @ M[pb.name])
        else:
            local = rest.inverted() @ M[pb.name]
        pb.rotation_mode = "QUATERNION"
        q = local.to_quaternion()
        pb.rotation_quaternion = q if q.dot(pb.rotation_quaternion) >= 0 else -q
        pb.location = local.translation if not pb.parent else (0, 0, 0)


# ---------------------------------------------------------------- Manny's lengths
def manny_offsets():
    """Length of every bone's place against its parent, cm."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=MANNY)
    new = set(bpy.data.objects) - before
    a = next(o for o in new if o.type == "ARMATURE")
    W = {b.name: a.matrix_world @ b.head_local for b in a.data.bones}
    root = W.get("root", a.matrix_world.translation)
    out = {b.name: (W[b.name] - (W[b.parent.name] if b.parent and b.parent.name != "root" else root)).length for b in a.data.bones}
    high = W["pelvis"].z
    f = 100. if high < 5 else 1.
    for o in new:
        bpy.data.objects.remove(o)
    return {b: x * f for b, x in out.items()}


def manny_lengths(arm, L):
    """A copy of the skeleton with Manny's lengths: same directions and turns. Returns it and the factor of the hips."""
    other = arm.copy()
    other.data = arm.data.copy()
    bpy.context.scene.collection.objects.link(other)
    H = {b.name: b.head_local.copy() for b in arm.data.bones}
    par = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
    new = {}
    for b in (x.name for x in arm.data.bones):
        d = H[b] - (H[par[b]] if par[b] else V((0, 0, 0)))
        new[b] = (new[par[b]] if par[b] else V((0, 0, 0))) + d * (L[b] / d.length)
    bpy.context.view_layer.objects.active = other
    bpy.ops.object.select_all(action="DESELECT")
    other.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    E = other.data.edit_bones
    keep = {b.name: (b.tail - b.head, b.roll) for b in E}
    for b in E:
        b.use_connect = False
    for b in E:
        b.head, b.tail, b.roll = new[b.name], new[b.name] + keep[b.name][0], keep[b.name][1]
    bpy.ops.object.mode_set(mode="OBJECT")
    return other, L["pelvis"] / H["pelvis"].length


# ---------------------------------------------------------------- output
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    folder = os.path.abspath(args[args.index("--sheet") + 1]) if "--sheet" in args else None
    only = args[args.index("--clip") + 1] if "--clip" in args else None
    for name in [n for n in GUNNERS if n in args] or GUNNERS:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(MOBS, name, name + ".blend"))
        scene = bpy.context.scene
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        mesh = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("_lod2"))
        body = Body(name, arm, plain_joints())
        pascal = "".join(w.capitalize() for w in name.split("_"))
        if folder:
            pictures(scene, arm, mesh, body, name, folder, only)
            continue
        L = manny_offsets()
        twin, hips = manny_lengths(arm, L)
        scene.render.fps = FPS
        arm.name, twin.name = "model", "root"                    # Manny's root bone is the armature object
        for clip, frames in LONG.items():
            twin.animation_data_clear()
            twin.animation_data_create()
            twin.animation_data.action = bpy.data.actions.new(f"AN_{pascal}_{clip}")
            body.short, low = 0., 99.
            for f in range(frames + 1):
                M = body.matrices(body.clip(clip, f / frames))
                apply(twin, M)
                root = twin.pose.bones["pelvis"]
                rest = root.bone.matrix_local
                root.location = rest.to_3x3().inverted() @ (M["pelvis"].translation * hips - rest.translation)
                for b in twin.pose.bones:
                    b.keyframe_insert("rotation_quaternion", frame=f)
                root.keyframe_insert("location", frame=f)
            scene.frame_start, scene.frame_end = 0, frames
            bpy.ops.object.select_all(action="DESELECT")
            twin.select_set(True)
            bpy.context.view_layer.objects.active = twin
            file = os.path.join(OUT, f"AN_{pascal}_{clip}.fbx")
            bpy.ops.export_scene.fbx(filepath=file, use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"ARMATURE"}, add_leaf_bones=False, bake_anim=True,
                                     bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)
            print("CLIP", pascal, clip, frames + 1, "frames, a hand misses its place by at most %.1f cm" % body.short, check(scene, file, body, clip, frames, L) if "--check" in args else "")


def check(scene, file, body, clip, frames, L):
    """Reads the clip back, scales the translations as Unreal does, and compares the joints with the pose that was meant."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=file)
    new = set(bpy.data.objects) - before
    a = next(o for o in new if o.type == "ARMATURE")
    first = round(a.animation_data.action.frame_range[0])
    worst = 0.
    for f in range(0, frames + 1, 3):
        scene.frame_set(first + f)
        M = body.matrices(body.clip(clip, f / frames))
        W, S = {}, {}
        for pb in a.pose.bones:
            W[pb.name] = a.matrix_world @ pb.matrix
            p = pb.parent
            q = body.up[pb.name]
            local = (W[p.name].inverted() if p else Matrix()) @ W[pb.name]
            rest = body.arm.data.bones[pb.name]
            here = body.H[pb.name] - (body.H[q] if q else V((0, 0, 0)))
            local.translation *= here.length / L[pb.name]
            S[pb.name] = (S[p.name] if p else Matrix()) @ local
            worst = max(worst, (S[pb.name].translation - M[pb.name].translation).length)
    for o in new:
        bpy.data.objects.remove(o)
    return "| in Unreal at most %.2f cm off" % worst


def pictures(scene, arm, mesh, body, name, folder, only):
    """Every clip at some moments: seen from the front and from his right side."""
    os.makedirs(folder, exist_ok=True)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "TEXTURE", True
    scene.render.film_transparent = False
    size = max(v.co.z for v in mesh.data.vertices)
    X = 250
    scene.render.resolution_x = scene.render.resolution_y = X
    cam = bpy.data.objects.new("clipcam", bpy.data.cameras.new("clipcam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type, cam.data.clip_end, cam.data.ortho_scale = "ORTHO", 9000, size * 1.25
    floor = bpy.data.meshes.new("floor")
    floor.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
    scene.collection.objects.link(bpy.data.objects.new("floor", floor))
    for o in scene.objects:
        if o.type == "MESH" and o is not mesh and o.name != "floor":
            o.hide_render = True
    gun, trunk = parts(mesh)
    rows = []
    for clip, frames in LONG.items():
        if only and clip != only:
            continue
        for at in dict(Idle=(0,), Walk=(0, .25, .6), Attack=(.14, .45, .55, .8), Death=(.22, .5, 1))[clip]:
            body.short = 0.
            apply(arm, body.matrices(body.clip(clip, at)))
            bpy.context.view_layer.update()
            shots = []
            for d in (V((.55, -1, .35)), V((-1, -.3, .35))):
                d.normalize()
                cam.location = V((0, 0, size * (.48 if clip != "Death" else .3))) + d * 3000
                cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
                file = os.path.join(folder, "_one.png")
                scene.render.filepath = file
                bpy.ops.render.render(write_still=True)
                im = bpy.data.images.load(file, check_existing=False)
                shots.append(np.array(im.pixels[:]).reshape(X, X, 4))
                bpy.data.images.remove(im)
            rows.append(np.concatenate(shots, 0))
            dep = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
            v = [q.co.copy() for q in dep.data.vertices]
            t = [tuple(q.vertices) for q in dep.data.polygons]
            hits = BVHTree.FromPolygons(v, [t[i] for i in gun]).overlap(BVHTree.FromPolygons(v, [t[i] for i in trunk])) if gun else []
            where = sorted({part_of(mesh, trunk[b]) for a, b in hits})
            print("POSE", name, clip, at, "| hand short %.1f" % body.short, "| lowest %.1f %s" % min((q.z, mesh.vertex_groups[max(w.groups, key=lambda g: g.weight).group].name) for q, w in zip(v, mesh.data.vertices)), "| gun cuts", len(hits), where)
    im = np.concatenate(rows, 1)
    out = bpy.data.images.new("sheet", im.shape[1], im.shape[0])
    out.pixels = im.astype(np.float32).ravel()
    out.filepath_raw, out.file_format = os.path.join(folder, name + ("_" + only if only else "") + ".png"), "PNG"
    out.save()
    os.remove(os.path.join(folder, "_one.png"))


def part_of(mesh, i):
    """The bone that carries most of a triangle."""
    v = mesh.data.vertices[mesh.data.polygons[i].vertices[0]]
    return mesh.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name


def parts(mesh):
    """Triangles of the weapon, and of everything it must not cut (all but hands and forearms)."""
    n = len(mesh.data.vertices)
    up = list(range(n))

    def find(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    same = {}
    for v in mesh.data.vertices:                                  # corners at one place belong together
        key = tuple(round(c, 2) for c in v.co)
        up[find(v.index)] = find(same.setdefault(key, v.index))
    for p in mesh.data.polygons:
        for v in p.vertices[1:]:
            up[find(v)] = find(p.vertices[0])
    names = [g.name for g in mesh.vertex_groups]
    box = {}
    for v in mesh.data.vertices:
        box.setdefault(find(v.index), []).append(v)
    fist = next(b for b in mesh.parent.data.bones if b.name == "hand_r").head_local
    weapon = set()
    for r, vs in box.items():
        if all(len(v.groups) == 1 and names[v.groups[0].group] == "hand_r" for v in vs) and max((v.co - fist).length for v in vs) > 26 * max(v.co.z for v in mesh.data.vertices) / 190:
            weapon.add(r)
    gun, trunk = [], []
    for p in mesh.data.polygons:
        if find(p.vertices[0]) in weapon:
            gun.append(p.index)
        elif part_of(mesh, p.index)[:8] not in ("hand_r", "hand_l", "lowerarm"):
            trunk.append(p.index)
    return gun, trunk


main()
