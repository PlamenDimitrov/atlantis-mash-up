"""The Rifle hero's Styx Hand Crossbow (grade 2 side arm): dark metal, polished bronze edges, wood grip, ghost green bolt tip.
blender -b --factory-startup --python build.py
Static mesh in metres, barrel +X, up +Z, origin and grip as blender/rifle/revolver-water/rifle_revolver_hq.fbx."""
import math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# ---------- painting (system python with PIL; the drone's method, medic/drone/build.py) ----------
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
        m = Image.new("L", c.im.size); d = ImageDraw.Draw(m); Q = c.q(P); d.line(Q, fill=round(255*al), width=max(1, round(w*S)), joint="curve")
        for x, y in (Q[0], Q[-1]): d.ellipse((x - w*S/2, y - w*S/2, x + w*S/2, y + w*S/2), fill=round(255*al))
        c.put_mask(m, hx(col), blur, glow)
    def rect(c, x0, y0, x1, y1, col, blur=0, al=1, glow=None): c.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, blur, al, glow)
    def ell(c, x, y, rx, ry, col, blur=0, al=1, glow=None): c.fill([(x + rx*math.cos(t/18*math.pi), y + ry*math.sin(t/18*math.pi)) for t in range(36)], col, blur, al, glow)
    def rivet(c, x, y, r): c.ell(x, y, r + 1.1, r + 1.1, LN); c.ell(x, y, r, r, BL); c.ell(x + .5, y + .7, r*.72, r*.72, BR); c.ell(x - r*.3, y - r*.35, r*.3, r*.3, BS)
    def clip(c, other, P):        # lay another canvas of the same size on this one, inside P only
        m = c.mask(P); c.im.paste(other.im, (0, 0), m); c.gl.paste(other.gl, (0, 0), m)
    def put(c, A, GL, isl):
        from PIL import Image
        x, y, w, h = isl
        for T, I in ((A, c.im), (GL, c.gl)): T.paste(I.resize((w + 2*PAD, h + 2*PAD), Image.LANCZOS), (x - PAD, y - PAD))
# colours of rifle/g2 and warrior/weapon-g2
BR, BD, BL, BS, LN = "#bd8444", "#774a24", "#f0c388", "#ffe9c4", "#1a1412"
TE, TD, TL, TLL = "#463b34", "#2b2420", "#75675b", "#b5a592"
WO, WD, WDD, WL = "#6f4529", "#4b2d1b", "#2e1a10", "#9a6740"
def gear(c, x, y, r, n=8):
    def pts(q): return [(x + q*r*k*math.sin(2*math.pi*(i + f)/n), y - q*r*k*math.cos(2*math.pi*(i + f)/n)) for i in range(n) for f, k in ((-.24, 1), (.24, 1), (.30, .78), (.70, .78))]
    c.fill([(a, b + 2) for a, b in pts(1.14)], LN, 1.5, .7); c.fill(pts(1.12), LN); c.fill(pts(1), BR); c.ell(x - r*.12, y - r*.2, r*.6, r*.5, BL, r*.12, .8)
    c.ell(x, y, r*.56, r*.56, LN); c.ell(x, y, r*.48, r*.48, TD)
    for i in range(3): a = math.pi*i/3; c.line([(x - r*.5*math.cos(a), y - r*.5*math.sin(a)), (x + r*.5*math.cos(a), y + r*.5*math.sin(a))], r*.13, BR)
    c.ell(x, y, r*.29, r*.29, LN); c.ell(x, y, r*.22, r*.22, BR); c.ell(x - r*.06, y - r*.07, r*.1, r*.1, BS)
def strip(c, w, h, base, dark, lite): c.rect(-8, -8, w + 8, h + 8, base); c.rect(-8, h*.62, w + 8, h + 8, dark, h*.07, .9); c.rect(-8, h*.14, w + 8, h*.34, lite, h*.05, .9)
# x forward, z up, metres; island = place and size in the 512 picture; SPAN = the metres it shows (x0, x1, z0, z1)
ISL = dict(body=(8, 8, 496, 140), grip=(8, 164, 178, 241), arm=(202, 164, 302, 72), riser=(202, 252, 76, 106), gold=(294, 252, 56, 64), dark=(366, 252, 64, 64), wood=(446, 252, 58, 64),
           shaft=(294, 332, 210, 24), head=(294, 372, 56, 33), string=(366, 372, 138, 16), rail=(8, 421, 496, 32), fin=(8, 469, 80, 30), band=(104, 469, 200, 24))
