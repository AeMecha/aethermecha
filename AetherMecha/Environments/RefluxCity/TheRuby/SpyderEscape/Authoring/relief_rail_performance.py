"""Layer an asymmetric brace, hip roll and slipping hand over the original contact."""
import math,gzip,json
from relief_elbow import read,turn,ease,R,D
sk,file,d,tracks=read('ShiftWatch','Watch1')
def span(f,a,b,c,e):return ease(a,b,f)*(1-ease(c,e,f))
names={'J_Bip_C_Hips':(2,9,8),'J_Bip_C_Spine':(-7,5,-8),'J_Bip_C_Chest':(-10,4,-12),'J_Bip_C_Neck':(4,-6,7),'J_Bip_L_UpperArm':(-19,-7,11),'J_Bip_L_LowerArm':(15,6,-5),'J_Bip_R_UpperArm':(8,9,-16),'J_Bip_R_LowerArm':(-8,4,18),'J_Bip_L_Hand':(-14,0,4),'J_Bip_R_UpperLeg':(13,-5,0),'J_Bip_L_UpperLeg':(-7,8,2),'J_Bip_R_LowerLeg':(-11,0,1)}
for f in range(558,636):
 lead=span(f,558,571,573,584);hit=span(f,571,577,581,596);brace=span(f,577,587,594,611);pull=span(f,593,603,612,635)
 for n,angles in names.items():
  if any(k in n for k in ('Arm','Hand')):k=.22*lead+.33*hit+brace-.63*pull
  elif 'Leg' in n:k=hit-.55*brace+.19*pull
  else:k=-.3*lead+hit+.34*brace-.59*pull
  turn(sk,tracks,f,n,R.from_euler('xyz',[v*k for v in angles],degrees=True))
with gzip.open(D/'RailContactOverlay.json.gz','wt',compresslevel=3) as o:json.dump({n:tracks[n].round(7).tolist() for n in names},o,separators=(',',':'))
