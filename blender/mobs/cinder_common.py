"""Shared code of the Cinder Forum enemies, on top of labyrinth_common: ash skin, lava cracks, Roman armour, beasts of coal,
and `fit`, which changes the sizes of a body (short legs, big head) and keeps the direction and roll of every bone.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labyrinth_common as lab
from labyrinth_common import *

HOT, HOT_L = "#ff6f16", "#ffc65c"
ASH = ("#85807e", "#3a373c", "#c4beba")
COAL = ("#4a474e", "#1d1b21", "#827e86")
IRON = ("#5d5b60", "#232227", "#aeaab0")
BRONZE = ("#94693c", "#3a2519", "#e4b87a")
HIDE = ("#5a3b2c", "#261715", "#8c6248")
BIG = [(124, -1, 18, 13, 13), (134, -1, 22, 16, 16), (147, -2, 22, 16, 14), (160, -2, 25, 18, 15), (174, -1.5, 32, 23, 19), (188, 0, 35, 23.5, 21), (199, 1.5, 31, 17, 19), (208, 2, 20, 12, 15), (216, 1, 11.5, 10, 11.5), (229, -1, 10.5, 9, 10.5)]

# ---------------------------------------------------------------- sizes of the skeleton
NEXT = {"thigh": "calf", "calf": "foot", "upperarm": "lowerarm", "lowerarm": "hand", "fl_upper": "fl_lower", "fl_lower": "fl_paw", "hl_upper": "hl_lower", "hl_lower": "hl_paw", "tail_01": "tail_02", "tail_02": "tail_03"}


def joints_of(kind):
    """Joints of the plain skeleton: name -> (parent, head)."""
    src = "nemean_hound" if kind == "hound" else "cyclops"
    with bpy.data.libraries.load(os.path.join(lab.HERE, src, src + ".blend")) as (a, b):
        b.objects = ["root"]
    out = {b.name: (b.parent.name if b.parent else None, np.array(b.head_local)) for b in b.objects[0].data.bones}
    return out


def fitted(J, sizes, shift, ground):
    """New joints and the 3x3 size of every bone. sizes: bone without side -> (length, thickness) or one number."""
    M, new = {}, {}
    for n, (p, h) in J.items():                   # parents come before their children
        base = n[:-2] if n[-2:] in ("_l", "_r") else n
        s = sizes.get(base, 1.)
        a, b = s if isinstance(s, tuple) else (s, s)
        to = NEXT.get(base)
        if to:
            d = unit(J[to + n[len(base):]][1] - h)
        else:
            d = unit((0, .97, -.23)) if base == "tail_03" else np.array((0, 0, 1.))
        M[n] = np.eye(3) * b + np.outer(d, d) * (a - b)
        o = np.array(shift.get(base, (0, 0, 0)), float) * ((-1 if n.endswith("_r") else 1), 1, 1)
        new[n] = h + o if p is None else new[p] + M[p] @ (h - J[p][1]) + o
    up = J[ground][1][2] - new[ground][2]
    return {n: h + (0, 0, up) for n, h in new.items()}, M


def make_monster(name, kind, size, limits, shape, PAINT, axis=2, apart=(), sizes=None, shift=None, body=True):
    """build() of the labyrinth, with other sizes of the bones. body False: the mesh is already drawn on the new skeleton."""
    if kind == "hero" and sizes is None:             # a larger head, set lower: it must read from above
        sizes, shift = {"head": 1.14, "neck_02": 1.1, "hand": 1.05}, shift or {"head": (0, -1.5, -4.5)}
    if not sizes and not shift:
        return lab.build(name, kind, size, limits, shape, PAINT, axis=axis, apart=apart)
    J = joints_of(kind)
    new, M = fitted(J, sizes or {}, shift or {}, "foot_l" if kind == "hero" else "fl_paw_l")

    def bend(v, w):
        t = sum(w.values())
        return tuple(sum((new[b] + M[b] @ (np.array(v) - J[b][1])) * x for b, x in w.items()) / t)
    tall = 1.
    if body:
        m = Mesh(0)
        shape(m)
        use = {i for f, p in zip(m.f, m.part) if p not in apart for i in f}
        a, b = np.array([m.v[i] for i in use]), np.array([bend(m.v[i], m.w[i]) for i in use])
        span = lambda p: p[:, axis].max() - (0 if axis == 2 else p[:, axis].min())
        tall = span(a) / span(b)
    old_make, old_skeleton = wc.make, lab.skeleton

    def make(mesh, *a):
        if body:
            mesh.v = [bend(v, w) for v, w in zip(mesh.v, mesh.w)]
        ob = old_make(mesh, *a)
        z = np.array([v.co for v in ob.data.vertices])
        print("CHECK", ob.name, "after fit", np.round(np.ptp(z, axis=0)).astype(int), "z %.1f" % z[:, 2].min())
        return ob

    def skeleton(kind, k, joints):
        arm = old_skeleton(kind, k, joints)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        at = {b.name: (V(new[b.name] * k), V(new[b.name] * k) + (b.tail - b.head), b.roll) for b in arm.data.edit_bones}
        for b in arm.data.edit_bones:
            b.head, b.tail, b.roll = at[b.name]
        bpy.ops.object.mode_set(mode="OBJECT")
        return arm
    wc.make, lab.skeleton = make, skeleton
    try:
        lab.build(name, kind, size * tall, limits, shape, PAINT, axis=axis, apart=apart)
    finally:
        wc.make, lab.skeleton = old_make, old_skeleton


# ---------------------------------------------------------------- painters
def over(q, k, f):
    """Painter f only where k is 1."""
    c, g = q.C.copy(), q.G.copy()
    f(q)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    q.G[:] = g * (1 - k) + q.G * k


def around(q):
    """Flat places on an upright body: round it, and up."""
    return np.c_[np.arctan2(q.x, -q.y) * 24, q.z]


def along(q, w=50, l=90):
    return np.c_[q.S * w, q.T * l]


def lava(q, uv, size=15, w=1.1, seed=0, amount=.5, dark="#1b1014", plain=.5, k=1.):
    """Cracks between plates of stone; in some places (amount) molten light shows in them."""
    n = noise(q.P, size * .45, seed + 3) - .5
    d, _ = cracks(uv + np.c_[n, -n] * size * .35, size, seed)
    m = step(1 - amount - .12, 1 - amount + .12, .5 + 1.5 * (noise(q.P, size * 1.7, seed + 9) - .5)) * k
    q.mix(dark, plain * k * step(1.1, .4, d))
    q.mix("#8f2f14", .6 * m * step(w + 4, w, d))
    q.mix("#2a0f0c", .7 * m * step(w + 1.6, w + .4, d))
    glow(q, m * step(w + .5, w * .1, d), HOT, HOT_L)


def seam(q, P, pts, w=1.4, k=1.):
    """One molten crack drawn by hand."""
    n = (noise(q.P, 5, 21) - .5) * 3
    d, at = line(P + np.c_[n, n * .6], pts)
    w = w * (.35 + .65 * np.sin(np.pi * np.clip(at, .1, .9)))
    q.mix("#8f2f14", .55 * k * step(w + 4, w, d))
    q.mix("#2a0f0c", .8 * k * step(w + 1.6, w + .4, d))
    glow(q, k * step(w + .5, w * .25, d), HOT, HOT_L)


def flame_p(q, base="#b8330f", mid="#ff7a1c", tip="#ffe48c", dark=0.):
    """A solid flame: T from root to tip. dark: length of a coal root."""
    t = np.clip(q.T + .25 * (noise(q.P, 6, 5) - .5), 0, 1)
    q.base(base)
    q.mix(mid, step(.05, .45, t))
    q.mix(tip, step(.5, .95, t))
    q.mix("#ffc04a", .6 * step(.25, .08, np.abs(q.S * 2 % 1 - .5)) * step(.1, .4, t))
    q.G[:] = .6 + .4 * t
    if dark:
        k = step(dark + .15, dark - .1, t)
        q.mix(COAL[0], k)
        q.mix(COAL[1], .6 * k * step(.2, .4, np.abs(q.S * 5 % 1 - .5)))
        q.G *= 1 - k


def hot_iron(q, base="#e8742a", seed=3):
    """A blade that glows."""
    s, n = np.abs(q.S * 2 % 1 - .5), noise(q.P, 6, seed)
    q.base(base)
    q.mix("#ffb648", step(.42, .6, n))
    q.mix("#ffe9a4", step(.32, .46, s) * step(.3, .5, n) + .6 * step(.62, .74, n))
    q.mix("#a83c12", .75 * step(.07, .02, np.abs(s - .14)) + .5 * step(.4, .28, n))
    q.G[:] = .65 + .35 * step(.4, .65, n)


def bricks(q, u, v, wide=13, high=7, seed=4, hot=.0):
    """Sooty Roman bricks; hot: share of glowing joints."""
    row = np.floor(v / high)
    c = u / wide + .5 * (row % 2)
    a, b = np.abs(c % 1 - .5) * wide, np.abs(v / high % 1 - .5) * high
    d = np.minimum(wide / 2 - a, high / 2 - b)
    r = np.modf(np.abs(np.sin(np.floor(c) * 12.9 + row * 78.2 + seed)) * 437.5)[0]
    tone(q, "#74463a", "#33201f", "#a86b54", seed, 8, .8)
    q.mix("#3d2a2b", .6 * step(.55, .8, r))
    q.mix("#a35c42", .45 * step(.3, .1, r))
    q.mix("#c08468", .4 * step(1.7, 1., d) * step(0, .4, v / high % 1 - .5))
    q.mix("#1c1416", step(.95, .5, d))
    if hot:
        glow(q, step(.9, .4, d) * step(.62, .72, noise(q.P, 15, seed + 2)) * hot, HOT, None)


class Look:
    """Colours of one figure and the painters made of them. metal, skin, leather: (base, dark, light); trim: (base, light)."""
    def __init__(L, metal=BRONZE, skin=ASH, trim=("#c79350", "#ffe2a4"), leather=HIDE, pat=None, am=.4, crack=.4, eye="#ff9a2a"):
        L.M, L.K, L.R, L.H, L.pat, L.am, L.crack, L.eye = metal, skin, trim, leather, pat, am, crack, eye

    def metal(L, q, seed=1):
        metal(q, *L.M, seed, L.pat, L.am)

    def skin(L, q, seed=1):
        tone(q, *L.K, seed, 10, .85)

    def hide(L, q, seed=3):
        leather(q, *L.H, seed)

    def trim(L, q, d, w=1.4):
        edge(q, d, w, *L.R)

    def cuirass(L, q, crack=None):
        """Breastplate shaped like a chest."""
        L.metal(q)
        muscles(q, L.M[1], L.M[2], .9)
        c = L.crack if crack is None else crack
        if c:
            lava(q, around(q), 19, 1., 5, c, plain=0)
        L.trim(q, np.where(q.N[:, 1] < .25, np.hypot(np.abs(q.x), q.z - 217) - 16, 99))
        q.mix(L.K[1], step(214, 217, q.z))
        L.trim(q, q.z - 148.5, 2.2)

    def chest(L, q, crack=None, straps=(), stud=None):
        """Bare chest. straps: 1 from the left shoulder down to the right, -1 the other way."""
        L.skin(q)
        muscles(q, L.K[1], L.K[2], 1.)
        c = L.crack if crack is None else crack
        if c:
            lava(q, around(q), 17, 1.1, 5, c, L.K[1], .25)
        for s in straps:
            d, _ = line(np.c_[q.x * s, q.z], [(34, 210), (0, 182), (-30, 152)])
            over(q, step(4.4, 4., d), L.hide)
            q.mix(INK, .85 * step(5., 4.5, d) * step(3.7, 4.1, d))
            rivets(q, q.z, d, 8, 1., stud or L.R[1])

    def arm(L, q, top=.31, guard=.6, crack=None, rings=True):
        """top: metal down to here; guard: metal from here to the wrist."""
        L.skin(q, 2)
        limb_lines(q, L.K[1], L.K[2], .9)
        c = L.crack if crack is None else crack
        if c:
            lava(q, along(q), 15, 1., 8, c, L.K[1], .2)
        k = np.maximum(step(top, top - .01, q.T), step(guard, guard + .01, q.T))
        over(q, k, lambda q: L.metal(q, 4))
        for t in (top, guard, .95):
            if 0 < t < 1:
                L.trim(q, (q.T - t) * 80, 1.3)
        if rings and guard < 1:
            q.mix(L.M[1], .8 * step(.03, .012, np.abs(np.abs(q.S - .5) - .15)) * step(guard + .03, guard + .05, q.T) * step(.93, .9, q.T))

    def leg(L, q, greave=.56, cloth=None, crack=None):
        L.skin(q, 3) if cloth is None else tone(q, *cloth, 3)
        limb_lines(q, (cloth or L.K)[1], (cloth or L.K)[2], .7, False)
        c = L.crack if crack is None else crack
        if c and cloth is None:
            lava(q, along(q, 55, 120), 17, 1., 11, c, L.K[1], .2)
        if greave < 1:
            over(q, step(greave, greave + .01, q.T), lambda q: L.metal(q, 6))
            for t in (greave, .95):
                L.trim(q, (q.T - t) * 110, 1.5)
            q.mix(L.M[2], .6 * step(.05, .02, np.abs(q.S - .5)) * step(greave + .02, greave + .04, q.T))
            q.mix(L.M[1], .7 * step(.03, .012, np.abs(np.abs(q.S - .5) - .14)) * step(greave + .03, greave + .06, q.T) * step(.92, .88, q.T))

    def wraps(L, q, a, b=.96):
        """Leather bands round a leg or arm from a to b."""
        k = step(a, a + .01, q.T) * step(b + .01, b, q.T)
        over(q, k, L.hide)
        q.mix(L.H[1], .9 * k * step(.3, .44, np.abs((q.T * 26 + q.S) % 1 - .5)))

    def hand(L, q):
        L.skin(q, 7)
        fist_lines(q, L.K[1])

    def glove(L, q):
        L.metal(q, 7)
        fist_lines(q, L.M[1])

    def sandal(L, q):
        """Bare foot with straps."""
        L.skin(q, 9)
        k = np.minimum(1, sum(step(.05, .035, np.abs(q.T - t)) for t in (.12, .34, .55, .74)))
        over(q, k, L.hide)
        q.mix(L.H[1], step(.7, .85, q.N[:, 2] * -1))
        q.mix(INK, .7 * step(.02, .008, np.abs(q.S * 7 % 1 - .5) / 7) * step(.86, .9, q.T))

    def boot(L, q):
        L.metal(q, 9)
        mace_rings(q, (.35, .5, .65, .8), .014, L.M[1])

    def plate(L, q, size=34):
        """Shoulder plate, knee, boss: two rims."""
        L.metal(q, 7)
        r = np.hypot(q.S - .5, q.T - .5) * 2
        L.trim(q, (r - .86) * size / 2, 1.4)
        L.trim(q, (r - .36) * size / 2, 1.)

    def bands(L, q, n=4):
        """Shoulder of Roman plates that overlap."""
        L.metal(q, 7)
        k = q.T * n % 1
        q.mix(INK, .85 * step(.14, .05, k))
        q.mix(L.M[2], .7 * step(.12, .2, k) * step(.42, .28, k))
        rivets(q, q.S * 36, (np.floor(q.T * n) / n + .55 / n - q.T) * 34, 12, 1., L.R[1])

    def belt(L, q, wide=16):
        L.hide(q)
        L.trim(q, (np.abs(q.T - .5) - .37) * wide, 1.)
        rivets(q, q.S * 110, (q.T - .5) * wide, 11, 1.6, L.R[1])

    def helm(L, q, slits=True, brow=True):
        L.metal(q, 4)
        if slits:
            helm_slits(q, L.eye, 1., trim=L.R[1])
        if brow:
            brush(q, [(2, -16, 247), (7, -14, 249.5), (13, -6, 247)], 1.2, L.R[0])
        L.trim(q, np.where(q.y > -6, q.z - 219, 99))

    def galea(L, q, face=None):
        """Roman helmet with an open face between cheek plates."""
        face = face or L.K
        f = step(.25, -.05, q.N[:, 1])
        X = np.abs(q.x)
        k = f * step(9.4, 8.8, X) * step(246, 245, q.z) * step(218, 219, q.z)
        cheek = f * step(225, 226, 248 - 1.0 * X - q.z + 200) * 0 + f * step(3.9, 4.5, X + .12 * (q.z - 222)) * step(236.5, 235.5, q.z)
        tone(q, *face, 2, 8, .8)
        human_face(q, face[1], face[2], L.eye, 1., face[1], r=1.8)
        k = k * (1 - np.clip(cheek, 0, 1))
        c, g = q.C.copy(), q.G.copy()
        L.metal(q, 4)
        q.C[:] = c * k[:, None] + q.C * (1 - k[:, None])
        q.G[:] = g * k
        q.mix(INK, .9 * step(.02, .2, k) * step(.98, .8, k))
        L.trim(q, np.where((f > .5) & (X < 12), q.z - 247.5, 99), 1.7)
        brush(q, [(9.4, -11, 246), (9.6, -11, 236)], 1.1, L.R[0], thin=False)
        dot(q, (8, -12, 230), 1.5, L.R[1])
        L.trim(q, np.where(q.y > 0, q.z - 221, 99))

    def feathers(L, q, col, dark, light, n=24, band=.32):
        """Crest: S = .5 is the outer edge."""
        q.base(col)
        u = np.abs(q.S - .5)
        q.mix(light, .75 * step(.28, .0, u))
        q.mix(dark, .8 * step(.24, .42, np.abs(q.T * n % 1 - .5)))
        q.mix(L.R[0], step(band, band + .03, u))
        q.mix(INK, step(.03, .01, np.abs(u - band)))

    def strips(L, q, n, col=None, stud=True):
        pteruges(q, n, *(col or L.H), None, L.R[1] if stud else None)
        L.trim(q, (q.T - .05) * 50, 2.)

    def blade(L, q):
        steel(q, "#a2a6ab", "#4d5058", "#eff2f3")
        s = np.abs(q.S * 2 % 1 - .5)
        q.mix("#ffffff", .7 * step(.3, .45, s))
        q.mix("#4d5058", .6 * step(.05, .02, np.abs(s - .1)))

    def hilt(L, q):
        L.hide(q)
        q.mix(L.H[1], .7 * step(.25, .4, np.abs(q.T * 9 % 1 - .5)))
        q.mix(L.R[0], step(.3, .27, q.T))

    def shaft(L, q, tip=.93):
        wood(q, "#55382a", "#251614", "#84604a")
        q.mix(L.R[0], step(tip, tip + .01, q.T) + step(.04, .03, q.T))
        mace_rings(q, (.05, tip), .006)
        q.mix("#251614", .8 * step(.25, .4, np.abs((q.T * 70) % 1 - .5)) * step(.07, .065, np.abs(q.T - .5)))


# ---------------------------------------------------------------- pieces of the body
def roman_shoulders(m, r=1., c=(33, 3, 204.5), mirror=True, side=1, low=True):
    """Two plates over each shoulder."""
    shoulder(m, c=c, d=(.62, -.05, .78), rx=18 * r, ry=19 * r, high=11 * r, n=11, lip=6, mirror=mirror, side=side)
    if low:
        m.dish("plate", (side * (c[0] + 9 * r), 3, c[2] - 13), (side * .88, -.05, .45), 11.5 * r, 15 * r, 5, on("upperarm_l" if side > 0 else "upperarm_r"), n=8, rings=(0, 1), lip=4, up=(0, -1, 0), mirror=mirror, skip=True)


def neck_guard(m, r=1., part="guard_h"):
    """The brim behind a Roman helmet."""
    m.limb(part, [(0, -2 * r, 227 - 3, 13 * r, 12 * r, "head", dict(bb=13.5 * r)), (0, 0, 217.5, 18.5 * r, 14 * r, "head", dict(bb=22 * r))], 8, plane=(0, 0, -1), arc=(100, 260), both=True, size=(50, 12), skip=True)


def brim(m, r=1., z=243, part="brim", wide=21):
    """The wide brim of a gladiator's helmet."""
    m.limb(part, [(0, -3, z + 3, 13 * r, 13 * r, "head", dict(bb=14.6 * r)), (0, -3.5, z - 1.5, wide * r, (wide + 2) * r, "head", dict(bb=wide * r))], 14, plane=(0, 0, -1), both=True, size=(90, 14), fn=6)