SPAN = dict(body=(-.056, .304, -.009, .0926), grip=(-.102, .003, -.131, .0112), riser=(-.028, .028, .028, .106))
def pos(isl, x, z): a, b, c, d = SPAN[isl]; return (x - a)/(b - a), (d - z)/(d - c)
def on(isl): w, h = ISL[isl][2:]; return lambda pts: [(u*w, v*h) for u, v in (pos(isl, *p) for p in pts)]
def tilt(cx, cz, deg):        # a point (along, up) of a part leaning deg as the revolver's grip does
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda a, b: (cx + a*c + b*s, cz - a*s + b*c)
GR = tilt(-.035, -.045, 24)
GRIP = [GR(a, b) for a, b in ((-.026, .060), (-.030, .030), (-.032, -.004), (-.030, -.034), (-.025, -.060), (.030, -.060), (.024, -.034), (.021, -.004), (.023, .030), (.028, .060))]
CAP = [GR(a, b) for a, b in ((-.029, -.053), (-.030, -.074), (-.024, -.0785), (.030, -.0785), (.036, -.074), (.034, -.053))]
BODY = [(-.050, .014), (-.040, -.004), (.058, -.004), (.074, .014), (.108, .026), (.300, .034), (.300, .084), (-.020, .084), (-.044, .062), (-.054, .038)]
RISER = [(-.020, .032), (.020, .032), (.026, .044), (.026, .088), (.021, .102), (.011, .102), (.009, .086), (-.009, .086), (-.011, .102), (-.021, .102), (-.026, .088), (-.026, .044)]
def inset(poly, d):        # the outline moved inwards by d
    p = [np.array(q, float) for q in poly]; n = len(p); s = 1 if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else -1; out = []
    for i in range(n):
        e, f = p[i] - p[i-1], p[(i+1) % n] - p[i]; e, f = e/np.linalg.norm(e), f/np.linalg.norm(f); a, b = s*np.array((-e[1], e[0])), s*np.array((-f[1], f[0])); m = a + b; out.append(tuple(p[i] + m*d/max(1 + a.dot(b), .5)))
    return out

