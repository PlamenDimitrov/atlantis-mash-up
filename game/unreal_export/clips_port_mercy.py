r"""Clips of Old Barnacle (Port Mercy), the hermit crab with a ship's cabin on its own skeleton: Idle, Walk, Attack and Death.

It moves like the crabs of build_water_mob_clips.py, whose code does the work; its big claw strikes from above, and it dies by
sinking onto its folded legs, because the cabin on its back cannot be turned over. (The gunners are in clips_gunners.py.)

Run:  blender.exe -b --python game/unreal_export/clips_port_mercy.py [-- --sheet picture]
Writes game/characters/mobs/anims/water/AN_OldBarnacle_<Clip>.fbx; import_water_mobs.py brings them in once its list has "old_barnacle".
"""
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
water = {"__file__": os.path.join(HERE, "build_water_mob_clips.py"), "__name__": "water"}
exec(open(water["__file__"], encoding="utf-8").read().rsplit("\nmain()", 1)[0], water)
ease, strike, crab, sin, tau = (water[n] for n in ("ease", "strike", "crab", "sin", "tau"))
SIDES = (("l", 1), ("r", -1))


def hermit(clip, t, size):
    p, at = crab(clip, t, size)
    if clip == "Idle":
        p["body"] = [("Y", 1.2 * sin(tau * t))]
    elif clip == "Walk":                                    # the cabin rolls like a ship
        p["body"] = [("Y", 3 * sin(tau * t)), ("X", 1.5 * sin(2 * tau * t))]
        at.z = .008 * size * sin(2 * tau * t)
    elif clip == "Attack":
        back, hit = strike(t)
        p["body"] = [("X", -9 * back + 3 * hit), ("Z", -8 * back + 10 * hit)]
        p["claw_r_01"], p["claw_r_02"], p["claw_r_pinch"] = [("X", -38 * back - 6 * hit), ("Z", -14 * back + 16 * hit)], [("X", -34 * back + 2 * hit)], [("Y", 26 * back)]
        p["claw_l_01"], p["claw_l_02"], p["claw_l_pinch"] = [("X", -14 * back), ("Z", 14 * back - 8 * hit)], [("X", -12 * back - 2 * hit)], [("Y", -20 * back)]
        for i in (1, 2, 3):                                 # the feet stay where they are while the body goes to and fro
            for s, d in SIDES:
                p[f"leg_{s}_{i}a"] = [("X", 9 * back - 3 * hit), ("Z", 8 * back - 10 * hit)]
        at.y, at.z = size * (.04 * back - .09 * hit), size * .015 * back
    elif clip == "Death":
        k, shake = ease(.12, .8, t), sin(5 * tau * t) * (1 - ease(.1, .6, t))
        p = {"body": [("Y", 11 * k + 3 * shake), ("X", 5 * k)]}
        for i in (1, 2, 3):
            for s, d in SIDES:
                p[f"leg_{s}_{i}a"], p[f"leg_{s}_{i}b"] = [("Y", -d * 34 * k), ("Y", -11 * k)], [("Y", d * 14 * k)]
        for s, d in SIDES:
            p[f"claw_{s}_01"], p[f"claw_{s}_02"], p[f"claw_{s}_pinch"] = [("X", -12 * k), ("Z", d * 14 * k)], [("X", -22 * k)], [("Y", -d * 16 * k)]
        at.z = -.10 * size * k
    if clip in ("Idle", "Walk"):                            # the legs do not roll with it, so the feet stay on the ground
        for i in (1, 2, 3):
            for s, d in SIDES:
                p[f"leg_{s}_{i}a"] = p[f"leg_{s}_{i}a"] + [(a, -v) for a, v in p["body"]]
    return p, at


water["NAMES"], water["crab"] = ["old_barnacle"], hermit
water["main"]()
