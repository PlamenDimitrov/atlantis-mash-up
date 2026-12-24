"""Ember Ash Mask, grade 3 shield of the Mage (Cinder Forum).
blender -b --factory-startup --python build.py
Static mesh in metres, face +X, up +Z, origin, height and straps as ../shield-g2/build.py."""
import math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def hx(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
S, PAD = 4, 8

class Canvas:
    def __init__(c, w, h, bg):
        from PIL import Image
        c.w, c.h = w, h; c.im = Image.new("RGB", ((w + 2*PAD)*S, (h + 2*PAD)*S), hx(bg)); c.gl = Image.new("L", c.im.size)
    def q(c, P): return [((x + PAD)*S, (y + PAD)*S) for x, y in P]
    def mask(c, P):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=255); return m
    def put_mask(c, m, col, blur, glow):
        from PIL import Image, ImageFilter
        m = m.filter(ImageFilter.GaussianBlur(max(blur*S, 1))); c.im.paste(Image.new("RGB", c.im.size, col), (0, 0), m)
        if glow is not None: c.gl.paste(Image.new("L", c.im.size, glow), (0, 0), m)
    def fill(c, P, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); ImageDraw.Draw(m).polygon(c.q(P), fill=round(255*al)); c.put_mask(m, hx(col), blur, glow)
    def line(c, P, w, col, blur=0, al=1, glow=None):
        from PIL import Image, ImageDraw
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P)
        d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None):
        c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r):
        c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BRL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BRS)
    def clip(c, other, P):
        m = c.mask(P); c.im.paste(other.im, (0, 0), m); c.gl.paste(other.gl, (0, 0), m)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))

# Ember Set Palette
BR, BRD, BRL, BRS, LN = "#a17645", "#54381e", "#d2a56c", "#f6d89e", "#161110"
IR, IRD, IRL, IRS, IRE = "#363133", "#191517", "#5a5355", "#8a8184", "#b9afaf"
BWM, BWL, BWS = "#6b5138", "#a98455", "#ecca93"        # brows: worn bronze over iron
lerp_ = lambda a, b, t: a + (b - a)*t
LAVA_D, LAVA_M, LAVA_L, LAVA_W = "#d9380a", "#ff6a14", "#ffc038", "#fff3b0"

# Heater / Roman Tragic Mask outline (metres, matching shield-g2 scale)
RY, RZ, CZ = .212, .276, .0135

def mask_outline(n_side=8):
    """Symmetric heater/tragic-mask shield contour: slightly arched top, curved cheeks, pointed rounded chin."""
    # Right half (y >= 0) from top-center to bottom-center
    right = [
        (0.0,    CZ + RZ),
        (0.095,  CZ + RZ * .985),
        (0.180,  CZ + RZ * .92),
        (0.212,  CZ + RZ * .76),
        (0.210,  CZ + RZ * .42),
        (0.195,  CZ + RZ * .04),
        (0.165,  CZ - RZ * .35),
        (0.115,  CZ - RZ * .70),
        (0.052,  CZ - RZ * .92),
        (0.0,    CZ - RZ),
    ]
    if n_side <= 5:
        right = [right[i] for i in (0, 2, 4, 6, 8, 9)]
    left = [(-y, z) for y, z in right[-2:0:-1]]
    return right + left

OUT = mask_outline(8)
OUT2 = mask_outline(5)

ISL = dict(front=(8, 8, 318, 412), back=(342, 8, 162, 404), edge=(8, 440, 280, 28), strap=(304, 440, 196, 40))
FX, FY, FW, FH = ISL["front"]; SC = FW / (2 * RY)
def px(y, z): return (FW / 2 + y * SC, FH / 2 - (z - CZ) * SC)
def ring2(s, outline=None): return [(y * s, CZ + (z - CZ) * s) for y, z in (outline or OUT)]
def ringpx(s, outline=None): return [px(y, z) for y, z in ring2(s, outline)]
def fuv(y, z): a, b = px(y, z); return uv("front", a / FW, b / FH)
def buv(y, z): return uv("back", abs(y) / RY, .5 - (z - CZ) / (2 * RZ))

RINGS = [(1.0, .014, False), (.86, .024, True), (.82, .012, False)]

