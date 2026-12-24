"""Ice Wolf: a white wolf with a thick ruff and big spikes of ice on neck and shoulders."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ravnsfjord_common import *

R = 1.18


def shape(m):
    wolf(m, 1.04, R, 1.06)
    ices(m, [((0, -64, 118), (0, -54, 149), 7.5, "neck_02", False, True), ((0, -44, 110), (0, -28, 142), 8, "spine_03", False, True), ((0, -22, 100), (0, -4, 126), 6.5, "spine_03", False, False), ((15, -58, 110), (37, -46, 136), 7, "neck_01", True, True),
             ((19, -38, 98), (46, -24, 117), 7, "spine_03", True, False), ((21, -44, 86), (43, -38, 92), 5, "spine_03", True, False)])


def body_p(q):
    coat(q, WHITE, 1)
    q.mix(WHITE[1], .45 * step(-.2, -.8, q.N[:, 2]))
    q.mix("#7fb2d2", .3 * step(.5, .8, noise(q.P, 13, 6)))


PAINT = {**wolf_paint(WHITE), "body": body_p, "head": lambda q: wolf_face(q, WHITE, R), "ice": shard}
make_monster("ice_wolf", "hound", 200, (2000, 250), shape, PAINT, axis=1, apart=("ice",))
