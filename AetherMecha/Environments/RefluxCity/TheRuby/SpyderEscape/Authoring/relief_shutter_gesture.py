"""The civilian whose left elbow the keeper steadied reaches back with the same arm."""
from relief_elbow import read,pose,turn,store,ease
from relief_vroid_motion import make,toward,axes,mix
from relief_cues import citizen,CIV,ramp,rest_angle
from scipy.spatial.transform import Rotation as R
import numpy as np,json,math
def normalized(v):return v/np.linalg.norm(v)
def perform():
 who='Sample3';_,_,_,approved=read(who,'Resident9')
 make('Resident',9,who)
 sk,file,d,tr=read(who,'Resident9')
 for n in tr:tr[n][:220]=approved[n][:220]
 arm='J_Bip_L_UpperArm';elbow='J_Bip_L_LowerArm';hand='J_Bip_L_Hand';middle='J_Bip_L_Middle1'
 for f in range(595,721):
  up=ease(608,644,f);down=ease(655,687,f);reach=up*(1-down)
  gaze=ease(601,633,f)*(1-.55*down);listen=ease(695,706,f)
  for n,degrees in [('J_Bip_C_Chest',5),('J_Bip_C_Neck',6),('J_Bip_C_Head',10)]:
   turn(sk,tr,f,n,R.from_euler('zx',[gaze*degrees-listen*degrees*.8,2.4*gaze-2.6*down],degrees=True))
  if reach<1.e-5:continue
  c,q=pose(sk,tr,f);p,b,h=c[arm],c[elbow],c[hand]
  # Set the open palm on a shallow arc, retaining bend at the elbow even at full extension.
  goal=p+np.array([6.2,39.,-.6+2.7*math.sin(math.pi*up)-4.5*down])
  dest=h+reach*(goal-h);v=normalized(dest-p);l=np.linalg.norm(b-p);m=np.linalg.norm(h-b)
  distance=min(np.linalg.norm(dest-p),l+m-.65);along=(l*l+distance*distance-m*m)/(2*distance)
  pole=np.array([.68,-.22,-1.]);pole=normalized(pole-v*np.dot(v,pole))
  joint=p+along*v+math.sqrt(max(0,l*l-along*along))*pole
  turn(sk,tr,f,arm,toward(b-p,joint-p));c,q=pose(sk,tr,f)
  turn(sk,tr,f,elbow,toward(c[hand]-c[elbow],p+v*distance-c[elbow]));c,q=pose(sk,tr,f)
  basis=axes(c[middle]-c[hand],c['J_Bip_L_Index1']-c['J_Bip_L_Little1'])
  desired=axes([.06,1.,.095],[-.76,.04,.64]);orientation=R.from_matrix(desired@basis.T)
  turn(sk,tr,f,hand,R.from_quat(mix(R.identity().as_quat(),orientation.as_quat(),reach)))
  for n in tr:
   if n.startswith('J_Bip_L_') and any(k in n for k in ['Index','Middle','Ring','Little','Thumb']):
    factor=(.79 if 'Index' in n else .52 if 'Thumb' in n or 'Little' in n else .69)*reach
    tr[n][f,3:7]=mix(tr[n][f,3:7],np.array(sk[n][1][3:7]),factor)
 store(file,d,tr,list(d['tracks']))
 print('Left wrist above floor',[(f,round(pose(sk,tr,f)[0][hand][2]+4,1)) for f in (610,630,645,656,671,687,695)])
def tin_marks():
 sk,file,d,tr=read('Sample1','Resident16');out=[]
 for f in range(108):
  t=f/24;p,_=pose(sk,tr,f);x,y,z=citizen(16,t);nx,ny,_=citizen(16,t+.08);k=ramp(t,CIV[16][3]-.72,CIV[16][3]+.21)
  yaw=rest_angle(16)*(1-k)-math.degrees(math.atan2(nx-x,max(.002,ny-y)))*k
  # The grip sits between the hand and the first knuckle, with the case hanging below.
  pt=np.array([x,y,z])+R.from_euler('z',yaw,degrees=True).apply(p['J_Bip_L_Middle1']*.72+p['J_Bip_L_Hand']*.28)
  out.append([*pt[:2],pt[2]-16.4])
 (file.parent/'LunchTinGrip.json').write_text(json.dumps(np.round(out,3).tolist(),separators=(',',':')))
if __name__=='__main__':perform();tin_marks()