def paint():
    from PIL import Image
    A = Image.new("RGB", (512, 512), hx(TE)); GL = Image.new("L", (512, 512))
    def new(name, bg): w, h = ISL[name][2:]; return Canvas(w, h, bg), w, h
    # body: dark metal plate in a bronze rim, a bronze rail with a slot, a gear, rivets
    c, w, h = new("body", BR); P = on("body"); X = lambda x, z: P([(x, z)])[0]
    rim = P(BODY); c.line(rim + rim[:1], 9, BR); c.line([(a, b - 1.5) for a, b in rim + rim[:1]], 3, BL, .8)
    I = P(inset(BODY, .0062)); c.fill(P(inset(BODY, .0048)), LN); c.fill(I, TE)
    m = c.mask(I); d = Canvas(w, h, TE); d.rect(-8, -8, w + 8, h*.30, TL, 9, .8); d.rect(-8, h*.62, w + 8, h + 8, TD, 11, .9); d.ell(w*.16, h*.36, 34, 13, TLL, 9, .45); d.ell(w*.62, h*.22, 90, 7, TLL, 6, .4)
    for x, z in ((.13, .07), (.21, .044), (-.02, .058), (.255, .074), (.06, .008), (.165, .040)): a, b = X(x, z); d.line([(a, b), (a + 8, b - 6)], .9, TLL, .2, .7)
    c.im.paste(d.im, (0, 0), m)
    a = P([(.080, .069), (.262, .069), (.262, .056), (.080, .053)]); c.line(a + a[:1], 3, LN); c.fill(a, BR); q = P([(.081, .068), (.261, .068), (.261, .064), (.081, .063)]); c.fill(q, BL, 1); q = P([(.080, .055), (.262, .058), (.262, .056), (.080, .053)]); c.fill(q, BD, .8)
    q = P([(.104, .0612), (.236, .0622)]); c.line(q, 5.5, LN); c.line([(a, b + .8) for a, b in q], 3, TD)
    for x in (.091, .250): c.rivet(*X(x, .0615), 4)
    q = P([(.108, .040), (.258, .046)]); c.line(q, 2.4, LN); c.line([(a, b + 2) for a, b in q], 1.1, TL)
    q = P([(.270, .0785), (.2945, .0785), (.2945, .040), (.270, .040)]); c.fill(q, BR); c.line(q + q[:1], 2.4, LN); c.rect(q[0][0] + 4, q[0][1] + 4, q[1][0] - 4, q[0][1] + 15, BL, 2.5, .9); c.rect(q[0][0] + 4, q[2][1] - 12, q[1][0] - 4, q[2][1] - 3, BD, 2.5, .8)
    for z in (.071, .047): c.rivet(*X(.282, z), 4.4)
    gear(c, *X(.030, .040), 37); gear(c, *X(.071, .034), 14)
    for x, z in ((-.036, .044), (-.030, .013), (-.012, .068), (.056, .070)): c.rivet(*X(x, z), 5)
    c.put(A, GL, ISL["body"])
    # wood grip: curved grain, dark edges, two bronze screws
    c, w, h = new("grip", WO); P = on("grip")
    for i in range(15):
        a = -.034 + i*.0048; pts = [GR(a + .0045*math.sin((b + .06)*26 + i*.35), b) for b in (.062, .045, .03, .015, 0, -.015, -.03, -.045, -.062)]
        c.line(P(pts), 4 if i % 3 else 7, (WD, WL, WD, WL, WO)[i % 5], 1.3, .55); c.line(P([(x + .001, z) for x, z in pts]), 1, WDD, .2, .55)
    c.fill(P([GR(-.014, .045), GR(.004, .045), GR(0, -.045), GR(-.016, -.045)]), WL, 9, .6)
    q = P(GRIP); c.line(q + q[:1], 15, WD, 3.5, .8); c.line(q + q[:1], 4, WDD, 1)
    for a, b in ((-.004, .022), (0, -.040)): c.rivet(*P([GR(a, b)])[0], 6); x, y = P([GR(a, b)])[0]; c.line([(x - 4, y + 2), (x + 4, y - 2)], 1.4, LN)
    q = P([GR(-.05, -.050), GR(.05, -.050), GR(.05, -.0535), GR(-.05, -.0535)]); c.fill(q, WDD, 1.5, .8)
    q = P([GR(-.06, -.053), GR(.06, -.053), GR(.06, -.095), GR(-.06, -.095)]); c.fill(q, BR); band = lambda b, k, col, bl=0: c.line(P([GR(-.06, b), GR(.06, b)]), k, col, bl); band(-.0535, 2.6, LN); band(-.058, 7, BL, 1.6); band(-.0675, 2, BD); band(-.075, 10, BD, 2.5)
    c.put(A, GL, ISL["grip"])
    # bow arm: root left, tip right; dark spring steel, bronze edges
    c, w, h = new("arm", TE); c.rect(-8, -8, w + 8, h*.42, TL, 7, .85); c.rect(-8, h*.66, w + 8, h + 8, TD, 7, .9); c.rect(w*.18, h*.24, w*.8, h*.33, TLL, 4, .6)
    for y, s in ((0, 1), (h, -1)): c.rect(-8, y - 8 if s > 0 else y - 7, w + 8, y + 7 if s > 0 else y + 8, BR if s > 0 else BD); c.line([(-8, y + 8*s), (w + 8, y + 8*s)], 2, LN); c.line([(-8, y + 3*s), (w + 8, y + 3*s)], 2, BL if s > 0 else BR, .5)
    for x, y in ((90, 30), (150, 44), (205, 28), (235, 46), (120, 50)): c.line([(x, y), (x + 9, y - 5)], 1, TLL, .2, .7)
    c.rect(44, -8, 58, h + 8, LN); c.rect(46, -8, 56, h + 8, BR); c.rect(47, -8, 50, h + 8, BL, .6); c.rivet(76, h/2, 6)
    for x in (258, 266, 274): c.rect(x, -8, x + 5.6, h + 8, LN); c.rect(x + .8, -8, x + 4.8, h + 8, BR)
    c.put(A, GL, ISL["arm"])
    # front plate: bronze, dark middle, the bore
    c, w, h = new("riser", BR); P = on("riser"); q = P(RISER); c.rect(-8, h*.6, w + 8, h + 8, BD, 14, .7); c.rect(-8, h*.05, w + 8, h*.2, BL, 5, .8); c.line(q + q[:1], 5, BL, 1.2)
    q = P([(-.015, .040), (.015, .040), (.019, .048), (.019, .076), (-.019, .076), (-.019, .048)]); c.fill(q, TE); c.line(q + q[:1], 2.6, LN); x, y = P([(0, .059)])[0]
    c.ell(x, y, 17, 17, LN); c.ell(x, y, 15.4, 15.4, BR); c.ell(x - 2, y - 4, 10, 8, BL, 2); c.ell(x, y, 10.4, 10.4, LN); c.ell(x, y + 1.5, 7, 7, "#0c0908", 1)
    for a in (-.022, .022): c.rivet(*P([(a, .083)])[0], 3.6)
    c.put(A, GL, ISL["riser"])
    for name, col in (("gold", (BR, BD, BL)), ("dark", (TE, TD, TL)), ("wood", (WO, WD, WL)), ("string", ("#a08058", "#5d432b", "#d2b78b")), ("band", (BR, BD, BL)), ("shaft", ("#8a6440", "#57391f", "#b98f60"))):
        c, w, h = new(name, col[0]); strip(c, w, h, *col)
        if name == "string": [c.line([(x, -8), (x + 9, h + 8)], 2, "#5d432b", .4, .8) for x in range(-16, w + 9, 9)]
        c.put(A, GL, ISL[name])
    c, w, h = new("rail", TE); c.rect(-8, -8, w + 8, 6, BR); c.rect(-8, h - 6, w + 8, h + 8, BR); c.rect(-8, 6, w + 8, 8, LN); c.rect(-8, h - 8, w + 8, h - 6, LN); c.rect(-8, h*.36, w + 8, h*.64, LN, 1.5); c.put(A, GL, ISL["rail"])
    c, w, h = new("fin", "#a99b86")
    for x in range(-12, w + 9, 7): c.line([(x, h + 8), (x + 16, -8)], 1.5, "#5e5346", .2)
    c.rect(-8, h - 4, w + 8, h + 8, "#5e5346", 1); c.put(A, GL, ISL["fin"])
    c, w, h = new("head", "#74e8b8"); c.gl.paste(225, (0, 0) + c.gl.size); c.rect(-8, -8, w + 8, h*.45, "#b9ffd8", 3, .95, 255); c.rect(-8, h*.72, w + 8, h + 8, "#48b98f", 4, .9, 190); c.line([(0, h*.46), (w, h*.46)], 2, "#efffF7", .5, 1, 255); c.put(A, GL, ISL["head"])
    A.save(os.path.join(HERE, "rifle_sidearm-g2.png")); GL.convert("RGB").save(os.path.join(HERE, "rifle_sidearm-g2_glow.png")); print("PAINTED")

