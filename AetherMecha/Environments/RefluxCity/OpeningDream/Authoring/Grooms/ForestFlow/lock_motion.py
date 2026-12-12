"""Carry wind down the existing lock chains and sample the actual return glance."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

here=Path(__file__).resolve().parent
opening=here.parents[2]
src=opening/'Source'
rig=json.loads((opening.parents[1]/'Nightwood/Source/cast_motion.json').read_text())['target']
tracks=json.load(gzip.open(src/'Lhaeira_surface_glimpse.json.gz','rt'))
route=np.array(json.loads((src/'Lhaeira_surface_route.json').read_text()))
count=len(route);t=np.arange(count)/24
def bone_rotation(n):
    parent,rest,_=rig[n]
    local=R.from_quat(np.array(tracks[n])[:,3:] if n in tracks else rest[3:])
    return bone_rotation(parent)*local if parent in rig else R.from_euler('z',route[:,3:4],degrees=True)*local
head=bone_rotation('J_Bip_C_Head')*R.from_quat(rig['J_Bip_C_Head'][2][3:]).inv()
forward=head.apply([0,1,0])
yaw=gaussian_filter1d(np.unwrap(np.arctan2(forward[:,1],forward[:,0])),1.6,mode='nearest')
yaw-=yaw[0]
np.savetxt(src/'Grooms/Lhaeira_GlanceYaw.txt',yaw,fmt='%.9f')
hair={}
for name,keys in tracks.items():
    if not name.startswith(('LH_Lock_','LH_Mantle_')):continue
    rows=np.array(keys)
    orig=R.from_quat(rows[:,3:])
    mean=orig.mean()
    # Keep the authored silhouette but let only the slow component of its
    # original movement through. Blend in a ripple with staggered chain timing.
    calm=mean*R.from_rotvec(.32*gaussian_filter1d((mean.inv()*orig).as_rotvec(),4.5,axis=0,mode='nearest'))
    depth=int(name[-1]); front='Front' in name
    phase=.14*('Left' in name or 'FrontL' in name or 'Mantle_L' in name)-.16*depth
    swell=np.sin(t*1.30+phase+.48)+.26*np.sin(t*2.07+phase-.3)
    local_lag=np.interp(t-.20,t,yaw)-yaw
    # Each link contributes part of the elastic lag at the end of the chain.
    twist=np.clip(np.degrees(local_lag)*.15,-3.2,3.2)
    drift=R.from_euler('xyz',np.column_stack([.48*swell,(.68+.10*depth)*swell,twist+.4*swell])*(.48 if front else 1.),degrees=True)
    ref=R.from_quat(rig[name][2][3:])
    q=(calm*ref.inv()*drift*ref).as_quat()
    hair[name]=np.c_[rows[:,:3],q].round(8).tolist()
with gzip.open(src/'Grooms/Lhaeira_ForestLockMotion.json.gz','wt') as stream:json.dump(hair,stream,separators=(',',':'))
print(len(hair),'lock tracks; head turn in degrees',np.round(np.degrees(yaw[::16]),1))
