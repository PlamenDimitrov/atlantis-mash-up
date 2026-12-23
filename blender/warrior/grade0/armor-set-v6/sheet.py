import sys
from PIL import Image
a=sys.argv; mode,tag,out=a[1:4]; bg=(70,230,40)
def L(n):
    i=Image.open(f'renders/{tag}_{n}.png').convert('RGBA'); b=Image.new('RGBA',i.size,bg+(255,)); b.alpha_composite(i); return b.convert('RGB')
if mode=='ref':
    R=Image.open('../../game/inspiring images/warrior-leater.jpg').convert('RGB'); k=850/2.1*1.975/577   # ortho 2.1 m on the long side
    ims=[]
    for n,cx in (('front',250),('side',676),('back',1092)):
        w,h=350/k,850/k; cy=705-.99*577/1.975; r=R.crop((int(cx-w),int(cy-h/2),int(cx+w),int(cy+h/2))).resize((700,850),3)
        ims+=[r.crop((60,0,640,850)),L(n).crop((60,0,640,850))]
    ims.append(L('34').crop((60,0,640,850)))
else: ims=[L(n) for n in a[4:]]
c=int(4 if len(ims)>5 else len(ims)); rows=(len(ims)+c-1)//c; w,h=ims[0].size; o=Image.new('RGB',(w*c,h*rows),bg)
for i,m in enumerate(ims): o.paste(m,(i%c*w,i//c*h))
s=min(1,2000/o.size[0]); o.resize((int(o.size[0]*s),int(o.size[1]*s)),3).save(out)