# Relief of the tragic mask: lines along the features, right half (y, z from CZ, height x in metres). relief() keeps every line as an edge
# and paint() draws along the same lines. The rim of the relief is ring2(.82).
MID = [(0, .195, .036), (0, .160, .040), (0, .149, .036), (0, .118, .038), (0, .085, .042), (0, .040, .064), (0, -.005, .078), (0, -.036, .091), (0, -.053, .078), (0, -.063, .054),
       (0, -.078, .050), (0, -.089, .061), (0, -.101, .056), (0, -.108, .026), (0, -.127, .026), (0, -.133, .053), (0, -.146, .062), (0, -.165, .044), (0, -.186, .058), (0, -.207, .046)]
LINES = dict(
    band=[(0, .160, .040), (.034, .196, .038), (.100, .188, .034), (.150, .165, .030)],                                       # bronze band, lower edge
    fore=[(0, .149, .036), (.038, .185, .030), (.100, .177, .028), (.148, .154, .024)],                                       # step under it
    browt=[(.020, .153, .042), (.036, .163, .048), (.066, .152, .048), (.106, .126, .044), (.150, .086, .034)],               # heavy sad brow: top,
    brow=[(.022, .138, .052), (.038, .144, .060), (.066, .133, .062), (.102, .107, .056), (.146, .072, .040)],                # crest,
    browu=[(.030, .122, .036), (.064, .113, .034), (.098, .092, .032), (.136, .062, .028)],                                   # and underside
    lid=[(.046, .066, .040), (.072, .091, .042), (.104, .083, .042), (.137, .046, .036), (.102, .040, .042), (.070, .043, .042), (.046, .066, .040)],
    eye=[(.055, .065, .027), (.075, .082, .027), (.102, .075, .027), (.126, .049, .026), (.100, .048, .028), (.074, .051, .028), (.055, .065, .027)],
    bag=[(.050, .040, .036), (.080, .022, .044), (.116, .020, .040), (.148, .030, .028)],
    ridge=[(.015, .085, .038), (.012, .040, .060), (.014, -.005, .073), (.021, -.034, .081), (.018, -.054, .068)],            # nose, edge of its back
    side=[(.028, .085, .032), (.027, .040, .036), (.030, .000, .042), (.044, -.026, .054), (.046, -.045, .056), (.030, -.060, .052)],
    foot=[(.040, .000, .042), (.056, -.028, .044), (.056, -.052, .040), (.036, -.070, .046)],
    cheek=[(.066, -.012, .054), (.096, -.010, .060), (.130, -.004, .044)],
    fold=[(.068, -.042, .057), (.092, -.080, .058), (.107, -.125, .046)],                                                     # fold from the nose to the mouth corner
    foldi=[(.062, -.066, .042), (.082, -.098, .040), (.096, -.136, .036)],
    lipo=[(0, -.089, .061), (.030, -.092, .060), (.058, -.110, .056), (.076, -.140, .048), (.081, -.160, .040)],              # downturned open mouth
    lipi=[(0, -.101, .056), (.028, -.104, .055), (.051, -.119, .051), (.066, -.143, .044), (.071, -.154, .038), (.057, -.150, .044), (.032, -.136, .052), (0, -.133, .053)],
    mouth=[(0, -.108, .026), (.026, -.111, .026), (.046, -.125, .025), (.062, -.147, .026), (.052, -.143, .025), (.030, -.130, .026), (0, -.127, .026)],
    lipl=[(0, -.146, .062), (.034, -.149, .059), (.058, -.163, .048), (.081, -.160, .040)],
    chin=[(.034, -.166, .042), (.030, -.186, .053)])
SIDE = [(.150, .125, .026), (.160, .040, .022), (.146, -.036, .030), (.124, -.080, .032)]
def mir(P, s): return [px(s*p[0], CZ + p[1]) for p in P]

