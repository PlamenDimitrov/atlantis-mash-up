import sys
from PIL import Image
o,*n=sys.argv[1:]; G=(80,221,128); R0=Image.open('../../../game/inspiring images/mage/mage face.jpeg').convert('RGB'); R=Image.new('RGB',(1500,900),G); R.paste(R0,(50,20)); T=756
def cr(cx,cy,h): return R.crop((cx-h+50,cy-h+20,cx+h+50,cy+h+20)).resize((T,T),3)
REF=dict(REF_front=(351,375,378),REF_side=(1000,375,378),REF_cfront=(351,322,186),REF_cside=(914,322,186))
def L(x):
    if x in REF: return cr(*REF[x])
    i=Image.open(f'renders/{x}.png').convert('RGBA').resize((T,T),0 if x.endswith('top') else 3); b=Image.new('RGBA',i.size,G+(255,)); b.alpha_composite(i); return b.convert('RGB')
ims=[L(x) for x in n]; c=min(4,len(ims)); r=-(-len(ims)//c); s=Image.new('RGB',(c*T,r*T),G)
for i,m in enumerate(ims): s.paste(m,(i%c*T,i//c*T))
k=2000/s.size[0]; s.resize((2000,int(s.size[1]*k)),3).save(o)