def cheeks(m, r=1., part="cheek"):
    """Cheek plates that stand out."""
    m.limb(part, [(9.6 * r, -11 * r, 236, 1.4, 5 * r, "head"), (8 * r, -14 * r, 226, 1.4, 5 * r, "head"), (5 * r, -15 * r, 218, 1, 2, "head")], 4, up=(-.55, -.8, 0), plane=(0, 0, -1), mirror=True, caps=(None, 0), size=(16, 22), skip=True)


def belt(m, w=1., d=1., buckle=True, z=148.5, high=12):
    m.limb("belt", [(0, -2, z + high / 2, 25.5 * w, 21 * d, None, dict(bb=19 * d)), (0, -2, z - high / 2, 27 * w, 22 * d, None, dict(bb=20 * d))], 12, W=lambda *a: {"pelvis": .6, "spine_01": .4}, plane=(0, 0, -1), caps=(-1, -1), size=(110, high * 1.2), skip=True, e=.88)
    if buckle:
        m.dish("buckle", (0, -24 * d, z), (0, -1, .03), high * .72, high * .72, 3, on("pelvis"), n=8, rings=(0, .7, 1), lip=2, skip=True, big=1.6)


def cape(m, w=1., low=52, jag=24, part="cape", n=12):
    m.limb(part, [(0, 6, 214, 22 * w, 11, None), (0, 9, 204, 31 * w, 16, None), (0, 15, 172, 34 * w, 19, None), (0, 24, 118, 41 * w, 24, None), (0, 34, low, 48 * w, 28, None)], n, W=cape_w, up=(0, 1, 0), plane=(0, 0, -1), arc=(-84, 84), both=True, jag=jag, size=(110, 120), fn=5, fr=[0, 2, 4])


