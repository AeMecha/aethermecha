"""Retarget the captured falls onto the two evacuees' native skeletons."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_elbow import read,store
from relief_vroid_motion import make,mix,ease
from relief_vroid_cast import RESIDENT
from relief_cues import CASUALTIES,IMPACTS
def fall(i,take):
 sk,file,data,tracks=read(RESIDENT[i],'Resident'+str(i))
 source,_,_,src=read('ShiftWatch','Watch'+str(take))
 f=np.arange(721);hit=CASUALTIES[i];base=IMPACTS[take]-3
 ix=np.clip(base+f-hit,base,base+77);w=ease((f-hit+1)/8)
 targetq={};sourceq={};original={};scale={};centers={}
 flip=R.from_euler('z',180,degrees=True);ident=R.identity(721)
 for n,(p,_,_) in source.items():
  sourceq[n]=sourceq.get(p,ident)*R.from_quat(src[n][ix,3:7])
 for n,(p,local,bind) in sk.items():
  tr=tracks[n];pq=targetq.get(p,ident);ps=scale.get(p,np.ones((721,3)))
  orig=original.get(p,ident)*R.from_quat(tr[:,3:7]);original[n]=orig
  q=pq*R.from_quat(tr[:,3:7])
  if n in sourceq and n.startswith('J_Bip_'):
   delta=sourceq[n]*R.from_quat(source[n][2][3:7]).inv()
   goal=delta*flip*R.from_quat(bind[3:7])
   q=R.from_quat(mix(orig.as_quat(),goal.as_quat(),w))
   if n in data['tracks']:tr[:,3:7]=(pq.inv()*q).as_quat()
  if n=='J_Bip_C_Hips':
   # Carry the fall's measured pelvis displacement across native bone lengths.
   h=src[n];sp=source[n][0];sq=sourceq[sp];parent_scale=np.array(source[sp][2][7:])
   delta=sq.apply((h[ix,:3]-h[base,:3])*parent_scale)
   tr[:,:3]+=pq.inv().apply(delta*w[:,None])/ps
  targetq[n]=q;scale[n]=ps*tr[:,7:];centers[n]=centers.get(p,np.zeros((721,3)))+pq.apply(tr[:,:3]*ps)
 clear={'J_Bip_C_Head':11,'J_Bip_C_Hips':12,'J_Bip_C_Chest':12}
 for s in 'LR':
  for k,pad in [('Hand',3),('Foot',6),('ToeBase',2),('LowerLeg',5),('LowerArm',4)]:clear['J_Bip_'+s+'_'+k]=pad
 root=next(n for n,(p,_,_) in sk.items() if p=='None')
 low=np.min([centers[n][:,2]-pad for n,pad in clear.items()],axis=0)
 tracks[root][:,2]+=np.maximum(0,-low)*w
 store(file,data,tracks,list(data['tracks']))
 print('Evacuee',i,'head height cm',centers['J_Bip_C_Head'][hit-3:hit+36:9,2].round(1))
if __name__=='__main__':
 for i in (3,7,10,13,14,16):make('Resident',i,RESIDENT[i])
 for i,take in [(16,0),(14,1)]:fall(i,take)

