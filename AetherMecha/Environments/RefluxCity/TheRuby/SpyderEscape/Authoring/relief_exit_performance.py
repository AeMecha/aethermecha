"""Stage the offer, acceptance and the carried handhold in shared centimetre space."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import rig,make,fk,data,unit,axes,mix,gate,rotate,ik,weighted,save,toward
from relief_vroid_motion import make as retarget
from relief_exit_blocking import position
from relief_cues import REFUGE_EXIT,TOTAL
def crouch(sk,tr,h):
 hip='J_Bip_C_Hips';feet=['J_Bip_'+s+'_Foot' for s in 'LR'];before,qr=fk(sk,tr,feet);par=sk[hip][0];_,qp=fk(sk,tr,[par])
 tr[hip][:,:3]+=qp[par].inv().apply(np.c_[0*h,0*h,-h])/np.asarray(sk[par][2][7:])
 for s in 'LR':
  a,b,c=['J_Bip_'+s+'_'+n for n in ('UpperLeg','LowerLeg','Foot')]
  p,q=fk(sk,tr,[c]);target=before[c];axis=unit(target-p[a]);l=np.linalg.norm(p[b]-p[a],axis=1);m=np.linalg.norm(p[c]-p[b],axis=1)
  dist=np.clip(np.linalg.norm(target-p[a],axis=1),abs(l-m)+.02,l+m-.025);along=(l*l-m*m+dist*dist)/(2*dist)
  knee=before[b]-before[a]+np.array([0.,12.,0.]);knee=unit(knee-axis*(knee*axis).sum(1)[:,None])
  joint=p[a]+along[:,None]*axis+np.sqrt(np.maximum(.001,l*l-along*along))[:,None]*knee;one=np.ones(len(h))
  weighted(sk,tr,a,toward(p[b]-p[a],joint-p[a])*q[a],one);p,q=fk(sk,tr,[c])
  weighted(sk,tr,b,toward(p[c]-p[b],target-p[b])*q[b],one);weighted(sk,tr,c,qr[c],one)
def build():
 f=np.arange(TOTAL-REFUGE_EXIT+1);t=f/24;cast={}
 for i,who in [(8,'Sample2'),(9,'Sample3')]:
  retarget('Exit',i,who);sk=rig(who);src=data('VR_Exit'+str(i))['tracks']
  tr=make(sk,{k:v[:len(f)] for k,v in src.items()},len(f));world=np.array([position(i,s) for s in t]);cast[i]=(sk,tr,world,src)
  face=gate(f,27,59)*(1-gate(f,104,149));look=gate(f,104,141)*(1-gate(f,222,280))
  down=gate(f,129,155)*(1-gate(f,190,211));over=gate(f,342 if i==9 else 358,357 if i==9 else 377)
  check=gate(f,267,275)*(1-gate(f,287,304));body=gate(f,94,136)*(1-gate(f,206,236))
  # Leave room between their shoulder lines while the offered fingers meet.
  hip='J_Bip_C_Hips';parent=sk[hip][0];_,rootq=fk(sk,tr,[parent])
  separate=gate(f,4 if i==8 else 14,34 if i==8 else 95)
  tr[hip][:,:3]+=rootq[parent].inv().apply(np.c_[(-9.0 if i==8 else 8.0)*separate,0*f,0*f])/np.asarray(sk[parent][2][7:])
  if i==9:crouch(sk,tr,9.6*body)
  for b,sg in [('C_Chest',.17),('C_Neck',.28),('C_Head',.55)]:
   yaw=(45*face-37*look+14*down-18*check-9*over if i==8 else 31*look+14*check+8*over)
   pitch=(6*look-18*down+24*over if i==8 else -21*body-11*down+29*over)
   rotate(sk,tr,'J_Bip_'+b,(0,0,1),sg*yaw);rotate(sk,tr,'J_Bip_'+b,(1,0,0),sg*pitch)
  for s in 'LR':
   eye='J_Adj_'+s+'_FaceEye'
   for ax,angle in [((1,0,0),(-9*down+6*over)),((0,0,1),(5*face-6*look if i==8 else 5*look))]:rotate(sk,tr,eye,ax,angle)
  rotate(sk,tr,'J_Bip_C_Chest',(1,0,0),.73*np.sin(f*(.14 if i==8 else .085)+i)*(1-.74*over))
  if i==8:
   p,_=fk(sk,tr,['J_Bip_R_Hand']);lift=gate(f,22,53)*(1-gate(f,114,148))
   sg=np.array([-10.,16.,-27.]);ik(sk,tr,'R',p['J_Bip_R_UpperArm']+sg+np.c_[.39*np.sin(.58*f),.30*np.sin(.51*f),.33*np.cos(.46*f)],[-17,5,-27],lift)
 # The woman offers an open hand, then waits. The girl closes the final distance.
 # Wren cups two offered fingers from below. Each wrist retains its own orientation.
 cx=(cast[8][2][:,0]+cast[9][2][:,0])*.5
 cy=(cast[8][2][:,1]+cast[9][2][:,1])*.5
 walk=gate(f,216,236)*(1-gate(f,335,358));alarm=gate(f,344,357);step=np.sin((cy-3770)*.059)*walk
 site=np.c_[cx+1.1*step,cy+11+2.4*step,95+1.24*step+1.7*alarm]
 pads={}
 for i in (8,9):
  sk,tr,world,src=cast[i];child=i==8;side='L' if child else 'R';pref='J_Bip_'+side+'_'
  w=gate(f,156,184) if child else gate(f,135,165)
  grasp=gate(f,176 if child else 181,194 if child else 201)
  for d,digit in enumerate(('Thumb','Index','Middle','Ring','Little')):
   for j in (1,2,3):
    bone=pref+digit+str(j)
    if bone not in sk:continue
    tr[bone][:,3:7]=mix(tr[bone][:,3:7],np.broadcast_to(sk[bone][1][3:7],tr[bone][:,3:7].shape),w*(.85 if digit=='Thumb' else .96))
  hand,mid,idx,lit=[pref+k for k in ('Hand','Middle1','Index1','Little1')]
  p,q=fk(sk,tr,[mid,idx,lit]);palm=axes(p[mid]-p[hand],p[idx]-p[lit])
  long=np.broadcast_to(([.90,.27,-.34] if child else [-.24,.22,-.945]),site.shape);spread=np.broadcast_to(([-.03,-.95,.31] if child else [.08,-.96,-.25]),site.shape)
  rot=R.from_matrix(axes(long,spread)@palm.transpose(0,2,1));ori=rot*q[hand]
  # These offsets are measured between the skinned finger pads in the handhold.
  near=np.array([-7.724,3.726,-6.098] if child else [0.,0.,0.])
  target=site+near-world
  pre=gate(f,134,155)*(1-gate(f,169,184))
  if child:
   arc=gate(f,154,171)*(1-gate(f,174,187));target+=arc[:,None]*np.array([-7.,8.,0.])
  else:
   target[:,0]+=4.2*pre;target[:,2]+=1.3*pre
  if child:
   import json
   from relief_vroid_motion import D
   offsets=D/'HandContactOffsets.json'
   if offsets.exists():target+=np.array(json.loads(offsets.read_text()))/np.maximum(w[:,None],.001)
  goal=target-rot.apply(p[mid]-p[hand])
  ik(sk,tr,side,goal,np.array([14 if child else -15,1,-31]),w);weighted(sk,tr,hand,ori,w)
  # Curl distal joints around the other palm; the outer fingers follow the index.
  for d,digit in enumerate(('Index','Middle','Ring','Little','Thumb')):
   curl=gate(f,177+d*1.4 if child else 182+d,194+d*1.4 if child else 201+d)
   for j,deg in enumerate(([37,47,27] if child else ([9,13,11] if d<2 else [24,27,17])) if digit!='Thumb' else ([24,23,16] if child else [15,17,11]),1):
    bone=pref+digit+str(j)
    if bone not in sk:continue
    axis=[0,-1 if child else 1,0] if digit!='Thumb' else [0,-.55 if child else .55,.835 if child else -.835]
    local_axis=R.from_quat(sk[bone][2][3:7]).inv().apply(axis)
    amount=curl*(deg+1.2*d)+(4.2 if child else 1.4)*gate(f,359,371)
    tr[bone][:,3:7]=(R.from_quat(tr[bone][:,3:7])*R.from_rotvec(np.deg2rad(amount)[:,None]*local_axis)).as_quat()
  # Oppose the thumb toward the index pad during acceptance.
  thumb=pref+'Thumb1';next_thumb=pref+'Thumb2';tip=pref+'Thumb3'
  for joint,following,amount in [(thumb,next_thumb,.64 if child else .42),(next_thumb,tip,.46 if child else .28)]:
   p1,q1=fk(sk,tr,[tip,pref+'Index2',pref+'Middle2'])
   pad=.76*p1[pref+'Index2']+.24*p1[pref+'Middle2']
   weighted(sk,tr,joint,toward(p1[following]-p1[joint],pad-p1[joint])*q1[joint],amount*gate(f,159,191))
  # Keep fingers forward of the skirt as the hips and hem swing through.
  # Rotate the elbows around the wrist targets, preserving the authored palms.
  for active_side in 'LR':
   held=active_side==side;hand_b='J_Bip_'+active_side+'_Hand'
   p0,q0=fk(sk,tr,[hand_b]);goal=p0[hand_b].copy()
   loose=1-gate(f,155,184) if held else np.ones(len(f))
   margin=30.5 if child else 35.0
   goal[:,1]+=loose*np.maximum(0,margin-goal[:,1])
   goal[:,2]+=loose*(8.0 if child else 9.0)
   if held:
    stride=gate(f,218,235)*(1-gate(f,308,330))
    goal[:,1]+=(3.8+4.0*stride)*(1-loose)
    goal[:,2]+=6.0*stride*(1-loose)
   sg=1 if active_side=='L' else -1
   pole=np.array([sg*(5 if child and held else 16),-24,-22])
   if held:
    offer=gate(f,146 if child else 138,178 if child else 165)
    back=np.array([-8.,14.,5.] if child else [0.,-5.,-5.])
    pole=pole+(back-pole)*offer[:,None]
   ik(sk,tr,active_side,goal,pole,np.ones(len(f)))
   weighted(sk,tr,hand_b,q0[hand_b],np.ones(len(f)))
  p,_=fk(sk,tr,[mid]);pads[i]=p[mid]+world
  save('Threshold'+str(i),{b:v for b,v in tr.items() if b in src or 'FaceEye' in b})
 spacing=np.linalg.norm(pads[8]-pads[9],axis=1)[200:]
 print('Held knuckle-centre separation (cm)',spacing.min(),np.median(spacing),spacing.max(),flush=True)
 assert np.max(spacing)<12.0
if __name__=='__main__':build()
