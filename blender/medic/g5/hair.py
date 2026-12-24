"""Measured hair of ../head/shape.py, near and LOD2. From ../g4/drape.py."""
import importlib.util, math, os
import numpy as np
import shape as S
_c = {}
def hair(lod):
    """triangles (n, 3, 3) in cm: hair without the front braids, front braids, whole head"""
    if lod not in _c:
        sp = importlib.util.spec_from_file_location("medic_head_shape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../head/shape.py")); h = importlib.util.module_from_spec(sp); sp.loader.exec_module(h)
        flip = lambda r: [(-a, b, c, d) for a, b, c, d in r]; T = lambda m: np.array([h.cm(p) for p in m.v])[np.array(m.f)]
        a, b = h.Mesh(), h.Mesh(); h.mantle(a, lod)
        if lod == 2:
            for p, i in ((h.SWOOP_R, 0), (h.SWOOP_L, 1)): h.lock(a, [p[1], p[3], p[6], p[10]], f"lock{i}", 3, .75, 3)
            for p in (h.FBRAID, flip(h.FBRAID)): h.lock(b, [p[0], p[4], p[8]], "braid", 3, .8, 3)
        else:
            h.lock(a, h.SWOOP_R, "lock0", 15, .40); h.lock(a, h.SWOOP_L, "lock1", 15, .40); h.lock(a, h.BBRAID, "braid", 21, .8, 6, zig=.78)
            for p in (h.SBRAID, flip(h.SBRAID)): h.lock(a, p, "braid", 13, .7, 6, zig=.95, v=(0, .6))
            for (x, t, s, w), i in zip(h.BACKS, range(4)): h.lock(a, h.back_lock(x, t, s, w), f"lock{i}", 9, .30, 6, s < 0)
            for p in (h.FBRAID, flip(h.FBRAID)): h.lock(b, p, "braid", 21, .8, 6, zig=.78)
        _c[lod] = T(a), T(b), T(h.head(lod))
    return _c[lod]
def cloud(T, k=6):
    w = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)])/k; return np.einsum("wv,tvc->twc", w, T).reshape(-1, 3)
