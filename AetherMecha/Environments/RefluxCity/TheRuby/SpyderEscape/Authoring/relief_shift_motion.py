"""Bake individual performances against the curves actually used by the new cast."""
import gzip,json
import numpy as np
from relief_vroid_motion import D,make
from relief_crowd_roles import roles
for i in roles:make('Shift',i,'NightShift')
make('Lane',9,'Sample3')
# Patch the running feet over the departure only. Her held arm, fingers and later acting are independent.
def read(n):
 with gzip.open(D/(n+'.json.gz'),'rt') as f:return json.load(f)['tracks']
new=read('VR_Lane9');old=read('VR_Resident9');overlay={}
for n in new:
 if n not in old or not (n.endswith(('UpperLeg','LowerLeg','Foot','Hips'))):continue
 base=np.broadcast_to(old[n],(721,10)).copy();values=np.broadcast_to(new[n],(721,10))
 base[157:217]=values[157:217]
 # The two takes have accumulated slightly different stride phases. Ease back on matching rotations.
 for f in range(217,245):
  k=(f-217)/28;k=k*k*(3-2*k);v=values[f].copy();r=base[f].copy()
  v[3:7]*=1 if np.dot(v[3:7],r[3:7])>=0 else -1
  base[f]=(1-k)*v+k*r;base[f,3:7]/=np.linalg.norm(base[f,3:7])
 overlay[n]=base.tolist()
with gzip.open(D/'VR_DepartureFeet.json.gz','wt',compresslevel=3) as out:json.dump(overlay,out,separators=(',',':'))
print('SHIFT READY')
