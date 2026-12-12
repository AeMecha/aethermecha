"""Block the shared contact in world space on both performers' native VRoid rigs."""
import json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as R
import relief_vroid_motion as motion
from relief_cues import soldier,citizen
from relief_watch_motion import write as remake_watch
D=motion.D
def read(who,clip):
 sk=json.loads((D/('VR_'+who+'.json')).read_text());file=D/('VR_'+clip+'.json.gz')
 d=json.loads(gzip.open(file,'rt').read())
 tracks={k:np.broadcast_to(np.array(d['tracks'].get(k,l)),(721,10)).copy() for k,(_,l,_) in sk.items()}
 return sk,file,d,tracks
def pose(sk,tracks,i):
 center={};rot={};scale={}
 for n,(p,_,_) in sk.items():
  par=rot.get(p,R.identity());ps=scale.get(p,np.ones(3));v=tracks[n][i]
  center[n]=center.get(p,np.zeros(3))+par.apply(v[:3]*ps);rot[n]=par*R.from_quat(v[3:7]);scale[n]=ps*v[7:]
 return center,rot
def turn(sk,tracks,f,n,delta):
 p=sk[n][0];c,q=pose(sk,tracks,f);tracks[n][f,3:7]=(q[p].inv()*delta*q[n]).as_quat()
def ease(a,b,f):return float(motion.ease((f-a)/(b-a)))
def store(file,d,tracks,affected):
 for n in affected:d['tracks'][n]=tracks[n].round(7).tolist()
 with gzip.open(file,'wt',compresslevel=2) as o:json.dump(d,o,separators=(',',':'))
if __name__=='__main__':
 remake_watch(1)
 motion.make('Resident',9,'Sample3')
 cs,cf,cd,ct=read('Sample3','Resident9')
 for f in range(119,173):
  look=ease(119,139,f)*(1-ease(156,173,f))
  for n,angle in [('J_Bip_C_Chest',-8),('J_Bip_C_Neck',-13),('J_Bip_C_Head',-19)]:turn(cs,ct,f,n,R.from_euler('z',angle*look,degrees=True))
 store(cf,cd,ct,['J_Bip_C_Chest','J_Bip_C_Neck','J_Bip_C_Head'])
 sk,file,d,tracks=read('ShiftWatch','Watch1')
 yaw=R.from_euler('z',176,degrees=True);prefix='J_Bip_L_';arm,elbow,wrist=[prefix+s for s in ('UpperArm','LowerArm','Hand')]
 touched=[arm,elbow,wrist,'J_Bip_C_Neck','J_Bip_C_Head','J_Bip_R_UpperArm']
 error=[]
 for f in range(110,196):
  t=f/24;weight=ease(112,137,f)*(1-ease(171,195,f));look=ease(113,131,f)*(1-ease(168,191,f))
  # Ease out of the sights. The neutral neck and head keep the cheek above the shoulder.
  for n,look_yaw,angle in [('J_Bip_C_Neck',-19,2),('J_Bip_C_Head',-40,-3)]:
   _,q=pose(sk,tracks,f);goal=R.from_euler('zx',[look_yaw,angle],degrees=True)*R.from_quat(sk[n][2][3:7])
   target=R.from_quat(motion.mix(q[n].as_quat(),goal.as_quat(),.94*look));turn(sk,tracks,f,n,target*q[n].inv())
  turn(sk,tracks,f,'J_Bip_R_UpperArm',R.from_euler('x',-24*weight,degrees=True))
  resident,_=pose(cs,ct,f)
  pt=np.array(citizen(9,t))+resident[elbow];pt+=np.array([3.,-.6,2.])
  target=yaw.inv().apply(pt-soldier(1,t))
  c,q=pose(sk,tracks,f);a,b,h=(c[n] for n in (arm,elbow,wrist))
  wave=ease(149,165,f);wavepos=a+np.array([18.,-26.,6.])
  dest=target*(1-wave)+wavepos*wave
  dest=h+(dest-h)*weight
  l=np.linalg.norm(b-a);m=np.linalg.norm(h-b);v=dest-a;u=v/np.linalg.norm(v);dist=np.clip(np.linalg.norm(v),abs(l-m)+.01,l+m-.02)
  along=(dist**2+l*l-m*m)/(2*dist);pole=np.array([29.,7.,-32.]);normal=pole-u*np.dot(pole,u);normal/=np.linalg.norm(normal)
  joint=a+along*u+np.sqrt(max(0.,l*l-along*along))*normal
  turn(sk,tracks,f,arm,motion.toward(b-a,joint-a));c,q=pose(sk,tracks,f)
  turn(sk,tracks,f,elbow,motion.toward(c[wrist]-c[elbow],a+dist*u-c[elbow]))
  if 137<=f<=149:error.append(np.linalg.norm(pose(sk,tracks,f)[0][wrist]-target))
 store(file,d,tracks,touched)
 print('Elbow contact wrist clearance error (cm)',round(max(error),3))

