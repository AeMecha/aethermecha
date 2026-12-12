"""Boarding performance for Tomas, blended into his existing seated operator loop."""
from pathlib import Path
import gzip,json
import numpy as np
from scipy.spatial.transform import Rotation as R
from walker_motion import ride,ease,unit
S=Path(__file__).resolve().parents[1]/'Source'
pose=json.loads((S/'Platform_miner_pose.json').read_text())
with gzip.open(S/'PlatformWait_Operator.json.gz','rt') as f:seated=json.load(f)
bones=list(pose)
def interp(q,r,t):return q*R.from_rotvec((q.inv()*r).as_rotvec()*t)
def align(a,b):
 a,b=unit(a),unit(b);return R.from_quat(np.r_[np.cross(a,b),1.+np.dot(a,b)])
def palm_frame(length,width):
 x=unit(length);y=unit(width-x*np.dot(width,x))
 return R.from_matrix(np.column_stack((x,y,np.cross(x,y))))
def palm_neutral(pre):
 def position(suffix):return np.asarray(pose[pre+suffix][3][:3])
 inside,outside=position('Finger1'),position('Finger4')
 return palm_frame((inside+outside)/2-position('Hand'),inside-outside)
reference={}
for n,p in pose.items():
 parent=p[0];q=R.from_quat(p[3][3:]);reference[n]=R.from_quat(pose[parent][3][3:]).inv()*q if parent in pose else q
tracks={n:[] for n in bones}
for i in range(169):
 t=28+i/24;ip=(i-168)%192
 sit=ease(t,30.75,32.15);rot={};loc={};cache={}
 for n,p in pose.items():
  row=seated[n][ip];sr=R.from_quat(row[3:]);rot[n]=interp(reference[n],sr,sit)
  if 'Finger' in n:rot[n]=interp(reference[n],sr,.44+.36*ease(t,29.45,30.35)+.20*ease(t,31.25,32.18))
  if 'Head' in n or 'Eye' in n:rot[n]=sr
  loc[n]=np.array(row[:3])
 def joint(n):
  if n not in cache:
   p=pose[n][0]
   if p in pose:
    o,q=joint(p);cache[n]=(o+q.apply(loc[n]),q*rot[n])
   else:cache[n]=(loc[n],rot[n])
  return cache[n]
 def setr(n,q):
  p=pose[n][0];rot[n]=joint(p)[1].inv()*q if p in pose else q;cache.clear()
 def ik(n0,n1,n2,goal,pole):
  p0,r0=joint(n0);p1,r1=joint(n1);p2,r2=joint(n2)
  a=np.linalg.norm(p1-p0);b=np.linalg.norm(p2-p1);d=np.linalg.norm(goal-p0);direction=unit(goal-p0)
  reach=np.clip(d,abs(a-b)+.02,a+b-.10);target=p0+direction*reach
  h=(a*a-b*b+reach*reach)/(2*reach);bend=p0+direction*h+unit(pole-direction*np.dot(direction,pole))*np.sqrt(max(.0001,a*a-h*h))
  setr(n0,align(p1-p0,bend-p0)*r0);p1,r1=joint(n1);p2,_=joint(n2);setr(n1,align(p2-p1,target-p1)*r1)
 effort=(.60+.40*ease(t,29.4,30.36))*(1.-ease(t,31.05,32.03))
 for bone,angles in [('Bip01-Spine1',(-16.*effort,3.*effort,-6.*effort)),('Bip01-Head',(-4.*effort,0,7.*effort))]:
  setr(bone,R.from_euler('xyz',angles,degrees=True)*joint(bone)[1])
 rp,yaw=ride(t);ori=R.from_euler('z',yaw,degrees=True)
 def target(v):return ori.inv().apply(100*(np.array(v)-rp))
 def keypath(keys):
  for (a,p),(b,q) in zip(keys,keys[1:]):
   if t<=b:
    z=ease(t,a,b);return np.array(p)*(1-z)+np.array(q)*z
  return np.array(keys[-1][1])
 for sign,side in [(1,'L'),(-1,'R')]:
  pre='Bip01-'+side+'-'
  grip=keypath([(28,(.92,-.50,.22)),(29.87,(.82,-.49,.31)),(30.38,(.51,-.60,.66)),(30.94,(-.11,-.69,.95)),(31.42,(-.44,-.70,.92))] if sign>0 else [(28,(.95,-1.17,.16)),(29.8,(.92,-1.09,.27)),(30.48,(.66,-.78,.69)),(31.35,(.51,-.69,1.01))])
  mix=1.-ease(t,31.10+(sign+1)*.07,32.28)
  hand=joint(pre+'Hand')[0]
  if mix>0:
   ik(pre+'UpperArm',pre+'Forearm',pre+'Hand',(1-mix)*hand+mix*target(grip),np.array([sign*.78,-.50,-.63]))
   reach=ease(t,29.40,30.68)
   aim=np.array([-.15*sign,.52+.42*reach,-.83+.48*reach])
   width=np.array([.06*sign,.88-.48*reach,.51+.41*reach])
   desired=palm_frame(aim,width)*palm_neutral(pre).inv()*R.from_quat(pose[pre+'Hand'][3][3:])
   p,forearm=joint(pre+'Forearm');w,current=joint(pre+'Hand');axis=unit(w-p)
   twist=np.clip(np.dot((desired*current.inv()).as_rotvec(),axis),-.44,.44)
   setr(pre+'Forearm',R.from_rotvec(axis*twist*mix)*forearm)
   current=joint(pre+'Hand')[1];setr(pre+'Hand',interp(current,desired,.82*mix))
  # Shoes take separate purchase on the last steps before folding into the footwell.
  foot=joint(pre+'Foot')[0];qfoot=joint(pre+'Foot')[1]
  keys=([(28,(1.11,-.66,-.56)),(29.67,(1.11,-.66,-.56)),(30.07,(.88,-.75,-.32)),(30.40,(.78,-.77,-.29)),(30.73,(.58,-.78,-.15)),(31.01,(.37,-.72,.19)),(31.24,(.19,-.56,.23)),(31.68,(-.12,-.48,.11))] if sign>0 else [(28,(1.38,-1.01,-.75)),(29.47,(1.38,-1.01,-.75)),(30.13,(1.05,-.99,-.52)),(30.42,(.96,-1.,-.49)),(30.96,(.76,-.96,-.24)),(31.47,(.42,-.79,.07)),(31.79,(.14,-.59,.09))])
  weight=1.-ease(t,31.20,32.15)
  if weight>0:
   ik(pre+'Thigh',pre+'Calf',pre+'Foot',weight*target(keypath(keys))+(1-weight)*foot,np.array([sign*.19,1.,.03]))
   setr(pre+'Foot',qfoot)
 for n in bones:tracks[n].append([*loc[n],*rot[n].as_quat()])
with gzip.open(S/'Walker/Board.json.gz','wt') as file:json.dump(tracks,file,separators=(',',':'))

