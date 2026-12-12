"""Bake a single continuous seated take on the house humanoid. All translations are native centimetres."""
from pathlib import Path
import json,gzip,math
import numpy as np
from scipy.spatial.transform import Rotation as R
S=Path(__file__).resolve().parents[1]/'Source'
base=S.parents[1]/'SensualPrime/Source'
rig=json.loads((base/'Chuck_exit_rig.json').read_text());bones=rig['bones']
def ref(n):return np.array(bones[n][2][:3])
def refrot(n):return R.from_quat(bones[n][2][3:7])
def unit(v):return v/np.linalg.norm(v)
def align(a,b):
 a,b=unit(a),unit(b);c=np.cross(a,b);k=np.linalg.norm(c)
 return R.identity() if k<1e-8 else R.from_rotvec(c/k*math.atan2(k,a@b))
def smooth(lo,hi,t):
 s=np.clip((t-lo)/(hi-lo),0,1);return s*s*(3-2*s)
def flow(t,points):
 for (a,x),(b,y) in zip(points,points[1:]):
  if t<=b:return x+(y-x)*smooth(a,b,t)
 return points[-1][1]
def rot(v):return R.from_euler('xyz',v,degrees=True)
N=24*21+1;rows={};land=[];hold=np.array([4.15,7.15,0.])
handframe=R.from_matrix([[0,0,-1],[-1,0,0],[0,1,0]])
for f in range(N):
 t=f/24;breath=math.sin(t*1.46);laugh=math.exp(-((t-6.69)/.55)**2)*math.sin((t-6.38)*15.4)
 gaze=flow(t,[(0,-23),(.78,11),(1.55,9),(3.,5),(4.6,-4),(5.65,1),(6.48,19),(7.5,22),(8.53,8),(9.45,4),(11.35,-4),(12.8,2),(14.2,12),(15.12,20),(18.1,16),(19,12)])
 nod=flow(t,[(0,-9),(.7,4),(1.4,2),(3.5,1),(4.2,-4),(5.55,1),(6.5,5),(8.3,1),(11.1,2),(12.0,-2),(13.,3),(14.5,1),(17,3),(20,1)])
 # Positive rotation about Z turns the local +Y eyeline toward the doorway on his right.
 angles={'J_Bip_C_Hips':[-5,0,0],'J_Bip_C_Spine':[2,1,.35],'J_Bip_C_Chest':[4,-1,.55],'J_Bip_C_Neck':[.38*nod+.36*breath,.5,.36*gaze],'J_Bip_C_Head':[.62*nod+.48*laugh,.7*math.sin(.55*t),.53*gaze]}
 for side,sign in [('R',-1),('L',1)]:angles[f'J_Bip_{side}_Shoulder']=[0,-sign*(1.4+(0. if side=="R" else (1.6*laugh+.44*breath))),0]
 world={};at={};goals={}
 def ik(top,mid,end,target,pole,end_delta):
  a=at[top];l1=np.linalg.norm(ref(mid)-ref(top));l2=np.linalg.norm(ref(end)-ref(mid))
  ax=unit(target-a);d=np.clip(np.linalg.norm(target-a),abs(l1-l2)+.01,l1+l2-.01)
  along=(l1*l1-l2*l2+d*d)/(2*d)
  elbow=a+ax*along+math.sqrt(max(0,l1*l1-along**2))*unit(pole-ax*(pole@ax))
  goals[top]=align(ref(mid)-ref(top),elbow-a)*refrot(top)
  fore=align(ref(end)-ref(mid),a+ax*d-elbow)
  if end.endswith('Hand'):
   direction=unit(a+ax*d-elbow);rad=unit(ref(end.replace('Hand','Index1'))-ref(end.replace('Hand','Little1')))
   v=fore.apply(rad);w=end_delta.apply(rad);v=unit(v-direction*(direction@v));w=unit(w-direction*(direction@w))
   fore=R.from_rotvec(direction*.80*math.atan2(direction@np.cross(v,w),v@w))*fore
  goals[mid]=fore*refrot(mid);goals[end]=end_delta*refrot(end)
 # The right elbow is braced on the chair pad. Keep the entire path from
 # the torso to the cup constant, including after animation compression.
 wrist=np.array([-23.9,25.1,85.8])
 cup=wrist+hold
 for n,(parent,local,wref,*unused) in bones.items():
  a=np.array(local[:3]);q=R.from_quat(local[3:7]);p=world.get(parent,R.identity());scale=np.array(bones[parent][2][7:10]) if parent in world else np.ones(3)
  if n=='J_Bip_C_Hips':a+=p.inv().apply([0.,-3.,-44.])/scale
  at[n]=at[parent]+p.apply(a*scale) if parent in world else a
  if n in angles:q=q*refrot(n).inv()*rot(angles[n])*refrot(n)
  for side,sg in [('R',-1),('L',1)]:
   pre='J_Bip_'+side+'_'
   if n==pre+'UpperLeg':
    ik(n,pre+'LowerLeg',pre+'Foot',np.array([sg*(16 if sg<0 else 19),35 if sg<0 else 28,12.1]),np.array([sg*.19,1.,.18]),R.identity())
   if n==pre+'UpperArm':
    lf=rot([1,7,-5])*R.from_matrix([[.04,-.9992,0],[.9992,.04,0],[0,0,1]])
    ik(n,pre+'LowerArm',pre+'Hand',wrist if sg<0 else np.array([22.,27.5+.22*breath,65.4+.32*breath]),np.array([sg*.78,-.45,-.95]),handframe if sg<0 else lf)
   if n.startswith(pre) and n[-1:] in ('1','2','3') and any(finger in n for finger in ('Index','Middle','Ring','Little','Thumb')):
    digit=int(n[-1]);child=n[:-1]+str(digit+1) if digit<3 else n+'_end'
    if sg<0:
     arm=at[n];le=np.linalg.norm(ref(child)-ref(n))
     if 'Thumb' in n:
      xy=cup[:2]+4.55*np.array([math.cos([-2.21,-1.52,-.93][digit-1]),math.sin([-2.21,-1.52,-.93][digit-1])]);target=np.r_[xy,cup[2]+[2.5,3.6,3.1][digit-1]]
     else:
      v=arm[:2]-cup[:2];ang=math.atan2(v[1],v[0])-2*math.asin(min(.95,le/(2*4.70)))
      target=np.r_[cup[:2]+4.70*np.array([math.cos(ang),math.sin(ang)]),arm[2]-.12]
     goals[n]=align(ref(child)-ref(n),target-arm)*refrot(n)
    else:q=q*refrot(n).inv()*rot([0,12 if 'Thumb' not in n else 4,0])*refrot(n)
  if n in goals:q=p.inv()*goals[n]
  world[n]=p*q
  rows.setdefault(n,[]).append([*a,*q.as_quat(),*local[7:10]])
 land.append({'cup':cup.tolist(),**{k:at[k].tolist() for k in ['J_Bip_R_Hand','J_Bip_L_Hand','J_Bip_R_LowerArm','J_Bip_L_LowerArm','J_Bip_C_Head','J_Bip_R_LowerLeg','J_Bip_L_LowerLeg']}})
for n,arr in rows.items():
 if np.max(np.abs(np.asarray(arr)-arr[0]))<1e-7:rows[n]=arr[:1]
# Keep microexpressions on top of the six recorded phoneme curves.
face=json.loads((S/'Mouth/face_curves.json').read_text())
ts=np.arange(N)/24
for name,ve in [('EYE_Close',np.maximum.reduce([np.exp(-.5*((ts-c)/np.where(ts<c,.048,.078))**2) for c in (1.17,4.06,6.65,8.73,12.03,15.72,18.48)])),('MTH_Fun',.13*np.exp(-((ts-6.45)/1.1)**2)),('BRW_Surprised',.17*np.exp(-((ts-.65)/.49)**2))]:
 face['Fcl_'+name]=[ts.tolist(),ve.tolist()]
with gzip.open(S/'Seated.json.gz','wt') as f:json.dump(dict(N=N,tracks=rows,face=face),f,separators=(',',':'))
(S/'seated_targets.json').write_text(json.dumps(land,separators=(',',':')))
