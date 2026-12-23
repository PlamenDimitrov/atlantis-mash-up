import sys,glob,os
import numpy as np
from PIL import Image,ImageFilter
t=sys.argv[1]
for k in ('H','HW'):
    for n in('front','side','back','34','34b','game'):
        a=np.array(Image.open(f'renders/{t}{k}_{n}.png').convert('RGBA')).astype(int); m=(a[...,0]>200)&(a[...,2]>200)&(a[...,1]<120)&(a[...,3]>200); ys,xs=np.nonzero(m); print('HOLES',k,n,m.sum(),(xs.min(),ys.min(),xs.max(),ys.max()) if m.sum() else '')
px=850/2.1; r=int(.03*px)
for n in('front','side','back','34'):
    A=[Image.open(f'renders/{t}{s}_{n}.png').getchannel('A').point(lambda v:255*(v>128)) for s in('','L')]
    g=[np.array(i.filter(ImageFilter.MaxFilter(2*r+1)))>0 for i in A]; b=[np.array(i)>0 for i in A]
    print('OUTLINE',n,'LOD2 beyond 3 cm:',round(100*(b[1]&~g[0]).sum()/b[0].sum(),2),'%  LOD0 not covered:',round(100*(b[0]&~g[1]).sum()/b[0].sum(),2),'%')
