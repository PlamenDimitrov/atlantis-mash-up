"""Shared code of the Meridian enemies, on top of ravnsfjord_common: brass, uniforms and coats, porcelain, clock faces, gears,
wind-up keys, lamps and hats. Running this file makes the picture of all 18.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ravnsfjord_common as rav
from ravnsfjord_common import *

lab = rav.lab
BLUE = ("#2c62bd", "#132a63", "#7db1f2")
NAVY = ("#3a5078", "#172138", "#8eabd2")
BRASS = ("#bd8b3d", "#53351a", "#ffe19c")
COPPER = ("#a4613c", "#43221a", "#eaac7c")
IRON = ("#6a717d", "#262a32", "#bcc5cf")
BLACK = ("#3b3e48", "#14151b", "#868d9c")
CREAM = ("#ddd4c0", "#8d8070", "#fffaee")
PORC = ("#dde3ec", "#8995ad", "#ffffff")
BROWN_ = ("#6b4630", "#2c1b15", "#a5764f")
GOLD = ("#c7953f", "#ffe7a6")
LAMP, LAMP_L = "#ffb53a", "#fff2be"
TEAL, TEAL_L = "#2fe0cc", "#dcfff8"
MAN_ = [(124, -1, 18.5, 12, 14), (134, -1, 20.5, 14, 16), (147, -2, 18, 13.5, 13), (160, -2, 20, 14.5, 13.5), (174, -2, 24.5, 18, 15), (186, -1, 27, 18.5, 16.5), (198, 1, 26, 14.5, 16), (208, 2, 16.5, 10, 12.5), (216, 1, 9.6, 9, 10), (229, -1, 8.4, 8, 9)]
LADY = [(124, -1, 18, 12, 14), (134, -1, 20, 14, 16), (147, -2, 14.4, 11.4, 11), (160, -2, 17.4, 13.2, 11.8), (174, -2, 22.5, 18.5, 13.5), (186, -1, 24, 18, 15), (198, 1, 22.5, 13, 14.5), (208, 2, 14, 9, 11), (216, 1, 7.6, 6.8, 7.6), (229, -1, 6.8, 6.4, 7.2)]


# ---------------------------------------------------------------- painters
def brass(q, seed=1, col=BRASS, pat="#6f8f80", am=.12):
    metal(q, *col, seed, pat, am)


def disc(q):
    """Distance from the middle (1 = rim) and angle (0 = up, clockwise) on a dish."""
    x, y = q.S - .5, .5 - q.T
    return np.hypot(x, y) / .47, np.arctan2(x, y)


def clock_p(q, hour=10, minute=9, lit=0., rim=.80, face=CREAM, col=BRASS, ink="#221d22"):
    """A clock face: brass rim, twelve painted numbers of one to three strokes, two hands. lit: how much the face glows."""
    r, a = disc(q)
    metal(q, *col, 4)
    k = step(rim + .01, rim - .01, r)
    q.mix(face[0], k), q.mix(face[2], .8 * k * step(.7, .1, r)), q.mix(face[1], .5 * k * step(rim - .12, rim, r))
    q.mix(ink, .95 * step(.035, .02, np.abs(r - rim)))
    h = (a / math.tau * 12) % 12
    n = np.round(h).astype(int) % 12
    d = (h - np.round(h)) * math.tau / 12 * r
    strokes = np.array([3, 1, 2, 3, 2, 1, 2, 3, 3, 2, 1, 2])[n]
    band = k * step(rim * .66, rim * .69, r) * step(rim * .95, rim * .92, r)
    for i in range(3):
        o = np.where(strokes > i, (i - (strokes - 1) / 2) * .062, 9)
        q.mix(ink, band * step(.03, .016, np.abs(d - o)))
    q.mix(col[1], .8 * k * step(.018, .008, np.abs(r - rim * .60)))
    P = np.c_[r * np.sin(a), r * np.cos(a)]
    if lit:
        glow(q, lit * k * step(ink and .0 or 0, .3, q.C.mean(1)), TEAL, TEAL_L, .75)
    for ang, l, w in ((hour / 12 * math.tau, rim * .52, .06), (minute / 60 * math.tau, rim * .80, .045)):
        t = np.array((math.sin(ang), math.cos(ang)))
        e, at = line(P, [t * -.1, t * l])
        w = w * (1.25 - at)
        q.mix(ink, step(w + .02, w - .01, e)), q.G.__imul__(1 - step(w + .02, w - .01, e))
    q.mix(col[0], step(.09, .07, r)), q.mix(col[2], step(.05, .03, r))


def gear_p(q, teeth=12, spokes=6, col=BRASS, hole="#1b1a20", hub=.30, inner=.68, seed=4):
    """A gear from gear(): painted spokes, dark gaps, a hub."""
    r, a = disc(q)
    metal(q, *col, seed)
    u = np.abs((a / math.tau * spokes) % 1 - .5) * math.tau / spokes * r
    k = step(hub, hub + .02, r) * step(inner, inner - .02, r) * step(.09, .11, math.tau / spokes / 2 * r - u)
    q.mix(hole, .95 * k)
    for t in (hub, inner):
        q.mix(col[1], .9 * step(.035, .015, np.abs(r - t)))
    q.mix(col[2], .8 * step(.03, .012, np.abs(r - inner - .06)) + .7 * step(.93, 1, r))
    q.mix(col[1], step(.14, .12, r)), q.mix(col[2], step(.09, .07, r))


def key_p(q):
    """The bow of a wind-up key from key(): two loops with painted holes."""
    metal(q, "#cf9c40", "#5c3a18", "#ffeaa8", 3)
    x, y = (np.abs(q.S - .5)) * 45, q.T * 33
    d = np.hypot(x - 11.5, y - 21.5)
    q.mix("#2a1a12", step(5.6, 5.1, d)), q.mix("#ffeeb4", .8 * step(.9, .4, np.abs(d - 7.4)))
    q.mix("#5c3a18", .8 * step(.7, .2, np.abs(d - 5.6)))


def porcelain(q, seed=2, cracks_=.5, blue=0.):
    """White glaze with thin cracks; blue: painted ornaments."""
    tone(q, *PORC, seed, 13, .75)
    q.mix("#ffffff", .7 * step(.55, .95, q.N[:, 2] * .5 - q.N[:, 1] * .5 + .3 * noise(q.P, 8, seed)))
    if cracks_:
        d, who = cracks(np.c_[q.x + .6 * q.y, q.z + .3 * q.y], 15, seed + 3)
        q.mix("#5b6276", cracks_ * step(.55, .15, d) * step(.5, .62, noise(q.P, 12, seed + 8)))
    if blue:
        n = noise(q.P, 5, seed + 5)
        q.mix("#4f7fd0", blue * step(.05, .02, np.abs(n - .5)) * step(.55, .7, noise(q.P, 14, seed + 1)))


def sleeve_p(q, col, cuff=None, trim=GOLD, at=.72, n=5, seed=2, skin=None):
    """A coat sleeve with a turned-up cuff."""
    cloth(q, *col, n, seed, .9)
    if cuff:
        over(q, step(at, at + .01, q.T), lambda q: cloth(q, *cuff, 4, seed + 1, .5))
    edge(q, (q.T - at) * 80, 1.2, *trim)
    edge(q, (q.T - .96) * 80, .9, *trim)
    rivets(q, (q.T - at) * 80 + 3, np.where((q.S > .5) & (q.T > at + .03), (q.S - .72) * 60, 99), 7, 1.2, trim[1])


def coat_hem(q, col, trim=GOLD, lining=None, n=11, seed=4, arc=None, w=1.4):
    """The lower part of a coat: folds, trimmed hem and front edges."""
    cloth(q, *col, n, seed, 1.)
    edge(q, (q.T - .955) * 90, w, *trim)
    edge(q, (np.abs(q.S - .5) - .485) * 160, w, *trim)


def boots_p(q, L, top=.52, cloth_=NAVY, stripe=None, boot=BLACK):
    """Trousers in high polished boots."""
    cloth(q, *cloth_, 4, 3, .7)
    if stripe:
        edge(q, np.abs(np.abs(q.S - .5) - .25) * 55, 1.1, *stripe)
    over(q, step(top, top + .01, q.T), lambda q: metal(q, *boot, 5, k=.8))
    q.mix(boot[2], .7 * step(.04, .015, np.abs(q.S - .42)) * step(top + .04, top + .08, q.T) * step(.9, .8, q.T))
    q.mix(INK, .9 * step(.012, .005, np.abs(q.T - top)))
    edge(q, (q.T - top - .015) * 110, .8, *L.R)


def shoe_p(q, col=BLACK):
    metal(q, *col, 9, k=.8)
    q.mix(col[2], .5 * step(.06, .02, np.abs(q.S - .44)) * step(.5, .7, q.T))


def man_p(q, L, eye="#3a4a66", glows=0., r=1.1, hairs=("#5b3a26", "#26150f", "#94643f"), moustache=None, cheeks=None, brow="#3a2418", lips="#8a4a40", old=False):
    """A drawn face with hair at the sides and back."""
    L.skin(q)
    head_space(q, r)
    human_face(q, L.K[1], L.K[2], eye, glows, lips, r=1.9)
    if cheeks:
        dot(q, (7.6, -12.5, 234.4), 2.6, cheeks, .6, soft=1.4)
    brush(q, [(1.8, -17, 243.6), (5.4, -15.5, 245.2), (10, -11, 244.4)], 1.2, brow, 1.)
    if old:
        for a, b in (((2.5, -16, 250), (9, -13, 250.6)), ((2, -16, 253), (8, -13, 253.6)), ((8.6, -12, 237), (11, -8, 234)), ((3.4, -16, 236), (6.6, -14, 230))):
            brush(q, [a, b], .8, L.K[1], .8)
    if moustache:
        d, at = line(np.c_[np.abs(q.x), q.z], [(0, 232.6), (4, 232), (7.6, 233), (9.6, 235.6)])
        q.mix(moustache, step(2.1 - 1.3 * at, 1.5 - 1.3 * at, d) * step(.1, -.2, q.N[:, 1]))
    if hairs:
        over(q, np.maximum(step(-1, 1, q.y + .12 * (q.z - 240)) * step(226, 229, q.z), step(250, 252, q.z)), lambda q: (coat(q, hairs, 4, (0, 0, 1), 1.6, .9)))


def mask_p(q, r=1.1, hairs=("#c8ced6", "#6d7785", "#ffffff"), eye=TEAL, glows=1., lips="#a8505a"):
    """A white porcelain mask."""
    porcelain(q, 2, 0)
    head_space(q, r)
    human_face(q, "#8b96ae", "#ffffff", eye, glows, lips, r=1.7, brow=False)
    brush(q, [(2, -17, 244.2), (5.6, -15.5, 246), (10, -11, 244.4)], .8, "#3a3f52", 1.)
    f = step(-3.4, -2.2, q.y)
    q.mix(INK, .9 * step(1.2, .4, np.abs(q.y + 2.8)))
    if hairs:
        over(q, f, lambda q: coat(q, hairs, 4, (0, 0, 1), 1.6, .8))


def tricorne(m, r=1., z=250., part="brim", n=15):
    """The brim of a three-cornered hat, one corner in front."""
    A = np.linspace(-math.pi, math.pi, (6 if m.far else n) + 1)
    P, ST = [], []
    for t, R, up in ((0, 12.6, 0), (.45, 17, -1), (1, 21, 6.5)):
        c = [math.cos(3 * a) for a in A]
        P.append([(math.sin(a) * (R + 7 * t * k) * r, (-2.6 - math.cos(a) * (R + 1 + 7 * t * k)) * r, 222 + (z - 222 + up - 5 * t * k) * r) for a, k in zip(A, c)])
        ST.append([(j / (len(A) - 1), t) for j in range(len(A))])
    if m.far:
        P, ST = P[::2], ST[::2]
    m.island(part, 120, 26)
    for s in (1, -1):
        m.grid(part, P, ST, on("head"), lambda q, s=s: (-.4 * q[0] * s, -.4 * (q[1] + 2.6) * s, 12 * s), first=None if s > 0 else False)


def lamp_p(q, a=LAMP, b=LAMP_L, frame=BRASS, n=6):
    """The glass of lantern(): bright panes in a frame."""
    q.base(a)
    s = np.abs(q.S * n % 1 - .5)
    h = np.hypot(s * 1.6, (q.T - .55) * 1.5)
    q.mix(b, step(.6, .1, h)), q.G.__setitem__(slice(None), .7 + .3 * step(.6, .1, h))
    k = np.maximum(step(.40, .43, s), np.maximum(step(.07, .05, q.T), step(.93, .95, q.T)))
    c = q.C.copy()
    metal(q, *frame, 3)
    q.C[:] = c * (1 - k[:, None]) + q.C * k[:, None]
    q.G[:] *= 1 - k


def liquid_p(q, seed=3, bands=(), top=.0, frame=BRASS):
    """Painted glass full of shining liquid. bands: brass rings at these T."""
    q.base("#25b8ac")
    n = noise(q.P, 9, seed)
    q.mix("#0e6f78", .6 * step(.45, .25, n) + .5 * step(.36, .5, np.abs(q.S - .5))), q.mix(TEAL_L, .7 * step(.6, .8, n))
    q.mix("#ffffff", .85 * step(.035, .015, np.abs(q.S - .38)))
    q.G[:] = .55 + .35 * step(.5, .8, n)
    if top:
        k = step(top, top + .01, q.T)
        q.mix("#cfeee9", .85 * k), q.G.__imul__(1 - .8 * k)
    for t, w in bands:
        k = step(w + .008, w, np.abs(q.T - t))
        over(q, k, lambda q: metal(q, *frame, 3)), q.mix(INK, .8 * step(.012, .004, np.abs(np.abs(q.T - t) - w)))


# ---------------------------------------------------------------- pieces
def gear(m, part, c, N, r, W, teeth=10, high=2., lip=5., back=False, mirror=False, skip=False, big=1.3, up=(0, 0, 1), fine=False, fn=8):
    """A gear with real teeth. fine: square teeth."""
    k = 4 if fine else 2
    f = (lambda a: 1. if (a / math.tau * teeth + .12) % 1 < .5 else .82) if not m.far else None
    m.dish(part, c, N, r, r, high, W, n=teeth * k, rings=(0, .7, 1) if fine else (0, 1), outline=f, lip=lip, back=back, mirror=mirror, skip=skip, big=big, up=up, fn=fn)


def clock(m, part, c, N, r, W, n=16, high=2.5, lip=6., big=1.5, skip=False, back=False, up=(0, 0, 1), fn=8, mirror=False):
    m.dish(part, c, N, r, r, high, W, n=n, rings=(0, .8, 1), lip=lip, big=big, skip=skip, back=back, up=up, fn=fn, mirror=mirror)


KEY = [(-2.6, 0), (-4, 10)] + [(-11.5 + 11 * math.cos(rad(a)), 21.5 + 11 * math.sin(rad(a))) for a in (-55, -110, -165, 140, 85, 35)] + [(11.5 + 11 * math.cos(rad(a)), 21.5 + 11 * math.sin(rad(a))) for a in (145, 95, 40, -15, -70, -125)] + [(4, 10), (2.6, 0)]


def key(m, o, s=1., w="spine_05", turn=30, long=10., lean=.25, skip=False):
    """The big golden key: a stem out of the back and a bow with two loops, turned so that it is seen from above and from behind."""
    o, d = np.array(o, float), unit((0, 1, lean))
    u = unit(np.array((math.cos(rad(turn)), 0, math.sin(rad(turn)))) - d * d[2] * math.sin(rad(turn)))
    m.limb("stem", [(*(o - d * 4), 3.4 * s, 3.4 * s, w), (*(o + d * (long + 8 * s)), 3 * s, 3 * s, w)], 6, up=(0, 0, 1), size=(18, 20), skip=True)
    pts = KEY if not m.far else [(0, 0), (-22, 16), (-14, 32), (0, 25), (14, 32), (22, 16)]
    m.slab("key", [(x * s, y * s) for x, y in pts], o + d * long, u, d, 3.2 * s, on(w), mid=(0, 19 * s), size=(60, 44), skip=skip)


def epaulets(m, r=1., c=(33, 3, 206), fringe=9., n=10):
    shoulder(m, "epaulet", c=c, d=(.50, -.05, .87), rx=13.5 * r, ry=13 * r, high=5 * r, n=n, lip=fringe * r, rings=(0, .72, 1), fn=4)


def epaulet_p(q):
    r, a = disc(q)
    metal(q, *BRASS, 3)
    q.mix(BRASS[1], .85 * step(.8, .84, r) * step(.22, .42, np.abs(a / math.tau * 26 % 1 - .5)))
    edge(q, (r - .76) * 14, 1.1, *GOLD), edge(q, (r - .35) * 14, .7, *GOLD)


def crown(m, rows, r=1., n=12, part="hat", big=1.6, size=None, fr=None, dy=0., top=0., fn=6):
    """A hat on human_head(m, r): rows (z, half width, front, back)."""
    f = lambda h: 222 + (h - 222) * r
    m.limb(part, [(0, -2.6 * r + dy, f(h), a * r, b * r, "head", dict(bb=c * r)) for h, a, b, c in rows], n, plane=(0, 0, 1), caps=(None, top), big=big, size=size, fn=fn, fr=fr)


def hat_brim(m, r=1., z=247., a=21., b=22., c=22., n=14, part="brim", up=3., both=True, skip=False, dy=0.):
    """A flat brim: up: how much its sides roll up."""
    f = lambda h: 222 + (h - 222) * r
    m.limb(part, [(0, -2.6 * r + dy, f(z + 1.5), 12.6 * r, 13 * r, "head", dict(bb=15 * r)), (0, -2.6 * r + dy, f(z - 1.5), a * r, b * r, "head", dict(bb=c * r))], n, plane=(0, 0, -1), both=both, size=(90, 16), fn=6, skip=skip)


def lantern(m, o, s, w, n=6, skip_base=True):
    """A street lamp or hand lantern standing on point o; s: size. Parts lamp, lamptop, lampbase."""
    x, y, z = o
    m.limb("lamp", [(x, y, z, 8 * s, 8 * s, w), (x, y, z + 25 * s, 12.5 * s, 12.5 * s, w)], n, up=(0, -1, 0), flat=True, size=(110, 50), fn=4)
    m.limb("lamptop", [(x, y, z + 25 * s, 15.5 * s, 15.5 * s, w), (x, y, z + 32 * s, 9.5 * s, 9.5 * s, w), (x, y, z + 38 * s, 3.4 * s, 3.4 * s, w), (x, y, z + 50 * s, .3, .3, w)], n, up=(0, -1, 0), caps=(0, None), size=(60, 40), fn=4, fr=[0, 3])
    m.limb("lampbase", [(x, y, z - 9 * s, 2.6 * s, 2.6 * s, w), (x, y, z - 4 * s, 5 * s, 5 * s, w), (x, y, z + .5 * s, 9.5 * s, 9.5 * s, w)], n, up=(0, -1, 0), caps=(None, 0), size=(50, 16), skip=skip_base)


def collar_up(m, w=1., d=1., z=222, high=0., n=10, part="collar", arc=(38, 322), skip=False, big=1.):
    """A turned-up coat collar, open in front."""
    m.limb(part, [(0, 1, 209, 19 * w, 13 * d, None, dict(bb=15 * d)), (0, 1.5, z, 17.5 * w, 14.5 * d, None, dict(bb=17 * d))], n, W=torso_w, plane=(0, 0, 1), arc=arc, both=True, size=(90, 16), skip=skip, big=big, fn=4)


if __name__ == "__main__":
    lab.max = lambda *a: 560. if a == (330., 470.) else max(*a)          # all_sheet: a higher last row
    all_sheet([[(n, 0) for n in ("wind_up_soldier", "gear_rat", "lamplighter", "porcelain_dancer", "chimney_stalker", "brass_constable")],
               [(n, 25 if n == "clock_spider" else 0) for n in ("toy_general", "clock_spider", "organ_player", "iron_coachman", "glass_alchemist", "pendulum_executioner", "twin_duellist", "tower_guard")],
               [(n, 25 if n == "midnight_bell" else 0) for n in ("puppet_mistress", "midnight_bell", "other_hero", "the_clockmaker")]], os.path.join(HERE, "meridian_all.png"))
