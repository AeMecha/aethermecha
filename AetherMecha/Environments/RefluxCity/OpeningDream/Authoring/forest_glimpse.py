"""Cut a silent passing step from Lhaeira’s own fitted walk. Keep its paired root path."""
from pathlib import Path
import gzip,json,struct
import numpy as np
from scipy.spatial.transform import Rotation as R,Slerp

base=Path(__file__).resolve().parents[1];env=base.parents[1];source=base/'Source'
walk=env/'DistantSoulTakeTwo/Source';older=env/'DistantSoulCounterpoint/Source'
rig=json.loads((env/'Nightwood/Source/cast_motion.json').read_text())['target']
rate=json.loads((older/'cut.json').read_text())['speed']['Lhaeira']
def ease(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
t=np.arange(105)/24.
# Start in the approach to a footfall. Ease the pace as her attention shifts off the path.
speed=1.01-.84*ease((t-.64)/1.24)
record=15.05+np.r_[0,np.cumsum((speed[1:]+speed[:-1])*.5/24)]
samples=record*30*rate
def extract(path,hair):
    with gzip.open(path,'rb') as f:
        header=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
        count=header['frames']
        for bone in header['bones']:
            raw=f.read(count*28)
            if bone.startswith(('LH_Lock_','LH_Mantle_'))!=hair:continue
            rows=np.frombuffer(raw,'<f4').reshape(-1,7)
            a=int(samples.min());b=int(np.ceil(samples.max()))+1
            times=np.arange(a,b);q=Slerp(times,R.from_quat(rows[a:b,3:]))(samples)
            p=np.column_stack([np.interp(samples,times,rows[a:b,j]) for j in range(3)])
            yield bone,p,q
tracks={}
def turn(bone,x,y,z):
    rest=R.from_quat(rig[bone][2][3:7])
    return rest.inv()*R.from_euler('xyz',np.column_stack(np.broadcast_arrays(x,y,z)),degrees=True)*rest
for file,hair in [(walk/'Lhaeira.gz',False),(older/'Lhaeira.motion.gz',True)]:
    for bone,p,q in extract(file,hair):
        zero=0.*t
        # Gaze leads her chin; the back shoulder catches up over two steps.
        if bone in ('J_Bip_C_Head','J_Bip_C_Neck','J_Bip_C_UpperChest','J_Bip_C_Chest'):
            weight,lag={'Head':(.58,.20),'Neck':(.28,.13),'UpperChest':(.12,.39),'Chest':(.08,.48)}[bone.split('_')[-1]]
            notice=ease((t-.27-lag)/1.15)-.24*ease((t-1.88-lag)/.70)
            q=q*turn(bone,weight*(2.8+2.3*notice+1.6*np.sin(1.66*t+.15)),weight*(1.5*notice-.47*np.cos(1.5*t)),weight*(15.*notice-4.2))
        if bone.endswith(('UpperArm','LowerArm','_Hand')):
            # Keep the phase of the captured step, with a smaller swing on the quiet approach.
            midpoint=q.mean();amplitude=.69 if bone.endswith('UpperArm') else .84
            q=midpoint*R.from_rotvec((midpoint.inv()*q).as_rotvec()*amplitude)
        if bone.endswith('_Shoulder'):
            side=1 if '_L_' in bone else -1
            q=q*turn(bone,zero,side*(.65*np.sin(t*1.65+.3)+.27*np.sin(t*3.1)),zero)
        if hair:
            depth=int(bone[-1]);delay=.09*depth+.10
            lag=ease((t-.52-delay)/1.16)-ease((t-.52)/1.16)
            q=q*turn(bone,.40*np.sin(2.1*t+.35-depth*.39),.55*np.sin(1.38*t-.38*depth),2.9*lag+.62*np.sin(t*1.78-depth*.41))
        tracks[bone]=np.c_[p,q.as_quat()].round(8).tolist()
for side in ('L','R'):
    bone='J_Adj_'+side+'_FaceEye';l=rig[bone][1];r=R.from_quat(l[3:7])*turn(bone,-.8+1.5*ease((t-.23)/.27),t*0,3.9*ease((t-.20)/.23)-2.0*ease((t-1.18)/.6))
    tracks[bone]=np.c_[np.tile(l[:3],(len(t),1)),r.as_quat()].round(8).tolist()
path=np.asarray(json.loads((walk/'Lhaeira.json').read_text()))
a=np.column_stack([np.interp(record*24,np.arange(len(path)),c) for c in path.T[:4]])
offset=-23.-a[0,3];xy=R.from_euler('z',offset,degrees=True).apply(np.c_[a[:,:2]-a[0,:2],0*t])
route=np.c_[xy[:,0]-17.,xy[:,1]-16.,a[:,2]-a[0,2],a[:,3]+offset]
from forest_look import return_glance
samples=return_glance(t,route,rig,tracks)
(source/'Lhaeira_camera_marks.json').write_text(json.dumps(samples))
with gzip.open(source/'Lhaeira_surface_glimpse.json.gz','wt') as f:json.dump(tracks,f,separators=(',',':'))
(source/'Lhaeira_surface_route.json').write_text(json.dumps(route.round(5).tolist()))
print('Forest motion',len(tracks),'bones;',round(np.linalg.norm(xy[66]),1),'cm across the visible shot')
