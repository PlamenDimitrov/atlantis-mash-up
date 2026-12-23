"""Shared monster atlas, modelling, skeletal export and turnaround."""
import math, os, sys, subprocess, random
import numpy as np
from math import sin,cos,pi
ISL=dict(face=(8,8,616,300),body=(8,324,616,350),arm=(640,8,180,498),leg=(836,8,180,498),
         leaf=(640,522,180,250),bark=(836,522,180,250),hair=(8,690,260,326),
         extra=(284,690,170,326),ear=(470,690,154,166),tip=(470,872,154,144),
         crown=(640,788,376,228))
def paint():
    from PIL import Image,ImageDraw
    rng=random.Random(243)
    atlas=Image.new('RGB',(1024,1024)); mask=Image.new('L',atlas.size)
    skin=['#d79469','#9db65c','#895535'][kind]
    for key,(x,y,w,h) in ISL.items():
        base=dict(face=skin,body=skin,arm=skin,leg=['#7b482b',skin,skin][kind],leaf='#689233',bark='#865138',hair=['#603721','#568327','#805137'][kind],extra=['#a37b51','#693e26','#8a633c'][kind],ear=skin,tip=['#c2d7e3','#78983a','#73452d'][kind],crown='#5e892f')[key]
        im=Image.new('RGB',(2*w,2*h),base); glow=Image.new('L',im.size)
        d=ImageDraw.Draw(im); g=ImageDraw.Draw(glow)
        def poly(c,*pts):d.polygon(pts,fill=c)
        def line(c,r,*pts):d.line(pts,fill=c,width=r,joint='curve')
        def oval(c,a,b,r,t,emit=False):
            box=(a-r,b-t,a+r,b+t)
            d.ellipse(box,fill=c)
            if emit:g.ellipse(box,fill=255)
        W,H=im.size
        wood=key=='bark' or (kind==2 and key not in ('leaf','crown')) or key=='extra' and kind==1
        if wood:
            for a in range(-20,W+40,42):
                q=[(a+int(14*sin(j*.8+a)+rng.randint(-5,5)),j*41) for j in range(-1,H//41+3)]
                line('#5c3828',10,*q);line('#b67c4a',6,*[(i+11,j) for i,j in q])
                for i,j in q[::4]:poly('#573120',(i,j),(i+24,j-38),(i+5,j+7))
            for i in range(W//110):
                a=rng.randrange(W);b=rng.randrange(H)
                for r,col in [(20,'#5b3325'),(14,'#be8151'),(8,'#764126')]:oval(col,a,b,r,2*r)
        if key in ('hair','leaf') or (key=='leg' and kind==0):
            dark,light=('#42241d','#965132') if kind==0 else ('#31552d','#89b23b')
            for a in range(-40,W,48):
                q=rng.randrange(-40,50)
                poly(dark,(a,0),(a+q,H*.6),(a+28,H),(a+q+12,H*.56))
                poly(light,(a+18,0),(a+q+17,H*.5),(a+36,H*.9),(a+q+27,H*.48))
            if key=='leaf':
                for a in range(80,460,85):
                    for s in (-1,1):line('#a3be47',7,(180,a),(180+s*90,a-76))
                line('#c4d755',10,(180,0),(180,500))
        if key=='crown':
            for j in range(440,-40,-33):
                for i in range(-30,W+30,46):
                    a=i+rng.randrange(-20,21);b=j+rng.randrange(-12,13)
                    oval('#345927',a,b+8,35,27)
                    oval(rng.choice(['#709a32','#809f32','#568529']),a,b,34,26)
                    oval('#aec641',a-8,b-11,19,9)
        if key=='extra' and kind==0:
            for j in range(0,H,51):
                pts=[(i,j+int(15*sin(i/53))) for i in range(0,W+9,8)]
                line('#5b3827',10,*pts);line('#e3bd7a',6,*[(a,b+9) for a,b in pts])
        if key=='tip' and kind==0:
            for a in (0,154):
                poly('#6b879b',(a,0),(a+68,0),(a+68,H),(a,H))
                line('#faffff',9,(a+76,0),(a+76,H))
        if key=='ear':
            poly('#814035' if not kind else '#51642b',(65,52),(232,88),(162,288),(110,152))
        if key=='face':
            if kind!=2:
                hair='#59311f' if not kind else '#486d27'
                poly(hair,(0,0),(W,0),(W,H),(854,H),(816,170),(753,99),(685,147),(657,112),(567,153),(496,98),(417,196),(382,H),(0,H))
                for i in range(0,W,36):
                    line('#8d5030' if not kind else '#8faf39',8,(i,0),(i+11,58),(i-11,97 if 410<i<820 else 323))
                if not kind:
                    poly(hair,(382,285),(475,403),(551,363),(616,384),(681,363),(757,403),(850,280),(850,H),(382,H))
                    for i in range(470,770,29):line('#84482a',7,(i,417),(i+int((616-i)*.37),556))
                else:
                    for i in (545,616,687):oval('#dce778',i,113-abs(i-616)//2,14,15)
                for s in (-1,1):
                    a=616+s*87
                    oval('#ad6044' if not kind else '#82933d',a,324,46,16)
                    oval('#502722' if not kind else '#314321',a,263,51,39)
                    oval('#fff1cc',a,267,43,30)
                    oval('#764326' if not kind else '#50722d',a-s*7,264,25,30)
                    oval('#241e1b',a-s*7,264,15,23)
                    oval('#fffdd6',a-s*7-7,254,7,9)
                    poly(hair,(616+s*27,224),(616+s*32,197),(a+s*35,168 if not kind else 182),(a+s*64,197),(a+s*32,195))
                    line('#75472c' if not kind else '#5f722c',6,(616+s*26,341),(616,353))
                line('#592a22' if not kind else '#71452c',8,(564,397),(616,407),(667,395))
                line('#cf845a' if not kind else '#d9da71',6,(601,417),(630,417))
            else:
                for s in (-1,1):
                    a=616+82*s
                    poly('#48291f',(616+19*s,312),(a+72*s,163),(a+44*s,302),(a,372))
                    oval('#372720',a,294,53,60)
                    oval('#9bac36',a,294,33,39,True)
                    oval('#f5ff8b',a,292,21,30,True)
                    line('#ce914b',13,(616+s*12,282),(a+s*50,154),(a+s*83,87))
                poly('#532c20',(540,443),(584,450),(616,428),(656,445),(692,433),(619,491))
        if key=='body':
            if kind==0:
                for s in (-1,1):
                    a=616+s*90
                    oval('#a66245',a,217,89,85);oval('#e4a77a',a,201,87,83)
                    for j in range(3):oval('#b9744e',616+s*43,338+j*68,40,37);oval('#de996c',616+s*43,330+j*68,39,34)
                for q in [[(457,28),(563,250),(786,522)],[(120,0),(-32,321)],[(1264,199),(1100,530)]]:
                    for r,c in [(72,'#582f20'),(56,'#905435'),(6,'#cf9562')]:line(c,r,*q)
                for i in range(480,737,23):oval('#eac283',i,int(95+(i-480)*1.31),4,4)
                d.rectangle((0,523,W,H),'#6b3b26')
                for j in (528,589):line('#b67947',7,(0,j),(W,j))
                d.rectangle((568,525,664,591),outline='#e3b664',width=12)
            if kind==1:
                for start in [0,275,460]:
                    for i in range(-46,W,85):
                        poly('#34562a',(i,start),(i+95,start),(i+46,start+133))
                        poly('#719632',(i+9,start),(i+89,start),(i+46,start+114))
                        line('#a2c748',6,(i+45,start),(i+46,start+98))
                line('#654329',39,(0,452),(W,452))
                oval('#f4d75b',616,452,23,26)
            if kind==2:
                for s in (-1,1):
                    line('#522f21',48,(616+s*180,9),(616+s*88,274),(616+s*12,440))
                    line('#d09954',18,(616+s*180,9),(616+s*88,274),(616+s*12,440))
                for r,c in [(85,'#432921'),(68,'#55702a'),(56,'#97bc29'),(38,'#dbfb43'),(21,'#fdff9e')]:oval(c,616,363,r,r*1.3,r<=56)

        if key=='arm' and not kind:
            d.rectangle((0,530,W,782),'#5f3323')
            for j in range(540,763,54):line('#aa7048',13,(0,j),(W,j+30))
        if key=='leg' and not kind:
            d.rectangle((0,827,W,H),'#342825')
            poly('#190f13',(150,H),(180,854),(210,H))
        if key in ('arm','leg') and kind<2:
            for i in (138,176,214):line('#5c3829' if not kind else '#5a6c2d',5,(i,H-88),(i+4,H-18))
        a=np.array(im.resize((w,h),Image.Resampling.LANCZOS),float)
        v,u=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]
        light=1.09-.2*v+.085*np.cos((u-.46)*4*pi)
        for target,arr in [(atlas,np.uint8(np.clip(a*light[:,:,None],0,255))),(mask,np.array(glow.resize((w,h))))]:
            target.paste(Image.fromarray(np.pad(arr,[(8,8),(8,8)]+([(0,0)] if arr.ndim==3 else []),mode='edge')),(x-8,y-8))
    atlas.save(os.path.join(HERE,NAME+'.png'));mask.save(os.path.join(HERE,NAME+'_glow.png'))

def bestiary_paint():
    from PIL import Image,ImageDraw
    rng=random.Random(63)
    atlas=Image.new('RGB',(1024,1024)); mask=Image.new('L',atlas.size)
    guard,bull,mino,troll,stone,ogre,cyclops,dog,lion,elder,fish=[kind==i for i in range(3,14)]
    beast=kind>=10
    base,shade,light,trim,fur=[
        'e5c998 91623e fff1c0 853934 956132',
        'a85a37 642d22 de9161 a82e24 51261c',
        '925031 51251f d58a55 893822 3e211e',
        '7b8b51 455038 bec487 594832 59643f',
        '888b74 404842 c4bf98 77933d 54654a',
        'b58456 684333 e0b780 61432c 4e3025',
        'cd6146 802d28 f69869 755339 643628',
        '493438 231e2b 844732 f54b18 291e28',
        'c38a40 713d26 f6c774 a6532c 84391f',
        '434955 1d192b 7e7983 70273c 242433',
        '197985 10384d 59c3bd b64056 115468'][kind-3].split()
    base,shade,light,trim,fur=['#'+c for c in (base,shade,light,trim,fur)]
    cream='#ffedbd'; brass='#c18a42'; leather='#543126'; iron='#687381'; ink='#291d23'
    for key,(x,y,w,h) in ISL.items():
        bg=dict(leaf=trim,bark=leather,hair=fur,extra=brass if not ogre else iron,
                ear=cream,tip=iron,crown=shade if beast else '#754126').get(key,base)
        W,H=2*w,2*h
        im=Image.new('RGB',(W,H),bg); glow=Image.new('L',im.size)
        d=ImageDraw.Draw(im); g=ImageDraw.Draw(glow)
        def poly(c,*pts,emit=False):
            d.polygon(pts,fill=c)
            if emit:g.polygon(pts,fill=255)
        def line(c,r,*pts):d.line(pts,fill=c,width=r,joint='curve')
        def oval(c,a,b,r,t,emit=False):
            box=(a-r,b-t,a+r,b+t)
            d.ellipse(box,fill=c)
            if emit:g.ellipse(box,fill=255)
        def band(z,t,c=leather):
            d.rectangle((0,z,W,z+t),c)
            for a,l in [(z,ink),(z+6,'#e1ac68'),(z+t-6,'#311e20')]:line(l,6,(0,a),(W,a))
            for a in range(15,W,54):oval('#402629',a,z+t*.5,8,9);oval('#eec485',a-1,z+t*.5-2,6,6)
        if key in ['bark','hair','ear','tip','extra','leaf']:
            for i in range(0,W,40):
                if key=='hair' or key=='bark':
                    a=shade if key=='hair' else '#321f1f'
                    b=base if key=='hair' else '#a16338'
                    poly(a,(i,0),(i-24,H*.45),(i+23,H),(i,H*.43))
                    poly(b,(i+10,0),(i+5,H*.33),(i+36,H*.61))
                if key=='ear':
                    for j in range(0,H,48):line('#ac8157',6,(0,j),(W/2,j+24),(W,j))
            if key=='tip':
                for i in [0,W/2]:
                    poly('#c4d2d3',(i,0),(i+.23*W,0),(i+.23*W,H),(i,H))
                    line('#f4fffe',12,(i+.22*W,0),(i+.22*W,H))
                    line('#445062',13,(i+.29*W,0),(i+.29*W,H))
            if key=='extra':
                for j in (0,H-52):band(j,52,iron if ogre else brass)
                for i in range(0,W,85):line('#acb2ae' if ogre else '#ffcf71',7,(i,62),(i,H-60))
            if key=='leaf':
                for i in range(0,W,60):
                    poly(shade,(i,0),(i+6,H),(i+16,H))
                    line('#e37948' if beast else '#ba8454',4,(i+18,0),(i+22,H))
                if dog:
                    poly('#ff9514',(42,0),(190,165),(280,0),(360,H),(0,H),emit=True)
                    poly('#fff390',(52,H),(126,205),(168,315),(262,149),(336,H))
                    g.rectangle((0,0,W,H),fill=255)
        if key=='crown':
            if beast:
                for i in range(0,W,49):
                    poly(light,(i,0),(i+14,H*.26),(i+29,0))
            else:
                for i in range(0,W,54):line('#502b20',5,(i,0),(i,H))
                for r,c in [(222,leather),(213,brass),(204,'#edc274'),(190,'#99652c'),(176,leather),(166,'#9b6036'),(95,'#63351d'),(82,brass),(65,'#efca72')]:oval(c,W/2,H/2,1.64*r,r)
                for t in np.linspace(0,2*pi,16,endpoint=False):
                    a=W/2+318*sin(t);b=H/2+194*cos(t)
                    oval(leather,a,b,12,8);oval(cream,a,b-3,8,5)
        if key in ('body','arm','leg','face'):
            if stone or troll or elder or fish:
                for j in range(0,H,80):
                    for i in range(-50,W,89):
                        a=i+rng.randrange(45);b=j+rng.randrange(35)
                        if stone:
                            line(shade,9,(a,b-55),(a-21,b),(a+15,b+36),(a+8,b+59))
                            line(light,4,(a-15,b),(a+21,b+36))
                            if rng.random()<.28:poly(trim,(a-12,b),(a+32,b-30),(a+10,b+17),(a+27,b+34))
                        else:
                            oval(shade,a,b,14,10);oval(light,a,b-6,10,5)
            if dog or lion:
                for i in range(0,W,47):
                    j=rng.randrange(H)
                    poly(shade,(i,j),(i+13,j+82),(i+23,j+40),(i+41,j+74))
            if key in ('arm','leg'):
                for j in (68,351,585):
                    for s in (-1,1):
                        poly(shade,(180+s*68,j),(180+s*53,j+134),(180+s*6,j+205),(180+s*42,j+132))
                        line(light,6,(180+s*33,j+16),(180+s*45,j+96))
                if bull or mino or cyclops or ogre:
                    band(540,221);band(561,52,brass if bull else leather);band(708,54)
                if stone:
                    for j in (345,426,732):line('#323b39',24,(0,j),(173,j+42),(W,j))
                if key=='leg' and (mino or bull or cyclops):d.rectangle((0,798,W,H),'#392528')
                for i in [113,158,203,248]:
                    line(shade if beast else ink,8,(i,904),(i+7,H))
                    if dog:poly('#ff9a19',(i-16,H),(i,911),(i+16,H),emit=True)
            if key=='body':
                if beast:
                    for i in range(0,1232,85):
                        j=rng.randrange(70,370)
                        poly(fur,(i,j),(i+63,j+82),(i+52,j+25),(i+117,j+63))
                        if dog:poly('#ff711a',(i,j),(i+47,j+38),(i+22,j+25),(i+53,j+87),emit=True)
                        if fish:
                            for t in range(3):oval('#78fff4',i+15*t,j+24*t,9-t,8-t,True)
                    if fish:d.rectangle((0,529,W,H),'#b2d8be')
                elif guard:
                    d.rectangle((0,0,W,H),'#49332c')
                    d.rectangle((0,478,W,H),base)
                    for x0 in (0,616,1232):
                        for i in range(6):
                            for s in (-1,1):
                                pts=[(x0,82+62*i),(x0+s*93,126+61*i),(x0+s*210,98+57*i),(x0+s*291,57+60*i)]
                                line('#8d6038',42,*pts);line(base,32,*pts);line(cream,8,*pts)
                        line(base,44,(x0,0),(x0,700))
                else:
                    for s in (-1,1):
                        a=616+s*104
                        oval(shade,a,190,101,110);oval(base,a,172,105,107)
                        line(light,13,(a-s*71,139),(a,117),(a+s*65,133))
                        if not (ogre or troll or mino):
                            for j in (309,374,439):
                                oval(shade,616+s*49,j,46,41);oval(base,616+s*49,j-9,46,38)
                        if ogre or mino:
                            pts=[(616+s*188,8),(616,248),(616-s*180,488)]
                            line(ink,68,*pts);line(leather,58,*pts);line('#b4754d',7,*pts)
                    if mino:
                        for s in (-1,1):
                            line(leather,58,(616+s*188,8),(616,248),(616-s*180,488))
                            line('#b4754d',7,(616+s*188,8),(616,248),(616-s*180,488))
                    if bull:
                        d.rectangle((0,0,W,502),brass)
                        for j in [142,248,354,460]:
                            line('#704420',24,(0,j),(421,j-42),(616,j+19),(811,j-42),(W,j))
                            line('#ffe192',9,(0,j-14),(421,j-56),(616,j+5),(811,j-56),(W,j-14))
                    if not stone:
                        d.rectangle((0,508,W,H),leather)
                        band(493,81)
                        d.rectangle((559,497,673,572),outline='#e3b661',width=15)
            if key=='face':
                c=616
                if guard:
                    d.rectangle((0,0,W,152),brass);band(121,48,brass)
                if not beast and not (stone or guard):
                    oval(shade,c,412,127,81)
                    oval(base,c,390,124,75)
                    for s in (-1,1):oval(ink,c+44*s,374,21,14)
                if beast:
                    poly(fur,(485,342),(747,342),(683,432),(616,458),(549,432))
                    oval(ink,616,390,74,45)
                    oval('#605053',602,373,36,8)
                for s in ([0] if cyclops else [-1,1]):
                    a=c+s*(116 if beast else 88)
                    r=82 if cyclops else 55
                    oval(shade,a,254,r+15,r+20);oval(ink,a,252,r+4,r)
                    if not guard:
                        col='#76fafa' if stone else '#ff5420' if dog or fish or elder else '#ffe299'
                        oval(col,a,256,r*.72,r*.62,stone or dog or fish or elder)
                        if not stone:oval(ink,a,256,r*.27,r*.52)
                        oval('#fffadd',a-8,243,9,10)
                    if s:
                        poly(fur,(a-s*63,248),(a-s*72,193),(a+s*94,130),(a+s*53,196))
                if guard:poly(ink,(616,287),(581,379),(651,379))
                oval(ink,c,471,123,40)
                for j in range(9):
                    a=c-96+j*24
                    poly(cream,(a-11,446),(a+11,446),(a,463+14*(j%2)))
                if not guard:line(light,8,(558,522),(616,531),(674,522))
        a=np.array(im.resize((w,h),Image.Resampling.LANCZOS),float)
        v,u=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]
        lightmap=1.09-.25*v+.11*np.cos((u-.47)*4*pi)
        for target,arr in [(atlas,np.uint8(np.clip(a*lightmap[:,:,None],0,255))),(mask,np.array(glow.resize((w,h))))]:
            target.paste(Image.fromarray(np.pad(arr,[(8,8),(8,8)]+([(0,0)] if arr.ndim==3 else []),mode='edge')),(x-8,y-8))
    atlas.save(os.path.join(HERE,NAME+'.png'));mask.save(os.path.join(HERE,NAME+'_glow.png'))

def nrm(v): return v/np.linalg.norm(v)
def uv(isl, u, v): x, y, w, h = ISL[isl]; return ((x + min(max(u, 0), 1) * w) / 1024, 1 - (y + min(max(v, 0), 1) * h) / 1024)

class Mesh:
    def __init__(m): m.v, m.w, m.f, m.uv, m.flat, m.s, m.key, m.n = [], [], [], [], [], 1, {}, 0
    def vert(m, p, w, grp):
        p = (m.s * p[0], p[1], p[2]); w = {(k[:-2] + "_r" if m.s < 0 and k.endswith("_l") else k[:-2] + "_l" if m.s < 0 and k.endswith("_r") else k): x for k, x in w.items() if x > .004}; k = (grp, m.s if grp[0] != "+" else 0, tuple(round(c, 2) for c in p))
        if k not in m.key: m.key[k] = len(m.v); m.v.append(p); m.w.append(w)
        return m.key[k]
    def tri(m, ids, uvs, flat):
        A, B, C = (np.array(m.v[i]) for i in ids)
        if np.linalg.norm(np.cross(B - A, C - A)) > 1e-3: m.f.append(list(ids)); m.uv.append(list(uvs)); m.flat.append(flat)
    def grid(m, pts, uvs, wf, ref, grp=None, flat=False, back=None):
        """ref: point, or function point -> point, that the faces look away from. back: uv function for a second side with its own vertices."""
        for side in ((0, 1) if back else (0,)):
            m.n += 1; g = grp if grp and not side else f"#{m.n}"; n0 = len(m.f); R, C = len(pts), len(pts[0]); ids = [[m.vert(p, wf(p), g) for p in r] for r in pts]; U = uvs if not side else [[back(i/(C-1), r/(R-1)) for i in range(C)] for r in range(R)]
            for r in range(R - 1):
                for i in range(C - 1): a, b, c, d = ((ids[r][i], U[r][i]), (ids[r][i+1], U[r][i+1]), (ids[r+1][i+1], U[r+1][i+1]), (ids[r+1][i], U[r+1][i])); [m.tri([k[0] for k in t], [k[1] for k in t], flat) for t in ((a, b, c), (a, c, d))]
            tot = 0
            for f in m.f[n0:]:
                A, B, C3 = (np.array(m.v[i]) for i in f); c = (A + B + C3) / 3; q = np.array(ref((m.s*c[0], c[1], c[2])) if callable(ref) else ref, float); q[0] *= m.s; tot += np.cross(B - A, C3 - A).dot(c - q)
            if (tot < 0) != bool(side):
                for i in range(n0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]


def on(b): return lambda p: {b: 1.0}


def model(lod):
    m=Mesh(); far=lod==2
    tree=kind==2; dry=kind==1
    def blend(a,b,t):
        t=max(0,min(1,t));return {a:1-t,b:t}
    def chain(p,keys):
        z=p[2]
        for (h,a),(k,b) in zip(keys,keys[1:]):
            if z<=k:return blend(a,b,(z-h)/(k-h))
        return {keys[-1][1]:1}
    def spine(p):return chain(p,[(99,'pelvis'),(114,'spine_03'),(143,'spine_05'),(158,'neck_01'),(167,'head')])
    def rings(key,rows,n,w,v=None):
        # Elliptical sections, bottom to top. Last column in each row is depth.
        P=[];U=[]
        for i,(z,x,y,a,b) in enumerate(rows):
            P.append([(x+a*sin(t),y-b*cos(t),z) for t in np.linspace(-pi,pi,n+1)])
            U.append([uv(key,k/n,v[i] if v else (rows[-1][0]-z)/(rows[-1][0]-rows[0][0])) for k in range(n+1)])
        m.grid(P,U,w if callable(w) else on(w),lambda p:min(rows,key=lambda r:abs(r[0]-p[2]))[1:3]+(p[2],))
    def branch(key,path,n,b,ratio=1):
        pts=np.array(path,float)
        P=[];U=[]
        for i,(*p,r) in enumerate(pts):
            q=nrm(pts[min(i+1,len(path)-1),:3]-pts[max(i-1,0),:3])
            up=np.array([0.,0.,1.] if kind>=10 and abs(q[1])>.9 else [0.,-1.,0.]) if i==0 else up
            up=up-q*q.dot(up)
            up=nrm(up) if np.linalg.norm(up)>.01 else np.array([1.,0.,0.])
            side=np.cross(q,up)
            P.append([np.array(p)+r*(up*ratio*cos(t)+side*sin(t)) for t in np.linspace(-pi,pi,n+1)])
            U.append([uv(key,k/n,i/(len(path)-1)) for k in range(n+1)])
        m.grid(P,U,b if callable(b) else on(b),lambda p:min(pts,key=lambda r:np.linalg.norm(r[:3]-p))[:3])
    def pick(rows,idx):return [rows[i] for i in idx] if far else rows
    if 3<=kind<=9:
        guard,bull,mino,troll,stone,ogre,cyclops=[kind==i for i in range(3,10)]
        sx=[1.02,1.18,1.35,1.32,1.42,1.58,1.45][kind-3]
        bulk=[.43,1.07,1.23,1.32,1.15,1.27,.91][kind-3]
        top=[195,190,192,183,177,183,195][kind-3]
        def neck(p):return chain(p,[(139,'spine_05'),(151,'neck_01'),(164,'head')])
        def arm(p):return chain(p,[(102,'hand_l'),(112,'lowerarm_l'),(118,'lowerarm_l'),(128,'upperarm_l'),(146,'upperarm_l'),(158,'clavicle_l')])
        def leg(p):return chain(p,[(7,'foot_l'),(15,'calf_l'),(42,'calf_l'),(58,'thigh_l'),(88,'thigh_l'),(100,'pelvis')])
        torso=[(83,0,0,0,0),(88,0,0,16,12),(98,0,0,19,14),(109,0,-2,18,14),(119,0,-3,19,15),(129,0,-3,23,16),(138,0,-2,27,17),(145,0,0,26,15),(151,0,0,21,13),(156,0,0,10,9),(164,0,0,8,7),(165,0,0,0,0)]
        if guard:
            torso=[(85,0,0,0,0),(91,0,0,17,10),(98,0,0,14,9),(104,0,0,5,5),(113,0,0,4,5),(119,0,0,13,9),(138,0,0,20,12),(145,0,0,21,11),(151,0,0,8,6),(164,0,0,0,0)]
        elif troll or ogre:
            torso=[(z,x,y-5*(105<z<134),a+(7 if 105<z<134 else 0),b+9*(105<z<134)) for z,x,y,a,b in torso]
        rings('body',[(z,x,y,a*(1 if guard else bulk),b*(1 if guard else bulk)) for z,x,y,a,b in pick(torso,[0,2,6,-1])],6 if far else 16,spine)
        low=145 if guard or cyclops else 133 if troll or ogre or stone else 139
        high=182 if guard or mino or bull else top
        hy=-7 if guard or cyclops else -16
        size=14 if guard else 17 if cyclops else 20 if troll or ogre else 16
        face=[(low+(high-low)*t,0,hy+y,size*a,size*b) for t,y,a,b in [(0,-4,0,0),(.09,-5,.64,.64),(.24,-6,.87,.94),(.37,-6,.93,1.04),(.46,-3,.96,.91),(.61,0,1,.97),(.77,1,.98,.91),(.93,2,.72,.7),(1,3,0,0)]]
        rings('face',pick(face,[0,2,5,-1]),6 if far else 16,neck)
        for m.s in [1,-1]:
            legrows=[(0,15,-5,0,0),(0,15,-5,9,13),(7,15,-5,9,13),(12,14,0,6,7),(24,14,3,7,8),(36,13,2,9,10),(46,12,0,7,8),(51,12,-3,9,9),(57,12,-2,8,9),(68,12,0,11,12),(80,11,0,12,12),(92,10,0,11,12),(100,9,0,0,0)]
            armrows=[(86,49,-21,0,0),(90,49,-21,7,7),(98,48,-19,9,10),(105,45,-15,7,8),(112,40,-7,8,9),(118,36,-1,9,10),(123,33,1,7,8),(131,29,2,9,10),(140,24,2,11,11),(146,19,2,11,12),(153,17,1,8,9),(156,16,1,0,0)]
            def width(z,arm):
                if guard:return .69 if (arm and z<108 or not arm and z<10) else .46 if arm and z>134 else .34
                if arm and z<109 and (stone or troll):return 1.65
                if stone:return 1.36 if (arm and z>134 or not arm and z<49) else 1.05
                return bulk
            for key,rows,weights,ids in [('leg',legrows,leg,[0,2,7,10,-1]),('arm',armrows,arm,[0,2,6,9,-1])]:
                rings(key,[(z,x,y,a*width(z,key=='arm'),b*width(z,key=='arm')) for z,x,y,a,b in pick(rows,ids)],4 if far else 8 if stone else 10,weights)
            if guard and not far:
                for x,y,z,t,u,h,b in [(12,1,10,12,0,50,leg),(45,-14,105,33,2,123,arm)]:
                    branch('arm',[(x+2,y,z,1.6),(t+2,u,h,1.8)],5,b)
                for i in range(4):branch('leg',[(12+i*2,-7,5,1.7),(12+i*2,-16,3,1.6),(12+i*2,-21,2,0)],5,'foot_l')
            if not far:
                branch('arm',[(45,-22,103,4),(41,-24,98,3.8),(43,-26,94,0)],6,'hand_l')
            if bull or mino:
                branch('ear',pick([(11,-12,170,5),(22,-10,170,5),(31,-9,173,4.4),(34,-8,180,3.3),(30,-7,top,0)],[0,2,4]),3 if far else 8,'head')
                if not far:
                    branch('arm',[(13,-12,166,4),(21,-12,166,5),(28,-10,160,0)],6,'head',.43)
                    for i in range(4):
                        branch('hair',[(i*4,1,175,6),(i*5,7,163,8),(i*5,12,145,7),(i*6,15,122+i*5,0)],6,neck)
            if (troll or ogre) and not far:
                branch('ear',[(11,-33,140,3.9),(13,-39,146,3.3),(11,-40,155,0)],7,'head')
                branch('arm',[(14,-12,155,6),(22,-14,160,5),(28,-9,164,0)],6,'head',.43)
            if not far and (bull or ogre or stone):
                rings('arm' if stone else 'extra',[(134,24,1,10,12),(138,24,1,16,17),(150,22,1,15,16),(158,20,1,9,10),(161,19,1,0,0)],9,arm)
                if ogre:
                    for j in range(3):branch('tip',[(22+j*5,-5,151,3),(24+j*8,-7,168-4*j,0)],6,arm)
            if not far and stone:
                for z,x,y,r,w in [(44,12,-6,9,leg),(99,49,-26,10,arm),(119,37,-9,9,arm)]:
                    rings('leg',[(z-r,x,y,0,0),(z-r*.65,x,y,r,r*.75),(z+r*.6,x,y,r,r*.84),(z+r,x,y,0,0)],6,w)
            if not far and troll:
                for j in range(4):branch('arm',[(42+j*5,-29,99,4),(42+j*5,-29,90,4),(42+j*5,-25,86,0)],6,'hand_l')
        m.s=1
        if guard:
            if not far:
                rings('leg',[(84,0,0,0,0),(88,0,0,14,9),(98,0,0,17,11),(102,0,0,6,6)],10,'pelvis')
            rings('extra',pick([(171,0,-6,16,16),(174,0,-6,17,17),(182,0,-6,13,13),(186,0,-6,0,0)],[0,2,3]),5 if far else 12,'head')
            branch('leaf',[(0,-9,183,4),(0,-5,191,4),(0,7,top,0)],3 if far else 7,'head')
        if not far and not guard and not stone:
            for j in range(12):
                t=j*pi/6
                branch('leaf' if bull or j==0 else 'bark',[(18*bulk*sin(t),-14*bulk*cos(t),102,4),(19*bulk*sin(t),-16*bulk*cos(t),91,6),(23*bulk*sin(t),-20*bulk*cos(t),74-9*(j==0),0)],5,'pelvis')
        if guard or bull:
            # Convex shield, front and back with planar UVs
            n=7 if far else 18
            ts=np.linspace(0,2*pi,n+1)
            rows=[(0,-38),(23,-32),(28,-30),(28,-26),(0,-20)]
            rows=pick(rows,[0,2,4])
            P=[[(48+r*sin(t),y,104+r*cos(t)) for t in ts] for r,y in rows]
            U=[[uv('crown',.5+.49*r*sin(t)/28,.5-.49*r*cos(t)/28) for t in ts] for r,y in rows]
            m.grid(P,U,on('hand_l'),(48,-29,104))
            if not far:branch('extra',[(48,-29,104,11),(48,-41,104,8),(48,-44,104,0)],10,'hand_l')
        hand='hand_r'
        n=3 if far else 7
        if guard:
            branch('bark',[(-47,-20,4,1.8),(-47,-20,174,2)],n,hand)
            branch('tip',[(-47,-20,164,2),(-47,-20,172,6),(-47,-20,194,0)],n,hand,.6)
        if bull:
            branch('bark',[(-37,-18,107,2),(-57,-20,93,2.4)],n,hand)
            branch('tip',[(-53,-20,95,4),(-64,-21,89,7),(-89,-22,69,0)],4 if far else 8,hand,.42)
            if not far:branch('extra',[(-62,-20,104,1),(-55,-20,94,3),(-49,-20,83,1)],6,hand)
        if mino:
            branch('bark',[(-39,-17,63,2.6),(-63,-24,171,2.9)],n,hand)
            for s in (-1,1):
                branch('tip',pick([(-60,-24,154,6),(-60+s*11,-24,154+s*3,9),(-60+s*20,-24,154+s*5,17),(-60+s*25,-24,154+s*6,21),(-60+s*27,-24,154+s*6,0)],[0,2,4]),4 if far else 8,hand,.24)
                if not far:
                    for j in [-1,1]:branch('tip',[(-60+s*22,-24,154+s*6+j*13,5),(-60+s*28,-24,154+s*6+j*24,0)],5,hand,.5)
        if ogre or cyclops:
            branch('bark',[(-42,-17,114,3),(-61,-24,78,3.6) if cyclops else (-67,-24,59,3.6)],n,hand)
            if cyclops:
                branch('extra',pick([(-87,-25,67,0),(-84,-25,68,11),(-76,-25,72,11),(-74,-25,73,8),(-55,-25,82,8),(-53,-25,83,11),(-45,-25,87,11),(-44,-25,88,0)],[0,1,6,7]),5 if far else 8,hand)
            else:
                branch('extra',[(-54,-21,87,5),(-62,-23,70,10),(-69,-25,56,11),(-72,-26,50,0)],n,hand)
                if not far:
                    for i in range(8):
                        t=i*pi/4
                        branch('tip',[(-65+7*cos(t),-24+7*sin(t),63,4),(-65+19*cos(t),-24+18*sin(t),63-6*cos(t),0)],6,hand)
        lo=min(p[2] for p in m.v);hi=max(p[2] for p in m.v)
        m.v=[(x*sx,y*sx,bounds[0]+(z-lo)*(bounds[1]-bounds[0])/(hi-lo)) for x,y,z in m.v]
        return m
    if kind>=10:
        dog,lion,elder,fish=[kind==i for i in range(10,14)]
        wing=lion or elder
        def back(p):return chain((0,0,p[1]),[(-73,'head'),(-54,'neck_01'),(-27,'spine_03'),(35,'pelvis')])
        def tail(p):return chain((0,0,p[1]),[(48,'pelvis'),(63,'tail_01'),(85,'tail_02'),(113,'tail_03')])
        def jaw(p):return blend('jaw','head',(p[1]+98)/20)
        def sheet(key,pts,w,mid=None):
            # Two independent windings, for fins and wing membranes
            center=np.mean(pts,axis=0) if mid is None else np.array(mid)
            n=len(pts)
            for s in [1,-1]:
                m.n+=1
                ids=[m.vert(p,w(p),'mem'+str(m.n)) for p in [center]+pts]
                for i in range(n):
                    a=i*2*pi/n;b=(i+1)*2*pi/n
                    m.tri([ids[0],ids[i+1],ids[(i+1)%n+1]][::s],[uv(key,.5,.5),uv(key,.5+.49*cos(a),.5+.49*sin(a)),uv(key,.5+.49*cos(b),.5+.49*sin(b))][::s],True)
        # Longitudinal body, uv runs from spine to belly
        rows=[(-90,102,0,0),(-75,96,19,18),(-57,87,27,26),(-42,79,31,34),(-25,78,32,34),(-8,77,29,30),(12,79,25,24),(31,80,23,21),(49,77,27,26),(62,77,23,23),(74,79,15,14),(78,80,0,0)]
        a=1.26 if fish else 1.06 if elder else .86 if dog else 1
        rows=pick(rows,[0,3,6,8,-1])
        n=6 if far else 16 if fish else 12
        ts=np.linspace(0,2*pi,n+1)
        P=[[(x*a*sin(t),y,z+r*a*cos(t)) for t in ts] for y,z,x,r in rows]
        m.grid(P,[[uv('body',(y+90)/168,abs(t-pi)/(-pi)+1) for t in ts] for y,z,x,r in rows],back,lambda p:(0,p[1],80))
        # Head and articulated lower jaw
        A=1.42 if fish else .91 if dog else 1
        rows=[(83,0,-80,0,0),(88,0,-84,15,15),(94,0,-88,21,19),(100,0,-89,23,22),(108,0,-84,24,24),(115,0,-82,22,22),(121,0,-76,16,15),(124,0,-73,0,0)]
        rings('face',[(z,0,y,x*A,r*A) for z,_,y,x,r in pick(rows,[0,2,5,-1])],6 if far else 20 if fish else 14,'head')
        path=[(0,-89,99,13),(0,-104,99,11),(0,-116,97,9),(0,-120,96,0)]
        if fish:path=[(0,-93,99,23),(0,-111,99,22),(0,-126,98,17),(0,-136,98,0)]
        if dog or fish or elder or lion:
            branch('arm',pick(path,[0,2,3]),3 if far else 12,'head',.60)
        if not far:
            branch('crown',[(0,-87,89,12*A),(0,-105,85,11*A),(0,-119 if fish else -113,83,7*A),(0,-128 if fish else -117,83,0)],10,jaw,.5)
            if not fish:
                branch('hair',[(0,-114,98,6),(0,-119,98,6),(0,-123,98,0)],7,'head',.65)
            else:
                branch('crown',[(0,-94,83,22),(0,-111,81,20),(0,-126,81,14),(0,-132,82,0)],14,jaw,.5)
        for m.s in [1,-1]:
            for front in (True,False):
                name='fl_' if front else 'hl_'
                def paw(p):return chain(p,[(9,name+'paw_l'),(19,name+'lower_l'),(39,name+'lower_l'),(51,name+'upper_l'),(75,name+'upper_l'),(94,'spine_03' if front else 'pelvis')])
                rows=[(0,20,-51,0,0),(0,20,-51,11,15),(7,20,-50,12,16),(13,19,-44,8,9),(24,18,-43,7,8),(37,18,-43,9,10),(46,18,-44,10,11),(54,18,-46,10,11),(65,18,-46,13,16),(77,17,-44,14,18),(88,16,-42,10,11),(94,14,-39,0,0)]
                if not front:rows=[(z,x,y+[102,102,102,102,108,111,106,98,95,95,95,95][i],r,b) for i,(z,x,y,r,b) in enumerate(rows)]
                rings('leg',[(z,x*a,y,r*a,b*a) for z,x,y,r,b in pick(rows,[0,2,6,9,-1])],3 if far else 12 if fish else 8,paw)
                if not far:
                    for j in [-1,0,1]:
                        y=-51 if front else 51
                        branch('tip' if elder else 'ear',[(a*(20+6*j),y-9*a,6,3.8),(a*(20+6*j),y-15*a,4,3.2),(a*(20+7*j),y-21*a,1,0)],5,name+'paw_l')
            if not far:
                for j in range(8 if fish else 3):
                    y=-102-j*(3.25 if fish else 5)
                    x=(18-j*.78) if fish else (9-j*.92)
                    branch('ear',[(x,y,96,1.9),(x,y-1,85 if j%2 else 82,0)],5,'head')
                if fish or elder:
                    for j in range(4):
                        p=[(20,-80,91+5*j),(47,-62,81+j*12),(29,-69,98+j*5)]
                        sheet('leaf',p,on('head'))
                        branch('leaf',[(*p[0],3),(*p[1],0)],5,'head')
            if not fish:
                branch('hair' if dog else 'ear',pick([(14,-73,110,8),(20,-71,118,6),(24,-64,125,4),(27,-54,130,0)],[0,2,3]),3 if far else 7,'head',.66)
            if wing:
                def membrane(p):return blend('wing_l_01' if m.s==1 else 'wing_r_01','wing_l_02' if m.s==1 else 'wing_r_02',(p[0]-53)/32)
                pts=[(13,-34,91),(48,-36,113),(78,-28,126),(108,-11,129),(144,6,116),(122,14,99),(118,35,70),(95,31,84),(76,39,69),(57,22,82),(31,28,69),(18,1,76)]
                sheet('leaf',pick(pts,[0,2,4,6,8,10]),membrane,(75,0,102))
                branch('hair',pick([(14,-34,90,6),(49,-36,113,5),(78,-28,126,4),(108,-11,129,3),(145,6,116,0)],[0,2,4]),3 if far else 7,membrane)
                if not far:
                    for i in [4,6,8,10]:
                        branch('hair',[(78,-28,126,3),(pts[i][0]*.78+18,5,109,2),(*pts[i],0)],5,membrane)
                    if elder:
                        for i in (1,2,3):
                            x,y,z=pts[i]
                            branch('ear',[(x,y,z,4),(x+8,y-5,131,0)],6,membrane)
            if not far and not fish:
                for j in range(6 if lion else 4):
                    branch('hair' if not dog else 'leaf',[(15,-79+6*j,108-j*3,8),(26,-69+6*j,104-j*4,9),(34,-54+6*j,96-j*6,0)],6,back)
        m.s=1
        path=[(0,53,80,13),(0,70,80,10),(0,87,72,8),(0,102,68,6),(0,116,71,5),(0,130,81,5),(0,139,92,0)]
        if fish:path=[(0,52,80,24),(0,71,80,20),(0,91,76,15),(0,112,72,12),(0,130,70,10),(0,151,73,6),(0,165,73,0)]
        branch('body',pick(path,[0,2,4,6]),4 if far else 14 if fish else 7,tail)
        if dog:
            branch('leaf',pick([(0,110,70,4),(0,124,77,11),(0,137,87,9),(0,144,106,0)],[0,2,3]),4 if far else 8,tail)
        if wing:
            branch('hair',[(0,124,76,5),(0,136,87,10),(0,143,96,0)],4 if far else 7,tail)
        if fish:
            for j in [-1,1]:
                sheet('leaf',[(0,127,70),(0,156,72+j*27),(0,183,72+j*36),(0,162,72+j*8),(0,160,72)],tail)
                if not far:branch('leaf',[(0,124,71,4),(0,156,72+j*27,3),(0,183,72+j*36,0)],7,tail)
        if dog or fish or elder:
            for j in range(3 if far else 10):
                y=-79+j*(32 if far else 15)
                z=114 if j==0 else 96 if y<0 else 89
                h=(154 if fish else 133 if dog else 128)-j*(9 if far else 3)
                branch('leaf' if not elder else 'hair',pick([(0,y,z,9),(0,y+6,min(h-1,z+12),9),(0,y+17,h,0)],[0,2]),4 if far else 8,back)
                if not far and fish:
                    sheet('leaf',[(0,y,z),(0,y+17,h),(0,y+27,z-4)],back)
        if lion and not far:
            for i in range(12):
                t=i*pi/6
                branch('hair',[(15*sin(t),-66,90+16*cos(t),9),(25*sin(t),-58,90+24*cos(t),12),(34*sin(t),-42,90+35*cos(t),0)],7,back)
        lo=min(p[2] for p in m.v);hi=max(p[2] for p in m.v)
        m.v=[(x,y,bounds[0]+(z-lo)*(bounds[1]-bounds[0])/(hi-lo)) for x,y,z in m.v]
        return m
    # Neck buried inside the head. Torso narrows over the lumbar spine.
    A=1.38 if tree else .86 if dry else 1
    body=[(85,0,-1,0,0),(90,0,-1,15,12),(99,0,-1,19,14),(109,0,-2,16,12),(119,0,-3,15,11),(128,0,-3,19,13),(139,0,-2,23,15),(146,0,0,23,13),(152,0,0,15,10),(155,0,0,9,8),(166,0,0,8,7),(169,0,0,0,0)]
    if tree:body=[(85,0,0,0,0),(92,0,0,16,12),(105,0,0,16,13),(114,0,0,15,11),(126,0,0,18,14),(136,0,-1,23,15),(146,0,0,24,16),(151,0,0,19,13),(157,0,0,0,0)]
    rings('body',[(z,x,y,a*A,b*A) for z,x,y,a,b in pick(body,[0,2,6,-1])],6 if far else 14,spine)
    head=[(151,0,-6,0,0),(154,0,-6,8,9),(161,0,-4,13,13),(169,0,-3,16,15),(177,0,-2,16.5,15),(184,0,-1,13,12),(188,0,0,8,8),(190,0,0,0,0)]
    if tree:head=[(126,0,-15,0,0),(132,0,-14,13,11),(143,0,-11,19,17),(154,0,-9,24,20),(164,0,-6,27,19),(172,0,-2,22,16),(177,0,0,0,0)]
    def neck(p):return chain(p,[(137 if tree else 152,'spine_05'),(151 if tree else 157,'neck_01'),(164,'head')])
    rings('face',pick(head,[0,2,4,-1]),6 if far else 16,neck)
    for m.s in [1,-1]:
        def leg(p):return chain(p,[(6,'foot_l'),(14,'calf_l'),(43,'calf_l'),(59,'thigh_l'),(87,'thigh_l'),(100,'pelvis')])
        def arm(p):return chain(p,[(102,'hand_l'),(111,'lowerarm_l'),(118,'lowerarm_l'),(128,'upperarm_l'),(145,'upperarm_l'),(160,'clavicle_l')])
        L=[(1,15,-5,0,0),(1,15,-5,8,11),(6,15,-5,8,11),(11,14,0,6,6),(22,15,5,5,6),(32,15,4,7,8),(45,13,0,7,7),(51,12,-3,8,9),(60,12,-2,10,11),(72,12,0,12,13),(86,10,0,12,13),(94,10,0,10,10),(101,9,0,0,0)]
        if dry:L=[(z,x,y if z<11 else y*.54,a*.79,b*(.94 if z<11 else .8)) for z,x,y,a,b in L]
        if tree:L=[(z,x+(1-z/101)*10,y,a*1.41,b*1.26) for z,x,y,a,b in L]
        rings('leg',pick(L,[0,2,7,9,12]),4 if far else 9,leg)
        R=[(89,49,-21,0,0),(92,49,-21,5,6),(99,48,-19,7,8),(106,45,-15,5,6),(114,40,-7,7,8),(121,35,0,7,7),(125,32,1,6,7),(136,26,2,8,9),(144,20,2,10,10),(151,17,1,8,8),(155,16,1,0,0)]
        if dry:R=[(z,x,y,a*.78,b*.81) for z,x,y,a,b in R]
        if tree:R=[(65,65,-21,0,0),(72,65,-21,11,11),(85,58,-20,13,14),(105,47,-15,10,12),(114,42,-7,12,12),(122,35,0,11,10),(126,33,1,9,10),(136,27,2,9,9),(144,20,2,12,12),(149,17,1,9,9),(153,15,1,0,0)]
        rings('arm',pick(R,[0,2,5,8,10]),4 if far else 9,arm)
        if not far and not tree:
            branch('arm',[(46,-18,103,2.4),(43,-22,98,2.3),(45,-25,95,0)],5,'hand_l')
        if tree:
            for j in ([-1,1] if not far else [1]):
                branch('bark',pick([(63+j*6,-21,81,6),(65+j*12,-23,68,5.6),(65+j*10,-26,57,4),(65+j*3,-30,52,0)],[0,2,3]),3 if far else 6,'hand_l')
            if not far:
                branch('bark',[(53,-23,92,6),(45,-30,85,5),(44,-33,76,3),(49,-33,71,0)],6,'hand_l')
                branch('bark',[(49,-12,99,7),(56,-12,118,4),(59,-12,133,0)],6,arm)
                branch('leaf',[(55,-12,115,1),(57,-14,126,4),(55,-13,134,0)],5,arm,.4)
                for j in [-1,0,1]:
                    branch('bark',[(24,0,25,7),(25+j*6,-6,10,6),(26+j*11,-17,5,4),(26+j*15,-25,1,0)],6,'foot_l')
        elif not far:
            branch('ear',[(11,-3,167,5),(18,-3,171,4),(29,-1,178,0)],7,'head',.43)
        if kind==0:
            branch('extra',pick([(9,0,181,5.6),(12,0,191,5),(20,1,198,4.4),(25,1,196,3.8),(28,-1,190,3),(27,-4,183,2.1),(22,-6,184,0)],[0,2,5,6]),3 if far else 8,'head')
            if not far:
                for j in range(4):
                    branch('hair',[(12-j*3,0,179,4),(12-j*4,-6,185,4),(11-j*3,-10,192-j,0)],5,'head')
                branch('hair',[(11,-8,165,4),(8,-12,156,5),(2,-13,142,0)],6,neck)
                branch('leg',[(19,1,87,4),(21,1,75,4),(25,0,68,0)],5,leg)
        if dry and not far:
            for j in range(5):
                t=j*.66
                a,b=cos(t),sin(t)
                branch('hair',[(a*9,b*8,182,6),(a*15,b*14,171,7),(a*17,b*16,151,7),(a*20,b*21,139,6),(a*24,b*23,128-12*b+4*cos(j*6),0)],6,'head',.72)
                branch('leaf',[(a*7,b*8,179,4),(a*13,b*11,186,6),(a*21,b*13,188+5*sin(j),0)],5,'head',.52)
    m.s=1

    if kind==0:
        if not far:
            branch('hair',[(0,-10,161,9),(0,-13,153,8),(0,-14,140,0)],8,neck,.58)
            branch('leg',[(0,8,98,4),(0,17,93,6),(0,19,84,0)],7,'pelvis')
        branch('bark',[(-37,-17,105,2),(-57,-20,94,2)],3 if far else 7,'hand_r')
        if not far:branch('extra',[(-58,-20,103,0),(-54,-20,95,2),(-49,-20,87,0)],6,'hand_r')
        branch('tip',[(-52,-20,97,3),(-62,-21,92,6),(-79,-22,82,0)],4 if far else 6,'hand_r',.34)
    if dry:
        if far:
            rings('hair',[(117,0,20,0,0),(142,0,15,23,11),(175,0,9,17,12),(191,0,3,0,0)],5,'head')
        for j in range(6 if far else 14):
            t=2*pi*j/(6 if far else 14)
            a,b=sin(t),-cos(t)
            path=[(a*11,b*9-2,115,3),(a*17,b*14-2,102,7),(a*20,b*16-1,91,7),(a*26,b*19,76+4*sin(5*t),0)]
            branch('leaf',pick(path,[0,2,3]),3 if far else 6,'pelvis',.78)
        path=[(42,-19,3,0),(43,-19,10,2.4),(47,-19,98,3),(49,-19,139,3.8),(55,-19,151,4),(48,-19,175,4),(56,-19,188,4.6),(68,-19,180,4),(63,-19,171,3.6),(57,-19,175,0)]
        branch('extra',pick(path,[0,2,3,5,6,7,9]),3 if far else 7,'hand_l')
        if not far:
            for j in range(4):
                branch('leaf',[(0,-12,136,3),(7*(j-1.5),-14,142,5),(12*(j-1.5),-7,150,0)],5,'spine_05',.41)
    if tree:
        for i in [-2,-1,1,2]:
            a=abs(i);s=i/a
            x=s*(27 if a==1 else 58);z=183 if a==1 else 158
            y=-3 if a==1 else 9
            branch('bark',pick([(s*9,0,143,12),(s*20,0,150,11),(x*.83,y, z-9,8),(x,y,z,6)],[0,2,3]),3 if far else 8,'head')
            crown=[(z-6,x,y,0,0),(z-4,x,y,21,19),(z+3,x,y,26,21),(z+13,x,y,18,16),(z+18,x,y,0,0)]
            rings('crown',pick(crown,[0,2,4]),5 if far else 10,'head')
            if not far:
                for j in [-1,1]:
                    rings('crown',[(z-6,x+j*13,y-10,0,0),(z,x+j*13,y-10,13,12),(z+8,x+j*13,y-10,10,10),(z+11,x+j*13,y-10,0,0)],7,'head')
        if not far:
            for j in [-1,1]:
                branch('bark',[(j*19,-15,157,6),(j*16,-19,146,6),(j*8,-23,127,0)],6,neck)
                branch('bark',[(j*24,3,137,6),(j*34,1,146,4),(j*42,0,154,0)],6,spine)
                for k in range(3):
                    branch('leaf',[(j*25,1,135+k*3,2),(j*32,-1,137+k*4,4),(j*38,0,137+k*6,0)],5,spine,.45)
    lo=min(p[2] for p in m.v);hi=max(p[2] for p in m.v)
    scale=[1,.96,1.52][kind]
    m.v=[(x*scale,y*scale,bounds[0]+(z-lo)*(bounds[1]-bounds[0])/(hi-lo)) for x,y,z in m.v]
    return m

def make(M, name, arm, mat):
    me = bpy.data.meshes.new(name); used = sorted({i for f in M.f for i in f}); ix = {o: n for n, o in enumerate(used)}; me.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f in M.f]); lay = me.uv_layers.new(name="UVMap").data
    for p, u, fl in zip(me.polygons, M.uv, M.flat):
        p.use_smooth = not fl
        for l, q in zip(p.loop_indices, u): lay[l].uv = q
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); G = {}
    for i in used:
        s = sum(M.w[i].values())
        for b, w in M.w[i].items():
            assert b in arm.data.bones, b
            G[b] = G.get(b) or ob.vertex_groups.new(name=b); G[b].add([ix[i]], w / s, "REPLACE")
    ob.parent = arm; ob.modifiers.new("Armature", "ARMATURE").object = arm; return ob
