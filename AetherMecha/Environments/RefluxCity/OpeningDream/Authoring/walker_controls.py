"""Keep the seated operator's grip planted as the upper body moves and the thumb presses the latch."""
from pathlib import Path
import gzip,json
import numpy as np
from scipy.spatial.transform import Rotation
from walker_motion import ease
from walker_cues import press
source=Path(__file__).resolve().parents[1]/'Source'
parents={n:p[0] for n,p in json.loads((source/'Platform_miner_pose.json').read_text()).items()}
with gzip.open(source/'PlatformWait_Operator.json.gz','rt') as f:idle=json.load(f)
def unit(v):return v/np.linalg.norm(v)
def align(a,b):
    a,b=unit(a),unit(b)
    return Rotation.from_quat(np.r_[np.cross(a,b),1.+a@b])
def sampled_rotation(n,index):
    q=Rotation.from_quat(idle[n][index][3:]);par=parents[n]
    return sampled_rotation(par,index)*q if par in idle else q
reference=766%192
result={n:[] for n in idle}
for frame in range(648,985):
    t=frame/24.;i=frame%192
    rotations={n:Rotation.from_quat(rows[reference if 'Finger' in n else i][3:]) for n,rows in idle.items()}
    cache={}
    def joint(n):
        if n not in cache:
            pos=np.array(idle[n][i][:3]);q=rotations[n];par=parents[n]
            if par in rotations:
                pp,pq=joint(par);pos=pp+pq.apply(pos);q=pq*q
            cache[n]=(pos,q)
        return cache[n]
    def set_world(n,q):
        rotations[n]=joint(parents[n])[1].inv()*q;cache.clear()
    def offset(n,pitch,yaw):
        set_world(n,Rotation.from_euler('xyz',(pitch,0,yaw),degrees=True)*joint(n)[1])
    glance=ease(t,29.25,30.43)*(1.-ease(t,31.88,32.91))
    offset('Bip01-Neck',-3.*glance,3.*glance)
    offset('Bip01-Head',-8.3*glance,7.4*glance)
    for side,sign in [('R',-1.),('L',1.)]:
        upper,fore,hand=['Bip01-'+side+'-'+part for part in ('UpperArm','Forearm','Hand')]
        shoulder,uq=joint(upper);elbow,eq=joint(fore);wrist,_=joint(hand)
        goal=np.array((sign*29.,28.,105.))
        axis=unit(goal-shoulder);reach=np.linalg.norm(goal-shoulder)
        a=np.linalg.norm(elbow-shoulder);b=np.linalg.norm(wrist-elbow)
        assert abs(a-b)<reach<a+b
        run=(a*a-b*b+reach*reach)/(2.*reach)
        bend=elbow-shoulder
        new_elbow=shoulder+axis*run+unit(bend-axis*(bend@axis))*np.sqrt(a*a-run*run)
        set_world(upper,align(elbow-shoulder,new_elbow-shoulder)*uq)
        elbow,eq=joint(fore);wrist,_=joint(hand)
        set_world(fore,align(wrist-elbow,goal-elbow)*eq)
        set_world(hand,sampled_rotation(hand,reference))
    for n in ('Bip01-R-Finger0','Bip01-R-Finger01'):
        offset(n,-11.*press(t),0.)
    for n,rows in idle.items():result[n].append([*rows[i][:3],*rotations[n].as_quat()])
with gzip.open(source/'Walker/SeatedControls.json.gz','wt') as f:json.dump(result,f,separators=(',',':'))
