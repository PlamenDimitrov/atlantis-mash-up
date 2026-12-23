"""Medic recovery trousers (G1): the field leathers under green thigh and knee plates. Run in Blender with -- medic.

Straps, brass buckles and two spare vials in loops on the left thigh match the G1 armour and greaves.
"""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from build_medic_female_pants_g0_hq import Trousers, V, run, skirt, skirt_distant

Z = V((0, 0, 1))


def rivet(pants, point, normal, r=3.6):
    """A gold rivet standing on a surface along its normal."""
    point, normal = V(point), V(normal).normalized()
    pants.turned(point-normal*4, point+normal*3, [(0, r), (.7, r), (1, r*.62)], "gold", 6)


def leg_normal(sign, angle):
    a = math.radians(angle)
    return (sign*math.sin(a), -math.cos(a), 0)


def plate(pants, side, sign, z0, z1, rows, gem_z, gem_r, lift):
    """A green shell with a gold rim over the front of a leg, with a gem near its top."""
    pants.leg_panel(side, sign, z0, z1, rows, (0, .1, .5, .9, 1), lift, 2, "green", "gold")
    center, _, depth = pants.leg_at(side, gem_z)
    pants.stone(center.x, center.y-depth-lift, gem_z, gem_r)
    for angle in (-50, 50):
        rivet(pants, pants.leg_point(side, sign, z0+26, angle, lift+2), leg_normal(sign, angle))


def strap(pants, side, sign, z, buckle_angle=58):
    """A leather strap around the leg with a small brass buckle toward the front of the outer side."""
    pants.leg_band(side, sign, z, [(-10, -5), (-7, 4), (7, 4), (10, -5)],
                   ["g0_trim", "leather", "g0_trim", "leather"])
    pants.buckle(pants.leg_point(side, sign, z, buckle_angle, 9), leg_normal(sign, buckle_angle), .9)


def vials(pants):
    """Two spare vials hang in leather loops from the upper strap on the outside of the left thigh."""
    side, sign = "l", 1
    for angle in (72, 108):
        bottom = pants.leg_point(side, sign, 768, angle, 16)
        top = pants.leg_point(side, sign, 842, angle, 16)
        pants.turned(bottom, top, [(0, 3.6), (.06, 7), (.14, 8), (.64, 8), (.74, 5), (.84, 3.8), (1, 3.8)],
                      ["bronze", "glow", "green", "gold", "bronze", "leather"], 8)
        loop = pants.leg_point(side, sign, 832, angle, 16)
        pants.turned(loop-Z*5, loop+Z*5, [(0, 10.5), (1, 10.5)], "g0_trim", 8)
        inner = pants.leg_point(side, sign, 838, angle, 7)
        pants.pipe([inner, loop+Z*4], 2.2, "g0_trim", 5)


def distant(pants):
    """Grade 1 reads at distance: a green hip band and a green thigh plate on each leg."""
    for sign, side in ((1, "l"), (-1, "r")):
        pants.face_from([pants.leg_point(side, sign, z, a, 7) for z, a in
                         ((664, -50), (664, 50), (828, 40), (828, -40))], "green")


def build(pants, joints):
    pants.setup(joints)
    pants.base(["green_dark", "leather"] if pants.lod == 2 else "leather")
    if pants.lod == 2:
        skirt_distant(pants, 915, "green")
        return
    skirt(pants, 915, ["green", "green_dark"], "leather", "gold")
    # Green waistband with gold piping, showing just under the armour belt.
    pants.hip_band([(864, -6), (870, 2), (912, 2), (918, -6)], ["gold", "green", "green_dark", "gold"])
    wide = (-62, -42, -14, 14, 42, 62)
    for sign, side in ((1, "l"), (-1, "r")):
        plate(pants, side, sign, 524, 650,
              [(-42, -27, -9, 9, 27, 42), (-60, -40, -13, 13, 40, 60), (-60, -40, -13, 13, 40, 60),
               (-60, -40, -13, 13, 40, 60), (-28, -18, -6, 6, 18, 28)], 618, 7.5, 8)
        strap(pants, side, sign, 644)


if __name__ == "__main__":
    run(1, build)
