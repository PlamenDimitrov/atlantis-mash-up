B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; t=$1
"$B" -b --python build.py 2>&1 | grep -E "COUNT|BUILD|PAINT|Error|error|line [0-9]" 
r(){ "$B" -b mage-head.blend --python render.py -- "$@" 2>&1 | grep -E "Error|line [0-9]"; }
r $t front,side,back,q34,q34b,top & r ${t}n front,cfront,cside,c34,c34b nohelm & r ${t}c cfront,cside,c34 & r ${t}L front,side,back,top lod2 & r ${t}b bodyf,bodys,bodyb,body body & r ${t}r body,bodyb,bodys run body & r ${t}h front,side,back,q34,q34b,cfront,c34 holes & r ${t}hr q34,q34b,side holes run & "$B" -b --python verify.py 2>&1 | grep -E 'CHECK|Error|line [0-9]' & wait
python -c "
import glob,numpy as n
from PIL import Image
for f in sorted(glob.glob('renders/${t}h*_*.png')): a=n.asarray(Image.open(f).convert('RGBA')).astype(int); print('HOLES',f[8:],int(((a[...,0]>200)&(a[...,1]<90)&(a[...,2]>200)&(a[...,3]>200)).sum()))"
python sheet.py renders/${t}_A.png REF_front ${t}_front REF_side ${t}_side ${t}_back ${t}_q34 ${t}_q34b ${t}n_front &
python sheet.py renders/${t}_B.png REF_cfront ${t}n_cfront REF_cside ${t}n_cside ${t}n_c34 ${t}c_cfront ${t}c_c34 ${t}c_cside &
python sheet.py renders/${t}_C.png ${t}b_bodyf ${t}b_bodys ${t}b_bodyb ${t}b_body ${t}r_body ${t}r_bodyb ${t}r_bodys & python sheet.py renders/${t}_D.png REF_front ${t}L_front ${t}L_side ${t}L_back ${t}_top ${t}L_top ${t}n_c34b & wait