def one_side(m, build):
    """Runs build() with nothing mirrored."""
    m.grid = lambda *a, mirror=False, **k: Mesh.grid(m, *a, mirror=False, **k)
    try:
        build()
    finally:
        del m.grid


def flame(m, part, pts, W, up=(1, 0, 0), thin=.35, n=5, mirror=False, skip=False, size=(24, 40), fr=None):
    """A solid flame through points (x, y, z, half width), flat towards `up`."""
    st = [(*p[:3], p[3], max(.1, p[3] * thin), W(p[:3]) if callable(W) else W) for p in pts]
    m.limb(part, st, n, up=up, mirror=mirror, size=size, fn=3, fr=fr, skip=skip)


def beast_legs(m, r=1., n=8, foot="paw", low=1., claw=True):
    """Legs of a living beast on the hound skeleton. low: thickness under the elbow."""
    F, E, P = "fl_upper_l", "fl_lower_l", "fl_paw_l"
    st = [(14, -44, 92, 9, 14, {"spine_03": .5, F: .5}, 1), (18, -45, 77, 10.5, 14, F, 1), (18.5, -45, 61, 8.4, 10.5, F, 1), (18, -45, 45, 6.6, 7.4, {F: .5, E: .5}, low), (17.6, -44, 30, 6, 6.6, E, low), (17, -42, 13, 5.4, 6, {E: .5, P: .5}, low)]
    fr = [0, 2, 5] if m.poor else [0, 2, 3, 5]
    m.limb("leg", [(x, y, z, a * r * k, b * r * k, w) for x, y, z, a, b, w, k in st], n, mirror=True, fr=fr, fn=3 if m.poor else 4, big=1.1)
    F, E, P = "hl_upper_l", "hl_lower_l", "hl_paw_l"
    st = [(12, 48, 91, 9, 15, {"pelvis": .5, F: .5}, 1), (17, 49, 77, 11, 17, F, 1), (18.4, 53, 62, 9, 13, F, 1), (18, 62, 45, 6, 7.6, {F: .5, E: .5}, low), (17.6, 63, 30, 5, 6, E, low), (17, 58.5, 13, 5, 5.6, {E: .5, P: .5}, low)]
    m.limb("hind", [(x, y, z, a * r * k, b * r * k, w) for x, y, z, a, b, w, k in st], n, mirror=True, fr=fr, fn=3 if m.poor else 4, big=1.1)
    r = r * low
    for y, w in ((-42, "fl_paw_l"), (58, "hl_paw_l")):
        if foot == "hoof":
            m.limb("hoof", [(17, y, 15, 6 * r, 6.4 * r, w), (17, y - 2, 10, 7.4 * r, 8 * r, w), (17, y - 4, 0, 8.6 * r, 10.5 * r, w)], 8, plane=(0, 0, -1), mirror=True, caps=(None, 0), fr=[0, 2], fn=3 if m.poor else 4)
            continue
        m.limb("paw", [(17, y + 6, max(6, 6 * r), 5 * r, 6 * r, w), (17, y - 3, max(7, 7 * r), 7 * r, 7 * r, w), (17, y - 13, max(5, 5 * r), 8.6 * r, 5 * r, w), (17, y - 19, max(3.4, 3.4 * r), 7 * r, 3.4 * r, w)], 8, up=(0, 0, 1), plane=(0, -1, 0), mirror=True, caps=(0, 1), fr=[0, 3] if m.poor else [0, 2], fn=3 if m.poor else 4, e=.7)
        if claw and not m.far:
            for x in (-5, 0, 5):
                m.horn("claw", [(17 + x * r, y - 18, 4, 2.2), (17 + x * 1.15 * r, y - 24, 3.6, 1.7), (17 + x * 1.2 * r, y - 29, .4, .2)], on(w), n=4, size=(14, 16), up=(0, 0, 1))


