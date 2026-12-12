"""The grey keeper steps out of his sight picture, guides a passerby, and shields his head on impact."""
from relief_elbow import read,pose,turn,store,ease
from relief_watch_motion import write
from relief_reports import perform
import relief_vroid_motion as motion
from relief_cues import citizen,soldier
from scipy.spatial.transform import Rotation as R
import numpy as np,json
def unit(a):return a/max(1e-9,np.linalg.norm(a))
def blend(a,b,k):return R.from_quat(motion.mix(a.as_quat(),b.as_quat(),k))
def run():
 write(1);perform(1)
 s,file,d,tr=read('ShiftWatch','Watch1');cs,_,_,ct=read('Sample3','Resident9')
 yaw=R.from_euler('z',176,degrees=True)
 touched=set()
 def local(n,goal,k):
  old=R.from_quat(tr[n][f,3:7]);tr[n][f,3:7]=blend(old,goal,k).as_quat();touched.add(n)
 def setworld(n,goal,k):
  c,q=pose(s,tr,f);turn(s,tr,f,n,blend(q[n],goal,k)*q[n].inv());touched.add(n)
 def solve(side,goal,pole,k):
  pref='J_Bip_'+side+'_';a,b,w=(pref+n for n in ('UpperArm','LowerArm','Hand'));c,q=pose(s,tr,f)
  start,mid,end=c[a],c[b],c[w];dest=end*(1-k)+goal*k
  l=np.linalg.norm(mid-start);m=np.linalg.norm(end-mid);v=unit(dest-start)
  dist=np.clip(np.linalg.norm(dest-start),abs(l-m)+.15,l+m-.44);ax=(l*l-m*m+dist*dist)/(2*dist)
  lateral=unit(pole-v*(pole@v));joint=start+v*ax+lateral*np.sqrt(max(.01,l*l-ax*ax))
  turn(s,tr,f,a,motion.toward(mid-start,joint-start));c,q=pose(s,tr,f);turn(s,tr,f,b,motion.toward(c[w]-c[b],start+v*dist-c[b]));touched.update((a,b))
 def palm(side,direction,across,amount):
  pref='J_Bip_'+side+'_';n=pref+'Hand';r=lambda k:np.array(s[pref+k][2][:3])
  rest=motion.axes(r('Middle1')-r('Hand'),r('Index1')-r('Little1'))
  basis=motion.axes(np.array(direction,dtype=float),np.array(across,dtype=float))
  setworld(n,R.from_matrix(basis@rest.T)*R.from_quat(s[n][2][3:7]),amount)
 names=['J_Bip_C_'+n for n in ('Spine','Chest','UpperChest','Neck','Head')]
 for f in range(101,204):
  k=ease(101,135,f)*(1-ease(169,203,f));t=f/24
  if not k:continue
  for n,deg in zip(names,[-5,-10,-15,-22,-36]):
   # Head and chest bones have very different local axes on this VRoid.
   # Set the look direction in model space to keep his chin level through the turn.
   base=R.from_quat(s[n][2][3:7])
   goal=R.from_euler('zx',[deg,2.3 if n.endswith('Head') else 1.6],degrees=True)*base
   setworld(n,goal,k*.98)
  for side in 'LR':
   n='J_Bip_'+side+'_Shoulder';local(n,R.from_quat(s[n][1][3:7]),.91*k)
  cc,_=pose(cs,ct,f);pt=np.array(citizen(9,t))+cc['J_Bip_L_LowerArm']
  target=yaw.inv().apply(pt-np.array(soldier(1,t)))+np.array([-5.7,1.2,.4])
  wave=ease(148,169,f);c,q=pose(s,tr,f);shoulder=c['J_Bip_L_UpperArm']
  target=(1-wave)*target+wave*(shoulder+np.array([15.,-28.,-8.]))+np.array([0,0,4.5*np.sin(wave*np.pi)])
  solve('L',target,np.array([.23,-.80,-1.10]),k)
  palm('L',np.array([.85,-.26,-.21])*(1-wave)+wave*np.array([.22,-.96,.07]),[.1,-.08,1],k)
  c,q=pose(s,tr,f)
  solve('R',c['J_Bip_R_UpperArm']+np.array([-9.,12.,-29.]),np.array([-.52,-.80,-.80]),k)
  # Keep the lowered prop near the outer thigh. Its angular change is small and follows the shoulder.
  qt=pose(s,tr,0)[1]['J_Bip_R_Hand'];setworld('J_Bip_R_Hand',R.from_euler('x',-29,degrees=True)*qt,k)
  for n in s:
   if n.startswith('J_Bip_L_') and any(x in n for x in ('Index','Middle','Ring','Little','Thumb')):
    local(n,R.from_quat(s[n][1][3:7]),k*.83)
 for f in range(560,721):
  k=ease(561,582,f);c,q=pose(s,tr,f);head='J_Bip_C_Head';delta=q[head]*R.from_quat(s[head][2][3:7]).inv()
  shift=ease(580,606,f);target=c[head]+delta.apply([8.4,12.,2.3+2.1*shift])
  solve('L',target,delta.apply([.86,-.27,-.79]),.94*k)
  palm('L',delta.apply([-.30,.04,.95]),delta.apply([-.68,.71,-.13]),.90*k)
  for n in s:
   if n.startswith('J_Bip_L_') and any(x in n for x in ('Index','Middle','Ring','Little','Thumb')):local(n,R.from_quat(s[n][1][3:7]),.62*k)
 store(file,d,tr,touched)
 # Camera and contact anchors follow the finished pose.
 from relief_breach_stage import root
 p=root/'WatchMarks1.json';marks=json.loads(p.read_text())
 names={'chest':'J_Bip_C_UpperChest','head':'J_Bip_C_Head','eye':'J_Adj_L_FaceEye','shoulder':'J_Bip_R_UpperArm','palm':'J_Bip_R_Hand','hip':'J_Bip_C_Hips','heel':'J_Bip_L_Foot'}
 for f in range(721):
  c,_=pose(s,tr,f);world=np.array(soldier(1,f/24))
  for tag,n in names.items():marks[tag][f]=(world+yaw.apply(c[n])).round(3).tolist()
 p.write_text(json.dumps(marks,separators=(',',':')))
if __name__=='__main__':run()