W0 = lambda isl: (lambda i, t: uv(isl, .2 + .5*(i % 2), .15 + .7*t))
def slab(m, poly, half, isl, wall, cham=0, flat=True):        # a side view (x, z) of thickness 2 half, its edge cut off by cham
    U = lambda a, b, c=0: uv(isl, *pos(isl, a, b)) if isl in SPAN else uv(isl, (a*16) % 1, .15 + (b*9) % .6)
    T = lambda a, b, c: (a, c, b)
    if not cham: prism(m, poly, T, -half, half, U, wall, flat=flat); return
    I = inset(poly, cham); mid = np.mean(poly, 0); n = len(poly)
    prism(m, poly, T, -half + cham*1.3, half - cham*1.3, U, wall, (False, False), flat)
    for s in (1, -1):
        for t in tessellate_polygon([[V((a, b, 0)) for a, b in I]]): m.tri([T(*I[i], s*half) for i in t], [U(*I[i]) for i in t], flat, (0, s, 0))
        for i in range(n):
            j = (i + 1) % n; m.quad([T(*poly[i], s*(half - cham*1.3)), T(*poly[j], s*(half - cham*1.3)), T(*I[j], s*half), T(*I[i], s*half)], [U(*poly[i]), U(*poly[j]), U(*I[j]), U(*I[i])], flat, (0, s, 0))
