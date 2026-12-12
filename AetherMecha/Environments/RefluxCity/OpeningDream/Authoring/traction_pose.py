"""Solve the local operator's left leg against the tread, holding the heel pivot in cab space."""
import json,gzip
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from traction import PIVOT,lift
s=Path(__file__).resolve().parents[1]/'Source'
pose=json.loads((s/'Platform_miner_pose.json').read_text())
with gzip.open(s/'PlatformWait_Operator.json.gz','rt') as stream:original=json.load(stream)
leg=['Bip01-L-'+j for j in ('Thigh','Calf','Foot','Toe0')]
out={n:[] for n in leg[:3]}
def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
    return R.from_quat(np.r_[np.cross(a,b),1.+np.dot(a,b)])
pivot=np.array([-PIVOT[1],PIVOT[0]+102.,PIVOT[2]-77.])
for i in range(193):
    def joint(n):
        p,rest=pose[n][:2];record=original[n][i];v,q=np.array(record[:3]),R.from_quat(record[3:])
        if p not in pose:return v,q
        loc,turn=joint(p)
        return loc+turn.apply(v*np.array(pose[p][4])),turn*q
    (a,qa),(b,qb),(c,qc),(toe,qt)=map(joint,leg)
    move=R.from_euler('x',lift(48+i/24),degrees=True)
    goal=pivot+move.apply(c-pivot)
    axis=goal-a;length=np.linalg.norm(axis);axis/=length
    plane=b-a-axis*(axis@(b-a));plane/=np.linalg.norm(plane)
    thigh=np.linalg.norm(b-a);shin=np.linalg.norm(c-b);along=(thigh**2+length**2-shin**2)/(2*length)
    knee=a+along*axis+np.sqrt(max(0.,thigh**2-along**2))*plane
    new=[align(b-a,knee-a)*qa,align(c-b,goal-knee)*qb,move*qc]
    parents=[joint(pose[leg[0]][0])[1],*new[:2]]
    for n,parent,now in zip(leg,parents,new):
        out[n].append([*original[n][i][:3],*(parent.inv()*now).as_quat()])
    # The toe and the tread travel on the same circular arc.
    assert np.linalg.norm(goal+move.apply(toe-c)-(pivot+move.apply(toe-pivot)))<.001
with gzip.open(s/'KG_TractionLeg.json.gz','wt') as f:json.dump(out,f,separators=(',',':'))
