"""Paints the skill menu after game/inspiring images/skill menu example.jpeg: python build_skill_menu_art.py
Writes game/ui/skill-menu/T_SkillMenu.png (the frame, 1344 x 756, everything that never changes) and T_SkillIcons.png
(1024 x 512: 8 x 4 cells of 128). Cell order: ICONS, then the node frames and lamps (see CELLS). SkillMenu.cpp knows the cells."""
import math, os, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ui", "skill-menu")
ICONS = ["rifle_grenade", "mage_riptide_nova", "medic_drone_ripple", "warrior_weapon_bounce", "damage", "armor", "health", "speed",
         "hit", "skill", "cooldown", "radius", "kill_heal", "crit", "gold", "guard", "heal", "summon"]
CELLS = ICONS + ["node", "node_star", "node_lock", "plus", "diamond_on", "diamond_off", "point"]
A = 3   # supersampling
AQ, AL, AW, DK = (70, 214, 224), (150, 244, 246), (232, 255, 255), (6, 30, 44)
BR, BL, BD = (150, 110, 66), (226, 184, 118), (58, 40, 26)
def P(pts, s): return [(x*s, y*s) for x, y in pts]
def circ(cx, cy, r, n=48, a0=0, a1=360): return [(cx + r*math.cos(math.radians(a0 + (a1 - a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]
class Ico:
    """A glyph in a 100 x 100 box: water-blue shapes with a light side and a glow, over a dark round pool."""
    def __init__(s): s.k = 128*A/100; s.im = Image.new("RGBA", (128*A, 128*A)); s.d = ImageDraw.Draw(s.im)
    def fill(s, pts, col=AQ, edge=True):
        s.d.polygon(P(pts, s.k), fill=col + (255,))
        if edge: s.d.line(P(pts + pts[:2], s.k), fill=AW + (255,), width=round(1.7*s.k), joint="curve")
    def line(s, pts, w=5, col=AQ): s.d.line(P(pts, s.k), fill=col + (255,), width=round(w*s.k), joint="curve"); [s.d.ellipse([(x - w/2)*s.k, (y - w/2)*s.k, (x + w/2)*s.k, (y + w/2)*s.k], fill=col + (255,)) for x, y in (pts[0], pts[-1])]
    def both(s, pts, w=5): s.line(pts, w + 3, (22, 96, 122)); s.line(pts, w, AL)
    def done(s):
        g = s.im.filter(ImageFilter.GaussianBlur(5*A)); g2 = Image.new("RGBA", s.im.size, AQ + (0,)); g2.putalpha(g.getchannel("A").point(lambda v: min(255, int(v*.9)))); k = s.k
        pool = Image.new("RGBA", s.im.size); d = ImageDraw.Draw(pool)
        for i in range(40, 0, -1): t = i/40; c = tuple(round(a*(1 - t) + b*t) for a, b in zip((24, 104, 124), (5, 28, 42))); r = 37*t; d.ellipse([(50 - r)*k, (50 - r)*k, (50 + r)*k, (50 + r)*k], fill=c + (255,))
        body = s.im.copy(); sh = Image.new("L", s.im.size); ImageDraw.Draw(sh).rectangle([0, 56*k, 100*k, 100*k], fill=90); sh = sh.filter(ImageFilter.GaussianBlur(9*k)); body = Image.composite(Image.new("RGBA", s.im.size, (18, 92, 128, 255)), body, sh); body.putalpha(s.im.getchannel("A"))
        out = Image.alpha_composite(Image.alpha_composite(pool, g2), body); m = Image.new("L", s.im.size); ImageDraw.Draw(m).ellipse([13*k, 13*k, 87*k, 87*k], fill=255); out.putalpha(ImageChops.multiply(out.getchannel("A"), m)); return out.resize((128, 128), Image.LANCZOS)
def drop(cx, cy, r): return [(cx, cy - 1.7*r)] + circ(cx, cy, r, 28, -35, 215)
def wave(y, x0=22, x1=78, h=4, n=3): return [(x0 + (x1 - x0)*i/40, y + h*math.sin(i/40*n*2*math.pi)) for i in range(41)]
def star(cx, cy, r, q, n, a=-90): return [(cx + (r if i % 2 == 0 else q)*math.cos(math.radians(a + 180*i/n)), cy + (r if i % 2 == 0 else q)*math.sin(math.radians(a + 180*i/n))) for i in range(2*n)]
SHIELD = [(50, 25), (70, 32), (69, 52), (62, 66), (50, 76), (38, 66), (31, 52), (30, 32)]
def heart(cx, cy, r): return [(cx + r*.062*16*math.sin(t)**3, cy - r*.062*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))) for t in (2*math.pi*i/50 for i in range(50))]
def cross(cx, cy, r, w): return [(cx-w, cy-r), (cx+w, cy-r), (cx+w, cy-w), (cx+r, cy-w), (cx+r, cy+w), (cx+w, cy+w), (cx+w, cy+r), (cx-w, cy+r), (cx-w, cy+w), (cx-r, cy+w), (cx-r, cy-w), (cx-w, cy-w)]
SWORD = [(72, 22), (75, 25), (73, 34), (47, 60), (40, 53), (66, 27)]
def icon(n):
    s = Ico(); f, l = s.fill, s.both
    if n == "rifle_grenade": f(circ(48, 56, 17)[:-1]); f([(42, 32), (54, 32), (56, 41), (40, 41)], AL); l(circ(62, 34, 8, 20, 180, 380), 3); l([(33, 56), (63, 56)], 2); l([(48, 42), (48, 71)], 2); f(star(74, 26, 8, 3, 5), AW, False)
    elif n == "mage_riptide_nova": [l(circ(50, 50, r, 40, a, a + 215), w) for r, a, w in ((25, 20, 5), (16, 160, 4.5), (8, 290, 4))]; [f(drop(x, y, 4), AL) for x, y in ((50, 24), (74, 62), (27, 63))]
    elif n == "medic_drone_ripple": f(circ(50, 42, 12)[:-1]); f([(28, 30), (41, 33), (41, 37), (28, 35)], AL); f([(72, 30), (59, 33), (59, 37), (72, 35)], AL); f(circ(50, 42, 5)[:-1], AW, False); [l(circ(50, 48, r, 24, 40, 140), 3.5) for r in (17, 24, 31)]
    elif n == "warrior_weapon_bounce": l([(24, 68), (35, 44), (47, 66), (58, 38)], 3.5); f([(x + 9, y - 6) for x, y in SWORD][::1] if False else [(77, 21), (79, 25), (73, 40), (60, 52), (53, 45), (63, 31)]); l([(50, 42), (63, 55)], 4); f(star(35, 43, 7, 3, 4), AW, False); f(star(47, 67, 7, 3, 4), AW, False)
    elif n == "damage": f(SWORD); l([(34, 52), (48, 66)], 5); l([(41, 59), (30, 70)], 6)
    elif n == "armor": f([(34, 28), (42, 33), (58, 33), (66, 28), (75, 40), (66, 47), (66, 72), (34, 72), (34, 47), (25, 40)]); l([(50, 36), (50, 70)], 2.5); l([(38, 54), (62, 54)], 2.5)
    elif n == "health": f(heart(50, 49, 25)); f(circ(41, 41, 4)[:-1], AW, False)
    elif n == "speed": [f([(28 + d, 30), (44 + d, 50), (28 + d, 70), (38 + d, 70), (56 + d, 50), (38 + d, 30)], c) for d, c in ((-3, AQ), (15, AL))]
    elif n == "hit": l(circ(50, 50, 21), 4); l(circ(50, 50, 9), 3.5); [l(q, 4) for q in ([(50, 20), (50, 35)], [(50, 65), (50, 80)], [(20, 50), (35, 50)], [(65, 50), (80, 50)])]; f(circ(50, 50, 3.5)[:-1], AW, False)
    elif n == "skill": f(star(50, 50, 28, 10, 8), AQ); f(drop(50, 53, 8), AL)
    elif n == "cooldown": f([(33, 26), (67, 26), (67, 31), (54, 50), (67, 69), (67, 74), (33, 74), (33, 69), (46, 50), (33, 31)]); f([(39, 34), (61, 34), (50, 48)], AW, False); f([(39, 70), (61, 70), (50, 60)], AW, False)
    elif n == "radius": f(circ(50, 50, 6)[:-1], AL); l(circ(50, 50, 14), 3); [l(circ(50, 50, 25, 14, a, a + 60), 4) for a in (15, 105, 195, 285)]; [f([(50 + 31*math.cos(q), 50 + 31*math.sin(q)), (50 + 22*math.cos(q + .25), 50 + 22*math.sin(q + .25)), (50 + 22*math.cos(q - .25), 50 + 22*math.sin(q - .25))], AW, False) for q in (0, math.pi/2, math.pi, -math.pi/2)]
    elif n == "kill_heal": b = [(38, 38), (52, 24), (76, 48), (62, 62)]; q = lambda x, y: (50 + (x - 50)*.72 - (y - 50)*.7, 50 + (x - 50)*.7 + (y - 50)*.72); f([q(x, y) for x, y in ((41, 30), (59, 30), (59, 62), (41, 62))]); f([q(x, y) for x, y in ((42, 45), (58, 45), (58, 61), (42, 61))], AL, False); l([q(50, 62), q(50, 80)], 2.5); l([q(50, 30), q(50, 18)], 4); l([q(42, 17), q(58, 17)], 4)
    elif n == "crit": f(star(50, 50, 29, 13, 7)); f([(54, 32), (40, 53), (49, 53), (45, 69), (61, 46), (52, 46)], AW, False)
    elif n == "gold": [f([(50 + 20*math.cos(t), y + 7*math.sin(t)) for t in (2*math.pi*i/30 for i in range(30))], c) for y, c in ((66, AQ), (57, AL), (48, AQ), (39, AL))]
    elif n == "guard": f(SHIELD); f([(50, 31), (64, 36), (63, 51), (58, 62), (50, 69)], AL, False)
    elif n == "heal": f([(27, 50), (33, 47), (43, 62), (46, 74), (36, 74), (29, 64)]); f([(73, 50), (67, 47), (57, 62), (54, 74), (64, 74), (71, 64)]); f(cross(50, 38, 15, 5), AW); l(wave(77, 28, 72, 2), 2.5)
    elif n == "summon": f(circ(50, 48, 17)[:-1]); f(circ(50, 48, 8)[:-1], AL); [l(q, 4) for q in ([(38, 35), (28, 27)], [(62, 35), (72, 27)], [(42, 64), (36, 75)], [(58, 64), (64, 75)])]; l([(21, 27), (35, 27)], 3.5); l([(65, 27), (79, 27)], 3.5)
    return s.done()
def ring(star_=False, lock=False):
    N = 128*A; im = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(im); k = N/100; E = lambda r, c, o=0: d.ellipse([(50 - r)*k, (50 - r + o)*k, (50 + r)*k, (50 + r + o)*k], fill=c)
    if star_:
        g = Image.new("RGBA", im.size); ImageDraw.Draw(g).polygon(P(star(50, 50, 48, 41, 8), k), fill=AQ + (255,)); im = g.filter(ImageFilter.GaussianBlur(3.2*k)); d = ImageDraw.Draw(im); d.polygon(P(star(50, 50, 47, 40, 8), k), fill=BD + (255,)); d.line(P(star(50, 50, 46, 39.5, 8) + star(50, 50, 46, 39.5, 8)[:2], k), fill=AL + (255,), width=round(1.4*k), joint="curve")
    a, b, c = ((62, 68, 72), (108, 114, 118), (26, 30, 34)) if lock else (BR, BL, BD)
    E(42.5, c + (255,)); E(41, a + (255,)); E(40, b + (255,), -.5); E(39, a + (255,), .4); E(37, c + (255,))
    if lock:
        E(36, (22, 34, 40, 255)); E(30, (30, 44, 50, 255))
        for sx, sy in ((1, 1), (-1, 1)):
            for i in range(9):
                t = -44 + i*11; x, y = 50 + t*sx*.86, 50 + t*sy*.86; w, h = (6.4, 3.8); q = math.atan2(sy, sx); pts = [(x + w*math.cos(u)*math.cos(q) - (h if i % 2 else 1.6)*math.sin(u)*math.sin(q), y + w*math.cos(u)*math.sin(q) + (h if i % 2 else 1.6)*math.sin(u)*math.cos(q)) for u in (2*math.pi*j/20 for j in range(21))]; d.line(P(pts, k), fill=(20, 24, 27, 255), width=round(3.6*k), joint="curve"); d.line(P(pts, k), fill=(126, 134, 138, 255), width=round(2*k), joint="curve")
        d.line(P(circ(50, 45, 8.5, 24, 180, 360), k), fill=(24, 28, 30, 255), width=round(6*k)); d.line(P(circ(50, 45, 8.5, 24, 180, 360), k), fill=(168, 176, 180, 255), width=round(3.4*k)); d.rounded_rectangle([37*k, 45*k, 63*k, 66*k], 3*k, fill=(24, 28, 30, 255)); d.rounded_rectangle([38.5*k, 46.5*k, 61.5*k, 64.5*k], 2.4*k, fill=(142, 150, 154, 255)); d.rectangle([38.5*k, 57*k, 61.5*k, 63*k], fill=(112, 120, 124, 255)); d.ellipse([47*k, 51*k, 53*k, 57*k], fill=(24, 28, 30, 255)); d.rectangle([48.8*k, 55*k, 51.2*k, 61*k], fill=(24, 28, 30, 255))
    else:
        cut = Image.new("L", im.size, 255); ImageDraw.Draw(cut).ellipse([14.5*k, 14.5*k, 85.5*k, 85.5*k], fill=0); im.putalpha(ImageChops.multiply(im.getchannel("A"), cut)); d = ImageDraw.Draw(im); d.line(P(circ(50, 50, 36), k), fill=(AL if star_ else (52, 150, 166)) + (255,), width=round((2 if star_ else 1.4)*k))
    return im.resize((128, 128), Image.LANCZOS)
def small(n):
    N = 128*A; k = N/100; im = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(im)
    if n == "plus": d.ellipse([6*k, 6*k, 94*k, 94*k], fill=BD + (255,)); d.ellipse([12*k, 12*k, 88*k, 88*k], fill=(118, 80, 40, 255)); d.ellipse([20*k, 18*k, 80*k, 78*k], fill=(146, 100, 52, 255)); d.polygon(P(cross(50, 50, 27, 6.5), k), fill=(255, 226, 170, 255))
    else:
        c = {"diamond_on": (AL, AQ, (22, 110, 130)), "diamond_off": ((96, 106, 112), (60, 70, 76), (22, 32, 38)), "point": (AW, AQ, (40, 150, 200))}[n]; r = 40 if n != "point" else 44; w = .78 if n == "point" else 1
        if n != "diamond_off": g = Image.new("RGBA", im.size); ImageDraw.Draw(g).polygon(P([(50, 50 - r), (50 + r*w, 50), (50, 50 + r), (50 - r*w, 50)], k), fill=AQ + (200,)); im = g.filter(ImageFilter.GaussianBlur(5*k)); d = ImageDraw.Draw(im)
        for q, col in ((1, c[0]), (.78, DK), (.6, c[2]), (.42, c[1])) if n != "point" else ((.95, c[2]), (.8, c[1])): d.polygon(P([(50, 50 - r*q), (50 + r*w*q, 50), (50, 50 + r*q), (50 - r*w*q, 50)], k), fill=col + (255,))
        if n == "point": d.polygon(P([(50, 15), (50 - 27, 50), (50, 50)], k), fill=AW + (255,)); d.polygon(P([(50, 85), (77, 50), (50, 50)], k), fill=(40, 150, 200, 255))
    return im.resize((128, 128), Image.LANCZOS)
def frame():
    Q = 2; W, H = 1344*Q, 756*Q; r = random.Random(5); im = Image.new("RGB", (84, 47)); px = im.load()
    for y in range(47):
        for x in range(84): t = min(1, math.hypot((x - 42)/46, (y - 20)/34)); px[x, y] = tuple(round(a*(1 - t) + b*t) for a, b in zip((12, 50, 66), (5, 20, 31)))
    im = im.resize((W, H), Image.BICUBIC).convert("RGBA"); mist = Image.new("RGBA", (W, H)); md = ImageDraw.Draw(mist)
    for i in range(60): x, y, a, b = r.uniform(0, W), r.uniform(0, H), r.uniform(80, 420)*Q, r.uniform(8, 40)*Q; md.ellipse([x - a/2, y - b/2, x + a/2, y + b/2], fill=(60, 150, 170, 14))
    im = Image.alpha_composite(im, mist.filter(ImageFilter.GaussianBlur(26*Q))); d = ImageDraw.Draw(im); q = lambda pts: [(x*Q, y*Q) for x, y in pts]
    def metal(pts, w=3, close=False): pts = pts + pts[:2] if close else pts; d.line(q(pts), fill=BD + (255,), width=round((w + 3)*Q), joint="curve"); d.line(q(pts), fill=BR + (255,), width=round(w*Q), joint="curve"); d.line(q([(x, y - w*.25) for x, y in pts]), fill=BL + (255,), width=max(1, round(w*.3*Q)))
    def plate(pts, c0=(16, 46, 60), w=3): d.polygon(q(pts), fill=c0 + (255,)); metal(pts, w, True)
    d.line(q([(24, 40), (24, 700)]), fill=(26, 62, 76, 255), width=9*Q); d.line(q([(1320, 60), (1320, 700)]), fill=(26, 62, 76, 255), width=9*Q)
    for x in (18, 30, 1314, 1326): metal([(x, 46), (x, 712)], 1.6)
    metal([(24, 40), (490, 40)], 3); metal([(854, 40), (1320, 40)], 3); metal([(60, 47), (450, 47)], 1.2); metal([(894, 47), (1284, 47)], 1.2); metal([(160, 740), (520, 740)], 3); metal([(824, 740), (1184, 740)], 3)
    plate([(18, 34), (48, 34), (48, 62), (18, 62)], w=3); metal([(27, 53), (27, 43), (40, 43), (40, 53), (33, 53), (33, 48)], 1.6)
    d.line(q([(476, 42), (500, 22), (520, 42), (500, 62), (476, 42)]), fill=BR + (255,), width=3*Q); d.line(q([(868, 42), (844, 22), (824, 42), (844, 62), (868, 42)]), fill=BR + (255,), width=3*Q)
    plate([(512, 66), (832, 66), (812, 102), (532, 102)], (10, 34, 46), 2.4); plate([(520, 16), (824, 16), (846, 41), (824, 66), (520, 66), (498, 41)], (18, 52, 66), 3.4)
    for x in (506, 838): d.polygon(q([(x, 33), (x + 7, 41), (x, 49), (x - 7, 41)]), fill=AQ + (255,))
    plate([(1291, 35), (1325, 35), (1325, 69), (1291, 69)], (22, 50, 62), 3); [d.line(q(l), fill=(214, 226, 226, 255), width=3*Q) for l in ([(1301, 45), (1315, 59)], [(1315, 45), (1301, 59)])]
    plate([(512, 719), (832, 719), (850, 754), (494, 754)], (14, 42, 55), 3)
    plate([(1158, 706), (1342, 706), (1342, 754), (1132, 754)], (12, 36, 48), 3)
    for i in range(4): x = 1170 + i*42; plate([(x, 716), (x + 34, 716), (x + 34, 749), (x, 749)], (6, 22, 32), 1.6)
    # the panel on the right
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).rectangle([902*Q, 206*Q, 1280*Q, 684*Q], fill=(0, 0, 0, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9*Q))); d = ImageDraw.Draw(im)
    d.rectangle([909*Q, 212*Q, 1271*Q, 674*Q], fill=(24, 62, 78, 255)); d.rectangle([919*Q, 222*Q, 1261*Q, 664*Q], fill=(12, 38, 50, 255)); d.rectangle([919*Q, 256*Q, 1261*Q, 372*Q], fill=(17, 50, 64, 255)); d.line(q([(919, 256), (1261, 256)]), fill=(36, 86, 102, 255), width=2*Q); d.line(q([(919, 372), (1261, 372)]), fill=(36, 86, 102, 255), width=2*Q)
    for i in range(9):
        x, y = r.choice([(r.uniform(925, 1255), r.choice([225, 660])), (r.choice([921, 1259]), r.uniform(230, 650))]); pts = [(x, y)]
        for _ in range(4): pts.append((min(1259, max(921, pts[-1][0] + r.uniform(-14, 14))), min(662, max(224, pts[-1][1] + r.uniform(-10, 14)))))
        d.line(q(pts), fill=(7, 24, 33, 255), width=2)
    metal([(909, 212), (1271, 212), (1271, 674), (909, 674)], 2.4, True)
    for sx, x in ((1, 907), (-1, 1273)):
        for sy, y in ((1, 210), (-1, 676)): plate([(x, y), (x + sx*42, y), (x + sx*30, y + sy*12), (x + sx*12, y + sy*12), (x + sx*12, y + sy*30), (x, y + sy*42)], (112, 80, 46), 2); d.ellipse([(x + sx*11 - 4)*Q, (y + sy*11 - 4)*Q, (x + sx*11 + 4)*Q, (y + sy*11 + 4)*Q], fill=AQ + (255,))
    return im.resize((1344, 756), Image.LANCZOS)
def main():
    os.makedirs(OUT, exist_ok=True); atlas = Image.new("RGBA", (1024, 1024)); assert len(CELLS) <= 64
    for i, n in enumerate(CELLS): atlas.paste(icon(n) if n in ICONS else ring(n == "node_star", n == "node_lock") if n.startswith("node") else small(n), (i % 8*128, i//8*128))
    atlas = atlas.crop((0, 0, 1024, 512)); atlas.save(os.path.join(OUT, "T_SkillIcons.png")); frame().convert("RGB").save(os.path.join(OUT, "T_SkillMenu.png"))
if __name__ == "__main__": main()