def tube(m, R, isls, us, ends=(None, None)):        # rings of four corners; isls = island of each of the four sides
    cen = [np.mean(r, 0) for r in R]
    for k in range(len(R) - 1):
        for i in range(4):
            j = (i + 1) % 4; q = [R[k][i], R[k+1][i], R[k+1][j], R[k][j]]; v = (0, 1) if i in (1, 2) else (1, 0)
            m.quad(q, [uv(isls[i], us[k], v[0]), uv(isls[i], us[k+1], v[0]), uv(isls[i], us[k+1], v[1]), uv(isls[i], us[k], v[1])], True, np.mean(q, 0) - (cen[k] + cen[k+1])/2)
    for k, o, e in ((0, 1, ends[0]), (-1, -2, ends[1])):
        if e: m.quad(R[k], [uv(e, a, b) for a, b in ((.1, .1), (.9, .1), (.9, .8), (.1, .8))], True, cen[k] - cen[o])
# bow arm, left side: y, x, z of its middle, thickness, height
ARM = ((.018, .308, .058, .015, .034), (.050, .310, .058, .014, .033), (.083, .299, .063, .012, .028), (.106, .276, .071, .010, .022), (.117, .247, .079, .008, .017))
def ring(k, s, pts, grow=0, shift=0):        # corners: front top, back top, back bottom, front bottom
    y, x, z, t, h = pts[k]; a, b = np.array(pts[max(k-1, 0)][:2]), np.array(pts[min(k+1, len(pts)-1)][:2]); d = (b - a)/np.linalg.norm(b - a); n = np.array((-d[1], d[0]))*(t/2 + grow); h = h/2 + grow; y, x = y + d[0]*shift, x + d[1]*shift
    return [np.array((x + e*n[1], s*(y + e*n[0]), z + f*h)) for e, f in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
def bar(a, b, r):        # a straight strip between two points, r thick
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.linalg.norm(b - a); u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, d)
    return [[p + u*r, p + v*r, p - u*r, p - v*r] for p in (a, b)]
