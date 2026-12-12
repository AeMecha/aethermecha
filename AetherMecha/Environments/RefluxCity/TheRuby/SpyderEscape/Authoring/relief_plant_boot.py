"""Settle the civilian's trailing boot onto the shelter floor before the reverse angle."""
import numpy as np
import json
from relief_elbow import read,pose
from relief_vroid_motion import toward
s,_,_,tr=read('Sample3','Resident9')
p,rot=pose(s,tr,720);upper,knee,ankle=['J_Bip_R_'+part for part in ('UpperLeg','LowerLeg','Foot')]
a,b,c=[p[n] for n in (upper,knee,ankle)]
dest=c.copy();dest[1]+=23.;dest[2]=p['J_Bip_L_Foot'][2]-.16
l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b);axis=dest-a;d=np.linalg.norm(axis);axis/=d
pole=(b-a)-axis*np.dot(axis,b-a);pole/=np.linalg.norm(pole)
along=(d*d+l1*l1-l2*l2)/(2*d)
joint=a+along*axis+np.sqrt(l1*l1-along*along)*pole
q0=toward(b-a,joint-a)*rot[upper];d0=q0*rot[upper].inv();q1=toward(d0.apply(c-b),dest-joint)*d0*rot[knee]
settled={upper:(rot[s[upper][0]].inv()*q0).as_quat(),knee:(q0.inv()*q1).as_quat(),ankle:(q1.inv()*rot[ankle]).as_quat()}
for n,q in settled.items():tr[n][720,3:7]=q
after,_=pose(s,tr,720);assert np.linalg.norm(after[ankle]-dest)<.08
from relief_vroid_motion import D
(D/'RefugePlantedBoot.json').write_text(json.dumps({k:q.tolist() for k,q in settled.items()}));print('PLANTED',c,dest)
