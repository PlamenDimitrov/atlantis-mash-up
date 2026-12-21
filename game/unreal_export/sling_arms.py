"""Slingshot arm pose (plain python + numpy) for AN_Sling_Idle / _Walk / _Run; needs pose2 (the helper part of rifle_arms.py), full.json, base.json."""
from pose2 import *
def n(v): v=np.array(v,float); return v/np.linalg.norm(v)
# left fist: holds the upright fork, fingers forward, thumb up
f=n((0,1,0)); palm=n((-1,0,0)); Rl=np.column_stack([f,-palm,np.cross(f,-palm)])
# right fist: draws the pouch, palm towards him, thumb up
g=n((0.9,0.4,0)); palm=n((0.4,-0.9,0)); Rr=np.column_stack([-g,palm,np.cross(-g,palm)])
ql,el,bl,_=solve("sling","l",np.array([12.,49.,123.]),np.array([30.,20.,108.]),Rl)
qr,er,br,_=solve("sling","r",np.array([-18.,44.,125.]),np.array([-34.,18.,108.]),Rr)
print("err",round(el,2),round(er,2),"wrist bend",round(bl),round(br))
Q={k:v.tolist() for k,v in {**ql,**qr}.items()}
# Then write Q into the eight arm tracks of AN_Sling_Idle/_Walk/_Run (controller.set_bone_track_keys) and refit the
# slingshot: HOLD_LEFT / HOLD_RIGHT in build_rifle_weapon_g0.py are worked out from the engine's hand rotations.
print(Q)