def model(lod):
    m = Mesh(); faces = ("dark", "arm", "dark", "arm")
    tip, nut = (.249, .1155, .0815), (.042, .012, .098)
    if lod:
        slab(m, [GR(-.030, .062), GR(-.030, -.0785), GR(.034, -.0785), GR(.026, .062)], .023, "grip", W0("wood"))
        slab(m, [(-.052, -.002), (.070, -.002), (.316, .034), (.316, .088), (-.040, .088)], .023, "body", W0("dark"))
        for s in (1, -1):
            P = [ARM[1], ARM[3], ARM[4]]; P[0] = (.018,) + ARM[0][1:]; R = [ring(k, s, P, .001) for k in range(3)]
            for k in range(2): 
                for i in (0, 1, 3): j = (i + 1) % 4; q = [R[k][i], R[k+1][i], R[k+1][j], R[k][j]]; v = (0, 1) if i in (1, 2) else (1, 0); a, b = ((.05, .7), (.7, 1))[k]; m.quad(q, [uv(faces[i], a, v[0]), uv(faces[i], b, v[0]), uv(faces[i], b, v[1]), uv(faces[i], a, v[1])], True, np.mean(q, 0) - (np.mean(R[k], 0) + np.mean(R[k+1], 0))/2)
        R = [(.314, .013, .094), (.314, -.007, .104), (.314, -.007, .084)]; m.tri(R, [uv("head", .2, .2)]*3, True, (-1, 0, 0))
        for i in range(3): m.tri([R[i], R[(i+1) % 3], (.340, 0, .094)], [uv("head", .1, .2), uv("head", .1, .8), uv("head", .95, .4)], True, np.array(R[i]) + R[(i+1) % 3] - (0, 0, .188) - (.6, 0, 0))
        return m
    slab(m, GRIP, .022, "grip", W0("wood"), .007, False)
    slab(m, CAP, .025, "grip", W0("gold"), .003)
    slab(m, BODY, .0235, "body", lambda i, t: uv("gold", .2 + .5*(i % 2), .15 + .7*t), .0035)
    m.quad([(.300, -.017, .0845), (.300, .017, .0845), (.050, .017, .0845), (.050, -.017, .0845)], [uv("rail", 1, 0), uv("rail", 1, 1), uv("rail", 0, 1), uv("rail", 0, 0)], True, (0, 0, 1))
    prism(m, RISER, lambda a, b, c: (c, a, b), .300, .316, lambda a, b, c: uv("riser", *pos("riser", a, b)), W0("gold"))
    for s in (1, -1):
        L = np.cumsum([0] + [math.dist(a[:3], b[:3]) for a, b in zip(ARM, ARM[1:])]); tube(m, [ring(k, s, ARM) for k in range(5)], faces, L/L[-1])
        tube(m, [ring(4, s, ARM, .0025, -.010), ring(4, s, ARM, .0025, .004)], ("gold",)*4, (.1, .9), ("gold", "gold"))
        tube(m, bar((tip[0], s*tip[1], tip[2] + .010), (nut[0], s*nut[1], nut[2]), .0021), ("string",)*4, (0, 1))
        m.quad([(.066, s*.003, .0925), (.100, s*.003, .0925), (.090, s*.015, .0925), (.064, s*.015, .0925)], [uv("fin", 0, 1), uv("fin", 1, 1), uv("fin", .7, 0), uv("fin", 0, 0)], True, (0, 0, 1))
        m.quad([(.066, s*.003, .0915), (.100, s*.003, .0915), (.090, s*.015, .0915), (.064, s*.015, .0915)], [uv("fin", 0, 1), uv("fin", 1, 1), uv("fin", .7, 0), uv("fin", 0, 0)], True, (0, 0, -1))
        m.quad([(.066, s*.0006, .095), (.100, s*.0006, .095), (.090, s*.0006, .106), (.064, s*.0006, .106)], [uv("fin", 0, 1), uv("fin", 1, 1), uv("fin", .7, 0), uv("fin", 0, 0)], True, (0, s, 0))
    tube(m, bar((.048, 0, .092), (.324, 0, .092), .0045), ("shaft",)*4, (0, 1))
    B = [(.317, .012, .092), (.317, 0, .102), (.317, -.012, .092), (.317, 0, .082)]        # bolt head
    for i in range(4):
        a, b = B[i], B[(i+1) % 4]; o = np.array(a) + b - (.634, 0, .184); u = [uv("head", .05, .46), uv("head", .05, .05 if i < 2 else .95)]; u = u if i % 2 == 0 else u[::-1]
        m.tri([a, b, (.340, 0, .092)], u + [uv("head", 1, .46)], True, o); m.tri([a, b, (.322, 0, .092)], u + [uv("head", .3, .46)], True, (-1, 0, 0))
    slab(m, [(-.024, .078), (.052, .078), (.052, .094), (.042, .105), (.026, .099), (.004, .099), (-.010, .107), (-.024, .098)], .0135, "gold", W0("gold"))        # nut housing
    slab(m, [(-.030, .068), (-.050, .072), (-.066, .086), (-.064, .095), (-.055, .096), (-.046, .086), (-.022, .086)], .008, "gold", W0("gold"))        # cocking spur
    slab(m, [(.016, -.002), (.028, -.002), (.026, -.022), (.030, -.038), (.022, -.036), (.016, -.020)], .005, "gold", W0("gold"))        # trigger
    path = [(-.006, -.003), (-.006, -.034), (.008, -.052), (.036, -.052), (.052, -.034), (.052, -.003)]; mid = np.array((.022, -.010))        # guard: a band
    ins = [tuple(mid + (np.array(p) - mid)*(.80 if p[1] < -.02 else .82)) for p in path]
    for i in range(5):
        a, b, c, d = path[i], path[i+1], ins[i+1], ins[i]; g = [uv("gold", .2, .25), uv("gold", .8, .25), uv("gold", .8, .7), uv("gold", .2, .7)]; out = np.array(((a[0] + b[0])/2, 0, (a[1] + b[1])/2)) - (mid[0], 0, mid[1])
        for y, s in ((.006, 1), (-.006, -1)): m.quad([(q[0], y, q[1]) for q in (a, b, c, d)], g, True, (0, s, 0))
        for p, q, s in ((a, b, 1), (d, c, -1)): m.quad([(p[0], -.006, p[1]), (q[0], -.006, q[1]), (q[0], .006, q[1]), (p[0], .006, p[1])], g, True, out*s)
    return m
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1)*w)/512, 1 - (y + min(max(v, 0), 1)*h)/512)
class Mesh:
    def __init__(m): m.v, m.f, m.uv, m.flat, m.key = [], [], [], [], {}
    def id(m, p):
        k = tuple(round(float(x), 5) for x in p)
        if k not in m.key: m.key[k] = len(m.v); m.v.append(k)
        return m.key[k]
    def tri(m, P, U, flat, out=None):        # out: a direction the face has to look to
        P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-7: return
        ids = [m.id(p) for p in P]
        if len(set(ids)) < 3: return
        if out is not None and n.dot(np.array(out, float)) < 0: ids, U = ids[::-1], U[::-1]
        m.f.append(ids); m.uv.append(list(U)); m.flat.append(flat)
    def quad(m, P, U, flat, out=None):
        for t in ((0, 1, 2), (0, 2, 3)): m.tri([P[i] for i in t], [U[i] for i in t], flat, out)