def beast_head(m, st, jaw, maw, teeth=(), n=12, W="head", neck=None):
    """A head drawn from stations (y, z, half width, up, down), with an open jaw."""
    row = lambda s, w: [(0, y, z, a, b, w, dict(bb=c)) for y, z, a, b, c in s]
    m.limb("head", row(st, W), n, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 2), big=1.8, fn=5, fr=[0, 2, len(st) - 1], e=.88)
    m.limb("jaw", row(jaw, "jaw"), 8, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 1.5), big=1.2, fn=4, fr=[0, len(jaw) - 1], e=.8)
    m.limb("maw", [(0, y, z, a, b, w, dict(bb=c)) for (y, z, a, b, c), w in zip(maw, ("head", {"head": .5, "jaw": .5}, {"head": .5, "jaw": .5}))], 8, up=(0, 0, 1), plane=(0, -1, 0), caps=(None, 1), size=(40, 26), fn=4, fr=[0, 2])
    if not m.far:
        for x, y, z, l in teeth:
            m.horn("tooth", [(x, y, z, 1.9), (x * .96, y + .5, z - l, .15)], on("head" if l > 0 else "jaw"), n=4, size=(10, 10))


def trunk_w(p, *_):
    """hound_w, and the neck in front of it."""
    if p[1] > -52:
        return hound_w(p)
    return mixw({"spine_03": 1.}, {"neck_01": 1.}, min(1, (-52 - p[1]) / 14))


