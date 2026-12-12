"""Two performances on their original rigs. Keep elbow contact and stagger finger release."""
import gzip,json,math
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_elbow import read,pose,turn,D
def ease(f,a,b):
 t=np.clip((f-a)/(b-a),0,1);return t*t*(3-2*t)
def band(f,a,b,c,d):return ease(f,a,b)*(1-ease(f,c,d))
def digits(sk,tr,touched,side,f,amounts):
 pre='J_Bip_'+side+'_'
 for finger,angle in amounts.items():
  if finger=='Thumb':idxs=(1,2,3)
  else:idxs=(1,2,3)
  for i in idxs:
   n=pre+finger+str(i);parent=sk[n][0]
   # Reference joints are stored in component space. Both palms point down in bind pose.
   p=np.array(sk[n][2][:3]);direction=p-np.array(sk[parent][2][:3]) if i>1 else np.array(sk[pre+finger+'2'][2][:3])-p
   if finger=='Thumb':toward=np.array(sk[pre+'Middle1'][2][:3])-p
   else:toward=np.array([0.,0.,-1.])
   axis=np.cross(direction,toward);axis/=max(.0001,np.linalg.norm(axis));rest=R.from_quat(sk[n][2][3:7]);axis=rest.inv().apply(axis)
   local=R.from_quat(tr[n][f,3:7]);tr[n][f,3:7]=(local*R.from_rotvec(axis*math.radians(angle*(.75,1,.60)[i-1]))).as_quat();touched.add(n)
def spin(sk,tr,touched,f,name,xyz):
 turn(sk,tr,f,name,R.from_euler('xyz',xyz,degrees=True));touched.add(name)
def output(who,tracks,names):
 with gzip.open(D/(who+'.json.gz'),'wt',compresslevel=3) as out:json.dump({n:tracks[n].round(7).tolist() for n in names},out,separators=(',',':'))
sk,_,_,tr=read('ShiftWatch','Watch1');dirty=set()
# Start from the approved rail fall for tracks shared with the later shot.
for n,values in json.load(gzip.open(D/'RailContactOverlay.json.gz','rt')).items():tr[n][:]=values
for f in range(103,199):
 lean=band(f,110,138,147,174);wave=band(f,145,164,174,196);see=band(f,104,122,148,175)
 for name,ang in [('Hips',(2*lean,-3.1*lean,3*wave)),('Spine',(-2.4*lean,-4.4*lean,4.5*wave)),('Chest',(-2*lean,1.8*wave,-6*lean+5.5*wave)),('Neck',(1.6*lean,-1.9*see,-4.6*see+8*wave)),('Head',(1.6*lean,2.3*wave,-5*see+9*wave))]:
  spin(sk,tr,dirty,f,'J_Bip_C_'+name,ang)
 spin(sk,tr,dirty,f,'J_Bip_L_Shoulder',(0,2.5*lean,2*wave))
 spin(sk,tr,dirty,f,'J_Bip_L_UpperArm',(-5.5*wave,9*wave,-9*wave))
 spin(sk,tr,dirty,f,'J_Bip_L_LowerArm',(9*wave,2*wave,-2*wave))
 spin(sk,tr,dirty,f,'J_Bip_L_Hand',(3.4*wave,6*wave,-5.5*wave))
 for side in 'LR':
  vals={n:(k*(.53*lean-1.15*wave) if side=='L' else k*.19*wave) for n,k in [('Thumb',5),('Index',9),('Middle',12),('Ring',14),('Little',16)]}
  digits(sk,tr,dirty,side,f,vals)
from relief_guide_pickup import solve
solve(sk,tr,dirty)
from relief_cues import NEAR_COVER
for f in range(516,564):
 impulse=sum(math.exp(-((f-c-.5)/1.08)**2) for c in NEAR_COVER)
 for n,axis in [('J_Bip_C_Chest',(2.8,0.,-.6)),('J_Bip_L_Shoulder',(1.7,-.7,0)),('J_Bip_R_Shoulder',(2.7,1.1,.3)),('J_Bip_C_Neck',(-1.5,.4,0))]:
  spin(sk,tr,dirty,f,n,np.array(axis)*impulse)
output('VR_GuideOverlay',tr,dirty)
sk,_,_,tr=read('Sample3','Resident9');dirty=set()
for f in range(607,721):
 release=band(f,630,648,653,675);sink=band(f,650,681,692,715);feel=band(f,627,647,652,665)
 spin(sk,tr,dirty,f,'J_Bip_L_LowerArm',(3*feel,3*feel,-3*sink))
 spin(sk,tr,dirty,f,'J_Bip_L_Hand',(-7*feel+6*sink,3*feel,-5*release+6*sink))
 spin(sk,tr,dirty,f,'J_Bip_R_Hand',(2.1*sink,0,3.6*feel))
 for side in 'LR':
  vals={}
  for k,n in enumerate(('Little','Ring','Middle','Index','Thumb')):
   fold=ease(f,651+k*1.4,680+k*1.15)
   opening=band(f,619+k,636+k,645+k,661+k)
   hesitate=band(f,640+k,648+k,649+k,658+k)
   vals[n]=(((58-k*2.0) if n!='Thumb' else 28)*fold-(10-k)*opening+(4+k)*hesitate) if side=='L' else (8+k)*sink+(3+k)*feel
  digits(sk,tr,dirty,side,f,vals)
for bone,values in json.load(gzip.open(D/'VR_DepartureFeet.json.gz','rt')).items():
 tr[bone][:]=values;dirty.add(bone)
output('VR_ShelterFingers',tr,dirty)
from relief_cues import LAST_COVER
sk,_,_,tr=read('ShiftWatch','Watch5');dirty=set()
for f in range(510,566):
 k=sum(math.exp(-((f-c-.55)/1.0)**2) for c in LAST_COVER)
 settle=band(f,510,520,558,565)
 for n,axis in [('J_Bip_C_Chest',(2.1,0.,.5)),('J_Bip_L_Shoulder',(1.9,.8,0)),('J_Bip_R_Shoulder',(2.9,-1.2,0)),('J_Bip_L_UpperArm',(-2.7,.4,-2.)),('J_Bip_R_UpperArm',(-3.,-.4,.6)),('J_Bip_C_Neck',(-1.5,0.,.24))]:
  spin(sk,tr,dirty,f,n,np.array(axis)*k+np.array([-.45,0,.15])*settle)
output('VR_RearGuardFire',tr,dirty)
print('GESTURE TRACKS READY')