def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(BRD)); GL = Image.new("L", (512, 512))
    rr = __import__("random").Random(13)

    # ---- FRONT: Roman Tragic Ash Mask Shield ----
    c = Canvas(FW, FH, BR)
    P_out = ringpx(1.0); P_in = ringpx(.84); L = LINES
    c.line(P_out + P_out[:1], 12, BRL, 1.5); c.line(P_out + P_out[:1], 4, BRS, .6, .9)
    c.line(ringpx(.86) + ringpx(.86)[:1], 5, BRD, 1.2)

    # Face: warm black iron, lit from above, one tone per plane of the relief
    q = Canvas(FW, FH, IR); poly = lambda s_, *Q: [t for P, r in Q for t in (mir(P, s_)[::-1] if r else mir(P, s_))]
    q.ell(FW*.5, px(0, CZ + .150)[1], 74, 24, IRL, 9, .9)                                                                      # forehead
    q.rect(-8, px(0, CZ - .10)[1], FW + 8, FH + 8, IRD, 22, .45)
    for s in (-1, 1):
        q.fill(poly(s, (L["browu"], 0), ([(.150, .040), (.120, .012), (.080, .014), (.044, .030), (.027, .060)], 0)), IRD, 4, .95)      # eye socket
        q.fill(poly(s, (L["bag"], 0), (L["cheek"], 1)), IRL, 4, .8)                                                            # cheek plane
        q.line(mir([(.070, .004), (.100, .006), (.134, .012)], s), 9, IRS, 4, .9)
        q.fill(poly(s, (L["cheek"], 0), ([(.146, -.036), (.124, -.085), (.112, -.12)], 0), (L["fold"], 1)), IRD, 4, .75)       # hollow cheek
        q.fill(poly(s, (L["foot"], 0), (L["foldi"], 0), (L["lipo"][1:], 1)), IRD, 2.5, .8)                                     # beside the mouth
        q.line(mir(L["fold"], s), 7, IRS, 2.2, .85); q.line(mir(L["fold"], s), 2.2, IRE, .7, .7)
        q.line(mir(L["foldi"], s), 4.5, LN, 1.6, .85)
        # nose: dark flank, wing, nostril
        q.fill(poly(s, (L["ridge"], 0), (L["side"], 1)), IRD, 1.2, .95)
        q.line(mir(L["side"][1:], s), 3.6, LN, 1, .85)
        q.ell(*mir([(.038, -.030)], s)[0], 6, 6, IRS, 2, .8)
        q.ell(*mir([(.024, -.058)], s)[0], 7, 3.6, LN, .8)
        # heavy brow: dark underside, thick bronze-grey body, bright top edge
        q.line(mir([(y, z - .010) for y, z, _ in L["brow"]], s), 11, LN, 2.2, .95)
        q.fill(poly(s, (L["browt"], 0), (L["brow"], 1)), LN, 1.2); q.fill(poly(s, (L["browt"], 0), (L["brow"], 1)), BWM, .5)
        q.line(mir([(y, lerp_(z, w, .35)) for (y, z, _), (_, w, _) in zip(L["browt"], L["brow"])], s), 6.5, BWL, 1.2, .95)
        q.line(mir([(y, z - .003) for y, z, _ in L["browt"]], s), 2.8, BWS, .5, .95)
        q.line(mir([(.012, .140), (.010, .110)], s), 3.4, LN, 1.2, .9); q.line(mir([(.018, .140), (.016, .112)], s), 1.8, IRS, .6, .7)
        q.line(mir([(.150, .030), (.158, -.02), (.142, -.075)], s), 4, IRL, 2, .7)
    N = [(y, z) for y, z, _ in L["ridge"]]; q.fill(mir(N, 1) + mir(N, -1)[::-1], IRS, 1.2)                                       # back of the nose
    q.line([px(0, CZ + .088), px(0, CZ - .030)], 5, IRE, 1.6, .95); q.ell(*px(0, CZ - .036), 9, 6, IRE, 2.4, .95)
    q.line([px(-.02, CZ - .056), px(0, CZ - .060), px(.02, CZ - .056)], 4, LN, 1.2)
    q.ell(*px(0, CZ - .184), 26, 9, IRL, 4, .95); q.ell(*px(0, CZ - .181), 15, 4, IRS, 2.2, .9); q.line([px(-.036, CZ - .166), px(0, CZ - .163), px(.036, CZ - .166)], 5, LN, 1.8, .85)
    for _ in range(26):
        x0, y0 = rr.uniform(45, FW - 45), rr.uniform(70, FH - 60); l = rr.uniform(4, 11)
        q.line([(x0, y0), (x0 + l, y0 - l*.6)], .8, IRS, .2, .3)

    # Mouth: thick lips round a glowing opening
    both = lambda P: mir(P, 1) + mir(P, -1)[::-1]
    lips = lambda A_, B_: mir(A_[::-1], -1) + mir(A_, 1) + mir(B_[::-1], 1) + mir(B_, -1)
    q.fill(both(L["lipo"] + L["lipl"][::-1]), LN, 2.4); q.fill(both(L["lipo"] + L["lipl"][::-1]), IRL, .6)
    q.line(mir(L["lipo"][::-1], -1) + mir(L["lipo"], 1), 3, IRE, .7, .95)
    q.line(mir([(y, z + .006) for y, z, _ in L["lipl"][2::-1]], -1) + mir([(y, z + .006) for y, z, _ in L["lipl"][:3]], 1), 3, IRS, .7, .95)
    q.fill(both(L["lipi"]), LAVA_D, 3.5, .8, 90); q.fill(both(L["lipi"]), LAVA_D, .5, 1, 200)
    q.fill(both(L["mouth"]), LAVA_M, 1.2, 1, 240)
    q.line([px(-.058, CZ - .143), px(-.028, CZ - .122), px(0, CZ - .118), px(.028, CZ - .122), px(.058, CZ - .143)], 6.5, LAVA_L, 1.2, 1, 255)
    q.line([px(-.030, CZ - .122), px(0, CZ - .118), px(.030, CZ - .122)], 3, LAVA_W, .7, .95, 255)

    # Lava tears, wide at the eye, and the crack in the forehead
    def tear(P, w0, w1):
        n = len(P) - 1
        for k, col, bl, al, g in ((2.1, LAVA_D, 2.2, .7, 80), (1.35, LN, .5, .9, 0), (1.0, LAVA_D, .4, 1, 200), (.72, LAVA_M, .4, 1, 240), (.36, LAVA_L, .3, 1, 255)):
            for i in range(n): q.line([P[i], P[i + 1]], k*lerp_(w0, w1, i/max(n - 1, 1)), col, bl, al, g)
    tear([px(y, CZ + z) for y, z in ((.104, .046), (.108, .010), (.121, -.030), (.114, -.072), (.128, -.112))], 9.5, 5.5)
    tear([px(-y, CZ + z) for y, z in ((.098, .046), (.106, .010), (.099, -.026), (.112, -.058))], 9.5, 5.5)
    tear([px(y, CZ + z) for y, z in ((.112, .186), (.104, .160), (.114, .142), (.106, .122))], 5, 3.5)
    # Eyes: iron lid, glowing sad almond
    for s in (-1, 1):
        q.fill(mir(L["lid"], s), LAVA_D, 4.5, .75, 80); q.fill(mir(L["lid"], s), LN, .7, 1, 0)
        q.line(mir([(y, z + .003) for y, z, _ in L["lid"][:4]], s), 2.8, IRS, .6, .95, 0)
        q.fill(mir(L["eye"], s), LAVA_M, .7, 1, 230); q.ell(*mir([(.090, .064)], s)[0], 17, 7.5, LAVA_L, 2.2, 1, 255); q.ell(*mir([(.088, .065)], s)[0], 9, 4, LAVA_W, 1.6, .95, 255)
        q.fill(mir([(.052, .068), (.075, .086), (.102, .079), (.130, .049), (.101, .070), (.076, .077)], s), LAVA_D, .8, .85, 150)
    P_sh = ringpx(.84); q.line(P_sh + P_sh[:1], 10, LN, 4, .8)

    # Bronze band on top with a keystone in the middle and laurel in two sunken fields
    f = Canvas(FW, FH, BR); band = mir(L["band"], 1); lo = mir(L["band"][::-1], -1) + band
    q.line([(x, y + 4) for x, y in [(-8, lo[0][1] + 18)] + lo + [(FW + 8, lo[-1][1] + 18)]], 9, LN, 3, .9)
    area = [(-8, -8), (FW + 8, -8), (FW + 8, lo[-1][1] + 18)] + lo[::-1] + [(-8, lo[0][1] + 18)]
    for s in (-1, 1):
        F = mir([(.036, .247), (.100, .244), (.160, .226), (.176, .200), (.170, .178), (.150, .181), (.100, .203), (.044, .211)], s)
        f.fill(F, BRD, .8); f.line(F + F[:1], 2, LN, .5, .8); f.line(F[4:], 1.8, BRS, .5, .9)
        stem = [(.044, .226), (.080, .226), (.120, .216), (.160, .196)]; f.line(mir(stem, s), 2, BRL, .3)
        for i in range(6):
            t = .3 + i*.46; k = min(int(t), 2); y0, z0 = (lerp_(stem[k][j], stem[k + 1][j], t - k) for j in (0, 1)); ang = math.atan2(stem[k + 1][1] - stem[k][1], stem[k + 1][0] - stem[k][0])
            for sg in (-1, 1):
                d = ang + sg*.62; e = lambda r, o: (y0 + r*math.cos(d) - o*math.sin(d), z0 + r*math.sin(d) + o*math.cos(d))
                f.fill(mir([e(0, 0), e(.008, .0042), e(.020, 0), e(.008, -.0042)], s), BRL, .2); f.line(mir([e(.002, .001), e(.015, .001)], s), 1.3, BRS, .2)
    K = [(-.030, .290), (.030, .290), (.034, .196), (0, .160), (-.034, .196)]; f.fill([px(y, CZ + z) for y, z in K], LN, 1.2)
    K2 = [(-.026, .290), (.026, .290), (.029, .199), (0, .168), (-.029, .199)]; f.fill([px(y, CZ + z) for y, z in K2], BR, .3)
    f.fill([px(y, CZ + z) for y, z in ((-.026, .290), (0, .290), (0, .168), (-.029, .199))], BRL, .3); f.line([px(0, CZ + .29), px(0, CZ + .168)], 2, BRS, .4)
    f.line(lo, 3.5, BRS, .8, .95); f.line([(x, y + 2.5) for x, y in lo], 2, LN, .4)
    # bronze point at the chin
    T = [px(y, CZ + z) for y, z in ((-.040, -.216), (0, -.198), (.040, -.216), (.040, -.30), (-.040, -.30))]
    c.clip(q, P_in); c.line(P_in + P_in[:1], 3.2, LN, .4)
    c.clip(f, area); c.line(P_out + P_out[:1], 9, BRL, 1.2, .8); c.line(P_out + P_out[:1], 3.5, BRS, .6, .9)
    c.fill(T, LN, 1); c.fill([(x, y + 3) for x, y in T], BR, .4); c.line([(x, y + 4) for x, y in T[:3]], 2.6, BRS, .5); c.line([px(0, CZ - .204), px(0, CZ - .272)], 2, BRL, .5)
    c.put(A, GL, ISL["front"])

    # ---- BACK: Dark iron plate, bronze rim, rivets ----
    w, h = ISL["back"][2:]; c = Canvas(w, h, BR)
    B = lambda y, z: (y / RY * w, h / 2 - (z - CZ) / RZ * h / 2)
    right_b = [B(y, z) for y, z in OUT[:len(OUT)//2 + 1]]
    c.line(right_b, 6, BRL, 1.2); c.line(right_b, 2, BRS, .4, .7)
    q = Canvas(w, h, IR); q.ell(w*.35, h*.30, w*.5, h*.18, IRL, 16, .75); q.ell(w*.3, h*.80, w*.5, h*.12, IRD, 14, .8)
    in_b = [B(y * .86, CZ + (z - CZ) * .86) for y, z in OUT[:len(OUT)//2 + 1]]
    poly_in = [(-8, in_b[0][1])] + in_b + [(-8, in_b[-1][1])]
    c.fill(poly_in, LN); c.clip(q, poly_in)
    for z in (.02, -.13):
        a, b = B(.096, z + .024); d, e = B(-.02, z - .032); c.rect(d, b, a, e, LN, 2.5, .8)
    c.put(A, GL, ISL["back"])

    # ---- STRAP: Dark crimson-brown leather with bronze buckle & rivets ----
    w, h = ISL["strap"][2:]; c = Canvas(w, h, "#6b2626")
    c.rect(-8, h*.62, w + 8, h + 8, "#381214", 4, .9); c.rect(-8, h*.12, w + 8, h*.36, "#963939", 2.5, .8)
    for y in (h*.06, h*.94): c.line([(-8, y), (w + 8, y)], 2.2, LN, .4)
    # Painted bronze buckle in middle of strap
    c.rect(w*.42, h*.12, w*.58, h*.88, BR); c.rect(w*.45, h*.24, w*.55, h*.76, "#381214")
    c.line([(w*.42, h*.12), (w*.58, h*.12), (w*.58, h*.88), (w*.42, h*.88), (w*.42, h*.12)], 2.0, BRS)
    c.rivet(14, h/2, 4.8); c.rivet(w - 14, h/2, 4.8)
    c.put(A, GL, ISL["strap"])

    # ---- EDGE: Dark golden bronze ----
    w, h = ISL["edge"][2:]; c = Canvas(w, h, BR)
    c.rect(-8, h*.62, w + 8, h + 8, BRD, 2.5, .9); c.rect(-8, h*.14, w + 8, h*.35, BRL, 2.0, .9)
    c.line([(-8, h*.2), (w + 8, h*.2)], 1.6, BRS, .6, .7)
    c.put(A, GL, ISL["edge"])

    A.save(os.path.join(HERE, "mage_shield-g3.png"))
    GL.convert("RGB").save(os.path.join(HERE, "mage_shield-g3_glow.png"))
    print("PAINTED SHIELD G3")

if "--paint" in sys.argv:
    paint()
    sys.exit()

import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

def uv(isl, u, v):
    x, y, w, h = ISL[isl]
    return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)

class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat, m.key = [], [], [], [], {}
    def id(m, p):
        k = tuple(round(float(x), 5) for x in p)
        if k not in m.key: m.key[k] = len(m.v); m.v.append(k)
        return m.key[k]
    def tri(m, P, U, flat, out=None):
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-7: return
        ids = [m.id(p) for p in P]
        if len(set(ids)) < 3: return
        if out is not None and n.dot(np.array(out, float)) < 0: ids, U = ids[::-1], U[::-1]
        m.f.append(ids); m.uv.append(list(U)); m.flat.append(flat)
    def quad(m, P, U, flat, out=None):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], flat, out)

def prism(m, poly, to3, lo, hi, cap_uv, wall_uv, caps=(True, True), flat=True):
    area = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if area < 0: poly = poly[::-1]
    T = lambda a, b, c: np.array(to3(a, b, c), float); axis = T(0, 0, 1) - T(0, 0, 0)
    tris = tessellate_polygon([[V((a, b, 0)) for a, b in poly]])
    for c, sign, on in ((hi, 1, caps[1]), (lo, -1, caps[0])):
        if on:
            for t in tris: m.tri([T(*poly[i], c) for i in t], [cap_uv(*poly[i], c) for i in t], flat, sign*axis)
    for i, p in enumerate(poly):
        j = (i + 1) % len(poly); q = poly[j]; d = np.array(q, float) - np.array(p, float)
        out = T(d[1], -d[0], 0) - T(0, 0, 0)
        m.quad([T(*p, lo), T(*q, lo), T(*q, hi), T(*p, hi)], [wall_uv(i, 0), wall_uv(i + 1, 0), wall_uv(i + 1, 1), wall_uv(i, 1)], flat, out)

def body(m, outline, rings, xc, xback):
    n = len(outline); R = [[(rim_x(z) if s == .82 else x, y, z) for y, z in ring2(s, outline)] for s, x, _ in rings]
    for i in range(n):
        j = (i + 1) % n; ym, zm = (np.array(outline[i]) + outline[j])/2
        side = (0, ym, zm - CZ)
        if xback is not None:
            m.quad([(xback, *outline[i]), (xback, *outline[j]), R[0][j], R[0][i]],
                   [uv("edge", i*.9 % 1, .9), uv("edge", i*.9 % 1 + .3, .9), uv("edge", i*.9 % 1 + .3, .1), uv("edge", i*.9 % 1, .1)], True, side)
        for k in range(len(R) - 1):
            P = [R[k][i], R[k][j], R[k+1][j], R[k+1][i]]; m.quad(P, [fuv(p[1], p[2]) for p in P], rings[k][2], (1, 0, 0))
        if xc is not None:
            P = [R[-1][i], R[-1][j], (xc, 0, CZ)]; m.tri(P, [fuv(p[1], p[2]) for p in P], False, (1, 0, 0))
    xb = xback if xback is not None else rings[0][1]
    for half in (outline[:n//2 + 1], outline[n//2:] + outline[:1]):
        for t in tessellate_polygon([[V((y, z, 0)) for y, z in half]]):
            P = [(xb, *half[i]) for i in t]; m.tri(P, [buv(p[1], p[2]) for p in P], True, (-1, 0, 0))

def rim_x(z): return .030 if z - CZ > .15 or z - CZ < -.2 else .012         # under the bronze band and the chin point the inner ring is level with them
def relief(m):
    rim_r = ring2(.82, OUT)[:len(OUT)//2 + 1]; Q, ix, edges = [], {}, set()
    def add(y, z, x):
        k = (round(y, 5), round(z, 5))
        if k not in ix: ix[k] = len(Q); Q.append((x, y, CZ + z))
        return ix[k]
    def chain(P):
        I = [add(*p) for p in P]; edges.update((a, b) for a, b in zip(I, I[1:]) if a != b)
    rim = [(y, z - CZ, rim_x(z)) for y, z in rim_r]
    chain(rim); chain([rim[0]] + MID + [rim[-1]])
    for P in LINES.values(): chain(P)
    for p in SIDE + [(.090, .065, .034)]: add(*p)
    r = delaunay_2d_cdt([V((q[1], q[2])) for q in Q], sorted(edges), [], 0, 1e-6)
    if len(r[0]) != len(Q): print("WARNING: relief lines cross", len(r[0]) - len(Q))
    for f in r[2]:
        T = [Q[r[3][i][0]] for i in f]
        for s in (1, -1):
            W = [(x, s*y, z) for x, y, z in T]
            m.tri(W, [fuv(p[1], p[2]) for p in W], False, (1, 0, 0))

def model(lod):
    m = Mesh()
    if lod:
        body(m, OUT2, [(1.0, .016, False), (.45, .048, False)], .068, -.008)
        return m
    body(m, OUT, RINGS, None, -.008)
    relief(m)
    # Two leather arm straps on back (exact positions from shield-g2)
    for z in (.02, -.13):
        h, l = .022, .09
        prism(m, [(-l, z - h), (l, z - h), (l, z + h), (-l, z + h)], lambda a, b, c: (c, a, b), -.014, -.008,
              lambda a, b, c: uv("strap", a/(2*l) + .5, .5 - (b - z)/(2*h)),
              lambda i, t: uv("strap", .3 + .2*(i % 2), .9), caps=(True, False))
    return m

VIEWS = ((0, 0, 0), (90, 0, 0), (180, 0, 0), (32, 14, 0), (25, 55, 0), (32, 20, 1))

def build_all(project, stem, limits, model_fn):
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_" + project); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    t.image, e.image = (bpy.data.images.load(os.path.join(HERE, project + f)) for f in (".png", "_glow.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    obs = []
    for lod, name, mx in ((0, stem + "_hq", limits[0]), (2, stem + "_hq_lod2", limits[1])):
        M = model_fn(lod); me = bpy.data.meshes.new(name); me.from_pydata(M.v, [], M.f); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob); P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(4), "to", P.max(0).round(4), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, project.split("_", 1)[1] + ".blend"), compress=True)
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"
    L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2)); cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.14; N = 560; base = cam.data.ortho_scale; s.render.resolution_x = s.render.resolution_y = N; out = []
    for az, el, lod in VIEWS:
        obs[0].hide_render, obs[1].hide_render = bool(lod), not lod; q, ee = math.radians(az), math.radians(el)
        cam.data.ortho_scale = base*(3 if el == 55 else 1)
        d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee))); cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); al = A[..., 3:]
        out.append(np.concatenate([A[..., :3]*al + np.array([34, 43, 62])/255*(1 - al), np.ones_like(al)], 2))
    Sh = np.concatenate([np.concatenate(out[3:], 1), np.concatenate(out[:3], 1)], 0); im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET SHIELD G3")

build_all("mage_shield-g3", "mage_shield_g3", (700, 80), model)
