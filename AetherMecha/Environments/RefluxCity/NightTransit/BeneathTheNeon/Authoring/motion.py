"""Seated dialogue, measured two-stride travel and the two mechanics' bench idles."""
from pathlib import Path
import json,gzip,struct
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import PchipInterpolator
D=Path(__file__).resolve().parents[1]/'Source';city=D.parents[2]
shared=(city/'TheRuby/AlOffice/Authoring/arrival_motion.py').read_text()
jay=json.loads((city/'DreamsTunnel/Source/joints.json').read_text())['ref']
ry={b:[v[0],v[1][:7],v[2][:7]] for b,v in json.loads((D.parents[1]/'Source/Ryder_Transit_bind.json').read_text()).items()}
def tile(v):return np.tile(np.asarray(v,dtype=float),(N,1))
def unit(v):return v/np.maximum(1e-8,np.linalg.norm(v,axis=-1,keepdims=True))
def curve(times,values):return PchipInterpolator(times,values)(np.clip(at,times[0],times[-1]))
def bell(center,width):return np.exp(-((at-center)/width)**2)
def pose(b,x=0,y=0,z=0):rot_bone(b,np.c_[x+t*0,y+t*0,z+t*0])
import os
ensemble=os.getenv('NEON_ENSEMBLE')
cast=[('Sample'+str(i),json.loads((D/('Sample'+str(i)+'Bind.json')).read_text())) for i in range(1,5)] if ensemble else [('Jay',jay),('Ryder',ry)]
for who,ref in cast:
 # The four street rigs face -Y in their own reference pose. Solve in the
 # mechanics' +Y authoring frame, then keep the imported local skeleton basis.
 body_scale=1.
 if ensemble:
  yaw180=Rot.from_euler('z',180,degrees=True)
  for parent,local_ref,world_ref in ref.values():
   world_ref[:3]=yaw180.apply(world_ref[:3]).tolist()
   world_ref[3:]=(yaw180*Rot.from_quat(world_ref[3:])).as_quat().tolist()
  body_scale=ref['J_Bip_C_Hips'][2][2]/100.8
 for action,length in ([('Homeward',2),('AtBench',12)] if ensemble else [('Conversation',61),('Homeward',2),('AtBench',12)]):
  N=length*24+1;t=np.arange(N)/24;at=t-1.5;R=who=='Ryder'
  exec(shared[shared.index('def bind(b):'):shared.index('breath=np.sin(idle_clock')])
  seated=action=='Conversation';walk=action=='Homeward';breath=np.sin(t*1.43+.41*R)
  secs=[-1.5,3.7,5.8,7.4,10.5,12.4,15.6,18,21,25,29.8,32.4,35,40.5,43.5,45.9,47.9,50.4,52.7,55,59.5]
  angles=[16,29,28,-27,-35,21,-34,-41,-33,-39,-36,15,-43,-39,-48,-39,-37,-27,14,23,24] if not R else [5,5,33,30,27,18,30,23,29,31,26,22,34,31,32,20,28,24,32,30,26]
  turn=curve(secs,angles) if seated else (2.3*np.sin(t*np.pi) if walk else 12*np.sin(2*np.pi*t/12+R*.6))
  nod=(-3+.7*breath+3.4*bell(11,.55)-3*bell(44.2,1.1)+1.8*bell(46.7,.8)*np.sin(12*t)) if seated else (1.7*np.cos(t*np.pi*2) if walk else 2.6*np.cos(t*np.pi/6))
  hip='J_Bip_C_Hips';p,q=local(hip)
  dz=-42+0*t if seated else (-3.0+1.45*np.cos(2*np.pi*t*2) if walk else -.8+.25*breath)
  tracks[hip]=np.c_[p+fk(ref[hip][0])[1].inv().apply(np.c_[np.sin(t*np.pi*2)*1.45 if walk else 0*t,0*t,dz])*.01,q.as_quat()];cache.clear()
  pose('J_Bip_C_Spine',(-4.3 if seated else -.7)+.4*breath,.5,turn*.13)
  pose('J_Bip_C_Chest',-1+.35*breath,0,turn*.16);pose('J_Bip_C_Neck',nod*.4,0,turn*.31);pose('J_Bip_C_Head',nod*.60,.6*breath,turn*.4)
  for side,sg in [('L',1),('R',-1)]:
   n='J_Bip_'+side+'_'
   if walk:
    ph=(t+(0 if sg==1 else .5))%1
    # 96 cm/s ground speed, 58 percent stance; both feet reverse smoothly at toe-off.
    u=np.clip((ph-.58)/.42,0,1);e=u*u*(3-2*u)
    forward=np.where(ph<.58,27.84-96*ph,-27.84+55.68*e)
    foot=np.c_[sg*(9.7+.9*np.sin(np.pi*u)),forward,ref[n+'Foot'][2][2]+8.5*np.sin(np.pi*u)**2]
   else:foot=tile([sg*16,37 if sg<0 else 41,12.2]) if seated else tile(ref[n+'Foot'][2][:3])
   if ensemble and walk:foot[:,0]*=body_scale
   ik(n+'UpperLeg',n+'LowerLeg',n+'Foot',foot,tile([sg*.15,1,.08]));replace(n+'Foot',bind(n+'Foot'))
   if seated:
    hand=tile([sg*19,25 if sg<0 else 29,67.5])
    hand[:,1]+=.52*breath;hand[:,2]+=.37*breath
    if R and sg==-1:
     ease=curve([-2,45.9,46.4,47.3,47.8,48.6,49.55,60],[0,0,.10,.88,1,.84,0,0])
     face=fk('J_Adj_R_FaceEye')[0]+[sg*3.6,3.4,-.8]
     hand+=(face-hand)*ease[:,None]
    else:hand[:,2]+=2.8*bell(41.5 if R else 43.8,.86)
   elif walk:hand=np.c_[sg*(24+1.3*np.cos(t*2*np.pi)),5+sg*14*np.sin(t*2*np.pi),ref[n+'Hand'][2][2]*0+78-2*np.cos(t*4*np.pi)]
   else:
    gesture=(1-np.cos(t*np.pi/6))/2
    hand=tile([sg*22,9,81]);hand[:,1]+=gesture*(24 if sg==-1 else 4);hand[:,2]+=gesture*(25 if sg==-1 else 2)
   if ensemble:hand*=body_scale
   ik(n+'UpperArm',n+'LowerArm',n+'Hand',hand,tile([sg*.8,-.5,-.75]))
   replace(n+'Hand',Rot.from_euler('z',sg*(72 if seated else 80),degrees=True)*Rot.from_euler('x',-13,degrees=True)*bind(n+'Hand'))
   for finger,amt in [('Thumb',8),('Index',12),('Middle',16),('Ring',21),('Little',25)]:
    for j in range(1,4):
     if n+finger+str(j) in ref:pose(n+finger+str(j),0,sg*(amt+1.9*np.sin(t*2*np.pi+j*.35)),0)
   pose('J_Adj_'+side+'_FaceEye',nod*.17,0,.15*turn)
  blink=sum(np.exp(-((t-p)/.077)**2) for p in np.arange(2.1+R*.74,length,3.57+R*.45))
  smile=(.27*bell(10.9,.83)+.45*bell(46.7,1.15)+.18*bell(43.3,1.4)) if not R else .25*bell(39.3,2.2)+.24*bell(45.85,.98)
  groups={'Fcl_EYE_Close':blink,'Fcl_MTH_Fun':smile if seated else .10+.075*np.sin(t*np.pi/6),'Fcl_BRW_Sorrow':(.075+.15*bell(54,2.4)) if seated and not R else t*0+.046}
  with gzip.open(D/(who+action+'.gz'),'wb') as out:
   h=json.dumps(dict(frames=N,bones=list(tracks),curves={k:np.round(v+0*t,4).tolist() for k,v in groups.items()})).encode()
   out.write(struct.pack('<I',len(h)));out.write(h)
   for a in tracks.values():out.write(a.astype('<f4').tobytes())