def prism(m, poly, to3, lo, hi, cap_uv, wall_uv, caps=(True, True), flat=True):
    """An outline (a, b) extruded from c=lo to c=hi; to3(a, b, c) places it."""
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

def build_all(project, stem, limits, model):
    subprocess.run(["python", "-B", __file__, "--paint"], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    mat = bpy.data.materials.new("M_" + project); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image, e.image = (bpy.data.images.load(os.path.join(HERE, project + f)) for f in (".png", "_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .4
    obs = []
    for lod, name, mx in ((0, stem + "_hq", limits[0]), (2, stem + "_hq_lod2", limits[1])):
        M = model(lod); me = bpy.data.meshes.new(name); me.from_pydata(M.v, [], M.f); lay = me.uv_layers.new(name="UVMap").data
        for p, u, fl in zip(me.polygons, M.uv, M.flat):
            p.use_smooth = not fl
            for l, q in zip(p.loop_indices, u): lay[l].uv = q
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); obs.append(ob); P = np.array([v.co for v in me.vertices])
        print("CHECK", name, len(me.polygons), "/", mx, "ok" if len(me.polygons) <= mx else "TOO MANY", "| from", P.min(0).round(4), "to", P.max(0).round(4), "m")
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    obs[1].hide_render = obs[1].hide_viewport = True; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, project.split("_", 1)[1] + ".blend"), compress=True)
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86; s.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L); obs[1].hide_viewport = False
    ROOT = os.path.join(HERE, "..", "..", "..")        # the old revolver and the holster, only for the overlay pictures
    for f in ("blender/rifle/revolver-water/rifle_revolver_hq.fbx", "game/characters/rifle/gear/rifle_holster_hq_lod0.fbx"):
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, f)); obs.append(next(o for o in set(bpy.data.objects) - old if o.type == "MESH"))
        k = bpy.data.materials.new("ghost"); k.use_nodes = True; k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = ((.1, .45, 1, 1), (.8, .16, .05, 1))[len(obs) - 3]; obs[-1].data.materials.clear(); obs[-1].data.materials.append(k)
    P = np.array([v.co for v in obs[0].data.vertices]); mid = V(tuple((P.min(0) + P.max(0))/2)); cam.data.ortho_scale = float((P.max(0) - P.min(0)).max())*1.1; N = 600; s.render.resolution_x = s.render.resolution_y = N; BG = np.array([112, 124, 132])/255
    def shot(az, el, show):        # az 0 = seen from +X, 90 = its left side
        for i, o in enumerate(obs): o.hide_render = i != show
        q, ee = math.radians(az), math.radians(el); d = V((math.cos(q)*math.cos(ee), math.sin(q)*math.cos(ee), math.sin(ee))); cam.location = mid + d*5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.cos(k)*math.cos(f), math.sin(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(bpy.app.tempdir, "v.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); return A
    def view(az, el, layers):
        c = np.ones((N, N, 3))*BG
        for show, op in layers: A = shot(az, el, show); al = A[..., 3:]*op; c = A[..., :3]*al + c*(1 - al)
        return np.concatenate([c, np.ones((N, N, 1))], 2)
    over = ((0, 1), (3, .4), (2, .4)); top = [view(*v) for v in ((90, 0, ((0, 1),)), (0, 0, ((0, 1),)), (-90, 0, ((0, 1),)), (-90, 0, over))]; low = [view(*v) for v in ((-50, 25, ((0, 1),)), (-90, 89.9, ((0, 1),)), (-50, 25, ((1, 1),)), (-90, 89.9, over))]
    Sh = np.concatenate([np.concatenate(low, 1), np.concatenate(top, 1)], 0); im = bpy.data.images.new("sheet", Sh.shape[1], Sh.shape[0]); im.pixels = Sh.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")

if "--paint" in sys.argv: paint(); sys.exit()
import bpy
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
build_all("rifle_sidearm-g2", "rifle_sidearm_g2", (600, 70), model)