def main():
    subprocess.run(["python", "-B", __file__, NAME], check=True, cwd=HERE, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=REF); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    global bounds
    z=[(o.matrix_world@v.co).z*100 for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices]
    bounds=min(z),max(z)
    for o in [o for o in bpy.data.objects if o is not arm]: bpy.data.objects.remove(o)
    for c in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for x in list(c): c.remove(x)
    arm.name = "root"; arm.scale = (1, 1, 1); bpy.context.scene.unit_settings.scale_length = .01
    mat = bpy.data.materials.new("M_"+NAME); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, NAME+".png")); e.image = bpy.data.images.load(os.path.join(HERE, NAME+"_glow.png")); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(e.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .5
    obs = []
    for piece, fn in [(NAME,model)]:
        for lod in (0, 2):
            ob = make(fn(lod), f"{piece}_hq" + ("_lod2" if lod else ""), arm, mat); obs.append(ob); n = len(ob.data.polygons); mx = limits[lod // 2]; W = [[g.weight for g in v.groups] for v in ob.data.vertices]; z = [v.co.z for v in ob.data.vertices]
            print("CHECK", ob.name, n, "/", mx, "ok" if n <= mx else "TOO MANY", "| weights", "ok" if all(0 < len(w) <= 4 and abs(sum(w) - 1) < 1e-3 for w in W) else "BAD", "| z %.1f..%.1f" % (min(z), max(z)))
    if any(len(o.data.polygons)>lim for o,lim in zip(obs,limits)):raise ValueError("budget")
    for ob in obs:
        bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, ob.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "ARMATURE"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    for ob in obs: ob.hide_render = ob.hide_viewport = ob.name.endswith("_lod2")
    for i in bpy.data.images: i.filepath = "//" + os.path.basename(i.filepath)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, NAME+".blend"), compress=True); print("SAVED")


