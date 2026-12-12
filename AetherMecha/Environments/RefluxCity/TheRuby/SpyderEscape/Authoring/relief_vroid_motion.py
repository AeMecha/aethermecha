"""Retarget full capture rotations including clavicles, wrist roll and fingers. Lock soles in exchange space."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_cues import N,CIV,citizen,soldier,rest_angle
from relief_vroid_cast import RESIDENT,WATCH
D=Path(__file__).resolve().parents[1]/'Source/Relief'
motions=json.loads((D/'VR_Mocap.json').read_text())
t=np.arange(N+1)/24;count=len(t);flip=R.from_euler('z',180,degrees=True)
def ease(k):
 k=np.clip(k,0,1);return k*k*(3-2*k)
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def cols(x,y,z):return np.column_stack(np.broadcast_arrays(x+np.zeros(count),y,z))
def toward(x,y):
 a,b=unit(x),unit(y);return R.from_quat(np.concatenate([np.cross(a,b),(1+np.sum(a*b,axis=-1))[...,None]],axis=-1))
def mix(a,b,h):
 h=np.asarray(h)[...,None];return R.from_quat(a*(1-h)+b*h*np.where(np.sum(a*b,axis=-1,keepdims=True)<0,-1.,1.)).as_quat()
def axes(a,b):
 a=unit(a);b=unit(b-a*np.sum(a*b,axis=-1,keepdims=True));return np.stack([a,b,np.cross(a,b)],axis=-1)
def sample(mode,index):
 raw=motions[mode]['frames'];index=np.clip(index,0,len(raw)-1.000001);i=index.astype(int);h=index-i;out={}
 for bone in raw[0]:
  v=np.asarray([r[bone] for r in raw]);out[bone]=(v[i,:3]*(1-h[:,None])+v[i+1,:3]*h[:,None],mix(v[i,3:],v[i+1,3:],h))
 return out
def make(role,i,who):
 guard=role=='Watch';escaping=role=='Exit';rename={}
 if who=='NightShift':
  from relief_crowd_roles import miner_rig
  s,rename=miner_rig()
 else:s=json.loads((D/('VR_'+who+'.json')).read_text())
 flip=R.identity() if who in ('ShiftWatch','NightShift') else R.from_euler('z',180,degrees=True)
 pos={n:flip.apply(v[2][:3]) for n,v in s.items()};bind={n:flip*R.from_quat(v[2][3:7]) for n,v in s.items()}
 from relief_exit_blocking import position as exit_position
 route_fn=exit_position if escaping else soldier if guard else citizen
 route=np.array([route_fn(i,tt) for tt in t]);dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(route[:,:2],axis=0),axis=1))];speed=np.gradient(dist)*24
 stride=((70. if i==8 else 96.) if escaping else 55+i*1.2 if guard else 165+i%4*5.9);phase=dist/stride+(0 if guard else i*.117)
 active=ease(speed/(48 if escaping else 55 if guard else CIV[i][4]*.91))
 if escaping:st=-20;yaw=np.zeros(count);mode='idle'
 elif guard:yaw=np.full(count,174+i*2.);mode='brace'
 else:
  st=CIV[i][3];v=ease((t-st+.72)/.93);ahead=np.array([citizen(i,tt+.08) for tt in t]);yaw=rest_angle(i)*(1-v)-np.rad2deg(np.arctan2(ahead[:,0]-route[:,0],np.maximum(.002,ahead[:,1]-route[:,1])))*v;mode='idle'
 spin=R.from_euler('z',yaw[:,None],degrees=True);base=sample(mode,((t+i*.62)/motions[mode]['duration']%1)*(len(motions[mode]['frames'])-1))
 def loop(mode,start,period):
  # The capture is a travelling take. Cross the seam on overlapping poses from consecutive strides.
  cycle=phase%1;idx=start+cycle*period;main=sample(mode,idx);alternate=sample(mode,np.maximum(0,idx-period));f=ease((cycle-.84)/.16)
  for n,(x,q) in main.items():
   other=alternate[n];main[n]=(x,mix(q,other[1],f))
  return main
 if not guard:
  jog=loop('run',32,36);walk_frames=motions['walk']['frames']
  # Match foot phase to the recorded walk's heel plant using the foot's forward excursion.
  rel=np.array([r['foot_l'][1]-r['pelvis'][1] for r in walk_frames]);peaks=[j for j in range(2,len(rel)-2) if rel[j]==max(rel[j-2:j+3])]
  choices=[(j,k) for j,k in zip(peaks,peaks[1:]) if 35<=k-j<=86]
  start,finish=choices[len(choices)//2] if choices else (0,len(rel)-1)
  walk=loop('walk',start,finish-start);sprint=0. if escaping else .64+.045*(i%3)
  for n,(px,pq) in base.items():
   x,q=jog[n];wx,wq=walk[n];base[n]=(px*(1-active[:,None])+((x-jog['root'][0])*.77+(wx-walk['root'][0])*.23)*active[:,None],mix(pq,mix(wq,q,sprint),active))
 ref={k:np.array(v) for k,v in motions[mode]['rest'].items()}
 maps={'J_Bip_C_'+k:n for k,n in [('Hips','pelvis'),('Spine','spine_01'),('Chest','spine_03'),('UpperChest','spine_05'),('Neck','neck_01'),('Head','head')]}
 children={};pr='J_Bip_'
 for side in 'LR':
  p=pr+side+'_';ss='_'+side.lower()
  for name,src,child,sc in [('Shoulder','clavicle','UpperArm','upperarm'),('UpperArm','upperarm','LowerArm','lowerarm'),('LowerArm','lowerarm','Hand','hand'),('Hand','hand','Middle1','middle_01'),('UpperLeg','thigh','LowerLeg','calf'),('LowerLeg','calf','Foot','foot'),('Foot','foot','ToeBase','ball')]:
   maps[p+name]=src+ss;children[p+name]=(p+child,sc+ss)
  for digit,src in [('Thumb','thumb'),('Index','index'),('Middle','middle'),('Ring','ring'),('Little','pinky')]:
   for j in (1,2,3):
    n=p+digit+str(j);sb=src+'_0'+str(j)+ss
    if n in s and sb in base:maps[n]=sb
 feet={};rotfoot={}
 for side,off in [('L',0.),('R',.5)]:
  p=pr+side+'_';u=phase+off;idx=np.floor(u);v=u-idx;stance=.60 if escaping else .65 if guard else .36;sw=np.clip((v-stance)/(1-stance),0,1)
  def anchor(index):
   distance=np.clip((index+stance*.50-off-(0 if guard else i*.117))*stride,0,dist[-1]);h=R.from_euler('z',np.interp(distance,dist,yaw)[:,None],degrees=True)
   x=np.interp(distance,dist,route[:,0]);y=np.interp(distance,dist,route[:,1]);sg=1 if side=='L' else -1
   return cols(x,y,0)+h.apply(cols(sg*(13 if guard else 8.9),(9*sg if guard else 0),0))
  blend=ease(sw)[:,None];wt=ease(dist/(7 if guard else 32))[:,None];w=anchor(idx)*(1-blend)+anchor(idx+1)*blend
  loc=spin.inv().apply(w-cols(route[:,0],route[:,1],0));loc[:,:2]=pos[p+'Foot'][:2]*(1-wt)+loc[:,:2]*wt
  foot_z=pos[p+'Foot'][2];loc[:,2]=foot_z+(6.7 if escaping else 10 if guard else 22.5)*np.sin(np.pi*sw)**1.45*active
  angle=(11 if escaping else 9 if guard else 24)*np.sin(2*np.pi*sw)*active;rotfoot[side]=R.from_euler('x',angle[:,None],degrees=True)*bind[p+'Foot'];feet[side]=loc
 pose={};out={};goals={};sway=np.sin(t*1.85+i);sgn=1 if i%2 else -1
 for n,(parent,local,refv) in s.items():
  if n not in maps and not (n in ('Root','Global','Position','Armature') or any(n==v[0] for k,v in s.items() if k in maps)):continue
  prq,prp,scale=pose.get(parent,(R.identity(count),np.zeros((count,3)),np.ones(3)))
  tx=np.tile(local[:3],(count,1));rot=prq*R.from_quat(local[3:7]);keep=n in maps or parent=='None'
  if parent=='None':rot=flip*rot
  if n=='J_Bip_C_Hips':
   lift=-4.4+(1.0-np.cos(phase*4*np.pi))*1.6*active
   tx+=prq.inv().apply(cols(1.5*np.sin(phase*2*np.pi)*active,0,lift+.22*sway))/scale
  center=prp+prq.apply(tx*scale)
  if n in maps:
   k=maps[n];align=R.identity()
   if n in children:
    child,cs=children[n];align=toward(pos[child]-pos[n],ref[cs][:3]-ref[k][:3])
    if n.endswith('_Hand'):
     pf=n.rsplit('_',1)[0]+'_';ss='_'+n.split('_')[2].lower()
     align=R.from_matrix(axes(ref['middle_01'+ss][:3]-ref[k][:3],ref['index_01'+ss][:3]-ref['pinky_01'+ss][:3])@axes(pos[pf+'Middle1']-pos[n],pos[pf+'Index1']-pos[pf+'Little1']).T)
   rot=R.from_quat(base[k][1])*R.from_quat(ref[k][3:7]).inv()*align*bind[n]
   if 'Head' in n or 'Neck' in n:
    if guard and i==0:
     # Lift the eyeline above the sights as the keeper registers the creature.
     height=.31+.65*ease((t-8.85)/1.40)
     rot=R.from_quat(mix(rot.as_quat(),np.broadcast_to(bind[n].as_quat(),(count,4)),height))
    if guard:turn=4*np.sin(t*.54+i)+(6*ease((t-9.12)/.68) if i==0 else 0)
    else:turn=sgn*24*ease((t-CIV[i][3]+1.4)/.66)*(1-ease((t-CIV[i][3]+.16)/.82))
    if not guard:turn+=sgn*(20*ease((t-st-.42)/.45)*(1-ease((t-st-1.45)/.42))+13*ease((t-st-2.05)/.41)*(1-ease((t-st-2.85)/.56)))
    rot=R.from_euler('z',(.55*turn)[:,None],degrees=True)*rot
    if not guard and i==7:
     glance=ease((t-.78)/.48)*(1-ease((t-1.69)/.48))
     rot=R.from_euler('zx',np.column_stack((-26*glance,(32 if 'Head' in n else 16)*glance)),degrees=True)*rot
  for side in 'LR':
   prefix='J_Bip_'+side+'_';g=1 if side=='L' else -1
   if n==prefix+'UpperLeg':
    mid=prefix+'LowerLeg';end=prefix+'Foot';a=pos[mid]-pos[n];b=pos[end]-pos[mid];la=np.linalg.norm(a);lb=np.linalg.norm(b);delta=feet[side]-center;direction=unit(delta);h=np.clip(np.linalg.norm(delta,axis=1,keepdims=True),abs(la-lb)+.01,la+lb-.045);l=(la*la-lb*lb+h*h)/(2*h)
    pole=cols(g*8,60,42)-center;normal=unit(pole-direction*np.sum(direction*pole,axis=1)[:,None]);joint=center+l*direction+np.sqrt(np.maximum(.0001,la*la-l*l))*normal
    goals[n]=toward(a,joint-center)*bind[n];goals[mid]=toward(b,center+h*direction-joint)*bind[mid]
   if n==prefix+'Foot':goals[n]=rotfoot[side]
  if n in goals:rot=goals[n]
  pose[n]=rot,center,scale*np.array(local[7:])
  if keep:
   r=np.column_stack([tx,(prq.inv()*rot).as_quat(),np.tile(local[7:],(count,1))]).round(7)
   out[rename.get(n,n)]=(r[0:1] if np.allclose(r,r[0],atol=.000001) else r).tolist()
 with gzip.open(D/('VR_'+role+str(i)+'.json.gz'),'wt',compresslevel=2) as f:json.dump({'who':who,'tracks':out},f,separators=(',',':'))
if __name__=='__main__':
 for i,n in enumerate(RESIDENT):make('Resident',i,n)
