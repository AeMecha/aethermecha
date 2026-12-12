"""Transfer the boarded operator's performance to Jay; solve reach with Jay's unscaled bind lengths."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as Rot
S=Path(__file__).resolve().parents[2]/'Source'
j=json.load(open(S/'Jay_bind.json'));o=json.load(open(S/'Platform_miner_pose.json'))
with gzip.open(S/'Walker/SeatedControls.json.gz','rt') as f:motion=json.load(f)
v=lambda a:np.array(a,float)
def unit(a):return a/np.linalg.norm(a)
def swing(a,b):
 a,b=unit(a),unit(b);vec=np.cross(a,b);return Rot.from_quat(np.r_[vec,1.+a@b])
def basis(u,vect):
 x=unit(u);y=unit(vect-x*(x@vect));return Rot.from_matrix(np.stack((x,y,np.cross(x,y)),axis=1))
J={n:(v(d[2][:3]),Rot.from_quat(d[2][3:7])) for n,d in j.items()}
O={n:(v(d[3][:3]),Rot.from_quat(d[3][3:7])) for n,d in o.items()}
map1={'J_Bip_C_'+k:'Bip01-'+p for k,p in zip(['Hips','Spine','Chest','UpperChest','Neck','Head'],['Pelvis','Spine','Spine1','Spine2','Neck','Head'])}
for side in 'LR':
 for aa,bb in [('Shoulder','Clavicle'),('UpperArm','UpperArm'),('LowerArm','Forearm'),('Hand','Hand'),('UpperLeg','Thigh'),('LowerLeg','Calf'),('Foot','Foot'),('ToeBase','Toe0')]:
  map1[f'J_Bip_{side}_{aa}']=f'Bip01-{side}-{bb}'
 for digit,label in enumerate(['Thumb','Index','Middle','Ring','Little']):
  for k in range(3):map1[f'J_Bip_{side}_{label}{k+1}']=f'Bip01-{side}-Finger{digit}'+('' if k==0 else str(k))
track={name:[] for name in map1};errors=[];feet=[];wrist_checks=[]
for i in range(len(next(iter(motion.values())))):
 posed={}
 def src(n):
  if n not in posed:
   d=motion[n][i];p,q=v(d[:3]),Rot.from_quat(d[3:7]);parent=o[n][0]
   if parent in motion:
    pp,qq=src(parent);p,q=pp+qq.apply(p),qq*q
   posed[n]=(p,q)
  return posed[n]
 pos={n:v(d[1][:3]) for n,d in j.items()}
 rot={n:Rot.from_quat(d[1][3:7]) for n,d in j.items()}
 cache={}
 def state(n):
  if n not in cache:
   parent=j[n][0]
   if parent not in j:cache[n]=(pos[n],rot[n],v(j[n][1][7:]))
   else:
    p,q,s=state(parent);cache[n]=(p+q.apply(pos[n]*s),q*rot[n],s*v(j[n][1][7:]))
  return cache[n]
 def setq(n,q):
  rot[n]=state(j[n][0])[1].inv()*q;cache.clear()
 def follow(n):
  old=map1[n];setq(n,src(old)[1]*O[old][1].inv()*J[n][1])
 def point(n,child,direction):
  qq=state(n)[1];segment=state(child)[0]-state(n)[0];setq(n,swing(segment,direction)*qq)
 hip='J_Bip_C_Hips';p,q,s=state('Root')
 pos[hip]=q.inv().apply(src(map1[hip])[0]-p)/s;cache.clear()
 for n in ('Hips','Spine','Chest','UpperChest','Neck','Head'):follow('J_Bip_C_'+n)
 for side in 'LR':
  prefix='J_Bip_'+side+'_'
  follow(prefix+'Shoulder')
  for upper,lower,end in [('UpperLeg','LowerLeg','Foot'),('UpperArm','LowerArm','Hand')]:
   u,l,e=[prefix+t for t in (upper,lower,end)]
   follow(u);follow(l)
   a,b,c=[state(n)[0] for n in (u,l,e)];A=np.linalg.norm(b-a);B=np.linalg.norm(c-b)
   goal=src(map1[e])[0].copy()
   if end=='Foot':
    goal[0]=(15. if side=='L' else -15.)
    goal[1]+=2.2
   axis=unit(goal-a);distance=np.linalg.norm(goal-a);d=np.clip(distance,abs(A-B)+.01,A+B-.005)
   progress=(A*A+d*d-B*B)/(2*d);pole=src(map1[l])[0]-src(map1[u])[0]
   if end=='Foot':pole[0]=(3.7 if side=='L' else -3.7)
   bend=unit(pole-axis*(pole@axis))
   k=a+axis*progress+bend*np.sqrt(max(0,A*A-progress*progress))
   point(u,l,k-a);point(l,e,a+axis*d-state(l)[0]);follow(e)
   errors.append(float(np.linalg.norm(state(e)[0]-goal)))
   if end=='Foot':feet.append([*state(e)[0]])
   else:wrist_checks.append([*state(e)[0]])
  follow(prefix+'ToeBase')
  hand=prefix+'Hand';origin=state(hand)[0];source_hand=src(map1[hand])[0]
  ia,ib=[prefix+n+'1' for n in ('Index','Little')]
  A=basis(state(ia)[0]-origin,state(ib)[0]-origin)
  B=basis(src(map1[ia])[0]-source_hand,src(map1[ib])[0]-source_hand)
  setq(hand,B*A.inv()*state(hand)[1])
  for lab in ['Thumb','Index','Middle','Ring','Little']:
   for k in [1,2,3]:
    n=prefix+lab+str(k);child=prefix+lab+str(k+1) if k<3 else n+'_end'
    if k<3:
     point(n,child,src(map1[child])[0]-src(map1[n])[0])
    else:
     prev=prefix+lab+'2';old=map1[n];direction=src(old)[1].apply(O[old][1].inv().apply(O[old][0]-O[map1[prev]][0]))
     point(n,child,direction)
 for n,rows in track.items():
  quat=rot[n].as_quat()
  if rows and np.dot(quat,rows[-1][3:7])<0:quat=-quat
  rows.append([*pos[n],*quat,*j[n][1][7:]])
out=S/'EX47E_Cockpit'
with gzip.open(out/'Jay_SeatedControls.json.gz','wt') as f:json.dump(track,f,separators=(',',':'))
print('retarget contact error cm',max(errors),'feet extrema',np.min(feet,axis=0),np.max(feet,axis=0),'wrists',np.min(wrist_checks,axis=0),np.max(wrist_checks,axis=0))
assert max(errors)<.15
