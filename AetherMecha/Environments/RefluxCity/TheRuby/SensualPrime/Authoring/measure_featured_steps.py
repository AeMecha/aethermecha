"""Measure planted shoes and simultaneous partner reach on the finished skeletal tracks."""
import gzip
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from featured_steps import CAST,PartnerPhrase

source=Path(__file__).resolve().parents[1]/'Source'
directory=source/'HouseMotion'
rigs=json.loads((source/'partner_rigs.json').read_text())
groups=json.loads((source/'couples.json').read_text())
takes=json.loads((directory/'featured.json').read_text())
rows={}
profiles={}
for actor,style,rig,role in CAST:
    d=next(d for pair in groups for d in pair if d['actor']==actor)
    phrase=PartnerPhrase(style,role)
    clip=takes[actor]['clip']
    tracks=json.load(gzip.open(directory/(clip+'.json.gz'),'rt'))['tracks']
    bones=rigs[rig]['bones']
    forward=1 if rig=='House' else -1
    pos={};rot={}
    for n,(p,_,_) in bones.items():
        data=np.broadcast_to(tracks[n],(209,10))
        q=R.from_quat(data[:,3:7])
        rot[n]=rot[p]*q if p in rot else q
        pos[n]=pos[p]+rot[p].apply(data[:,:3]*bones[p][2][7:10]) if p in pos else data[:,:3]
    pelvis=pos['Bip01-Pelvis' if rig=='House' else 'J_Bip_C_Hips']*d['scale']
    err=0.;edges=0
    for side in 'LR':
        foot='Bip01-'+side+'-Foot' if rig=='House' else 'J_Bip_'+side+'_Foot'
        toe='Bip01-'+side+'-Toe0' if rig=='House' else 'J_Bip_'+side+'_ToeBase'
        mask=phrase.plants[side]
        for where in np.split(np.flatnonzero(mask),np.where(np.diff(np.flatnonzero(mask))!=1)[0]+1):
            if len(where)<3:continue
            for n in [foot,toe]:
                err=max(err,np.linalg.norm(pos[n][where]-pos[n][where[0]],axis=1).max()*d['scale'])
            edges+=1
    parts=[n for n in bones if any(k in n for k in ('Foot','Hand','Finger','Thumb','Index','Middle','Ring','Little','Toe','Head','LowerArm','Forearm','LowerLeg','Calf'))]
    profiles[actor]=np.max([pos[n][:,1]*forward*d['scale'] for n in parts],axis=0)
    rows[actor]={'clip':clip,'plant_intervals':edges,'max_planted_shoe_drift_cm':round(float(err),3),
                 'hip_travel_cm':np.ptp(pelvis,axis=0).round(2).tolist()}
    assert err<.65,(actor,err)
for pair in groups:
    a,b=pair
    if a['actor'] not in rows:continue
    ga,gb=takes[a['actor']],takes[b['actor']]
    gap=np.hypot(ga['x']-gb['x'],ga['y']-gb['y'])-profiles[a['actor']]-profiles[b['actor']]
    gap-=2 # allowance beyond the measured knuckles and other extremities
    assert gap.min()>6,(a['actor'],gap.min())
    for d in pair:rows[d['actor']]['simultaneous_front_clearance_cm']=round(float(gap.min()),2)
(directory/'featured_motion_check.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
