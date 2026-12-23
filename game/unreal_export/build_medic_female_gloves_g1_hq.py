"""The Medic's set gloves (G1): the fists and sleeves of the G0 script, with a flared cuff, green bracer and gem.

  blender -b --factory-startup --python game/unreal_export/build_medic_female_gloves_g1_hq.py -- medic
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from build_medic_female_gloves_g0_hq import run


def build_g1(gloves, joints):
    for side in "lr":
        gloves.hand(joints, side, 1, gloves.lod == 2)
        if gloves.lod == 2:
            continue
        # a gold-rimmed green gem on the back of the hand
        wrist, _, _, row, back, ahead, length = gloves.frame(joints, side)
        gloves.bone = f"hand_{side}"
        center = wrist + ahead * length * .56 + back * 31
        for size, tone, lift in ((11, "gold", 0), (7, "glow", 3)):
            gloves.plate_on_hand([center + row * x * size + ahead * y * size + back * lift
                                  for x, y in ((0, -1.3), (1, 0), (0, 1.3), (-1, 0))], back, tone)


if __name__ == "__main__":
    run(1, build_g1)