def setup(name):
    global NAME,HERE,kind,REF,limits
    NAME=name
    HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),NAME)
    kind=["faun","dryad","treant","labyrinth_guard","bull_fighter","minotaur","rock_troll","stone_golem","mountain_ogre","cyclops","nemean_hound","chimera","elder_chimera","cetus"].index(NAME)
    limits={12:(4000,400),13:(6000,600)}.get(kind,(2500,250))
    src="chimera" if kind==12 else NAME
    REF=os.path.abspath(os.path.join(HERE,'../../../game/characters/mobs',src,src+'_LOD0.fbx'))
if __name__=='__main__':
    setup(sys.argv[-1])
    paint() if kind<3 else bestiary_paint()
def build(name):
    global bpy
    import bpy
    from mathutils import Vector as V
    setup(name)
    main()
    s=bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 6; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.08, .73, .22, 1) ; s.render.film_transparent = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .86
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; cam.data.ortho_scale = (bounds[1]-bounds[0])*1.15; L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); L.data.energy = 1.1; L.data.angle = .3; s.collection.objects.link(L)
    s.render.resolution_x, s.render.resolution_y = 540, 690; out = []
    for az, el, mode in ((0, 0, ""), (-90 if NAME=="dryad" else 90, 0, ""), (180, 0, ""), (-38, 17, "")):
        for o in s.objects:
            if o.type == "MESH": o.hide_render = o.name.endswith("_lod2") != (mode == "lod2") 
        q, e = math.radians(az), math.radians(el); d = V((math.sin(q)*math.cos(e), -math.cos(q)*math.cos(e), math.sin(e))); cam.location = V((0, -3, sum(bounds)/2)) + d*1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); k, f = math.radians(az - 30), math.radians(50); L.rotation_euler = (-V((math.sin(k)*math.cos(f), -math.cos(k)*math.cos(f), math.sin(f)))).to_track_quat("-Z", "Y").to_euler()
        if kind>=3:
            pts=[v.co for ob in s.objects if ob.type=='MESH' and not ob.hide_render for v in ob.data.vertices]
            rot=cam.rotation_euler.to_matrix()
            view=np.array([tuple(rot.transposed()@pt) for pt in pts])
            cam.location=rot@V((view.min(0)+view.max(0))/2)+d*1000
            cam.data.ortho_scale=max(np.ptp(view[:,0])*690/540,np.ptp(view[:,1]))*1.12
        p = os.path.join(HERE, "sheet.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; A = np.array(im.pixels[:]).reshape(690, 540, 4); bpy.data.images.remove(im); al = A[..., 3:]; out.append(np.concatenate([A[..., :3]*al + np.array([48,63,76])/255*(1 - al), np.ones_like(al)], 2))
    S = np.concatenate(out,1); im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels = S.astype(np.float32).ravel(); im.filepath_raw = os.path.join(HERE, "sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET")
