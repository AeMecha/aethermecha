"""Jay notices the dark transfer, follows its signal and lowers his gaze."""
from pathlib import Path
import json,gzip,struct
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import PchipInterpolator
dest=Path(__file__).resolve().parents[1]/'Source'
city=dest.parents[1]
ref=json.loads((city/'DreamsTunnel/Source/joints.json').read_text())['ref']
N=721;t=np.arange(N)/24
def unit(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def tile(v):return np.tile(v,(N,1))
# Use the same FK and two-link fitting code as Jay's existing Ruby performance.
shared=(city/'TheRuby/AlOffice/Authoring/arrival_motion.py').read_text()
exec(shared[shared.index('def bind(b):'):shared.index('breath=np.sin(idle_clock')])
def curve(keys):
    x,y=np.asarray(keys).T
    return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))
breath=np.sin(1.37*t+.4)
turn=curve([(0,7),(2,8),(4.8,21),(7.6,19),(9,28),(12.8,42),(15.6,31),(18,36),(20,32),(22.4,14),(24,8),(26.2,10),(28.5,19),(30,18)])
nod=curve([(0,-6),(3,-5),(5,1),(10,2),(13,4),(16,2),(19,3),(22,-2),(24.1,-10),(26,-9),(29,-3),(30,-4)])
hip='J_Bip_C_Hips';p,q=local(hip)
tracks[hip]=np.c_[p+fk(ref[hip][0])[1].inv().apply(tile([0,0,-42.0]))*.01,q.as_quat()]
cache.clear()
def torso(b,x,y,z):
    rot_bone(b,np.column_stack((x+0*t,y+0*t,z+0*t)))
torso('J_Bip_C_Spine',-5.2+.5*breath,.45,turn*.14)
torso('J_Bip_C_Chest',-2+.4*breath,.42*np.sin(t*.63),turn*.17)
torso('J_Bip_C_Neck',nod*.38,.45,turn*.30)
torso('J_Bip_C_Head',nod*.61+.4*breath,.6*np.cos(t*.67),turn*.39)
look=curve([(0,-1),(2.7,0),(3,7),(5,2),(8.2,2),(8.43,7),(10,3),(13,4),(15.54,2),(18,5),(20,2),(22.05,-5),(24,0),(27,1),(27.25,5),(29,1)])
for side,sg in [('R',-1),('L',1)]:
    n='J_Bip_'+side+'_'
    ik(n+'UpperLeg',n+'LowerLeg',n+'Foot',tile([sg*16,35 if sg<0 else 42,12.2]),tile([sg*.16,1,.08]))
    replace(n+'Foot',Rot.from_quat(tile(ref[n+'Foot'][2][3:])))
    target=tile([sg*18,24.5 if sg<0 else 30,67.9 if sg<0 else 65.8])
    target[:,1]+=.45*breath;target[:,2]+=.3*breath
    ik(n+'UpperArm',n+'LowerArm',n+'Hand',target,tile([sg*.7,-.4,-.8]))
    rest=bind(n+'Hand')
    replace(n+'Hand',Rot.from_euler('z',sg*78,degrees=True)*Rot.from_euler('x',-14,degrees=True)*rest)
    for finger,amt in [('Index',14),('Middle',19),('Ring',24),('Little',30),('Thumb',9)]:
        for j in range(1,4):
            name=n+finger+str(j)
            if name in ref:torso(name,0,sg*(amt+2.3*np.sin(.62*t+j*.23)),0)
    torso('J_Adj_'+side+'_FaceEye',.2*nod,0,look)
keys={}
for suffix,values in [('Blink',sum(np.exp(-((t-p)/.09)**2) for p in (1.1,5.5,8.04,13.8,17.4,21.64,24.2,28.9))),('Sorrow',.12+.065*np.exp(-((t-23)/3)**2))]:
    keys[suffix]=[(round(float(tm),5),round(float(v),4)) for tm,v in zip(t,values)]
with gzip.open(dest/'Jay_Transit.motion.gz','wb') as out:
    header=json.dumps(dict(frames=N,bones=list(tracks),curves=keys)).encode()
    out.write(struct.pack('<I',len(header)));out.write(header)
    for a in tracks.values():out.write(a.astype('<f4').tobytes())
print('eyes local',fk('J_Adj_R_FaceEye')[0][[0,240,480,700]])