def moved(q, v):
    """Shifts the paint points of a part by v."""
    q.P = q.P + np.array(v, float)
    q.x, q.y, q.z = q.P.T


def beast_leg_p(q, col, seed=3, amount=.45, hoof=False, size=15):
    tone(q, *col, seed, 9, .85)
    P = along(q, 40, 90)
    for pts, w in (([(12, 8), (17, 24), (14, 38)], 1.1), ([(27, 6), (24, 26), (26, 42)], 1.1), ([(17, 48), (18, 64), (16, 80)], .9)):
        d, at = line(P, pts)
        q.mix(col[1], .8 * step(1.6, .4, d) * np.sin(np.pi * np.clip(at, .05, .95)))
        d, _ = line(P - (2, 0), pts)
        q.mix(col[2], .35 * step(1.6, .3, d))
    if amount:
        lava(q, along(q, 52, 90), size, 1.1, seed + 4, amount, col[1], .3)


def paw_p(q, col, hot=0.):
    tone(q, *col, 7, 6, .8)
    q.mix(INK, .85 * step(.022, .008, np.abs(np.abs(q.S - .5) - .07)) * step(.55, .7, q.T))
    if hot:
        glow(q, hot * step(.78, .95, q.T), HOT, HOT_L)


claw_p = lambda q: (q.base("#ff8a2a"), q.mix("#ffe08a", step(.4, 1, q.T)), glow(q, .5 + .5 * q.T, "#ff9a34", "#ffe08a", .9))


if __name__ == "__main__":
    all_sheet([[(n, 50 if n == "ember_hound" else 0) for n in ("cinder_imp", "ash_legionary", "ember_hound", "lava_slinger", "arena_netter", "hellfire_crusader")],
               [(n, 45 if n in ("magma_bull", "ash_lion") else 0) for n in ("pit_champion", "ash_centurion", "magma_bull", "vestal_of_embers", "chariot_breaker", "forge_golem", "ash_lion", "praetorian_of_cinders")],
               [(n, 42 if n == "salamander_queen" else 0) for n in ("beastmaster", "salamander_queen", "forge_master_ignis", "gladiator_of_ash")]], os.path.join(HERE, "cinder_all.png"))
